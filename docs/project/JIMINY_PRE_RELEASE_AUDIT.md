# JIMINY Pre-Release Audit — v0.3.0-rc.1

> **Superseded (2026-12-14).** This audit records the preparation state for
> `v0.3.0-rc.1`. The subsequent commit was checked against it and found
> non-conforming: it included the pre-existing user files excluded in §2.2/§13,
> and the release manifest was not regenerated per §11 before tagging. The
> `v0.3.0-rc.1` tag was withdrawn and remediation was released as
> `v0.3.1-rc.1` (see `JIMINY_RELEASE_CANDIDATE_CHECKLIST.md` §10). The audit
> text below is preserved as the historical record.
>
> Prepared release candidate audit. No commit, tag, push, reset, clean or Git
> history rewrite was performed during preparation. The release candidate was
> **prepared but not released** at the time of this audit. Phase VI and Phase
> VI-B raw scientific evidence is preserved.

## 1. Executive summary

| Item | State |
|---|---|
| Proposed package version | `0.3.0` |
| Proposed annotated tag | `v0.3.0-rc.1` (does not exist) |
| Branch | `feature/causal-reasoning-phase-iii` |
| HEAD | `3f6a759ad59c85a7a76e25b08087ec1970bab09e` |
| Working tree | Dirty (Phase VI/VI-B deliverables plus pre-existing user files) |
| Tests | **551 passed, 0 skipped** (fresh run, 49.59 s) |
| Wheel build | `jiminy_engine-0.3.0-py3-none-any.whl` built |
| Clean install | isolated venv, only `pyyaml`; CLI smoke passed |
| Release readiness | **conditional**: pending user review, commit authorization and decisions on large artifacts/absolute paths |

No new reasoning capability was implemented during this preparation.

## 2. Repository state

### 2.1 Git

- Current branch: `feature/causal-reasoning-phase-iii`.
- HEAD: `3f6a759ad59c85a7a76e25b08087ec1970bab09e`.
- Existing tags: `v0.2.0-phase-v` only.
- Proposed tag `v0.3.0-rc.1`: not present (`git rev-parse` fails).
- Remote: `origin` = `git@github.com:jiminy-framework/jiminy.git` (fetch/push).
- Tracked files: 246.
- Untracked files: 726 (mostly Phase VI/VI-B deliverables).
- Ignored files: 19,952 (mostly `.venv/`, caches, generated artifacts).

Recent history is Phase V-oriented; Phase VI/VI-B changes are currently
uncommitted. A single consolidation history is more honest than manufacturing
separate historical commits; a logical multi-commit sequence is proposed in §13.

### 2.2 Pre-existing user-owned files (preserve; do not stage)

- `Example.md`
- `notebooks/Example.py`
- `scenarios/jair_alt.yaml`

These were present before Phase VI/VI-B and must not be deleted, overwritten or
committed without explicit user authorization.

## 3. Tracked / untracked / ignored classification

### 3.1 Proposed tracked files

