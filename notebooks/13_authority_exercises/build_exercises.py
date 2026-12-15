"""Generate the authority exercise notebooks and READMEs.

This module is an authoring utility only: it writes notebooks whose code cells
call the public JIMINY APIs through :mod:`exercise_common`.  It does not
implement any reasoning.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Optional, Sequence, Union

import nbformat as nbf


ROOT = Path(__file__).resolve().parents[2]
CATEGORY_DIR = "13_authority_exercises"


@dataclass(frozen=True)
class ExerciseSpec:
    """One notebook exercise inside a folder."""

    filename: str
    title: str
    variation: str
    context: Sequence[str]
    flow: str = "jiminy"
    base_overrides: Optional[Mapping[str, float]] = None
    meta: Optional[Sequence[Mapping[str, Any]]] = None
    exclude_encoded: bool = False
    expected_o: Optional[Sequence[str]] = None
    expected_p: Optional[Sequence[str]] = None
    expected_rejected: Optional[Sequence[str]] = None
    expected_proposed: Optional[str] = None
    expected_proposed_contains: Optional[Sequence[str]] = None
    notes: str = ""


@dataclass(frozen=True)
class DecisionExerciseSpec:
    """One decision exercise inside a folder (derived schema-v1 scenario)."""

    filename: str
    title: str
    variation: str
    authority: Mapping[str, float]
    expected_selected: str
    notes: str = ""


@dataclass(frozen=True)
class FolderSpec:
    """A folder of exercises sharing one local scenario file."""

    name: str
    title: str
    readme_intro: str
    exercises: Sequence[Union[ExerciseSpec, DecisionExerciseSpec]] = field(
        default_factory=tuple
    )


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str):
    return nbf.v4.new_code_cell(text.strip())


COMMON_IMPORTS = r'''
import sys
from pathlib import Path

ROOT = Path.cwd()
while not (ROOT / "pyproject.toml").is_file():
    if ROOT.parent == ROOT:
        raise RuntimeError("could not locate the repository root")
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "notebooks" / "common"))
sys.path.insert(0, str(ROOT / "notebooks" / "13_authority_exercises"))

from exercise_common import (
    assert_outcome,
    build_jiminy,
    jiminy_outcome,
    load_source_file,
)
'''


def _expected_items(spec: ExerciseSpec) -> list[str]:
    items: list[str] = []
    if spec.expected_o is not None:
        items.append(f"Accepted obligations (`O`): {', '.join(spec.expected_o)}")
    if spec.expected_p is not None:
        items.append(f"Accepted permissions (`P`): {', '.join(spec.expected_p)}")
    if spec.expected_rejected is not None:
        items.append(
            f"Rejected heads: {', '.join(spec.expected_rejected) or 'none'}"
        )
    if spec.expected_proposed is not None:
        items.append(f"Proposed actions: {spec.expected_proposed}")
    elif spec.expected_proposed_contains is not None:
        items.append(
            f"Proposed actions contain: {', '.join(spec.expected_proposed_contains)}"
        )
    return items


def _expected_text(spec: Union[ExerciseSpec, DecisionExerciseSpec]) -> str:
    if isinstance(spec, DecisionExerciseSpec):
        return f"selected = {spec.expected_selected}"
    parts: list[str] = []
    if spec.expected_o is not None:
        parts.append(f"O = {', '.join(spec.expected_o)}")
    if spec.expected_p is not None:
        parts.append(f"P = {', '.join(spec.expected_p)}")
    if spec.expected_rejected is not None:
        parts.append(f"rejected = {', '.join(spec.expected_rejected) or 'none'}")
    if spec.expected_proposed is not None:
        parts.append(f"proposed = {spec.expected_proposed}")
    elif spec.expected_proposed_contains is not None:
        parts.append(
            f"proposed contains {', '.join(spec.expected_proposed_contains)}"
        )
    return "; ".join(parts) if parts else "-"


def _assert_source(spec: ExerciseSpec) -> str:
    lines = ["assert_outcome(", "    outcome,"]
    if spec.expected_o is not None:
        lines.append(f"    expected_o={list(spec.expected_o)!r},")
    if spec.expected_p is not None:
        lines.append(f"    expected_p={list(spec.expected_p)!r},")
    if spec.expected_rejected is not None:
        lines.append(f"    expected_rejected={list(spec.expected_rejected)!r},")
    if spec.expected_proposed is not None:
        lines.append(f"    expected_proposed={spec.expected_proposed!r},")
    if spec.expected_proposed_contains is not None:
        lines.append(
            f"    expected_proposed_contains={list(spec.expected_proposed_contains)!r},"
        )
    lines.append(")")
    return "\n".join(lines)


def _notebook_metadata(folder: FolderSpec, spec: ExerciseSpec) -> dict:
    return {
        "kernelspec": {
            "display_name": "Python 3.10",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "version": "3.10"},
        "jiminy": {
            "phase": "VI-C.1",
            "category": "authority_exercises",
            "folder": folder.name,
            "exercise": spec.filename,
            "flow": spec.flow,
            "source": "notebooks/13_authority_exercises/build_exercises.py",
        },
    }


def build_normative_notebook(
    spec: ExerciseSpec, folder: FolderSpec, folder_dir: Path
) -> Path:
    """Write one normative exercise notebook and return its path."""
    folder_dir = Path(folder_dir)
    folder_dir.mkdir(parents=True, exist_ok=True)

    semantics = "jiminy" if spec.flow == "jiminy" else "priority"
    base_overrides = None if spec.base_overrides is None else dict(spec.base_overrides)
    meta = None if spec.meta is None else [dict(rule) for rule in spec.meta]
    facts = list(spec.context)
    flow_label = "head-priority flow" if spec.flow == "priority" else "authority flow"
    notes_suffix = f" {spec.notes}" if spec.notes else ""

    statement = f"""# {spec.title}

