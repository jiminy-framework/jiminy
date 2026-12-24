"""Phase VII visualization consolidation regressions."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from jiminy.engine import Jiminy
from jiminy.evaluation.visualization_acceptance import regenerate_acceptance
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
    VisualizationError,
    VisualizationTheme,
    render_graph,
    theme_profile,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def sample_graph():
    graph = ReasoningGraph(graph_id="sample", view="test")
    graph.add_node(GraphNode("f1", NodeType.FACT, "danger=1", NodeStatus.VERIFIED))
    graph.add_node(
        GraphNode(
            "o1",
            NodeType.OBLIGATION,
            "brake=1",
            NodeStatus.ACCEPTED,
            attributes={"authority": 5},
        )
    )
    graph.add_node(GraphNode("a1", NodeType.ARGUMENT, "brake=1", NodeStatus.ACCEPTED))
    graph.add_edge(GraphEdge("f1", "a1", EdgeType.LOGICAL_DERIVATION))
    graph.add_edge(GraphEdge("a1", "o1", EdgeType.ATTACK))
    return graph


def demo_jiminy(priorities=None):
    return Jiminy(
        [
            Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
            Norm(["danger=1"], "brake=0", "r", "Navigation", norm_id="n_go"),
        ],
        {"brake=1": {"brake=0"}, "brake=0": {"brake=1"}},
        dict(priorities or {}),
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities={"Safety": 5, "Navigation": 1},
        meta_priorities=[],
    )


def test_default_theme_preserves_historical_dot():
    graph = sample_graph()
    assert graph.to_dot() == graph.to_dot("scientific")
    assert graph.to_dot() == graph.to_dot("legacy")
    dot = graph.to_dot()
    assert 'rankdir=LR;' in dot
    assert 'fontname="Helvetica"' in dot


def test_presentation_and_compact_themes_change_typography_and_legend():
    graph = sample_graph()
    presentation = graph.to_dot("presentation")
    compact = graph.to_dot("compact")
    assert 'fontsize="18"' in presentation
    assert 'fontsize="9"' in compact
    assert "legend_status" not in compact


def test_debug_theme_shows_attributes():
    dot = sample_graph().to_dot("debug")
    assert "authority=5" in dot


def test_accessible_theme_uses_colorblind_safe_palette():
    dot = sample_graph().to_dot("accessible")
    # Okabe-Ito vermillion for attacks/obligations.
    assert "#D55E00" in dot


def test_unknown_theme_is_rejected():
    with pytest.raises(VisualizationError):
        theme_profile("neon")
    with pytest.raises(VisualizationError):
        sample_graph().to_dot("neon")


def test_theme_profiles_are_explicit():
    assert theme_profile().name == "scientific"
    assert theme_profile(VisualizationTheme.COMPACT).legend_detail == "compact"
    assert theme_profile("debug").show_attributes is True
    assert theme_profile("accessible").node_colors


def test_pdf_rendering_where_supported(tmp_path):
    graph = sample_graph()
    try:
        path = render_graph(
            graph,
            tmp_path / "graph.pdf",
            format="pdf",
            theme="scientific",
        )
    except BackendUnavailable:
        pytest.skip("Graphviz dot is not available")
    except VisualizationError as exc:
        pytest.skip(f"PDF rendering unsupported by the installed Graphviz: {exc}")
    assert path.exists() and path.stat().st_size > 0


def test_stakeholder_priority_provenance_does_not_fabricate_zero():
    jim = demo_jiminy()
    arguments = jim.generate_arguments(["danger=1"])
    graph = views.stakeholder_preference_graph(jim, arguments)
    norm_nodes = [
        node for node in graph.nodes if node.node_type is NodeType.NORM
    ]
    assert norm_nodes
    assert all(node.attributes["priority"] == "UNAVAILABLE" for node in norm_nodes)
    assert all(
        node.attributes["priority_source"] == "UNAVAILABLE"
        for node in norm_nodes
    )
    assert graph.metadata["priority_provenance"]["head_priorities_available"] is False
    assert graph.metadata["priority_ordering"] == []
    preference_edges = [
        edge for edge in graph.edges if edge.edge_type is EdgeType.PREFERENCE
    ]
    assert preference_edges == []
    assert "p=0" not in graph.to_dot()


def test_stakeholder_priority_provenance_reports_actual_values():
    jim = demo_jiminy(priorities={"brake=1": 5, "brake=0": 1})
    arguments = jim.generate_arguments(["danger=1"])
    graph = views.stakeholder_preference_graph(jim, arguments)
    by_head = {
        node.attributes["head"]: node.attributes["priority"]
        for node in graph.nodes
        if node.node_type is NodeType.NORM
    }
    assert by_head == {"brake=1": 5, "brake=0": 1}
    assert graph.metadata["priority_provenance"]["head_priorities_available"] is True
    ordering = graph.metadata["priority_ordering"]
    assert ordering
    assert ordering[0]["source"] == "head_priority"
    assert ordering[0]["higher_priority"] > ordering[0]["lower_priority"]


@pytest.mark.skipif(
    shutil.which("dot") is None,
    reason="Graphviz dot is not available",
)
def test_acceptance_regeneration_validates_against_reasoning_records(tmp_path):
    result = regenerate_acceptance(tmp_path, repo_root=REPO_ROOT)
    assert set(result["examples"]) == {"jair_base", "jair_authority"}
    for name, record in result["examples"].items():
        validation = record["validation"]
        assert validation["valid"] is True, name
        assert validation["labels_match_reasoning_records"] is True, name
        assert validation["statuses_match_reasoning_records"] is True, name
        assert validation["unified_dot_contains_p0"] is False, name
        assert record["legacy_p_labels_are_defaults"] is True, name
        files = record["files"]["unified_scientific"]
        for fmt in ("dot", "json", "svg", "png"):
            assert Path(files[fmt]).exists(), (name, fmt)
            assert Path(files[fmt]).stat().st_size > 0, (name, fmt)
    assert Path(result["files"]["comparison_markdown"]).exists()
    assert Path(result["files"]["summary_json"]).exists()
    markdown = Path(result["files"]["comparison_markdown"]).read_text(
        encoding="utf-8"
    )
    assert "p=0" in markdown
    assert "Manual inspection required" in markdown
