"""Tests for the unified visualization engine (Phase V §5-§7)."""

from __future__ import annotations

import json
import shutil

import pytest

from jiminy.aspic import (
    ArgumentationTheory,
    DefeasibleRule,
    KnowledgeBase,
    Literal,
    PreferenceRelation,
    StrictRule,
)
from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.decision import CandidateAction, DecisionEngine
from jiminy.engine import Jiminy
from jiminy.norms import Norm
from jiminy.visualization import views
from jiminy.visualization.graph import (
    BackendUnavailable,
    EdgeType,
    GraphEdge,
    GraphNode,
    NodeStatus,
    NodeType,
    ReasoningGraph,
    render_graph,
)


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
        [
            Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
            Norm(["danger=1"], "brake=0", "r", "Navigation", norm_id="n_go"),
        ],
        {"brake=1": {"brake=0"}, "brake=0": {"brake=1"}},
        {},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities={"Safety": 5, "Navigation": 1},
        meta_priorities=[],
    )


def demo_theory():
    kb = KnowledgeBase(
        axioms=frozenset({Literal("w1"), Literal("w2")}),
        premises=frozenset({Literal("p1")}),
    )
    theory = ArgumentationTheory(
        kb,
        rules=[
            StrictRule("s1", ["w1"], "d1"),
            DefeasibleRule("r1", ["p1"], "d1"),
            DefeasibleRule("r2", ["w2"], "d2"),
        ],
        contrariness={
            Literal("d1"): {Literal("d2")},
            Literal("d2"): {Literal("d1")},
        },
        rule_preferences=PreferenceRelation(),
    )
    return theory


def build_sample_graph():
    graph = ReasoningGraph(graph_id="sample", view="test")
    graph.add_node(GraphNode("f1", NodeType.FACT, "danger=1", NodeStatus.VERIFIED))
    graph.add_node(GraphNode("a1", NodeType.ARGUMENT, "brake=1", NodeStatus.ACCEPTED))
    graph.add_node(GraphNode("a2", NodeType.ARGUMENT, "brake=0", NodeStatus.REJECTED))
    graph.add_edge(GraphEdge("f1", "a1", EdgeType.LOGICAL_DERIVATION))
    graph.add_edge(GraphEdge("a1", "a2", EdgeType.ATTACK))
    graph.add_edge(GraphEdge("a1", "a2", EdgeType.DEFEAT))
    return graph


def test_graph_identity_and_serialization_roundtrip():
    graph = build_sample_graph()
    data = graph.to_dict()
    decoded = ReasoningGraph.from_dict(data)
    assert decoded == graph
    assert json.loads(graph.to_json())["graph_id"] == "sample"
    assert len(decoded.nodes) == 3
    assert len(decoded.edges) == 3


def test_dot_escapes_special_characters():
    graph = ReasoningGraph(graph_id="escape", view="test")
    graph.add_node(
        GraphNode(
            "n1",
            NodeType.FACT,
            'quote " backslash \\ newline\nunicode \u00e9',
            NodeStatus.VERIFIED,
        )
    )
    dot = graph.to_dot()
    assert "\\\"" in dot
    assert "\\n" in dot
    assert "\n" not in dot.split("label=")[1].split('"')[1]
    assert graph.validate() == []


def test_deterministic_output():
    first = build_sample_graph()
    second = build_sample_graph()
    assert first.to_dot() == second.to_dot()
    assert first.to_json() == second.to_json()
    assert first.to_mermaid() == second.to_mermaid()


def test_legend_only_contains_used_elements():
    graph = ReasoningGraph(graph_id="legend", view="test")
    graph.add_node(GraphNode("f1", NodeType.FACT, "f1"))
    graph.add_node(GraphNode("a1", NodeType.ARGUMENT, "a1"))
    graph.add_edge(GraphEdge("f1", "a1", EdgeType.LOGICAL_DERIVATION))
    legend = graph.legend()
    node_types = {entry["element"] for entry in legend["nodes"]}
    edge_types = {entry["element"] for entry in legend["edges"]}
    assert node_types == {"fact", "argument"}
    assert edge_types == {"logical_derivation"}
    assert "obligation" not in node_types


