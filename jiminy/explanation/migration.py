## @file migration.py
## @brief Migration of legacy explanation dictionaries into the unified schema.

"""Migration strategy for pre-schema explanation objects (Phase V §4).

Before Phase V, explanations existed as ad-hoc dictionaries produced by
``causal_explanation``, ``aspic.explanations.explain_conclusion``, the
end-to-end harness and the decision engine.  :func:`migrate_legacy_explanation`
detects the legacy shape, wraps it in the versioned envelope, and records the
original object under ``payload["legacy"]`` so no information is lost.

The migration is *non-destructive*: it never rewrites the original object.  A
legacy record is never claimed to be semantically verified; it is migrated with
``verification_status="UNVERIFIED"`` until an independent verifier is run.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional

from .builders import _finalize
from .schema import (
    SCHEMA_VERSION,
    AccountabilityPayload,
    ArgumentativePayload,
    CausalPayload,
    CompletenessStatus,
    ContrastivePayload,
    DecisionPayload,
    Explanation,
    ExplanationSchemaError,
    ExplanationType,
    NormativePayload,
    VerificationStatus,
)


def _detect_kind(legacy: Mapping[str, Any], kind: Optional[str]) -> str:
    if kind:
        return kind
    explicit = legacy.get("kind") or legacy.get("explanation_type")
    if explicit:
        return str(explicit)
    if "outcome_variable" in legacy and "causes" in legacy:
        return ExplanationType.CAUSAL.value
    if "policy" in legacy and "ranked" in legacy:
        return ExplanationType.DECISION.value
    if "norm_statuses" in legacy:
        return ExplanationType.NORMATIVE.value
    if "conclusion" in legacy and ("arguments" in legacy or "attacks" in legacy):
        return ExplanationType.ARGUMENTATIVE.value
    if "decision_id" in legacy and "action" in legacy:
        return ExplanationType.ACCOUNTABILITY.value
    if "reason" in legacy and "selected" in legacy:
        return ExplanationType.CONTRASTIVE.value
    raise ExplanationSchemaError(
        "cannot infer the explanation kind of the legacy record"
    )


def migrate_legacy_explanation(
    legacy: Mapping[str, Any],
    kind: Optional[str] = None,
) -> Explanation:
    """Wrap a legacy explanation dictionary in the unified schema."""
    if not isinstance(legacy, Mapping):
        raise ExplanationSchemaError("legacy explanation must be a mapping")
    if "schema_version" in legacy:
        return Explanation.from_dict(legacy)

    resolved = _detect_kind(legacy, kind)
    try:
        explanation_type = ExplanationType(resolved)
    except ValueError as exc:
        raise ExplanationSchemaError(
            f"unknown legacy explanation kind {resolved!r}"
        ) from exc

    seed = str(legacy.get("model_hash", ""))
    question = str(
        legacy.get("question")
        or {
            ExplanationType.CAUSAL: "Why did the outcome occur?",
            ExplanationType.COUNTERFACTUAL: "What would have happened?",
            ExplanationType.CONTRASTIVE: "Why was this action selected?",
            ExplanationType.DECISION: "Why was this decision taken?",
            ExplanationType.ARGUMENTATIVE: "Why is the conclusion accepted?",
            ExplanationType.NORMATIVE: "Which norms apply?",
            ExplanationType.LOGICAL: "What derives the conclusion?",
            ExplanationType.ACCOUNTABILITY: "What was recorded and why?",
        }[explanation_type]
    )
    payload: dict
    answer: str
    conclusions: list
    verification_status = VerificationStatus.UNVERIFIED.value
    limitations = ["migrated from a legacy explanation object; not independently verified"]

    if explanation_type is ExplanationType.CAUSAL:
        payload = CausalPayload(
            outcome_variable=legacy.get("outcome_variable"),
            outcome_value=legacy.get("outcome_value"),
            causes=list(legacy.get("causes", [])),
            responsibility=dict(legacy.get("responsibility", {})),
            minimal_explanations=list(legacy.get("minimal_explanations", [])),
            model_hash=legacy.get("model_hash"),
            actual_world=dict(legacy.get("actual_world", {})),
        ).to_dict()
        payload["legacy"] = dict(legacy)
        answer = str(
            legacy.get("answer")
            or (
                f"Legacy causal explanation for "
                f"{legacy.get('outcome_variable')}={legacy.get('outcome_value')}."
            )
        )
        conclusions = [
            f"{cause_variable}={cause_value}"
            for cause in legacy.get("causes", [])
            for cause_variable, cause_value in zip(
                cause.get("variables", []), cause.get("values", [])
            )
        ]
    elif explanation_type is ExplanationType.COUNTERFACTUAL:
        payload = {
            "query": legacy.get("query"),
            "observations": dict(legacy.get("observations", {})),
            "interventions": dict(legacy.get("interventions", {})),
            "values": list(legacy.get("values", [])),
            "unique": legacy.get("unique"),
            "legacy": dict(legacy),
        }
        answer = str(legacy.get("answer") or "Legacy counterfactual explanation.")
        conclusions = []
    elif explanation_type is ExplanationType.CONTRASTIVE:
        payload = ContrastivePayload(
            chosen=legacy.get("selected"),
            alternatives=list(legacy.get("alternatives", [])),
            criteria=dict(legacy.get("criteria", {})),
            pareto_frontier=list(legacy.get("pareto_frontier", [])),
            unresolved=list(legacy.get("unresolved", [])),
            reason=str(legacy.get("reason", "")),
        ).to_dict()
        payload["selected"] = legacy.get("selected")
        payload["legacy"] = dict(legacy)
        answer = str(legacy.get("reason") or "Legacy contrastive explanation.")
        conclusions = [legacy["selected"]] if legacy.get("selected") else []
    elif explanation_type is ExplanationType.DECISION:
        payload = DecisionPayload(
            policy=str(legacy.get("policy", "")),
            selected=legacy.get("selected"),
            selected_criteria=dict(legacy.get("selected_criteria") or {}),
            ranked=list(legacy.get("ranked", [])),
            pareto_frontier=list(legacy.get("pareto_frontier", [])),
            unresolved=list(legacy.get("unresolved", [])),
            abstained=bool(legacy.get("abstained", False)),
            reason=str(legacy.get("reason", "")),
            evidence=dict(legacy.get("evidence", {}) or {}),
        ).to_dict()
        payload["legacy"] = dict(legacy)
        answer = str(legacy.get("reason") or "Legacy decision explanation.")
        conclusions = [legacy["selected"]] if legacy.get("selected") else []
    elif explanation_type is ExplanationType.ARGUMENTATIVE:
        payload = ArgumentativePayload(
            conclusion=legacy.get("conclusion"),
            argument_ids=[
                str(argument.get("id"))
                for argument in legacy.get("arguments", [])
                if "id" in argument
            ],
            attacks=list(legacy.get("attacks", [])),
            defeats=list(legacy.get("defeats", [])),
            acceptance=dict(legacy.get("acceptance", {})),
        ).to_dict()
        payload["legacy"] = dict(legacy)
        answer = str(legacy.get("answer") or "Legacy argumentative explanation.")
        conclusions = [str(legacy["conclusion"])] if legacy.get("conclusion") else []
    elif explanation_type is ExplanationType.NORMATIVE:
        payload = NormativePayload(
            norm_statuses=list(legacy.get("norm_statuses", [])),
            obligations=list(legacy.get("obligations", [])),
            permissions=list(legacy.get("permissions", [])),
            prohibitions=list(legacy.get("prohibitions", [])),
            violations=list(legacy.get("violations", [])),
            activated=list(legacy.get("activated", [])),
        ).to_dict()
        payload["legacy"] = dict(legacy)
        answer = str(legacy.get("answer") or "Legacy normative explanation.")
        conclusions = list(legacy.get("obligations", []))
    elif explanation_type is ExplanationType.ACCOUNTABILITY:
        payload = AccountabilityPayload(
            record=dict(legacy),
            verification=dict(legacy.get("verification", {}) or {}),
        ).to_dict()
        answer = str(legacy.get("answer") or "Legacy accountability record.")
        conclusions = []
    else:  # logical
        payload = {"legacy": dict(legacy)}
        answer = str(legacy.get("answer") or "Legacy logical explanation.")
        conclusions = list(legacy.get("conclusions", []))

    explanation = Explanation(
        explanation_id="",
        schema_version=SCHEMA_VERSION,
        explanation_type=explanation_type,
        question=question,
        answer=answer,
        reasoning_engine=str(legacy.get("reasoning_engine", "")),
        formal_semantics=str(legacy.get("formal_semantics", "")),
        context=dict(legacy.get("context", {}) or {}),
        assumptions=list(legacy.get("assumptions", []) or []),
        evidence=list(legacy.get("evidence", []) or []),
        conclusions=conclusions,
        provenance={"model_hash": legacy.get("model_hash"), "migrated": True},
        verification_status=verification_status,
        completeness_status=CompletenessStatus.UNKNOWN.value,
        limitations=limitations,
        payload=payload,
    )
    return _finalize(explanation, seed=seed)
