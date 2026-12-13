## @file __init__.py
## @brief Unified, versioned explanation schema for JIMINY.

"""Unified explanation layer (Phase V §4).

Generation (:mod:`.builders`), representation (:mod:`.schema`), verification
(:mod:`.verification`), rendering (:mod:`.rendering`) and migration
(:mod:`.migration`) are deliberately separate concerns.
"""

from .builders import (
    build_accountability_explanation,
    build_argumentative_explanation,
    build_causal_explanation,
    build_contrastive_explanation,
    build_counterfactual_explanation,
    build_decision_explanation,
    build_logical_explanation,
    build_normative_explanation,
)
from .migration import migrate_legacy_explanation
from .rendering import render_markdown, render_text
from .schema import (
    SCHEMA_VERSION,
    SUPPORTED_SCHEMA_VERSIONS,
    AccountabilityPayload,
    ArgumentativePayload,
    CausalPayload,
    CompletenessStatus,
    ContrastivePayload,
    CounterfactualPayload,
    DecisionPayload,
    Explanation,
    ExplanationSchemaError,
    ExplanationType,
    LogicalPayload,
    NormativePayload,
    VerificationStatus,
    answer_hash,
    jsonable,
    make_explanation_id,
    payload_class,
)
from .verification import (
    apply_verification,
    assess_completeness,
    verify_explanation_record,
)

__all__ = [
    "SCHEMA_VERSION",
    "SUPPORTED_SCHEMA_VERSIONS",
    "AccountabilityPayload",
    "ArgumentativePayload",
    "CausalPayload",
    "CompletenessStatus",
    "ContrastivePayload",
    "CounterfactualPayload",
    "DecisionPayload",
    "Explanation",
    "ExplanationSchemaError",
    "ExplanationType",
    "LogicalPayload",
    "NormativePayload",
    "VerificationStatus",
    "answer_hash",
    "apply_verification",
    "assess_completeness",
    "build_accountability_explanation",
    "build_argumentative_explanation",
    "build_causal_explanation",
    "build_contrastive_explanation",
    "build_counterfactual_explanation",
    "build_decision_explanation",
    "build_logical_explanation",
    "build_normative_explanation",
    "jsonable",
    "make_explanation_id",
    "migrate_legacy_explanation",
    "payload_class",
    "render_markdown",
    "render_text",
    "verify_explanation_record",
]
