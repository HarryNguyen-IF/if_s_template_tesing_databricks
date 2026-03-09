"""Configuration classes for the Weather Assistant Graph.

This module defines configuration classes specific to the weather assistant,
extending the base TemplateProjectRunnableConfiguration with graph-specific settings.
"""

from pydantic import Field

# Import the base AgentConfiguration
from ..configurations import TemplateProjectRunnableConfiguration


class WeatherAssistantGraphAgentConfiguration(TemplateProjectRunnableConfiguration):
    """Configuration for the weather assistant graph agents.

    This configuration extends the base configuration with weather assistant-specific
    settings.
    """

    max_tool_calls: int = Field(
        default=3,
        description="Maximum number of individual tool calls allowed during execution.",
    )
