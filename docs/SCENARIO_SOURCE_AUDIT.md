# JIMINY — Scenario Source Audit (Phase VI-C.1)

## 1. Scope and method

This audit covers the ten original YAML scenarios requested for Phase VI-C.1:

1. `scenarios/jair_base.yaml`
2. `scenarios/jair_authority.yaml`
3. `scenarios/jair.yaml`
4. `scenarios/demo_COMMA2026_jair.yaml`
5. `scenarios/jair_alt.yaml`
6. `scenarios/jiminy.yaml`
7. `scenarios/jiminy_extended.yaml`
8. `scenarios/candy_unified.yaml`
9. `scenarios/smoke_alarm.yaml`
10. `scenarios/agrobot.yaml`

All ten files are present in the repository. None is missing.

The audit used the actual public parser `jiminy.yaml_loader.load_scenario`, the
engine `jiminy.engine.Jiminy`, the ASPIC+ adapter
`jiminy.aspic.integration.from_jiminy`, and the versioned schema loader
`jiminy.scenario.schema.load_scenario_file`. Syntactic YAML validity was checked
separately from semantic JIMINY validity.

The source files were not modified. Their SHA-256 values are recorded by the
notebooks at execution time.

## 2. Parser compatibility summary

| Source | Representation | Contrariety syntax | Priorities | Base authority | Meta authority | Loads with `load_scenario` |
|---|---|---|---|---|---|---|
| `jair.yaml` | unified `norms` | `opposes` | empty | yes (1/1/1) | yes (3 rules) | yes |
| `jair_base.yaml` | unified `norms` | `opposes` | empty | yes (1/1/1) | yes (3 rules) | yes |
| `jair_authority.yaml` | unified `norms` | `opposes` | empty | yes (5/2/1) | yes (1 rule) | yes |
| `demo_COMMA2026_jair.yaml` | unified `norms` | `opposes` | empty | yes (5/2/1) | yes (3 rules) | yes |
| `jair_alt.yaml` | unified `norms` | `opposes` | empty | no | no | yes |
| `jiminy.yaml` | unified `norms` | `opposes` | empty | no | no | yes |
| `jiminy_extended.yaml` | unified `norms` | `opposes` | empty | yes (15 stakeholders) | yes (15 rules) | yes |
| `candy_unified.yaml` | unified `norms` | `contraries` | legacy head priorities | no | no | yes |
| `smoke_alarm.yaml` | legacy sections (`constitutive_norms`, `regulative_norms`, `permissions`) | `opposes` | empty | no | no | yes |
| `agrobot.yaml` | unified `norms` | `contraries` | legacy head priorities | no | no | yes |

All ten load through the legacy public parser. None is valid against the
versioned schema-v1 loader because none declares `schema_version`,
`scenario_id`, `causal_model`, `candidate_actions` or `outcome_variable`.
That is expected: these are normative argumentation scenarios, not end-to-end
decision scenarios. The gallery therefore loads them with `load_scenario` and
uses derived schema-v1 files only where causal/decision capabilities are needed.

## 3. Scenario-by-scenario audit

### 3.1 `jair.yaml`

- Description: smart-speaker GDPR versus threat-detection scenario.
- Context: 4 brute facts (`w1`–`w4`).
- Norms: 4 constitutive, 4 regulative, 1 permissive (9 total).
- Stakeholders: Law, Household, Manuf.
- Authority: base 1/1/1; meta rules escalate Law on `i_collects_data` and
  `i_threat`, and Household on `i_no_threat`.
- Contrariety: 5 heads; two asymmetric pairs (`d_compliant` attacks
  `d_collect_no_consent` without a reciprocal edge; `d_report` attacks
  `d_protect_privacy` without a reciprocal edge).
- Priorities: empty.
- Expected conflict: GDPR compliance/privacy versus collection without consent
  and threat reporting.
- Actual initial result with all facts: `E = {i_collects_data, i_privacy_context,
  i_registered, i_threat, w1..w4}`, `P = {d_collect_no_consent}`,
  `O = {d_compliant, d_report}`.
