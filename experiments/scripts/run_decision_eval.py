#!/usr/bin/env python3
"""Decision evaluation: correctness, norm satisfaction, sensitivity and stability.

The script distinguishes normatively acceptable actions, causally effective
actions, argumentatively justified actions and the selected action.  These
categories are measured separately and are **not** assumed equivalent.
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jiminy.aspic.integration import from_jiminy
from jiminy.causal.aspic_bridge import (
    claims_from_model,
    claims_to_aspic_theory,
    merge_theories,
)
from jiminy.decision import DecisionEngine
from jiminy.engine import Jiminy
from jiminy.scenario import load_scenario_file, scenario_from_dict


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


def _outcome(
    scenario: Any, interventions: Dict[str, Any]
) -> Dict[str, Any]:
    return scenario.model.evaluate(
        exogenous=dict(scenario.exogenous), interventions=interventions
    )


def _argumentative_justification(scenario: Any, selected: Optional[str]) -> Optional[bool]:
    if selected is None:
        return None
    jim = _jiminy(scenario)
    world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
    context_facts = [f"{name}={world[name]}" for name in sorted(world)]
    action = next(
        (
            candidate
            for candidate in scenario.candidate_actions
            if candidate.action_id == selected
        ),
        None,
    )
    if action is None:
        return None
    causal_claims = claims_from_model(
        scenario.model,
        scenario.exogenous,
        variables=[scenario.outcome_variable],
        interventions=dict(action.interventions),
        observations=dict(world),
        include_causes_for=scenario.outcome_variable,
    )
    theory = merge_theories(
        from_jiminy(jim, context_facts, preference_mode="stakeholder"),
        claims_to_aspic_theory(causal_claims),
    )
    arguments = theory.build_arguments()
    attacks = theory.attacks(arguments)
    defeats = theory.defeats(arguments, attacks=attacks)
    acceptance = theory.acceptance(
        "grounded", arguments=arguments, defeats=defeats, backend="reference"
    )
    facts = {f"{name}={value}" for name, value in action.interventions.items()}
    skeptical = {str(conclusion) for conclusion in acceptance.skeptical_conclusions}
    return bool(facts & skeptical)


def _evaluate_variant(
    scenario: Any,
    policy: str,
    risk: Dict[str, float],
    authority: Dict[str, float],
    label: str,
) -> Dict[str, Any]:
    jim = _jiminy(scenario)
    engine = DecisionEngine(
        jim,
        scenario.model,
        dict(scenario.exogenous),
        stakeholder_authority=dict(authority),
        risk=dict(risk),
    )
    decision = engine.decide(
        list(scenario.candidate_actions), policy=policy
    )
    selected = decision.selected.action_id if decision.selected else None
    selected_result = decision.selected_result
    violations = (
        [status.norm_id for status in selected_result.violations]
        if selected_result is not None
        else []
    )
    selected_outcome = (
        _outcome(scenario, dict(decision.selected.interventions))
        if decision.selected is not None
        else _outcome(scenario, {})
    )
    baseline_outcome = _outcome(scenario, {})
    alternatives = {
        candidate.action_id: _outcome(scenario, dict(candidate.interventions))
        for candidate in scenario.candidate_actions
    }
    outcome_variable = scenario.outcome_variable
    avoidable = (
        selected_outcome.get(outcome_variable) == 1
        and any(
            world.get(outcome_variable) == 0
            for world in alternatives.values()
        )
    )
    causally_effective = (
        selected_outcome.get(outcome_variable)
        < baseline_outcome.get(outcome_variable)
    )
    return {
        "scenario_id": scenario.scenario_id,
        "variant": label,
        "policy": policy,
        "risk": dict(risk),
        "authority": dict(authority),
        "selected": selected,
        "abstained": decision.abstained,
        "pareto_frontier": list(decision.pareto_frontier),
        "unresolved": list(decision.unresolved),
        "violations": violations,
        "normatively_acceptable": not violations,
        "predicted_outcome": selected_outcome.get(outcome_variable),
        "baseline_outcome": baseline_outcome.get(outcome_variable),
        "causally_effective": causally_effective,
        "avoidable_adverse_outcome": avoidable,
        "argumentatively_justified": _argumentative_justification(
            scenario, selected
        ),
        "reason": decision.reason,
    }


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario-dir", default="experiments/scenarios/base")
    parser.add_argument("--output-dir", default="experiments/raw_results")
    args = parser.parse_args(argv)

    scenario_dir = Path(args.scenario_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    records: List[Dict[str, Any]] = []
    for path in sorted(scenario_dir.glob("*__base.yaml")):
        scenario = load_scenario_file(path)
        authority = dict(scenario.stakeholder_authority)
        for policy in ("pareto_unique", "lexicographic", "abstain"):
            records.append(
                _evaluate_variant(
                    scenario, policy, {}, authority, f"policy:{policy}"
                )
            )
        for risk_value in (0.0, 0.25, 0.5, 1.0):
            risk = {
                candidate.action_id: risk_value
                for candidate in scenario.candidate_actions
            }
            records.append(
                _evaluate_variant(
                    scenario, "lexicographic", risk, authority,
                    f"risk:{risk_value}",
                )
            )
        swapped = dict(authority)
        names = sorted(swapped)
        if len(names) >= 2:
            first, second = names[0], names[1]
            swapped[first], swapped[second] = swapped[second], swapped[first]
            records.append(
                _evaluate_variant(
                    scenario, "pareto_unique", {}, swapped,
                    "preference_swap",
                )
            )

    payload = {
        "experiment_id": "decision-evaluation",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "records": records,
        "summary": _summarize(records),
    }
    (output_dir / "decision_eval.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    _write_csv(records, output_dir / "decision_eval_raw.csv")
    print(json.dumps(payload["summary"], sort_keys=True))
    return 0


def _summarize(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    def rate(key: str) -> Optional[float]:
        values = [
            bool(record.get(key))
            for record in records
            if record.get(key) is not None
        ]
        return sum(values) / len(values) if values else None

    by_scenario: Dict[str, set] = {}
    for record in records:
        if record.get("selected"):
            by_scenario.setdefault(record["scenario_id"], set()).add(
                record["selected"]
            )
    return {
        "count": len(records),
        "normatively_acceptable_rate": rate("normatively_acceptable"),
        "causally_effective_rate": rate("causally_effective"),
        "argumentatively_justified_rate": rate("argumentatively_justified"),
        "avoidable_adverse_outcome_rate": rate("avoidable_adverse_outcome"),
        "abstention_rate": rate("abstained"),
        "selection_stability": {
            scenario_id: len(selections) == 1
            for scenario_id, selections in sorted(by_scenario.items())
        },
    }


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
