"""Tool for executing arbitrary SQL queries against Databricks."""

import json
from typing import Any

from langchain_core.tools import tool

from template_project.utils import execute_sql_query, get_logger_for_file


logger = get_logger_for_file(__file__)


@tool
async def execute_sql(query: str) -> str:
    """Execute a SQL query against the Databricks warehouse and return the results.

    Use this tool to run any SQL query, including SELECT statements for data retrieval,
    aggregations, joins, and analytical queries. You can also use SQL system commands
    such as SHOW CATALOGS, SHOW SCHEMAS, SHOW TABLES, DESCRIBE TABLE, etc.

    Args:
        query: The SQL query to execute.

    Returns:
        str: JSON-formatted query results as a list of row dicts, or an error message.
    """
    logger.info(f"Executing SQL query: {query[:200]}{'...' if len(query) > 200 else ''}")

    try:
        results: list[dict[str, Any]] = await execute_sql_query(query)
        logger.debug(f"Query returned {len(results)} rows")

        if not results:
            return "Query executed successfully. No rows returned."

        return json.dumps(results, indent=2, default=str)

    except Exception as e:
        logger.error(f"SQL query failed: {e!s}")
        return f"Error executing query: {e!s}"
