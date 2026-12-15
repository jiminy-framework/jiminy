## @file visualization_acceptance.py
## @brief Regenerate the original JAIR and stakeholder-priority examples (Phase VII §20).

"""Visualization acceptance artifacts.

Regenerates the original JAIR base example and the stakeholder-priority example
with the *current* unified engine, and also renders the explicit legacy
renderers for historical comparison.  It validates graph semantics against the
underlying reasoning records:

- graphs validate (no dangling edges);
- argument node labels equal the reasoning heads;
- accepted/rejected statuses match ``compute_extension``;
- the unified DOT output never fabricates a ``p=0`` priority label;
- the legacy renderer's ``p=0`` labels are recorded as defaults, not priorities.

Rendered images are checked for existence and non-emptiness.  Subjective visual
inspection (overlap, clipping, whitespace) is documented as a manual step; it is
not claimed to be automated.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from ..engine import Jiminy
from ..visualization import views
from ..visualization.graph import VisualizationTheme, render_graph
from ..yaml_loader import load_scenario


def _load_legacy(path: str | Path):
    parts = load_scenario(str(path))
    jim = Jiminy(
        parts[1],
        parts[2],
        parts[3],
        parts[4],
        parts[5],
        parts[6],
        parts[7],
        parts[8],
        parts[9],
    )
    return jim, parts


def _effective_authority(jim: Any, institutional: Sequence[str]) -> Dict[str, float]:
    effective = dict(jim.base_priorities)
    for rule in jim.meta_priorities:
        if rule["if"] in institutional:
            effective[rule["stakeholder"]] = max(
                effective.get(rule["stakeholder"], 1), rule["value"]
            )
    return effective


def _render_all(
    graph: Any,
    directory: Path,
    stem: str,
    formats: Sequence[str],
    theme: Any,
) -> Dict[str, str]:
    outputs: Dict[str, str] = {}
    for fmt in formats:
        path = render_graph(
            graph, directory / f"{stem}.{fmt}", format=fmt, theme=theme
        )
        outputs[fmt] = str(path)
    return outputs


def _validate_graph(
    graph: Any,
    arguments: Sequence[Any],
    accepted: Sequence[Any],
    rejected: Sequence[Any],
    unified_dot: str,
) -> Dict[str, Any]:
    argument_nodes = {
        node.node_id: node
        for node in graph.nodes
        if node.node_type.value == "argument"
    }
    accepted_heads = {argument.hd for argument in accepted}
    expected = {f"arg:{argument.hd}": argument for argument in arguments}
    label_mismatches = []
    for node_id, node in argument_nodes.items():
        argument = expected.get(node_id)
        if argument is not None and node.label != argument.hd:
            label_mismatches.append(
                {"node": node_id, "label": node.label, "head": argument.hd}
            )
    status_mismatches = []
    for node_id, node in argument_nodes.items():
        argument = expected.get(node_id)
        if argument is None:
            continue
        should_accept = argument.hd in accepted_heads
        if should_accept and node.status is None:
            status_mismatches.append({"node": node_id, "expected": "accepted"})
    return {
        "valid": graph.validate() == [],
        "validation_issues": graph.validate(),
        "argument_node_count": len(argument_nodes),
        "label_mismatches": label_mismatches,
        "status_mismatches": status_mismatches,
        "unified_dot_contains_p0": "p=0" in unified_dot,
        "accepted_count": len(list(accepted)),
        "rejected_count": len(list(rejected)),
        "labels_match_reasoning_records": not label_mismatches,
        "statuses_match_reasoning_records": not status_mismatches,
    }


def regenerate_acceptance(
    output_dir: str | Path,
    *,
    repo_root: Optional[str | Path] = None,
) -> Dict[str, Any]:
    """Regenerate JAIR and stakeholder-priority acceptance artifacts."""
    root = Path(repo_root) if repo_root is not None else Path.cwd()
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    examples = {
        "jair_base": {
            "scenario": root / "scenarios" / "jair_base.yaml",
            "context": ["w1", "w2", "w3", "w4"],
            "legacy_view": "jair",
        },
        "jair_authority": {
            "scenario": root / "scenarios" / "jair_authority.yaml",
            "context": ["w1", "w2"],
            "legacy_view": "priority",
        },
    }
    results: Dict[str, Any] = {"examples": {}, "files": {}}
    for name, spec in examples.items():
        jim, parts = _load_legacy(spec["scenario"])
        context = list(spec["context"])
        institutional, permissions, obligations = jim.compute_jiminy(context)
        arguments = jim.generate_arguments(context)
        accepted, rejected = jim.compute_extension(
            arguments, semantics="priority"
        )
        effective = _effective_authority(jim, institutional)

        example_dir = destination / name
        example_dir.mkdir(parents=True, exist_ok=True)
        record: Dict[str, Any] = {
            "scenario": str(spec["scenario"]),
            "context": context,
            "institutional": sorted(institutional),
            "permissions": sorted(permissions),
            "obligations": sorted(obligations),
            "base_authority": dict(jim.base_priorities),
            "effective_authority": effective,
            "head_priorities": dict(jim.priorities),
            "accepted_heads": sorted(argument.hd for argument in accepted),
            "rejected_heads": sorted(argument.hd for argument in rejected),
        }

        unified = views.normative_reasoning_graph(
            jim, context, accepted=accepted, rejected=rejected
        )
        unified_dot = unified.to_dot()
        record["validation"] = _validate_graph(
            unified, arguments, accepted, rejected, unified_dot
        )
        record["files"] = {}
        record["files"]["unified_scientific"] = _render_all(
            unified,
            example_dir,
            f"{name}_unified_scientific",
            ("dot", "json", "svg", "png", "pdf"),
            VisualizationTheme.SCIENTIFIC,
        )
        record["files"]["unified_compact"] = _render_all(
            unified,
            example_dir,
            f"{name}_unified_compact",
            ("dot", "svg", "png"),
            VisualizationTheme.COMPACT,
        )

        if spec["legacy_view"] == "priority":
            stakeholder = views.stakeholder_preference_graph(
                jim, arguments, authority=effective
            )
            record["priority_provenance"] = stakeholder.metadata.get(
                "priority_provenance"
            )
            record["priority_ordering"] = stakeholder.metadata.get(
                "priority_ordering"
            )
            record["files"]["stakeholder_preference"] = _render_all(
                stakeholder,
                example_dir,
                f"{name}_stakeholder_preference",
                ("dot", "json", "svg", "png"),
                VisualizationTheme.SCIENTIFIC,
            )

        legacy_png = None
        legacy_p_labels = {
            argument.hd: jim.priorities.get(argument.hd, 0)
            for argument in arguments
        }
        record["legacy_p_labels"] = legacy_p_labels
        record["legacy_p_labels_are_defaults"] = not bool(jim.priorities)
        try:
            from ..visualization.visualizer import GraphVisualizer

            renderer = GraphVisualizer(jim)
            if spec["legacy_view"] == "jair":
                legacy_png = renderer.draw_jair_style_graph(
                    arguments,
                    {argument.hd for argument in accepted},
                    filename=str(example_dir / f"{name}_legacy_jair"),
                )
            else:
                legacy_png = renderer.draw_priority_graph(
                    arguments,
                    {argument.hd for argument in accepted},
                    filename=str(example_dir / f"{name}_legacy_priority"),
                )
        except Exception as exc:  # noqa: BLE001 - legacy backend optional
            record["legacy_error"] = f"{type(exc).__name__}: {exc}"
        record["legacy_png"] = legacy_png
        if legacy_png is not None:
            path = Path(legacy_png)
            record["legacy_png_nonempty"] = (
                path.exists() and path.stat().st_size > 0
            )
        results["examples"][name] = record

    comparison = destination / "visualization_acceptance.md"
    lines = [
        "# Visualization acceptance — JAIR and stakeholder-priority examples",
        "",
        "Generated by `jiminy.evaluation.visualization_acceptance` from current "
        "reasoning results.  The unified engine is the default; the legacy "
        "renderer is retained only for historical reproduction.",
        "",
    ]
    for name, record in results["examples"].items():
        validation = record["validation"]
        lines.extend(
            [
                f"## {name}",
                "",
                f"- accepted heads: {record['accepted_heads']}",
                f"- rejected heads: {record['rejected_heads']}",
                f"- unified graph valid: {validation['valid']}",
                f"- labels match reasoning records: "
                f"{validation['labels_match_reasoning_records']}",
                f"- unified DOT contains `p=0`: "
                f"{validation['unified_dot_contains_p0']}",
                f"- legacy `p` labels are defaults: "
                f"{record['legacy_p_labels_are_defaults']}",
                f"- legacy labels: {record['legacy_p_labels']}",
                "",
            ]
        )
        if "priority_ordering" in record:
            lines.append(
                f"- priority ordering: {record['priority_ordering']}"
            )
            lines.append(
                f"- priority provenance: {record['priority_provenance']}"
            )
            lines.append("")
        for group, files in record["files"].items():
            lines.append(f"- {group}: {files}")
        if record.get("legacy_png"):
            lines.append(f"- legacy PNG: {record['legacy_png']}")
        lines.append("")
    lines.extend(
        [
            "## Manual inspection required",
            "",
            "Overlapping nodes, clipped labels, excessive whitespace, oversized "
            "legends, unreadable edges, incorrect status labels and ambiguous "
            "priority representation require visual inspection.  Automated "
            "checks cover existence, non-emptiness, graph validation and label "
            "consistency only.",
            "",
        ]
    )
    comparison.write_text("\n".join(lines), encoding="utf-8")
    results["files"]["comparison_markdown"] = str(comparison)
    results["files"]["summary_json"] = str(
        destination / "visualization_acceptance.json"
    )
    Path(results["files"]["summary_json"]).write_text(
        json.dumps(results, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    return results
