"""Integration tests for LangGraph utility functions.

These tests verify langgraph_utils functions work correctly with actual
Azure OpenAI connections (not mocked).
"""

import os

import pytest
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from pydantic import BaseModel, SecretStr

from template_project.configurations import (
    BaseAgentConfiguration,
    ReasoningEffortEnum,
    TemplateProjectRunnableConfiguration,
)
from template_project.utils import (
    _get_azure_credentials_from_region,
    get_model,
    get_model_with_structured_output,
    get_model_with_tools,
    load_chat_model,
)


# Check if Azure OpenAI credentials are available
AZURE_CREDENTIALS_AVAILABLE = all(
    [
        os.getenv("AZURE_OPENAI_ENDPOINT"),
        os.getenv("AZURE_OPENAI_API_KEY"),
    ]
)

# Skip all tests in this module if Azure credentials are not available
pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not AZURE_CREDENTIALS_AVAILABLE,
        reason="Azure OpenAI credentials not available. Set AZURE_OPENAI_ENDPOINT "
        "and AZURE_OPENAI_API_KEY environment variables.",
    ),
]


@pytest.mark.integration
class TestGetAzureCredentialsFromRegion:
    """Integration tests for _get_azure_credentials_from_region."""

    def test_get_azure_credentials_default_region(self) -> None:
        """Test _get_azure_credentials_from_region returns credentials for default region."""
        endpoint, api_key = _get_azure_credentials_from_region("default")

        assert isinstance(endpoint, str)
        assert isinstance(api_key, str)
        assert len(endpoint) > 0
        assert len(api_key) > 0
        # Should be a valid Azure endpoint URL
        assert "azure" in endpoint.lower() or "http" in endpoint.lower()

    def test_get_azure_credentials_eastus2_region(self) -> None:
        """Test _get_azure_credentials_from_region for eastus2 region if available."""
        # Skip if eastus2 credentials not available
        if not os.getenv("AZURE_OPENAI_EASTUS2_ENDPOINT") or not os.getenv(
            "AZURE_OPENAI_EASTUS2_KEY"
        ):
            pytest.skip("AZURE_OPENAI_EASTUS2 credentials not available")

        endpoint, api_key = _get_azure_credentials_from_region("eastus2")

        assert isinstance(endpoint, str)
        assert isinstance(api_key, str)
        assert len(endpoint) > 0
        assert len(api_key) > 0

    def test_get_azure_credentials_invalid_region_raises_error(self) -> None:
        """Test _get_azure_credentials_from_region raises error for invalid region."""
        with pytest.raises(ValueError, match="not supported"):
            _get_azure_credentials_from_region("invalid_region")


@pytest.mark.integration
class TestLoadChatModel:
    """Integration tests for load_chat_model."""

    def test_load_chat_model_azure_openai(self) -> None:
        """Test load_chat_model loads an Azure OpenAI model successfully."""
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        api_key = os.getenv("AZURE_OPENAI_API_KEY")

        model = load_chat_model(
            model_name="gpt-5-mini",
            model_provider="azure_openai",
            azure_openai_endpoint=endpoint,
            azure_openai_api_key=SecretStr(api_key),
            api_version="2025-01-01-preview",
            temperature=0.7,
        )

        assert isinstance(model, BaseChatModel)
        # Verify the model can be invoked
        response = model.invoke(
            [HumanMessage(content="Say 'test' if you can read this")]
        )
        assert response is not None
        assert hasattr(response, "content")

    def test_load_chat_model_with_temperature(self) -> None:
        """Test load_chat_model respects temperature parameter."""
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        api_key = os.getenv("AZURE_OPENAI_API_KEY")

        model = load_chat_model(
            model_name="gpt-5-mini",
            model_provider="azure_openai",
            azure_openai_endpoint=endpoint,
            azure_openai_api_key=SecretStr(api_key),
            api_version="2025-01-01-preview",
            temperature=0.0,
        )

        assert isinstance(model, BaseChatModel)

    def test_load_chat_model_invalid_provider_raises_error(self) -> None:
        """Test load_chat_model raises error for unsupported provider."""
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        api_key = os.getenv("AZURE_OPENAI_API_KEY")

        with pytest.raises(ValueError, match="Unsupported model provider"):
            load_chat_model(
                model_name="gpt-5-mini",
                model_provider="invalid_provider",
                azure_openai_endpoint=endpoint,
                azure_openai_api_key=SecretStr(api_key),
            )


@pytest.mark.integration
class TestGetModel:
    """Integration tests for get_model."""

    def test_get_model_with_base_configuration(self) -> None:
        """Test get_model loads model with BaseAgentConfiguration."""
        config = BaseAgentConfiguration(
            deployment_name="gpt-5-mini",
            model_provider="azure_openai",
            region="default",
            api_version="2025-01-01-preview",
            temperature=0.7,
            max_tokens=100,
            reasoning_effort=ReasoningEffortEnum.minimal,
        )

        model = get_model(config)

        assert isinstance(model, BaseChatModel)
        # Verify the model can be invoked
        response = model.invoke([HumanMessage(content="Say 'hello'")])
        assert response is not None

    def test_get_model_respects_temperature(self) -> None:
        """Test get_model creates model with specified temperature."""
        config = BaseAgentConfiguration(
            deployment_name="gpt-5-mini",
            model_provider="azure_openai",
            region="default",
            api_version="2025-01-01-preview",
            temperature=0.0,
        )

        model = get_model(config)

        assert isinstance(model, BaseChatModel)

    def test_get_model_with_max_tokens(self) -> None:
        """Test get_model respects max_tokens parameter."""
        config = BaseAgentConfiguration(
            deployment_name="gpt-5-mini",
            model_provider="azure_openai",
            region="default",
            api_version="2025-01-01-preview",
            max_tokens=50,
        )

        model = get_model(config)

        assert isinstance(model, BaseChatModel)


