"""Integration test fixtures for template_project.

This module provides fixtures for integration testing with real dependencies
like LangChain models and tools, using real API credentials from .env file.
TESTING is NOT set to true for integration tests, so real credentials are used.
"""

from typing import Any
from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import MemorySaver


@pytest.fixture
def mock_runtime() -> Mock:
    """Provide a mock Runtime object for integration testing.

    Note: TESTING is false for integration tests, so real credentials
    from .env will be used when get_model is called.

    Returns:
        Mock: Basic mock Runtime with empty context
    """
    runtime = Mock()
    runtime.context = {}
    return runtime


@pytest.fixture
def mock_config() -> dict[str, Any]:
    """Provide a configuration dictionary for integration testing.

    Returns:
        dict: Configuration dictionary with thread_id
    """
    return {
        "configurable": {
            "thread_id": "test-thread-123",
        }
    }


@pytest.fixture
def integration_memory_store() -> MemorySaver:
    """Provide a MemorySaver for integration testing.

    Returns:
        MemorySaver: In-memory checkpoint saver for testing
    """
    return MemorySaver()


@pytest.fixture
def sample_messages() -> list[HumanMessage | AIMessage]:
    """Provide sample LangChain messages for testing.

    Returns:
        list: List of LangChain message objects
    """
    return [
        HumanMessage(content="What's the weather in San Francisco?"),
        AIMessage(content="Let me check that for you."),
    ]


@pytest.fixture
def sample_state() -> dict[str, Any]:
    """Provide a sample graph state with LangChain messages.

    Returns:
        dict: State dictionary with messages
    """
    return {"messages": [HumanMessage(content="What's the weather in San Francisco?")]}


@pytest.fixture
def mock_tool_response() -> dict[str, Any]:
    """Provide a mock tool response for integration testing.

    Returns:
        dict: Mock response from a tool execution
    """
    return {
        "location": "San Francisco",
        "temperature": 72,
        "condition": "sunny",
        "humidity": 65,
    }
