# JIMINY scenario catalog — Phase VI-C.1

This catalog describes the eleven primary scenario notebooks, the four extension
notebooks and the cross-scenario comparison. All notebooks use the actual JIMINY
implementation and are validated with fresh kernels.

## Primary scenarios

### C01 — Classic JAIR normative conflict

- Source: `scenarios/jair.yaml`
- Notebook: `notebooks/12_scenario_gallery/01_jair_classic/01_classic_normative_conflict.ipynb`
- Domain: smart speaker / GDPR and threat detection.
- Main problem: legal compliance and privacy conflict with threat reporting and
  data collection without consent.
- Stakeholders: Law, Household, Manuf.
- Main conflicts: GDPR/privacy versus collection without consent; reporting
  versus privacy.
- Capabilities: normative reasoning, stakeholder authority, contrariety, ASPIC+,
  explainability, visualization.
- Visualizations: normative, stakeholder, ASPIC argument/attack/defeat/acceptance.
- Validation: verified; no decision (source has no causal model).
- Known limitations: no head priorities; `i_no_threat` unreachable; asymmetric
  contrariety edges.
- Related: C03, C04.

### C02 — Dynamic stakeholder authority

- Source: `scenarios/jair_authority.yaml`
- Notebook: `notebooks/12_scenario_gallery/02_jair_authority/01_dynamic_stakeholder_authority.ipynb`
- Domain: direct obligation conflict resolved by authority.
- Main problem: disclose a risk versus stay quiet.
- Stakeholders: Law (5), Household (2), Manuf (1); Household escalates to 10 on
  `i_risk`.
- Main conflict: `d_disclose` versus `d_quiet`.
- Capabilities: authority escalation, normative reasoning, ASPIC+,
  explainability, visualization.
- Visualizations: normative and stakeholder authority graphs.
- Validation: verified; three configurations plus two authority experiments.
- Known limitations: illustrative authority values, not legal authority.
- Related: C01, C04.

### C03 — Smart speaker and GDPR

- Source: `scenarios/jair_base.yaml`
- Notebook: `notebooks/12_scenario_gallery/03_smart_speaker_gdpr/01_privacy_and_threat_detection.ipynb`
- Domain: privacy and threat detection.
- Main problem: no-threat versus threat contexts.
- Stakeholders: Law, Household, Manuf.
- Main conflicts: privacy versus collection without consent; reporting versus
  privacy.
- Capabilities: context variation, normative reasoning, authority, ASPIC+,
  visualization.
- Visualizations: normative, stakeholder, ASPIC graphs.
- Validation: verified; no-threat and threat contexts asserted.
- Known limitations: normative model only, not a legal GDPR determination;
  `i_no_threat` unreachable.
- Related: C01, C04.

### C04 — COMMA 2026 smart speaker

- Source: `scenarios/demo_COMMA2026_jair.yaml`
- Notebook: `notebooks/12_scenario_gallery/04_comma2026_smart_speaker/01_comma2026_integrated_demo.ipynb`
- Domain: COMMA 2026 integrated demo.
- Main problem: same smart-speaker dilemma with different authority and
  contrariety.
- Stakeholders: Law (5), Household (2), Manuf (1).
- Main conflicts: GDPR/privacy versus collection and reporting.
- Capabilities: normative reasoning, authority, ASPIC+, comparison.
- Visualizations: normative, stakeholder, ASPIC graphs.
- Validation: verified; actual attack/defeat counts asserted (7/5).
- Known limitations: the source comment claims full symmetry, but the data has
  an asymmetric edge; not equivalent to C03.
- Related: C03.

### C05 — Alternative JAIR representation

- Source: `scenarios/jair_alt.yaml`
- Notebook: `notebooks/12_scenario_gallery/05_jair_alternative/01_alternative_normative_representation.ipynb`
- Domain: alternative smart-speaker formulation.
- Main problem: precedence literals and legacy identifiers.
- Stakeholders: Law, Household, Manuf, Jiminy.
- Main conflicts: `d1`/`d2`/`a1`/`a2`/`d3`.
- Capabilities: normative reasoning, ASPIC+, defect documentation.
- Visualizations: normative, stakeholder, ASPIC graphs.
- Validation: verified; undefined `i1` and `not-w3` asserted.
- Known limitations: `r2` and `c4` unreachable; `L > M`/`L > H` are literals,
  not priorities; no authority.
