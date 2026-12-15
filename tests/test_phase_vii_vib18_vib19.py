"""Phase VII / Phase VI-B VIB-18 and VIB-19 regressions.

VIB-18: seeded independent validation of argumentation semantics and causal
causation against the independent reference implementations.

VIB-19: optional process-based isolation with explicit timeout termination.
"""

from __future__ import annotations

import os
import random
import time

import pytest

from jiminy.aspic import (
    ArgumentationTheory,
    DefeasibleRule,
    KnowledgeBase,
    Literal,
    PreferenceRelation,
    StrictRule,
)
from jiminy.causal.causes import actual_causes
from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.reasoning import (
    ProcessIsolationError,
    ProcessTimeout,
    run_in_process,
)

from reference_causation import reference_actual_causes
from reference_semantics import reference_extensions


def _random_theory(seed: int) -> ArgumentationTheory:
    rng = random.Random(seed)
    literals = [Literal(f"l{index}") for index in range(5)]
    # Acyclic stratification: a rule may only derive a literal from strictly
    # lower-level literals, so no cyclic derivation can occur.
    levels = [0, 0, 1, 2, 3]
    axioms = frozenset(literals[:2])
    rules = []
    for index in range(rng.randint(2, 5)):
        consequent_index = rng.choice([2, 3, 4])
        lower = [
            position
            for position, level in enumerate(levels)
            if level < levels[consequent_index]
        ]
        antecedent = literals[rng.choice(lower)]
        rule_class = StrictRule if rng.random() < 0.5 else DefeasibleRule
        rules.append(
            rule_class(
                f"r{index}", [antecedent], literals[consequent_index]
            )
        )
    contrariness = {}
    for left in range(5):
        for right in range(left + 1, 5):
            if rng.random() < 0.3:
                contrariness.setdefault(literals[left], set()).add(
                    literals[right]
                )
                contrariness.setdefault(literals[right], set()).add(
                    literals[left]
                )
    return ArgumentationTheory(
        KnowledgeBase(axioms=axioms),
        rules,
        contrariness=contrariness,
        rule_preferences=PreferenceRelation(),
    )


@pytest.mark.parametrize("seed", range(5))
@pytest.mark.parametrize(
    "semantics",
    ["grounded", "preferred", "complete", "admissible", "naive"],
)
def test_seeded_argumentation_matches_independent_reference(seed, semantics):
    theory = _random_theory(seed)
    arguments = theory.build_arguments()
    attacks = theory.attacks(arguments)
    defeats = theory.defeats(arguments, attacks=attacks)
    production = theory.extensions(
        semantics,
        arguments=arguments,
        defeats=defeats,
        max_subsets=1_000_000,
    )
    reference = reference_extensions(
        semantics,
        [argument.id for argument in arguments],
        {(defeat.attacker.id, defeat.target.id) for defeat in defeats},
    )
    production_ids = {
        frozenset(argument.id for argument in extension)
        for extension in production
    }
    reference_ids = {frozenset(extension) for extension in reference}
    assert production_ids == reference_ids


def _random_causal_model(seed: int):
    rng = random.Random(seed)
    variables = [
        Variable("a", (0, 1), exogenous=True),
        Variable("b", (0, 1), exogenous=True),
        Variable("c", (0, 1)),
        Variable("d", (0, 1)),
    ]
    parents_c = rng.sample(["a", "b"], rng.randint(1, 2))
    operator_c = rng.choice(["and", "or"])
    expression_c = (
        f" {operator_c} ".join(parents_c)
        if len(parents_c) > 1
        else parents_c[0]
    )
    parents_d = ["c"] + rng.sample(["a", "b"], rng.randint(0, 1))
    operator_d = rng.choice(["and", "or"])
    expression_d = (
        f" {operator_d} ".join(parents_d)
        if len(parents_d) > 1
        else parents_d[0]
    )
    model = CausalModel(
        variables,
        [
            StructuralEquation("c", tuple(parents_c), expression=expression_c),
            StructuralEquation("d", tuple(parents_d), expression=expression_d),
        ],
        name=f"generated_{seed}",
    )
    exogenous = {"a": rng.randint(0, 1), "b": rng.randint(0, 1)}
    return model, exogenous


@pytest.mark.parametrize("seed", range(5))
def test_generated_causal_models_match_independent_reference(seed):
    model, exogenous = _random_causal_model(seed)
    world = model.evaluate(exogenous=exogenous)
    outcome_value = world["d"]
    production = actual_causes(model, exogenous, "d", outcome_value)
    reference = reference_actual_causes(
        model, exogenous, "d", outcome_value
    )
    assert {
        frozenset(cause.variables) for cause in production.causes
    } == {
        frozenset(cause["variables"]) for cause in reference
    }


def _square(value: int) -> int:
    return value * value


def _fail() -> None:
    raise RuntimeError("worker failure")


def _sleep_and_return(seconds: float) -> str:
    time.sleep(seconds)
    return "finished"


def _worker_pid() -> int:
    return os.getpid()


def test_process_isolation_returns_result():
    assert run_in_process(_square, (7,), timeout=30.0) == 49


def test_process_isolation_reports_worker_exception():
    with pytest.raises(ProcessIsolationError):
        run_in_process(_fail, timeout=30.0)


def test_process_isolation_terminates_on_timeout():
    started = time.monotonic()
    with pytest.raises(ProcessTimeout):
        run_in_process(_sleep_and_return, (10.0,), timeout=0.5)
    assert time.monotonic() - started < 5.0


def test_process_isolation_runs_in_a_separate_process():
    worker_pid = run_in_process(_worker_pid, timeout=30.0)
    assert worker_pid != os.getpid()
