# Jiminy Engine — GitHub Wiki

This file mirrors the entry point of the project's GitHub Wiki. The comprehensive,
page-per-topic documentation lives at:

**https://github.com/jiminy-framework/jiminy/wiki**

## Current stable release

| Field | Value |
|---|---|
| Release | `v0.4.0` |
| Release commit | `f20296b1b68968150d3ddd443ddc4a404aaa99ba` |
| Base commit | `f20296b1b68968150d3ddd443ddc4a404aaa99ba` |
| Executed-code SHA-256 | `3876a5ec4e20704e6bb6f754f434b6a23094e57dd486bb73bd251761a13203b6` |
| Source-tree SHA-256 | `b0e682a1feeea5f1e3808fedd29afe31b6df38a9a2f3ab624e0d42013cd90489` |
| Verification | **673 passed, 0 skipped** (clean checkout; CI matrix 3.9–3.11 green) |

- GitHub Release: https://github.com/jiminy-framework/jiminy/releases/tag/v0.4.0
- Release manifest: `docs/releases/JIMINY_RELEASE_MANIFEST.json`
- Reproduce the hash: `python scripts/release_code_hash.py --release v0.4.0 --release-commit f20296b1b68968150d3ddd443ddc4a404aaa99ba`

## Wiki pages

### Foundations

- [Jiminy Semantics](https://github.com/jiminy-framework/jiminy/wiki/Jiminy-Semantics)
- [Causal Explanation](https://github.com/jiminy-framework/jiminy/wiki/Causal-Explanation)
- [Jair Base Example](https://github.com/jiminy-framework/jiminy/wiki/Jair-Base-Example)
- [Demo COMMA2026 Jair](https://github.com/jiminy-framework/jiminy/wiki/Demo-COMMA2026-Jair)

### Reasoning subsystems

- [ASPIC Plus](https://github.com/jiminy-framework/jiminy/wiki/ASPIC-Plus)
- [Causal Reasoning](https://github.com/jiminy-framework/jiminy/wiki/Causal-Reasoning)
- [Formal Integration](https://github.com/jiminy-framework/jiminy/wiki/Formal-Integration)

### Decision, explanation and accountability

- [Decision and Accountability](https://github.com/jiminy-framework/jiminy/wiki/Decision-and-Accountability)
- [Explanation Schema](https://github.com/jiminy-framework/jiminy/wiki/Explanation-Schema)
- [Verification](https://github.com/jiminy-framework/jiminy/wiki/Verification)

### Presentation, scenarios and evaluation

- [Visualization](https://github.com/jiminy-framework/jiminy/wiki/Visualization)
- [Scenarios and Reports](https://github.com/jiminy-framework/jiminy/wiki/Scenarios-and-Reports)
- [CLI](https://github.com/jiminy-framework/jiminy/wiki/CLI)
- [Evaluation](https://github.com/jiminy-framework/jiminy/wiki/Evaluation)

### Project state

- [Phase V Overview](https://github.com/jiminy-framework/jiminy/wiki/Phase-V-Overview)
- [Project Status](https://github.com/jiminy-framework/jiminy/wiki/Project-Status)
- [Release v0.2.0](https://github.com/jiminy-framework/jiminy/wiki/Release-v0.2.0)

## Quick start

```bash
python3 -m venv venv && source venv/bin/activate
pip install -e ".[test,external,solvers,visualization]"

jiminy --help
jiminy scenario list
jiminy --json decide scenarios/phase_v/obstacle_avoidance.yaml
jiminy scenario report scenarios/phase_v/obstacle_avoidance.yaml --output-dir reports
```

The classic JAIR semantics remain available through the legacy CLI:

```bash
python -m cli.jiminy_cli --semantics jiminy scenarios/demo_COMMA2026_jair.yaml --facts w1 w2 w3 w4
```

## Repository layout

```
jiminy/         core engine, ASPIC+, causal, decision, explanation, scenario, evaluation,
                visualization
cli/            consolidated CLI (main.py) and legacy ASPIC+/causal/jiminy CLIs
scenarios/      classic YAML scenarios and scenarios/phase_v/ (ten persisted scenarios)
notebooks/      Jupyter demonstrations
tests/          unit, differential, regression and Phase V tests
docs/           architecture, formal integration, explanation, visualization, scenario,
                CLI, verification and requirements documents
scripts/        benchmarks, correspondence checks, release hash generator
```

## Tests

```bash
python -m pytest -q
# 496 passed, 0 skipped
```

## Non-claims

- Causal explanations are model-relative; they are not claims about the real world.
- Argument acceptance is not proof of causation.
- Scenario and evaluation outcomes are simulated, not empirical human-subject evidence.
- No general equivalence between the three paradigms is claimed.
- Remote CI success has not been observed.

## Authors

- **Francisco J. Rodríguez-Lera** (University of León) — maintainer.
- **Diego Pastrana** (University of León) — original TurtleBot3 scenarios.
