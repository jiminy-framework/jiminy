## @file __init__.py
## @brief Bounded prospective and retrospective reasoning coordinator.

"""Reasoning coordinator (Phase VI-B §7-§8).

The coordinator separates the fast prospective path from the deep retrospective
path, applies explicit budgets, and reports explicit completeness statuses.
"""

from .budgets import (
    BudgetExceeded,
    ReasoningBudget,
    ReasoningStatus,
)
from .argumentation import (
    ArgumentationMode,
    build_argumentation_record,
    candidate_statuses,
    normalize_mode,
)
from .coordinator import (
    DEEP_STAGES,
    DeepReasoningResult,
    FastReasoningResult,
    ReasoningCoordinator,
    StageResult,
)
from .process_isolation import (
    ProcessIsolationError,
    ProcessTimeout,
    run_in_process,
)

__all__ = [
    "ArgumentationMode",
    "BudgetExceeded",
    "DEEP_STAGES",
    "DeepReasoningResult",
    "FastReasoningResult",
    "ProcessIsolationError",
    "ProcessTimeout",
    "ReasoningBudget",
    "ReasoningCoordinator",
    "ReasoningStatus",
    "StageResult",
    "build_argumentation_record",
    "candidate_statuses",
    "normalize_mode",
    "run_in_process",
]
