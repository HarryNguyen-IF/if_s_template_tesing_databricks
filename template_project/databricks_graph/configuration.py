"""Configuration for the Databricks Assistant Graph."""

from pydantic import Field

from ..configurations import TemplateProjectRunnableConfiguration


class DatabricksAssistantConfiguration(TemplateProjectRunnableConfiguration):
    """Configuration for the Databricks assistant graph.

    Extends the base configuration with Databricks-specific settings.
    """

    max_tool_calls: int = Field(
        default=20,
        description=(
            "Maximum number of individual tool calls allowed per run. "
            "Set higher than the weather graph to allow multi-step data exploration."
        ),
    )
