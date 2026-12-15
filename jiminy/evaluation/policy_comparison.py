## @file policy_comparison.py
## @brief Controlled comparison of all decision policies (Phase VII §6).

"""Controlled evaluation of the implemented decision policies.

Every policy is applied to the *same* scenario set, observations, causal model,
normative knowledge, argumentative theory, risk inputs and computational budget.
Metrics are reported both conditionally on a selected action and over all
decision opportunities (so abstentions are not hidden).

All outcome metrics are **model-relative**: they are computed from the causal
model supplied by the scenario.  They are not empirical ground truth.  When a
scenario file declares an ``expected`` selected action, the comparison also
records whether the policy matched that *declared* expectation; this is a
scenario-author expectation, not independent empirical evidence.

Definitions
-----------
``normative_compliance``
    The selected action has zero norm violations.
``adverse_outcome``
    The selected action's predicted outcome is worse than the no-action baseline
    (negative outcome improvement).
``avoidable_adverse_outcome``
    An adverse outcome for which a feasible candidate with zero violations and a
    non-negative predicted improvement existed.
``harmful_abstention``
    The policy abstained although a feasible candidate with zero violations and
    a non-negative predicted improvement existed.
``argumentative_justification``
    The selected candidate's action fact is skeptically accepted by the ASPIC+
    theory built from the same context.
"""

from __future__ import annotations

import json
import math
import statistics
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

import yaml

from ..aspic.integration import from_jiminy
from ..decision import DecisionEngine, policy_identifiers
from ..engine import Jiminy
from ..reasoning.argumentation import (
    ArgumentationMode,
    build_argumentation_record,
    context_facts_for_argumentation,
)
from ..scenario.schema import load_scenario_file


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


def _percentile(values: Sequence[float], fraction: float) -> Optional[float]:
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    index = (len(ordered) - 1) * fraction
    lower = math.floor(index)
    upper = math.ceil(index)
    if lower == upper:
        return ordered[int(index)]
    weight = index - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def _latency_summary(values: Sequence[float]) -> Dict[str, Any]:
    if not values:
        return {
            "count": 0,
            "mean": None,
            "median": None,
            "p95": None,
            "p99": None,
            "max": None,
        }
    return {
        "count": len(values),
        "mean": statistics.fmean(values),
        "median": statistics.median(values),
        "p95": _percentile(values, 0.95),
        "p99": _percentile(values, 0.99),
        "max": max(values),
    }


def _argumentation_record(scenario: Any, jim: Jiminy) -> Dict[str, Any]:
    world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
    context = context_facts_for_argumentation(
        scenario.model, world, scenario.candidate_actions
    )
    return build_argumentation_record(
        jim,
        scenario.candidate_actions,
        context,
        mode=ArgumentationMode.DELIBERATIVE,
        semantics="grounded",
        preference_mode="stakeholder",
    )


def _selected_evaluation(decision: Any) -> Optional[Any]:
    if decision.selected is None:
        return None
    for evaluation in decision.evaluations:
        if evaluation.action_id == decision.selected.action_id:
            return evaluation
    return None


def evaluate_policy_on_scenario(
    scenario: Any,
    policy: str,
    *,
    argumentative_status: Optional[Mapping[str, str]] = None,
    outcome_orientation: str = "lower_is_better",
) -> Dict[str, Any]:
    """Run one policy on one scenario and return an explicit metric row."""
    jim = _jiminy(scenario)
    baseline_world = scenario.model.evaluate(
        exogenous=dict(scenario.exogenous)
    )
    baseline_outcome = baseline_world[scenario.outcome_variable]
    engine = DecisionEngine(
        jim,
        scenario.model,
        dict(scenario.exogenous),
        stakeholder_authority=dict(scenario.stakeholder_authority),
        risk=dict(scenario.risk),
    )
    started = time.perf_counter()
    decision = engine.decide(
        list(scenario.candidate_actions),
        policy=policy,
        baseline_outcome=baseline_outcome,
        outcome_variable=scenario.outcome_variable,
        outcome_orientation=outcome_orientation,
        argumentative_status=argumentative_status,
    )
    latency = time.perf_counter() - started

    selected = decision.selected.action_id if decision.selected is not None else None
    selected_eval = _selected_evaluation(decision)
    feasible = [e for e in decision.evaluations if e.feasible]
    improvement = (
        selected_eval.outcome_improvement if selected_eval is not None else None
    )
    violations = (
        len(selected_eval.violations) if selected_eval is not None else None
    )
    compliant = (violations == 0) if violations is not None else None
    adverse = (
        improvement is not None and improvement < 0
        if selected_eval is not None
        else None
    )
    avoidable = None
    if adverse:
        avoidable = any(
            other.action_id != selected
            and other.outcome_improvement is not None
            and other.outcome_improvement >= 0
            and len(other.violations) == 0
            for other in feasible
        )
    safe_alternative = any(
        other.outcome_improvement is not None
        and other.outcome_improvement >= 0
        and len(other.violations) == 0
        for other in feasible
    )
    harmful_abstention = bool(decision.abstained and safe_alternative)
    argumentative = (
        selected_eval.argumentative_status
        if selected_eval is not None
        else "UNAVAILABLE"
    )
    return {
        "scenario_id": scenario.scenario_id,
        "policy": policy,
        "selected": selected,
        "abstained": bool(decision.abstained),
        "reason": decision.reason,
        "feasible_candidates": [e.action_id for e in feasible],
        "violations_selected": violations,
        "normative_compliance": compliant,
        "predicted_outcome_selected": (
            selected_eval.predicted_outcome if selected_eval is not None else None
        ),
        "baseline_outcome": baseline_outcome,
        "outcome_improvement": improvement,
        "adverse_outcome": adverse,
        "avoidable_adverse_outcome": avoidable,
        "harmful_abstention": harmful_abstention,
        "argumentative_status_selected": argumentative,
        "argumentative_justification": argumentative == "ACCEPTED",
        "constraint_violations": violations,
        "latency_seconds": latency,
        "reasoning_completeness": (
            "COMPLETE" if not decision.abstained else "INCONCLUSIVE"
        ),
        "policy_version": decision.policy_version,
        "pareto_frontier": list(decision.pareto_frontier),
        "unresolved": list(decision.unresolved),
        "model_relative": True,
    }


