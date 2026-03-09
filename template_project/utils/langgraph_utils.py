"""Utility functions for loading and configuring LangGraph models.

This module provides helper functions for loading chat models from Azure OpenAI
and Azure AI, binding tools, and configuring structured outputs.
"""

import os
from typing import Any

from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import HttpResponseError

# Import Databricks SDK errors for retry policies
from databricks.sdk.errors.platform import (
    Cancelled,
    DeadlineExceeded,
    InternalError,
    RequestLimitExceeded,
    ResourceExhausted,
    TemporarilyUnavailable,
    TooManyRequests,
)
from databricks.sdk.errors.sdk import OperationTimeout
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel, LanguageModelInput
from langchain_core.messages import BaseMessage
from langchain_core.runnables import Runnable
from langchain_core.tools import BaseTool
from langgraph.types import RetryPolicy
from openai import (
    APIConnectionError,
    APITimeoutError,
    BadRequestError,
    LengthFinishReasonError,
    RateLimitError,
)
from pydantic import BaseModel, SecretStr

from ..configurations import (
    BaseAgentConfiguration,
    TemplateProjectRunnableConfiguration,
)
from .exceptions import EmptyResponseError, PydanticValidationError


# =============================================================================
#  Model Loading and Configuration
# =============================================================================


def _get_azure_credentials_from_region(
    region: str,
) -> tuple[str, str]:
    """Get Azure AI endpoint and API key based on region.

    Args:
        region: The region to get credentials for ('default' or 'eastus2')

    Returns:
        tuple[str, str]: Tuple of (endpoint, api_key)

    Raises:
        ValueError: If required environment variables are not set or region is not supported
    """
    # Skip environment variable population during testing
    if os.getenv("TESTING", "false") == "true":
        return "test_endpoint", "test_key"

    if region == "default":
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        if not endpoint or not api_key:
            raise ValueError(
                "Environment variables for 'default' region are not set. Ensure AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY are set."
            )
    elif region == "eastus2":
        endpoint = os.getenv("AZURE_OPENAI_EASTUS2_ENDPOINT")
        api_key = os.getenv("AZURE_OPENAI_EASTUS2_KEY")
        if not endpoint or not api_key:
            raise ValueError(
                "Environment variables for 'eastus2' region are not set. Ensure AZURE_OPENAI_EASTUS2_ENDPOINT and AZURE_OPENAI_EASTUS2_KEY are set."
            )
    else:
        raise ValueError(
            f"Region '{region}' not supported. Supported regions are: default, eastus2."
        )

    return endpoint, api_key


def load_chat_model(
    model_name: str,
    model_provider: str,
    azure_openai_endpoint: str,
    azure_openai_api_key: SecretStr,
    **kwargs,
) -> BaseChatModel:
    """Loads and returns a chat model instance given the model name.

    This function abstracts away the details of instantiating a chat model,
    making it easier to switch models or configure parameters in one place.

    Args:
        model_name: The name of the chat model to load
        model_provider: The provider of the model (azure_openai or azure_ai)
        azure_openai_endpoint: The Azure AI endpoint URL
        azure_openai_api_key: The Azure AI API key
        **kwargs: Additional keyword arguments to pass to the model constructor

    Returns:
        BaseChatModel: An instance of a chat model

    Raises:
        ValueError: If the model provider is not supported
    """
    model: BaseChatModel
    match model_provider:
        case "azure_openai":
            model = init_chat_model(
                model=model_name,
                model_provider="azure_openai",
                # Use the Azure OpenAI endpoint and API key
                azure_endpoint=azure_openai_endpoint,
                api_key=azure_openai_api_key,
                # Pass additional parameters like temperature, reasoning_effort, max_tokens, etc.
                **kwargs,
            )
            return model
        case "azure_ai":
            model = init_chat_model(
                model=model_name,
                model_provider="azure_ai",
                # Use the Azure AI endpoint and API key
                endpoint=azure_openai_endpoint.rstrip("/") + "/models",
                credential=AzureKeyCredential(azure_openai_api_key.get_secret_value()),
                # Pass additional parameters like temperature, reasoning_effort, max_tokens, etc.
                **kwargs,
            )
            return model
        case _:
            raise ValueError(
                f"Unsupported model provider: {model_provider}. Supported providers are: azure_openai, azure_ai."
            )


def get_model(
    configuration: BaseAgentConfiguration,
) -> BaseChatModel:
    """Returns a chat model instance based on the provided configuration.

    Args:
        configuration: The agent configuration containing model settings

    Returns:
        BaseChatModel: A configured chat model instance
    """
    # Prepare the keyword arguments for the model initialization
    kwargs = {
        "reasoning_effort": configuration.reasoning_effort,
        "temperature": configuration.temperature,
        "max_tokens": configuration.max_tokens,
    }
    # Remove any keys where the value is None
    kwargs = {k: v for k, v in kwargs.items() if v is not None}

    # Get Azure credentials based on region
    AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY = _get_azure_credentials_from_region(
        configuration.region
    )

    return load_chat_model(
        model_name=configuration.deployment_name,
        model_provider=configuration.model_provider,
        azure_openai_endpoint=AZURE_OPENAI_ENDPOINT,
        azure_openai_api_key=SecretStr(AZURE_OPENAI_API_KEY),
        api_version=configuration.api_version,
        **kwargs,
    )


