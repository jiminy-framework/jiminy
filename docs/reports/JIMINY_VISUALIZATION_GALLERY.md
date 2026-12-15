# JIMINY Visualization Gallery — Phase VI-C

> Representative visualization artifacts for every supported view, including
> abstention, incomplete, failed and inconclusive reasoning.  Phase VI-C adds the
> executable notebook gallery and the authority-aware stakeholder view; the
> Phase VI-B artifact gallery index remains
> `experiments/figures/gallery/index.json` and JSON is the authoritative
> artifact.

## 1. Entry-point audit

| Interface | Path | Status |
|---|---|---|
| Consolidated CLI (`cli/main.py`) | unified `jiminy.visualization` views (`jiminy visualize`) | **default for new usage** |
| Scenario reports (`jiminy/scenario/reports.py`) | unified views; twelve views per scenario | uses unified engine |
| Public Python API (`jiminy.visualization`) | `ReasoningGraph`, `views`, `render_graph` | unified engine |
| Legacy CLI (`cli/jiminy_cli.py`) | `GraphVisualizer`, `ArgumentationVisualizer` | preserved for backwards compatibility and publication reproduction |
| TUI (`tui/app/controller.py`) | `ArgumentationVisualizer`, ASCII renderers | preserved; separate presentation backend |
| Phase VI-C notebooks (`notebooks/00`–`11`) | unified `jiminy.visualization` views | **primary executable gallery** |
| Phase VI-C.1 scenario gallery (`notebooks/12_scenario_gallery`) | unified views | scenario-based gallery; 89 generated SVG assets in validation |
| Legacy notebooks (`notebooks/legacy/*.ipynb`) | `ArgumentationVisualizer`, `GraphVisualizer` | preserved for historical reproduction |
| Examples (`Example.md`, notebooks) | legacy renderers | preserved |

The unified engine is the default for the consolidated CLI, scenario reports and
the Phase VI-C.1 scenario gallery.  Missing stakeholder authority is rendered as
`UNAVAILABLE`; the historical `p=0` default is not reintroduced.  Legacy paths
are not removed. No pixel-level or semantic-parity claim is made
between legacy and unified renderers; the unified path is verified by graph-data
tests and the JSON artifacts, not by image snapshots.

## 2. Supported views (12)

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

Each view is generated for all ten Phase V scenarios, in DOT, JSON, SVG and PNG
where Graphviz is available. The gallery contains 480 view artifacts.

## 3. Explicit examples

| Example | Purpose | Artifacts |
|---|---|---|
| `abstention_decision` | decision graph for a real abstaining scenario (`conflicting_objectives`) | DOT/JSON/SVG/PNG |
| `incomplete_observation` | `UNKNOWN` observation is `INCOMPLETE`; dependent norm is `UNDECIDED` | DOT/JSON/SVG/PNG |
| `failed_reasoning` | explicit `FAILED` status for an SCM evaluation and unavailable certificate | DOT/JSON/SVG/PNG |
| `inconclusive_decision` | partial observations produce an `INCONCLUSIVE` decision with no invented action | DOT/JSON/SVG/PNG |

## 4. Visual grammar summary

- Node types: observation, fact, norm, obligation, permission, prohibition,
  argument, stakeholder, causal variable, candidate action, selected action,
  outcome, evidence, certificate.
- Edge types: logical derivation, argumentative support, attack, defeat,
  preference, norm applicability, stakeholder ownership, causal dependency,
  intervention, decision justification, provenance.
- Statuses: accepted, rejected, undecided, incomplete, verified, unverified,
  failed.
- Attack and defeat remain distinct edge types even when both appear in one
  graph.
- Acceptance states and priorities are rendered from the actual reasoning
  results; the graph data records the status, not only a colour or shape.
- Colour and shape are redundant encodings; the node/edge type, status and label
  carry the semantics.

See `docs/JIMINY_VISUAL_GRAMMAR.md` for the full grammar.

## 5. Generation

```bash
.venv/bin/python experiments/scripts/make_visualization_gallery.py
```

The script copies Phase V report artifacts into
`experiments/figures/gallery/phase_v_views/<view>/` and renders the four explicit
examples into `experiments/figures/gallery/examples/<name>/`. It writes
`index.json` with every artifact path and the backend errors, if any.

## 6. Phase VI-C notebook gallery

`notebooks/09_visualization/01_unified_visualization_gallery.ipynb` renders all
twelve views from actual reasoning records, validates the graph data and exports
SVG/PNG under `notebooks/assets/generated/09_visualization/`.  The gallery is
executed by the validation harness with isolated temporary assets.

The stakeholder view is authority-aware:

- base authority comes from `jim.base_priorities`;
- effective authority can be supplied explicitly (for example, after
  meta-priority escalation);
- missing authority is labeled `UNAVAILABLE`, not `p=0`;
- preference edges are drawn only when actual head priorities exist.

The historical `p=0` labels were a legacy-renderer default caused by reading an
empty head-priority mapping.  They were not declared priorities.  Regression
coverage is in `tests/test_visualization_graph.py`, and the correction is
demonstrated in `notebooks/01_normative_reasoning/02_stakeholder_priority_authority.ipynb`.

Generated notebook assets are ignored by Git by default and can be regenerated
with the notebook or `scripts/validate_notebooks.py`.  Selected showcase assets
may be curated separately; see `notebooks/assets/README.md`.

## 7. Verification and limitations

- Graph data is validated (`ReasoningGraph.validate()`), including edge
  references and duplicate node ids.
- JSON artifacts are authoritative; SVG/PNG are rendered from the same DOT.
- The gallery does not claim human comprehensibility, aesthetic quality or
  image-snapshot parity with legacy renderers.
- SVG/PNG require Graphviz `dot`; when absent, the script records the backend
  error and still produces DOT/JSON.
- Priorities and acceptance states are taken from reasoning results; a
  visualization is not evidence that the reasoning is correct.

## 8. Phase VII consolidation and acceptance artifacts

Phase VII added publication themes (`scientific` default, `presentation`,
`compact`, `debug`, `accessible`, `legacy`), PDF output, explicit legacy views in
the consolidated CLI, and priority provenance (`priority`, `priority_source`,
`priority_ordering`, `priority_provenance`).  The unified engine remains the
default; the legacy renderer is retained only for historical reproduction.

The original JAIR base and stakeholder-priority examples were regenerated from
current reasoning results (not copied from historical images) into
`experiments/phase_vii/visualization_acceptance/`:

- `jair_base/` — unified scientific DOT/JSON/SVG/PNG/PDF, unified compact
  DOT/SVG/PNG, legacy JAIR PNG.
- `jair_authority/` — unified scientific DOT/JSON/SVG/PNG/PDF, unified compact,
  stakeholder-preference DOT/JSON/SVG/PNG, legacy priority PNG.
- `visualization_acceptance.md` / `.json` — side-by-side validation.

Validation (automated): graphs valid; argument labels match reasoning heads;
statuses match `compute_extension`; unified DOT contains no `p=0`; legacy `p`
labels are recorded as renderer defaults.  Manual visual inspection (overlap,
clipping, whitespace, legibility) remains required and is not claimed as
automated.

The gallery is reproducible with:

```bash
.venv/bin/python scripts/regenerate_visualization_acceptance.py \
  --output experiments/phase_vii/visualization_acceptance
```
