#!/usr/bin/env python3
"""Collect failures, timeouts and explicit limits from raw results.

Failures are never silently discarded.  This script gathers them into a single
machine-readable file and a Markdown report.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


def _read(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _ablation_failures(raw_dir: Path) -> List[Dict[str, Any]]:
    failures = []
    for path in sorted(raw_dir.glob("ablation_*.json")):
        if path.name == "ablation_summary.json":
            continue
        payload = _read(path)
        for record in payload.get("records", []):
            if record.get("errors"):
                failures.append(
                    {
                        "source": "ablation",
                        "configuration": record.get("configuration"),
                        "scenario_id": record.get("scenario_id"),
                        "errors": record.get("errors"),
                        "raw_file": str(path),
                    }
                )
    return failures


def _robustness_failures(raw_dir: Path) -> List[Dict[str, Any]]:
    payload = _read(raw_dir / "robustness.json")
    failures = []
    for record in payload.get("records", []):
        if record.get("error"):
            failures.append(
                {
                    "source": "robustness",
                    "scenario_id": record.get("scenario_id"),
                    "perturbation": record.get("perturbation"),
                    "error": record.get("error"),
                    "raw_file": str(raw_dir / "robustness.json"),
                }
            )
    return failures


def _scalability_failures(raw_dir: Path) -> List[Dict[str, Any]]:
    payload = _read(raw_dir / "scalability.json")
    failures = []
    for record in payload.get("records", []):
        if record.get("status") not in {"ok"}:
            failures.append(
                {
                    "source": "scalability",
                    "label": record.get("label"),
                    "size": record.get("size"),
                    "status": record.get("status"),
                    "timeout": record.get("timeout"),
                    "error": record.get("error"),
                    "raw_file": str(raw_dir / "scalability.json"),
                }
            )
    return failures


def _other_failures(raw_dir: Path) -> List[Dict[str, Any]]:
    failures = []
    for name in ("certificate_eval.json", "explainability.json", "decision_eval.json"):
        path = raw_dir / name
        if not path.exists():
            continue
        payload = _read(path)
        for record in payload.get("records", []):
            if record.get("error"):
                failures.append(
                    {
                        "source": name,
                        "scenario_id": record.get("scenario_id"),
                        "error": record.get("error"),
                        "raw_file": str(path),
                    }
                )
    return failures


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", default="experiments/raw_results")
    parser.add_argument("--output-dir", default="experiments/reports")
    args = parser.parse_args(argv)
    raw_dir = Path(args.raw_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    failures = (
        _ablation_failures(raw_dir)
        + _robustness_failures(raw_dir)
        + _scalability_failures(raw_dir)
        + _other_failures(raw_dir)
    )
    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "count": len(failures),
        "failures": failures,
    }
    (raw_dir / "failures.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8"
    )
    lines = [
        "# Experimental Failures, Timeouts and Explicit Limits",
        "",
        f"Total records: {len(failures)}",
        "",
        "These are retained from the raw results; no failure was silently dropped.",
        "",
        "| Source | Scenario / label | Detail |",
        "|---|---|---|",
    ]
    for failure in failures:
        detail = (
            failure.get("error")
            or failure.get("errors")
            or failure.get("status")
        )
        target = (
            failure.get("scenario_id")
            or failure.get("label")
            or failure.get("perturbation")
        )
        lines.append(
            f"| {failure.get('source')} | {target} | {json.dumps(detail, default=str)} |"
        )
    lines.append("")
    (output_dir / "failures.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"count": len(failures), "json": str(raw_dir / "failures.json"), "markdown": str(output_dir / "failures.md")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
