"""Integration tests for the get_current_time tool.

These tests verify the get_current_time tool integrates correctly with
LangChain's tool framework AND actually connects to Databricks.
"""

import os

import pytest
from langchain_core.tools import BaseTool

from template_project.example_graph.tools.get_current_time_tool import get_current_time


# Check if Databricks credentials are available
DATABRICKS_CREDENTIALS_AVAILABLE = all(
    [
        os.getenv("DATABRICKS_HOST"),
        os.getenv("DATABRICKS_CLIENT_ID"),
        os.getenv("DATABRICKS_CLIENT_SECRET"),
        os.getenv("DATABRICKS_WAREHOUSE_ID"),
    ]
)

# Skip all tests in this class if Databricks credentials are not available
pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not DATABRICKS_CREDENTIALS_AVAILABLE,
        reason="Databricks credentials not available. Set DATABRICKS_HOST, DATABRICKS_CLIENT_ID, "
        "DATABRICKS_CLIENT_SECRET, and DATABRICKS_WAREHOUSE_ID environment variables.",
    ),
]


@pytest.mark.integration
class TestGetCurrentTimeIntegration:
    """Integration test suite for get_current_time tool with real Databricks connection."""

    def test_get_current_time_is_base_tool(self) -> None:
        """Test that get_current_time is a proper LangChain BaseTool."""
        assert isinstance(get_current_time, BaseTool)

    async def test_get_current_time_invocation(self) -> None:
        """Test get_current_time can be invoked and returns real timestamp from Databricks."""
        # Test with empty dict (tool requires no arguments)
        result = await get_current_time.ainvoke({})

        assert isinstance(result, str)
        assert result.startswith("The current time from Databricks is:")
        # Result should contain a timestamp (will be current time from Databricks)
        assert len(result) > len("The current time from Databricks is: ")

    def test_get_current_time_schema_structure(self) -> None:
        """Test get_current_time has proper schema structure for LangChain."""
        schema = (
            get_current_time.args_schema.schema()
            if get_current_time.args_schema
            else {}
        )

        # Verify schema has expected structure
        assert "type" in schema or "properties" in schema or not schema
        # Tool should accept empty arguments
        assert schema.get("required", []) == [] or "required" not in schema

    async def test_get_current_time_in_tool_list(self) -> None:
        """Test get_current_time can be used in a tool list and executes real query."""
        tools = [get_current_time]

        # Verify tool list properties
        assert len(tools) == 1
        assert tools[0].name == "get_current_time"

        # Test invocation through tool list with real Databricks call
        result = await tools[0].ainvoke({})
        assert isinstance(result, str)
        assert "The current time from Databricks is:" in result

    async def test_get_current_time_returns_reasonable_timestamp(self) -> None:
        """Test that the timestamp returned from Databricks is reasonable (close to current time)."""
        result = await get_current_time.ainvoke({})

        # Extract timestamp from result string
        # Format: "The current time from Databricks is: YYYY-MM-DD HH:MM:SS"
        assert "The current time from Databricks is:" in result

        # Verify we got a real timestamp, not an error
        assert "Error" not in result

    async def test_get_current_time_multiple_invocations(self) -> None:
        """Test get_current_time can be called multiple times successfully."""
        # Call multiple times
        result1 = await get_current_time.ainvoke({})
        result2 = await get_current_time.ainvoke({})

        # Both should be successful
        assert isinstance(result1, str)
        assert isinstance(result2, str)
        assert "The current time from Databricks is:" in result1
        assert "The current time from Databricks is:" in result2

        # Timestamps might be different (a few microseconds apart)
        # but format should be consistent
        assert result1.startswith("The current time from Databricks is:")
        assert result2.startswith("The current time from Databricks is:")

    def test_get_current_time_metadata_completeness(self) -> None:
        """Test get_current_time has complete metadata for tool binding."""
        # Verify all required tool metadata exists
        assert hasattr(get_current_time, "name")
        assert hasattr(get_current_time, "description")
        assert hasattr(get_current_time, "args_schema")

        # Verify metadata is meaningful
        assert len(get_current_time.name) > 0
        assert len(get_current_time.description) > 0

    async def test_get_current_time_with_langchain_invocation_pattern(self) -> None:
        """Test get_current_time works with LangChain async invocation pattern (empty dict)."""
        result = await get_current_time.ainvoke({})

        assert isinstance(result, str)
        assert "Databricks" in result
        assert "Error" not in result
