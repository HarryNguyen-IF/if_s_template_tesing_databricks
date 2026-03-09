"""Unit tests for get_weather_for_location tool.

This module tests the get_weather_for_location tool in isolation.
"""

import pytest

from template_project.example_graph.tools.get_weather_tool import (
    get_weather_for_location,
)


# Mark all tests in this module as unit tests
pytestmark = pytest.mark.unit


class TestGetWeatherForLocation:
    """Test cases for the get_weather_for_location tool."""

    def test_get_weather_returns_string(self) -> None:
        """Test that get_weather_for_location returns a string."""
        # Act
        result = get_weather_for_location.invoke(
            {"location": "Test City", "date": "2024-01-15"}
        )

        # Assert
        assert isinstance(result, str)

    def test_get_weather_for_san_francisco(self) -> None:
        """Test weather data for San Francisco."""
        # Act
        result = get_weather_for_location.invoke(
            {"location": "San Francisco", "date": "2024-01-15"}
        )

        # Assert
        assert "San Francisco" in result
        assert "65°F" in result
        assert "Partly Cloudy" in result
        assert "2024-01-15" in result

    def test_get_weather_for_new_york(self) -> None:
        """Test weather data for New York."""
        # Act
        result = get_weather_for_location.invoke(
            {"location": "New York", "date": "2024-01-15"}
        )

        # Assert
        assert "New York" in result
        assert "72°F" in result
        assert "Sunny" in result
        assert "2024-01-15" in result

    def test_get_weather_for_seattle(self) -> None:
        """Test weather data for Seattle."""
        # Act
        result = get_weather_for_location.invoke(
            {"location": "Seattle", "date": "2024-01-15"}
        )

        # Assert
        assert "Seattle" in result
        assert "58°F" in result
        assert "Rainy" in result
        assert "2024-01-15" in result

    def test_get_weather_for_unknown_location(self) -> None:
        """Test weather data for unknown location returns default."""
        # Act
        result = get_weather_for_location.invoke(
            {"location": "Unknown City", "date": "2024-01-15"}
        )

        # Assert
        assert "Unknown City" in result
        assert "70°F" in result
        assert "Clear" in result
        assert "2024-01-15" in result

    def test_get_weather_case_insensitive(self) -> None:
        """Test that location matching is case insensitive."""
        # Act
        result_lower = get_weather_for_location.invoke(
            {"location": "san francisco", "date": "2024-01-15"}
        )
        result_upper = get_weather_for_location.invoke(
            {"location": "SAN FRANCISCO", "date": "2024-01-15"}
        )
        result_mixed = get_weather_for_location.invoke(
            {"location": "San Francisco", "date": "2024-01-15"}
        )

        # Assert
        assert result_lower == result_upper == result_mixed

    def test_get_weather_partial_match_sf(self) -> None:
        """Test that partial match works for SF abbreviation."""
        # Act
        result = get_weather_for_location.invoke(
            {"location": "SF, California", "date": "2024-01-15"}
        )

        # Assert
        assert "San Francisco" in result
        assert "2024-01-15" in result

    def test_get_weather_tool_name(self) -> None:
        """Test that tool has correct name."""
        # Assert
        assert get_weather_for_location.name == "get_weather_for_location"

    def test_get_weather_has_description(self) -> None:
        """Test that tool has a description."""
        # Assert
        assert get_weather_for_location.description
        assert len(get_weather_for_location.description) > 0
        assert "weather" in get_weather_for_location.description.lower()

    def test_get_weather_has_location_parameter(self) -> None:
        """Test that tool has location parameter."""
        # Assert
        assert "location" in get_weather_for_location.args_schema.schema()["properties"]
