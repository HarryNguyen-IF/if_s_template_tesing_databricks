"""E2E test fixtures for template_project.

This module provides fixtures for end-to-end testing of complete graphs
with real LangChain/LangGraph components and real API credentials from .env.
TESTING is NOT set to true for E2E tests, so real credentials are used.
"""

from typing import Any

import pytest
from langgraph.checkpoint.memory import MemorySaver


@pytest.fixture
def e2e_config() -> dict[str, Any]:
    """Provide configuration for E2E testing.

    Note: TESTING is false for E2E tests, so real credentials from .env
    will be loaded when the graph executes.

    Returns:
        dict: Configuration dictionary with thread_id
    """
    return {
        "configurable": {
            "thread_id": "e2e-test-thread",
        }
    }


@pytest.fixture
def e2e_memory() -> MemorySaver:
    """Provide a MemorySaver for E2E testing.

    Returns:
        MemorySaver: In-memory checkpoint saver
    """
    return MemorySaver()


@pytest.fixture
def e2e_input_state() -> dict[str, Any]:
    """Provide initial input state for E2E tests.

    Returns:
        dict: Initial state with user message
    """
    return {
        "messages": [
            {"role": "user", "content": "What's the weather in San Francisco?"}
        ]
    }
