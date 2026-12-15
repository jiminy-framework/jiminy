# JIMINY Visualization Architecture (Phase V)

> This document specifies the unified visualization engine implemented in
> `jiminy/visualization/graph.py` and `jiminy/visualization/views.py`. It
> supersedes the ad-hoc DOT generation in the legacy visualizers for new code;
> the legacy `GraphVisualizer`, `ArgumentationVisualizer` and
> `jiminy_graphviz.py` remain available for backwards compatibility.

## 1. Shared intermediate representation

All renderers consume `ReasoningGraph`:

```python
@dataclass
class ReasoningGraph:
    graph_id: str
    view: str
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    metadata: dict
```

`GraphNode(node_id, node_type, label, status, attributes)` and
`GraphEdge(source, target, edge_type, label, attributes)` are backend
independent. Graphs support:

- `add_node` / `add_edge` with duplicate detection;
- `validate()` (dangling edge detection, duplicate ids);
- deterministic `sorted_nodes()` / `sorted_edges()`;
- `to_dict()` / `to_json()` / `from_dict()` (round-trip);
- `to_dot()`, `to_mermaid()`;
- `legend()` (only the elements actually used);
- `render_graph(graph, path, format)`.

## 2. Typed nodes

`observation`, `fact`, `norm`, `obligation`, `permission`, `prohibition`,
`argument`, `stakeholder`, `causal_variable`, `candidate_action`,
`selected_action`, `outcome`, `evidence`, `certificate`.

## 3. Typed edges

`logical_derivation`, `argumentative_support`, `attack`, `defeat`,
`preference`, `norm_applicability`, `stakeholder_ownership`,
`causal_dependency`, `intervention`, `decision_justification`, `provenance`.

**Attack is not defeat.** They are distinct edge types with distinct visual
grammar. **Causal dependencies are never inferred from argumentative support**;
they are created only from the structural causal model (or an explicitly
supplied causal graph).

## 4. Views

| # | View | Builder |
|---|---|---|
| 1 | Normative reasoning graph | `views.normative_reasoning_graph` |
| 2 | Stakeholder and preference graph | `views.stakeholder_preference_graph` |
| 3 | ASPIC+ argument construction graph | `views.aspic_argument_graph` |
| 4 | Attack graph | `views.attack_graph` |
| 5 | Defeat graph | `views.defeat_graph` |
| 6 | Argument acceptance graph | `views.argument_acceptance_graph` |
| 7 | Structural causal graph | `views.causal_graph` |
| 8 | Intervention graph | `views.intervention_graph` |
| 9 | Counterfactual comparison graph | `views.counterfactual_comparison_graph` |
| 10 | Decision justification graph | `views.decision_justification_graph` |
| 11 | Accountability and provenance graph | `views.accountability_graph` |
| 12 | Integrated explanation graph | `views.integrated_explanation_graph` |

The integrated graph preserves each layer's identity by namespacing argument
(`aspic:arg:`), decision (`decision:action:`), accountability and normative
nodes, while causal variables keep their structural names. Edges are only added
from the layer that owns them.

## 5. Backends

| Backend | Availability | Output |
|---|---|---|
| DOT | always | `graph.to_dot()` |
| JSON graph | always | `graph.to_json()` |
| Mermaid | always | `graph.to_mermaid()` |
| SVG | Graphviz `dot` binary | subprocess `dot -Tsvg` |
| PNG | Graphviz `dot` binary | subprocess `dot -Tpng` |

Optional dependencies remain optional. If the `dot` binary is missing,
`render_graph(..., format="svg"|"png")` raises `BackendUnavailable` with a
clear message; DOT/JSON/Mermaid still work. The Python `graphviz` package is
not required by the unified engine.

## 6. Determinism, escaping and legends

- Nodes are sorted by `(node_type order, node_id)`; edges by
  `(edge_type order, source, target)`. `to_dot()`, `to_json()` and
  `to_mermaid()` are deterministic.
- DOT labels escape backslashes, quotes, carriage returns, newlines and tabs;
  Mermaid escapes quotes and newlines.
- `legend()` returns only the node types, edge types and statuses actually used
  in the graph. Reports emit a compact legend inside the DOT cluster.
- Visual grammar uses shape, colour, line style and label redundantly; see
  `JIMINY_VISUAL_GRAMMAR.md`.

## 7. Verification

`tests/test_visualization_graph.py` checks:

- node and edge identity and serialization round-trip;
- correct edge direction (`causal_graph` matches `model.graph()`);
- stakeholder identity;
- attack versus defeat distinction;
- argument acceptance labels;
- semantic preservation during serialization;
- deterministic output;
- missing Graphviz backend raises a clear error;
- special characters and escaping;
- large graphs (200 nodes);
- empty graphs;
- disconnected graphs;
- normative graph data compared with the actual engine result;
- causal dependency is not inferred from argumentative support.

`tests/test_scenario_reports.py` additionally checks that every scenario report
writes all twelve DOT/JSON/Mermaid views and that reports degrade gracefully
when Graphviz is absent.

## 8. Boundaries and non-claims

- A graph is a presentation of reasoning results, not a proof.
- The integrated graph does not claim that the paradigms share a semantics.
- Attack edges do not imply defeat; defeat edges require an ordering.
- Causal edges are structural, not argumentative.
- Visual output is not a substitute for the machine-readable graph data; tests
  compare graph data with the reasoning results rather than image snapshots.

## 9. Existing visualization functions (audit)

The following pre-existing renderers were audited and are retained for
backwards compatibility; new code should use the unified engine:

| Existing renderer | Status | Relationship to the unified engine |
|---|---|---|
| `jiminy/visualization/visualizer.py` (`GraphVisualizer`, priority/JAIR graphs) | Preserved | legacy Graphviz renderer; not used by the unified views |
| `jiminy/visualization/argumentation_visualizer.py` (`ArgumentationVisualizer`) | Preserved | legacy Graphviz renderer; not used by the unified views |
| `jiminy/visualization/jiminy_graphviz.py` (`render_argument_graph`) | Preserved | standalone legacy renderer |
| `cli/jiminy_cli.py` DOT/Graphviz exports | Preserved (now import-safe) | legacy CLI exports; the consolidated CLI uses the unified engine |
| `tui/` (Textual panels, `dung_ascii.py`, `aspic_causal_render.py`) | Preserved | terminal renderers; they do not consume `ReasoningGraph` and remain a separate presentation backend |

The unified engine does not remove these renderers. It provides a shared
intermediate representation and a consistent visual grammar for new views.

## 10. Layout limitations

- Node placement is delegated to Graphviz; the engine does not solve a general
  overlap-avoidance problem itself.
- Labels are deduplicated by node identity; a node is emitted once even if it is
  referenced by several edges.
- Legends are compact and only include used elements, but very large graphs can
  still require layout tuning by the backend.
- The TUI is a separate presentation path and is not covered by the graph-data
  verification tests.
