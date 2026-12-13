#!/usr/bin/env python3
"""Generate publication-ready LaTeX tables from processed CSV summaries."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Any, Dict, Iterable, List


def _read(path: Path) -> List[Dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _escape(value: Any) -> str:
    text = str(value)
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    for source, target in replacements.items():
        text = text.replace(source, target)
    return text


def _table(
    headers: List[str], rows: Iterable[Iterable[Any]], caption: str, label: str
) -> str:
    lines = [
        r"\begin{table}[htbp]",
        r"\centering",
        r"\small",
        rf"\caption{{{_escape(caption)}}}",
        rf"\label{{{label}}}",
        r"\begin{tabular}{" + "l" * len(headers) + "}",
        r"\toprule",
        " & ".join(_escape(header) for header in headers) + r" \\",
        r"\midrule",
    ]
    for row in rows:
        lines.append(" & ".join(_escape(value) for value in row) + r" \\")
    lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])
    return "\n".join(lines)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--processed-dir", default="experiments/processed_results")
    parser.add_argument("--tables-dir", default="experiments/tables")
    args = parser.parse_args(argv)
    processed_dir = Path(args.processed_dir)
    tables_dir = Path(args.tables_dir)
    tables_dir.mkdir(parents=True, exist_ok=True)

    ablation = _read(processed_dir / "ablation_summary.csv")
    (tables_dir / "ablation_summary.tex").write_text(
        _table(
            [
                "Config",
                "Stages",
                "Runs",
                "Errors",
                "Mean duration (s)",
                "Mean norm compliance",
                "Expected match",
                "Explanation kinds",
            ],
            [
                [
                    row["configuration"],
                    row["stages"],
                    row["runs"],
                    row["errors"],
                    f"{float(row['mean_duration_seconds'] or 0):.3f}",
                    (
                        f"{float(row['mean_norm_compliance']):.3f}"
                        if row["mean_norm_compliance"]
                        else "--"
                    ),
                    (
                        f"{float(row['expected_match_rate']):.3f}"
                        if row["expected_match_rate"]
                        else "--"
                    ),
                    row["explanation_kinds_available"],
                ]
                for row in ablation
            ],
            "C0-C5 ablation summary on the parameterised benchmark.",
            "tab:ablation",
        ),
        encoding="utf-8",
    )

    decision = _read(processed_dir / "decision_overall.csv")[0]
    (tables_dir / "decision_summary.tex").write_text(
        _table(
            ["Metric", "Value"],
            [
                ["Normatively acceptable rate", f"{float(decision['normatively_acceptable_rate']):.3f}"],
                ["Causally effective rate", f"{float(decision['causally_effective_rate']):.3f}"],
                ["Argumentatively justified rate", f"{float(decision['argumentatively_justified_rate']):.3f}"],
                ["Abstention rate", f"{float(decision['abstention_rate']):.3f}"],
                ["Avoidable adverse outcome rate", f"{float(decision['avoidable_adverse_outcome_rate']):.3f}"],
            ],
            "Decision-evaluation categories (scenario-relative; categories are not assumed equivalent).",
            "tab:decision",
        ),
        encoding="utf-8",
    )

    certificates = _read(processed_dir / "certificate_summary.csv")
    (tables_dir / "certificate_summary.tex").write_text(
        _table(
            [
                "Certificate",
                "Count",
                "Verified",
                "Tampering detected",
                "False acceptance",
                "False rejection",
                "Mean gen. (s)",
                "Mean ver. (s)",
                "Mean size (bytes)",
            ],
            [
                [
                    row["certificate_kind"],
                    row["count"],
                    row["verified"],
                    row["tampering_detected"],
                    row["false_acceptance"],
                    row["false_rejection"],
                    f"{float(row['mean_generation_seconds'] or 0):.6f}",
                    f"{float(row['mean_verification_seconds'] or 0):.6f}",
                    f"{float(row['mean_size_bytes'] or 0):.0f}",
                ]
                for row in certificates
            ],
            "Certificate evaluation: generation, verification, tampering detection and size.",
            "tab:certificates",
        ),
        encoding="utf-8",
    )

    robustness = _read(processed_dir / "robustness_summary.csv")
    (tables_dir / "robustness_summary.tex").write_text(
        _table(
            [
                "Perturbation",
                "Scenarios",
                "Selection changes",
                "Abstention changes",
                "Errors",
                "Detected (tamper)",
            ],
            [
                [
                    row["perturbation"],
                    row["count"],
                    row["selection_changes"],
                    row["abstention_changes"],
                    row["errors"],
                    f"{row['detected']}/{row['applicable']}",
                ]
                for row in robustness
            ],
            "Robustness under controlled perturbations (failures and counterexamples retained).",
            "tab:robustness",
        ),
        encoding="utf-8",
    )

    scalability = _read(processed_dir / "scalability_summary.csv")
    selected = [
        row for row in scalability
        if row["label"] in {
            "aspic:chain_strict",
            "aspic:branching",
            "causal:chain",
            "certificates:aspic",
            "certificates:causal",
            "decision",
            "normative",
        }
    ]
    (tables_dir / "scalability_summary.tex").write_text(
        _table(
            ["Experiment", "Size", "Status", "Duration (s)", "Peak memory (KiB)"],
            [
                [
                    row["label"],
                    row["size"],
                    row["status"],
                    f"{float(row['duration_seconds']):.4f}",
                    f"{float(row['peak_memory_bytes']) / 1024:.1f}",
                ]
                for row in selected
            ],
            "Scalability measurements with explicit resource limits and retained failures.",
            "tab:scalability",
        ),
        encoding="utf-8",
    )

    reference = _read(processed_dir / "reference_summary.csv")
    (tables_dir / "reference_summary.tex").write_text(
        _table(
            ["Experiment", "Cases", "Agreements", "Agreement rate", "Classification"],
            [
                [
                    row["experiment"],
                    row["cases"],
                    row["agreements"],
                    f"{float(row['agreement_rate']):.3f}",
                    row["classification"],
                ]
                for row in reference
            ],
            "Independent reference validation against from-scratch implementations.",
            "tab:reference",
        ),
        encoding="utf-8",
    )

    explainability = _read(processed_dir / "explainability_overall.csv")[0]
    (tables_dir / "explainability_summary.tex").write_text(
        _table(
            ["Metric", "Value"],
            [
                ["Mean availability", f"{float(explainability['mean_availability']):.3f}"],
                ["Counterfactual availability rate", f"{float(explainability['counterfactual_availability_rate']):.3f}"],
                ["Fidelity all-passed rate", f"{float(explainability['fidelity_all_passed_rate']):.3f}"],
                ["All explanations verified rate", f"{float(explainability['all_explanations_verified_rate']):.3f}"],
                ["Mean generation latency (s)", f"{float(explainability['mean_generation_latency_seconds']):.6f}"],
                ["Mean verification latency (s)", f"{float(explainability['mean_verification_latency_seconds']):.6f}"],
                ["Mean explanation size (bytes)", f"{float(explainability['mean_explanation_size_bytes']):.0f}"],
            ],
            "Explainability evaluation (scenario-relative; no human-subject claims).",
            "tab:explainability",
        ),
        encoding="utf-8",
    )
    print(f"tables written to {tables_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
