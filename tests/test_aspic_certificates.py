"""Tests for independently checkable ASPIC+ certificates."""

from __future__ import annotations

from jiminy.aspic.certificates import (
    build_acceptance_certificate,
    build_argument_certificate,
    build_attack_certificate,
    build_defeat_certificate,
    build_extension_certificate,
    verify_acceptance_certificate,
    verify_argument_certificate,
    verify_attack_certificate,
    verify_defeat_certificate,
    verify_extension_certificate,
)
from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase
from jiminy.aspic.theory import ArgumentationTheory


def build_theory():
    return ArgumentationTheory(
        KnowledgeBase(premises={"p", "q"}),
        [
            DefeasibleRule("r1", ["p"], "a"),
            DefeasibleRule("r2", ["q"], "-a"),
        ],
        contrariness=Contrariness([("a", "-a"), ("-a", "a")]),
    )


def test_argument_certificate_positive_and_negative():
    theory = build_theory()
    argument = theory.build_arguments()[0]
    certificate = build_argument_certificate(argument)
    result = verify_argument_certificate(theory, certificate)
    assert result["verified"] is True
    assert result["proves"]["derivation"] is True
    assert result["proves"]["completeness"] is False

    certificate["conclusion"] = "b"
    assert verify_argument_certificate(theory, certificate)["verified"] is False


def test_attack_certificate_positive_and_negative():
    theory = build_theory()
    attack = theory.attacks()[0]
    certificate = build_attack_certificate(theory, attack)
    result = verify_attack_certificate(theory, certificate)
    assert result["verified"] is True
    assert result["proves"]["positive_witness"] is True

    certificate["element"] = "b"
    assert verify_attack_certificate(theory, certificate)["verified"] is False


def test_defeat_certificate_positive_and_negative():
    theory = build_theory()
    defeat = theory.defeats()[0]
    certificate = build_defeat_certificate(theory, defeat)
    result = verify_defeat_certificate(theory, certificate)
    assert result["verified"] is True
    assert result["proves"]["positive_witness"] is True

    certificate["reason"] = "bogus"
    assert verify_defeat_certificate(theory, certificate)["verified"] is False


def test_extension_certificate_positive_and_negative():
    theory = build_theory()
    extension = theory.preferred_extensions()[0]
    certificate = build_extension_certificate(theory, extension, "preferred")
    result = verify_extension_certificate(theory, certificate)
    assert result["verified"] is True
    assert result["proves"]["membership"] is True
    assert result["proves"]["completeness"] is False
    assert result["proves"]["maximality"] is True

    certificate["members"] = []
    assert verify_extension_certificate(theory, certificate)["verified"] is False


def test_acceptance_certificate_credulous_and_skeptical():
    theory = build_theory()
    credulous = build_acceptance_certificate(
        theory, "a", "preferred", mode="credulous"
    )
    assert credulous["accepted"] is True
    assert verify_acceptance_certificate(theory, credulous)["verified"] is True

    skeptical = build_acceptance_certificate(
        theory, "a", "preferred", mode="skeptical"
    )
    assert skeptical["accepted"] is False
    assert verify_acceptance_certificate(theory, skeptical)["verified"] is True

    credulous["accepted"] = False
    assert verify_acceptance_certificate(theory, credulous)["verified"] is False