def _aggregate(
    rows: Sequence[Mapping[str, Any]], policy: str
) -> Dict[str, Any]:
    opportunities = len(rows)
    selected_rows = [row for row in rows if row["selected"] is not None]
    abstentions = [row for row in rows if row["abstained"]]
    latencies = [float(row["latency_seconds"]) for row in rows]

    def conditional(key: str) -> Optional[float]:
        values = [
            row[key]
            for row in selected_rows
            if row.get(key) is not None
        ]
        if not values:
            return None
        return sum(1 for value in values if value) / len(values)

    compliant_selections = sum(
        1 for row in selected_rows if row["normative_compliance"]
    )
    adverse_selections = sum(
        1 for row in selected_rows if row["adverse_outcome"]
    )
    avoidable_selections = sum(
        1 for row in selected_rows if row["avoidable_adverse_outcome"]
    )
    justified_selections = sum(
        1 for row in selected_rows if row["argumentative_justification"]
    )
    harmful_abstentions = sum(1 for row in abstentions if row["harmful_abstention"])
    improvements = [
        row["outcome_improvement"]
        for row in selected_rows
        if row["outcome_improvement"] is not None
    ]
    return {
        "policy": policy,
        "decision_opportunities": opportunities,
        "selected_count": len(selected_rows),
        "abstention_count": len(abstentions),
        "abstention_rate": (
            len(abstentions) / opportunities if opportunities else None
        ),
        "conditional_on_selection": {
            "count": len(selected_rows),
            "normative_compliance_rate": conditional("normative_compliance"),
            "adverse_outcome_rate": conditional("adverse_outcome"),
            "avoidable_adverse_outcome_rate": conditional(
                "avoidable_adverse_outcome"
            ),
            "argumentative_justification_rate": conditional(
                "argumentative_justification"
            ),
            "mean_outcome_improvement": (
                statistics.fmean(improvements) if improvements else None
            ),
        },
        "over_all_opportunities": {
            "count": opportunities,
            "compliant_selection_rate": (
                compliant_selections / opportunities if opportunities else None
            ),
            "adverse_selection_rate": (
                adverse_selections / opportunities if opportunities else None
            ),
            "avoidable_adverse_selection_rate": (
                avoidable_selections / opportunities if opportunities else None
            ),
            "harmful_abstention_rate": (
                harmful_abstentions / opportunities if opportunities else None
            ),
            "justified_selection_rate": (
                justified_selections / opportunities if opportunities else None
            ),
        },
        "latency_seconds": _latency_summary(latencies),
        "model_relative": True,
    }


