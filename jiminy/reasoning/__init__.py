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
from .coordinator import (
    DEEP_STAGES,
    DeepReasoningResult,
    FastReasoningResult,
    ReasoningCoordinator,
    StageResult,
)

__all__ = [
    "BudgetExceeded",
    "DEEP_STAGES",
    "DeepReasoningResult",
    "FastReasoningResult",
    "ReasoningBudget",
    "ReasoningCoordinator",
    "ReasoningStatus",
    "StageResult",
]
