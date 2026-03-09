"""Unit tests for example_graph node functions.

This module tests the agent_node and should_continue functions in isolation
using mocked dependencies.
"""

from typing import Any
from unittest.mock import Mock, patch

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from template_project.example_graph.graph import agent_node, should_continue
from template_project.example_graph.state import WeatherState


# Mark all tests in this module as unit tests
pytestmark = pytest.mark.unit


class TestAgentNode:
    """Test cases for the agent_node function."""

    @patch("template_project.example_graph.graph.get_model_with_tools")
    def test_agent_node_returns_message(
        self,
        mock_get_model: Mock,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that agent_node returns a message in the expected format.

        Args:
            mock_get_model: Mock for get_model_with_tools function
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        mock_model = Mock()
        mock_response = AIMessage(content="I'll check the weather for you.")
        mock_model.invoke.return_value = mock_response
        mock_get_model.return_value = mock_model

        state = WeatherState(messages=[HumanMessage(content="What's the weather?")])

        # Act
        result = agent_node(state, mock_config, mock_runtime)

        # Assert
        assert "messages" in result
        assert len(result["messages"]) == 1
        assert result["messages"][0] == mock_response
        mock_model.invoke.assert_called_once()

    @patch("template_project.example_graph.graph.get_model_with_tools")
    def test_agent_node_includes_system_message(
        self,
        mock_get_model: Mock,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that agent_node includes system message in LLM call.

        Args:
            mock_get_model: Mock for get_model_with_tools function
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        mock_model = Mock()
        mock_response = AIMessage(content="Response")
        mock_model.invoke.return_value = mock_response
        mock_get_model.return_value = mock_model

        state = WeatherState(messages=[HumanMessage(content="What's the weather?")])

        # Act
        agent_node(state, mock_config, mock_runtime)

        # Assert
        call_args = mock_model.invoke.call_args[0][0]
        assert len(call_args) == 2  # system message + user message
        assert "weather assistant" in call_args[0].content.lower()

    @patch("template_project.example_graph.graph.get_model_with_tools")
    def test_agent_node_with_tool_calls(
        self,
        mock_get_model: Mock,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that agent_node handles responses with tool calls.

        Args:
            mock_get_model: Mock for get_model_with_tools function
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        mock_model = Mock()
        mock_response = AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "get_user_location",
                    "args": {},
                    "id": "call_123",
                }
            ],
        )
        mock_model.invoke.return_value = mock_response
        mock_get_model.return_value = mock_model

        state = WeatherState(messages=[HumanMessage(content="What's the weather?")])

        # Act
        result = agent_node(state, mock_config, mock_runtime)

        # Assert
        assert "messages" in result
        assert len(result["messages"][0].tool_calls) == 1
        assert result["messages"][0].tool_calls[0]["name"] == "get_user_location"

    @patch("template_project.example_graph.graph.get_model_with_tools")
    def test_agent_node_preserves_conversation_history(
        self,
        mock_get_model: Mock,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that agent_node passes full conversation history to LLM.

        Args:
            mock_get_model: Mock for get_model_with_tools function
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        mock_model = Mock()
        mock_response = AIMessage(content="Response")
        mock_model.invoke.return_value = mock_response
        mock_get_model.return_value = mock_model

        state = WeatherState(
            messages=[
                HumanMessage(content="First message"),
                AIMessage(content="First response"),
                HumanMessage(content="Second message"),
            ]
        )

        # Act
        agent_node(state, mock_config, mock_runtime)

        # Assert
        call_args = mock_model.invoke.call_args[0][0]
        # Should have system message + 3 conversation messages
        assert len(call_args) == 4


class TestShouldContinue:
    """Test cases for the should_continue function."""

    def test_should_continue_with_tool_calls(self) -> None:
        """Test that should_continue returns 'tools' when tool calls exist."""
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
                            "id": "call_123",
                        }
                    ],
                ),
            ]
        )

        # Act
        result = should_continue(state)

        # Assert
        assert result == "tools"

    def test_should_continue_without_tool_calls(self) -> None:
        """Test that should_continue returns 'end' when no tool calls exist."""
        # Arrange
        state = WeatherState(
            messages=[
                HumanMessage(content="What's the weather?"),
                AIMessage(content="The weather is sunny!"),
            ]
        )

        # Act
        result = should_continue(state)

        # Assert
        assert result == "end"

    def test_should_continue_with_empty_tool_calls(self) -> None:
        """Test that should_continue returns 'end' with empty tool_calls list."""
        # Arrange
        state = WeatherState(
            messages=[
                HumanMessage(content="What's the weather?"),
                AIMessage(content="The weather is sunny!", tool_calls=[]),
            ]
        )

        # Act
        result = should_continue(state)

        # Assert
        assert result == "end"

    def test_should_continue_with_human_message_last(self) -> None:
        """Test that should_continue handles HumanMessage as last message."""
        # Arrange
        state = WeatherState(
            messages=[
                HumanMessage(content="What's the weather?"),
            ]
        )

        # Act
        result = should_continue(state)

        # Assert
        # HumanMessage doesn't have tool_calls attribute
        assert result == "end"