| Group | Paths | Notes |
|---|---|---|
| Packaging/version | `pyproject.toml`, `jiminy/version.py`, `jiminy/__init__.py` | version `0.3.0`, label `v0.3.0-rc.1` |
| Core implementation | `jiminy/causal/model.py`, `jiminy/causal/observation.py`, `jiminy/decision/`, `jiminy/reasoning/`, `jiminy/end_to_end.py`, `jiminy/evaluation/harness.py`, `jiminy/explanation/`, `jiminy/scenario/reports.py`, `jiminy/scenario/schema.py`, `cli/main.py` | Phase VI/VI-B code |
| Tests | `tests/test_phase_vi.py`, `tests/test_phase_vib_*.py` | 43 Phase VI-B tests + Phase VI tests |
| Scientific reports | `JIMINY_PHASE_VI_REPORT.md`, `JIMINY_EXPERIMENTAL_RESULTS.md`, `JIMINY_REPRODUCIBILITY_REPORT.md`, `JIMINY_PHASE_VIB_REPORT.md`, `JIMINY_DECISION_AUDIT.md`, `JIMINY_EXPERIMENTAL_METHOD_AUDIT.md`, `JIMINY_PHASE_VIB_EXPERIMENTAL_RESULTS.md`, `JIMINY_RUNTIME_READINESS_REPORT.md`, `JIMINY_VISUALIZATION_GALLERY.md` | scientific evidence |
| Documentation | `docs/JIMINY_DECISION_MODEL.md`, `docs/JIMINY_VERIFICATION_ARCHITECTURE.md`, `docs/JIMINY_VISUAL_GRAMMAR.md`, `docs/JIMINY_REASONING_COORDINATOR.md`, `docs/JIMINY_INCOMPLETE_INFORMATION.md`, `docs/JIMINY_REASONING_BUDGETS.md`, `docs/JIMINY_THREATS_TO_VALIDITY.md`, `docs/JIMINY_MANUSCRIPT_OUTLINE.md`, `docs/JIMINY_EXPERIMENTAL_PROTOCOL.md`, `docs/JIMINY_REQUIREMENTS_MATRIX.csv` | technical/scientific docs |
| Protocols/task matrices | `experiments/protocols/phase_vi_protocol.md`, `experimental_task_matrix.csv`, `phase_vib_protocol.md`, `phase_vib_task_matrix.csv` | frozen protocols |
| Experiments | `experiments/raw_results/` (30 files), `experiments/processed_results/` (11), `experiments/reference_results/` (1), `experiments/scenarios/` (161), `experiments/generators/` (2), `experiments/scripts/` (27), `experiments/configurations/` (1), `experiments/tables/` (7), `experiments/figures/` (523), `experiments/reports/` (671), `experiments/reproducibility/` (10), `experiments/README.md` | raw evidence + generated publication artifacts |
| Release docs | `CHANGELOG.md`, `JIMINY_RELEASE_NOTES.md`, `JIMINY_PRE_RELEASE_AUDIT.md`, `JIMINY_RELEASE_CANDIDATE_CHECKLIST.md`, `JIMINY_PROJECT_STATUS.md`, `JIMINY_MASTER_ROADMAP.md` | release preparation |

`docs/superpowers/plans/*.md` are already tracked and should remain tracked.

### 3.2 Proposed ignored files

- `.venv/`, `venv/`, `.env`, `.env.*` (except `.env.example`).
- `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`,
  `.coverage`, `htmlcov/`, `.tox/`, `.nox/`.
- `build/`, `dist/`, `*.egg-info/`, `*.whl`, `*.tar.gz`, `*.zip`.
- `.superpowers/` (local agent caches, session logs, ledgers).
- `.opencode/cache/`, `.opencode/logs/`, `.opencode/sessions/`.
- `node_modules/` (external plugin installations).
- Credentials/key material: `*.pem`, `*.key`, `id_rsa`, `id_ed25519`, `.netrc`,
  `credentials.json`, `secrets.json`, `*.token`, `*.secret`.
- Root-level generated Graphviz outputs (`*.png`, `*.svg`, `*.dot`), notebook
  backups, `doxygen/`, OS/IDE state.
- Stale wheel `experiments/reproducibility/dist/jiminy_engine-0.1.0-py3-none-any.whl`
  (ignored by `dist/`/`*.whl`; not proposed for tracking).

**Scientific figures are not ignored:** `.gitignore` re-includes
`docs/**/*.png` and `experiments/**/*.png|svg|dot`. Raw JSON/CSV/YAML evidence,
reproducibility manifests and scripts remain trackable.

## 4. Large-file and artifact findings

| Artifact | Size / count | Recommendation |
|---|---|---|
| `experiments/` overall | 43 MB / 1,449 files | track raw/processed/manifests/scripts/scenarios; review generated figures/reports |
| `experiments/figures/` | 19 MB / 523 files | publication figures; track or use Git LFS/Release assets if repo size matters |
| `experiments/reports/` | 20 MB / 671 files | generated scenario reports; track or distribute as release assets |
| `experiments/raw_results/` | 2.5 MB / 30 files | **track** (raw evidence) |
| `experiments/processed_results/` | 84 KB / 11 files | **track** |
| `experiments/reproducibility/` | 412 KB / 10 files | **track** manifests/scripts; exclude stale wheel |
| `notebooks/demo_COMMA_jiminy_example.ipynb` | 1.45 MB | already tracked; review LFS only if repo size becomes a concern |
| Other notebooks | 0.14–0.70 MB | already tracked |

