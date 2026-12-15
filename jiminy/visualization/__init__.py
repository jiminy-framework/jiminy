## @file __init__.py
## @brief Unified visualization layer for JIMINY.

from .graph import (
    EDGE_STYLE,
    NODE_STYLE,
    STATUS_STYLE,
    BackendUnavailable,
    EdgeType,
    GraphEdge,
    GraphNode,
    NodeStatus,
    NodeType,
    ReasoningGraph,
    ThemeProfile,
    VisualizationError,
    VisualizationTheme,
    edge_style,
    node_style,
    render_graph,
    theme_profile,
)
from . import views


def __getattr__(name):
    # Backwards-compatible lazy exports: importing the legacy Graphviz-backed
    # visualizers must not force the optional ``graphviz`` dependency.
    if name == "GraphVisualizer":
        from .visualizer import GraphVisualizer

        return GraphVisualizer
    if name == "ArgumentationVisualizer":
        from .argumentation_visualizer import ArgumentationVisualizer

        return ArgumentationVisualizer
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "EDGE_STYLE",
    "NODE_STYLE",
    "STATUS_STYLE",
    "BackendUnavailable",
    "EdgeType",
    "GraphEdge",
    "GraphNode",
    "NodeStatus",
    "NodeType",
    "ReasoningGraph",
    "ThemeProfile",
    "VisualizationError",
    "VisualizationTheme",
    "edge_style",
    "node_style",
    "render_graph",
    "theme_profile",
    "views",
]
