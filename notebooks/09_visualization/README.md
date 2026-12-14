# 09 — Visualization

## Notebooks

| Notebook | Difficulty | Estimated reading/run time | Purpose |
|---|---|---|---|
| `01_unified_visualization_gallery.ipynb` | beginner | 15 min | The unified graph grammar for causal, normative, decision, explanation and accountability views. |

## Learning objective

After this directory you can render each supported view, identify its inputs
and provenance, and avoid treating missing authority as a genuine `p=0`
preference.

## Prerequisites

- `00_getting_started/02_framework_overview.ipynb`
- Graphviz `dot` for rendered output (optional).

## Public APIs exercised

- `jiminy.visualization.views`
- `jiminy.visualization.export`
- `jiminy_notebook.display_graph`

## Validation

The notebook is in the smoke tier.  `tests/test_visualization_graph.py`
contains regression tests for authority handling and missing-priority labeling.

## Limitations

The gallery shows deterministic examples; it is not a visual design
specification.  Rendered files are generated assets and are ignored by Git by
default.
