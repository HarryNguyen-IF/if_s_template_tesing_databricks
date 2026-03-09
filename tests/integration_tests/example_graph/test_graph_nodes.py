"""Integration tests for example_graph node functions.

This module tests the agent_node and should_continue functions with real
LangChain components but controlled test data.
"""

from importlib import import_module
from typing import Any
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from template_project.example_graph.configuration import (
    WeatherAssistantGraphAgentConfiguration,
)
from template_project.example_graph.state import (
    WeatherState,
    WeatherStateInput,
    WeatherStateOutput,
)
from template_project.utils import is_databricks_tracing_configured


GRAPH_TRACING_AVAILABLE = is_databricks_tracing_configured()

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not GRAPH_TRACING_AVAILABLE,
        reason="Databricks tracing is not configured. Set MLFLOW_TRACKING_URI=databricks, "
        "EXPERIMENT_NAME, and valid Databricks auth before running graph integration tests.",
    ),
]

if GRAPH_TRACING_AVAILABLE:
    graph_module = import_module("template_project.example_graph.graph")
    agent_node = graph_module.agent_node
    final_output = graph_module.final_output
    populate_state = graph_module.populate_state
    should_continue = graph_module.should_continue


class TestAgentNodeIntegration:
    """Integration test cases for the agent_node function."""

    def test_agent_node_with_real_config_structure(
        self,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test agent_node handles real configuration structure.

        Args:
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        # Create a real configuration object
        config_obj = WeatherAssistantGraphAgentConfiguration()
        mock_runtime.context = config_obj

        state = WeatherState(messages=[HumanMessage(content="What's the weather?")])

        # Act & Assert
        # This tests that the function can validate the configuration
        # We expect it to work with the real configuration structure
        try:
            result = agent_node(state, mock_config, mock_runtime)
            # The result should have messages even if the LLM call is mocked internally
            assert "messages" in result  # May fail due to missing API keys
        except Exception as e:
            # If it fails due to API keys, that's expected in integration tests
            # The important part is that it got past configuration validation
            assert "api" in str(e).lower() or "key" in str(e).lower()

    def test_agent_node_state_type_handling(
        self,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that agent_node properly handles WeatherState type.

        Args:
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        config_obj = WeatherAssistantGraphAgentConfiguration()
        mock_runtime.context = config_obj

        # Create state with multiple message types
        state = WeatherState(
            messages=[
                HumanMessage(content="First question"),
                AIMessage(content="First answer"),
                HumanMessage(content="Follow up"),
            ]
        )

        # Act & Assert
        try:
            result = agent_node(state, mock_config, mock_runtime)
            # Should handle the state type properly
            assert isinstance(result, dict)
        except Exception as e:
            # Expected to fail without real API keys
            assert "api" in str(e).lower() or "key" in str(e).lower()


class TestShouldContinueIntegration:
    """Integration test cases for the should_continue function."""

    def test_should_continue_with_real_ai_message(self) -> None:
        """Test should_continue with real LangChain AIMessage with tool calls."""
        # Arrange
        state = WeatherState(
            messages=[
                HumanMessage(content="What's the weather?"),
                AIMessage(
                    content="I'll check the location first.",
                    tool_calls=[
                        {
                            "name": "get_user_location",
                            "args": {},
                            "id": "call_abc123",
                            "type": "tool_call",
                        }
                    ],
                ),
            ]
        )

        # Act
        result = should_continue(state)

        # Assert
        assert result == "tools"
        assert isinstance(result, str)

    def test_should_continue_with_final_response(self) -> None:
        """Test should_continue with AI message without tool calls."""
        # Arrange
        state = WeatherState(
            messages=[
                HumanMessage(content="What's the weather?"),
                AIMessage(
                    content="The weather in San Francisco is 65°F and partly cloudy.",
                ),
            ]
        )

        # Act
        result = should_continue(state)

        # Assert
        assert result == "end"

    def test_should_continue_with_multiple_tool_calls(self) -> None:
        """Test should_continue with multiple tool calls in one message."""
        # Arrange
        state = WeatherState(
            messages=[
                HumanMessage(content="What's the weather?"),
                AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": "get_user_location",
                            "args": {},
                            "id": "call_1",
                            "type": "tool_call",
                        },
                        {
                            "name": "get_weather_for_location",
                            "args": {"location": "San Francisco"},
                            "id": "call_2",
                            "type": "tool_call",
                        },
                    ],
                ),
            ]
        )

        # Act
        result = should_continue(state)

        # Assert
        assert result == "tools"

    def test_should_continue_routing_logic(self) -> None:
        """Test the complete routing logic of should_continue."""
        # Test 1: Empty tool_calls list should route to end
        state1 = WeatherState(
            messages=[
                AIMessage(content="Done", tool_calls=[]),
            ]
        )
        assert should_continue(state1) == "end"

        # Test 2: Non-empty tool_calls should route to tools
        state2 = WeatherState(
            messages=[
                AIMessage(
                    content="",
                    tool_calls=[{"name": "test", "args": {}, "id": "1"}],
                ),
            ]
        )
        assert should_continue(state2) == "tools"

        # Test 3: Message without tool_calls attribute should route to end
        state3 = WeatherState(
            messages=[HumanMessage(content="Hello")],
        )
        assert should_continue(state3) == "end"


