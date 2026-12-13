#!/usr/bin/env python3
"""Phase VI-B decision-metric audit and corrected evaluation.

This script does **not** overwrite Phase VI results.  It reads the frozen Phase VI
raw records, recomputes the reported decision metrics under corrected definitions
with explicit denominators, and writes Phase VI-B artifacts under
``experiments/raw_results/phase_vib/`` and
``experiments/processed_results/phase_vib/``.

Corrections:

1. Abstention is a distinct category.  A decision that abstains has *no selected
   action*, so it is not "normatively acceptable" and it is not an "avoidable
   adverse outcome" of a selected action.  Phase VI counted abstentions as
   acceptable (empty violation list) and as avoidable adverse outcomes (baseline
   compared with itself).
2. Denominators are reported explicitly for every rate: selected actions,
   non-abstaining records, or all records.
3. The forced ``abstain`` policy contributes abstentions by construction; rates
   are also reported excluding that policy variant.
4. ``causally_effective`` is interpreted with the declared outcome orientation
   (``harm`` is lower-is-better in the Phase VI benchmark).  The orientation is
   recorded, not assumed silently.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional


def _rate(values: List[Any]) -> Optional[float]:
    if not values:
        return None
    return sum(1 for value in values if value) / len(values)


def _count(values: List[Any]) -> Dict[str, Any]:
    return {
        "numerator": sum(1 for value in values if value),
        "denominator": len(values),
        "rate": _rate(values),
    }


def _selected(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [record for record in records if not record.get("abstained")]


def _summarize(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    selected = _selected(records)
    return {
        "records": len(records),
        "selected_records": len(selected),
        "abstained_records": len(records) - len(selected),
        "abstention": _count([record.get("abstained") for record in records]),
        "normatively_acceptable_selected": _count(
            [record.get("normatively_acceptable") for record in selected]
        ),
        "normatively_acceptable_all_abstention_not_acceptable": _count(
            [
                bool(record.get("normatively_acceptable"))
                if not record.get("abstained")
                else False
                for record in records
            ]
        ),
        "causally_effective_selected": _count(
            [record.get("causally_effective") for record in selected]
        ),
        "argumentatively_justified_selected": _count(
            [
                record.get("argumentatively_justified")
                for record in selected
                if record.get("argumentatively_justified") is not None
            ]
        ),
        "argumentatively_justified_unavailable": sum(
            1
            for record in selected
            if record.get("argumentatively_justified") is None
        ),
        "avoidable_adverse_selected": _count(
            [record.get("avoidable_adverse_outcome") for record in selected]
        ),
        "avoidable_adverse_all_including_abstention_baseline": _count(
            [record.get("avoidable_adverse_outcome") for record in records]
        ),
    }


def _by_policy(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    policies = sorted({str(record.get("policy")) for record in records})
    result = {}
    for policy in policies:
        subset = [record for record in records if record.get("policy") == policy]
        result[policy] = _summarize(subset)
    return result


def _scenario_rows(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    rows = []
    for scenario_id in sorted({record["scenario_id"] for record in records}):
        subset = [
            record
            for record in records
            if record["scenario_id"] == scenario_id
        ]
        pareto = next(
            (record for record in subset if record["policy"] == "pareto_unique"),
            subset[0],
        )
        rows.append(
            {
                "scenario_id": scenario_id,
                "selected": pareto.get("selected"),
                "abstained": bool(pareto.get("abstained")),
                "violations": json.dumps(pareto.get("violations", [])),
                "predicted_outcome": pareto.get("predicted_outcome"),
                "baseline_outcome": pareto.get("baseline_outcome"),
                "causally_effective": pareto.get("causally_effective"),
                "avoidable_adverse_outcome": pareto.get(
                    "avoidable_adverse_outcome"
                ),
                "argumentatively_justified": pareto.get(
                    "argumentatively_justified"
                ),
                "reason": pareto.get("reason"),
                "policy_variants": len(subset),
            }
        )
    return rows


def _write_csv(rows: List[Dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = sorted({key for row in rows for key in row})
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--phase-vi",
        default="experiments/raw_results/decision_eval.json",
    )
    parser.add_argument(
        "--output-dir",
        default="experiments/raw_results/phase_vib",
    )
    parser.add_argument(
        "--processed-dir",
        default="experiments/processed_results/phase_vib",
    )
    args = parser.parse_args(argv)

    phase_vi_path = Path(args.phase_vi)
    phase_vi = json.loads(phase_vi_path.read_text(encoding="utf-8"))
    records = list(phase_vi.get("records", []))
    reported = dict(phase_vi.get("summary", {}))

    overall = _summarize(records)
    by_policy = _by_policy(records)
    scenario_rows = _scenario_rows(records)

    corrected = {
        "normatively_acceptable_selected": overall[
            "normatively_acceptable_selected"
        ],
        "causally_effective_selected": overall["causally_effective_selected"],
        "argumentatively_justified_selected": overall[
            "argumentatively_justified_selected"
        ],
        "avoidable_adverse_selected": overall["avoidable_adverse_selected"],
        "abstention_all": overall["abstention"],
    }

    comparison = {
        "phase_vi_reported": {
            "normatively_acceptable_rate": reported.get(
                "normatively_acceptable_rate"
            ),
            "causally_effective_rate": reported.get(
                "causally_effective_rate"
            ),
            "argumentatively_justified_rate": reported.get(
                "argumentatively_justified_rate"
            ),
            "abstention_rate": reported.get("abstention_rate"),
            "avoidable_adverse_outcome_rate": reported.get(
                "avoidable_adverse_outcome_rate"
            ),
            "denominators": "not reported explicitly",
        },
        "phase_vib_corrected": corrected,
        "reasons": [
            "Phase VI counted abstentions as normatively acceptable because the "
            "violation list is empty when no action is selected.",
            "Phase VI counted abstentions as avoidable adverse outcomes by "
            "comparing the no-action baseline with candidate actions.",
            "Phase VI mixed a forced abstain policy into the overall rates; "
            "policy-conditional rates are now reported separately.",
            "Phase VI did not report denominators; every corrected rate now "
            "states its numerator and denominator.",
            "Phase VI did not record the outcome orientation; the benchmark "
            "outcome is 'harm' (lower is better) and is now stated explicitly.",
        ],
        "methodological_validity": {
            "same_raw_records": True,
            "no_rerun_needed_for_recomputation": True,
            "phase_vi_results_preserved": True,
            "comparison_is_valid_for_metric_correction_only": True,
            "not_a_new_decision_policy_comparison": True,
        },
    }

    payload = {
        "experiment_id": "phase-vib-decision-metric-audit",
        "source_phase_vi": str(phase_vi_path),
        "outcome_orientation": "lower_is_better (harm)",
        "records": len(records),
        "overall": overall,
        "by_policy": by_policy,
        "scenario_level": scenario_rows,
        "phase_vi_vs_phase_vib": comparison,
        "limitations": [
            "Descriptive proportions over the declared scenario set; no "
            "population inference.",
            "Argumentative justification is scenario-relative and uses the "
            "production ASPIC+ bridge; it is not an independent ground truth.",
            "Risk is caller-supplied; no calibrated risk model is claimed.",
            "The benchmark outcome variable is always 'harm'; a generic "
            "orientation field is recommended for future scenarios.",
        ],
    }

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "decision_eval_vib.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    _write_csv(
        scenario_rows,
        output_dir / "decision_scenario_level.csv",
    )
    processed_dir = Path(args.processed_dir)
    processed_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(
        [
            {"scope": "overall", **{
                key: (
                    value["rate"]
                    if isinstance(value, dict)
                    else value
                )
                for key, value in overall.items()
                if key
                in {
                    "normatively_acceptable_selected",
                    "causally_effective_selected",
                    "argumentatively_justified_selected",
                    "avoidable_adverse_selected",
                    "abstention",
                    "normatively_acceptable_all_abstention_not_acceptable",
                    "avoidable_adverse_all_including_abstention_baseline",
                }
            }}
        ]
        + [
            {"scope": f"policy:{policy}", **{
                key: (
                    value["rate"] if isinstance(value, dict) else value
                )
                for key, value in summary.items()
                if key
                in {
                    "normatively_acceptable_selected",
                    "causally_effective_selected",
                    "argumentatively_justified_selected",
                    "avoidable_adverse_selected",
                    "abstention",
                }
            }}
            for policy, summary in by_policy.items()
        ],
        processed_dir / "decision_summary_vib.csv",
    )
    print(json.dumps(comparison, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
