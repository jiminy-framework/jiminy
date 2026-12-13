## @file schema.py
## @brief Versioned, machine-readable explanation schema for all reasoning kinds.

"""Versioned explanation representation (Phase V §4).

This module defines the *representation* of a unified explanation.  Generation
lives in :mod:`jiminy.explanation.builders`, verification in
:mod:`jiminy.explanation.verification` and rendering in
:mod:`jiminy.explanation.rendering`.

The record deliberately uses a common envelope (identity, question, answer,
provenance, verification and completeness status, limitations) plus a typed,
explanation-specific ``payload``.  Explanations are not forced to populate every
envelope field: absent information stays empty rather than being fabricated.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Mapping, Optional


SCHEMA_VERSION = "1.0"
SUPPORTED_SCHEMA_VERSIONS = frozenset({"1.0"})


class ExplanationSchemaError(ValueError):
    """Raised when an explanation record violates the schema."""


class ExplanationType(str, Enum):
    """The eight explanation kinds supported by the unified schema."""

    LOGICAL = "logical"
    NORMATIVE = "normative"
    ARGUMENTATIVE = "argumentative"
    CAUSAL = "causal"
    COUNTERFACTUAL = "counterfactual"
    CONTRASTIVE = "contrastive"
    DECISION = "decision"
    ACCOUNTABILITY = "accountability"


class VerificationStatus(str, Enum):
    VERIFIED = "VERIFIED"
    FAILED = "FAILED"
    UNVERIFIED = "UNVERIFIED"
    PARTIAL = "PARTIAL"


class CompletenessStatus(str, Enum):
    COMPLETE = "COMPLETE"
    PARTIAL = "PARTIAL"
    UNKNOWN = "UNKNOWN"


# ---------------------------------------------------------------------------
# Typed, explanation-specific payloads
# ---------------------------------------------------------------------------


@dataclass
class LogicalPayload:
    derivation_steps: List[Dict[str, Any]] = field(default_factory=list)
    rules: List[str] = field(default_factory=list)
    premises: List[str] = field(default_factory=list)
    conclusion: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class NormativePayload:
    norm_statuses: List[Dict[str, Any]] = field(default_factory=list)
    obligations: List[str] = field(default_factory=list)
    permissions: List[str] = field(default_factory=list)
    prohibitions: List[str] = field(default_factory=list)
    violations: List[str] = field(default_factory=list)
    activated: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ArgumentativePayload:
    conclusion: Optional[str] = None
    argument_ids: List[str] = field(default_factory=list)
    attacks: List[Dict[str, Any]] = field(default_factory=list)
    defeats: List[Dict[str, Any]] = field(default_factory=list)
    acceptance: Dict[str, Any] = field(default_factory=dict)
    extensions: List[List[str]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CausalPayload:
    outcome_variable: Optional[str] = None
    outcome_value: Any = None
    causes: List[Dict[str, Any]] = field(default_factory=list)
    responsibility: Dict[str, Any] = field(default_factory=dict)
    minimal_explanations: List[Dict[str, Any]] = field(default_factory=list)
    model_hash: Optional[str] = None
    actual_world: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CounterfactualPayload:
    query: Optional[str] = None
    observations: Dict[str, Any] = field(default_factory=dict)
    interventions: Dict[str, Any] = field(default_factory=dict)
    values: List[Any] = field(default_factory=list)
    unique: Optional[bool] = None
    comparison: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ContrastivePayload:
    chosen: Optional[str] = None
    alternatives: List[str] = field(default_factory=list)
    criteria: Dict[str, Any] = field(default_factory=dict)
    pareto_frontier: List[str] = field(default_factory=list)
    unresolved: List[str] = field(default_factory=list)
    reason: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class DecisionPayload:
    policy: str = ""
    selected: Optional[str] = None
    selected_criteria: Dict[str, Any] = field(default_factory=dict)
    ranked: List[Dict[str, Any]] = field(default_factory=list)
    pareto_frontier: List[str] = field(default_factory=list)
    unresolved: List[str] = field(default_factory=list)
    abstained: bool = False
    reason: str = ""
    evidence: Dict[str, Any] = field(default_factory=dict)
    policy_version: str = "1"
    policy_parameters: Dict[str, Any] = field(default_factory=dict)
    policy_metadata: Dict[str, Any] = field(default_factory=dict)
    rationale: Dict[str, Any] = field(default_factory=dict)
    rejected: List[Dict[str, Any]] = field(default_factory=list)
    evaluations: List[Dict[str, Any]] = field(default_factory=list)
    tie_breaking: Optional[str] = None
    abstention_conditions: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AccountabilityPayload:
    record: Dict[str, Any] = field(default_factory=dict)
    verification: Dict[str, Any] = field(default_factory=dict)
    replay: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


_PAYLOAD_TYPES = {
    ExplanationType.LOGICAL: LogicalPayload,
    ExplanationType.NORMATIVE: NormativePayload,
    ExplanationType.ARGUMENTATIVE: ArgumentativePayload,
    ExplanationType.CAUSAL: CausalPayload,
    ExplanationType.COUNTERFACTUAL: CounterfactualPayload,
    ExplanationType.CONTRASTIVE: ContrastivePayload,
    ExplanationType.DECISION: DecisionPayload,
    ExplanationType.ACCOUNTABILITY: AccountabilityPayload,
}


def payload_class(explanation_type: ExplanationType):
    return _PAYLOAD_TYPES[explanation_type]


# ---------------------------------------------------------------------------
# JSON safety
# ---------------------------------------------------------------------------


def jsonable(value: Any) -> Any:
    """Recursively convert ``value`` into plain JSON-serialisable objects."""
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, Mapping):
        return {str(key): jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [jsonable(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return repr(value)


def make_explanation_id(
    explanation_type: ExplanationType,
    question: str,
    answer: str,
    seed: str = "",
) -> str:
    """Deterministic, content-addressed explanation identifier."""
    canonical = json.dumps(
        {
            "type": explanation_type.value,
            "question": question,
            "answer": answer,
            "seed": seed,
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]
    return f"{explanation_type.value[:3]}-{digest}"


def answer_hash(answer: str) -> str:
    return hashlib.sha256(answer.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Envelope
# ---------------------------------------------------------------------------


@dataclass
class Explanation:
    """The unified explanation envelope.

    Only the fields relevant to a given kind need be populated; the typed
    ``payload`` carries kind-specific data.
    """

    explanation_id: str
    schema_version: str
    explanation_type: ExplanationType
    question: str
    answer: str
    reasoning_engine: str = ""
    formal_semantics: str = ""
    context: Dict[str, Any] = field(default_factory=dict)
    assumptions: List[str] = field(default_factory=list)
    evidence: List[Dict[str, Any]] = field(default_factory=list)
    conclusions: List[str] = field(default_factory=list)
    supporting_arguments: List[Dict[str, Any]] = field(default_factory=list)
    attacking_arguments: List[Dict[str, Any]] = field(default_factory=list)
    defeats: List[Dict[str, Any]] = field(default_factory=list)
    applicable_norms: List[Dict[str, Any]] = field(default_factory=list)
    stakeholders: List[str] = field(default_factory=list)
    preferences: Dict[str, Any] = field(default_factory=dict)
    causal_mechanisms: List[Dict[str, Any]] = field(default_factory=list)
    interventions: List[Dict[str, Any]] = field(default_factory=list)
    counterfactual_outcomes: Dict[str, Any] = field(default_factory=dict)
    provenance: Dict[str, Any] = field(default_factory=dict)
    certificates: List[Dict[str, Any]] = field(default_factory=list)
    verification_status: str = VerificationStatus.UNVERIFIED.value
    completeness_status: str = CompletenessStatus.UNKNOWN.value
    limitations: List[str] = field(default_factory=list)
    payload: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if isinstance(self.explanation_type, str):
            try:
                self.explanation_type = ExplanationType(self.explanation_type)
            except ValueError as exc:
                raise ExplanationSchemaError(
                    f"unknown explanation type {self.explanation_type!r}"
                ) from exc
        self.verification_status = str(self.verification_status).upper()
        self.completeness_status = str(self.completeness_status).upper()
        if not isinstance(self.payload, Mapping):
            raise ExplanationSchemaError("payload must be a mapping")
        self.payload = dict(self.payload)

    # -- validation -------------------------------------------------------
    def validate(self) -> "Explanation":
        errors: List[str] = []
        if not isinstance(self.explanation_id, str) or not self.explanation_id:
            errors.append("explanation_id must be a non-empty string")
        if self.schema_version not in SUPPORTED_SCHEMA_VERSIONS:
            errors.append(
                f"unsupported schema_version {self.schema_version!r}; "
                f"supported: {sorted(SUPPORTED_SCHEMA_VERSIONS)}"
            )
        if not isinstance(self.explanation_type, ExplanationType):
            errors.append("explanation_type must be an ExplanationType")
        if not isinstance(self.question, str) or not self.question.strip():
            errors.append("question must be a non-empty string")
        if not isinstance(self.answer, str) or not self.answer.strip():
            errors.append("answer must be a non-empty string")
        if self.verification_status not in {s.value for s in VerificationStatus}:
            errors.append(
                f"invalid verification_status {self.verification_status!r}"
            )
        if self.completeness_status not in {s.value for s in CompletenessStatus}:
            errors.append(
                f"invalid completeness_status {self.completeness_status!r}"
            )
        if not isinstance(self.payload, Mapping):
            errors.append("payload must be a mapping")
        if errors:
            raise ExplanationSchemaError("; ".join(errors))
        return self

    # -- serialisation ----------------------------------------------------
    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["explanation_type"] = self.explanation_type.value
        return jsonable(data)

    def to_json(self, indent: Optional[int] = None) -> str:
        return json.dumps(
            self.to_dict(), sort_keys=True, indent=indent, ensure_ascii=False
        )

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Explanation":
        if not isinstance(data, Mapping):
            raise ExplanationSchemaError("explanation record must be a mapping")
        required = ("schema_version", "explanation_type", "explanation_id",
                    "question", "answer")
        missing = [key for key in required if key not in data]
        if missing:
            raise ExplanationSchemaError(
                f"missing required fields: {', '.join(missing)}"
            )
        version = str(data["schema_version"])
        if version not in SUPPORTED_SCHEMA_VERSIONS:
            raise ExplanationSchemaError(
                f"unsupported schema_version {version!r}; "
                f"supported: {sorted(SUPPORTED_SCHEMA_VERSIONS)}"
            )
        explanation = cls(
            explanation_id=str(data["explanation_id"]),
            schema_version=version,
            explanation_type=data["explanation_type"],
            question=str(data["question"]),
            answer=str(data["answer"]),
            reasoning_engine=str(data.get("reasoning_engine", "")),
            formal_semantics=str(data.get("formal_semantics", "")),
            context=dict(data.get("context", {}) or {}),
            assumptions=list(data.get("assumptions", []) or []),
            evidence=list(data.get("evidence", []) or []),
            conclusions=list(data.get("conclusions", []) or []),
            supporting_arguments=list(
                data.get("supporting_arguments", []) or []
            ),
            attacking_arguments=list(data.get("attacking_arguments", []) or []),
            defeats=list(data.get("defeats", []) or []),
            applicable_norms=list(data.get("applicable_norms", []) or []),
            stakeholders=list(data.get("stakeholders", []) or []),
            preferences=dict(data.get("preferences", {}) or {}),
            causal_mechanisms=list(data.get("causal_mechanisms", []) or []),
            interventions=list(data.get("interventions", []) or []),
            counterfactual_outcomes=dict(
                data.get("counterfactual_outcomes", {}) or {}
            ),
            provenance=dict(data.get("provenance", {}) or {}),
            certificates=list(data.get("certificates", []) or []),
            verification_status=str(
                data.get("verification_status", VerificationStatus.UNVERIFIED.value)
            ),
            completeness_status=str(
                data.get("completeness_status", CompletenessStatus.UNKNOWN.value)
            ),
            limitations=list(data.get("limitations", []) or []),
            payload=dict(data.get("payload", {}) or {}),
        )
        return explanation.validate()

    @classmethod
    def from_json(cls, text: str) -> "Explanation":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ExplanationSchemaError(f"invalid JSON: {exc}") from exc
        return cls.from_dict(data)