Do not move or delete these artifacts automatically. If the repository size is a
constraint, move generated figure/report bundles to GitHub Release assets or Git
LFS after user authorization.

## 5. OpenCode and Superpowers audit

| Path | Classification | Rationale |
|---|---|---|
| `.opencode/` | **ABSENT** | no project-specific agents/commands/skills currently present |
| `opencode.json` (repo) | **ABSENT** | no project OpenCode config |
| `AGENTS.md` | **ABSENT** | no project agent instructions |
| `docs/superpowers/plans/2026-12-11-aspic-plus.md` | **TRACK** | tracked scientific development plan |
| `docs/superpowers/plans/2026-12-12-causal-reasoning-phase-iii.md` | **TRACK** | tracked scientific development plan |
| `.superpowers/` | **IGNORE** | local agent caches, ledgers and logs; inner `.gitignore` is `*` |
| `.superpowers/sdd/phase-vib/progress.md` | **IGNORE/ARCHIVE** | local execution ledger; not a release artifact |
| `~/.config/opencode/opencode.json` | **EXTERNAL_DEPENDENCY / personal config** | outside repo; contains provider/plugin config; do not track |
| `~/.config/opencode/package.json` | **EXTERNAL_DEPENDENCY** | declares `@opencode-ai/plugin` 1.19.3 |
| `~/.config/opencode/node_modules/` | **EXTERNAL_DEPENDENCY** | external plugin installation; never vendor |
| `~/.cache/opencode/packages/superpowers...` | **EXTERNAL_DEPENDENCY** | Superpowers plugin installation; never vendor |
| `~/.config/opencode/cli.json`, `opencode-notifier-state.json` | **EXTERNAL_DEPENDENCY / personal state** | local machine state; not repo content |
| Session histories/caches | **IGNORE/EXTERNAL** | not present in repo; keep outside |

No project-specific custom agents, commands or skills were found in the
repository. If added later, project-specific agents/commands/skills and
`opencode.json`/`AGENTS.md` should be **TRACK**ed; external plugins remain
external dependencies.

## 6. External development dependencies

| Dependency | Version/identifier | Handling |
|---|---|---|
| Superpowers | `superpowers@git+https://github.com/obra/superpowers.git` (git URL; no pinned version identified) | external; not vendored |
| OpenCode notifier | `@mohak34/opencode-notifier@latest` (unpinned) | external; not vendored |
| OpenCode plugin SDK | `@opencode-ai/plugin` 1.19.3 | external; not vendored |
| Runtime | `pyyaml` | declared in `pyproject.toml` |
| Optional Python | `python-sat`, `causalgraphicalmodels` (Python 3.10 shim), `numpy`, `graphviz`, `matplotlib`, `pytest` | optional/development; documented |
| Build tooling | `setuptools>=61`; `build` module not installed | wheel built with `pip wheel` |

Installation procedure: use the OpenCode package manager outside the repository;
do not commit `node_modules/`, plugin caches or personal OpenCode configuration.

## 7. Security and privacy findings

- No `.env` files were found in the repository candidate contents.
- No credential-assignment patterns (API keys, tokens, passwords, private keys,
  AWS/GitHub/Slack-style tokens) were identified in candidate files.
- No internal network addresses (RFC 1918 ranges) were identified.
- The personal OpenCode configuration outside the repo reports **0** potential
  credential assignments and provider `vllm-proxy`; its values are not reproduced
  here. It must not be tracked.
- No credentials or secrets are reproduced in this report.
- No secret was found in current tracked content; Git history was not rewritten.
  If a secret is later found in history, report it and rotate the credential; do
  not rewrite history automatically.
- Absolute machine-specific paths were found in historical reports and generated
  manifests (see §8); these are privacy/hygiene issues, not credentials.

## 8. Absolute paths and documentation review

Files containing `/home/odiseo/...` (machine-specific) include:

- `JIMINY_PHASE_V_REPORT.md`
- `JIMINY_PHASE_VI_REPORT.md`
- `ASPIC_PLUS_IMPLEMENTATION_REPORT.md`
- `ASPIC_PLUS_INDEPENDENT_AUDIT.md`
- `CAUSAL_REASONING_INDEPENDENT_AUDIT.md`
- `docs/JIMINY_RELEASE_MANIFEST.json`
- `experiments/reproducibility/final_manifest.json`
- `experiments/reproducibility/baseline_manifest.json`
- `experiments/reproducibility/environment.json`

