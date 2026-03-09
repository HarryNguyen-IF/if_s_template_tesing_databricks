"""Expose the compiled example graph lazily.

Why this file uses ``__getattr__`` instead of ``from .graph import graph``:

- Importing ``.graph`` compiles the LangGraph and runs startup checks such as
  Databricks tracing configuration.
- Other modules in this package, such as ``configuration`` or ``state``, need
  to stay importable without triggering those runtime side effects.
- Lazy export keeps ``from template_project.example_graph import graph``
  working while deferring graph construction until a caller explicitly asks for
  the compiled graph.

Pattern for future graph packages:

1. Put graph startup side effects in ``your_graph/graph.py``.
2. Keep ``your_graph/__init__.py`` side-effect free and lazily export only the
   compiled ``graph`` object.
3. If you want a root-level shortcut such as
   ``from template_project import your_graph``, register it in
   ``template_project/__init__.py`` using the same lazy pattern.
4. Do not eagerly import compiled graphs from package ``__init__`` files, or
   unrelated imports will start tracing/bootstrap work too early.
"""

from typing import Any


__all__ = ["graph"]


def __getattr__(name: str) -> Any:
    """Load the compiled graph only when callers explicitly request it."""
    if name == "graph":
        from .graph import graph

        return graph
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
