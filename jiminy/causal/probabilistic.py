## @file probabilistic.py
## @brief Finite probabilistic SCMs with exact enumeration.

"""Finite probabilistic structural causal models.

A :class:`ProbabilisticModel` pairs a finite deterministic
:class:`~jiminy.causal.model.CausalModel` with an explicit probability
distribution over its exogenous assignments.  Queries are answered by exact
enumeration over that finite prior:

- marginal probability of an outcome;
- interventional probability under ``do(...)``;
- counterfactual probability conditioned on observations.

No probability is invented: the prior must be supplied, must cover exactly the
exogenous variables and must sum to 1.  Queries are exact only for the finite
models supported here; enumeration is guarded by an explicit ``max_worlds``
limit and raises :class:`~jiminy.causal.model.CausalLimit` instead of returning
a partial result.

This is a finite, discrete extension.  It does not implement continuous
variables, sampling, parameter learning or probabilistic causal strength.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .model import CausalLimit, CausalModel, CausalModelError


def _validate_prior(
    model: CausalModel,
    prior: Iterable[Tuple[Mapping[str, Any], float]],
    max_worlds: int,
) -> Tuple[Tuple[Dict[str, Any], float], ...]:
    entries = list(prior)
    if len(entries) > max_worlds:
        raise CausalLimit(
            f"prior has {len(entries)} entries, exceeding max_worlds="
            f"{max_worlds}; no complete result is available"
        )
    exogenous = set(model.exogenous)
    normalized: List[Tuple[Dict[str, Any], float]] = []
    total = 0.0
    for entry in entries:
        if not isinstance(entry, (tuple, list)) or len(entry) != 2:
            raise ValueError(
                "prior entries must be (assignment, probability) pairs"
            )
        assignment, probability = entry
        if not isinstance(assignment, Mapping):
            raise ValueError(
                "prior assignments must be mappings of exogenous variables"
            )
        if set(assignment) != exogenous:
            raise ValueError(
                f"prior assignment {dict(assignment)!r} must assign exactly the "
                f"exogenous variables {sorted(exogenous)}"
            )
        probability = float(probability)
        if probability < 0:
            raise ValueError("prior probabilities must be non-negative")
        assignment = {name: assignment[name] for name in sorted(exogenous)}
        # Evaluation validates domain membership and equation consistency.
        model.evaluate(exogenous=assignment)
        total += probability
        normalized.append((assignment, probability))
    if abs(total - 1.0) > 1e-9:
        raise ValueError(f"prior probabilities must sum to 1, got {total!r}")
    return tuple(normalized)


class ProbabilisticModel:
    """A finite deterministic SCM with an explicit prior over exogenous worlds."""

    def __init__(
        self,
        model: CausalModel,
        prior: Iterable[Tuple[Mapping[str, Any], float]],
        max_worlds: int = 200_000,
    ) -> None:
        self.model = model
        self.max_worlds = max_worlds
        self.prior = _validate_prior(model, prior, max_worlds)

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------
    def _require_variable(self, name: str) -> None:
        if name not in self.model.variables:
            raise CausalModelError(f"unknown variable {name!r}")

    def _require_interventions(self, interventions: Mapping[str, Any]) -> None:
        for name in interventions:
            self._require_variable(name)

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------
    def probability_of_outcome(
        self, outcome_variable: str, outcome_value: Any
    ) -> float:
        """Marginal probability that ``outcome_variable = outcome_value``."""
        self._require_variable(outcome_variable)
        total = 0.0
        for assignment, probability in self.prior:
            world = self.model.evaluate(exogenous=assignment)
            if world[outcome_variable] == outcome_value:
                total += probability
        return total

    def interventional_probability(
        self,
        interventions: Mapping[str, Any],
        outcome_variable: str,
        outcome_value: Any,
    ) -> float:
        """Probability of the outcome under ``do(interventions)``."""
        self._require_variable(outcome_variable)
        self._require_interventions(interventions)
        total = 0.0
        for assignment, probability in self.prior:
            world = self.model.evaluate(
                exogenous=assignment, interventions=interventions
            )
            if world[outcome_variable] == outcome_value:
                total += probability
        return total

    def counterfactual_probability(
        self,
        observations: Mapping[str, Any],
        interventions: Mapping[str, Any],
        query: str,
    ) -> Dict[str, Any]:
        """Conditional counterfactual probability given ``observations``.

        Conditions the prior on the observations (exact enumeration), applies
        the intervention and reports the probability distribution over
        ``query``.  Raises :class:`CausalModelError` when the observations have
        zero probability under the prior, or for unknown variables.
        """
        self._require_variable(query)
        for name in observations:
            self._require_variable(name)
        self._require_interventions(interventions)

        consistent: List[Tuple[Dict[str, Any], float]] = []
        for assignment, probability in self.prior:
            world = self.model.evaluate(exogenous=assignment)
            if all(
                world.get(name) == value
                for name, value in observations.items()
            ):
                consistent.append((assignment, probability))

        total = sum(probability for _, probability in consistent)
        if total <= 0.0:
            raise CausalModelError(
                "the observations have zero probability under the supplied prior"
            )

        distribution: Dict[Any, float] = {}
        for assignment, probability in consistent:
            world = self.model.evaluate(
                exogenous=assignment, interventions=interventions
            )
            value = world[query]
            distribution[value] = (
                distribution.get(value, 0.0) + probability / total
            )

        return {
            "observations": dict(observations),
            "interventions": dict(interventions),
            "query": query,
            "probability": distribution,
            "conditional_prior": total,
            "consistent_worlds": len(consistent),
            "assumptions": [
                "finite deterministic acyclic structural causal model",
                "explicit finite prior over exogenous assignments",
                "exact enumeration; no probability is invented",
                "counterfactual probability is conditioned on the observations",
            ],
        }

    def probability_distribution(
        self, outcome_variable: str
    ) -> Dict[Any, float]:
        """Marginal distribution of ``outcome_variable`` under the prior."""
        self._require_variable(outcome_variable)
        distribution: Dict[Any, float] = {}
        for assignment, probability in self.prior:
            world = self.model.evaluate(exogenous=assignment)
            value = world[outcome_variable]
            distribution[value] = distribution.get(value, 0.0) + probability
        return distribution