`JIMINY_PROJECT_STATUS.md` was sanitized during preparation: its repository path
is now recorded as `<repository root>` rather than an absolute local path.
Historical documents and historical reproducibility manifests are preserved as
historical records; sanitize them only with explicit authorization. Do not
rewrite historical scientific reports silently.

Superpowers-generated plans under `docs/superpowers/plans/` are technically
relevant historical plans; they are tracked and do not appear to contain
absolute local paths. They contain no identified secrets. They are not duplicated
in `.superpowers/` (which is local execution scratch).

## 9. Version consistency

| Source | Value | Status |
|---|---|---|
| `pyproject.toml` | `0.3.0` | consistent |
| `jiminy.version.PACKAGE_VERSION` | `0.3.0` | consistent |
| `jiminy.__version__` | `0.3.0` | consistent |
| Release label | `v0.3.0-rc.1` | consistent with proposed tag |
| `README.md` | no explicit package version claim | consistent (no conflict) |
| `CHANGELOG.md` | `0.3.0-rc.1` | consistent |
| `JIMINY_RELEASE_NOTES.md` | `0.3.0-rc.1` / `0.3.0` | consistent |
| `JIMINY_PROJECT_STATUS.md`, roadmap, checklist | `0.3.0` / `v0.3.0-rc.1` | consistent |
| `CITATION.cff` | date only, no version | no conflict |

Phase VI-B execution previously used the internal label `v0.3.0-phase-vib`; the
authoritative release candidate label is now `v0.3.0-rc.1`.

Historical Phase VI artifacts retain their original values: the Phase VI
reproducibility report and the historical manifests under
`experiments/reproducibility/` record package `0.1.0` and 508 tests. They are
preserved as historical evidence; the current release candidate is `0.3.0` with
551 tests. Current release-facing manifests (`docs/JIMINY_RELEASE_MANIFEST.*` and
`experiments/reproducibility/phase_vib_manifest.json`) record `0.3.0` /
`v0.3.0-rc.1`.

## 10. Test, build and CLI results (fresh evidence)

| Check | Command | Result |
|---|---|---|
| Full regression suite | `.venv/bin/python -m pytest -q` | **551 passed, 0 skipped**, 49.59 s |
| Wheel build | `.venv/bin/python -m pip wheel . --no-deps -w /tmp/opencode/jiminy_rc1_dist` | exit 0; `jiminy_engine-0.3.0-py3-none-any.whl` |
| Wheel SHA-256 | build output | `a7943feeefe5abc4cd6e78c7e6167f2434ae7db7d59bc25211cb0262f30c2a10` |
| Clean install | isolated venv, `PYTHONPATH`/`PYTHONHOME` unset | success; only `pyyaml` + wheel |
| Package metadata | `importlib.metadata.version("jiminy-engine")` | `0.3.0` |
| Module version | `jiminy.__version__` | `0.3.0` |
| Release label | `jiminy.RELEASE_LABEL` | `v0.3.0-rc.1` |
| CLI smoke | `jiminy --help`, `validate`, `run`, `explain` | passed; `explain` exit 0 |
| sdist | `python -m build` | not run: `build` module unavailable |

Only Python 3.10.12 was available. Remote CI was not observed.

## 11. Reproducibility status

- Release manifest: `docs/JIMINY_RELEASE_MANIFEST.json`.
- Executed-code SHA-256: `2d89a92fea403716c4049c4691e41c60ce9d36e8566fe25d6820db3cc52609d0` (185 files).
- Source-tree SHA-256: `927f3ac794408faf159b594de0507a6f1f6797b492128fb72b42f7f5f9e209d9` (191 files).
- Phase VI-B raw/processed artifact hash: `55583ec42e46e0322131cb144b32b370de32aee4c9a3b90c76523c213767ca16` (7 files).
- Phase VI-B gallery hash: `ba2a801b0f18ef699427f731a877d20426b916945d7694a7a76bd6051bc19b20` (497 files).
- The manifest generator hashes source/scripts but writes the manifest outside
  the hashed scope; no self-referential hashing problem.
