"""Independent reference implementation of Halpern–Pearl causation.

This module is written directly from the definitions and deliberately does not
reuse :mod:`jiminy.causal.causes`.  It is used only by the differential tests.

Reference: Halpern & Pearl (2005), Part I; Chockler & Halpern (2004).
"""

from __future__ import annotations

from itertools import combinations, product
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from jiminy.causal.model import CausalModel


def reference_actual_causes(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any = None,
    exclude_outcome: bool = True,
) -> List[Dict[str, Any]]:
    """Return minimal actual causes using a direct enumeration of the definition."""
    actual = model.evaluate(exogenous=exogenous)
    if outcome_value is None:
        outcome_value = actual[outcome_variable]
    if actual[outcome_variable] != outcome_value:
        return []

    variables = sorted(
        v for v in model.variables
        if not (exclude_outcome and v == outcome_variable)
    )
    found: List[Dict[str, Any]] = []

    for size in range(1, len(variables) + 1):
        for cause_tuple in combinations(variables, size):
            cause = tuple(sorted(cause_tuple))
            if any(len(model.variables[v].domain) <= 1 for v in cause):
                continue
            actual_values = tuple(actual[v] for v in cause)
            alternative_domains = [
                [d for d in model.variables[v].domain if d != actual[v]]
                for v in cause
            ]
            remaining = [v for v in variables if v not in cause]
            best_changes: Optional[int] = None

            for alternative in product(*alternative_domains):
                for witness_size in range(len(remaining) + 1):
                    for witness in combinations(remaining, witness_size):
                        witness_domains = [
                            model.variables[v].domain for v in witness
                        ]
                        witness_settings = (
                            product(*witness_domains) if witness else [()]
                        )
                        for witness_values in witness_settings:
                            changes = sum(
                                1
                                for v, value in zip(witness, witness_values)
                                if value != actual[v]
                            )
                            if (
                                best_changes is not None
                                and changes >= best_changes
                            ):
                                continue
                            interventions = {
                                v: value
                                for v, value in zip(cause, alternative)
                            }
                            interventions.update(
                                {
                                    v: value
                                    for v, value in zip(witness, witness_values)
                                }
                            )
                            if (
                                model.evaluate(
                                    exogenous=exogenous,
                                    interventions=interventions,
                                )[outcome_variable]
                                == outcome_value
                            ):
                                continue
                            # AC2(b)
                            Z = [v for v in variables if v not in witness]
                            sufficient = True
                            for subset_size in range(len(Z) + 1):
                                for z_subset in combinations(Z, subset_size):
                                    z_interventions = dict(interventions)
                                    z_interventions.update(
                                        {v: actual[v] for v in z_subset}
                                    )
                                    z_interventions.update(
                                        {
                                            v: value
                                            for v, value in zip(
                                                cause, actual_values
                                            )
                                        }
                                    )
                                    if (
                                        model.evaluate(
                                            exogenous=exogenous,
                                            interventions=z_interventions,
                                        )[outcome_variable]
                                        != outcome_value
                                    ):
                                        sufficient = False
                                        break
                                if not sufficient:
                                    break
                            if sufficient:
                                best_changes = changes
                                if changes == 0:
                                    break
                        if best_changes == 0:
                            break
                    if best_changes == 0:
                        break
                if best_changes == 0:
                    break

            if best_changes is not None:
                found.append(
                    {
                        "variables": cause,
                        "values": actual_values,
                        "witness_changes": best_changes,
                    }
                )

    # AC3 minimality.
    minimal = []
    for candidate in found:
        candidate_set = set(candidate["variables"])
        if not any(
            set(other["variables"]) < candidate_set for other in found
        ):
            minimal.append(candidate)
    minimal.sort(key=lambda c: (len(c["variables"]), c["variables"]))
    return minimal


