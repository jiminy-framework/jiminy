"""Phase VI regression tests for the Phase V consolidation audit.

These tests cover the gaps identified in the Phase VI audit:

- built-in ASPIC+ semantic verification wiring (no external callback required);
- verification status propagation onto the explanation record;
- explanation completeness indicators;
- counterfactual semantic verification against the causal model;
- scenario reports verifying every explanation and exporting all twelve views.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

from jiminy.aspic import (
    ArgumentationTheory,
    Contrariness,
    DefeasibleRule,
    KnowledgeBase,
    theory_hash,
)
from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.explanation import (
    apply_verification,
    assess_completeness,
    build_argumentative_explanation,
    build_causal_explanation,
    build_counterfactual_explanation,
    verify_explanation_record,
)
from jiminy.scenario import generate_scenario_report
from jiminy.visualization import views
from jiminy.visualization.graph import EdgeType, NodeStatus

SCENARIO_DIR = Path(__file__).resolve().parent.parent / "scenarios" / "phase_v"

EXPECTED_VIEWS = {
    "normative_reasoning",
    "stakeholder_preference",
    "aspic_argument_construction",
    "attack_graph",
    "defeat_graph",
    "argument_acceptance",
    "structural_causal",
    "decision_justification",
    "intervention",
    "counterfactual_comparison",
    "accountability_provenance",
    "integrated_explanation",
}


def test_core_engine_does_not_import_optional_matplotlib():
    """The core reasoning engine must import with only the declared dependency."""
    source = (
        Path(__file__).resolve().parent.parent / "jiminy" / "engine.py"
    ).read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.append(node.module or "")
    assert not any(name.startswith("matplotlib") for name in imported)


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


def demo_theory():
    return ArgumentationTheory(
        KnowledgeBase(axioms={"p"}),
        [
            DefeasibleRule("r1", ["p"], "q"),
            DefeasibleRule("r2", ["p"], "-q"),
        ],
        contrariness=Contrariness([("q", "-q"), ("-q", "q")]),
    )


def argumentative_record(theory):
    arguments = theory.build_arguments()
    attacks = theory.attacks(arguments)
    defeats = theory.defeats(arguments, attacks=attacks)
    acceptance = theory.acceptance(
        "grounded", arguments=arguments, defeats=defeats, backend="reference"
    )
    conclusion = sorted(str(argument.conclusion) for argument in arguments)[0]
    return build_argumentative_explanation(
        question="Which arguments support the conclusion?",
        answer="The theory is exposed with attacks and defeats kept separate.",
        conclusion=conclusion,
        arguments=[
            {"id": argument.id, "conclusion": str(argument.conclusion)}
            for argument in arguments
        ],
        attacks=[
            {
                "id": attack.id,
                "attacker": attack.attacker.id,
                "target": attack.target.id,
                "kind": attack.kind,
            }
            for attack in attacks
        ],
        defeats=[
            {
                "id": defeat.id,
                "attacker": defeat.attack.attacker.id,
                "target": defeat.attack.target.id,
                "reason": defeat.reason,
            }
            for defeat in defeats
        ],
        acceptance={
            "semantics": "grounded",
            "extensions": [
                sorted(argument.id for argument in extension)
                for extension in acceptance.extensions
            ],
            "skeptical_conclusions": sorted(
                str(conclusion) for conclusion in acceptance.skeptical_conclusions
            ),
        },
        semantics="grounded",
        provenance={"theory_hash": theory_hash(theory)},
    )


def test_argumentative_record_verified_with_theory_without_callback():
    theory = demo_theory()
    explanation = argumentative_record(theory)
    report = verify_explanation_record(explanation, theory=theory)
    assert report["valid"] is True
    assert report["status"] == "VERIFIED"
    assert report["checks"]["argumentative_semantics"] is True


def test_argumentative_record_detects_tampered_attack():
    theory = demo_theory()
    explanation = argumentative_record(theory)
    explanation.payload["attacks"][0]["target"] = "not-an-argument"
    explanation.attacking_arguments[0]["target"] = "not-an-argument"
    report = verify_explanation_record(explanation, theory=theory)
    assert report["valid"] is False
    assert report["status"] == "FAILED"


def test_argumentative_record_detects_wrong_theory_hash():
    theory = demo_theory()
    explanation = argumentative_record(theory)
    explanation.provenance["theory_hash"] = "Tdeadbeef"
    report = verify_explanation_record(explanation, theory=theory)
    assert report["valid"] is False


def test_verification_status_propagation():
    theory = demo_theory()
    explanation = argumentative_record(theory)
    assert explanation.verification_status == "UNVERIFIED"
    report = verify_explanation_record(explanation, theory=theory)
    apply_verification(explanation, report)
    assert explanation.verification_status == report["status"]
    assert explanation.verification_status == "VERIFIED"


def test_completeness_assessment_is_explicit():
    model = demo_model()
    explanation = build_causal_explanation(model, {"a": 1, "b": 1}, "c", 1)
    report = assess_completeness(explanation, model=model)
    assert report["completeness_status"] in {"COMPLETE", "PARTIAL", "UNKNOWN"}
    assert report["method"]
    apply_verification(explanation, report)
    assert explanation.completeness_status == report["completeness_status"]


def test_counterfactual_record_verified_against_model():
    model = demo_model()
    explanation = build_counterfactual_explanation(
        model,
        observations={"a": 1, "b": 1, "c": 1},
        interventions={"a": 0},
        query="c",
    )
    report = verify_explanation_record(explanation, model=model)
    assert report["valid"] is True
    assert report["status"] == "VERIFIED"
    assert report["checks"]["counterfactual_semantics"] is True


def test_counterfactual_record_detects_wrong_values():
    model = demo_model()
    explanation = build_counterfactual_explanation(
        model,
        observations={"a": 1, "b": 1, "c": 1},
        interventions={"a": 0},
        query="c",
        values=[1],
        unique=True,
    )
    report = verify_explanation_record(explanation, model=model)
    assert report["valid"] is False


def test_visualization_distinguishes_revived_undecided_and_rejected():
    record = {
        "arguments": [
            {"id": "A", "conclusion": "q"},
            {"id": "B", "conclusion": "-q"},
            {"id": "C", "conclusion": "r"},
        ],
        "attacks": [],
        "defeats": [],
        "acceptance": {"extensions": [["A"], ["B"]]},
    }
    graph = views.aspic_record_graph(record)
    statuses = {node.node_id: node.status for node in graph.nodes}
    assert statuses["aspic:arg:A"] is NodeStatus.UNDECIDED
    assert statuses["aspic:arg:B"] is NodeStatus.UNDECIDED
    assert statuses["aspic:arg:C"] is NodeStatus.REJECTED


def test_intervention_graph_direction_and_verification_status():
    model = demo_model()
    graph = views.intervention_graph(model, {"a": 1}, query="c")
    intervention_edges = [
        (edge.source, edge.target)
        for edge in graph.edges
        if edge.edge_type is EdgeType.INTERVENTION
    ]
    assert ("action:intervention", "a") in intervention_edges
    assert ("action:intervention", "outcome:c") in intervention_edges
    causal_edges = [
        (edge.source, edge.target)
        for edge in graph.edges
        if edge.edge_type is EdgeType.CAUSAL_DEPENDENCY
    ]
    assert set(causal_edges) == {("a", "c"), ("b", "c")}


def test_cli_explain_includes_accountability_and_propagated_status(tmp_path):
    from cli.main import EXIT_OK, main

    output = tmp_path / "explanations.json"
    code = main(
        [
            "explain",
            str(SCENARIO_DIR / "obstacle_avoidance.yaml"),
            "--output",
            str(output),
        ]
    )
    assert code == EXIT_OK
    data = json.loads(output.read_text())
    explanations = data["explanations"]
    assert "accountability" in explanations
    assert explanations["causal"]["verification_status"] == "VERIFIED"
    assert explanations["argumentative"]["verification_status"] == "VERIFIED"


def test_scenario_report_verifies_all_explanations_and_exports_twelve_views(tmp_path):
    result = generate_scenario_report(
        SCENARIO_DIR / "obstacle_avoidance.yaml", tmp_path
    )
    assert set(result["graph_views"]) == EXPECTED_VIEWS

    verification = json.loads(Path(result["verification"]).read_text())
    assert verification["causal_explanation"]["valid"] is True
    assert verification["argumentative_explanation"]["valid"] is True
    assert verification["counterfactual_explanation"]["valid"] is True
    assert verification["explanation_statuses"]["causal"] == "VERIFIED"
    assert verification["explanation_statuses"]["argumentative"] == "VERIFIED"

    explanations = json.loads(Path(result["explanations"]).read_text())
    assert explanations["argumentative"]["verification_status"] == "VERIFIED"
    assert explanations["causal"]["verification_status"] == "VERIFIED"

    certificates = json.loads(Path(result["certificates"]).read_text())
    assert certificates["aspic"]["arguments"]
    assert certificates["aspic"]["attacks"]
    assert certificates["aspic"]["defeats"]
