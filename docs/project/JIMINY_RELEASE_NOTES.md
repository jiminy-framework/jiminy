# JIMINY 0.4.0 — Release Notes

**Release:** `v0.4.0` (stable)
**Package version:** `0.4.0`
**Status:** tagged as annotated `v0.4.0`, pushed to `main`, and published as a
GitHub release. Supersedes the `v0.3.1-rc.1` release candidate.

## Summary

JIMINY 0.4.0 consolidates the Phase VI-C, Phase VI-C.1 and Phase VII work, the
structural consolidation of the repository and the consolidated terminal
interfaces on `main`. The production Jiminy/JAIR reasoning semantics are
unchanged. This release also repairs the GitHub Actions workflows and the
release-manifest output path.

## Highlights

- **Executable documentation:** Phase VI-C notebooks, the Phase VI-C.1 scenario
  gallery, the engineering integration evaluation and 19 authority exercise
  notebooks across seven folders.
- **Repository consolidation:** documentation under `docs/`, tests, notebooks
  00–13, scripts and container definitions organized as recorded in
  `docs/development/REPOSITORY_STRUCTURE.md`; root `cli/` and `tui/` remain
  compatibility shims.
- **Terminal interfaces:** terminal-facing code consolidated under
  `jiminy/interfaces/` with a dual-mode Textual UI (`jiminy tui` /
  `jiminy-tui`) supporting legacy JAIR and versioned schema-1.0 scenarios.
- **Phase VII:** ASPIC+ integration modes, normative taxonomy, nine-policy
  comparison, visualization consolidation, process-isolation primitive, ROS 2
  workspace/docs, containers and persistent deliverables.
- **GitHub Actions:** repaired Python 3.9 runner support (`ubuntu-24.04`),
  installed `.[all]` extras and Graphviz for full-suite jobs, restored optional
  TUI and Graphviz skipping for minimal installs, decoupled the
  authority-exercise regression from the ignored `scenarios/jair_alt.yaml`
  (using the tracked byte-identical scenario copy), corrected Doxygen paths,
  and upgraded actions (`checkout@v7`, `setup-python@v7`,
  `upload-pages-artifact@v5`, `deploy-pages@v5`).
- **Release tooling:** `scripts/release_code_hash.py` now writes the release
  manifest under `docs/releases/`.

## Verification evidence

| Check | Result |
|---|---|
| Full regression suite | **673 passed, 0 skipped** on a clean checkout (`.venv/bin/python -m pytest -q`) |
| Python matrix (`.[all]`) | **673 passed** each on Python 3.9, 3.10 and 3.11 (local and CI) |
| Minimal install | **639 passed, 24 skipped** locally with Graphviz; **637 passed, 26 skipped** in CI without Graphviz `dot` (optional TUI/Graphviz tests skip explicitly) |
| Remote GitHub Actions | **All four workflows green** on `f20296b`: Jiminy Tests, ASPIC+ Formal Validation, JIMINY Phase V (7/7 jobs), Doxygen Pages (build + deploy) |
| Wheel build | `jiminy_engine-0.4.0-py3-none-any.whl` built |
| Clean install | isolated venv with `pyyaml`; import and CLI smoke passed |
| Package/module version | `0.4.0` / `0.4.0` |
| Release label | `v0.4.0` |
| Executed-code SHA-256 | `3876a5ec4e20704e6bb6f754f434b6a23094e57dd486bb73bd251761a13203b6` (216 files) |
| Source-tree SHA-256 | `b0e682a1feeea5f1e3808fedd29afe31b6df38a9a2f3ab624e0d42013cd90489` (224 files) |

## Artifacts

- Release manifest: `docs/releases/JIMINY_RELEASE_MANIFEST.json` and `.md`.
- Notebook validation report: `docs/reports/JIMINY_NOTEBOOK_VALIDATION_REPORT.md`.
- Scenario validation report: `docs/reports/JIMINY_SCENARIO_VALIDATION_REPORT.md`.
- Structural consolidation: `docs/development/REPOSITORY_STRUCTURE.md` and
  `docs/development/REPOSITORY_REORGANIZATION_REPORT.md`.
- Project governance: `docs/project/JIMINY_PROJECT_STATUS.md` and
  `docs/project/JIMINY_MASTER_ROADMAP.md`.

## Upgrade notes

- The package version is `0.4.0`; the release label/tag is `v0.4.0`.
- Existing JAIR semantics, scenario files and legacy entry points remain
  compatible.
- Install optional terminal support with `pip install -e ".[tui]"`, notebook
  support with `pip install -e ".[notebooks]"`, or all extras with
  `pip install -e ".[all]"`.
- Historical validation reports and notebook outputs retain the snapshot
  versions under which they were generated.

## Known limitations

- Simulated scenarios only; no real-world robot or human-subject evidence.
- No externally pre-registered protocol; argumentative justification remains
  framework-internal.
- No hard real-time or safety guarantee is claimed.
- Open Phase VII items remain as recorded in
  `docs/project/JIMINY_MASTER_ROADMAP.md`.

## Release actions

- Commit, annotated tag `v0.4.0`, branch push and GitHub release: performed.
- Superseded release candidate `v0.3.1-rc.1` remains available as a prerelease.
