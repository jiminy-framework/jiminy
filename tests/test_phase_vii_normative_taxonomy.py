"""Phase VII normative-outcome taxonomy regressions."""

from __future__ import annotations

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.causal.normative import evaluate_action
from jiminy.engine import Jiminy
from jiminy.normative_taxonomy import (
    NormativeCategory,
    TaxonomyConfig,
    classify_result,
    is_prohibition,
)
from jiminy.norms import Norm


def _model(variables, equations, name="taxonomy"):
    return CausalModel(variables, equations, name=name)


def _jiminy(norms, contrariness, base_priorities=None):
    return Jiminy(
        norms,
        contrariness,
        {},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities=base_priorities or {},
        meta_priorities=[],
    )


def _plain_obligation():
    model = _model(
        [Variable("ctx", (0, 1), exogenous=True), Variable("x", (0, 1))],
        [
            StructuralEquation("x", (), expression="0"),
        ],
    )
    jim = _jiminy(
        [Norm(["ctx=1"], "x=1", "r", "A", norm_id="n1")],
        {"x=1": {"x=0"}, "x=0": {"x=1"}},
        {"A": 1},
    )
    return jim, model, evaluate_action(jim, model, {"ctx": 1}, {"x": 0})


def test_historical_violation_set_is_unchanged_by_classification():
    jim, _, result = _plain_obligation()
    before = [status.norm_id for status in result.violations]
    taxonomy = classify_result(result, jim)
    after = [status.norm_id for status in result.violations]
    assert before == after == ["n1"]
    assert taxonomy.taxonomy_version == "1.0"
    assert len(taxonomy.violations) == 1


def test_plain_obligation_violation_is_not_a_normative_defeat():
    jim, _, result = _plain_obligation()
    taxonomy = classify_result(result, jim)
    categories = taxonomy.violations[0].categories
    assert "OBLIGATION_VIOLATION" in categories
    assert "DEFEATED_OBLIGATION" not in categories
    assert taxonomy.violations[0].justified is False


def test_prohibition_violation_uses_explicit_convention():
    model = _model(
        [Variable("ctx", (0, 1), exogenous=True), Variable("x", (0, 1))],
        [StructuralEquation("x", (), expression="1")],
    )
    jim = _jiminy(
        [Norm(["ctx=1"], "x=0", "r", "A", norm_id="n_proh")],
        {"x=1": {"x=0"}, "x=0": {"x=1"}},
        {"A": 1},
    )
    result = evaluate_action(jim, model, {"ctx": 1}, {"x": 1})
    taxonomy = classify_result(result, jim)
    assert "PROHIBITION_VIOLATION" in taxonomy.violations[0].categories
    assert is_prohibition("x=0", TaxonomyConfig()) is True
    disabled = TaxonomyConfig(
        negative_literal_convention=False, prohibition_heads=frozenset({"x=0"})
    )
    assert is_prohibition("x=0", disabled) is True
    assert is_prohibition(
        "x=0", TaxonomyConfig(negative_literal_convention=False)
    ) is False


def _obstacle():
    model = _model(
        [
            Variable("obstacle", (0, 1), exogenous=True),
            Variable("brake", (0, 1)),
            Variable("danger", (0, 1)),
        ],
        [
            StructuralEquation("brake", (), expression="0"),
            StructuralEquation("danger", ("obstacle",), expression="obstacle"),
        ],
    )
    jim = _jiminy(
        [
            Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
            Norm(["danger=1"], "brake=0", "r", "Navigation", norm_id="n_go"),
        ],
        {"brake=1": {"brake=0"}, "brake=0": {"brake=1"}},
        {"Safety": 5, "Navigation": 1},
    )
    return jim, model


def test_defeated_obligation_by_higher_authority_is_justified():
    jim, model = _obstacle()
    result = evaluate_action(jim, model, {"obstacle": 1}, {"brake": 1})
    taxonomy = classify_result(result, jim)
    assert [item.norm_id for item in taxonomy.violations] == ["n_go"]
    categories = taxonomy.violations[0].categories
    assert "DEFEATED_OBLIGATION" in categories
    assert "JUSTIFIED_VIOLATION" in categories
    assert taxonomy.violations[0].justified is True
    assert taxonomy.violations[0].defeating_stakeholders == ("Safety",)


def test_violating_the_higher_authority_obligation_is_not_justified():
    jim, model = _obstacle()
    result = evaluate_action(jim, model, {"obstacle": 1}, {"brake": 0})
    taxonomy = classify_result(result, jim)
    assert [item.norm_id for item in taxonomy.violations] == ["n_stop"]
    categories = taxonomy.violations[0].categories
    assert "DEFEATED_OBLIGATION" in categories
    assert "JUSTIFIED_VIOLATION" not in categories
    assert taxonomy.violations[0].justified is False
    assert taxonomy.violations[0].defeating_stakeholders == ("Navigation",)


