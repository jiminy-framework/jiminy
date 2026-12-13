"""Phase VI-B expanded certificate-robustness regressions."""

from __future__ import annotations

from jiminy.aspic.certificates import (
    build_acceptance_certificate,
    build_attack_certificate,
    build_extension_certificate,
    verify_acceptance_certificate,
    verify_attack_certificate,
    verify_extension_certificate,
)
from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase
from jiminy.aspic.theory import ArgumentationTheory
from jiminy.causal.causes import actual_causes
from jiminy.causal.certificates import (
    build_cause_certificate,
    build_counterfactual_certificate,
    build_intervention_certificate,
    build_responsibility_certificate,
    verify_cause_certificate,
    verify_counterfactual_certificate,
    verify_intervention_certificate,
    verify_responsibility_certificate,
)
from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.decision import CandidateAction, DecisionEngine
from jiminy.engine import Jiminy
from jiminy.explanation import (
    answer_hash,
    build_causal_explanation,
    build_decision_explanation,
    verify_explanation_record,
)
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


def cause_certificate(model):
    causes = actual_causes(model, {"L": 1, "M": 1}, "F", 1).causes
    cause = next(c for c in causes if c.variables == ("L",))
    return build_cause_certificate(
        model,
        {"L": 1, "M": 1},
        "F",
        1,
        cause.variables,
        cause.alternative_values,
        cause.witness_variables,
        cause.witness_values,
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


def test_cause_certificate_rejects_removed_witness_evidence():
    model = forest_fire_model()
    certificate = cause_certificate(model)
    certificate["witness"] = {"variables": [], "values": []}
    result = verify_cause_certificate(model, certificate)
    assert result["verified"] is False


def test_cause_certificate_rejects_added_unsupported_evidence():
    model = forest_fire_model()
    certificate = cause_certificate(model)
    certificate["witness"]["variables"].append("Z")
    certificate["witness"]["values"].append(0)
    result = verify_cause_certificate(model, certificate)
    assert result["verified"] is False
    assert result["checks"]["well_formed"] is False


def test_cause_certificate_does_not_trust_minimality_claim():
    model = forest_fire_model()
    certificate = cause_certificate(model)
    certificate["proves"]["minimality"] = True
    certificate["proves"]["completeness"] = True
    result = verify_cause_certificate(model, certificate)
    assert result["verified"] is True
    assert result["proves"]["minimality"] is False
    assert result["proves"]["completeness"] is False


def test_cause_certificate_rejects_wrong_model_fingerprint():
    model = forest_fire_model()
    certificate = cause_certificate(model)
    certificate["model_hash"] = "Mdeadbeef"
    assert verify_cause_certificate(model, certificate)["verified"] is False


def test_intervention_certificate_rejects_wrong_intervention_values():
    model = forest_fire_model()
    certificate = build_intervention_certificate(
        model, {"L": 1, "M": 1}, {"L": 0}, "F"
    )
    certificate["interventions"] = {"L": 0, "M": 0}
    result = verify_intervention_certificate(model, certificate)
    assert result["verified"] is False
    assert result["actual"] == 0


def test_counterfactual_certificate_rejects_wrong_context_and_uniqueness():
    model = forest_fire_model()
    certificate = build_counterfactual_certificate(
        model, {"L": 1, "M": 1, "F": 1}, {"L": 0}, "F"
    )
    certificate["interventions"] = {"L": 0, "M": 0}
    assert verify_counterfactual_certificate(model, certificate)["verified"] is False

    certificate = build_counterfactual_certificate(
        model, {"L": 1, "M": 1, "F": 1}, {"L": 0}, "F"
    )
    certificate["unique"] = False
    assert verify_counterfactual_certificate(model, certificate)["verified"] is False


def test_responsibility_certificate_does_not_trust_minimality_claim():
    model = forest_fire_model()
    causes = actual_causes(model, {"L": 1, "M": 1}, "F", 1).causes
    certificate = build_responsibility_certificate(
        model, {"L": 1, "M": 1}, "F", 1, "L", causes
    )
    certificate["proves"]["minimality"] = True
    result = verify_responsibility_certificate(model, certificate)
    assert result["verified"] is True
    assert result["proves"]["minimality"] is False


def test_aspic_attack_certificate_rejects_wrong_attack_kind():
    theory = build_theory()
    attack = theory.attacks()[0]
    certificate = build_attack_certificate(theory, attack)
    certificate["attack_kind"] = "bogus"
    assert verify_attack_certificate(theory, certificate)["verified"] is False


def test_aspic_extension_certificate_rejects_wrong_extension_claim():
    theory = build_theory()
    extension = theory.preferred_extensions()[0]
    certificate = build_extension_certificate(theory, extension, "preferred")
    certificate["members"] = list(certificate["members"]) + ["not-an-argument"]
    assert verify_extension_certificate(theory, certificate)["verified"] is False


def test_aspic_acceptance_certificate_rejects_mode_tampering():
    theory = build_theory()
    certificate = build_acceptance_certificate(
        theory, "a", "preferred", mode="credulous"
    )
    certificate["mode"] = "skeptical"
    assert verify_acceptance_certificate(theory, certificate)["verified"] is False


def test_causal_explanation_semantic_tampering_survives_recomputed_hash():
    model = forest_fire_model()
    explanation = build_causal_explanation(model, {"L": 1, "M": 1}, "F", 1)
    explanation.payload["causes"] = []
    # A content hash recomputed after semantic tampering still matches the
    # (unchanged) answer, but the semantic verifier rejects the record.
    explanation.provenance["answer_hash"] = answer_hash(explanation.answer)
    report = verify_explanation_record(explanation, model=model)
    assert report["valid"] is False
    assert report["taxonomy"]["semantic_correctness"] == "FAIL"
    assert report["taxonomy"]["content_integrity"] == "PASS"


def test_decision_explanation_tampering_survives_recomputed_hash():
    model = forest_fire_model()
    jim = Jiminy(
        [Norm(["F=1"], "L=1", "r", "Safety", norm_id="n")],
        {},
        {},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities={"Safety": 1},
        meta_priorities=[],
    )
    engine = DecisionEngine(
        jim,
        model,
        {"L": 1, "M": 1},
        stakeholder_authority={"Safety": 1},
    )
    decision = engine.decide(
        [
            CandidateAction("keep", {"L": 1}),
            CandidateAction("off", {"L": 0}),
        ],
        policy="pareto_unique",
        outcome_variable="F",
        baseline_outcome=1,
    )
    explanation = build_decision_explanation(decision)
    explanation.payload["selected"] = "off"
    explanation.provenance["answer_hash"] = answer_hash(explanation.answer)
    report = verify_explanation_record(explanation)
    assert report["valid"] is False
    assert report["taxonomy"]["policy_conformance"] == "FAIL"
    assert report["taxonomy"]["content_integrity"] == "PASS"
