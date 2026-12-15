# JIMINY 0.3.1 Release Candidate — Release Notes

**Release candidate:** `v0.3.1-rc.1`
**Package version:** `0.3.1`
**Status:** tagged as annotated `v0.3.1-rc.1` and pushed; supersedes the
withdrawn `v0.3.0-rc.1`. No GitHub release was created.

## Summary

This release candidate consolidates Phase VI-B: scientific hardening, decision
architecture and runtime readiness. It does not add a new reasoning paradigm.
The principal scientific correction is the decision-metric audit: Phase VI
abstentions were counted as normatively acceptable and as avoidable adverse
outcomes; corrected selected-only rates are reported with explicit denominators.

## Remediation since v0.3.0-rc.1

The `v0.3.0-rc.1` commit did not satisfy `JIMINY_PRE_RELEASE_AUDIT.md`: it
included the pre-existing user-owned files that the audit excludes from all
commits, and the release manifest was not regenerated to record the release
commit before tagging. This release corrects both defects and updates the
release-state documents. The `v0.3.0-rc.1` tag was deleted locally and remotely.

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
| Wheel build | `jiminy_engine-0.3.1-py3-none-any.whl` built with `pip wheel` |
| Clean install | isolated venv with only `pyyaml`; import and CLI smoke passed |
| Package/module version | `0.3.1` / `0.3.1` |
| Release label | `v0.3.1-rc.1` |
| Executed-code SHA-256 | `5cfe2c44602755a82dba7acd12fec8153f6897ed4a7f452a1ea0aa32b32a3d4c` (185 files) |
| Source-tree SHA-256 | `99edf6946547bdff007184d36111416de53c544ad5eddc227f2214a8b40bca82` (191 files) |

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

- The package version is `0.3.1`; phase suffixes belong only to release labels.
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

## Release actions

- Commit, annotated tag `v0.3.1-rc.1` and push: performed.
- GitHub release: not created.
- Withdrawn tag `v0.3.0-rc.1`: deleted locally and remotely.
