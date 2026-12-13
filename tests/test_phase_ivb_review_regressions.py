"""Regression tests for defects found in the Phase IV-B review pass."""

from __future__ import annotations

import pytest

from jiminy.aspic.certificates import (
    build_acceptance_certificate,
    build_argument_certificate,
    build_defeat_certificate,
    verify_acceptance_certificate,
    verify_argument_certificate,
    verify_defeat_certificate,
)
from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase
from jiminy.aspic.theory import ArgumentationTheory
from jiminy.causal.aspic_bridge import (
    _canonical_value,
    causal_literal,
    claims_from_model,
    merge_theories,
)
from jiminy.causal.causes import actual_causes
from jiminy.causal.certificates import (
    build_blame_certificate,
    build_cause_certificate,
    build_counterfactual_certificate,
    build_intervention_certificate,
    build_responsibility_certificate,
    verify_blame_certificate,
    verify_cause_certificate,
    verify_causes_complete,
    verify_counterfactual_certificate,
    verify_intervention_certificate,
    verify_responsibility_certificate,
)
from jiminy.causal.model import (
    CausalModel,
    CausalModelError,
    StructuralEquation,
    Variable,
)
from jiminy.causal.temporal import CyclicModel, CyclicModelError


def forest_fire_model():
    return CausalModel(
        [
            Variable("L", (0, 1), exogenous=True),
            Variable("M", (0, 1), exogenous=True),
            Variable("F", (0, 1)),
        ],
        [StructuralEquation("F", ("L", "M"), expression="L or M")],
        name="forest_fire",
    )


def build_theory():
    return ArgumentationTheory(
        KnowledgeBase(premises={"p", "q"}),
        [
            DefeasibleRule("r1", ["p"], "a"),
            DefeasibleRule("r2", ["q"], "-a"),
        ],
        contrariness=Contrariness([("a", "-a"), ("-a", "a")]),
    )


# --- merge_theories ---------------------------------------------------------
def test_merge_preserves_undercut_attacks():
    first = ArgumentationTheory(
        KnowledgeBase(axioms={"x"}),
        [DefeasibleRule("r1", ["x"], "b")],
    )
    second = ArgumentationTheory(
        KnowledgeBase(axioms={"p", "q"}),
        [
            DefeasibleRule("r2", ["p"], "a"),
            DefeasibleRule("r3", ["q"], "n_r2"),
        ],
        contrariness=Contrariness([("r2", "n_r2")]),
    )
    assert any(attack.kind == "undercut" for attack in second.attacks())
    merged = merge_theories(first, second)
    assert {"r2", "r3"} <= {rule.name for rule in merged.rules}
    assert any(attack.kind == "undercut" for attack in merged.attacks())


def test_merge_renames_first_rule_colliding_with_second_literal():
    first = ArgumentationTheory(
        KnowledgeBase(axioms={"a"}),
        [DefeasibleRule("p", ["a"], "b")],
    )
    second = ArgumentationTheory(
        KnowledgeBase(premises={"p"}),
        [DefeasibleRule("r2", ["p"], "c")],
    )
    merged = merge_theories(first, second)
    assert "p" not in {rule.name for rule in merged.rules}
    conclusions = {str(argument.conclusion) for argument in merged.build_arguments()}
    assert {"b", "c"} <= conclusions


def test_merge_preserves_input_metadata():
    first = ArgumentationTheory(
        KnowledgeBase(axioms={"a"}),
        [DefeasibleRule("r1", ["a"], "b")],
        metadata={"source": "first"},
    )
    second = ArgumentationTheory(
        KnowledgeBase(axioms={"c"}),
        [DefeasibleRule("r2", ["c"], "d")],
        metadata={"source": "second"},
    )
    merged = merge_theories(first, second)
    assert merged.metadata["first_metadata"]["source"] == "first"
    assert merged.metadata["second_metadata"]["source"] == "second"


# --- literal encoding -------------------------------------------------------
def test_canonical_value_distinguishes_list_and_tuple():
    assert _canonical_value((1, 2)) != _canonical_value([1, 2])


