# JIMINY visualization migration

## Call-site audit

- `cli/main.py` — consolidated CLI; uses the unified engine (`views` +
  `render_graph`).  New `--theme` flag; `legacy_jair`/`legacy_priority` views are
  explicit legacy renderers.
- `cli/jiminy_cli.py` — legacy CLI; still uses `GraphVisualizer` /
  `ArgumentationVisualizer`.  Preserved for historical reproduction.
- `jiminy/visualization/visualizer.py` — legacy `GraphVisualizer` (JAIR/priority
  PNGs).  Preserved; its `p=0` labels are documented as defaults.
- `jiminy/visualization/argumentation_visualizer.py` — legacy argumentation PNG.
- `jiminy/visualization/views.py` — unified views (12 views).
- Notebooks — the executable notebooks use `views`; the gallery notebook also
  shows the legacy renderer for historical comparison.  User-owned notebooks
  were **not** silently modified.
- `notebooks/Example.py` — user-owned example; untouched.
- ROS 2 — visualization is not a runtime dependency; no ROS 2 visualization
  engine was introduced.

## Default and legacy modes

The unified engine is the default for every consolidated-CLI view and notebook
gallery.  Legacy rendering is available explicitly:

```bash
jiminy visualize scenarios/phase_v/obstacle_avoidance.yaml \
  --view legacy_jair --format png --output /tmp/legacy_jair.png
```

## Acceptance artifacts

`jiminy.evaluation.visualization_acceptance` regenerates the original JAIR base
example (`scenarios/jair_base.yaml`) and the stakeholder-priority example
(`scenarios/jair_authority.yaml`) from current reasoning results:

- unified scientific: DOT, JSON, SVG, PNG, PDF;
- unified compact: DOT, SVG, PNG;
- stakeholder preference graph (priority example): DOT, JSON, SVG, PNG;
- legacy renderings (PNG).

Output: `experiments/phase_vii/visualization_acceptance/`, with a comparison
markdown and JSON summary.  Automated validation checks graph validity, label
consistency with reasoning records, and that the unified DOT never contains
`p=0`.  The legacy `p=0` labels are recorded as defaults.

## Limitations

- Manual visual inspection is still required for overlap/clipping/legibility.
- Legacy rendering requires the optional Python `graphviz` package.
- The consolidated CLI loads versioned scenarios; legacy YAML scenarios are
  rendered through the dedicated legacy path, not the `legacy_*` views.
