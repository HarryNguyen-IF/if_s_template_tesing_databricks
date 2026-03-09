"""Template package entry points.

The root package intentionally re-exports compiled graphs lazily so scripts can
use concise imports such as ``from template_project import example_graph``
without paying graph startup costs during unrelated imports.

Important detail: these exports return the compiled graph object, not the graph
submodule. That keeps the script-facing API small while avoiding eager imports
of modules that configure tracing, build graphs, or validate runtime auth.

To add another graph in the future:

1. Create ``template_project/your_graph/graph.py`` with the real graph setup.
2. Create ``template_project/your_graph/__init__.py`` that lazily exposes its
   compiled ``graph`` object.
3. Add ``your_graph`` to ``__all__`` here and mirror the lazy branch in
   ``__getattr__`` below.
4. Keep this file free of direct imports from ``.your_graph.graph`` so package
   imports stay side-effect free until a caller actually asks for a graph.
"""

from typing import Any


__all__ = ["example_graph"]


def __getattr__(name: str) -> Any:
    """Return compiled graph entry points without eagerly importing them."""
    if name == "example_graph":
        from .example_graph import graph

        return graph
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