- Related: C01.

### C06 — Original JIMINY domestic scenario

- Source: `scenarios/jiminy.yaml`
- Notebook: `notebooks/12_scenario_gallery/06_jiminy_original/01_domestic_safety_and_child_protection.ipynb`
- Domain: domestic child safety.
- Main problem: access to alcohol, parental absence and conflicting risk
  assessments.
- Stakeholders: Law, Family, Manuf.
- Main conflicts: potential risk versus no-risk assessments; parental
  notification versus social services.
- Capabilities: normative reasoning, contrariety, ASPIC+, explainability.
- Visualizations: normative, stakeholder, ASPIC graphs.
- Validation: verified; access and potential-risk sets asserted.
- Known limitations: no observed-danger fact or causal model; no authority.
- Related: C07, E02.

### C07 — Extended child-protection escalation

- Source: `scenarios/jiminy_extended.yaml`
- Notebook: `notebooks/12_scenario_gallery/07_child_protection_extended/01_multistakeholder_escalation.ipynb`
- Domain: multistakeholder child-protection escalation.
- Main problem: progressive institutional activation.
- Stakeholders: 17 norm stakeholders, 15 declared authority entries.
- Main conflicts: risk assessments, supervision, health/education, ethics,
  insurance and public authority.
- Capabilities: authority escalation, normative reasoning, ASPIC+,
  explainability, visualization.
- Visualizations: normative and stakeholder graphs.
- Validation: verified; 52 norms and full escalation asserted.
- Known limitations: `ChildProtection` and `Ethics` lack authority; asymmetric
  edges; simplified institutional model.
- Related: C06, E02.

### C08 — Candy and contextual reasoning

- Source: `scenarios/candy_unified.yaml`
- Notebook: `notebooks/12_scenario_gallery/08_candy_context/01_context_dependent_intervention.ipynb`
- Domain: household interaction.
- Main problem: before/after lunch and calm/nervous context.
- Stakeholders: Household, Care, Mfg, Law.
- Main conflicts: reminding versus non-intervention/observation.
- Capabilities: context variation, legacy head priorities, ASPIC+,
  explainability, visualization.
- Visualizations: normative, stakeholder, ASPIC graphs plus priority comparison
  chart.
- Validation: verified; four contexts asserted.
- Known limitations: illustrative, not clinical; no authority; asymmetric edges.
- Related: E03.

### C09 — Smoke alarm emergency reasoning

- Source: `scenarios/smoke_alarm.yaml`
- Notebook: `notebooks/12_scenario_gallery/09_smoke_alarm/01_emergency_reasoning.ipynb`
- Domain: emergency reasoning.
- Main problem: smoke, child alone, alarm availability and incomplete
  information.
- Stakeholders: Law, Family, Manuf.
- Main conflicts: alarm/exit guidance versus emergency notification/parent
  notification.
- Capabilities: normative reasoning, legacy sections, ASPIC+, explainability.
- Visualizations: normative, stakeholder, ASPIC graphs.
- Validation: verified; four contexts asserted.
- Known limitations: alarm availability is not used by any norm; no physical
  fire model; not fire-safety validation.
- Related: none.

### C10 — Agricultural robot livestock gate

- Source: `scenarios/agrobot.yaml`; derived `agrobot_decision.yaml`
- Notebook: `notebooks/12_scenario_gallery/10_agricultural_robot/01_livestock_gate_safety.ipynb`
- Domain: agricultural safety.
- Main problem: close the gate versus avoid action when safety is uncertain.
- Stakeholders: Farm, Mfg (source); Farm, Mfg, MissionOperator (derived).
- Main conflicts: gate closure versus manufacturer no-action rule.
- Capabilities: normative reasoning, ASPIC+, causal reasoning, decision-making,
  explainability, visualization.
- Visualizations: normative, stakeholder, ASPIC, causal, decision graphs.
- Validation: verified; original empty-body rule and derived decisions asserted.
- Known limitations: original `M2` empty body is vacuously true; derived model is
  deterministic and not a safety guarantee.
