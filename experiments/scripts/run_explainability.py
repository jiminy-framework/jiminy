#!/usr/bin/env python3
"""Explainability evaluation: availability, coverage, fidelity and latency.

All measurements are scenario-relative.  No claim of human comprehensibility,
trust, usability or cognitive effectiveness is made; those require human-subject
evidence (C33 is blocked).
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jiminy.aspic.explanations import theory_hash
from jiminy.aspic.integration import from_jiminy
from jiminy.causal.aspic_bridge import (
    claims_from_model,
    claims_to_aspic_theory,
    merge_theories,
)
from jiminy.causal.causes import responsibility_report
from jiminy.decision import DecisionEngine
from jiminy.engine import Jiminy
from jiminy.explanation import (
    apply_verification,
    assess_completeness,
    build_accountability_explanation,
    build_argumentative_explanation,
    build_causal_explanation,
    build_contrastive_explanation,
    build_counterfactual_explanation,
    build_decision_explanation,
    build_logical_explanation,
    build_normative_explanation,
    verify_explanation_record,
)
from jiminy.scenario import load_scenario_file
from jiminy.scenario.runner import run_scenario_object


def _jiminy(scenario: Any) -> Jiminy:
    return Jiminy(
        list(scenario.norms),
        dict(scenario.contrariness),
        {},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities=dict(scenario.base_priorities),
        meta_priorities=[],
    )


def _timed(function):
    started = time.perf_counter()
    value = function()
    return value, time.perf_counter() - started


def _prepare(scenario: Any):
    record = run_scenario_object(scenario)
    jim = _jiminy(scenario)
    world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
    context_facts = [f"{name}={world[name]}" for name in sorted(world)]
    engine = DecisionEngine(
        jim,
        scenario.model,
        dict(scenario.exogenous),
        stakeholder_authority=dict(scenario.stakeholder_authority),
        risk=dict(scenario.risk),
    )
    decision = engine.decide(
        list(scenario.candidate_actions), policy=scenario.policy
    )
    selected_interventions = (
        dict(decision.selected.interventions) if decision.selected else {}
    )
    causal_claims = claims_from_model(
        scenario.model,
        scenario.exogenous,
        variables=[scenario.outcome_variable],
        interventions=selected_interventions,
        observations=dict(world),
        include_causes_for=scenario.outcome_variable,
    )
    merged_theory = merge_theories(
        from_jiminy(jim, context_facts, preference_mode="stakeholder"),
        claims_to_aspic_theory(causal_claims),
        description=f"{scenario.scenario_id}: explainability theory",
    )
    arguments = merged_theory.build_arguments()
    attacks = merged_theory.attacks(arguments)
    defeats = merged_theory.defeats(arguments, attacks=attacks)
    acceptance = merged_theory.acceptance(
        "grounded", arguments=arguments, defeats=defeats, backend="reference"
    )
    return {
        "record": record,
        "jim": jim,
        "world": world,
        "context_facts": context_facts,
        "decision": decision,
        "selected_interventions": selected_interventions,
        "theory": merged_theory,
        "arguments": arguments,
        "attacks": attacks,
        "defeats": defeats,
        "acceptance": acceptance,
    }


def _build_explanations(scenario: Any, prepared: Mapping[str, Any]):
    record = prepared["record"]
    world = prepared["world"]
    decision = prepared["decision"]
    outcome_value = world.get(scenario.outcome_variable)
    explanations = {}
    timings = {}

    explanations["causal"], timings["causal"] = _timed(
        lambda: build_causal_explanation(
            scenario.model,
            scenario.exogenous,
            scenario.outcome_variable,
            outcome_value,
            record=record.get("causal_explanation"),
        )
    )
    if decision.selected is not None:
        counterfactual = record.get("counterfactual_analysis", {}).get(
            decision.selected.action_id, {}
        )
        explanations["counterfactual"], timings["counterfactual"] = _timed(
            lambda: build_counterfactual_explanation(
                scenario.model,
                observations=world,
                interventions=prepared["selected_interventions"],
                query=scenario.outcome_variable,
                values=counterfactual.get("values", []),
                unique=counterfactual.get("unique"),
            )
        )
    explanations["decision"], timings["decision"] = _timed(
        lambda: build_decision_explanation(decision)
    )
    explanations["contrastive"], timings["contrastive"] = _timed(
        lambda: build_contrastive_explanation(
            question=(
                f"Why was {decision.selected.action_id} selected rather than "
                "the alternatives?"
                if decision.selected is not None
                else "Why did the decision abstain?"
            ),
            answer=decision.reason,
            chosen=(
                decision.selected.action_id
                if decision.selected is not None
                else None
            ),
            alternatives=[
                candidate.action_id
                for candidate, _, _ in decision.ranked
                if decision.selected is None
                or candidate.action_id != decision.selected.action_id
            ],
            criteria={
                candidate.action_id: criteria.to_dict()
                for candidate, _, criteria in decision.ranked
            },
            pareto_frontier=decision.pareto_frontier,
            unresolved=decision.unresolved,
            assumptions=decision.evidence.get("assumptions", []),
            reason=decision.reason,
        )
    )
    if decision.selected_result is not None:
        result = decision.selected_result
        norm_statuses = [status.to_dict() for status in result.norm_statuses]
        explanations["normative"], timings["normative"] = _timed(
            lambda: build_normative_explanation(
                question="Which norms apply to the selected action?",
                answer=(
                    f"Selected action {decision.selected.action_id} activates "
                    f"{len(result.activated)} norm(s) and violates "
                    f"{len(result.violations)} norm(s)."
                ),
                applicable_norms=[
                    status
                    for status in norm_statuses
                    if status.get("applicable")
                ],
                obligations=sorted(result.obligations),
                permissions=sorted(result.permissions),
                violations=[status.norm_id for status in result.violations],
                activated=[status.norm_id for status in result.activated],
                context={fact: True for fact in result.context},
                stakeholders=sorted(
                    {status.stakeholder for status in result.norm_statuses}
                ),
            )
        )
        explanations["logical"], timings["logical"] = _timed(
            lambda: build_logical_explanation(
                question="Which facts and norms support the selected action?",
                answer=(
                    f"The selected action {decision.selected.action_id} is "
                    "supported by the active context and institutional closure."
                ),
                context={fact: True for fact in result.context},
                evidence=[
                    {"kind": "fact", "value": fact}
                    for fact in sorted(result.context)
                ],
                conclusions=sorted(result.obligations | result.permissions),
                derivation_steps=[
                    {"norm_id": status.norm_id, "head": status.reason}
                    for status in result.activated
                ],
                rules=[status.norm_id for status in result.activated],
            )
        )
    explanations["argumentative"], timings["argumentative"] = _timed(
        lambda: build_argumentative_explanation(
            question="Which arguments support or attack the selected action?",
            answer=(
                "The ASPIC+ theory exposes support, attack and defeat; "
                "acceptance is not proof of causation."
            ),
            conclusion=(
                decision.selected.action_id
                if decision.selected is not None
                else ""
            ),
            arguments=record["aspic"]["arguments"],
            attacks=record["aspic"]["attacks"],
            defeats=record["aspic"]["defeats"],
            acceptance=record["aspic"]["acceptance"],
            semantics="grounded",
            provenance={"theory_hash": theory_hash(prepared["theory"])},
        )
    )
    if record.get("accountability_record"):
        explanations["accountability"], timings["accountability"] = _timed(
            lambda: build_accountability_explanation(
                record["accountability_record"],
                verification=record.get("verification"),
            )
        )
    return explanations, timings


def _fidelity(
    scenario: Any, prepared: Mapping[str, Any], explanations: Mapping[str, Any]
) -> Dict[str, Any]:
    checks: Dict[str, Any] = {}
    causal = explanations.get("causal")
    if causal is not None:
        report = responsibility_report(
            scenario.model,
            scenario.exogenous,
            scenario.outcome_variable,
            prepared["world"][scenario.outcome_variable],
        )
        checks["causal_cause_count_matches"] = len(
            causal.payload.get("causes", [])
        ) == len(report.get("causes", []))
    counterfactual = explanations.get("counterfactual")
    if counterfactual is not None:
        result = scenario.model.counterfactual(
            observations=dict(prepared["world"]),
            interventions=dict(prepared["selected_interventions"]),
            query=scenario.outcome_variable,
        )
        checks["counterfactual_values_match"] = sorted(
            repr(value) for value in counterfactual.payload.get("values", [])
        ) == sorted(repr(value) for value in result["values"])
    decision = explanations.get("decision")
    if decision is not None:
        checks["decision_selected_matches"] = decision.payload.get(
            "selected"
        ) == (
            prepared["decision"].selected.action_id
            if prepared["decision"].selected
            else None
        )
    contrastive = explanations.get("contrastive")
    if contrastive is not None:
        checks["contrastive_chosen_matches"] = contrastive.payload.get(
            "chosen"
        ) == (
            prepared["decision"].selected.action_id
            if prepared["decision"].selected
            else None
        )
    argumentative = explanations.get("argumentative")
    if argumentative is not None:
        checks["argumentative_argument_count_matches"] = len(
            argumentative.payload.get("argument_ids", [])
        ) == len(prepared["arguments"])
        checks["argumentative_attack_count_matches"] = len(
            argumentative.payload.get("attacks", [])
        ) == len(prepared["attacks"])
        checks["argumentative_defeat_count_matches"] = len(
            argumentative.payload.get("defeats", [])
        ) == len(prepared["defeats"])
    normative = explanations.get("normative")
    if normative is not None and prepared["decision"].selected_result is not None:
        result = prepared["decision"].selected_result
        checks["normative_violation_count_matches"] = len(
            normative.payload.get("violations", [])
        ) == len(result.violations)
    accountability = explanations.get("accountability")
    if accountability is not None:
        checks["accountability_record_id_matches"] = accountability.payload.get(
            "record", {}
        ).get("decision_id") == (
            prepared["record"].get("accountability_record") or {}
        ).get("decision_id")
    return checks


def _verify(
    scenario: Any, prepared: Mapping[str, Any], explanations: Mapping[str, Any]
):
    reports = {}
    timings = {}
    for kind, explanation in explanations.items():
        if kind in {"causal", "counterfactual"}:
            report, latency = _timed(
                lambda explanation=explanation: verify_explanation_record(
                    explanation, model=scenario.model
                )
            )
            completeness = assess_completeness(
                explanation, model=scenario.model
            )
        elif kind == "argumentative":
            report, latency = _timed(
                lambda explanation=explanation: verify_explanation_record(
                    explanation, theory=prepared["theory"]
                )
            )
            completeness = assess_completeness(
                explanation, theory=prepared["theory"]
            )
        else:
            report, latency = _timed(
                lambda explanation=explanation: verify_explanation_record(
                    explanation
                )
            )
            completeness = assess_completeness(explanation)
        apply_verification(explanation, report)
        apply_verification(explanation, completeness)
        reports[kind] = report
        timings[kind] = latency
    return reports, timings


def _metrics(
    scenario: Any,
    explanations: Mapping[str, Any],
    generation_timings: Mapping[str, float],
    verification_reports: Mapping[str, Any],
    verification_timings: Mapping[str, float],
    fidelity: Mapping[str, bool],
) -> Dict[str, Any]:
    kinds = sorted(explanations)
    return {
        "scenario_id": scenario.scenario_id,
        "explanation_kinds": kinds,
        "availability": len(kinds) / 8.0,
        "coverage": len(kinds),
        "counterfactual_available": "counterfactual" in explanations,
        "supporting_arguments": len(
            (explanations.get("argumentative").payload.get("argument_ids", []))
            if explanations.get("argumentative")
            else []
        ),
        "attacking_arguments": len(
            (explanations.get("argumentative").payload.get("attacks", []))
            if explanations.get("argumentative")
            else []
        ),
        "relevant_norms": len(
            (explanations.get("normative").payload.get("norm_statuses", []))
            if explanations.get("normative")
            else []
        ),
        "causal_mechanisms": len(
            explanations["causal"].causal_mechanisms
            if explanations.get("causal")
            else []
        ),
        "explanation_sizes_bytes": {
            kind: len(json.dumps(explanation.to_dict(), sort_keys=True))
            for kind, explanation in explanations.items()
        },
        "generation_latency_seconds": dict(generation_timings),
        "verification_latency_seconds": dict(verification_timings),
        "verification_statuses": {
            kind: explanation.verification_status
            for kind, explanation in explanations.items()
        },
        "completeness_statuses": {
            kind: explanation.completeness_status
            for kind, explanation in explanations.items()
        },
        "verification_valid": {
            kind: bool(report.get("valid")) for kind, report in verification_reports.items()
        },
        "fidelity_checks": dict(fidelity),
        "fidelity_all_passed": all(fidelity.values()) if fidelity else None,
    }


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario-dir", default="experiments/scenarios/base")
    parser.add_argument("--output-dir", default="experiments/raw_results")
    args = parser.parse_args(argv)

    scenario_dir = Path(args.scenario_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for path in sorted(scenario_dir.glob("*__base.yaml")):
        scenario = load_scenario_file(path)
        try:
            prepared = _prepare(scenario)
            explanations, generation_timings = _build_explanations(
                scenario, prepared
            )
            fidelity = _fidelity(scenario, prepared, explanations)
            reports, verification_timings = _verify(
                scenario, prepared, explanations
            )
            records.append(
                _metrics(
                    scenario,
                    explanations,
                    generation_timings,
                    reports,
                    verification_timings,
                    fidelity,
                )
            )
        except Exception as exc:  # noqa: BLE001 - record failure
            records.append(
                {
                    "scenario_id": scenario.scenario_id,
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )

    payload = {
        "experiment_id": "explainability",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "records": records,
        "summary": _summarize(records),
    }
    (output_dir / "explainability.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    _write_csv(records, output_dir / "explainability_raw.csv")
    print(json.dumps(payload["summary"], sort_keys=True))
    return 0


def _summarize(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    valid = [record for record in records if "error" not in record]
    return {
        "count": len(records),
        "errors": sum(1 for record in records if "error" in record),
        "mean_availability": (
            sum(record["availability"] for record in valid) / len(valid)
            if valid
            else None
        ),
        "counterfactual_availability_rate": (
            sum(1 for record in valid if record["counterfactual_available"])
            / len(valid)
            if valid
            else None
        ),
        "fidelity_all_passed_rate": (
            sum(1 for record in valid if record["fidelity_all_passed"])
            / len(valid)
            if valid
            else None
        ),
        "all_explanations_verified_rate": (
            sum(
                1
                for record in valid
                if all(record["verification_valid"].values())
            )
            / len(valid)
            if valid
            else None
        ),
        "mean_generation_latency_seconds": _mean_all(
            valid, "generation_latency_seconds"
        ),
        "mean_verification_latency_seconds": _mean_all(
            valid, "verification_latency_seconds"
        ),
        "mean_explanation_size_bytes": _mean_all(
            valid, "explanation_sizes_bytes"
        ),
    }


def _mean_all(records: List[Dict[str, Any]], key: str) -> Optional[float]:
    values = []
    for record in records:
        for value in (record.get(key) or {}).values():
            if isinstance(value, (int, float)):
                values.append(float(value))
    return sum(values) / len(values) if values else None


def _write_csv(records: List[Dict[str, Any]], path: Path) -> None:
    rows = []
    for record in records:
        row = {}
        for key, value in record.items():
            if isinstance(value, (dict, list)):
                row[key] = json.dumps(value, sort_keys=True, default=str)
            else:
                row[key] = value
        rows.append(row)
    fieldnames = sorted({key for row in rows for key in row})
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    raise SystemExit(main())
