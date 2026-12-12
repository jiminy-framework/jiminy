# HRI Evaluation Protocol

> Roadmap item C33. **No human-subject data was collected in this environment.**
> C33 is marked `BLOCKED`: this document records the protocol, the reproducible
> scenario set and the logging format only. No empirical result or claim is
> made.

## 1. Objective

Evaluate whether the causal and accountability explanations produced by
`jiminy.causal` help people understand, calibrate trust in, and appropriately
rely on a robot in a handover / shared-space task.

## 2. Hypotheses

- **H-E1 (comprehension).** Participants given a causal explanation
  (`causal_explanation`) identify the actual cause and a preventive action more
  accurately than participants given only the outcome.
- **H-E2 (calibration).** Participants given an explicit responsibility report
  over-trust the robot less in overdetermined cases (for example, two
  independently sufficient causes) than participants given a single-cause
  narrative.
- **H-E3 (reliance).** Participants with explanations accept the robot's
  decision more often when the decision is causally justified, and override it
  more often when it is not.
- **H-E4 (workload).** Explanations do not significantly increase perceived
  workload.

These are hypotheses only; none is tested here.

## 3. Design

- **Between-subjects** comparison of three explanation conditions:
  1. outcome only (control);
  2. causal explanation (`causal_explanation`: causes, witness, responsibility);
  3. causal + accountability report (`accountability_report`: responsibility,
     norm status, ranked actions, stated assumptions).
- **Within-subjects** scenario factor: overdetermination (forest fire), late
  preemption (Suzy–Billy), preventive action (obstacle avoidance / sensor
  failure), and HRI handover variants.
- Counterbalance scenario order across participants.
- All robot behaviour is **simulated**; no physical robot moves near people.

## 4. Participants

- Target sample: 24–36 adults per condition (recruit to a pre-registered target;
  a power analysis should be run before data collection).
- Recruitment: convenience sample with screening for relevant robotics/AV
  experience (recorded as a covariate, not used for exclusion).
- Inclusion: age ≥ 18, able to give informed consent.
- Exclusion: prior participation in a similar study; inability to complete the
  comprehension task.
- Compensation: documented per local policy.

## 5. Materials (reproducible scenarios)

Scenario files live in `scenarios/causal/` and are loaded with
`CausalModel.from_dict`:

| Scenario | File | Purpose |
|---|---|---|
| Forest fire | `forest_fire.json` | overdetermination, responsibility `1/2` |
| Suzy–Billy preemption | `preemption.json` | preemption |
| Obstacle avoidance | `obstacle_avoidance.json` | preventive braking |
| Sensor failure | `sensor_failure.json` | multiple causes, two preventive actions |
| HRI handover | `hri_handover.json` | fast motion near a person without consent |
| HRI handover + emergency stop | `hri_handover_stop.json` | consent and emergency stop as preventives |
| HRI shared space | `hri_shared_space.json` | safety barrier as a preventive |

Each scenario is covered by `tests/test_causal_scenarios.py`, so the material
used in a study is verified before data collection.

## 6. Measures

- **Comprehension** (primary): identify the actual cause(s) and a preventive
  intervention for each scenario (multiple choice, scored).
- **Trust**: a validated trust-in-automation scale (for example the Jian,
  Bisantz & Drury 2000 scale), reported per condition.
- **Reliance / over-reliance**: whether the participant accepts or overrides the
  robot's proposed action, and whether the override is causally justified.
- **Explanation satisfaction**: brief Likert scale on clarity and usefulness.
- **Workload**: NASA-TLX (raw or weighted, pre-registered).
- **Qualitative**: short semi-structured interview, coded thematically.
- Demographics and prior experience as covariates.

## 7. Procedure

1. Informed consent and screening.
2. Training on the interface and on the distinction between causal and
   argumentative explanations (kept explicit to avoid conflating them).
3. Scenario block: each participant sees the scenarios in a counterbalanced
   order and answers comprehension and reliance items.
4. Trust, satisfaction and workload measures.
5. Semi-structured interview and debrief.
6. Data export and anonymization.

## 8. Logging format

Each scenario run is logged as one JSON record. The record should contain:

- `participant_id` (pseudonymous), `condition`, `scenario`, `order`;
- `model_hash` and `graph`;
- `exogenous` context and any `interventions`;
- `outcome_variable`, `outcome_value`, `actual_world`;
- `causes` and per-variable `responsibility` (from `responsibility_report`);
- the displayed `explanation` and its `assumptions`;
- the participant's `decision`, `response_time_ms`, and item responses;
- a `record_hash` and `previous_hash` when using the existing `AuditTrail`.

The existing `jiminy.causal.normative.AuditTrail` provides an append-only,
hash-chained log with `verify_chain`; the study logger should reuse it so that
records can be checked for tampering after collection. The logger must never
invent causal results: it records what the causal model computes for the
participant's context.

## 9. Analysis plan

- Pre-register the primary outcome (comprehension) and the analysis model.
- Compare conditions with paired/independent tests as appropriate, report effect
  sizes and confidence intervals.
- Treat trust, reliance, satisfaction and workload as secondary outcomes.
- Code qualitative data with two independent coders and report agreement.
- Report all scenarios and exclusions; do not cherry-pick.

## 10. Ethics constraints

- Obtain IRB/ethics approval before any data collection.
- Informed consent, right to withdraw at any time without penalty.
- Data minimization and pseudonymization; store identifiers separately.
- No deception; explanations shown to participants must match the model output.
- Simulated robot behaviour only; no physical risk to participants.
- Report negative or null results.

## 11. Status

- **C33: BLOCKED.** No human-subject data was collected; no empirical claims are
  made. The protocol, reproducible scenario set and logging format above are the
  deliverable. Executing the study requires ethics approval and participants,
  which are outside this environment.