- The manifest records `base_commit` `3f6a759...` and a working-tree release
  description. After the authorized commits, regenerate the manifest to record
  the release commit and include it before tagging.

## 12. Capability classification

| Capability | Classification |
|---|---|
| Phase VI/VI-B implementation and regression tests | implemented and verified |
| Decision metric correction | implemented; recomputed from preserved raw records |
| Decision policies/evaluation/verification | implemented and regression-tested |
| Observation-quality and possible-world model | implemented and regression-tested |
| Reasoning coordinator and budgets | implemented and regression-tested |
| Causal caching | implemented; differential/regression-tested |
| Verification taxonomy and certificate robustness | implemented; positive witnesses only |
| Controlled ablation | experimental; 90 non-perturbation scenarios; information-regime confound |
| Runtime evaluation | experimental; single machine; no hard real-time claim |
| Visualization gallery | generated; graph-data verified; no image-snapshot parity claim |
| Clean install/version consistency | verified by execution |
| Expanded independent validation | pending/deferred |
| Process isolation for expensive operations | pending |
| Additional Python versions | pending/untested |
| Proof-complexity certificates and cryptographic authentication | pending |
| Packaged ROS 2 integration | pending (out of scope) |
| Human-subject/real-world validation | not tested |

## 13. Proposed commit strategy

A five-commit sequence by concern is proposed. It does not fabricate per-phase
history; it consolidates the prepared working tree into reviewable units. If the
user prefers minimal history, a single consolidation commit is acceptable.

### Commit 1 — repository hygiene

```bash
git add .gitignore
git commit -m "chore(repo): tighten ignore rules for caches, builds and agent data"
```

Files: `.gitignore`.

### Commit 2 — core implementation and tests

```bash
git add pyproject.toml jiminy/__init__.py jiminy/version.py \
  jiminy/causal/model.py jiminy/causal/observation.py \
  jiminy/decision/ jiminy/reasoning/ \
  jiminy/end_to_end.py jiminy/engine.py jiminy/evaluation/harness.py \
  jiminy/explanation/ jiminy/scenario/reports.py jiminy/scenario/schema.py \
  cli/main.py \
  tests/test_phase_vi.py tests/test_phase_vib_adapter.py \
  tests/test_phase_vib_certificate_robustness.py tests/test_phase_vib_decision.py \
  tests/test_phase_vib_observation.py tests/test_phase_vib_reasoning.py \
  tests/test_phase_vib_version.py
git commit -m "feat(phase-vib): consolidate decision architecture, incomplete information and bounded reasoning"
```

### Commit 3 — scientific documentation

```bash
git add JIMINY_PHASE_VI_REPORT.md JIMINY_EXPERIMENTAL_RESULTS.md \
  JIMINY_REPRODUCIBILITY_REPORT.md JIMINY_PHASE_VIB_REPORT.md \
  JIMINY_DECISION_AUDIT.md JIMINY_EXPERIMENTAL_METHOD_AUDIT.md \
  JIMINY_PHASE_VIB_EXPERIMENTAL_RESULTS.md JIMINY_RUNTIME_READINESS_REPORT.md \
  JIMINY_VISUALIZATION_GALLERY.md \
  docs/JIMINY_DECISION_MODEL.md docs/JIMINY_VERIFICATION_ARCHITECTURE.md \
  docs/JIMINY_VISUAL_GRAMMAR.md docs/JIMINY_REASONING_COORDINATOR.md \
  docs/JIMINY_INCOMPLETE_INFORMATION.md docs/JIMINY_REASONING_BUDGETS.md \
  docs/JIMINY_THREATS_TO_VALIDITY.md docs/JIMINY_MANUSCRIPT_OUTLINE.md \
  docs/JIMINY_EXPERIMENTAL_PROTOCOL.md docs/JIMINY_REQUIREMENTS_MATRIX.csv \
  experiments/protocols/phase_vi_protocol.md \
  experiments/protocols/experimental_task_matrix.csv \
  experiments/protocols/phase_vib_protocol.md \
  experiments/protocols/phase_vib_task_matrix.csv
git commit -m "docs(science): add Phase VI/VI-B audits, protocols, reports and matrices"
```