def get_model_with_tools[ConfigT: TemplateProjectRunnableConfiguration](
    configuration: ConfigT,
    tools: list[BaseTool],
) -> Runnable[LanguageModelInput, BaseMessage]:
    """Returns a chat model with tools bound.

    Args:
        configuration: The runnable configuration (or subclass) for the tool agent
        tools: List of tools to bind to the model

    Returns:
        Runnable[LanguageModelInput, BaseMessage]: A chat model with tools bound
    """
    return get_model(configuration.tool_agent).bind_tools(tools)


def get_model_with_structured_output[ConfigT: TemplateProjectRunnableConfiguration](
    validation_configuration: ConfigT,
    output_schema: Any,
) -> Runnable[LanguageModelInput, dict[Any, Any] | BaseModel]:
    """Returns a chat model with structured output.

    Args:
        validation_configuration: The runnable configuration (or subclass) for the response agent
        output_schema: The output schema for structured output

    Returns:
        Runnable[LanguageModelInput, Dict[Any, Any] | BaseModel]: A chat model with structured output
    """
    return get_model(validation_configuration.response_agent).with_structured_output(
        output_schema, strict=True
    )


# =============================================================================
#  RetryPolicy Definitions for LangGraph
# =============================================================================


# Individual retry policies for different error types
LENGTH_ERROR_RETRY_POLICY = RetryPolicy(
    retry_on=LengthFinishReasonError,
    max_attempts=100,
    initial_interval=5.0,
    backoff_factor=1.0,
    max_interval=5.0,
)

RATE_LIMIT_RETRY_POLICY = RetryPolicy(
    retry_on=RateLimitError,
    max_attempts=10,
    initial_interval=5.0,
    backoff_factor=2.0,
    max_interval=60.0,
)

BAD_REQUEST_RETRY_POLICY = RetryPolicy(
    retry_on=BadRequestError,
    max_attempts=3,
    initial_interval=10.0,
    backoff_factor=1.0,
    max_interval=10.0,
)

HTTP_RESPONSE_RETRY_POLICY = RetryPolicy(
    retry_on=HttpResponseError,
    max_attempts=3,
    initial_interval=5.0,
    backoff_factor=2.0,
    max_interval=20.0,
)

TIMEOUT_RETRY_POLICY = RetryPolicy(
    retry_on=APITimeoutError,
    max_attempts=3,
    initial_interval=5.0,
    backoff_factor=2.0,
    max_interval=20.0,
)

API_CONNECTION_RETRY_POLICY = RetryPolicy(
    retry_on=APIConnectionError,
    max_attempts=5,
    initial_interval=15.0,
    backoff_factor=2.0,
    max_interval=120.0,
)

PYDANTIC_VALIDATION_RETRY_POLICY = RetryPolicy(
    retry_on=PydanticValidationError,
    max_attempts=3,
    initial_interval=5.0,
    backoff_factor=2.0,
    max_interval=20.0,
)

EMPTY_RESPONSE_RETRY_POLICY = RetryPolicy(
    retry_on=EmptyResponseError,
    max_attempts=5,
    initial_interval=3.0,
    backoff_factor=1.5,
    max_interval=15.0,
)

# Databricks-specific retry policies for API errors
DATABRICKS_RATE_LIMIT_RETRY_POLICY = RetryPolicy(
    retry_on=(TooManyRequests, RequestLimitExceeded),
    max_attempts=5,
    initial_interval=10.0,
    backoff_factor=2.0,
    max_interval=120.0,
)

DATABRICKS_SERVER_ERROR_RETRY_POLICY = RetryPolicy(
    retry_on=(InternalError, TemporarilyUnavailable),
    max_attempts=3,
    initial_interval=5.0,
    backoff_factor=2.0,
    max_interval=60.0,
)

DATABRICKS_TIMEOUT_RETRY_POLICY = RetryPolicy(
    retry_on=(DeadlineExceeded, OperationTimeout),
    max_attempts=3,
    initial_interval=5.0,
    backoff_factor=2.0,
    max_interval=30.0,
)

DATABRICKS_CONNECTION_RETRY_POLICY = RetryPolicy(
    retry_on=(ConnectionError, TimeoutError),
    max_attempts=5,
    initial_interval=15.0,
    backoff_factor=2.0,
    max_interval=120.0,
)

DATABRICKS_RESOURCE_RETRY_POLICY = RetryPolicy(
    retry_on=(ResourceExhausted, Cancelled),
    max_attempts=2,
    initial_interval=10.0,
    backoff_factor=2.0,
    max_interval=60.0,
)

# Sequence of Databricks retry policies
DATABRICKS_RETRY_POLICIES = [
    DATABRICKS_RATE_LIMIT_RETRY_POLICY,
    DATABRICKS_SERVER_ERROR_RETRY_POLICY,
    DATABRICKS_TIMEOUT_RETRY_POLICY,
    DATABRICKS_CONNECTION_RETRY_POLICY,
    DATABRICKS_RESOURCE_RETRY_POLICY,
]

# Sequence of all LLM retry policies
LLM_RETRY_POLICIES = [
    LENGTH_ERROR_RETRY_POLICY,
    RATE_LIMIT_RETRY_POLICY,
    BAD_REQUEST_RETRY_POLICY,
    HTTP_RESPONSE_RETRY_POLICY,
    TIMEOUT_RETRY_POLICY,
    API_CONNECTION_RETRY_POLICY,
    PYDANTIC_VALIDATION_RETRY_POLICY,
    EMPTY_RESPONSE_RETRY_POLICY,
]
