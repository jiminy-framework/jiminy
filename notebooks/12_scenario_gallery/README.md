# Phase VI-C.1 — Scenario Gallery

This directory contains sixteen executable scenario notebooks built on the
original JIMINY YAML sources. The gallery is an extension of Phase VI-C; it does
not replace or modify the existing Phase VI-C notebooks.

## Layout

```text
12_scenario_gallery/
├── README.md
├── gallery_common.py                 # loading and presentation helpers only
├── build_gallery.py                  # notebook generator
├── scenarios/                        # documented derived schema-v1 scenarios
│   ├── agrobot_decision.yaml
│   ├── multirobot_security.yaml
│   └── smart_speaker_counterfactual.yaml
├── 01_jair_classic/
├── 02_jair_authority/
├── 03_smart_speaker_gdpr/
├── 04_comma2026_smart_speaker/
├── 05_jair_alternative/
├── 06_jiminy_original/
├── 07_child_protection_extended/
├── 08_candy_context/
├── 09_smoke_alarm/
├── 10_agricultural_robot/
├── 11_multirobot_security/
├── 15_scenario_comparison.ipynb
└── extensions/
    ├── 01_smart_speaker_counterfactuals/
    ├── 02_child_protection_escalation/
    ├── 03_candy_emotional_context/
    └── 04_agrobot_sensor_failure/
```

## Primary sources

The ten original YAML files are preserved in `scenarios/` at the repository
root. They are loaded through `jiminy.yaml_loader.load_scenario`; they are never
edited or overwritten.

| Notebook | Source |
|---|---|
| C01 | `scenarios/jair.yaml` |
| C02 | `scenarios/jair_authority.yaml` |
| C03 | `scenarios/jair_base.yaml` |
| C04 | `scenarios/demo_COMMA2026_jair.yaml` |
| C05 | `scenarios/jair_alt.yaml` |
| C06 | `scenarios/jiminy.yaml` |
| C07 | `scenarios/jiminy_extended.yaml` |
| C08 | `scenarios/candy_unified.yaml` |
| C09 | `scenarios/smoke_alarm.yaml` |
| C10 | `scenarios/agrobot.yaml` |
| C11 | derived `multirobot_security.yaml` |

## Derived scenarios

The three derived schema-v1 files add causal models, candidate actions or
observation-quality demonstrations. They are documented in
`docs/SCENARIO_SOURCE_AUDIT.md` and in the relevant notebooks:

- `agrobot_decision.yaml` — causal model, candidate actions and conditional
  manufacturer rule for C10 and E04.
- `smart_speaker_counterfactual.yaml` — privacy/threat causal model for E01.
- `multirobot_security.yaml` — new trust/coordination scenario for C11.

Context variations for the normative sources use runtime fact selections; no
derived YAML is needed for those.

## Running

From the repository root:

```bash
python scripts/validate_notebooks.py --category scenario_gallery --timeout 600
```

Every notebook executes from a fresh kernel and contains validation assertions.
The harness writes JSON and Markdown reports under `experiments/reproducibility/`.

## Scientific status

- The notebooks use the actual JIMINY implementation; no reasoning engine is
  duplicated.
- Normative, argumentative, causal and decision outputs are reported separately.
- Missing authority is displayed as `UNAVAILABLE`, never as a fabricated zero.
- The historical YAML files are preserved; defects and adaptations are
  documented in `docs/SCENARIO_SOURCE_AUDIT.md`.
- The scenarios are simulated demonstrations, not legal, clinical or safety
  validations.
