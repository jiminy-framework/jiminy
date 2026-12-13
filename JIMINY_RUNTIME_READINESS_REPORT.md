# JIMINY Phase VI-B — Runtime Readiness Report

> Runtime readiness after Phase VI-B. Observed execution times are descriptive,
> single-machine measurements; they are not hard real-time guarantees.

## 1. Test and build status

| Item | Result |
|---|---|
| Full suite | **551 passed, 0 skipped** |
| Command | `.venv/bin/python -m pytest -q` |
| Python | 3.10.12 |
| Package version | `0.3.0` (`pyproject.toml` and `jiminy.version.PACKAGE_VERSION`) |
| Release label | `v0.3.0-rc.1` (candidate; not tagged/released) |
| Wheel | `jiminy_engine-0.3.0-py3-none-any.whl` |
| Isolated install | `/tmp/opencode/jiminy_vib_venv`; only `pyyaml` plus the wheel |
| CLI smoke | `jiminy --help`, `validate`, `run`, `explain`, `decide`, `visualize` work |
| Additional Python versions | not available on this machine; untested |

The wheel build and clean install were executed with `PYTHONPATH` and
`PYTHONHOME` unset. The core engine imports no optional dependency. SVG/PNG still
require the Graphviz `dot` binary and fail with `BackendUnavailable` when absent.

## 2. Runtime architecture

- **Fast path** (`ReasoningCoordinator.fast_decide`): context validation,
  normative reasoning, causal prediction, candidate interventions, risk,
  decision selection and a minimal decision explanation.
- **Deep path** (`ReasoningCoordinator.deep_analyze`): actual causes, alternative
  counterfactuals, responsibility, blame under an explicit prior, explanation
  enrichment, certificates, completeness, accountability and replay. Stages are
  independently requestable.
- **Budgets** (`ReasoningBudget`): wall-clock deadline, maximum generated
  arguments, search states, causal worlds, interventions, extensions and
  best-effort traced memory. Statuses: `COMPLETE`, `PARTIAL`, `TIMEOUT`,
  `RESOURCE_LIMIT`, `INCONCLUSIVE`, `FAILED`.
- **Observation quality** (`jiminy/causal/observation.py`): partial and uncertain
  observations are enumerated as finite possible worlds; unknown is not false;
  invalid inputs are rejected; unavailable mechanisms are inconclusive.

## 3. Measured latency (base scenarios, 3 repetitions)

| Mode | Decision median (s) | Explanation median (s) | Retrospective median (s) | Deadline misses | Resource-limit events |
|---|---:|---:|---:|---:|---:|
| historical full | 0.0201 | not isolated | not isolated | 0 | 0 |
| fast | 0.0014 | 0.0012 | 0 | 0 | 0 |
| deep | 0.0014 | 0.0012 | 0.0320 | 0 | 0 |
| budget-limited (0.5 s, 1000 worlds) | 0.0014 | 0.0012 | 0 | 0 | 0 |
| incomplete observations | 0.0013 | 0.0009 | 0 | 0 | 0 |

Full statistics (median, mean, sample standard deviation, p95, maximum) are in
`experiments/raw_results/phase_vib/runtime_eval.json`. Warm-up: one unmeasured
run per (scenario, mode). The maximum deep retrospective latency observed was
0.161 s; the maximum historical-full decision latency was 0.090 s.

## 4. Budget guarantees and non-guarantees

Guarantees:

- A budget check is performed before and during bounded stages.
- Exceeding a counter stops the stage and returns `RESOURCE_LIMIT`; exceeding the
  deadline returns `TIMEOUT`.
- An interrupted search cannot produce a `COMPLETE` claim.
- Deep stages are independent; a failed stage does not fabricate a result for
  another stage.

Non-guarantees:

- No hard real-time guarantee.
- Cancellation is cooperative; process isolation is not provided.
- Memory budget is best-effort via `tracemalloc` and is not enforceable on all
  allocations.
- Causal actual-cause search remains exponential in the worst case; `max_worlds`
  and `max_causal_worlds` limits are explicit.

## 5. Performance work

The causal model caches:

- the topological order (computed once, invalidated by `clear_cache()`);
- the serialized model hash;
- bounded structural evaluations keyed by a frozen exogenous/intervention/context
  tuple.

The cache is bounded (100,000 entries by default) and returns copies so callers
cannot corrupt cached worlds. Differential and regression tests confirm that
cached and uncached evaluations agree. No exact algorithm was replaced by an
approximation. The three auxiliary structural variables still increase
actual-cause search cost; the cache reduces repeated evaluations but does not
change the asymptotic search space.

## 6. Release consistency

The authoritative versioning policy is in `jiminy/version.py`:

- `PACKAGE_VERSION = "0.3.0"` (PEP 440; matches `pyproject.toml` and
  `jiminy.__version__`);
- `RELEASE_LABEL = "v0.3.0-rc.1"` (human-readable release candidate);
- phase suffixes belong to the release label only.

The fingerprint script hashes the source tree including itself but writes the
manifest outside the hashed scope, so there is no self-referential hashing
problem. Phase VI-B fingerprints:

- Executed-code SHA-256: `2d89a92fea403716c4049c4691e41c60ce9d36e8566fe25d6820db3cc52609d0` (185 files)
- Source-tree SHA-256: `927f3ac794408faf159b594de0507a6f1f6797b492128fb72b42f7f5f9e209d9` (191 files)
- Phase VI-B raw/processed artifact hash: `55583ec42e46e0322131cb144b32b370de32aee4c9a3b90c76523c213767ca16` (7 files)
- Phase VI-B gallery hash: `ba2a801b0f18ef699427f731a877d20426b916945d7694a7a76bd6051bc19b20` (497 files)

## 7. Remaining readiness gaps

- Only Python 3.10.12 was available; additional versions are untested.
- Remote CI was not observed.
- No packaged ROS 2 node was started (out of scope for this phase).
- No real-world robot or human-subject validation.
- No hard real-time claim; scheduling/jitter under load was not measured.
- No cryptographic authentication; hashes are content hashes.
