# JIMINY Command-Line Interface (Phase V)

> The consolidated CLI is implemented in `cli/main.py` and exposed as
> `jiminy` in `[project.scripts]`. It exposes a callable `main(argv=None) -> int`
> and performs no work at import time.

## 1. Command hierarchy

```text
jiminy validate <scenario>
jiminy run <scenario>
jiminy reason <scenario> [--engine normative|aspic|causal|all]
jiminy decide <scenario>
jiminy explain <scenario> [--output FILE]
jiminy verify <scenario>
jiminy visualize <scenario> --view VIEW [--format dot|svg|png|json|mermaid] [--output PATH]
jiminy counterfactual <scenario> [--action ACTION]
jiminy accountability <scenario>
jiminy replay <scenario>
jiminy scenario list [DIRECTORY]
jiminy scenario validate <scenario|directory>
jiminy scenario run <scenario>
jiminy scenario report <scenario> [--output-dir DIR]
jiminy benchmark [--config C0|C1|C2|C3|C4|C5] [--scenario-dir DIR]
                 [--output-dir DIR] [--seed N] [--repeat N] [--experiment-id ID]
jiminy tui [--scenario PATH] [--causal-model PATH]
           [--scenarios-dir DIR] [--causal-dir DIR]
```

Global option: `--json` emits machine-readable JSON.

## 2. Views

`jiminy visualize --view` accepts:

`normative_reasoning`, `stakeholder_preference`,
`aspic_argument_construction`, `attack_graph`, `defeat_graph`,
`argument_acceptance`, `structural_causal`, `intervention`,
`counterfactual_comparison`, `decision_justification`,
`accountability_provenance`, `integrated_explanation`.

## 3. Exit codes

| Code | Meaning |
|---|---|
| 0 | success |
| 1 | runtime error (e.g. verification failed) |
| 2 | usage / validation error |
| 3 | rendering backend unavailable (e.g. Graphviz missing for SVG/PNG) or the optional Textual dependency is missing for `jiminy tui` |

## 4. Machine-readable output

With `--json`, every command emits a single JSON document on stdout. Engine
diagnostics are captured and suppressed so the output stays valid JSON.

Examples:

```bash
jiminy --json scenario validate scenarios/phase_v/obstacle_avoidance.yaml
jiminy --json decide scenarios/phase_v/obstacle_avoidance.yaml
jiminy --json verify scenarios/phase_v/obstacle_avoidance.yaml
jiminy --json visualize scenarios/phase_v/obstacle_avoidance.yaml \
    --view structural_causal --format dot --output causal.dot
jiminy --json benchmark --config C2 --scenario-dir scenarios/phase_v \
    --output-dir experiments/results --seed 1
```

## 5. Interactive terminal UI

`jiminy tui` launches the Textual user interface (the `jiminy-tui` console
script is equivalent). It requires the optional `tui` extra:

```bash
pip install -e ".[tui]"
jiminy tui
```

With no `--scenario`, a picker lists scenarios discovered under
`--scenarios-dir` (default `scenarios`), grouped by directory and labelled
`legacy`, `v1.0` or `invalid`. Selecting a legacy scenario opens the optional
causal-model picker (`--causal-dir`, default `scenarios/causal`); selecting a
versioned schema 1.0 scenario shows the schema notice and opens the read-only
decision flow directly. `--scenario PATH` skips the pickers, and
`--causal-model PATH` applies only to legacy scenarios (it is ignored with a
notice for versioned ones). Invalid files produce a visible notice and leave
the application usable. The flow ends at explanations; no graph rendering is
required.

## 6. Compatibility entry points

The following entry points are preserved:

- `jiminy-aspic` → `cli.aspic_cli:main`
- `jiminy-causal` → `cli.causal_cli:main`
- `jiminy-tui` → `jiminy.interfaces.tui.run_tui:main`

The real terminal-interface code lives in `jiminy/interfaces/`; root `cli/`
and `tui/` are compatibility shims. The legacy `cli/jiminy_cli.py` exposes
`main(argv=None)` and no longer executes at import time. It is not registered
as a console script; the authoritative CLI is `cli/main.py`.

## 7. Behaviour

- `validate` loads and validates scenario files against the versioned schema.
- `run` executes the full end-to-end pipeline and labels outcomes `simulated`.
- `reason` runs the requested reasoning engine(s) only.
- `decide` returns the decision record (policy, selected action, criteria,
  Pareto frontier, abstention).
- `explain` generates versioned explanations and can write them to a file.
- `verify` independently verifies the causal explanation and the causal engine.
- `visualize` renders one of the twelve views; DOT/JSON/Mermaid always work.
- `counterfactual` computes a model-relative counterfactual and explicitly
  records `composition_claimed=false` and `equivalence_claimed=false`.
- `accountability` shows the accountability record and replay verification.
- `replay` reports whether the recorded decision replays.
- `scenario report` generates the full artifact set under `--output-dir`.
- `benchmark` runs the C0–C5 evaluation harness and writes JSON/CSV.

## 8. Tests

`tests/test_cli_main.py` covers: import safety, validation, run, decide, reason,
explain, verify, visualize (DOT and missing Graphviz), counterfactual,
accountability, replay, scenario report, benchmark, and exit codes.
