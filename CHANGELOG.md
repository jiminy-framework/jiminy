# Changelog

All notable changes to JIMINY are recorded here. This project follows a
release-candidate label for pre-release tags and a PEP 440 package version for
the Python distribution.

## [0.3.1-rc.1] — 2026-12-14

Remediation release candidate superseding the withdrawn `v0.3.0-rc.1`. There is
no scientific or behavioural change to the engine; this release corrects
release-process defects found when the `v0.3.0-rc.1` commit was checked against
`JIMINY_PRE_RELEASE_AUDIT.md`.

### Fixed

- Pre-existing user-owned files (`Example.md`, `notebooks/Example.py`,
  `scenarios/jair_alt.yaml`) are no longer version-controlled. They remain on
  disk and are ignored; they had been included in the withdrawn `v0.3.0-rc.1`
  commit without explicit authorization.
- The release manifest now records the release commit and the verified test
  result before tagging, as required by the pre-release audit (§11).
- Release-state documents (release notes, checklist, project status, roadmap)
  now record the actual commit/tag/push state instead of the preparation state.
- The withdrawn `v0.3.0-rc.1` tag is replaced by `v0.3.1-rc.1`.

### Changed

- Package version `0.3.1` (PEP 440); release label/tag `v0.3.1-rc.1`. Phase
  suffixes remain confined to the release label.

## [0.3.0-rc.1] — 2026-12-13

Release candidate for JIMINY 0.3.0. Phase VI-B scientific hardening, decision
architecture and runtime readiness. No new reasoning paradigm was introduced.

### Added

- Explicit, versioned decision-policy interface with historical
  `pareto_unique`, `lexicographic` and `abstain` policies preserved, plus
  `norm_first`, `safety_first`, `causal_effectiveness_first`,
  `argumentation_first`, `risk_aware` and `conservative`.
- Explicit candidate evaluation (`CandidateEvaluation`) covering applicability,
  feasibility, normative permission/prohibition/obligations/violations,
  argumentative status, predicted outcome, risk, stakeholder preferences,
  evidence quality and reasoning completeness.
- Decision verification: criteria/frontier recomputation, admissibility, policy
  conformance and optimality (only with all alternatives evaluated).
- Observation-quality model: `KNOWN`, `UNKNOWN`, `UNCERTAIN`, `CONFLICTING`,
  `STALE`, `UNAVAILABLE`, `INVALID`; finite possible-world evaluation.
- Reasoning coordinator with separate fast prospective and deep retrospective
  paths and independently requestable expensive stages.
- Explicit reasoning budgets and statuses (`COMPLETE`, `PARTIAL`, `TIMEOUT`,
  `RESOURCE_LIMIT`, `INCONCLUSIVE`, `FAILED`).
- Verification taxonomy for explanation records (structural, content integrity,
  semantic, certificate, search completeness, empirical, policy conformance).
- Expanded certificate-robustness regressions, including semantic tampering with
  recomputed content hashes.
- Phase VI-B experimental artifacts: corrected decision-metric recomputation,
  controlled ablation, runtime evaluation, visualization gallery and
  reproducibility manifest.
- Persistent Phase VI-B reports, audits, protocols and task/requirements matrices.

### Changed

- Candidate evaluation is separated from action selection; decisions record
  policy identifier/version, rationale, rejected alternatives and unavailable
  information.
- Causal model caches topological order, hash and bounded structural
  evaluations; cache invalidation is explicit.
- Release/version policy: package version `0.3.0` (PEP 440); release candidate
  label `v0.3.0-rc.1`. Phase/release suffixes are not package versions.
- `.gitignore` refined to ignore local caches, virtual environments, build and
  distribution artifacts, agent caches and credentials while preserving
  scientific figures and experimental evidence.

### Fixed

- Phase VI decision metrics: abstentions are no longer counted as normatively
  acceptable or as avoidable adverse outcomes of a selected action. Corrected
  selected-only rates are reported with explicit denominators.
- Decision explanations are verified against the declared policy rather than
  checking policy presence only.
- Missing information is recorded as `UNAVAILABLE`/`INCONCLUSIVE`, not imputed as
  false or zero.

### Security

- No credentials, API keys, access tokens or private keys were identified in the
  repository candidate contents during the pre-release audit.
- `.gitignore` excludes local environment files, key material and personal agent
  configuration.
- External OpenCode/Superpowers plugins are not vendored; they remain external
  dependencies.

### Known limitations

- The benchmark is simulated; no real-world robot or human-subject evidence.
- The Phase VI-B protocol was frozen but not externally pre-registered.
- Argumentative justification remains framework-internal.
- Only Python 3.10.12 was available for clean-install verification.
- Remote CI was not observed.
- Proof-complexity certificates, cryptographic authentication, packaged ROS 2
  integration, process isolation for expensive searches and expanded independent
  validation remain pending.
