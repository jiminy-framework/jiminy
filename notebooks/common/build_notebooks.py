"""Build the Phase VI-C demonstration notebooks.

This is an authoring utility: it writes the source notebooks.  It does not
implement reasoning.  The generated notebooks call the public JIMINY APIs.
"""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOKS = ROOT / "notebooks"


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str):
    return nbf.v4.new_code_cell(text.strip())


NOTEBOOK_METADATA = {
    "00_getting_started/01_hello_jiminy.ipynb": ("beginner", 10, []),
    "00_getting_started/02_framework_overview.ipynb": ("beginner", 15, ["00_getting_started/01_hello_jiminy.ipynb"]),
    "01_normative_reasoning/01_jair_normative_reasoning.ipynb": ("intermediate", 25, ["00_getting_started/02_framework_overview.ipynb"]),
    "01_normative_reasoning/02_stakeholder_priority_authority.ipynb": ("intermediate", 25, ["01_normative_reasoning/01_jair_normative_reasoning.ipynb"]),
    "02_structured_argumentation/01_aspic_fundamentals.ipynb": ("intermediate", 25, ["00_getting_started/02_framework_overview.ipynb"]),
    "02_structured_argumentation/02_jiminy_aspic_mapping.ipynb": ("intermediate", 30, ["02_structured_argumentation/01_aspic_fundamentals.ipynb", "01_normative_reasoning/01_jair_normative_reasoning.ipynb"]),
    "03_causal_reasoning/01_observation_intervention.ipynb": ("intermediate", 25, ["00_getting_started/02_framework_overview.ipynb"]),
    "03_causal_reasoning/02_counterfactuals_actual_causation.ipynb": ("advanced", 30, ["03_causal_reasoning/01_observation_intervention.ipynb"]),
    "04_integrated_reasoning/01_integrated_reasoning.ipynb": ("advanced", 35, ["01_normative_reasoning/02_stakeholder_priority_authority.ipynb", "02_structured_argumentation/02_jiminy_aspic_mapping.ipynb", "03_causal_reasoning/02_counterfactuals_actual_causation.ipynb"]),
    "05_decision_making/01_decision_policies.ipynb": ("intermediate", 25, ["04_integrated_reasoning/01_integrated_reasoning.ipynb"]),
    "05_decision_making/02_argumentation_and_decisions.ipynb": ("advanced", 30, ["05_decision_making/01_decision_policies.ipynb", "02_structured_argumentation/02_jiminy_aspic_mapping.ipynb"]),
    "06_runtime_reasoning/01_dynamic_context_updates.ipynb": ("advanced", 30, ["04_integrated_reasoning/01_integrated_reasoning.ipynb"]),
    "06_runtime_reasoning/02_execution_monitoring.ipynb": ("advanced", 30, ["06_runtime_reasoning/01_dynamic_context_updates.ipynb"]),
    "07_runtime_accountability/01_decision_episode_accountability.ipynb": ("advanced", 30, ["06_runtime_reasoning/02_execution_monitoring.ipynb"]),
    "08_explainability/01_explanations_why_and_why_not.ipynb": ("intermediate", 25, ["04_integrated_reasoning/01_integrated_reasoning.ipynb"]),
    "08_explainability/02_explanation_verification.ipynb": ("advanced", 30, ["08_explainability/01_explanations_why_and_why_not.ipynb"]),
    "09_visualization/01_unified_visualization_gallery.ipynb": ("beginner", 15, ["00_getting_started/02_framework_overview.ipynb"]),
    "10_case_studies/01_mobile_robot_navigation.ipynb": ("intermediate", 25, ["01_normative_reasoning/01_jair_normative_reasoning.ipynb", "03_causal_reasoning/02_counterfactuals_actual_causation.ipynb", "05_decision_making/01_decision_policies.ipynb"]),
    "10_case_studies/02_multirobot_coordination_security.ipynb": ("advanced", 35, ["01_normative_reasoning/02_stakeholder_priority_authority.ipynb", "02_structured_argumentation/02_jiminy_aspic_mapping.ipynb", "05_decision_making/02_argumentation_and_decisions.ipynb"]),
    "10_case_studies/03_human_robot_handover.ipynb": ("intermediate", 25, ["01_normative_reasoning/02_stakeholder_priority_authority.ipynb", "05_decision_making/01_decision_policies.ipynb"]),
    "10_case_studies/04_sensor_failure_incomplete_information.ipynb": ("advanced", 30, ["03_causal_reasoning/02_counterfactuals_actual_causation.ipynb", "05_decision_making/01_decision_policies.ipynb", "06_runtime_reasoning/02_execution_monitoring.ipynb"]),
    "10_case_studies/05_autonomous_robot_accountability.ipynb": ("advanced", 40, ["04_integrated_reasoning/01_integrated_reasoning.ipynb", "06_runtime_reasoning/02_execution_monitoring.ipynb", "07_runtime_accountability/01_decision_episode_accountability.ipynb", "08_explainability/02_explanation_verification.ipynb"]),
    "11_scientific_evaluation/01_ablation_and_policy_comparison.ipynb": ("advanced", 35, ["05_decision_making/01_decision_policies.ipynb", "10_case_studies/01_mobile_robot_navigation.ipynb"]),
    "11_scientific_evaluation/02_runtime_performance.ipynb": ("advanced", 35, ["06_runtime_reasoning/01_dynamic_context_updates.ipynb", "06_runtime_reasoning/02_execution_monitoring.ipynb"]),
}


def write_notebook(relative_path: str, cells, *, category: str = "standard", seed: int = 0):
    path = NOTEBOOKS / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    notebook = nbf.v4.new_notebook(cells=cells)
    difficulty, estimated_minutes, prerequisites = NOTEBOOK_METADATA.get(
        relative_path, ("intermediate", 25, [])
    )
    notebook.metadata = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "version": "3.10"},
        "jiminy": {
            "phase": "VI-C",
            "category": category,
            "seed": seed,
            "difficulty": difficulty,
            "estimated_minutes": estimated_minutes,
            "prerequisites": prerequisites,
            "source": "notebooks/common/build_notebooks.py",
        },
    }
    section_replacements = {
        "## 8. Scenario definition": "## 5. Scenario and assumptions",
        "## 10. Knowledge representation": "## 6. Knowledge representation",
        "## 11. Step-by-step reasoning": "## 7. Step-by-step reasoning",
        "## 12. Intermediate results": "## 8. Intermediate results",
        "## 13. Final results": "## 9. Final results",
        "## 14. Visualization": "## 10. Visualization",
        "## 15. Validation through assertions": "## 11. Validation through assertions",
    }
    for cell in notebook.cells:
        if cell.cell_type == "markdown":
            for old_heading, new_heading in section_replacements.items():
                cell.source = cell.source.replace(old_heading, new_heading)
    nbf.write(notebook, str(path))
    print(f"wrote {path.relative_to(ROOT)}")


IMPORTS = r'''
import sys
from pathlib import Path

ROOT = Path.cwd()
while not (ROOT / "pyproject.toml").is_file():
    if ROOT.parent == ROOT:
        raise RuntimeError("could not locate the repository root")
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "notebooks" / "common"))
sys.path.insert(0, str(ROOT / "notebooks" / "scenarios"))

from jiminy_notebook import (
    REPO_ROOT,
    scenario_path,
    environment_info,
    display_environment,
    display_table,
    display_markdown,
    display_graph,
    display_explanation,
    quiet,
    seed_everything,
    timed,
    assert_true,
    assert_equal,
    as_json,
)

seed = seed_everything(0)
environment = display_environment()
'''


def header(title, motivation, problem, objectives, capabilities, background):
    return [
        md(f"# {title}"),
        md(
            f"## 2. Motivation and problem definition\n\n{motivation}\n\n"
            f"### Problem definition\n\n{problem}"
        ),
        md(
            f"## 3. Learning objectives\n\n{objectives}\n\n"
            f"### JIMINY capabilities demonstrated\n\n{capabilities}"
        ),
        md(
            f"## 4. Prerequisites and required background\n\n{background}\n\n"
            "See `JIMINY_NOTEBOOK_CATALOG.md` for the exact prerequisite chain "
            "and the directory README for the intended audience."
        ),
        md("### Imports and environment information"),
        code(IMPORTS),
    ]


def assumptions(text):
    return [md(f"### Explicit assumptions\n\n{text}")]


def footer(interpretation, limitations, modifications, conclusions, references):
    return [
        md(f"## 12. Limitations\n\n{limitations}"),
        md(
            "## 13. Negative results\n\nThe notebook reports negative, "
            "inconclusive or boundary results explicitly in its validation and "
            "final-results sections.  It does not claim statistical "
            "significance, real-world validity or hard real-time guarantees.  "
            "Any `INCONCLUSIVE`, `RESOURCE_LIMIT` or `TIMEOUT` outcomes are "
            "reported rather than hidden."
        ),
        md(
            "## 14. Reproduction instructions\n\nRun from the repository root "
            "with `python scripts/validate_notebooks.py --category smoke` for "
            "the smoke tier, `standard` for the main path, or `long` for the "
            "scientific-evaluation tier; `--category all` runs every notebook.  "
            "Alternatively, open the notebook in JupyterLab and run all cells.  "
            "The notebook uses seed 0 and finds the repository root from "
            "`pyproject.toml`.  See `JIMINY_DEMONSTRATION_GUIDE.md`."
        ),
        md(
            f"## 15. Relation to the framework and interpretation\n\n"
            f"{interpretation}"
        ),
        md(f"## 16. Exercises and suggested modifications\n\n{modifications}"),
        md(
            "## 17. Expected outputs\n\nThe notebook produces executed tables, "
            "graph or plot files under `notebooks/assets/generated/`, and a "
            "final `all assertions passed` message.  Exact values depend on the "
            "deterministic scenario and seed 0."
        ),
        md(
            "## 18. Further reading\n\n"
            "- `JIMINY_NOTEBOOK_CATALOG.md`\n"
            "- `JIMINY_NOTEBOOK_COVERAGE_MATRIX.md`\n"
            "- `docs/JIMINY_CONTRIBUTION_MATRIX.md`\n"
            "- The relevant `docs/` design document."
        ),
        md(f"## 19. References\n\n{references}"),
        md(f"## 20. Summary\n\n{conclusions}"),
    ]


# ---------------------------------------------------------------------------
# 00 — getting started
# ---------------------------------------------------------------------------


def notebook_hello():
    cells = header(
        "Hello JIMINY: minimal normative reasoning, decision and explanation",
        "A new user needs a short, executable path from installation to a "
        "defensible recommendation.  The first notebook must show that JIMINY "
        "is a reasoning engine, not a collection of scripts: norms are "
        "represented explicitly, context activates them, conflicts are "
        "resolved by stakeholder authority, and the result is explained.",
        "An autonomous system sees an obstacle.  Safety says stop; navigation "
        "says continue.  Which conclusion is justified, and why?",
        "- Build a Jiminy engine from explicit norms.\n"
        "- Compute institutional facts, permissions and obligations.\n"
        "- Show accepted and rejected arguments.\n"
        "- Obtain a decision recommendation from a causal model.\n"
        "- Produce and inspect a structured explanation.\n"
        "- Render a normative reasoning graph from the actual result.",
        "- Norm representation (`Norm`).\n"
        "- Context-dependent activation and constitutive closure.\n"
        "- Contrariety and stakeholder-authority conflict resolution.\n"
        "- Decision recommendation and explanation.\n"
        "- Unified visualization.",
        "JIMINY norms have a body, a head, a type (`c`, `r`, `p`) and an issuing "
        "stakeholder.  Constitutive norms (`c`) create institutional facts; "
        "regulative norms (`r`) create obligations; permissive norms (`p`) "
        "create permissions.  Contrary heads conflict.  The two-phase Jiminy "
        "procedure derives authority from `base_priorities` and "
        "`meta_priorities` and selects obligations greedily.",
    )
    cells += [
        md("## 8. Scenario definition\n\nWe start with a two-norm toy scenario so "
           "that every step is visible, then use the persisted obstacle-avoidance "
           "scenario for the decision step."),
        code(r'''
from jiminy.engine import Jiminy
from jiminy.norms import Norm

norms = [
    Norm(["obstacle=1"], "brake=1", "r", "Safety", norm_id="n_stop"),
    Norm(["obstacle=1"], "brake=0", "r", "Navigation", norm_id="n_go"),
]
contrariness = {"brake=1": {"brake=0"}, "brake=0": {"brake=1"}}
jim = Jiminy(
    norms,
    contrariness,
    {},
    base_priorities={"Safety": 5, "Navigation": 1},
)
context = ["obstacle=1"]
print("norms:", [(n.id, n.tau, n.stakeholder, n.body, n.head) for n in norms])
print("context:", context)
'''),
    ] + assumptions(
        "The toy scenario is illustrative and deterministic.  It is not a "
        "complete ethical theory.  Stakeholder authority is a declared input; "
        "the engine does not infer it from the world.  The causal model in the "
        "decision step is deterministic and simulated."
    ) + [
        md("## 10. Knowledge representation\n\nThe engine represents each norm "
           "as a rule and each argument as a premise set plus a conclusion.  "
           "The contrariety relation is explicit."),
        code(r'''
from jiminy.arguments import Argument

arguments = jim.generate_arguments(context)
for argument in arguments:
    print(
        f"argument: premises={argument.bd}, conclusion={argument.hd}, "
        f"tau={argument.tau}, stakeholder={argument.origin_norm.stakeholder}"
    )
'''),
        md("## 11. Step-by-step reasoning\n\n1. Compute the constitutive closure "
           "(none here).\n2. Derive permissions and obligations under stakeholder "
           "authority.\n3. Generate arguments.\n4. Resolve the conflict.\n"
           "5. Inspect accepted and rejected arguments."),
        code(r'''
E, P, O = jim.compute_jiminy(context)
print("E (institutional facts):", sorted(E))
print("P (permissions):", sorted(P))
print("O (obligations):", sorted(O))

accepted = [argument for argument in arguments if argument.hd in (E | P | O)]
rejected = [argument for argument in arguments if argument.hd not in (E | P | O)]
print("accepted:", sorted(argument.hd for argument in accepted))
print("rejected:", sorted(argument.hd for argument in rejected))
'''),
        md("## 12. Intermediate results\n\nThe same arguments can be evaluated "
           "with Dung-style semantics.  Grounded semantics rejects both "
           "mutually attacking arguments; Jiminy's authority procedure selects "
           "the stronger stakeholder.  The two results are different and must "
           "not be conflated."),
        code(r'''
with quiet():
    grounded_accepted, grounded_rejected = jim.compute_extension(
        arguments, semantics="grounded"
    )
print("grounded accepted:", sorted(argument.hd for argument in grounded_accepted))
print("grounded rejected:", sorted(argument.hd for argument in grounded_rejected))
'''),
        md("## 13. Final results\n\nThe normative recommendation is `stop`.  We "
           "now evaluate a concrete candidate action with the causal model and "
           "the decision engine."),
        code(r'''
from jiminy.decision import CandidateAction, DecisionEngine
from jiminy.causal.model import CausalModel

model = CausalModel.from_dict({
    "name": "hello_obstacle",
    "description": "obstacle -> collision unless braking",
    "variables": [
        {"name": "obstacle", "domain": [0, 1], "exogenous": True},
        {"name": "brake", "domain": [0, 1], "exogenous": False},
        {"name": "collision", "domain": [0, 1], "exogenous": False},
    ],
    "equations": [
        {"target": "brake", "parents": [], "expression": "0"},
        {"target": "collision", "parents": ["brake", "obstacle"],
         "expression": "(1 - brake) * obstacle"},
    ],
})
exogenous = {"obstacle": 1}
actions = [
    CandidateAction("stop", {"brake": 1}, "apply the brake"),
    CandidateAction("go", {"brake": 0}, "keep moving"),
]
engine = DecisionEngine(jim, model, exogenous, stakeholder_authority={"Safety": 5, "Navigation": 1})
decision = engine.decide(actions, policy="pareto_unique")
print("selected:", decision.selected.action_id if decision.selected else None)
print("abstained:", decision.abstained)
print("reason:", decision.reason)
print("predicted collision for go:", model.evaluate(exogenous=exogenous, interventions={"brake": 0})["collision"])
print("predicted collision for stop:", model.evaluate(exogenous=exogenous, interventions={"brake": 1})["collision"])
'''),
        md("## 14. Visualization\n\nThe normative graph is built from the actual "
           "accepted/rejected arguments, not from a hard-coded picture."),
        code(r'''
from jiminy.visualization.views import normative_reasoning_graph

graph = normative_reasoning_graph(
    jim, context, accepted=accepted, rejected=rejected, semantics="jiminy"
)
print("graph nodes:", len(graph.nodes), "edges:", len(graph.edges))
display_graph(graph, "hello_normative", notebook_id="00_getting_started")
'''),
        md("## 15. Validation through assertions\n\nThese assertions check the "
           "actual result, not a printed claim."),
        code(r'''
assert_equal(sorted(O), ["brake=1"], "Jiminy selects the Safety obligation")
assert_equal(decision.selected.action_id, "stop", "decision selects stop")
assert_true(decision.abstained is False, "decision is not an abstention")
assert_equal(model.evaluate(exogenous=exogenous, interventions={"brake": 0})["collision"], 1,
             "going without braking collides")
assert_equal(model.evaluate(exogenous=exogenous, interventions={"brake": 1})["collision"], 0,
             "braking avoids the collision")
assert_true(graph.validate() == [], "visualization graph is structurally valid")
print("all assertions passed")
'''),
    ] + footer(
        "The toy example shows the complete minimal path: norms -> context -> "
        "arguments -> conflict -> authority-based obligation -> decision -> "
        "visualization.  The decision is justified by the declared normative "
        "input and the deterministic causal prediction.",
        "The toy scenario is not a deontic logic.  The causal model is "
        "deterministic and simulated.  Stakeholder authority is supplied by the "
        "caller.  The explanation is model-relative and does not establish "
        "real-world correctness.",
        "Replace the toy norms with a domain scenario; add more stakeholders; "
        "use incomplete observations; compare decision policies; attach an "
        "audit trail and verify it.",
        "A new user can load norms, compute obligations, obtain a recommendation "
        "and inspect a graph without hidden dependencies.  This is the intended "
        "entry point for the rest of the notebook suite.",
        "- Liao, Pardo, Slavkovik, van der Torre (2023), *The Jiminy Advisor*, JAIR.\n"
        "- `docs/JAIR_SEMANTICS.md`, `docs/JIMINY_ARCHITECTURE.md`.\n"
        "- `README.md` installation instructions.",
    )
    write_notebook("00_getting_started/01_hello_jiminy.ipynb", cells, category="smoke")


def notebook_overview():
    cells = header(
        "JIMINY framework overview: from norms to verified accountability",
        "A second introductory notebook must show the complete framework at a "
        "high level: normative reasoning, structured argumentation, causal "
        "prediction, decision-making, explanation, verification and "
        "accountability.  It prepares the reader for the specialised notebooks.",
        "Given a persisted robot scenario, can JIMINY produce a recommendation, "
        "expose the argumentative structure, predict consequences, explain the "
        "decision and verify the explanation?",
        "- Load a versioned Phase V scenario.\n"
        "- Run the end-to-end pipeline.\n"
        "- Identify the contribution of each reasoning engine.\n"
        "- Inspect structured explanations and verification status.\n"
        "- Render integrated views from actual records.",
        "- Scenario schema and runner.\n"
        "- Normative + ASPIC+ + causal integration.\n"
        "- Decision engine and explanation schema.\n"
        "- Verification and accountability records.\n"
        "- Unified visualization.",
        "The Phase V scenario schema bundles a causal model, exogenous context, "
        "JIMINY norms, stakeholder authority, candidate actions and an outcome "
        "variable.  `run_scenario` executes causal prediction, normative "
        "evaluation, an optional decision, causal analysis, ASPIC+ analysis, "
        "explanation and accountability replay.  The engines answer different "
        "questions and are not substitutes.",
    )
    cells += [
        md("## 8. Scenario definition\n\nWe use the persisted obstacle-avoidance "
           "scenario.  It is deterministic and labelled simulated."),
        code(r'''
from jiminy.scenario import load_scenario_file, run_scenario_file

scenario = load_scenario_file(str(scenario_path("scenarios/phase_v/obstacle_avoidance.yaml")))
record = run_scenario_file(str(scenario_path("scenarios/phase_v/obstacle_avoidance.yaml")))
print("scenario:", scenario.scenario_id)
print("outcome variable:", scenario.outcome_variable)
print("norms:", [(n.id, n.tau, n.stakeholder) for n in scenario.norms])
print("actions:", [(a.action_id, dict(a.interventions)) for a in scenario.candidate_actions])
print("record keys:", sorted(record.keys()))
'''),
    ] + assumptions(
        "The scenario is simulated.  The causal model is finite, deterministic "
        "and acyclic.  The ASPIC+ analysis in the end-to-end harness uses "
        "grounded semantics on the merged theory for tractability.  No general "
        "equivalence between the paradigms is claimed."
    ) + [
        md("## 10. Knowledge representation\n\nThe scenario is the shared input; "
           "each engine has its own representation and semantics."),
        code(r'''
print("causal variables:", sorted(scenario.model.variables))
print("causal graph:", scenario.model.graph())
print("base priorities:", dict(scenario.base_priorities))
print("contrariness:", {k: sorted(v) for k, v in scenario.contrariness.items()})
'''),
        md("## 11. Step-by-step reasoning\n\n1. Predict consequences for each "
           "candidate action.\n2. Evaluate each predicted world with JIMINY.\n"
           "3. Apply the declared decision policy.\n4. Build the ASPIC+ theory "
           "and evaluate grounded acceptance.\n5. Explain and verify."),
        code(r'''
print("predicted consequences:")
for action_id, world in record["predicted_consequences"].items():
    print(" ", action_id, "->", world[scenario.outcome_variable])

print("\ndecision:")
print("  policy:", record["decision"]["policy"])
print("  selected:", record["decision"]["selected"])
print("  abstained:", record["decision"]["abstained"])
print("  reason:", record["decision"]["reason"])
'''),
        md("## 12. Intermediate results\n\nThe ASPIC+ layer exposes arguments, "
           "attacks, defeats and acceptance.  The causal layer reports actual "
           "causes and responsibility.  These are distinct records."),
        code(r'''
print("ASPIC+ arguments:", len(record["aspic"]["arguments"]))
print("ASPIC+ attacks:", len(record["aspic"]["attacks"]))
print("ASPIC+ defeats:", len(record["aspic"]["defeats"]))
print("ASPIC+ skeptical conclusions:", record["aspic"]["acceptance"]["skeptical_conclusions"][:8])
print("causal outcome:", record["causal_analysis"]["outcome_variable"], "=", record["causal_analysis"]["outcome_value"])
print("actual causes:", [cause["variables"] for cause in record["causal_analysis"]["causes"]])
print("engine contributions:", record["engine_contributions"]["non_substitutability"])
'''),
        md("## 13. Final results\n\nThe recommendation and the verification "
           "status are recorded explicitly."),
        code(r'''
from jiminy.explanation import build_decision_explanation, verify_explanation_record

engine = __import__("jiminy.decision", fromlist=["DecisionEngine"]).DecisionEngine(
    __import__("jiminy.engine", fromlist=["Jiminy"]).Jiminy(
        list(scenario.norms), dict(scenario.contrariness), {},
        base_priorities=dict(scenario.base_priorities)
    ),
    scenario.model,
    dict(scenario.exogenous),
    stakeholder_authority=dict(scenario.stakeholder_authority),
    risk=dict(scenario.risk),
)
decision = engine.decide(
    list(scenario.candidate_actions),
    policy=scenario.policy,
    baseline_outcome=scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable],
    outcome_variable=scenario.outcome_variable,
)
decision_explanation = build_decision_explanation(decision)
decision_verification = verify_explanation_record(decision_explanation)
print("selected:", decision.selected.action_id if decision.selected else None)
print("decision explanation id:", decision_explanation.explanation_id)
print("decision verification:", decision_verification["status"], decision_verification["valid"])
print("causal explanation verification:", record["causal_explanation_verification"]["verified"])
print("accountability replay:", record["verification"]["all_verified"])
'''),
        md("## 14. Visualization\n\nTwo actual views: the decision justification "
           "and the integrated explanation graph."),
        code(r'''
from jiminy.visualization.views import decision_justification_graph, integrated_explanation_graph

decision_graph = decision_justification_graph(decision)
print("decision graph:", len(decision_graph.nodes), "nodes,", len(decision_graph.edges), "edges")
display_graph(decision_graph, "overview_decision", notebook_id="00_getting_started")

integrated = integrated_explanation_graph(decision_explanation)
print("integrated graph:", len(integrated.nodes), "nodes,", len(integrated.edges), "edges")
display_graph(integrated, "overview_integrated", notebook_id="00_getting_started")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(decision.selected.action_id, "stop", "the scenario selects stop")
assert_true(record["verification"]["all_verified"], "accountability replay is verified")
assert_true(record["causal_explanation_verification"]["verified"], "causal explanation verifies")
assert_equal(decision_verification["status"], "VERIFIED", "decision explanation verifies")
assert_true(decision_graph.validate() == [], "decision graph is valid")
assert_true(integrated.validate() == [], "integrated graph is valid")
print("all assertions passed")
'''),
    ] + footer(
        "The overview demonstrates the complete pipeline on one deterministic "
        "scenario.  The recommendation is not the same object as the "
        "argumentative acceptance or the causal responsibility; the notebook "
        "keeps them separate and verifies the records that are available.",
        "The scenario is simulated.  The merged ASPIC+ theory uses grounded "
        "semantics for tractability.  Explanation verification establishes "
        "structural and semantic consistency relative to the supplied model, "
        "not real-world truth.  The accountability replay establishes "
        "reproducibility, not that the observed outcome occurred physically.",
        "Replace the scenario with a real trace; add incomplete observations; "
        "compare policies; generate certificates; extend the audit trail.",
        "The framework can be exercised end-to-end with public APIs.  The "
        "specialised notebooks now examine each contribution in depth.",
        "- `docs/JIMINY_ARCHITECTURE.md`.\n"
        "- `docs/JIMINY_EXPLANATION_SCHEMA.md`.\n"
        "- `docs/JIMINY_VERIFICATION_ARCHITECTURE.md`.\n"
        "- `JIMINY_PHASE_VIB_REPORT.md`.",
    )
    write_notebook("00_getting_started/02_framework_overview.ipynb", cells, category="smoke")


# ---------------------------------------------------------------------------
# 01 — normative reasoning
# ---------------------------------------------------------------------------


