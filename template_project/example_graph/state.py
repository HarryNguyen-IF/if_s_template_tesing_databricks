"""State definitions for the Weather Graph.

This module uses LangGraph's built-in MessagesState for message handling.
The agent will use tool calls to get location and weather information.
"""

from typing import Annotated

from langchain_core.messages import AnyMessage
from langgraph.graph import add_messages
from pydantic import BaseModel, Field


# =============================================================================
# Main State - Uses MessagesState pattern
# =============================================================================
class WeatherStateInput(BaseModel):
    """Input for the Weather Graph.

    This input is used to pass the user's message to the graph.
    """

    user_message: str = Field(
        description="The user's message to the graph.",
        default="What's the weather at my location today?",
    )


class WeatherStateOutput(BaseModel):
    """Output for the Weather Graph.

    This output is used to return the weather information to the user.
    """

    weather_information: str = Field(
        description="The weather information for the user's location."
    )


class WeatherState(BaseModel):
    """Main state for the Weather Graph.

    This state follows the MessagesState pattern from LangGraph,
    where messages are the primary way to track conversation and tool usage.
    """

    # Messages for conversation history and tool calls
    messages: Annotated[list[AnyMessage], add_messages] = Field(
        default_factory=list, description="Conversation messages and tool results"
    )

    # Counter for tracking the number of individual tool calls made
    tool_call_count: int = Field(
        default=0,
        description="Total number of individual tool calls made during execution",
    )
