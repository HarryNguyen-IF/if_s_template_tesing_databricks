"""State definitions for the Databricks Assistant Graph."""

from typing import Annotated

from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages
from pydantic import BaseModel, Field


class DatabricksStateInput(BaseModel):
    """Input for the Databricks Assistant Graph.

    Pass the new human message(s) for each turn. With a checkpointer and
    thread_id, the add_messages reducer automatically appends to the existing
    conversation history, enabling multi-turn chat.

    Example (single turn):
        {"messages": [HumanMessage("show me sales by region")]}
    """

    messages: Annotated[list[AnyMessage], add_messages] = Field(
        description="New message(s) to add to the conversation."
    )


class DatabricksStateOutput(BaseModel):
    """Output for the Databricks Assistant Graph.

    Returns the full message history so callers can track the conversation.
    The latest assistant response is always messages[-1].
    """

    messages: list[AnyMessage] = Field(
        description="Full conversation history including the latest assistant response."
    )


class DatabricksState(BaseModel):
    """Main state for the Databricks Assistant Graph."""

    messages: Annotated[list[AnyMessage], add_messages] = Field(
        default_factory=list, description="Conversation messages and tool results"
    )

    tool_call_count: int = Field(
        default=0,
        description="Total number of individual tool calls made during execution",
    )