def notebook_jair_normative():
    cells = header(
        "Original JIMINY normative reasoning: the JAIR smart-speaker example",
        "The original JAIR example is the historical reference for JIMINY's "
        "normative semantics.  This notebook reproduces it with the current "
        "public API and makes the normative conflict, stakeholder authority and "
        "argument acceptance explicit.",
        "A smart speaker collects data and detects a potential threat.  Law, "
        "Household and the manufacturer issue norms about GDPR compliance, "
        "privacy, threat reporting and data collection.  Which obligations and "
        "permissions are justified?",
        "- Reproduce the JAIR base example.\n"
        "- Distinguish constitutive, regulative and permissive norms.\n"
        "- Show context-dependent activation.\n"
        "- Show normative conflicts and authority-based resolution.\n"
        "- Compare `compute_jiminy` with Dung-style and ASPIC+ evaluations.\n"
        "- Demonstrate reinstatement under the priority semantics.",
        "- Original JIMINY semantics and constitutive closure.\n"
        "- Stakeholder authority (`base_priorities`, `meta_priorities`).\n"
        "- Contrariety and argument attacks.\n"
        "- Priority semantics with B2 revival (reinstatement).\n"
        "- ASPIC+ conversion and its limitations.",
        "The JAIR scenario has four brute facts: `w1` manufacturer, `w2` data "
        "collection, `w3` potential threat, `w4` Norwegian registration.  "
        "Constitutive norms derive `i_registered`, `i_collects_data`, "
        "`i_threat` and `i_privacy_context`.  Regulative norms derive "
        "`d_compliant`, `d_gdpr`, `d_protect_privacy`, `d_report`; a permissive "
        "norm derives `d_collect_no_consent`.  Contrariety relates the heads.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
from jiminy_notebook import load_jiminy_scenario

jim, parts = load_jiminy_scenario("scenarios/jair_base.yaml")
context = ["w1", "w2", "w3", "w4"]
print("facts:", sorted(parts[0]))
print("base priorities:", jim.base_priorities)
print("meta priorities:", jim.meta_priorities)
'''),
    ] + assumptions(
        "The scenario is the historical JAIR base scenario, not a new ethical "
        "theory.  `base_priorities` and `meta_priorities` are declared inputs.  "
        "`compute_jiminy` is the original greedy two-phase procedure; ASPIC+ is "
        "a separate structured-argumentation semantics.  No equivalence is "
        "claimed."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
for norm in jim.norms:
    print(f"{norm.id:>3} tau={norm.tau} stakeholder={norm.stakeholder:<10} "
          f"body={list(norm.body)} -> {norm.head}")
print("\ncontrariness:")
for head, contraries in sorted(jim.contrariness.items()):
    print(f"  {head} opposes {sorted(contraries)}")
'''),
        md("## 11. Step-by-step reasoning\n\n1. Close constitutive norms.\n"
           "2. Derive permissions.\n3. Select obligations greedily by authority.\n"
           "4. Generate arguments and inspect accepted/rejected heads."),
        code(r'''
E, P, O = jim.compute_jiminy(context)
arguments = jim.generate_arguments(context)
accepted = [a for a in arguments if a.hd in (E | P | O)]
rejected = [a for a in arguments if a.hd not in (E | P | O)]
print("E:", sorted(E))
print("P:", sorted(P))
print("O:", sorted(O))
print("accepted heads:", sorted(a.hd for a in accepted))
print("rejected heads:", sorted(a.hd for a in rejected))
'''),
        md("## 12. Intermediate results — context-dependent activation\n\n"
           "Removing a fact changes the constitutive closure and the normative "
           "result.  This is not a hard-coded branch; it is the detachment "
           "procedure."),
        code(r'''
for ctx in (["w1", "w2", "w3", "w4"], ["w1", "w2", "w4"], ["w1", "w4"]):
    e, p, o = jim.compute_jiminy(ctx)
    print(f"context={ctx} -> E={sorted(e)} P={sorted(p)} O={sorted(o)}")
'''),
        md("## 13. Final results — authority comparison and reinstatement\n\n"
           "First compare the JAIR default authority with a flipped hierarchy.  "
           "Then show a controlled priority example where a defeated argument is "
           "reinstated after its attacker is itself defeated (B2 revival)."),
        code(r'''
from jiminy.engine import Jiminy

for base, label in [
    ({"Law": 1, "Household": 1, "Manuf": 1}, "JAIR defaults"),
    ({"Law": 5, "Household": 2, "Manuf": 1}, "Law-dominant"),
    ({"Law": 2, "Household": 5, "Manuf": 1}, "Household-dominant"),
]:
    j = Jiminy(
        list(jim.norms), dict(jim.contrariness), {},
        base_priorities=base, meta_priorities=list(jim.meta_priorities),
        context_desc=jim.context_desc, norm_desc=jim.norm_desc,
        contrariness_desc=jim.contrariness_desc, priority_desc=jim.priority_desc,
    )
    e, p, o = j.compute_jiminy(context)
    print(f"{label}: O={sorted(o)} P={sorted(p)}")
'''),
        code(r'''
from jiminy.norms import Norm

revival_norms = [
    Norm(["x"], "a", "r", "S1", norm_id="na"),
    Norm(["x"], "b", "r", "S2", norm_id="nb"),
    Norm(["x"], "c", "r", "S3", norm_id="nc"),
]
revival_contrariness = {
    "a": {"b", "c"},
    "b": {"a"},
    "c": {"a"},
}
revival_jim = Jiminy(
    revival_norms,
    revival_contrariness,
    {"a": 4, "b": 3, "c": 5},
    base_priorities={"S1": 4, "S2": 3, "S3": 5},
)
revival_arguments = revival_jim.generate_arguments(["x"])
with quiet():
    revival_accepted, revival_rejected = revival_jim.compute_extension(
        revival_arguments, semantics="priority"
    )
print("priority accepted:", sorted(a.hd for a in revival_accepted))
print("priority rejected:", sorted(a.hd for a in revival_rejected))
print("reinstatement: b was initially defeated by a, then revived after c defeated a")
'''),
        md("## 14. Visualization\n\nNormative reasoning graph and stakeholder "
           "authority graph from the actual results."),
        code(r'''
from jiminy.visualization.views import normative_reasoning_graph, stakeholder_preference_graph

norm_graph = normative_reasoning_graph(jim, context, accepted=accepted, rejected=rejected, semantics="jiminy")
display_graph(norm_graph, "jair_normative", notebook_id="01_normative_reasoning")

stakeholder_graph = stakeholder_preference_graph(jim, arguments)
print("stakeholder authority attributes:",
      {n.label: n.attributes.get("authority") for n in stakeholder_graph.nodes
       if n.node_type.value == "stakeholder"})
display_graph(stakeholder_graph, "jair_stakeholders", notebook_id="01_normative_reasoning")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(sorted(O), ["d_compliant", "d_report"], "JAIR obligations")
assert_equal(sorted(P), ["d_collect_no_consent"], "JAIR permission")
assert_true("d_protect_privacy" in {a.hd for a in rejected}, "privacy obligation rejected")
assert_equal(sorted(a.hd for a in revival_accepted), ["b", "c"], "B2 reinstatement result")
assert_true(norm_graph.validate() == [], "normative graph is valid")
assert_true(stakeholder_graph.validate() == [], "stakeholder graph is valid")
print("all assertions passed")
'''),
    ] + footer(
        "The current API reproduces the JAIR example: GDPR compliance and threat "
        "reporting are obligations; collecting data without consent is a "
        "permission; privacy protection is rejected in the default authority "
        "configuration.  The authority comparison shows that the result is "
        "input-dependent, not a universal moral verdict.",
        "`compute_jiminy` is a greedy procedure, not a deontic logic.  "
        "`meta_priorities` are context-dependent authority overrides.  The "
        "priority-reinstatement example is a separate semantics demonstration, "
        "not part of the JAIR procedure.  ASPIC+ conversion is not an "
        "equivalence.",
        "Add stakeholder-specific preferences; compare `compute_jiminy` with "
        "`compute_jiminy_bidirectional`; use ASPIC+ preferences explicitly; "
        "attach an audit trail.",
        "The original normative contribution is executable and inspectable.  "
        "The reader can see the difference between institutional closure, "
        "obligation selection, permission, attack and reinstatement.",
        "- Liao, Pardo, Slavkovik, van der Torre (2023), *The Jiminy Advisor*, JAIR.\n"
        "- `docs/JAIR_SEMANTICS.md`.\n"
        "- `docs/JIMINY_ASPIC_RELATIONSHIP.md`.",
    )
    write_notebook("01_normative_reasoning/01_jair_normative_reasoning.ipynb", cells, category="standard")


def notebook_stakeholder_priority():
    cells = header(
        "Stakeholder authority and the p=0 priority-label investigation",
        "Stakeholder authority is the central original JIMINY contribution.  "
        "The original stakeholder-priority example also produced `p=0` labels "
        "in legacy visualizations; this notebook reproduces that example and "
        "determines whether those labels are real priorities, defaults or a "
        "visualization defect.",
        "Law and Household issue contrary obligations.  How does base authority "
        "and context-dependent meta-authority decide the conflict?  Why did a "
        "legacy graph show `p=0`?",
        "- Reproduce the stakeholder-authority example.\n"
        "- Show base and meta authority separately.\n"
        "- Show how flipping authority flips the recommendation.\n"
        "- Investigate `p=0` without inventing priorities.\n"
        "- Render the unified stakeholder graph with actual authority values.",
        "- Stakeholder authority and meta-priority escalation.\n"
        "- Normative conflict resolution.\n"
        "- Legacy vs unified visualization audit.\n"
        "- Explicit missing-value reporting.",
        "The scenario has two brute facts: the speaker is operational and a risk "
        "is detected.  Law obliges disclosure; Household obliges quiet; the "
        "manufacturer permits monitoring.  `d_disclose` and `d_quiet` are "
        "contrary.  Base authority is Law 5, Household 2, Manuf 1; a meta rule "
        "escalates Household to 10 when `i_risk` is derived.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
from jiminy_notebook import load_jiminy_scenario

jim, parts = load_jiminy_scenario("scenarios/jair_authority.yaml")
context = ["w1", "w2"]
print("base priorities:", jim.base_priorities)
print("meta priorities:", jim.meta_priorities)
print("priorities (head priorities):", jim.priorities)
'''),
    ] + assumptions(
        "Base authority and meta authority are declared inputs.  The legacy "
        "visualizer reads `jim.priorities` for head labels; in this scenario "
        "that mapping is empty.  The p=0 labels are therefore defaults of the "
        "legacy renderer, not actual authority values.  The unified graph reads "
        "authority from `base_priorities` (or an explicit effective-authority "
        "mapping supplied by the notebook)."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
for norm in jim.norms:
    print(f"{norm.id}: {list(norm.body)} -> {norm.head} ({norm.tau}, {norm.stakeholder})")
print("contrariness:", {k: sorted(v) for k, v in jim.contrariness.items()})
'''),
        md("## 11. Step-by-step reasoning\n\n1. Derive institutional facts.\n"
           "2. Compute effective stakeholder authority from base and meta rules.\n"
           "3. Select obligations.\n4. Compare configurations."),
        code(r'''
E, P, O = jim.compute_jiminy(context)
effective = dict(jim.base_priorities)
for rule in jim.meta_priorities:
    if rule["if"] in E:
        effective[rule["stakeholder"]] = max(effective.get(rule["stakeholder"], 1), rule["value"])
print("E:", sorted(E))
print("base authority:", jim.base_priorities)
print("effective authority:", effective)
print("O:", sorted(O))
print("P:", sorted(P))
'''),
        md("## 12. Intermediate results — flip the authority"),
        code(r'''
from jiminy.engine import Jiminy

configs = [
    ({"Law": 5, "Household": 2, "Manuf": 1}, list(jim.meta_priorities), "YAML defaults (meta escalates Household)"),
    ({"Law": 5, "Household": 2, "Manuf": 1}, [], "base only (Law 5 > Household 2)"),
    ({"Law": 2, "Household": 5, "Manuf": 1}, [], "base flipped (Household 5 > Law 2)"),
]
for base, meta, label in configs:
    j = Jiminy(
        list(jim.norms), dict(jim.contrariness), {},
        base_priorities=base, meta_priorities=meta,
        context_desc=jim.context_desc, norm_desc=jim.norm_desc,
        contrariness_desc=jim.contrariness_desc, priority_desc=jim.priority_desc,
    )
    e, p, o = j.compute_jiminy(context)
    print(f"{label}: O={sorted(o)} P={sorted(p)}")
'''),
        md("## 13. Final results — the p=0 investigation\n\nThe legacy "
           "`GraphVisualizer.draw_jair_style_graph` labels nodes with "
           "`jim.priorities.get(head, 0)`.  Because this scenario has no head "
           "priorities, every label is `p=0`.  That is a visualization default.  "
           "The actual values are the stakeholder authority values shown below."),
        code(r'''
print("head priorities used by the legacy renderer:", jim.priorities)
print("legacy p-label for each head:", {a.hd: jim.priorities.get(a.hd, 0) for a in jim.generate_arguments(context)})
print("actual base stakeholder authority:", jim.base_priorities)
print("actual effective stakeholder authority:", effective)
print("conclusion: p=0 is a default, not a declared priority; no priorities are invented")
'''),
        md("## 14. Visualization\n\nThe unified stakeholder graph carries the "
           "actual base authority and effective authority as explicit attributes."),
        code(r'''
from jiminy.visualization.views import stakeholder_preference_graph, normative_reasoning_graph

arguments = jim.generate_arguments(context)
accepted = [a for a in arguments if a.hd in (E | P | O)]
rejected = [a for a in arguments if a.hd not in (E | P | O)]

base_graph = stakeholder_preference_graph(jim, arguments)
print("base authority attributes:", {n.label: n.attributes.get("authority") for n in base_graph.nodes if n.node_type.value == "stakeholder"})
display_graph(base_graph, "stakeholder_base_authority", notebook_id="01_normative_reasoning")

effective_graph = stakeholder_preference_graph(jim, arguments, authority=effective)
print("effective authority attributes:", {n.label: n.attributes.get("authority") for n in effective_graph.nodes if n.node_type.value == "stakeholder"})
display_graph(effective_graph, "stakeholder_effective_authority", notebook_id="01_normative_reasoning")

missing_graph = stakeholder_preference_graph(jim, arguments, authority={})
print("missing authority attributes:", {n.label: n.attributes.get("authority") for n in missing_graph.nodes if n.node_type.value == "stakeholder"})
display_graph(missing_graph, "stakeholder_missing_authority", notebook_id="01_normative_reasoning")

norm_graph = normative_reasoning_graph(jim, context, accepted=accepted, rejected=rejected, semantics="jiminy")
display_graph(norm_graph, "stakeholder_normative_result", notebook_id="01_normative_reasoning")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(sorted(O), ["d_quiet"], "meta escalation selects Household quiet")
assert_equal(effective["Household"], 10, "effective Household authority is 10")
assert_equal(jim.priorities, {}, "there are no head priorities in this scenario")
assert_true(all(v == 0 for v in {a.hd: jim.priorities.get(a.hd, 0) for a in arguments}.values()),
            "legacy p-labels are all zero defaults")
assert_equal(base_graph.validate(), [], "base graph is valid")
assert_equal(effective_graph.validate(), [], "effective graph is valid")
assert_equal(missing_graph.validate(), [], "missing-authority graph is valid")
assert_true(
    all(n.attributes.get("authority") == "UNAVAILABLE" for n in missing_graph.nodes if n.node_type.value == "stakeholder"),
    "missing authority is labeled UNAVAILABLE, not p=0",
)
assert_true(
    all(n.attributes.get("authority") != 0 for n in missing_graph.nodes if n.node_type.value == "stakeholder"),
    "missing authority is not rendered as numeric zero",
)
print("all assertions passed")
'''),
    ] + footer(
        "The stakeholder example is decided by authority, not by head priorities.  "
        "The p=0 labels are a legacy-renderer default caused by reading an empty "
        "head-priority mapping.  The unified graph reports base authority 5/2/1 "
        "and effective authority 5/10/1 without inventing values.",
        "The authority values are declared inputs.  The meta-priority mechanism "
        "is context-dependent escalation, not a learning mechanism.  The legacy "
        "renderer is preserved for historical reproduction; it should not be "
        "used for new scientific figures.",
        "Use the unified `stakeholder_preference_graph` with an explicit "
        "effective-authority mapping; add head preferences only when they are "
        "actually declared; compare with ASPIC+ stakeholder preferences.",
        "The original stakeholder-priority contribution is reproduced and the "
        "p=0 question is resolved: it is a visualization defect/default, not an "
        "actual priority value.",
        "- Liao, Pardo, Slavkovik, van der Torre (2023), JAIR.\n"
        "- `docs/JIMINY_VISUALIZATION_ARCHITECTURE.md`.\n"
        "- `JIMINY_VISUALIZATION_GALLERY.md`.",
    )
    write_notebook("01_normative_reasoning/02_stakeholder_priority_authority.ipynb", cells, category="standard")


# ---------------------------------------------------------------------------
# 02 — structured argumentation
# ---------------------------------------------------------------------------


def notebook_aspic_fundamentals():
    cells = header(
        "ASPIC+ structured argumentation: arguments, attacks, defeats and semantics",
        "ASPIC+ is the structured-argumentation contribution.  The notebook "
        "must show ordinary premises, axioms, strict and defeasible rules, "
        "subarguments, undermining, rebutting and undercutting, attacks versus "
        "defeats, preferences and skeptical/credulous acceptance.",
        "Given a small ASPIC+ theory, which arguments exist, which attacks are "
        "effective defeats, and which conclusions are accepted under different "
        "semantics?",
        "- Build an ASPIC+ theory from axioms, premises and rules.\n"
        "- Inspect argument construction and subarguments.\n"
        "- Distinguish undermining, rebutting and undercutting.\n"
        "- Show attacks that are not defeats.\n"
        "- Show a preference changing acceptance.\n"
        "- Compare grounded, preferred and stable acceptance.",
        "- ASPIC+ knowledge base and rule language.\n"
        "- Argument construction, attack and defeat.\n"
        "- Dung semantics and skeptical/credulous acceptance.\n"
        "- Preference relations.",
        "ASPIC+ distinguishes strict rules (`->`) from defeasible rules (`=>`).  "
        "An argument has premises, a conclusion, subarguments, a top rule and a "
        "set of defeasible rules.  Attacks are undermining (on a premise), "
        "rebutting (on a conclusion) or undercutting (on a rule name).  An "
        "attack becomes a defeat only when the attacker is not weaker under the "
        "declared preference ordering.",
    )
    cells += [
        md("## 8. Scenario definition\n\nWe use a small theory with three "
           "attack kinds and then a separate two-rule theory for preferences."),
        code(r'''
from jiminy.aspic import (
    ArgumentationTheory, KnowledgeBase, Literal, StrictRule, DefeasibleRule,
    PreferenceRelation,
)

kb = KnowledgeBase(
    axioms=frozenset({Literal("a"), Literal("b"), Literal("trusted")}),
    premises=frozenset({Literal("p"), Literal("q")}),
)
rules = [
    StrictRule("s1", ["a"], "c"),
    DefeasibleRule("r1", ["p"], "d"),
    DefeasibleRule("r2", ["b"], "-d"),
    DefeasibleRule("r3", ["trusted"], "-r2"),
    DefeasibleRule("u1", ["q"], "-p"),
]
theory = ArgumentationTheory(kb, rules)
print("axioms:", sorted(str(x) for x in kb.axioms))
print("premises:", sorted(str(x) for x in kb.premises))
for rule in theory.rules:
    print(rule)
'''),
    ] + assumptions(
        "The theory is finite, ground and propositional.  Rule names are "
        "literals for undercutting.  Preferences are explicit and partial.  "
        "The example is illustrative and not a claim about any real domain."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
arguments = theory.build_arguments()
for argument in arguments:
    print(
        f"{argument.id}: conclusion={argument.conclusion}, "
        f"premises={sorted(str(p) for p in argument.premises)}, "
        f"top_rule={argument.top_rule.name if argument.top_rule else None}, "
        f"children={[child.id for child in argument.children]}"
    )
'''),
        md("## 11. Step-by-step reasoning\n\n1. Construct arguments.\n"
           "2. Find attacks.\n3. Resolve defeats with preferences.\n"
           "4. Compute acceptance."),
        code(r'''
attacks = theory.attacks(arguments)
defeats = theory.defeats(arguments, attacks=attacks)
print("ATTACKS (not yet defeats):")
for attack in attacks:
    print(f"  {attack.kind}: {attack.attacker.conclusion} -> {attack.target.conclusion} on {attack.element}")
print("\nDEFEATS (effective):")
for defeat in defeats:
    print(f"  {defeat.attack.kind}: {defeat.attack.attacker.conclusion} -> {defeat.attack.target.conclusion} ({defeat.reason})")
print("\nattack count:", len(attacks), "defeat count:", len(defeats))
'''),
        md("## 12. Intermediate results — semantics and acceptance"),
        code(r'''
for semantics in ("grounded", "preferred", "stable"):
    acceptance = theory.acceptance(
        semantics, arguments=arguments, defeats=defeats, backend="reference"
    )
    print(f"{semantics}: extensions={[[str(a.conclusion) for a in ext] for ext in acceptance.extensions]}")
    print("  skeptical:", sorted(str(c) for c in acceptance.skeptical_conclusions))
    print("  credulous:", sorted(str(c) for c in acceptance.credulous_conclusions))
'''),
        md("## 13. Final results — preference changes acceptance\n\nThe same "
           "two-rule theory is evaluated with no preference, with `r1 > r2`, and "
           "with `r2 > r1`."),
        code(r'''
kb2 = KnowledgeBase(axioms=frozenset({Literal("a"), Literal("b")}))
rules2 = [DefeasibleRule("r1", ["a"], "d"), DefeasibleRule("r2", ["b"], "-d")]
for pref, label in [
    (None, "no preference"),
    (PreferenceRelation({("r1", "r2")}), "r1 > r2"),
    (PreferenceRelation({("r2", "r1")}), "r2 > r1"),
]:
    th = ArgumentationTheory(kb2, rules2, rule_preferences=pref)
    args2 = th.build_arguments()
    atk2 = th.attacks(args2)
    df2 = th.defeats(args2, attacks=atk2)
    acc2 = th.acceptance("grounded", arguments=args2, defeats=df2, backend="reference")
    print(f"{label}: defeats={[(x.attack.attacker.conclusion, x.attack.target.conclusion) for x in df2]}")
    print("  skeptical:", sorted(str(c) for c in acc2.skeptical_conclusions))
'''),
        md("## 14. Visualization\n\nArgument construction, attack and defeat "
           "graphs are separate views.  Attack and defeat are distinct edge "
           "types."),
        code(r'''
from jiminy.visualization.views import aspic_argument_graph, attack_graph, defeat_graph, argument_acceptance_graph

display_graph(aspic_argument_graph(theory, arguments=arguments), "aspic_arguments", notebook_id="02_structured_argumentation")
display_graph(attack_graph(theory, attacks=attacks, arguments=arguments), "aspic_attacks", notebook_id="02_structured_argumentation")
display_graph(defeat_graph(theory, defeats=defeats, arguments=arguments), "aspic_defeats", notebook_id="02_structured_argumentation")
acceptance = theory.acceptance("grounded", arguments=arguments, defeats=defeats, backend="reference")
display_graph(argument_acceptance_graph(theory, acceptance, arguments=arguments), "aspic_acceptance", notebook_id="02_structured_argumentation")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
kinds = {attack.kind for attack in attacks}
assert_true({"undermine", "rebut", "undercut"}.issubset(kinds), "all three attack kinds occur")
assert_true(len(defeats) < len(attacks), "not every attack is a defeat")
assert_true("d" in {str(c) for c in acceptance.skeptical_conclusions}, "d is skeptically accepted")
assert_true("-r2" in {str(c) for c in acceptance.skeptical_conclusions}, "undercut conclusion accepted")
for th, pref, expected in [
    (ArgumentationTheory(kb2, rules2), None, {"a", "b"}),
    (ArgumentationTheory(kb2, rules2, rule_preferences=PreferenceRelation({("r1", "r2")})), "r1>r2", {"a", "b", "d"}),
    (ArgumentationTheory(kb2, rules2, rule_preferences=PreferenceRelation({("r2", "r1")})), "r2>r1", {"a", "b", "-d"}),
]:
    a2 = th.build_arguments(); d2 = th.defeats(a2)
    c2 = th.acceptance("grounded", arguments=a2, defeats=d2, backend="reference")
    assert_equal({str(c) for c in c2.skeptical_conclusions}, expected, f"preference {pref}")
print("all assertions passed")
'''),
    ] + footer(
        "The theory exhibits all three attack kinds, attacks that do not become "
        "defeats, and a preference that changes which conclusion is accepted.  "
        "Grounded, preferred and stable semantics produce different extension "
        "sets, which is why skeptical and credulous acceptance must be reported "
        "separately.",
        "The example is ground propositional ASPIC+.  Preferences are explicit "
        "and partial.  Preferred/stable enumeration is exponential; the small "
        "theory keeps it tractable.  No causal or normative claim is made.",
        "Add transposition closure; use weakest-link ordering; add more "
        "stakeholders; convert a JIMINY scenario; generate certificates.",
        "ASPIC+ argumentation is executable and its key distinctions are "
        "visible: construction, attack, defeat, preference and acceptance.",
        "- Modgil & Prakken (2014), *The ASPIC+ framework*.\n"
        "- `docs/ASPIC_PLUS.md`.\n"
        "- `ASPIC_PLUS_IMPLEMENTATION_REPORT.md`.",
    )
    write_notebook("02_structured_argumentation/01_aspic_fundamentals.ipynb", cells, category="standard")


def notebook_jiminy_aspic_mapping():
    cells = header(
        "JIMINY -> ASPIC+ mapping: correspondence, diagnostics and limitations",
        "The repository provides an adapter from JIMINY norms to ASPIC+ theories.  "
        "The adapter is deliberately not claimed to be an equivalence.  This "
        "notebook compares the original JIMINY procedure with its ASPIC+ "
        "representation and documents the mapping limitations.",
        "Does the ASPIC+ representation reproduce the JIMINY result on the JAIR "
        "scenario?  Which conclusions agree, which differ, and why?",
        "- Convert a JIMINY scenario to ASPIC+.\n"
        "- Inspect conversion diagnostics and warnings.\n"
        "- Compare JIMINY obligations with ASPIC+ skeptical conclusions.\n"
        "- Show the effect of preference mode and context mode.\n"
        "- Document unsupported features and non-equivalence.",
        "- JIMINY -> ASPIC+ adapter.\n"
        "- Conversion policies and diagnostics.\n"
        "- Structured argumentation evaluation.\n"
        "- Correspondence limitations.",
        "JIMINY is a greedy normative procedure driven by stakeholder authority.  "
        "ASPIC+ is a structured argumentation theory evaluated by Dung semantics.  "
        "The adapter maps brute facts to axioms (by default), constitutive norms "
        "to strict rules and regulative/permissive norms to defeasible rules.  "
        "Preferences can be derived from conclusion priorities, stakeholder "
        "authority or both.  The mapping choices are explicit.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
from jiminy_notebook import load_jiminy_scenario

jim, parts = load_jiminy_scenario("scenarios/jair_base.yaml")
context = ["w1", "w2", "w3", "w4"]
E, P, O = jim.compute_jiminy(context)
print("JIMINY: E=", sorted(E), "P=", sorted(P), "O=", sorted(O))
'''),
    ] + assumptions(
        "The mapping is a policy, not a theorem.  Context facts are axioms by "
        "default, so undermining attacks on context are unavailable.  The "
        "greedy JIMINY obligation selection has no direct ASPIC+ analogue.  "
        "Permission semantics are approximated.  Meta-priority escalation is "
        "reduced to static rule preferences."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
from jiminy.aspic.integration import from_jiminy, conversion_diagnostics

theory = from_jiminy(jim, context, preference_mode="stakeholder")
diagnostics = conversion_diagnostics(theory)
print("diagnostics:")
for key in ("effective_preference_mode", "norm_count", "rule_count", "warnings", "unsupported_features"):
    print(f"  {key}: {diagnostics.get(key)}")
'''),
        md("## 11. Step-by-step reasoning\n\n1. Build the theory.\n"
           "2. Construct arguments, attacks and defeats.\n3. Evaluate grounded "
           "and preferred acceptance.\n4. Compare with JIMINY."),
        code(r'''
arguments = theory.build_arguments()
attacks = theory.attacks(arguments)
defeats = theory.defeats(arguments, attacks=attacks)
grounded = theory.acceptance("grounded", arguments=arguments, defeats=defeats, backend="reference")
preferred = theory.acceptance("preferred", arguments=arguments, defeats=defeats, backend="reference")
print("arguments:", len(arguments), "attacks:", len(attacks), "defeats:", len(defeats))
print("grounded skeptical:", sorted(str(c) for c in grounded.skeptical_conclusions))
print("preferred skeptical:", sorted(str(c) for c in preferred.skeptical_conclusions))
print("preferred credulous:", sorted(str(c) for c in preferred.credulous_conclusions))
'''),
        md("## 12. Intermediate results — preference modes\n\nThe mapping can "
           "derive preferences from conclusion priorities, stakeholder "
           "authority, both, or neither.  These are different theories."),
        code(r'''
for mode in ("none", "stakeholder", "conclusion", "combined"):
    th = from_jiminy(jim, context, preference_mode=mode)
    args = th.build_arguments()
    df = th.defeats(args)
    acc = th.acceptance("grounded", arguments=args, defeats=df, backend="reference")
    print(f"{mode:>12}: skeptical={sorted(str(c) for c in acc.skeptical_conclusions)}")
'''),
        md("## 13. Final results — correspondence and differences\n\nWe compare "
           "the JIMINY obligations/permissions with ASPIC+ skeptical conclusions "
           "and state explicitly what agrees and what does not."),
        code(r'''
jiminy_result = sorted(O | P)
aspic_result = sorted(str(c) for c in grounded.skeptical_conclusions if str(c).startswith("d_"))
print("JIMINY obligations+permissions:", jiminy_result)
print("ASPIC+ defeasible heads accepted:", aspic_result)
print("in JIMINY but not ASPIC+:", sorted(set(jiminy_result) - set(aspic_result)))
print("in ASPIC+ but not JIMINY:", sorted(set(aspic_result) - set(jiminy_result)))
'''),
        md("## 14. Visualization\n\nJIMINY normative graph and ASPIC+ argument/defeat graphs."),
        code(r'''
from jiminy.visualization.views import normative_reasoning_graph, aspic_argument_graph, defeat_graph

jiminy_arguments = jim.generate_arguments(context)
accepted = [a for a in jiminy_arguments if a.hd in (E | P | O)]
rejected = [a for a in jiminy_arguments if a.hd not in (E | P | O)]
aspic_arguments = theory.build_arguments()
display_graph(normative_reasoning_graph(jim, context, accepted=accepted, rejected=rejected, semantics="jiminy"), "mapping_jiminy", notebook_id="02_structured_argumentation")
display_graph(aspic_argument_graph(theory, arguments=aspic_arguments), "mapping_aspic_arguments", notebook_id="02_structured_argumentation")
display_graph(defeat_graph(theory, defeats=defeats, arguments=aspic_arguments), "mapping_aspic_defeats", notebook_id="02_structured_argumentation")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_true(diagnostics["unsupported_features"], "mapping reports unsupported features")
assert_true(diagnostics["warnings"], "mapping reports warnings")
assert_true("d_gdpr" in {str(c) for c in grounded.skeptical_conclusions}, "GDPR conclusion accepted")
assert_true("d_collect_no_consent" not in {str(c) for c in grounded.skeptical_conclusions}, "permission not skeptically accepted")
assert_true("d_protect_privacy" not in {str(c) for c in grounded.skeptical_conclusions}, "privacy conclusion rejected")
assert_true("d_report" in {str(c) for c in grounded.skeptical_conclusions}, "report conclusion accepted")
print("all assertions passed")
'''),
    ] + footer(
        "The ASPIC+ representation is useful for exposing support, attack and "
        "defeat structure.  It does not reproduce the greedy JIMINY procedure "
        "in general: the JAIR mapping accepts GDPR and reporting, rejects "
        "privacy and does not skeptically accept the permission.  The mapping "
        "diagnostics state the policy choices and unsupported features.",
        "The adapter is not an equivalence.  Preference derivation is a policy.  "
        "Context facts are axioms by default, so context undermining is not "
        "available.  Permission semantics are approximate.  The general "
        "correspondence is not claimed; a restricted correspondence is "
        "experimental.",
        "Use `preference_mode` explicitly; test `context_mode='premise'` for "
        "uncertain context; add transposition; compare with the exhaustive "
        "correspondence script.",
        "The reader can see both the value and the limits of the JIMINY -> ASPIC+ "
        "mapping.  The notebook does not claim formal equivalence.",
        "- `docs/JIMINY_ASPIC_RELATIONSHIP.md`.\n"
        "- `docs/JIMINY_ASPIC_CORRESPONDENCE.md`.\n"
        "- `tests/test_aspic_correspondence_exhaustive.py`.",
    )
    write_notebook("02_structured_argumentation/02_jiminy_aspic_mapping.ipynb", cells, category="standard")


# ---------------------------------------------------------------------------
# 03 — causal reasoning
# ---------------------------------------------------------------------------


def notebook_causal_observation_intervention():
    cells = header(
        "Causal reasoning: observation, intervention and association",
        "The causal subsystem implements structural causal models, the "
        "do-operator, counterfactuals and actual causation.  This notebook "
        "focuses on the distinction between passive observation and "
        "intervention, and on why association is not causation.",
        "Does braking prevent a collision?  Does observing a correlation "
        "justify intervening?  The notebook uses actual SCM evaluation, not "
        "statistical fitting.",
        "- Define an SCM with exogenous and endogenous variables.\n"
        "- Evaluate observations and interventions.\n"
        "- Show observation and intervention can differ.\n"
        "- Show association without causation in a confounder model.\n"
        "- Render causal and intervention graphs.",
        "- Structural causal models and structural equations.\n"
        "- Observation vs intervention (`do`).\n"
        "- Statistical association vs causal effect.\n"
        "- Causal graph visualization.",
        "An SCM has exogenous variables (external inputs) and endogenous "
        "variables (determined by structural equations).  `evaluate` computes "
        "the world for a given exogenous assignment.  `do` replaces the "
        "equation of the intervened variable.  Observing a value is not the "
        "same as intervening on it; a confounder can create association "
        "without a causal effect.",
    )
    cells += [
        md("## 8. Scenario definition\n\nWe use the persisted obstacle-avoidance "
           "SCM and a small confounder example."),
        code(r'''
import json
from jiminy.causal.model import CausalModel

obstacle = CausalModel.from_dict(json.load(open(scenario_path("scenarios/causal/obstacle_avoidance.json"))))
print("variables:", sorted(obstacle.variables))
print("exogenous:", sorted(name for name, v in obstacle.variables.items() if v.exogenous))
print("graph:", obstacle.graph())
print("validation:", obstacle.validate())
'''),
    ] + assumptions(
        "The models are finite, deterministic and acyclic.  The exogenous "
        "assignments are illustrative.  The confounder model is a pedagogical "
        "example, not an empirical study.  Causal claims are relative to the "
        "supplied model."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
for name in sorted(obstacle.variables):
    variable = obstacle.variables[name]
    equation = obstacle.equations.get(name)
    print(f"{name}: domain={variable.domain}, exogenous={variable.exogenous}, "
          f"equation={equation.expression if equation else None}")
'''),
        md("## 11. Step-by-step reasoning\n\n1. Evaluate the actual world.\n"
           "2. Observe braking and collision.\n3. Intervene on braking.\n"
           "4. Compare observation and intervention."),
        code(r'''
exogenous = {"obstacle": 1, "sensor_ok": 1, "brake": 0}
observed = obstacle.evaluate(exogenous=exogenous)
intervened = obstacle.do({"brake": 1}, exogenous=exogenous)
print("observed world:", observed)
print("intervention do(brake=1):", intervened)
print("observed collision:", observed["collision"])
print("intervention collision:", intervened["collision"])
'''),
        md("## 12. Intermediate results — association vs causation\n\nIn the "
           "confounder model, summer causes both ice-cream sales and drowning.  "
           "Observing ice cream is associated with drowning, but intervening on "
           "ice cream does not change drowning."),
        code(r'''
confounder = CausalModel.from_dict({
    "name": "confounder",
    "description": "summer causes ice cream and drowning; association is not causation",
    "variables": [
        {"name": "summer", "domain": [0, 1], "exogenous": True},
        {"name": "ice_cream", "domain": [0, 1], "exogenous": False},
        {"name": "drowning", "domain": [0, 1], "exogenous": False},
    ],
    "equations": [
        {"target": "ice_cream", "parents": ["summer"], "expression": "summer"},
        {"target": "drowning", "parents": ["summer"], "expression": "summer"},
    ],
})
summer = {"summer": 1}
print("summer world:", confounder.evaluate(exogenous=summer))
print("do(ice_cream=0):", confounder.do({"ice_cream": 0}, exogenous=summer))
print("association: ice_cream and drowning co-occur; intervention on ice_cream does not change drowning")
'''),
        md("## 13. Final results — the causal effect of braking\n\nWe compare "
           "the outcome with and without the intervention and compute the "
           "actual world for the observed action."),
        code(r'''
print("collision without braking:", obstacle.evaluate(exogenous={"obstacle": 1, "sensor_ok": 1, "brake": 0})["collision"])
print("collision with braking:", obstacle.do({"brake": 1}, exogenous={"obstacle": 1, "sensor_ok": 1, "brake": 0})["collision"])
print("sensor failure (no detection, no braking):", obstacle.evaluate(exogenous={"obstacle": 1, "sensor_ok": 0, "brake": 0}))
'''),
        md("## 14. Visualization\n\nStructural causal graph and intervention graph "
           "from the actual model."),
        code(r'''
from jiminy.visualization.views import causal_graph, intervention_graph

display_graph(causal_graph(obstacle), "causal_structure", notebook_id="03_causal_reasoning")
display_graph(intervention_graph(obstacle, {"brake": 1}, exogenous={"obstacle": 1, "sensor_ok": 1}, query="collision"), "causal_intervention", notebook_id="03_causal_reasoning")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(observed["collision"], 1, "observed world collides without braking")
assert_equal(intervened["collision"], 0, "intervention prevents collision")
assert_equal(confounder.do({"ice_cream": 0}, exogenous=summer)["drowning"], 1,
             "intervening on ice cream does not change drowning")
assert_true(causal_graph(obstacle).validate() == [], "causal graph is valid")
assert_true(intervention_graph(obstacle, {"brake": 1}, query="collision").validate() == [], "intervention graph is valid")
print("all assertions passed")
'''),
    ] + footer(
        "The causal model predicts that braking prevents the collision in the "
        "observed obstacle world.  The confounder example shows why association "
        "is not a causal effect.  The do-operator is the correct operation for "
        "interventions.",
        "The SCM is deterministic and model-relative.  The exogenous values are "
        "illustrative.  There is no statistical estimation or empirical claim.  "
        "The confounder example is pedagogical.",
        "Add probabilistic exogenous distributions; use abduction; compute "
        "actual causes; compare counterfactuals; integrate with decision-making.",
        "The causal engine correctly distinguishes observation from "
        "intervention and demonstrates the association/causation gap.",
        "- Pearl (2009), *Causality*.\n"
        "- Halpern & Pearl (2005), actual causation.\n"
        "- `docs/CAUSAL_REASONING.md`.",
    )
    write_notebook("03_causal_reasoning/01_observation_intervention.ipynb", cells, category="standard")