def reference_updated_causes(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any = None,
    exclude_outcome: bool = True,
) -> List[Dict[str, Any]]:
    """Return minimal actual causes using the updated HP definition.

    This is the updated definition of Halpern (2016), *Actual Causality*,
    AC2(bu): for every subset W' of W and every subset Z' of Z, setting X back
    to x, restoring W' and Z' to their actual values, and keeping the rest of
    W at w' still makes the outcome true.
    """
    actual = model.evaluate(exogenous=exogenous)
    if outcome_value is None:
        outcome_value = actual[outcome_variable]
    if actual[outcome_variable] != outcome_value:
        return []

    variables = sorted(
        v for v in model.variables
        if not (exclude_outcome and v == outcome_variable)
    )
    found: List[Dict[str, Any]] = []

    for size in range(1, len(variables) + 1):
        for cause_tuple in combinations(variables, size):
            cause = tuple(sorted(cause_tuple))
            if any(len(model.variables[v].domain) <= 1 for v in cause):
                continue
            actual_values = tuple(actual[v] for v in cause)
            alternative_domains = [
                [d for d in model.variables[v].domain if d != actual[v]]
                for v in cause
            ]
            remaining = [v for v in variables if v not in cause]
            best_changes: Optional[int] = None

            for alternative in product(*alternative_domains):
                for witness_size in range(len(remaining) + 1):
                    for witness in combinations(remaining, witness_size):
                        witness_domains = [
                            model.variables[v].domain for v in witness
                        ]
                        witness_settings = (
                            product(*witness_domains) if witness else [()]
                        )
                        for witness_values in witness_settings:
                            changes = sum(
                                1
                                for v, value in zip(witness, witness_values)
                                if value != actual[v]
                            )
                            if (
                                best_changes is not None
                                and changes >= best_changes
                            ):
                                continue
                            interventions = {
                                v: value
                                for v, value in zip(cause, alternative)
                            }
                            interventions.update(
                                {
                                    v: value
                                    for v, value in zip(witness, witness_values)
                                }
                            )
                            if (
                                model.evaluate(
                                    exogenous=exogenous,
                                    interventions=interventions,
                                )[outcome_variable]
                                == outcome_value
                            ):
                                continue
                            # AC2(bu)
                            Z = [v for v in variables if v not in witness]
                            sufficient = True
                            for z_size in range(len(Z) + 1):
                                for z_subset in combinations(Z, z_size):
                                    for w_size in range(len(witness) + 1):
                                        for w_subset in combinations(
                                            witness, w_size
                                        ):
                                            z_interventions = dict(interventions)
                                            z_interventions.update(
                                                {
                                                    v: actual[v]
                                                    for v in w_subset
                                                }
                                            )
                                            z_interventions.update(
                                                {
                                                    v: actual[v]
                                                    for v in z_subset
                                                }
                                            )
                                            z_interventions.update(
                                                {
                                                    v: value
                                                    for v, value in zip(
                                                        cause, actual_values
                                                    )
                                                }
                                            )
                                            if (
                                                model.evaluate(
                                                    exogenous=exogenous,
                                                    interventions=z_interventions,
                                                )[outcome_variable]
                                                != outcome_value
                                            ):
                                                sufficient = False
                                                break
                                        if not sufficient:
                                            break
                                    if not sufficient:
                                        break
                                if not sufficient:
                                    break
                            if sufficient:
                                best_changes = changes
                                if changes == 0:
                                    break
                        if best_changes == 0:
                            break
                    if best_changes == 0:
                        break
                if best_changes == 0:
                    break

            if best_changes is not None:
                found.append(
                    {
                        "variables": cause,
                        "values": actual_values,
                        "witness_changes": best_changes,
                    }
                )

    minimal = []
    for candidate in found:
        candidate_set = set(candidate["variables"])
        if not any(
            set(other["variables"]) < candidate_set for other in found
        ):
            minimal.append(candidate)
    minimal.sort(key=lambda c: (len(c["variables"]), c["variables"]))
    return minimal


def reference_responsibility(
    causes: Sequence[Mapping[str, Any]], variable: str
) -> float:
    containing = [
        cause for cause in causes if variable in cause["variables"]
    ]
    if not containing:
        return 0.0
    return max(
        1.0 / (int(cause["witness_changes"]) + 1) for cause in containing
    )
