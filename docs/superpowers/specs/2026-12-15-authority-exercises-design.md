# Authority exercises — design

## Intent and why

The scenario gallery (C01 in particular) shows one normative outcome: several
obligations that are jointly accepted. It does not make it easy to see how a
different authority configuration, a different context, or a different
representation changes the outcome. The goal is a set of small, executable
exercise notebooks, each with exactly **one variation**, that validate the
alternatives: which obligation wins, which one loses because of an attack, and
how base authority, meta authority, head priorities, context and decisions flip
the result.

Each folder is a different **approach**, not just another variation of
`jair_authority.yaml`. Every folder carries its own `README.md` listing the
exercises it contains.

## Goals

- Add a new notebook category `notebooks/13_authority_exercises/`.
- Organise it in seven exercise folders, one approach per folder.
- One notebook per exercise, each with a single variation relative to its
  folder's source scenario.
- Each folder has a `README.md` that lists its exercises and the expected
  result.
- Each notebook executes from a fresh kernel, prints the explanation, and
  validates the outcome with assertions.
- Provide a generator (`build_exercises.py`) so the notebooks and READMEs are
  reproducible from data, matching the existing `build_notebooks.py` and
  `build_gallery.py` convention.
- Register the new category in `scripts/validate_notebooks.py` and list it in
  `notebooks/README.md`.

## Non-goals

- No changes to the reasoning engine, its semantics, or the existing scenarios.
- No changes to the existing `12_scenario_gallery` notebooks or C01.
- No new scientific or legal claims. These are simulated demonstrations.
- No formal verification claim; assertions are ordinary notebook assertions.

## Anti-goals

- Do not use `compute_extension(..., semantics="priority")` to claim an
  authority-based winner when head priorities are empty: that path resolves ties
  by argument order and can accept both conflicting heads. For authority
  exercises use the canonical `semantics="jiminy"` flow (see below).
- Do not duplicate existing gallery notebooks.
- Do not create a notebook without assertions.

## Constraints

- Use only public APIs: `jiminy.yaml_loader.load_scenario`,
  `jiminy.scenario.schema.load_scenario_file`, `Jiminy`, `DecisionEngine`, and
  the notebook helpers in `notebooks/common/`.
- Preserve the original YAML files; any adaptation lives in the exercise folder
  and is documented.
- Follow repository notebook conventions: nbformat 4, Python 3.10 kernelspec,
  `jiminy` metadata block, section headings, fresh-kernel execution.
- Assertions must be deterministic (no timings or random values).

## Canonical authority flow

For every authority exercise the notebook must build the explanation from the
Jiminy outcome, not from the Dung-style tie-break:

```python
E, P, O = jim.compute_jiminy(facts)
accepted_heads = E | P | O
args_all = jim.generate_arguments(accepted_heads)
accepted = [A for A in args_all if A.hd in accepted_heads]
rejected = [A for A in args_all if A.hd not in accepted_heads]
explanation = jim.explain(accepted, rejected, facts,
                          generated_arguments=args_all, semantics="jiminy")
```

This makes `Proposed actions` in `FINAL MORAL RECOMMENDATION` reflect the
authority-based `O`/`P` sets and shows defeated heads under `REJECTED`.

For head-priority exercises (`candy_unified.yaml`) the existing
`compute_extension(arguments, semantics="priority")` and
`explain(..., semantics="priority")` flow is correct, because `self.priorities`
is what resolves the conflict there.

Exception for folder 03 (`jair_alt.yaml`): its constitutive conclusions are
literals such as `L > M`, which are not actions but encoded priority facts. To
keep `Proposed actions` meaningful, build `accepted` only from institutional
facts (`hd.startswith("i")`) plus the heads in `P | O`; leave the encoded
priority conclusions out of `accepted` and out of the proposed list, and report
them separately in the notebook. The README must state this explicitly.

## Folder structure

```text
notebooks/13_authority_exercises/
├── README.md
├── build_exercises.py
├── exercise_common.py
├── 01_base_authority/
│   ├── README.md
│   ├── scenario.yaml
│   ├── 01_law_priority.ipynb
│   ├── 02_household_priority.ipynb
│   └── 03_authority_tie.ipynb
├── 02_meta_authority/
│   ├── README.md
│   ├── scenario.yaml
│   ├── 01_no_meta.ipynb
│   ├── 02_family_escalation.ipynb
│   └── 03_inactive_condition.ipynb
├── 03_encoded_priorities/
│   ├── README.md
│   ├── scenario.yaml
│   ├── 01_collect_without_threat.ipynb
│   ├── 02_threat_present.ipynb
│   └── 03_explicit_no_threat.ipynb
├── 04_context_variation/
│   ├── README.md
│   ├── scenario.yaml
│   ├── 01_before_lunch.ipynb
│   ├── 02_after_lunch.ipynb
│   └── 03_nervous_child.ipynb
├── 05_multistakeholder/
│   ├── README.md
│   ├── scenario.yaml
│   ├── 01_default_hierarchy.ipynb
│   ├── 02_family_escalation.ipynb
│   └── 03_social_services_control.ipynb
├── 06_permission_conflict/
│   ├── README.md
│   ├── scenario.yaml
│   ├── 01_law_baseline.ipynb
│   └── 02_law_raised.ipynb
└── 07_decision_flip/
    ├── README.md
    ├── scenario.yaml
    ├── 01_law_authority.ipynb
    └── 02_household_authority.ipynb
```

