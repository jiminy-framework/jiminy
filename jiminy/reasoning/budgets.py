## @file budgets.py
## @brief Explicit reasoning budgets and completeness statuses (Phase VI-B §8).

"""Bounded and interruptible reasoning.

Budgets are explicit and never silently ignored.  When a budget is exceeded the
stage returns an explicit status (``TIMEOUT`` or ``RESOURCE_LIMIT``) and must not
present an incomplete search as complete.  In particular, an interrupted search
cannot support skeptical-acceptance, minimality or completeness claims.

Documented guarantees:

- ``deadline_seconds`` is checked before and during each bounded stage.  It is a
  cooperative wall-clock deadline, not a hard real-time guarantee.
- ``max_*`` counters bound the number of generated objects or search states.  A
  stage that would exceed a counter stops and reports ``RESOURCE_LIMIT``.
- ``max_memory_bytes`` is checked against :mod:`tracemalloc` when tracing is
  active; it is best-effort and not enforceable on all allocations.
- Cancellation is cooperative.  Process isolation is not provided by this module.
"""

from __future__ import annotations

import time
import tracemalloc
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Optional


class ReasoningStatus(str, Enum):
    COMPLETE = "COMPLETE"
    PARTIAL = "PARTIAL"
    TIMEOUT = "TIMEOUT"
    RESOURCE_LIMIT = "RESOURCE_LIMIT"
    INCONCLUSIVE = "INCONCLUSIVE"
    FAILED = "FAILED"


class BudgetExceeded(RuntimeError):
    """Raised when an explicit reasoning budget is exceeded."""

    def __init__(self, status: ReasoningStatus, reason: str) -> None:
        super().__init__(reason)
        self.status = status
        self.reason = reason


@dataclass
class ReasoningBudget:
    """A cooperative budget for a reasoning run."""

    deadline_seconds: Optional[float] = None
    max_generated_arguments: Optional[int] = None
    max_search_states: Optional[int] = None
    max_causal_worlds: Optional[int] = None
    max_interventions: Optional[int] = None
    max_extensions: Optional[int] = None
    max_memory_bytes: Optional[int] = None
    started_at: float = field(default_factory=time.monotonic)
    counters: Dict[str, int] = field(default_factory=dict)

    def elapsed_seconds(self) -> float:
        return time.monotonic() - self.started_at

    def remaining_seconds(self) -> Optional[float]:
        if self.deadline_seconds is None:
            return None
        return self.deadline_seconds - self.elapsed_seconds()

    def check_deadline(self) -> None:
        if self.deadline_seconds is None:
            return
        if self.elapsed_seconds() > self.deadline_seconds:
            raise BudgetExceeded(
                ReasoningStatus.TIMEOUT,
                f"wall-clock deadline of {self.deadline_seconds}s exceeded",
            )

    def check_memory(self) -> None:
        if self.max_memory_bytes is None:
            return
        if not tracemalloc.is_tracing():
            return
        current, _ = tracemalloc.get_traced_memory()
        if current > self.max_memory_bytes:
            raise BudgetExceeded(
                ReasoningStatus.RESOURCE_LIMIT,
                f"traced memory {current} exceeds max_memory_bytes="
                f"{self.max_memory_bytes}",
            )

    def consume(
        self,
        counter: str,
        limit: Optional[int],
        amount: int = 1,
        status: ReasoningStatus = ReasoningStatus.RESOURCE_LIMIT,
    ) -> int:
        """Increment ``counter`` by ``amount`` and enforce ``limit``."""
        self.check_deadline()
        self.check_memory()
        value = self.counters.get(counter, 0) + amount
        if limit is not None and value > limit:
            raise BudgetExceeded(
                status,
                f"{counter} would exceed limit={limit} "
                f"(requested {value})",
            )
        self.counters[counter] = value
        return value

    def consume_arguments(self, amount: int = 1) -> int:
        return self.consume(
            "generated_arguments", self.max_generated_arguments, amount
        )

    def consume_states(self, amount: int = 1) -> int:
        return self.consume(
            "search_states", self.max_search_states, amount
        )

    def consume_worlds(self, amount: int = 1) -> int:
        return self.consume(
            "causal_worlds", self.max_causal_worlds, amount
        )

    def consume_interventions(self, amount: int = 1) -> int:
        return self.consume(
            "interventions", self.max_interventions, amount
        )

    def consume_extensions(self, amount: int = 1) -> int:
        return self.consume(
            "extensions", self.max_extensions, amount
        )

    def snapshot(self) -> Dict[str, Any]:
        return {
            "deadline_seconds": self.deadline_seconds,
            "elapsed_seconds": self.elapsed_seconds(),
            "remaining_seconds": self.remaining_seconds(),
            "counters": dict(self.counters),
            "limits": {
                "max_generated_arguments": self.max_generated_arguments,
                "max_search_states": self.max_search_states,
                "max_causal_worlds": self.max_causal_worlds,
                "max_interventions": self.max_interventions,
                "max_extensions": self.max_extensions,
                "max_memory_bytes": self.max_memory_bytes,
            },
        }
