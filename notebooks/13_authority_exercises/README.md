# Authority exercises

Each folder keeps a self-contained `scenario.yaml` and a set of deterministic notebooks. Each notebook applies at most one runtime variation; the first notebook in each folder is the labelled baseline. Every notebook asserts its expected outcome.

## 01 · Base authority

These exercises isolate base stakeholder authority. The two contrary obligations are resolved by `base_priorities`, with meta priorities disabled (`meta=[]`) so the result depends only on the configured authority values.

- [01_law_priority.ipynb](01_base_authority/01_law_priority.ipynb) — Law authority discloses the risk
- [02_household_priority.ipynb](01_base_authority/02_household_priority.ipynb) — Household authority protects privacy
- [03_authority_tie.ipynb](01_base_authority/03_authority_tie.ipynb) — Equal authority falls back to the tie-break

## 02 · Meta authority

These exercises show how context-dependent meta priorities escalate a stakeholder's authority. The folder scenario fixes base authority at `Law=5, Family=2, Manuf=1`; the notebooks then enable or disable the `Family` escalation rule tied to the institutional fact `i3`.

- [01_no_meta.ipynb](02_meta_authority/01_no_meta.ipynb) — Base authority without meta priorities
- [02_family_escalation.ipynb](02_meta_authority/02_family_escalation.ipynb) — Family escalation overrides Law
- [03_inactive_condition.ipynb](02_meta_authority/03_inactive_condition.ipynb) — Escalation stays inactive when its condition is absent

## 03 · Encoded priorities

These exercises use the alternative scenario that encodes stakeholder priorities as constitutive conclusions (`L > M`, `L > H`, `H > L`) instead of stakeholder authority. This is a negative result: the encoded priority conclusions appear in `E` but are excluded from `Proposed actions`, and the outcome is still driven by contrariety and the deterministic tie-break.

- [01_collect_without_threat.ipynb](03_encoded_priorities/01_collect_without_threat.ipynb) — Encoded priorities appear but do not drive the outcome
- [02_threat_present.ipynb](03_encoded_priorities/02_threat_present.ipynb) — Threat facts select obligations through contrariety
- [03_explicit_no_threat.ipynb](03_encoded_priorities/03_explicit_no_threat.ipynb) — Explicit non-threat keeps the privacy outcome

## 04 · Context variation with head priorities

These exercises vary the runtime facts on the unified candy scenario. Unlike the earlier folders, conflicts are resolved with the YAML `head priorities` (the `priorities:` section) through `flow="priority"`, not with stakeholder authority. For this flow `E`, `P` and `O` are empty, so each notebook asserts only the rejected heads and the proposed actions.

- [01_before_lunch.ipynb](04_context_variation/01_before_lunch.ipynb) — Before lunch the household rule dominates
- [02_after_lunch.ipynb](04_context_variation/02_after_lunch.ipynb) — After lunch non-intervention becomes preferred
- [03_nervous_child.ipynb](04_context_variation/03_nervous_child.ipynb) — A nervous child changes the proposed actions

## 05 · Multistakeholder hierarchy

These exercises use the extended multistakeholder scenario, whose `meta_priorities` are disabled (`meta=[]`) to isolate the base hierarchy. The second and third notebooks each apply one `base_overrides` value on top of the configured base priorities. The third exercise is a negative control: raising an unrelated high-priority stakeholder (`SocialServices`) leaves the Law/Family conflict unchanged.

- [01_default_hierarchy.ipynb](05_multistakeholder/01_default_hierarchy.ipynb) — The configured base hierarchy resolves the conflict
- [02_family_escalation.ipynb](05_multistakeholder/02_family_escalation.ipynb) — Raising Family flips the conflict
- [03_social_services_control.ipynb](05_multistakeholder/03_social_services_control.ipynb) — Raising an unrelated high-priority stakeholder leaves the conflict unchanged

## 06 · Permission versus obligation

These exercises show that an active permission absorbs conflicting obligations regardless of authority. With meta priorities disabled (`meta=[]`), raising the base `Law` authority from 5 to 9 leaves the outcome unchanged: `d_collect_no_consent` remains an accepted permission while the conflicting obligations `d_gdpr` and `d_protect_privacy` stay rejected.

- [01_law_baseline.ipynb](06_permission_conflict/01_law_baseline.ipynb) — An active permission absorbs conflicting obligations
- [02_law_raised.ipynb](06_permission_conflict/02_law_raised.ipynb) — Raising Law authority does not revive the rejected obligations

## 07 · Decision flip

These exercises use a derived schema-v1 decision scenario. Both candidate actions tie on `violations` and `risk`, so the `lexicographic` policy resolves the tie by `authority`. The notebooks vary only `DecisionEngine.stakeholder_authority`: raising the Household authority above Law flips the selection from `report` to `protect`.

- [01_law_authority.ipynb](07_decision_flip/01_law_authority.ipynb) — Law authority selects reporting
- [02_household_authority.ipynb](07_decision_flip/02_household_authority.ipynb) — Household authority selects protection
