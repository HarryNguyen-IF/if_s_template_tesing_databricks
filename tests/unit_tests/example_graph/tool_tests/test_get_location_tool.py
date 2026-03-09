"""Unit tests for get_user_location tool.

This module tests the get_user_location tool in isolation.
"""

import pytest

from template_project.example_graph.tools.get_location_tool import get_user_location


# Mark all tests in this module as unit tests
pytestmark = pytest.mark.unit


class TestGetUserLocation:
    """Test cases for the get_user_location tool."""

    def test_get_user_location_returns_string(self) -> None:
        """Test that get_user_location returns a string."""
        # Act
        result = get_user_location.invoke({})

        # Assert
        assert isinstance(result, str)

    def test_get_user_location_returns_expected_format(self) -> None:
        """Test that get_user_location returns location in expected format."""
        # Act
        result = get_user_location.invoke({})

        # Assert
        assert "," in result  # Should contain commas separating location parts
        assert len(result) > 0

    def test_get_user_location_returns_mock_data(self) -> None:
        """Test that get_user_location returns expected mock location."""
        # Act
        result = get_user_location.invoke({})

        # Assert
        assert result == "San Francisco, California, USA"

    def test_get_user_location_tool_name(self) -> None:
        """Test that tool has correct name."""
        # Assert
        assert get_user_location.name == "get_user_location"

    def test_get_user_location_has_description(self) -> None:
        """Test that tool has a description."""
        # Assert
        assert get_user_location.description
        assert len(get_user_location.description) > 0
        assert "location" in get_user_location.description.lower()
