# Notebook assets

## Generated assets

Notebooks write rendered graphs and plots under
`notebooks/assets/generated/<notebook_directory>/`.  These files are generated
artifacts and are ignored by Git by default.  They are reproducible from the
notebooks.

Examples:

- `09_visualization/*.svg`, `*.dot`;
- `10_case_studies/*.svg`;
- `11_scientific_evaluation/*.svg`.

The notebooks use relative paths and never hard-code absolute machine paths.
SVG is preferred for vector output; PNG is used only when raster output is
needed.

## Selected showcase assets

A small number of curated assets may be kept for documentation and the
visualization gallery.  Selected assets should be small, deterministic and
regenerable; the notebook that produces each asset should be referenced in the
gallery or report.  Generated assets are not committed by default.

## Regeneration

Run the notebook that produces the asset, or execute all notebooks with the
validation harness:

```bash
python scripts/validate_notebooks.py --category all
```

The harness executes notebooks without modifying their saved outputs and
reports asset counts.
