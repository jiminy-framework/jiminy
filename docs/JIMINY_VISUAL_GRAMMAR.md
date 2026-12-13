# JIMINY Visual Grammar (Phase V)

> The visual grammar is implemented in `jiminy/visualization/graph.py`
> (`NODE_STYLE`, `EDGE_STYLE`, `STATUS_STYLE`). It encodes semantics redundantly
> through shape, colour, line style and label so the graphs remain readable
> without relying on colour alone.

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
