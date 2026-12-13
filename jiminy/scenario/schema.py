## @file schema.py
## @brief Versioned, documented scenario file schema and loader.

"""Scenario file schema (Phase V §8).

Scenario files are versioned, machine-readable and independent of the test
suite.  A file records metadata, context/observations, stakeholders, norms,
preferences, a causal model, candidate actions and (optionally) expected
reasoning/decision/explanation/verification properties.

The schema is intentionally a small, explicit subset of YAML/JSON; it is not a
general-purpose programming language.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Union

import yaml

from ..causal.model import CausalModel
from ..decision import CandidateAction
from ..end_to_end import Scenario
from ..norms import Norm


SCENARIO_SCHEMA_VERSION = "1.0"
SUPPORTED_SCENARIO_SCHEMA_VERSIONS = frozenset({"1.0"})

_REQUIRED_KEYS = (
    "schema_version",
    "scenario_id",
    "description",
    "causal_model",
    "norms",
    "candidate_actions",
    "outcome_variable",
)

_TAU_VALUES = frozenset({"c", "r", "p"})
_POLICIES = frozenset({"pareto_unique", "lexicographic", "abstain"})


class ScenarioSchemaError(ValueError):
    """Raised when a scenario file violates the scenario schema."""


def scenario_json_schema() -> Dict[str, Any]:
    """Return a JSON-schema-like description of the scenario format."""
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "JIMINY end-to-end scenario",
        "version": SCENARIO_SCHEMA_VERSION,
        "type": "object",
        "required": list(_REQUIRED_KEYS),
        "properties": {
            "schema_version": {"type": "string", "enum": sorted(SUPPORTED_SCENARIO_SCHEMA_VERSIONS)},
            "scenario_id": {"type": "string"},
            "description": {"type": "string"},
            "metadata": {
                "type": "object",
                "properties": {
                    "simulated": {"type": "boolean"},
                    "author": {"type": "string"},
                    "tags": {"type": "array", "items": {"type": "string"}},
                },
            },
            "context": {
                "type": "object",
                "properties": {
                    "observations": {"type": "object"},
                    "exogenous": {"type": "object"},
                },
            },
            "stakeholders": {
                "type": "object",
                "additionalProperties": {
                    "type": "object",
                    "properties": {"authority": {"type": "number"}},
                },
            },
            "norms": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["body", "head", "tau", "stakeholder"],
                    "properties": {
                        "id": {"type": "string"},
                        "body": {"type": "array", "items": {"type": "string"}},
                        "head": {"type": "string"},
                        "tau": {"type": "string", "enum": sorted(_TAU_VALUES)},
                        "stakeholder": {"type": "string"},
                    },
                },
            },
            "preferences": {
                "type": "object",
                "properties": {
                    "contrariness": {"type": "object"},
                    "base_priorities": {"type": "object"},
                },
            },
            "causal_model": {"type": "object"},
            "candidate_actions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["id", "interventions"],
                    "properties": {
                        "id": {"type": "string"},
                        "interventions": {"type": "object"},
                        "description": {"type": "string"},
                    },
                },
            },
            "outcome_variable": {"type": "string"},
            "risk": {"type": "object"},
            "policy": {"type": "string", "enum": sorted(_POLICIES)},
            "expected": {"type": "object"},
        },
    }


def _authority(value: Any) -> float:
    if isinstance(value, Mapping):
        value = value.get("authority", 0)
    return float(value)


def _contrariness(raw: Mapping[str, Any]) -> Dict[str, set]:
    return {
        str(head): {str(item) for item in targets}
        for head, targets in (raw or {}).items()
    }


def validate_scenario(data: Mapping[str, Any]) -> List[str]:
    """Return a list of schema violations (empty when valid)."""
    issues: List[str] = []
    if not isinstance(data, Mapping):
        return ["scenario must be a mapping"]
    for key in _REQUIRED_KEYS:
        if key not in data:
            issues.append(f"missing required key {key!r}")
    version = str(data.get("schema_version", ""))
    if version not in SUPPORTED_SCENARIO_SCHEMA_VERSIONS:
        issues.append(
            f"unsupported scenario schema_version {version!r}; supported: "
            f"{sorted(SUPPORTED_SCENARIO_SCHEMA_VERSIONS)}"
        )
    if not str(data.get("scenario_id", "")).strip():
        issues.append("scenario_id must be a non-empty string")
    if not str(data.get("description", "")).strip():
        issues.append("description must be a non-empty string")

    model_data = data.get("causal_model")
    model: Optional[CausalModel] = None
    if not isinstance(model_data, Mapping):
        issues.append("causal_model must be a mapping")
    else:
        try:
            model = CausalModel.from_dict(model_data)
        except Exception as exc:  # noqa: BLE001 - report schema errors
            issues.append(f"invalid causal_model: {exc}")
        else:
            issues.extend(f"causal_model: {issue}" for issue in model.validate())

    norms = data.get("norms")
    if not isinstance(norms, list):
        issues.append("norms must be a list")
    else:
        for index, norm in enumerate(norms):
            if not isinstance(norm, Mapping):
                issues.append(f"norm {index} must be a mapping")
                continue
            for key in ("body", "head", "tau", "stakeholder"):
                if key not in norm:
                    issues.append(f"norm {index} missing {key!r}")
            if norm.get("tau") not in _TAU_VALUES:
                issues.append(f"norm {index} has invalid tau {norm.get('tau')!r}")
            if not isinstance(norm.get("body", []), list):
                issues.append(f"norm {index} body must be a list")

    actions = data.get("candidate_actions")
    if not isinstance(actions, list) or not actions:
        issues.append("candidate_actions must be a non-empty list")
    else:
        seen = set()
        for index, action in enumerate(actions):
            if not isinstance(action, Mapping):
                issues.append(f"candidate_action {index} must be a mapping")
                continue
            action_id = action.get("id")
            if not isinstance(action_id, str) or not action_id:
                issues.append(f"candidate_action {index} id must be non-empty")
            elif action_id in seen:
                issues.append(f"duplicate candidate action id {action_id!r}")
            else:
                seen.add(action_id)
            if not isinstance(action.get("interventions"), Mapping):
                issues.append(
                    f"candidate_action {index} interventions must be a mapping"
                )

    outcome = data.get("outcome_variable")
    if not isinstance(outcome, str) or not outcome:
        issues.append("outcome_variable must be a non-empty string")
    elif model is not None and outcome not in model.variables:
        issues.append(f"outcome_variable {outcome!r} is not in the causal model")

    stakeholders = data.get("stakeholders", {})
    if not isinstance(stakeholders, Mapping):
        issues.append("stakeholders must be a mapping")
    preferences = data.get("preferences", {})
    if not isinstance(preferences, Mapping):
        issues.append("preferences must be a mapping")

    policy = data.get("policy", "pareto_unique")
    if policy not in _POLICIES:
        issues.append(f"invalid policy {policy!r}")
    risk = data.get("risk", {})
    if not isinstance(risk, Mapping):
        issues.append("risk must be a mapping")
    else:
        for action_id, value in risk.items():
            if not isinstance(value, (int, float)) or value < 0:
                issues.append(f"risk for {action_id!r} must be non-negative")

    return issues


def scenario_from_dict(data: Mapping[str, Any]) -> Scenario:
    """Build a :class:`~jiminy.end_to_end.Scenario` from a validated mapping."""
    issues = validate_scenario(data)
    if issues:
        raise ScenarioSchemaError("; ".join(issues))

    model = CausalModel.from_dict(data["causal_model"])
    context = data.get("context", {}) or {}
    exogenous = dict(
        context.get("exogenous")
        or context.get("observations")
        or {}
    )
    norms = [
        Norm(
            body=list(norm["body"]),
            head=str(norm["head"]),
            tau=str(norm["tau"]),
            stakeholder=str(norm["stakeholder"]),
            norm_id=norm.get("id"),
        )
        for norm in data["norms"]
    ]
    preferences = data.get("preferences", {}) or {}
    stakeholders = data.get("stakeholders", {}) or {}
    base_priorities = dict(preferences.get("base_priorities", {}) or {})
    if not base_priorities:
        base_priorities = {
            name: _authority(value) for name, value in stakeholders.items()
        }
    authority = {
        name: _authority(value) for name, value in stakeholders.items()
    }
    actions = [
        CandidateAction(
            action_id=str(action["id"]),
            interventions=dict(action["interventions"]),
            description=str(action.get("description", "")),
        )
        for action in data["candidate_actions"]
    ]
    return Scenario(
        scenario_id=str(data["scenario_id"]),
        description=str(data["description"]),
        model=model,
        exogenous=exogenous,
        norms=norms,
        contrariness=_contrariness(preferences.get("contrariness", {}) or {}),
        base_priorities=base_priorities,
        candidate_actions=actions,
        outcome_variable=str(data["outcome_variable"]),
        risk={key: float(value) for key, value in (data.get("risk", {}) or {}).items()},
        stakeholder_authority=authority,
        policy=str(data.get("policy", "pareto_unique")),
    )


def scenario_to_dict(scenario: Scenario) -> Dict[str, Any]:
    """Serialise a :class:`Scenario` to the versioned schema mapping."""
    stakeholders = {
        name: {"authority": value}
        for name, value in sorted(scenario.stakeholder_authority.items())
    }
    return {
        "schema_version": SCENARIO_SCHEMA_VERSION,
        "scenario_id": scenario.scenario_id,
        "description": scenario.description,
        "metadata": {"simulated": True},
        "context": {
            "observations": dict(sorted(scenario.exogenous.items())),
            "exogenous": dict(sorted(scenario.exogenous.items())),
        },
        "stakeholders": stakeholders,
        "norms": [
            {
                "id": norm.id,
                "body": list(norm.body),
                "head": norm.head,
                "tau": norm.tau,
                "stakeholder": norm.stakeholder,
            }
            for norm in scenario.norms
        ],
        "preferences": {
            "contrariness": {
                head: sorted(targets)
                for head, targets in sorted(scenario.contrariness.items())
            },
            "base_priorities": dict(sorted(scenario.base_priorities.items())),
        },
        "causal_model": scenario.model.to_dict(),
        "candidate_actions": [
            {
                "id": action.action_id,
                "interventions": dict(sorted(action.interventions.items())),
                "description": action.description,
            }
            for action in scenario.candidate_actions
        ],
        "outcome_variable": scenario.outcome_variable,
        "risk": dict(sorted(scenario.risk.items())),
        "policy": scenario.policy,
    }


def load_scenario_file(path: Union[str, Path]) -> Scenario:
    """Load and validate a scenario file."""
    source = Path(path)
    try:
        data = yaml.safe_load(source.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ScenarioSchemaError(f"cannot read scenario file: {exc}") from exc
    except yaml.YAMLError as exc:
        raise ScenarioSchemaError(f"invalid YAML: {exc}") from exc
    if not isinstance(data, Mapping):
        raise ScenarioSchemaError("scenario file must contain a mapping")
    return scenario_from_dict(data)


def save_scenario_file(
    scenario: Scenario, path: Union[str, Path]
) -> Path:
    """Write a scenario to a versioned YAML file."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        yaml.safe_dump(
            scenario_to_dict(scenario),
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    return destination
