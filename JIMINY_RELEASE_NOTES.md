# JIMINY 0.3.0 Release Candidate — Release Notes

**Release candidate:** `v0.3.0-rc.1`
**Package version:** `0.3.0`
**Status:** prepared, not tagged or released. No commit, tag, push or GitHub
release was performed during preparation.

## Summary

This release candidate consolidates Phase VI-B: scientific hardening, decision
architecture and runtime readiness. It does not add a new reasoning paradigm.
The principal scientific correction is the decision-metric audit: Phase VI
abstentions were counted as normatively acceptable and as avoidable adverse
outcomes; corrected selected-only rates are reported with explicit denominators.

## Highlights

- **Decision architecture:** candidate evaluation separated from selection;
  versioned policy interface; explicit rationale and rejected alternatives;
  decision verification (admissibility vs optimality vs policy conformance).
- **Incomplete information:** explicit observation qualities; unknown is never
  false; invalid inputs rejected; finite possible worlds; explicit
  inconclusive/resource-limit results; conservative decisions only under an
  explicit external policy.
- **Bounded reasoning:** fast/deep coordinator; independent expensive stages;
  explicit budgets and statuses; incomplete search never presented as complete.
- **Verification:** taxonomy separating structural, content, semantic,
  certificate, completeness, empirical and policy-conformance checks; expanded
  certificate tampering tests.
- **Causal performance:** bounded caching of topological order, hash and
  structural evaluations; exact results preserved.
- **Visualization:** unified gallery covering twelve views plus abstention,
  incomplete, failed and inconclusive examples; JSON is authoritative.

## Verification evidence

| Check | Result |
|---|---|
| Full regression suite | **551 passed, 0 skipped** (`.venv/bin/python -m pytest -q`) |
| Wheel build | `jiminy_engine-0.3.0-py3-none-any.whl` built with `pip wheel` |
| Clean install | isolated venv with only `pyyaml`; import and CLI smoke passed |
| Package/module version | `0.3.0` / `0.3.0` |
| Release label | `v0.3.0-rc.1` |
| Executed-code SHA-256 | `2d89a92fea403716c4049c4691e41c60ce9d36e8566fe25d6820db3cc52609d0` (185 files) |
| Source-tree SHA-256 | `927f3ac794408faf159b594de0507a6f1f6797b492128fb72b42f7f5f9e209d9` (191 files) |

The `build` module was unavailable, so an sdist was not built; the wheel was
built with `pip wheel`. Only Python 3.10.12 was available. Remote CI was not
observed.

## Artifacts

- Corrected decision-metric audit:
  `experiments/raw_results/phase_vib/decision_eval_vib.json`.
- Controlled ablation over 90 non-perturbation scenarios:
  `experiments/raw_results/phase_vib/controlled_ablation.json`.
- Runtime evaluation:
  `experiments/raw_results/phase_vib/runtime_eval.json`.
- Visualization gallery:
  `experiments/figures/gallery/index.json`.
- Reproducibility manifest:
  `experiments/reproducibility/phase_vib_manifest.json`.
- Release manifest:
  `docs/JIMINY_RELEASE_MANIFEST.json`.

## Upgrade notes

- The package version is `0.3.0`; phase suffixes belong only to release labels.
- Historical Phase VI raw results are preserved unchanged; Phase VI-B results are
  separate.
- Existing decision policy identifiers and versions are preserved; new policies
  are additive.
- The `.gitignore` now excludes local caches, build artifacts, credentials and
  agent session data while retaining scientific figures and experimental
  evidence.

## Known limitations

- Simulated scenarios only; no real-world robot or human-subject evidence.
- No externally pre-registered protocol.
- Argumentative justification is framework-internal.
- Only Python 3.10.12 was tested for clean install.
- Remote CI not observed.
- Proof-complexity certificates, cryptographic authentication, packaged ROS 2
  integration, process isolation and expanded independent validation remain
  pending.

## Release actions not taken

No commit, annotated tag, push or GitHub release was performed. These require
explicit user authorization after reviewing `JIMINY_PRE_RELEASE_AUDIT.md`.
