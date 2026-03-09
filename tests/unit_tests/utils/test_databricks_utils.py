"""Unit tests for Databricks utility functions."""

from unittest.mock import Mock, patch

import pytest
from databricks.sdk.service.sql import StatementState

from template_project.utils import (
    execute_sql_query,
    get_databricks_client,
    is_databricks_auth_configured,
)


@pytest.mark.unit
class TestGetDatabricksClient:
    """Test suite for get_databricks_client function."""

    @patch.dict("os.environ", {}, clear=True)
    @patch("template_project.utils.databricks_utils.WorkspaceClient")
    def test_get_databricks_client_uses_local_auth(
        self, mock_workspace_client: Mock
    ) -> None:
        """Test local development defaults to Databricks unified auth."""
        mock_client = Mock()
        mock_workspace_client.return_value = mock_client

        result = get_databricks_client(profile_name="foundry-dev")

        mock_workspace_client.assert_called_once_with(profile="foundry-dev")
        assert result == mock_client

    @patch.dict(
        "os.environ",
        {
            "DATABRICKS_CONFIG_PROFILE": "foundry-dev",
        },
        clear=True,
    )
    @patch("template_project.utils.databricks_utils.WorkspaceClient")
    def test_get_databricks_client_uses_named_profile_from_env(
        self, mock_workspace_client: Mock
    ) -> None:
        """Test local development uses the configured named Databricks profile."""
        mock_client = Mock()
        mock_workspace_client.return_value = mock_client

        result = get_databricks_client()

        mock_workspace_client.assert_called_once_with(profile="foundry-dev")
        assert result == mock_client

    @patch.dict(
        "os.environ",
        {
            "DATABRICKS_HOST": "https://test.databricks.com",
            "DATABRICKS_CLIENT_ID": "test-client-id",
            "DATABRICKS_CLIENT_SECRET": "test-secret",
        },
        clear=True,
    )
    @patch("template_project.utils.databricks_utils.WorkspaceClient")
    def test_get_databricks_client_uses_service_principal(
        self, mock_workspace_client: Mock
    ) -> None:
        """Test container deployments use explicit service-principal auth."""
        mock_client = Mock()
        mock_workspace_client.return_value = mock_client

        result = get_databricks_client()

        mock_workspace_client.assert_called_once_with(
            host="https://test.databricks.com",
            client_id="test-client-id",
            client_secret="test-secret",
        )
        assert result == mock_client

    @patch.dict(
        "os.environ",
        {
            "DATABRICKS_HOST": "https://test.databricks.com",
        },
        clear=True,
    )
    def test_get_databricks_client_rejects_partial_service_principal(self) -> None:
        """Test partial service-principal config fails fast."""
        with pytest.raises(ValueError, match="Incomplete Databricks service principal"):
            get_databricks_client()

    @patch.dict("os.environ", {}, clear=True)
    @patch("template_project.utils.databricks_utils.get_databricks_client")
    def test_is_databricks_auth_configured_true(
        self, mock_get_databricks_client: Mock
    ) -> None:
        """Test auth helper returns true when client creation succeeds."""
        mock_get_databricks_client.return_value = Mock()

        assert is_databricks_auth_configured() is True

    @patch.dict("os.environ", {}, clear=True)
    @patch("template_project.utils.databricks_utils.get_databricks_client")
    def test_is_databricks_auth_configured_false(
        self, mock_get_databricks_client: Mock
    ) -> None:
        """Test auth helper returns false when local auth is unavailable."""
        mock_get_databricks_client.side_effect = ValueError("no auth")

        assert is_databricks_auth_configured() is False