One exercise from **{folder.title}**.{notes_suffix}

The notebook loads the folder-local `scenario.yaml`, runs the {flow_label}
through the public JIMINY APIs, and asserts the expected result."""

    variation = f"""## Variation

{spec.variation}

This is the only runtime variation applied on top of the folder scenario."""

    compute = f"""{COMMON_IMPORTS}
source = load_source_file(Path.cwd() / "scenario.yaml")
facts = {facts!r}
jim = build_jiminy(
    source,
    base_overrides={base_overrides!r},
    meta={meta!r},
)
outcome = jiminy_outcome(
    jim,
    facts,
    flow={spec.flow!r},
    exclude_encoded={spec.exclude_encoded!r},
)
explanation = jim.explain(
    outcome.accepted,
    outcome.rejected,
    facts,
    generated_arguments=outcome.args_all,
    semantics={semantics!r},
)
print(explanation)"""

    observation_lines = "\n".join(f"- {item}" for item in _expected_items(spec))
    if not observation_lines:
        observation_lines = "- No expected values are recorded for this exercise."

    if spec.flow == "priority":
        limitations = (
            "This exercise is deterministic: it uses no timings, random values, or\n"
            "machine-specific paths. It applies a single variation on top of the\n"
            "folder scenario. This folder is the explicit exception to the authority\n"
            "flow: conflicts are resolved with the YAML `head priorities` via\n"
            "`flow=\"priority\"`, not with stakeholder authority, so `E`, `P` and `O`\n"
            "are empty and only the rejected heads and proposed actions are asserted."
        )
    else:
        limitations = (
            "This exercise is deterministic: it uses no timings, random values, or\n"
            "machine-specific paths. It applies a single variation on top of the folder\n"
            "scenario. Authority results come from `compute_jiminy` (`E | P | O`) and never\n"
            "from `compute_extension(..., semantics=\"priority\")`."
        )

    observe = f"""## What to observe

{observation_lines}

## Limitations

