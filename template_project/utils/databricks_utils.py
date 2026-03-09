"""Databricks utility functions for connecting to and querying Databricks warehouses."""

import asyncio
import os
from typing import Any

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import ColumnInfo, StatementResponse, StatementState


def get_databricks_client() -> WorkspaceClient:
    """Get a Databricks workspace client using OAuth credentials.

    Returns:
        WorkspaceClient: Configured Databricks client

    Raises:
        ValueError: If required environment variables are not set
    """
    host = os.getenv("DATABRICKS_HOST")
    client_id = os.getenv("DATABRICKS_CLIENT_ID")
    client_secret = os.getenv("DATABRICKS_CLIENT_SECRET")

    if not all([host, client_id, client_secret]):
        raise ValueError(
            "Missing required Databricks credentials. Please set DATABRICKS_HOST, "
            "DATABRICKS_CLIENT_ID, and DATABRICKS_CLIENT_SECRET environment variables."
        )

    return WorkspaceClient(
        host=host,
        client_id=client_id,
        client_secret=client_secret,
    )


async def execute_sql_query(query: str) -> list[dict[str, Any]]:
    """Execute a SQL query against the Databricks warehouse.

    Args:
        query: SQL query to execute

    Returns:
        List of dictionaries containing query results

    Raises:
        ValueError: If required environment variables are not set
        RuntimeError: If query execution fails
    """
    warehouse_id_raw = os.getenv("DATABRICKS_WAREHOUSE_ID")
    if not warehouse_id_raw:
        raise ValueError("Missing DATABRICKS_WAREHOUSE_ID environment variable.")

    # Type-checked warehouse_id is guaranteed to be str after the check above
    warehouse_id: str = warehouse_id_raw

    # Define a synchronous function that does all the blocking I/O
    def _execute_query() -> StatementResponse:
        client: WorkspaceClient = get_databricks_client()
        return client.statement_execution.execute_statement(
            warehouse_id=warehouse_id,
            statement=query,
            wait_timeout="30s",
        )

    # Execute the entire operation (including client creation) in a thread pool
    # to avoid blocking the event loop with synchronous SDK calls
    response: StatementResponse = await asyncio.to_thread(_execute_query)

    # Check if the statement executed successfully
    if not response.status or response.status.state != StatementState.SUCCEEDED:
        state = response.status.state if response.status else "UNKNOWN"
        raise RuntimeError(f"Query execution failed with error: {response.status.error.message if response.status and response.status.error else 'No error message'} (state: {state})")

    # Parse results into list of dictionaries
    if not response.result or not response.result.data_array:
        return []

    # Get column names from the schema
    if not response.manifest or not response.manifest.schema:
        raise RuntimeError("Query response missing manifest or schema information")

    # Filter out columns with None names and ensure type safety
    columns: list[ColumnInfo] = response.manifest.schema.columns or []
    column_names: list[str] = [col.name for col in columns if col.name is not None]

    # Convert rows to dictionaries
    results = []
    for row in response.result.data_array:
        row_dict = dict(zip(column_names, row, strict=False))
        results.append(row_dict)

    return results
