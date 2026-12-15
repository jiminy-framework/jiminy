# JIMINY Phase V Report — Unified Architecture, Explainability and Visualization

> Phase V execution record. It follows the protocol
> AUDIT → DESIGN → TEST → IMPLEMENT → VERIFY → DOCUMENT and distinguishes
> **implemented**, **independently verified**, **experimentally evaluated**,
> **experimental**, **conjectured**, **refuted** and **blocked** results.
> No commit or push was performed.

## 1. Baseline (verified, not assumed)

| Field | Value |
|---|---|
| Repository | `/home/odiseo/Projects/jiminyFramework/src/jiminy` |
| Git revision | `c746c76a6d7e06850789e692f174588ee3dc2dc4` |
| Branch | `feature/causal-reasoning-phase-iii` |
| Working tree | Dirty before Phase V (pre-existing modified/untracked files); all preserved |
| Python / pytest | 3.10.12 / 9.0.2 |
| Environment | `.venv`; `python-sat`, `causalgraphicalmodels`, `numpy`, `graphviz`, `matplotlib` installed |
| Baseline suite | **407 passed, 0 skipped** in 41.38 s |

The mission's reported baseline of 407 passing tests and zero skipped tests was
confirmed by running the suite, not assumed.

### 1.1 Release manifest and executed-code hash

A stable release manifest is recorded in
`docs/JIMINY_RELEASE_MANIFEST.json` and `docs/JIMINY_RELEASE_MANIFEST.md`:

| Field | Value |
|---|---|
| Release | `v0.2.0-phase-v` |
| Base commit | `c746c76a6d7e06850789e692f174588ee3dc2dc4` |
| Release commit | recorded in the annotated tag `v0.2.0-phase-v` |
| Executed-code SHA-256 | `8f137a8dc1d8513f89d0e36612aa65e71ac5c2ba52155c547034077f9d058585` |
| Source-tree SHA-256 | `35b19428fbcb68a1d56e595608605f618e363b784b52ac9e719291148ad5416d` |
| Executed files | 169 |
| Source files | 175 |
| Test command | `.venv/bin/python -m pytest -q` |
| Test result | 496 passed, 0 skipped |

The **executed-code hash** covers the package (`jiminy/`), CLI (`cli/`), TUI
(`tui/`), tests (`tests/`), scenario inputs (`scenarios/`) and packaging files
(`pyproject.toml`, `requirements.txt`) that were exercised by the test suite. It
is computed over the working tree that was actually executed, not merely the
base commit. The **source-tree hash** additionally covers the repository
scripts. Per-file SHA-256 digests are recorded in the JSON manifest. Generated
artifacts and the pre-existing user files (`Example.md`,
`notebooks/Example.py`, `scenarios/jair_alt.yaml`) are excluded. The hashes are
reproducible with `scripts/release_code_hash.py`.

## 2. Repository audit findings

The audit read the persistent documents and inspected the implementation. Key
findings:

- The three paradigms are implemented, separated and tested.
- Explanations existed in three uncoordinated places (JIMINY narrative,
  ASPIC+ explanation dictionaries, causal explanation dictionaries).
- Visualization was duplicated across `visualizer.py`,
  `argumentation_visualizer.py`, `jiminy_graphviz.py` and the CLI.
- End-to-end scenarios existed only as Python objects inside a test file.
- The main scenario CLI (`cli/jiminy_cli.py`) executed at import time and was
  not packaged.
- The evaluation protocol existed, but no automated harness.
- No unified explanation schema or unified graph representation existed.

## 3. Implemented layers

### 3.1 Unified explanation model — `jiminy/explanation/`

- Versioned schema (`schema_version "1.0"`) with eight kinds: logical,
  normative, argumentative, causal, counterfactual, contrastive, decision,
  accountability.
- Typed payload classes per kind; the envelope is not forced to be fully
  populated.
- JSON serialization/deserialization, validation, deterministic content-addressed
  identifiers, answer-hash integrity.
- Generation adapters for all eight kinds.
- Verification (`verify_explanation_record`) with structural, integrity and
  kind-specific checks; causal records delegate to the independent causal
  verifier.
- Markdown and plain-text rendering.
- Non-destructive migration of legacy dictionaries.

### 3.2 Unified visualization engine — `jiminy/visualization/`

- `ReasoningGraph`: backend-independent intermediate representation with typed
  nodes and edges, validation, deterministic ordering, JSON round-trip,
  auto-generated compact legends.
- Visual grammar using shape, colour, line style and label redundantly
  (accessibility).
- Backends: DOT, JSON graph, Mermaid (always available); SVG and PNG via the
  Graphviz `dot` binary with a clear `BackendUnavailable` error when missing.
