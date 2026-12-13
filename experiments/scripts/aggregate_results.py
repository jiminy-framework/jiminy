#!/usr/bin/env python3
"""Aggregate raw experimental JSON into processed CSV summaries.

All processed values are derived from the raw JSON files written by the
experiment scripts.  Nothing is manually edited to improve presentation.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List


def _read(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_csv(rows: Iterable[Dict[str, Any]], path: Path) -> None:
    rows = list(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fieldnames = sorted({key for row in rows for key in row})
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _ablation(raw_dir: Path, processed_dir: Path) -> None:
    summary = _read(raw_dir / "ablation_summary.json")
    rows = []
    for config, entry in sorted(summary["summaries"].items()):
        row = dict(entry)
        row["applicable"] = json.dumps(row.get("applicable", {}), sort_keys=True)
        row["explanation_kinds_available"] = ",".join(
            row.get("explanation_kinds_available", [])
        )
        rows.append(row)
    _write_csv(rows, processed_dir / "ablation_summary.csv")

    timing_path = raw_dir / "timing" / "ablation_summary.json"
    if timing_path.exists():
        timing = _read(timing_path)
        rows = []
        for config, entry in sorted(timing["summaries"].items()):
            row = dict(entry)
            row["applicable"] = json.dumps(row.get("applicable", {}), sort_keys=True)
            row["explanation_kinds_available"] = ",".join(
                row.get("explanation_kinds_available", [])
            )
            rows.append(row)
        _write_csv(rows, processed_dir / "ablation_timing_summary.csv")


def _robustness(raw_dir: Path, processed_dir: Path) -> None:
    payload = _read(raw_dir / "robustness.json")
    rows = []
    for name, entry in sorted(payload["summary"]["by_perturbation"].items()):
        row = {"perturbation": name}
        row.update(entry)
        rows.append(row)
    _write_csv(rows, processed_dir / "robustness_summary.csv")


def _scalability(raw_dir: Path, processed_dir: Path) -> None:
    payload = _read(raw_dir / "scalability.json")
    rows = []
    for record in payload["records"]:
        row = {}
        for key, value in record.items():
            if isinstance(value, (dict, list)):
                row[key] = json.dumps(value, sort_keys=True, default=str)
            else:
                row[key] = value
        rows.append(row)
    _write_csv(rows, processed_dir / "scalability_summary.csv")


def _certificates(raw_dir: Path, processed_dir: Path) -> None:
    payload = _read(raw_dir / "certificate_eval.json")
    rows = []
    for kind, entry in sorted(payload["summary"]["by_kind"].items()):
        row = {"certificate_kind": kind}
        row.update(entry)
        rows.append(row)
    _write_csv(rows, processed_dir / "certificate_summary.csv")


def _explainability(raw_dir: Path, processed_dir: Path) -> None:
    payload = _read(raw_dir / "explainability.json")
    rows = []
    for record in payload["records"]:
        row = {}
        for key, value in record.items():
            if isinstance(value, (dict, list)):
                row[key] = json.dumps(value, sort_keys=True, default=str)
            else:
                row[key] = value
        rows.append(row)
    _write_csv(rows, processed_dir / "explainability_summary.csv")
    summary = dict(payload["summary"])
    _write_csv([summary], processed_dir / "explainability_overall.csv")


def _decisions(raw_dir: Path, processed_dir: Path) -> None:
    payload = _read(raw_dir / "decision_eval.json")
    rows = []
    for record in payload["records"]:
        row = {}
        for key, value in record.items():
            if isinstance(value, (dict, list)):
                row[key] = json.dumps(value, sort_keys=True, default=str)
            else:
                row[key] = value
        rows.append(row)
    _write_csv(rows, processed_dir / "decision_summary.csv")
    summary = dict(payload["summary"])
    summary["selection_stability"] = json.dumps(
        summary.get("selection_stability", {}), sort_keys=True
    )
    _write_csv([summary], processed_dir / "decision_overall.csv")


def _reference(raw_dir: Path, processed_dir: Path) -> None:
    payload = _read(raw_dir.parent / "reference_results" / "reference_validation.json")
    rows = []
    semantics = payload["semantics"]
    rows.append(
        {
            "experiment": "dung_semantics",
            "cases": semantics["cases"],
            "agreements": semantics["agreements"],
            "agreement_rate": semantics["agreement_rate"],
            "classification": semantics["kind"],
        }
    )
    causation = payload["causation"]
    rows.append(
        {
            "experiment": "halpern_pearl_causation",
            "cases": causation["cases"],
            "agreements": causation["agreements"],
            "agreement_rate": causation["agreement_rate"],
            "classification": causation["kind"],
        }
    )
    expectations = payload["scenario_expectations"]
    rows.append(
        {
            "experiment": "scenario_expectations",
            "cases": expectations["cases"],
            "agreements": expectations["agreements"],
            "agreement_rate": (
                expectations["agreements"] / expectations["cases"]
                if expectations["cases"]
                else None
            ),
            "classification": expectations["kind"],
        }
    )
    _write_csv(rows, processed_dir / "reference_summary.csv")


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", default="experiments/raw_results")
    parser.add_argument("--processed-dir", default="experiments/processed_results")
    args = parser.parse_args(argv)
    raw_dir = Path(args.raw_dir)
    processed_dir = Path(args.processed_dir)
    processed_dir.mkdir(parents=True, exist_ok=True)

    _ablation(raw_dir, processed_dir)
    _robustness(raw_dir, processed_dir)
    _scalability(raw_dir, processed_dir)
    _certificates(raw_dir, processed_dir)
    _explainability(raw_dir, processed_dir)
    _decisions(raw_dir, processed_dir)
    _reference(raw_dir, processed_dir)
    print(f"processed summaries written to {processed_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