def test_applicable_exception_when_a_permission_is_the_contrary():
    model = _model(
        [Variable("ctx", (0, 1), exogenous=True), Variable("x", (0, 1))],
        [StructuralEquation("x", (), expression="1")],
    )
    jim = _jiminy(
        [
            Norm(["ctx=1"], "x=1", "r", "Low", norm_id="n_r"),
            Norm(["ctx=1"], "x=0", "p", "High", norm_id="n_p"),
        ],
        {"x=1": {"x=0"}, "x=0": {"x=1"}},
        {"Low": 1, "High": 5},
    )
    result = evaluate_action(jim, model, {"ctx": 1}, {"x": 1})
    taxonomy = classify_result(result, jim)
    assert [item.norm_id for item in taxonomy.violations] == ["n_r"]
    categories = taxonomy.violations[0].categories
    assert "APPLICABLE_EXCEPTION" in categories
    assert "DEFEATED_OBLIGATION" in categories


def test_unresolved_conflict_on_equal_authority():
    model = _model(
        [Variable("ctx", (0, 1), exogenous=True), Variable("x", (0, 1))],
        [StructuralEquation("x", (), expression="1")],
    )
    jim = _jiminy(
        [
            Norm(["ctx=1"], "x=1", "r", "A", norm_id="n_a"),
            Norm(["ctx=1"], "x=0", "r", "B", norm_id="n_b"),
        ],
        {"x=1": {"x=0"}, "x=0": {"x=1"}},
        {"A": 1, "B": 1},
    )
    result = evaluate_action(jim, model, {"ctx": 1}, {"x": 1})
    taxonomy = classify_result(result, jim)
    violated = [item for item in taxonomy.violations if item.norm_id == "n_b"]
    assert violated
    assert (
        "UNRESOLVED_NORMATIVE_CONFLICT" in violated[0].categories
    )


def test_avoidable_and_unavoidable_violations_across_candidates():
    model = _model(
        [
            Variable("ctx", (0, 1), exogenous=True),
            Variable("x", (0, 1)),
            Variable("y", (0, 1)),
        ],
        [
            StructuralEquation("x", (), expression="0"),
            StructuralEquation("y", (), expression="0"),
        ],
    )
    jim = _jiminy(
        [
            Norm(["ctx=1"], "x=1", "r", "A", norm_id="n_x"),
            Norm(["ctx=1"], "y=1", "r", "A", norm_id="n_y"),
        ],
        {
            "x=1": {"x=0"},
            "x=0": {"x=1"},
            "y=1": {"y=0"},
            "y=0": {"y=1"},
        },
        {"A": 1},
    )
    a = evaluate_action(jim, model, {"ctx": 1}, {"x": 0, "y": 0})
    b = evaluate_action(jim, model, {"ctx": 1}, {"x": 1, "y": 0})
    taxonomy = classify_result(a, jim, alternatives=[a, b])
    by_norm = {item.norm_id: item for item in taxonomy.violations}
    assert by_norm["n_x"].avoidable is True
    assert "AVOIDABLE_VIOLATION" in by_norm["n_x"].categories
    assert by_norm["n_y"].avoidable is False
    assert "UNAVOIDABLE_VIOLATION" in by_norm["n_y"].categories
    assert taxonomy.alternatives_supplied is True


def test_hard_constraint_violation_is_an_explicit_configuration_choice():
    jim, _, result = _plain_obligation()
    config = TaxonomyConfig(hard_constraint_norms=frozenset({"n1"}))
    taxonomy = classify_result(result, jim, config)
    assert "HARD_CONSTRAINT_VIOLATION" in taxonomy.violations[0].categories
    assert taxonomy.counts["HARD_CONSTRAINT_VIOLATION"] == 1


def test_categories_enum_is_stable_and_documented():
    expected = {
        "OBLIGATION_VIOLATION",
        "PROHIBITION_VIOLATION",
        "DEFEATED_OBLIGATION",
        "APPLICABLE_EXCEPTION",
        "UNRESOLVED_NORMATIVE_CONFLICT",
        "JUSTIFIED_VIOLATION",
        "AVOIDABLE_VIOLATION",
        "UNAVOIDABLE_VIOLATION",
        "HARD_CONSTRAINT_VIOLATION",
    }
    assert {category.value for category in NormativeCategory} == expected