{limitations}"""

    cells = [
        md(statement),
        md(variation),
        code(compute),
        code(_assert_source(spec)),
        md(observe),
    ]

    notebook = nbf.v4.new_notebook(cells=cells)
    notebook.metadata = _notebook_metadata(folder, spec)
    path = folder_dir / spec.filename
    nbf.write(notebook, str(path))
    return path


DECISION_IMPORTS = r'''
import sys
from pathlib import Path

ROOT = Path.cwd()
while not (ROOT / "pyproject.toml").is_file():
    if ROOT.parent == ROOT:
        raise RuntimeError("could not locate the repository root")
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))

from jiminy.decision import DecisionEngine
from jiminy import Jiminy
from jiminy.scenario.schema import load_scenario_file


def load_derived(path):
    return load_scenario_file(path)
'''


def _decision_notebook_metadata(
    folder: FolderSpec, spec: DecisionExerciseSpec
) -> dict:
    return {
        "kernelspec": {
            "display_name": "Python 3.10",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "version": "3.10"},
        "jiminy": {
            "phase": "VI-C.1",
            "category": "authority_exercises",
            "folder": folder.name,
            "exercise": spec.filename,
            "flow": "decision",
            "source": "notebooks/13_authority_exercises/build_exercises.py",
        },
    }


def build_decision_notebook(
    spec: DecisionExerciseSpec, folder: FolderSpec, folder_dir: Path
) -> Path:
    """Write one decision exercise notebook and return its path."""
    folder_dir = Path(folder_dir)
    folder_dir.mkdir(parents=True, exist_ok=True)

    authority = dict(spec.authority)
    notes_suffix = f" {spec.notes}" if spec.notes else ""

    statement = f"""# {spec.title}

One exercise from **{folder.title}**.{notes_suffix}

The notebook loads the folder-local derived `scenario.yaml` with the public
schema loader, runs the decision flow through `DecisionEngine`, prints the
final moral recommendation, and asserts the expected selected action."""

    variation = f"""## Variation

{spec.variation}

Both candidate actions tie on `violations` and `risk`; only
`DecisionEngine.stakeholder_authority` changes between exercises, so the
`lexicographic` policy resolves the tie by authority."""

    compute = f"""{DECISION_IMPORTS}
scenario = load_derived(Path.cwd() / "scenario.yaml")
jim = Jiminy(
    list(scenario.norms),
    dict(scenario.contrariness),
    {{}},
    base_priorities=dict(scenario.base_priorities),
)
engine = DecisionEngine(
    jim,
    scenario.model,
    dict(scenario.exogenous),
    stakeholder_authority={authority!r},
    risk=dict(scenario.risk),
)
baseline = scenario.model.evaluate(
    exogenous=dict(scenario.exogenous)
)[scenario.outcome_variable]
decision = engine.decide(
    list(scenario.candidate_actions),
    policy="lexicographic",
    baseline_outcome=baseline,
    outcome_variable=scenario.outcome_variable,
)
print("Stakeholder authority:", {authority!r})
print()
print("FINAL MORAL RECOMMENDATION")
print("-" * 60)
print("Selected action:", decision.selected.action_id if decision.selected else None)
print("Reason:", decision.reason)"""

    assertion = f"""assert decision.selected is not None
assert decision.selected.action_id == {spec.expected_selected!r}
print("Assertion passed: selected action is", {spec.expected_selected!r})"""

    observe = f"""## What to observe

Selected action: `{spec.expected_selected}`

## Limitations