### Commit 4 — experimental evidence and reproducibility artifacts

```bash
git add experiments/README.md experiments/configurations experiments/generators \
  experiments/scenarios experiments/scripts experiments/tables \
  experiments/raw_results experiments/processed_results experiments/reference_results \
  experiments/figures experiments/reports \
  experiments/reproducibility/*.json experiments/reproducibility/*.md \
  experiments/reproducibility/*.sh \
  docs/JIMINY_RELEASE_MANIFEST.json docs/JIMINY_RELEASE_MANIFEST.md
git commit -m "test(experiments): add reproducible Phase VI/VI-B evidence, figures and manifests"
```

The stale `experiments/reproducibility/dist/jiminy_engine-0.1.0-...whl` is ignored
and must not be staged. The current Phase VI-B wheel was built outside the repo.

### Commit 5 — release documentation

```bash
git add CHANGELOG.md JIMINY_RELEASE_NOTES.md JIMINY_PRE_RELEASE_AUDIT.md \
  JIMINY_RELEASE_CANDIDATE_CHECKLIST.md JIMINY_PROJECT_STATUS.md \
  JIMINY_MASTER_ROADMAP.md
git commit -m "chore(release): prepare v0.3.0-rc.1 release candidate documentation"
```

### Explicitly excluded from all commits

- `Example.md`
- `notebooks/Example.py`
- `scenarios/jair_alt.yaml`
- `.superpowers/` and any local agent/session/cache data
- `.venv/`, `build/`, `dist/`, wheels, caches
- `experiments/reproducibility/dist/*.whl`

Do not use `git add .`. Review `git status --short` and `git diff --cached` after
each staging step.

## 14. Proposed tag

Tag does not exist. After the authorized commits, verify and create:

```bash
git tag -l v0.3.0-rc.1
git tag -a v0.3.0-rc.1 -m "JIMINY 0.3.0 release candidate — Phase VI-B scientific hardening, decision architecture and runtime readiness"
git show v0.3.0-rc.1
```

Do not push the tag without explicit authorization:

```bash
# only after authorization
git push origin v0.3.0-rc.1
```

## 15. Files requiring manual review

- User-owned: `Example.md`, `notebooks/Example.py`, `scenarios/jair_alt.yaml`.
- Historical reports/manifests with absolute machine paths (§8).
- Large generated figure/report bundles (19 MB + 20 MB): track, LFS or Release
  assets decision.
- Stale wheel in `experiments/reproducibility/dist/` (do not track; deletion
  requires authorization).
- `docs/superpowers/plans/*.md`: already tracked historical plans; review for
  obsolete/duplicated content only if desired.
- `.superpowers/sdd/phase-vib/progress.md`: local ledger; archive or ignore.
- All newly created Phase VI/VI-B reports and audits: confirm scientific wording
  and claims before release.

## 16. Remaining limitations and release blockers

### Blockers requiring user action

1. Explicit authorization to commit, tag and (optionally) push.
2. Review of pre-existing user-owned files and whether they belong in the repo.
3. Decision on large generated artifacts (track as-is, Git LFS, or Release
   assets) and on the stale wheel.
4. Decision on sanitizing absolute machine paths in current release documents
   and generated manifests.

### Known limitations (not blockers)

- Simulated scenarios only; no real-world robot or human-subject evidence.
- Phase VI-B protocol frozen but not externally pre-registered.
- Argumentative justification remains framework-internal.
- Only Python 3.10.12 was available; additional versions untested.
- `build` module unavailable; sdist not built.
- Remote CI not observed.
- Proof-complexity certificates, cryptographic authentication, packaged ROS 2,
  process isolation and expanded independent validation remain pending.
- No hard real-time guarantee; no universal safety guarantee.

## 17. Proposed release actions (not executed)

```bash
# after explicit authorization and review
git status --short
git diff --cached
git commit ...   # per §13
git tag -l v0.3.0-rc.1
git tag -a v0.3.0-rc.1 -m "JIMINY 0.3.0 release candidate — Phase VI-B scientific hardening, decision architecture and runtime readiness"
# git push origin feature/causal-reasoning-phase-iii   # only with authorization
# git push origin v0.3.0-rc.1                          # only with authorization
```

No commit, tag, push, reset, clean or history rewrite was executed.