class TestAgentNodeToolCallLimit:
    """Test cases for the agent_node max_tool_calls limit enforcement."""

    @patch("template_project.example_graph.graph.get_model_with_tools")
    def test_agent_node_increments_tool_call_count(
        self,
        mock_get_model: Mock,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that agent_node increments tool_call_count correctly.

        Args:
            mock_get_model: Mock for get_model_with_tools function
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        mock_model = Mock()
        mock_response = AIMessage(
            content="",
            tool_calls=[
                {"name": "get_user_location", "args": {}, "id": "call_1"},
                {
                    "name": "get_weather_for_location",
                    "args": {"location": "SF"},
                    "id": "call_2",
                },
            ],
        )
        mock_model.invoke.return_value = mock_response
        mock_get_model.return_value = mock_model

        state = WeatherState(
            messages=[HumanMessage(content="What's the weather?")],
            tool_call_count=0,
        )

        # Act
        result = agent_node(state, mock_config, mock_runtime)

        # Assert
        assert "tool_call_count" in result
        assert result["tool_call_count"] == 2  # Two tool calls

    @patch("template_project.example_graph.graph.get_model_with_tools")
    def test_agent_node_maintains_existing_count(
        self,
        mock_get_model: Mock,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that agent_node adds to existing tool_call_count.

        Args:
            mock_get_model: Mock for get_model_with_tools function
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        mock_model = Mock()
        mock_response = AIMessage(
            content="",
            tool_calls=[
                {"name": "get_current_time", "args": {}, "id": "call_3"},
            ],
        )
        mock_model.invoke.return_value = mock_response
        mock_get_model.return_value = mock_model

        state = WeatherState(
            messages=[HumanMessage(content="What time is it?")],
            tool_call_count=2,  # Already made 2 tool calls
        )

        # Act
        result = agent_node(state, mock_config, mock_runtime)

        # Assert
        assert result["tool_call_count"] == 3  # 2 + 1 = 3

    @patch("template_project.example_graph.graph.get_model_with_tools")
    def test_agent_node_enforces_max_tool_calls_limit(
        self,
        mock_get_model: Mock,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that agent_node enforces max_tool_calls limit.

        Args:
            mock_get_model: Mock for get_model_with_tools function
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        mock_model = Mock()
        mock_response = AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "get_weather_for_location",
                    "args": {"location": "LA"},
                    "id": "call_4",
                },
            ],
        )
        mock_model.invoke.return_value = mock_response
        mock_get_model.return_value = mock_model

        state = WeatherState(
            messages=[HumanMessage(content="What's the weather in LA?")],
            tool_call_count=3,  # Already at max (default is 3)
        )

        # Act
        result = agent_node(state, mock_config, mock_runtime)

        # Assert
        assert "tool_call_count" in result
        assert result["tool_call_count"] == 3  # Should not increment
        assert "messages" in result
        response_message = result["messages"][0]
        assert isinstance(response_message, AIMessage)
        assert "maximum limit" in response_message.content.lower()
        assert (
            not hasattr(response_message, "tool_calls")
            or not response_message.tool_calls
        )

    @patch("template_project.example_graph.graph.get_model_with_tools")
    def test_agent_node_allows_tool_calls_under_limit(
        self,
        mock_get_model: Mock,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that agent_node allows tool calls when under limit.

        Args:
            mock_get_model: Mock for get_model_with_tools function
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        mock_model = Mock()
        mock_response = AIMessage(
            content="",
            tool_calls=[
                {"name": "get_user_location", "args": {}, "id": "call_5"},
            ],
        )
        mock_model.invoke.return_value = mock_response
        mock_get_model.return_value = mock_model

        state = WeatherState(
            messages=[HumanMessage(content="Where am I?")],
            tool_call_count=2,  # Under limit of 3
        )

        # Act
        result = agent_node(state, mock_config, mock_runtime)

        # Assert
        assert result["tool_call_count"] == 3
        assert "messages" in result
        response_message = result["messages"][0]
        assert hasattr(response_message, "tool_calls") and response_message.tool_calls
        assert len(response_message.tool_calls) == 1

    @patch("template_project.example_graph.graph.get_model_with_tools")
    def test_agent_node_no_tool_calls_doesnt_change_count(
        self,
        mock_get_model: Mock,
        mock_runtime: Mock,
        mock_config: dict[str, Any],
    ) -> None:
        """Test that agent_node doesn't change count when no tool calls.

        Args:
            mock_get_model: Mock for get_model_with_tools function
            mock_runtime: Mock Runtime fixture
            mock_config: Mock configuration fixture
        """
        # Arrange
        mock_model = Mock()
        mock_response = AIMessage(content="The weather is sunny!")
        mock_model.invoke.return_value = mock_response
        mock_get_model.return_value = mock_model

        state = WeatherState(
            messages=[HumanMessage(content="What's the weather?")],
            tool_call_count=1,
        )

        # Act
        result = agent_node(state, mock_config, mock_runtime)

        # Assert
        assert result["tool_call_count"] == 1  # Unchanged
