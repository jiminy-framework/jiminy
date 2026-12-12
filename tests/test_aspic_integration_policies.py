"""Tests for explicit JIMINY-to-ASPIC+ mapping policies and diagnostics."""

from __future__ import annotations

import itertools

from jiminy.aspic.integration import conversion_diagnostics, from_jiminy
from jiminy.aspic.language import Literal
from jiminy.engine import Jiminy
from jiminy.norms import Norm


def make_engine(
    norms,
    contrariness=None,
    priorities=None,
    base_priorities=None,
    meta_priorities=None,
):
    return Jiminy(
        norms,
        contrariness or {},
        priorities or {},
        context_desc={"w1": "obstacle"},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities=base_priorities or {},
        meta_priorities=meta_priorities or [],
    )


def authority_only_engine():
    norms = [
        Norm(["w1"], "d1", "r", "A", norm_id="n1"),
        Norm(["w1"], "d2", "r", "B", norm_id="n2"),
    ]
    return make_engine(
        norms,
        contrariness={"d1": {"d2"}, "d2": {"d1"}},
        base_priorities={"A": 1, "B": 5},
    )


def test_auto_selects_stakeholder_authority():
    jim = authority_only_engine()
    theory = from_jiminy(jim, {"w1"})
    diagnostics = conversion_diagnostics(theory)
    assert diagnostics["effective_preference_mode"] == "stakeholder"
    assert ("n2", "n1") in theory.rule_preferences.pairs


def test_auto_selects_conclusion_priorities():
    norms = [
        Norm(["w1"], "d1", "r", "A", norm_id="n1"),
        Norm(["w1"], "d2", "r", "B", norm_id="n2"),
    ]
    jim = make_engine(
        norms,
        contrariness={"d1": {"d2"}, "d2": {"d1"}},
        priorities={"d1": 5, "d2": 1},
    )
    theory = from_jiminy(jim, {"w1"})
    diagnostics = conversion_diagnostics(theory)
    assert diagnostics["effective_preference_mode"] == "conclusion"
    assert ("n1", "n2") in theory.rule_preferences.pairs


def test_auto_reports_ambiguous_preferences():
    norms = [
        Norm(["w1"], "d1", "r", "A", norm_id="n1"),
        Norm(["w1"], "d2", "r", "B", norm_id="n2"),
    ]
    jim = make_engine(
        norms,
        contrariness={"d1": {"d2"}, "d2": {"d1"}},
        priorities={"d1": 5, "d2": 1},
        base_priorities={"A": 1, "B": 5},
    )
    theory = from_jiminy(jim, {"w1"})
    diagnostics = conversion_diagnostics(theory)
    assert diagnostics["effective_preference_mode"] == "combined"
    assert any("ambiguous" in w for w in diagnostics["warnings"])


def test_context_mode_premise():
    jim = authority_only_engine()
    theory = from_jiminy(jim, {"w1"}, context_mode="premise")
    assert theory.knowledge_base.axioms == frozenset()
    assert theory.knowledge_base.premises == {Literal("w1")}


def test_constitutive_mode_strict_and_defeasible():
    norms = [
        Norm(["w1"], "i1", "c", "A", norm_id="c1"),
        Norm(["i1"], "d1", "r", "A", norm_id="r1"),
    ]
    jim = make_engine(norms, contrariness={"d1": {"d2"}})
    strict_theory = from_jiminy(jim, {"w1"}, constitutive_mode="strict")
    by_name = {r.name: r for r in strict_theory.rules}
    assert by_name["c1"].is_strict
    assert by_name["r1"].is_defeasible

    legacy = from_jiminy(jim, {"w1"}, constitutive_mode="defeasible")
    assert all(r.is_defeasible for r in legacy.rules)


def test_single_step_chaining_drops_deep_regulative_norm():
    norms = [
        Norm(["w1"], "i1", "c", "A", norm_id="c1"),
        Norm(["i1"], "d1", "r", "A", norm_id="r1"),
        Norm(["d1"], "d2", "r", "A", norm_id="r2"),
    ]
    jim = make_engine(norms, contrariness={"d1": {"d2"}, "d2": {"d1"}})
    recursive = from_jiminy(jim, {"w1"}, chaining="recursive")
    single = from_jiminy(jim, {"w1"}, chaining="single_step")
    assert len(recursive.rules) == 3
    assert len(single.rules) == 2
    assert "r2" in conversion_diagnostics(single)["dropped_rules_single_step"]
    recursive_conclusions = {
        str(a.conclusion) for a in recursive.build_arguments()
    }
    single_conclusions = {str(a.conclusion) for a in single.build_arguments()}
    assert "d2" in recursive_conclusions
    assert "d2" not in single_conclusions