def test_intervention_contexts_distinguish_list_and_tuple():
    model = CausalModel(
        [
            Variable("x", ((1, 2), [1, 2]), exogenous=True),
            Variable("v", (0, 1)),
        ],
        [StructuralEquation("v", (), expression="1")],
    )
    first = claims_from_model(
        model, {"x": (1, 2)}, variables=["v"], interventions={"x": (1, 2)}
    )
    second = claims_from_model(
        model, {"x": [1, 2]}, variables=["v"], interventions={"x": [1, 2]}
    )
    literals = {
        claim.literal for claim in first if claim.kind == "intervention"
    } | {
        claim.literal for claim in second if claim.kind == "intervention"
    }
    assert len(literals) == 2


def test_causal_literal_field_separators_are_injective():
    assert causal_literal("observed", "F:1", 1) != causal_literal(
        "observed:F", "1", 1
    )


def test_claim_ids_distinguish_value_types():
    model = CausalModel(
        [
            Variable("U", (0, 1), exogenous=True),
            Variable("V", (1, "1")),
        ],
        [StructuralEquation("V", ("U",), expression="'1' if U == 0 else 1")],
    )
    first = claims_from_model(model, {"U": 0}, variables=["V"])
    second = claims_from_model(model, {"U": 1}, variables=["V"])
    first_id = next(c.claim_id for c in first if c.kind == "observed")
    second_id = next(c.claim_id for c in second if c.kind == "observed")
    assert first_id != second_id


# --- causal certificates ----------------------------------------------------
def test_cause_certificate_rejects_self_cause_when_excluded():
    model = forest_fire_model()
    certificate = build_cause_certificate(
        model, {"L": 1, "M": 1}, "F", 1, ["F"], [0]
    )
    result = verify_cause_certificate(model, certificate)
    assert result["verified"] is False
    assert result["checks"]["self_cause_rejected"] is False


def test_responsibility_certificate_rejects_cause_not_containing_variable():
    model = forest_fire_model()
    causes = actual_causes(model, {"L": 1, "M": 1}, "F", 1).causes
    cause_l = next(c for c in causes if c.variables == ("L",))
    # A malicious certificate claims responsibility for F but supplies a cause
    # certificate for L only.
    cause_certificate = build_cause_certificate(
        model,
        {"L": 1, "M": 1},
        "F",
        1,
        cause_l.variables,
        cause_l.alternative_values,
        cause_l.witness_variables,
        cause_l.witness_values,
    )
    certificate = {
        "kind": "causal_responsibility",
        "model_hash": model.hash(),
        "exogenous": {"L": 1, "M": 1},
        "outcome_variable": "F",
        "outcome_value": 1,
        "variable": "F",
        "responsibility": 0.5,
        "cause_certificates": [cause_certificate],
    }
    result = verify_responsibility_certificate(model, certificate)
    assert result["verified"] is False


def test_causes_complete_defaults_none_outcome():
    model = forest_fire_model()
    claimed = [
        cause.as_dict()
        for cause in actual_causes(model, {"L": 1, "M": 1}, "F", 1).causes
    ]
    result = verify_causes_complete(
        model, {"L": 1, "M": 1}, "F", None, claimed
    )
    assert result["verified"] is True
    assert result["proves"]["completeness"] is True


def test_intervention_certificate_rejects_unknown_query():
    model = forest_fire_model()
    certificate = build_intervention_certificate(
        model, {"L": 1, "M": 1}, {"L": 0}, "F"
    )
    certificate["query"] = "Z"
    certificate["value"] = None
    assert verify_intervention_certificate(model, certificate)["verified"] is False
    with pytest.raises(CausalModelError):
        build_intervention_certificate(model, {"L": 1, "M": 1}, {"L": 0}, "Z")


def test_counterfactual_certificate_rejects_unknown_query():
    model = forest_fire_model()
    certificate = build_counterfactual_certificate(
        model, {"L": 1, "M": 1, "F": 1}, {"L": 0}, "F"
    )
    certificate["query"] = "Z"
    assert (
        verify_counterfactual_certificate(model, certificate)["verified"] is False
    )
    with pytest.raises(CausalModelError):
        build_counterfactual_certificate(
            model, {"L": 1, "M": 1, "F": 1}, {"L": 0}, "Z"
        )


