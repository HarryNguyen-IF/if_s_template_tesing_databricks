"""Generic utility functions for template-project.

This module provides common utility functions that can be used across the project.
"""

import logging
import os
from logging import Logger


# Set up logging
def get_logger_for_file(__file__: str) -> Logger:
    """Get a logger for the given name.

    Args:
        __file__: The file name to get the logger for

    Returns:
        Logger: The logger
    """
    logger: Logger

    try:
        if "template_project" in __file__:
            logger = logging.getLogger(__file__.split("template_project/")[1])
        else:
            logger = logging.getLogger(__file__)
            logger.warning("No template_project in file name, using default logger")
    except Exception as e:
        raise RuntimeError(f"Error getting logger for {__file__}") from e

    # Set the level for the logger
    logger.setLevel(
        logging.DEBUG
        if os.getenv("DEBUGGING", "false").lower() == "true"
        else logging.INFO
    )

    # Set the level for the httpx logger
    logging.getLogger("httpx").setLevel(
        logging.INFO
        if os.getenv("DEBUGGING", "false").lower() == "true"
        else logging.WARNING
    )

    return logger