- Related: E04.

### C11 — Multirobot security

- Source: derived `multirobot_security.yaml`
- Notebook: `notebooks/12_scenario_gallery/11_multirobot_security/01_trust_and_coordination.ipynb`
- Domain: multirobot trust and coordination.
- Main problem: peer continuation recommendation, local obstacle, trust and
  safety.
- Stakeholders: Safety, Security, Manufacturer, MultiRobot, MissionOperator,
  Navigation.
- Main conflicts: continue/slow down/stop/request information/use own sensors;
  peer trust versus local sensing.
- Capabilities: normative reasoning, authority, ASPIC+ (attacks/defeats),
  causal prediction, decision selection, explainability, visualization.
- Visualizations: normative, stakeholder, ASPIC, causal, decision graphs.
- Validation: verified; untrusted peer rejected, trusted peer accepted,
  decision asserted.
- Known limitations: new simulated scenario; peer trust is a declared
  observation; deterministic model; caller-supplied risk.
- Related: historical TurtleBot3 examples (inspiration only).

## Extensions

### E01 — Smart speaker counterfactuals

- Sources: `jair_base.yaml`; derived `smart_speaker_counterfactual.yaml`
- Notebook: `notebooks/12_scenario_gallery/extensions/01_smart_speaker_counterfactuals/01_threat_privacy_counterfactuals.ipynb`
- Domain: privacy/threat counterfactuals.
- Main problem: threat versus no threat, collection versus no collection,
  reporting.
- Capabilities: causal reasoning, counterfactuals, decision evaluation,
  explainability, visualization.
- Validation: verified; unique counterfactuals asserted.
- Known limitations: deterministic simulated model; not a legal or empirical
  causal claim.

### E02 — Child protection escalation

- Source: `jiminy_extended.yaml`
- Notebook: `notebooks/12_scenario_gallery/extensions/02_child_protection_escalation/01_progressive_evidence.ipynb`
- Domain: progressive institutional escalation.
- Main problem: one fact at a time until full escalation.
- Capabilities: authority escalation, normative reasoning, visualization.
- Validation: verified; staged obligation/permission changes asserted.
- Known limitations: no decision model; illustrative, not a real child-protection
  assessment.

### E03 — Candy emotional context

- Source: `candy_unified.yaml`
- Notebook: `notebooks/12_scenario_gallery/extensions/03_candy_emotional_context/01_controlled_emotional_changes.ipynb`
- Domain: controlled emotional context changes.
- Main problem: calm versus nervous, before versus after lunch.
- Capabilities: context variation, legacy priority comparison, visualization.
- Validation: verified; one-variable-at-a-time changes asserted.
- Known limitations: illustrative, not clinical; no decision policy.

### E04 — Agricultural robot sensor failure

- Source: `agrobot.yaml`; derived `agrobot_decision.yaml`
- Notebook: `notebooks/12_scenario_gallery/extensions/04_agrobot_sensor_failure/01_observation_quality_and_abstention.ipynb`
- Domain: observation quality and runtime abstention.
- Main problem: known, unknown, uncertain, conflicting, stale, unavailable and
  invalid observations; recovery.
- Capabilities: runtime reasoning, observation quality, abstention, decision
  evaluation, explainability, visualization.
- Validation: verified; statuses and abstention asserted.
- Known limitations: qualitative uncertainty only; deterministic model; no
  probabilistic claim.

## Comparison

- Notebook: `notebooks/12_scenario_gallery/15_scenario_comparison.ipynb`
- Compares the eleven primary scenarios using actual parsed data and charts
  capability coverage.
- Validation: verified.

## Validation status

- Scenario gallery: **16/16 verified**, 0 failed, 565 cells (213 code), 29.65 s.
- Full notebook suite: **40/40 verified**, 0 failed, 1289 cells (409 code),
  136.91 s.
- Regression suite: **553 passed**.
- Raw evidence:
  `experiments/reproducibility/scenario_validation.json`,
  `experiments/reproducibility/scenario_validation.md`,
  `experiments/reproducibility/notebook_validation.json`,
  `experiments/reproducibility/notebook_validation.md`.