def test_contrariness_direction_matches_jiminy_attack():
    norms = [
        Norm(["w1"], "d1", "r", "A", norm_id="n1"),
        Norm(["w1"], "d2", "r", "B", norm_id="n2"),
    ]
    # JIMINY: d1 attacks d2, but not vice versa.
    jim = make_engine(norms, contrariness={"d1": {"d2"}})
    theory = from_jiminy(jim, {"w1"})
    # In ASPIC+ direction, d1 in \overline{d2}.
    assert theory.contrariness.is_contrary("d2", "d1")
    assert not theory.contrariness.is_contrary("d1", "d2")
    attacks = theory.attacks()
    assert any(
        str(x.attacker.conclusion) == "d1" and str(x.target.conclusion) == "d2"
        for x in attacks
    )
    assert not any(
        str(x.attacker.conclusion) == "d2" and str(x.target.conclusion) == "d1"
        for x in attacks
    )


def test_counterexample_conclusion_preferences_change_jiminy_outcome():
    jim = authority_only_engine()
    # Classical JIMINY outcome: B has higher authority, so d2 is selected.
    _, _, obligations = jim.compute_jiminy({"w1"})
    assert obligations == {"d2"}

    # Faithful authority mapping agrees.
    faithful = from_jiminy(jim, {"w1"}, preference_mode="stakeholder")
    assert faithful.acceptance("preferred").is_skeptically_accepted("d2")
    assert not faithful.acceptance("preferred").is_skeptically_accepted("d1")

    # Using conclusion priorities (empty here) discards authority and changes
    # the outcome: neither conclusion is skeptically accepted.
    divergent = from_jiminy(jim, {"w1"}, preference_mode="conclusion")
    result = divergent.acceptance("preferred")
    assert not result.is_skeptically_accepted("d2")
    assert not result.is_skeptically_accepted("d1")
    assert result.no_extensions is False


def _authority_engine(heads, authority_order, contrariness):
    norms = [
        Norm(
            ["w1"],
            head,
            "r",
            f"S{heads.index(head)}",
            norm_id=f"n{heads.index(head)}",
        )
        for head in heads
    ]
    base_priorities = {
        f"S{heads.index(head)}": len(heads) - authority_order.index(head)
        for head in heads
    }
    return make_engine(
        norms,
        contrariness=contrariness,
        base_priorities=base_priorities,
    )


def _corresponds(jim, heads):
    _, _, obligations = jim.compute_jiminy({"w1"})
    theory = from_jiminy(jim, {"w1"}, preference_mode="stakeholder")
    acceptance = theory.acceptance("preferred")
    skeptical = {
        head for head in heads if acceptance.is_skeptically_accepted(head)
    }
    return set(obligations), skeptical


def test_restricted_correspondence_without_attacks():
    # Restricted family: authority-only, no meta-priorities, no permissions,
    # no chaining, total authority order, no contrariances.  JIMINY's
    # obligations coincide with ASPIC+ skeptical acceptance of the heads.
    heads = ["d0", "d1", "d2"]
    for order in itertools.permutations(heads):
        jim = _authority_engine(
            heads, list(order), {head: set() for head in heads}
        )
        obligations, skeptical = _corresponds(jim, heads)
        assert obligations == skeptical == set(heads)


def test_restricted_correspondence_with_symmetric_attacks():
    # Restricted family: authority-only, total authority order and symmetric
    # contrariances (mutual attacks).  The higher-authority head of each
    # conflicting pair is the obligation and the skeptical conclusion.
    heads = ["d0", "d1", "d2"]
    pairs = list(itertools.combinations(heads, 2))
    for order in itertools.permutations(heads):
        for mask in range(1 << len(pairs)):
            contrariness = {head: set() for head in heads}
            for index, (a, b) in enumerate(pairs):
                if (mask >> index) & 1:
                    contrariness[a].add(b)
                    contrariness[b].add(a)
            jim = _authority_engine(heads, list(order), contrariness)
            obligations, skeptical = _corresponds(jim, heads)
            assert obligations == skeptical, (
                order,
                contrariness,
                obligations,
                skeptical,
            )


def test_conversion_diagnostics_are_explicit():
    jim = authority_only_engine()
    theory = from_jiminy(jim, {"w1"})
    diagnostics = conversion_diagnostics(theory)
    assert diagnostics["source"] == "jiminy"
    assert diagnostics["norm_count"] == 2
    assert diagnostics["rule_count"] == 2
    assert diagnostics["warnings"]
    assert diagnostics["assumptions"]
    assert diagnostics["unsupported_features"]
    assert theory.metadata["conversion"] == diagnostics