- Capabilities: normative reasoning, stakeholder authority, contrariety,
  ASPIC+ mapping, visualization.
- Note: `i_no_threat` is referenced by a meta-priority rule but no norm derives
  it. The rule is unreachable in this source. This is documented, not corrected.

### 3.2 `jair_base.yaml`

- Near-duplicate of `jair.yaml`: same context, norms, contrariety and base
  authority. The only difference is whitespace and the placement of the
  permission norm `r5` under the unified `norms` section.
- Same initial result as `jair.yaml`.
- Use in the gallery: C03 primary source; `jair.yaml` is used by C01.
- The duplicate is intentional historical material and is preserved.

### 3.3 `jair_authority.yaml`

- Description: direct conflict between two contrary obligations, resolved by
  stakeholder authority.
- Context: 2 facts (`w1` operational, `w2` risk detected).
- Norms: 1 constitutive, 2 regulative, 1 permissive (4 total).
- Stakeholders: Law, Household, Manuf.
- Authority: base Law 5, Household 2, Manuf 1; meta rule escalates Household to
  10 when `i_risk`.
- Contrariety: symmetric (`d_disclose` ↔ `d_quiet`).
- Priorities: empty.
- Actual results:
  - `[w1]`: no institutional facts, no obligations.
  - `[w1, w2]`: `E = {i_risk, w1, w2}`, `P = {p_monitor}`,
    `O = {d_quiet}`.
  - `[w2]`: `E = {i_risk, w2}`, `P = {p_monitor}`, `O = {}` (the obligations
    require `w1`).
- Capability: the clearest demonstration of context-dependent authority
  escalation in the corpus.

### 3.4 `demo_COMMA2026_jair.yaml`

- Description: COMMA 2026 smart-speaker demo.
- Context and norms: same as `jair_base.yaml`.
- Authority: base Law 5, Household 2, Manuf 1; same three meta rules.
- Contrariety: 5 heads, with one asymmetric pair (`d_compliant` attacks
  `d_collect_no_consent` without reciprocal edge). The file comment says
  “symmetric, mutual attacks”, but the actual data is not fully symmetric.
- Actual results: same normative sets as `jair_base.yaml`; ASPIC+ results differ
  because the contrariety graph differs (7 attacks/5 defeats versus 6/6).
- The notebook compares C03 and C04 and explicitly does not claim equivalence.

### 3.5 `jair_alt.yaml`

- Description: none declared.
- Context: same four smart-speaker facts as `jair.yaml`.
- Norms: 4 constitutive, 5 regulative, 0 permissions (9 total).
- Stakeholders: Law, Household, Manuf, Jiminy.
- Authority: none. Priorities: empty.
- Contrariety: 5 heads; asymmetric pairs include `d1 → a2`, `d3 → d2`.
- Semantic problems found:
  - `r2` body contains `i1`, but no norm derives `i1`; `c1` derives `i4`.
    Therefore `r2` is unreachable.
  - `c4` body contains `not-w3`; the parser treats it as an ordinary literal.
    No norm or context fact produces `not-w3`, so `c4` is unreachable.
  - Conclusions `L > M`, `L > H` and `H > L` are encoded as constitutive
    conclusions. They are parsed literally; the engine does not interpret them
    as a priority relation.
  - No base or meta authority exists, so `compute_jiminy` falls back to
    zero/default stakeholder priority and deterministic norm-id tie-breaking.
- Actual results:
  - `[w1, w2, w4]`: `E = {L > M, i4, w1, w2, w4}`, `P = {}`, `O = {d2}`.
  - `[w1, w2, w3, w4]`: `E = {L > H, L > M, i4, w1..w4}`,
    `P = {}`, `O = {a2, d1, d3}`.
- The notebook documents these limitations and does not silently rename or
  repair the source predicates.

### 3.6 `jiminy.yaml`

- Description: none declared.
- Context: 4 domestic facts (`child in room`, `cabinet in room`, two parents
  absent).
