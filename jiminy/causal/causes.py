## @file causes.py
## @brief Actual causation, responsibility and blame for finite deterministic SCMs.

"""Actual causation (Halpern–Pearl), responsibility and blame.

The implementation follows the Halpern & Pearl (2005) definition for finite
deterministic structural causal models:

- AC1: X = x and the outcome are true in the actual world.
- AC2: there is a partition (Z, W) of the variables with X ⊆ Z and a setting
  (x', w') such that
  (a) [X←x', W←w'] makes the outcome false;
  (b) for every subset Z' of Z, [X←x, W←w', Z'←z*] makes the outcome true,
      where z* is the actual value of Z'.
- AC3: X is minimal.

The original definition (AC2(bo)) is the default.  The updated definition
(AC2(bu)) from Halpern (2016), *Actual Causality*, is available via
``actual_causes(..., variant="updated")``; it additionally requires sufficiency
to hold when any subset ``W'`` of the witness set ``W`` is restored to its
actual value, which removes some causes the original definition accepts.

An optional normality ordering (Halpern & Hitchcock 2015; Halpern 2016, §3.2)
can be supplied via ``at_least_as_normal``.  It implements AC2+(a): a witness
world must be at least as normal as the actual world.  The default (``None``)
leaves the cause set unchanged.

Responsibility follows Chockler & Halpern (2004).  For a cause set X = x the
degree of responsibility is ``1/(k+1)`` where ``k`` is the minimal number of
variables in the witness set W whose value differs from the actual context
(equivalently: the minimal number of changes needed to make X = x critical).
This is *not* ``1/|X|``; in the forest-fire overdetermination example the
lightning and the arsonist each have responsibility 1/2.

Blame is the expected responsibility relative to an explicit epistemic state,
represented here as a finite probability distribution over exogenous
assignments.  No probability is invented: the prior must be supplied and must
be a valid distribution.

The search is exhaustive over finite domains.  It is exact for the finite
deterministic models supported here, but exponential; explicit limits raise
``CausalLimit``.  Probabilistic/temporal variants and extended causal models
with normality orderings are not implemented.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product
from typing import Any, Callable, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

from .model import CausalLimit, CausalModel, CausalModelError


@dataclass(frozen=True)
class CauseSet:
    """A minimal actual cause set X = x of an outcome in a world."""

    variables: Tuple[str, ...]
    values: Tuple[Any, ...]
    outcome_variable: str
    outcome_value: Any
    alternative_values: Tuple[Any, ...] = ()
    witness_variables: Tuple[str, ...] = ()
    witness_values: Tuple[Any, ...] = ()
    witness_changes: int = 0

    def as_dict(self) -> Dict[str, Any]:
        return {
            "variables": list(self.variables),
            "values": list(self.values),
            "outcome_variable": self.outcome_variable,
            "outcome_value": self.outcome_value,
            "alternative_values": list(self.alternative_values),
            "witness_variables": list(self.witness_variables),
            "witness_values": list(self.witness_values),
            "witness_changes": self.witness_changes,
        }

    @property
    def responsibility(self) -> float:
        """Chockler–Halpern degree of responsibility of this cause set."""
        return 1.0 / (self.witness_changes + 1)


@dataclass
class CauseSearchResult:
    """Causes plus search diagnostics."""

    causes: List[CauseSet]
    evaluations: int
    limit_reached: bool = False
    actual_world: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "causes": [cause.as_dict() for cause in self.causes],
            "evaluations": self.evaluations,
            "limit_reached": self.limit_reached,
            "actual_world": dict(self.actual_world),
        }


def _outcome(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    interventions: Mapping[str, Any],
    outcome_variable: str,
) -> Any:
    return model.evaluate(exogenous=exogenous, interventions=interventions)[
        outcome_variable
    ]


def _alternatives(variable_domain: Sequence[Any], actual: Any) -> List[Any]:
    return [value for value in variable_domain if value != actual]


def actual_causes(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any = None,
    max_cause_size: Optional[int] = None,
    max_worlds: int = 200_000,
    exclude_outcome: bool = True,
    variant: str = "original",
    at_least_as_normal: Optional[
        Callable[[Mapping[str, Any], Mapping[str, Any]], bool]
    ] = None,
) -> CauseSearchResult:
    """Find minimal actual causes of ``outcome_variable = outcome_value``.

    Returns a :class:`CauseSearchResult`; ``causes`` contains the minimal
    cause sets.  When the actual world does not satisfy the outcome, the
    result is empty.  Exhaustive over subsets and finite domains; raises
    ``CausalLimit`` when ``max_worlds`` is exceeded.

    For every cause set the witness with the *fewest* changes relative to the
    actual context is selected.  This is required for the Chockler–Halpern
    degree of responsibility ``1/(k+1)``.

    ``exclude_outcome=True`` (default) omits the trivial self-cause
    ``outcome_variable = outcome_value``; set it to False to include it,
    following Halpern & Pearl's remark that self-causation is allowed.

    ``variant`` selects the Halpern–Pearl definition:

    - ``"original"`` (default): Halpern & Pearl (2005), AC2(bo).
    - ``"updated"``: Halpern (2016), *Actual Causality*, AC2(bu).  This adds
      the requirement that sufficiency still holds when any subset ``W'`` of
      the witness set ``W`` is set back to its actual value, in addition to
      the original subsets ``Z'`` of ``Z``.

    ``at_least_as_normal`` is an optional partial preorder on worlds,
    ``f(witness_world, actual_world) -> bool``.  When supplied, a witness is
    admitted only if its world is at least as normal as the actual world
    (AC2+(a) of Halpern & Hitchcock 2015).  This can remove causes, for example
    the "bogus prevention" cause of Halpern (2016), Example 3.4.1.  ``None``
    (the default) leaves the cause set unchanged.
    """
    if variant not in ("original", "updated"):
        raise ValueError("variant must be 'original' or 'updated'")
    actual = model.evaluate(exogenous=exogenous)
    if outcome_variable not in actual:
        raise CausalModelError(f"unknown outcome variable {outcome_variable!r}")
    if outcome_value is None:
        outcome_value = actual[outcome_variable]
    if actual[outcome_variable] != outcome_value:
        return CauseSearchResult([], 0, actual_world=actual)

    variables = sorted(
        v for v in model.variables
        if not (exclude_outcome and v == outcome_variable)
    )
    n = len(variables)
    if max_cause_size is None:
        max_cause_size = n
    evaluations = 0

    def budget() -> None:
        nonlocal evaluations
        evaluations += 1
        if evaluations > max_worlds:
            raise CausalLimit(
                f"actual-cause search exceeded max_worlds={max_worlds}; "
                "no complete result is available"
            )

    candidates: Dict[FrozenSet[str], CauseSet] = {}

    for size in range(1, max_cause_size + 1):
        for subset in _subsets(variables, size):
            cause_vars = tuple(sorted(subset))
            actual_values = tuple(actual[v] for v in cause_vars)
            # A variable with a singleton domain cannot be changed.
            if any(len(model.variables[v].domain) <= 1 for v in cause_vars):
                continue
            alternative_domains = [
                _alternatives(model.variables[v].domain, actual[v])
                for v in cause_vars
            ]
            remaining = [v for v in variables if v not in subset]

            best: Optional[CauseSet] = None
            best_changes: Optional[int] = None
            for alternative in product(*alternative_domains):
                for witness_subset in _subsets(remaining, None):
                    witness_vars = tuple(sorted(witness_subset))
                    witness_domains = [
                        model.variables[v].domain for v in witness_vars
                    ]
                    witness_iter = (
                        product(*witness_domains) if witness_vars else [()]
                    )
                    for witness_values in witness_iter:
                        changes = sum(
                            1
                            for v, value in zip(witness_vars, witness_values)
                            if value != actual[v]
                        )
                        # A witness that cannot improve the best known k is
                        # irrelevant for both cause existence and responsibility.
                        if best_changes is not None and changes >= best_changes:
                            continue
                        # AC2(a): change X and W, outcome becomes false.
                        interventions = {
                            v: value
                            for v, value in zip(cause_vars, alternative)
                        }
                        interventions.update(
                            {
                                v: value
                                for v, value in zip(witness_vars, witness_values)
                            }
                        )
                        budget()
                        witness_world = model.evaluate(
                            exogenous=exogenous, interventions=interventions
                        )
                        if witness_world[outcome_variable] == outcome_value:
                            continue
                        if at_least_as_normal is not None and not (
                            at_least_as_normal(witness_world, actual)
                        ):
                            continue
                        # AC2(b): with X at actual values and W at w', the
                        # outcome is true for every subset Z' of Z set to its
                        # actual value.  The updated definition (AC2(bu))
                        # additionally restores every subset W' of W to its
                        # actual value.
                        Z = [v for v in variables if v not in witness_vars]
                        witness_subsets = (
                            _subsets(witness_vars, None)
                            if variant == "updated"
                            else [()]
                        )
                        sufficient = True
                        for w_subset in witness_subsets:
                            for z_subset in _subsets(Z, None):
                                z_interventions = dict(interventions)
                                z_interventions.update(
                                    {v: actual[v] for v in w_subset}
                                )
                                z_interventions.update(
                                    {v: actual[v] for v in z_subset}
                                )
                                z_interventions.update(
                                    {
                                        v: value
                                        for v, value in zip(
                                            cause_vars, actual_values
                                        )
                                    }
                                )
                                budget()
                                if (
                                    _outcome(
                                        model,
                                        exogenous,
                                        z_interventions,
                                        outcome_variable,
                                    )
                                    != outcome_value
                                ):
                                    sufficient = False
                                    break
                            if not sufficient:
                                break
                        if sufficient:
                            best = CauseSet(
                                variables=cause_vars,
                                values=actual_values,
                                outcome_variable=outcome_variable,
                                outcome_value=outcome_value,
                                alternative_values=tuple(alternative),
                                witness_variables=witness_vars,
                                witness_values=tuple(witness_values),
                                witness_changes=changes,
                            )
                            best_changes = changes
                            if changes == 0:
                                break
                    if best_changes == 0:
                        break
                if best_changes == 0:
                    break
            if best is not None:
                candidates[frozenset(subset)] = best

    # AC3: keep only minimal cause sets (no proper subset is a cause).
    minimal = [
        cause
        for key, cause in candidates.items()
        if not any(other < key for other in candidates)
    ]
    minimal.sort(key=lambda c: (len(c.variables), c.variables))
    return CauseSearchResult(minimal, evaluations, actual_world=actual)


def _subsets(items: Sequence[str], size: Optional[int]) -> Iterable[Tuple[str, ...]]:
    if size is None:
        for mask in range(2 ** len(items)):
            yield tuple(items[i] for i in range(len(items)) if (mask >> i) & 1)
        return
    from itertools import combinations

    yield from combinations(items, size)


def cause_responsibility(cause: CauseSet) -> float:
    """Chockler–Halpern degree of responsibility of a cause set.

    ``1/(k+1)`` where ``k`` is the minimal number of changes to the witness
    that are needed to make the cause critical.  This is the exact set-level
    definition; see :func:`causal_responsibility` for the per-variable
    extension used by reports.
    """
    return cause.responsibility


def causal_responsibility(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any,
    variable: str,
    causes: Optional[Sequence[CauseSet]] = None,
    **kwargs: Any,
) -> float:
    """Degree of responsibility of a single ``variable`` for the outcome.

    This is a documented *extension* of the Chockler–Halpern set-level
    definition: the responsibility of a variable is the maximum responsibility
    over the minimal cause sets that contain it.  Returns 0.0 when the variable
    is in no minimal cause.  This is a structural responsibility measure, not
    moral, legal or institutional responsibility.
    """
    if causes is None:
        causes = actual_causes(
            model, exogenous, outcome_variable, outcome_value, **kwargs
        ).causes
    containing = [c for c in causes if variable in c.variables]
    if not containing:
        return 0.0
    return max(cause_responsibility(cause) for cause in containing)


def _cause_explanation(cause: CauseSet) -> Dict[str, Any]:
    return {
        "cause": cause.as_dict(),
        "responsibility": cause.responsibility,
        "counterfactual": {
            "set_to": {
                v: value
                for v, value in zip(cause.variables, cause.alternative_values)
            },
            "witness": {
                v: value
                for v, value in zip(
                    cause.witness_variables, cause.witness_values
                )
            },
            "witness_changes": cause.witness_changes,
        },
    }


def minimal_causal_explanations(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any = None,
    **kwargs: Any,
) -> List[Dict[str, Any]]:
    """Return minimal actual causes as machine-readable explanations."""
    result = actual_causes(
        model, exogenous, outcome_variable, outcome_value, **kwargs
    )
    return [_cause_explanation(cause) for cause in result.causes]


def causal_explanation(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any = None,
    max_worlds: int = 200_000,
) -> Dict[str, Any]:
    """Build a self-contained, verifiable causal explanation.

    The result can be passed to :func:`jiminy.causal.verification.verify_causal_explanation`.
    """
    result = actual_causes(
        model,
        exogenous,
        outcome_variable,
        outcome_value,
        max_worlds=max_worlds,
    )
    if outcome_value is None and result.actual_world:
        outcome_value = result.actual_world[outcome_variable]
    return {
        "model_hash": model.hash(),
        "graph": [list(edge) for edge in model.graph()],
        "exogenous": dict(exogenous),
        "outcome_variable": outcome_variable,
        "outcome_value": outcome_value,
        "actual_world": dict(result.actual_world),
        "causes": [cause.as_dict() for cause in result.causes],
        "responsibility": {
            variable: causal_responsibility(
                model,
                exogenous,
                outcome_variable,
                outcome_value,
                variable,
                causes=result.causes,
            )
            for variable in sorted(model.variables)
        },
        "minimal_explanations": [
            _cause_explanation(cause) for cause in result.causes
        ],
        "evaluations": result.evaluations,
        "assumptions": [
            "finite deterministic acyclic structural causal model",
            "Halpern–Pearl (2005) actual causation",
            "Chockler–Halpern (2004) responsibility 1/(k+1)",
            "per-variable responsibility is the maximum over containing causes",
            "causal responsibility is not moral, legal or institutional responsibility",
        ],
    }


def _validate_prior(prior: Sequence[Tuple[Mapping[str, Any], float]]) -> None:
    total = 0.0
    for assignment, probability in prior:
        if not isinstance(assignment, Mapping):
            raise ValueError("prior entries must be (assignment, probability) pairs")
        probability = float(probability)
        if probability < 0:
            raise ValueError("prior probabilities must be non-negative")
        total += probability
    if prior and abs(total - 1.0) > 1e-9:
        raise ValueError(f"prior probabilities must sum to 1, got {total!r}")


def blame(
    model: CausalModel,
    prior: Sequence[Tuple[Mapping[str, Any], float]],
    outcome_variable: str,
    outcome_value: Any,
    variable: str,
    max_worlds: int = 200_000,
) -> Dict[str, Any]:
    """Chockler–Halpern degree of blame for ``variable`` for the outcome.

    Blame is the expected degree of responsibility relative to an explicit
    epistemic state.  The epistemic state is supplied as a finite probability
    distribution over exogenous assignments.  No probability is invented: the
    prior is validated (non-negative, sums to 1).  In worlds where the outcome
    does not hold the responsibility is 0, as in the definition.

    This is *causal* blame relative to the supplied epistemic state.  It is not
    moral, legal or institutional blame, and it inherits the assumptions of the
    underlying causal model.
    """
    _validate_prior(prior)
    contributions: List[Dict[str, Any]] = []
    expected = 0.0
    for assignment, probability in prior:
        probability = float(probability)
        try:
            world = model.evaluate(exogenous=assignment)
        except CausalModelError as exc:
            raise CausalModelError(
                f"prior assignment {dict(assignment)!r} cannot be evaluated: {exc}"
            ) from exc
        holds = world.get(outcome_variable) == outcome_value
        responsibility = (
            causal_responsibility(
                model,
                assignment,
                outcome_variable,
                outcome_value,
                variable,
                max_worlds=max_worlds,
            )
            if holds
            else 0.0
        )
        expected += probability * responsibility
        contributions.append(
            {
                "exogenous": dict(assignment),
                "probability": probability,
                "outcome_holds": holds,
                "responsibility": responsibility,
                "contribution": probability * responsibility,
            }
        )
    return {
        "variable": variable,
        "outcome_variable": outcome_variable,
        "outcome_value": outcome_value,
        "blame": expected,
        "contributions": contributions,
        "note": (
            "causal blame relative to the supplied epistemic state; not moral, "
            "legal or institutional blame"
        ),
    }


def intervention_sensitivity(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    variables: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Report how the outcome changes under single-variable interventions.

    This is an engineering sensitivity analysis: it answers "what would the
    outcome be if this variable were set to each other value?".  It is not a
    formal counterfactual-probability analysis and does not modify the model.
    """
    actual = model.evaluate(exogenous=exogenous)
    if outcome_variable not in actual:
        raise CausalModelError(f"unknown outcome variable {outcome_variable!r}")
    if variables is None:
        variables = sorted(model.variables)
    sensitivity = []
    for variable in variables:
        if variable not in model.variables:
            raise CausalModelError(f"unknown variable {variable!r}")
        effects = []
        for value in model.variables[variable].domain:
            if value == actual[variable]:
                continue
            world = model.evaluate(
                exogenous=exogenous, interventions={variable: value}
            )
            effects.append(
                {
                    "value": value,
                    "outcome": world[outcome_variable],
                    "changes_outcome": world[outcome_variable]
                    != actual[outcome_variable],
                }
            )
        sensitivity.append(
            {
                "variable": variable,
                "actual_value": actual[variable],
                "effects": effects,
            }
        )
    return {
        "outcome_variable": outcome_variable,
        "actual_outcome": actual[outcome_variable],
        "sensitivity": sensitivity,
        "note": (
            "single-variable intervention sensitivity; not a probabilistic "
            "counterfactual analysis"
        ),
    }