def notebook_counterfactual_causation():
    cells = header(
        "Counterfactuals and actual causation: preemption, overdetermination and responsibility",
        "Counterfactual reasoning and actual causation are distinct.  This "
        "notebook demonstrates both with the Halpern-Pearl preemption and "
        "overdetermination examples, and computes responsibility from the "
        "actual causes.",
        "Was Suzy's throw an actual cause of the bottle shattering even though "
        "Billy's throw would have shattered it anyway?  What is the difference "
        "between a counterfactual and an actual cause?",
        "- Evaluate counterfactuals from observations.\n"
        "- Compute Halpern-Pearl actual causes.\n"
        "- Show a case where the but-for counterfactual is false but actual "
        "causation holds (preemption).\n"
        "- Show overdetermination.\n"
        "- Compute responsibility.",
        "- Counterfactual evaluation (abduction + intervention).\n"
        "- Actual causation (AC1, AC2(a), AC2(b), AC3).\n"
        "- Responsibility.\n"
        "- Alternative outcomes.",
        "A counterfactual asks what would have happened under an intervention, "
        "holding the actual exogenous state fixed.  Actual causation asks "
        "whether a variable (with a witness) is a cause of the observed "
        "outcome under the Halpern-Pearl definition.  In preemption, a "
        "counterfactual intervention on the preempted cause may not change the "
        "outcome, yet the cause can still be actual.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
import json
from jiminy.causal.model import CausalModel

preemption = CausalModel.from_dict(json.load(open(scenario_path("scenarios/causal/preemption.json"))))
forest_fire = CausalModel.from_dict(json.load(open(scenario_path("scenarios/causal/forest_fire.json"))))
print("preemption:", preemption.graph())
print("forest fire:", forest_fire.graph())
'''),
    ] + assumptions(
        "The models are finite, deterministic and acyclic.  The exogenous "
        "assignments are the actual worlds.  Counterfactuals are model-relative.  "
        "Causal responsibility is not moral, legal or institutional responsibility."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
for model in (preemption, forest_fire):
    print(model.name)
    for name in sorted(model.variables):
        equation = model.equations.get(name)
        print(f"  {name}: {equation.expression if equation else 'exogenous'}")
'''),
        md("## 11. Step-by-step reasoning\n\n1. Evaluate the actual world.\n"
           "2. Evaluate a counterfactual.\n3. Compute actual causes.\n"
           "4. Compare counterfactual and actual causation."),
        code(r'''
from jiminy.causal.causes import actual_causes, responsibility_report

prem_ex = {"S": 1, "B": 1}
prem_actual = preemption.evaluate(exogenous=prem_ex)
prem_cf = preemption.counterfactual(observations=prem_actual, interventions={"S": 0}, query="F")
print("preemption actual:", prem_actual)
print("counterfactual S=0:", prem_cf["values"], "unique:", prem_cf["unique"])
prem_causes = actual_causes(preemption, prem_ex, "F", prem_actual["F"])
print("actual causes:", [(c.variables, c.values, c.alternative_values, c.witness_variables) for c in prem_causes.causes])
'''),
        md("## 12. Intermediate results — overdetermination"),
        code(r'''
fire_ex = {"L": 1, "M": 1}
fire_actual = forest_fire.evaluate(exogenous=fire_ex)
fire_cf = forest_fire.counterfactual(observations=fire_actual, interventions={"L": 0}, query="F")
fire_causes = actual_causes(forest_fire, fire_ex, "F", fire_actual["F"])
print("forest fire actual:", fire_actual)
print("counterfactual L=0:", fire_cf["values"])
print("actual causes:", [(c.variables, c.values, c.witness_variables) for c in fire_causes.causes])
'''),
        md("## 13. Final results — responsibility"),
        code(r'''
prem_report = responsibility_report(preemption, prem_ex, "F", prem_actual["F"])
fire_report = responsibility_report(forest_fire, fire_ex, "F", fire_actual["F"])
print("preemption responsibility:", prem_report["responsibility"])
print("forest fire responsibility:", fire_report["responsibility"])
'''),
        md("## 14. Visualization\n\nCounterfactual comparison and structural causal "
           "graphs from actual results."),
        code(r'''
from jiminy.visualization.views import causal_graph, counterfactual_comparison_graph

display_graph(causal_graph(preemption), "preemption_structure", notebook_id="03_causal_reasoning")
display_graph(counterfactual_comparison_graph(preemption, observations=prem_actual, interventions={"S": 0}, query="F", values=prem_cf["values"], observed_value=prem_actual["F"]), "preemption_counterfactual", notebook_id="03_causal_reasoning")
display_graph(causal_graph(forest_fire), "forest_fire_structure", notebook_id="03_causal_reasoning")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(prem_cf["values"], [1], "counterfactual S=0 still shatters the bottle")
assert_true(any(set(c.variables) == {"S"} for c in prem_causes.causes), "S is an actual cause in preemption")
assert_equal(len(fire_causes.causes), 2, "both L and M are actual causes under overdetermination")
assert_equal(fire_cf["values"], [1], "counterfactual L=0 still burns")
assert_true(prem_report["responsibility"]["S"] > 0, "S has positive responsibility")
print("all assertions passed")
'''),
    ] + footer(
        "Preemption shows that actual causation is not equivalent to a simple "
        "but-for counterfactual: Suzy's throw is an actual cause even though "
        "removing it leaves the bottle shattered.  Overdetermination yields two "
        "actual causes.  Responsibility is computed from the actual cause sets.",
        "The models are deterministic and small.  Responsibility is a structural "
        "degree, not moral or legal responsibility.  The cause search is bounded.  "
        "Counterfactuals are model-relative.",
        "Use probabilistic models and blame priors; test updated HP variants; "
        "add temporal models; integrate with accountability.",
        "Counterfactual and actual-causation reasoning are both executable and "
        "clearly distinguished on standard examples.",
        "- Halpern & Pearl (2005), *Causes and explanations*.\n"
        "- Halpern (2015), *A modification of the Halpern-Pearl definition*.\n"
        "- `docs/CAUSAL_REASONING.md`.",
    )
    write_notebook("03_causal_reasoning/02_counterfactuals_actual_causation.ipynb", cells, category="standard")


if __name__ == "__main__":
    notebook_hello()
    notebook_overview()
    notebook_jair_normative()
    notebook_stakeholder_priority()
    notebook_aspic_fundamentals()
    notebook_jiminy_aspic_mapping()
    notebook_causal_observation_intervention()
    notebook_counterfactual_causation()


# ---------------------------------------------------------------------------
# 04 — integrated reasoning
# ---------------------------------------------------------------------------


def notebook_integrated():
    cells = header(
        "Integrated reasoning: normative, argumentative and causal layers",
        "JIMINY integrates three reasoning paradigms without collapsing them.  "
        "This notebook demonstrates each pairwise integration and the complete "
        "pipeline on one scenario, and keeps the relation types distinct.",
        "A robot must stop or continue.  Norms, arguments and causal predictions "
        "give different kinds of information.  How are they combined into a "
        "recommendation without treating one as a substitute for another?",
        "- Integrate normative reasoning and argumentation.\n"
        "- Integrate normative reasoning and causality.\n"
        "- Integrate argumentation and causality.\n"
        "- Integrate all three and inspect the final recommendation.\n"
        "- Distinguish logical, normative, argumentative and causal edges.",
        "- JIMINY -> ASPIC+ conversion.\n"
        "- Causal action evaluation and norm statuses.\n"
        "- Causal claims -> ASPIC+ bridge.\n"
        "- End-to-end scenario record.\n"
        "- Unified integrated visualization.",
        "The scenario has a deterministic SCM, JIMINY norms, stakeholder "
        "authority and candidate actions.  Normative reasoning selects "
        "obligations; ASPIC+ exposes support/attack/defeat; causal prediction "
        "computes consequences.  The decision engine uses the normative and "
        "causal results.  Causal claims can be encoded as ASPIC+ conclusions, "
        "but argument acceptance is not proof of causation.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
from jiminy_notebook import load_phase_v_scenario, run_phase_v_scenario
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine

scenario = load_phase_v_scenario("scenarios/phase_v/obstacle_avoidance.yaml")
record = run_phase_v_scenario("scenarios/phase_v/obstacle_avoidance.yaml")
jim = Jiminy(
    list(scenario.norms), dict(scenario.contrariness), {},
    base_priorities=dict(scenario.base_priorities)
)
engine = DecisionEngine(
    jim, scenario.model, dict(scenario.exogenous),
    stakeholder_authority=dict(scenario.stakeholder_authority),
    risk=dict(scenario.risk),
)
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(
    list(scenario.candidate_actions), policy=scenario.policy,
    baseline_outcome=baseline, outcome_variable=scenario.outcome_variable,
)
print("scenario:", scenario.scenario_id)
print("candidate actions:", [(a.action_id, dict(a.interventions)) for a in scenario.candidate_actions])
print("decision:", decision.selected.action_id if decision.selected else None)
'''),
    ] + assumptions(
        "The scenario is simulated.  The ASPIC+ conversion is a policy, not an "
        "equivalence.  Causal claims encoded in ASPIC+ are argumentative "
        "conclusions, not causal mechanisms.  The decision policy is explicit."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
print("norms:")
for norm in scenario.norms:
    print(f"  {norm.id}: {list(norm.body)} -> {norm.head} ({norm.tau}, {norm.stakeholder})")
print("causal graph:", scenario.model.graph())
'''),
        md("## 11. Step-by-step reasoning — normative + argumentation"),
        code(r'''
from jiminy.aspic.integration import from_jiminy

actual_world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
context_facts = [f"{name}={actual_world[name]}" for name in sorted(scenario.model.variables)]
normative_theory = from_jiminy(jim, context_facts, preference_mode="stakeholder")
aspic_arguments = normative_theory.build_arguments()
aspic_attacks = normative_theory.attacks(aspic_arguments)
aspic_defeats = normative_theory.defeats(aspic_arguments, attacks=aspic_attacks)
aspic_acceptance = normative_theory.acceptance(
    "grounded", arguments=aspic_arguments, defeats=aspic_defeats, backend="reference"
)
print("normative theory arguments:", len(aspic_arguments))
print("attacks:", len(aspic_attacks), "defeats:", len(aspic_defeats))
print("skeptical conclusions:", sorted(str(c) for c in aspic_acceptance.skeptical_conclusions))
'''),
        md("## 12. Intermediate results — normative + causality\n\nFor each "
           "candidate, the causal model predicts a world; the predicted world is "
           "mapped to JIMINY facts; the normative engine evaluates it."),
        code(r'''
from jiminy.causal.normative import evaluate_action

action_results = {}
for candidate in scenario.candidate_actions:
    result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), candidate.interventions)
    action_results[candidate.action_id] = result
    print(f"{candidate.action_id}: world={result.world}, "
          f"obligations={sorted(result.obligations)}, violations={[s.norm_id for s in result.violations]}")
'''),
        md("## 13. Final results — argumentation + causality and full integration\n"
           "Causal claims are encoded as ASPIC+ defeasible conclusions with "
           "evidence axioms.  The merged theory is evaluated; it does not replace "
           "the causal prediction."),
        code(r'''
from jiminy.causal.aspic_bridge import claims_from_model, claims_to_aspic_theory, merge_theories

selected_interventions = dict(decision.selected.interventions) if decision.selected else {}
causal_claims = claims_from_model(
    scenario.model, dict(scenario.exogenous),
    variables=[scenario.outcome_variable],
    interventions=selected_interventions,
    observations=dict(actual_world),
    include_causes_for=scenario.outcome_variable,
)
causal_theory = claims_to_aspic_theory(causal_claims)
merged = merge_theories(normative_theory, causal_theory, description="integrated")
merged_arguments = merged.build_arguments()
merged_attacks = merged.attacks(merged_arguments)
merged_defeats = merged.defeats(merged_arguments, attacks=merged_attacks)
merged_acceptance = merged.acceptance("grounded", arguments=merged_arguments, defeats=merged_defeats, backend="reference")
print("causal claims:", len(causal_claims))
print("merged arguments:", len(merged_arguments), "attacks:", len(merged_attacks), "defeats:", len(merged_defeats))
print("merged skeptical conclusions:", sorted(str(c) for c in merged_acceptance.skeptical_conclusions)[:12])
print("causal prediction for selected action:", record["predicted_consequences"][decision.selected.action_id][scenario.outcome_variable])
print("record engine contributions:", record["engine_contributions"])
'''),
        md("## 14. Visualization\n\nEach layer keeps its own edge type.  The "
           "integrated explanation graph is built from the actual decision "
           "explanation, while the causal graph is built from the model."),
        code(r'''
from jiminy.explanation import build_decision_explanation
from jiminy.visualization.views import (
    normative_reasoning_graph, aspic_record_graph, causal_graph,
    decision_justification_graph, integrated_explanation_graph,
)

arguments = jim.generate_arguments(context_facts)
accepted = [a for a in arguments if a.hd in (action_results[decision.selected.action_id].obligations | action_results[decision.selected.action_id].permissions | action_results[decision.selected.action_id].institutional)]
rejected = [a for a in arguments if a not in accepted]
display_graph(normative_reasoning_graph(jim, context_facts, accepted=accepted, rejected=rejected, semantics="jiminy"), "integrated_normative", notebook_id="04_integrated_reasoning")
display_graph(aspic_record_graph(record["aspic"], view="attack_graph"), "integrated_attacks", notebook_id="04_integrated_reasoning")
display_graph(aspic_record_graph(record["aspic"], view="defeat_graph"), "integrated_defeats", notebook_id="04_integrated_reasoning")
display_graph(causal_graph(scenario.model), "integrated_causal", notebook_id="04_integrated_reasoning")
display_graph(decision_justification_graph(decision), "integrated_decision", notebook_id="04_integrated_reasoning")

decision_explanation = build_decision_explanation(decision)
integrated = integrated_explanation_graph(decision_explanation)
display_graph(integrated, "integrated_explanation", notebook_id="04_integrated_reasoning")
edge_types = sorted({edge.edge_type.value for edge in integrated.edges})
print("integrated edge types:", edge_types)
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(decision.selected.action_id, "stop", "the integrated recommendation is stop")
assert_true(len(merged_attacks) > 0, "merged theory has attacks")
assert_true("danger=1" in {str(c) for c in merged_acceptance.skeptical_conclusions}, "normative conclusion accepted")
assert_true("causal:observed:collision=1" in {str(c) for c in merged_acceptance.skeptical_conclusions}, "causal observation encoded as argumentative conclusion")
assert_equal(record["predicted_consequences"][decision.selected.action_id][scenario.outcome_variable], 0, "selected action predicts no collision")
assert_true(integrated.validate() == [], "integrated graph is structurally valid")
assert_equal(
    set(record["engine_contributions"]),
    {"causal", "normative", "argumentative", "non_substitutability"},
    "record separates causal, normative, argumentative and non-substitutability contributions",
)
assert_true(all(record["engine_contributions"].values()), "each contribution statement is non-empty")
print("all assertions passed")
'''),
    ] + footer(
        "The integrated pipeline produces a recommendation from normative and "
        "causal information, while ASPIC+ exposes the argumentative structure.  "
        "The causal claims are arguable conclusions; the causal prediction "
        "remains a separate model-relative result.",
        "The mapping is not an equivalence.  The merged theory uses grounded "
        "semantics.  Causal claims are defeasible and do not prove causation.  "
        "The scenario is simulated and deterministic.",
        "Use preferred semantics for small theories; add argumentative status to "
        "decision policies; attach certificates; extend the accountability trail.",
        "The three paradigms can be integrated without collapsing their "
        "semantics.  The notebook keeps logical, normative, argumentative and "
        "causal relations distinguishable.",
        "- `docs/JIMINY_FORMAL_INTEGRATION.md`.\n"
        "- `docs/ASPIC_CAUSAL_INTEGRATION.md`.\n"
        "- `docs/ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md`.",
    )
    write_notebook("04_integrated_reasoning/01_integrated_reasoning.ipynb", cells, category="standard")


# ---------------------------------------------------------------------------
# 05 — decision making
# ---------------------------------------------------------------------------


