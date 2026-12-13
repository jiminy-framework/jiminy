## @file __init__.py
## @brief Optional decision-making subsystem (Phase IV §8).

"""Optional decision-making subsystem.

The decision engine coordinates causal prediction, JIMINY normative evaluation
and an explicit partial order.  It does not replace the reasoning engines and it
does not silently resolve incomparable actions.

See :mod:`jiminy.decision.engine`.
"""

from .engine import (
    CandidateAction,
    Decision,
    DecisionCriteria,
    DecisionEngine,
    DecisionError,
)

__all__ = [
    "CandidateAction",
    "Decision",
    "DecisionCriteria",
    "DecisionEngine",
    "DecisionError",
]
