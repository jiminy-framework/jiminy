"""Differential tests: causal implementation vs independent reference."""

from __future__ import annotations

import random
from itertools import product

from jiminy.causal.causes import actual_causes, causal_responsibility
from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from reference_causation import (
    reference_actual_causes,
    reference_responsibility,
    reference_updated_causes,
)


def _random_model(rng, n):
    names = [f"X{i}" for i in range(n)]
    domains = {}
    variables = []
    equations = []
    for index, name in enumerate(names):
        if index == 0 or rng.random() < 0.4:
            domain = (0, 1)
            variables.append(Variable(name, domain, exogenous=True))
            domains[name] = domain
        else:
            earlier = names[:index]
            parent_count = rng.randint(0, min(2, len(earlier)))
            parents = tuple(sorted(rng.sample(earlier, parent_count)))
            domain = (0, 1)
            parent_domains = [domains[parent] for parent in parents]
            table = {}
            for combination in product(*parent_domains):
                table[combination] = rng.choice(domain)

            def make_function(parents=parents, table=table):
                def function(environment):
                    return table[tuple(environment[p] for p in parents)]

                return function

            variables.append(Variable(name, domain))
            equations.append(
                StructuralEquation(name, parents, function=make_function())
            )
            domains[name] = domain
    return CausalModel(variables, equations)


def _assert_agree(model, exogenous, outcome_variable, outcome_value):
    reference = reference_actual_causes(
        model, exogenous, outcome_variable, outcome_value
    )
    result = actual_causes(
        model,
        exogenous,
        outcome_variable,
        outcome_value,
        max_worlds=500_000,
    )
    implemented = [
        {
            "variables": cause.variables,
            "values": cause.values,
            "witness_changes": cause.witness_changes,
        }
        for cause in result.causes
    ]
    assert implemented == reference, (
        exogenous,
        outcome_variable,
        implemented,
        reference,
    )
    for variable in model.variables:
        expected = reference_responsibility(reference, variable)
        actual = causal_responsibility(
            model,
            exogenous,
            outcome_variable,
            outcome_value,
            variable,
            causes=result.causes,
        )
        assert abs(expected - actual) < 1e-12


def test_random_models_agree_with_reference():
    rng = random.Random(20261212)
    for _ in range(20):
        n = 3 if rng.random() < 0.7 else 4
        model = _random_model(rng, n)
        exogenous_names = sorted(model.exogenous)
        exogenous_domains = [
            model.variables[name].domain for name in exogenous_names
        ]
        for assignment in product(*exogenous_domains):
            exogenous = dict(zip(exogenous_names, assignment))
            actual = model.evaluate(exogenous=exogenous)
            for outcome_variable in sorted(model.variables):
                _assert_agree(
                    model,
                    exogenous,
                    outcome_variable,
                    actual[outcome_variable],
                )


def test_literature_examples_agree_with_reference():
    forest_fire = CausalModel(
        [
            Variable("L", (0, 1), exogenous=True),
            Variable("M", (0, 1), exogenous=True),
            Variable("F", (0, 1)),
        ],
        [StructuralEquation("F", ("L", "M"), expression="L or M")],
    )
    preemption = CausalModel(
        [
            Variable("S", (0, 1), exogenous=True),
            Variable("B", (0, 1), exogenous=True),
            Variable("SH", (0, 1)),
            Variable("BH", (0, 1)),
            Variable("F", (0, 1)),
        ],
        [
            StructuralEquation("SH", ("S",), expression="S"),
            StructuralEquation("BH", ("B", "SH"), expression="B and not SH"),
            StructuralEquation("F", ("SH", "BH"), expression="SH or BH"),
        ],
    )
    for model, exogenous in [
        (forest_fire, {"L": 1, "M": 1}),
        (preemption, {"S": 1, "B": 1}),
    ]:
        actual = model.evaluate(exogenous=exogenous)
        for outcome_variable in sorted(model.variables):
            _assert_agree(
                model,
                exogenous,
                outcome_variable,
                actual[outcome_variable],
            )


def _assert_updated_agree(model, exogenous, outcome_variable, outcome_value):
    reference = reference_updated_causes(
        model, exogenous, outcome_variable, outcome_value
    )
    result = actual_causes(
        model,
        exogenous,
        outcome_variable,
        outcome_value,
        max_worlds=500_000,
        variant="updated",
    )
    implemented = [
        {
            "variables": cause.variables,
            "values": cause.values,
            "witness_changes": cause.witness_changes,
        }
        for cause in result.causes
    ]
    assert implemented == reference, (
        exogenous,
        outcome_variable,
        implemented,
        reference,
    )
    for variable in model.variables:
        expected = reference_responsibility(reference, variable)
        actual = causal_responsibility(
            model,
            exogenous,
            outcome_variable,
            outcome_value,
            variable,
            causes=result.causes,
        )
        assert abs(expected - actual) < 1e-12


def test_updated_variant_agrees_with_reference():
    rng = random.Random(20261214)
    for _ in range(20):
        n = 3 if rng.random() < 0.7 else 4
        model = _random_model(rng, n)
        exogenous_names = sorted(model.exogenous)
        exogenous_domains = [
            model.variables[name].domain for name in exogenous_names
        ]
        for assignment in product(*exogenous_domains):
            exogenous = dict(zip(exogenous_names, assignment))
            actual = model.evaluate(exogenous=exogenous)
            for outcome_variable in sorted(model.variables):
                _assert_updated_agree(
                    model,
                    exogenous,
                    outcome_variable,
                    actual[outcome_variable],
                )


def test_updated_variant_literature_example():
    # Halpern (2016), Example 2.8.1: D = (A and B) or C, A=1, B=0, C=1.
    model = CausalModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1), exogenous=True),
            Variable("C", (0, 1), exogenous=True),
            Variable("D", (0, 1)),
        ],
        [StructuralEquation("D", ("A", "B", "C"), expression="(A and B) or C")],
    )
    exogenous = {"A": 1, "B": 0, "C": 1}
    reference = reference_updated_causes(model, exogenous, "D", 1)
    assert [c["variables"] for c in reference] == [("C",)]
    _assert_updated_agree(model, exogenous, "D", 1)
