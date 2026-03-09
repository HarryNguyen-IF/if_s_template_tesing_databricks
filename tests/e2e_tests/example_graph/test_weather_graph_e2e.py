"""End-to-end tests for the complete Weather Graph.

This module tests the full weather graph workflow with streaming,
validating that the graph executes correctly from start to finish.
"""

from importlib import import_module
from typing import Any

import pytest

from template_project.example_graph.configuration import (
    WeatherAssistantGraphAgentConfiguration,
)
from template_project.example_graph.state import WeatherStateInput, WeatherStateOutput
from template_project.utils import is_databricks_tracing_configured
from tests.shared_utils import (
    StreamChunk,
    extract_messages_from_chunks,
    find_chunks_by_node,
    handle_stream_chunk,
    validate_basic_streaming_structure,
)


GRAPH_TRACING_AVAILABLE = is_databricks_tracing_configured()

pytestmark = [
    pytest.mark.e2e,
    pytest.mark.skipif(
        not GRAPH_TRACING_AVAILABLE,
        reason="Databricks tracing is not configured. Set MLFLOW_TRACKING_URI=databricks, "
        "EXPERIMENT_NAME, and valid Databricks auth before running graph E2E tests.",
    ),
]

if GRAPH_TRACING_AVAILABLE:
    graph = import_module("template_project.example_graph.graph").graph


class TestWeatherGraphE2E:
    """End-to-end test cases for the complete Weather Graph."""

    def test_weather_graph_complete_workflow(self, e2e_config: dict[str, Any]) -> None:
        """Test the complete weather graph workflow end-to-end.

        This comprehensive test validates:
        - Graph execution with streaming
        - Complete workflow (agent -> tools -> agent -> end)
        - Message flow through the graph
        - Streaming structure and chunks
        - Graph compilation and structure

        Args:
            e2e_config: E2E configuration fixture
        """
        # Validate graph structure first
        assert graph is not None, "Graph should be compiled"
        assert hasattr(graph, "invoke"), "Graph should have invoke method"
        assert hasattr(graph, "stream"), "Graph should have stream method"
        assert graph.name == "Weather Graph", "Graph should have correct name"
        assert callable(graph.invoke), "invoke should be callable"
        assert callable(graph.stream), "stream should be callable"

        # Arrange - Set up test input and configuration
        user_message = "What's the weather in San Francisco?"
        input_state = WeatherStateInput(user_message=user_message)

        # Create runtime context configuration
        context = WeatherAssistantGraphAgentConfiguration()

        # Act - Execute the graph with streaming
        chunks: list[StreamChunk] = [
            handle_stream_chunk(chunk)
            for chunk in graph.stream(
                input_state, context=context, config=e2e_config, stream_mode="updates"
            )
        ]

        # Assert - Validate complete workflow
        assert len(chunks) > 0, "Expected at least one chunk from streaming"

        # Validate basic streaming structure
        validate_basic_streaming_structure(chunks, min_chunks=1)

        # Should have agent node chunks
        agent_chunks = find_chunks_by_node(chunks, "agent")
        assert len(agent_chunks) > 0, "Expected at least one agent chunk"

        # May have tool chunks if the agent decided to use tools
        tool_chunks = find_chunks_by_node(chunks, "tools")

        # If we have tool chunks, we should have multiple agent chunks
        # (initial call and response after tools)
        if tool_chunks:
            assert len(agent_chunks) >= 2, (
                "Expected multiple agent chunks when tools are used"
            )

        # Extract and validate messages
        all_messages = extract_messages_from_chunks(chunks)
        assert len(all_messages) > 0, "Expected messages in chunks"

        # Get the final output from the last chunk
        # The last chunk should be from the final_output node
        final_output_chunks = find_chunks_by_node(chunks, "final_output")
        assert len(final_output_chunks) > 0, "Expected at least one final_output chunk"

        # Extract the final state from the last final_output chunk
        final_chunk = final_output_chunks[-1]
        final_state = final_chunk.state

        # Validate the output using model_validate
        final_output = WeatherStateOutput.model_validate(final_state)
        assert isinstance(final_output, WeatherStateOutput), (
            "Result should be WeatherStateOutput"
        )
        assert hasattr(final_output, "weather_information"), (
            "Result should have weather_information"
        )
        assert isinstance(final_output.weather_information, str), (
            "weather_information should be a string"
        )
        assert len(final_output.weather_information) > 0, (
            "weather_information should not be empty"
        )
