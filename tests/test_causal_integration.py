"""Integration tests: causal model ↔ ASPIC+ and JIMINY normative engine."""

from __future__ import annotations

from jiminy.aspic.integration import from_jiminy
from jiminy.aspic.language import DefeasibleRule, KnowledgeBase
from jiminy.aspic.preferences import PreferenceRelation
from jiminy.aspic.theory import ArgumentationTheory
from jiminy.causal.aspic_bridge import (
    claims_from_model,
    claims_to_aspic_theory,
    merge_theories,
)
from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.causal.normative import (
    AuditTrail,
    accountability_report,
    evaluate_actions,
    rank_actions,
)
from jiminy.engine import Jiminy
from jiminy.norms import Norm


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


def obstacle_model():
    return CausalModel(
        [
            Variable("obstacle", (0, 1), exogenous=True),
            Variable("moving", (0, 1), exogenous=True),
            Variable("danger", (0, 1)),
        ],
        [StructuralEquation("danger", ("obstacle",), expression="obstacle")],
        name="obstacle",
    )


def obstacle_jiminy():
    norms = [
        Norm(["danger=1"], "i_danger", "c", "Safety", norm_id="c1"),
        Norm(["i_danger"], "d_stop", "r", "Safety", norm_id="r1"),
        Norm(["moving=1"], "d_move", "r", "Navigation", norm_id="r2"),
    ]
    return Jiminy(
        norms,
        {"d_stop": {"d_move"}, "d_move": {"d_stop"}},
        {"d_stop": 10, "d_move": 1},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
    )


def test_causal_claims_to_aspic():
    model = forest_fire_model()
    claims = claims_from_model(
        model,
        {"L": 1, "M": 1},
        variables=["F"],
        interventions={"L": 0},
        observations={"L": 1, "M": 1, "F": 1},
        include_causes_for="F",
    )
    kinds = {claim.kind for claim in claims}
    assert {"observed", "intervention", "counterfactual", "cause"} <= kinds

    theory = claims_to_aspic_theory(claims)
    arguments = theory.build_arguments()
    conclusions = {str(a.conclusion) for a in arguments}
    for claim in claims:
        assert claim.literal in conclusions
    # Cause claims are complementary, not contrary.
    cause_literals = [c.literal for c in claims if c.kind == "cause"]
    for literal in cause_literals:
        assert not any(
            theory.contrariness.is_contrary(literal, other)
            for other in cause_literals
            if other != literal
        )
    # Observed/intervention/counterfactual claims can conflict when values
    # differ; here they agree (F=1), so there is no forced conflict.
    result = theory.acceptance("preferred")
    assert result.is_skeptically_accepted("causal:observed:F=1")


def test_alternative_intervention_claims_are_distinct_hypotheticals():
    model = obstacle_model()
    claims = []
    for intervention in ({"obstacle": 0}, {"obstacle": 1}):
        claims.extend(
            claims_from_model(
                model,
                {"obstacle": 1, "moving": 1},
                variables=["danger"],
                interventions=intervention,
            )
        )
    theory = claims_to_aspic_theory(claims)
    intervention_literals = sorted(
        {claim.literal for claim in claims if claim.kind == "intervention"}
    )
    assert len(intervention_literals) == 2
    for first in intervention_literals:
        for second in intervention_literals:
            if first != second:
                assert not theory.contrariness.is_contrary(first, second)
    conclusions = {str(arg.conclusion) for arg in theory.build_arguments()}
    for literal in intervention_literals:
        assert literal in conclusions


def test_causal_theory_merges_with_jiminy_theory():
    model = obstacle_model()
    jim = obstacle_jiminy()
    causal_theory = claims_to_aspic_theory(
        claims_from_model(model, {"obstacle": 1, "moving": 1}, variables=["danger"])
    )
    normative_theory = from_jiminy(jim, {"danger=1", "moving=1"})
    merged = merge_theories(normative_theory, causal_theory)
    conclusions = {str(a.conclusion) for a in merged.build_arguments()}
    assert "danger=1" in conclusions
    assert "causal:observed:danger=1" in conclusions
    assert "d_stop" in conclusions


