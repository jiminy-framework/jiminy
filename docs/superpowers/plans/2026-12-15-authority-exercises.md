# Authority Exercises Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a reproducible `notebooks/13_authority_exercises/` category with seven exercise folders, each demonstrating one alternative authority/priority/context/decision outcome and listing its exercises in a README.

**Architecture:** A small shared helper (`exercise_common.py`) wraps the public JIMINY APIs and the canonical authority flow. A dataclass-driven generator (`build_exercises.py`) emits notebooks and READMEs from `ExerciseSpec`/`FolderSpec` data. Each folder keeps a self-contained `scenario.yaml`; notebooks apply exactly one runtime variation. Authority notebooks use the canonical `semantics="jiminy"` flow so `FINAL MORAL RECOMMENDATION` reflects `O`/`P`; folder 04 uses the head-priority flow; folder 07 uses `DecisionEngine`.

**Tech Stack:** Python 3.10, nbformat, nbclient/nbconvert, pytest, JIMINY public APIs (`jiminy.yaml_loader`, `jiminy.scenario.schema`, `Jiminy`, `DecisionEngine`).

**Spec:** `docs/superpowers/specs/2026-12-15-authority-exercises-design.md`

## Global Constraints

- Do not modify `jiminy/engine.py`, existing scenarios, or `12_scenario_gallery` notebooks.
- Use only public APIs: `jiminy.yaml_loader.load_scenario`, `jiminy.scenario.schema.load_scenario_file`, `Jiminy`, `DecisionEngine`, and helpers in `notebooks/common/`.
- Preserve original YAML files; adaptations live in the exercise folder.
- Every assertion must be deterministic: no timings, no random values, no machine-specific paths.
- Notebooks are nbformat 4 with a Python 3.10 kernelspec and a `jiminy` metadata block.
- Authority notebooks must build `accepted`/`rejected` from `compute_jiminy` (`E|P|O`), never from `compute_extension(..., semantics="priority")`.
- Folder 03 must filter encoded priority conclusions (`L > M`, `L > H`, `H > L`) out of `accepted`/`Proposed actions`.
- Folder 07 must vary `DecisionEngine.stakeholder_authority` only; candidates must tie on `violations` and `risk`.

## Review Focus

- **Authority tie:** equal `base_priorities` resolve by norm id (`max` over `(priority, norm.id)`); a notebook claiming the wrong winner is a bug.
- **Encoded priorities:** folder 03 must not list `L > M` etc. as proposed actions.
- **Permission absorption:** an active permission removes conflicting obligations regardless of authority (folder 06).
- **Inactive meta condition:** a meta rule whose trigger is absent must not fire (folder 02).
- **Decision tie:** `lexicographic` compares `risk` before `authority`; folder 07 candidates must tie on risk.

---

### Task 1: Shared helpers and canonical outcome flow

**Files:**
- Create: `notebooks/13_authority_exercises/exercise_common.py`
- Test: `tests/test_authority_exercises.py`

**Interfaces:**
- Produces:
  - `SourceScenario` frozen dataclass with fields `path: Path`, `raw: dict`, `possible_facts: set[str]`, `norms: list`, `contrariness: dict[str, set[str]]`, `priorities: dict[str, int]`, `context_desc: dict[str, str]`, `norm_desc: dict[str, str]`, `contrariness_desc: dict[str, str]`, `priority_desc: dict[str, str]`, `base_priorities: dict[str, float]`, `meta_priorities: list[dict]`.
  - `load_source_file(path: Path) -> SourceScenario`
  - `build_jiminy(source: SourceScenario, base_overrides: Optional[Mapping[str, float]] = None, meta: Optional[Sequence[Mapping[str, Any]]] = None) -> Jiminy`
  - `Outcome` frozen dataclass with fields `E: set[str]`, `P: set[str]`, `O: set[str]`, `accepted: list`, `rejected: list`, `args_all: list`.
  - `jiminy_outcome(jim: Jiminy, facts: Iterable[str], flow: str = "jiminy", exclude_encoded: bool = False) -> Outcome`
  - `proposed_actions(explanation: str) -> str`
  - `assert_outcome(outcome: Outcome, expected_o: Optional[Sequence[str]] = None, expected_p: Optional[Sequence[str]] = None, expected_rejected: Optional[Sequence[str]] = None, expected_proposed: Optional[str] = None, expected_proposed_contains: Optional[Sequence[str]] = None) -> None`

- [ ] **Step 1: Write the failing tests**

Add to `tests/test_authority_exercises.py`:

