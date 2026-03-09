"""Integration tests for Databricks utility functions.

These tests verify databricks_utils functions work correctly with actual
Databricks connections (not mocked).
"""

import os

import pytest

from template_project.utils import execute_sql_query, get_databricks_client


# Check if Databricks credentials are available
DATABRICKS_CREDENTIALS_AVAILABLE = all(
    [
        os.getenv("DATABRICKS_HOST"),
        os.getenv("DATABRICKS_CLIENT_ID"),
        os.getenv("DATABRICKS_CLIENT_SECRET"),
        os.getenv("DATABRICKS_WAREHOUSE_ID"),
    ]
)

# Skip all tests in this module if Databricks credentials are not available
pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not DATABRICKS_CREDENTIALS_AVAILABLE,
        reason="Databricks credentials not available. Set DATABRICKS_HOST, DATABRICKS_CLIENT_ID, "
        "DATABRICKS_CLIENT_SECRET, and DATABRICKS_WAREHOUSE_ID environment variables.",
    ),
]


@pytest.mark.integration
class TestGetDatabricksClientIntegration:
    """Integration tests for get_databricks_client with real Databricks connection."""

    def test_get_databricks_client_returns_client(self) -> None:
        """Test get_databricks_client returns a WorkspaceClient instance."""
        client = get_databricks_client()

        # Verify we got a client object
        assert client is not None
        assert hasattr(client, "statement_execution")

    def test_get_databricks_client_can_authenticate(self) -> None:
        """Test that the client can authenticate with Databricks."""
        client = get_databricks_client()

        # Try to access a property that requires authentication
        # If authentication fails, this will raise an exception
        assert client.statement_execution is not None


@pytest.mark.integration
class TestExecuteSqlQueryIntegration:
    """Integration tests for execute_sql_query with real Databricks warehouse."""

    async def test_execute_sql_query_simple_select(self) -> None:
        """Test execute_sql_query with a simple SELECT statement."""
        query = "SELECT 1 as test_value"
        results = await execute_sql_query(query)

        assert isinstance(results, list)
        assert len(results) == 1
        assert "test_value" in results[0]
        assert results[0]["test_value"] == "1"

    async def test_execute_sql_query_current_timestamp(self) -> None:
        """Test execute_sql_query retrieves current timestamp."""
        query = "SELECT current_timestamp() as current_time"
        results = await execute_sql_query(query)

        assert isinstance(results, list)
        assert len(results) == 1
        assert "current_time" in results[0]
        # Verify we got a timestamp string (format varies)
        assert isinstance(results[0]["current_time"], str)
        assert len(results[0]["current_time"]) > 0

    async def test_execute_sql_query_multiple_columns(self) -> None:
        """Test execute_sql_query with multiple columns."""
        query = "SELECT 1 as col1, 'test' as col2, true as col3"
        results = await execute_sql_query(query)

        assert isinstance(results, list)
        assert len(results) == 1
        assert "col1" in results[0]
        assert "col2" in results[0]
        assert "col3" in results[0]
        assert results[0]["col1"] == "1"
        assert results[0]["col2"] == "test"
        assert results[0]["col3"] in [True, "true", "True"]

    async def test_execute_sql_query_multiple_rows(self) -> None:
        """Test execute_sql_query with query returning multiple rows."""
        query = """
        SELECT * FROM (
            SELECT 1 as id, 'first' as name
            UNION ALL
            SELECT 2 as id, 'second' as name
            UNION ALL
            SELECT 3 as id, 'third' as name
        )
        """
        results = await execute_sql_query(query)

        assert isinstance(results, list)
        assert len(results) == 3
        # Check first row
        assert results[0]["id"] == "1"
        assert results[0]["name"] == "first"
        # Check last row
        assert results[2]["id"] == "3"
        assert results[2]["name"] == "third"

    async def test_execute_sql_query_with_math_operations(self) -> None:
        """Test execute_sql_query with mathematical operations."""
        query = "SELECT 2 + 2 as addition, 10 * 5 as multiplication"
        results = await execute_sql_query(query)

        assert isinstance(results, list)
        assert len(results) == 1
        assert "addition" in results[0]
        assert "multiplication" in results[0]
        assert results[0]["addition"] == "4"
        assert results[0]["multiplication"] == "50"

    async def test_execute_sql_query_with_string_functions(self) -> None:
        """Test execute_sql_query with string functions."""
        query = "SELECT upper('hello') as upper_text, lower('WORLD') as lower_text"
        results = await execute_sql_query(query)

        assert isinstance(results, list)
        assert len(results) == 1
        assert results[0]["upper_text"] == "HELLO"
        assert results[0]["lower_text"] == "world"

    async def test_execute_sql_query_empty_result(self) -> None:
        """Test execute_sql_query with query that returns no rows."""
        query = "SELECT * FROM (SELECT 1 as id) WHERE id = 999"
        results = await execute_sql_query(query)

        assert isinstance(results, list)
        assert len(results) == 0

    async def test_execute_sql_query_with_null_values(self) -> None:
        """Test execute_sql_query handles NULL values correctly."""
        query = "SELECT NULL as null_col, 'value' as non_null_col"
        results = await execute_sql_query(query)

        assert isinstance(results, list)
        assert len(results) == 1
        assert "null_col" in results[0]
        assert "non_null_col" in results[0]
        # NULL should be represented as None or null string
        assert results[0]["null_col"] in [None, "null", "NULL", ""]
        assert results[0]["non_null_col"] == "value"

    async def test_execute_sql_query_consecutive_calls(self) -> None:
        """Test multiple consecutive SQL queries execute successfully."""
        query1 = "SELECT 1 as first_query"
        query2 = "SELECT 2 as second_query"
        query3 = "SELECT 3 as third_query"

        results1 = await execute_sql_query(query1)
        results2 = await execute_sql_query(query2)
        results3 = await execute_sql_query(query3)

        assert results1[0]["first_query"] == "1"
        assert results2[0]["second_query"] == "2"
        assert results3[0]["third_query"] == "3"

    async def test_execute_sql_query_with_invalid_sql_raises_error(self) -> None:
        """Test execute_sql_query raises error for invalid SQL."""
        query = "SELECT * FROM nonexistent_table_that_does_not_exist"

        with pytest.raises(RuntimeError, match="Query execution failed"):
            await execute_sql_query(query)
