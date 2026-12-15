## @file argumentation.py
## @brief Explicit ASPIC+ integration modes for prospective reasoning (Phase VII §5).

"""Explicit ASPIC+ integration for the prospective (fast) reasoning path.

Historically the fast path omitted ASPIC+ entirely: ``ReasoningCoordinator``
performed context validation, causal prediction and the JIMINY/causal decision
policy, but never supplied an argumentative status to the decision engine.  As a
consequence the ``argumentation_first`` policy always abstained (status
``UNAVAILABLE``) and the C0/C3 and C4/C5 ablations produced identical aggregate
metrics.  This module makes the integration explicit and configurable.

Integration modes
-----------------
``off``
    Historical behaviour.  ASPIC+ is not evaluated; no argumentative status is
    supplied to the decision engine.
``explanatory``
    ASPIC+ is evaluated and attached to the explanation.  The selected action is
    unchanged.
``deliberative``
    ASPIC+ is evaluated and each candidate receives an argumentative status
    (``ACCEPTED``/``REJECTED``/``UNCERTAIN``/``UNAVAILABLE``) that is supplied to
    the decision engine.  Policies that ignore argumentative status (e.g.
    ``pareto_unique``) are unchanged; ``argumentation_first`` uses it.
``restrictive``
    ASPIC+ is evaluated and candidates whose action fact is argumentatively
    rejected are treated as infeasible (hard constraint).  Other candidates are
    kept.

The mapping from an action to an argumentative status is explicit:

- the candidate's intervention facts are ``variable=value`` strings;
- a fact is *supported* when it is a skeptically accepted conclusion;
- a fact is *opposed* when one of its contraries (``chi``) is skeptically
  accepted;
- a candidate is ``ACCEPTED`` when every intervention fact is supported,
  ``REJECTED`` when any fact is opposed, ``UNCERTAIN`` when support and
  opposition conflict or support is partial, and ``UNAVAILABLE`` otherwise.

This is a mapping policy, not an equivalence between JIMINY and ASPIC+.
Argument acceptance is theory-relative and is not evidence of causal or moral
truth.
"""

from __future__ import annotations

import time
from enum import Enum
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from ..aspic.integration import conversion_diagnostics, from_jiminy
from ..causal.coordination import theory_hash
from ..decision.evaluation import (
    ARGUMENT_ACCEPTED,
    ARGUMENT_REJECTED,
    ARGUMENT_UNAVAILABLE,
    ARGUMENT_UNCERTAIN,
)


class ArgumentationMode(str, Enum):
    """The explicit ASPIC+ integration mode."""

    OFF = "off"
    EXPLANATORY = "explanatory"
    DELIBERATIVE = "deliberative"
    RESTRICTIVE = "restrictive"


_ARGUMENTATION_MODES = frozenset(mode.value for mode in ArgumentationMode)


def normalize_mode(mode: Any) -> ArgumentationMode:
    """Normalise and validate an integration mode."""
    if isinstance(mode, ArgumentationMode):
        return mode
    value = str(mode).lower()
    if value not in _ARGUMENTATION_MODES:
        raise ValueError(
            f"argumentation_mode must be one of "
            f"{sorted(_ARGUMENTATION_MODES)}, got {mode!r}"
        )
    return ArgumentationMode(value)


def action_facts(interventions: Mapping[str, Any]) -> List[str]:
    """Return the ``variable=value`` facts produced by an intervention."""
    return [f"{variable}={value}" for variable, value in interventions.items()]


def _contrary_set(fact: str, contrariness: Mapping[str, Iterable[str]]) -> set:
    contrary = {str(item) for item in contrariness.get(fact, set())}
    for source, targets in contrariness.items():
        if fact in {str(target) for target in targets}:
            contrary.add(str(source))
    return contrary


def fact_status(
    fact: str,
    accepted: Iterable[str],
    contrariness: Mapping[str, Iterable[str]],
) -> str:
    """Classify one action fact against the accepted conclusions."""
    accepted_set = set(accepted)
    supported = fact in accepted_set
    opposed = bool(_contrary_set(fact, contrariness) & accepted_set)
    if supported and opposed:
        return ARGUMENT_UNCERTAIN
    if supported:
        return ARGUMENT_ACCEPTED
    if opposed:
        return ARGUMENT_REJECTED
    return ARGUMENT_UNAVAILABLE


