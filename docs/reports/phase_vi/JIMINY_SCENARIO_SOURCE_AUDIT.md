# JIMINY scenario source audit — Phase VI-C.1

This is the top-level audit deliverable for Phase VI-C.1. The detailed,
scenario-by-scenario audit is in [`docs/SCENARIO_SOURCE_AUDIT.md`](docs/SCENARIO_SOURCE_AUDIT.md).

## Summary

- All ten requested original YAML sources are present in `scenarios/`.
- All ten load through the public legacy parser
  `jiminy.yaml_loader.load_scenario`.
- None validates against schema v1; they are normative-only sources without
  causal models, candidate actions or outcome variables.
- Original files were not modified. Their SHA-256 values are printed by the
  notebooks.
- Three documented derived schema-v1 scenarios were added under
  `notebooks/12_scenario_gallery/scenarios/` for causal and decision
  demonstrations:
  - `agrobot_decision.yaml`
  - `smart_speaker_counterfactual.yaml`
  - `multirobot_security.yaml`

## Key findings

| Source | Finding |
|---|---|
| `jair.yaml` | Near-duplicate of `jair_base.yaml`; `i_no_threat` unreachable; asymmetric contrariety edges. |
| `jair_base.yaml` | Near-duplicate of `jair.yaml`; same semantics. |
| `jair_authority.yaml` | Clean authority-escalation scenario; no head priorities. |
| `demo_COMMA2026_jair.yaml` | Shares norms with the JAIR sources but differs in authority and contrariety; comment claims symmetry but data is not fully symmetric. |
| `jair_alt.yaml` | `r2` uses undefined `i1`; `c4` uses literal `not-w3`; precedence conclusions are not interpreted as priorities; no authority. |
| `jiminy.yaml` | No authority; no observed-danger fact or causal model. |
| `jiminy_extended.yaml` | 52 norms; `ChildProtection` and `Ethics` lack authority; several asymmetric contrariety edges. |
| `candy_unified.yaml` | Legacy head priorities and `contraries` syntax; no authority; illustrative interaction model. |
| `smoke_alarm.yaml` | Legacy sections; alarm availability `w4` is not used by any norm. |
| `agrobot.yaml` | Empty-body `M2` rule is vacuously true; legacy head priorities, no authority, no causal model. |

## Adaptations

- Causal and decision demonstrations use documented derived schema-v1 files.
- Context variations use runtime fact selections; original YAML remains
  immutable.
- Missing authority is displayed as `UNAVAILABLE`, never as zero.
- Source defects are reported, not silently repaired.

## Mapping

| Notebook | Primary source | Derived source |
|---|---|---|
| C01 | `jair.yaml` | — |
| C02 | `jair_authority.yaml` | — |
| C03 | `jair_base.yaml` | — |
| C04 | `demo_COMMA2026_jair.yaml` | — |
| C05 | `jair_alt.yaml` | — |
| C06 | `jiminy.yaml` | — |
| C07 | `jiminy_extended.yaml` | — |
| C08 | `candy_unified.yaml` | — |
| C09 | `smoke_alarm.yaml` | — |
| C10 | `agrobot.yaml` | `agrobot_decision.yaml` |
| C11 | — | `multirobot_security.yaml` |
| E01 | `jair_base.yaml` | `smart_speaker_counterfactual.yaml` |
| E02 | `jiminy_extended.yaml` | — |
| E03 | `candy_unified.yaml` | — |
| E04 | `agrobot.yaml` | `agrobot_decision.yaml` |

## Verdict

The source audit is complete. The gallery preserves the historical corpus and
documents every required adaptation and known semantic defect.