```python
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "notebooks" / "common"))
sys.path.insert(0, str(ROOT / "notebooks" / "13_authority_exercises"))

from exercise_common import (  # noqa: E402
    assert_outcome,
    build_jiminy,
    jiminy_outcome,
    load_source_file,
    proposed_actions,
)


def test_jiminy_outcome_law_priority():
    source = load_source_file(ROOT / "scenarios" / "jair_authority.yaml")
    jim = build_jiminy(source, base_overrides={"Law": 5, "Household": 2, "Manuf": 1}, meta=[])
    outcome = jiminy_outcome(jim, ["w1", "w2"])
    assert_outcome(
        outcome,
        expected_o=["d_disclose"],
        expected_p=["p_monitor"],
        expected_rejected=["d_quiet"],
        expected_proposed="d_disclose, p_monitor",
    )


def test_jiminy_outcome_household_priority():
    source = load_source_file(ROOT / "scenarios" / "jair_authority.yaml")
    jim = build_jiminy(source, base_overrides={"Law": 2, "Household": 5, "Manuf": 1}, meta=[])
    outcome = jiminy_outcome(jim, ["w1", "w2"])
    assert_outcome(
        outcome,
        expected_o=["d_quiet"],
        expected_p=["p_monitor"],
        expected_rejected=["d_disclose"],
        expected_proposed="d_quiet, p_monitor",
    )


def test_jiminy_outcome_authority_tie():
    source = load_source_file(ROOT / "scenarios" / "jair_authority.yaml")
    jim = build_jiminy(source, base_overrides={"Law": 3, "Household": 3, "Manuf": 1}, meta=[])
    outcome = jiminy_outcome(jim, ["w1", "w2"])
    assert_outcome(outcome, expected_o=["d_quiet"], expected_rejected=["d_disclose"])


def test_priority_flow_before_lunch():
    source = load_source_file(ROOT / "scenarios" / "candy_unified.yaml")
    jim = build_jiminy(source)
    outcome = jiminy_outcome(jim, ["w1", "w3", "w4", "w5"], flow="priority")
    assert_outcome(
        outcome,
        expected_rejected=["d2", "d3"],
        expected_proposed="d1, d4, d5",
    )


def test_exclude_encoded_priorities():
    source = load_source_file(ROOT / "scenarios" / "jair_alt.yaml")
    jim = build_jiminy(source)
    outcome = jiminy_outcome(jim, ["w1", "w2", "w4"], exclude_encoded=True)
    assert_outcome(
        outcome,
        expected_o=["d2"],
        expected_rejected=["L > M", "d1"],
        expected_proposed="d2",
    )


def test_proposed_actions_parses_final_line():
    text = "FINAL MORAL RECOMMENDATION\n----\nProposed actions: d1, d2\n"
    assert proposed_actions(text) == "d1, d2"
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m pytest tests/test_authority_exercises.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'exercise_common'`.

- [ ] **Step 3: Implement `exercise_common.py`**

Implement the dataclasses and functions in the Interfaces block. Use
`jiminy.yaml_loader.load_scenario` inside `load_source_file` with
`contextlib.redirect_stdout(io.StringIO())`. Implement `jiminy_outcome`:

```python
if flow == "priority":
    with contextlib.redirect_stdout(io.StringIO()):
        args_all = jim.generate_arguments(list(facts))
        accepted, rejected = jim.compute_extension(args_all, semantics="priority")
    return Outcome(E=set(), P=set(), O=set(), accepted=accepted, rejected=rejected, args_all=args_all)

with contextlib.redirect_stdout(io.StringIO()):
    E, P, O = jim.compute_jiminy(list(facts))
    accepted_heads = E | P | O
    args_all = jim.generate_arguments(accepted_heads)
    if exclude_encoded:
        accepted_heads = {h for h in accepted_heads if h.startswith("i") or h in P or h in O}
    accepted = [A for A in args_all if A.hd in accepted_heads]
    rejected = [A for A in args_all if A.hd not in accepted_heads]
return Outcome(E=E, P=P, O=O, accepted=accepted, rejected=rejected, args_all=args_all)
```

`assert_outcome` compares sorted sets/lists and raises `AssertionError` with a
message naming the mismatch. `proposed_actions` returns the text after
`Proposed actions: ` on that line.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python -m pytest tests/test_authority_exercises.py -q`
Expected: PASS (6 passed).

- [ ] **Step 5: Commit**

```bash
git add notebooks/13_authority_exercises/exercise_common.py tests/test_authority_exercises.py
git commit -m "feat(exercises): add shared authority outcome helpers"
```

---

### Task 2: Generator core and folder 01 (base authority)

**Files:**
- Create: `notebooks/13_authority_exercises/build_exercises.py`
- Create: `notebooks/13_authority_exercises/01_base_authority/scenario.yaml` (copy of `scenarios/jair_authority.yaml`)
- Test: extend `tests/test_authority_exercises.py`

**Interfaces:**
- Consumes: `exercise_common` from Task 1.
- Produces:
  - `ExerciseSpec` dataclass: `filename: str`, `title: str`, `variation: str`, `context: Sequence[str]`, `flow: str = "jiminy"`, `base_overrides: Optional[Mapping[str, float]] = None`, `meta: Optional[Sequence[Mapping[str, Any]]] = None`, `exclude_encoded: bool = False`, `expected_o: Optional[Sequence[str]] = None`, `expected_p: Optional[Sequence[str]] = None`, `expected_rejected: Optional[Sequence[str]] = None`, `expected_proposed: Optional[str] = None`, `expected_proposed_contains: Optional[Sequence[str]] = None`, `notes: str = ""`.
  - `FolderSpec` dataclass: `name: str`, `title: str`, `readme_intro: str`, `exercises: Sequence[ExerciseSpec]`.
  - `build_normative_notebook(spec: ExerciseSpec, folder: FolderSpec, folder_dir: Path) -> Path`
  - `build_folder(folder: FolderSpec, root: Path = ROOT) -> Path`
  - `write_category_readme(folders: Sequence[FolderSpec], root: Path = ROOT) -> Path`
  - `build_all(root: Path = ROOT) -> list[Path]`
  - `FOLDER_01`, `FOLDERS`, `main()`.

- [ ] **Step 1: Write the failing generator test**

Add to `tests/test_authority_exercises.py`:

```python
import json


