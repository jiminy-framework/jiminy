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
| 3 | rendering backend unavailable (e.g. Graphviz missing for SVG/PNG) |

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

## 5. Compatibility entry points

The following entry points are preserved:

- `jiminy-aspic` → `cli.aspic_cli:main`
- `jiminy-causal` → `cli.causal_cli:main`

The legacy `cli/jiminy_cli.py` now exposes `main(argv=None)` and no longer
executes at import time. It is not registered as a console script; the
authoritative CLI is `cli/main.py`.

## 6. Behaviour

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

## 7. Tests

`tests/test_cli_main.py` covers: import safety, validation, run, decide, reason,
explain, verify, visualize (DOT and missing Graphviz), counterfactual,
accountability, replay, scenario report, benchmark, and exit codes.
