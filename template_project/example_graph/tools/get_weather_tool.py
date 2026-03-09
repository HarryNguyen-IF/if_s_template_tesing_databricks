"""Mock weather tool for the Weather Graph.

This module provides a mock implementation of a weather lookup tool.
In a real application, this would call weather APIs like OpenWeatherMap or Weather.gov.
"""

from langchain_core.tools import tool

from template_project.utils import get_logger_for_file


# Logger setup
logger = get_logger_for_file(__file__)


@tool
def get_weather_for_location(location: str, date: str) -> str:
    """Get weather information for a given location and date.

    This is a mock implementation that returns hardcoded weather data.
    In a real application, this would call weather APIs.

    Args:
        location: The location to get weather for (e.g., "San Francisco")
        date: Date for weather forecast (e.g., "2024-01-15")

    Returns:
        str: Weather information as a formatted string
    """
    logger.info(f"Getting weather for location='{location}', date='{date}'")

    # Mock weather data based on location
    location_lower = location.lower()

    result: str
    if "san francisco" in location_lower or "sf" in location_lower:
        result = (
            f"Weather in San Francisco on {date}: 65°F, Partly Cloudy, Humidity: 75%"
        )
    elif "new york" in location_lower:
        result = f"Weather in New York on {date}: 72°F, Sunny, Humidity: 60%"
    elif "seattle" in location_lower:
        result = f"Weather in Seattle on {date}: 58°F, Rainy, Humidity: 85%"
    else:
        result = f"Weather in {location} on {date}: 70°F, Clear, Humidity: 50%"

    logger.debug(f"Returning weather result: {result}")
    return result