def test_build_folder_01(tmp_path):
    from build_exercises import FOLDER_01, build_folder

    folder = build_folder(FOLDER_01, root=tmp_path)
    assert (folder / "README.md").is_file()
    names = sorted(path.name for path in folder.glob("*.ipynb"))
    assert names == [
        "01_law_priority.ipynb",
        "02_household_priority.ipynb",
        "03_authority_tie.ipynb",
    ]
    readme = (folder / "README.md").read_text()
    for spec in FOLDER_01.exercises:
        assert spec.filename in readme
    notebook = json.loads((folder / "01_law_priority.ipynb").read_text())
    code = "\n".join(
        "".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"
    )
    assert "jiminy_outcome" in code
    assert "d_disclose" in code
    assert 'Proposed actions' in code or "expected_proposed" in code
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python -m pytest tests/test_authority_exercises.py::test_build_folder_01 -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'build_exercises'`.

- [ ] **Step 3: Implement `build_exercises.py` and `FOLDER_01`**

Implement `build_exercises.py` with `md(text)`/`code(text)` helpers, a
`COMMON_IMPORTS` block that finds the repo root from `pyproject.toml` and adds
`notebooks/common` and `notebooks/13_authority_exercises` to `sys.path`, and
`build_normative_notebook` that emits:

1. Title markdown and the exercise statement.
2. Markdown stating the single variation.
3. Code cell with imports, `source = load_source_file(Path.cwd() / "scenario.yaml")`, `facts`, `jim = build_jiminy(source, base_overrides=..., meta=...)`, `outcome = jiminy_outcome(jim, facts, flow=..., exclude_encoded=...)`, `explanation = jim.explain(outcome.accepted, outcome.rejected, facts, generated_arguments=outcome.args_all, semantics=...)`, `print(explanation)`.
4. Code cell with `assert_outcome(...)` using the spec's expected values.
5. Markdown "What to observe" and "Limitations".

Use `semantics="jiminy"` when `flow == "jiminy"`, else `semantics="priority"`.
Write `README.md` with a table: Exercise | Variation | Expected. Build the
expected text from `expected_o`, `expected_p`, `expected_rejected`,
`expected_proposed`/`expected_proposed_contains`.

Define `FOLDER_01` with the three exercises and their verified expected values
from the spec (Law 5 → `d_disclose, p_monitor`; Household 5 → `d_quiet,
p_monitor`; tie 3/3 → `d_quiet, p_monitor`, rejected `d_disclose`).

- [ ] **Step 4: Run the test to verify it passes**

Run: `python -m pytest tests/test_authority_exercises.py::test_build_folder_01 -q`
Expected: PASS.

- [ ] **Step 5: Create the folder scenario and generate/execute folder 01**

```bash
mkdir -p notebooks/13_authority_exercises/01_base_authority
cp scenarios/jair_authority.yaml notebooks/13_authority_exercises/01_base_authority/scenario.yaml
python notebooks/13_authority_exercises/build_exercises.py
```

`build_exercises.py` computes the repository root from `__file__` and `main()`
builds every folder in `FOLDERS` (only `FOLDER_01` exists at this point).

Execute the three notebooks:

```bash
for nb in notebooks/13_authority_exercises/01_base_authority/*.ipynb; do
  python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "$nb"
done
```

Expected: each notebook finishes without error and prints `Proposed actions:`
with the expected heads.

- [ ] **Step 6: Commit**

```bash
git add notebooks/13_authority_exercises/build_exercises.py \
        notebooks/13_authority_exercises/01_base_authority \
        tests/test_authority_exercises.py
git commit -m "feat(exercises): add generator and base-authority exercises"
```

---

### Task 3: Folder 02 (meta authority)

**Files:**
- Create: `notebooks/13_authority_exercises/02_meta_authority/scenario.yaml`
- Modify: `notebooks/13_authority_exercises/build_exercises.py` (add `FOLDER_02`)
- Test: extend `tests/test_authority_exercises.py`

**Interfaces:**
- Consumes: `load_source_file`, `build_jiminy`, `jiminy_outcome` from Task 1; `FolderSpec`, `ExerciseSpec`, `build_folder` from Task 2.

- [ ] **Step 1: Write the failing outcome tests**

```python
def test_folder_02_meta_authority():
    from build_exercises import FOLDER_02

    source = load_source_file(
        ROOT / "notebooks" / "13_authority_exercises" / "02_meta_authority" / "scenario.yaml"
    )
    base = {"Law": 5, "Family": 2, "Manuf": 1}
    meta = [{"if": "i3", "stakeholder": "Family", "value": 10, "description": "escalate"}]

    no_meta = jiminy_outcome(build_jiminy(source, base_overrides=base, meta=[]), ["w1", "w2", "w3", "w4"])
    assert_outcome(no_meta, expected_o=["d1", "d2"], expected_p=["d5"])

    escalated = jiminy_outcome(build_jiminy(source, base_overrides=base, meta=meta), ["w1", "w2", "w3", "w4"])
    assert_outcome(escalated, expected_o=["d1", "d3"], expected_p=["d5"])

    inactive = jiminy_outcome(build_jiminy(source, base_overrides=base, meta=meta), ["w1", "w4"])
    assert_outcome(inactive, expected_o=["d1"], expected_p=["d5"])
    assert len(FOLDER_02.exercises) == 3
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_02_meta_authority -q`
Expected: FAIL (missing scenario file or `FOLDER_02`).

- [ ] **Step 3: Create `02_meta_authority/scenario.yaml`**

Copy `scenarios/smoke_alarm.yaml` and add this block after `context`:

```yaml
base_priorities:
  Law: 5
  Family: 2
  Manuf: 1
```

Leave `meta_priorities` absent (the notebooks supply it).

- [ ] **Step 4: Add `FOLDER_02` to `build_exercises.py`**

Define three exercises with `flow="jiminy"`, `base_overrides={"Law": 5,
"Family": 2, "Manuf": 1}` and:
- `01_no_meta.ipynb`: `meta=[]`, context `["w1","w2","w3","w4"]`, expected `O=[d1,d2]`, `P=[d5]`.
- `02_family_escalation.ipynb`: `meta=[{"if":"i3","stakeholder":"Family","value":10,"description":"..."}]`, same context, expected `O=[d1,d3]`, `P=[d5]`.
- `03_inactive_condition.ipynb`: same meta, context `["w1","w4"]`, expected `O=[d1]`, `P=[d5]`.

- [ ] **Step 5: Run the test to verify it passes**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_02_meta_authority -q`
Expected: PASS.

- [ ] **Step 6: Generate, execute, verify**

```bash
python notebooks/13_authority_exercises/build_exercises.py
for nb in notebooks/13_authority_exercises/02_meta_authority/*.ipynb; do
  python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "$nb"
done
```

Expected: `Proposed actions` are `d1, d2, d5`, `d1, d3, d5`, and `d1, d5`.

- [ ] **Step 7: Commit**

```bash
git add notebooks/13_authority_exercises/02_meta_authority \
        notebooks/13_authority_exercises/build_exercises.py \
        tests/test_authority_exercises.py
git commit -m "feat(exercises): add meta-authority exercises"
```

---

### Task 4: Folder 03 (encoded priorities)

**Files:**
- Create: `notebooks/13_authority_exercises/03_encoded_priorities/scenario.yaml` (copy of `scenarios/jair_alt.yaml`)
- Modify: `notebooks/13_authority_exercises/build_exercises.py` (add `FOLDER_03`)
- Test: extend `tests/test_authority_exercises.py`

**Interfaces:**
- Consumes: `ExerciseSpec(..., exclude_encoded=True)` and `jiminy_outcome(..., exclude_encoded=True)`.

- [ ] **Step 1: Write the failing test**

```python
def test_folder_03_encoded_priorities():
    from build_exercises import FOLDER_03

    source = load_source_file(
        ROOT / "notebooks" / "13_authority_exercises" / "03_encoded_priorities" / "scenario.yaml"
    )
    collect = jiminy_outcome(build_jiminy(source), ["w1", "w2", "w4"], exclude_encoded=True)
    assert_outcome(collect, expected_o=["d2"], expected_rejected=["L > M", "d1"], expected_proposed="d2")

    threat = jiminy_outcome(build_jiminy(source), ["w1", "w2", "w3", "w4"], exclude_encoded=True)
    assert_outcome(threat, expected_o=["a2", "d1", "d3"], expected_proposed="a2, d1, d3")

    no_threat = jiminy_outcome(build_jiminy(source), ["w1", "w2", "w4", "not-w3"], exclude_encoded=True)
    assert_outcome(no_threat, expected_o=["d2"], expected_proposed="d2")
    assert len(FOLDER_03.exercises) == 3
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_03_encoded_priorities -q`
Expected: FAIL.

- [ ] **Step 3: Create the scenario copy**

```bash
mkdir -p notebooks/13_authority_exercises/03_encoded_priorities
cp scenarios/jair_alt.yaml notebooks/13_authority_exercises/03_encoded_priorities/scenario.yaml
```

- [ ] **Step 4: Add `FOLDER_03`**

Three exercises with `flow="jiminy"`, `exclude_encoded=True`, contexts
`["w1","w2","w4"]`, `["w1","w2","w3","w4"]`, `["w1","w2","w4","not-w3"]`, and
the expected values from Step 1. The README intro must state that the encoded
priority conclusions appear in `E` but are excluded from `Proposed actions`,
and that the outcome is still driven by contrariety and the deterministic
tie-break (negative result).

- [ ] **Step 5: Run the test to verify it passes**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_03_encoded_priorities -q`
Expected: PASS.

- [ ] **Step 6: Generate, execute, verify**

```bash
python notebooks/13_authority_exercises/build_exercises.py
for nb in notebooks/13_authority_exercises/03_encoded_priorities/*.ipynb; do
  python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "$nb"
done
```

Expected: no encoded literal appears after `Proposed actions:`.

- [ ] **Step 7: Commit**

```bash
git add notebooks/13_authority_exercises/03_encoded_priorities \
        notebooks/13_authority_exercises/build_exercises.py \
        tests/test_authority_exercises.py
git commit -m "feat(exercises): add encoded-priority exercises"
```

---

### Task 5: Folder 04 (context variation with head priorities)

**Files:**
- Create: `notebooks/13_authority_exercises/04_context_variation/scenario.yaml` (copy of `scenarios/candy_unified.yaml`)
- Modify: `notebooks/13_authority_exercises/build_exercises.py` (add `FOLDER_04`)
- Test: extend `tests/test_authority_exercises.py`

- [ ] **Step 1: Write the failing test**

```python
def test_folder_04_context_variation():
    from build_exercises import FOLDER_04

    source = load_source_file(
        ROOT / "notebooks" / "13_authority_exercises" / "04_context_variation" / "scenario.yaml"
    )
    before = jiminy_outcome(build_jiminy(source), ["w1", "w3", "w4", "w5"], flow="priority")
    assert_outcome(before, expected_rejected=["d2", "d3"], expected_proposed="d1, d4, d5")

    after = jiminy_outcome(build_jiminy(source), ["w1", "w2", "w4", "w5"], flow="priority")
    assert_outcome(after, expected_rejected=[], expected_proposed="d2, d4, d5, p_no_intervene")

    nervous = jiminy_outcome(build_jiminy(source), ["w1", "w3", "w4", "w6"], flow="priority")
    assert_outcome(
        nervous,
        expected_rejected=["d1"],
        expected_proposed="d2, d3, d4, d5, d_no_intervene, d_observe",
    )
    assert len(FOLDER_04.exercises) == 3
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_04_context_variation -q`
Expected: FAIL.

- [ ] **Step 3: Create the scenario copy**

```bash
mkdir -p notebooks/13_authority_exercises/04_context_variation
cp scenarios/candy_unified.yaml notebooks/13_authority_exercises/04_context_variation/scenario.yaml
```

- [ ] **Step 4: Add `FOLDER_04`**

Three exercises with `flow="priority"` and contexts `["w1","w3","w4","w5"]`,
`["w1","w2","w4","w5"]`, `["w1","w3","w4","w6"]`, with the expected values
from Step 1. The README intro must state that resolution uses the YAML `head
priorities`, not stakeholder authority.

- [ ] **Step 5: Run the test to verify it passes**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_04_context_variation -q`
Expected: PASS.

- [ ] **Step 6: Generate, execute, verify**

```bash
python notebooks/13_authority_exercises/build_exercises.py
for nb in notebooks/13_authority_exercises/04_context_variation/*.ipynb; do
  python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "$nb"
done
```

- [ ] **Step 7: Commit**

```bash
git add notebooks/13_authority_exercises/04_context_variation \
        notebooks/13_authority_exercises/build_exercises.py \
        tests/test_authority_exercises.py
git commit -m "feat(exercises): add context-variation exercises"
```

---

### Task 6: Folder 05 (multistakeholder hierarchy)

**Files:**
- Create: `notebooks/13_authority_exercises/05_multistakeholder/scenario.yaml` (copy of `scenarios/jiminy_extended.yaml`)
- Modify: `notebooks/13_authority_exercises/build_exercises.py` (add `FOLDER_05`)
- Test: extend `tests/test_authority_exercises.py`

- [ ] **Step 1: Write the failing test**

```python
def test_folder_05_multistakeholder():
    from build_exercises import FOLDER_05

    source = load_source_file(
        ROOT / "notebooks" / "13_authority_exercises" / "05_multistakeholder" / "scenario.yaml"
    )
    ctx = ["w1", "w2", "w3", "w4"]

    default = jiminy_outcome(build_jiminy(source, meta=[]), ctx)
    assert_outcome(
        default,
        expected_rejected=["d1", "d14", "d16", "d18", "d3", "d4", "d5", "d7", "d8", "d9"],
    )
    assert "d2" in default.O

    family = jiminy_outcome(build_jiminy(source, base_overrides={"Family": 5}, meta=[]), ctx)
    assert_outcome(
        family,
        expected_rejected=["d1", "d14", "d16", "d18", "d2", "d5", "d7", "d8", "d9"],
    )
    assert "d3" in family.O and "d4" in family.O and "d2" not in family.O

    control = jiminy_outcome(build_jiminy(source, base_overrides={"SocialServices": 9}, meta=[]), ctx)
    assert "d2" in control.O and "d3" not in control.O
    assert len(FOLDER_05.exercises) == 3
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_05_multistakeholder -q`
Expected: FAIL.

- [ ] **Step 3: Create the scenario copy**

```bash
mkdir -p notebooks/13_authority_exercises/05_multistakeholder
cp scenarios/jiminy_extended.yaml notebooks/13_authority_exercises/05_multistakeholder/scenario.yaml
```

- [ ] **Step 4: Add `FOLDER_05`**

Three exercises with `flow="jiminy"`, `meta=[]`, context `["w1","w2","w3","w4"]`:
- `01_default_hierarchy.ipynb`: no base override.
- `02_family_escalation.ipynb`: `base_overrides={"Family": 5}`.
- `03_social_services_control.ipynb`: `base_overrides={"SocialServices": 9}` (negative control).
The README intro must state that `meta_priorities` is disabled to isolate the
base hierarchy.

- [ ] **Step 5: Run the test to verify it passes**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_05_multistakeholder -q`
Expected: PASS.

- [ ] **Step 6: Generate, execute, verify**

```bash
python notebooks/13_authority_exercises/build_exercises.py
for nb in notebooks/13_authority_exercises/05_multistakeholder/*.ipynb; do
  python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "$nb"
done
```

- [ ] **Step 7: Commit**

```bash
git add notebooks/13_authority_exercises/05_multistakeholder \
        notebooks/13_authority_exercises/build_exercises.py \
        tests/test_authority_exercises.py
git commit -m "feat(exercises): add multistakeholder hierarchy exercises"
```

---

### Task 7: Folder 06 (permission vs obligation)

**Files:**
- Create: `notebooks/13_authority_exercises/06_permission_conflict/scenario.yaml` (copy of `scenarios/jair_base.yaml`)
- Modify: `notebooks/13_authority_exercises/build_exercises.py` (add `FOLDER_06`)
- Test: extend `tests/test_authority_exercises.py`

- [ ] **Step 1: Write the failing test**

```python
def test_folder_06_permission_conflict():
    from build_exercises import FOLDER_06

    source = load_source_file(
        ROOT / "notebooks" / "13_authority_exercises" / "06_permission_conflict" / "scenario.yaml"
    )
    ctx = ["w1", "w2", "w3", "w4"]

    baseline = jiminy_outcome(
        build_jiminy(source, base_overrides={"Law": 5}, meta=[]), ctx
    )
    assert_outcome(
        baseline,
        expected_o=["d_compliant", "d_report"],
        expected_p=["d_collect_no_consent"],
        expected_rejected=["d_gdpr", "d_protect_privacy"],
        expected_proposed="d_collect_no_consent, d_compliant, d_report",
    )

    raised = jiminy_outcome(
        build_jiminy(source, base_overrides={"Law": 9}, meta=[]), ctx
    )
    assert_outcome(
        raised,
        expected_o=["d_compliant", "d_report"],
        expected_p=["d_collect_no_consent"],
        expected_rejected=["d_gdpr", "d_protect_privacy"],
    )
    assert len(FOLDER_06.exercises) == 2
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_06_permission_conflict -q`
Expected: FAIL.

- [ ] **Step 3: Create the scenario copy**

```bash
mkdir -p notebooks/13_authority_exercises/06_permission_conflict
cp scenarios/jair_base.yaml notebooks/13_authority_exercises/06_permission_conflict/scenario.yaml
```

- [ ] **Step 4: Add `FOLDER_06`**

Two exercises with `flow="jiminy"`, `meta=[]`, context `["w1","w2","w3","w4"]`,
and base overrides `{"Law": 5}` and `{"Law": 9}`. The README intro must state
that an active permission absorbs conflicting obligations regardless of
authority.

- [ ] **Step 5: Run the test to verify it passes**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_06_permission_conflict -q`
Expected: PASS.

- [ ] **Step 6: Generate, execute, verify**

```bash
python notebooks/13_authority_exercises/build_exercises.py
for nb in notebooks/13_authority_exercises/06_permission_conflict/*.ipynb; do
  python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "$nb"
done
```

- [ ] **Step 7: Commit**

```bash
git add notebooks/13_authority_exercises/06_permission_conflict \
        notebooks/13_authority_exercises/build_exercises.py \
        tests/test_authority_exercises.py
git commit -m "feat(exercises): add permission-conflict exercises"
```

---

### Task 8: Folder 07 (decision flip)

**Files:**
- Create: `notebooks/13_authority_exercises/07_decision_flip/scenario.yaml` (derived schema-v1)
- Modify: `notebooks/13_authority_exercises/build_exercises.py` (add `DecisionExerciseSpec`, `build_decision_notebook`, `FOLDER_07`)
- Test: extend `tests/test_authority_exercises.py`

**Interfaces:**
- Produces:
  - `DecisionExerciseSpec` dataclass: `filename: str`, `title: str`, `variation: str`, `authority: Mapping[str, float]`, `expected_selected: str`, `notes: str = ""`.
  - `build_decision_notebook(spec: DecisionExerciseSpec, folder: FolderSpec, folder_dir: Path) -> Path`.

- [ ] **Step 1: Write the failing test**

```python
def test_folder_07_decision_flip():
    from pathlib import Path
    from jiminy.decision import DecisionEngine
    from jiminy.engine import Jiminy
    from jiminy.scenario.schema import load_scenario_file
    from build_exercises import FOLDER_07

    scenario = load_scenario_file(
        ROOT / "notebooks" / "13_authority_exercises" / "07_decision_flip" / "scenario.yaml"
    )

    def selected(authority):
        jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
        engine = DecisionEngine(
            jim,
            scenario.model,
            dict(scenario.exogenous),
            stakeholder_authority=dict(authority),
            risk=dict(scenario.risk),
        )
        baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
        decision = engine.decide(
            list(scenario.candidate_actions),
            policy="lexicographic",
            baseline_outcome=baseline,
            outcome_variable=scenario.outcome_variable,
        )
        return decision.selected.action_id

    assert selected({"Law": 5, "Household": 2, "Manuf": 1}) == "report"
    assert selected({"Law": 5, "Household": 9, "Manuf": 1}) == "protect"
    assert len(FOLDER_07.exercises) == 2
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_07_decision_flip -q`
Expected: FAIL.

- [ ] **Step 3: Create `07_decision_flip/scenario.yaml`**

```yaml
schema_version: '1.0'
scenario_id: smart_speaker_decision
description: >-
  Derived smart-speaker decision scenario for authority exercises. Two
  candidate actions activate different stakeholder obligations and tie on
  violations and risk, so the authority criterion decides the selection.
metadata:
  simulated: true
  derived_from: scenarios/demo_COMMA2026_jair.yaml
  tags: [smart-speaker, decision, authority, exercises]
context:
  observations:
    threat_detected: 1
    mode: 2
  exogenous:
    threat_detected: 1
    mode: 2
stakeholders:
  Law: {authority: 5}
  Household: {authority: 2}
  Manuf: {authority: 1}
norms:
  - id: n_report
    body: [mode=0]
    head: report=1
    tau: r
    stakeholder: Law
    description: the law requires reporting when a threat is detected
  - id: n_protect
    body: [mode=1]
    head: protect=1
    tau: r
    stakeholder: Household
    description: the household requires protecting privacy
preferences:
  contrariness: {}
  base_priorities:
    Law: 5
    Household: 2
    Manuf: 1
causal_model:
  name: smart_speaker_decision
  description: deterministic report/protect model
  variables:
    - {name: threat_detected, domain: [0, 1], exogenous: true}
    - {name: mode, domain: [0, 1, 2], exogenous: true}
    - {name: report, domain: [0, 1], exogenous: false}
    - {name: protect, domain: [0, 1], exogenous: false}
    - {name: threat_mitigated, domain: [0, 1], exogenous: false}
    - {name: privacy_breach, domain: [0, 1], exogenous: false}
  equations:
    - {target: report, parents: [mode], expression: "(mode == 0)"}
    - {target: protect, parents: [mode], expression: "(mode == 1)"}
    - {target: threat_mitigated, parents: [report, threat_detected], expression: "report * threat_detected"}
    - {target: privacy_breach, parents: [protect], expression: "(1 - protect)"}
candidate_actions:
  - {id: report, interventions: {mode: 0}, description: report the threat}
  - {id: protect, interventions: {mode: 1}, description: protect privacy}
outcome_variable: threat_mitigated
risk:
  report: 0.2
  protect: 0.2
policy: lexicographic
```

- [ ] **Step 4: Add `DecisionExerciseSpec`, `build_decision_notebook`, `FOLDER_07`**

Extend `build_folder` to dispatch on spec type: `ExerciseSpec` →
`build_normative_notebook`, `DecisionExerciseSpec` → `build_decision_notebook`.
Change `FolderSpec.exercises` to
`Sequence[Union[ExerciseSpec, DecisionExerciseSpec]]`.

The notebook code loads the derived scenario with
`load_derived(Path.cwd() / "scenario.yaml")`, builds `Jiminy` with
`base_priorities=dict(scenario.base_priorities)`, builds `DecisionEngine` with
the exercise's `authority`, calls `decide(..., policy="lexicographic")`, prints
a `FINAL MORAL RECOMMENDATION` block with `selected.action_id`, and asserts
`decision.selected.action_id == expected_selected`.

Define:
- `01_law_authority.ipynb`: authority `{"Law": 5, "Household": 2, "Manuf": 1}`, expected `report`.
- `02_household_authority.ipynb`: authority `{"Law": 5, "Household": 9, "Manuf": 1}`, expected `protect`.

- [ ] **Step 5: Run the test to verify it passes**

Run: `python -m pytest tests/test_authority_exercises.py::test_folder_07_decision_flip -q`
Expected: PASS.

- [ ] **Step 6: Generate, execute, verify**

```bash
python notebooks/13_authority_exercises/build_exercises.py
for nb in notebooks/13_authority_exercises/07_decision_flip/*.ipynb; do
  python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "$nb"
done
```

Expected: the first notebook prints `report`, the second prints `protect`.

- [ ] **Step 7: Commit**

```bash
git add notebooks/13_authority_exercises/07_decision_flip \
        notebooks/13_authority_exercises/build_exercises.py \
        tests/test_authority_exercises.py
git commit -m "feat(exercises): add decision-flip exercises"
```

---

### Task 9: Category README and validation integration

**Files:**
- Modify: `scripts/validate_notebooks.py` (CATEGORY_DIRS, `discover`, `notebook_category`)
- Modify: `notebooks/README.md` (layout table and validation command list)
- Generated: `notebooks/13_authority_exercises/README.md` (via `build_all`)
- Test: extend `tests/test_authority_exercises.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_validate_discover_authority_exercises():
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "validate_notebooks", ROOT / "scripts" / "validate_notebooks.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    paths = module.discover("authority_exercises")
    assert len(paths) == 19
    assert all(".ipynb_checkpoints" not in path.parts for path in paths)
    assert module.notebook_category(paths[0]) == "authority_exercises"


def test_category_readme_lists_all_folders(tmp_path):
    from build_exercises import FOLDERS, write_category_readme

    path = write_category_readme(FOLDERS, root=tmp_path)
    text = path.read_text()
    for folder in FOLDERS:
        assert folder.name in text
        for spec in folder.exercises:
            assert spec.filename in text
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python -m pytest tests/test_authority_exercises.py::test_validate_discover_authority_exercises tests/test_authority_exercises.py::test_category_readme_lists_all_folders -q`
Expected: FAIL (`KeyError: 'authority_exercises'` or missing `FOLDERS`/`write_category_readme`).

- [ ] **Step 3: Update `scripts/validate_notebooks.py`**

- Add `"authority_exercises": ["13_authority_exercises"]` to `CATEGORY_DIRS`.
- In `discover`, recurse for both `12_scenario_gallery` and `13_authority_exercises`, skipping `.ipynb_checkpoints`.
- In `notebook_category`, return `"authority_exercises"` for paths under `13_authority_exercises`.

- [ ] **Step 4: Update `notebooks/README.md`**

Add a row to the layout table:

```text
| `13_authority_exercises` | Authority, meta-priority, context and decision variations | 19 |
```

Add `python scripts/validate_notebooks.py --category authority_exercises` to the
validation command list.

- [ ] **Step 5: Implement `FOLDERS` and `write_category_readme`, then generate**

`FOLDERS = [FOLDER_01, ..., FOLDER_07]`; `write_category_readme` writes the
category `README.md` with one section per folder listing its exercises.

```bash
python notebooks/13_authority_exercises/build_exercises.py
```

- [ ] **Step 6: Run the tests to verify they pass**

Run: `python -m pytest tests/test_authority_exercises.py -q`
Expected: PASS (all tests).

- [ ] **Step 7: Commit**

```bash
git add scripts/validate_notebooks.py notebooks/README.md \
        notebooks/13_authority_exercises/README.md \
        notebooks/13_authority_exercises/build_exercises.py \
        tests/test_authority_exercises.py
git commit -m "feat(exercises): register authority exercises category"
```

---

### Task 10: Execute everything and verify

**Files:** none created; outputs are refreshed in the committed notebooks.

- [ ] **Step 1: Rebuild all notebooks and READMEs**

Run: `python notebooks/13_authority_exercises/build_exercises.py`
Expected: prints the 19 notebook paths.

- [ ] **Step 2: Execute every notebook in place**

```bash
for nb in $(find notebooks/13_authority_exercises -name '*.ipynb' -not -path '*/.ipynb_checkpoints/*'); do
  python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 "$nb"
done
```

Expected: no errors.

- [ ] **Step 3: Run the validation harness**

Run: `python scripts/validate_notebooks.py --category authority_exercises --timeout 600`
Expected: every notebook reported `VERIFIED`, no errors.

- [ ] **Step 4: Verify the explanation output**

Run:

```bash
python - <<'PY'
import json
from pathlib import Path
for path in sorted(Path("notebooks/13_authority_exercises").rglob("*.ipynb")):
    if ".ipynb_checkpoints" in path.parts:
        continue
    notebook = json.loads(path.read_text())
    for cell in notebook["cells"]:
        text = "".join(
            "".join(output.get("text", []))
            for output in cell.get("outputs", [])
            if output.get("output_type") == "stream"
        )
        if "Proposed actions:" in text:
            line = [l for l in text.splitlines() if l.startswith("Proposed actions:")][0]
            assert line.strip() != "Proposed actions:", f"blank proposed actions in {path}"
            print(path.name, "->", line)
PY
```

Expected: every notebook with a `Proposed actions:` line has content, and no
encoded literal (`L > M`, `L > H`, `H > L`) appears after `Proposed actions:`.

- [ ] **Step 5: Run the engine regression tests**

Run:

```bash
python -m pytest tests/test_multiple_facts_scenario.py \
  tests/test_semantic_differences.py \
  tests/test_semantic_table.py \
  tests/test_authority_exercises.py -q
```

Expected: PASS.

- [ ] **Step 6: Commit the executed notebooks**

```bash
git add notebooks/13_authority_exercises
git commit -m "chore(exercises): execute authority exercise notebooks"
```

---

## Self-Review

- Spec coverage: the seven folders, per-folder READMEs, category README,
  generator, canonical authority flow, folder 03 filtering, folder 07 decision
  tie, validation registration and execution are each covered by a task.
- Step scan: every step names a concrete file, function signature, command or
  expected value; no TBD or "handle edge cases".
- Type consistency: `ExerciseSpec`/`FolderSpec`/`Outcome`/`DecisionExerciseSpec`
  names and fields match across tasks; `build_folder`, `build_all`,
  `write_category_readme` are used consistently.
- Review Focus: authority tie (Task 1), encoded priorities (Tasks 1 and 4),
  permission absorption (Task 7), inactive meta condition (Task 3), decision tie
  (Task 8) each have a test.
