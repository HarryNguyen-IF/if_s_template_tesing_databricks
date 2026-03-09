"""Unit tests for the get_current_time tool.

These tests verify the get_current_time tool function works correctly
with mocked Databricks utility functions.
"""

from unittest.mock import AsyncMock, patch

import pytest

from template_project.example_graph.tools.get_current_time_tool import get_current_time


@pytest.mark.unit
class TestGetCurrentTime:
    """Test suite for get_current_time tool."""

    @patch(
        "template_project.example_graph.tools.get_current_time_tool.execute_sql_query",
        new_callable=AsyncMock,
    )
    async def test_get_current_time_returns_string(
        self, mock_execute_sql: AsyncMock
    ) -> None:
        """Test get_current_time returns a string."""
        mock_execute_sql.return_value = [{"current_time": "2024-01-15 10:30:00"}]

        result = await get_current_time.ainvoke({})

        assert isinstance(result, str)

    @patch(
        "template_project.example_graph.tools.get_current_time_tool.execute_sql_query",
        new_callable=AsyncMock,
    )
    async def test_get_current_time_success(self, mock_execute_sql: AsyncMock) -> None:
        """Test get_current_time returns formatted timestamp on success."""
        mock_execute_sql.return_value = [{"current_time": "2024-01-15 10:30:00"}]

        result = await get_current_time.ainvoke({})

        # Verify the SQL query was executed
        mock_execute_sql.assert_called_once_with(
            "SELECT current_timestamp() as current_time"
        )

        # Verify the result format
        assert result == "The current time from Databricks is: 2024-01-15 10:30:00"

    @patch(
        "template_project.example_graph.tools.get_current_time_tool.execute_sql_query",
        new_callable=AsyncMock,
    )
    async def test_get_current_time_handles_empty_results(
        self, mock_execute_sql: AsyncMock
    ) -> None:
        """Test get_current_time handles empty results gracefully."""
        mock_execute_sql.return_value = []

        result = await get_current_time.ainvoke({})

        assert "Error retrieving current time from Databricks" in result

    @patch(
        "template_project.example_graph.tools.get_current_time_tool.execute_sql_query",
        new_callable=AsyncMock,
    )
    async def test_get_current_time_handles_missing_column(
        self, mock_execute_sql: AsyncMock
    ) -> None:
        """Test get_current_time handles missing current_time column."""
        mock_execute_sql.return_value = [{"wrong_column": "2024-01-15 10:30:00"}]

        result = await get_current_time.ainvoke({})

        assert "Error retrieving current time from Databricks" in result

    @patch(
        "template_project.example_graph.tools.get_current_time_tool.execute_sql_query",
        new_callable=AsyncMock,
    )
    async def test_get_current_time_handles_exception(
        self, mock_execute_sql: AsyncMock
    ) -> None:
        """Test get_current_time handles exceptions from execute_sql_query."""
        mock_execute_sql.side_effect = ValueError("Connection failed")

        result = await get_current_time.ainvoke({})

        assert (
            result == "Error retrieving current time from Databricks: Connection failed"
        )

    def test_get_current_time_tool_metadata(self) -> None:
        """Test get_current_time tool has correct metadata."""
        assert get_current_time.name == "get_current_time"
        assert get_current_time.description is not None
        assert "timestamp" in get_current_time.description.lower()
        assert "databricks" in get_current_time.description.lower()

    def test_get_current_time_tool_schema(self) -> None:
        """Test get_current_time tool has correct schema (no required args)."""
        schema = (
            get_current_time.args_schema.schema()
            if get_current_time.args_schema
            else {}
        )

        # Tool should have no required arguments
        assert schema.get("required", []) == [] or "required" not in schema

    @patch(
        "template_project.example_graph.tools.get_current_time_tool.execute_sql_query",
        new_callable=AsyncMock,
    )
    async def test_get_current_time_with_different_timestamp_formats(
        self, mock_execute_sql: AsyncMock
    ) -> None:
        """Test get_current_time handles various timestamp formats."""
        test_timestamps = [
            "2024-01-15T10:30:00Z",
            "2024-01-15 10:30:00.123456",
            "2024-12-31 23:59:59",
        ]

        for timestamp in test_timestamps:
            mock_execute_sql.return_value = [{"current_time": timestamp}]

            result = await get_current_time.ainvoke({})

            assert f"The current time from Databricks is: {timestamp}" == result
            mock_execute_sql.reset_mock()
