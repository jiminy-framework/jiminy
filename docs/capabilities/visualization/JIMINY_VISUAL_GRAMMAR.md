# JIMINY Visual Grammar (Phase V / VI-B)

> The visual grammar is implemented in `jiminy/visualization/graph.py`
> (`NODE_STYLE`, `EDGE_STYLE`, `STATUS_STYLE`). It encodes semantics redundantly
> through shape, colour, line style and label so the graphs remain readable
> without relying on colour alone. JSON is the authoritative artifact.

## 1. Node grammar

| Node type | Shape | Colour | Label prefix |
|---|---|---|---|
| observation | ellipse | `#1f77b4` | `Obs` |
| fact | box | `#2ca02c` | `Fact` |
| norm | note | `#9467bd` | `Norm` |
| obligation | ellipse | `#d62728` | `Obl` |
| permission | hexagon | `#2ca02c` | `Perm` |
| prohibition | octagon | `#d62728` | `Proh` |
| argument | box | `#ff7f0e` | `Arg` |
| stakeholder | folder | `#8c564b` | `Stk` |
| causal variable | ellipse | `#17becf` | `Var` |
| candidate action | box | `#7f7f7f` | `Act` |
| selected action | box | `#2ca02c` | `Selected` |
| outcome | diamond | `#bcbd22` | `Outcome` |
| evidence | parallelogram | `#aec7e8` | `Evid` |
| certificate | note | `#ffbb78` | `Cert` |

## 2. Status grammar

The status marker is appended to the node label and also changes the line
style / border width:

| Status | Marker | Style | Border |
|---|---|---|---|
| accepted | `[ACCEPTED]` | bold | 3 |
| rejected | `[REJECTED]` | dashed | 1 |
| undecided | `[UNDECIDED]` | dotted | 1 |
| incomplete | `[INCOMPLETE]` | dashed | 1 |
| verified | `[VERIFIED]` | bold | 3 |
| unverified | `[UNVERIFIED]` | dotted | 1 |
| failed | `[FAILED]` | dashed | 1 |

## 3. Edge grammar

| Edge type | Colour | Line style | Label |
|---|---|---|---|
| logical derivation | `#2ca02c` | solid | `derives` |
| argumentative support | `#1f77b4` | solid | `supports` |
| attack | `#d62728` | dashed | `attack` |
| defeat | `#d62728` | solid, width 2.5 | `defeat` |
| preference | `#9467bd` | dotted | `prefers` |
| norm applicability | `#8c564b` | solid | `applies` |
| stakeholder ownership | `#e377c2` | solid | `owned by` |
| causal dependency | `#17becf` | solid | `causes` |
| intervention | `#ff7f0e` | bold | `do` |
| decision justification | `#2ca02c` | bold | `justifies` |
| provenance | `#7f7f7f` | dotted | `provenance` |

**Attack versus defeat.** Attack edges are dashed; defeat edges are solid and
thicker. They are never merged. A defeat is only drawn when the ordering makes
the attack effective.

## 4. Legend rules

- Legends are generated automatically from the elements actually present.
- A legend never lists a node type, edge type or status that does not occur.
- Legend entries repeat shape, colour and the human-readable label, so colour is
  not the sole carrier of meaning.
- Large graphs keep a compact legend; reports include it inside a DOT cluster.

## 5. Accessibility

- Shape and line style distinguish classes even in greyscale or for viewers with
  colour-vision deficiency.
- Labels carry the type prefix and, where relevant, the status marker.
- Edges carry a textual label in addition to colour and style.
- Status is encoded in the label, not only in the border width.

## 6. Phase VI-B: explicit semantics

- Every node carries a type, an explicit status (or none) and a label.
- Every edge carries a type and a label.
- Colour and shape are redundant encodings; they are never the sole carrier of
  graphical meaning.
- Priorities and acceptance states are taken from actual reasoning results, not
  inferred from the picture.
- JSON records the type, status, label and attributes; DOT/SVG/PNG are renderings
  of the same graph.

## 7. Views

The unified engine supports twelve views:

1. `normative_reasoning`
2. `stakeholder_preference`
3. `aspic_argument_construction`
4. `attack_graph`
5. `defeat_graph`
6. `argument_acceptance`
7. `structural_causal`
8. `intervention`
9. `counterfactual_comparison`
10. `decision_justification`
11. `accountability_provenance`
12. `integrated_explanation`

## 8. Decision, abstention and incomplete reasoning

- Candidate actions are `candidate_action` nodes; the selected action is a
  `selected_action` node.
- Rejected candidates carry an explicit status and label; rejection reasons are
  recorded in the graph metadata/attributes.
- An abstention is represented explicitly (no selected action; `undecided` or
  `incomplete` evidence), never as an invented selected action.
- An `UNKNOWN` observation is an `observation` node with status `incomplete`.
- A norm whose applicability depends on unknown information is `undecided`.
- A failed SCM evaluation is a `causal_variable` node with status `failed`.
- An inconclusive decision is an `evidence` node with status `undecided` and a
  recorded reasoning status.

The Phase VI-B gallery includes these examples under
`experiments/figures/gallery/examples/`.

## 9. Limitations

- No pixel-level or semantic-parity claim between legacy and unified renderers.
- No human-comprehensibility claim.
- Accessibility was improved by redundant labels/types but was not empirically
  tested with users.
- A visualization is not verification evidence; it renders recorded results.

## 9. Phase VII themes, priority provenance and the p=0 investigation

Phase VII added named themes to the unified engine (`scientific` default,
`presentation`, `compact`, `debug`, `accessible`, `legacy`), PDF output and
priority provenance.  `scientific` and `legacy` preserve the historical DOT
output byte-for-byte; the other themes adjust typography, legend detail and
palette.  `accessible` uses the colour-blind-safe Okabe-Ito palette, and status
remains encoded redundantly by style, marker text and border width.

Priority provenance: `stakeholder_preference_graph` norm nodes carry `priority`
and `priority_source`; graph metadata carries `priority_semantics`,
`priority_ordering` and `priority_provenance`.  Missing head priorities are
reported as `UNAVAILABLE`, never as `p=0`.  Preference edges are emitted only
when both head priorities exist, and their labels show the actual values.

The legacy `GraphVisualizer.draw_jair_style_graph` labels nodes with
`jim.priorities.get(head, 0)`.  In scenarios that declare only stakeholder
authority, `jim.priorities` is empty, so every label is `p=0`.  That is a
**renderer default**, not a declared priority.  The unified graph reports the
actual authority values and the provenance instead.

Render with `render_graph(graph, path, format=..., theme=...)` or
`graph.to_dot(theme)`.  Supported formats: `dot`, `json`, `mermaid`, `svg`,
`png`, `pdf` (SVG/PNG/PDF require Graphviz `dot`).  Automated validation covers
graph validity, label consistency with reasoning records and absence of
fabricated `p=0`; subjective visual quality still requires manual inspection.
