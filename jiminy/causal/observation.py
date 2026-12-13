## @file observation.py
## @brief Explicit observation-quality model and partial causal evaluation.

"""Observation quality and partial causal reasoning (Phase VI-B §6).

An observation is never silently coerced to a value.  Each observation carries
an explicit quality:

- ``KNOWN`` — the value is observed and trusted;
- ``UNKNOWN`` — no value is available; *all* domain values remain possible;
- ``UNCERTAIN`` — the value is unreliable; the declared alternatives remain
  possible;
- ``CONFLICTING`` — incompatible values were observed; all declared alternatives
  remain possible;
- ``STALE`` — the value was observed earlier and may no longer hold; the declared
  alternatives (or the full domain) remain possible;
- ``UNAVAILABLE`` — the mechanism/variable is unavailable; no conclusion can be
  drawn;
- ``INVALID`` — the supplied value or variable is invalid; it is rejected, not
  imputed.

Unknown observations are *not* treated as false or zero.  Partial observations
are handled by finite possible-world enumeration.  When the enumeration exceeds
an explicit limit the result is ``RESOURCE_LIMIT``, never ``COMPLETE``.  When the
available model cannot support a conclusion the result is ``INCONCLUSIVE``.

Any fallback action for an inconclusive result must be supplied by an explicit
external policy; this module never invents one.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from itertools import product
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from .model import CausalModel, CausalModelError


class ObservationQuality(str, Enum):
    KNOWN = "KNOWN"
    UNKNOWN = "UNKNOWN"
    UNCERTAIN = "UNCERTAIN"
    CONFLICTING = "CONFLICTING"
    STALE = "STALE"
    UNAVAILABLE = "UNAVAILABLE"
    INVALID = "INVALID"


class ObservationError(ValueError):
    """Raised for invalid observation sets."""


class PossibleWorldStatus(str, Enum):
    COMPLETE = "COMPLETE"
    PARTIAL = "PARTIAL"
    INCONCLUSIVE = "INCONCLUSIVE"
    RESOURCE_LIMIT = "RESOURCE_LIMIT"
    INVALID = "INVALID"
    UNAVAILABLE = "UNAVAILABLE"


@dataclass(frozen=True)
class Observation:
    """One observed variable with an explicit quality."""

    variable: str
    quality: ObservationQuality
    value: Any = None
    alternatives: Tuple[Any, ...] = ()
    source: str = ""
    note: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "variable": self.variable,
            "quality": self.quality.value,
            "value": self.value,
            "alternatives": list(self.alternatives),
            "source": self.source,
            "note": self.note,
        }


@dataclass
class ObservationSet:
    """A collection of observations with explicit qualities."""

    observations: Dict[str, Observation] = field(default_factory=dict)

    def add(self, observation: Observation) -> None:
        self.observations[observation.variable] = observation

    def known_values(self) -> Dict[str, Any]:
        return {
            variable: observation.value
            for variable, observation in self.observations.items()
            if observation.quality is ObservationQuality.KNOWN
        }

    def quality_counts(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for observation in self.observations.values():
            counts[observation.quality.value] = (
                counts.get(observation.quality.value, 0) + 1
            )
        return counts

    def to_dict(self) -> Dict[str, Any]:
        return {
            "observations": {
                variable: observation.to_dict()
                for variable, observation in sorted(self.observations.items())
            },
            "quality_counts": self.quality_counts(),
        }


def observation_set_from_mapping(
    values: Mapping[str, Any],
    qualities: Optional[Mapping[str, Any]] = None,
    alternatives: Optional[Mapping[str, Sequence[Any]]] = None,
) -> ObservationSet:
    """Build an :class:`ObservationSet` from plain values.

    ``qualities`` maps ``variable -> ObservationQuality`` (or its string value).
    A missing quality is ``KNOWN``.  ``alternatives`` supplies the possible
    values for ``UNCERTAIN``/``CONFLICTING``/``STALE`` observations.
    """
    qualities = dict(qualities or {})
    alternatives = dict(alternatives or {})
    result = ObservationSet()
    for variable, value in values.items():
        raw_quality = qualities.get(variable, ObservationQuality.KNOWN)
        quality = (
            raw_quality
            if isinstance(raw_quality, ObservationQuality)
            else ObservationQuality(str(raw_quality).upper())
        )
        result.add(
            Observation(
                variable=str(variable),
                quality=quality,
                value=value,
                alternatives=tuple(alternatives.get(variable, ())),
            )
        )
    for variable, raw_quality in qualities.items():
        if variable in result.observations:
            continue
        quality = (
            raw_quality
            if isinstance(raw_quality, ObservationQuality)
            else ObservationQuality(str(raw_quality).upper())
        )
        result.add(
            Observation(
                variable=str(variable),
                quality=quality,
                value=None,
                alternatives=tuple(alternatives.get(variable, ())),
            )
        )
    return result


def possible_values(
    model: CausalModel, observation: Observation
) -> Tuple[Any, ...]:
    """Return the possible values of an observation under its quality."""
    if observation.variable not in model.variables:
        return ()
    domain = tuple(model.variables[observation.variable].domain)
    if observation.quality is ObservationQuality.KNOWN:
        if observation.value not in domain:
            return ()
        return (observation.value,)
    if observation.quality in (
        ObservationQuality.UNCERTAIN,
        ObservationQuality.CONFLICTING,
        ObservationQuality.STALE,
    ):
        if observation.alternatives:
            return tuple(
                value for value in observation.alternatives if value in domain
            )
        return domain
    if observation.quality is ObservationQuality.UNKNOWN:
        return domain
    return ()


def validate_observations(
    model: CausalModel, observations: ObservationSet
) -> List[str]:
    """Return explicit observation problems; never impute a value."""
    issues: List[str] = []
    for variable, observation in observations.observations.items():
        if variable not in model.variables:
            issues.append(f"unknown observation variable {variable!r}")
            continue
        domain = tuple(model.variables[variable].domain)
        if observation.quality is ObservationQuality.INVALID:
            issues.append(f"observation {variable!r} is marked INVALID")
            continue
        if observation.quality is ObservationQuality.KNOWN:
            if observation.value not in domain:
                issues.append(
                    f"KNOWN observation {variable}={observation.value!r} is "
                    f"outside its domain {domain!r}"
                )
        if observation.quality in (
            ObservationQuality.UNCERTAIN,
            ObservationQuality.CONFLICTING,
            ObservationQuality.STALE,
        ):
            if observation.alternatives:
                bad = [
                    value
                    for value in observation.alternatives
                    if value not in domain
                ]
                if bad:
                    issues.append(
                        f"observation {variable!r} has alternatives outside "
                        f"its domain: {bad!r}"
                    )
    return issues


@dataclass
class PossibleWorldResult:
    """Result of evaluating a model under an observation-quality model."""

    status: PossibleWorldStatus
    worlds: List[Dict[str, Any]] = field(default_factory=list)
    values: List[Any] = field(default_factory=list)
    assignments: List[Dict[str, Any]] = field(default_factory=list)
    query: Optional[str] = None
    determinate: bool = False
    evaluations: int = 0
    observation_quality: Dict[str, str] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status.value,
            "worlds": [dict(world) for world in self.worlds],
            "values": list(self.values),
            "assignments": [dict(item) for item in self.assignments],
            "query": self.query,
            "determinate": self.determinate,
            "evaluations": self.evaluations,
            "observation_quality": dict(self.observation_quality),
            "errors": list(self.errors),
        }


def _possible_exogenous(
    model: CausalModel, observations: ObservationSet
) -> Tuple[Dict[str, Tuple[Any, ...]], List[str]]:
    possible: Dict[str, Tuple[Any, ...]] = {}
    errors: List[str] = []
    for name in sorted(model.exogenous):
        observation = observations.observations.get(name)
        if observation is None:
            possible[name] = tuple(model.variables[name].domain)
            continue
        if observation.quality is ObservationQuality.UNAVAILABLE:
            errors.append(f"exogenous variable {name!r} is UNAVAILABLE")
            continue
        if observation.quality is ObservationQuality.INVALID:
            errors.append(f"exogenous variable {name!r} is INVALID")
            continue
        values = possible_values(model, observation)
        if not values:
            errors.append(
                f"exogenous variable {name!r} has no possible values"
            )
            continue
        possible[name] = values
    return possible, errors


def evaluate_possible_worlds(
    model: CausalModel,
    observations: ObservationSet,
    interventions: Optional[Mapping[str, Any]] = None,
    query: Optional[str] = None,
    max_worlds: int = 200_000,
) -> PossibleWorldResult:
    """Evaluate all worlds consistent with the observations.

    The enumeration is finite and bounded.  A result is ``COMPLETE`` only when
    the enumeration finished without hitting the limit; otherwise it is
    ``RESOURCE_LIMIT``.  ``determinate`` is True only when the query has a single
    value across all possible worlds.
    """
    issues = validate_observations(model, observations)
    if issues:
        return PossibleWorldResult(
            status=PossibleWorldStatus.INVALID,
            query=query,
            errors=issues,
            observation_quality={
                variable: observation.quality.value
                for variable, observation in observations.observations.items()
            },
        )
    possible, errors = _possible_exogenous(model, observations)
    if errors:
        return PossibleWorldResult(
            status=PossibleWorldStatus.INCONCLUSIVE,
            query=query,
            errors=issues + errors,
            observation_quality={
                variable: observation.quality.value
                for variable, observation in observations.observations.items()
            },
        )
    names = sorted(possible)
    domains = [possible[name] for name in names]
    total = 1
    for domain in domains:
        total *= len(domain)
    if total > max_worlds:
        return PossibleWorldResult(
            status=PossibleWorldStatus.RESOURCE_LIMIT,
            query=query,
            errors=[
                f"possible-world enumeration requires {total} worlds, "
                f"exceeding max_worlds={max_worlds}"
            ],
            observation_quality={
                variable: observation.quality.value
                for variable, observation in observations.observations.items()
            },
        )
    worlds: List[Dict[str, Any]] = []
    values: List[Any] = []
    assignments: List[Dict[str, Any]] = []
    for combination in product(*domains):
        exogenous = dict(zip(names, combination))
        try:
            world = model.evaluate(
                exogenous=exogenous,
                interventions=dict(interventions or {}),
            )
        except CausalModelError as exc:
            return PossibleWorldResult(
                status=PossibleWorldStatus.INCONCLUSIVE,
                query=query,
                errors=[f"cannot evaluate a possible world: {exc}"],
                observation_quality={
                    variable: observation.quality.value
                    for variable, observation in observations.observations.items()
                },
            )
        worlds.append(world)
        assignments.append(exogenous)
        if query is not None:
            if query not in world:
                return PossibleWorldResult(
                    status=PossibleWorldStatus.INVALID,
                    query=query,
                    errors=[f"unknown query variable {query!r}"],
                )
            values.append(world[query])
    determinate = (
        query is not None
        and len({repr(value) for value in values}) <= 1
    )
    return PossibleWorldResult(
        status=PossibleWorldStatus.COMPLETE,
        worlds=worlds,
        values=values,
        assignments=assignments,
        query=query,
        determinate=determinate,
        evaluations=len(worlds),
        observation_quality={
            variable: observation.quality.value
            for variable, observation in observations.observations.items()
        },
    )


def conservative_outcome(
    result: PossibleWorldResult, orientation: str = "lower_is_better"
) -> Optional[Any]:
    """Return the worst-case outcome across the possible worlds.

    This is the conservative value used by an explicit conservative decision
    policy.  It does not select an action; it only reports the worst case.
    """
    if not result.values:
        return None
    if orientation == "lower_is_better":
        return max(result.values)
    if orientation == "higher_is_better":
        return min(result.values)
    raise ValueError(
        "orientation must be 'lower_is_better' or 'higher_is_better'"
    )


def is_inconclusive(result: PossibleWorldResult) -> bool:
    """True when the result does not support a determinate conclusion."""
    if result.status is not PossibleWorldStatus.COMPLETE:
        return True
    if result.query is not None and not result.determinate:
        return True
    return False
