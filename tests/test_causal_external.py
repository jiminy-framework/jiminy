"""Optional differential tests against the external ``causalgraphicalmodels``.

These tests skip cleanly when the package (or numpy) is absent.  They compare
model evaluation and the do-operator on small models.

Scope limitation: ``causalgraphicalmodels`` provides structural sampling and
interventions, but not abduction/counterfactuals or Halpern–Pearl actual
causation.  Those parts of :mod:`jiminy.causal` are therefore **not**
differentially tested here; no equivalence is claimed beyond evaluation and
intervention.

The package predates Python 3.10's removal of the ``collections`` aliases, so a
small compatibility shim is applied before importing it.
"""

from __future__ import annotations

import collections
import collections.abc

import pytest

for _name in (
    "Iterable",
    "Mapping",
    "MutableMapping",
    "Sequence",
    "Set",
    "Hashable",
    "Callable",
):
    if not hasattr(collections, _name):
        setattr(collections, _name, getattr(collections.abc, _name))

try:
    import causalgraphicalmodels as cgm
    import numpy as np

    _AVAILABLE = True
except ImportError:
    cgm = None
    np = None
    _AVAILABLE = False

pytestmark = pytest.mark.skipif(
    not _AVAILABLE,
    reason="optional causalgraphicalmodels/numpy not installed",
)

from jiminy.causal.model import (  # noqa: E402
    CausalModel,
    StructuralEquation,
    Variable,
)


def _external_value(scm, set_values):
    frame = scm.sample(
        n_samples=1,
        set_values={
            name: np.array([value]) for name, value in set_values.items()
        },
    )
    return {name: int(frame[name].iloc[0]) for name in frame.columns}


def _ours_value(world):
    return {name: int(value) for name, value in world.items()}


def _disjunctive_fire():
    ours = CausalModel(
        [
            Variable("L", (0, 1), exogenous=True),
            Variable("M", (0, 1), exogenous=True),
            Variable("F", (0, 1)),
        ],
        [StructuralEquation("F", ("L", "M"), expression="L or M")],
    )
    external = cgm.StructuralCausalModel(
        {
            "L": None,
            "M": None,
            "F": lambda L, M, n_samples: np.maximum(L, M),
        }
    )
    return ours, external


def _conjunctive_fire():
    ours = CausalModel(
        [
            Variable("L", (0, 1), exogenous=True),
            Variable("M", (0, 1), exogenous=True),
            Variable("F", (0, 1)),
        ],
        [StructuralEquation("F", ("L", "M"), expression="L and M")],
    )
    external = cgm.StructuralCausalModel(
        {
            "L": None,
            "M": None,
            "F": lambda L, M, n_samples: np.minimum(L, M),
        }
    )
    return ours, external


def _chain():
    ours = CausalModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1)),
            Variable("C", (0, 1)),
        ],
        [
            StructuralEquation("B", ("A",), expression="A"),
            StructuralEquation("C", ("B",), expression="B"),
        ],
    )
    external = cgm.StructuralCausalModel(
        {
            "A": None,
            "B": lambda A, n_samples: A,
            "C": lambda B, n_samples: B,
        }
    )
    return ours, external


def test_evaluation_agrees_with_external_scm():
    for factory in (_disjunctive_fire, _conjunctive_fire, _chain):
        ours, external = factory()
        exogenous_names = sorted(ours.exogenous)
        domains = [ours.variables[name].domain for name in exogenous_names]
        for assignment in _product(domains):
            exogenous = dict(zip(exogenous_names, assignment))
            assert _ours_value(
                ours.evaluate(exogenous=exogenous)
            ) == _external_value(external, exogenous)


def test_intervention_agrees_with_external_scm():
    # Intervene on the outcome of the disjunctive fire.
    ours, external = _disjunctive_fire()
    external_do = external.do("F")
    for l in (0, 1):
        for m in (0, 1):
            for f in (0, 1):
                exogenous = {"L": l, "M": m}
                assert _ours_value(
                    ours.evaluate(
                        exogenous=exogenous, interventions={"F": f}
                    )
                ) == _external_value(
                    external_do, {**exogenous, "F": f}
                )

    # Intervene on an intermediate variable of the chain.
    ours, external = _chain()
    external_do = external.do("B")
    for a in (0, 1):
        for b in (0, 1):
            exogenous = {"A": a}
            assert _ours_value(
                ours.evaluate(
                    exogenous=exogenous, interventions={"B": b}
                )
            ) == _external_value(
                external_do, {**exogenous, "B": b}
            )


def test_counterfactuals_and_actual_causes_are_not_provided_by_tool():
    # Explicit, honest scope record: the external tool has no abduction or
    # Halpern–Pearl actual-cause API, so those are not differentially tested.
    assert not hasattr(cgm.StructuralCausalModel, "counterfactual")
    assert not hasattr(cgm.StructuralCausalModel, "actual_causes")


def _product(domains):
    result = [()]
    for domain in domains:
        result = [
            prefix + (value,) for prefix in result for value in domain
        ]
    return result
