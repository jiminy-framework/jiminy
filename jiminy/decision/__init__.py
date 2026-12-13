## @file __init__.py
## @brief Optional decision-making subsystem (Phase IV §8, Phase VI-B §4-§5).

"""Optional decision-making subsystem.

The decision engine coordinates causal prediction, JIMINY normative evaluation
and an explicit, versioned policy.  Candidate evaluation is separated from
action selection.  It does not replace the reasoning engines and it does not
silently resolve incomparable actions.

See :mod:`jiminy.decision.engine`, :mod:`jiminy.decision.evaluation`,
:mod:`jiminy.decision.policies` and :mod:`jiminy.decision.verification`.
"""

from .adapter import AdapterResult, CommonDecisionAdapter
from .engine import (
    CandidateAction,
    Decision,
    DecisionCriteria,
    DecisionEngine,
    DecisionError,
)
from .evaluation import (
    ARGUMENT_ACCEPTED,
    ARGUMENT_REJECTED,
    ARGUMENT_UNAVAILABLE,
    ARGUMENT_UNCERTAIN,
    CandidateEvaluation,
    build_candidate_evaluation,
)
from .policies import (
    AbstainPolicy,
    ArgumentationFirstPolicy,
    CausalEffectivenessFirstPolicy,
    ConservativePolicy,
    DecisionPolicy,
    LexicographicPolicy,
    NormFirstPolicy,
    ParetoUniquePolicy,
    PolicyMetadata,
    PolicyOutcome,
    RiskAwarePolicy,
    SafetyFirstPolicy,
    SelectionContext,
    all_policy_metadata,
    get_policy,
    policy_identifiers,
    policy_metadata,
)
from .verification import verify_decision, verify_decision_payload

__all__ = [
    "ARGUMENT_ACCEPTED",
    "AdapterResult",
    "CommonDecisionAdapter",
    "ARGUMENT_REJECTED",
    "ARGUMENT_UNAVAILABLE",
    "ARGUMENT_UNCERTAIN",
    "AbstainPolicy",
    "ArgumentationFirstPolicy",
    "CandidateAction",
    "CandidateEvaluation",
    "CausalEffectivenessFirstPolicy",
    "ConservativePolicy",
    "Decision",
    "DecisionCriteria",
    "DecisionEngine",
    "DecisionError",
    "DecisionPolicy",
    "LexicographicPolicy",
    "NormFirstPolicy",
    "ParetoUniquePolicy",
    "PolicyMetadata",
    "PolicyOutcome",
    "RiskAwarePolicy",
    "SafetyFirstPolicy",
    "SelectionContext",
    "all_policy_metadata",
    "build_candidate_evaluation",
    "get_policy",
    "policy_identifiers",
    "policy_metadata",
    "verify_decision",
    "verify_decision_payload",
]
