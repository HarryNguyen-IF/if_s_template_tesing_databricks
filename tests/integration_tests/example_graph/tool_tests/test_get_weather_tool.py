"""Integration tests for get_weather_for_location tool.

This module tests the get_weather_for_location tool with real LangChain tool invocation.
"""

import pytest
from langchain_core.tools import BaseTool

from template_project.example_graph.tools.get_weather_tool import (
    get_weather_for_location,
)


# Mark all tests in this module as integration tests
pytestmark = pytest.mark.integration


class TestGetWeatherForLocationIntegration:
    """Integration test cases for the get_weather_for_location tool."""

    def test_tool_is_langchain_tool(self) -> None:
        """Test that get_weather_for_location is a proper LangChain tool."""
        # Assert
        assert isinstance(get_weather_for_location, BaseTool)

    def test_tool_invocation_with_location(self) -> None:
        """Test tool can be invoked with location and date parameters."""
        # Act
        result = get_weather_for_location.invoke(
            {"location": "San Francisco", "date": "2024-01-15"}
        )

        # Assert
        assert isinstance(result, str)
        assert len(result) > 0
        assert "San Francisco" in result
        assert "2024-01-15" in result

    def test_tool_invocation_with_different_locations(self) -> None:
        """Test tool handles different location inputs."""
        # Act
        locations = ["New York", "Seattle", "Los Angeles"]
        results = [
            get_weather_for_location.invoke({"location": loc, "date": "2024-01-15"})
            for loc in locations
        ]

        # Assert
        for result in results:
            assert isinstance(result, str)
            # Each result should mention the location or have weather data
            assert len(result) > 0
            assert "2024-01-15" in result

    def test_tool_schema_has_location_parameter(self) -> None:
        """Test that tool schema properly defines location and date parameters."""
        # Assert
        schema = get_weather_for_location.args_schema.schema()
        assert "location" in schema["properties"]
        assert schema["properties"]["location"]["type"] == "string"
        assert "date" in schema["properties"]
        assert schema["properties"]["date"]["type"] == "string"

    def test_tool_name_is_descriptive(self) -> None:
        """Test that tool name is descriptive and follows conventions."""
        # Assert
        assert get_weather_for_location.name == "get_weather_for_location"
        assert "weather" in get_weather_for_location.name
        assert "location" in get_weather_for_location.name

    def test_tool_can_be_used_in_tool_list(self) -> None:
        """Test that tool can be included in a list of tools."""
        # Act
        tools = [get_weather_for_location]

        # Assert
        assert len(tools) == 1
        assert tools[0].name == "get_weather_for_location"

    def test_tool_handles_case_variations(self) -> None:
        """Test that tool handles different case variations of location."""
        # Act
        result_lower = get_weather_for_location.invoke(
            {"location": "san francisco", "date": "2024-01-15"}
        )
        result_upper = get_weather_for_location.invoke(
            {"location": "SAN FRANCISCO", "date": "2024-01-15"}
        )
        result_title = get_weather_for_location.invoke(
            {"location": "San Francisco", "date": "2024-01-15"}
        )

        # Assert
        # All should return valid weather data
        assert isinstance(result_lower, str) and len(result_lower) > 0
        assert isinstance(result_upper, str) and len(result_upper) > 0
        assert isinstance(result_title, str) and len(result_title) > 0
        # They should all be the same
        assert result_lower == result_upper == result_title

    def test_tool_returns_weather_data_format(self) -> None:
        """Test that tool returns weather data in expected format."""
        # Act
        result = get_weather_for_location.invoke(
            {"location": "San Francisco", "date": "2024-01-15"}
        )

        # Assert
        # Should contain temperature indicator
        assert "°F" in result or "°C" in result or "temperature" in result.lower()
        # Should contain weather condition or location
        assert any(
            word in result.lower()
            for word in [
                "sunny",
                "cloudy",
                "rainy",
                "clear",
                "weather",
                "san francisco",
            ]
        )
        # Should contain the date
        assert "2024-01-15" in result

    def test_tool_consistent_results_for_same_location(self) -> None:
        """Test that tool returns consistent results for same location and date."""
        # Act
        result1 = get_weather_for_location.invoke(
            {"location": "Seattle", "date": "2024-01-15"}
        )
        result2 = get_weather_for_location.invoke(
            {"location": "Seattle", "date": "2024-01-15"}
        )

        # Assert
        assert result1 == result2

    def test_tool_handles_unknown_locations(self) -> None:
        """Test that tool gracefully handles unknown locations."""
        # Act
        result = get_weather_for_location.invoke(
            {"location": "NonexistentCity12345", "date": "2024-01-15"}
        )

        # Assert
        # Should still return valid weather data (mock data for unknown cities)
        assert isinstance(result, str)
        assert len(result) > 0
        assert "NonexistentCity12345" in result
        assert "2024-01-15" in result
