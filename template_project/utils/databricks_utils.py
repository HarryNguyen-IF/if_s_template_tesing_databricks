"""Databricks utility functions for connecting to and querying Databricks warehouses."""

import asyncio
import os
from typing import Any

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import ColumnInfo, StatementResponse, StatementState


SERVICE_PRINCIPAL_ENV_VARS = (
    "DATABRICKS_HOST",
    "DATABRICKS_CLIENT_ID",
    "DATABRICKS_CLIENT_SECRET",
)


def _get_service_principal_credentials() -> tuple[str, str, str] | None:
    """Return service-principal credentials when fully configured.

    Raises:
        ValueError: If only part of the service-principal configuration is set.
    """
    credentials = {name: os.getenv(name) for name in SERVICE_PRINCIPAL_ENV_VARS}
    configured_values = [value for value in credentials.values() if value]
    if not configured_values:
        return None

    missing_names = [name for name, value in credentials.items() if not value]
    if missing_names:
        raise ValueError(
            "Incomplete Databricks service principal configuration. Set "
            "DATABRICKS_HOST, DATABRICKS_CLIENT_ID, and "
            "DATABRICKS_CLIENT_SECRET together, or unset them to use local "
            "Databricks CLI/profile auth."
        )

    host = credentials["DATABRICKS_HOST"]
    client_id = credentials["DATABRICKS_CLIENT_ID"]
    client_secret = credentials["DATABRICKS_CLIENT_SECRET"]

    return (
        host if host is not None else "",
        client_id if client_id is not None else "",
        client_secret if client_secret is not None else "",
    )


def get_databricks_client(profile_name: str | None = None) -> WorkspaceClient:
    """Get a Databricks workspace client using unified Databricks auth.

    Returns:
        WorkspaceClient: Configured Databricks client

    Raises:
        ValueError: If Databricks auth is not configured correctly
    """
    service_principal_credentials = _get_service_principal_credentials()

    try:
        if service_principal_credentials is None:
            resolved_profile_name = profile_name or os.getenv(
                "DATABRICKS_CONFIG_PROFILE"
            )
            if not resolved_profile_name:
                raise ValueError(
                    "Local Databricks auth requires DATABRICKS_CONFIG_PROFILE to "
                    "point to a named Databricks CLI profile."
                )
            return WorkspaceClient(profile=resolved_profile_name)

        host, client_id, client_secret = service_principal_credentials
        return WorkspaceClient(
            host=host,
            client_id=client_id,
            client_secret=client_secret,
        )
    except ValueError:
        raise
    except Exception as error:
        raise ValueError(
            "Databricks authentication is not configured. Use local Databricks "
            "CLI/profile auth for development, or set DATABRICKS_HOST, "
            "DATABRICKS_CLIENT_ID, and DATABRICKS_CLIENT_SECRET for container "
            "deployments."
        ) from error


def is_databricks_auth_configured() -> bool:
    """Return whether Databricks auth can be resolved locally."""
    try:
        get_databricks_client()
    except ValueError:
        return False
    return True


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
        raise RuntimeError(f"Query execution failed with state: {state}")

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
