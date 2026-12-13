## @file __init__.py
## @brief ASPIC+ public API for JIMINY.

"""ASPIC+ structured argumentation subsystem for JIMINY."""

from .arguments import (
    Argument,
    ArgumentBuilder,
    ArgumentConstructionLimit,
    ArgumentConstructionResult,
    CyclicArgumentError,
)
from .attacks import Attack, Defeat, find_attacks, resolve_defeats
from .certificates import (
    build_acceptance_certificate,
    build_argument_certificate,
    build_attack_certificate,
    build_defeat_certificate,
    build_extension_certificate,
    verify_acceptance_certificate,
    verify_argument_certificate,
    verify_attack_certificate,
    verify_defeat_certificate,
    verify_extension_certificate,
)
from .backends import (
    BackendError,
    BackendLimit,
    BackendUnavailable,
    NativeBackend,
    ReferenceBackend,
    SATBackend,
    compute_extensions,
    get_backend,
)
from .integration import conversion_diagnostics, from_jiminy
from .explanations import (
    explain_conclusion,
    sensitivity_analysis,
    theory_hash,
    verify_explanation,
    why_accepted,
    why_rejected,
)
from .language import (
    Contrariness,
    DefeasibleRule,
    KnowledgeBase,
    Literal,
    Rule,
    StrictRule,
)
from .preferences import PreferenceRelation, is_weaker, set_less
from .semantics import all_conflict_free_sets
from .theory import (
    AcceptanceResult,
    ArgumentationFramework,
    ArgumentationTheory,
    transposition_closure,
)

__all__ = [
    "AcceptanceResult",
    "Argument",
    "ArgumentBuilder",
    "ArgumentConstructionLimit",
    "ArgumentConstructionResult",
    "ArgumentationFramework",
    "ArgumentationTheory",
    "Attack",
    "BackendError",
    "BackendLimit",
    "BackendUnavailable",
    "Contrariness",
    "NativeBackend",
    "ReferenceBackend",
    "SATBackend",
    "CyclicArgumentError",
    "Defeat",
    "DefeasibleRule",
    "KnowledgeBase",
    "Literal",
    "PreferenceRelation",
    "Rule",
    "StrictRule",
    "all_conflict_free_sets",
    "build_acceptance_certificate",
    "build_argument_certificate",
    "build_attack_certificate",
    "build_defeat_certificate",
    "build_extension_certificate",
    "compute_extensions",
    "conversion_diagnostics",
    "explain_conclusion",
    "find_attacks",
    "from_jiminy",
    "get_backend",
    "is_weaker",
    "resolve_defeats",
    "sensitivity_analysis",
    "set_less",
    "theory_hash",
    "transposition_closure",
    "verify_acceptance_certificate",
    "verify_argument_certificate",
    "verify_attack_certificate",
    "verify_defeat_certificate",
    "verify_explanation",
    "verify_extension_certificate",
    "why_accepted",
    "why_rejected",
]