def test_validation_reports_dangling_edges():
    graph = ReasoningGraph(graph_id="bad", view="test")
    graph.add_node(GraphNode("a", NodeType.FACT, "a"))
    graph.add_edge(GraphEdge("a", "missing", EdgeType.LOGICAL_DERIVATION))
    issues = graph.validate()
    assert issues
    assert "missing" in " ".join(issues)


def test_attack_and_defeat_are_distinct_in_graphs():
    theory = demo_theory()
    arguments = theory.build_arguments()
    attacks = theory.attacks(arguments)
    defeats = theory.defeats(arguments, attacks=attacks)
    attack_graph = views.attack_graph(theory, attacks=attacks, arguments=arguments)
    defeat_graph = views.defeat_graph(theory, defeats=defeats, arguments=arguments)
    assert all(edge.edge_type is EdgeType.ATTACK for edge in attack_graph.edges)
    assert all(edge.edge_type is EdgeType.DEFEAT for edge in defeat_graph.edges)
    assert len(attack_graph.edges) >= len(defeat_graph.edges)


def test_argument_acceptance_graph_marks_statuses():
    theory = demo_theory()
    arguments = theory.build_arguments()
    attacks = theory.attacks(arguments)
    defeats = theory.defeats(arguments, attacks=attacks)
    acceptance = theory.acceptance(
        "grounded", arguments=arguments, defeats=defeats, backend="reference"
    )
    graph = views.argument_acceptance_graph(
        theory, acceptance, arguments=arguments
    )
    statuses = {
        node.node_id: node.status
        for node in graph.nodes
        if node.node_type is NodeType.ARGUMENT
    }
    assert any(status is NodeStatus.ACCEPTED for status in statuses.values())
    assert any(
        status in {NodeStatus.REJECTED, NodeStatus.UNDECIDED}
        for status in statuses.values()
    )


def test_causal_graph_direction_matches_model():
    model = demo_model()
    graph = views.causal_graph(model)
    causal_edges = {
        (edge.source, edge.target)
        for edge in graph.edges
        if edge.edge_type is EdgeType.CAUSAL_DEPENDENCY
    }
    assert causal_edges == {("a", "c"), ("b", "c")}
    assert all(node.node_type is NodeType.CAUSAL_VARIABLE for node in graph.nodes)


def test_stakeholder_identity_is_preserved():
    jim = demo_jiminy()
    arguments = jim.generate_arguments(["danger=1"])
    graph = views.stakeholder_preference_graph(jim, arguments)
    stakeholder_labels = {
        node.label
        for node in graph.nodes
        if node.node_type is NodeType.STAKEHOLDER
    }
    assert stakeholder_labels == {"Safety", "Navigation"}
    authority = {
        node.label: node.attributes["authority"]
        for node in graph.nodes
        if node.node_type is NodeType.STAKEHOLDER
    }
    assert authority == {"Safety": 5, "Navigation": 1}
    ownership = [
        edge for edge in graph.edges if edge.edge_type is EdgeType.STAKEHOLDER_OWNERSHIP
    ]
    assert ownership


def test_stakeholder_graph_accepts_effective_authority():
    jim = demo_jiminy()
    arguments = jim.generate_arguments(["danger=1"])
    graph = views.stakeholder_preference_graph(
        jim, arguments, authority={"Safety": 10, "Navigation": 2}
    )
    authority = {
        node.label: node.attributes["authority"]
        for node in graph.nodes
        if node.node_type is NodeType.STAKEHOLDER
    }
    assert authority == {"Safety": 10, "Navigation": 2}


def test_stakeholder_graph_does_not_fabricate_missing_priorities():
    jim = demo_jiminy()
    arguments = jim.generate_arguments(["danger=1"])
    graph = views.stakeholder_preference_graph(jim, arguments)
    preference_edges = [
        edge for edge in graph.edges if edge.edge_type is EdgeType.PREFERENCE
    ]
    # ``jim.priorities`` is empty: no head-priority preference edge may be
    # invented from a zero default, and stakeholder authority is not p=0.
    assert preference_edges == []
    assert all(
        node.attributes["authority"] != 0
        for node in graph.nodes
        if node.node_type is NodeType.STAKEHOLDER
    )