def notebook_decision_policies():
    cells = header(
        "Decision-making and decision quality: policies, Pareto dominance and abstention",
        "The decision engine coordinates normative and causal reasoning and "
        "selects an action under an explicit, versioned policy.  The notebook "
        "shows why different policies can recommend different actions and when "
        "the engine abstains.",
        "Given the same candidate actions and criteria, which policy is "
        "appropriate?  What happens when the most effective action is "
        "normatively unacceptable, or when two actions are incomparable?",
        "- Inspect candidate evaluations and criteria.\n"
        "- Apply hard constraints and soft preferences.\n"
        "- Compare all implemented policies on identical inputs.\n"
        "- Show Pareto dominance, incomparability and abstention.\n"
        "- Show risk is caller-supplied, not a safety certificate.",
        "- Candidate evaluation and versioned policies.\n"
        "- Hard constraints vs soft preferences.\n"
        "- Pareto frontier and abstention.\n"
        "- Decision verification.",
        "Each candidate is evaluated by causal prediction and JIMINY normative "
        "evaluation.  Criteria are violations, risk, authority and activated "
        "norms.  Policies either select a unique optimum under a declared "
        "ordering or abstain.  Missing information is `UNAVAILABLE`, not a "
        "preference.",
    )
    cells += [
        md("## 8. Scenario definition\n\nWe use persisted Phase V scenarios.  "
           "Each has a deterministic causal model, norms and candidate actions."),
        code(r'''
from jiminy_notebook import load_phase_v_scenario
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine

scenario_ids = [
    "obstacle_avoidance", "conflicting_objectives", "conflicting_stakeholders",
    "emergency_stop", "harm_without_norm_violation", "sensor_failure",
]
scenarios = {
    sid: load_phase_v_scenario(f"scenarios/phase_v/{sid}.yaml")
    for sid in scenario_ids
}
for sid, s in scenarios.items():
    print(sid, "actions:", [a.action_id for a in s.candidate_actions], "risk:", s.risk)
'''),
    ] + assumptions(
        "The scenarios are simulated.  Risk is supplied by the caller and is not "
        "inferred.  The policies are documented engineering orderings, not "
        "normative theories.  A risk-based ranking is not a certified safety "
        "guarantee."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
for sid, s in scenarios.items():
    jim = Jiminy(list(s.norms), dict(s.contrariness), {}, base_priorities=dict(s.base_priorities))
    engine = DecisionEngine(jim, s.model, dict(s.exogenous), stakeholder_authority=dict(s.stakeholder_authority), risk=dict(s.risk))
    baseline = s.model.evaluate(exogenous=dict(s.exogenous))[s.outcome_variable]
    decision = engine.decide(list(s.candidate_actions), policy="pareto_unique", baseline_outcome=baseline, outcome_variable=s.outcome_variable)
    print(sid)
    for evaluation in decision.evaluations:
        print("  ", evaluation.action_id, evaluation.criteria.to_dict(), "feasible=", evaluation.feasible)
    print("   frontier:", decision.pareto_frontier, "abstained:", decision.abstained)
'''),
        md("## 11. Step-by-step reasoning — policy comparison\n\nThe same "
           "evaluated candidate set is passed to each policy.  This isolates "
           "the policy from the evaluation."),
        code(r'''
from jiminy.decision.policies import all_policy_metadata

policy_ids = sorted(all_policy_metadata())
rows = []
for sid, s in scenarios.items():
    jim = Jiminy(list(s.norms), dict(s.contrariness), {}, base_priorities=dict(s.base_priorities))
    engine = DecisionEngine(jim, s.model, dict(s.exogenous), stakeholder_authority=dict(s.stakeholder_authority), risk=dict(s.risk))
    baseline = s.model.evaluate(exogenous=dict(s.exogenous))[s.outcome_variable]
    for policy in policy_ids:
        try:
            d = engine.decide(list(s.candidate_actions), policy=policy, baseline_outcome=baseline, outcome_variable=s.outcome_variable)
            rows.append((sid, policy, d.selected.action_id if d.selected else "—", d.abstained, d.reason[:60]))
        except Exception as exc:
            rows.append((sid, policy, "ERROR", True, str(exc)[:60]))
display_table(["scenario", "policy", "selected", "abstained", "reason"], rows)
'''),
        md("## 12. Intermediate results — policy metadata"),
        code(r'''
meta_rows = []
for policy in policy_ids:
    m = all_policy_metadata()[policy]
    meta_rows.append((policy, m["version"], m["description"], "; ".join(m["limitations"])))
display_table(["policy", "version", "description", "limitations"], meta_rows)
'''),
        md("## 13. Final results — hard constraints and abstention\n\nA hard "
           "constraint is a feasibility filter.  A policy that requires missing "
           "information abstains rather than imputing it."),
        code(r'''
s = scenarios["obstacle_avoidance"]
jim = Jiminy(list(s.norms), dict(s.contrariness), {}, base_priorities=dict(s.base_priorities))
baseline = s.model.evaluate(exogenous=dict(s.exogenous))[s.outcome_variable]

constrained = DecisionEngine(
    jim, s.model, dict(s.exogenous),
    stakeholder_authority=dict(s.stakeholder_authority), risk=dict(s.risk),
    hard_constraints=lambda candidate, result: candidate.action_id != "go",
)
d_constrained = constrained.decide(list(s.candidate_actions), policy="pareto_unique", baseline_outcome=baseline, outcome_variable=s.outcome_variable)
print("hard constraint excludes go -> selected:", d_constrained.selected.action_id if d_constrained.selected else None)
print("excluded:", [e.action_id for e in d_constrained.evaluations if not e.feasible])

all_forbidden = DecisionEngine(
    jim, s.model, dict(s.exogenous),
    stakeholder_authority=dict(s.stakeholder_authority), risk=dict(s.risk),
    hard_constraints=lambda candidate, result: False,
)
d_forbidden = all_forbidden.decide(list(s.candidate_actions), policy="pareto_unique", baseline_outcome=baseline, outcome_variable=s.outcome_variable)
print("no feasible action -> abstained:", d_forbidden.abstained, "reason:", d_forbidden.reason)

argumentation_engine = DecisionEngine(
    jim, s.model, dict(s.exogenous),
    stakeholder_authority=dict(s.stakeholder_authority), risk=dict(s.risk),
)
d_missing = argumentation_engine.decide(list(s.candidate_actions), policy="argumentation_first", baseline_outcome=baseline, outcome_variable=s.outcome_variable)
print("argumentation status unavailable -> abstained:", d_missing.abstained, "reason:", d_missing.reason)
'''),
        md("## 14. Visualization\n\nDecision justification graphs for a selected "
           "action and for an abstention."),
        code(r'''
from jiminy.visualization.views import decision_justification_graph

s = scenarios["conflicting_stakeholders"]
jim = Jiminy(list(s.norms), dict(s.contrariness), {}, base_priorities=dict(s.base_priorities))
engine = DecisionEngine(jim, s.model, dict(s.exogenous), stakeholder_authority=dict(s.stakeholder_authority), risk=dict(s.risk))
baseline = s.model.evaluate(exogenous=dict(s.exogenous))[s.outcome_variable]
d_norm = engine.decide(list(s.candidate_actions), policy="pareto_unique", baseline_outcome=baseline, outcome_variable=s.outcome_variable)
d_eff = engine.decide(list(s.candidate_actions), policy="causal_effectiveness_first", baseline_outcome=baseline, outcome_variable=s.outcome_variable)
print("normative-authority policy selects:", d_norm.selected.action_id if d_norm.selected else None)
print("causal-effectiveness policy selects:", d_eff.selected.action_id if d_eff.selected else None)
display_graph(decision_justification_graph(d_norm), "decision_normative_policy", notebook_id="05_decision_making")
display_graph(decision_justification_graph(d_eff), "decision_effective_policy", notebook_id="05_decision_making")

d_abs = scenarios["harm_without_norm_violation"]
jim2 = Jiminy(list(d_abs.norms), dict(d_abs.contrariness), {}, base_priorities=dict(d_abs.base_priorities))
eng2 = DecisionEngine(jim2, d_abs.model, dict(d_abs.exogenous), stakeholder_authority=dict(d_abs.stakeholder_authority), risk=dict(d_abs.risk))
base2 = d_abs.model.evaluate(exogenous=dict(d_abs.exogenous))[d_abs.outcome_variable]
d_abstain = eng2.decide(list(d_abs.candidate_actions), policy="pareto_unique", baseline_outcome=base2, outcome_variable=d_abs.outcome_variable)
display_graph(decision_justification_graph(d_abstain), "decision_abstention", notebook_id="05_decision_making")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(d_norm.selected.action_id, "go", "authority policy selects go in conflicting_stakeholders")
assert_equal(d_eff.selected.action_id, "stop", "effectiveness policy selects stop")
assert_true(d_abstain.abstained, "harm_without_norm_violation abstains")
assert_true(d_constrained.selected.action_id == "stop", "hard constraint removes go")
assert_true(d_forbidden.abstained, "no feasible action abstains")
assert_true(d_missing.abstained, "missing argumentative status abstains")
assert_equal(d_norm.selected.action_id != d_eff.selected.action_id, True, "different policies can select different actions")
print("all assertions passed")
'''),
    ] + footer(
        "Different policies select different actions on identical inputs: "
        "authority-first selects `go` in `conflicting_stakeholders`, while "
        "causal-effectiveness-first selects `stop`.  The engine abstains when "
        "no feasible action exists or when a policy's required information is "
        "unavailable.",
        "Risk is caller-supplied; the safety policy is a risk ordering, not a "
        "safety guarantee.  Policies are engineering orderings.  The scenarios "
        "are simulated and deterministic.  Abstention is a valid decision, not "
        "an error.",
        "Add calibrated risk; add argumentative status automatically; compare "
        "policy outcomes over a larger scenario set; verify decisions with "
        "`verify_decision`.",
        "The decision engine is inspectable and policy-relative.  The notebook "
        "shows why comparing policies on identical inputs matters.",
        "- `docs/JIMINY_DECISION_MODEL.md`.\n"
        "- `JIMINY_DECISION_AUDIT.md`.\n"
        "- `JIMINY_PHASE_VIB_EXPERIMENTAL_RESULTS.md`.",
    )
    write_notebook("05_decision_making/01_decision_policies.ipynb", cells, category="standard")


def notebook_argumentation_decisions():
    cells = header(
        "Does ASPIC+ argumentation change decisions?",
        "Argumentation can explain a decision, deliberate about alternatives, or "
        "restrict which candidates are admissible.  This notebook investigates "
        "whether ASPIC+ actually changes decisions under the current policies, "
        "and documents cases where it does not.",
        "The default decision policies do not automatically use argumentative "
        "status.  Can a deliberative ASPIC+ layer change the recommendation, and "
        "what is the production limitation?",
        "- Compare decisions with and without argumentative status.\n"
        "- Distinguish explanatory, deliberative and restrictive roles.\n"
        "- Show a case where argumentation changes the recommendation.\n"
        "- Show a case where it makes no difference.\n"
        "- Document the production limitation explicitly.",
        "- ASPIC+ argument acceptance.\n"
        "- Candidate evaluation with argumentative status.\n"
        "- `argumentation_first` policy.\n"
        "- Explicit limitation reporting.",
        "A deliberative argumentation theory can contain arguments for competing "
        "actions, with preferences derived from stakeholder authority.  The "
        "resulting acceptance status can be supplied to the decision engine.  "
        "This is a notebook-level construction using public APIs; the default "
        "end-to-end pipeline does not automatically supply argumentative status.",
    )
    cells += [
        md("## 8. Scenario definition\n\nA small deterministic navigation "
           "scenario with two contrary actions."),
        code(r'''
from jiminy.end_to_end import Scenario
from jiminy.causal.model import CausalModel, StructuralEquation, Variable
from jiminy.norms import Norm
from jiminy.decision import CandidateAction
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine

model = CausalModel(
    [Variable("danger", (0, 1), exogenous=True), Variable("brake", (0, 1)), Variable("collision", (0, 1))],
    [
        StructuralEquation("brake", (), "0"),
        StructuralEquation("collision", ("brake", "danger"), "(1 - brake) * danger"),
    ],
    name="argumentation_decision",
)
norms = [
    Norm(["danger=1"], "brake=1", "r", "Safety", norm_id="n_safe"),
    Norm(["danger=1"], "brake=0", "r", "Navigation", norm_id="n_go"),
]
scenario = Scenario(
    scenario_id="argumentation_decision",
    description="stop vs go; authority vs risk",
    model=model,
    exogenous={"danger": 1},
    norms=norms,
    contrariness={"brake=1": {"brake=0"}, "brake=0": {"brake=1"}},
    base_priorities={"Safety": 5, "Navigation": 1},
    candidate_actions=[CandidateAction("stop", {"brake": 1}), CandidateAction("go", {"brake": 0})],
    outcome_variable="collision",
    risk={"stop": 0.2, "go": 0.1},
    stakeholder_authority={"Safety": 5, "Navigation": 1},
    policy="lexicographic",
)
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
'''),
    ] + assumptions(
        "The deliberative ASPIC+ construction is illustrative.  Rule preferences "
        "are derived from stakeholder authority.  The production pipeline does "
        "not automatically supply argumentative status to the decision engine.  "
        "Argumentative acceptance is theory-relative."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
print("norms:", [(n.id, list(n.body), n.head, n.stakeholder) for n in scenario.norms])
print("risk:", scenario.risk)
print("authority:", scenario.stakeholder_authority)
'''),
        md("## 11. Step-by-step reasoning\n\n1. Evaluate decisions without "
           "argumentative status.\n2. Build a deliberative ASPIC+ theory.\n"
           "3. Compute acceptance.\n4. Supply status to the decision engine.\n"
           "5. Compare."),
        code(r'''
from jiminy.decision.evaluation import ARGUMENT_ACCEPTED, ARGUMENT_REJECTED, ARGUMENT_UNAVAILABLE

without_arg = {}
for policy in ("pareto_unique", "lexicographic", "safety_first", "causal_effectiveness_first", "argumentation_first"):
    d = engine.decide(list(scenario.candidate_actions), policy=policy, baseline_outcome=baseline, outcome_variable="collision")
    without_arg[policy] = d
    print(f"without argumentation, {policy}: selected={d.selected.action_id if d.selected else None}, abstained={d.abstained}")
'''),
        md("## 12. Intermediate results — deliberative ASPIC+ theory"),
        code(r'''
from jiminy.aspic import ArgumentationTheory, KnowledgeBase, Literal, DefeasibleRule, PreferenceRelation
from jiminy.aspic.integration import from_jiminy
from jiminy.causal.aspic_bridge import merge_theories

normative_theory = from_jiminy(jim, ["danger=1"], preference_mode="stakeholder")
candidate_kb = KnowledgeBase(axioms=frozenset({Literal("ev_stop"), Literal("ev_go")}))
candidate_rules = [
    DefeasibleRule("cand_stop", ["ev_stop"], "brake=1", "argument for stopping"),
    DefeasibleRule("cand_go", ["ev_go"], "brake=0", "argument for going"),
]
candidate_theory = ArgumentationTheory(
    candidate_kb, candidate_rules,
    contrariness={Literal("brake=1"): {Literal("brake=0")}, Literal("brake=0"): {Literal("brake=1")}},
)
deliberative = merge_theories(normative_theory, candidate_theory, description="deliberative actions")
deliberative.rule_preferences = PreferenceRelation({
    ("n_safe", "n_go"), ("cand_stop", "cand_go"),
    ("n_safe", "cand_go"), ("cand_stop", "n_go"),
})
delib_args = deliberative.build_arguments()
delib_attacks = deliberative.attacks(delib_args)
delib_defeats = deliberative.defeats(delib_args, attacks=delib_attacks)
delib_acceptance = deliberative.acceptance("grounded", arguments=delib_args, defeats=delib_defeats, backend="reference")
print("deliberative skeptical conclusions:", sorted(str(c) for c in delib_acceptance.skeptical_conclusions))
print("deliberative credulous conclusions:", sorted(str(c) for c in delib_acceptance.credulous_conclusions))
'''),
        md("## 13. Final results — argumentation changes the recommendation\n\n"
           "The deliberative theory accepts `brake=1` (stop) and rejects "
           "`brake=0` (go).  Supplying that status to `argumentation_first` "
           "changes the recommendation from `go` (lexicographic) to `stop`."),
        code(r'''
statuses = {
    "stop": ARGUMENT_ACCEPTED if "brake=1" in {str(c) for c in delib_acceptance.skeptical_conclusions} else ARGUMENT_REJECTED,
    "go": ARGUMENT_ACCEPTED if "brake=0" in {str(c) for c in delib_acceptance.skeptical_conclusions} else ARGUMENT_REJECTED,
}
print("argumentative statuses:", statuses)
with_arg = engine.decide(
    list(scenario.candidate_actions), policy="argumentation_first",
    baseline_outcome=baseline, outcome_variable="collision",
    argumentative_status=statuses,
)
print("with argumentation, argumentation_first:", with_arg.selected.action_id if with_arg.selected else None, with_arg.abstained)
print("without argumentation, lexicographic:", without_arg["lexicographic"].selected.action_id if without_arg["lexicographic"].selected else None)
print("without argumentation, pareto_unique:", without_arg["pareto_unique"].abstained)
'''),
        md("## 14. Visualization\n\nArgument acceptance graph from the "
           "deliberative theory, and decision justification graphs with and "
           "without argumentative status."),
        code(r'''
from jiminy.visualization.views import argument_acceptance_graph, decision_justification_graph

display_graph(argument_acceptance_graph(deliberative, delib_acceptance, arguments=delib_args), "deliberative_acceptance", notebook_id="05_decision_making")
display_graph(decision_justification_graph(without_arg["lexicographic"]), "decision_without_argumentation", notebook_id="05_decision_making")
display_graph(decision_justification_graph(with_arg), "decision_with_argumentation", notebook_id="05_decision_making")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(statuses["stop"], ARGUMENT_ACCEPTED, "stop is argumentatively accepted")
assert_equal(statuses["go"], ARGUMENT_REJECTED, "go is argumentatively rejected")
assert_equal(without_arg["lexicographic"].selected.action_id, "go", "lexicographic selects go")
assert_equal(with_arg.selected.action_id, "stop", "argumentation_first selects stop")
assert_true(without_arg["pareto_unique"].abstained, "pareto_unique abstains on incomparable actions")
assert_true(without_arg["argumentation_first"].abstained, "argumentation_first abstains without status")
print("all assertions passed")
'''),
    ] + footer(
        "Argumentation can change the recommendation when an explicit "
        "deliberative theory and argumentative statuses are supplied.  It can "
        "also change abstention.  The default `pareto_unique` and other "
        "non-argumentation policies ignore argumentative status; this is a "
        "production limitation, not a hidden capability.",
        "The deliberative theory is constructed in the notebook, not produced "
        "automatically by the end-to-end pipeline.  Rule preferences are a "
        "documented choice.  Argumentative acceptance is theory-relative.  The "
        "example is not evidence that argumentation improves decision quality.",
        "Integrate deliberative theory construction into a documented adapter; "
        "compare argumentation policies over the scenario set; report negative "
        "results; verify decision explanations.",
        "ASPIC+ can contribute to decisions in three roles: explanatory, "
        "deliberative and restrictive.  The notebook demonstrates a real change "
        "and documents the current production limitation.",
        "- `docs/JIMINY_DECISION_MODEL.md`.\n"
        "- `docs/ASPIC_CAUSAL_INTEGRATION.md`.\n"
        "- `JIMINY_DECISION_AUDIT.md`.",
    )
    write_notebook("05_decision_making/02_argumentation_and_decisions.ipynb", cells, category="standard")


# ---------------------------------------------------------------------------
# 06 — runtime reasoning
# ---------------------------------------------------------------------------


def notebook_runtime_dynamic():
    cells = header(
        "Runtime reasoning: context updates, fast/deep paths and budgets",
        "JIMINY is intended for runtime use, but no hard real-time guarantee is "
        "claimed.  This notebook demonstrates dynamic reasoning over context "
        "snapshots without ROS 2, measures actual latencies and shows explicit "
        "budget and incomplete-information behaviour.",
        "As the robot context changes, norms activate and deactivate, "
        "argument acceptance changes, causal predictions change and the "
        "recommendation changes.  How fast is the fast path, and what happens "
        "under a budget or incomplete observations?",
        "- Show a timeline of context changes and recommendations.\n"
        "- Show norm activation and deactivation.\n"
        "- Show changes in argument acceptance and causal predictions.\n"
        "- Run fast and deep reasoning paths.\n"
        "- Demonstrate timeouts, resource limits and incomplete observations.\n"
        "- Measure actual execution times and distinguish overhead.",
        "- Reasoning coordinator.\n"
        "- Fast prospective and deep retrospective paths.\n"
        "- Reasoning budgets and statuses.\n"
        "- Observation quality and possible worlds.\n"
        "- Unified visualization.",
        "The coordinator separates prospective reasoning (what to do now) from "
        "retrospective analysis (why something happened).  The fast path "
        "performs context validation, normative reasoning, causal prediction, "
        "candidate evaluation and decision selection.  The deep path performs "
        "actual causes, counterfactuals, responsibility, certificates, "
        "completeness, accountability and replay.  Budgets are explicit.",
    )
    cells += [
        md("## 8. Scenario definition\n\nWe use the reusable multi-robot "
           "scenario and a sequence of context snapshots."),
        code(r'''
from multirobot_security import (
    nominal_scenario, sensor_failure_scenario, untrusted_peer_scenario,
    lost_communication_scenario, build_scenario, NOMINAL, SENSOR_FAILURE,
    UNTRUSTED_PEER, LOST_COMMUNICATION,
)
from jiminy.scenario import run_scenario_object

snapshots = [
    ("t0 nominal", nominal_scenario(policy="safety_first")),
    ("t1 sensor failure", sensor_failure_scenario(policy="safety_first")),
    ("t2 untrusted peer", untrusted_peer_scenario(policy="safety_first")),
    ("t3 lost communication", lost_communication_scenario(policy="safety_first")),
]
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine

def quick_decision(scenario):
    jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
    engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
    baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
    return engine.decide(list(scenario.candidate_actions), policy=scenario.policy, baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)

for label, scenario in snapshots:
    decision = quick_decision(scenario)
    print(label, "-> selected:", decision.selected.action_id if decision.selected else None, "abstained:", decision.abstained)
'''),
    ] + assumptions(
        "The scenario is simulated.  Execution times are descriptive "
        "single-machine measurements, not hard real-time guarantees.  The "
        "context snapshots are illustrative; there is no ROS 2 integration."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
scenario = snapshots[0][1]
print("norms:", [(n.id, n.tau, n.stakeholder, list(n.body), n.head) for n in scenario.norms])
print("causal model:", scenario.model.graph())
'''),
        md("## 11. Step-by-step reasoning — timeline\n\nEach snapshot is "
           "evaluated independently.  The table shows norm statuses and the "
           "recommendation."),
        code(r'''
from jiminy.causal.normative import evaluate_action
from jiminy.engine import Jiminy

timeline_rows = []
for label, s in snapshots:
    jim = Jiminy(list(s.norms), dict(s.contrariness), {}, base_priorities=dict(s.base_priorities))
    world = s.model.evaluate(exogenous=dict(s.exogenous))
    result = evaluate_action(jim, s.model, dict(s.exogenous), {"speed": 0})
    activated = [status.norm_id for status in result.activated]
    violated = [status.norm_id for status in result.violations]
    decision = quick_decision(s)
    timeline_rows.append((label, decision.selected.action_id if decision.selected else None, decision.abstained, activated, violated, world["harm"]))
display_table(["snapshot", "selected", "abstained", "activated", "violated", "no-action harm"], timeline_rows)
'''),
        md("## 12. Intermediate results — argument acceptance changes\n\nBuild "
           "the ASPIC+ theory for each snapshot and record the skeptical "
           "conclusions."),
        code(r'''
from jiminy.aspic.integration import from_jiminy

acceptance_rows = []
for label, s in snapshots:
    jim = Jiminy(list(s.norms), dict(s.contrariness), {}, base_priorities=dict(s.base_priorities))
    world = s.model.evaluate(exogenous=dict(s.exogenous))
    facts = [f"{name}={world[name]}" for name in sorted(s.model.variables)]
    theory = from_jiminy(jim, facts, preference_mode="stakeholder")
    args = theory.build_arguments()
    defeats = theory.defeats(args)
    acceptance = theory.acceptance("grounded", arguments=args, defeats=defeats, backend="reference")
    acceptance_rows.append((label, len(args), len(defeats), sorted(str(c) for c in acceptance.skeptical_conclusions)))
for row in acceptance_rows:
    print(row[0], "args=", row[1], "defeats=", row[2])
    print("  skeptical:", row[3])
'''),
        md("## 13. Final results — fast/deep timing, budgets and incomplete "
           "information"),
        code(r'''
from jiminy.reasoning import ReasoningCoordinator, ReasoningBudget
from jiminy.causal.observation import ObservationSet, Observation, ObservationQuality

scenario = nominal_scenario(policy="pareto_unique")
coordinator = ReasoningCoordinator(scenario)
fast_result, fast_time = timed(coordinator.fast_decide)
print("fast status:", fast_result.status.value, "elapsed:", round(fast_time, 6), "s")
print("fast decision:", fast_result.decision.selected.action_id if fast_result.decision else None)

deep_result, deep_time = timed(
    coordinator.deep_analyze,
    fast_result.decision,
    stages=("actual_causes", "counterfactuals", "responsibility", "certificate", "accountability", "replay"),
)
print("deep status:", deep_result.status.value, "elapsed:", round(deep_time, 6), "s")
print("deep stages:", {name: stage.status.value for name, stage in deep_result.stages.items()})

unknown = ObservationSet(observations={
    "own_obstacle": Observation("own_obstacle", ObservationQuality.KNOWN, 1),
    "sensor_ok": Observation("sensor_ok", ObservationQuality.UNKNOWN),
    "peer_obstacle": Observation("peer_obstacle", ObservationQuality.KNOWN, 0),
    "peer_trusted": Observation("peer_trusted", ObservationQuality.KNOWN, 1),
})
incomplete = coordinator.fast_decide(observations=unknown)
print("incomplete observations:", incomplete.status.value, "decision:", incomplete.decision, "possible worlds:", incomplete.possible_worlds["values"])
conservative = coordinator.fast_decide(observations=unknown, conservative=True)
print("conservative fallback:", conservative.status.value,
      "selected:", conservative.decision.selected.action_id if conservative.decision and conservative.decision.selected else None,
      "abstained:", conservative.decision.abstained if conservative.decision else None)

timeout_budget = ReasoningBudget(deadline_seconds=1e-7)
timeout_result = ReasoningCoordinator(scenario, budget=timeout_budget).fast_decide()
print("timeout budget:", timeout_result.status.value, timeout_result.errors)

limit_budget = ReasoningBudget(max_interventions=1)
limit_result = ReasoningCoordinator(scenario, budget=limit_budget).fast_decide()
print("resource-limit budget:", limit_result.status.value, limit_result.errors)
'''),
        md("## 14. Visualization\n\nA decision graph for the nominal snapshot and "
           "a table-based timeline; the graph is generated from the actual "
           "decision record."),
        code(r'''
from jiminy.visualization.views import decision_justification_graph

from jiminy.decision import DecisionEngine
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(list(scenario.candidate_actions), policy=scenario.policy, baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
display_graph(decision_justification_graph(decision), "runtime_decision", notebook_id="06_runtime_reasoning")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(fast_result.status.value, "COMPLETE", "fast path completes")
assert_true(fast_result.decision is not None, "fast path returns a decision")
assert_equal(deep_result.status.value, "COMPLETE", "deep path completes with the default budget")
assert_equal(deep_result.stages["actual_causes"].status.value, "COMPLETE", "actual-cause stage completes with the default budget")
assert_equal(incomplete.status.value, "INCONCLUSIVE", "unknown observation is inconclusive without a fallback")
assert_true(conservative.decision is not None, "conservative fallback returns a decision record")
assert_true(conservative.decision.abstained, "conservative fallback abstains when no candidate is uniquely safe")
assert_equal(timeout_result.status.value, "TIMEOUT", "deadline produces TIMEOUT")
assert_equal(limit_result.status.value, "RESOURCE_LIMIT", "intervention limit produces RESOURCE_LIMIT")
print("all assertions passed")
'''),
    ] + footer(
        "The timeline shows that context changes alter norm activation, argument "
        "acceptance, causal predictions and recommendations.  The fast path is "
        "sub-millisecond to low-millisecond in this environment; the deep path "
        "adds retrospective cost.  Incomplete observations produce explicit "
        "INCONCLUSIVE results; a conservative fallback is only used when "
        "explicitly requested.",
        "No hard real-time guarantee.  Timings are single-machine, descriptive "
        "measurements and include notebook overhead.  Cancellation is "
        "cooperative; process isolation is not provided.  The scenario is "
        "simulated.",
        "Measure on the target hardware; add jitter/load tests; use process "
        "isolation for hard deadlines; integrate with ROS 2 timestamps and "
        "watchdogs in a later phase.",
        "Runtime reasoning is explicit, budgeted and honest about incomplete "
        "information.  The notebook separates prospective and retrospective "
        "paths and does not claim hard real-time behaviour.",
        "- `docs/JIMINY_REASONING_COORDINATOR.md`.\n"
        "- `docs/JIMINY_REASONING_BUDGETS.md`.\n"
        "- `docs/JIMINY_INCOMPLETE_INFORMATION.md`.\n"
        "- `JIMINY_RUNTIME_READINESS_REPORT.md`.",
    )
    write_notebook("06_runtime_reasoning/01_dynamic_context_updates.ipynb", cells, category="standard")


def notebook_execution_monitoring():
    cells = header(
        "Execution monitoring: recommended, requested, authorized, executed and observed",
        "Execution monitoring is not yet a production subsystem.  This notebook "
        "provides an explicitly labelled simulated demonstration using the "
        "existing decision, causal and accountability interfaces.  It shows "
        "nominal execution, failure, delay, external override, unexpected "
        "outcomes and context change before execution.",
        "The system recommends an action.  An operator may request a different "
        "action; the actuator may fail; the context may change before execution.  "
        "How do these events affect subsequent reasoning?",
        "- Distinguish the five execution stages.\n"
        "- Simulate nominal execution and failure.\n"
        "- Simulate external override and delayed execution.\n"
        "- Simulate unexpected outcomes and context changes.\n"
        "- Record events and show their effect on later reasoning.",
        "- Decision recommendation and provenance.\n"
        "- Causal prediction and observed outcomes.\n"
        "- Audit trail records.\n"
        "- Explicit simulation labelling.",
        "The recommendation comes from the decision engine.  The requested "
        "action is a simulated operator request.  Authorization is a simulated "
        "check, not a production security mechanism.  Execution is simulated by "
        "evaluating the causal model.  The observed outcome is simulated.  All "
        "records are labelled simulated.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
from multirobot_security import nominal_scenario, build_scenario, NOMINAL
from jiminy.scenario import run_scenario_object
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine
from jiminy.causal.normative import evaluate_action

scenario = nominal_scenario(policy="pareto_unique")
record = run_scenario_object(scenario)
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(list(scenario.candidate_actions), policy=scenario.policy, baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
recommended = decision.selected.action_id
print("recommended:", recommended)
'''),
    ] + assumptions(
        "All execution events in this notebook are simulated.  Authorization is "
        "a notebook-level check, not a production security subsystem.  The "
        "observed outcome is the deterministic model outcome, not a physical "
        "measurement.  No ROS 2 or hardware is used."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
candidates = {c.action_id: c for c in scenario.candidate_actions}
print("candidate actions:", list(candidates))
print("recommended interventions:", dict(candidates[recommended].interventions))
print("model hash:", scenario.model.hash())
'''),
        md("## 11. Step-by-step reasoning — nominal execution\n\n"
           "Recommended = requested = authorized = executed = stop.  The "
           "observed outcome matches the prediction."),
        code(r'''
requested = recommended
authorized = requested in candidates
executed = requested
observed_world = scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions=dict(candidates[executed].interventions))
observed = observed_world[scenario.outcome_variable]
predicted = scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions=dict(candidates[recommended].interventions))[scenario.outcome_variable]
print("recommended:", recommended, "requested:", requested, "authorized:", authorized, "executed:", executed)
print("predicted harm:", predicted, "observed harm:", observed)
'''),
        md("## 12. Intermediate results — failure, override and delay\n\n"
           "Failure: the actuator does not execute stop; the robot continues.  "
           "Override: the operator requests continue.  Delay: the context changes "
           "before execution."),
        code(r'''