- Twelve views: normative reasoning, stakeholder/preference, ASPIC+ argument
  construction, attack, defeat, argument acceptance, structural causal,
  intervention, counterfactual comparison, decision justification,
  accountability/provenance, integrated explanation.
- Attack and defeat are distinct; causal dependencies are never inferred from
  argumentative support.

### 3.3 Scenario files and reports — `jiminy/scenario/`

- Versioned scenario schema (`1.0`) with metadata, context/observations,
  stakeholders, norms, preferences, causal model, candidate actions, outcome,
  risk, policy and expected properties.
- Loader, validator, runner and `compare_to_expected`.
- Ten persisted scenario files in `scenarios/phase_v/`, exported once and now
  independent of the test suite.
- Report generator writing `result.json`, `report.md`, `explanations.json`,
  `certificates.json`, `verification.json`, `accountability.json`,
  `counterfactual.json`, and DOT/JSON/Mermaid for all twelve views (SVG/PNG when
  Graphviz is available), under a configurable output directory.
- All simulated outcomes are labelled `simulated`.

### 3.4 Consolidated CLI — `cli/main.py`

- Callable `main(argv=None) -> int` with no import-time execution.
- Commands: `validate`, `run`, `reason`, `decide`, `explain`, `verify`,
  `visualize`, `counterfactual`, `accountability`, `replay`, `scenario`,
  `benchmark`.
- `--json` machine-readable output; engine diagnostics suppressed so JSON stays
  clean.
- Exit codes: 0 success, 1 runtime/verification failure, 2 usage/validation,
  3 unavailable rendering backend.
- Registered as `jiminy` in `[project.scripts]`; `jiminy-aspic` and
  `jiminy-causal` preserved.
- Legacy `cli/jiminy_cli.py` refactored to expose `main(argv=None)` and no
  longer executes at import time.

### 3.5 Packaging and CI

- `pyproject.toml` remains authoritative; the new packages are declared.
- Optional dependency groups preserved (`visualization`, `solvers`, `external`,
  `test`, `all`).
- `.github/workflows/phase_v.yml` defines jobs for minimal installation, full
  installation, optional SAT backend, optional causal tools, visualization
  backends, the complete regression suite, scenario execution and package/CLI
  smoke tests.
- **No remote CI run was observed.** CI success is not claimed.

### 3.6 Evaluation infrastructure — `jiminy/evaluation/`

- C0–C5 configurations encoded as explicit stage sets.
- Reproducible seeds (`random`, optional `numpy`).
- Environment capture (Python, platform, Git revision, package versions).
- Timing (wall clock) and peak memory (`tracemalloc`).
- Reasoning-completeness indicators, explanation-verification metrics and
  decision-outcome metrics.
- Raw JSON and CSV export.
- Experiment identifiers.
- No experimental results were fabricated; the harness runs the scenarios.

## 4. Exact test results

Command: `.venv/bin/python -m pytest -q`

```
496 passed in 60.56s
```

Phase V added 89 tests:

| File | Tests | Area |
|---|---|---|
| `tests/test_explanation_schema.py` | 15 | schema, round-trip, validation, migration, verification, rendering |
| `tests/test_visualization_graph.py` | 17 | graph identity, direction, attack vs defeat, acceptance, determinism, escaping, empty/large/disconnected, backend errors |
| `tests/test_scenario_schema.py` | 27 | schema validation, loader/runner, expected properties, round-trip |
| `tests/test_scenario_reports.py` | 4 | all artifacts, JSON validity, configurable output, missing Graphviz |
| `tests/test_evaluation_harness.py` | 8 | configurations, environment, JSON/CSV, reproducibility |
| `tests/test_cli_main.py` | 18 | command hierarchy, exit codes, JSON output, backend errors, legacy import safety |
| **Total** | **89** | |

The previously existing 407 tests remain green.

## 5. Classification of results

| Result | Classification |
|---|---|
| Explanation schema representation, round-trip, validation | implemented and verified by tests |
| Explanation generation adapters for all eight kinds | implemented and verified by tests |
| Explanation verification (structural, integrity, causal delegation) | implemented and verified by tests |
| Legacy explanation migration | implemented and verified by tests |
| Unified graph representation and visual grammar | implemented and verified by tests |
| Twelve views | implemented and verified by tests (data compared to reasoning results) |
| DOT/JSON/Mermaid backends | implemented and verified by tests |
| SVG/PNG backends | implemented; require Graphviz; missing-backend error verified |
| Ten persisted scenarios | implemented and verified by tests |
| Scenario reports | implemented and verified by tests |
| Consolidated CLI | implemented and verified by tests |
| Legacy CLI import-time execution | fixed (import-safe) |
| Packaging declaration | implemented; wheel build not run in this session |
| CI jobs | defined; **remote success not observed** |
| Evaluation harness | implemented and verified by tests |
| C0–C5 ablation results | **not run as a scientific experiment**; harness only |
| Empirical HRI validation | **blocked** (no human-subject data) |
| General paradigm equivalence | **not claimed** (refuted for the general ASPIC+ correspondence in Phase IV-B) |