@pytest.mark.unit
class TestExecuteSqlQuery:
    """Test suite for execute_sql_query function."""

    @patch.dict(
        "os.environ",
        {
            "DATABRICKS_WAREHOUSE_ID": "test-warehouse-id",
        },
        clear=True,
    )
    @patch("template_project.utils.databricks_utils.get_databricks_client")
    async def test_execute_sql_query_success(self, mock_get_client: Mock) -> None:
        """Test execute_sql_query returns correctly formatted results."""
        # Create mock response
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        # Mock the statement execution response
        mock_response = Mock()
        mock_response.status.state = StatementState.SUCCEEDED
        mock_response.result.data_array = [
            ["2024-01-15 10:30:00"],
            ["2024-01-15 10:30:01"],
        ]

        # Mock the schema
        mock_column = Mock()
        mock_column.name = "current_time"
        mock_response.manifest.schema.columns = [mock_column]

        mock_client.statement_execution.execute_statement.return_value = mock_response

        result = await execute_sql_query("SELECT current_timestamp() as current_time")

        # Verify the call was made correctly
        mock_client.statement_execution.execute_statement.assert_called_once_with(
            warehouse_id="test-warehouse-id",
            statement="SELECT current_timestamp() as current_time",
            wait_timeout="30s",
        )

        # Verify the result
        assert len(result) == 2
        assert result[0] == {"current_time": "2024-01-15 10:30:00"}
        assert result[1] == {"current_time": "2024-01-15 10:30:01"}

    @patch.dict("os.environ", {}, clear=True)
    async def test_execute_sql_query_missing_warehouse_id(self) -> None:
        """Test execute_sql_query raises ValueError when DATABRICKS_WAREHOUSE_ID is missing."""
        with pytest.raises(ValueError, match="Missing DATABRICKS_WAREHOUSE_ID"):
            await execute_sql_query("SELECT 1")

    @patch.dict(
        "os.environ",
        {
            "DATABRICKS_WAREHOUSE_ID": "test-warehouse-id",
        },
        clear=True,
    )
    @patch("template_project.utils.databricks_utils.get_databricks_client")
    async def test_execute_sql_query_failed_state(self, mock_get_client: Mock) -> None:
        """Test execute_sql_query raises RuntimeError when query fails."""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        # Mock failed response
        mock_response = Mock()
        mock_response.status.state = StatementState.FAILED

        mock_client.statement_execution.execute_statement.return_value = mock_response

        with pytest.raises(RuntimeError, match="Query execution failed"):
            await execute_sql_query("SELECT invalid_query")

    @patch.dict(
        "os.environ",
        {
            "DATABRICKS_WAREHOUSE_ID": "test-warehouse-id",
        },
        clear=True,
    )
    @patch("template_project.utils.databricks_utils.get_databricks_client")
    async def test_execute_sql_query_empty_results(self, mock_get_client: Mock) -> None:
        """Test execute_sql_query returns empty list for queries with no results."""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        # Mock empty response
        mock_response = Mock()
        mock_response.status.state = StatementState.SUCCEEDED
        mock_response.result.data_array = []

        mock_client.statement_execution.execute_statement.return_value = mock_response

        result = await execute_sql_query("SELECT * FROM empty_table")

        assert result == []

    @patch.dict(
        "os.environ",
        {
            "DATABRICKS_WAREHOUSE_ID": "test-warehouse-id",
        },
        clear=True,
    )
    @patch("template_project.utils.databricks_utils.get_databricks_client")
    async def test_execute_sql_query_no_status(self, mock_get_client: Mock) -> None:
        """Test execute_sql_query handles missing status gracefully."""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        # Mock response with no status
        mock_response = Mock()
        mock_response.status = None

        mock_client.statement_execution.execute_statement.return_value = mock_response

        with pytest.raises(
            RuntimeError, match="Query execution failed with state: UNKNOWN"
        ):
            await execute_sql_query("SELECT 1")

    @patch.dict(
        "os.environ",
        {
            "DATABRICKS_WAREHOUSE_ID": "test-warehouse-id",
        },
        clear=True,
    )
    @patch("template_project.utils.databricks_utils.get_databricks_client")
    async def test_execute_sql_query_missing_manifest(
        self, mock_get_client: Mock
    ) -> None:
        """Test execute_sql_query raises error when manifest is missing."""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        # Mock response with missing manifest
        mock_response = Mock()
        mock_response.status.state = StatementState.SUCCEEDED
        mock_response.result.data_array = [["value"]]
        mock_response.manifest = None

        mock_client.statement_execution.execute_statement.return_value = mock_response

        with pytest.raises(
            RuntimeError, match="Query response missing manifest or schema"
        ):
            await execute_sql_query("SELECT 1")

    @patch.dict(
        "os.environ",
        {
            "DATABRICKS_WAREHOUSE_ID": "test-warehouse-id",
        },
        clear=True,
    )
    @patch("template_project.utils.databricks_utils.get_databricks_client")
    async def test_execute_sql_query_multiple_columns(
        self, mock_get_client: Mock
    ) -> None:
        """Test execute_sql_query handles multiple columns correctly."""
        mock_client = Mock()
        mock_get_client.return_value = mock_client

        # Mock response with multiple columns
        mock_response = Mock()
        mock_response.status.state = StatementState.SUCCEEDED
        mock_response.result.data_array = [
            ["value1", 123, True],
            ["value2", 456, False],
        ]

        # Mock schema with multiple columns
        mock_col1 = Mock()
        mock_col1.name = "string_col"
        mock_col2 = Mock()
        mock_col2.name = "int_col"
        mock_col3 = Mock()
        mock_col3.name = "bool_col"
        mock_response.manifest.schema.columns = [mock_col1, mock_col2, mock_col3]

        mock_client.statement_execution.execute_statement.return_value = mock_response

        result = await execute_sql_query("SELECT * FROM test_table")

        assert len(result) == 2
        assert result[0] == {"string_col": "value1", "int_col": 123, "bool_col": True}
        assert result[1] == {"string_col": "value2", "int_col": 456, "bool_col": False}
