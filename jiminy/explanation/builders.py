## @file builders.py
## @brief Explanation generation: adapt existing reasoning results to the schema.

"""Explanation generation (Phase V §4).

Each builder turns a result of one reasoning engine into a
:class:`jiminy.explanation.schema.Explanation`.  Generation is kept separate
from representation, verification and rendering.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from ..causal.causes import causal_explanation
from ..causal.certificates import (
    build_cause_certificate,
    verify_cause_certificate,
)
from ..causal.verification import verify_causal_explanation
from .schema import (
    SCHEMA_VERSION,
    AccountabilityPayload,
    ArgumentativePayload,
    CausalPayload,
    CompletenessStatus,
    ContrastivePayload,
    CounterfactualPayload,
    DecisionPayload,
    Explanation,
    ExplanationType,
    LogicalPayload,
    NormativePayload,
    VerificationStatus,
    answer_hash,
    make_explanation_id,
)


_CAUSAL_LIMITATIONS = [
    "model-relative: correctness is relative to the causal model and observations, "
    "not real-world causal validity",
    "completeness and AC3 minimality of the cause set are bounded by the "
    "configured search limits",
    "argument acceptance is not proof of causation",
]


def _finalize(explanation: Explanation, seed: str = "") -> Explanation:
    explanation.schema_version = SCHEMA_VERSION
    explanation.explanation_id = make_explanation_id(
        explanation.explanation_type,
        explanation.question,
        explanation.answer,
        seed,
    )
    explanation.provenance.setdefault("answer_hash", answer_hash(explanation.answer))
    explanation.provenance.setdefault("id_seed", seed)
    explanation.provenance.setdefault("generator", __name__)
    explanation.validate()
    return explanation


# ---------------------------------------------------------------------------
# Causal
# ---------------------------------------------------------------------------


def build_causal_explanation(
    model: Any,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any = None,
    *,
    question: Optional[str] = None,
    record: Optional[Mapping[str, Any]] = None,
) -> Explanation:
    """Build a causal explanation from a causal model and observations."""
    if record is None:
        record = causal_explanation(
            model, exogenous, outcome_variable, outcome_value
        )
    actual_value = record.get("outcome_value", outcome_value)
    causes = list(record.get("causes", []))
    responsibility = dict(record.get("responsibility", {}))

    certificates: List[Dict[str, Any]] = []
    for cause in causes:
        try:
            certificate = build_cause_certificate(
                model,
                exogenous,
                outcome_variable,
                actual_value,
                cause.get("variables", []),
                cause.get("alternative_values", []),
                cause.get("witness_variables", []),
                cause.get("witness_values", []),
            )
            certificate["verification"] = verify_cause_certificate(
                model, certificate
            )
            certificates.append(certificate)
        except Exception:  # pragma: no cover - defensive
            continue

    verification = verify_causal_explanation(model, record)
    status = (
        VerificationStatus.VERIFIED.value
        if verification["verified"]
        else VerificationStatus.FAILED.value
    )

    if causes:
        rendered = "; ".join(
            ", ".join(
                f"{variable}={value}"
                for variable, value in zip(
                    cause.get("variables", []), cause.get("values", [])
                )
            )
            for cause in causes
        )
        answer = (
            f"The observed outcome {outcome_variable}={actual_value} is explained "
            f"by the actual cause(s): {rendered}."
        )
    else:
        answer = (
            f"No actual cause was found for the observed outcome "
            f"{outcome_variable}={actual_value} within the configured search limits."
        )

    q = question or f"Why did {outcome_variable}={actual_value} occur?"
    payload = CausalPayload(
        outcome_variable=outcome_variable,
        outcome_value=actual_value,
        causes=causes,
        responsibility=responsibility,
        minimal_explanations=list(record.get("minimal_explanations", [])),
        model_hash=record.get("model_hash"),
        actual_world=dict(record.get("actual_world", {})),
    )
    explanation = Explanation(
        explanation_id="",
        schema_version=SCHEMA_VERSION,
        explanation_type=ExplanationType.CAUSAL,
        question=q,
        answer=answer,
        reasoning_engine="causal",
        formal_semantics=(
            "finite deterministic structural causal model; Halpern–Pearl actual "
            "causation (AC1, AC2(a), AC2(b), AC3) with responsibility"
        ),
        context=dict(exogenous),
        assumptions=[
            "finite deterministic acyclic causal model",
            "observations are the exogenous/observed context",
            "causes are computed relative to the model",
        ],
        evidence=[
            {"kind": "observation", "variable": key, "value": value}
            for key, value in sorted(exogenous.items())
        ],
        conclusions=[
            f"{cause_variable}={cause_value}"
            for cause in causes
            for cause_variable, cause_value in zip(
                cause.get("variables", []), cause.get("values", [])
            )
        ],
        causal_mechanisms=[
            {"source": source, "target": target}
            for source, target in record.get("graph", [])
        ],
        provenance={
            "model_hash": record.get("model_hash"),
            "exogenous": dict(exogenous),
            "generator": "jiminy.causal.causes.causal_explanation",
        },
        certificates=certificates,
        verification_status=status,
        completeness_status=CompletenessStatus.PARTIAL.value,
        limitations=list(_CAUSAL_LIMITATIONS),
        payload=payload.to_dict(),
    )
    return _finalize(explanation, seed=str(record.get("model_hash", "")))


# ---------------------------------------------------------------------------
# Counterfactual
# ---------------------------------------------------------------------------


def build_counterfactual_explanation(
    model: Any,
    observations: Mapping[str, Any],
    interventions: Mapping[str, Any],
    query: str,
    values: Optional[Sequence[Any]] = None,
    unique: Optional[bool] = None,
    *,
    question: Optional[str] = None,
) -> Explanation:
    """Build a counterfactual explanation (what would have happened)."""
    result: Optional[Mapping[str, Any]] = None
    if values is None:
        result = model.counterfactual(
            observations=dict(observations),
            interventions=dict(interventions),
            query=query,
        )
        values = list(result["values"])
        unique = bool(result["unique"])
    values = list(values or [])
    if unique is None:
        unique = len(values) <= 1
    rendered = ", ".join(str(value) for value in values)
    answer = (
        f"Under the counterfactual intervention "
        f"{dict(interventions)}, the query {query} would take value(s) {rendered}."
    )
    q = question or (
        f"What would {query} be if the intervention {dict(interventions)} "
        f"were applied?"
    )
    payload = CounterfactualPayload(
        query=query,
        observations=dict(observations),
        interventions=dict(interventions),
        values=values,
        unique=unique,
        comparison={
            "observed": observations.get(query),
            "counterfactual_values": values,
        },
    )
    explanation = Explanation(
        explanation_id="",
        schema_version=SCHEMA_VERSION,
        explanation_type=ExplanationType.COUNTERFACTUAL,
        question=q,
        answer=answer,
        reasoning_engine="causal",
        formal_semantics=(
            "finite deterministic structural causal model; counterfactual via "
            "abduction, action and prediction"
        ),
        context=dict(observations),
        assumptions=[
            "the observed world is the abduction context",
            "the intervention replaces the named structural mechanisms",
            "counterfactual values are model-relative",
        ],
        evidence=[
            {"kind": "observation", "variable": key, "value": value}
            for key, value in sorted(observations.items())
        ],
        interventions=[
            {"variable": key, "value": value}
            for key, value in sorted(interventions.items())
        ],
        counterfactual_outcomes={
            "query": query,
            "values": values,
            "unique": unique,
        },
        provenance={"model_hash": getattr(model, "hash", lambda: None)()},
        verification_status=VerificationStatus.UNVERIFIED.value,
        completeness_status=CompletenessStatus.PARTIAL.value,
        limitations=[
            "model-relative; not a real-world counterfactual claim",
            "uniqueness is reported but not proved for larger models",
        ],
        payload=payload.to_dict(),
    )
    return _finalize(
        explanation, seed=str(getattr(model, "hash", lambda: "")())
    )


# ---------------------------------------------------------------------------
# Logical
# ---------------------------------------------------------------------------


def build_logical_explanation(
    *,
    question: str,
    answer: str,
    context: Mapping[str, Any],
    assumptions: Optional[Sequence[str]] = None,
    evidence: Optional[Sequence[Mapping[str, Any]]] = None,
    conclusions: Optional[Sequence[str]] = None,
    derivation_steps: Optional[Sequence[Mapping[str, Any]]] = None,
    rules: Optional[Sequence[str]] = None,
    provenance: Optional[Mapping[str, Any]] = None,
) -> Explanation:
    """Build a logical (derivation) explanation."""
    conclusions_list = [str(item) for item in (conclusions or [])]
    payload = LogicalPayload(
        derivation_steps=[dict(step) for step in (derivation_steps or [])],
        rules=[str(rule) for rule in (rules or [])],
        premises=[str(item) for item in (evidence or [])],
        conclusion=conclusions_list[0] if conclusions_list else None,
    )
    explanation = Explanation(
        explanation_id="",
        schema_version=SCHEMA_VERSION,
        explanation_type=ExplanationType.LOGICAL,
        question=question,
        answer=answer,
        reasoning_engine="normative",
        formal_semantics="JIMINY constitutive closure and detachment",
        context=dict(context),
        assumptions=list(assumptions or []),
        evidence=[dict(item) for item in (evidence or [])],
        conclusions=conclusions_list,
        provenance=dict(provenance or {}),
        verification_status=VerificationStatus.UNVERIFIED.value,
        completeness_status=CompletenessStatus.UNKNOWN.value,
        limitations=[
            "logical derivation is relative to the supplied context and rules",
        ],
        payload=payload.to_dict(),
    )
    return _finalize(explanation)


# ---------------------------------------------------------------------------
# Normative
# ---------------------------------------------------------------------------


def build_normative_explanation(
    *,
    question: str,
    answer: str,
    applicable_norms: Sequence[Mapping[str, Any]],
    obligations: Sequence[str] = (),
    permissions: Sequence[str] = (),
    prohibitions: Sequence[str] = (),
    violations: Sequence[str] = (),
    activated: Sequence[str] = (),
    context: Optional[Mapping[str, Any]] = None,
    stakeholders: Optional[Sequence[str]] = None,
    assumptions: Optional[Sequence[str]] = None,
) -> Explanation:
    """Build a normative explanation (which norms apply / are violated)."""
    payload = NormativePayload(
        norm_statuses=[dict(item) for item in applicable_norms],
        obligations=[str(item) for item in obligations],
        permissions=[str(item) for item in permissions],
        prohibitions=[str(item) for item in prohibitions],
        violations=[str(item) for item in violations],
        activated=[str(item) for item in activated],
    )
    explanation = Explanation(
        explanation_id="",
        schema_version=SCHEMA_VERSION,
        explanation_type=ExplanationType.NORMATIVE,
        question=question,
        answer=answer,
        reasoning_engine="normative",
        formal_semantics="JIMINY two-phase normative detachment",
        context=dict(context or {}),
        assumptions=list(
            assumptions
            or [
                "norm violation is the JIMINY notion: an applicable regulative "
                "norm that is not selected",
            ]
        ),
        evidence=[dict(item) for item in applicable_norms],
        conclusions=list(obligations) + list(permissions),
        applicable_norms=[dict(item) for item in applicable_norms],
        stakeholders=sorted(set(stakeholders or [])),
        verification_status=VerificationStatus.UNVERIFIED.value,
        completeness_status=CompletenessStatus.PARTIAL.value,
        limitations=[
            "JIMINY semantics, not a deontic logic",
            "permissions are approximated; no faithful deontic encoding",
        ],
        payload=payload.to_dict(),
    )
    return _finalize(explanation)


# ---------------------------------------------------------------------------
# Argumentative
# ---------------------------------------------------------------------------


def build_argumentative_explanation(
    *,
    question: str,
    answer: str,
    conclusion: str,
    arguments: Sequence[Mapping[str, Any]],
    attacks: Sequence[Mapping[str, Any]],
    defeats: Sequence[Mapping[str, Any]],
    acceptance: Mapping[str, Any],
    semantics: str = "",
    assumptions: Optional[Sequence[str]] = None,
    provenance: Optional[Mapping[str, Any]] = None,
) -> Explanation:
    """Build an argumentative explanation.

    Attacks and defeats are kept in distinct fields: an attack is not an
    effective defeat.
    """
    acceptance_dict = dict(acceptance)
    extensions = [
        [str(item) for item in extension]
        for extension in acceptance_dict.get("extensions", [])
    ]
    payload = ArgumentativePayload(
        conclusion=conclusion,
        argument_ids=[
            str(argument.get("id")) for argument in arguments if "id" in argument
        ],
        attacks=[dict(item) for item in attacks],
        defeats=[dict(item) for item in defeats],
        acceptance=acceptance_dict,
        extensions=extensions,
    )
    explanation = Explanation(
        explanation_id="",
        schema_version=SCHEMA_VERSION,
        explanation_type=ExplanationType.ARGUMENTATIVE,
        question=question,
        answer=answer,
        reasoning_engine="aspic+",
        formal_semantics=(
            f"ASPIC+ structured argumentation with {semantics or 'Dung'} semantics"
        ),
        assumptions=list(
            assumptions
            or [
                "finite ground propositional ASPIC+ theory",
                "attack is distinct from effective defeat",
                "argument acceptance is not proof of causation",
            ]
        ),
        conclusions=[conclusion],
        supporting_arguments=[dict(item) for item in arguments],
        attacking_arguments=[dict(item) for item in attacks],
        defeats=[dict(item) for item in defeats],
        provenance=dict(provenance or {}),
        verification_status=VerificationStatus.UNVERIFIED.value,
        completeness_status=CompletenessStatus.PARTIAL.value,
        limitations=[
            "structural verification is recomputation-based unless certificates "
            "are supplied",
        ],
        payload=payload.to_dict(),
    )
    return _finalize(explanation)


# ---------------------------------------------------------------------------
# Contrastive
# ---------------------------------------------------------------------------


def build_contrastive_explanation(
    *,
    question: str,
    answer: str,
    chosen: Optional[str],
    alternatives: Sequence[str],
    criteria: Mapping[str, Any],
    pareto_frontier: Sequence[str],
    unresolved: Sequence[str] = (),
    assumptions: Optional[Sequence[str]] = None,
    reason: str = "",
) -> Explanation:
    """Build a contrastive explanation (why A rather than B)."""
    payload = ContrastivePayload(
        chosen=chosen,
        alternatives=[str(item) for item in alternatives],
        criteria=dict(criteria),
        pareto_frontier=[str(item) for item in pareto_frontier],
        unresolved=[str(item) for item in unresolved],
        reason=reason or answer,
    )
    explanation = Explanation(
        explanation_id="",
        schema_version=SCHEMA_VERSION,
        explanation_type=ExplanationType.CONTRASTIVE,
        question=question,
        answer=answer,
        reasoning_engine="decision",
        formal_semantics=(
            "Pareto partial order over explicit decision criteria; no silent "
            "resolution of incomparable actions"
        ),
        assumptions=list(assumptions or []),
        conclusions=[chosen] if chosen else [],
        preferences=dict(criteria),
        provenance={"reason": reason or answer},
        verification_status=VerificationStatus.UNVERIFIED.value,
        completeness_status=CompletenessStatus.PARTIAL.value,
        limitations=[
            "contrastive comparison uses caller-supplied criteria",
            "risk is supplied by the caller and is not inferred",
        ],
        payload=payload.to_dict(),
    )
    return _finalize(explanation)


# ---------------------------------------------------------------------------
# Decision
# ---------------------------------------------------------------------------


def build_decision_explanation(
    decision: Any,
    *,
    question: Optional[str] = None,
    answer: Optional[str] = None,
) -> Explanation:
    """Build a decision explanation from a ``Decision`` object."""
    data = decision.to_dict()
    selected = data.get("selected")
    evidence = dict(data.get("evidence", {}) or {})
    payload = DecisionPayload(
        policy=data.get("policy", ""),
        selected=selected,
        selected_criteria=dict(data.get("selected_criteria") or {}),
        ranked=list(data.get("ranked", [])),
        pareto_frontier=list(data.get("pareto_frontier", [])),
        unresolved=list(data.get("unresolved", [])),
        abstained=bool(data.get("abstained", False)),
        reason=str(data.get("reason", "")),
        evidence=evidence,
        policy_version=str(data.get("policy_version", "1")),
        policy_parameters=dict(data.get("policy_parameters") or {}),
        policy_metadata=dict(data.get("policy_metadata") or {}),
        rationale=dict(data.get("rationale") or {}),
        rejected=list(data.get("rejected", [])),
        evaluations=list(data.get("evaluations", [])),
        tie_breaking=evidence.get("tie_breaking"),
        abstention_conditions=(
            ["no candidate actions supplied", "no feasible candidate"]
            if bool(data.get("abstained", False))
            else []
        ),
    )
    q = question or "Why was this action selected or why was the decision to abstain taken?"
    a = answer or payload.reason or "decision recorded"
    explanation = Explanation(
        explanation_id="",
        schema_version=SCHEMA_VERSION,
        explanation_type=ExplanationType.DECISION,
        question=q,
        answer=a,
        reasoning_engine="decision",
        formal_semantics=(
            "explicit decision policy over a Pareto partial order; abstains when "
            "incomparable actions are not explicitly resolved"
        ),
        context={"policy": payload.policy},
        assumptions=list(payload.evidence.get("assumptions", [])),
        evidence=[dict(item) for item in payload.ranked],
        conclusions=[selected] if selected else [],
        stakeholders=sorted(
            {
                str(item)
                for item in payload.evidence.get("stakeholders", [])
            }
        ),
        preferences={"pareto_frontier": payload.pareto_frontier},
        provenance=dict(data.get("provenance") or {}),
        verification_status=VerificationStatus.UNVERIFIED.value,
        completeness_status=CompletenessStatus.PARTIAL.value,
        limitations=[
            "deterministic causal models only; no distributional decision-making",
            "risk is caller-supplied, not inferred",
        ],
        payload=payload.to_dict(),
    )
    seed = str((data.get("provenance") or {}).get("model_hash", ""))
    return _finalize(explanation, seed=seed)


# ---------------------------------------------------------------------------
# Accountability
# ---------------------------------------------------------------------------


def build_accountability_explanation(
    record: Mapping[str, Any],
    *,
    verification: Optional[Mapping[str, Any]] = None,
    replay: Optional[Mapping[str, Any]] = None,
    question: Optional[str] = None,
    answer: Optional[str] = None,
) -> Explanation:
    """Build an accountability/provenance explanation."""
    verification_dict = dict(verification or {})
    payload = AccountabilityPayload(
        record=dict(record),
        verification=verification_dict,
        replay=dict(replay or {}),
    )
    all_verified = bool(verification_dict.get("all_verified", False))
    status = (
        VerificationStatus.VERIFIED.value
        if all_verified
        else VerificationStatus.UNVERIFIED.value
    )
    q = question or "What was done, why, and can the record be replayed?"
    a = answer or (
        "Accountability record for decision "
        f"{record.get('decision_id', '<unknown>')} with action "
        f"{record.get('action', '<unknown>')}; "
        + (
            "replay verified."
            if all_verified
            else "replay not verified."
        )
    )
    explanation = Explanation(
        explanation_id="",
        schema_version=SCHEMA_VERSION,
        explanation_type=ExplanationType.ACCOUNTABILITY,
        question=q,
        answer=a,
        reasoning_engine="accountability",
        formal_semantics=(
            "append-only hash chain over canonical decision records; replay "
            "recomputes the recorded decision from the recorded model and action"
        ),
        context={
            "decision_id": record.get("decision_id"),
            "event_id": record.get("event_id"),
            "agent_id": record.get("agent_id"),
        },
        assumptions=[
            "the recorded model version and action are available for replay",
            "a hash chain is tamper-evident, not authenticating",
        ],
        evidence=[dict(record)],
        provenance=dict(record),
        verification_status=status,
        completeness_status=CompletenessStatus.PARTIAL.value,
        limitations=[
            "hash chain is tamper-evident, not immutable or authenticating",
            "replay establishes reproducibility, not that the observed outcome "
            "occurred in the real world",
            "no digital signatures or external anchoring",
        ],
        payload=payload.to_dict(),
    )
    seed = str(record.get("model_hash", ""))
    return _finalize(explanation, seed=seed)
