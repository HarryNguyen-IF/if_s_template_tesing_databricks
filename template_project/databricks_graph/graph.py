"""Databricks Assistant Graph.

This graph exposes a conversational agent that can explore and query a Databricks
Unity Catalog via SQL tools. It follows the agent + tool node pattern:

1. populate_state  — resets the per-turn tool_call_count (messages are merged via
                     the add_messages reducer before this node runs)
2. agent           — LLM decides which tools to call (or responds directly)
3. tools           — executes the requested tool calls
4. final_output    — returns the full message history

Multi-turn chat usage (with a checkpointer + thread_id):
    config = {"configurable": {"thread_id": "my-thread"}}
    graph.invoke({"messages": [HumanMessage("hello")]}, config)
    graph.invoke({"messages": [HumanMessage("follow-up")]}, config)
"""

# =============================================================================
# External Imports
# =============================================================================
from typing import Literal

import mlflow
from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.runnables.config import RunnableConfig
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.runtime import Runtime

from template_project.utils import (
    DATABRICKS_RETRY_POLICIES,
    LLM_RETRY_POLICIES,
    get_logger_for_file,
    get_model_with_tools,
    manual_trace,
    set_mlflow_experiment,
)

# =============================================================================
# Custom Module Imports
# =============================================================================
from .configuration import DatabricksAssistantConfiguration
from .prompts import DATABRICKS_ASSISTANT_PROMPT, TOOL_CALL_LIMIT_EXCEEDED_PROMPT
from .state import DatabricksState, DatabricksStateInput, DatabricksStateOutput
from .tools import execute_sql


# =============================================================================
# Logger Setup
# =============================================================================
logger = get_logger_for_file(__file__)


# =============================================================================
# MLflow Tracking Setup
# =============================================================================
set_mlflow_experiment()
mlflow.langchain.autolog()


# =============================================================================
# Tools
# =============================================================================
tools = [execute_sql]


# =============================================================================
# Node 1: Populate State
# =============================================================================
def populate_state(state: DatabricksState) -> dict:
    """Reset the per-turn tool_call_count at the start of each user turn.

    The incoming messages are already merged into state by the add_messages
    reducer before this node runs, so we only need to reset the counter.

    Args:
        state: Current DatabricksState (messages already updated by reducer).

    Returns:
        dict: Resets tool_call_count to 0 for the new turn.
    """
    logger.info(
        f"New turn started - {len(state.messages)} message(s) in history"
    )
    return {"tool_call_count": 0}


# =============================================================================
# Node 2: Agent
# =============================================================================
def agent_node(
    state: DatabricksState,
    config: RunnableConfig,
    runtime: Runtime[DatabricksAssistantConfiguration],
) -> dict:
    """Agent node that calls the LLM with tools bound.

    The LLM decides whether to call tools or respond directly.
    Enforces the max_tool_calls limit and returns a graceful message when hit.

    Args:
        state: Current DatabricksState.
        config: RunnableConfig.
        runtime: Runtime context with agent configuration.

    Returns:
        dict: Updated state with the agent's response and updated tool_call_count.
    """
    logger.info("Agent node called - invoking LLM with tools")

    agent_configuration = DatabricksAssistantConfiguration.model_validate(
        runtime.context
    )
    max_tool_calls = agent_configuration.max_tool_calls
    model_with_tools = get_model_with_tools(agent_configuration, tools)  # type: ignore[bad-specialization]

    system_message = SystemMessage(content=DATABRICKS_ASSISTANT_PROMPT)

    logger.debug(f"Invoking model with {len(state.messages)} messages in state")
    response = model_with_tools.invoke([system_message, *state.messages], config)

    current_count = state.tool_call_count
    num_new_tool_calls = (
        len(response.tool_calls)
        if hasattr(response, "tool_calls") and response.tool_calls
        else 0
    )
    new_count = current_count + num_new_tool_calls

    logger.info(
        f"Agent response: {num_new_tool_calls} tool calls requested "
        f"(total: {new_count}/{max_tool_calls})"
    )

    if num_new_tool_calls > 0 and new_count > max_tool_calls:
        logger.warning(
            f"Tool call limit exceeded: {new_count} > {max_tool_calls}. "
            "Returning graceful message."
        )
        response = AIMessage(
            content=TOOL_CALL_LIMIT_EXCEEDED_PROMPT.format(
                max_tool_calls=max_tool_calls
            )
        )
        return {"messages": [response], "tool_call_count": current_count}

    manual_trace.invoke(
        {
            "traces": {
                "tool_calls_made": num_new_tool_calls,
                "total_tool_calls": new_count,
            }
        }
    )

    return {"messages": [response], "tool_call_count": new_count}


# =============================================================================
# Node 3: Tools
# =============================================================================
tool_node = ToolNode(tools)


# =============================================================================
# Node 4: Final Output
# =============================================================================
def final_output(state: DatabricksState) -> DatabricksStateOutput:
    """Return the full message history as the final output.

    The latest assistant response is always messages[-1].

    Args:
        state: DatabricksState.

    Returns:
        DatabricksStateOutput with the full conversation history.
    """
    logger.info(
        f"Final output node called - {len(state.messages)} message(s) in history"
    )
    return DatabricksStateOutput(messages=state.messages)


# =============================================================================
# Conditional Edge: Should Continue?
# =============================================================================
def should_continue(state: DatabricksState) -> Literal["tools", "end"]:
    """Route to tools if the agent made tool calls, otherwise end.

    Args:
        state: Current DatabricksState.

    Returns:
        "tools" if there are pending tool calls, "end" otherwise.
    """
    last_message = state.messages[-1]

    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        num = len(last_message.tool_calls)
        logger.info(f"Routing to 'tools' - {num} tool call(s) to execute")
        return "tools"

    logger.info("Routing to 'end' - no tool calls, completing conversation")
    return "end"


# =============================================================================
# Workflow Construction
# =============================================================================
workflow = StateGraph(
    state_schema=DatabricksState,
    context_schema=DatabricksAssistantConfiguration,
    input_schema=DatabricksStateInput,
    output_schema=DatabricksStateOutput,
)
# DatabricksStateInput.messages uses the add_messages reducer, so each invocation
# only needs to pass the new message(s) — the reducer appends them to the existing
# conversation history held in DatabricksState.messages.

workflow.add_node("populate_state", populate_state)
workflow.add_node("agent", agent_node, retry_policy=LLM_RETRY_POLICIES)  # type: ignore[arg-type]
workflow.add_node("tools", tool_node, retry_policy=DATABRICKS_RETRY_POLICIES)
workflow.add_node("final_output", final_output)

workflow.add_edge(START, "populate_state")
workflow.add_edge("populate_state", "agent")
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {"tools": "tools", "end": "final_output"},
)
workflow.add_edge("tools", "agent")
workflow.add_edge("final_output", END)

graph = workflow.compile()
graph.name = "Databricks Assistant Graph"
