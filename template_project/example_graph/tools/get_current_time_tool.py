"""Tool for getting the current time from Databricks warehouse."""

import asyncio

from langchain_core.tools import tool

from template_project.utils import execute_sql_query, get_logger_for_file


# Logger setup
logger = get_logger_for_file(__file__)


@tool
def get_current_time() -> str:
    """Get the current timestamp from the Databricks warehouse.

    This tool demonstrates querying a Databricks warehouse by executing
    a SQL query to retrieve the current timestamp.

    Returns:
        str: A message containing the current timestamp from Databricks

    Raises:
        RuntimeError: If the query fails or returns unexpected results
    """
    logger.info("Getting current time from Databricks")

    try:
        query = "SELECT current_timestamp() as current_time"
        logger.debug(f"Executing SQL query: {query}")
        results = asyncio.run(execute_sql_query(query))

        if not results or "current_time" not in results[0]:
            logger.error("Unexpected query result format")
            raise RuntimeError("Unexpected query result format")

        current_time = results[0]["current_time"]
        logger.debug(f"Retrieved current time: {current_time}")
        return f"The current time from Databricks is: {current_time}"

    except Exception as e:
        logger.error(f"Error retrieving current time from Databricks: {e!s}")
        return f"Error retrieving current time from Databricks: {e!s}"
