"""Weather Graph for looking up weather information based on user location.

This module creates and compiles a graph that demonstrates the agent + tool node pattern:
1. Agent node: LLM decides which tools to call
2. Tool node: Executes the tools the agent requested
3. Conditional routing: Based on whether tools need to be called

This is a simplified example that uses mock tools instead of real API calls.
"""

# =============================================================================
# External Imports
# =============================================================================
from typing import Literal

from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.runnables.config import RunnableConfig
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.runtime import Runtime

from template_project.utils import (
    DATABRICKS_RETRY_POLICIES,
    LLM_RETRY_POLICIES,
    configure_databricks_tracing,
    get_logger_for_file,
    get_model_with_tools,
    manual_trace,
)

# =============================================================================
# Custom Module Imports
# =============================================================================
from .configuration import WeatherAssistantGraphAgentConfiguration
from .prompts import TOOL_CALL_LIMIT_EXCEEDED_PROMPT, WEATHER_ASSISTANT_PROMPT
from .state import WeatherState, WeatherStateInput, WeatherStateOutput
from .tools import get_current_time, get_user_location, get_weather_for_location


# =============================================================================
# Logger Setup
# =============================================================================
logger = get_logger_for_file(__file__)


# =============================================================================
# MLflow Tracking Setup
# Keep tracing/bootstrap in graph.py so loading the compiled graph fails fast
# when runtime dependencies are missing. Package __init__ files stay lazy and
# side-effect free so imports of configuration/state/tools do not accidentally
# start Databricks auth or graph compilation.
configure_databricks_tracing()
# =============================================================================


# =============================================================================
# Setup Tools and Model
# =============================================================================
# Define the tools that the agent can use
tools = [get_user_location, get_weather_for_location, get_current_time]


# =============================================================================
# Populate State
# =============================================================================
def populate_state(state: WeatherStateInput) -> WeatherState:
    """Populate the state with the input.

    Args:
        state: WeatherStateInput

    Returns:
        WeatherState
    """
    logger.info(f"Populating state with user message: '{state.user_message}'")
    return WeatherState(
        messages=[SystemMessage(content=state.user_message)],
        tool_call_count=0,
    )


# =============================================================================
# Node 1: Agent - Calls LLM with tools
# =============================================================================
def agent_node(
    state: WeatherState,
    config: RunnableConfig,
    runtime: Runtime[WeatherAssistantGraphAgentConfiguration],
) -> dict:
    """Agent node that calls the LLM with tools bound.

    The LLM will decide whether to call tools or respond directly.
    If it decides to call tools, it will return tool_calls in its response.

    This node also enforces the max_tool_calls limit by tracking the total
    number of individual tool calls made and replacing tool calls with a
    graceful message when the limit is reached.

    Args:
        state: Current WeatherState containing messages and tool_call_count
        config: RunnableConfig containing runtime configuration
        runtime: Runtime context with agent configuration

    Returns:
        dict: Updated state with the agent's response message and updated tool_call_count
    """
    logger.info("Agent node called - invoking LLM with tools")

    # Get configuration and create model with tools
    agent_configuration: WeatherAssistantGraphAgentConfiguration = (
        WeatherAssistantGraphAgentConfiguration.model_validate(runtime.context)
    )
    max_tool_calls = agent_configuration.max_tool_calls
    # WeatherAssistantGraphAgentConfiguration extends TemplateProjectRunnableConfiguration
    model_with_tools = get_model_with_tools(agent_configuration, tools)  # type: ignore[bad-specialization]

    # Create system message for the agent
    system_message: SystemMessage = SystemMessage(content=WEATHER_ASSISTANT_PROMPT)

    # Invoke the model with system message and conversation history
    logger.debug(f"Invoking model with {len(state.messages)} messages in state")
    response = model_with_tools.invoke([system_message, *state.messages], config)

    # Check if response has tool calls and if we would exceed the limit
    current_count = state.tool_call_count
    num_new_tool_calls = (
        len(response.tool_calls)
        if hasattr(response, "tool_calls") and response.tool_calls
        else 0
    )
    new_count = current_count + num_new_tool_calls

    logger.info(
        f"Agent response: {num_new_tool_calls} tool calls requested (total: {new_count}/{max_tool_calls})"
    )

    # If adding these tool calls would exceed the limit, replace with graceful message
    if num_new_tool_calls > 0 and new_count > max_tool_calls:
        logger.warning(
            f"Tool call limit exceeded: {new_count} > {max_tool_calls}. Returning graceful message."
        )
        response = AIMessage(
            content=TOOL_CALL_LIMIT_EXCEEDED_PROMPT.format(
                max_tool_calls=max_tool_calls
            )
        )
        # Don't increment the counter since we're not actually making these tool calls
        return {"messages": [response], "tool_call_count": current_count}

    # If manual trace in needed for some variable use like below
    manual_trace.invoke(
        {
            "traces": {
                "tool_calls_made": num_new_tool_calls,
                "total_tool_calls": new_count,
            }
        }
    )

    # Return the response message with updated counter
    return {"messages": [response], "tool_call_count": new_count}


