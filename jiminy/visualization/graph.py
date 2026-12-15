## @file graph.py
## @brief Shared intermediate graph representation for JIMINY visualization.

"""Unified visualization graph (Phase V §5-§7).

All renderers consume :class:`ReasoningGraph`, a backend-independent
intermediate representation.  The visual grammar encodes semantics redundantly
through shape, colour, line style and label so the graphs remain readable
without relying on colour alone.

Attack and defeat are distinct edge types.  Causal dependencies are only ever
created by the causal layer; they are never inferred from argumentative
support.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Union


class VisualizationError(ValueError):
    """Raised for invalid graphs or unsupported rendering requests."""


class BackendUnavailable(VisualizationError):
    """Raised when an optional rendering backend is not installed."""


class NodeType(str, Enum):
    OBSERVATION = "observation"
    FACT = "fact"
    NORM = "norm"
    OBLIGATION = "obligation"
    PERMISSION = "permission"
    PROHIBITION = "prohibition"
    ARGUMENT = "argument"
    STAKEHOLDER = "stakeholder"
    CAUSAL_VARIABLE = "causal_variable"
    CANDIDATE_ACTION = "candidate_action"
    SELECTED_ACTION = "selected_action"
    OUTCOME = "outcome"
    EVIDENCE = "evidence"
    CERTIFICATE = "certificate"


class EdgeType(str, Enum):
    LOGICAL_DERIVATION = "logical_derivation"
    ARGUMENTATIVE_SUPPORT = "argumentative_support"
    ATTACK = "attack"
    DEFEAT = "defeat"
    PREFERENCE = "preference"
    NORM_APPLICABILITY = "norm_applicability"
    STAKEHOLDER_OWNERSHIP = "stakeholder_ownership"
    CAUSAL_DEPENDENCY = "causal_dependency"
    INTERVENTION = "intervention"
    DECISION_JUSTIFICATION = "decision_justification"
    PROVENANCE = "provenance"


class NodeStatus(str, Enum):
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    UNDECIDED = "undecided"
    INCOMPLETE = "incomplete"
    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    FAILED = "failed"


# ---------------------------------------------------------------------------
# Visual grammar
# ---------------------------------------------------------------------------

NODE_STYLE: Dict[NodeType, Dict[str, str]] = {
    NodeType.OBSERVATION: {"shape": "ellipse", "color": "#1f77b4", "style": "filled", "prefix": "Obs"},
    NodeType.FACT: {"shape": "box", "color": "#2ca02c", "style": "rounded,filled", "prefix": "Fact"},
    NodeType.NORM: {"shape": "note", "color": "#9467bd", "style": "filled", "prefix": "Norm"},
    NodeType.OBLIGATION: {"shape": "ellipse", "color": "#d62728", "style": "filled", "prefix": "Obl"},
    NodeType.PERMISSION: {"shape": "hexagon", "color": "#2ca02c", "style": "filled", "prefix": "Perm"},
    NodeType.PROHIBITION: {"shape": "octagon", "color": "#d62728", "style": "filled", "prefix": "Proh"},
    NodeType.ARGUMENT: {"shape": "box", "color": "#ff7f0e", "style": "rounded,filled", "prefix": "Arg"},
    NodeType.STAKEHOLDER: {"shape": "folder", "color": "#8c564b", "style": "filled", "prefix": "Stk"},
    NodeType.CAUSAL_VARIABLE: {"shape": "ellipse", "color": "#17becf", "style": "filled", "prefix": "Var"},
    NodeType.CANDIDATE_ACTION: {"shape": "box", "color": "#7f7f7f", "style": "rounded,filled", "prefix": "Act"},
    NodeType.SELECTED_ACTION: {"shape": "box", "color": "#2ca02c", "style": "rounded,filled", "prefix": "Selected"},
    NodeType.OUTCOME: {"shape": "diamond", "color": "#bcbd22", "style": "filled", "prefix": "Outcome"},
    NodeType.EVIDENCE: {"shape": "parallelogram", "color": "#aec7e8", "style": "filled", "prefix": "Evid"},
    NodeType.CERTIFICATE: {"shape": "note", "color": "#ffbb78", "style": "filled", "prefix": "Cert"},
}

EDGE_STYLE: Dict[EdgeType, Dict[str, str]] = {
    EdgeType.LOGICAL_DERIVATION: {"color": "#2ca02c", "style": "solid", "label": "derives"},
    EdgeType.ARGUMENTATIVE_SUPPORT: {"color": "#1f77b4", "style": "solid", "label": "supports"},
    EdgeType.ATTACK: {"color": "#d62728", "style": "dashed", "label": "attack"},
    EdgeType.DEFEAT: {"color": "#d62728", "style": "solid", "label": "defeat", "penwidth": "2.5"},
    EdgeType.PREFERENCE: {"color": "#9467bd", "style": "dotted", "label": "prefers"},
    EdgeType.NORM_APPLICABILITY: {"color": "#8c564b", "style": "solid", "label": "applies"},
    EdgeType.STAKEHOLDER_OWNERSHIP: {"color": "#e377c2", "style": "solid", "label": "owned by"},
    EdgeType.CAUSAL_DEPENDENCY: {"color": "#17becf", "style": "solid", "label": "causes"},
    EdgeType.INTERVENTION: {"color": "#ff7f0e", "style": "bold", "label": "do"},
    EdgeType.DECISION_JUSTIFICATION: {"color": "#2ca02c", "style": "bold", "label": "justifies"},
    EdgeType.PROVENANCE: {"color": "#7f7f7f", "style": "dotted", "label": "provenance"},
}

STATUS_STYLE: Dict[NodeStatus, Dict[str, str]] = {
    NodeStatus.ACCEPTED: {"style": "bold", "marker": "ACCEPTED"},
    NodeStatus.REJECTED: {"style": "dashed", "marker": "REJECTED"},
    NodeStatus.UNDECIDED: {"style": "dotted", "marker": "UNDECIDED"},
    NodeStatus.INCOMPLETE: {"style": "dashed", "marker": "INCOMPLETE"},
    NodeStatus.VERIFIED: {"style": "bold", "marker": "VERIFIED"},
    NodeStatus.UNVERIFIED: {"style": "dotted", "marker": "UNVERIFIED"},
    NodeStatus.FAILED: {"style": "dashed", "marker": "FAILED"},
}

_NODE_TYPE_ORDER = {node_type: index for index, node_type in enumerate(NodeType)}
_EDGE_TYPE_ORDER = {edge_type: index for index, edge_type in enumerate(EdgeType)}
_STATUS_ORDER = {status: index for index, status in enumerate(NodeStatus)}


def node_style(node_type: NodeType, status: Optional[NodeStatus] = None) -> Dict[str, str]:
    style = dict(NODE_STYLE[node_type])
    if status is not None:
        status_style = STATUS_STYLE[status]
        style["style"] = f"{style['style']},{status_style['style']}"
        style["status"] = status_style["marker"]
        if status is NodeStatus.ACCEPTED or status is NodeStatus.VERIFIED:
            style["penwidth"] = "3"
    return style


def edge_style(edge_type: EdgeType) -> Dict[str, str]:
    return dict(EDGE_STYLE[edge_type])


# ---------------------------------------------------------------------------
# Themes
# ---------------------------------------------------------------------------


class VisualizationTheme(str, Enum):
    """Named, documented rendering themes for the unified engine."""

    SCIENTIFIC = "scientific"
    PRESENTATION = "presentation"
    COMPACT = "compact"
    DEBUG = "debug"
    ACCESSIBLE = "accessible"
    LEGACY = "legacy"


# Colour-blind-safe palette (Okabe-Ito).  Colour is redundant with shape,
# line style and label, so the graphs remain readable without colour.
_ACCESSIBLE_NODE_COLORS: Dict[NodeType, str] = {
    NodeType.OBSERVATION: "#56B4E9",
    NodeType.FACT: "#009E73",
    NodeType.NORM: "#CC79A7",
    NodeType.OBLIGATION: "#D55E00",
    NodeType.PERMISSION: "#009E73",
    NodeType.PROHIBITION: "#D55E00",
    NodeType.ARGUMENT: "#E69F00",
    NodeType.STAKEHOLDER: "#999999",
    NodeType.CAUSAL_VARIABLE: "#0072B2",
    NodeType.CANDIDATE_ACTION: "#999999",
    NodeType.SELECTED_ACTION: "#009E73",
    NodeType.OUTCOME: "#F0E442",
    NodeType.EVIDENCE: "#56B4E9",
    NodeType.CERTIFICATE: "#E69F00",
}

_ACCESSIBLE_EDGE_COLORS: Dict[EdgeType, str] = {
    EdgeType.LOGICAL_DERIVATION: "#009E73",
    EdgeType.ARGUMENTATIVE_SUPPORT: "#0072B2",
    EdgeType.ATTACK: "#D55E00",
    EdgeType.DEFEAT: "#D55E00",
    EdgeType.PREFERENCE: "#CC79A7",
    EdgeType.NORM_APPLICABILITY: "#999999",
    EdgeType.STAKEHOLDER_OWNERSHIP: "#CC79A7",
    EdgeType.CAUSAL_DEPENDENCY: "#0072B2",
    EdgeType.INTERVENTION: "#E69F00",
    EdgeType.DECISION_JUSTIFICATION: "#009E73",
    EdgeType.PROVENANCE: "#999999",
}


@dataclass(frozen=True)
class ThemeProfile:
    """Rendering parameters for a theme.

    ``fontsize`` is ``None`` for the default (scientific/legacy) profile so the
    historical DOT output is byte-for-byte preserved.  ``legend_detail`` is
    ``"full"``, ``"compact"`` or ``"none"``.
    """

    name: str
    fontname: str = "Helvetica"
    fontsize: Optional[int] = None
    rankdir: str = "LR"
    legend_detail: str = "full"
    show_attributes: bool = False
    node_colors: Dict[NodeType, str] = field(default_factory=dict)
    edge_colors: Dict[EdgeType, str] = field(default_factory=dict)


def theme_profile(theme: Any = None) -> ThemeProfile:
    """Return the profile for ``theme`` (``None`` means scientific)."""
    if theme is None:
        value = VisualizationTheme.SCIENTIFIC.value
    elif isinstance(theme, VisualizationTheme):
        value = theme.value
    else:
        value = str(theme).lower()
    if value == VisualizationTheme.SCIENTIFIC.value:
        return ThemeProfile(name=value)
    if value == VisualizationTheme.LEGACY.value:
        return ThemeProfile(name=value)
    if value == VisualizationTheme.PRESENTATION.value:
        return ThemeProfile(
            name=value, fontsize=18, legend_detail="compact"
        )
    if value == VisualizationTheme.COMPACT.value:
        return ThemeProfile(name=value, fontsize=9, legend_detail="compact")
    if value == VisualizationTheme.DEBUG.value:
        return ThemeProfile(
            name=value, fontsize=10, legend_detail="full", show_attributes=True
        )
    if value == VisualizationTheme.ACCESSIBLE.value:
        return ThemeProfile(
            name=value,
            fontsize=12,
            legend_detail="full",
            node_colors=dict(_ACCESSIBLE_NODE_COLORS),
            edge_colors=dict(_ACCESSIBLE_EDGE_COLORS),
        )
    raise VisualizationError(
        f"unknown visualization theme {theme!r}; supported: "
        + ", ".join(theme.value for theme in VisualizationTheme)
    )


# ---------------------------------------------------------------------------
# Intermediate representation
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class GraphNode:
    node_id: str
    node_type: NodeType
    label: str = ""
    status: Optional[NodeStatus] = None
    attributes: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.node_id:
            raise VisualizationError("node_id must be non-empty")
        if isinstance(self.node_type, str):
            object.__setattr__(self, "node_type", NodeType(self.node_type))
        if isinstance(self.status, str):
            object.__setattr__(self, "status", NodeStatus(self.status))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "node_type": self.node_type.value,
            "label": self.label,
            "status": self.status.value if self.status else None,
            "attributes": _jsonable(self.attributes),
        }


@dataclass(frozen=True)
class GraphEdge:
    source: str
    target: str
    edge_type: EdgeType
    label: str = ""
    attributes: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.source or not self.target:
            raise VisualizationError("edge source and target must be non-empty")
        if isinstance(self.edge_type, str):
            object.__setattr__(self, "edge_type", EdgeType(self.edge_type))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "target": self.target,
            "edge_type": self.edge_type.value,
            "label": self.label,
            "attributes": _jsonable(self.attributes),
        }


def _jsonable(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_jsonable(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return repr(value)


@dataclass
class ReasoningGraph:
    """Backend-independent graph consumed by every renderer."""

    graph_id: str
    view: str
    nodes: List[GraphNode] = field(default_factory=list)
    edges: List[GraphEdge] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    # -- construction -----------------------------------------------------
    def add_node(self, node: GraphNode) -> "ReasoningGraph":
        for existing in self.nodes:
            if existing.node_id == node.node_id:
                if existing == node:
                    return self
                raise VisualizationError(
                    f"duplicate node id {node.node_id!r} with different content"
                )
        self.nodes.append(node)
        return self

    def add_edge(self, edge: GraphEdge) -> "ReasoningGraph":
        for existing in self.edges:
            if (
                existing.source == edge.source
                and existing.target == edge.target
                and existing.edge_type == edge.edge_type
            ):
                return self
        self.edges.append(edge)
        return self

    # -- ordering ---------------------------------------------------------
    def sorted_nodes(self) -> List[GraphNode]:
        return sorted(
            self.nodes,
            key=lambda node: (_NODE_TYPE_ORDER[node.node_type], node.node_id),
        )

    def sorted_edges(self) -> List[GraphEdge]:
        return sorted(
            self.edges,
            key=lambda edge: (
                _EDGE_TYPE_ORDER[edge.edge_type],
                edge.source,
                edge.target,
            ),
        )

    # -- validation -------------------------------------------------------
    def validate(self) -> List[str]:
        issues: List[str] = []
        ids = [node.node_id for node in self.nodes]
        if len(ids) != len(set(ids)):
            issues.append("duplicate node ids")
        known = set(ids)
        for edge in self.edges:
            if edge.source not in known:
                issues.append(
                    f"edge {edge.edge_type.value} references unknown source "
                    f"{edge.source!r}"
                )
            if edge.target not in known:
                issues.append(
                    f"edge {edge.edge_type.value} references unknown target "
                    f"{edge.target!r}"
                )
        return issues

    # -- serialisation ----------------------------------------------------
    def to_dict(self) -> Dict[str, Any]:
        return {
            "graph_id": self.graph_id,
            "view": self.view,
            "nodes": [node.to_dict() for node in self.sorted_nodes()],
            "edges": [edge.to_dict() for edge in self.sorted_edges()],
            "metadata": _jsonable(self.metadata),
        }

    def to_json(self, indent: Optional[int] = None) -> str:
        return json.dumps(
            self.to_dict(), sort_keys=True, indent=indent, ensure_ascii=False
        )

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ReasoningGraph":
        if not isinstance(data, Mapping):
            raise VisualizationError("graph must be a mapping")
        graph = cls(
            graph_id=str(data.get("graph_id", "")),
            view=str(data.get("view", "")),
            metadata=dict(data.get("metadata", {}) or {}),
        )
        for node in data.get("nodes", []):
            graph.add_node(
                GraphNode(
                    node_id=str(node["node_id"]),
                    node_type=node["node_type"],
                    label=str(node.get("label", "")),
                    status=node.get("status"),
                    attributes=dict(node.get("attributes", {}) or {}),
                )
            )
        for edge in data.get("edges", []):
            graph.add_edge(
                GraphEdge(
                    source=str(edge["source"]),
                    target=str(edge["target"]),
                    edge_type=edge["edge_type"],
                    label=str(edge.get("label", "")),
                    attributes=dict(edge.get("attributes", {}) or {}),
                )
            )
        return graph

    # -- legend -----------------------------------------------------------
    def legend(self) -> Dict[str, List[Dict[str, Any]]]:
        used_nodes = sorted(
            {node.node_type for node in self.nodes},
            key=lambda node_type: _NODE_TYPE_ORDER[node_type],
        )
        used_edges = sorted(
            {edge.edge_type for edge in self.edges},
            key=lambda edge_type: _EDGE_TYPE_ORDER[edge_type],
        )
        used_statuses = sorted(
            {node.status for node in self.nodes if node.status is not None},
            key=lambda status: _STATUS_ORDER[status],
        )
        return {
            "nodes": [
                {
                    "element": node_type.value,
                    **NODE_STYLE[node_type],
                }
                for node_type in used_nodes
            ],
            "edges": [
                {
                    "element": edge_type.value,
                    **EDGE_STYLE[edge_type],
                }
                for edge_type in used_edges
            ],
            "statuses": [
                {
                    "element": status.value,
                    **STATUS_STYLE[status],
                }
                for status in used_statuses
            ],
        }

    # -- DOT --------------------------------------------------------------
    def to_dot(self, theme: Any = None) -> str:
        profile = theme_profile(theme)
        lines: List[str] = [
            f'digraph "{_dot_escape(self.graph_id)}" {{',
            f"  rankdir={profile.rankdir};",
        ]
        font_attributes = f'fontname="{profile.fontname}"'
        if profile.fontsize is not None:
            font_attributes += f', fontsize="{profile.fontsize}"'
        lines.append(f"  node [{font_attributes}];")
        lines.append(f"  edge [{font_attributes}];")
        for node in self.sorted_nodes():
            style = node_style(node.node_type, node.status)
            color = profile.node_colors.get(node.node_type, style["color"])
            label = f"{style['prefix']}: {node.label}"
            if node.status is not None:
                label += f"\n[{style['status']}]"
            if profile.show_attributes and node.attributes:
                for key in sorted(node.attributes):
                    label += f"\n{key}={node.attributes[key]}"
            attributes = [
                f'label="{_dot_escape(label)}"',
                f'shape={style["shape"]}',
                f'color="{color}"',
                f'style="{style["style"]}"',
            ]
            if "penwidth" in style:
                attributes.append(f'penwidth="{style["penwidth"]}"')
            lines.append(
                f'  "{_dot_escape(node.node_id)}" [{", ".join(attributes)}];'
            )
        for edge in self.sorted_edges():
            style = edge_style(edge.edge_type)
            color = profile.edge_colors.get(edge.edge_type, style["color"])
            label = edge.label or style["label"]
            attributes = [
                f'label="{_dot_escape(label)}"',
                f'color="{color}"',
                f'style="{style["style"]}"',
            ]
            if "penwidth" in style:
                attributes.append(f'penwidth="{style["penwidth"]}"')
            lines.append(
                f'  "{_dot_escape(edge.source)}" -> '
                f'"{_dot_escape(edge.target)}" [{", ".join(attributes)}];'
            )
        legend = self.legend()
        if profile.legend_detail == "none":
            lines.append("}")
            return "\n".join(lines) + "\n"
        if legend["nodes"] or legend["edges"] or legend["statuses"]:
            lines.append('  subgraph cluster_legend {')
            lines.append('    label="Legend";')
            lines.append('    style="rounded";')
            lines.append('    color="gray";')
            for index, entry in enumerate(legend["nodes"]):
                color = profile.node_colors.get(
                    NodeType(entry["element"]), entry["color"]
                )
                lines.append(
                    f'    "legend_node_{index}" [label="{_dot_escape(entry["prefix"] + ": " + entry["element"])}", '
                    f'shape={entry["shape"]}, color="{color}", '
                    f'style="{entry["style"]}"];'
                )
            for index, entry in enumerate(legend["edges"]):
                lines.append(
                    f'    "legend_edge_{index}" [label="{_dot_escape(entry["label"])}", '
                    f'shape=plaintext];'
                )
            if profile.legend_detail == "full":
                for index, entry in enumerate(legend["statuses"]):
                    lines.append(
                        f'    "legend_status_{index}" [label="{_dot_escape(entry["marker"])}", '
                        f'shape=plaintext];'
                    )
            lines.append("  }")
        lines.append("}")
        return "\n".join(lines) + "\n"

    # -- Mermaid ----------------------------------------------------------
    def to_mermaid(self) -> str:
        lines: List[str] = ["flowchart LR"]
        safe = {}
        for index, node in enumerate(self.sorted_nodes()):
            style = node_style(node.node_type, node.status)
            safe[node.node_id] = f"n{index}"
            label = f"{style['prefix']}: {node.label}"
            if node.status is not None:
                label += f" [{style['status']}]"
            lines.append(f'  n{index}["{_mermaid_escape(label)}"]')
            lines.append(
                f"  class n{index} {node.node_type.value}"
            )
        for edge in self.sorted_edges():
            style = edge_style(edge.edge_type)
            label = edge.label or style["label"]
            lines.append(
                f'  {safe[edge.source]} -->|"{_mermaid_escape(label)}"| {safe[edge.target]}'
            )
        for node_type in sorted(
            {node.node_type for node in self.nodes},
            key=lambda value: _NODE_TYPE_ORDER[value],
        ):
            style = NODE_STYLE[node_type]
            lines.append(
                f"  classDef {node_type.value} fill:{style['color']},stroke:#333;"
            )
        return "\n".join(lines) + "\n"


def _dot_escape(value: str) -> str:
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", "\\r")
        .replace("\n", "\\n")
        .replace("\t", " ")
    )


def _mermaid_escape(value: str) -> str:
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace('"', "#quot;")
        .replace("\r", " ")
        .replace("\n", " ")
    )


# ---------------------------------------------------------------------------
# Rendering backends
# ---------------------------------------------------------------------------


def render_graph(
    graph: ReasoningGraph,
    path: Union[str, Path],
    format: str = "svg",
    theme: Any = None,
) -> Path:
    """Render ``graph`` to ``path`` using the requested backend and theme.

    DOT, JSON and Mermaid are always available.  SVG, PNG and PDF require the
    Graphviz ``dot`` binary; when it is absent a clear
    :class:`BackendUnavailable` error is raised.  The optional Python
    ``graphviz`` package is not required.
    """
    issues = graph.validate()
    if issues:
        raise VisualizationError("; ".join(issues))
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fmt = format.lower()
    if fmt == "dot":
        destination.write_text(graph.to_dot(theme), encoding="utf-8")
        return destination
    if fmt == "json":
        destination.write_text(graph.to_json(indent=2), encoding="utf-8")
        return destination
    if fmt in {"mermaid", "mmd"}:
        destination.write_text(graph.to_mermaid(), encoding="utf-8")
        return destination
    if fmt in {"svg", "png", "pdf"}:
        binary = shutil.which("dot")
        if binary is None:
            raise BackendUnavailable(
                "Graphviz 'dot' binary is not available; install graphviz to "
                "render SVG, PNG or PDF. DOT, JSON and Mermaid output remain "
                "available without it."
            )
        try:
            subprocess.run(
                [binary, f"-T{fmt}", "-o", str(destination)],
                input=graph.to_dot(theme).encode("utf-8"),
                check=True,
                capture_output=True,
            )
        except (OSError, subprocess.CalledProcessError) as exc:
            raise VisualizationError(f"Graphviz rendering failed: {exc}") from exc
        return destination
    raise VisualizationError(
        f"unsupported render format {format!r}; supported: dot, json, mermaid, "
        "svg, png, pdf"
    )
