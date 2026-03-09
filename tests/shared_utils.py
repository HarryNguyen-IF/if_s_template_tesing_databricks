"""Shared utilities for testing LangGraph streaming functionality.

This module provides common utilities for validating streaming behavior across
unit, integration, and E2E tests.
"""

from dataclasses import dataclass
from typing import Any


@dataclass
class StreamChunk:
    """Represents a chunk from LangGraph streaming output.

    Attributes:
        data: The chunk data (typically a tuple of node name and state dict)
        event: The event type (e.g., 'updates', 'custom')
    """

    data: tuple[str, dict[str, Any]]
    event: str = "updates"

    @property
    def node_name(self) -> str:
        """Get the node name from the chunk data.

        Returns:
            str: Name of the node that produced this chunk
        """
        return self.data[0]

    @property
    def state(self) -> dict[str, Any]:
        """Get the state dictionary from the chunk data.

        Returns:
            dict: State update from this chunk
        """
        return self.data[1]


def handle_stream_chunk(
    chunk: dict[str, dict[str, Any]] | tuple[str, dict[str, Any]],
) -> StreamChunk:
    """Convert raw stream chunk to StreamChunk object.

    Args:
        chunk: Raw chunk from LangGraph streaming
               - For stream_mode="updates": dict like {'node_name': {'state': ...}}
               - For dual mode: tuple like (node_name, state_dict)

    Returns:
        StreamChunk: Wrapped chunk with helper methods
    """
    # Handle dict format from stream_mode="updates"
    if isinstance(chunk, dict):
        # Extract the single key-value pair
        node_name, state_dict = next(iter(chunk.items()))
        return StreamChunk(data=(node_name, state_dict), event="updates")
    # Handle tuple format from dual streaming mode
    else:
        return StreamChunk(data=chunk, event="updates")


def validate_basic_streaming_structure(
    chunks: list[StreamChunk],
    expected_nodes: list[str] | None = None,
    min_chunks: int = 1,
) -> None:
    """Validate basic streaming structure.

    Args:
        chunks: List of stream chunks to validate
        expected_nodes: Optional list of node names that should appear
        min_chunks: Minimum number of chunks expected

    Raises:
        AssertionError: If validation fails
    """
    assert len(chunks) >= min_chunks, (
        f"Expected at least {min_chunks} chunks, got {len(chunks)}"
    )

    # Check that all chunks have the expected structure
    for i, chunk in enumerate(chunks):
        assert isinstance(chunk.node_name, str), (
            f"Chunk {i}: node_name should be string, got {type(chunk.node_name)}"
        )
        assert isinstance(chunk.state, dict), (
            f"Chunk {i}: state should be dict, got {type(chunk.state)}"
        )

    # If expected nodes provided, validate they all appear
    if expected_nodes:
        observed_nodes = {chunk.node_name for chunk in chunks}
        for node in expected_nodes:
            assert node in observed_nodes, (
                f"Expected node '{node}' not found in stream. Observed: {observed_nodes}"
            )


def extract_messages_from_chunks(chunks: list[StreamChunk]) -> list[Any]:
    """Extract all messages from stream chunks.

    Args:
        chunks: List of stream chunks

    Returns:
        list: All messages found in chunks
    """
    messages = []
    for chunk in chunks:
        if "messages" in chunk.state:
            chunk_messages = chunk.state["messages"]
            if isinstance(chunk_messages, list):
                messages.extend(chunk_messages)
            else:
                messages.append(chunk_messages)
    return messages


def find_chunks_by_node(chunks: list[StreamChunk], node_name: str) -> list[StreamChunk]:
    """Find all chunks produced by a specific node.

    Args:
        chunks: List of stream chunks
        node_name: Name of node to filter by

    Returns:
        list: Chunks from the specified node
    """
    return [chunk for chunk in chunks if chunk.node_name == node_name]
