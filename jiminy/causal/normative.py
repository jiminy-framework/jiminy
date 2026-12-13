## @file normative.py
## @brief Causal consequence evaluation for normative decisions and audit trails.

"""Causal consequence evaluation for normative decisions.

This module keeps causal inference and normative evaluation separate:

1. the causal model predicts the consequences of candidate actions
   (interventions);
2. the JIMINY engine evaluates the resulting context under its normative
   semantics.

The result is a structured record of actions, predicted worlds, applicable and
violated norms, and causal outcomes.  Causal responsibility is *not* moral,
legal or institutional responsibility; the accountability report states this
explicitly.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Tuple

from .causes import responsibility_report
from .model import CausalModel


@dataclass(frozen=True)
class NormStatus:
    norm_id: str
    tau: str
    stakeholder: str
    applicable: bool
    activated: bool
    violated: bool
    reason: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "norm_id": self.norm_id,
            "tau": self.tau,
            "stakeholder": self.stakeholder,
            "applicable": self.applicable,
            "activated": self.activated,
            "violated": self.violated,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class ActionResult:
    action: Mapping[str, Any]
    world: Mapping[str, Any]
    context: Tuple[str, ...]
    institutional: FrozenSet[str]
    permissions: FrozenSet[str]
    obligations: FrozenSet[str]
    norm_statuses: Tuple[NormStatus, ...]
    model_hash: str
    semantics: str
    causal_outcomes: Mapping[str, Any] = field(default_factory=dict)

    @property
    def violations(self) -> Tuple[NormStatus, ...]:
        return tuple(status for status in self.norm_statuses if status.violated)

    @property
    def activated(self) -> Tuple[NormStatus, ...]:
        return tuple(status for status in self.norm_statuses if status.activated)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "action": dict(self.action),
            "world": dict(self.world),
            "context": list(self.context),
            "institutional": sorted(self.institutional),
            "permissions": sorted(self.permissions),
            "obligations": sorted(self.obligations),
            "norm_statuses": [status.to_dict() for status in self.norm_statuses],
            "violations": [status.to_dict() for status in self.violations],
            "activated": [status.to_dict() for status in self.activated],
            "model_hash": self.model_hash,
            "semantics": self.semantics,
            "causal_outcomes": dict(self.causal_outcomes),
        }


def default_fact_mapper(variable: str, value: Any) -> str:
    return f"{variable}={value}"


def evaluate_action(
    jim,
    model: CausalModel,
    exogenous: Mapping[str, Any],
    action: Mapping[str, Any],
    context_variables: Optional[Sequence[str]] = None,
    fact_mapper: Callable[[str, Any], str] = default_fact_mapper,
    semantics: str = "jiminy",
    causal_outcome_variables: Optional[Sequence[str]] = None,
) -> ActionResult:
    """Evaluate one candidate action by causal prediction and norms."""
    world = model.evaluate(exogenous=exogenous, interventions=action)
    if context_variables is None:
        context_variables = sorted(model.variables)
    context = tuple(fact_mapper(variable, world[variable]) for variable in context_variables)

    if semantics != "jiminy":
        raise ValueError("only semantics='jiminy' is currently supported")
    E, P, O = jim.compute_jiminy(context)
    active = set(E) | set(P) | set(O)

    statuses: List[NormStatus] = []
    for norm in jim.norms:
        applicable = all(body in active for body in norm.body)
        if norm.tau == "c":
            activated = norm.head in E
            violated = False
            reason = (
                "constitutive conclusion present"
                if activated
                else "constitutive conclusion not derived"
            )
        elif norm.tau == "p":
            activated = norm.head in P
            violated = False
            reason = (
                "permission active" if activated else "permission not active"
            )
        else:
            activated = norm.head in O
            violated = applicable and not activated
            if activated:
                reason = "obligation selected"
            elif applicable:
                contrary = sorted(
                    h for h in active if h in jim.contrary(norm.head)
                )
                reason = (
                    "obligation not selected; contrary active element(s): "
                    + (", ".join(contrary) if contrary else "none")
                )
            else:
                reason = "body not satisfied"
        statuses.append(
            NormStatus(
                norm_id=str(norm.id or ""),
                tau=norm.tau,
                stakeholder=norm.stakeholder,
                applicable=applicable,
                activated=activated,
                violated=violated,
                reason=reason,
            )
        )

    if causal_outcome_variables is None:
        causal_outcome_variables = sorted(model.variables)
    causal_outcomes = {
        variable: world[variable] for variable in causal_outcome_variables
    }
    return ActionResult(
        action=dict(action),
        world=dict(world),
        context=context,
        institutional=frozenset(E),
        permissions=frozenset(P),
        obligations=frozenset(O),
        norm_statuses=tuple(statuses),
        model_hash=model.hash(),
        semantics=semantics,
        causal_outcomes=causal_outcomes,
    )


def evaluate_actions(
    jim,
    model: CausalModel,
    exogenous: Mapping[str, Any],
    actions: Iterable[Mapping[str, Any]],
    **kwargs: Any,
) -> List[ActionResult]:
    return [
        evaluate_action(jim, model, exogenous, action, **kwargs)
        for action in actions
    ]


def rank_actions(
    results: Sequence[ActionResult],
    stakeholder_authority: Optional[Mapping[str, float]] = None,
) -> List[ActionResult]:
    """Rank actions by violations, activated norms, authority and action key.

    This is a deterministic engineering ranking, not a normative theory.  It is
    documented as a heuristic: fewer violations first, then more activated
    norms, then higher authority of activated norms, then lexicographic action.
    """
    authority = dict(stakeholder_authority or {})

    def key(result: ActionResult):
        activated_authority = sum(
            authority.get(status.stakeholder, 0.0)
            for status in result.activated
        )
        return (
            len(result.violations),
            -len(result.activated),
            -activated_authority,
            tuple(sorted((str(k), repr(v)) for k, v in result.action.items())),
        )

    return sorted(results, key=key)


def decision_provenance(
    result: ActionResult,
    arguments: Optional[Sequence[Any]] = None,
    acceptance: Optional[Mapping[str, Any]] = None,
    decision_id: Optional[str] = None,
    event_id: Optional[str] = None,
    agent_id: Optional[str] = None,
    model_version: Optional[str] = None,
    norm_version: Optional[str] = None,
    preference_version: Optional[str] = None,
    candidate_actions: Optional[Sequence[Mapping[str, Any]]] = None,
    observed_outcomes: Optional[Mapping[str, Any]] = None,
    explanations: Optional[Sequence[Any]] = None,
    verification: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    record = {
        "kind": "decision_provenance",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "model_hash": result.model_hash,
        "action": dict(result.action),
        "world": dict(result.world),
        "context": list(result.context),
        "institutional": sorted(result.institutional),
        "permissions": sorted(result.permissions),
        "obligations": sorted(result.obligations),
        "norm_statuses": [status.to_dict() for status in result.norm_statuses],
        "violations": [status.to_dict() for status in result.violations],
        "activated": [status.to_dict() for status in result.activated],
        "causal_outcomes": dict(result.causal_outcomes),
        "arguments": [
            getattr(argument, "id", str(argument)) for argument in (arguments or [])
        ],
        "acceptance": dict(acceptance or {}),
        # Phase IV §10: optional accountability identifiers and versions.
        "decision_id": decision_id,
        "event_id": event_id,
        "agent_id": agent_id,
        "model_version": model_version,
        "norm_version": norm_version,
        "preference_version": preference_version,
        "candidate_actions": [
            dict(action) for action in (candidate_actions or [])
        ],
        "observed_outcomes": dict(observed_outcomes or {}),
        "explanations": list(explanations or []),
        "verification": dict(verification or {}),
    }
    return record


def replay_decision(
    record: Mapping[str, Any],
    jim: Any,
    model: CausalModel,
    exogenous: Mapping[str, Any],
    fact_mapper: Callable[[str, Any], str] = default_fact_mapper,
    semantics: str = "jiminy",
) -> Dict[str, Any]:
    """Recompute a recorded decision from its action and the model version.

    Reproducible replay uses the recorded action and the supplied exogenous
    context; the record's ``model_hash`` is checked against the model.  The
    replay verifies the predicted world, context, institutional facts,
    permissions, obligations and norm statuses.  It does not verify that the
    recorded outcome happened in the real world.
    """
    errors: List[str] = []
    checks: Dict[str, Any] = {}
    claimed_hash = record.get("model_hash")
    checks["model_hash_matches"] = claimed_hash == model.hash()
    if claimed_hash != model.hash():
        errors.append("model hash mismatch")

    action = record.get("action")
    if not isinstance(action, Mapping):
        errors.append("record has no action mapping")
        return {
            "replayed": False,
            "verified": False,
            "checks": checks,
            "errors": errors,
            "model_hash": model.hash(),
            "replayed_result": None,
        }

    try:
        replayed = evaluate_action(
            jim,
            model,
            exogenous,
            action,
            fact_mapper=fact_mapper,
            semantics=semantics,
        )
    except Exception as exc:  # noqa: BLE001 - replay reports failures explicitly
        errors.append(f"cannot replay action: {exc}")
        return {
            "replayed": False,
            "verified": False,
            "checks": checks,
            "errors": errors,
            "model_hash": model.hash(),
            "replayed_result": None,
        }

    checks["world_matches"] = dict(replayed.world) == dict(
        record.get("world", {})
    )
    checks["context_matches"] = list(replayed.context) == list(
        record.get("context", [])
    )
    checks["institutional_matches"] = sorted(replayed.institutional) == sorted(
        record.get("institutional", [])
    )
    checks["permissions_matches"] = sorted(replayed.permissions) == sorted(
        record.get("permissions", [])
    )
    checks["obligations_matches"] = sorted(replayed.obligations) == sorted(
        record.get("obligations", [])
    )
    claimed_statuses = {
        status.get("norm_id"): status for status in record.get("norm_statuses", [])
    }
    replayed_statuses = {
        status.norm_id: status.to_dict() for status in replayed.norm_statuses
    }
    checks["norm_statuses_match"] = claimed_statuses == replayed_statuses
    for name, ok in checks.items():
        if not ok:
            errors.append(f"{name} failed")
    verified = not errors
    return {
        "replayed": True,
        "verified": verified,
        "checks": checks,
        "errors": errors,
        "model_hash": model.hash(),
        "replayed_result": replayed.to_dict(),
    }



def _canonical(record: Mapping[str, Any]) -> str:
    return json.dumps(
        record, sort_keys=True, separators=(",", ":"), default=repr
    )


def reconstruct_events(
    records: Sequence[Mapping[str, Any]],
) -> List[Dict[str, Any]]:
    """Reconstruct the sequence of decisions recorded in an audit trail.

    This is a lossless projection of the recorded fields needed to reconstruct
    events; it does not invent information that was not recorded.
    """
    events: List[Dict[str, Any]] = []
    for record in records:
        events.append(
            {
                "sequence": record.get("sequence"),
                "kind": record.get("kind"),
                "timestamp_utc": record.get("timestamp_utc"),
                "model_hash": record.get("model_hash"),
                "action": record.get("action"),
                "world": record.get("world"),
                "context": record.get("context"),
                "violations": [
                    violation.get("norm_id")
                    for violation in record.get("violations", [])
                ],
                "activated": [
                    status.get("norm_id")
                    for status in record.get("activated", [])
                ],
                "causal_outcomes": record.get("causal_outcomes"),
                "arguments": record.get("arguments"),
                "acceptance": record.get("acceptance"),
            }
        )
    return events


class AuditTrail:
    """Append-only, tamper-evident, serializable audit trail.

    Each record stores the hash of the previous record and its own record hash,
    forming a hash chain.  :meth:`verify_chain` recomputes the chain and reports
    whether it is intact.  This detects accidental or deliberate modification
    of recorded entries after the fact; it does not make the trail immutable
    against an attacker who rewrites the whole chain.
    """

    def __init__(self) -> None:
        self._records: List[Dict[str, Any]] = []

    def append(self, record: Mapping[str, Any]) -> Dict[str, Any]:
        entry = dict(record)
        entry["sequence"] = len(self._records) + 1
        entry["previous_hash"] = (
            self._records[-1]["record_hash"] if self._records else ""
        )
        payload = {k: v for k, v in entry.items() if k != "record_hash"}
        entry["record_hash"] = hashlib.sha256(
            _canonical(payload).encode("utf-8")
        ).hexdigest()
        self._records.append(entry)
        return entry

    def append_result(
        self,
        result: ActionResult,
        arguments: Optional[Sequence[Any]] = None,
        acceptance: Optional[Mapping[str, Any]] = None,
        **provenance_fields: Any,
    ) -> Dict[str, Any]:
        return self.append(
            decision_provenance(
                result,
                arguments=arguments,
                acceptance=acceptance,
                **provenance_fields,
            )
        )

    @property
    def records(self) -> Tuple[Dict[str, Any], ...]:
        return tuple(self._records)

    def verify_chain(self) -> Dict[str, Any]:
        """Recompute the hash chain and report the first inconsistency."""
        previous = ""
        for index, record in enumerate(self._records):
            expected_sequence = index + 1
            if record.get("sequence") != expected_sequence:
                return {
                    "valid": False,
                    "error": f"sequence mismatch at index {index}",
                    "length": len(self._records),
                }
            if record.get("previous_hash") != previous:
                return {
                    "valid": False,
                    "error": f"previous_hash mismatch at index {index}",
                    "length": len(self._records),
                }
            payload = {k: v for k, v in record.items() if k != "record_hash"}
            expected_hash = hashlib.sha256(
                _canonical(payload).encode("utf-8")
            ).hexdigest()
            if record.get("record_hash") != expected_hash:
                return {
                    "valid": False,
                    "error": f"record_hash mismatch at index {index}",
                    "length": len(self._records),
                }
            previous = record["record_hash"]
        return {"valid": True, "error": None, "length": len(self._records)}

    def reconstruct(self) -> List[Dict[str, Any]]:
        return reconstruct_events(self._records)

    def replay(
        self,
        jim: Any,
        model: CausalModel,
        exogenous: Any,
        fact_mapper: Callable[[str, Any], str] = default_fact_mapper,
        semantics: str = "jiminy",
    ) -> Dict[str, Any]:
        """Replay every recorded decision against the supplied model.

        ``exogenous`` may be a mapping (used for every record) or a callable
        ``record -> mapping`` for records that used different contexts.  Replay
        checks the recorded model hash, action, world, context, institutional
        facts, permissions, obligations and norm statuses.
        """
        results: List[Dict[str, Any]] = []
        for record in self._records:
            context = (
                exogenous(record)
                if callable(exogenous)
                else exogenous
            )
            results.append(
                replay_decision(
                    record,
                    jim,
                    model,
                    context,
                    fact_mapper=fact_mapper,
                    semantics=semantics,
                )
            )
        return {
            "records": len(results),
            "all_verified": all(result["verified"] for result in results),
            "results": results,
        }

    def to_dict(self) -> Dict[str, Any]:
        return {
            "kind": "audit_trail",
            "chain_valid": self.verify_chain()["valid"],
            "records": list(self._records),
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True, default=repr)


def accountability_report(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any,
    results: Sequence[ActionResult],
    stakeholder_authority: Optional[Mapping[str, float]] = None,
    prior: Optional[Sequence[Tuple[Mapping[str, Any], float]]] = None,
    max_worlds: int = 200_000,
) -> Dict[str, Any]:
    """Combine causal responsibility, norm compliance and stakeholder data.

    The report keeps causal responsibility separate from moral, legal or
    institutional responsibility and states the assumptions explicitly.  When an
    explicit epistemic state (``prior``) is supplied, causal blame is included;
    otherwise no probability is invented.
    """
    responsibility = responsibility_report(
        model,
        exogenous,
        outcome_variable,
        outcome_value,
        prior=prior,
        max_worlds=max_worlds,
    )
    ranked = rank_actions(results, stakeholder_authority)
    stakeholders = sorted(
        {
            status.stakeholder
            for result in results
            for status in result.norm_statuses
        }
    )
    report: Dict[str, Any] = {
        "outcome": {
            "variable": outcome_variable,
            "value": outcome_value,
            "actual_world": responsibility["actual_world"],
        },
        "causal_causes": responsibility["causes"],
        "cause_responsibility": responsibility["cause_responsibility"],
        "causal_responsibility": responsibility["responsibility"],
        "ranked_actions": [result.to_dict() for result in ranked],
        "stakeholders": stakeholders,
        "assumptions": [
            "the causal model is finite, deterministic and acyclic",
            "causal responsibility is computed from minimal actual causes",
            "norm violation is 'applicable regulative norm not selected'",
            "causal responsibility is not moral, legal or institutional responsibility",
            "blame requires an explicit epistemic state; no probability is invented",
        ],
    }
    if prior is not None:
        report["causal_blame"] = responsibility.get("blame", {})
        report["blame_prior"] = responsibility.get("blame_prior", [])
    return report
