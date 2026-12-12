"""Tests for the independent ASPIC+ explanation verifier.

Every positive test verifies a real explanation.  Every negative test mutates
a copy of a real explanation and asserts that the verifier detects the
manipulation instead of trusting the explanation's own flags.
"""

from __future__ import annotations

import copy

from jiminy.aspic.explanations import (
    explain_conclusion,
    theory_hash,
    verify_explanation,
    why_accepted,
    why_rejected,
)
from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase
from jiminy.aspic.preferences import PreferenceRelation
from jiminy.aspic.theory import ArgumentationTheory


def make_theory():
    return ArgumentationTheory(
        KnowledgeBase(premises={"p", "q"}),
        [
            DefeasibleRule("d1", ["p"], "a"),
            DefeasibleRule("d2", ["q"], "-a"),
        ],
        contrariness=Contrariness([("a", "-a"), ("-a", "a")]),
        rule_preferences=PreferenceRelation([("d1", "d2")]),
    )


def test_real_explanation_verifies():
    theory = make_theory()
    info = explain_conclusion(theory, "a", semantics="preferred")
    assert info["verifiable"] is True
    assert info["verified"] is False
    assert info["verification_status"] == "UNVERIFIED"

    verification = verify_explanation(theory, info)
    assert verification["verified"] is True
    assert verification["verification_status"] == "VERIFIED"
    assert verification["errors"] == []
    assert verification["checks"]["theory_hash_matches"] is True
    assert verification["checks"]["extensions_independently_valid"] is True

    verified_info = explain_conclusion(
        theory, "a", semantics="preferred", verify=True
    )
    assert verified_info["verified"] is True
    assert verified_info["verification_status"] == "VERIFIED"
    assert verified_info["verification"]["errors"] == []


def test_theory_hash_is_deterministic_and_content_sensitive():
    theory = make_theory()
    assert theory_hash(theory) == theory_hash(make_theory())
    other = ArgumentationTheory(
        KnowledgeBase(premises={"p"}),
        [DefeasibleRule("d1", ["p"], "a")],
        contrariness=Contrariness([("a", "-a")]),
    )
    assert theory_hash(theory) != theory_hash(other)


def test_why_accepted_and_why_rejected_are_structured():
    theory = make_theory()
    accepted = why_accepted(theory, "a", semantics="preferred", verify=True)
    assert accepted["verified"] is True
    rejected = why_rejected(theory, "-a", semantics="preferred", verify=True)
    assert rejected["rejected"] is True
    assert rejected["verified"] is True


def test_detects_wrong_premise():
    theory = make_theory()
    info = explain_conclusion(theory, "a", semantics="preferred")
    mutated = copy.deepcopy(info)
    mutated["supporting_premises"].append("fabricated_premise")
    verification = verify_explanation(theory, mutated)
    assert verification["verified"] is False
    assert any("premise" in error for error in verification["errors"])


def test_detects_invalid_rule():
    theory = make_theory()
    info = explain_conclusion(theory, "a", semantics="preferred")
    mutated = copy.deepcopy(info)
    mutated["applied_rules"].append("fabricated_rule")
    verification = verify_explanation(theory, mutated)
    assert verification["verified"] is False
    assert any("rule" in error for error in verification["errors"])


def test_detects_fabricated_attack():
    theory = make_theory()
    info = explain_conclusion(theory, "a", semantics="preferred")
    mutated = copy.deepcopy(info)
    fabricated = copy.deepcopy(mutated["attackers"][0])
    fabricated["id"] = "Xfabricated"
    mutated["attackers"].append(fabricated)
    verification = verify_explanation(theory, mutated)
    assert verification["verified"] is False
    assert any("attacker" in error for error in verification["errors"])


def test_detects_manipulated_attack_witness():
    theory = make_theory()
    info = explain_conclusion(theory, "a", semantics="preferred")
    mutated = copy.deepcopy(info)
    # Claim the attack targets a different conclusion than it really does.
    mutated["attackers"][0]["attacker"]["conclusion"] = "fabricated_conclusion"
    verification = verify_explanation(theory, mutated)
    assert verification["verified"] is False


def test_detects_invalid_extension():
    theory = make_theory()
    info = explain_conclusion(theory, "a", semantics="preferred")
    mutated = copy.deepcopy(info)
    mutated["extensions"] = [["not_an_argument_id"]]
    verification = verify_explanation(theory, mutated)
    assert verification["verified"] is False
    assert any("extension" in error for error in verification["errors"])


def test_detects_unsupported_conclusion():
    theory = make_theory()
    info = explain_conclusion(theory, "a", semantics="preferred")
    mutated = copy.deepcopy(info)
    mutated["conclusion"] = "no_such_conclusion"
    verification = verify_explanation(theory, mutated)
    assert verification["verified"] is False
    assert any("conclusion" in error for error in verification["errors"])


def test_detects_missing_argument_id():
    theory = make_theory()
    info = explain_conclusion(theory, "a", semantics="preferred")
    mutated = copy.deepcopy(info)
    mutated["argument_ids"] = []
    verification = verify_explanation(theory, mutated)
    assert verification["verified"] is False
    assert any("argument_ids" in error for error in verification["errors"])


def test_detects_wrong_theory_hash():
    theory = make_theory()
    info = explain_conclusion(theory, "a", semantics="preferred")
    mutated = copy.deepcopy(info)
    mutated["theory_hash"] = "Tdeadbeef"
    verification = verify_explanation(theory, mutated)
    assert verification["verified"] is False
    assert any("hash" in error for error in verification["errors"])


def test_detects_wrong_acceptance_status():
    theory = make_theory()
    info = explain_conclusion(theory, "a", semantics="preferred")
    mutated = copy.deepcopy(info)
    mutated["skeptically_accepted"] = not mutated["skeptically_accepted"]
    verification = verify_explanation(theory, mutated)
    assert verification["verified"] is False
    assert any("skeptical" in error for error in verification["errors"])