@pytest.mark.integration
class TestGetModelWithTools:
    """Integration tests for get_model_with_tools."""

    def test_get_model_with_tools_binds_tools(self) -> None:
        """Test get_model_with_tools successfully binds tools to model."""

        # Create a simple test tool
        @tool
        def test_tool(input: str) -> str:
            """A test tool."""
            return f"processed: {input}"

        config = TemplateProjectRunnableConfiguration(
            tool_agent=BaseAgentConfiguration(
                deployment_name="gpt-5-mini",
                model_provider="azure_openai",
                region="default",
                api_version="2025-01-01-preview",
            )
        )

        model_with_tools = get_model_with_tools(config, [test_tool])

        # Verify we got a runnable
        assert model_with_tools is not None
        assert hasattr(model_with_tools, "invoke")

    def test_get_model_with_tools_can_invoke(self) -> None:
        """Test model with tools can be invoked successfully."""

        @tool
        def get_weather(location: str) -> str:
            """Get weather for a location."""
            return f"Weather in {location}: Sunny"

        config = TemplateProjectRunnableConfiguration(
            tool_agent=BaseAgentConfiguration(
                deployment_name="gpt-5-mini",
                model_provider="azure_openai",
                region="default",
                api_version="2025-01-01-preview",
                reasoning_effort=ReasoningEffortEnum.minimal,
            )
        )

        model_with_tools = get_model_with_tools(config, [get_weather])

        # Test invocation
        response = model_with_tools.invoke([HumanMessage(content="Hello")])
        assert response is not None

    def test_get_model_with_multiple_tools(self) -> None:
        """Test get_model_with_tools handles multiple tools."""

        @tool
        def tool1(input: str) -> str:
            """First tool."""
            return f"tool1: {input}"

        @tool
        def tool2(input: str) -> str:
            """Second tool."""
            return f"tool2: {input}"

        @tool
        def tool3(input: str) -> str:
            """Third tool."""
            return f"tool3: {input}"

        config = TemplateProjectRunnableConfiguration(
            tool_agent=BaseAgentConfiguration(
                deployment_name="gpt-5-mini",
                model_provider="azure_openai",
                region="default",
                api_version="2025-01-01-preview",
            )
        )

        model_with_tools = get_model_with_tools(config, [tool1, tool2, tool3])

        assert model_with_tools is not None


@pytest.mark.integration
class TestGetModelWithStructuredOutput:
    """Integration tests for get_model_with_structured_output."""

    def test_get_model_with_structured_output_simple_schema(self) -> None:
        """Test get_model_with_structured_output with simple Pydantic schema."""

        class SimpleOutput(BaseModel):
            """Simple output schema."""

            message: str
            count: int

        config = TemplateProjectRunnableConfiguration(
            response_agent=BaseAgentConfiguration(
                deployment_name="gpt-5-mini",
                model_provider="azure_openai",
                region="default",
                api_version="2025-01-01-preview",
            )
        )

        model = get_model_with_structured_output(config, SimpleOutput)

        assert model is not None
        assert hasattr(model, "invoke")

    def test_get_model_with_structured_output_can_invoke(self) -> None:
        """Test structured output model can be invoked and returns correct type."""

        class Response(BaseModel):
            """Response schema."""

            answer: str

        config = TemplateProjectRunnableConfiguration(
            response_agent=BaseAgentConfiguration(
                deployment_name="gpt-5-mini",
                model_provider="azure_openai",
                region="default",
                api_version="2025-01-01-preview",
                reasoning_effort=ReasoningEffortEnum.minimal,
            )
        )

        model = get_model_with_structured_output(config, Response)

        # Invoke with a simple prompt
        result = model.invoke([HumanMessage(content="Say hello in JSON format")])

        # Result should be a Response instance or dict
        assert result is not None
        # Check if it's either a BaseModel instance or a dict
        assert isinstance(result, (BaseModel, dict))

    def test_get_model_with_structured_output_complex_schema(self) -> None:
        """Test get_model_with_structured_output with nested schema."""

        class NestedData(BaseModel):
            """Nested data."""

            value: str

        class ComplexOutput(BaseModel):
            """Complex output schema."""

            title: str
            data: NestedData
            items: list[str]

        config = TemplateProjectRunnableConfiguration(
            response_agent=BaseAgentConfiguration(
                deployment_name="gpt-5-mini",
                model_provider="azure_openai",
                region="default",
                api_version="2025-01-01-preview",
            )
        )

        model = get_model_with_structured_output(config, ComplexOutput)

        assert model is not None
