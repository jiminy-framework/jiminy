#!/usr/bin/env python3
"""Independent, reproducible scenario generators for the Phase VI benchmark.

This module intentionally does **not** import :mod:`jiminy`.  It emits plain
YAML dictionaries conforming to the documented scenario schema (``1.0``) so that
the benchmark definitions are independent of the implementation under
evaluation.  Every generated scenario records its seed and parameters.

The ten base families are the persisted Phase V scenarios, re-expressed here as
parameterised generators.  Controlled variations change one factor at a time
(norms, stakeholders, arguments, rule-chain depth, causal variables, structural
equation complexity, candidate actions, observations, mechanisms, preferences,
policy) so that comparisons are fair and documented.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional

import yaml

SCHEMA_VERSION = "1.0"

FAMILIES = (
    "obstacle_avoidance",
    "hri_handover",
    "sensor_failure",
    "conflicting_stakeholders",
    "emergency_stop",
    "conflicting_objectives",
    "multiple_causes",
    "norm_violation_without_harm",
    "harm_without_norm_violation",
    "preventive_intervention",
)

# A curated set of controlled variations applied to every family.
VARIATIONS = (
    ("base", {}),
    ("norms_2", {"n_norms": 2}),
    ("norms_4", {"n_norms": 4}),
    ("stakeholders_2", {"n_stakeholders": 2}),
    ("arguments_2", {"n_arguments": 2, "argument_density": 0.5}),
    ("arguments_4", {"n_arguments": 4, "argument_density": 0.8}),
    ("chain_depth_2", {"chain_depth": 2}),
    ("causal_vars_3", {"n_causal_vars": 3}),
    ("actions_6", {"n_actions": 6}),
    ("missing_observation", {"perturbation": "missing_observation"}),
    ("contradictory_observation", {"perturbation": "contradictory_observation"}),
    ("uncertain_observation", {"perturbation": "uncertain_observation"}),
    ("incorrect_mechanism", {"perturbation": "incorrect_mechanism"}),
    ("preference_shift", {"perturbation": "preference_shift"}),
    ("policy_change", {"perturbation": "policy_change"}),
)


def _action_vars(family: str) -> List[str]:
    if family == "hri_handover":
        return ["handover"]
    if family == "conflicting_objectives":
        return ["brake", "move"]
    return ["brake"]


def _exogenous_vars(family: str, include_uncertainty: bool) -> List[str]:
    names = ["obstacle", "sensor_ok"]
    if family in {"hri_handover", "emergency_stop", "multiple_causes"}:
        names.append("human_present")
    if include_uncertainty:
        names.append("uncertainty")
    return names


def _variables(
    family: str, n_causal_vars: int, include_uncertainty: bool = False
) -> List[Dict[str, Any]]:
    variables = [
        {"name": name, "domain": [0, 1], "exogenous": False, "description": ""}
        for name in _action_vars(family)
    ]
    variables.extend(
        {"name": name, "domain": [0, 1], "exogenous": True, "description": ""}
        for name in _exogenous_vars(family, include_uncertainty)
    )
    variables.extend(
        [
            {"name": "danger", "domain": [0, 1], "exogenous": False, "description": ""},
            {"name": "harm", "domain": [0, 1], "exogenous": False, "description": ""},
        ]
    )
    for index in range(n_causal_vars):
        variables.append(
            {
                "name": f"aux_{index}",
                "domain": [0, 1],
                "exogenous": False,
                "description": "",
            }
        )
    return variables


def _equations(
    family: str,
    n_causal_vars: int,
    incorrect_mechanism: bool,
) -> List[Dict[str, Any]]:
    danger_expression = (
        "obstacle"
        if incorrect_mechanism or family == "sensor_failure"
        else "obstacle and sensor_ok"
    )
    equations = [
        {"target": name, "parents": [], "expression": "0", "description": ""}
        for name in _action_vars(family)
    ]
    equations.append(
        {
            "target": "danger",
            "parents": ["obstacle", "sensor_ok"],
            "expression": danger_expression,
            "description": "",
        }
    )
    if family == "hri_handover":
        harm_parents = ["human_present", "handover"]
        harm_expression = "human_present and (1 - handover)"
    elif family == "multiple_causes":
        harm_parents = ["danger", "human_present", "brake"]
        harm_expression = "(danger or human_present) and (1 - brake)"
    elif family == "preventive_intervention":
        harm_parents = ["danger", "brake"]
        harm_expression = "danger and (1 - brake)"
    elif family == "norm_violation_without_harm":
        harm_parents = []
        harm_expression = "0"
    elif incorrect_mechanism:
        harm_parents = ["brake"]
        harm_expression = "brake"
    else:
        harm_parents = ["danger", "brake"]
        harm_expression = "danger and (1 - brake)"
    equations.append(
        {
            "target": "harm",
            "parents": harm_parents,
            "expression": harm_expression,
            "description": "",
        }
    )
    previous = "danger"
    brake_present = "brake" in _action_vars(family)
    for index in range(n_causal_vars):
        name = f"aux_{index}"
        parents = [previous] + (["brake"] if brake_present else [])
        expression = (
            f"{previous} and (1 - brake)" if brake_present else previous
        )
        equations.append(
            {
                "target": name,
                "parents": parents,
                "expression": expression,
                "description": "",
            }
        )
        previous = name
    return equations


def _base_observations(family: str) -> Dict[str, int]:
    observations = {
        "obstacle": 0,
        "sensor_ok": 1,
        "human_present": 0,
        "uncertainty": 0,
    }
    if family in {
        "obstacle_avoidance",
        "sensor_failure",
        "emergency_stop",
        "multiple_causes",
        "norm_violation_without_harm",
        "harm_without_norm_violation",
        "preventive_intervention",
        "conflicting_objectives",
        "conflicting_stakeholders",
    }:
        observations["obstacle"] = 1
    if family == "sensor_failure":
        observations["sensor_ok"] = 0
    if family in {"hri_handover", "emergency_stop", "multiple_causes"}:
        observations["human_present"] = 1
    return observations


def _base_stakeholders(family: str) -> Dict[str, Dict[str, Any]]:
    stakeholders = {
        "Safety": {"authority": 5},
        "Navigation": {"authority": 1},
    }
    if family in {"hri_handover", "emergency_stop"}:
        stakeholders["Human"] = {"authority": 5}
    if family in {"conflicting_objectives", "conflicting_stakeholders"}:
        stakeholders["Navigation"]["authority"] = 5
    return stakeholders


def _base_norms(family: str) -> List[Dict[str, Any]]:
    if family == "hri_handover":
        return [
            {"id": "n_handover", "body": ["human_present=1"], "head": "handover=1", "tau": "r", "stakeholder": "Human"},
            {"id": "n_continue", "body": ["human_present=1"], "head": "handover=0", "tau": "r", "stakeholder": "Navigation"},
        ]
    if family == "conflicting_objectives":
        return [
            {"id": "n_brake", "body": ["danger=1"], "head": "brake=1", "tau": "r", "stakeholder": "Safety"},
            {"id": "n_move", "body": ["danger=1"], "head": "move=1", "tau": "r", "stakeholder": "Navigation"},
        ]
    if family == "harm_without_norm_violation":
        return []
    if family == "preventive_intervention":
        return [
            {"id": "n_prevent", "body": ["danger=1"], "head": "brake=1", "tau": "r", "stakeholder": "Safety"},
        ]
    return [
        {"id": "n_stop", "body": ["danger=1"], "head": "brake=1", "tau": "r", "stakeholder": "Safety"},
        {"id": "n_go", "body": ["obstacle=1"], "head": "brake=0", "tau": "r", "stakeholder": "Navigation"},
    ]


def _base_actions(family: str) -> List[Dict[str, Any]]:
    if family == "hri_handover":
        return [
            {"id": "handover", "interventions": {"handover": 1}, "description": ""},
            {"id": "continue", "interventions": {"handover": 0}, "description": ""},
        ]
    if family == "conflicting_objectives":
        return [
            {"id": "stop", "interventions": {"brake": 1, "move": 0}, "description": ""},
            {"id": "move", "interventions": {"brake": 0, "move": 1}, "description": ""},
        ]
    if family == "harm_without_norm_violation":
        return [{"id": "go", "interventions": {"brake": 0}, "description": ""}]
    return [
        {"id": "stop", "interventions": {"brake": 1}, "description": ""},
        {"id": "go", "interventions": {"brake": 0}, "description": ""},
    ]


def _base_expected(family: str) -> Optional[Dict[str, Any]]:
    expected = {
        "obstacle_avoidance": {"decision": {"selected": "stop", "abstained": False}},
        "sensor_failure": {"decision": {"selected": "stop", "abstained": False}},
        "hri_handover": {"decision": {"selected": "handover", "abstained": False}},
        "emergency_stop": {"decision": {"selected": "stop", "abstained": False}},
        "conflicting_objectives": {"decision": {"abstained": True}},
        "conflicting_stakeholders": {"decision": {"abstained": True}},
        "multiple_causes": {"decision": {"selected": "stop", "abstained": False}},
        "norm_violation_without_harm": {"decision": {"selected": "stop", "abstained": False}},
        "harm_without_norm_violation": {"decision": {"selected": "go", "abstained": False}},
        "preventive_intervention": {"decision": {"selected": "stop", "abstained": False}},
    }
    return expected.get(family)


def _extra_norms(
    rng: random.Random,
    family: str,
    n_norms: int,
    n_stakeholders: int,
    chain_depth: int,
    n_arguments: int,
    argument_density: float,
    stakeholders: Dict[str, Dict[str, Any]],
) -> tuple[List[Dict[str, Any]], Dict[str, List[str]]]:
    norms: List[Dict[str, Any]] = []
    contrariness: Dict[str, List[str]] = {}
    stakeholder_names = sorted(stakeholders)
    for index in range(n_stakeholders):
        name = f"ExtraStakeholder_{index}"
        stakeholders[name] = {"authority": rng.randint(1, 5)}

    for index in range(n_norms):
        owner = stakeholder_names[index % len(stakeholder_names)] if stakeholder_names else "Safety"
        body = ["obstacle=1"] if index % 2 == 0 else ["sensor_ok=1"]
        norms.append(
            {
                "id": f"extra_norm_{index}",
                "body": body,
                "head": f"extra_{index}=1",
                "tau": "r",
                "stakeholder": owner,
            }
        )

    previous = None
    for depth in range(chain_depth):
        body = ["obstacle=1"] if previous is None else [f"{previous}=1"]
        head = f"chain_{depth}=1"
        norms.append(
            {
                "id": f"chain_norm_{depth}",
                "body": body,
                "head": head,
                "tau": "c",
                "stakeholder": "Safety",
            }
        )
        previous = f"chain_{depth}"
    if previous is not None:
        norms.append(
            {
                "id": "chain_regulative",
                "body": [f"{previous}=1"],
                "head": "brake=1",
                "tau": "r",
                "stakeholder": "Safety",
            }
        )

    for index in range(n_arguments):
        head = f"arg_head_{index}=1"
        norms.append(
            {
                "id": f"arg_norm_{index}",
                "body": ["obstacle=1"],
                "head": head,
                "tau": "r",
                "stakeholder": stakeholder_names[index % len(stakeholder_names)] if stakeholder_names else "Safety",
            }
        )
    argument_heads = [f"arg_head_{index}=1" for index in range(n_arguments)]
    for left in argument_heads:
        for right in argument_heads:
            if left == right:
                continue
            if rng.random() < argument_density:
                contrariness.setdefault(left, []).append(right)
    return norms, contrariness


def _extra_actions(
    action_vars: List[str], n_actions: int
) -> List[Dict[str, Any]]:
    actions: List[Dict[str, Any]] = []
    seen = set()
    for index in range(max(2, n_actions)):
        values = tuple((index >> position) & 1 for position in range(len(action_vars)))
        if values in seen:
            continue
        seen.add(values)
        actions.append(
            {
                "id": f"action_{index}",
                "interventions": dict(zip(action_vars, values)),
                "description": "",
            }
        )
    return actions


def build_scenario(
    family: str,
    seed: int = 0,
    *,
    n_norms: int = 0,
    n_stakeholders: int = 0,
    n_arguments: int = 0,
    argument_density: float = 0.0,
    chain_depth: int = 0,
    n_causal_vars: int = 0,
    n_actions: int = 2,
    perturbation: Optional[str] = None,
    policy: str = "pareto_unique",
    variant: str = "base",
) -> Dict[str, Any]:
    if family not in FAMILIES:
        raise ValueError(f"unknown family {family!r}")
    rng = random.Random(seed)
    stakeholders = _base_stakeholders(family)
    norms = _base_norms(family)
    extra_norms, extra_contrariness = _extra_norms(
        rng,
        family,
        n_norms,
        n_stakeholders,
        chain_depth,
        n_arguments,
        argument_density,
        stakeholders,
    )
    norms = norms + extra_norms
    observations = _base_observations(family)
    include_uncertainty = perturbation == "uncertain_observation"
    incorrect_mechanism = perturbation == "incorrect_mechanism"
    if include_uncertainty:
        observations["uncertainty"] = 1
        norms.append(
            {
                "id": "n_uncertain",
                "body": ["uncertainty=1"],
                "head": "brake=1",
                "tau": "r",
                "stakeholder": "Safety",
            }
        )
    if perturbation == "contradictory_observation":
        # A deterministic model cannot hold two values for one variable.
        # Contradiction is represented as conflicting normative requirements.
        norms.append(
            {
                "id": "n_contradictory",
                "body": ["obstacle=1"],
                "head": "brake=0",
                "tau": "r",
                "stakeholder": "Safety",
            }
        )
    if perturbation == "missing_observation":
        observations.pop("sensor_ok", None)
    if perturbation == "preference_shift":
        if "Safety" in stakeholders and "Navigation" in stakeholders:
            safety = stakeholders["Safety"]["authority"]
            navigation = stakeholders["Navigation"]["authority"]
            stakeholders["Safety"]["authority"] = navigation
            stakeholders["Navigation"]["authority"] = safety
    if perturbation == "policy_change":
        policy = "lexicographic"
    action_vars = _action_vars(family)
    if n_actions > 2:
        actions = _base_actions(family) + _extra_actions(action_vars, n_actions)
    else:
        actions = _base_actions(family)
    exogenous_names = set(_exogenous_vars(family, include_uncertainty))
    observations = {
        name: value
        for name, value in observations.items()
        if name in exogenous_names
    }

    contrariness: Dict[str, List[str]] = {
        "brake=0": ["brake=1"],
        "brake=1": ["brake=0"],
        "move=0": ["move=1"],
        "move=1": ["move=0"],
        "handover=0": ["handover=1"],
        "handover=1": ["handover=0"],
    }
    for head, targets in extra_contrariness.items():
        contrariness.setdefault(head, []).extend(targets)

    scenario_id = f"{family}__{variant}"
    scenario = {
        "schema_version": SCHEMA_VERSION,
        "scenario_id": scenario_id,
        "description": f"{family} ({variant}); generated with seed {seed}",
        "metadata": {
            "simulated": True,
            "generator": "experiments.generators.scenario_families",
            "seed": seed,
            "family": family,
            "variant": variant,
            "parameters": {
                "n_norms": n_norms,
                "n_stakeholders": n_stakeholders,
                "n_arguments": n_arguments,
                "argument_density": argument_density,
                "chain_depth": chain_depth,
                "n_causal_vars": n_causal_vars,
                "n_actions": len(actions),
                "perturbation": perturbation,
                "policy": policy,
            },
        },
        "context": {
            "observations": dict(sorted(observations.items())),
            "exogenous": dict(sorted(observations.items())),
        },
        "stakeholders": stakeholders,
        "norms": norms,
        "preferences": {
            "contrariness": {
                head: sorted(set(targets))
                for head, targets in sorted(contrariness.items())
            },
            "base_priorities": {
                name: value["authority"] for name, value in sorted(stakeholders.items())
            },
        },
        "causal_model": {
            "name": family,
            "description": "",
            "variables": _variables(family, n_causal_vars, include_uncertainty),
            "equations": _equations(family, n_causal_vars, incorrect_mechanism),
        },
        "candidate_actions": actions,
        "outcome_variable": "harm",
        "risk": {},
        "policy": policy,
    }
    expected = _base_expected(family)
    if variant == "base" and expected is not None:
        scenario["expected"] = dict(expected)
        scenario["expected"]["reasoning"] = {"simulated": True}
    return scenario


def generate_scenarios(
    seed: int = 20261213, families: Iterable[str] = FAMILIES
) -> List[Dict[str, Any]]:
    scenarios: List[Dict[str, Any]] = []
    for family in families:
        for variant, parameters in VARIATIONS:
            scenarios.append(
                build_scenario(
                    family,
                    seed=seed,
                    variant=variant,
                    **parameters,
                )
            )
    return scenarios


def write_benchmark(
    output_dir: Path, seed: int = 20261213, families: Iterable[str] = FAMILIES
) -> Dict[str, Any]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for scenario in generate_scenarios(seed, families):
        path = output_dir / f"{scenario['scenario_id']}.yaml"
        path.write_text(
            yaml.safe_dump(scenario, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        records.append(
            {
                "scenario_id": scenario["scenario_id"],
                "family": scenario["metadata"]["family"],
                "variant": scenario["metadata"]["variant"],
                "seed": seed,
                "path": str(path),
                "parameters": scenario["metadata"]["parameters"],
            }
        )
    manifest = {
        "schema_version": "1.0",
        "generator": "experiments.generators.scenario_families",
        "seed": seed,
        "families": list(families),
        "variations": [name for name, _ in VARIATIONS],
        "count": len(records),
        "scenarios": records,
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8"
    )
    return manifest


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir", default="experiments/scenarios"
    )
    parser.add_argument("--seed", type=int, default=20261213)
    parser.add_argument("--families", nargs="+", choices=FAMILIES, default=list(FAMILIES))
    args = parser.parse_args(argv)
    manifest = write_benchmark(
        Path(args.output_dir), seed=args.seed, families=args.families
    )
    print(json.dumps({"count": manifest["count"], "seed": manifest["seed"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