def test_blame_certificate_rejects_unknown_variable():
    model = forest_fire_model()
    prior = [({"L": 1, "M": 1}, 1.0)]
    certificate = build_blame_certificate(model, prior, "F", 1, "L")
    certificate["variable"] = "Z"
    certificate["blame"] = 0.0
    assert verify_blame_certificate(model, certificate)["verified"] is False
    with pytest.raises(CausalModelError):
        build_blame_certificate(model, prior, "F", 1, "Z")


def test_cause_certificate_aligns_unsorted_inputs():
    model = forest_fire_model()
    # Cause variables are given unsorted; the alternative values are aligned
    # with the input order.  The builder must sort variables and values
    # together.
    certificate = build_cause_certificate(
        model,
        {"L": 1, "M": 1},
        "F",
        1,
        ["M", "L"],
        [0, 1],
    )
    assert certificate["cause"]["variables"] == ["L", "M"]
    assert certificate["alternative_values"] == [1, 0]


def test_certificates_work_with_function_equations():
    model = CausalModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1)),
        ],
        [
            StructuralEquation(
                "B", ("A",), function=lambda environment: environment["A"]
            )
        ],
    )
    cause = actual_causes(model, {"A": 1}, "B", 1).causes[0]
    certificate = build_cause_certificate(
        model,
        {"A": 1},
        "B",
        1,
        cause.variables,
        cause.alternative_values,
        cause.witness_variables,
        cause.witness_values,
    )
    assert certificate["model_hash"].startswith("MF")
    assert verify_cause_certificate(model, certificate)["verified"] is True


# --- ASPIC certificates -----------------------------------------------------
def test_argument_certificate_rejects_wrong_top_rule():
    theory = build_theory()
    argument = next(
        a for a in theory.build_arguments() if a.top_rule is not None
    )
    certificate = build_argument_certificate(argument)
    certificate["top_rule"]["name"] = "bogus"
    assert verify_argument_certificate(theory, certificate)["verified"] is False


def test_defeat_certificate_rejects_rebut_mismatch():
    theory = build_theory()
    certificate = build_defeat_certificate(theory, theory.defeats()[0])
    certificate["attack"]["rebut"] = "unrestricted"
    assert verify_defeat_certificate(theory, certificate)["verified"] is False


def test_credulous_acceptance_requires_extension_witness():
    theory = build_theory()
    certificate = build_acceptance_certificate(
        theory, "a", "preferred", mode="credulous"
    )
    assert certificate["accepted"] is True
    certificate["extensions"] = []
    assert verify_acceptance_certificate(theory, certificate)["verified"] is False


# --- temporal ---------------------------------------------------------------
def test_check_monotone_requires_total_order():
    model = CyclicModel(
        [Variable("X", (frozenset({1}), frozenset({2})))],
        [StructuralEquation("X", ("X",), expression="X")],
    )
    with pytest.raises(CyclicModelError, match="totally ordered"):
        model.check_monotone({})
    with pytest.raises(CyclicModelError, match="totally ordered"):
        model.evaluate({}, policy="least_fixed_point", require_monotone=True)


def test_require_monotone_raises_before_iteration():
    model = CyclicModel(
        [Variable("X", (0, 1))],
        [StructuralEquation("X", ("X",), expression="1 - X")],
    )
    with pytest.raises(CyclicModelError, match="monotone"):
        model.evaluate({}, policy="least_fixed_point", require_monotone=True)


# --- abduction --------------------------------------------------------------
def test_abduction_propagates_model_errors():
    model = CausalModel(
        [
            Variable("A", (0, 1), exogenous=True),
            Variable("B", (0, 1)),
            Variable("C", (0, 1)),
        ],
        [
            StructuralEquation("B", ("A",), expression="A"),
            StructuralEquation(
                "C", (), function=lambda environment: environment["A"]
            ),
        ],
    )
    with pytest.raises(CausalModelError, match="undeclared"):
        model.abduct({})