def test_normative_graph_reflects_reasoning_results():
    jim = demo_jiminy()
    context = ["danger=1"]
    arguments = jim.generate_arguments(context)
    accepted, rejected = jim.compute_extension(arguments, semantics="priority")
    graph = views.normative_reasoning_graph(
        jim, context, accepted=accepted, rejected=rejected
    )
    argument_nodes = {
        node.node_id: node
        for node in graph.nodes
        if node.node_type is NodeType.ARGUMENT
    }
    assert argument_nodes
    accepted_ids = {node.node_id for node in graph.nodes
                    if node.node_type is NodeType.ARGUMENT
                    and node.status is NodeStatus.ACCEPTED}
    attack_edges = {
        (edge.source, edge.target)
        for edge in graph.edges
        if edge.edge_type is EdgeType.ATTACK
    }
    assert graph.validate() == []
    assert accepted_ids
    assert attack_edges


def test_causal_dependency_is_never_inferred_from_argumentative_support():
    model = demo_model()
    explanation = {
        "model": model,
        "graph": [["a", "c"], ["b", "c"]],
    }
    graph = views.integrated_explanation_graph(explanation)
    causal_edges = [
        edge for edge in graph.edges if edge.edge_type is EdgeType.CAUSAL_DEPENDENCY
    ]
    support_edges = [
        edge
        for edge in graph.edges
        if edge.edge_type is EdgeType.ARGUMENTATIVE_SUPPORT
    ]
    assert {("a", "c"), ("b", "c")} <= {
        (edge.source, edge.target) for edge in causal_edges
    }
    assert all(
        edge not in causal_edges for edge in support_edges
    )
    assert graph.validate() == []


def test_empty_graph_is_well_formed():
    graph = ReasoningGraph(graph_id="empty", view="empty")
    assert graph.validate() == []
    assert "digraph" in graph.to_dot()
    assert graph.to_mermaid()
    assert json.loads(graph.to_json())["nodes"] == []
    assert graph.legend() == {"nodes": [], "edges": [], "statuses": []}


def test_large_graph_is_deterministic_and_valid():
    graph = ReasoningGraph(graph_id="large", view="large")
    for index in range(200):
        graph.add_node(
            GraphNode(f"n{index:03d}", NodeType.FACT, f"fact {index}")
        )
    for index in range(199):
        graph.add_edge(
            GraphEdge(f"n{index:03d}", f"n{index + 1:03d}", EdgeType.LOGICAL_DERIVATION)
        )
    assert graph.validate() == []
    assert graph.to_dot() == graph.to_dot()
    assert len(graph.nodes) == 200


def test_disconnected_graph_is_valid():
    graph = ReasoningGraph(graph_id="disconnected", view="test")
    graph.add_node(GraphNode("a", NodeType.FACT, "a"))
    graph.add_node(GraphNode("b", NodeType.FACT, "b"))
    graph.add_node(GraphNode("c", NodeType.FACT, "c"))
    assert graph.validate() == []


def test_missing_graphviz_binary_raises_clear_error(monkeypatch, tmp_path):
    graph = build_sample_graph()
    monkeypatch.setattr(shutil, "which", lambda name: None)
    with pytest.raises(BackendUnavailable) as excinfo:
        render_graph(graph, tmp_path / "out.svg", format="svg")
    assert "graphviz" in str(excinfo.value).lower()


def test_dot_and_json_backends_always_available(tmp_path):
    graph = build_sample_graph()
    dot_path = render_graph(graph, tmp_path / "graph.dot", format="dot")
    json_path = render_graph(graph, tmp_path / "graph.json", format="json")
    mermaid_path = render_graph(graph, tmp_path / "graph.mmd", format="mermaid")
    assert dot_path.exists()
    assert json_path.exists()
    assert mermaid_path.exists()
    assert "digraph" in dot_path.read_text()
    assert json.loads(json_path.read_text())["graph_id"] == "sample"


def test_decision_justification_graph_marks_selected_action():
    model = demo_model()
    jim = demo_jiminy()
    engine = DecisionEngine(
        jim, model, {"a": 1, "b": 1}, stakeholder_authority={"Safety": 5}
    )
    decision = engine.decide(
        [CandidateAction("brake", {"c": 1}), CandidateAction("go", {"c": 0})],
        policy="lexicographic",
    )
    graph = views.decision_justification_graph(decision)
    selected = [
        node
        for node in graph.nodes
        if node.node_type is NodeType.SELECTED_ACTION
    ]
    assert selected
    assert selected[0].node_id == decision.selected.action_id
    assert graph.validate() == []
