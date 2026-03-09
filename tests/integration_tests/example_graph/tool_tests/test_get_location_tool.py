"""Integration tests for get_user_location tool.

This module tests the get_user_location tool with real LangChain tool invocation.
"""

import pytest
from langchain_core.tools import BaseTool

from template_project.example_graph.tools.get_location_tool import get_user_location


# Mark all tests in this module as integration tests
pytestmark = pytest.mark.integration


class TestGetUserLocationIntegration:
    """Integration test cases for the get_user_location tool."""

    def test_tool_is_langchain_tool(self) -> None:
        """Test that get_user_location is a proper LangChain tool."""
        # Assert
        assert isinstance(get_user_location, BaseTool)

    def test_tool_invocation_with_empty_input(self) -> None:
        """Test tool can be invoked with empty input dictionary."""
        # Act
        result = get_user_location.invoke({})

        # Assert
        assert isinstance(result, str)
        assert len(result) > 0

    def test_tool_invocation_returns_consistent_result(self) -> None:
        """Test that tool returns consistent results across invocations."""
        # Act
        result1 = get_user_location.invoke({})
        result2 = get_user_location.invoke({})

        # Assert
        assert result1 == result2

    def test_tool_schema_structure(self) -> None:
        """Test that tool has proper schema structure."""
        # Assert
        assert hasattr(get_user_location, "args_schema")
        assert hasattr(get_user_location, "name")
        assert hasattr(get_user_location, "description")

    def test_tool_name_is_snake_case(self) -> None:
        """Test that tool name follows naming conventions."""
        # Assert
        assert get_user_location.name == "get_user_location"
        assert "_" in get_user_location.name
        assert get_user_location.name.islower()

    def test_tool_can_be_used_in_tool_list(self) -> None:
        """Test that tool can be included in a list of tools."""
        # Act
        tools = [get_user_location]

        # Assert
        assert len(tools) == 1
        assert tools[0].name == "get_user_location"

    def test_tool_returns_valid_location_format(self) -> None:
        """Test that tool returns location in a valid format for downstream use."""
        # Act
        result = get_user_location.invoke({})

        # Assert
        # Location should be parseable
        assert isinstance(result, str)
        parts = result.split(",")
        assert len(parts) >= 2  # At least city, state/country
        assert all(part.strip() for part in parts)  # No empty parts