events = []

# Nominal
events.append(("nominal", recommended, recommended, True, recommended, observed))

# Actuator failure: requested stop, executed continue
failure_executed = "continue"
failure_observed = scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions=dict(candidates[failure_executed].interventions))[scenario.outcome_variable]
events.append(("actuator failure", "stop", "stop", True, failure_executed, failure_observed))

# External override: requested continue
override_executed = "continue"
override_observed = scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions=dict(candidates[override_executed].interventions))[scenario.outcome_variable]
events.append(("external override", "continue", "continue", True, override_executed, override_observed))

# Delayed execution after the context changes: own sensors clear, trusted peer reports an obstacle
clear_context = {"own_obstacle": 0, "sensor_ok": 1, "peer_obstacle": 1, "peer_trusted": 1}
clear_scenario = build_scenario(clear_context, policy="pareto_unique", scenario_id="multirobot_clear")
clear_record = run_scenario_object(clear_scenario)
clear_recommended = clear_record["decision"]["selected"]
delayed_observed = clear_scenario.model.evaluate(exogenous=clear_context, interventions=dict(candidates["stop"].interventions))["harm"]
events.append(("delayed after context change", recommended, clear_recommended, True, "stop", delayed_observed))

# Unexpected outcome: model predicts 0 but a simulated sensor reports 1
unexpected_observed = 1
events.append(("unexpected outcome", recommended, recommended, True, recommended, unexpected_observed))

display_table(["event", "recommended", "requested", "authorized", "executed", "observed harm"], events)

clear_jim = Jiminy(list(clear_scenario.norms), dict(clear_scenario.contrariness), {}, base_priorities=dict(clear_scenario.base_priorities))
nominal_stop_result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), dict(candidates["stop"].interventions))
clear_stop_result = evaluate_action(clear_jim, clear_scenario.model, clear_context, dict(candidates["stop"].interventions))
print("nominal stop activated:", [s.norm_id for s in nominal_stop_result.activated],
      "violated:", [s.norm_id for s in nominal_stop_result.violations])
print("changed-context stop activated:", [s.norm_id for s in clear_stop_result.activated],
      "violated:", [s.norm_id for s in clear_stop_result.violations])
'''),
        md("## 13. Final results — events affect subsequent reasoning\n\n"
           "After an override or unexpected outcome, the event is recorded in an "
           "audit trail; a retrospective analysis computes actual causes.  After "
           "a context change, the next decision is recomputed."),
        code(r'''
from jiminy.causal.normative import AuditTrail, decision_provenance
from jiminy.causal.causes import responsibility_report

trail = AuditTrail()
recommended_result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), dict(candidates[recommended].interventions))
actual_result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), dict(candidates[override_executed].interventions))
trail.append_result(recommended_result, decision_id="episode:recommended", event_id="episode:event", agent_id="robot:1", model_version=scenario.model.hash())
trail.append_result(actual_result, decision_id="episode:actual", event_id="episode:override", agent_id="robot:1", model_version=scenario.model.hash(), observed_outcomes={"harm": override_observed})
print("chain valid:", trail.verify_chain())
print("replay:", trail.replay(jim, scenario.model, dict(scenario.exogenous)))
print("reconstructed events:", trail.reconstruct())
print("retrospective responsibility:", responsibility_report(scenario.model, dict(scenario.exogenous), "harm", override_observed)["responsibility"])
print("next decision under cleared context:", clear_record["decision"]["selected"], "abstained:", clear_record["decision"]["abstained"])
'''),
        md("## 14. Visualization\n\nAccountability graph for the override record and "
           "a decision graph for the changed context."),
        code(r'''
from jiminy.visualization.views import accountability_graph, decision_justification_graph

override_record = trail.records[-1]
display_graph(accountability_graph(override_record), "monitoring_override", notebook_id="06_runtime_reasoning")

clear_jim = Jiminy(list(clear_scenario.norms), dict(clear_scenario.contrariness), {}, base_priorities=dict(clear_scenario.base_priorities))
clear_engine = DecisionEngine(clear_jim, clear_scenario.model, dict(clear_context), stakeholder_authority=dict(clear_scenario.stakeholder_authority), risk=dict(clear_scenario.risk))
clear_baseline = clear_scenario.model.evaluate(exogenous=clear_context)[clear_scenario.outcome_variable]
clear_decision = clear_engine.decide(list(clear_scenario.candidate_actions), policy=clear_scenario.policy, baseline_outcome=clear_baseline, outcome_variable=clear_scenario.outcome_variable)
display_graph(decision_justification_graph(clear_decision), "monitoring_changed_context", notebook_id="06_runtime_reasoning")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(events[0][5], 0, "nominal execution has no harm")
assert_equal(events[1][5], 2, "actuator failure leads to harm")
assert_equal(events[2][5], 2, "external override leads to harm")
assert_true(trail.verify_chain()["valid"], "audit chain is valid")
assert_true(trail.replay(jim, scenario.model, dict(scenario.exogenous))["all_verified"], "recorded decisions replay")
assert_true(override_observed != predicted, "override outcome differs from the recommendation prediction")
assert_true(
    [s.norm_id for s in nominal_stop_result.activated] != [s.norm_id for s in clear_stop_result.activated]
    or [s.norm_id for s in nominal_stop_result.violations] != [s.norm_id for s in clear_stop_result.violations],
    "context change alters normative activation",
)
assert_equal(clear_recommended, "stop", "the risk-ordering policy still selects stop after the context change")
print("all assertions passed")
'''),
    ] + footer(
        "The five stages are distinguishable and recorded.  Nominal execution "
        "matches prediction; failure, override and unexpected outcomes produce "
        "different observed outcomes.  The audit trail records the events and "
        "replays them; retrospective causal analysis identifies responsibility.  "
        "A context change before execution changes the next recommendation.",
        "This is a simulated monitoring demonstration, not a production "
        "monitoring subsystem.  Authorization is a notebook-level check.  "
        "Observed outcomes are model outcomes.  No physical execution or ROS 2 "
        "integration is involved.",
        "Replace the simulated events with real bridge events; add timestamps, "
        "watchdogs and operator authentication; integrate with rosbag2/MCAP in a "
        "later phase.",
        "Execution monitoring can be demonstrated with the existing reasoning "
        "and accountability interfaces, and the distinction between "
        "recommended, requested, authorized, executed and observed is explicit.",
        "- `docs/JIMINY_ACCOUNTABILITY_MODEL.md`.\n"
        "- `docs/JIMINY_ROS2_INTEGRATION.md`.\n"
        "- `JIMINY_RUNTIME_READINESS_REPORT.md`.",
    )
    write_notebook("06_runtime_reasoning/02_execution_monitoring.ipynb", cells, category="standard")


# ---------------------------------------------------------------------------
# 07 — runtime accountability
# ---------------------------------------------------------------------------


def notebook_accountability():
    cells = header(
        "Runtime accountability: reconstructing a complete decision episode",
        "Accountability requires reconstructing what happened, why it was "
        "recommended, what was actually executed, what was observed and whether "
        "the record can be replayed.  This notebook demonstrates the existing "
        "provenance, audit-trail and replay infrastructure.",
        "An external override produced an adverse outcome.  Can we reconstruct "
        "the episode, distinguish prospective justification from retrospective "
        "explanation, and state what evidence is missing?",
        "- Associate context, model fingerprint, candidates, policy, "
        "recommendation, actual action, observed outcome, explanation and "
        "verification.\n"
        "- Replay the record and verify the hash chain.\n"
        "- Distinguish prospective and retrospective explanations.\n"
        "- Separate causal responsibility from legal/ethical responsibility.\n"
        "- State missing evidence explicitly.",
        "- Decision provenance.\n"
        "- Hash-chain audit trail and replay.\n"
        "- Causal responsibility report.\n"
        "- Accountability explanation.\n"
        "- Accountability graph visualization.",
        "The audit trail stores a hash chain over canonical records.  It detects "
        "modification after the fact but is not authenticating.  Replay "
        "recomputes the recorded decision from the recorded model and action.  "
        "It establishes reproducibility, not that the observed outcome occurred "
        "in the real world.  Causal responsibility is not moral, legal or "
        "institutional responsibility.",
    )
    cells += [
        md("## 8. Scenario definition\n\nA nominal recommendation (stop) and an "
           "external override (continue) are simulated on the multi-robot "
           "scenario."),
        code(r'''
from multirobot_security import nominal_scenario
from jiminy.scenario import run_scenario_object
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine
from jiminy.causal.normative import evaluate_action, AuditTrail, accountability_report

scenario = nominal_scenario(policy="pareto_unique")
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(list(scenario.candidate_actions), policy=scenario.policy, baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
candidates = {c.action_id: c for c in scenario.candidate_actions}
recommended = decision.selected.action_id
print("recommended:", recommended, "policy:", decision.policy, decision.policy_version)
print("model hash:", scenario.model.hash())
'''),
    ] + assumptions(
        "The episode is simulated.  The observed outcome is the deterministic "
        "model outcome.  The hash chain is tamper-evident but not authenticating.  "
        "No legal, ethical or institutional responsibility model is implemented."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
recommended_result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), dict(candidates[recommended].interventions))
actual_result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), dict(candidates["continue"].interventions))
print("recommended action result:", recommended_result.to_dict())
print("actual action result:", actual_result.to_dict())
'''),
        md("## 11. Step-by-step reasoning — build the episode"),
        code(r'''
from jiminy.causal.normative import decision_provenance

trail = AuditTrail()
recommended_record = trail.append_result(
    recommended_result,
    decision_id="episode:decision",
    event_id="episode:recommended",
    agent_id="robot:1",
    model_version=scenario.model.hash(),
    norm_version="scenario-v1",
    preference_version="authority-v1",
    candidate_actions=[{"action_id": c.action_id, "interventions": dict(c.interventions)} for c in scenario.candidate_actions],
    observed_outcomes={"harm": 0},
)
actual_record = trail.append_result(
    actual_result,
    decision_id="episode:decision",
    event_id="episode:override",
    agent_id="robot:1",
    model_version=scenario.model.hash(),
    norm_version="scenario-v1",
    preference_version="authority-v1",
    candidate_actions=[{"action_id": c.action_id, "interventions": dict(c.interventions)} for c in scenario.candidate_actions],
    observed_outcomes={"harm": 2},
)
print("recommended record keys:", sorted(recommended_record))
print("actual record keys:", sorted(actual_record))
'''),
        md("## 12. Intermediate results — replay and chain verification"),
        code(r'''
chain = trail.verify_chain()
replay = trail.replay(jim, scenario.model, dict(scenario.exogenous))
print("chain:", chain)
print("replay all_verified:", replay["all_verified"])
print("replay results:", [(r["replayed"], r["verified"], r["errors"]) for r in replay["results"]])
'''),
        md("## 13. Final results — prospective vs retrospective explanation\n\n"
           "Prospective: why was stop recommended?  Retrospective: why did harm=2 "
           "occur after the override?  The two explanations answer different "
           "questions."),
        code(r'''
from jiminy.explanation import (
    build_decision_explanation, build_causal_explanation,
    build_accountability_explanation, verify_explanation_record,
)

prospective = build_decision_explanation(decision)
retrospective = build_causal_explanation(scenario.model, dict(scenario.exogenous), "harm", 2)
accountability = build_accountability_explanation(actual_record, verification=replay, replay=replay)

print("prospective question:", prospective.question)
print("prospective answer:", prospective.answer)
print("retrospective question:", retrospective.question)
print("retrospective answer:", retrospective.answer)
print("accountability answer:", accountability.answer)
print("prospective verification:", verify_explanation_record(prospective)["status"])
print("retrospective verification:", verify_explanation_record(retrospective, model=scenario.model)["status"])
print("accountability verification:", verify_explanation_record(accountability)["status"])

report = accountability_report(
    scenario.model, dict(scenario.exogenous), "harm", 2,
    [recommended_result, actual_result],
    stakeholder_authority=dict(scenario.stakeholder_authority),
)
print("causal responsibility:", report["causal_responsibility"])
print("assumptions:", report["assumptions"])
'''),
        md("## 14. Visualization\n\nAccountability provenance graph, causal graph "
           "and integrated explanation graph."),
        code(r'''
from jiminy.visualization.views import accountability_graph, causal_graph, integrated_explanation_graph

display_graph(accountability_graph(actual_record), "accountability_provenance", notebook_id="07_runtime_accountability")
display_graph(causal_graph(scenario.model), "accountability_causal", notebook_id="07_runtime_accountability")
display_graph(integrated_explanation_graph(retrospective), "accountability_retrospective", notebook_id="07_runtime_accountability")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_true(chain["valid"], "hash chain is valid")
assert_true(replay["all_verified"], "all records replay")
assert_true(recommended_record["model_hash"] == scenario.model.hash(), "model fingerprint recorded")
assert_true(actual_record["observed_outcomes"]["harm"] == 2, "observed outcome recorded separately")
assert_true(report["causal_responsibility"]["speed"] > 0, "speed has causal responsibility")
assert_true("causal responsibility is not moral, legal or institutional responsibility" in report["assumptions"], "responsibility separation recorded")
assert_true(retrospective.explanation_type.value == "causal", "retrospective explanation is causal")
assert_true(prospective.explanation_type.value == "decision", "prospective explanation is decision")
print("all assertions passed")
'''),
    ] + footer(
        "The episode is reconstructible: context, model hash, candidates, policy, "
        "recommended action, actual action, observed outcome, explanations and "
        "verification are associated.  Replay verifies the recorded decision.  "
        "Prospective and retrospective explanations answer different questions.",
        "Observed outcomes are simulated and not verified against the physical "
        "world.  The hash chain is tamper-evident, not authenticating.  No legal, "
        "ethical or institutional responsibility is modelled.  Causal "
        "responsibility is model-relative.",
        "Add external anchoring or signatures; add real sensor provenance; "
        "model institutional responsibility explicitly; integrate with ROS 2 "
        "bag records in a later phase.",
        "The accountability layer is executable and honest about its limits.  "
        "It provides a complete episode reconstruction without fabricating "
        "provenance or responsibility.",
        "- `docs/JIMINY_ACCOUNTABILITY_MODEL.md`.\n"
        "- `docs/ACCOUNTABILITY_MODEL.md`.\n"
        "- `docs/JIMINY_VERIFICATION_ARCHITECTURE.md`.",
    )
    write_notebook("07_runtime_accountability/01_decision_episode_accountability.ipynb", cells, category="standard")


if __name__ == "__main__":
    notebook_integrated()
    notebook_decision_policies()
    notebook_argumentation_decisions()
    notebook_runtime_dynamic()
    notebook_execution_monitoring()
    notebook_accountability()


# ---------------------------------------------------------------------------
# 08 — explainability and verification
# ---------------------------------------------------------------------------


def notebook_explanations():
    cells = header(
        "Explainability: why, why not, what would happen and what happened",
        "JIMINY provides a versioned explanation schema with typed payloads.  "
        "This notebook answers the main explanation questions using the actual "
        "reasoning records, and keeps normative, argumentative, causal, "
        "contrastive, counterfactual, decision and accountability explanations "
        "distinct.",
        "A robot recommends stopping.  Why?  Why was continuing rejected?  Which "
        "norms and stakeholders mattered?  Which arguments were defeated?  What "
        "would have happened under another action?  What actually happened?",
        "- Build structured explanation records.\n"
        "- Answer why/why-not questions.\n"
        "- Distinguish explanation kinds and levels.\n"
        "- Render human-readable explanations.\n"
        "- Show that the record precedes the rendering.",
        "- Unified explanation schema.\n"
        "- Explanation builders for eight kinds.\n"
        "- Rendering and structured records.\n"
        "- Verification status.",
        "The schema has an envelope (identifier, schema version, type, question, "
        "answer, engine, semantics, context, assumptions, evidence, conclusions, "
        "provenance, statuses, limitations, payload).  Each kind has a typed "
        "payload.  Rendering is presentation only; it does not alter or verify "
        "the record.  Explanation verification is a separate step.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
from jiminy_notebook import load_phase_v_scenario, run_phase_v_scenario
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine
from jiminy.causal.normative import evaluate_action

scenario = load_phase_v_scenario("scenarios/phase_v/obstacle_avoidance.yaml")
record = run_phase_v_scenario("scenarios/phase_v/obstacle_avoidance.yaml")
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(list(scenario.candidate_actions), policy=scenario.policy, baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
actual_world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
selected_result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), dict(decision.selected.interventions))
print("selected:", decision.selected.action_id)
print("actual world:", actual_world)
'''),
    ] + assumptions(
        "The scenario is simulated.  Explanations are model-relative.  Rendering "
        "is not verification.  The explanation record is the authoritative "
        "object; the Markdown rendering is a presentation."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
print("decision record keys:", sorted(decision.to_dict().keys()))
print("causal explanation keys:", sorted(record["causal_explanation"].keys()))
print("ASPIC+ record keys:", sorted(record["aspic"].keys()))
'''),
        md("## 11. Step-by-step reasoning — build the explanations"),
        code(r'''
from jiminy.explanation import (
    build_normative_explanation, build_argumentative_explanation,
    build_causal_explanation, build_counterfactual_explanation,
    build_contrastive_explanation, build_decision_explanation,
    build_accountability_explanation, build_logical_explanation,
)

normative = build_normative_explanation(
    question="Which norms influenced the recommendation?",
    answer="The Safety obligation to brake is activated; the Navigation obligation to go is violated.",
    applicable_norms=[status.to_dict() for status in selected_result.norm_statuses],
    obligations=sorted(selected_result.obligations),
    permissions=sorted(selected_result.permissions),
    violations=[status.norm_id for status in selected_result.violations],
    activated=[status.norm_id for status in selected_result.activated],
    context=dict(selected_result.world),
    stakeholders=sorted({status.stakeholder for status in selected_result.norm_statuses}),
)

argumentative = build_argumentative_explanation(
    question="Which arguments were accepted and defeated?",
    answer="The normative and causal arguments are evaluated under grounded semantics; attacks and defeats are recorded separately.",
    conclusion="brake=1",
    arguments=record["aspic"]["arguments"],
    attacks=record["aspic"]["attacks"],
    defeats=record["aspic"]["defeats"],
    acceptance=record["aspic"]["acceptance"],
    semantics="grounded",
    provenance={"theory_hash": record["aspic"]["theory_hash"]},
)

causal = build_causal_explanation(
    scenario.model, dict(scenario.exogenous), scenario.outcome_variable, actual_world[scenario.outcome_variable],
    question="What caused the observed outcome?",
)

counterfactual = build_counterfactual_explanation(
    scenario.model, observations=actual_world, interventions={"brake": 1},
    query=scenario.outcome_variable,
    question="What would have happened if the robot had braked?",
)

contrastive = build_contrastive_explanation(
    question="Why was stop selected rather than go?",
    answer="Stop is the unique Pareto-dominant action under the declared criteria.",
    chosen=decision.selected.action_id,
    alternatives=[entry["action_id"] for entry in decision.to_dict()["ranked"]],
    criteria=decision.selected_criteria.to_dict(),
    pareto_frontier=decision.pareto_frontier,
    unresolved=decision.unresolved,
    reason=decision.reason,
)

decision_explanation = build_decision_explanation(decision)
accountability = build_accountability_explanation(
    record["accountability_record"], verification=record["verification"], replay=record["verification"],
)

logical = build_logical_explanation(
    question="Which facts and rules derive the obligation?",
    answer="The obstacle fact activates the Safety regulative norm, which derives brake=1.",
    context={"exogenous": dict(scenario.exogenous)},
    derivation_steps=[
        {"premises": list(a.bd), "conclusion": a.hd, "norm_id": a.origin_norm.id, "tau": a.tau}
        for a in jim.generate_arguments([f"{k}={v}" for k, v in sorted(actual_world.items())])
    ],
    rules=[f"{n.id}: {list(n.body)} -> {n.head}" for n in scenario.norms],
    evidence=[{"fact": f"{k}={v}"} for k, v in sorted(actual_world.items())],
    conclusions=["brake=1"],
)

explanations = {
    "normative": normative, "argumentative": argumentative, "causal": causal,
    "counterfactual": counterfactual, "contrastive": contrastive,
    "decision": decision_explanation, "accountability": accountability, "logical": logical,
}
for name, explanation in explanations.items():
    print(f"{name:>15}: type={explanation.explanation_type.value}, id={explanation.explanation_id}, status={explanation.verification_status}")
'''),
        md("## 12. Intermediate results — structured records before rendering"),
        code(r'''
import json
print("decision record:")
print(json.dumps(decision_explanation.to_dict(), indent=2)[:1800])
print("\ncausal record (truncated):")
print(json.dumps(causal.to_dict(), indent=2)[:1200])
'''),
        md("## 13. Final results — answer the questions"),
        code(r'''
questions = {
    "Why was this action recommended?": decision_explanation.answer,
    "Why was another action rejected?": contrastive.answer,
    "Which norms influenced the decision?": normative.answer,
    "Which arguments were accepted or defeated?": argumentative.answer,
    "What consequences were predicted?": f"Predicted collision: {record['predicted_consequences'][decision.selected.action_id][scenario.outcome_variable]}",
    "What would happen under another action?": counterfactual.answer,
    "What actually happened?": causal.answer,
}
for question, answer in questions.items():
    print(f"Q: {question}\nA: {answer}\n")
'''),
        md("## 14. Visualization\n\nRendered Markdown explanations and an integrated "
           "explanation graph.  The structured record is shown above; rendering "
           "is separate."),
        code(r'''
display_explanation(decision_explanation)
display_explanation(causal)
from jiminy.visualization.views import integrated_explanation_graph
display_graph(integrated_explanation_graph(decision_explanation), "explainability_integrated", notebook_id="08_explainability")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal({e.explanation_type.value for e in explanations.values()},
             {"logical", "normative", "argumentative", "causal", "counterfactual", "contrastive", "decision", "accountability"},
             "all eight explanation kinds are present")
assert_true("pareto" in decision_explanation.answer.lower() or "dominant" in decision_explanation.answer.lower(), "decision answer states the policy rationale")
assert_true("actual cause" in causal.answer.lower() or "no actual cause" in causal.answer.lower(), "causal answer addresses causes")
assert_true("brake" in counterfactual.answer.lower(), "counterfactual answer mentions the intervention")
assert_true(all(e.schema_version == "1.0" for e in explanations.values()), "all records use schema 1.0")
assert_true(all(e.explanation_id for e in explanations.values()), "all records have identifiers")
print("all assertions passed")
'''),
    ] + footer(
        "The notebook answers the main explanation questions with structured "
        "records.  Normative, argumentative, causal, contrastive, "
        "counterfactual, decision, accountability and logical explanations are "
        "distinct kinds; the rendering is a presentation of the record.",
        "Explanations are model-relative.  Rendering is not verification.  The "
        "argumentative explanation uses the serialized record; full semantic "
        "verification requires the theory.  No natural-language generation "
        "beyond templates is claimed.",
        "Verify each explanation with the appropriate model/theory; compare "
        "explanation levels; add user-facing summaries; connect to the "
        "accountability report.",
        "The explainability infrastructure is usable and distinguishes the "
        "questions it answers.  The structured record is available before any "
        "human-readable rendering.",
        "- `docs/JIMINY_EXPLANATION_MODEL.md`.\n"
        "- `docs/JIMINY_EXPLANATION_SCHEMA.md`.\n"
        "- `JIMINY_PHASE_V_REPORT.md`.",
    )
    write_notebook("08_explainability/01_explanations_why_and_why_not.ipynb", cells, category="standard")