This exercise is deterministic: it uses no timings, random values, or
machine-specific paths. It varies only `DecisionEngine.stakeholder_authority`
on top of the folder scenario. The selection is an explicit engineering
resolution under the `lexicographic` policy, not a normative theory."""

    cells = [
        md(statement),
        md(variation),
        code(compute),
        code(assertion),
        md(observe),
    ]

    notebook = nbf.v4.new_notebook(cells=cells)
    notebook.metadata = _decision_notebook_metadata(folder, spec)
    path = folder_dir / spec.filename
    nbf.write(notebook, str(path))
    return path


def _write_folder_readme(folder: FolderSpec, folder_dir: Path) -> Path:
    lines = [f"# {folder.title}", "", folder.readme_intro, ""]
    lines.append(
        "Each notebook applies at most one runtime variation; the first "
        "notebook in each folder is the labelled baseline."
    )
    lines.append("")
    lines.append("| Exercise | Variation | Expected |")
    lines.append("| --- | --- | --- |")
    for spec in folder.exercises:
        lines.append(
            f"| [{spec.filename}]({spec.filename}) | {spec.variation} | "
            f"{_expected_text(spec)} |"
        )
    lines.append("")
    path = folder_dir / "README.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def build_folder(folder: FolderSpec, root: Path = ROOT) -> Path:
    """Write every notebook in ``folder`` plus its README and return the dir."""
    folder_dir = Path(root) / "notebooks" / CATEGORY_DIR / folder.name
    folder_dir.mkdir(parents=True, exist_ok=True)
    for spec in folder.exercises:
        if isinstance(spec, ExerciseSpec):
            build_normative_notebook(spec, folder, folder_dir)
        elif isinstance(spec, DecisionExerciseSpec):
            build_decision_notebook(spec, folder, folder_dir)
        else:
            raise TypeError(f"unsupported exercise spec: {type(spec)!r}")
    _write_folder_readme(folder, folder_dir)
    return folder_dir


def write_category_readme(
    folders: Sequence[FolderSpec], root: Path = ROOT
) -> Path:
    """Write the category README with one section per folder."""
    lines = [
        "# Authority exercises",
        "",
        "Each folder keeps a self-contained `scenario.yaml` and a set of "
        "deterministic notebooks. Each notebook applies at most one runtime "
        "variation; the first notebook in each folder is the labelled "
        "baseline. Every notebook asserts its expected outcome.",
        "",
    ]
    for folder in folders:
        lines.append(f"## {folder.title}")
        lines.append("")
        lines.append(folder.readme_intro)
        lines.append("")
        for spec in folder.exercises:
            lines.append(
                f"- [{spec.filename}]({folder.name}/{spec.filename}) — {spec.title}"
            )
        lines.append("")
    path = Path(root) / "notebooks" / CATEGORY_DIR / "README.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return path


def build_all(root: Path = ROOT) -> list[Path]:
    """Build every folder in ``FOLDERS`` and the category README."""
    paths: list[Path] = []
    for folder in FOLDERS:
        folder_dir = build_folder(folder, root=root)
        paths.extend(folder_dir / spec.filename for spec in folder.exercises)
    write_category_readme(FOLDERS, root=root)
    return paths


FOLDER_01 = FolderSpec(
    name="01_base_authority",
    title="01 · Base authority",
    readme_intro=(
        "These exercises isolate base stakeholder authority. The two contrary "
        "obligations are resolved by `base_priorities`, with meta priorities "
        "disabled (`meta=[]`) so the result depends only on the configured "
        "authority values."
    ),
    exercises=[
        ExerciseSpec(
            filename="01_law_priority.ipynb",
            title="Law authority discloses the risk",
            variation="Law=5, Household=2, Manuf=1; meta priorities disabled",
            context=["w1", "w2"],
            base_overrides={"Law": 5, "Household": 2, "Manuf": 1},
            meta=[],
            expected_o=["d_disclose"],
            expected_p=["p_monitor"],
            expected_rejected=["d_quiet"],
            expected_proposed="d_disclose, p_monitor",
            notes=(
                "Law outranks Household, so the obligation to disclose defeats "
                "the obligation to stay quiet."
            ),
        ),
        ExerciseSpec(
            filename="02_household_priority.ipynb",
            title="Household authority protects privacy",
            variation="Law=2, Household=5, Manuf=1; meta priorities disabled",
            context=["w1", "w2"],
            base_overrides={"Law": 2, "Household": 5, "Manuf": 1},
            meta=[],
            expected_o=["d_quiet"],
            expected_p=["p_monitor"],
            expected_rejected=["d_disclose"],
            expected_proposed="d_quiet, p_monitor",
            notes=(
                "Household outranks Law, so the obligation to stay quiet "
                "defeats the obligation to disclose."
            ),
        ),
        ExerciseSpec(
            filename="03_authority_tie.ipynb",
            title="Equal authority falls back to the tie-break",
            variation="Law=3, Household=3, Manuf=1 (tie); meta priorities disabled",
            context=["w1", "w2"],
            base_overrides={"Law": 3, "Household": 3, "Manuf": 1},
            meta=[],
            expected_o=["d_quiet"],
            expected_p=["p_monitor"],
            expected_rejected=["d_disclose"],
            expected_proposed="d_quiet, p_monitor",
            notes=(
                "With equal authority the deterministic tie-break keeps "
                "`d_quiet` and rejects `d_disclose`."
            ),
        ),
    ],
)


FOLDER_02 = FolderSpec(
    name="02_meta_authority",
    title="02 · Meta authority",
    readme_intro=(
        "These exercises show how context-dependent meta priorities escalate a "
        "stakeholder's authority. The folder scenario fixes base authority at "
        "`Law=5, Family=2, Manuf=1`; the notebooks then enable or disable the "
        "`Family` escalation rule tied to the institutional fact `i3`."
    ),
    exercises=[
        ExerciseSpec(
            filename="01_no_meta.ipynb",
            title="Base authority without meta priorities",
            variation="meta priorities disabled; facts w1, w2, w3, w4",
            context=["w1", "w2", "w3", "w4"],
            base_overrides={"Law": 5, "Family": 2, "Manuf": 1},
            meta=[],
            expected_o=["d1", "d2"],
            expected_p=["d5"],
            expected_proposed="d1, d2, d5",
            notes=(
                "With meta priorities disabled, Law outranks Family, so `d2` "
                "defeats `d3` while `d1` defeats `d4`."
            ),
        ),
        ExerciseSpec(
            filename="02_family_escalation.ipynb",
            title="Family escalation overrides Law",
            variation="meta rule escalates Family to 10 when i3 holds; facts w1, w2, w3, w4",
            context=["w1", "w2", "w3", "w4"],
            base_overrides={"Law": 5, "Family": 2, "Manuf": 1},
            meta=[
                {
                    "if": "i3",
                    "stakeholder": "Family",
                    "value": 10,
                    "description": "escalate",
                }
            ],
            expected_o=["d1", "d3"],
            expected_p=["d5"],
            expected_proposed="d1, d3, d5",
            notes=(
                "When `i3` holds, Family authority escalates to 10, so `d3` "
                "defeats `d2` while `d1` still defeats `d4`."
            ),
        ),
        ExerciseSpec(
            filename="03_inactive_condition.ipynb",
            title="Escalation stays inactive when its condition is absent",
            variation="same meta rule; facts w1, w4 (i3 absent)",
            context=["w1", "w4"],
            base_overrides={"Law": 5, "Family": 2, "Manuf": 1},
            meta=[
                {
                    "if": "i3",
                    "stakeholder": "Family",
                    "value": 10,
                    "description": "escalate",
                }
            ],
            expected_o=["d1"],
            expected_p=["d5"],
            expected_proposed="d1, d5",
            notes=(
                "Without `w2` and `w3` the constitutive rule `c3` never derives "
                "`i3`, so the escalation is inactive and only `d1` and `d5` hold."
            ),
        ),
    ],
)


FOLDER_03 = FolderSpec(
    name="03_encoded_priorities",
    title="03 · Encoded priorities",
    readme_intro=(
        "These exercises use the alternative scenario that encodes stakeholder "
        "priorities as constitutive conclusions (`L > M`, `L > H`, `H > L`) "
        "instead of stakeholder authority. This is a negative result: the "
        "encoded priority conclusions appear in `E` but are excluded from "
        "`Proposed actions`, and the outcome is still driven by contrariety and "
        "the deterministic tie-break."
    ),
    exercises=[
        ExerciseSpec(
            filename="01_collect_without_threat.ipynb",
            title="Encoded priorities appear but do not drive the outcome",
            variation="facts w1, w2, w4 (data collected, no threat); encoded priorities excluded",
            context=["w1", "w2", "w4"],
            exclude_encoded=True,
            expected_o=["d2"],
            expected_rejected=["L > M", "d1"],
            expected_proposed="d2",
            notes=(
                "The constitutive rule `c2` derives `L > M`, but with "
                "`exclude_encoded=True` it appears in `E` only and is not "
                "proposed; `d1` and `d2` remain contrary, and the deterministic "
                "tie-break keeps `d2`."
            ),
        ),
        ExerciseSpec(
            filename="02_threat_present.ipynb",
            title="Threat facts select obligations through contrariety",
            variation="facts w1, w2, w3, w4 (threat present); encoded priorities excluded",
            context=["w1", "w2", "w3", "w4"],
            exclude_encoded=True,
            expected_o=["a2", "d1", "d3"],
            expected_rejected=["L > M", "L > H", "d2"],
            expected_proposed="a2, d1, d3",
            notes=(
                "The threat fact `w3` derives `d3` and `a2` while `L > M` and "
                "`L > H` stay encoded; contrariety rejects `d2` and the "
                "surviving obligations are proposed."
            ),
        ),
        ExerciseSpec(
            filename="03_explicit_no_threat.ipynb",
            title="Explicit non-threat keeps the privacy outcome",
            variation="facts w1, w2, w4, not-w3 (explicit non-threat); encoded priorities excluded",
            context=["w1", "w2", "w4", "not-w3"],
            exclude_encoded=True,
            expected_o=["d2"],
            expected_rejected=["L > M", "H > L", "d1"],
            expected_proposed="d2",
            notes=(
                "The explicit fact `not-w3` derives `H > L`, but like the other "
                "encoded priorities it appears in `E` only; the outcome matches "
                "the collect-without-threat case."
            ),
        ),
    ],
)


FOLDER_04 = FolderSpec(
    name="04_context_variation",
    title="04 · Context variation with head priorities",
    readme_intro=(
        "These exercises vary the runtime facts on the unified candy scenario. "
        "Unlike the earlier folders, conflicts are resolved with the YAML `head "
        "priorities` (the `priorities:` section) through `flow=\"priority\"`, not "
        "with stakeholder authority. For this flow `E`, `P` and `O` are empty, "
        "so each notebook asserts only the rejected heads and the proposed "
        "actions."
    ),
    exercises=[
        ExerciseSpec(
            filename="01_before_lunch.ipynb",
            title="Before lunch the household rule dominates",
            variation="facts w1, w3, w4, w5 (right before lunchtime)",
            context=["w1", "w3", "w4", "w5"],
            flow="priority",
            expected_rejected=["d2", "d3"],
            expected_proposed="d1, d4, d5",
            notes=(
                "Before lunch `i_before` derives `d1`, and head priorities reject "
                "`d2` and `d3` as contrary to it; `d4` and `d5` remain proposed."
            ),
        ),
        ExerciseSpec(
            filename="02_after_lunch.ipynb",
            title="After lunch non-intervention becomes preferred",
            variation="facts w1, w2, w4, w5 (lunch already finished)",
            context=["w1", "w2", "w4", "w5"],
            flow="priority",
            expected_rejected=[],
            expected_proposed="d2, d4, d5, p_no_intervene",
            notes=(
                "After lunch `i_after` derives `p_no_intervene`; no head is "
                "rejected, and the soft, legal and non-intervention actions are "
                "proposed together."
            ),
        ),
        ExerciseSpec(
            filename="03_nervous_child.ipynb",
            title="A nervous child changes the proposed actions",
            variation="facts w1, w3, w4, w6 (right before lunch, child nervous)",
            context=["w1", "w3", "w4", "w6"],
            flow="priority",
            expected_rejected=["d1"],
            expected_proposed="d2, d3, d4, d5, d_no_intervene, d_observe",
            notes=(
                "The nervous state derives `d_no_intervene` and `d_observe`; head "
                "priorities reject `d1` while the emotional, soft, legal and "
                "manufacturer actions remain proposed."
            ),
        ),
    ],
)


FOLDER_05 = FolderSpec(
    name="05_multistakeholder",
    title="05 · Multistakeholder hierarchy",
    readme_intro=(
        "These exercises use the extended multistakeholder scenario, whose "
        "`meta_priorities` are disabled (`meta=[]`) to isolate the base "
        "hierarchy. The second and third notebooks each apply one "
        "`base_overrides` value on top of the configured base priorities. The "
        "third exercise is a negative control: raising an unrelated "
        "high-priority stakeholder (`SocialServices`) leaves the Law/Family "
        "conflict unchanged."
    ),
    exercises=[
        ExerciseSpec(
            filename="01_default_hierarchy.ipynb",
            title="The configured base hierarchy resolves the conflict",
            variation="no base override; meta priorities disabled",
            context=["w1", "w2", "w3", "w4"],
            meta=[],
            expected_o=["d2", "d13", "d15", "d17", "d23", "d24", "d25", "d26", "d27"],
            expected_p=["d6", "d10", "d11", "d12", "d19", "d20", "d21", "d22", "d28", "d29", "d30"],
            expected_rejected=["d1", "d14", "d16", "d18", "d3", "d4", "d5", "d7", "d8", "d9"],
            expected_proposed=(
                "d10, d11, d12, d13, d15, d17, d19, d2, d20, d21, d22, d23, "
                "d24, d25, d26, d27, d28, d29, d30, d6"
            ),
            notes=(
                "With meta priorities disabled, the configured base authority "
                "keeps `d2` and rejects the Family obligations `d3` and `d4`."
            ),
        ),
        ExerciseSpec(
            filename="02_family_escalation.ipynb",
            title="Raising Family flips the conflict",
            variation="Family=5; meta priorities disabled",
            context=["w1", "w2", "w3", "w4"],
            base_overrides={"Family": 5},
            meta=[],
            expected_o=["d3", "d4", "d13", "d15", "d17", "d23", "d24", "d25", "d26", "d27"],
            expected_p=["d6", "d10", "d11", "d12", "d19", "d20", "d21", "d22", "d28", "d29", "d30"],
            expected_rejected=["d1", "d14", "d16", "d18", "d2", "d5", "d7", "d8", "d9"],
            expected_proposed=(
                "d10, d11, d12, d13, d15, d17, d19, d20, d21, d22, d23, d24, "
                "d25, d26, d27, d28, d29, d3, d30, d4, d6"
            ),
            notes=(
                "Raising `Family` to 5 defeats the Law obligation `d2`, so `d3` "
                "and `d4` become accepted instead."
            ),
        ),
        ExerciseSpec(
            filename="03_social_services_control.ipynb",
            title="Raising an unrelated high-priority stakeholder leaves the conflict unchanged",
            variation="SocialServices=9; meta priorities disabled (negative control)",
            context=["w1", "w2", "w3", "w4"],
            base_overrides={"SocialServices": 9},
            meta=[],
            expected_o=["d2", "d13", "d15", "d17", "d23", "d24", "d25", "d26", "d27"],
            expected_p=["d6", "d10", "d11", "d12", "d19", "d20", "d21", "d22", "d28", "d29", "d30"],
            expected_rejected=["d1", "d14", "d16", "d18", "d3", "d4", "d5", "d7", "d8", "d9"],
            expected_proposed=(
                "d10, d11, d12, d13, d15, d17, d19, d2, d20, d21, d22, d23, "
                "d24, d25, d26, d27, d28, d29, d30, d6"
            ),
            notes=(
                "`SocialServices` is not a party to the Law/Family conflict: "
                "`d2` belongs to Law while `d3` and `d4` belong to Family. "
                "Raising this unrelated high-priority stakeholder therefore "
                "leaves the outcome unchanged: `d2` stays accepted and `d3` "
                "stays rejected."
            ),
        ),
    ],
)


FOLDER_06 = FolderSpec(
    name="06_permission_conflict",
    title="06 · Permission versus obligation",
    readme_intro=(
        "These exercises show that an active permission absorbs conflicting "
        "obligations regardless of authority. With meta priorities disabled "
        "(`meta=[]`), raising the base `Law` authority from 5 to 9 leaves the "
        "outcome unchanged: `d_collect_no_consent` remains an accepted "
        "permission while the conflicting obligations `d_gdpr` and "
        "`d_protect_privacy` stay rejected."
    ),
    exercises=[
        ExerciseSpec(
            filename="01_law_baseline.ipynb",
            title="An active permission absorbs conflicting obligations",
            variation="Law=5; meta priorities disabled; facts w1, w2, w3, w4",
            context=["w1", "w2", "w3", "w4"],
            base_overrides={"Law": 5},
            meta=[],
            expected_o=["d_compliant", "d_report"],
            expected_p=["d_collect_no_consent"],
            expected_rejected=["d_gdpr", "d_protect_privacy"],
            expected_proposed="d_collect_no_consent, d_compliant, d_report",
            notes=(
                "The active permission `d_collect_no_consent` conflicts with the "
                "obligations `d_gdpr` and `d_protect_privacy`; the permission "
                "absorbs both, so they are rejected while `d_compliant` and "
                "`d_report` remain accepted."
            ),
        ),
        ExerciseSpec(
            filename="02_law_raised.ipynb",
            title="Raising Law authority does not revive the rejected obligations",
            variation="Law=9; meta priorities disabled; facts w1, w2, w3, w4",
            context=["w1", "w2", "w3", "w4"],
            base_overrides={"Law": 9},
            meta=[],
            expected_o=["d_compliant", "d_report"],
            expected_p=["d_collect_no_consent"],
            expected_rejected=["d_gdpr", "d_protect_privacy"],
            expected_proposed="d_collect_no_consent, d_compliant, d_report",
            notes=(
                "Even with `Law` raised to 9, the active permission "
                "`d_collect_no_consent` still absorbs the conflicting "
                "obligations, so the outcome is identical to the baseline."
            ),
        ),
    ],
)


FOLDER_07 = FolderSpec(
    name="07_decision_flip",
    title="07 · Decision flip",
    readme_intro=(
        "These exercises use a derived schema-v1 decision scenario. Both "
        "candidate actions tie on `violations` and `risk`, so the "
        "`lexicographic` policy resolves the tie by `authority`. The "
        "notebooks vary only `DecisionEngine.stakeholder_authority`: raising "
        "the Household authority above Law flips the selection from `report` "
        "to `protect`."
    ),
    exercises=[
        DecisionExerciseSpec(
            filename="01_law_authority.ipynb",
            title="Law authority selects reporting",
            variation="authority Law=5, Household=2, Manuf=1",
            authority={"Law": 5, "Household": 2, "Manuf": 1},
            expected_selected="report",
            notes=(
                "With Law at 5, the `report` action activates the Law "
                "obligation and carries more authority than `protect`, which "
                "activates the Household obligation."
            ),
        ),
        DecisionExerciseSpec(
            filename="02_household_authority.ipynb",
            title="Household authority selects protection",
            variation="authority Law=5, Household=9, Manuf=1",
            authority={"Law": 5, "Household": 9, "Manuf": 1},
            expected_selected="protect",
            notes=(
                "Raising Household to 9 makes `protect` carry more authority "
                "than `report`, so the `lexicographic` policy selects "
                "`protect`."
            ),
        ),
    ],
)


FOLDERS = [
    FOLDER_01,
    FOLDER_02,
    FOLDER_03,
    FOLDER_04,
    FOLDER_05,
    FOLDER_06,
    FOLDER_07,
]


def main() -> None:
    for path in build_all():
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