def candidate_statuses(
    candidates: Sequence[Any],
    accepted: Iterable[str],
    contrariness: Mapping[str, Iterable[str]],
) -> Dict[str, str]:
    """Map ``action_id -> argumentative status`` for a candidate set."""
    accepted_set = set(accepted)
    statuses: Dict[str, str] = {}
    for candidate in candidates:
        facts = action_facts(candidate.interventions)
        fact_statuses = [
            fact_status(fact, accepted_set, contrariness) for fact in facts
        ]
        if any(status == ARGUMENT_REJECTED for status in fact_statuses):
            status = ARGUMENT_REJECTED
        elif facts and all(
            status == ARGUMENT_ACCEPTED for status in fact_statuses
        ):
            status = ARGUMENT_ACCEPTED
        elif any(status == ARGUMENT_ACCEPTED for status in fact_statuses):
            status = ARGUMENT_UNCERTAIN
        elif any(status == ARGUMENT_UNCERTAIN for status in fact_statuses):
            status = ARGUMENT_UNCERTAIN
        else:
            status = ARGUMENT_UNAVAILABLE
        statuses[candidate.action_id] = status
    return statuses


def context_facts_for_argumentation(
    model: Any,
    world: Mapping[str, Any],
    candidates: Sequence[Any],
) -> List[str]:
    """Build the normative context, excluding candidate-intervened variables.

    The current actuator value of an intervened variable must not be treated as
    a non-attackable axiom: the point of evaluating a candidate is to ask what
    *should* be done, not to let the pre-action value defeat the obligation.
    """
    intervened = {
        variable
        for candidate in candidates
        for variable in candidate.interventions
    }
    return [
        f"{variable}={world[variable]}"
        for variable in sorted(world)
        if variable not in intervened
    ]


def build_argumentation_record(
    jim: Any,
    candidates: Sequence[Any],
    context_facts: Sequence[str],
    *,
    mode: ArgumentationMode,
    semantics: str = "grounded",
    preference_mode: str = "stakeholder",
    max_subsets: int = 1_000_000,
) -> Dict[str, Any]:
    """Build a complete, inspectable ASPIC+ record for the given context."""
    started = time.perf_counter()
    theory = from_jiminy(jim, context_facts, preference_mode=preference_mode)
    arguments = theory.build_arguments()
    attacks = theory.attacks(arguments)
    defeats = theory.defeats(arguments, attacks=attacks)
    acceptance = theory.acceptance(
        semantics,
        arguments=arguments,
        defeats=defeats,
        max_subsets=max_subsets,
        backend="reference",
    )
    accepted = sorted(str(conclusion) for conclusion in acceptance.skeptical_conclusions)
    statuses = candidate_statuses(
        candidates, accepted, getattr(jim, "contrariness", {}) or {}
    )
    diagnostics = conversion_diagnostics(theory)
    record = {
        "mode": mode.value,
        "semantics": semantics,
        "preference_mode": preference_mode,
        "theory_hash": theory_hash(theory),
        "argument_count": len(arguments),
        "attack_count": len(attacks),
        "defeat_count": len(defeats),
        "no_extensions": acceptance.no_extensions,
        "extensions": [
            sorted(argument.id for argument in extension)
            for extension in acceptance.extensions
        ],
        "accepted_conclusions": accepted,
        "credulous_conclusions": sorted(
            str(conclusion) for conclusion in acceptance.credulous_conclusions
        ),
        "conclusion_status": dict(acceptance.conclusion_status),
        "candidate_status": statuses,
        "elapsed_seconds": time.perf_counter() - started,
        "conversion": diagnostics,
        "warnings": list(diagnostics.get("warnings", [])),
        "assumptions": [
            "JIMINY norms are mapped to ASPIC+ rules by an explicit policy; "
            "this is not an equivalence",
            "argument acceptance is theory-relative, not causal or moral truth",
            "variables intervened by a candidate are excluded from the "
            "normative context so the pre-action value cannot defeat the "
            "obligation",
        ],
    }
    return record
