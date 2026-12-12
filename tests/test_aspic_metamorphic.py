"""Metamorphic and invariance tests for the ASPIC+ subsystem."""

from __future__ import annotations

import json
import random

from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase, StrictRule
from jiminy.aspic.serialization import (
    theory_from_json,
    theory_to_json,
)
from jiminy.aspic.theory import ArgumentationTheory


SEMANTICS = [
    "conflict_free",
    "admissible",
    "complete",
    "grounded",
    "preferred",
    "stable",
    "naive",
]


def conclusions_by_extension(extensions):
    return sorted(
        sorted(str(a.conclusion) for a in ext) for ext in extensions
    )


def base_theory(rules):
    return ArgumentationTheory(
        KnowledgeBase(axioms={"p", "q"}),
        rules,
        contrariness=Contrariness([("a", "-a"), ("-a", "a")]),
        rule_preferences=[("d1", "d2")],
    )


def test_rule_insertion_order_independence():
    rules = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["q"], "-a"),
        StrictRule("s1", ["a"], "b"),
    ]
    first = base_theory(rules)
    for seed in range(10):
        shuffled = list(rules)
        random.Random(seed).shuffle(shuffled)
        second = base_theory(shuffled)
        assert {a.id for a in first.build_arguments()} == {
            a.id for a in second.build_arguments()
        }
        assert {x.id for x in first.attacks()} == {x.id for x in second.attacks()}
        assert {d.id for d in first.defeats()} == {d.id for d in second.defeats()}
        for semantics in SEMANTICS:
            assert conclusions_by_extension(
                first.extensions(semantics)
            ) == conclusions_by_extension(second.extensions(semantics))


def test_premise_insertion_order_independence():
    axioms = ["p", "q", "r"]
    rules = [DefeasibleRule("d1", ["p", "q"], "a")]
    first = ArgumentationTheory(KnowledgeBase(axioms=set(axioms)), rules)
    for seed in range(10):
        shuffled = list(axioms)
        random.Random(seed).shuffle(shuffled)
        second = ArgumentationTheory(KnowledgeBase(axioms=set(shuffled)), rules)
        assert {a.id for a in first.build_arguments()} == {
            a.id for a in second.build_arguments()
        }


def test_consistent_identifier_renaming_invariance():
    mapping = {"p": "x", "q": "y", "a": "u", "-a": "-u", "b": "v"}
    rules_original = [
        DefeasibleRule("d1", ["p"], "a"),
        DefeasibleRule("d2", ["q"], "-a"),
        StrictRule("s1", ["a"], "b"),
    ]
    rules_renamed = [
        DefeasibleRule("d1", [mapping["p"]], mapping["a"]),
        DefeasibleRule("d2", [mapping["q"]], mapping["-a"]),
        StrictRule("s1", [mapping["a"]], mapping["b"]),
    ]
    original = base_theory(rules_original)
    renamed = ArgumentationTheory(
        KnowledgeBase(axioms={mapping["p"], mapping["q"]}),
        rules_renamed,
        contrariness=Contrariness(
            [(mapping["a"], mapping["-a"]), (mapping["-a"], mapping["a"])]
        ),
        rule_preferences=[("d1", "d2")],
    )
    for semantics in SEMANTICS:
        original_exts = conclusions_by_extension(original.extensions(semantics))
        renamed_exts = conclusions_by_extension(renamed.extensions(semantics))
        translated = sorted(
            sorted(mapping.get(c, c) for c in ext) for ext in original_exts
        )
        assert translated == renamed_exts


def test_deterministic_serialization_and_roundtrip_semantics():
    theory = base_theory(
        [
            DefeasibleRule("d1", ["p"], "a"),
            DefeasibleRule("d2", ["q"], "-a"),
        ]
    )
    first = theory_to_json(theory)
    second = theory_to_json(theory)
    assert first == second
    restored = theory_from_json(first)
    assert theory_to_json(restored) == first
    for semantics in SEMANTICS:
        assert conclusions_by_extension(
            theory.extensions(semantics)
        ) == conclusions_by_extension(restored.extensions(semantics))


def test_irrelevant_isolated_rule_does_not_change_original_acceptance():
    theory = base_theory(
        [
            DefeasibleRule("d1", ["p"], "a"),
            DefeasibleRule("d2", ["q"], "-a"),
        ]
    )
    extended = base_theory(
        [
            DefeasibleRule("d1", ["p"], "a"),
            DefeasibleRule("d2", ["q"], "-a"),
            DefeasibleRule("d9", ["p"], "isolated"),
        ]
    )
    baseline = theory.acceptance("preferred")
    augmented = extended.acceptance("preferred")
    assert baseline.is_skeptically_accepted("a") == augmented.is_skeptically_accepted("a")
    assert baseline.is_skeptically_accepted("-a") == augmented.is_skeptically_accepted("-a")


def test_backend_agreement_is_metamorphic():
    theory = base_theory(
        [
            DefeasibleRule("d1", ["p"], "a"),
            DefeasibleRule("d2", ["q"], "-a"),
            StrictRule("s1", ["a"], "b"),
        ]
    )
    for semantics in SEMANTICS:
        reference = conclusions_by_extension(
            theory.extensions(semantics, backend="reference")
        )
        native = conclusions_by_extension(
            theory.extensions(semantics, backend="native")
        )
        assert reference == native