def responsibility_report(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any = None,
    prior: Optional[Sequence[Tuple[Mapping[str, Any], float]]] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    result = actual_causes(
        model, exogenous, outcome_variable, outcome_value, **kwargs
    )
    outcome_value = (
        result.actual_world[outcome_variable]
        if outcome_value is None and result.actual_world
        else outcome_value
    )
    responsibilities = {
        variable: causal_responsibility(
            model,
            exogenous,
            outcome_variable,
            outcome_value,
            variable,
            causes=result.causes,
        )
        for variable in sorted(model.variables)
    }
    report: Dict[str, Any] = {
        "outcome_variable": outcome_variable,
        "outcome_value": outcome_value,
        "actual_world": dict(result.actual_world),
        "causes": [cause.as_dict() for cause in result.causes],
        "cause_responsibility": {
            ",".join(cause.variables): cause.responsibility
            for cause in result.causes
        },
        "responsibility": responsibilities,
        "evaluations": result.evaluations,
        "note": (
            "causal responsibility is not moral, legal or institutional "
            "responsibility; blame requires an explicit epistemic state"
        ),
    }
    if prior is not None:
        report["blame"] = {
            variable: blame(
                model,
                prior,
                outcome_variable,
                outcome_value,
                variable,
                max_worlds=kwargs.get("max_worlds", 200_000),
            )["blame"]
            for variable in sorted(model.variables)
        }
        report["blame_prior"] = [
            {"exogenous": dict(assignment), "probability": float(probability)}
            for assignment, probability in prior
        ]
    return report