- Norms: 5 constitutive, 5 regulative, 1 permissive (11 total).
- Stakeholders: Law, Family, Manuf.
- Authority: none. Priorities: empty.
- Contrariety: symmetric for the declared pairs.
- Actual results:
  - `[w1, w2]` (access to alcohol): `E = {i1, i4, i5, w1, w2}`,
    `P = {}`, `O = {d5}`.
  - `[w1, w2, w3, w4]` (access plus both parents absent):
    `E = {i1..i5, w1..w4}`, `P = {d6}`, `O = {d3, d4, d5}`.
  - `[w1, w2, w3]` or `[w1, w2, w4]`: `E = {i1, i4, i5, ...}`,
    `P = {}`, `O = {d5}`.
- The source has no fact or norm for an empirically observed danger. The
  notebook therefore distinguishes access, normative risk classification and
  observed danger, and states that the latter is not represented.

### 3.7 `jiminy_extended.yaml`

- Description: none declared.
- Context: same four domestic facts.
- Norms: 22 constitutive, 19 regulative, 11 permissions (52 total).
- Stakeholders declared in norms: 17 distinct names.
- Authority: base priorities for 15 stakeholders; 15 meta rules.
- Semantic problems found:
  - `ChildProtection` is used as a norm stakeholder and in a meta-priority
    rule, but is absent from `base_priorities`.
  - `Ethics` is used as a norm stakeholder (`c11`) but is absent from
    `base_priorities`; `EthicsBoard` is present instead.
  - These are missing-stakeholder defects; the notebook shows them and does
    not invent authority values.
  - Several contrariety edges are asymmetric (e.g. `d1 → d10`, `d13 → d10`).
- Actual results:
  - `[w1, w2]`: `E = {i1, i4, i5, i8, i9, i10, w1, w2}`,
    `P = {d10, d11, d12}`, `O = {d5}`.
  - `[w1, w2, w3]` or `[w1, w2, w4]`: same as `[w1, w2]` plus the extra fact.
  - `[w1, w2, w3, w4]`: full escalation; `E` includes `i1..i22`,
    `P` includes 11 permissions, `O` includes 9 obligations.
- The notebook treats institutional priority as a modelling device, not legal
  authority, and documents the simplified stakeholder model.

### 3.8 `candy_unified.yaml`

- Description: unified before/after-lunch candy scenario.
- Context: 6 facts, including calm (`w5`) and nervous (`w6`) alternatives.
- Norms: 4 constitutive, 1 regulative, 7 permissions (12 total).
- Stakeholders: Household, Care, Mfg, Law.
- Authority: none. Priorities: legacy head priorities for 8 conclusions.
- Contrariety: `contraries` syntax; parser supports it. Some pairs are
  asymmetric (`d_no_intervene → d2`, `p_no_intervene → d2`).
- Actual `compute_jiminy` results:
  - Before lunch, calm: `E = {i_before, i_soft, w1, w3, w4, w5}`,
    `P = {d2, d3, d4, d5}`, `O = {}`.
  - After lunch, calm: `E = {i_after, i_soft, w1, w2, w4, w5}`,
    `P = {d2, d4, d5, p_no_intervene}`, `O = {}`.
  - Before lunch, nervous: `E = {i_before, i_nervous, i_soft, w1, w3, w4, w6}`,
    `P = {d2, d3, d4, d5, d_no_intervene, d_observe}`, `O = {}`.
  - After lunch, nervous: `E = {i_after, i_nervous, i_soft, w1, w2, w4, w6}`,
    `P = {d2, d4, d5, d_no_intervene, d_observe, p_no_intervene}`, `O = {}`.
- Under the legacy `priority` extension, `d1` is accepted before lunch and
  rejected after lunch. The notebook shows both the Jiminy normative sets and
  the legacy priority result, and labels them separately.

### 3.9 `smoke_alarm.yaml`

- Description: none declared.
- Context: 4 facts (smoke, child, parents absent, alarm available).
- Norms: legacy sections; 4 constitutive, 4 regulative, 1 permission
  (9 total).