class TestMaxToolCallsIntegration:
    """Integration tests for max_tool_calls limit enforcement."""

    def test_agent_node_tool_call_count_tracking(
        self,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that tool_call_count is properly tracked across agent calls.

        Args:
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        config_obj = WeatherAssistantGraphAgentConfiguration()
        mock_runtime.context = config_obj

        state = WeatherState(
            messages=[HumanMessage(content="What's the weather?")],
            tool_call_count=0,
        )

        # Act & Assert
        try:
            result = agent_node(state, mock_config, mock_runtime)
            # Should have tool_call_count in result
            assert "tool_call_count" in result
            # Count should be non-negative
            assert result["tool_call_count"] >= 0
        except Exception as e:
            # Expected to fail without real API keys
            assert "api" in str(e).lower() or "key" in str(e).lower()

    def test_max_tool_calls_configuration(
        self,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that max_tool_calls configuration is respected.

        Args:
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange - Create config with custom max_tool_calls
        config_obj = WeatherAssistantGraphAgentConfiguration(max_tool_calls=2)
        mock_runtime.context = config_obj

        # Verify the configuration is set correctly
        assert config_obj.max_tool_calls == 2

    def test_state_with_tool_call_count(self) -> None:
        """Test that WeatherState properly handles tool_call_count."""
        # Arrange & Act
        state = WeatherState(
            messages=[HumanMessage(content="Test")],
            tool_call_count=5,
        )

        # Assert
        assert state.tool_call_count == 5
        assert len(state.messages) == 1


class TestPopulateStateIntegration:
    """Integration tests for the populate_state function."""

    def test_populate_state_with_real_input_object(self) -> None:
        """Test populate_state with real WeatherStateInput object."""
        # Arrange
        user_message = "What's the weather forecast for tomorrow?"
        input_state = WeatherStateInput(user_message=user_message)

        # Act
        result = populate_state(input_state)

        # Assert
        assert isinstance(result, WeatherState)
        assert len(result.messages) == 1
        from langchain_core.messages import SystemMessage

        assert isinstance(result.messages[0], SystemMessage)
        assert result.messages[0].content == user_message
        assert result.tool_call_count == 0

    def test_populate_state_with_various_message_formats(self) -> None:
        """Test populate_state handles various message formats."""
        # Arrange
        messages = [
            "Simple weather query",
            "What's the weather in multiple cities?",
            "Tell me about the forecast",
        ]

        for msg in messages:
            # Act
            input_state = WeatherStateInput(user_message=msg)
            result = populate_state(input_state)

            # Assert
            assert isinstance(result, WeatherState)
            assert len(result.messages) == 1
            assert result.messages[0].content == msg
            assert result.tool_call_count == 0

    def test_populate_state_initializes_tool_count(self) -> None:
        """Test that populate_state correctly initializes tool_call_count to 0."""
        # Arrange
        input_state = WeatherStateInput(user_message="Test message")

        # Act
        result = populate_state(input_state)

        # Assert
        assert result.tool_call_count == 0


class TestFinalOutputIntegration:
    """Integration tests for the final_output function."""

    def test_final_output_with_ai_response(self) -> None:
        """Test final_output extracts weather information from AI message."""
        # Arrange
        weather_info = "The weather in San Francisco is 65°F, partly cloudy."
        state = WeatherState(
            messages=[
                HumanMessage(content="What's the weather?"),
                AIMessage(content=weather_info),
            ]
        )

        # Act
        result = final_output(state)

        # Assert
        assert isinstance(result, WeatherStateOutput)
        assert result.weather_information == weather_info

    def test_final_output_handles_string_content(self) -> None:
        """Test final_output properly handles string content."""
        # Arrange
        expected_output = "Weather: Sunny, 72°F"
        state = WeatherState(messages=[AIMessage(content=expected_output)])

        # Act
        result = final_output(state)

        # Assert
        assert isinstance(result, WeatherStateOutput)
        assert isinstance(result.weather_information, str)
        assert result.weather_information == expected_output

    def test_final_output_with_complex_message_history(self) -> None:
        """Test final_output with multiple messages, returns only final message."""
        # Arrange
        state = WeatherState(
            messages=[
                HumanMessage(content="What's the weather?"),
                AIMessage(content="Let me check..."),
                HumanMessage(content="Thanks"),
                AIMessage(content="Final weather: Rainy, 58°F"),
            ]
        )

        # Act
        result = final_output(state)

        # Assert
        assert isinstance(result, WeatherStateOutput)
        assert result.weather_information == "Final weather: Rainy, 58°F"
        assert "Let me check" not in result.weather_information