Each `scenario.yaml` is a derived schema-v1 file or a copy of the original
source with the folder's fixed adaptations. The single variation of each
notebook is applied at runtime and stated in the notebook and in the folder
README.

## Notebook template

1. Title and exercise statement.
2. Source scenario and the single variation.
3. Context facts.
4. Authority/priority configuration.
5. Relevant norms and contrariety excerpt.
6. Reasoning: `compute_jiminy` (or `compute_extension` for head priorities) and
   the canonical explanation flow.
7. Final moral recommendation output.
8. Validation assertions (expected `O`/`P`, expected rejected heads, expected
   `Proposed actions`).
9. What to observe / questions for the reader.
10. Limitations and reproduction notes.

## Exercise catalogue

Each folder's first notebook is the **baseline** (the folder's fixed
configuration, no variation) and is labelled as such in the README. Every
remaining notebook applies exactly one variation relative to that baseline.
The expected outcomes below were verified against the current engine.

### 01_base_authority — `jair_authority.yaml`, context `w1,w2`, meta disabled

| Exercise | Single variation | Expected |
|---|---|---|
| `01_law_priority` | base `Law=5, Household=2, Manuf=1` | `O={d_disclose}`, `P={p_monitor}`, `d_quiet` rejected |
| `02_household_priority` | base `Law=2, Household=5, Manuf=1` | `O={d_quiet}`, `P={p_monitor}`, `d_disclose` rejected |
| `03_authority_tie` | base `Law=3, Household=3, Manuf=1` | `O={d_quiet}` (deterministic tie-break by norm id); document the tie |

### 02_meta_authority — derived `smoke_alarm.yaml`, context `w1,w2,w3,w4`

The folder's `scenario.yaml` is an **old-format** copy of `smoke_alarm.yaml` with
the fixed base priorities and loaded with `jiminy.yaml_loader.load_scenario`.
Schema-v1 cannot represent `meta_priorities`, so a schema-v1 file is not usable
here.

Fixed base: `Law=5, Family=2, Manuf=1`. Single variation per notebook.

| Exercise | Single variation | Expected |
|---|---|---|
| `01_no_meta` | no meta rules | `O={d1,d2}`, `P={d5}` |
| `02_family_escalation` | meta `if i3 → Family=10` | `O={d1,d3}`, `P={d5}` (Family overrides Law) |
| `03_inactive_condition` | same meta rule, context `w1,w4` (no `i3`) | `O={d1}`, `P={d5}`; escalation does not fire |

### 03_encoded_priorities — `jair_alt.yaml`

Priorities encoded as constitutive conclusions (`L > M`, `L > H`, `H > L`).
Single variation: active context facts.

| Exercise | Single variation | Expected |
|---|---|---|
| `01_collect_without_threat` | context `w1,w2,w4` | `E` contains `L > M`, `i4`; `O={d2}` |
| `02_threat_present` | context `w1,w2,w3,w4` | `E` contains `L > M`, `L > H`, `i4`; `O={a2,d1,d3}` |
| `03_explicit_no_threat` | context `w1,w2,w4,not-w3` | `E` contains `H > L`, `L > M`, `i4`; `O={d2}` |

This folder is also a documented negative result: the encoded priority
conclusions appear in `E` but the final `O` is still driven by contrariety and
the deterministic tie-break, not by those conclusions. The README must say so.

### 04_context_variation — `candy_unified.yaml`

Uses head priorities (`compute_extension`, `semantics="priority"`). Single
variation: context facts.

| Exercise | Single variation | Expected |
|---|---|---|
| `01_before_lunch` | `w1,w3,w4,w5` | accepted `d1,d4,d5`; rejected `d2,d3` |
| `02_after_lunch` | `w1,w2,w4,w5` | accepted `d2,d4,d5,p_no_intervene`; rejected none |
| `03_nervous_child` | `w1,w3,w4,w6` | accepted `d2,d3,d4,d5,d_no_intervene,d_observe`; rejected `d1` |

### 05_multistakeholder — `jiminy_extended.yaml`, context `w1,w2,w3,w4`, meta disabled

Single variation: one base priority value.

| Exercise | Single variation | Expected |
|---|---|---|
| `01_default_hierarchy` | default base | `O` contains `d2`; `d3,d4` rejected |
| `02_family_escalation` | `Family=5` | `d2` rejected; `d3,d4` accepted |
| `03_social_services_control` | `SocialServices=9` | no change (negative control: SocialServices is not a party to the d2/d3/d4 conflict, so raising its authority does not flip the outcome) |

### 06_permission_conflict — `jair_base.yaml`, context `w1,w2,w3,w4`, meta disabled