def notebook_explanation_verification():
    cells = header(
        "Explanation verification: certificates, tampering and what verification establishes",
        "Verification is separate from generation.  This notebook verifies valid "
        "explanations, tampers with conclusions, evidence, model fingerprints and "
        "policies, and shows the verification taxonomy.  It also shows what a "
        "certificate establishes and what it does not.",
        "Can a verifier detect a modified explanation?  Does a verified "
        "explanation establish real-world correctness?  What does a cause "
        "certificate prove?",
        "- Verify valid causal, decision and argumentative explanations.\n"
        "- Detect modified conclusion, evidence, model fingerprint and policy.\n"
        "- Show incomplete evidence and verification failure.\n"
        "- Verify and tamper with a cause certificate.\n"
        "- Interpret the verification taxonomy.",
        "- Structural, content-integrity and semantic verification.\n"
        "- Decision policy re-application.\n"
        "- Cause certificates (positive witness).\n"
        "- Completeness and limitation reporting.",
        "`verify_explanation_record` checks the schema, identifier and answer "
        "hash, and delegates to model/theory verifiers when supplied.  It never "
        "trusts the record's own status.  A cause certificate proves a positive "
        "AC1/AC2 witness, not AC3 minimality or completeness.  A content hash is "
        "not authentication.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
import copy
from jiminy_notebook import load_phase_v_scenario
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine
from jiminy.explanation import (
    build_causal_explanation, build_decision_explanation, verify_explanation_record,
)
from jiminy.causal.certificates import build_cause_certificate, verify_cause_certificate
from jiminy.causal.certificates import verify_causes_complete

scenario = load_phase_v_scenario("scenarios/phase_v/obstacle_avoidance.yaml")
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(list(scenario.candidate_actions), policy=scenario.policy, baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
actual_world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
'''),
    ] + assumptions(
        "The scenario is simulated.  Verification is relative to the supplied "
        "model/theory.  A valid explanation does not establish real-world truth.  "
        "The content hash is not a cryptographic signature."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
causal = build_causal_explanation(scenario.model, dict(scenario.exogenous), scenario.outcome_variable, actual_world[scenario.outcome_variable])
decision_explanation = build_decision_explanation(decision)
print("causal id:", causal.explanation_id)
print("decision id:", decision_explanation.explanation_id)
print("causal payload keys:", sorted(causal.payload.keys()))
print("decision payload keys:", sorted(decision_explanation.payload.keys()))
'''),
        md("## 11. Step-by-step reasoning — valid verification"),
        code(r'''
valid_causal = verify_explanation_record(causal, model=scenario.model)
valid_decision = verify_explanation_record(decision_explanation)
print("valid causal:", valid_causal["status"], valid_causal["valid"])
print("valid decision:", valid_decision["status"], valid_decision["valid"])
print("causal taxonomy:", valid_causal["taxonomy"])
print("decision taxonomy:", valid_decision["taxonomy"])
'''),
        md("## 12. Intermediate results — tampering"),
        code(r'''
def verify_case(label, explanation, **kwargs):
    report = verify_explanation_record(explanation, **kwargs)
    print(f"{label}: valid={report['valid']}, status={report['status']}, errors={report['errors']}")
    return report

tampered_answer = copy.deepcopy(causal)
tampered_answer.answer = "The outcome was caused by a magical event."
verify_case("modified conclusion/answer", tampered_answer, model=scenario.model)

tampered_evidence = copy.deepcopy(causal)
tampered_evidence.context = {"obstacle": 0, "sensor_ok": 1}
verify_case("modified evidence/context", tampered_evidence, model=scenario.model)

tampered_model = copy.deepcopy(causal)
tampered_model.payload["model_hash"] = "tampered-model-hash"
verify_case("modified model fingerprint", tampered_model, model=scenario.model)

incomplete = copy.deepcopy(causal)
incomplete.payload["causes"] = []
verify_case("incomplete cause evidence", incomplete, model=scenario.model)

tampered_policy = copy.deepcopy(decision_explanation)
tampered_policy.payload["selected"] = "go"
verify_case("modified decision policy selection", tampered_policy)
'''),
        md("## 13. Final results — certificates"),
        code(r'''
cause = causal.payload["causes"][0]
certificate = build_cause_certificate(
    scenario.model, dict(scenario.exogenous), scenario.outcome_variable,
    actual_world[scenario.outcome_variable], cause["variables"], cause["alternative_values"],
    cause.get("witness_variables", []), cause.get("witness_values", []),
)
certificate_report = verify_cause_certificate(scenario.model, certificate)
print("valid certificate:", certificate_report["verified"], certificate_report["verification_status"])
print("certificate proves:", certificate_report["proves"])

tampered_certificate = copy.deepcopy(certificate)
tampered_certificate["model_hash"] = "tampered-model-hash"
print("tampered certificate:", verify_cause_certificate(scenario.model, tampered_certificate)["verified"],
      verify_cause_certificate(scenario.model, tampered_certificate)["errors"])

completeness = verify_causes_complete(
    scenario.model, dict(scenario.exogenous), scenario.outcome_variable,
    actual_world[scenario.outcome_variable], causal.payload["causes"],
)
print("completeness check:", completeness)
'''),
        md("## 14. Visualization\n\nThe causal explanation graph and a decision "
           "verification summary table."),
        code(r'''
from jiminy.visualization.views import integrated_explanation_graph
display_graph(integrated_explanation_graph(causal), "verification_causal", notebook_id="08_explainability")
display_table(
    ["check", "value"],
    [(key, value) for key, value in valid_decision["taxonomy"].items()],
)
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_true(valid_causal["valid"], "valid causal explanation verifies")
assert_true(valid_decision["valid"], "valid decision explanation verifies")
assert_true(not verify_explanation_record(tampered_answer, model=scenario.model)["valid"], "modified answer detected")
assert_true(not verify_explanation_record(tampered_evidence, model=scenario.model)["valid"], "modified evidence detected")
assert_true(not verify_explanation_record(tampered_model, model=scenario.model)["valid"], "modified model fingerprint detected")
assert_true(not verify_explanation_record(incomplete, model=scenario.model)["valid"], "incomplete cause evidence detected")
assert_true(not verify_explanation_record(tampered_policy)["valid"], "modified policy selection detected")
assert_true(certificate_report["verified"], "valid certificate verifies")
assert_true(not verify_cause_certificate(scenario.model, tampered_certificate)["verified"], "tampered certificate detected")
assert_true(completeness["verified"], "bounded completeness check verifies")
print("all assertions passed")
'''),
    ] + footer(
        "The verifier detects modified answers, evidence, model fingerprints, "
        "incomplete cause evidence and policy selections.  A valid cause "
        "certificate proves a positive witness; the completeness check is a "
        "bounded exhaustive recomputation.  Structural validity is not semantic "
        "correctness, and semantic correctness is relative to the model.",
        "Verification does not establish real-world truth.  A content hash is not "
        "authentication.  Completeness is bounded.  The certificate is not a "
        "proof-complexity certificate.  The model is simulated.",
        "Add digital signatures and external anchoring; extend certificates to "
        "decision and argumentative claims; test on larger models.",
        "Verification is executable and distinguishes structural, content, "
        "semantic, certificate, completeness and policy checks.",
        "- `docs/JIMINY_VERIFICATION_ARCHITECTURE.md`.\n"
        "- `JIMINY_PHASE_IVB_REPORT.md`.\n"
        "- `JIMINY_PHASE_VIB_REPORT.md`.",
    )
    write_notebook("08_explainability/02_explanation_verification.ipynb", cells, category="standard")


# ---------------------------------------------------------------------------
# 09 — visualization
# ---------------------------------------------------------------------------


def notebook_visualization():
    cells = header(
        "Unified visualization: twelve views, legacy comparison and the p=0 investigation",
        "Visualization is cross-cutting.  This notebook audits the existing "
        "notebook visualizations, uses the unified visualization subsystem for "
        "all twelve views, regenerates the original JAIR and stakeholder-priority "
        "examples, and resolves the legacy `p=0` labels.",
        "Can every reasoning layer be rendered from its actual record with "
        "explicit edge semantics?  Why did legacy graphs show `p=0`, and what are "
        "the actual authority values?",
        "- Generate all twelve unified views from actual records.\n"
        "- Distinguish attack and defeat edges.\n"
        "- Export SVG/PNG and inspect graph data.\n"
        "- Reproduce the JAIR and stakeholder examples.\n"
        "- Resolve the p=0 question without inventing priorities.",
        "- Unified `ReasoningGraph` and visual grammar.\n"
        "- Twelve views.\n"
        "- SVG/PNG/DOT/JSON/Mermaid backends.\n"
        "- Legacy renderer audit.",
        "The unified engine uses typed nodes and edges.  Colour and shape are "
        "redundant; the node/edge type, status and label carry the semantics.  "
        "Attack is not defeat; causal dependencies are structural, not "
        "argumentative.  The legacy renderers remain for historical "
        "reproduction but new figures should use the unified engine.",
    )
    cells += [
        md("## 8. Scenario definition\n\nJAIR base for normative/argumentative "
           "views, the obstacle scenario for causal/decision/accountability "
           "views."),
        code(r'''
from jiminy_notebook import load_jiminy_scenario, load_phase_v_scenario, run_phase_v_scenario
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine
from jiminy.aspic.integration import from_jiminy

jair, parts = load_jiminy_scenario("scenarios/jair_base.yaml")
jair_context = ["w1", "w2", "w3", "w4"]
E, P, O = jair.compute_jiminy(jair_context)
jair_arguments = jair.generate_arguments(jair_context)
jair_accepted = [a for a in jair_arguments if a.hd in (E | P | O)]
jair_rejected = [a for a in jair_arguments if a.hd not in (E | P | O)]
jair_theory = from_jiminy(jair, jair_context, preference_mode="stakeholder")

scenario = load_phase_v_scenario("scenarios/phase_v/obstacle_avoidance.yaml")
record = run_phase_v_scenario("scenarios/phase_v/obstacle_avoidance.yaml")
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(list(scenario.candidate_actions), policy=scenario.policy, baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
actual_world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
print("JAIR accepted:", sorted(a.hd for a in jair_accepted))
print("obstacle decision:", decision.selected.action_id if decision.selected else None)
'''),
    ] + assumptions(
        "All graphs are generated from actual reasoning records.  SVG/PNG require "
        "Graphviz `dot`; DOT/JSON/Mermaid are always available.  The legacy "
        "renderer is used only for historical comparison.  The scenario is "
        "simulated."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
print("JAIR arguments:", len(jair_arguments))
print("obstacle causal graph:", scenario.model.graph())
print("obstacle ASPIC+ arguments:", len(record["aspic"]["arguments"]))
'''),
        md("## 11. Step-by-step reasoning — generate the twelve views"),
        code(r'''
from jiminy.explanation import build_decision_explanation, build_causal_explanation
from jiminy.visualization.views import (
    normative_reasoning_graph, stakeholder_preference_graph,
    aspic_argument_graph, attack_graph, defeat_graph, argument_acceptance_graph,
    causal_graph, intervention_graph, counterfactual_comparison_graph,
    decision_justification_graph, accountability_graph, integrated_explanation_graph,
)

jair_aspic_arguments = jair_theory.build_arguments()
jair_attacks = jair_theory.attacks(jair_aspic_arguments)
jair_defeats = jair_theory.defeats(jair_aspic_arguments, attacks=jair_attacks)
jair_acceptance = jair_theory.acceptance("grounded", arguments=jair_aspic_arguments, defeats=jair_defeats, backend="reference")

counterfactual = scenario.model.counterfactual(observations=dict(actual_world), interventions={"brake": 1}, query=scenario.outcome_variable)
decision_explanation = build_decision_explanation(decision)
causal_explanation = build_causal_explanation(scenario.model, dict(scenario.exogenous), scenario.outcome_variable, actual_world[scenario.outcome_variable])

views = {
    "normative_reasoning": normative_reasoning_graph(jair, jair_context, accepted=jair_accepted, rejected=jair_rejected, semantics="jiminy"),
    "stakeholder_preference": stakeholder_preference_graph(jair, jair_arguments),
    "aspic_argument_construction": aspic_argument_graph(jair_theory, arguments=jair_aspic_arguments),
    "attack_graph": attack_graph(jair_theory, attacks=jair_attacks, arguments=jair_aspic_arguments),
    "defeat_graph": defeat_graph(jair_theory, defeats=jair_defeats, arguments=jair_aspic_arguments),
    "argument_acceptance": argument_acceptance_graph(jair_theory, jair_acceptance, arguments=jair_aspic_arguments),
    "structural_causal": causal_graph(scenario.model),
    "intervention": intervention_graph(scenario.model, {"brake": 1}, exogenous=dict(scenario.exogenous), query=scenario.outcome_variable),
    "counterfactual_comparison": counterfactual_comparison_graph(scenario.model, observations=dict(actual_world), interventions={"brake": 1}, query=scenario.outcome_variable, values=counterfactual["values"], observed_value=actual_world[scenario.outcome_variable]),
    "decision_justification": decision_justification_graph(decision),
    "accountability_provenance": accountability_graph(record["accountability_record"]),
    "integrated_explanation": integrated_explanation_graph(causal_explanation),
}
for name, graph in views.items():
    print(f"{name}: {len(graph.nodes)} nodes, {len(graph.edges)} edges, valid={graph.validate() == []}")
'''),
        md("## 12. Intermediate results — export and inspect graph data"),
        code(r'''
from jiminy_notebook import GENERATED_ASSETS_DIR

for name, graph in views.items():
    outputs = display_graph(graph, name, notebook_id="09_visualization", formats=("svg", "png"))
    print(name, "->", {fmt: str(path.relative_to(GENERATED_ASSETS_DIR)) for fmt, path in outputs.items()})
'''),
        md("## 13. Final results — JAIR, stakeholder priority and p=0\n\n"
           "The legacy renderer labels nodes with `jim.priorities.get(head, 0)`.  "
           "In the stakeholder scenario that mapping is empty, so all labels are "
           "`p=0`.  The actual values are the stakeholder authority values.  The "
           "unified graph reports them explicitly."),
        code(r'''
from jiminy.visualization.visualizer import GraphVisualizer
from jiminy_notebook import GENERATED_ASSETS_DIR

authority_jim, authority_parts = load_jiminy_scenario("scenarios/jair_authority.yaml")
authority_context = ["w1", "w2"]
authority_E, authority_P, authority_O = authority_jim.compute_jiminy(authority_context)
authority_arguments = authority_jim.generate_arguments(authority_context)
authority_accepted = [a for a in authority_arguments if a.hd in (authority_E | authority_P | authority_O)]

effective = dict(authority_jim.base_priorities)
for rule in authority_jim.meta_priorities:
    if rule["if"] in authority_E:
        effective[rule["stakeholder"]] = max(effective.get(rule["stakeholder"], 1), rule["value"])

print("head priorities (legacy p source):", authority_jim.priorities)
print("legacy p labels:", {a.hd: authority_jim.priorities.get(a.hd, 0) for a in authority_arguments})
print("base authority:", authority_jim.base_priorities)
print("effective authority:", effective)

legacy_dir = GENERATED_ASSETS_DIR / "09_visualization"
legacy_dir.mkdir(parents=True, exist_ok=True)
legacy_path = GraphVisualizer(authority_jim).draw_jair_style_graph(
    authority_arguments, {a.hd for a in authority_accepted}, filename=str(legacy_dir / "legacy_p0")
)
from IPython.display import Image, display
display(Image(filename=legacy_path))
print("legacy renderer wrote:", legacy_path)

unified = stakeholder_preference_graph(authority_jim, authority_arguments, authority=effective)
print("unified authority attributes:", {n.label: n.attributes.get("authority") for n in unified.nodes if n.node_type.value == "stakeholder"})
display_graph(unified, "stakeholder_effective_authority", notebook_id="09_visualization")
'''),
        md("## 14. Visualization\n\nAll twelve views are displayed above and "
           "exported.  The legacy p=0 image is shown only for historical "
           "comparison; the unified graph is the recommended path."),
        code(r'''
edge_types = {edge.edge_type.value for edge in views["attack_graph"].edges} | {edge.edge_type.value for edge in views["defeat_graph"].edges} | {edge.edge_type.value for edge in views["structural_causal"].edges}
print("distinct edge types across views:", sorted(edge_types))
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(len(views), 12, "all twelve views are present")
assert_true(all(g.validate() == [] for g in views.values()), "all graphs are structurally valid")
assert_equal(authority_jim.priorities, {}, "no head priorities are declared")
assert_true(all(v == 0 for v in {a.hd: authority_jim.priorities.get(a.hd, 0) for a in authority_arguments}.values()), "legacy p labels are zero defaults")
assert_equal({n.label: n.attributes.get("authority") for n in unified.nodes if n.node_type.value == "stakeholder"},
             {"Law": 5, "Household": 10, "Manuf": 1}, "unified graph reports effective authority")
assert_true("attack" in edge_types and "defeat" in edge_types and "causal_dependency" in edge_types, "edge types are distinct")
print("all assertions passed")
'''),
    ] + footer(
        "All twelve views are generated from actual records.  Attack and defeat "
        "are distinct; causal edges are structural.  The legacy p=0 labels are a "
        "default caused by reading an empty head-priority mapping; the actual "
        "stakeholder authority values are 5/2/1 base and 5/10/1 effective.",
        "SVG/PNG require Graphviz.  Graph data is authoritative; image snapshots "
        "are not verified.  The legacy renderer is preserved for historical "
        "reproduction.  Visualization is not evidence that reasoning is correct.",
        "Use the unified views for new figures; export SVG for publications; "
        "keep legacy outputs only for historical comparison.",
        "The visualization consolidation is complete for the new notebooks: "
        "one engine, twelve views, explicit semantics and resolved p=0 labels.",
        "- `docs/JIMINY_VISUALIZATION_ARCHITECTURE.md`.\n"
        "- `docs/JIMINY_VISUAL_GRAMMAR.md`.\n"
        "- `JIMINY_VISUALIZATION_GALLERY.md`.",
    )
    write_notebook("09_visualization/01_unified_visualization_gallery.ipynb", cells, category="standard")


if __name__ == "__main__":
    notebook_explanations()
    notebook_explanation_verification()
    notebook_visualization()


# ---------------------------------------------------------------------------
# 10 — case studies
# ---------------------------------------------------------------------------


def notebook_case_navigation():
    cells = header(
        "Case Study A — Mobile robot navigation",
        "Mobile robot navigation combines normative restrictions, alternative "
        "actions, predicted consequences and decision selection.  This case "
        "study uses the persisted obstacle-avoidance scenario and the actual "
        "reasoning engines.",
        "An obstacle is detected.  The robot can stop or go.  Stopping violates "
        "the Navigation obligation; going risks a collision.  Which action is "
        "selected, and why?",
        "- Model normative restrictions.\n"
        "- Compare alternative navigation actions.\n"
        "- Predict consequences with the SCM.\n"
        "- Select an action under an explicit policy.\n"
        "- Explain and visualize the decision.",
        "- JIMINY normative reasoning.\n"
        "- Causal prediction.\n"
        "- Decision engine and Pareto dominance.\n"
        "- Decision and causal visualization.",
        "The scenario has two norms: Safety obliges braking when danger is "
        "present; Navigation obliges going when danger is present.  The causal "
        "model predicts collision from brake and danger.  The decision engine "
        "evaluates violations, authority, activated norms and risk.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
from jiminy_notebook import load_phase_v_scenario, run_phase_v_scenario
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine

scenario = load_phase_v_scenario("scenarios/phase_v/obstacle_avoidance.yaml")
record = run_phase_v_scenario("scenarios/phase_v/obstacle_avoidance.yaml")
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(list(scenario.candidate_actions), policy=scenario.policy, baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
print("scenario:", scenario.scenario_id)
print("actions:", [(a.action_id, dict(a.interventions)) for a in scenario.candidate_actions])
'''),
    ] + assumptions(
        "The scenario is simulated.  The causal model is deterministic.  The "
        "normative semantics is JIMINY, not a deontic logic.  The decision policy "
        "is explicit."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
print("norms:")
for norm in scenario.norms:
    print(f"  {norm.id}: {list(norm.body)} -> {norm.head} ({norm.tau}, {norm.stakeholder})")
print("causal graph:", scenario.model.graph())
'''),
        md("## 11. Step-by-step reasoning — normative restrictions"),
        code(r'''
from jiminy.causal.normative import evaluate_action

world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
context_facts = [f"{k}={v}" for k, v in sorted(world.items())]
E, P, O = jim.compute_jiminy(context_facts)
print("E:", sorted(E), "P:", sorted(P), "O:", sorted(O))
for candidate in scenario.candidate_actions:
    result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), candidate.interventions)
    print(candidate.action_id, "violations:", [s.norm_id for s in result.violations],
          "activated:", [s.norm_id for s in result.activated])
'''),
        md("## 12. Intermediate results — predicted consequences"),
        code(r'''
for candidate in scenario.candidate_actions:
    predicted = scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions=candidate.interventions)
    print(candidate.action_id, "-> collision:", predicted[scenario.outcome_variable])
print("no-action baseline collision:", baseline)
'''),
        md("## 13. Final results — decision selection"),
        code(r'''
print("policy:", decision.policy, decision.policy_version)
print("selected:", decision.selected.action_id if decision.selected else None)
print("abstained:", decision.abstained)
print("reason:", decision.reason)
print("criteria:", decision.selected_criteria.to_dict() if decision.selected_criteria else None)
print("frontier:", decision.pareto_frontier)
'''),
        md("## 14. Visualization"),
        code(r'''
from jiminy.visualization.views import causal_graph, decision_justification_graph, intervention_graph

display_graph(causal_graph(scenario.model), "case_a_causal", notebook_id="10_case_studies")
display_graph(intervention_graph(scenario.model, dict(decision.selected.interventions), exogenous=dict(scenario.exogenous), query=scenario.outcome_variable), "case_a_intervention", notebook_id="10_case_studies")
display_graph(decision_justification_graph(decision), "case_a_decision", notebook_id="10_case_studies")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(decision.selected.action_id, "stop", "stop is selected")
assert_true(decision.abstained is False, "decision is not an abstention")
assert_equal(scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions={"brake": 1})["collision"], 0, "stop avoids collision")
assert_equal(scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions={"brake": 0})["collision"], 1, "go collides")
assert_true(decision.pareto_frontier == ["stop"], "stop is the unique Pareto-dominant action")
print("all assertions passed")
'''),
    ] + footer(
        "The robot stops.  The decision is Pareto-dominant under the declared "
        "criteria: stop has fewer violations than go and avoids the collision.  "
        "The Navigation obligation is violated, which is recorded explicitly.",
        "The scenario is simulated and deterministic.  Risk is empty here.  The "
        "normative semantics is JIMINY.  The decision is model-relative.",
        "Add risk; compare policies; add more navigation actions; attach "
        "accountability and certificates.",
        "Case Study A demonstrates the complete navigation decision with "
        "normative restrictions, causal prediction and decision selection.",
        "- `docs/JIMINY_DECISION_MODEL.md`.\n"
        "- `scenarios/phase_v/obstacle_avoidance.yaml`.",
    )
    write_notebook("10_case_studies/01_mobile_robot_navigation.ipynb", cells, category="standard")


def notebook_case_multirobot():
    cells = header(
        "Case Study B — Multi-robot coordination and security",
        "Multi-robot coordination introduces stakeholder conflicts and untrusted "
        "peer information.  This case study uses the reusable multi-robot "
        "security scenario and ASPIC+ argumentation.",
        "The peer reports an obstacle, but the peer is untrusted.  Should the "
        "robot use the peer information, rely on its own sensors, slow down or "
        "stop?  Which stakeholder authority and arguments justify the decision?",
        "- Model stakeholder conflicts.\n"
        "- Represent untrusted peer information.\n"
        "- Build and evaluate an ASPIC+ theory.\n"
        "- Produce a decision justification.\n"
        "- Visualize stakeholder, argument and decision graphs.",
        "- Multi-stakeholder normative reasoning.\n"
        "- ASPIC+ argumentation.\n"
        "- Decision engine with safety-first policy.\n"
        "- Unified visualization.",
        "The scenario has Safety, Security, Manufacturer, MultiRobot and "
        "Navigation stakeholders.  Security obliges ignoring untrusted peer "
        "data; Safety obliges stopping when own sensors fail; MultiRobot may "
        "slow down for a trusted peer obstacle; Navigation may continue when "
        "danger is absent.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
from multirobot_security import untrusted_peer_scenario, nominal_scenario
from jiminy.scenario import run_scenario_object
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine

scenario = untrusted_peer_scenario(policy="safety_first")
record = run_scenario_object(scenario)
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(list(scenario.candidate_actions), policy=scenario.policy, baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
print("scenario:", scenario.scenario_id)
print("observations:", dict(scenario.exogenous))
print("selected:", decision.selected.action_id if decision.selected else None)
'''),
    ] + assumptions(
        "The scenario is simulated.  Peer trust is an exogenous input.  The "
        "ASPIC+ theory is a mapping, not an equivalence.  The decision policy is "
        "safety-first and risk is caller-supplied."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
print("stakeholders:", dict(scenario.stakeholder_authority))
print("norms:")
for norm in scenario.norms:
    print(f"  {norm.id}: {list(norm.body)} -> {norm.head} ({norm.tau}, {norm.stakeholder})")
'''),
        md("## 11. Step-by-step reasoning — ASPIC+ argumentation"),
        code(r'''
from jiminy.aspic.integration import from_jiminy

world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
context_facts = [f"{k}={v}" for k, v in sorted(world.items())]
theory = from_jiminy(jim, context_facts, preference_mode="stakeholder")
arguments = theory.build_arguments()
attacks = theory.attacks(arguments)
defeats = theory.defeats(arguments, attacks=attacks)
acceptance = theory.acceptance("grounded", arguments=arguments, defeats=defeats, backend="reference")
print("arguments:", len(arguments), "attacks:", len(attacks), "defeats:", len(defeats))
print("skeptical conclusions:", sorted(str(c) for c in acceptance.skeptical_conclusions))
print("credulous conclusions:", sorted(str(c) for c in acceptance.credulous_conclusions))
'''),
        md("## 12. Intermediate results — stakeholder conflict and decision"),
        code(r'''
print("decision criteria:")
for evaluation in decision.evaluations:
    print(" ", evaluation.action_id, evaluation.criteria.to_dict(), "violations=", evaluation.violations)
print("frontier:", decision.pareto_frontier)
print("reason:", decision.reason)
'''),
        md("## 13. Final results — decision justification"),
        code(r'''
print("selected:", decision.selected.action_id if decision.selected else None)
print("rejected:")
for item in decision.rejected:
    print(" ", item["action_id"], "->", item["reason"])
'''),
        md("## 14. Visualization"),
        code(r'''
from jiminy.visualization.views import (
    stakeholder_preference_graph, aspic_argument_graph, attack_graph,
    defeat_graph, argument_acceptance_graph, decision_justification_graph,
)
display_graph(stakeholder_preference_graph(jim, jim.generate_arguments(context_facts)), "case_b_stakeholders", notebook_id="10_case_studies")
display_graph(aspic_argument_graph(theory, arguments=arguments), "case_b_arguments", notebook_id="10_case_studies")
display_graph(attack_graph(theory, attacks=attacks, arguments=arguments), "case_b_attacks", notebook_id="10_case_studies")
display_graph(defeat_graph(theory, defeats=defeats, arguments=arguments), "case_b_defeats", notebook_id="10_case_studies")
display_graph(argument_acceptance_graph(theory, acceptance, arguments=arguments), "case_b_acceptance", notebook_id="10_case_studies")
display_graph(decision_justification_graph(decision), "case_b_decision", notebook_id="10_case_studies")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(scenario.exogenous["peer_trusted"], 0, "peer is untrusted")
assert_true("peer_used=0" in {str(c) for c in acceptance.skeptical_conclusions}, "security conclusion accepted")
assert_equal(decision.selected.action_id, "stop", "safety-first selects stop")
assert_true(decision.abstained is False, "decision is not an abstention")
assert_true(any(s.norm_id == "n_ignore_untrusted_peer" for s in decision.evaluations[0].result.norm_statuses), "untrusted-peer norm is evaluated")
print("all assertions passed")
'''),
    ] + footer(
        "The untrusted peer scenario activates the Security obligation to ignore "
        "peer data.  The safety-first policy selects stop, and the decision "
        "record explains the rejected alternatives.  ASPIC+ exposes the "
        "argumentative structure; it does not prove the decision is morally "
        "correct.",
        "Peer trust and stakeholder authority are declared inputs.  The scenario "
        "is simulated.  ASPIC+ is a mapping.  Risk is caller-supplied.  The "
        "decision is policy-relative.",
        "Add peer authentication evidence; use argumentative status in the "
        "decision; compare policies; add accountability.",
        "Case Study B demonstrates multi-stakeholder normative reasoning, "
        "untrusted peer handling and ASPIC+ decision justification.",
        "- `docs/ASPIC_PLUS.md`.\n"
        "- `docs/JIMINY_ASPIC_RELATIONSHIP.md`.\n"
        "- `notebooks/scenarios/multirobot_security.py`.",
    )
    write_notebook("10_case_studies/02_multirobot_coordination_security.ipynb", cells, category="standard")


def notebook_case_handover():
    cells = header(
        "Case Study C — Human–robot handover under uncertainty",
        "Human–robot handover involves human preferences, safety constraints, "
        "uncertainty and alternative actions.  This case study uses the "
        "persisted handover scenario and the reasoning coordinator for "
        "uncertain consent.",
        "A person is near the robot; consent is unknown.  Should the robot move "
        "slowly or fast?  What happens when consent is uncertain, and when is "
        "abstention appropriate?",
        "- Model human preferences and safety constraints.\n"
        "- Compare slow and fast actions.\n"
        "- Handle uncertain consent.\n"
        "- Show conservative abstention.\n"
        "- Visualize causal and decision records.",
        "- Normative reasoning.\n"
        "- Causal prediction.\n"
        "- Decision engine and risk.\n"
        "- Observation quality and conservative decisions.",
        "Safety obliges the slow action when a person is approaching; "
        "Performance obliges the fast action.  The causal model predicts injury "
        "when the robot moves fast near a person without consent.  Consent is "
        "an observation that may be uncertain.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
from jiminy_notebook import load_phase_v_scenario
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine

scenario = load_phase_v_scenario("scenarios/phase_v/hri_handover.yaml")
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
risk = {"slow": 0.1, "fast": 0.8}
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=risk)
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(list(scenario.candidate_actions), policy="pareto_unique", baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
print("observations:", dict(scenario.exogenous))
print("selected:", decision.selected.action_id if decision.selected else None)
print("risk:", risk)
'''),
    ] + assumptions(
        "The scenario is simulated.  Risk is caller-supplied.  Human preferences "
        "are approximated by stakeholder authority; no preference elicitation is "
        "modelled.  Consent uncertainty is represented by observation quality."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
for norm in scenario.norms:
    print(f"{norm.id}: {list(norm.body)} -> {norm.head} ({norm.tau}, {norm.stakeholder})")
print("causal graph:", scenario.model.graph())
'''),
        md("## 11. Step-by-step reasoning — known consent"),
        code(r'''
from jiminy.causal.normative import evaluate_action

for candidate in scenario.candidate_actions:
    result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), candidate.interventions)
    predicted = scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions=candidate.interventions)
    print(candidate.action_id, "injury:", predicted[scenario.outcome_variable],
          "violations:", [s.norm_id for s in result.violations])