def test_action_evaluation_and_ranking():
    model = obstacle_model()
    jim = obstacle_jiminy()
    results = evaluate_actions(
        jim,
        model,
        {"obstacle": 1, "moving": 1},
        [
            {"obstacle": 1},  # proceed with obstacle
            {"obstacle": 0},  # avoid
        ],
        context_variables=["danger", "moving"],
    )
    ranked = rank_actions(results)
    # The avoiding action has no violation and should rank first.
    assert ranked[0].action == {"obstacle": 0}
    assert not ranked[0].violations
    assert ranked[1].violations
    assert any(status.norm_id == "r1" for status in ranked[1].violations)


def test_audit_trail_serialization():
    model = obstacle_model()
    jim = obstacle_jiminy()
    results = evaluate_actions(
        jim, model, {"obstacle": 1, "moving": 1}, [{"obstacle": 0}]
    )
    trail = AuditTrail()
    record = trail.append_result(results[0])
    assert record["sequence"] == 1
    data = trail.to_dict()
    assert data["records"][0]["action"] == {"obstacle": 0}
    assert "model_hash" in data["records"][0]
    assert "timestamp_utc" in data["records"][0]
    assert "audit_trail" in trail.to_json()
    assert trail.verify_chain()["valid"] is True
    assert trail.reconstruct()[0]["action"] == {"obstacle": 0}

    # Tampering with a recorded entry breaks the hash chain.
    trail.records[0]["action"]["obstacle"] = 1
    assert trail.verify_chain()["valid"] is False


def test_merge_theories_remaps_second_rule_preferences():
    first = ArgumentationTheory(
        KnowledgeBase(axioms={"a", "c"}),
        [
            DefeasibleRule("r1", ["a"], "b"),
            DefeasibleRule("r2", ["c"], "d"),
        ],
        rule_preferences=PreferenceRelation([("r1", "r2")]),
    )
    second = ArgumentationTheory(
        KnowledgeBase(axioms={"e", "g"}),
        [
            DefeasibleRule("r1", ["e"], "f"),
            DefeasibleRule("r2", ["g"], "h"),
        ],
        rule_preferences=PreferenceRelation([("r1", "r2")]),
    )
    merged = merge_theories(first, second)
    names = {rule.name for rule in merged.rules}
    assert {"r1", "r2", "r1_1", "r2_1"} <= names
    pairs = set(merged.rule_preferences.pairs)
    assert ("r1", "r2") in pairs
    assert ("r1_1", "r2_1") in pairs
    assert all(a in names and b in names for a, b in pairs)


def test_accountability_report_with_prior_includes_blame():
    model = obstacle_model()
    jim = obstacle_jiminy()
    results = evaluate_actions(
        jim, model, {"obstacle": 1, "moving": 1}, [{"obstacle": 1}]
    )
    prior = [({"obstacle": 1, "moving": 1}, 1.0)]
    report = accountability_report(
        model,
        {"obstacle": 1, "moving": 1},
        "danger",
        1,
        results,
        prior=prior,
    )
    assert report["causal_blame"]["obstacle"] == 1.0
    assert report["blame_prior"][0]["probability"] == 1.0
    assert any("epistemic state" in assumption for assumption in report["assumptions"])


def test_accountability_report_separates_causal_and_normative():
    model = obstacle_model()
    jim = obstacle_jiminy()
    results = evaluate_actions(
        jim, model, {"obstacle": 1, "moving": 1}, [{"obstacle": 1}]
    )
    report = accountability_report(
        model,
        {"obstacle": 1, "moving": 1},
        "danger",
        1,
        results,
        stakeholder_authority={"Safety": 4, "Navigation": 2},
    )
    assert report["causal_responsibility"]["obstacle"] == 1.0
    assert report["ranked_actions"]
    assert report["stakeholders"] == ["Navigation", "Safety"]
    assert any("not moral" in assumption for assumption in report["assumptions"])
