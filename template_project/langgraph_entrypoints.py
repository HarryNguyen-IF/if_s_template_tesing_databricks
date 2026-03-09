"""Explicit LangGraph server entry points.

LangGraph's file-based loader looks up exported graph variables directly in the
module ``__dict__``. That means lazy package exports implemented via
``__getattr__`` are invisible to the server loader.

Keep dedicated server entry points here and use absolute imports so:
- the LangGraph server can resolve graph variables reliably
- package-relative imports inside the graph modules still work
- the normal package ``__init__`` files can stay lazy and side-effect free
"""

from template_project.example_graph.graph import graph as example_graph


__all__ = ["example_graph"]
