#!/usr/bin/env python3
"""Generate reproducible figures (SVG and PDF) from processed results."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Dict, List

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

COLORS = {
    "blue": "#1f77b4",
    "orange": "#ff7f0e",
    "green": "#2ca02c",
    "red": "#d62728",
    "purple": "#9467bd",
    "teal": "#17becf",
    "gray": "#7f7f7f",
}


def _read_csv(path: Path) -> List[Dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _save(fig, name: str, figures_dir: Path) -> None:
    figures_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(figures_dir / f"{name}.svg", bbox_inches="tight")
    fig.savefig(figures_dir / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def _box(ax, xy, width, height, text, color):
    box = FancyBboxPatch(
        xy,
        width,
        height,
        boxstyle="round,pad=0.02",
        linewidth=1.2,
        edgecolor="#333333",
        facecolor=color,
        alpha=0.85,
    )
    ax.add_patch(box)
    ax.text(
        xy[0] + width / 2,
        xy[1] + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=8,
        color="black",
        wrap=True,
    )


def _arrow(ax, start, end):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="->",
            mutation_scale=10,
            linewidth=1.1,
            color="#444444",
        )
    )


def figure_architecture(figures_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("JIMINY framework architecture", fontsize=11)
    _box(ax, (0.2, 3.7), 2.2, 1.4, "Normative\nreasoning\n(Jiminy/JAIR)", COLORS["blue"])
    _box(ax, (2.8, 3.7), 2.2, 1.4, "Structured\nargumentation\n(ASPIC+)", COLORS["orange"])
    _box(ax, (5.4, 3.7), 2.2, 1.4, "Structural\ncausal models\n(SCM)", COLORS["teal"])
    _box(ax, (3.8, 1.6), 2.4, 1.1, "Decision\ncoordination", COLORS["green"])
    _box(ax, (7.9, 3.7), 1.9, 1.4, "Unified\nexplanations", COLORS["purple"])
    _box(ax, (7.9, 1.6), 1.9, 1.1, "Verification\nand certificates", COLORS["red"])
    _box(ax, (0.2, 0.2), 3.2, 0.9, "Accountability, replay and provenance", COLORS["gray"])
    _box(ax, (3.8, 0.2), 3.2, 0.9, "Unified visualization (12 views)", COLORS["gray"])
    _arrow(ax, (2.4, 4.4), (2.8, 4.4))
    _arrow(ax, (5.0, 4.4), (5.4, 4.4))
    _arrow(ax, (1.3, 3.7), (4.4, 2.7))
    _arrow(ax, (6.5, 3.7), (5.6, 2.7))
    _arrow(ax, (4.9, 2.7), (7.9, 4.4))
    _arrow(ax, (7.0, 4.4), (7.9, 2.2))
    _arrow(ax, (5.0, 1.6), (1.8, 1.1))
    _arrow(ax, (5.6, 1.6), (5.4, 1.1))
    _save(fig, "fig01_framework_architecture", figures_dir)


def figure_workflow(figures_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(9, 2.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2)
    ax.axis("off")
    ax.set_title("Reasoning and verification workflow", fontsize=11)
    steps = [
        "Scenario and\nobservations",
        "Causal\nprediction",
        "Normative\nevaluation",
        "Argument\nconstruction",
        "Decision",
        "Explanations",
        "Verification",
        "Accountability",
    ]
    width = 1.05
    gap = 0.15
    for index, step in enumerate(steps):
        x = 0.15 + index * (width + gap)
        _box(ax, (x, 0.6), width, 0.8, step, COLORS["blue"] if index < 5 else COLORS["purple"])
        if index < len(steps) - 1:
            _arrow(ax, (x + width, 1.0), (x + width + gap, 1.0))
    _save(fig, "fig02_reasoning_workflow", figures_dir)


def figure_ablation(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "ablation_summary.csv")
    configs = [row["configuration"] for row in rows]
    durations = [float(row["mean_duration_seconds"] or 0) for row in rows]
    errors = [int(row["errors"] or 0) for row in rows]
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.2))
    axes[0].bar(configs, durations, color=COLORS["blue"])
    axes[0].set_title("Mean run duration by configuration")
    axes[0].set_xlabel("Configuration")
    axes[0].set_ylabel("Seconds")
    axes[0].set_ylim(bottom=0)
    axes[1].bar(configs, errors, color=COLORS["red"])
    axes[1].set_title("Recorded errors by configuration")
    axes[1].set_xlabel("Configuration")
    axes[1].set_ylabel("Runs with errors")
    axes[1].set_ylim(bottom=0)
    fig.tight_layout()
    _save(fig, "fig03_ablation_comparison", figures_dir)


def figure_decision(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "decision_overall.csv")
    row = rows[0]
    labels = [
        "Normatively\nacceptable",
        "Causally\neffective",
        "Argumentatively\njustified",
        "Abstention",
        "Avoidable adverse\noutcome",
    ]
    keys = [
        "normatively_acceptable_rate",
        "causally_effective_rate",
        "argumentatively_justified_rate",
        "abstention_rate",
        "avoidable_adverse_outcome_rate",
    ]
    values = [float(row[key]) for key in keys]
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.bar(labels, values, color=[COLORS["green"], COLORS["teal"], COLORS["orange"], COLORS["gray"], COLORS["red"]])
    ax.set_ylim(0, 1)
    ax.set_ylabel("Rate")
    ax.set_title("Decision-evaluation categories (scenario-relative)")
    fig.tight_layout()
    _save(fig, "fig04_decision_correctness", figures_dir)


def figure_norm_violations(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "decision_summary.csv")
    by_variant: Dict[str, List[int]] = {}
    for row in rows:
        variant = row["variant"]
        if row.get("violations") in ("", None):
            continue
        count = len(json.loads(row["violations"]))
        by_variant.setdefault(variant, []).append(count)
    labels = sorted(by_variant)
    means = [sum(by_variant[label]) / len(by_variant[label]) for label in labels]
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.bar(labels, means, color=COLORS["red"])
    ax.set_ylabel("Mean norm violations")
    ax.set_title("Norm violations by decision variant")
    ax.set_ylim(bottom=0)
    plt.xticks(rotation=25, ha="right")
    fig.tight_layout()
    _save(fig, "fig05_norm_violations", figures_dir)


def figure_explanation_coverage(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "ablation_summary.csv")
    configs = [row["configuration"] for row in rows]
    coverage = [
        len((row.get("explanation_kinds_available") or "").split(","))
        if row.get("explanation_kinds_available")
        else 0
        for row in rows
    ]
    fig, ax = plt.subplots(figsize=(6.5, 3))
    ax.bar(configs, coverage, color=COLORS["purple"])
    ax.set_ylabel("Explanation kinds available")
    ax.set_xlabel("Configuration")
    ax.set_title("Explanation coverage by configuration")
    ax.set_ylim(0, 9)
    fig.tight_layout()
    _save(fig, "fig06_explanation_coverage", figures_dir)


def figure_verification(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "certificate_summary.csv")
    labels = [row["certificate_kind"] for row in rows]
    detection = [
        (float(row["tampering_detected"]) / float(row["count"]))
        if float(row["count"])
        else 0
        for row in rows
    ]
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.bar(labels, detection, color=COLORS["green"])
    ax.set_ylabel("Tampering-detection rate")
    ax.set_title("Certificate tampering detection")
    ax.set_ylim(0, 1.05)
    plt.xticks(rotation=30, ha="right")
    fig.tight_layout()
    _save(fig, "fig07_verification_success", figures_dir)


def figure_certificate_size(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "certificate_summary.csv")
    labels = [row["certificate_kind"] for row in rows]
    sizes = [float(row["mean_size_bytes"] or 0) for row in rows]
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.bar(labels, sizes, color=COLORS["orange"])
    ax.set_ylabel("Mean certificate size (bytes)")
    ax.set_title("Certificate size by kind")
    ax.set_ylim(bottom=0)
    plt.xticks(rotation=30, ha="right")
    fig.tight_layout()
    _save(fig, "fig08_certificate_size", figures_dir)


def figure_certificate_time(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "certificate_summary.csv")
    labels = [row["certificate_kind"] for row in rows]
    generation = [float(row["mean_generation_seconds"] or 0) for row in rows]
    verification = [float(row["mean_verification_seconds"] or 0) for row in rows]
    import numpy as np

    positions = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.bar(positions - 0.2, generation, width=0.4, label="generation", color=COLORS["blue"])
    ax.bar(positions + 0.2, verification, width=0.4, label="verification", color=COLORS["red"])
    ax.set_xticks(positions)
    ax.set_xticklabels(labels, rotation=30, ha="right")
    ax.set_ylabel("Mean seconds")
    ax.set_title("Certificate generation and verification time")
    ax.set_ylim(bottom=0)
    ax.legend()
    fig.tight_layout()
    _save(fig, "fig09_certificate_time", figures_dir)


def figure_robustness(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "robustness_summary.csv")
    labels = [row["perturbation"] for row in rows]
    changes = [int(row["selection_changes"] or 0) for row in rows]
    errors = [int(row["errors"] or 0) for row in rows]
    import numpy as np

    positions = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.bar(positions - 0.2, changes, width=0.4, label="selection changes", color=COLORS["orange"])
    ax.bar(positions + 0.2, errors, width=0.4, label="errors", color=COLORS["red"])
    ax.set_xticks(positions)
    ax.set_xticklabels(labels, rotation=30, ha="right")
    ax.set_ylabel("Scenarios")
    ax.set_title("Robustness under controlled perturbations")
    ax.set_ylim(bottom=0)
    ax.legend()
    fig.tight_layout()
    _save(fig, "fig10_robustness", figures_dir)


def _scalability_series(rows: List[Dict[str, Any]], labels: List[str], key: str):
    series = {}
    for label in labels:
        points = [
            (int(row["size"]), float(row[key]))
            for row in rows
            if row["label"] == label and row.get(key) not in (None, "", "None")
        ]
        series[label] = sorted(points)
    return series


def figure_runtime(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "scalability_summary.csv")
    fig, axes = plt.subplots(2, 2, figsize=(9, 6))
    groups = [
        ("aspic", ["aspic:chain_strict", "aspic:branching", "aspic:density", "aspic:preferences"], axes[0][0]),
        ("causal", ["causal:chain"], axes[0][1]),
        ("certificates", ["certificates:aspic", "certificates:causal"], axes[1][0]),
        ("decision", ["decision"], axes[1][1]),
    ]
    for title, labels, ax in groups:
        series = _scalability_series(rows, labels, "duration_seconds")
        for label, points in series.items():
            if not points:
                continue
            xs, ys = zip(*points)
            ax.plot(xs, ys, marker="o", label=label)
        ax.set_title(f"{title.capitalize()} runtime scalability")
        ax.set_xlabel("Problem size")
        ax.set_ylabel("Seconds")
        ax.set_ylim(bottom=0)
        if any(series.values()):
            ax.legend(fontsize=7)
    fig.tight_layout()
    _save(fig, "fig11_runtime_scalability", figures_dir)


def figure_memory(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "scalability_summary.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    for title, labels, ax in (
        ("ASPIC+", ["aspic:chain_strict", "aspic:branching", "aspic:density"], axes[0]),
        ("Causal and certificates", ["causal:chain", "certificates:aspic", "certificates:causal"], axes[1]),
    ):
        series = _scalability_series(rows, labels, "peak_memory_bytes")
        for label, points in series.items():
            if not points:
                continue
            xs, ys = zip(*points)
            ax.plot(xs, [value / 1024 for value in ys], marker="o", label=label)
        ax.set_title(f"{title} peak traced memory")
        ax.set_xlabel("Problem size")
        ax.set_ylabel("KiB")
        ax.set_ylim(bottom=0)
        if any(series.values()):
            ax.legend(fontsize=7)
    fig.tight_layout()
    _save(fig, "fig12_memory_scalability", figures_dir)


def figure_accountability(processed_dir: Path, figures_dir: Path) -> None:
    rows = _read_csv(processed_dir / "robustness_summary.csv")
    selected = [
        row for row in rows
        if row["perturbation"] in {"certificate_tamper", "provenance_tamper"}
    ]
    labels = [row["perturbation"] for row in selected]
    detection = [
        (float(row["detected"]) / float(row["applicable"]))
        if float(row.get("applicable") or 0)
        else 0
        for row in selected
    ]
    fig, ax = plt.subplots(figsize=(5.5, 3))
    ax.bar(labels, detection, color=COLORS["teal"])
    ax.set_ylabel("Detection rate")
    ax.set_title("Certificate and provenance tampering detection")
    ax.set_ylim(0, 1.05)
    fig.tight_layout()
    _save(fig, "fig13_accountability_replay", figures_dir)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--processed-dir", default="experiments/processed_results")
    parser.add_argument("--figures-dir", default="experiments/figures")
    args = parser.parse_args(argv)
    processed_dir = Path(args.processed_dir)
    figures_dir = Path(args.figures_dir)
    figure_architecture(figures_dir)
    figure_workflow(figures_dir)
    figure_ablation(processed_dir, figures_dir)
    figure_decision(processed_dir, figures_dir)
    figure_norm_violations(processed_dir, figures_dir)
    figure_explanation_coverage(processed_dir, figures_dir)
    figure_verification(processed_dir, figures_dir)
    figure_certificate_size(processed_dir, figures_dir)
    figure_certificate_time(processed_dir, figures_dir)
    figure_robustness(processed_dir, figures_dir)
    figure_runtime(processed_dir, figures_dir)
    figure_memory(processed_dir, figures_dir)
    figure_accountability(processed_dir, figures_dir)
    print(f"figures written to {figures_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
