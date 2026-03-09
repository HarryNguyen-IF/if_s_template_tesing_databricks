"""Template Project package.

This package contains the template project implementation with example graphs
and utility functions for working with LangGraph and Azure OpenAI.
"""

from .databricks_graph import graph as databricks_graph
from .example_graph import graph as example_graph


__all__ = ["databricks_graph", "example_graph"]
