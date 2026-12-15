# JIMINY visualization migration report

## Audit

| Call site | Engine | Status |
|---|---|---|
| `cli/main.py` (consolidated) | unified `views` + `render_graph` | default; `--theme` added; `legacy_jair`/`legacy_priority` views |
| `cli/jiminy_cli.py` (legacy) | `GraphVisualizer` / `ArgumentationVisualizer` | preserved for reproduction |
| `jiminy/visualization/visualizer.py` | legacy Graphviz PNGs | preserved; `p=0` documented as default |
| `jiminy/visualization/argumentation_visualizer.py` | legacy PNG | preserved |
| `jiminy/visualization/views.py` | unified 12 views | default |
| Notebooks | unified `views`; gallery also shows legacy | user notebooks not modified |
| `notebooks/Example.py` | user-owned | untouched |
| ROS 2 | none | no duplicate engine introduced |

## Changes

- Themes: `scientific` (default), `presentation`, `compact`, `debug`,
  `accessible`, `legacy`.  `scientific`/`legacy` preserve historical DOT output.
- PDF output added (where Graphviz supports it).
- Priority provenance: norm nodes carry `priority` and `priority_source`;
  metadata carries `priority_semantics`, `priority_ordering`,
  `priority_provenance`.  Missing priorities are `UNAVAILABLE`, never `p=0`.
- Accessible palette (Okabe-Ito) and redundant status encoding.
- Explicit legacy views in the consolidated CLI.

## The `p=0` investigation

`GraphVisualizer.draw_jair_style_graph` uses `jim.priorities.get(head, 0)`.
Scenarios that declare only stakeholder authority leave `jim.priorities` empty,
so every label is `p=0`.  That is a **rendering default**, not a declared
priority.  The unified `stakeholder_preference_graph` reports `UNAVAILABLE` and
the actual authority values, and emits preference edges only when both head
priorities exist.

## Acceptance artifacts

`experiments/phase_vii/visualization_acceptance/`:

- `jair_base/`: unified scientific (DOT/JSON/SVG/PNG/PDF), unified compact
  (DOT/SVG/PNG), legacy JAIR PNG.
- `jair_authority/`: unified scientific (DOT/JSON/SVG/PNG/PDF), unified compact,
  stakeholder preference (DOT/JSON/SVG/PNG), legacy priority PNG.
- `visualization_acceptance.md` and `.json`: side-by-side validation.

Validation results: graphs valid; argument labels match reasoning heads;
statuses match `compute_extension`; unified DOT contains no `p=0`; legacy `p`
labels recorded as defaults.

## Limitations

- Subjective visual inspection (overlap, clipping, whitespace, legibility) is
  manual; automated checks cover existence, non-emptiness, validation and label
  consistency only.
- Legacy rendering requires the optional `graphviz` Python package.
- The consolidated CLI loads versioned scenarios; legacy YAML scenarios are
  rendered through the dedicated legacy path.
- Historical images were regenerated, not copied; the legacy mode is retained
  for publication reproduction.