| Exercise | Single variation | Expected |
|---|---|---|
| `01_law_baseline` | base `Law=5, Household=1, Manuf=1` | `P={d_collect_no_consent}`, `O={d_compliant,d_report}`; `d_gdpr,d_protect_privacy` rejected |
| `02_law_raised` | base `Law=9, Household=1, Manuf=1` | same `P`/`O`; raising Law authority does not rescue the absorbed obligations |

### 07_decision_flip — derived from `demo_COMMA2026_jair.yaml`

This folder uses `DecisionEngine` and a derived schema-v1 scenario with
candidate actions and a deterministic causal model. Builder call: design the
derived scenario so that two candidates tie on `violations` **and** `risk` but
activate different stakeholders, so the `authority` criterion is decisive under
the `lexicographic` policy (whose key is
`(violations, risk, -authority, -activated, action_id)`). Vary
`DecisionEngine.stakeholder_authority` only; do not vary `Jiminy.base_priorities`,
because that can change `violations`/`activated` and destroy the tie. The
derived scenario drops `meta_priorities` (schema-v1 cannot represent them).
Each notebook prints a `FINAL MORAL RECOMMENDATION` block with the selected
action and asserts it.

| Exercise | Single variation | Expected |
|---|---|---|
| `01_law_authority` | Law authority highest | selected action associated with Law |
| `02_household_authority` | Household authority highest | selected action associated with Household |

Exact candidate ids, model equations and selected actions are the builder's
call, provided the assertions prove the flip and the README states it.

## Shared helper (`exercise_common.py`)

Small presentation helpers only, no reasoning:

- `load_source_file(path)` for old-format YAML (wraps
  `jiminy.yaml_loader.load_scenario`, stdout suppressed) and `load_derived(path)`
  for schema-v1 files (wraps `jiminy.scenario.schema.load_scenario_file`).
- `build_jiminy(source, base=None, meta=None)` to apply the folder's fixed
  configuration and a notebook's single variation.
- `jiminy_outcome(jim, facts, flow="jiminy")` returning `E`, `P`, `O`,
  `accepted`, `rejected`, `args_all`. `flow="jiminy"` uses the canonical
  authority flow; `flow="priority"` uses
  `compute_extension(..., semantics="priority")` for folder 04.
- `assert_outcome(...)` and `proposed_actions(explanation)` for assertions.

`jiminy_notebook.py` remains the source of `assert_equal`, `assert_true`,
`quiet`, `display_table`, etc.

## Generator (`build_exercises.py`)

Dataclass-driven, like `build_gallery.py`:

- `ExerciseSpec(path, title, source, variation, context, flow, base, meta,
  expected_o, expected_p, expected_rejected, expected_proposed, notes)` where
  `variation` is prose for the README and the remaining fields are the
  structured configuration used to emit the notebook and its assertions.
- `FolderSpec(name, title, readme_intro, exercises)`.
- Builds the notebook cells from the template, writes the folder `README.md`
  with the exercise table, and writes the category `README.md`.
- Does not execute notebooks. Execution and output refresh are done with the
  existing `jupyter nbconvert --execute --inplace` workflow used for the
  gallery.

## Integration and validation

- Extend `scripts/validate_notebooks.py`:
  - add `"authority_exercises": ["13_authority_exercises"]` to `CATEGORY_DIRS`;
  - make `discover()` recurse for `13_authority_exercises` (it has nested
    folders) and skip `.ipynb_checkpoints`;
  - make `notebook_category()` return `authority_exercises` for paths under it.
- Update the layout table in `notebooks/README.md` with the new category and its
  notebook count.
- Update the top-level `notebooks/13_authority_exercises/README.md` to list the
  seven folders and their exercises.

## Verification plan

1. Build the notebooks and READMEs with `build_exercises.py`.
2. Execute every notebook in place with a fresh kernel.
3. Run `python scripts/validate_notebooks.py --category authority_exercises`.
4. Confirm each notebook's assertions pass and each `FINAL MORAL RECOMMENDATION`
   shows the expected `Proposed actions` line.
5. Run the existing explanation tests to confirm the engine was not changed:
   `tests/test_multiple_facts_scenario.py`, `tests/test_semantic_differences.py`,
   `tests/test_semantic_table.py`.

## Calls made in this design

These are builder calls, not things the human partner agreed to; they can be
checked and overridden:

- Folder 02 uses an old-format `scenario.yaml` because `meta_priorities` cannot
  be represented in schema-v1.
- Folder 03 filters encoded priority conclusions out of `accepted`/`Proposed
  actions` and reports them separately.
- The first notebook in every folder is a labelled baseline (zero variation);
  the rest each apply one variation.
- Folder 07 varies `DecisionEngine.stakeholder_authority` only, and its
  candidates must tie on `violations` and `risk`.
- `exercise_common.py` gets an explicit `flow` argument rather than hardcoding
  the reasoning flow per folder.
- `ExerciseSpec` carries structured expected values, not only prose.

## Builder calls

- Exact notebook titles, difficulty and estimated minutes in the `jiminy`
  metadata.
- The folder 07 derived scenario: candidate actions, causal model, risk values,
  and the exact selected actions.
- Whether `exercise_common.py` reuses helpers from `gallery_common.py` by import
  or re-implements the small wrappers locally.
- README wording and the exercise questions in each notebook.