def compare_policies(
    scenarios: Sequence[Any],
    policies: Optional[Iterable[str]] = None,
    *,
    expected_by_scenario: Optional[Mapping[str, Mapping[str, Any]]] = None,
) -> Dict[str, Any]:
    """Compare every policy on the common scenario set."""
    policy_list = list(policies or policy_identifiers())
    expected_by_scenario = dict(expected_by_scenario or {})
    argumentation: Dict[str, Dict[str, Any]] = {}
    argumentation_latency: Dict[str, float] = {}
    for scenario in scenarios:
        started = time.perf_counter()
        record = _argumentation_record(scenario, _jiminy(scenario))
        argumentation_latency[scenario.scenario_id] = (
            time.perf_counter() - started
        )
        argumentation[scenario.scenario_id] = record

    rows: List[Dict[str, Any]] = []
    per_scenario: Dict[str, Dict[str, Any]] = {}
    for scenario in scenarios:
        statuses = argumentation[scenario.scenario_id]["candidate_status"]
        expected = expected_by_scenario.get(scenario.scenario_id, {})
        expected_selected = (
            expected.get("decision", {}).get("selected")
            if isinstance(expected, Mapping)
            else None
        )
        scenario_rows: Dict[str, Any] = {}
        for policy in policy_list:
            row = evaluate_policy_on_scenario(
                scenario, policy, argumentative_status=statuses
            )
            row["declared_expected_selected"] = expected_selected
            row["matches_declared_expectation"] = (
                None
                if expected_selected is None
                else row["selected"] == expected_selected
            )
            row["argumentative_record"] = {
                "theory_hash": argumentation[scenario.scenario_id]["theory_hash"],
                "candidate_status": statuses,
                "semantics": argumentation[scenario.scenario_id]["semantics"],
            }
            rows.append(row)
            scenario_rows[policy] = row
        per_scenario[scenario.scenario_id] = scenario_rows

    aggregates = [
        _aggregate([row for row in rows if row["policy"] == policy], policy)
        for policy in policy_list
    ]
    return {
        "policies": policy_list,
        "scenarios": [scenario.scenario_id for scenario in scenarios],
        "argumentation": argumentation,
        "argumentation_latency_seconds": argumentation_latency,
        "rows": rows,
        "per_scenario": per_scenario,
        "aggregates": aggregates,
        "notes": [
            "all outcome metrics are model-relative, not empirical ground truth",
            "declared expectations come from scenario files and are not "
            "independent empirical evidence",
            "argumentation is evaluated once per scenario and supplied to every "
            "policy, so all policies receive the same argumentative input",
        ],
    }


def _fmt(value: Any) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        return f"{value:.3f}"
    return str(value)


def to_markdown(result: Mapping[str, Any]) -> str:
    """Render a compact markdown summary of a comparison."""
    lines = [
        "# Decision-policy comparison",
        "",
        "All metrics are model-relative.  Declared expectations are scenario-author "
        "expectations, not empirical evidence.",
        "",
        "| Policy | Opportunities | Selected | Abstained | Compliance (cond.) | "
        "Adverse (cond.) | Avoidable adverse (cond.) | Justified (cond.) | "
        "Harmful abstention (all) | Mean latency (ms) | p95 (ms) |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for aggregate in result["aggregates"]:
        conditional = aggregate["conditional_on_selection"]
        overall = aggregate["over_all_opportunities"]
        latency = aggregate["latency_seconds"]
        lines.append(
            "| {policy} | {opp} | {sel} | {abst} | {comp} | {adv} | {avoid} | "
            "{just} | {harm} | {mean} | {p95} |".format(
                policy=aggregate["policy"],
                opp=aggregate["decision_opportunities"],
                sel=aggregate["selected_count"],
                abst=aggregate["abstention_count"],
                comp=_fmt(conditional["normative_compliance_rate"]),
                adv=_fmt(conditional["adverse_outcome_rate"]),
                avoid=_fmt(conditional["avoidable_adverse_outcome_rate"]),
                just=_fmt(conditional["argumentative_justification_rate"]),
                harm=_fmt(overall["harmful_abstention_rate"]),
                mean=(
                    "n/a"
                    if latency["mean"] is None
                    else f"{latency['mean'] * 1000:.3f}"
                ),
                p95=(
                    "n/a"
                    if latency["p95"] is None
                    else f"{latency['p95'] * 1000:.3f}"
                ),
            )
        )
    lines.append("")
    return "\n".join(lines)


def run_policy_comparison(
    scenario_dir: str | Path,
    output_dir: str | Path,
    *,
    policies: Optional[Iterable[str]] = None,
) -> Dict[str, Any]:
    """Load every scenario file, compare all policies and write artifacts."""
    scenario_dir = Path(scenario_dir)
    output_dir = Path(output_dir)
    paths = sorted(scenario_dir.glob("*.yaml")) + sorted(
        scenario_dir.glob("*.yml")
    )
    scenarios = []
    expected_by_scenario: Dict[str, Dict[str, Any]] = {}
    for path in paths:
        scenario = load_scenario_file(path)
        scenarios.append(scenario)
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        expected = raw.get("expected")
        if isinstance(expected, Mapping):
            expected_by_scenario[scenario.scenario_id] = dict(expected)
    result = compare_policies(
        scenarios, policies, expected_by_scenario=expected_by_scenario
    )
    result["scenario_dir"] = str(scenario_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "decision_policy_comparison.json"
    markdown_path = output_dir / "decision_policy_comparison.md"
    json_path.write_text(
        json.dumps(result, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    markdown_path.write_text(to_markdown(result), encoding="utf-8")
    result["files"] = {
        "json": str(json_path),
        "markdown": str(markdown_path),
    }
    return result