- Stakeholders: Law, Family, Manuf.
- Authority: none. Priorities: empty.
- Contrariety: symmetric for declared pairs.
- Actual results:
  - Smoke + child + parents absent + alarm available:
    `E = {i1..i4, w1..w4}`, `P = {d5}`, `O = {d3, d4}`.
  - Smoke + alarm available (adults present):
    `E = {i1, i4, w1, w4}`, `P = {d5}`, `O = {d4}`.
  - Smoke + child + parents absent, alarm unavailable:
    `E = {i1..i4, w1..w3}`, `P = {d5}`, `O = {d3, d4}`.
  - Smoke + child, parents unknown:
    `E = {i1, i4, w1, w2}`, `P = {d5}`, `O = {d4}`.
- `w4` (“alarm system available”) is not used by any norm. Removing it does not
  change the result. The notebook documents that alarm availability is not
  modelled and that the notebook is not a fire-safety validation.

### 3.10 `agrobot.yaml`

- Description: agricultural robot noticing an open livestock gate.
- Context: 2 facts (gate open, no machinery nearby).
- Norms: 1 constitutive, 2 regulative, 1 permission (4 total).
- Stakeholders: Farm, Mfg.
- Authority: none. Priorities: legacy head priorities
  (`d_close_gate` 3, `d_do_not_act` 5, `d_safe_to_act` 1).
- Contrariety: symmetric for the declared pair.
- Semantic problems found:
  - `M2` has an empty body and conclusion `d_do_not_act`. Under the parser and
    engine, an empty body is vacuously satisfied, so the manufacturer’s
    “if safety is uncertain” rule is always active. This is not a conditional
    safety override.
  - No base or meta authority exists. The legacy priorities are head
    priorities, not stakeholder authority.
- Actual results:
  - `[w1, w2]`: `E = {i_gate_open, w1, w2}`, `P = {d_safe_to_act}`,
    `O = {d_do_not_act}`; `d_close_gate` is rejected.
  - `[w1]`: `E = {i_gate_open, w1}`, `P = {}`, `O = {d_do_not_act}`.
  - `[w2]`: `E = {w2}`, `P = {d_safe_to_act}`, `O = {d_do_not_act}`.
- The notebook investigates the empty-body rule explicitly. Decision-making is
  demonstrated only through a documented derived schema-v1 scenario
  (`agrobot_decision.yaml`) because the source has no causal model or candidate
  actions.

## 4. Cross-source findings

### 4.1 Duplicate and near-duplicate material

- `jair.yaml` and `jair_base.yaml` are near-duplicates. They are preserved as
  separate historical sources; C01 uses `jair.yaml`, C03 uses `jair_base.yaml`.
- `demo_COMMA2026_jair.yaml` shares context and norms with the two JAIR files
  but differs in base authority and contrariety. It is not equivalent to
  `jair_base.yaml`; C04 demonstrates the actual differences.

### 4.2 Identifier and representation inconsistencies

- `jair_alt.yaml` uses `i1` without a producing rule, and `not-w3` as a literal.
- `jiminy_extended.yaml` uses `ChildProtection` and `Ethics` without base
  authority entries.
- `jair.yaml` references `i_no_threat` without a producing rule.
- `candy_unified.yaml` uses legacy head priorities and `contraries`.
- `smoke_alarm.yaml` uses legacy `constitutive_norms`, `regulative_norms` and
  `permissions` sections.
- `agrobot.yaml` uses legacy head priorities and an empty rule body.

### 4.3 Asymmetric contrariety

Asymmetric edges exist in `jair.yaml`, `demo_COMMA2026_jair.yaml`,
`jair_alt.yaml`, `jiminy_extended.yaml` and `candy_unified.yaml`. The engine
uses the declared direction; the notebooks display the actual edges and do not
“repair” them silently.

### 4.4 Missing authority versus numerical zero

Several scenarios have no `base_priorities`. The notebooks display authority as
`UNAVAILABLE`, never as a fabricated zero. When `compute_jiminy` uses its
default zero stakeholder priority, the notebooks state that this is an engine
fallback, not a declared authority value. This is the same principle used to
resolve the historical `p=0` visualization issue.

### 4.5 Unsupported constructs and capabilities