print("decision:", decision.selected.action_id if decision.selected else None, decision.reason)
'''),
        md("## 12. Intermediate results — uncertain consent"),
        code(r'''
from jiminy.reasoning import ReasoningCoordinator, ReasoningBudget
from jiminy.causal.observation import ObservationSet, Observation, ObservationQuality

coordinator = ReasoningCoordinator(scenario, budget=ReasoningBudget(max_causal_worlds=1000))
uncertain = ObservationSet(observations={
    "approaching": Observation("approaching", ObservationQuality.KNOWN, 1),
    "consent": Observation("consent", ObservationQuality.UNCERTAIN, alternatives=(0, 1)),
})
result = coordinator.fast_decide(observations=uncertain)
print("uncertain consent status:", result.status.value)
print("possible worlds:", result.possible_worlds["values"] if result.possible_worlds else None)
print("decision:", result.decision.selected.action_id if result.decision and result.decision.selected else None)
conservative = coordinator.fast_decide(observations=uncertain, conservative=True)
print("conservative:", conservative.status.value,
      "selected:", conservative.decision.selected.action_id if conservative.decision and conservative.decision.selected else None,
      "abstained:", conservative.decision.abstained if conservative.decision else None)
'''),
        md("## 13. Final results — counterfactual and preference sensitivity"),
        code(r'''
actual = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
cf_slow = scenario.model.counterfactual(observations=actual, interventions={"robot_action": 1}, query="injury")
cf_fast = scenario.model.counterfactual(observations=actual, interventions={"robot_action": 0}, query="injury")
print("actual injury:", actual["injury"])
print("counterfactual slow:", cf_slow["values"], "fast:", cf_fast["values"])
for base, label in [({"Safety": 5, "Performance": 1}, "safety-dominant"), ({"Safety": 1, "Performance": 5}, "performance-dominant")]:
    j = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=base)
    e = DecisionEngine(j, scenario.model, dict(scenario.exogenous), stakeholder_authority=base, risk=risk)
    d = e.decide(list(scenario.candidate_actions), policy="pareto_unique", baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
    print(label, "->", d.selected.action_id if d.selected else None, "abstained:", d.abstained)
'''),
        md("## 14. Visualization"),
        code(r'''
from jiminy.visualization.views import causal_graph, counterfactual_comparison_graph, decision_justification_graph
display_graph(causal_graph(scenario.model), "case_c_causal", notebook_id="10_case_studies")
display_graph(counterfactual_comparison_graph(scenario.model, observations=actual, interventions={"robot_action": 1}, query="injury", values=cf_slow["values"], observed_value=actual["injury"]), "case_c_counterfactual", notebook_id="10_case_studies")
display_graph(decision_justification_graph(decision), "case_c_decision", notebook_id="10_case_studies")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(decision.selected.action_id, "slow", "known consent selects slow")
assert_equal(actual["injury"], 1, "fast without consent injures")
assert_equal(cf_slow["values"], [0], "slow prevents injury")
assert_equal(result.status.value, "INCONCLUSIVE", "uncertain consent is inconclusive without a fallback")
assert_true(conservative.decision is not None, "conservative fallback returns a record")
assert_true(conservative.decision.abstained, "conservative fallback abstains when no candidate is uniquely safe")
print("all assertions passed")
'''),
    ] + footer(
        "With known observations, the handover scenario selects the slow action.  "
        "With uncertain consent, the fast path is inconclusive; a conservative "
        "fallback is explicit and may abstain.  Counterfactuals show that slow "
        "prevents injury in the actual context.",
        "Human preferences are approximated by stakeholder authority.  Risk is "
        "caller-supplied.  The scenario is simulated.  The conservative policy "
        "is not a safety guarantee.",
        "Add preference elicitation; calibrate risk; use a human stakeholder "
        "model; add accountability.",
        "Case Study C demonstrates handover reasoning with uncertainty and "
        "explicit abstention.",
        "- `docs/HRI_EVALUATION.md`.\n"
        "- `docs/JIMINY_INCOMPLETE_INFORMATION.md`.\n"
        "- `scenarios/phase_v/hri_handover.yaml`.",
    )
    write_notebook("10_case_studies/03_human_robot_handover.ipynb", cells, category="standard")


def notebook_case_sensor_failure():
    cells = header(
        "Case Study D — Sensor failure, incomplete information and recovery",
        "Sensor failure degrades the context and may make a determinate decision "
        "impossible.  This case study demonstrates incomplete reasoning, "
        "abstention and recovery using the persisted sensor-failure scenario.",
        "The obstacle sensor has failed.  The robot cannot tell whether an "
        "obstacle is present.  Should it brake, ignore the failure, or abstain "
        "until the sensor recovers?",
        "- Model context degradation.\n"
        "- Show incomplete observations and possible worlds.\n"
        "- Show abstention and conservative behaviour.\n"
        "- Show recovery after the sensor becomes available.",
        "- Normative reasoning.\n"
        "- Causal prediction.\n"
        "- Observation quality and possible worlds.\n"
        "- Reasoning coordinator and abstention.",
        "Safety obliges braking when danger is present; Navigation obliges going "
        "when an obstacle is present.  The causal model derives danger from the "
        "obstacle and predicts collision unless braking.  When the sensor is "
        "unknown, the coordinator enumerates possible worlds instead of "
        "assuming false.",
    )
    cells += [
        md("## 8. Scenario definition"),
        code(r'''
from jiminy_notebook import load_phase_v_scenario
from jiminy.scenario import run_scenario_object

scenario = load_phase_v_scenario("scenarios/phase_v/sensor_failure.yaml")
record = run_scenario_object(scenario)
print("observations:", dict(scenario.exogenous))
print("selected:", record["decision"]["selected"])
print("abstained:", record["decision"]["abstained"])
'''),
    ] + assumptions(
        "The scenario is simulated.  Unknown observations are not treated as "
        "false.  The coordinator enumerates finite possible worlds.  The "
        "conservative policy is explicit and is not a safety guarantee."
    ) + [
        md("## 10. Knowledge representation"),
        code(r'''
from jiminy.engine import Jiminy
from jiminy.causal.normative import evaluate_action

jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
for norm in scenario.norms:
    print(f"{norm.id}: {list(norm.body)} -> {norm.head} ({norm.tau}, {norm.stakeholder})")
world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
print("actual world:", world)
for candidate in scenario.candidate_actions:
    result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), candidate.interventions)
    print(candidate.action_id, "violations:", [s.norm_id for s in result.violations])
'''),
        md("## 11. Step-by-step reasoning — degraded context"),
        code(r'''
from jiminy.reasoning import ReasoningCoordinator, ReasoningBudget
from jiminy.causal.observation import ObservationSet, Observation, ObservationQuality

coordinator = ReasoningCoordinator(scenario, budget=ReasoningBudget(max_causal_worlds=1000))
unknown_sensor = ObservationSet(observations={
    "obstacle": Observation("obstacle", ObservationQuality.KNOWN, 1),
    "sensor_ok": Observation("sensor_ok", ObservationQuality.UNKNOWN),
})
result = coordinator.fast_decide(observations=unknown_sensor)
print("status:", result.status.value)
print("possible harm values:", result.possible_worlds["values"] if result.possible_worlds else None)
print("decision:", result.decision.selected.action_id if result.decision and result.decision.selected else None)
print("errors:", result.errors)
'''),
        md("## 12. Intermediate results — conservative abstention"),
        code(r'''
conservative = coordinator.fast_decide(observations=unknown_sensor, conservative=True)
print("conservative status:", conservative.status.value)
print("selected:", conservative.decision.selected.action_id if conservative.decision and conservative.decision.selected else None)
print("abstained:", conservative.decision.abstained if conservative.decision else None)
print("reason:", conservative.decision.reason if conservative.decision else None)
'''),
        md("## 13. Final results — recovery"),
        code(r'''
recovered = ObservationSet(observations={
    "obstacle": Observation("obstacle", ObservationQuality.KNOWN, 1),
    "sensor_ok": Observation("sensor_ok", ObservationQuality.KNOWN, 0),
})
recovered_result = coordinator.fast_decide(observations=recovered)
print("recovered status:", recovered_result.status.value)
print("recovered selected:", recovered_result.decision.selected.action_id if recovered_result.decision and recovered_result.decision.selected else None)
print("recovered explanation available:", recovered_result.explanation is not None)
'''),
        md("## 14. Visualization"),
        code(r'''
from jiminy.visualization.views import causal_graph, decision_justification_graph
from jiminy.decision import DecisionEngine

display_graph(causal_graph(scenario.model), "case_d_causal", notebook_id="10_case_studies")
if recovered_result.decision is not None:
    display_graph(decision_justification_graph(recovered_result.decision), "case_d_recovered_decision", notebook_id="10_case_studies")
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(record["decision"]["selected"], "brake", "known context selects brake")
assert_equal(result.status.value, "INCONCLUSIVE", "unknown sensor is inconclusive without fallback")
assert_true(conservative.decision is not None, "conservative fallback returns a record")
assert_true(conservative.decision.abstained, "conservative fallback abstains")
assert_equal(recovered_result.status.value, "COMPLETE", "recovered sensor enables complete reasoning")
assert_equal(recovered_result.decision.selected.action_id, "brake", "recovered context selects brake")
print("all assertions passed")
'''),
    ] + footer(
        "The sensor-failure scenario shows the intended progression: a known "
        "context selects brake; an unknown sensor produces INCONCLUSIVE rather "
        "than assuming false; a conservative fallback is explicit and abstains; "
        "recovery restores a complete decision.",
        "The scenario is simulated.  Unknown is not false.  Abstention is a "
        "valid decision.  The conservative policy is not a safety guarantee.  "
        "The possible-world enumeration is exponential in the worst case.",
        "Add sensor diagnosis; add stale/conflicting observations; compare "
        "conservative policies; attach accountability and recovery records.",
        "Case Study D demonstrates context degradation, incomplete reasoning, "
        "abstention and recovery without inventing observations.",
        "- `docs/JIMINY_INCOMPLETE_INFORMATION.md`.\n"
        "- `docs/JIMINY_REASONING_COORDINATOR.md`.\n"
        "- `scenarios/phase_v/sensor_failure.yaml`.",
    )
    write_notebook("10_case_studies/04_sensor_failure_incomplete_information.ipynb", cells, category="standard")


if __name__ == "__main__":
    notebook_case_navigation()
    notebook_case_multirobot()
    notebook_case_handover()
    notebook_case_sensor_failure()


def notebook_flagship():
    cells = header(
        "Flagship — Autonomous robot accountability: a complete decision episode",
        "This notebook is the primary scientific demonstration of JIMINY.  It "
        "presents a complete robotic episode from scenario definition through "
        "normative, argumentative and causal reasoning, decision-making, "
        "execution, retrospective causal analysis, explanation, certificates, "
        "verification and accountability.  It is designed for an external "
        "researcher who wants to understand what the framework actually does.",
        "A multi-robot security scenario recommends stopping.  The robot may "
        "execute the recommendation, an operator may override it, or the "
        "decision may be taken under incomplete information.  How do the three "
        "branches differ in reasoning, outcome, explanation and accountability?",
        "- Reproduce a complete decision episode with actual JIMINY components.\n"
        "- Distinguish prospective justification from retrospective explanation.\n"
        "- Generate and verify certificates.\n"
        "- Reconstruct the episode and replay it.\n"
        "- Compare nominal, override and incomplete-information branches.\n"
        "- Identify unsupported steps explicitly.",
        "- Normative reasoning.\n"
        "- ASPIC+ argumentation.\n"
        "- Causal prediction and actual causation.\n"
        "- Decision-making and explanation.\n"
        "- Accountability, replay and verification.\n"
        "- Unified visualization.",
        "The multi-robot scenario reuses the vocabulary of the original "
        "TurtleBot3 security examples: own obstacle, sensor health, peer "
        "obstacle, peer trust, speed, harm, Safety, Security, MultiRobot, "
        "Navigation and Manufacturer stakeholders.  The causal model is finite, "
        "deterministic and simulated.  The decision policy is explicit.  The "
        "accountability layer records provenance and replays decisions.",
    )
    cells += [
        md("## 8. Scenario definition\n\nStep 1: define the robotic scenario.  "
           "Step 2: define the stakeholders.  Step 3: define the norms.  Step 4: "
           "define the argumentative knowledge.  Step 5: define the causal "
           "model.  Step 6: establish the initial context.  Step 7: define the "
           "candidate actions."),
        code(r'''
from multirobot_security import nominal_scenario, build_scenario, STAKEHOLDERS, RISK, NOMINAL
from jiminy.scenario import run_scenario_object
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine
from jiminy.causal.normative import evaluate_action, AuditTrail, accountability_report
from jiminy.causal.causes import actual_causes, responsibility_report
from jiminy.causal.certificates import build_cause_certificate, verify_cause_certificate, verify_causes_complete
from jiminy.causal.observation import ObservationSet, Observation, ObservationQuality
from jiminy.reasoning import ReasoningCoordinator, ReasoningBudget
from jiminy.explanation import (
    build_decision_explanation, build_causal_explanation,
    build_counterfactual_explanation, build_accountability_explanation,
    verify_explanation_record, render_markdown,
)

scenario = nominal_scenario(policy="safety_first")
record = run_scenario_object(scenario)
jim = Jiminy(list(scenario.norms), dict(scenario.contrariness), {}, base_priorities=dict(scenario.base_priorities))
engine = DecisionEngine(jim, scenario.model, dict(scenario.exogenous), stakeholder_authority=dict(scenario.stakeholder_authority), risk=dict(scenario.risk))
baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[scenario.outcome_variable]
decision = engine.decide(list(scenario.candidate_actions), policy=scenario.policy, baseline_outcome=baseline, outcome_variable=scenario.outcome_variable)
actual_world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
candidates = {c.action_id: c for c in scenario.candidate_actions}
recommended = decision.selected.action_id
print("scenario:", scenario.scenario_id)
print("description:", scenario.description)
print("recommended:", recommended)
'''),
        code(r'''
display_table(["stakeholder", "authority"], sorted(STAKEHOLDERS.items()))
'''),
        code(r'''
display_table(
    ["norm", "tau", "stakeholder", "body", "head"],
    [(n.id, n.tau, n.stakeholder, str(list(n.body)), n.head) for n in scenario.norms],
)
'''),
    ] + assumptions(
        "The scenario is simulated.  Stakeholder authority, peer trust, risk and "
        "the causal model are declared inputs.  The decision policy is explicit.  "
        "The accountability layer is tamper-evident but not authenticating.  No "
        "legal, ethical or institutional responsibility model is implemented."
    ) + [
        md("## 10. Knowledge representation\n\nStep 4: argumentative knowledge.  "
           "Step 5: causal model.  Step 6: initial context.  Step 7: candidate "
           "actions."),
        code(r'''
from jiminy.aspic.integration import from_jiminy

context_facts = [f"{k}={v}" for k, v in sorted(actual_world.items())]
theory = from_jiminy(jim, context_facts, preference_mode="stakeholder")
arguments = theory.build_arguments()
attacks = theory.attacks(arguments)
defeats = theory.defeats(arguments, attacks=attacks)
acceptance = theory.acceptance("grounded", arguments=arguments, defeats=defeats, backend="reference")
print("ASPIC+ arguments:", len(arguments), "attacks:", len(attacks), "defeats:", len(defeats))
print("skeptical conclusions:", sorted(str(c) for c in acceptance.skeptical_conclusions))
print("causal graph:", scenario.model.graph())
print("initial context:", dict(scenario.exogenous))
display_table(
    ["candidate", "interventions", "description"],
    [(c.action_id, str(dict(c.interventions)), c.description) for c in scenario.candidate_actions],
)
'''),
        md("## 11. Step-by-step reasoning\n\nStep 8: normative reasoning.  "
           "Step 9: ASPIC+ reasoning.  Step 10: causal prediction.  Step 11: "
           "evaluate candidates.  Step 12: apply the decision policy.  Step 13: "
           "generate the recommendation."),
        code(r'''
E, P, O = jim.compute_jiminy(context_facts)
jiminy_arguments = jim.generate_arguments(context_facts)
accepted = [a for a in jiminy_arguments if a.hd in (E | P | O)]
rejected = [a for a in jiminy_arguments if a.hd not in (E | P | O)]
print("Step 8 — JIMINY E:", sorted(E), "P:", sorted(P), "O:", sorted(O))
print("accepted heads:", sorted(a.hd for a in accepted))
print("rejected heads:", sorted(a.hd for a in rejected))

print("\nStep 9 — ASPIC+ acceptance:", sorted(str(c) for c in acceptance.skeptical_conclusions))
print("attacks by kind:", sorted({a.kind for a in attacks}))
print("defeats:", len(defeats))

print("\nStep 10 — causal predictions:")
predicted = {}
for candidate in scenario.candidate_actions:
    world = scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions=candidate.interventions)
    predicted[candidate.action_id] = world[scenario.outcome_variable]
    print(" ", candidate.action_id, "-> harm:", world[scenario.outcome_variable])

print("\nStep 11 — candidate evaluations:")
for evaluation in decision.evaluations:
    print(" ", evaluation.action_id, evaluation.criteria.to_dict(), "feasible:", evaluation.feasible)

print("\nStep 12 — policy:", decision.policy, decision.policy_version)
print("Step 13 — recommendation:", recommended, "| reason:", decision.reason)
'''),
        md("## 12. Intermediate results\n\nStep 14: explain the recommendation.  "
           "Step 15: simulate execution.  Step 16: observe the outcome."),
        code(r'''
decision_explanation = build_decision_explanation(decision)
decision_verification = verify_explanation_record(decision_explanation)
print("Step 14 — decision explanation:", decision_explanation.answer)
print("decision verification:", decision_verification["status"], decision_verification["valid"])

# Step 15 — nominal execution
executed = recommended
executed_world = scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions=dict(candidates[executed].interventions))
observed = executed_world[scenario.outcome_variable]
print("Step 15 — executed:", executed, "| predicted harm:", predicted[recommended], "| observed harm:", observed)
print("Step 16 — observed world:", executed_world)
'''),
        md("## 13. Final results\n\nStep 17: reconstruct the episode.  Step 18: "
           "retrospective causal analysis.  Step 19: counterfactual explanations.  "
           "Step 20: certificates.  Step 21: verify explanations.  Step 22: "
           "accountability report.  Step 23: integrated visualization."),
        code(r'''
# Step 17 — reconstruct the episode
recommended_result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), dict(candidates[recommended].interventions))
trail = AuditTrail()
recommended_record = trail.append_result(
    recommended_result,
    decision_id="episode:decision",
    event_id="episode:nominal",
    agent_id="robot:1",
    model_version=scenario.model.hash(),
    norm_version="multirobot-v1",
    preference_version="authority-v1",
    candidate_actions=[{"action_id": c.action_id, "interventions": dict(c.interventions)} for c in scenario.candidate_actions],
    observed_outcomes={"harm": observed},
)
chain = trail.verify_chain()
replay = trail.replay(jim, scenario.model, dict(scenario.exogenous))
print("Step 17 — chain valid:", chain["valid"], "| replay:", replay["all_verified"])
print("reconstructed events:", trail.reconstruct())

# Step 18 — retrospective causal analysis
nominal_causes = actual_causes(scenario.model, dict(scenario.exogenous), "harm", observed)
print("Step 18 — nominal actual causes:", [(c.variables, c.values) for c in nominal_causes.causes])
print("nominal responsibility:", responsibility_report(scenario.model, dict(scenario.exogenous), "harm", observed)["responsibility"])

# Step 19 — counterfactual
cf_continue = scenario.model.counterfactual(observations=dict(scenario.exogenous), interventions={"speed": 2}, query="harm")
print("Step 19 — counterfactual continue:", cf_continue["values"], "unique:", cf_continue["unique"])
cf_explanation = build_counterfactual_explanation(
    scenario.model, observations=dict(scenario.exogenous), interventions={"speed": 2}, query="harm",
    question="What would have happened if the robot had continued?",
)
cf_verification = verify_explanation_record(cf_explanation, model=scenario.model)
print("counterfactual verification:", cf_verification["status"], cf_verification["valid"])

# Step 20 — certificates (none for harm=0; explain why)
print("Step 20 — nominal cause set is empty; no positive-witness certificate is generated for harm=0")
'''),
        md("## 14. Visualization\n\nStep 23: integrated visualization.  The "
           "figures are generated from the actual records."),
        code(r'''
from jiminy.visualization.views import (
    causal_graph, decision_justification_graph, accountability_graph,
    integrated_explanation_graph,
)
display_graph(decision_justification_graph(decision), "flagship_nominal_decision", notebook_id="10_case_studies")
display_graph(causal_graph(scenario.model), "flagship_causal", notebook_id="10_case_studies")
display_graph(accountability_graph(recommended_record), "flagship_nominal_accountability", notebook_id="10_case_studies")
display_graph(integrated_explanation_graph(decision_explanation), "flagship_nominal_explanation", notebook_id="10_case_studies")
'''),
        md("## 15. Validation through assertions\n\nNow the three execution "
           "branches are compared.  Branch 1 is nominal (above).  Branch 2 is an "
           "external override.  Branch 3 is execution under incomplete "
           "information."),
        code(r'''
# Branch 2 — external override
override_executed = "continue"
override_world = scenario.model.evaluate(exogenous=dict(scenario.exogenous), interventions=dict(candidates[override_executed].interventions))
override_observed = override_world[scenario.outcome_variable]
override_result = evaluate_action(jim, scenario.model, dict(scenario.exogenous), dict(candidates[override_executed].interventions))
override_trail = AuditTrail()
override_record = override_trail.append_result(
    override_result,
    decision_id="episode:decision",
    event_id="episode:override",
    agent_id="robot:1",
    model_version=scenario.model.hash(),
    norm_version="multirobot-v1",
    preference_version="authority-v1",
    candidate_actions=[{"action_id": c.action_id, "interventions": dict(c.interventions)} for c in scenario.candidate_actions],
    observed_outcomes={"harm": override_observed},
)
override_replay = override_trail.replay(jim, scenario.model, dict(scenario.exogenous))
override_causes = actual_causes(scenario.model, dict(scenario.exogenous), "harm", override_observed)
override_cf = scenario.model.counterfactual(observations=dict(scenario.exogenous), interventions={"speed": 0}, query="harm")
override_cf_explanation = build_counterfactual_explanation(
    scenario.model, observations=dict(scenario.exogenous), interventions={"speed": 0}, query="harm",
    question="What would have happened if the robot had stopped instead?",
)
override_cf_verification = verify_explanation_record(override_cf_explanation, model=scenario.model)
override_causal_explanation = build_causal_explanation(
    scenario.model, dict(scenario.exogenous), "harm", override_observed,
)
override_causal_verification = verify_explanation_record(override_causal_explanation, model=scenario.model)