## 6. Verification evidence

- `tests/test_explanation_schema.py`: schema version, deterministic ids, JSON
  round-trip, tamper detection, all eight kinds, migration, rendering.
- `tests/test_visualization_graph.py`: serialization round-trip, DOT escaping,
  deterministic output, legend contents, dangling-edge validation,
  attack/defeat distinction, acceptance labels, causal direction, stakeholder
  identity, normative graph compared with engine results, causal-not-from-
  support, empty/large/disconnected graphs, missing-Graphviz error, DOT/JSON/
  Mermaid availability, decision graph.
- `tests/test_scenario_schema.py`: ten persisted scenarios, expected properties,
  schema version, unknown outcome, missing keys, duplicate actions, round-trip.
- `tests/test_scenario_reports.py`: all artifacts, valid JSON with schema
  version, configurable output, missing-Graphviz degradation.
- `tests/test_evaluation_harness.py`: six configurations, environment capture,
  JSON/CSV export, C2/C0 metrics, reproducibility, experiment ids.
- `tests/test_cli_main.py`: import safety, all commands, JSON output, exit codes,
  backend error, benchmark.

## 7. Limitations and non-claims

- The unified explanation schema is a common envelope plus typed payloads; it
  does not force a common formal semantics across paradigms.
- Causal explanations remain model-relative; no real-world causal validity is
  claimed.
- Completeness/minimality indicators are bounded by the underlying search.
- No cryptographic authentication; hashes are content hashes.
- SVG/PNG require Graphviz; optional dependencies remain optional.
- The evaluation harness runs scenarios but no C0–C5 scientific results are
  reported or interpreted here.
- Simulated outcomes are not empirical evidence.
- The packaged ROS 2 node, arbitrary-size A23 proof, composed C32 semantics,
  systematic literature review and HRI study remain out of scope / blocked.
- Remote CI success was not observed.

## 8. Deliverables

- `JIMINY_PHASE_V_REPORT.md` (this document)
- `JIMINY_PROJECT_STATUS.md` (updated)
- `JIMINY_MASTER_ROADMAP.md` (updated)
- `docs/JIMINY_ARCHITECTURE.md` (updated)
- `docs/JIMINY_EXPLANATION_MODEL.md` (updated)
- `docs/JIMINY_EXPLANATION_SCHEMA.md` (new)
- `docs/JIMINY_VISUALIZATION_ARCHITECTURE.md` (new)
- `docs/JIMINY_VISUAL_GRAMMAR.md` (new)
- `docs/JIMINY_SCENARIO_SCHEMA.md` (new)
- `docs/JIMINY_CLI.md` (new)
- `docs/JIMINY_VERIFICATION_ARCHITECTURE.md` (updated)
- `docs/JIMINY_REQUIREMENTS_MATRIX.csv` (updated)
- `docs/JIMINY_RELEASE_MANIFEST.json`, `docs/JIMINY_RELEASE_MANIFEST.md`
- `scripts/release_code_hash.py` (reproducible executed-code hash generator)
- `jiminy/explanation/`, `jiminy/scenario/`, `jiminy/evaluation/`,
  `jiminy/visualization/graph.py`, `jiminy/visualization/views.py`
- `cli/main.py`; `cli/jiminy_cli.py` refactored
- `scenarios/phase_v/` (ten scenario files)
- `.github/workflows/phase_v.yml`
- New test files listed in §4

## 9. Remaining work

1. Run the CI workflow remotely and record the observed result.
2. Publish the annotated release tag `v0.2.0-phase-v` and a GitHub Release
   recording the executed-code hash; observe and record the remote result.
2. Run the C0–C5 ablation study and report raw results without interpretation as
   human-subject evidence.
3. Packaged ROS 2 node (lifecycle, diagnostics, rosbag2/MCAP); actuation
   advisory.
4. Arbitrary-size proof or refutation of the authority-respecting restricted
   correspondence (A23/R′); the general case remains refuted.
5. Formal restricted counterfactual-composition soundness (C32); no composed
   semantics is claimed.
6. Systematic literature review before any novelty claim.
7. HRI study only with ethics approval (C33, blocked).
