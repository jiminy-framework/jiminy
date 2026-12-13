#!/usr/bin/env python3
"""Phase VI-B controlled ablation with a common decision adapter.

All applicable configurations share candidate actions, initial observations,
evaluation criteria, the decision-policy interface, the outcome model, seed and
computational budget.  Configurations without a normative decision mechanism
(C1, C2) are reported as ``NOT_APPLICABLE``; no decision is invented for them.

The adapter separates:

- the contribution of a reasoning paradigm (which information is available);
- the contribution of additional information (observation vs causal regime);
- the contribution of the decision policy (fixed across configurations);
- the contribution of verification (reported separately by the runtime and
  certificate experiments);
- the contribution of computational resources (fixed default budget here).

Results are written to ``experiments/raw_results/phase_vib/``.  Phase VI results
are not modified.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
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
from jiminy.decision import (
    ARGUMENT_ACCEPTED,
    ARGUMENT_REJECTED,
    CommonDecisionAdapter,
)
from jiminy.engine import Jiminy
from jiminy.evaluation import CONFIGURATION_STAGES
from jiminy.scenario import load_scenario_file

PERTURBATION_VARIANTS = {
    "missing_observation",
    "contradictory_observation",
    "uncertain_observation",
    "incorrect_mechanism",
    "preference_shift",
    "policy_change",
}


def _selected_paths(scenario_dir: Path) -> List[Path]:
    paths = sorted(scenario_dir.glob("*.yaml"))
    selected = []
    for path in paths:
        variant = path.stem.split("__", 1)[-1]
        if variant not in PERTURBATION_VARIANTS:
            selected.append(path)
    return selected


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


def _argumentative_statuses(scenario: Any, jim: Jiminy) -> Dict[str, str]:
    """Compute argumentative acceptance for C5 (causal + aspic) only."""
    world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
    context_facts = [f"{name}={world[name]}" for name in sorted(world)]
    statuses: Dict[str, str] = {}
    for candidate in scenario.candidate_actions:
        causal_claims = claims_from_model(
            scenario.model,
            scenario.exogenous,
            variables=[scenario.outcome_variable],
            interventions=dict(candidate.interventions),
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
            "grounded",
            arguments=arguments,
            defeats=defeats,
            backend="reference",
        )
        facts = {
            f"{name}={value}"
            for name, value in candidate.interventions.items()
        }
        skeptical = {
            str(conclusion)
            for conclusion in acceptance.skeptical_conclusions
        }
        statuses[candidate.action_id] = (
            ARGUMENT_ACCEPTED if facts & skeptical else ARGUMENT_REJECTED
        )
    return statuses


def _record(
    scenario: Any,
    configuration: str,
    stages: List[str],
    result: Any,
    argumentative_statuses: Optional[Dict[str, str]],
) -> Dict[str, Any]:
    decision = result.decision
    selected = (
        decision.selected.action_id
        if decision is not None and decision.selected is not None
        else None
    )
    abstained = bool(decision.abstained) if decision is not None else False
    violations = (
        [status.norm_id for status in decision.selected_result.violations]
        if decision is not None and decision.selected_result is not None
        else []
    )
    causal_available = "causal" in stages
    baseline_outcome = None
    selected_outcome = None
    avoidable = None
    causally_effective = None
    if causal_available:
        baseline_outcome = scenario.model.evaluate(
            exogenous=dict(scenario.exogenous)
        )[scenario.outcome_variable]
        if decision is not None and decision.selected is not None:
            selected_outcome = scenario.model.evaluate(
                exogenous=dict(scenario.exogenous),
                interventions=dict(decision.selected.interventions),
            )[scenario.outcome_variable]
            alternatives = [
                scenario.model.evaluate(
                    exogenous=dict(scenario.exogenous),
                    interventions=dict(candidate.interventions),
                )[scenario.outcome_variable]
                for candidate in scenario.candidate_actions
            ]
            avoidable = selected_outcome == 1 and any(
                value == 0 for value in alternatives
            )
            causally_effective = selected_outcome < baseline_outcome
    justified = None
    if (
        argumentative_statuses is not None
        and selected is not None
        and selected in argumentative_statuses
    ):
        justified = (
            argumentative_statuses[selected] == ARGUMENT_ACCEPTED
        )
    return {
        "scenario_id": scenario.scenario_id,
        "configuration": configuration,
        "stages": stages,
        "applicable": result.applicable,
        "information_regime": result.information_regime,
        "unavailable_information": list(result.unavailable_information),
        "selected": selected,
        "abstained": abstained,
        "violations": violations,
        "normatively_acceptable": (not violations) if selected is not None else None,
        "predicted_outcome": selected_outcome,
        "baseline_outcome": baseline_outcome,
        "causally_effective": causally_effective,
        "avoidable_adverse_outcome": avoidable,
        "argumentatively_justified": justified,
        "reason": result.reason,
    }


def _rate(values: List[Any]) -> Optional[float]:
    filtered = [value for value in values if value is not None]
    if not filtered:
        return None
    return sum(1 for value in filtered if value) / len(filtered)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario-dir", default="experiments/scenarios/base")
    parser.add_argument(
        "--output-dir", default="experiments/raw_results/phase_vib"
    )
    parser.add_argument("--policy", default="pareto_unique")
    args = parser.parse_args(argv)
    scenario_dir = Path(args.scenario_dir)
    records: List[Dict[str, Any]] = []
    for path in _selected_paths(scenario_dir):
        scenario = load_scenario_file(path)
        jim = _jiminy(scenario)
        argumentative_statuses = None
        adapter = CommonDecisionAdapter(
            jim,
            scenario.model,
            dict(scenario.exogenous),
            scenario.outcome_variable,
            stakeholder_authority=dict(scenario.stakeholder_authority),
            risk=dict(scenario.risk),
        )
        for configuration in sorted(CONFIGURATION_STAGES):
            stages = sorted(CONFIGURATION_STAGES[configuration])
            if configuration == "C5":
                argumentative_statuses = _argumentative_statuses(
                    scenario, jim
                )
            else:
                argumentative_statuses = None
            result = adapter.decide(
                list(scenario.candidate_actions),
                configuration,
                stages,
                policy=args.policy,
                argumentative_status=argumentative_statuses,
            )
            records.append(
                _record(
                    scenario,
                    configuration,
                    stages,
                    result,
                    argumentative_statuses,
                )
            )

    summary = {}
    for configuration in sorted(CONFIGURATION_STAGES):
        subset = [
            record
            for record in records
            if record["configuration"] == configuration
        ]
        applicable = [record for record in subset if record["applicable"]]
        selected = [record for record in applicable if not record["abstained"]]
        summary[configuration] = {
            "stages": sorted(CONFIGURATION_STAGES[configuration]),
            "scenarios": len(subset),
            "applicable": len(applicable),
            "not_applicable": len(subset) - len(applicable),
            "information_regime": (
                applicable[0]["information_regime"] if applicable else "none"
            ),
            "abstention_rate": _rate(
                [record["abstained"] for record in applicable]
            ),
            "normatively_acceptable_selected_rate": _rate(
                [record["normatively_acceptable"] for record in selected]
            ),
            "causally_effective_selected_rate": _rate(
                [record["causally_effective"] for record in selected]
            ),
            "argumentatively_justified_selected_rate": _rate(
                [record["argumentatively_justified"] for record in selected]
            ),
            "avoidable_adverse_selected_rate": _rate(
                [record["avoidable_adverse_outcome"] for record in selected]
            ),
            "selections": sorted(
                {
                    record["selected"]
                    for record in selected
                    if record["selected"] is not None
                }
            ),
            "unavailable_information": sorted(
                {
                    item
                    for record in applicable
                    for item in record["unavailable_information"]
                }
            ),
        }
    payload = {
        "experiment_id": "phase-vib-controlled-ablation",
        "policy": args.policy,
        "controls": {
            "candidate_actions": "shared",
            "initial_observations": "shared",
            "evaluation_criteria": "shared",
            "decision_policy_interface": "shared",
            "outcome_model": "shared",
            "seed": "fixed scenario seed",
            "computational_budget": "default",
        },
        "distinctions": {
            "reasoning_paradigm": "stages differ",
            "additional_information": "observation vs causal regime",
            "decision_policy": "fixed across configurations",
            "verification": "measured separately",
            "computational_resources": "fixed default budget",
        },
        "summary": summary,
        "records": records,
        "limitations": [
            "Base scenarios only in this run; variant scenarios are available "
            "for a larger run.",
            "The observation regime is an adapter assumption: intervention "
            "facts are added to observations; it is not causal prediction.",
            "Argumentative status is computed for C5 only; other configurations "
            "record it as unavailable.",
            "Descriptive proportions over the declared scenario set.",
        ],
    }
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "controlled_ablation.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    flat = []
    for record in records:
        row = dict(record)
        row["stages"] = json.dumps(row["stages"])
        row["unavailable_information"] = json.dumps(
            row["unavailable_information"]
        )
        row["violations"] = json.dumps(row["violations"])
        flat.append(row)
    with (output_dir / "controlled_ablation_raw.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        fieldnames = sorted({key for row in flat for key in row})
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(flat)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