# =============================================================================
# Node 2: Tools - Executes tool calls
# =============================================================================
# Create the tool node using LangGraph's ToolNode
# This will automatically execute any tool calls from the agent
tool_node = ToolNode(tools)


# =============================================================================
# Node 3: Final Output
# =============================================================================
def final_output(state: WeatherState) -> WeatherStateOutput:
    """Final output node that returns the weather information to the user.

    Args:
        state: WeatherState
    """
    content = state.messages[-1].content
    # Ensure content is a string (it should always be for AIMessage responses)
    weather_info = content if isinstance(content, str) else str(content)
    logger.info(
        f"Final output node called - returning result to user (length: {len(weather_info)} chars)"
    )
    return WeatherStateOutput(weather_information=weather_info)


# =============================================================================
# Conditional Edge: Should Continue?
# =============================================================================
def should_continue(state: WeatherState) -> Literal["tools", "end"]:
    """Determine whether to continue to tools or end.

    This function checks if the last message has tool calls.
    If yes, route to tools. If no, end the conversation.

    Args:
        state: Current WeatherState

    Returns:
        str: "tools" if tool calls exist, "end" otherwise
    """
    messages = state.messages
    last_message = messages[-1]

    # Check if the last message has tool calls
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        num_tool_calls = len(last_message.tool_calls)
        logger.info(f"Routing decision: 'tools' - {num_tool_calls} tool(s) to execute")
        return "tools"

    # Otherwise, end the conversation
    logger.info("Routing decision: 'end' - no tool calls, completing conversation")
    return "end"


# =============================================================================
# Workflow Construction and Compilation
# =============================================================================
# Initialize the state graph
workflow = StateGraph(
    state_schema=WeatherState,
    context_schema=WeatherAssistantGraphAgentConfiguration,
    input_schema=WeatherStateInput,
    output_schema=WeatherStateOutput,
)

# Add nodes
workflow.add_node("populate_state", populate_state)
workflow.add_node("agent", agent_node, retry_policy=LLM_RETRY_POLICIES)  # type: ignore[arg-type]
workflow.add_node("tools", tool_node, retry_policy=DATABRICKS_RETRY_POLICIES)
workflow.add_node("final_output", final_output)

# Set up workflow edges
# Start -> Populate State
workflow.add_edge(START, "populate_state")

# Populate State -> Agent
workflow.add_edge("populate_state", "agent")

# Agent -> Conditional (tools or end)
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        "end": "final_output",
    },
)

# Tools -> Agent (loop back for next iteration)
workflow.add_edge("tools", "agent")

# Final Output -> End
workflow.add_edge("final_output", END)

# Compile the workflow graph
graph = workflow.compile()
graph.name = "Weather Graph"
