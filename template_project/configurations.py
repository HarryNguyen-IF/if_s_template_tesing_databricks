"""Configuration classes and enums for the Template Project.

This module defines configuration classes and enumerations for Azure OpenAI
model settings, including API versions, regions, providers, and reasoning levels.
"""

from enum import Enum

from pydantic import BaseModel, Field


class ApiVersionEnum(str, Enum):
    """Azure OpenAI API version options."""

    v2025_04_01_preview = "2025-04-01-preview"
    v2025_01_01_preview = "2025-01-01-preview"
    v2024_05_01_preview = "2024-05-01-preview"


class RegionEnum(str, Enum):
    """Azure deployment region options."""

    default = "default"
    eastus2 = "eastus2"


class ModelProviderEnum(str, Enum):
    """Model provider options for Azure services."""

    azure_openai = "azure_openai"
    azure_ai = "azure_ai"


class ReasoningEffortEnum(str, Enum):
    """Reasoning effort level options for model inference."""

    minimal = "minimal"
    low = "low"
    medium = "medium"
    high = "high"


class BaseAgentConfiguration(BaseModel):
    """Base configuration for all agents.

    This configuration includes common model provider settings and parameters
    that are shared across all agent types.
    """

    # Required parameters for the chat model
    region: RegionEnum = Field(
        default=RegionEnum.eastus2,
        description="The region for the chat model. options: [default, eastus2]",
    )
    deployment_name: str = Field(
        default="gpt-5-mini", description="The deployment name for the chat model."
    )
    model_provider: ModelProviderEnum = Field(
        default=ModelProviderEnum.azure_openai,
        description="The model provider for the chat model.",
    )
    api_version: ApiVersionEnum = Field(
        default=ApiVersionEnum.v2025_04_01_preview,
        description="The API version for the chat model.",
    )
    # Optional parameters for the chat model
    temperature: float | None = Field(
        default=None, description="The temperature setting for the chat model."
    )
    max_tokens: int | None = Field(
        default=None, description="The maximum number of tokens for the model response."
    )
    reasoning_effort: ReasoningEffortEnum | None = Field(
        default=ReasoningEffortEnum.low,
        description="The reasoning effort setting for the chat model.",
    )


class TemplateProjectRunnableConfiguration(BaseModel):
    """RunnableConfiguration for the Template Project."""

    # GPT-5-Mini (low)
    tool_agent: BaseAgentConfiguration = Field(
        default_factory=lambda: BaseAgentConfiguration(
            region=RegionEnum.eastus2,
            deployment_name="gpt-5-mini",
            model_provider=ModelProviderEnum.azure_openai,
            api_version=ApiVersionEnum.v2025_04_01_preview,
            temperature=None,
            max_tokens=None,
            reasoning_effort=ReasoningEffortEnum.low,
        ),
        description="Configuration for the tool agent.",
    )
    # GPT-5-Nano (minimal)
    response_agent: BaseAgentConfiguration = Field(
        default_factory=lambda: BaseAgentConfiguration(
            region=RegionEnum.eastus2,
            deployment_name="gpt-5-nano",
            model_provider=ModelProviderEnum.azure_openai,
            api_version=ApiVersionEnum.v2025_04_01_preview,
            temperature=None,
            max_tokens=None,
            reasoning_effort=ReasoningEffortEnum.minimal,
        ),
        description="Configuration for the response agent.",
    )
    # GPT-5-Mini (high)
    main_agent: BaseAgentConfiguration = Field(
        default_factory=lambda: BaseAgentConfiguration(
            region=RegionEnum.eastus2,
            deployment_name="gpt-5-mini",
            model_provider=ModelProviderEnum.azure_openai,
            api_version=ApiVersionEnum.v2025_04_01_preview,
            temperature=None,
            max_tokens=None,
            reasoning_effort=ReasoningEffortEnum.medium,
        ),
        description="Configuration for the main agent.",
    )
    # GPT-5-Mini (high)
    planning_agent: BaseAgentConfiguration = Field(
        default_factory=lambda: BaseAgentConfiguration(
            region=RegionEnum.eastus2,
            deployment_name="gpt-5-mini",
            model_provider=ModelProviderEnum.azure_openai,
            api_version=ApiVersionEnum.v2025_04_01_preview,
            temperature=None,
            max_tokens=None,
            reasoning_effort=ReasoningEffortEnum.high,
        ),
        description="Configuration for the planning agent.",
    )
