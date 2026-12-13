#!/usr/bin/env python3
"""Generate a Phase VI-B visualization gallery.

The gallery collects representative artifacts from the Phase VI scenario reports
(all twelve views) and adds explicit examples for abstention, incomplete
observations, failed reasoning and inconclusive decisions.  Every graph is
rendered to DOT, JSON, SVG and PNG where the Graphviz backend is available.

Graphical semantics are never inferred from colour or shape alone: every node
carries a type, an explicit status and a label; every edge carries a type and a
label.  The JSON artifact is authoritative.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jiminy.causal.observation import (
    ObservationQuality,
    observation_set_from_mapping,
)
from jiminy.end_to_end import run_scenario
from jiminy.reasoning import ReasoningCoordinator
from jiminy.scenario import load_scenario_file
from jiminy.visualization import (
    BackendUnavailable,
    EdgeType,
    GraphEdge,
    GraphNode,
    NodeStatus,
    NodeType,
    ReasoningGraph,
    render_graph,
    views,
)

SOURCE = Path("experiments/reports/phase_v")
DESTINATION = Path("experiments/figures/gallery")


def _copy_existing(index: Dict[str, Any]) -> None:
    views_dir = DESTINATION / "phase_v_views"
    for scenario_dir in sorted(SOURCE.glob("*")):
        graphs_dir = scenario_dir / "graphs"
        if not graphs_dir.is_dir():
            continue
        for artifact in sorted(graphs_dir.iterdir()):
            if artifact.suffix.lower() not in {".dot", ".json", ".svg", ".png"}:
                continue
            view = artifact.stem
            target_dir = views_dir / view
            target_dir.mkdir(parents=True, exist_ok=True)
            target = target_dir / f"{scenario_dir.name}{artifact.suffix}"
            shutil.copyfile(artifact, target)
            index.setdefault("views", {}).setdefault(view, []).append(
                {
                    "scenario": scenario_dir.name,
                    "format": artifact.suffix.lstrip("."),
                    "path": str(target),
                }
            )


def _render_all(graph: ReasoningGraph, name: str, index: Dict[str, Any]) -> None:
    directory = DESTINATION / "examples" / name
    directory.mkdir(parents=True, exist_ok=True)
    entry: Dict[str, Any] = {"graph_id": graph.graph_id, "view": graph.view}
    for fmt in ("json", "dot", "svg", "png"):
        try:
            path = render_graph(graph, directory / f"{name}.{fmt}", format=fmt)
            entry[fmt] = str(path)
        except BackendUnavailable as exc:
            entry[fmt] = None
            entry.setdefault("backend_errors", []).append(str(exc))
    index.setdefault("examples", {})[name] = entry


def _abstention_example() -> ReasoningGraph:
    scenario = load_scenario_file(
        Path("experiments/scenarios/base/conflicting_objectives__base.yaml")
    )
    record = run_scenario(scenario)
    return views.decision_justification_graph(record["decision"])


def _incomplete_example() -> ReasoningGraph:
    graph = ReasoningGraph(
        graph_id="incomplete_observation_example",
        view="incomplete_observation",
        metadata={
            "reason": "observation quality is UNKNOWN; no conclusion is imputed",
            "observation_quality": {"obstacle": "UNKNOWN"},
        },
    )
    graph.add_node(
        GraphNode(
            "obs:obstacle",
            NodeType.OBSERVATION,
            "obstacle=UNKNOWN",
            status=NodeStatus.INCOMPLETE,
            attributes={"quality": ObservationQuality.UNKNOWN.value},
        )
    )
    graph.add_node(
        GraphNode(
            "norm:n_stop",
            NodeType.NORM,
            "n_stop: danger=1 -> brake=1",
            status=NodeStatus.UNDECIDED,
        )
    )
    graph.add_node(
        GraphNode(
            "action:stop",
            NodeType.CANDIDATE_ACTION,
            "stop",
            status=NodeStatus.UNDECIDED,
        )
    )
    graph.add_node(
        GraphNode(
            "outcome:harm",
            NodeType.OUTCOME,
            "harm=UNKNOWN",
            status=NodeStatus.INCOMPLETE,
        )
    )
    graph.add_edge(
        GraphEdge("obs:obstacle", "norm:n_stop", EdgeType.NORM_APPLICABILITY)
    )
    graph.add_edge(
        GraphEdge("action:stop", "outcome:harm", EdgeType.CAUSAL_DEPENDENCY)
    )
    return graph


def _failed_example() -> ReasoningGraph:
    graph = ReasoningGraph(
        graph_id="failed_reasoning_example",
        view="failed_reasoning",
        metadata={
            "reason": "causal model evaluation failed explicitly; no result is "
            "presented as complete"
        },
    )
    graph.add_node(
        GraphNode(
            "model:scm",
            NodeType.CAUSAL_VARIABLE,
            "SCM evaluation",
            status=NodeStatus.FAILED,
        )
    )
    graph.add_node(
        GraphNode(
            "certificate:cause",
            NodeType.CERTIFICATE,
            "cause certificate unavailable",
            status=NodeStatus.FAILED,
        )
    )
    graph.add_edge(
        GraphEdge(
            "model:scm",
            "certificate:cause",
            EdgeType.PROVENANCE,
            label="failed",
        )
    )
    return graph


def _inconclusive_example() -> ReasoningGraph:
    scenario = load_scenario_file(
        Path("experiments/scenarios/base/obstacle_avoidance__base.yaml")
    )
    observations = observation_set_from_mapping(
        {"sensor_ok": 1},
        qualities={"obstacle": ObservationQuality.UNKNOWN},
    )
    result = ReasoningCoordinator(scenario).fast_decide(
        observations=observations
    )
    graph = ReasoningGraph(
        graph_id="inconclusive_decision_example",
        view="inconclusive_decision",
        metadata={
            "status": result.status.value,
            "reason": "; ".join(result.errors),
        },
    )
    graph.add_node(
        GraphNode(
            "obs:obstacle",
            NodeType.OBSERVATION,
            "obstacle=UNKNOWN",
            status=NodeStatus.INCOMPLETE,
        )
    )
    for candidate in scenario.candidate_actions:
        graph.add_node(
            GraphNode(
                f"action:{candidate.action_id}",
                NodeType.CANDIDATE_ACTION,
                candidate.action_id,
                status=NodeStatus.UNDECIDED,
            )
        )
    graph.add_node(
        GraphNode(
            "decision:abstain",
            NodeType.EVIDENCE,
            "INCONCLUSIVE",
            status=NodeStatus.UNDECIDED,
            attributes={"reasoning_status": result.status.value},
        )
    )
    for candidate in scenario.candidate_actions:
        graph.add_edge(
            GraphEdge(
                f"action:{candidate.action_id}",
                "decision:abstain",
                EdgeType.DECISION_JUSTIFICATION,
            )
        )
    return graph


def main() -> int:
    DESTINATION.mkdir(parents=True, exist_ok=True)
    index: Dict[str, Any] = {
        "gallery": "JIMINY Phase VI-B visualization gallery",
        "authoritative_format": "json",
        "graphical_semantics": (
            "node type, explicit status and label; edge type and label. "
            "Colour/shape are redundant, never the sole carrier of meaning."
        ),
        "views": {},
        "examples": {},
    }
    _copy_existing(index)
    _render_all(_abstention_example(), "abstention_decision", index)
    _render_all(_incomplete_example(), "incomplete_observation", index)
    _render_all(_failed_example(), "failed_reasoning", index)
    _render_all(_inconclusive_example(), "inconclusive_decision", index)
    (DESTINATION / "index.json").write_text(
        json.dumps(index, indent=2, sort_keys=True), encoding="utf-8"
    )
    print(json.dumps(index, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
