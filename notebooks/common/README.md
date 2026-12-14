# Shared notebook utilities

`jiminy_notebook.py` contains presentation and reproducibility helpers used by
the Phase VI-C notebooks:

- repository-root discovery from `pyproject.toml`;
- deterministic seeding;
- environment metadata;
- table/markdown display;
- graph rendering and export;
- explanation and provenance display;
- scenario loading;
- `quiet()`, `timed()` and assertion helpers.

It deliberately contains **no reasoning logic**.  The notebooks call the public
JIMINY API; the helpers only present and check results.

`build_notebooks.py` is the source generator for the Phase VI-C notebooks.  It
writes the 20-heading notebooks, metadata and expected cells.  Regenerate with:

```bash
python notebooks/common/build_notebooks.py
```

The generated notebooks are ordinary `.ipynb` files and can be edited, but
regeneration overwrites them.  The authoritative source is
`build_notebooks.py`.

`validate_notebooks.py` lives under `scripts/`, not here, because it is a
repository-level validation tool.