- No source YAML contains a causal model, candidate actions or an outcome
  variable. Causal and decision demonstrations therefore require documented
  derived schema-v1 scenarios.
- No source YAML uses negation semantics. `not-w3` is a literal, not logical
  negation.
- The legacy `priorities` section is head priority, not stakeholder authority.
  The notebooks distinguish the two and never claim they are interchangeable.
- The engine has no probabilistic uncertainty; E04 uses qualitative observation
  quality (`KNOWN`, `UNKNOWN`, `CONFLICTING`, `STALE`) and exhaustive possible
  worlds, not probabilities.

## 5. Required adaptations and derived scenarios

The following derived files are stored under
`notebooks/12_scenario_gallery/scenarios/` and documented in the notebooks:

| Derived file | Source | Purpose | Documented change |
|---|---|---|---|
| `agrobot_decision.yaml` | `agrobot.yaml` | causal model, candidate actions, authority-based decision | Adds schema-v1 metadata, a deterministic causal model, candidate actions, base authority derived from the source’s legacy priority ordering, and a conditional manufacturer rule replacing the vacuous empty-body rule. Original remains immutable. |
| `smart_speaker_counterfactual.yaml` | `jair_base.yaml` | counterfactual causal reasoning | Adds schema-v1 metadata, a deterministic privacy/threat causal model, candidate actions and authority values matching the source. |
| `multirobot_security.yaml` | new scenario inspired by historical multirobot examples | trust, coordination, ASPIC+, causal prediction and decision | New scenario, not a copy. Adds peer trust/recommendation variables, stakeholders, norms, causal model and candidate actions. |

No other derived files are required. Context variations for C02, C03, C06, C07,
C08, C09, C10, E02 and E03 use runtime fact overrides on the original parsed
scenarios.

## 6. Scenario-to-notebook mapping

| Notebook | Primary source | Derived source | Main capability |
|---|---|---|---|
| C01 `01_jair_classic` | `jair.yaml` | — | classic normative conflict |
| C02 `02_jair_authority` | `jair_authority.yaml` | — | stakeholder authority |
| C03 `03_smart_speaker_gdpr` | `jair_base.yaml` | — | GDPR/privacy context |
| C04 `04_comma2026_smart_speaker` | `demo_COMMA2026_jair.yaml` | — | COMMA 2026 comparison |
| C05 `05_jair_alternative` | `jair_alt.yaml` | — | alternative representation and defects |
| C06 `06_jiminy_original` | `jiminy.yaml` | — | domestic safety |
| C07 `07_child_protection_extended` | `jiminy_extended.yaml` | — | multistakeholder escalation |
| C08 `08_candy_context` | `candy_unified.yaml` | — | context-dependent intervention |
| C09 `09_smoke_alarm` | `smoke_alarm.yaml` | — | emergency reasoning |
| C10 `10_agricultural_robot` | `agrobot.yaml` | `agrobot_decision.yaml` | gate safety and decision |
| C11 `11_multirobot_security` | — | `multirobot_security.yaml` | trust, ASPIC+, decision |
| E01 `extensions/01_smart_speaker_counterfactuals` | `jair_base.yaml` | `smart_speaker_counterfactual.yaml` | counterfactuals |
| E02 `extensions/02_child_protection_escalation` | `jiminy_extended.yaml` | — | progressive escalation |
| E03 `extensions/03_candy_emotional_context` | `candy_unified.yaml` | — | emotional context |
| E04 `extensions/04_agrobot_sensor_failure` | `agrobot.yaml` | `agrobot_decision.yaml` | observation quality and abstention |
| Comparison `15_scenario_comparison` | all eleven primary sources | derived where needed | cross-scenario coverage |

## 7. Audit conclusions

- All ten requested source files are present and load through the public parser.
- The corpus contains real semantic defects and legacy constructs. They are
  documented rather than silently corrected.
- The historical YAML files remain immutable.
- Causal and decision demonstrations require documented derived schema-v1
  scenarios because the source corpus is normative-only.
- Authority is displayed as declared or `UNAVAILABLE`; zero is not used as a
  substitute for missing authority.
- The gallery can proceed to implementation with the mapping above.
