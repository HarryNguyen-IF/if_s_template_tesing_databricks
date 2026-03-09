"""Mock location tool for the Weather Graph.

This module provides a mock implementation of a location detection tool.
In a real application, this would use IP geolocation or GPS data.
"""

from langchain_core.tools import tool

from template_project.utils import get_logger_for_file


# Logger setup
logger = get_logger_for_file(__file__)


@tool
def get_user_location() -> str:
    """Get the user's current location.

    This is a mock implementation that returns a hardcoded location.
    In a real application, this would use IP geolocation or GPS services.

    Returns:
        str: User's location in the format "City, State, Country"
    """
    logger.info("Getting user location")

    # Mock location data
    location = "San Francisco, California, USA"
    logger.debug(f"Returning location: {location}")
    return location
