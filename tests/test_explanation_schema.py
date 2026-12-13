"""Tests for the unified, versioned explanation schema (Phase V §4)."""

from __future__ import annotations

import json

import pytest

from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.decision import CandidateAction, DecisionEngine
from jiminy.engine import Jiminy
from jiminy.explanation import (
    SCHEMA_VERSION,
    Explanation,
    ExplanationSchemaError,
    ExplanationType,
    build_accountability_explanation,
    build_argumentative_explanation,
    build_causal_explanation,
    build_contrastive_explanation,
    build_counterfactual_explanation,
    build_decision_explanation,
    build_logical_explanation,
    build_normative_explanation,
    migrate_legacy_explanation,
    render_markdown,
    render_text,
    verify_explanation_record,
)
from jiminy.norms import Norm


def demo_model():
    return CausalModel(
        [
            Variable("a", (0, 1), exogenous=True),
            Variable("b", (0, 1), exogenous=True),
            Variable("c", (0, 1), exogenous=False),
        ],
        [StructuralEquation("c", ("a", "b"), expression="a and b")],
        name="demo",
    )


def demo_jiminy():
    return Jiminy(
        [Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop")],
        {"brake=1": {"brake=0"}, "brake=0": {"brake=1"}},
        {},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities={"Safety": 5},
        meta_priorities=[],
    )


def test_schema_version_is_stable():
    assert SCHEMA_VERSION == "1.0"


def test_causal_explanation_builder_populates_typed_payload():
    model = demo_model()
    explanation = build_causal_explanation(
        model,
        {"a": 1, "b": 1},
        "c",
        1,
        question="Why did c=1?",
    )
    assert explanation.explanation_type is ExplanationType.CAUSAL
    assert explanation.schema_version == SCHEMA_VERSION
    assert explanation.question == "Why did c=1?"
    assert explanation.answer
    assert explanation.reasoning_engine == "causal"
    assert explanation.formal_semantics.startswith("finite deterministic")
    assert explanation.provenance["model_hash"] == model.hash()
    assert explanation.payload["outcome_variable"] == "c"
    assert explanation.payload["outcome_value"] == 1
    assert explanation.payload["causes"]
    assert explanation.verification_status in {"VERIFIED", "UNVERIFIED", "FAILED"}
    assert explanation.explanation_id


def test_explanation_id_is_deterministic():
    model = demo_model()
    first = build_causal_explanation(model, {"a": 1, "b": 1}, "c", 1)
    second = build_causal_explanation(model, {"a": 1, "b": 1}, "c", 1)
    assert first.explanation_id == second.explanation_id


def test_json_round_trip_preserves_everything():
    model = demo_model()
    explanation = build_causal_explanation(model, {"a": 1, "b": 1}, "c", 1)
    encoded = explanation.to_json()
    decoded = Explanation.from_json(encoded)
    assert decoded == explanation
    # The JSON must be plain and re-serialisable.
    assert json.loads(encoded)["schema_version"] == SCHEMA_VERSION


def test_to_dict_is_json_safe():
    explanation = build_logical_explanation(
        question="Why?",
        answer="because",
        context={"w1": "fact"},
        conclusions=["d1"],
    )
    json.dumps(explanation.to_dict())


def test_validation_rejects_unsupported_schema_version():
    explanation = build_logical_explanation(
        question="Why?", answer="because", context={}, conclusions=[]
    )
    data = explanation.to_dict()
    data["schema_version"] = "9.9"
    with pytest.raises(ExplanationSchemaError):
        Explanation.from_dict(data)


def test_validation_rejects_missing_required_fields():
    with pytest.raises(ExplanationSchemaError):
        Explanation.from_dict({"schema_version": SCHEMA_VERSION})
    explanation = build_logical_explanation(
        question="Why?", answer="because", context={}, conclusions=[]
    )
    explanation.answer = ""
    with pytest.raises(ExplanationSchemaError):
        explanation.validate()


def test_all_eight_explanation_types_are_constructible():
    model = demo_model()
    causal = build_causal_explanation(model, {"a": 1, "b": 1}, "c", 1)
    counterfactual = build_counterfactual_explanation(
        model,
        observations={"a": 1, "b": 1, "c": 1},
        interventions={"a": 0},
        query="c",
        values=[0],
        unique=True,
    )
    logical = build_logical_explanation(
        question="Q", answer="A", context={"w1": "f"}, conclusions=["d1"]
    )
    normative = build_normative_explanation(
        question="Which norms?",
        answer="n_stop applies",
        applicable_norms=[
            {"norm_id": "n_stop", "stakeholder": "Safety", "tau": "r", "head": "brake=1"}
        ],
        obligations=["brake=1"],
        context={"danger=1": True},
    )
    argumentative = build_argumentative_explanation(
        question="Why accepted?",
        answer="accepted",
        conclusion="d1",
        arguments=[{"id": "A1", "conclusion": "d1"}],
        attacks=[{"id": "at1", "attacker": "A2", "target": "A1", "kind": "rebut"}],
        defeats=[{"id": "df1", "attacker": "A2", "target": "A1"}],
        acceptance={"semantics": "grounded", "accepted": ["A1"]},
    )
    jim = demo_jiminy()
    engine = DecisionEngine(
        jim,
        model,
        {"a": 1, "b": 1},
        stakeholder_authority={"Safety": 5},
    )
    decision = engine.decide(
        [
            CandidateAction("stop", {"c": 1}),
            CandidateAction("go", {"c": 0}),
        ],
        policy="lexicographic",
    )
    decision_exp = build_decision_explanation(decision)
    contrastive = build_contrastive_explanation(
        question="Why stop?",
        answer="stop is selected",
        chosen="stop",
        alternatives=["go"],
        criteria={"stop": {"violations": 0}},
        pareto_frontier=["stop"],
    )
    accountability = build_accountability_explanation(
        {"decision_id": "d1", "action": {"c": 1}},
        verification={"all_verified": True},
    )
    kinds = {
        causal.explanation_type,
        counterfactual.explanation_type,
        logical.explanation_type,
        normative.explanation_type,
        argumentative.explanation_type,
        decision_exp.explanation_type,
        contrastive.explanation_type,
        accountability.explanation_type,
    }
    assert kinds == set(ExplanationType)


def test_decision_explanation_payload_matches_decision():
    model = demo_model()
    jim = demo_jiminy()
    engine = DecisionEngine(
        jim, model, {"a": 1, "b": 1}, stakeholder_authority={"Safety": 5}
    )
    decision = engine.decide(
        [CandidateAction("stop", {"c": 1}), CandidateAction("go", {"c": 0})],
        policy="lexicographic",
    )
    explanation = build_decision_explanation(decision)
    assert explanation.payload["policy"] == decision.policy
    assert explanation.payload["selected"] == decision.selected.action_id
    assert explanation.payload["pareto_frontier"] == decision.pareto_frontier
    assert explanation.conclusions == [decision.selected.action_id]


def test_argumentative_explanation_preserves_attack_and_defeat_separately():
    explanation = build_argumentative_explanation(
        question="Q",
        answer="A",
        conclusion="d1",
        arguments=[],
        attacks=[{"id": "at1", "attacker": "A2", "target": "A1", "kind": "rebut"}],
        defeats=[],
        acceptance={},
    )
    assert len(explanation.attacking_arguments) == 1
    assert explanation.defeats == []
    assert explanation.payload["attacks"]


def test_migration_from_legacy_causal_explanation():
    model = demo_model()
    legacy = {
        "model_hash": model.hash(),
        "graph": [["a", "c"]],
        "exogenous": {"a": 1, "b": 1},
        "outcome_variable": "c",
        "outcome_value": 1,
        "causes": [],
        "responsibility": {"a": 1.0},
        "minimal_explanations": [],
    }
    migrated = migrate_legacy_explanation(legacy, kind="causal")
    assert migrated.explanation_type is ExplanationType.CAUSAL
    assert migrated.schema_version == SCHEMA_VERSION
    assert migrated.payload["outcome_variable"] == "c"
    assert migrated.provenance["model_hash"] == model.hash()


def test_migration_from_legacy_contrastive_explanation():
    legacy = {
        "kind": "contrastive",
        "reason": "selected by explicit decision policy",
        "selected": "stop",
        "criteria": [],
        "pareto_frontier": ["stop"],
        "unresolved": [],
        "assumptions": ["model-relative"],
    }
    migrated = migrate_legacy_explanation(legacy)
    assert migrated.explanation_type is ExplanationType.CONTRASTIVE
    assert migrated.payload["selected"] == "stop"


def test_verification_accepts_consistent_record_and_rejects_tampering():
    model = demo_model()
    explanation = build_causal_explanation(model, {"a": 1, "b": 1}, "c", 1)
    ok = verify_explanation_record(explanation, model=model)
    assert ok["valid"] is True
    assert ok["status"] == "VERIFIED"

    tampered = Explanation.from_dict(explanation.to_dict())
    tampered.answer = "a fabricated answer"
    bad = verify_explanation_record(tampered, model=model)
    assert bad["valid"] is False


def test_rendering_is_human_readable_and_mentions_question_and_answer():
    explanation = build_logical_explanation(
        question="Why is d1 true?",
        answer="Because w1 holds.",
        context={"w1": "fact"},
        conclusions=["d1"],
        evidence=[{"kind": "fact", "value": "w1"}],
    )
    markdown = render_markdown(explanation)
    text = render_text(explanation)
    assert "Why is d1 true?" in markdown
    assert "Because w1 holds." in markdown
    assert "Why is d1 true?" in text
    assert "logical" in markdown


def test_limitations_and_completeness_are_recorded():
    explanation = build_causal_explanation(demo_model(), {"a": 1, "b": 1}, "c", 1)
    assert explanation.limitations
    assert explanation.completeness_status in {"COMPLETE", "PARTIAL", "UNKNOWN"}