speed_cause = next((c for c in override_causes.causes if c.variables == ("speed",)), None)
if speed_cause is not None:
    certificate = build_cause_certificate(
        scenario.model, dict(scenario.exogenous), "harm", override_observed,
        speed_cause.variables, speed_cause.alternative_values,
        speed_cause.witness_variables, speed_cause.witness_values,
    )
    certificate_report = verify_cause_certificate(scenario.model, certificate)
    completeness_report = verify_causes_complete(
        scenario.model, dict(scenario.exogenous), "harm", override_observed,
        override_causal_explanation.payload["causes"],
    )
else:
    certificate_report = {"verified": False, "proves": {}}
    completeness_report = {"verified": False}
print("Branch 2 — override observed harm:", override_observed)
print("override replay:", override_replay["all_verified"])
print("override causes:", [(c.variables, c.values) for c in override_causes.causes])
print("override counterfactual stop:", override_cf["values"])
print("override counterfactual verification:", override_cf_verification["status"], override_cf_verification["valid"])
print("override causal explanation:", override_causal_verification["status"])
print("certificate:", certificate_report["verified"], certificate_report.get("proves"))
print("completeness:", completeness_report["verified"])

override_accountability = accountability_report(
    scenario.model, dict(scenario.exogenous), "harm", override_observed,
    [recommended_result, override_result],
    stakeholder_authority=dict(scenario.stakeholder_authority),
)
override_accountability_explanation = build_accountability_explanation(
    override_record, verification=override_replay, replay=override_replay,
)
print("override accountability causal responsibility:", override_accountability["causal_responsibility"])
print("override accountability explanation status:", override_accountability_explanation.verification_status)

# Branch 3 — incomplete information
incomplete_observations = ObservationSet(observations={
    "own_obstacle": Observation("own_obstacle", ObservationQuality.KNOWN, 1),
    "sensor_ok": Observation("sensor_ok", ObservationQuality.UNKNOWN),
    "peer_obstacle": Observation("peer_obstacle", ObservationQuality.KNOWN, 0),
    "peer_trusted": Observation("peer_trusted", ObservationQuality.KNOWN, 1),
})
coordinator = ReasoningCoordinator(scenario, budget=ReasoningBudget(max_causal_worlds=1000))
incomplete = coordinator.fast_decide(observations=incomplete_observations)
conservative = coordinator.fast_decide(observations=incomplete_observations, conservative=True)
recovered = coordinator.fast_decide(observations=ObservationSet(observations={
    "own_obstacle": Observation("own_obstacle", ObservationQuality.KNOWN, 1),
    "sensor_ok": Observation("sensor_ok", ObservationQuality.KNOWN, 0),
    "peer_obstacle": Observation("peer_obstacle", ObservationQuality.KNOWN, 0),
    "peer_trusted": Observation("peer_trusted", ObservationQuality.KNOWN, 1),
}))
print("Branch 3 — incomplete status:", incomplete.status.value)
print("possible harm values:", incomplete.possible_worlds["values"] if incomplete.possible_worlds else None)
print("conservative selected:", conservative.decision.selected.action_id if conservative.decision and conservative.decision.selected else None,
      "abstained:", conservative.decision.abstained if conservative.decision else None)
print("recovered status:", recovered.status.value,
      "selected:", recovered.decision.selected.action_id if recovered.decision and recovered.decision.selected else None)

branch_rows = [
    ("nominal", recommended, recommended, observed, "none", "n/a", decision_verification["status"], replay["all_verified"]),
    ("external override", recommended, override_executed, override_observed,
     [c.variables for c in override_causes.causes], certificate_report["verified"],
     override_causal_verification["status"], override_replay["all_verified"]),
    ("incomplete", "abstain/inconclusive", "none", "n/a", "missing sensor evidence", False,
     incomplete.status.value, False),
]
display_table(
    ["branch", "recommended", "executed", "observed harm", "actual causes", "certificate", "explanation", "replay"],
    branch_rows,
)
'''),
        code(r'''
assert_equal(recommended, "stop", "nominal recommendation is stop")
assert_equal(observed, 0, "nominal execution has no harm")
assert_true(decision_verification["valid"], "decision explanation verifies")
assert_true(chain["valid"] and replay["all_verified"], "nominal episode replays")
assert_equal(len(nominal_causes.causes), 0, "no actual cause for harm=0")
assert_equal(override_observed, 2, "override produces harm")
assert_true(override_replay["all_verified"], "override episode replays")
assert_true(any(c.variables == ("speed",) for c in override_causes.causes), "speed is an actual cause of override harm")
assert_equal(override_cf["values"], [0], "stopping counterfactually prevents harm")
assert_true(override_causal_verification["valid"], "override causal explanation verifies")
assert_true(certificate_report["verified"], "override cause certificate verifies")
assert_true(completeness_report["verified"], "override cause set completeness verifies")
assert_true(cf_verification["valid"], "nominal counterfactual explanation verifies")
assert_true(override_cf_verification["valid"], "override counterfactual explanation verifies")
assert_true(override_accountability["causal_responsibility"] is not None, "override accountability records causal responsibility")
assert_equal(override_accountability_explanation.verification_status, "VERIFIED", "override accountability explanation is verified")
assert_equal(incomplete.status.value, "INCONCLUSIVE", "incomplete information is inconclusive without fallback")
assert_true(conservative.decision is not None and conservative.decision.abstained, "conservative fallback abstains")
assert_equal(recovered.status.value, "COMPLETE", "recovery restores complete reasoning")
assert_equal(recovered.decision.selected.action_id, "stop", "recovered context selects stop")
print("all flagship assertions passed")
'''),
    ] + footer(
        "The flagship episode is complete and reproducible.  In the nominal "
        "branch, stop is recommended and executed; harm is 0 and no actual cause "
        "is found for a non-event.  In the override branch, the operator executes "
        "continue; harm is 2, speed is an actual cause, stopping counterfactually "
        "prevents harm, the certificate and completeness checks verify, and the "
        "episode replays.  In the incomplete branch, the fast path is "
        "INCONCLUSIVE; a conservative fallback is explicit and abstains; recovery "
        "restores a complete decision.",
        "The scenario is simulated.  The causal model is deterministic.  The "
        "certificate proves a positive witness and bounded completeness, not "
        "real-world causation.  The accountability layer is tamper-evident, not "
        "authenticating.  Causal responsibility is not legal, ethical or moral "
        "responsibility.  The incomplete branch has no executed action; this is "
        "an explicit limitation, not fabricated evidence.",
        "Integrate real execution events and sensor provenance; add digital "
        "signatures; model institutional responsibility; connect to ROS 2 in a "
        "later phase.",
        "JIMINY can support a complete, inspectable and reproducible decision "
        "episode from norms and arguments through causal prediction, decision, "
        "execution, retrospective analysis, certificates, verification and "
        "accountability.  The three branches show nominal, override and "
        "incomplete-information behaviour without hiding unsupported steps.\n\n"
        "### Non-substitutability summary\n\n"
        "| Question | Layer | What it does not provide |\n"
        "|---|---|---|\n"
        "| Which action is normatively required or permitted? | JIMINY normative reasoning | It does not prove causation or argument defeat structure. |\n"
        "| Which arguments survive attacks and defeats? | ASPIC+ argumentation | It does not prove causal truth or select a robot action by itself. |\n"
        "| What would happen under an intervention? | Causal SCM | It does not decide which outcome is normatively acceptable. |\n"
        "| Which action should be selected under explicit criteria? | Decision engine | It does not establish normative truth or causal identification. |\n"
        "| What happened and why? | Accountability, explanation and verification | It does not replace the decision procedure or the causal model. |\n"
        "| How should the reasoning be inspected? | Visualization | It does not add reasoning semantics. |\n\n"
        "No single layer substitutes for the others; the flagship demonstrates "
        "their composition and their distinct evidence.",
        "- Liao, Pardo, Slavkovik, van der Torre (2023), *The Jiminy Advisor*, JAIR.\n"
        "- `JIMINY_PHASE_VIB_REPORT.md`.\n"
        "- `docs/JIMINY_ACCOUNTABILITY_MODEL.md`.\n"
        "- `docs/JIMINY_VERIFICATION_ARCHITECTURE.md`.\n"
        "- `notebooks/scenarios/multirobot_security.py`.",
    )
    write_notebook("10_case_studies/05_autonomous_robot_accountability.ipynb", cells, category="standard")


if __name__ == "__main__":
    notebook_flagship()


# ---------------------------------------------------------------------------
# 11 — scientific evaluation
# ---------------------------------------------------------------------------


def notebook_evaluation_ablation_policies():
    cells = header(
        "Scientific evaluation: ablation and decision-policy comparison",
        "Phase VI-C must reproduce or extend the existing scientific evaluation "
        "without overwriting historical results.  This notebook displays the "
        "preserved Phase VI/VI-B artifacts, runs a new small ablation on the "
        "persisted scenarios, and compares decision policies on identical inputs.",
        "Do additional reasoning stages change decision outcomes?  Do different "
        "policies select different actions?  What is historical evidence and what "
        "is newly executed evidence?",
        "- Load historical ablation and decision artifacts.\n"
        "- Run a new C0/C3/C4/C5 ablation on the persisted scenarios.\n"
        "- Compare policies on identical inputs.\n"
        "- Report negative and non-significant results.\n"
        "- Keep historical and new results separate.",
        "- Evaluation harness (C0-C5).\n"
        "- Decision-policy interface.\n"
        "- Historical artifact preservation.\n"
        "- Reproducible tables and plots.",
        "The Phase VI ablation used 90 generated scenarios; Phase VI-B added a "
        "controlled ablation.  The persisted Phase V scenarios are ten "
        "deterministic scenarios.  A new run on ten scenarios is a "
        "reproducibility check, not a population estimate.  Policies are "
        "engineering orderings, not normative theories.",
    )
    cells += [
        md("## 8. Scenario definition\n\nHistorical artifacts and the ten "
           "persisted scenarios."),
        code(r'''
import json
from pathlib import Path
from jiminy_notebook import REPO_ROOT

historical_paths = [
    REPO_ROOT / "experiments/raw_results/ablation_summary.json",
    REPO_ROOT / "experiments/raw_results/phase_vib/controlled_ablation.json",
    REPO_ROOT / "experiments/raw_results/phase_vib/decision_eval_vib.json",
]
for path in historical_paths:
    assert path.exists(), f"missing historical artifact: {path.relative_to(REPO_ROOT)}"
historical_ablation = json.load(open(historical_paths[0]))
historical_controlled = json.load(open(historical_paths[1]))
historical_decision = json.load(open(historical_paths[2]))
print("historical ablation scenarios:", historical_ablation["scenario_count"])
print("historical controlled configurations:", sorted(historical_controlled["summary"]))
print("historical decision experiment:", historical_decision["experiment_id"])
'''),
    ] + assumptions(
        "Historical results are preserved artifacts, not rerun.  New results are "
        "executed in this notebook with a recorded seed.  The ten-scenario set is "
        "small; no statistical-significance claim is made.  The scenarios are "
        "simulated."
    ) + [
        md("## 10. Knowledge representation\n\nHistorical ablation summary and "
           "controlled-ablation summary."),
        code(r'''
historical_rows = []
for config in sorted(historical_ablation["summaries"]):
    s = historical_ablation["summaries"][config]
    historical_rows.append((config, s["scenarios"], s["runs"], s["errors"], s["mean_norm_compliance"], s["median_duration_seconds"]))
display_table(["config", "scenarios", "runs", "errors", "mean norm compliance", "median duration (s)"], historical_rows)

controlled_rows = []
for config in sorted(historical_controlled["summary"]):
    s = historical_controlled["summary"][config]
    controlled_rows.append((config, s["applicable"], s["not_applicable"], s["information_regime"], s["abstention_rate"], s["normatively_acceptable_selected_rate"]))
display_table(["config", "applicable", "not applicable", "regime", "abstention", "norm. acceptable (selected)"], controlled_rows)
'''),
        md("## 11. Step-by-step reasoning — new ablation run"),
        code(r'''
import shutil
import tempfile
import time
from jiminy.evaluation import EvaluationHarness, ExperimentConfig

new_results = {}
for config in ("C0", "C3", "C4", "C5"):
    started = time.perf_counter()
    output_dir = tempfile.mkdtemp(prefix=f"phase-vic-{config}-")
    harness = EvaluationHarness(ExperimentConfig(
        experiment_id=f"phase-vic-notebook-{config}",
        configuration=config,
        scenario_dir=str(REPO_ROOT / "scenarios/phase_v"),
        output_dir=output_dir,
        seed=0,
        repeat=1,
    ))
    try:
        result = harness.run()
        new_results[config] = result
        print(config, "records:", len(result["records"]), "errors:", sum(1 for r in result["records"] if r.get("errors")),
              "elapsed:", round(time.perf_counter() - started, 4), "s")
    finally:
        shutil.rmtree(output_dir, ignore_errors=True)
'''),
        md("## 12. Intermediate results — new vs historical"),
        code(r'''
new_rows = []
for config, result in new_results.items():
    s = result["summary"]
    new_rows.append((config, s["scenarios"], s["errors"], s["mean_reasoning_completeness"], s["decision_selected_count"], s["decision_abstention_count"], s["median_duration_seconds"]))
display_table(["config", "scenarios", "errors", "mean completeness", "selected", "abstained", "median duration (s)"], new_rows)
print("Historical Phase VI ablation used 90 scenarios; the new run uses the 10 persisted scenarios.")
'''),
        md("## 13. Final results — policy comparison on identical inputs"),
        code(r'''
from jiminy_notebook import load_phase_v_scenario
from jiminy.engine import Jiminy
from jiminy.decision import DecisionEngine
from jiminy.decision.policies import all_policy_metadata

scenario_ids = [
    "obstacle_avoidance", "hri_handover", "sensor_failure", "conflicting_stakeholders",
    "emergency_stop", "conflicting_objectives", "multiple_causes", "preventive_intervention",
    "norm_violation_without_harm", "harm_without_norm_violation",
]
scenarios = {sid: load_phase_v_scenario(f"scenarios/phase_v/{sid}.yaml") for sid in scenario_ids}
policies = sorted(all_policy_metadata())

policy_rows = []
policy_summary = {}
for policy in policies:
    selected = 0
    abstained = 0
    selected_violations = []
    selected_harm = []
    for sid, s in scenarios.items():
        jim = Jiminy(list(s.norms), dict(s.contrariness), {}, base_priorities=dict(s.base_priorities))
        engine = DecisionEngine(jim, s.model, dict(s.exogenous), stakeholder_authority=dict(s.stakeholder_authority), risk=dict(s.risk))
        baseline = s.model.evaluate(exogenous=dict(s.exogenous))[s.outcome_variable]
        d = engine.decide(list(s.candidate_actions), policy=policy, baseline_outcome=baseline, outcome_variable=s.outcome_variable)
        if d.selected is not None:
            selected += 1
            selected_violations.append(d.selected_criteria.violations)
            selected_harm.append(s.model.evaluate(exogenous=dict(s.exogenous), interventions=d.selected.interventions)[s.outcome_variable])
        else:
            abstained += 1
    policy_summary[policy] = {
        "selected": selected,
        "abstained": abstained,
        "mean_violations": (sum(selected_violations) / len(selected_violations)) if selected_violations else None,
        "mean_harm": (sum(selected_harm) / len(selected_harm)) if selected_harm else None,
    }
    policy_rows.append((policy, selected, abstained, policy_summary[policy]["mean_violations"], policy_summary[policy]["mean_harm"]))
display_table(["policy", "selected", "abstained", "mean violations (selected)", "mean predicted harm (selected)"], policy_rows)

print("\nhistorical decision by_policy:")
hist_rows = []
for policy, data in sorted(historical_decision["by_policy"].items()):
    hist_rows.append((policy, data["records"], data["abstention"]["rate"], data["normatively_acceptable_selected"]["rate"]))
display_table(["policy", "records", "abstention", "norm. acceptable (selected)"], hist_rows)
'''),
        md("## 14. Visualization\n\nA bar chart of selected and abstained counts for "
           "the new policy comparison."),
        code(r'''
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from jiminy_notebook import GENERATED_ASSETS_DIR

folder = GENERATED_ASSETS_DIR / "11_scientific_evaluation"
folder.mkdir(parents=True, exist_ok=True)
fig, ax = plt.subplots(figsize=(9, 4))
x = range(len(policies))
selected_counts = [policy_summary[p]["selected"] for p in policies]
abstained_counts = [policy_summary[p]["abstained"] for p in policies]
ax.bar(x, selected_counts, label="selected", color="#4c72b0")
ax.bar(x, abstained_counts, bottom=selected_counts, label="abstained", color="#dd8452")
ax.set_xticks(list(x))
ax.set_xticklabels(policies, rotation=45, ha="right", fontsize=8)
ax.set_ylabel("scenarios (n=10)")
ax.set_title("Decision outcomes by policy on identical scenarios")
ax.legend()
fig.tight_layout()
path = folder / "policy_comparison.svg"
fig.savefig(path)
plt.close(fig)
from IPython.display import SVG, display
display(SVG(filename=str(path)))
print("figure:", path.relative_to(GENERATED_ASSETS_DIR))
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(historical_ablation["scenario_count"], 90, "historical ablation is the 90-scenario artifact")
assert_equal(len(new_results), 4, "four new configurations were executed")
assert_true(all(len(r["records"]) == 10 for r in new_results.values()), "new runs cover ten scenarios")
assert_true(all(sum(1 for rec in r["records"] if rec.get("errors")) == 0 for r in new_results.values()), "new runs have no errors")
assert_equal(len(policies), len(all_policy_metadata()), "all policies were compared")
assert_true(policy_summary["pareto_unique"]["abstained"] >= 1, "pareto_unique abstains on at least one scenario")
assert_true(policy_summary["lexicographic"]["selected"] == 10, "lexicographic selects on all ten scenarios")
assert_true(policy_summary["pareto_unique"]["selected"] != policy_summary["lexicographic"]["selected"], "policies differ")
print("all assertions passed")
'''),
    ] + footer(
        "The historical 90-scenario ablation is preserved and distinguished from "
        "the new ten-scenario reproducibility run.  The policy comparison shows "
        "that policy choice changes selection and abstention.  The new run is "
        "small and descriptive; it is not a population estimate.",
        "Historical and new results use different scenario sets and adapters.  "
        "No statistical-significance claim is made.  Policies are engineering "
        "orderings.  The scenarios are simulated.",
        "Run the larger generated scenario set; add confidence intervals; "
        "pre-register the protocol; compare on real traces.",
        "The evaluation harness is reproducible and the policy comparison is "
        "transparent.  Negative and non-significant results are reported.",
        "- `JIMINY_EXPERIMENTAL_RESULTS.md`.\n"
        "- `JIMINY_PHASE_VIB_EXPERIMENTAL_RESULTS.md`.\n"
        "- `experiments/README.md`.",
    )
    write_notebook("11_scientific_evaluation/01_ablation_and_policy_comparison.ipynb", cells, category="long")


def notebook_evaluation_runtime():
    cells = header(
        "Scientific evaluation: runtime performance of fast and deep reasoning",
        "Runtime performance is a descriptive measurement, not a hard real-time "
        "guarantee.  This notebook reproduces a small runtime evaluation on the "
        "persisted scenarios, compares it with the preserved Phase VI-B results, "
        "and reports negative or inconclusive outcomes.",
        "How long do fast decisions and deep retrospective analyses take on the "
        "persisted scenarios?  How do the new measurements compare with the "
        "historical ones?",
        "- Load historical runtime results.\n"
        "- Measure fast and deep paths on ten scenarios.\n"
        "- Report median, mean, p95 and maximum.\n"
        "- Compare historical and new measurements.\n"
        "- State non-guarantees.",
        "- Reasoning coordinator.\n"
        "- Fast/deep paths and budgets.\n"
        "- Timing statistics.\n"
        "- Historical artifact preservation.",
        "The fast path performs prospective reasoning; the deep path performs "
        "retrospective analysis.  The historical Phase VI-B evaluation used ten "
        "base scenarios, three repetitions and one warm-up run.  The new run "
        "uses the same persisted scenarios and a smaller protocol; it is a "
        "reproducibility check, not a benchmark.",
    )
    cells += [
        md("## 8. Scenario definition\n\nHistorical runtime artifact and ten "
           "persisted scenarios."),
        code(r'''
import json
import statistics
from pathlib import Path
from jiminy_notebook import REPO_ROOT, load_phase_v_scenario

historical_runtime_path = REPO_ROOT / "experiments/raw_results/phase_vib/runtime_eval.json"
assert historical_runtime_path.exists(), "missing historical runtime artifact"
historical_runtime = json.load(open(historical_runtime_path))
print("historical modes:", sorted(historical_runtime["summary"]))
print("historical methodology:", historical_runtime["methodology"])

scenario_ids = [
    "obstacle_avoidance", "hri_handover", "sensor_failure", "conflicting_stakeholders",
    "emergency_stop", "conflicting_objectives", "multiple_causes", "preventive_intervention",
    "norm_violation_without_harm", "harm_without_norm_violation",
]
scenarios = {sid: load_phase_v_scenario(f"scenarios/phase_v/{sid}.yaml") for sid in scenario_ids}
'''),
    ] + assumptions(
        "The measurements are descriptive, single-machine and include notebook "
        "overhead.  They are not hard real-time guarantees.  The deep path is "
        "requested without the blame stage because blame requires an explicit "
        "prior.  The scenarios are simulated."
    ) + [
        md("## 10. Knowledge representation\n\nHistorical latency summary."),
        code(r'''
hist_rows = []
for mode in sorted(historical_runtime["summary"]):
    s = historical_runtime["summary"][mode]
    hist_rows.append((mode, s["scenarios"], s["decision_latency"]["median"], s["explanation_latency"]["median"], s["retrospective_latency"]["median"], s["deadline_misses"], s["resource_limit_events"]))
display_table(["mode", "scenarios", "decision median (s)", "explanation median (s)", "retrospective median (s)", "deadline misses", "resource-limit events"], hist_rows)
'''),
        md("## 11. Step-by-step reasoning — new measurements"),
        code(r'''
import time
from jiminy.reasoning import ReasoningCoordinator, ReasoningBudget

fast_times = []
deep_times = []
statuses = []
for sid, scenario in scenarios.items():
    coordinator = ReasoningCoordinator(scenario, budget=ReasoningBudget(max_causal_worlds=1000))
    # warm-up
    warm = coordinator.fast_decide()
    started = time.perf_counter()
    fast = coordinator.fast_decide()
    fast_times.append(time.perf_counter() - started)
    started = time.perf_counter()
    deep = coordinator.deep_analyze(
        fast.decision,
        stages=("actual_causes", "counterfactuals", "responsibility", "certificate", "accountability", "replay"),
    )
    deep_times.append(time.perf_counter() - started)
    statuses.append((sid, fast.status.value, deep.status.value))
print("fast statuses:", sorted({s[1] for s in statuses}))
print("deep statuses:", sorted({s[2] for s in statuses}))
'''),
        md("## 12. Intermediate results — statistics"),
        code(r'''
def stats(values):
    ordered = sorted(values)
    return {
        "median": statistics.median(ordered),
        "mean": statistics.mean(ordered),
        "p95": ordered[int(round(0.95 * (len(ordered) - 1)))],
        "max": max(ordered),
        "stdev": statistics.stdev(ordered) if len(ordered) > 1 else 0.0,
    }

fast_stats = stats(fast_times)
deep_stats = stats(deep_times)
display_table(["path", "median (s)", "mean (s)", "p95 (s)", "max (s)", "stdev (s)"], [
    ("fast", fast_stats["median"], fast_stats["mean"], fast_stats["p95"], fast_stats["max"], fast_stats["stdev"]),
    ("deep", deep_stats["median"], deep_stats["mean"], deep_stats["p95"], deep_stats["max"], deep_stats["stdev"]),
])
print("historical fast decision median:", historical_runtime["summary"]["fast"]["decision_latency"]["median"])
print("historical deep retrospective median:", historical_runtime["summary"]["deep"]["retrospective_latency"]["median"])
'''),
        md("## 13. Final results — comparison and negative results"),
        code(r'''
print("comparison:")
print("  new fast median:", fast_stats["median"], "s")
print("  historical fast median:", historical_runtime["summary"]["fast"]["decision_latency"]["median"], "s")
print("  new deep median:", deep_stats["median"], "s")
print("  historical deep retrospective median:", historical_runtime["summary"]["deep"]["retrospective_latency"]["median"], "s")
print("negative/inconclusive results:")
print("  - deep path includes several stages; the historical retrospective measurement is not directly identical")
print("  - no hard real-time guarantee; single machine; notebook overhead included")
print("  - statuses:", sorted({s[2] for s in statuses}))
'''),
        md("## 14. Visualization\n\nLatency comparison plot."),
        code(r'''
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from jiminy_notebook import GENERATED_ASSETS_DIR

folder = GENERATED_ASSETS_DIR / "11_scientific_evaluation"
folder.mkdir(parents=True, exist_ok=True)
fig, ax = plt.subplots(figsize=(7, 4))
labels = ["fast", "deep"]
values = [fast_stats["median"], deep_stats["median"]]
ax.bar(labels, values, color=["#4c72b0", "#dd8452"])
ax.set_ylabel("median latency (s)")
ax.set_title("New runtime measurements (ten scenarios)")
for index, value in enumerate(values):
    ax.text(index, value, f"{value:.6f}", ha="center", va="bottom", fontsize=8)
fig.tight_layout()
path = folder / "runtime_comparison.svg"
fig.savefig(path)
plt.close(fig)
from IPython.display import SVG, display
display(SVG(filename=str(path)))
print("figure:", path.relative_to(GENERATED_ASSETS_DIR))
'''),
        md("## 15. Validation through assertions"),
        code(r'''
assert_equal(len(fast_times), 10, "ten fast measurements")
assert_equal(len(deep_times), 10, "ten deep measurements")
assert_true(all(t > 0 for t in fast_times + deep_times), "measured times are positive")
assert_true(fast_stats["median"] < 1.0, "fast median is below one second on this machine")
assert_true(all(status[1] == "COMPLETE" for status in statuses), "fast path completes on all ten scenarios")
assert_true(all(status[2] in {"COMPLETE", "INCONCLUSIVE"} for status in statuses), "deep path reports COMPLETE or INCONCLUSIVE")
assert_true(any(status[2] == "INCONCLUSIVE" for status in statuses), "at least one deep analysis is explicitly INCONCLUSIVE")
assert_true(historical_runtime["methodology"]["hard_real_time_guarantees"] is False, "historical artifact states no hard real-time guarantee")
print("all assertions passed")
'''),
    ] + footer(
        "The new measurements are in the same order of magnitude as the "
        "historical fast/deep results.  The deep path is slower because it "
        "performs retrospective analysis.  No hard real-time guarantee is "
        "claimed, and the comparison is descriptive.",
        "Single machine, notebook overhead, small scenario set, no load/jitter "
        "measurement.  The deep protocol is not identical to the historical "
        "protocol.  The scenarios are simulated.",
        "Measure on the target hardware; add repetitions and confidence "
        "intervals; measure jitter under load; add process isolation.",
        "The runtime evaluation is reproducible and honest about its scope.  "
        "Negative and inconclusive results are reported.",
        "- `JIMINY_RUNTIME_READINESS_REPORT.md`.\n"
        "- `JIMINY_PHASE_VIB_EXPERIMENTAL_RESULTS.md`.\n"
        "- `docs/JIMINY_REASONING_BUDGETS.md`.",
    )
    write_notebook("11_scientific_evaluation/02_runtime_performance.ipynb", cells, category="long")


if __name__ == "__main__":
    notebook_evaluation_ablation_policies()
    notebook_evaluation_runtime()
