"""Unit test fixtures for template_project.

This module provides mock fixtures for isolated unit testing without
external dependencies. The TESTING environment variable (set in root conftest.py)
ensures that all API calls return fake credentials automatically.
"""

from typing import Any
from unittest.mock import AsyncMock, Mock

import pytest


@pytest.fixture
def mock_runtime() -> Mock:
    """Provide a mock Runtime object for testing.

    Note: With TESTING=true set in root conftest, any real configuration
    objects will automatically use fake credentials from langgraph_utils.
    The context provides a minimal valid configuration that can be validated.

    Returns:
        Mock: Mock Runtime with minimal configuration context
    """
    from template_project.example_graph.configuration import (
        WeatherAssistantGraphAgentConfiguration,
    )

    runtime = Mock()
    runtime.context = WeatherAssistantGraphAgentConfiguration()
    return runtime


@pytest.fixture
def mock_config() -> dict[str, Any]:
    """Provide a mock configuration dictionary.

    Returns:
        dict: Configuration dictionary for testing
    """
    return {
        "configurable": {
            "model": "gpt-5-mini",
            "temperature": 0.7,
        }
    }


@pytest.fixture
def mock_messages() -> list[dict[str, str]]:
    """Provide sample mock messages for testing.

    Returns:
        list: List of message dictionaries
    """
    return [
        {"role": "user", "content": "What's the weather in San Francisco?"},
        {"role": "assistant", "content": "Let me check that for you."},
    ]


@pytest.fixture
def mock_state() -> dict[str, Any]:
    """Provide a mock graph state for testing.

    Returns:
        dict: State dictionary with messages
    """
    return {
        "messages": [
            {"role": "user", "content": "What's the weather in San Francisco?"}
        ]
    }


@pytest.fixture
def mock_llm_response() -> Mock:
    """Provide a mock LLM response.

    Returns:
        Mock: Mock response with tool_calls
    """
    response = Mock()
    response.content = "I'll check the weather for you."
    response.tool_calls = [
        {
            "name": "get_weather",
            "args": {"location": "San Francisco"},
            "id": "call_123",
        }
    ]
    return response


@pytest.fixture
def mock_llm_no_tools() -> Mock:
    """Provide a mock LLM response without tool calls.

    Returns:
        Mock: Mock response without tool_calls
    """
    response = Mock()
    response.content = "The weather is sunny."
    response.tool_calls = []
    return response


@pytest.fixture
def mock_tool_node() -> AsyncMock:
    """Provide a mock tool node for testing.

    Returns:
        AsyncMock: Mock async function for tool execution
    """
    async_mock = AsyncMock()
    async_mock.return_value = {
        "messages": [
            {
                "role": "tool",
                "content": "Weather data: 72°F, sunny",
                "tool_call_id": "call_123",
            }
        ]
    }
    return async_mock
