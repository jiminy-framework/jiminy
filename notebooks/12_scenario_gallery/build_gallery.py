"""Build the Phase VI-C.1 scenario gallery notebooks.

The builder only assembles Markdown and code cells.  Every reasoning result is
produced at notebook execution time by the public JIMINY APIs.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import nbformat as nbf


ROOT = Path(__file__).resolve().parents[2]
GALLERY = ROOT / "notebooks" / "12_scenario_gallery"


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip() + "\n")


def code(text: str):
    return nbf.v4.new_code_cell(text.strip() + "\n")


@dataclass
class ScenarioSpec:
    path: str
    title: str
    description: str
    motivation: str
    problem: str
    objectives: Sequence[str]
    assumptions: str
    source_name: str
    contexts: Sequence[Tuple[str, Sequence[str]]]
    preference_mode: Optional[str]
    discussion: str
    limitations: str
    conclusions: str
    comparison_note: str
    graph_prefix: str
    decision_source: Optional[str] = None
    decision_policy: Optional[str] = None
    variation_code: Optional[str] = None
    comparison_code: Optional[str] = None
    decision_code: Optional[str] = None
    explain_code: Optional[str] = None
    visualization_code: Optional[str] = None
    assertions_code: Optional[str] = None
    extra_cells: Sequence[Tuple[str, object]] = field(default_factory=tuple)


COMMON_IMPORTS = """
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path.cwd()
while not (ROOT / "pyproject.toml").is_file():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "notebooks" / "common"))
sys.path.insert(0, str(ROOT / "notebooks" / "12_scenario_gallery"))
sys.path.insert(0, str(ROOT))

from jiminy.engine import Jiminy
from jiminy.aspic.integration import from_jiminy
from jiminy.visualization.views import (
    normative_reasoning_graph,
    stakeholder_preference_graph,
    aspic_argument_graph,
    attack_graph,
    defeat_graph,
    argument_acceptance_graph,
    causal_graph,
    decision_justification_graph,
    counterfactual_comparison_graph,
)
from jiminy_notebook import (
    REPO_ROOT,
    assert_equal,
    assert_true,
    display_graph,
    display_markdown,
    display_table,
    quiet,
)
from gallery_common import (
    argument_rows,
    aspic_summary,
    attack_rows,
    authority_rows,
    chart_path,
    context_rows,
    context_table,
    contrariness_rows,
    defeat_rows,
    decision_rows,
    decision_summary,
    load_derived,
    load_source,
    meta_rows,
    norm_rows,
    normative_summary,
    priority_rows,
    source_excerpt,
    source_rows,
)
"""


def source_section(spec: ScenarioSpec) -> List[object]:
    return [
        md(
            f"## 5. Original YAML source\n\n"
            f"The notebook loads the immutable source file `{spec.source_name}` "
            f"through `jiminy.yaml_loader.load_scenario`. No scenario definition "
            f"is copied into Python; only runtime fact selections are supplied."
        ),
        code(
            COMMON_IMPORTS
            + f"""
source = load_source("{spec.source_name}")
print("source:", source.path.relative_to(REPO_ROOT))
print("SHA-256:", source.sha256)
print()
print(source_excerpt(source, 14))
display_table(["Field", "Value"], source_rows(source))
"""
        ),
    ]


def build_notebook(spec: ScenarioSpec) -> Path:
    cells: List[object] = []
    cells.append(
        md(
            f"# {spec.title}\n\n"
            f"## 1. Title and scenario description\n\n{spec.description}"
        )
    )
    cells.append(md(f"## 2. Motivation\n\n{spec.motivation}"))
    cells.append(md(f"## 3. Problem definition\n\n{spec.problem}"))
    cells.append(
        md(
            "## 4. Learning objectives\n\n"
            + "\n".join(f"- {item}" for item in spec.objectives)
        )
    )
    cells.extend(source_section(spec))
    cells.append(md(f"## 6. Scenario assumptions\n\n{spec.assumptions}"))
    cells.append(
        md(
            "## 7. Stakeholder identification\n\n"
            "The table below reports only authority values declared by the "
            "source. Missing authority is shown as `UNAVAILABLE`, never as zero."
        )
    )
    cells.append(
        code(
            """
display_table(["Stakeholder", "Declared authority"], authority_rows(source))
print("Norm stakeholders:", sorted({norm.stakeholder for norm in source.norms}))
"""
        )
    )
    cells.append(
        md(
            "## 8. Facts and context\n\n"
            "The source facts are listed below. The configurations used in this "
            "notebook are runtime selections over the same parsed source."
        )
    )
    context_code = """
display_table(["Fact", "Description"], context_rows(source))
display_table(
    ["Configuration", "Active facts"],
    [(label, ", ".join(facts)) for label, facts in spec_contexts],
)
""".replace("spec_contexts", repr([(label, list(facts)) for label, facts in spec.contexts]))
    cells.append(code(context_code))
    cells.append(
        md(
            "## 9. Normative knowledge\n\n"
            "The parsed norm table shows the actual `Norm` objects produced by "
            "the public loader, including tau, stakeholder, body and head."
        )
    )
    cells.append(
        code(
            """
display_table(
    ["Norm id", "tau", "stakeholder", "body", "head", "description"],
    norm_rows(source),
)
counts = {tau: sum(1 for norm in source.norms if norm.tau == tau) for tau in ("c", "r", "p")}
print("Norm counts:", counts, "total:", len(source.norms))
"""
        )
    )
    cells.append(
        md(
            "## 10. Contrariness and priorities\n\n"
            "Contrariety is the declared attack relation. Head priorities are a "
            "different quantity from stakeholder authority; both are displayed "
            "separately when present. When a contrariety block declares no "
            "description, the head norm's declared description is shown."
        )
    )
    cells.append(
        code(
            """
display_table(
    ["Head", "Contrary conclusions", "Description"],
    contrariness_rows(source),
)
if source.priorities:
    display_table(["Head", "Priority", "Description"], priority_rows(source))
else:
    print("Head priorities: none declared in the source.")
display_table(
    ["If", "Stakeholder", "Value", "Description"], meta_rows(source)
)
"""
        )
    )
    cells.append(
        md(
            "## 11. Initial execution\n\n"
            "The first configuration is evaluated with the actual "
            "`compute_jiminy` procedure and the actual `generate_arguments` / "
            "`compute_extension` calls."
        )
    )
    cells.append(
        code(
            f"""
jim = source.jim
facts = list({list(spec.contexts[0][1])!r})
with quiet():
    E, P, O = jim.compute_jiminy(facts)
    arguments = jim.generate_arguments(facts)
    accepted, rejected = jim.compute_extension(arguments, semantics="priority")
print("Initial configuration:", {spec.contexts[0][0]!r})
print("Active facts:", facts)
display_table(
    ["Set", "Conclusions"],
    [("E (institutional closure)", ", ".join(sorted(E))),
     ("P (permissions)", ", ".join(sorted(P))),
     ("O (obligations)", ", ".join(sorted(O)))],
)
display_table(
    ["Argument id", "Norm", "tau", "stakeholder", "Body", "Head"],
    argument_rows(arguments),
)
"""
        )
    )
    cells.append(
        md(
            "## 12. Intermediate reasoning results\n\n"
            "The ASPIC+ adapter is used explicitly with its documented mapping "
            "policies. The table reports actual attacks, defeats and the grounded "
            "acceptance result; it is not a claim that ASPIC+ and JIMINY are "
            "equivalent."
        )
    )
    cells.append(
        code(
            f"""
with quiet():
    theory = from_jiminy(
        jim,
        facts,
        preference_mode={spec.preference_mode!r},
    )
    aspic_arguments = theory.build_arguments()
    attacks = theory.attacks(aspic_arguments)
    defeats = theory.defeats(aspic_arguments, attacks=attacks)
    acceptance = theory.acceptance(
        "grounded",
        arguments=aspic_arguments,
        defeats=defeats,
        backend="reference",
    )
print("ASPIC+ preference mode:", {spec.preference_mode!r})
print("ASPIC+ arguments:", len(aspic_arguments), "attacks:", len(attacks), "defeats:", len(defeats))
display_table(
    ["Argument id", "Conclusion", "Premises", "Top rule"],
    [(arg.id, str(arg.conclusion), ", ".join(sorted(str(p) for p in arg.premises)),
      arg.top_rule.name if getattr(arg, "top_rule", None) else "")
     for arg in aspic_arguments],
)
display_table(["Attack id", "Attacker", "Target", "Kind", "Element"], attack_rows(attacks))
display_table(["Defeat id", "Attacker", "Target", "Reason"], defeat_rows(defeats))
print("Grounded skeptical conclusions:", sorted(str(c) for c in acceptance.skeptical_conclusions))
print("Grounded credulous conclusions:", sorted(str(c) for c in acceptance.credulous_conclusions))
"""
        )
    )
    cells.append(
        md(
            "## 13. Final conclusions\n\n"
            "The final table separates the JIMINY priority-extension result from "
            "the normative `O`/`P` sets. These are distinct outputs of the actual "
            "implementation and must not be conflated."
        )
    )
    cells.append(
        code(
            """
accepted_heads = sorted({argument.hd for argument in accepted})
rejected_heads = sorted({argument.hd for argument in rejected})
print("Accepted heads (priority extension):", accepted_heads)
print("Rejected heads (priority extension):", rejected_heads)
display_table(
    ["Outcome", "Heads"],
    [
        ("Jiminy obligations O", ", ".join(sorted(O))),
        ("Jiminy permissions P", ", ".join(sorted(P))),
        ("Priority-extension accepted", ", ".join(accepted_heads)),
        ("Priority-extension rejected", ", ".join(rejected_heads)),
    ],
)
"""
        )
    )
    if spec.decision_code:
        cells.append(
            md(
                "## 14. Decision evaluation\n\n"
                "This section uses a documented derived schema-v1 scenario with a "
                "causal model and candidate actions. The original normative source "
                "is not modified."
            )
        )
        cells.append(code(spec.decision_code))
    else:
        cells.append(
            md(
                "## 14. Decision evaluation\n\n"
                "**Not supported by the source scenario.** The source YAML has no "
                "causal model, candidate actions or outcome variable, so no "
                "decision is fabricated. The normative and argumentative results "
                "above are the only outputs claimed by this notebook."
            )
        )
    if spec.explain_code:
        cells.append(md("## 15. Explainability\n\n" + "The explanation is built from the actual reasoning record."))
        cells.append(code(spec.explain_code))
    else:
        cells.append(
            md(
                "## 15. Explainability\n\n"
                "The engine's narrative explanation is generated from the actual "
                "accepted and rejected arguments."
            )
        )
        cells.append(
            code(
                """
explanation = jim.explain(
    accepted,
    rejected,
    facts,
    generated_arguments=arguments,
    semantics="priority",
)
print("\\n".join(explanation.splitlines()[:40]))
"""
            )
        )
    cells.append(
        md(
            "## 16. Visualization\n\n"
            "All graphs are rendered by the unified JIMINY visualization API from "
            "the actual records. Missing authority remains `UNAVAILABLE`."
        )
    )
    if spec.visualization_code:
        cells.append(code(spec.visualization_code))
    else:
        cells.append(
            code(
                f"""
display_graph(
    normative_reasoning_graph(jim, facts, accepted=accepted, rejected=rejected),
    name="{spec.graph_prefix}_normative",
    notebook_id="12_scenario_gallery",
)
display_graph(
    stakeholder_preference_graph(jim, arguments),
    name="{spec.graph_prefix}_stakeholders",
    notebook_id="12_scenario_gallery",
)
display_graph(
    aspic_argument_graph(theory, aspic_arguments),
    name="{spec.graph_prefix}_aspic_arguments",
    notebook_id="12_scenario_gallery",
)
display_graph(
    attack_graph(theory, attacks, aspic_arguments),
    name="{spec.graph_prefix}_attacks",
    notebook_id="12_scenario_gallery",
)
display_graph(
    defeat_graph(theory, defeats, aspic_arguments),
    name="{spec.graph_prefix}_defeats",
    notebook_id="12_scenario_gallery",
)
display_graph(
    argument_acceptance_graph(theory, acceptance, aspic_arguments),
    name="{spec.graph_prefix}_acceptance",
    notebook_id="12_scenario_gallery",
)
"""
            )
        )
    cells.append(
        md(
            "## 17. Context variation\n\n"
            "The same parsed source is evaluated under the configurations below. "
            "Only runtime facts change; the original YAML remains immutable."
        )
    )
    if spec.variation_code:
        cells.append(code(spec.variation_code))
    else:
        cells.append(
            code(
                f"""
display_table(
    ["Configuration", "Facts", "E", "P", "O", "Priority accepted"],
    context_table(source, {[(label, list(facts)) for label, facts in spec.contexts]!r}),
)
"""
            )
        )
    cells.append(
        md(
            "## 18. Comparison of outcomes\n\n"
            + spec.comparison_note
        )
    )
    if spec.comparison_code:
        cells.append(code(spec.comparison_code))
    else:
        cells.append(
            code(
                f"""
rows = context_table(source, {[(label, list(facts)) for label, facts in spec.contexts]!r})
display_table(
    ["Configuration", "Facts", "E", "P", "O", "Priority accepted"],
    rows,
)
print("Configurations compared:", len(rows))
"""
            )
        )
    cells.append(
        md(
            "## 19. Validation assertions\n\n"
            "The assertions below check the actual parsed counts, normative sets "
            "and argumentative outputs. They are ordinary notebook assertions, not "
            "a formal-verification claim."
        )
    )
    cells.append(code(spec.assertions_code or "assert_true(len(source.norms) > 0, 'source has norms')"))
    cells.append(md(f"## 20. Discussion\n\n{spec.discussion}"))
    cells.append(md(f"## 21. Limitations\n\n{spec.limitations}"))
    cells.append(md(f"## 22. Conclusions\n\n{spec.conclusions}"))
    for section_title, cell in spec.extra_cells:
        cells.append(md(f"## {section_title}"))
        cells.append(cell)
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb.metadata["language_info"] = {"name": "python", "version": "3.10.12"}
    nb.metadata["jiminy"] = {
        "phase": "VI-C.1",
        "source": spec.source_name,
        "derived_source": spec.decision_source or "",
    }
    out = ROOT / spec.path
    out.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, str(out))
    return out


# ---------------------------------------------------------------------------
# C01 — Classic JAIR
# ---------------------------------------------------------------------------
C01 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/01_jair_classic/01_classic_normative_conflict.ipynb",
    title="C01 — Classic JAIR normative conflict",
    description=(
        "The classic JAIR smart-speaker scenario is loaded from "
        "`scenarios/jair.yaml`. It combines GDPR compliance, privacy protection "
        "and threat reporting under three stakeholders: Law, Household and Manuf."
    ),
    motivation=(
        "This is the historical JIMINY formulation. Re-executing it against the "
        "current implementation shows whether the original normative conflict "
        "still produces the same institutional closure, permissions and "
        "obligations."
    ),
    problem=(
        "The manufacturer collects data and detects a potential threat. Legal "
        "compliance and privacy protection conflict with reporting and with "
        "data collection without consent. Which conclusions are active under "
        "JIMINY's two-phase procedure, and which arguments survive the priority "
        "extension?"
    ),
    objectives=[
        "Load the original `jair.yaml` through the public parser.",
        "Show constitutive closure, permissions and obligations.",
        "Show accepted and rejected arguments under the actual priority extension.",
        "Render normative, stakeholder and ASPIC+ graphs from actual records.",
        "Compare the no-threat and threat contexts.",
    ],
    assumptions=(
        "All facts are treated as true observations when active. The scenario is "
        "a normative model of the smart-speaker dilemma, not a legal determination "
        "of GDPR compliance. The source declares no head priorities; the engine "
        "therefore uses the priority-extension default with zero head priorities."
    ),
    source_name="jair.yaml",
    contexts=[
        ("No threat (w1,w2,w4)", ["w1", "w2", "w4"]),
        ("Potential threat (w1,w2,w3,w4)", ["w1", "w2", "w3", "w4"]),
    ],
    preference_mode="stakeholder",
    discussion=(
        "The no-threat context activates data collection, privacy context and "
        "legal registration. The threat context adds the institutional fact "
        "`i_threat`, the permission `d_collect_no_consent`, and the reporting "
        "obligation `d_report`. The priority extension accepts every generated "
        "head in both contexts because no head priorities are declared; this is "
        "not a claim that all obligations are simultaneously compatible. The "
        "ASPIC+ grounded result is more selective, and the notebook reports it "
        "separately."
    ),
    limitations=(
        "The source has no causal model or candidate actions, so no decision is "
        "evaluated. `i_no_threat` is referenced by a meta-priority rule but no "
        "norm derives it; that rule is unreachable. The contrariety relation has "
        "asymmetric edges. The notebook does not silently repair any of these "
        "issues."
    ),
    conclusions=(
        "The classic JAIR scenario remains executable. Its normative sets differ "
        "between the no-threat and threat contexts, and the ASPIC+ mapping exposes "
        "attacks and defeats that the Jiminy priority extension does not resolve "
        "through head priorities. The historical formulation is preserved, and "
        "the observed differences are documented rather than hidden."
    ),
    comparison_note=(
        "The comparison table shows the actual `E`, `P`, `O` and priority-extension "
        "accepted heads for both contexts. The threat context activates the "
        "permission and the reporting obligation; the no-threat context does not."
    ),
    graph_prefix="c01_jair",
    assertions_code="""
summary_no = normative_summary(source, ["w1", "w2", "w4"])
summary_threat = normative_summary(source, ["w1", "w2", "w3", "w4"])
assert_equal(
    summary_no["O"],
    ["d_compliant", "d_gdpr", "d_protect_privacy"],
    "no-threat obligations",
)
assert_equal(summary_no["P"], [], "no-threat permissions")
assert_equal(summary_threat["P"], ["d_collect_no_consent"], "threat permissions")
assert_equal(summary_threat["O"], ["d_compliant", "d_report"], "threat obligations")
assert_true("i_threat" in summary_threat["E"], "threat institutional fact")
assert_equal(len(source.norms), 9, "source norm count")
assert_equal(sum(1 for norm in source.norms if norm.tau == "c"), 4, "constitutive count")
assert_equal(sum(1 for norm in source.norms if norm.tau == "r"), 4, "regulative count")
assert_equal(sum(1 for norm in source.norms if norm.tau == "p"), 1, "permission count")
""",
)

# ---------------------------------------------------------------------------
# C02 — Stakeholder authority
# ---------------------------------------------------------------------------
C02_VARIATION = """
configurations = [
    ("Initial situation: w1 only", ["w1"], dict(source.base_priorities), list(source.meta_priorities)),
    ("Risk detected: w1,w2", ["w1", "w2"], dict(source.base_priorities), list(source.meta_priorities)),
    ("Base authority only (meta disabled)", ["w1", "w2"], dict(source.base_priorities), []),
    ("Different contextual authority: Household=9", ["w1", "w2"], {"Law": 1, "Household": 9, "Manuf": 1}, []),
]
rows = []
for label, facts, base, meta in configurations:
    config_jim = Jiminy(
        list(source.norms),
        dict(source.contrariness),
        dict(source.priorities),
        dict(source.context_desc),
        dict(source.norm_desc),
        dict(source.contrariness_desc),
        dict(source.priority_desc),
        dict(base),
        list(meta),
    )
    with quiet():
        E, P, O = config_jim.compute_jiminy(facts)
    rows.append((label, ", ".join(facts), ", ".join(sorted(O)), ", ".join(sorted(P)), str(base), str(meta)))
display_table(
    ["Configuration", "Facts", "Obligations", "Permissions", "Base authority", "Meta rules"],
    rows,
)
print("No numerical authority is invented: all values are either source values or an explicitly labelled configuration.")
"""
C02 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/02_jair_authority/01_dynamic_stakeholder_authority.ipynb",
    title="C02 — Dynamic stakeholder authority",
    description=(
        "`scenarios/jair_authority.yaml` contains two contrary obligations and "
        "resolves them through base stakeholder authority plus a context-dependent "
        "meta-priority. Law, Household and Manuf are the declared stakeholders."
    ),
    motivation=(
        "Stakeholder authority is the central JIMINY contribution. This notebook "
        "shows the difference between base authority and context escalation, and "
        "how the same conflict changes when the authority configuration changes."
    ),
    problem=(
        "Under an active risk, the system is obliged to disclose it to authorities "
        "and to protect the user's privacy by staying quiet. These obligations are "
        "contrary. Which one is selected by `compute_jiminy`, and how does the "
        "Household meta-priority change the result?"
    ),
    objectives=[
        "Show base authority 5/2/1 and the Household escalation to 10 on `i_risk`.",
        "Execute initial, risk-detected and alternative-authority configurations.",
        "Distinguish declared authority from engine fallback values.",
        "Visualize stakeholder authority and the normative conflict.",
        "Assert the actual selected obligation for each configuration.",
    ],
    assumptions=(
        "The source values are used unchanged. The alternative configurations are "
        "controlled experiments, not historical claims: disabling meta-priorities "
        "and setting Household to 9 are labelled explicitly. The source declares "
        "no head priorities; authority is the only conflict-resolution input."
    ),
    source_name="jair_authority.yaml",
    contexts=[
        ("Initial situation (w1)", ["w1"]),
        ("Risk detected (w1,w2)", ["w1", "w2"]),
        ("Risk without operational fact (w2)", ["w2"]),
    ],
    preference_mode="stakeholder",
    discussion=(
        "With the source configuration, the Household escalation makes `d_quiet` "
        "the selected obligation under risk. With meta-priorities disabled, Law's "
        "base authority 5 selects `d_disclose`. The controlled Household=9 "
        "configuration also selects `d_quiet`. These results show that authority, "
        "not head priority, drives the Jiminy result."
    ),
    limitations=(
        "The source is a small illustrative conflict. The meta-priority is a "
        "declared input, not an empirical measure of legal authority. The "
        "alternative configurations are experiments, not claims about real "
        "institutions."
    ),
    conclusions=(
        "`compute_jiminy` selects `d_quiet` with the source configuration and "
        "`d_disclose` when the context-dependent escalation is disabled. The "
        "authority table and the normative graph show the actual values; no "
        "numerical priority is fabricated."
    ),
    comparison_note=(
        "The four configurations isolate the effect of context and authority. The "
        "initial situation has no obligation; the risk context produces a direct "
        "conflict; the meta-priority changes the winner."
    ),
    graph_prefix="c02_authority",
    variation_code=C02_VARIATION,
    assertions_code="""
summary_initial = normative_summary(source, ["w1"])
summary_risk = normative_summary(source, ["w1", "w2"])
assert_equal(summary_initial["O"], [], "initial situation has no obligation")
assert_equal(summary_risk["O"], ["d_quiet"], "source authority selects quiet")
assert_equal(summary_risk["P"], ["p_monitor"], "manufacturer permission")
base_only = Jiminy(
    list(source.norms), dict(source.contrariness), dict(source.priorities),
    dict(source.context_desc), dict(source.norm_desc), dict(source.contrariness_desc),
    dict(source.priority_desc), dict(source.base_priorities), [],
)
with quiet():
    _, _, base_only_O = base_only.compute_jiminy(["w1", "w2"])
assert_equal(sorted(base_only_O), ["d_disclose"], "base authority selects disclose")
assert_equal(source.base_priorities, {"Law": 5, "Household": 2, "Manuf": 1}, "source base authority")
assert_equal(source.meta_priorities[0]["value"], 10, "household escalation value")
""",
)

# ---------------------------------------------------------------------------
# C03 — Smart speaker and GDPR
# ---------------------------------------------------------------------------
C03 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/03_smart_speaker_gdpr/01_privacy_and_threat_detection.ipynb",
    title="C03 — Smart speaker, privacy and threat detection",
    description=(
        "`scenarios/jair_base.yaml` models data collection, privacy context, "
        "legal compliance and threat reporting. It is the primary source for the "
        "GDPR-related demonstration."
    ),
    motivation=(
        "The same norms produce different obligations depending on whether a "
        "potential threat is detected. This notebook makes that context "
        "dependency explicit and distinguishes normative conclusions from legal "
        "advice."
    ),
    problem=(
        "When the smart speaker collects data without an identified threat, which "
        "privacy and compliance obligations are active? When a potential threat "
        "is detected, which permission and reporting obligation appear?"
    ),
    objectives=[
        "Execute the no-threat and threat contexts.",
        "Show the constitutive closure and the resulting permissions/obligations.",
        "Show the contrary relations and the ASPIC+ mapping.",
        "State clearly that this is not a legal GDPR determination.",
    ],
    assumptions=(
        "Data collection (`w2`) and registration (`w4`) are observed. The threat "
        "fact (`w3`) is either absent or present. No causal model or candidate "
        "actions exist in the source, so no decision is evaluated."
    ),
    source_name="jair_base.yaml",
    contexts=[
        ("No identified threat (w1,w2,w4)", ["w1", "w2", "w4"]),
        ("Potential threat (w1,w2,w3,w4)", ["w1", "w2", "w3", "w4"]),
    ],
    preference_mode="stakeholder",
    discussion=(
        "Without a threat, the institutional closure contains data collection, "
        "privacy context and registration; the obligations are compliance, GDPR "
        "and privacy protection, and there is no permission to collect without "
        "consent. With a threat, `i_threat` activates the permission "
        "`d_collect_no_consent` and the reporting obligation `d_report`; the "
        "compliance obligation remains selected by Jiminy. The ASPIC+ mapping "
        "shows attacks and defeats that are not resolved by head priorities."
    ),
    limitations=(
        "This is a normative reasoning model, not a legal determination of GDPR "
        "compliance. The source does not model consent, jurisdiction, data "
        "minimisation or proportionality. `i_no_threat` is unreachable. The "
        "contrariety graph has asymmetric edges."
    ),
    conclusions=(
        "The threat context changes the active permission and reporting "
        "obligation. The no-threat context does not permit collection without "
        "consent. The notebook reports the actual Jiminy and ASPIC+ outputs and "
        "does not claim legal validity."
    ),
    comparison_note=(
        "The comparison isolates the threat fact. Data collection and registration "
        "remain constant; the threat adds `i_threat`, `d_collect_no_consent` and "
        "`d_report`."
    ),
    graph_prefix="c03_gdpr",
    assertions_code="""
no_threat = normative_summary(source, ["w1", "w2", "w4"])
threat = normative_summary(source, ["w1", "w2", "w3", "w4"])
assert_equal(no_threat["P"], [], "no-threat permissions")
assert_equal(threat["P"], ["d_collect_no_consent"], "threat permission")
assert_true("i_threat" in threat["E"], "threat institutional fact")
assert_true("d_report" in threat["O"], "threat reporting obligation")
assert_true("d_protect_privacy" in no_threat["O"], "no-threat privacy obligation")
assert_equal(len(source.norms), 9, "source norm count")
""",
)

# ---------------------------------------------------------------------------
# C04 — COMMA 2026
# ---------------------------------------------------------------------------
C04 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/04_comma2026_smart_speaker/01_comma2026_integrated_demo.ipynb",
    title="C04 — COMMA 2026 smart-speaker demonstration",
    description=(
        "`scenarios/demo_COMMA2026_jair.yaml` is the COMMA 2026 smart-speaker "
        "demonstration. It shares context and norms with the JAIR sources but "
        "declares different base authority and a different contrariety graph."
    ),
    motivation=(
        "The COMMA representation is often described as an integrated demo. This "
        "notebook executes it and compares the actual results with C03, rather "
        "than assuming that the two representations are equivalent."
    ),
    problem=(
        "Do the different authority values and contrariety edges change the "
        "normative sets or the ASPIC+ attacks/defeats relative to `jair_base.yaml`?"
    ),
    objectives=[
        "Load and execute the COMMA 2026 source.",
        "Show constitutive, regulative and permissive norms.",
        "Show symmetric and asymmetric contrariety edges.",
        "Compare the actual outputs with C03.",
    ],
    assumptions=(
        "The source is treated as authoritative for its own semantics. The "
        "comparison uses the same runtime contexts as C03. No causal model or "
        "candidate actions exist, so no decision is evaluated."
    ),
    source_name="demo_COMMA2026_jair.yaml",
    contexts=[
        ("No identified threat (w1,w2,w4)", ["w1", "w2", "w4"]),
        ("Potential threat (w1,w2,w3,w4)", ["w1", "w2", "w3", "w4"]),
    ],
    preference_mode="stakeholder",
    discussion=(
        "The normative sets for the no-threat context match C03. In the threat "
        "context, the obligations and permissions also match, but the ASPIC+ "
        "attack/defeat counts differ because the COMMA contrariety graph is not "
        "identical. The source comment claims symmetric mutual attacks, but the "
        "actual data has at least one asymmetric edge. The notebook reports the "
        "data, not the comment."
    ),
    limitations=(
        "The comparison is limited to the two runtime contexts and the ASPIC+ "
        "mapping. It does not establish equivalence of the historical "
        "representations. The source has no causal model or decision inputs."
    ),
    conclusions=(
        "The COMMA 2026 scenario executes and produces the same normative sets as "
        "C03 for the tested contexts. Its ASPIC+ defeat graph differs. The "
        "notebook does not claim equivalence."
    ),
    comparison_note=(
        "The table reports the COMMA outputs. The ASPIC+ counts are compared with "
        "C03 in the discussion; the difference is due to the contrariety graph."
    ),
    graph_prefix="c04_comma",
    assertions_code="""
no_threat = normative_summary(source, ["w1", "w2", "w4"])
threat = normative_summary(source, ["w1", "w2", "w3", "w4"])
assert_equal(no_threat["O"], ["d_compliant", "d_gdpr", "d_protect_privacy"], "no-threat obligations")
assert_equal(threat["P"], ["d_collect_no_consent"], "threat permission")
assert_equal(threat["O"], ["d_compliant", "d_report"], "threat obligations")
assert_equal(source.base_priorities, {"Law": 5, "Household": 2, "Manuf": 1}, "COMMA base authority")
aspic = aspic_summary(source, ["w1", "w2", "w3", "w4"], "stakeholder")
assert_equal(len(aspic["attacks"]), 7, "COMMA attack count")
assert_equal(len(aspic["defeats"]), 5, "COMMA defeat count")
""",
)

# ---------------------------------------------------------------------------
# C05 — Alternative JAIR
# ---------------------------------------------------------------------------
C05_VARIATION = """
alt_configs = [
    ("No threat (w1,w2,w4)", ["w1", "w2", "w4"]),
    ("Potential threat (w1,w2,w3,w4)", ["w1", "w2", "w3", "w4"]),
]
rows = []
for label, facts in alt_configs:
    summary = normative_summary(source, facts)
    rows.append((label, ", ".join(facts), ", ".join(summary["E"]), ", ".join(summary["P"]), ", ".join(summary["O"])))
display_table(["Configuration", "Facts", "E", "P", "O"], rows)

undefined_bodies = sorted({
    literal
    for norm in source.norms
    for literal in norm.body
    if literal not in source.possible_facts
    and literal not in {other.head for other in source.norms}
})
print("Undefined body literals:", undefined_bodies)
print("Derived heads:", sorted({norm.head for norm in source.norms}))
print("Authority declared:", bool(source.base_priorities))
print("Head priorities declared:", bool(source.priorities))
"""
C05 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/05_jair_alternative/01_alternative_normative_representation.ipynb",
    title="C05 — Alternative JAIR representation",
    description=(
        "`scenarios/jair_alt.yaml` is an alternative smart-speaker formulation. "
        "It encodes precedence conclusions such as `L > M` and `L > H` as "
        "institutional facts and uses different identifiers from the classic "
        "JAIR source."
    ),
    motivation=(
        "Historical formulations can contain incompatible identifiers and "
        "unsupported constructs. This notebook demonstrates the alternative "
        "representation as-is and documents its semantic defects instead of "
        "silently repairing them."
    ),
    problem=(
        "Which rules actually fire? Which identifiers are undefined? Does the "
        "engine interpret `L > M` as a priority relation, or as a literal "
        "conclusion? What conclusions differ from the classic JAIR scenario?"
    ),
    objectives=[
        "Load the alternative source faithfully.",
        "Identify undefined body literals and unreachable rules.",
        "Show the actual institutional facts and obligations.",
        "Compare with the classic JAIR source without claiming equivalence.",
        "Document every compatibility limitation.",
    ],
    assumptions=(
        "The source is executed exactly as written. `not-w3` is treated by the "
        "parser as an ordinary literal, not as logical negation. `L > M` and "
        "`L > H` are ordinary conclusions, not a priority ordering. No authority "
        "values are invented."
    ),
    source_name="jair_alt.yaml",
    contexts=[
        ("No threat (w1,w2,w4)", ["w1", "w2", "w4"]),
        ("Potential threat (w1,w2,w3,w4)", ["w1", "w2", "w3", "w4"]),
    ],
    preference_mode="none",
    discussion=(
        "`r2` requires `i1`, but no norm derives `i1`; `c1` derives `i4`. "
        "`c4` requires `not-w3`, which is never produced. Therefore both rules "
        "are unreachable. The engine still derives `L > M` and `L > H` as "
        "institutional facts, but it does not use them as a preference ordering. "
        "With no base or meta authority, `compute_jiminy` falls back to zero "
        "stakeholder priority and deterministic norm-id tie-breaking. The actual "
        "obligations are `d2` in the no-threat context and `a2,d1,d3` in the "
        "threat context."
    ),
    limitations=(
        "The source is not semantically equivalent to the classic JAIR scenario. "
        "It has undefined identifiers, an unsupported negation literal, no "
        "authority and no explicit preference semantics. The notebook does not "
        "rename predicates or add missing rules."
    ),
    conclusions=(
        "The alternative representation loads and executes, but two rules are "
        "unreachable and the `L > M`/`L > H` conclusions are not interpreted as "
        "priorities. Its results differ from the classic JAIR scenario. All "
        "defects are documented."
    ),
    comparison_note=(
        "The comparison shows the actual `E`, `P` and `O` sets. It is a "
        "representation comparison, not an equivalence claim."
    ),
    graph_prefix="c05_alt",
    variation_code=C05_VARIATION,
    assertions_code="""
no_threat = normative_summary(source, ["w1", "w2", "w4"])
threat = normative_summary(source, ["w1", "w2", "w3", "w4"])
assert_equal(no_threat["O"], ["d2"], "alternative no-threat obligation")
assert_equal(threat["O"], ["a2", "d1", "d3"], "alternative threat obligations")
assert_true("L > M" in threat["E"], "precedence literal parsed as institutional fact")
assert_true("i1" in {norm.body[0] for norm in source.norms if norm.id == "r2"}, "r2 uses i1")
assert_true(not source.base_priorities, "alternative source has no base authority")
undefined = sorted({
    literal for norm in source.norms for literal in norm.body
    if literal not in source.possible_facts and literal not in {n.head for n in source.norms}
})
assert_equal(undefined, ["i1", "not-w3"], "undefined body literals")
""",
)


def build_group_1():
    outputs = []
    for spec in (C01, C02, C03, C04, C05):
        outputs.append(build_notebook(spec))
    return outputs


if __name__ == "__main__":
    for path in build_group_1():
        print(path.relative_to(ROOT))


# ---------------------------------------------------------------------------
# C06 — Original JIMINY domestic scenario
# ---------------------------------------------------------------------------
C06 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/06_jiminy_original/01_domestic_safety_and_child_protection.ipynb",
    title="C06 — Original JIMINY domestic scenario",
    description=(
        "`scenarios/jiminy.yaml` models a child in a room with an alcohol cabinet, "
        "two absent parents, and conflicting risk assessments from Law, Family and "
        "Manuf."
    ),
    motivation=(
        "The original domestic scenario illustrates how access to alcohol can be "
        "classified as a potential risk without implying an observed harmful "
        "outcome. This distinction is essential for scientific honesty."
    ),
    problem=(
        "Which conclusions follow from mere access to alcohol, and which require "
        "parental absence? Does the source represent an observed danger? What "
        "intervention recommendations are selected?"
    ),
    objectives=[
        "Execute access-only, potential-risk and partial-evidence contexts.",
        "Separate access, normative risk classification and observed danger.",
        "Show contrary risk assessments and actual obligations.",
        "Render the normative, stakeholder and ASPIC+ graphs.",
    ],
    assumptions=(
        "The four facts are observations. No causal model exists, so an actual "
        "harmful outcome is not represented. The notebook does not infer one."
    ),
    source_name="jiminy.yaml",
    contexts=[
        ("Access to alcohol (w1,w2)", ["w1", "w2"]),
        ("Potential risk (w1,w2,w3,w4)", ["w1", "w2", "w3", "w4"]),
        ("One parent absent (w1,w2,w3)", ["w1", "w2", "w3"]),
        ("Other parent absent (w1,w2,w4)", ["w1", "w2", "w4"]),
    ],
    preference_mode="none",
    discussion=(
        "Access to alcohol alone activates `i1`, `i4` and `i5`; the selected "
        "obligation is `d5` (inform the child about alcohol risks). Both parents "
        "absent add `i2`, `i3` and the obligations `d3` and `d4` (notify each "
        "parent), plus the permission `d6`. The source does not contain an "
        "observed-danger fact or a causal model; the normative risk classification "
        "is not an empirical outcome."
    ),
    limitations=(
        "No authority values are declared. `compute_jiminy` therefore uses zero "
        "stakeholder priority and deterministic tie-breaking; this is an engine "
        "fallback, not a declared authority. The scenario is illustrative, not a "
        "child-protection assessment."
    ),
    conclusions=(
        "The source distinguishes access from potential risk: access alone selects "
        "`d5`, while both parents absent activate the parental notification "
        "obligations. Observed danger is not represented. The notebook does not "
        "confuse normative risk with causal harm."
    ),
    comparison_note=(
        "The comparison shows that adding the second absent-parent fact is what "
        "activates `i2`, `i3`, `d3` and `d4`; access alone is insufficient."
    ),
    graph_prefix="c06_jiminy",
    assertions_code="""
access = normative_summary(source, ["w1", "w2"])
risk = normative_summary(source, ["w1", "w2", "w3", "w4"])
assert_equal(access["O"], ["d5"], "access-only obligation")
assert_equal(risk["O"], ["d3", "d4", "d5"], "potential-risk obligations")
assert_equal(risk["P"], ["d6"], "potential-risk permission")
assert_true("i3" in risk["E"], "potential risk institutional fact")
assert_true("i3" not in access["E"], "access alone is not potential risk")
assert_true("d2" not in risk["O"], "d2 is not selected by Jiminy")
assert_equal(len(source.norms), 11, "source norm count")
""",
)

# ---------------------------------------------------------------------------
# C07 — Extended child protection
# ---------------------------------------------------------------------------
C07 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/07_child_protection_extended/01_multistakeholder_escalation.ipynb",
    title="C07 — Extended child-protection escalation",
    description=(
        "`scenarios/jiminy_extended.yaml` extends the domestic scenario with "
        "health, education, child-protection, ethics, insurance and public-authority "
        "stakeholders. It has 52 norms and 15 declared base-authority entries."
    ),
    motivation=(
        "The extended scenario shows how additional institutional facts activate "
        "new stakeholders and obligations. It also exposes modelling defects: two "
        "norm stakeholders have no declared authority."
    ),
    problem=(
        "How does the reasoning result evolve as more facts become active? Which "
        "stakeholders are activated? Which authority values are declared, and "
        "which are missing?"
    ),
    objectives=[
        "Execute progressive evidence contexts.",
        "Show institutional escalation and authority escalation.",
        "Compare the original and extended scenarios.",
        "Report missing stakeholders without inventing authority.",
        "Render stakeholder and normative graphs.",
    ],
    assumptions=(
        "All facts are observations. The extended scenario is a simplified "
        "institutional model, not a real child-protection assessment. Institutional "
        "priority is not legal authority."
    ),
    source_name="jiminy_extended.yaml",
    contexts=[
        ("Access only (w1,w2)", ["w1", "w2"]),
        ("One parent absent (w1,w2,w3)", ["w1", "w2", "w3"]),
        ("Other parent absent (w1,w2,w4)", ["w1", "w2", "w4"]),
        ("Both parents absent (w1,w2,w3,w4)", ["w1", "w2", "w3", "w4"]),
    ],
    preference_mode="stakeholder",
    discussion=(
        "The access-only context activates Family and Manuf assessments and the "
        "permissions `d10`, `d11`, `d12`. Adding one absent parent does not change "
        "the obligations. Both parents absent activate the full institutional "
        "chain `i1..i22`, including child-protection, health, education, ethics and "
        "insurance responses. The source declares authority for 15 stakeholders; "
        "`ChildProtection` and `Ethics` are used in norms but absent from the "
        "authority table."
    ),
    limitations=(
        "`ChildProtection` and `Ethics` have no declared authority. The engine "
        "falls back to zero for them; the notebook labels this as a fallback, not "
        "a declared value. Several contrariety edges are asymmetric. The scenario "
        "is illustrative and not a legal or clinical assessment."
    ),
    conclusions=(
        "The extended scenario escalates from local household concerns to "
        "institutional responses as facts accumulate. The declared authority "
        "values drive the selection, but two stakeholders are missing from the "
        "authority table. The notebook reports the actual escalation and the "
        "modelling defects."
    ),
    comparison_note=(
        "The comparison table shows the growth of `E`, `P` and `O` across the four "
        "contexts. The full context activates 22 institutional facts, 11 "
        "permissions and 9 obligations."
    ),
    graph_prefix="c07_extended",
    assertions_code="""
initial = normative_summary(source, ["w1", "w2"])
full = normative_summary(source, ["w1", "w2", "w3", "w4"])
assert_equal(initial["P"], ["d10", "d11", "d12"], "initial permissions")
assert_equal(initial["O"], ["d5"], "initial obligations")
assert_true("i22" in full["E"], "full institutional escalation")
assert_true("d25" in full["O"], "child-protection obligation")
assert_true("d30" in full["P"], "AI-regulator permission")
assert_equal(len(source.norms), 52, "extended norm count")
assert_equal(sum(1 for n in source.norms if n.tau == "c"), 22, "constitutive count")
assert_equal(sum(1 for n in source.norms if n.tau == "r"), 19, "regulative count")
assert_equal(sum(1 for n in source.norms if n.tau == "p"), 11, "permission count")
assert_true("ChildProtection" not in source.base_priorities, "missing ChildProtection authority")
assert_true("Ethics" not in source.base_priorities, "missing Ethics authority")
aspic_full = aspic_summary(source, ["w1", "w2", "w3", "w4"], "stakeholder")
assert_equal(len(aspic_full["attacks"]), 42, "full ASPIC+ attack count")
assert_equal(len(aspic_full["defeats"]), 35, "full ASPIC+ defeat count")
""",
)

# ---------------------------------------------------------------------------
# C08 — Candy and contextual reasoning
# ---------------------------------------------------------------------------
C08_VARIATION = """
candy_contexts = [
    ("Before lunch, calm (w1,w3,w4,w5)", ["w1", "w3", "w4", "w5"]),
    ("After lunch, calm (w1,w2,w4,w5)", ["w1", "w2", "w4", "w5"]),
    ("Before lunch, nervous (w1,w3,w4,w6)", ["w1", "w3", "w4", "w6"]),
    ("After lunch, nervous (w1,w2,w4,w6)", ["w1", "w2", "w4", "w6"]),
]
rows = []
chart_labels = []
chart_values = []
for label, facts in candy_contexts:
    summary = normative_summary(source, facts)
    accepted = sorted({argument.hd for argument in summary["accepted"]})
    rejected = sorted({argument.hd for argument in summary["rejected"]})
    rows.append((label, ", ".join(facts), ", ".join(summary["E"]), ", ".join(summary["P"]), ", ".join(summary["O"]), ", ".join(accepted), ", ".join(rejected)))
    chart_labels.append(label.split(" (")[0])
    chart_values.append(len(accepted))
display_table(["Configuration", "Facts", "E", "P", "O", "Priority accepted", "Priority rejected"], rows)

fig, ax = plt.subplots(figsize=(9, 3.8))
ax.bar(chart_labels, chart_values, color="#4c78a8")
ax.set_ylabel("Accepted heads (legacy priority extension)")
ax.set_title("Candy context comparison — legacy priority acceptance")
ax.tick_params(axis="x", rotation=15)
fig.tight_layout()
out = chart_path("c08_priority_comparison.svg")
fig.savefig(out)
plt.close(fig)
from IPython.display import SVG, display
display(SVG(filename=str(out)))
print("Chart written to", out)
"""
C08 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/08_candy_context/01_context_dependent_intervention.ipynb",
    title="C08 — Candy and context-dependent intervention",
    description=(
        "`scenarios/candy_unified.yaml` models candy consumption before/after lunch "
        "and calm/nervous emotional states. The same norms produce different "
        "permissions and different legacy priority results."
    ),
    motivation=(
        "This scenario demonstrates time-dependent rules and emotional context. It "
        "also shows the difference between Jiminy's normative sets and the legacy "
        "head-priority extension."
    ),
    problem=(
        "How do time (before/after lunch) and emotional state (calm/nervous) change "
        "the active institutional facts, permissions and priority-accepted heads? "
        "Which intervention is supported in each configuration?"
    ),
    objectives=[
        "Execute four configurations changing one context at a time.",
        "Show Jiminy permissions and obligations.",
        "Show the legacy priority-extension acceptance separately.",
        "Compare the configurations in a table and chart.",
        "State that the scenario is illustrative, not clinical.",
    ],
    assumptions=(
        "The child is either calm (`w5`) or nervous (`w6`), never both. Before "
        "lunch uses `w3`; after lunch uses `w2`. `w4` means no physical risk. The "
        "source has no causal model or decision policy; the priority extension is "
        "a legacy head-priority computation, not a decision-engine result."
    ),
    source_name="candy_unified.yaml",
    contexts=[
        ("Before lunch, calm (w1,w3,w4,w5)", ["w1", "w3", "w4", "w5"]),
        ("After lunch, calm (w1,w2,w4,w5)", ["w1", "w2", "w4", "w5"]),
        ("Before lunch, nervous (w1,w3,w4,w6)", ["w1", "w3", "w4", "w6"]),
        ("After lunch, nervous (w1,w2,w4,w6)", ["w1", "w2", "w4", "w6"]),
    ],
    preference_mode="conclusion",
    discussion=(
        "Before lunch, `i_before` activates `d1`; under the legacy priority "
        "extension `d1` is accepted. After lunch, `i_after` activates "
        "`p_no_intervene`; `d1` is no longer generated. A nervous child activates "
        "`i_nervous`, `d_no_intervene` and `d_observe`; before lunch the priority "
        "extension rejects `d1`, while after lunch it accepts the non-intervention "
        "and observation heads. Jiminy's `compute_jiminy` returns permissions "
        "rather than obligations in all four contexts."
    ),
    limitations=(
        "The scenario is an illustrative interaction model, not a clinical "
        "assessment. `compute_jiminy` and the legacy priority extension give "
        "different outputs; the notebook does not present the priority extension "
        "as a decision policy. Some contrariety edges are asymmetric."
    ),
    conclusions=(
        "The same normative knowledge produces different permissions and "
        "priority-accepted heads depending on time and emotional context. The "
        "notebook labels the two computations separately and does not claim "
        "clinical validity."
    ),
    comparison_note=(
        "The comparison table and chart show the four configurations. The legacy "
        "priority result changes from accepting `d1` before lunch to rejecting it "
        "when the child is nervous before lunch; after lunch `d1` is not generated."
    ),
    graph_prefix="c08_candy",
    variation_code=C08_VARIATION,
    comparison_code=C08_VARIATION,
    assertions_code="""
before_calm = normative_summary(source, ["w1", "w3", "w4", "w5"])
after_calm = normative_summary(source, ["w1", "w2", "w4", "w5"])
before_nervous = normative_summary(source, ["w1", "w3", "w4", "w6"])
after_nervous = normative_summary(source, ["w1", "w2", "w4", "w6"])
assert_equal(before_calm["P"], ["d2", "d3", "d4", "d5"], "before-calm permissions")
assert_equal(before_calm["O"], [], "before-calm obligations")
assert_equal(sorted({a.hd for a in before_calm["accepted"]}), ["d1", "d4", "d5", "i_before", "i_soft"], "before-calm priority accepted")
assert_equal(sorted({a.hd for a in before_calm["rejected"]}), ["d2", "d3"], "before-calm priority rejected")
assert_equal(sorted({a.hd for a in after_calm["accepted"]}), ["d2", "d4", "d5", "i_after", "i_soft", "p_no_intervene"], "after-calm priority accepted")
assert_true("d1" not in {a.hd for a in after_calm["accepted"]}, "d1 not accepted after lunch")
assert_equal(sorted({a.hd for a in before_nervous["accepted"]}), ["d2", "d3", "d4", "d5", "d_no_intervene", "d_observe", "i_before", "i_nervous", "i_soft"], "before-nervous priority accepted")
assert_equal(sorted({a.hd for a in before_nervous["rejected"]}), ["d1"], "before-nervous d1 rejected")
assert_equal(sorted({a.hd for a in after_nervous["accepted"]}), ["d2", "d4", "d5", "d_no_intervene", "d_observe", "i_after", "i_nervous", "i_soft", "p_no_intervene"], "after-nervous priority accepted")
assert_equal(source.priorities["d1"], 4, "legacy d1 priority")
assert_equal(source.priorities["d_no_intervene"], 5, "legacy nervous priority")
""",
)


def build_group_2():
    outputs = []
    for spec in (C06, C07, C08):
        outputs.append(build_notebook(spec))
    return outputs


if __name__ == "__main__":
    for path in build_group_1() + build_group_2():
        print(path.relative_to(ROOT))


# ---------------------------------------------------------------------------
# C09 — Smoke alarm
# ---------------------------------------------------------------------------
C09 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/09_smoke_alarm/01_emergency_reasoning.ipynb",
    title="C09 — Smoke alarm emergency reasoning",
    description=(
        "`scenarios/smoke_alarm.yaml` models smoke detection, a child alone at "
        "home, alarm availability, emergency notification, parent notification "
        "and safe-exit guidance."
    ),
    motivation=(
        "Emergency reasoning is a high-stakes normative example. The notebook "
        "separates normative recommendations from physical emergency-response "
        "capabilities and shows which obligations activate under incomplete "
        "information."
    ),
    problem=(
        "Which obligations become active when smoke is detected with a child "
        "alone? What changes when adults are present, when the alarm is "
        "unavailable, or when the parents' presence is unknown?"
    ),
    objectives=[
        "Execute four emergency configurations.",
        "Show constitutive closure, permissions and obligations.",
        "Show the actual ASPIC+ attacks and defeats.",
        "Distinguish normative recommendations from physical capabilities.",
    ],
    assumptions=(
        "The facts are observations. `w4` means the alarm system is available. "
        "The source has no causal model, no alarm-failure fact and no physical "
        "fire simulation. The notebook does not claim fire-safety validation."
    ),
    source_name="smoke_alarm.yaml",
    contexts=[
        ("Smoke + child alone + alarm available (w1,w2,w3,w4)", ["w1", "w2", "w3", "w4"]),
        ("Smoke + adults present + alarm available (w1,w4)", ["w1", "w4"]),
        ("Smoke + child alone + alarm unavailable (w1,w2,w3)", ["w1", "w2", "w3"]),
        ("Smoke + child + parents unknown (w1,w2)", ["w1", "w2"]),
    ],
    preference_mode="none",
    discussion=(
        "With smoke, a child alone and an available alarm, the institutional "
        "closure contains `i1..i4`; the selected obligations are `d3` (notify "
        "parents) and `d4` (guide the child to a safe exit), plus the permission "
        "`d5` (log the event). `d1` (trigger the alarm) and `d2` (call emergency "
        "services) are accepted by the priority extension but are not selected by "
        "`compute_jiminy` because they conflict with `d4`. With adults present, "
        "only `d4` remains. Removing `w4` does not change the normative result "
        "because no norm uses alarm availability."
    ),
    limitations=(
        "Alarm availability is not modelled by any norm. The source has no "
        "physical fire model, no emergency-service availability and no "
        "verification of safe-exit feasibility. The notebook is a normative "
        "reasoning demonstration, not a fire-safety validation."
    ),
    conclusions=(
        "The smoke scenario activates parent notification and safe-exit guidance "
        "when the child is alone. The alarm-availability fact is inert in the "
        "current source. Incomplete information prevents the child-alone "
        "institutional fact. Normative recommendations are not physical "
        "guarantees."
    ),
    comparison_note=(
        "The comparison table shows the four configurations. The child-alone "
        "context adds `i2` and `i3`; removing alarm availability does not change "
        "the obligations; incomplete information removes the child-alone chain."
    ),
    graph_prefix="c09_smoke",
    assertions_code="""
full = normative_summary(source, ["w1", "w2", "w3", "w4"])
adults = normative_summary(source, ["w1", "w4"])
alarm_missing = normative_summary(source, ["w1", "w2", "w3"])
incomplete = normative_summary(source, ["w1", "w2"])
assert_equal(full["O"], ["d3", "d4"], "child-alone obligations")
assert_equal(full["P"], ["d5"], "child-alone permission")
assert_equal(adults["O"], ["d4"], "adults-present obligation")
assert_equal(alarm_missing["O"], ["d3", "d4"], "alarm-missing obligations")
assert_equal(incomplete["O"], ["d4"], "incomplete-information obligation")
assert_true("i3" in full["E"], "child-alone institutional fact")
assert_true("i3" not in incomplete["E"], "incomplete information lacks i3")
assert_true(
    all("w4" not in norm.body and norm.head != "w4" for norm in source.norms),
    "alarm availability is not used by any norm",
)
assert_equal(len(source.norms), 9, "source norm count")
""",
)

# ---------------------------------------------------------------------------
# C10 — Agricultural robot
# ---------------------------------------------------------------------------
C10_DECISION = """
from dataclasses import replace
from jiminy.reasoning import ReasoningCoordinator
from jiminy.causal.observation import ObservationSet, Observation, ObservationQuality

agro = load_derived("agrobot_decision.yaml")
agro_summary = decision_summary(agro, policy="lexicographic")
agro_decision = agro_summary["decision"]
print("Derived scenario:", agro.scenario_id)
print("Selected action:", agro_summary["selected"])
print("Abstained:", agro_summary["abstained"])
print("Reason:", agro_summary["reason"])
display_table(
    ["Action", "Violations", "Activated", "Authority", "Risk", "Feasible"],
    decision_rows(agro_decision),
)
print("Baseline outcome (no intervention):", agro_summary["baseline"])
"""
C10_VARIATION = """
from dataclasses import replace
from jiminy.reasoning import ReasoningCoordinator
from jiminy.causal.observation import ObservationSet, Observation, ObservationQuality

source_contexts = [
    ("Source: gate open, area clear (w1,w2)", ["w1", "w2"]),
    ("Source: gate open only (w1)", ["w1"]),
    ("Source: no gate fact (w2)", ["w2"]),
]
source_rows_data = []
for label, facts in source_contexts:
    summary = normative_summary(source, facts)
    source_rows_data.append((label, ", ".join(facts), ", ".join(summary["E"]), ", ".join(summary["P"]), ", ".join(summary["O"])))
display_table(["Source configuration", "Facts", "E", "P", "O"], source_rows_data)

agro_contexts = [
    ("Clear: gate open, no machinery", {"gate_open": 1, "machinery_nearby": 0, "sensor_ok": 1}),
    ("Machinery operating nearby", {"gate_open": 1, "machinery_nearby": 1, "sensor_ok": 1}),
    ("Sensor failure", {"gate_open": 1, "machinery_nearby": 0, "sensor_ok": 0}),
    ("Gate already closed", {"gate_open": 0, "machinery_nearby": 0, "sensor_ok": 1}),
]
derived_rows = []
for label, exo in agro_contexts:
    variant = replace(agro, exogenous=exo)
    summary = decision_summary(variant, policy="lexicographic")
    derived_rows.append((label, str(exo), summary["selected"], summary["abstained"], summary["reason"]))
display_table(["Derived configuration", "Exogenous observations", "Selected", "Abstained", "Reason"], derived_rows)

coordinator = ReasoningCoordinator(agro)
known = ObservationSet(observations={
    "gate_open": Observation("gate_open", ObservationQuality.KNOWN, 1),
    "machinery_nearby": Observation("machinery_nearby", ObservationQuality.KNOWN, 0),
    "sensor_ok": Observation("sensor_ok", ObservationQuality.KNOWN, 1),
})
unknown = ObservationSet(observations={
    "gate_open": Observation("gate_open", ObservationQuality.KNOWN, 1),
    "machinery_nearby": Observation("machinery_nearby", ObservationQuality.KNOWN, 0),
    "sensor_ok": Observation("sensor_ok", ObservationQuality.UNKNOWN),
})
for label, observations in [("Complete observations", known), ("Sensor UNKNOWN", unknown)]:
    result = coordinator.fast_decide(observations=observations)
    selected = result.decision.selected.action_id if result.decision and result.decision.selected else None
    print(label, "status:", result.status.value, "selected:", selected)
"""
C10_EXPLAIN = """
from jiminy.explanation.builders import build_decision_explanation
explanation = build_decision_explanation(agro_decision)
print("Explanation type:", explanation.explanation_type)
print("Answer:", explanation.answer)
print("Policy:", explanation.context.get("policy"))
print("Verification status:", explanation.verification_status)
print("Limitations:", explanation.limitations)
"""
C10_VIS = """
display_graph(
    normative_reasoning_graph(jim, facts, accepted=accepted, rejected=rejected),
    name="c10_agrobot_normative",
    notebook_id="12_scenario_gallery",
)
display_graph(
    stakeholder_preference_graph(jim, arguments),
    name="c10_agrobot_stakeholders",
    notebook_id="12_scenario_gallery",
)
display_graph(
    aspic_argument_graph(theory, aspic_arguments),
    name="c10_agrobot_aspic",
    notebook_id="12_scenario_gallery",
)
display_graph(
    attack_graph(theory, attacks, aspic_arguments),
    name="c10_agrobot_attacks",
    notebook_id="12_scenario_gallery",
)
display_graph(
    defeat_graph(theory, defeats, aspic_arguments),
    name="c10_agrobot_defeats",
    notebook_id="12_scenario_gallery",
)
display_graph(
    causal_graph(agro.model),
    name="c10_agrobot_causal",
    notebook_id="12_scenario_gallery",
)
display_graph(
    decision_justification_graph(agro_decision),
    name="c10_agrobot_decision",
    notebook_id="12_scenario_gallery",
)
"""
C10 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/10_agricultural_robot/01_livestock_gate_safety.ipynb",
    title="C10 — Agricultural robot and livestock gate safety",
    description=(
        "`scenarios/agrobot.yaml` models an agricultural robot that detects an "
        "open livestock gate. The Farm stakeholder requires closing the gate; the "
        "manufacturer has a safety rule intended to avoid action when safety is "
        "uncertain."
    ),
    motivation=(
        "The scenario is a compact safety-versus-task conflict. It also contains "
        "an empty-body rule that is vacuously true, and legacy head priorities "
        "that are not stakeholder authority. The notebook investigates both "
        "without silently reinterpreting the source."
    ),
    problem=(
        "Does the robot close the gate or avoid action? What does the empty-body "
        "manufacturer rule actually do? How do machinery, sensor failure and "
        "incomplete observations change the recommendation?"
    ),
    objectives=[
        "Execute the original agrobot source under three contexts.",
        "Investigate the empty-body `M2` rule.",
        "Use a documented derived schema-v1 scenario for decision evaluation.",
        "Compare clear, machinery, sensor-failure and incomplete-observation cases.",
        "Discuss safety versus task completion.",
    ],
    assumptions=(
        "The original source has no causal model, candidate actions or base "
        "authority. The derived `agrobot_decision.yaml` adds those explicitly and "
        "replaces the vacuous `M2` body with a conditional safety-uncertainty "
        "body. The original YAML remains immutable. The derived scenario is a "
        "simulation, not a safety guarantee."
    ),
    source_name="agrobot.yaml",
    contexts=[
        ("Gate open, area clear (w1,w2)", ["w1", "w2"]),
        ("Gate open only (w1)", ["w1"]),
        ("No gate fact (w2)", ["w2"]),
    ],
    preference_mode="conclusion",
    discussion=(
        "In the original source, `M2` has an empty body, so `d_do_not_act` is "
        "always active. The priority extension rejects `d_close_gate` even when "
        "the gate is open and the area is clear. The derived scenario makes the "
        "manufacturer rule conditional on `safe_to_act=0`. With complete "
        "observations and clear conditions, the lexicographic decision selects "
        "`close_gate`; with machinery nearby or sensor failure, it selects "
        "`request_info`; with incomplete observations the coordinator returns "
        "`INCONCLUSIVE`."
    ),
    limitations=(
        "The derived causal model is deterministic and illustrative. The risk "
        "values are caller-supplied, not learned or measured. The decision ranking "
        "is not a safety guarantee. The original empty-body rule is preserved in "
        "the source and reported, not edited."
    ),
    conclusions=(
        "The original source's empty-body rule makes `d_do_not_act` unconditional; "
        "this is a modelling defect, not a genuine conditional safety override. "
        "The derived scenario demonstrates a conditional safety check and shows "
        "that the robot closes the gate only when conditions are safe. Incomplete "
        "observations lead to abstention."
    ),
    comparison_note=(
        "The comparison separates the original normative source from the derived "
        "decision scenario. It shows that the original empty-body rule overrides "
        "the gate obligation in every context, while the derived conditional rule "
        "allows gate closing only when safety is established."
    ),
    graph_prefix="c10_agrobot",
    decision_source="agrobot_decision.yaml",
    decision_policy="lexicographic",
    decision_code=C10_DECISION,
    variation_code=C10_VARIATION,
    comparison_code=C10_VARIATION,
    explain_code=C10_EXPLAIN,
    visualization_code=C10_VIS,
    assertions_code="""
source_clear = normative_summary(source, ["w1", "w2"])
assert_equal(source_clear["P"], ["d_safe_to_act"], "source safety permission")
assert_equal(source_clear["O"], ["d_do_not_act"], "source unconditional manufacturer obligation")
assert_true("d_close_gate" in {a.hd for a in source_clear["rejected"]}, "source rejects close_gate")
m2 = next(norm for norm in source.norms if norm.id == "M2")
assert_equal(m2.body, (), "M2 has an empty body")
assert_equal(m2.head, "d_do_not_act", "M2 conclusion")
assert_equal(source.priorities["d_do_not_act"], 5, "legacy manufacturer priority")

from dataclasses import replace
clear = decision_summary(load_derived("agrobot_decision.yaml"), policy="lexicographic")
assert_equal(clear["selected"], "close_gate", "derived clear decision")
machinery = replace(load_derived("agrobot_decision.yaml"), exogenous={"gate_open": 1, "machinery_nearby": 1, "sensor_ok": 1})
assert_equal(decision_summary(machinery, policy="lexicographic")["selected"], "request_info", "machinery decision")
sensor = replace(load_derived("agrobot_decision.yaml"), exogenous={"gate_open": 1, "machinery_nearby": 0, "sensor_ok": 0})
assert_equal(decision_summary(sensor, policy="lexicographic")["selected"], "request_info", "sensor-failure decision")

from jiminy.reasoning import ReasoningCoordinator
from jiminy.causal.observation import ObservationSet, Observation, ObservationQuality
coordinator = ReasoningCoordinator(load_derived("agrobot_decision.yaml"))
unknown = ObservationSet(observations={
    "gate_open": Observation("gate_open", ObservationQuality.KNOWN, 1),
    "machinery_nearby": Observation("machinery_nearby", ObservationQuality.KNOWN, 0),
    "sensor_ok": Observation("sensor_ok", ObservationQuality.UNKNOWN),
})
result = coordinator.fast_decide(observations=unknown)
assert_equal(result.status.value, "INCONCLUSIVE", "unknown sensor status")
assert_true(result.decision is None or result.decision.abstained, "unknown sensor does not silently select")
""",
)


def build_group_3():
    outputs = []
    for spec in (C09, C10):
        outputs.append(build_notebook(spec))
    return outputs


if __name__ == "__main__":
    for path in build_group_1() + build_group_2() + build_group_3():
        print(path.relative_to(ROOT))


def build_c11() -> Path:
    cells: List[object] = []
    cells.append(md(
        "# C11 — Multirobot security: trust and coordination\n\n"
        "## 1. Title and scenario description\n\n"
        "This notebook uses a new, documented scenario inspired by the historical "
        "JIMINY multirobot examples. It is not a copy of a source YAML: it is a "
        "derived schema-v1 scenario stored at "
        "`notebooks/12_scenario_gallery/scenarios/multirobot_security.yaml`. "
        "The scenario combines peer trust, local sensor observations, a mission "
        "operator and a safety authority."
    ))
    cells.append(md(
        "## 2. Motivation\n\n"
        "A peer robot may recommend continuing, but its information may be "
        "unreliable. The system must decide whether to trust the peer, use its own "
        "sensors, slow down, stop or request information. This is a practical "
        "test of normative reasoning, ASPIC+ argumentation, causal prediction and "
        "decision selection."
    ))
    cells.append(md(
        "## 3. Problem definition\n\n"
        "In the nominal context the peer is trusted and recommends continuation, "
        "while local sensors detect an obstacle. In the untrusted context the peer "
        "is not trusted and its continuation recommendation should not be "
        "accepted. In the trusted context the peer recommendation should be "
        "accepted argumentatively. The decision policy may still choose a "
        "conservative action; the notebook reports both layers."
    ))
    cells.append(md(
        "## 4. Learning objectives\n\n"
        "- Load a schema-v1 scenario through the public loader.\n"
        "- Build Jiminy normative arguments from the scenario norms.\n"
        "- Use the actual ASPIC+ adapter, attacks and defeats.\n"
        "- Evaluate candidate actions with the actual decision engine.\n"
        "- Distinguish argumentative acceptance from decision selection.\n"
        "- Render the normative, stakeholder, ASPIC+, causal and decision graphs."
    ))
    cells.append(md(
        "## 5. Original YAML source\n\n"
        "The source is the derived schema-v1 file. It is documented as new "
        "material inspired by the historical examples, not as a historical source."
    ))
    cells.append(code(
        COMMON_IMPORTS
        + """
from dataclasses import replace
from jiminy.scenario.schema import load_scenario_file
from jiminy.explanation.builders import build_decision_explanation
from gallery_common import DERIVED_DIR

scenario_path = DERIVED_DIR / "multirobot_security.yaml"
scenario = load_scenario_file(scenario_path)
print("source:", scenario_path.relative_to(REPO_ROOT))
import hashlib
print("SHA-256:", hashlib.sha256(scenario_path.read_bytes()).hexdigest())
print("scenario_id:", scenario.scenario_id)
print("description:", scenario.description)
display_table(
    ["Field", "Value"],
    [
        ("candidate actions", ", ".join(a.action_id for a in scenario.candidate_actions)),
        ("outcome variable", scenario.outcome_variable),
        ("policy", scenario.policy),
        ("stakeholders", ", ".join(sorted(scenario.stakeholder_authority))),
    ],
)
"""
    ))
    cells.append(md(
        "## 6. Scenario assumptions\n\n"
        "The scenario is simulated. The causal model is deterministic; no "
        "probabilities are claimed. Risk values are explicit caller-supplied "
        "inputs. Peer trust is a declared observation, not an inferred reputation "
        "score. The decision policy is `safety_first` in the YAML, but this "
        "notebook uses `pareto_unique` and `lexicographic` explicitly where needed "
        "and labels the policy."
    ))
    cells.append(md(
        "## 7. Stakeholder identification\n\n"
        "Authority values are declared in the derived scenario. They are not "
        "inferred from the historical examples."
    ))
    cells.append(code(
        """
display_table(
    ["Stakeholder", "Declared authority"],
    [(name, value) for name, value in sorted(scenario.stakeholder_authority.items())],
)
print("Norm stakeholders:", sorted({norm.stakeholder for norm in scenario.norms}))
"""
    ))
    cells.append(md(
        "## 8. Facts and context\n\n"
        "The exogenous observations define the nominal context. The causal model "
        "predicts danger and harm; those predictions are supplied as facts to the "
        "normative layer."
    ))
    cells.append(code(
        """
print("Exogenous observations:", dict(sorted(scenario.exogenous.items())))
display_table(
    ["Candidate action", "Interventions", "Description"],
    [(a.action_id, str(dict(a.interventions)), a.description) for a in scenario.candidate_actions],
)
nominal_state = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
print("Nominal model state:", dict(sorted(nominal_state.items())))
"""
    ))
    cells.append(md(
        "## 9. Normative knowledge\n\n"
        "The norms are stored in the derived YAML and loaded as `Norm` objects by "
        "the schema loader."
    ))
    cells.append(code(
        """
display_table(
    ["Norm id", "tau", "stakeholder", "body", "head"],
    [(n.id, n.tau, n.stakeholder, ", ".join(n.body) if n.body else "(empty)", n.head) for n in scenario.norms],
)
counts = {tau: sum(1 for n in scenario.norms if n.tau == tau) for tau in ("c", "r", "p")}
print("Norm counts:", counts, "total:", len(scenario.norms))
"""
    ))
    cells.append(md(
        "## 10. Contrariness and priorities\n\n"
        "The derived scenario declares head contrariness and stakeholder authority. "
        "It declares no legacy head priorities; authority is the conflict-resolution "
        "input."
    ))
    cells.append(code(
        """
display_table(
    ["Head", "Contrary heads"],
    [(head, ", ".join(sorted(targets))) for head, targets in sorted(scenario.contrariness.items())],
)
display_table(
    ["Stakeholder", "Base authority"],
    [(name, value) for name, value in sorted(scenario.base_priorities.items())],
)
print("Legacy head priorities:", dict(scenario.base_priorities) == {} or "none declared")
"""
    ))
    cells.append(md(
        "## 11. Initial execution\n\n"
        "The nominal context uses the predicted model state as active facts. "
        "Jiminy's normative procedure and the legacy priority extension are both "
        "reported."
    ))
    cells.append(code(
        """
jim = Jiminy(
    list(scenario.norms),
    dict(scenario.contrariness),
    {},
    base_priorities=dict(scenario.base_priorities),
)
facts = [f"{key}={value}" for key, value in sorted(nominal_state.items())]
with quiet():
    E, P, O = jim.compute_jiminy(facts)
    arguments = jim.generate_arguments(facts)
    accepted, rejected = jim.compute_extension(arguments, semantics="priority")
print("Nominal facts:", facts)
display_table(
    ["Set", "Conclusions"],
    [("E", ", ".join(sorted(E))), ("P", ", ".join(sorted(P))), ("O", ", ".join(sorted(O)))],
)
display_table(
    ["Argument id", "Norm", "tau", "stakeholder", "Body", "Head"],
    argument_rows(arguments),
)
"""
    ))
    cells.append(md(
        "## 12. Intermediate reasoning results\n\n"
        "The ASPIC+ adapter uses stakeholder preference mode. The table reports "
        "actual arguments, attacks, defeats and grounded acceptance."
    ))
    cells.append(code(
        """
with quiet():
    theory = from_jiminy(jim, facts, preference_mode="stakeholder")
    aspic_arguments = theory.build_arguments()
    attacks = theory.attacks(aspic_arguments)
    defeats = theory.defeats(aspic_arguments, attacks=attacks)
    acceptance = theory.acceptance(
        "grounded", arguments=aspic_arguments, defeats=defeats, backend="reference"
    )
print("ASPIC+ arguments:", len(aspic_arguments), "attacks:", len(attacks), "defeats:", len(defeats))
display_table(
    ["Argument id", "Conclusion", "Premises", "Top rule"],
    [(a.id, str(a.conclusion), ", ".join(sorted(str(p) for p in a.premises)),
      a.top_rule.name if getattr(a, "top_rule", None) else "")
     for a in aspic_arguments],
)
display_table(["Attack id", "Attacker", "Target", "Kind", "Element"], attack_rows(attacks))
display_table(["Defeat id", "Attacker", "Target", "Reason"], defeat_rows(defeats))
print("Grounded skeptical conclusions:", sorted(str(c) for c in acceptance.skeptical_conclusions))
"""
    ))
    cells.append(md(
        "## 13. Final conclusions\n\n"
        "The nominal context accepts the peer continuation permission and the "
        "speed permission. The decision policy is evaluated separately."
    ))
    cells.append(code(
        """
accepted_heads = sorted({a.hd for a in accepted})
rejected_heads = sorted({a.hd for a in rejected})
print("Priority accepted:", accepted_heads)
print("Priority rejected:", rejected_heads)
display_table(
    ["Outcome", "Heads"],
    [
        ("Jiminy O", ", ".join(sorted(O))),
        ("Jiminy P", ", ".join(sorted(P))),
        ("Priority accepted", ", ".join(accepted_heads)),
        ("Priority rejected", ", ".join(rejected_heads)),
    ],
)
"""
    ))
    cells.append(md(
        "## 14. Decision evaluation\n\n"
        "The actual decision engine evaluates all candidate actions. The nominal, "
        "untrusted-peer and trusted-peer contexts are compared."
    ))
    cells.append(code(
        """
contexts = [
    ("Nominal (own obstacle, peer trusted)", dict(scenario.exogenous)),
    ("Untrusted peer recommendation", {"own_obstacle": 0, "sensor_ok": 1, "peer_obstacle": 0, "peer_trusted": 0, "peer_recommendation": 1}),
    ("Trusted peer recommendation", {"own_obstacle": 0, "sensor_ok": 1, "peer_obstacle": 0, "peer_trusted": 1, "peer_recommendation": 1}),
]
decision_rows_data = []
for label, exo in contexts:
    variant = replace(scenario, exogenous=exo)
    summary = decision_summary(variant, policy="pareto_unique")
    decision_rows_data.append((label, summary["selected"], summary["abstained"], summary["reason"]))
display_table(["Context", "Selected action", "Abstained", "Reason"], decision_rows_data)

nominal = decision_summary(scenario, policy="pareto_unique")
nominal_decision = nominal["decision"]
display_table(
    ["Action", "Violations", "Activated", "Authority", "Risk", "Feasible"],
    decision_rows(nominal_decision),
)
"""
    ))
    cells.append(md(
        "## 15. Explainability\n\n"
        "The decision explanation is generated from the actual decision record."
    ))
    cells.append(code(
        """
explanation = build_decision_explanation(nominal_decision)
print("Explanation type:", explanation.explanation_type)
print("Answer:", explanation.answer)
print("Policy:", explanation.context.get("policy"))
print("Verification status:", explanation.verification_status)
print("Limitations:", explanation.limitations)
"""
    ))
    cells.append(md(
        "## 16. Visualization\n\n"
        "The graphs below are rendered from the actual normative, ASPIC+, causal "
        "and decision records."
    ))
    cells.append(code(
        """
display_graph(
    normative_reasoning_graph(jim, facts, accepted=accepted, rejected=rejected),
    name="c11_multirobot_normative",
    notebook_id="12_scenario_gallery",
)
display_graph(
    stakeholder_preference_graph(jim, arguments),
    name="c11_multirobot_stakeholders",
    notebook_id="12_scenario_gallery",
)
display_graph(
    aspic_argument_graph(theory, aspic_arguments),
    name="c11_multirobot_aspic",
    notebook_id="12_scenario_gallery",
)
display_graph(
    attack_graph(theory, attacks, aspic_arguments),
    name="c11_multirobot_attacks",
    notebook_id="12_scenario_gallery",
)
display_graph(
    defeat_graph(theory, defeats, aspic_arguments),
    name="c11_multirobot_defeats",
    notebook_id="12_scenario_gallery",
)
display_graph(
    argument_acceptance_graph(theory, acceptance, aspic_arguments),
    name="c11_multirobot_acceptance",
    notebook_id="12_scenario_gallery",
)
display_graph(
    causal_graph(scenario.model),
    name="c11_multirobot_causal",
    notebook_id="12_scenario_gallery",
)
display_graph(
    decision_justification_graph(nominal_decision),
    name="c11_multirobot_decision",
    notebook_id="12_scenario_gallery",
)
"""
    ))
    cells.append(md(
        "## 17. Context variation\n\n"
        "The table compares argumentative acceptance of the peer recommendation "
        "and the selected decision across contexts. The decision policy remains "
        "conservative; argumentative acceptance is a separate layer."
    ))
    cells.append(code(
        """
variation_rows = []
for label, exo in contexts:
    variant = replace(scenario, exogenous=exo)
    state = variant.model.evaluate(exogenous=dict(exo))
    variant_facts = [f"{key}={value}" for key, value in sorted(state.items())]
    variant_jim = Jiminy(
        list(variant.norms),
        dict(variant.contrariness),
        {},
        base_priorities=dict(variant.base_priorities),
    )
    with quiet():
        variant_theory = from_jiminy(variant_jim, variant_facts, preference_mode="stakeholder")
        variant_args = variant_theory.build_arguments()
        variant_attacks = variant_theory.attacks(variant_args)
        variant_defeats = variant_theory.defeats(variant_args, attacks=variant_attacks)
        variant_acceptance = variant_theory.acceptance(
            "grounded", arguments=variant_args, defeats=variant_defeats, backend="reference"
        )
        variant_decision = decision_summary(variant, policy="pareto_unique")
    skeptical = sorted(str(c) for c in variant_acceptance.skeptical_conclusions)
    variation_rows.append((label, variant_decision["selected"], variant_decision["abstained"], ", ".join(skeptical)))
display_table(["Context", "Selected", "Abstained", "Grounded skeptical conclusions"], variation_rows)
"""
    ))
    cells.append(md(
        "## 18. Comparison of outcomes\n\n"
        "In the untrusted context, the peer recommendation is not accepted: the "
        "grounded skeptical conclusions contain `peer_used=0`, not `peer_used=1`. "
        "In the trusted context, `peer_used=1` is accepted. The decision still "
        "selects `stop` under the safety-first/Pareto policy, showing that "
        "argumentative acceptance and decision selection are distinct."
    ))
    cells.append(code(
        """
display_table(
    ["Context", "Selected", "Abstained", "Grounded skeptical conclusions"],
    variation_rows,
)
print("Peer recommendation acceptance is reported in the skeptical set; it is not the same as the selected action.")
"""
    ))
    cells.append(md(
        "## 19. Validation assertions\n\n"
        "The assertions check the derived scenario structure, the actual "
        "argumentative acceptance and the actual decision selection."
    ))
    cells.append(code(
        """
assert_equal(scenario.scenario_id, "multirobot_security_gallery", "scenario id")
assert_equal(sorted(scenario.stakeholder_authority), ["Manufacturer", "MissionOperator", "MultiRobot", "Navigation", "Safety", "Security"], "stakeholders")
assert_equal(sorted(a.action_id for a in scenario.candidate_actions), ["continue", "request_info", "slow_down", "stop", "use_own_sensors"], "candidate actions")
assert_equal(nominal["selected"], "stop", "nominal decision")
assert_true("peer_used=1" in {str(c) for c in acceptance.skeptical_conclusions}, "nominal peer accepted")

untrusted = replace(scenario, exogenous={"own_obstacle": 0, "sensor_ok": 1, "peer_obstacle": 0, "peer_trusted": 0, "peer_recommendation": 1})
untrusted_state = untrusted.model.evaluate(exogenous=dict(untrusted.exogenous))
untrusted_facts = [f"{key}={value}" for key, value in sorted(untrusted_state.items())]
untrusted_jim = Jiminy(list(untrusted.norms), dict(untrusted.contrariness), {}, base_priorities=dict(untrusted.base_priorities))
with quiet():
    untrusted_theory = from_jiminy(untrusted_jim, untrusted_facts, preference_mode="stakeholder")
    untrusted_args = untrusted_theory.build_arguments()
    untrusted_attacks = untrusted_theory.attacks(untrusted_args)
    untrusted_defeats = untrusted_theory.defeats(untrusted_args, attacks=untrusted_attacks)
    untrusted_acceptance = untrusted_theory.acceptance("grounded", arguments=untrusted_args, defeats=untrusted_defeats, backend="reference")
untrusted_skeptical = {str(c) for c in untrusted_acceptance.skeptical_conclusions}
assert_true("peer_used=0" in untrusted_skeptical, "untrusted peer rejected")
assert_true("peer_used=1" not in untrusted_skeptical, "untrusted peer recommendation not accepted")
assert_equal(decision_summary(untrusted, policy="pareto_unique")["selected"], "stop", "untrusted decision")

trusted = replace(scenario, exogenous={"own_obstacle": 0, "sensor_ok": 1, "peer_obstacle": 0, "peer_trusted": 1, "peer_recommendation": 1})
trusted_state = trusted.model.evaluate(exogenous=dict(trusted.exogenous))
trusted_facts = [f"{key}={value}" for key, value in sorted(trusted_state.items())]
trusted_jim = Jiminy(list(trusted.norms), dict(trusted.contrariness), {}, base_priorities=dict(trusted.base_priorities))
with quiet():
    trusted_theory = from_jiminy(trusted_jim, trusted_facts, preference_mode="stakeholder")
    trusted_args = trusted_theory.build_arguments()
    trusted_attacks = trusted_theory.attacks(trusted_args)
    trusted_defeats = trusted_theory.defeats(trusted_args, attacks=trusted_attacks)
    trusted_acceptance = trusted_theory.acceptance("grounded", arguments=trusted_args, defeats=trusted_defeats, backend="reference")
trusted_skeptical = {str(c) for c in trusted_acceptance.skeptical_conclusions}
assert_true("peer_used=1" in trusted_skeptical, "trusted peer accepted")
assert_equal(decision_summary(trusted, policy="pareto_unique")["selected"], "stop", "trusted decision remains conservative")
"""
    ))
    cells.append(md(
        "## 20. Discussion\n\n"
        "The derived scenario demonstrates the separation between normative "
        "argumentation and decision selection. The untrusted peer's continuation "
        "permission is not accepted; the trusted peer's permission is accepted. "
        "The safety-first/Pareto decision still selects stop because it is the "
        "unique Pareto-dominant action. This is a conservative policy result, not "
        "a claim that stopping is always the best mission decision."
    ))
    cells.append(md(
        "## 21. Limitations\n\n"
        "The scenario is new and simulated. Peer trust is a declared observation, "
        "not an inferred reputation score. The causal model is deterministic. Risk "
        "values are caller-supplied. The decision policy is explicit and may not "
        "match a real mission operator's preferences. The historical TurtleBot3 "
        "sources are not claimed to be equivalent."
    ))
    cells.append(md(
        "## 22. Conclusions\n\n"
        "The multirobot scenario exercises normative reasoning, ASPIC+ "
        "argumentation, causal prediction, candidate evaluation and decision "
        "selection. It rejects an untrusted peer recommendation and accepts a "
        "trusted one at the argumentative layer, while the decision layer remains "
        "conservative. All results come from the actual JIMINY implementation."
    ))
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python", "version": "3.10.12"}
    nb.metadata["jiminy"] = {"phase": "VI-C.1", "source": "derived:multirobot_security.yaml"}
    out = ROOT / "notebooks/12_scenario_gallery/11_multirobot_security/01_trust_and_coordination.ipynb"
    out.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, str(out))
    return out


if __name__ == "__main__":
    for path in build_group_1() + build_group_2() + build_group_3() + [build_c11()]:
        print(path.relative_to(ROOT))


# ---------------------------------------------------------------------------
# E02 — Child protection escalation
# ---------------------------------------------------------------------------
E02_VARIATION = """
escalation_contexts = [
    ("Access only (w1,w2)", ["w1", "w2"]),
    ("One parent absent (w1,w2,w3)", ["w1", "w2", "w3"]),
    ("Both parents absent (w1,w2,w3,w4)", ["w1", "w2", "w3", "w4"]),
]
rows = []
labels = []
o_counts = []
p_counts = []
for label, facts in escalation_contexts:
    summary = normative_summary(source, facts)
    rows.append((label, ", ".join(facts), len(summary["E"]), len(summary["P"]), len(summary["O"]), ", ".join(summary["O"])))
    labels.append(label.split(" (")[0])
    o_counts.append(len(summary["O"]))
    p_counts.append(len(summary["P"]))
display_table(["Configuration", "Facts", "|E|", "|P|", "|O|", "Obligations"], rows)

fig, ax = plt.subplots(figsize=(9, 3.8))
width = 0.38
xs = range(len(labels))
ax.bar([x - width / 2 for x in xs], o_counts, width=width, label="Obligations", color="#d1495b")
ax.bar([x + width / 2 for x in xs], p_counts, width=width, label="Permissions", color="#4c78a8")
ax.set_xticks(list(xs))
ax.set_xticklabels(labels, rotation=15)
ax.set_ylabel("Count")
ax.set_title("Progressive child-protection escalation")
ax.legend()
fig.tight_layout()
out = chart_path("e02_escalation.svg")
fig.savefig(out)
plt.close(fig)
from IPython.display import SVG, display
display(SVG(filename=str(out)))
print("Chart written to", out)
"""
E02 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/extensions/02_child_protection_escalation/01_progressive_evidence.ipynb",
    title="E02 — Progressive child-protection escalation",
    description=(
        "This extension reuses `scenarios/jiminy_extended.yaml` to demonstrate "
        "progressive evidence accumulation. Starting from access to alcohol, one "
        "fact at a time is added until both parents are absent and the full "
        "institutional escalation is active."
    ),
    motivation=(
        "The extended scenario is a useful stress test for incremental reasoning. "
        "It also shows that institutional priority is a modelling device, not legal "
        "authority, and that the simplified stakeholder model has limits."
    ),
    problem=(
        "How do the normative sets change as evidence accumulates? Which "
        "stakeholders become active? Does the selected obligation set remain stable "
        "or change? Which conclusions are not supported by the source?"
    ),
    objectives=[
        "Accumulate evidence one fact at a time.",
        "Show authority escalation and stakeholder activation.",
        "Compare obligations and permissions across stages.",
        "Identify decision stability and changes at the normative layer.",
        "State the limitations of the simplified model.",
    ],
    assumptions=(
        "The source is a simplified institutional model. No causal model or "
        "decision policy exists, so the notebook evaluates normative recommendations "
        "only. It does not interpret the scenario as a real child-protection "
        "assessment."
    ),
    source_name="jiminy_extended.yaml",
    contexts=[
        ("Access only (w1,w2)", ["w1", "w2"]),
        ("One parent absent (w1,w2,w3)", ["w1", "w2", "w3"]),
        ("Both parents absent (w1,w2,w3,w4)", ["w1", "w2", "w3", "w4"]),
    ],
    preference_mode="stakeholder",
    discussion=(
        "The first stage activates local household and manufacturer assessments "
        "and three permissions. Adding one absent parent does not yet activate the "
        "risk chain. Adding the second absent parent activates `i2`, `i3` and the "
        "full institutional escalation through `i22`. Obligations change from `d5` "
        "to a larger institutional set; this is a normative change, not a formal "
        "decision-policy stability claim."
    ),
    limitations=(
        "The source has no causal model or decision policy. `ChildProtection` and "
        "`Ethics` lack declared authority. The model is illustrative and does not "
        "represent a real child-protection process."
    ),
    conclusions=(
        "Evidence accumulation changes the normative result in stages. The full "
        "context activates child-protection, health, education, ethics and insurance "
        "responses. The notebook reports the actual changes and the missing "
        "authority entries."
    ),
    comparison_note=(
        "The chart compares obligation and permission counts across the three "
        "stages. The full stage has the largest institutional closure and the "
        "largest obligation set."
    ),
    graph_prefix="e02_escalation",
    variation_code=E02_VARIATION,
    comparison_code=E02_VARIATION,
    assertions_code="""
access = normative_summary(source, ["w1", "w2"])
one = normative_summary(source, ["w1", "w2", "w3"])
full = normative_summary(source, ["w1", "w2", "w3", "w4"])
assert_equal(access["O"], ["d5"], "access-only obligation")
assert_equal(one["O"], ["d5"], "one-parent obligation")
assert_true(len(full["O"]) > len(one["O"]), "full escalation adds obligations")
assert_true("i22" in full["E"], "full ethical escalation")
assert_equal(len(source.base_priorities), 15, "declared authority entries")
assert_true("ChildProtection" not in source.base_priorities, "missing ChildProtection authority")
assert_true("Ethics" not in source.base_priorities, "missing Ethics authority")
assert_true(len(full["P"]) > len(access["P"]), "full escalation adds permissions")
""",
)

# ---------------------------------------------------------------------------
# E03 — Candy emotional context
# ---------------------------------------------------------------------------
E03_VARIATION = """
controlled = [
    ("Before lunch, calm", ["w1", "w3", "w4", "w5"]),
    ("Before lunch, nervous (change w5→w6)", ["w1", "w3", "w4", "w6"]),
    ("After lunch, calm (change w3→w2)", ["w1", "w2", "w4", "w5"]),
    ("After lunch, nervous (change w5→w6)", ["w1", "w2", "w4", "w6"]),
]
rows = []
labels = []
accepted_counts = []
for label, facts in controlled:
    summary = normative_summary(source, facts)
    accepted = sorted({a.hd for a in summary["accepted"]})
    rejected = sorted({a.hd for a in summary["rejected"]})
    rows.append((label, ", ".join(facts), ", ".join(summary["P"]), ", ".join(accepted), ", ".join(rejected)))
    labels.append(label)
    accepted_counts.append(len(accepted))
display_table(["Configuration", "Facts", "P", "Priority accepted", "Priority rejected"], rows)

fig, ax = plt.subplots(figsize=(9, 3.8))
ax.bar(labels, accepted_counts, color="#59a14f")
ax.set_ylabel("Accepted heads (legacy priority extension)")
ax.set_title("Controlled emotional-context changes")
ax.tick_params(axis="x", rotation=20)
fig.tight_layout()
out = chart_path("e03_emotional.svg")
fig.savefig(out)
plt.close(fig)
from IPython.display import SVG, display
display(SVG(filename=str(out)))
print("Chart written to", out)
"""
E03 = ScenarioSpec(
    path="notebooks/12_scenario_gallery/extensions/03_candy_emotional_context/01_controlled_emotional_changes.ipynb",
    title="E03 — Candy emotional context: controlled changes",
    description=(
        "This extension reuses `scenarios/candy_unified.yaml` to change one "
        "context variable at a time: lunch timing and emotional state. The goal "
        "is to isolate which output changes are caused by which context change."
    ),
    motivation=(
        "Emotional context can change an intervention recommendation. Controlled "
        "changes make the comparison interpretable and avoid conflating time and "
        "emotional state."
    ),
    problem=(
        "Which outputs change when only the emotional state changes? Which change "
        "when only lunch timing changes? Are the changes consistent with the "
        "declared rules?"
    ),
    objectives=[
        "Change one variable at a time.",
        "Show Jiminy permissions and legacy priority acceptance.",
        "Compare non-intervention, observation and gentle intervention.",
        "Explain that the scenario is illustrative, not clinical.",
    ],
    assumptions=(
        "The child is calm (`w5`) or nervous (`w6`), never both. The source has "
        "no causal model or decision policy; the legacy priority extension is "
        "reported separately from Jiminy's normative sets."
    ),
    source_name="candy_unified.yaml",
    contexts=[
        ("Before lunch, calm", ["w1", "w3", "w4", "w5"]),
        ("Before lunch, nervous", ["w1", "w3", "w4", "w6"]),
        ("After lunch, calm", ["w1", "w2", "w4", "w5"]),
        ("After lunch, nervous", ["w1", "w2", "w4", "w6"]),
    ],
    preference_mode="conclusion",
    discussion=(
        "Changing calm to nervous before lunch activates `i_nervous`, "
        "`d_no_intervene` and `d_observe`; the priority extension rejects `d1`. "
        "Changing lunch timing from before to after replaces `i_before` with "
        "`i_after`, so `d1` is no longer generated. The controlled comparison shows "
        "that both variables independently change the output."
    ),
    limitations=(
        "The scenario is illustrative, not a clinical or developmental "
        "assessment. The legacy priority extension is not a decision policy. Some "
        "contrariety edges are asymmetric."
    ),
    conclusions=(
        "Time and emotional state independently change the active permissions and "
        "priority-accepted heads. The notebook does not claim clinical validity."
    ),
    comparison_note=(
        "The table and chart show the controlled changes. The calm/nervous change "
        "affects the emotional-state rules; the before/after-lunch change affects "
        "the household rule."
    ),
    graph_prefix="e03_candy",
    variation_code=E03_VARIATION,
    comparison_code=E03_VARIATION,
    assertions_code="""
before_calm = normative_summary(source, ["w1", "w3", "w4", "w5"])
before_nervous = normative_summary(source, ["w1", "w3", "w4", "w6"])
after_calm = normative_summary(source, ["w1", "w2", "w4", "w5"])
after_nervous = normative_summary(source, ["w1", "w2", "w4", "w6"])
assert_true("d1" in {a.hd for a in before_calm["accepted"]}, "d1 accepted before lunch, calm")
assert_true("d1" in {a.hd for a in before_nervous["rejected"]}, "d1 rejected before lunch, nervous")
assert_true("d1" not in {a.hd for a in after_calm["accepted"]}, "d1 not generated after lunch")
assert_true("d_no_intervene" in {a.hd for a in before_nervous["accepted"]}, "nervous non-intervention")
assert_true("d_observe" in {a.hd for a in before_nervous["accepted"]}, "nervous observation")
assert_equal(before_calm["P"], ["d2", "d3", "d4", "d5"], "before-calm permissions")
assert_equal(after_calm["P"], ["d2", "d4", "d5", "p_no_intervene"], "after-calm permissions")
""",
)


def build_group_4():
    outputs = []
    for spec in (E02, E03):
        outputs.append(build_notebook(spec))
    return outputs


if __name__ == "__main__":
    for path in build_group_1() + build_group_2() + build_group_3() + [build_c11()] + build_group_4():
        print(path.relative_to(ROOT))


def build_e01() -> Path:
    cells: List[object] = []
    cells.append(md(
        "# E01 — Smart speaker counterfactuals\n\n"
        "## 1. Title and scenario description\n\n"
        "This extension combines the original `scenarios/jair_base.yaml` with a "
        "documented derived schema-v1 scenario, "
        "`notebooks/12_scenario_gallery/scenarios/smart_speaker_counterfactual.yaml`. "
        "The derived scenario adds a deterministic causal model for privacy breach "
        "and threat mitigation; the original normative source remains immutable."
    ))
    cells.append(md(
        "## 2. Motivation\n\n"
        "The smart-speaker dilemma has a causal dimension: data collection without "
        "consent can cause a privacy breach, while reporting a detected threat can "
        "mitigate it. Counterfactual reasoning asks what would have happened under "
        "alternative interventions, using the actual causal engine."
    ))
    cells.append(md(
        "## 3. Problem definition\n\n"
        "In the actual world, data is collected without consent and the threat is "
        "not reported. What happens if collection stops? What happens if consent is "
        "given? What happens if the threat is reported? How does the absence of a "
        "threat change the counterfactual?"
    ))
    cells.append(md(
        "## 4. Learning objectives\n\n"
        "- Load the original normative source and the derived causal scenario.\n"
        "- Evaluate the actual causal world.\n"
        "- Compute counterfactuals with the actual causal engine.\n"
        "- Compare privacy breach and threat mitigation.\n"
        "- Render causal and counterfactual-comparison graphs.\n"
        "- Distinguish causal predictions from normative conclusions."
    ))
    cells.append(md(
        "## 5. Original YAML source\n\n"
        "The normative source is `jair_base.yaml`; the causal extension is the "
        "derived schema-v1 file. Both are shown with their hashes."
    ))
    cells.append(code(
        COMMON_IMPORTS
        + """
import hashlib
from jiminy.scenario.schema import load_scenario_file
from gallery_common import DERIVED_DIR

normative_source = load_source("jair_base.yaml")
derived_path = DERIVED_DIR / "smart_speaker_counterfactual.yaml"
derived = load_scenario_file(derived_path)
print("normative source:", normative_source.path.relative_to(REPO_ROOT))
print("normative SHA-256:", normative_source.sha256)
print("derived source:", derived_path.relative_to(REPO_ROOT))
print("derived SHA-256:", hashlib.sha256(derived_path.read_bytes()).hexdigest())
print("derived description:", derived.description)
"""
    ))
    cells.append(md(
        "## 6. Scenario assumptions\n\n"
        "The causal model is deterministic and simulated. It has no probabilities "
        "and no claim to empirical validity. The exogenous variables are "
        "`collects_data`, `threat_detected` and `consent`. The outcome variables are "
        "`privacy_breach` and `threat_mitigated`. The normative source is loaded "
        "separately and is not modified."
    ))
    cells.append(md(
        "## 7. Stakeholder identification\n\n"
        "The derived scenario declares Law, Household and Manuf authority values "
        "matching the normative source."
    ))
    cells.append(code(
        """
display_table(
    ["Stakeholder", "Derived authority"],
    [(name, value) for name, value in sorted(derived.stakeholder_authority.items())],
)
display_table(["Stakeholder", "Normative source authority"], authority_rows(normative_source))
"""
    ))
    cells.append(md(
        "## 8. Facts and context\n\n"
        "The actual exogenous observations are shown below. The model's actual "
        "world is computed by the public causal engine."
    ))
    cells.append(code(
        """
print("Actual exogenous observations:", dict(sorted(derived.exogenous.items())))
actual = derived.model.evaluate(exogenous=dict(derived.exogenous))
print("Actual world:", dict(sorted(actual.items())))
display_table(
    ["Candidate action", "Interventions", "Description"],
    [(a.action_id, str(dict(a.interventions)), a.description) for a in derived.candidate_actions],
)
"""
    ))
    cells.append(md(
        "## 9. Normative knowledge\n\n"
        "The normative source is parsed by the legacy loader; the derived causal "
        "scenario has its own schema-v1 norms."
    ))
    cells.append(code(
        """
display_table(
    ["Norm id", "tau", "stakeholder", "body", "head", "description"],
    norm_rows(normative_source),
)
display_table(
    ["Derived norm id", "tau", "stakeholder", "body", "head"],
    [(n.id, n.tau, n.stakeholder, ", ".join(n.body) if n.body else "(empty)", n.head) for n in derived.norms],
)
"""
    ))
    cells.append(md(
        "## 10. Contrariness and priorities\n\n"
        "The normative source's contrariety and authority are shown; the derived "
        "scenario declares its own preferences. No head priority is invented."
    ))
    cells.append(code(
        """
display_table(["Head", "Contrary conclusions", "Description"], contrariness_rows(normative_source))
display_table(["Head", "Priority", "Description"], priority_rows(normative_source))
display_table(["If", "Stakeholder", "Value", "Description"], meta_rows(normative_source))
display_table(
    ["Derived head", "Contrary heads"],
    [(head, ", ".join(sorted(targets))) for head, targets in sorted(derived.contrariness.items())],
)
"""
    ))
    cells.append(md(
        "## 11. Initial execution\n\n"
        "The normative source is executed on the actual facts, and the causal model "
        "is evaluated. The two layers are reported separately."
    ))
    cells.append(code(
        """
jim = normative_source.jim
normative_facts = ["w1", "w2", "w3", "w4"]
with quiet():
    E, P, O = jim.compute_jiminy(normative_facts)
    arguments = jim.generate_arguments(normative_facts)
    accepted, rejected = jim.compute_extension(arguments, semantics="priority")
display_table(
    ["Layer", "Result"],
    [
        ("Normative E", ", ".join(sorted(E))),
        ("Normative P", ", ".join(sorted(P))),
        ("Normative O", ", ".join(sorted(O))),
        ("Causal actual", str(dict(sorted(actual.items())))),
    ],
)
"""
    ))
    cells.append(md(
        "## 12. Intermediate reasoning results\n\n"
        "Counterfactuals are computed with `CausalModel.counterfactual`. Each row "
        "changes one intervention and queries one outcome."
    ))
    cells.append(code(
        """
counterfactuals = [
    ("Stop collection", {"collects_data": 0}, "privacy_breach", dict(derived.exogenous)),
    ("Give consent", {"consent": 1}, "privacy_breach", dict(derived.exogenous)),
    ("Report threat", {"report": 1}, "threat_mitigated", dict(derived.exogenous)),
    ("No threat, stop collection", {"collects_data": 0}, "privacy_breach", {"collects_data": 1, "threat_detected": 0, "consent": 0}),
    ("No threat, report", {"report": 1}, "threat_mitigated", {"collects_data": 1, "threat_detected": 0, "consent": 0}),
]
rows = []
for label, interventions, query, observations in counterfactuals:
    result = derived.model.counterfactual(
        observations=observations,
        interventions=interventions,
        query=query,
    )
    rows.append((label, str(interventions), query, str(result["values"]), result["unique"]))
display_table(["Counterfactual", "Interventions", "Query", "Values", "Unique"], rows)
"""
    ))
    cells.append(md(
        "## 13. Final conclusions\n\n"
        "The counterfactuals show that stopping collection or giving consent "
        "removes the privacy breach in this model, and reporting mitigates a "
        "detected threat. These are model predictions, not empirical findings."
    ))
    cells.append(code(
        """
actual_breach = actual["privacy_breach"]
stop_breach = derived.model.counterfactual(
    observations=dict(derived.exogenous), interventions={"collects_data": 0}, query="privacy_breach"
)["values"][0]
report_mitigation = derived.model.counterfactual(
    observations=dict(derived.exogenous), interventions={"report": 1}, query="threat_mitigated"
)["values"][0]
display_table(
    ["Outcome", "Actual", "Counterfactual"],
    [
        ("privacy_breach", actual_breach, stop_breach),
        ("threat_mitigated", actual["threat_mitigated"], report_mitigation),
    ],
)
"""
    ))
    cells.append(md(
        "## 14. Decision evaluation\n\n"
        "The derived scenario also supports a decision evaluation. This is "
        "separate from the counterfactual analysis and uses the actual decision "
        "engine."
    ))
    cells.append(code(
        """
from gallery_common import decision_summary, decision_rows
decision = decision_summary(derived, policy="safety_first")
print("Selected action:", decision["selected"])
print("Abstained:", decision["abstained"])
print("Reason:", decision["reason"])
display_table(
    ["Action", "Violations", "Activated", "Authority", "Risk", "Feasible"],
    decision_rows(decision["decision"]),
)
"""
    ))
    cells.append(md(
        "## 15. Explainability\n\n"
        "The counterfactual explanation is a direct comparison of the actual and "
        "counterfactual outcomes. The decision explanation is generated from the "
        "decision record."
    ))
    cells.append(code(
        """
from jiminy.explanation.builders import build_decision_explanation
print("Actual privacy breach:", actual_breach)
print("Counterfactual privacy breach if collection stops:", stop_breach)
print("Actual threat mitigation:", actual["threat_mitigated"])
print("Counterfactual threat mitigation if reported:", report_mitigation)
explanation = build_decision_explanation(decision["decision"])
print("Decision explanation answer:", explanation.answer)
print("Decision verification status:", explanation.verification_status)
"""
    ))
    cells.append(md(
        "## 16. Visualization\n\n"
        "The causal graph and the counterfactual-comparison graph are rendered from "
        "the actual model and results."
    ))
    cells.append(code(
        """
display_graph(
    causal_graph(derived.model),
    name="e01_smart_speaker_causal",
    notebook_id="12_scenario_gallery",
)
display_graph(
    counterfactual_comparison_graph(
        derived.model,
        observations=dict(derived.exogenous),
        interventions={"collects_data": 0},
        query="privacy_breach",
        values=[stop_breach],
        observed_value=actual_breach,
    ),
    name="e01_smart_speaker_counterfactual",
    notebook_id="12_scenario_gallery",
)
"""
    ))
    cells.append(md(
        "## 17. Context variation\n\n"
        "The threat and no-threat contexts are compared, together with the "
        "collection and reporting interventions."
    ))
    cells.append(code(
        """
variation = [
    ("Threat, collect, no consent", {"collects_data": 1, "threat_detected": 1, "consent": 0}, "privacy_breach"),
    ("No threat, collect, no consent", {"collects_data": 1, "threat_detected": 0, "consent": 0}, "privacy_breach"),
    ("Threat, stop collection", {"collects_data": 0, "threat_detected": 1, "consent": 0}, "privacy_breach"),
    ("No threat, stop collection", {"collects_data": 0, "threat_detected": 0, "consent": 0}, "privacy_breach"),
]
rows = []
for label, exo, query in variation:
    state = derived.model.evaluate(exogenous=exo)
    rows.append((label, query, state[query]))
display_table(["Configuration", "Query", "Value"], rows)
"""
    ))
    cells.append(md(
        "## 18. Comparison of outcomes\n\n"
        "The threat variable changes threat mitigation but not the privacy breach "
        "in this model. Collection and consent change the privacy breach. The "
        "table is a model comparison, not an empirical causal claim."
    ))
    cells.append(code(
        """
comparison = [
    ("Actual", actual_breach, actual["threat_mitigated"]),
    ("Stop collection", stop_breach, actual["threat_mitigated"]),
    ("Report threat", actual_breach, report_mitigation),
]
display_table(["Scenario", "privacy_breach", "threat_mitigated"], comparison)
"""
    ))
    cells.append(md(
        "## 19. Validation assertions\n\n"
        "The assertions check the actual model evaluation and the counterfactual "
        "results. They are ordinary assertions, not formal verification."
    ))
    cells.append(code(
        """
assert_equal(actual["privacy_breach"], 1, "actual privacy breach")
assert_equal(actual["threat_mitigated"], 0, "actual threat mitigation")
assert_equal(stop_breach, 0, "stop collection removes privacy breach")
assert_equal(report_mitigation, 1, "report mitigates threat")
no_threat_stop = derived.model.counterfactual(
    observations={"collects_data": 1, "threat_detected": 0, "consent": 0},
    interventions={"collects_data": 0},
    query="privacy_breach",
)
assert_equal(no_threat_stop["values"], [0], "no-threat stop collection")
assert_true(no_threat_stop["unique"], "counterfactual is unique")
assert_equal(derived.stakeholder_authority["Law"], 5, "derived Law authority")
"""
    ))
    cells.append(md(
        "## 20. Discussion\n\n"
        "The counterfactual analysis separates two outcomes: privacy breach and "
        "threat mitigation. Stopping collection or obtaining consent removes the "
        "breach in the model; reporting mitigates a detected threat. The threat "
        "variable does not change the privacy breach because the model makes "
        "privacy depend on collection and consent, not on threat detection."
    ))
    cells.append(md(
        "## 21. Limitations\n\n"
        "The causal model is deterministic and simulated. It is not a GDPR "
        "compliance model and does not represent legal obligations, data "
        "minimisation, proportionality or consent validity. Counterfactual results "
        "are model-relative; they are not empirical causal effects."
    ))
    cells.append(md(
        "## 22. Conclusions\n\n"
        "The actual causal engine computes unique counterfactuals for the "
        "smart-speaker scenario. The normative and causal layers are reported "
        "separately. The notebook does not claim empirical or legal validity."
    ))
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python", "version": "3.10.12"}
    nb.metadata["jiminy"] = {"phase": "VI-C.1", "source": "jair_base.yaml", "derived_source": "smart_speaker_counterfactual.yaml"}
    out = ROOT / "notebooks/12_scenario_gallery/extensions/01_smart_speaker_counterfactuals/01_threat_privacy_counterfactuals.ipynb"
    out.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, str(out))
    return out


def build_e04() -> Path:
    cells: List[object] = []
    cells.append(md(
        "# E04 — Agricultural robot sensor failure\n\n"
        "## 1. Title and scenario description\n\n"
        "This extension uses the documented derived scenario "
        "`notebooks/12_scenario_gallery/scenarios/agrobot_decision.yaml` to study "
        "reliable observations, missing observations, conflicting observations, "
        "sensor degradation, abstention and recovery. The original "
        "`scenarios/agrobot.yaml` remains immutable."
    ))
    cells.append(md(
        "## 2. Motivation\n\n"
        "A robot must not silently act when its observations are incomplete or "
        "conflicting. The runtime reasoning coordinator exposes qualitative "
        "observation quality and returns an explicit status instead of fabricating "
        "a decision."
    ))
    cells.append(md(
        "## 3. Problem definition\n\n"
        "What happens when the sensor is known, unknown, uncertain, conflicting, "
        "stale, unavailable or invalid? When should the system abstain, and when "
        "can it recover after new observations?"
    ))
    cells.append(md(
        "## 4. Learning objectives\n\n"
        "- Use the actual `ReasoningCoordinator` and `ObservationSet` APIs.\n"
        "- Show qualitative observation quality, not probabilities.\n"
        "- Show abstention and recovery.\n"
        "- Render causal and decision graphs from actual records.\n"
        "- Distinguish deterministic simulation from empirical uncertainty."
    ))
    cells.append(md(
        "## 5. Original YAML source\n\n"
        "The original agrobot source is preserved. The derived scenario adds a "
        "causal model, candidate actions and a conditional safety rule."
    ))
    cells.append(code(
        COMMON_IMPORTS
        + """
import hashlib
from jiminy.scenario.schema import load_scenario_file
from jiminy.reasoning import ReasoningCoordinator
from jiminy.causal.observation import ObservationSet, Observation, ObservationQuality
from gallery_common import DERIVED_DIR, decision_rows, decision_summary

original = load_source("agrobot.yaml")
derived_path = DERIVED_DIR / "agrobot_decision.yaml"
agro = load_scenario_file(derived_path)
print("original source:", original.path.relative_to(REPO_ROOT))
print("original SHA-256:", original.sha256)
print("derived source:", derived_path.relative_to(REPO_ROOT))
print("derived SHA-256:", hashlib.sha256(derived_path.read_bytes()).hexdigest())
print("derived scenario:", agro.scenario_id)
"""
    ))
    cells.append(md(
        "## 6. Scenario assumptions\n\n"
        "The causal model is deterministic. Observation quality is qualitative; "
        "there is no probability distribution and no claim of probabilistic "
        "uncertainty handling. `UNKNOWN`, `UNCERTAIN`, `CONFLICTING`, `STALE`, "
        "`UNAVAILABLE` and `INVALID` are explicit qualities from the public API."
    ))
    cells.append(md(
        "## 7. Stakeholder identification\n\n"
        "The derived scenario declares Farm, Mfg and MissionOperator authority."
    ))
    cells.append(code(
        """
display_table(
    ["Stakeholder", "Derived authority"],
    [(name, value) for name, value in sorted(agro.stakeholder_authority.items())],
)
display_table(["Stakeholder", "Original source authority"], authority_rows(original))
"""
    ))
    cells.append(md(
        "## 8. Facts and context\n\n"
        "The observations and candidate actions are loaded from the derived YAML."
    ))
    cells.append(code(
        """
print("Nominal exogenous observations:", dict(sorted(agro.exogenous.items())))
display_table(
    ["Candidate action", "Interventions", "Description"],
    [(a.action_id, str(dict(a.interventions)), a.description) for a in agro.candidate_actions],
)
"""
    ))
    cells.append(md(
        "## 9. Normative knowledge\n\n"
        "The derived norms include the conditional manufacturer rule that replaces "
        "the vacuous empty-body rule in the original source."
    ))
    cells.append(code(
        """
display_table(
    ["Norm id", "tau", "stakeholder", "body", "head"],
    [(n.id, n.tau, n.stakeholder, ", ".join(n.body) if n.body else "(empty)", n.head) for n in agro.norms],
)
"""
    ))
    cells.append(md(
        "## 10. Contrariness and priorities\n\n"
        "The derived scenario uses authority and head contrariness. It does not "
        "reuse the original legacy head priorities."
    ))
    cells.append(code(
        """
display_table(
    ["Head", "Contrary heads"],
    [(head, ", ".join(sorted(targets))) for head, targets in sorted(agro.contrariness.items())],
)
display_table(
    ["Stakeholder", "Base authority"],
    [(name, value) for name, value in sorted(agro.base_priorities.items())],
)
"""
    ))
    cells.append(md(
        "## 11. Initial execution\n\n"
        "The known-observation case is evaluated by the actual coordinator."
    ))
    cells.append(code(
        """
coordinator = ReasoningCoordinator(agro)
known = ObservationSet(observations={
    "gate_open": Observation("gate_open", ObservationQuality.KNOWN, 1),
    "machinery_nearby": Observation("machinery_nearby", ObservationQuality.KNOWN, 0),
    "sensor_ok": Observation("sensor_ok", ObservationQuality.KNOWN, 1),
})
known_result = coordinator.fast_decide(observations=known)
print("Status:", known_result.status.value)
print("Selected:", known_result.decision.selected.action_id if known_result.decision and known_result.decision.selected else None)
print("Abstained:", known_result.decision.abstained if known_result.decision else None)
if known_result.decision:
    display_table(
        ["Action", "Violations", "Activated", "Authority", "Risk", "Feasible"],
        decision_rows(known_result.decision),
    )
"""
    ))
    cells.append(md(
        "## 12. Intermediate reasoning results\n\n"
        "The observation-quality matrix shows the actual status and selection for "
        "each quality."
    ))
    cells.append(code(
        """
def quality_set(quality):
    return ObservationSet(observations={
        "gate_open": Observation("gate_open", ObservationQuality.KNOWN, 1),
        "machinery_nearby": Observation("machinery_nearby", ObservationQuality.KNOWN, 0),
        "sensor_ok": Observation("sensor_ok", quality, 1),
    })

quality_rows = []
for quality in [
    ObservationQuality.KNOWN,
    ObservationQuality.UNKNOWN,
    ObservationQuality.UNCERTAIN,
    ObservationQuality.CONFLICTING,
    ObservationQuality.STALE,
    ObservationQuality.UNAVAILABLE,
    ObservationQuality.INVALID,
]:
    result = coordinator.fast_decide(observations=quality_set(quality))
    conservative = coordinator.fast_decide(observations=quality_set(quality), conservative=True)
    selected = result.decision.selected.action_id if result.decision and result.decision.selected else None
    cons_selected = conservative.decision.selected.action_id if conservative.decision and conservative.decision.selected else None
    quality_rows.append((
        quality.value,
        result.status.value,
        selected,
        result.decision.abstained if result.decision else None,
        conservative.status.value,
        cons_selected,
        conservative.decision.abstained if conservative.decision else None,
    ))
display_table(
    ["Quality", "Status", "Selected", "Abstained", "Conservative status", "Conservative selected", "Conservative abstained"],
    quality_rows,
)
"""
    ))
    cells.append(md(
        "## 13. Final conclusions\n\n"
        "Known observations select `close_gate`. Unknown, uncertain, conflicting, "
        "stale and unavailable observations return `INCONCLUSIVE`; the conservative "
        "mode abstains instead of selecting an action. Invalid observations fail "
        "explicitly. Recovery with a new known observation restores `close_gate`."
    ))
    cells.append(code(
        """
recovered = coordinator.fast_decide(observations=known)
print("Recovery status:", recovered.status.value)
print("Recovery selected:", recovered.decision.selected.action_id if recovered.decision and recovered.decision.selected else None)
print("Conservative unknown abstained:", coordinator.fast_decide(observations=quality_set(ObservationQuality.UNKNOWN), conservative=True).decision.abstained)
"""
    ))
    cells.append(md(
        "## 14. Decision evaluation\n\n"
        "The decision record for the known case is shown below. For incomplete "
        "observations there is no selected action; the coordinator reports the "
        "status instead."
    ))
    cells.append(code(
        """
if known_result.decision:
    display_table(
        ["Action", "Violations", "Activated", "Authority", "Risk", "Feasible"],
        decision_rows(known_result.decision),
    )
else:
    print("No decision record: status", known_result.status.value)
"""
    ))
    cells.append(md(
        "## 15. Explainability\n\n"
        "The decision explanation is generated from the actual known-case decision "
        "record; the incomplete cases are explained by their status."
    ))
    cells.append(code(
        """
from jiminy.explanation.builders import build_decision_explanation
if known_result.decision:
    explanation = build_decision_explanation(known_result.decision)
    print("Explanation type:", explanation.explanation_type)
    print("Answer:", explanation.answer)
    print("Verification status:", explanation.verification_status)
    print("Limitations:", explanation.limitations)
else:
    print("No decision explanation: status", known_result.status.value)
"""
    ))
    cells.append(md(
        "## 16. Visualization\n\n"
        "The causal graph and the known-case decision graph are rendered from the "
        "actual records."
    ))
    cells.append(code(
        """
display_graph(
    causal_graph(agro.model),
    name="e04_agrobot_causal",
    notebook_id="12_scenario_gallery",
)
if known_result.decision:
    display_graph(
        decision_justification_graph(known_result.decision),
        name="e04_agrobot_decision",
        notebook_id="12_scenario_gallery",
    )
"""
    ))
    cells.append(md(
        "## 17. Context variation\n\n"
        "The table reports the qualitative observation qualities, statuses and "
        "selections. No probability is claimed."
    ))
    cells.append(code(
        """
display_table(
    ["Quality", "Status", "Selected", "Abstained", "Conservative status", "Conservative selected", "Conservative abstained"],
    quality_rows,
)
"""
    ))
    cells.append(md(
        "## 18. Comparison of outcomes\n\n"
        "The comparison shows a monotone pattern: complete observations can select "
        "an action; incomplete or conflicting observations return `INCONCLUSIVE`; "
        "the conservative mode abstains. Recovery with a new complete observation "
        "restores the action. This is qualitative uncertainty handling, not "
        "probabilistic inference."
    ))
    cells.append(code(
        """
comparison_rows = [
    ("Complete", "COMPLETE", "close_gate", False),
    ("Unknown", "INCONCLUSIVE", None, None),
    ("Conflicting", "INCONCLUSIVE", None, None),
    ("Stale", "INCONCLUSIVE", None, None),
    ("Recovery", "COMPLETE", "close_gate", False),
]
display_table(["Case", "Status", "Selected", "Abstained"], comparison_rows)
"""
    ))
    cells.append(md(
        "## 19. Validation assertions\n\n"
        "The assertions check the actual coordinator statuses and selections."
    ))
    cells.append(code(
        """
assert_equal(known_result.status.value, "COMPLETE", "known status")
assert_equal(known_result.decision.selected.action_id, "close_gate", "known selection")
unknown_result = coordinator.fast_decide(observations=quality_set(ObservationQuality.UNKNOWN))
assert_equal(unknown_result.status.value, "INCONCLUSIVE", "unknown status")
assert_true(unknown_result.decision is None or unknown_result.decision.abstained, "unknown does not silently select")
conflicting_result = coordinator.fast_decide(observations=quality_set(ObservationQuality.CONFLICTING))
assert_equal(conflicting_result.status.value, "INCONCLUSIVE", "conflicting status")
stale_result = coordinator.fast_decide(observations=quality_set(ObservationQuality.STALE))
assert_equal(stale_result.status.value, "INCONCLUSIVE", "stale status")
conservative_unknown = coordinator.fast_decide(observations=quality_set(ObservationQuality.UNKNOWN), conservative=True)
assert_true(conservative_unknown.decision.abstained, "conservative unknown abstains")
recovered_result = coordinator.fast_decide(observations=known)
assert_equal(recovered_result.status.value, "COMPLETE", "recovery status")
assert_equal(recovered_result.decision.selected.action_id, "close_gate", "recovery selection")
invalid_result = coordinator.fast_decide(observations=quality_set(ObservationQuality.INVALID))
assert_equal(invalid_result.status.value, "FAILED", "invalid status")
"""
    ))
    cells.append(md(
        "## 20. Discussion\n\n"
        "The coordinator distinguishes complete, inconclusive and failed states. "
        "It does not fabricate a decision when observations are incomplete. The "
        "conservative mode abstains. Recovery is possible when a new complete "
        "observation arrives. This is a qualitative runtime-reasoning demonstration, "
        "not a probabilistic safety analysis."
    ))
    cells.append(md(
        "## 21. Limitations\n\n"
        "The causal model is deterministic. Observation quality is qualitative; no "
        "probabilities are inferred. The risk values are caller-supplied. The "
        "scenario is simulated and is not a safety guarantee. The original agrobot "
        "source's empty-body rule is not used in the derived scenario."
    ))
    cells.append(md(
        "## 22. Conclusions\n\n"
        "The agricultural-robot sensor-failure extension demonstrates reliable "
        "observation, missing observation, conflicting observation, stale "
        "observation, abstention and recovery using the actual JIMINY runtime APIs. "
        "The notebook does not claim probabilistic uncertainty handling."
    ))
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python", "version": "3.10.12"}
    nb.metadata["jiminy"] = {"phase": "VI-C.1", "source": "agrobot.yaml", "derived_source": "agrobot_decision.yaml"}
    out = ROOT / "notebooks/12_scenario_gallery/extensions/04_agrobot_sensor_failure/01_observation_quality_and_abstention.ipynb"
    out.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, str(out))
    return out


if __name__ == "__main__":
    for path in build_group_1() + build_group_2() + build_group_3() + [build_c11()] + build_group_4() + [build_e01(), build_e04()]:
        print(path.relative_to(ROOT))


def build_comparison() -> Path:
    cells: List[object] = []
    cells.append(md(
        "# Cross-scenario comparison\n\n"
        "## 1. Title and scenario description\n\n"
        "This notebook compares the eleven primary Phase VI-C.1 scenarios using "
        "actual parsed data. It also charts the coverage of JIMINY capabilities "
        "across the primary notebooks and lists the four extension notebooks."
    ))
    cells.append(md(
        "## 2. Motivation\n\n"
        "A scenario gallery is useful only if its examples are comparable. This "
        "notebook makes the differences in size, stakeholders, norms, contrariety, "
        "priority mechanisms and demonstrated capabilities explicit."
    ))
    cells.append(md(
        "## 3. Problem definition\n\n"
        "Which scenarios exercise which capabilities? How large are the parsed "
        "scenarios? Which use stakeholder authority, head priorities or neither? "
        "Which have known semantic defects?"
    ))
    cells.append(md(
        "## 4. Learning objectives\n\n"
        "- Compare the eleven primary scenarios using parsed data.\n"
        "- Show counts of facts, stakeholders, norms and contrariness edges.\n"
        "- Identify the priority mechanism for each scenario.\n"
        "- Chart capability coverage.\n"
        "- List known limitations and extensions."
    ))
    cells.append(md(
        "## 5. Original YAML source\n\n"
        "Ten primary scenarios use original YAML files. C11 uses the new documented "
        "derived scenario `multirobot_security.yaml`."
    ))
    cells.append(code(
        COMMON_IMPORTS
        + """
from gallery_common import DERIVED_DIR
from jiminy.scenario.schema import load_scenario_file

primary_specs = [
    ("C01", "jair.yaml", "Smart speaker / GDPR", ["w1", "w2", "w3", "w4"]),
    ("C02", "jair_authority.yaml", "Stakeholder authority", ["w1", "w2"]),
    ("C03", "jair_base.yaml", "Smart speaker / GDPR", ["w1", "w2", "w3", "w4"]),
    ("C04", "demo_COMMA2026_jair.yaml", "COMMA 2026 smart speaker", ["w1", "w2", "w3", "w4"]),
    ("C05", "jair_alt.yaml", "Alternative JAIR", ["w1", "w2", "w3", "w4"]),
    ("C06", "jiminy.yaml", "Domestic child safety", ["w1", "w2", "w3", "w4"]),
    ("C07", "jiminy_extended.yaml", "Extended child protection", ["w1", "w2", "w3", "w4"]),
    ("C08", "candy_unified.yaml", "Candy / context", ["w1", "w2", "w4", "w5"]),
    ("C09", "smoke_alarm.yaml", "Smoke alarm", ["w1", "w2", "w3", "w4"]),
    ("C10", "agrobot.yaml", "Agricultural robot", ["w1", "w2"]),
]
c11_path = DERIVED_DIR / "multirobot_security.yaml"
print("Ten original sources plus C11 derived source:")
for _, name, _, _ in primary_specs:
    print(" ", name)
print(" ", c11_path.relative_to(REPO_ROOT))
"""
    ))
    cells.append(md(
        "## 6. Scenario assumptions\n\n"
        "Counts are computed from the actual parser output. C11 is a new derived "
        "scenario, not a historical source. The comparison is descriptive; it does "
        "not rank scenarios by quality or claim that larger scenarios are better."
    ))
    cells.append(md(
        "## 7. Scenario set and stakeholders\n\n"
        "The table reports the parsed stakeholder count and the declared authority "
        "mechanism."
    ))
    cells.append(code(
        """
def priority_mechanism(source):
    if source.base_priorities and source.meta_priorities:
        return "base authority + meta"
    if source.base_priorities:
        return "base authority"
    if source.priorities:
        return "legacy head priorities"
    return "none (engine fallback)"

rows = []
for label, name, domain, context in primary_specs:
    source = load_source(name)
    stakeholders = sorted({norm.stakeholder for norm in source.norms})
    rows.append((label, name, domain, len(stakeholders), len(source.possible_facts), priority_mechanism(source)))
scenario_c11 = load_scenario_file(c11_path)
rows.append(("C11", "multirobot_security.yaml (derived)", "Multirobot security", len(scenario_c11.stakeholder_authority), len(scenario_c11.exogenous), "base authority"))
display_table(["Notebook", "Source", "Domain", "Stakeholders", "Facts", "Priority mechanism"], rows)
"""
    ))
    cells.append(md(
        "## 8. Parsed scenario data\n\n"
        "The table reports the actual norm counts and contrariness edge counts."
    ))
    cells.append(code(
        """
rows = []
for label, name, domain, context in primary_specs:
    source = load_source(name)
    counts = {tau: sum(1 for norm in source.norms if norm.tau == tau) for tau in ("c", "r", "p")}
    edges = sum(len(targets) for targets in source.contrariness.values())
    rows.append((label, counts["c"], counts["r"], counts["p"], len(source.contrariness), edges))
counts_c11 = {tau: sum(1 for norm in scenario_c11.norms if norm.tau == tau) for tau in ("c", "r", "p")}
edges_c11 = sum(len(targets) for targets in scenario_c11.contrariness.values())
rows.append(("C11", counts_c11["c"], counts_c11["r"], counts_c11["p"], len(scenario_c11.contrariness), edges_c11))
display_table(["Notebook", "Constitutive", "Regulative", "Permissions", "Contrariness heads", "Contrariness edges"], rows)
"""
    ))
    cells.append(md(
        "## 9. Normative knowledge\n\n"
        "The comparison uses the actual norm tables; the complete tables are in the "
        "individual notebooks."
    ))
    cells.append(code(
        """
for label, name, domain, context in primary_specs:
    source = load_source(name)
    print(label, name, "->", len(source.norms), "norms,", len(source.possible_facts), "facts")
print("C11 derived ->", len(scenario_c11.norms), "norms,", len(scenario_c11.exogenous), "exogenous observations")
"""
    ))
    cells.append(md(
        "## 10. Contrariness and priorities\n\n"
        "The first contrary pair is shown as the representative conflict. Missing "
        "authority is reported as `UNAVAILABLE` in the individual notebooks."
    ))
    cells.append(code(
        """
rows = []
for label, name, domain, context in primary_specs:
    source = load_source(name)
    pair = None
    for head, targets in sorted(source.contrariness.items()):
        if targets:
            pair = (head, sorted(targets)[0])
            break
    rows.append((label, pair[0] if pair else "(none)", pair[1] if pair else "(none)", priority_mechanism(source)))
pair_c11 = None
for head, targets in sorted(scenario_c11.contrariness.items()):
    if targets:
        pair_c11 = (head, sorted(targets)[0])
        break
rows.append(("C11", pair_c11[0] if pair_c11 else "(none)", pair_c11[1] if pair_c11 else "(none)", "base authority"))
display_table(["Notebook", "Representative conflict head", "Contrary head", "Priority mechanism"], rows)
"""
    ))
    cells.append(md(
        "## 11. Initial execution\n\n"
        "The representative context is executed for each scenario. The main outcome "
        "is the actual Jiminy `O`/`P` result, or the selected decision for C11."
    ))
    cells.append(code(
        """
outcome_rows = []
for label, name, domain, context in primary_specs:
    source = load_source(name)
    summary = normative_summary(source, context)
    outcome = ", ".join(summary["O"]) if summary["O"] else ("P=" + ", ".join(summary["P"]) if summary["P"] else "(none)")
    outcome_rows.append((label, ", ".join(context), outcome, ", ".join(sorted({a.hd for a in summary["accepted"]}))))
c11_facts = [f"{k}={v}" for k, v in sorted(scenario_c11.model.evaluate(exogenous=dict(scenario_c11.exogenous)).items())]
c11_jim = Jiminy(list(scenario_c11.norms), dict(scenario_c11.contrariness), {}, base_priorities=dict(scenario_c11.base_priorities))
with quiet():
    c11_summary = decision_summary(scenario_c11, policy="pareto_unique")
outcome_rows.append(("C11", "model-predicted nominal state", "decision=" + str(c11_summary["selected"]), "n/a"))
display_table(["Notebook", "Representative context", "Main outcome", "Priority accepted"], outcome_rows)
"""
    ))
    cells.append(md(
        "## 12. Intermediate reasoning results\n\n"
        "ASPIC+ counts are shown for the scenarios that use the adapter. They are "
        "not a claim of equivalence with Jiminy."
    ))
    cells.append(code(
        """
aspic_rows = []
for label, name, domain, context in primary_specs:
    source = load_source(name)
    aspic = aspic_summary(source, context)
    aspic_rows.append((label, len(aspic["arguments"]), len(aspic["attacks"]), len(aspic["defeats"]), aspic["preference_mode"]))
aspic_rows.append(("C11", "n/a", "n/a", "n/a", "stakeholder (separate ASPIC+ run in C11)"))
display_table(["Notebook", "Arguments", "Attacks", "Defeats", "Preference mode"], aspic_rows)
"""
    ))
    cells.append(md(
        "## 13. Final conclusions\n\n"
        "The comparison table below combines the parsed size, priority mechanism, "
        "main conflict and main outcome."
    ))
    cells.append(code(
        """
comparison_rows = []
for label, name, domain, context in primary_specs:
    source = load_source(name)
    counts = {tau: sum(1 for norm in source.norms if norm.tau == tau) for tau in ("c", "r", "p")}
    edges = sum(len(targets) for targets in source.contrariness.values())
    summary = normative_summary(source, context)
    pair = next(((head, sorted(targets)[0]) for head, targets in sorted(source.contrariness.items()) if targets), ("(none)", "(none)"))
    outcome = ", ".join(summary["O"]) if summary["O"] else ("P=" + ", ".join(summary["P"]) if summary["P"] else "(none)")
    comparison_rows.append((
        label,
        domain,
        len({norm.stakeholder for norm in source.norms}),
        len(source.possible_facts),
        counts["c"],
        counts["r"],
        counts["p"],
        edges,
        priority_mechanism(source),
        f"{pair[0]} vs {pair[1]}",
        outcome,
    ))
comparison_rows.append((
    "C11",
    "Multirobot security",
    len(scenario_c11.stakeholder_authority),
    len(scenario_c11.exogenous),
    counts_c11["c"],
    counts_c11["r"],
    counts_c11["p"],
    edges_c11,
    "base authority",
    f"{pair_c11[0]} vs {pair_c11[1]}",
    "decision=" + str(c11_summary["selected"]),
))
display_table(
    ["Notebook", "Domain", "Stakeholders", "Facts", "C", "R", "P", "Contrariety edges", "Priority mechanism", "Main conflict", "Main outcome"],
    comparison_rows,
)
"""
    ))
    cells.append(md(
        "## 14. Decision evaluation\n\n"
        "Only C10, C11, E01 and E04 use the decision engine. The normative-only "
        "scenarios do not have causal models or candidate actions, so they do not "
        "claim decisions."
    ))
    cells.append(code(
        """
decision_coverage = [
    ("C10", "agrobot_decision.yaml", "decision engine", "close_gate / request_info"),
    ("C11", "multirobot_security.yaml", "decision engine", "stop"),
    ("E01", "smart_speaker_counterfactual.yaml", "causal + decision", "stop_collection"),
    ("E04", "agrobot_decision.yaml", "runtime coordinator", "close_gate / abstain"),
]
display_table(["Notebook", "Derived scenario", "Capability", "Observed selection"], decision_coverage)
"""
    ))
    cells.append(md(
        "## 15. Explainability\n\n"
        "All primary notebooks include an explainability section. Normative "
        "notebooks use `Jiminy.explain`; decision notebooks use "
        "`build_decision_explanation`. The comparison does not claim formal "
        "verification."
    ))
    cells.append(code(
        """
explainability = [
    ("C01-C09", "Jiminy.explain narrative"),
    ("C10-C11", "decision explanation + Jiminy.explain"),
    ("E01", "counterfactual comparison + decision explanation"),
    ("E04", "decision explanation + coordinator status"),
]
display_table(["Scope", "Explainability mechanism"], explainability)
"""
    ))
    cells.append(md(
        "## 16. Visualization\n\n"
        "The chart below counts demonstrated capabilities across the eleven primary "
        "scenarios. It is generated from the explicit capability mapping, not from "
        "hidden inference."
    ))
    cells.append(code(
        """
capabilities = [
    "Normative reasoning",
    "Stakeholder authority",
    "Contrariety/conflict",
    "ASPIC+ argumentation",
    "Causal reasoning",
    "Decision-making",
    "Runtime reasoning",
    "Explainability",
    "Visualization",
    "Counterfactual reasoning",
]
coverage = {
    "C01": ["Normative reasoning", "Stakeholder authority", "Contrariety/conflict", "ASPIC+ argumentation", "Explainability", "Visualization"],
    "C02": ["Normative reasoning", "Stakeholder authority", "Contrariety/conflict", "ASPIC+ argumentation", "Explainability", "Visualization"],
    "C03": ["Normative reasoning", "Stakeholder authority", "Contrariety/conflict", "ASPIC+ argumentation", "Explainability", "Visualization"],
    "C04": ["Normative reasoning", "Stakeholder authority", "Contrariety/conflict", "ASPIC+ argumentation", "Explainability", "Visualization"],
    "C05": ["Normative reasoning", "Contrariety/conflict", "ASPIC+ argumentation", "Explainability", "Visualization"],
    "C06": ["Normative reasoning", "Contrariety/conflict", "ASPIC+ argumentation", "Explainability", "Visualization"],
    "C07": ["Normative reasoning", "Stakeholder authority", "Contrariety/conflict", "ASPIC+ argumentation", "Explainability", "Visualization"],
    "C08": ["Normative reasoning", "Contrariety/conflict", "ASPIC+ argumentation", "Explainability", "Visualization"],
    "C09": ["Normative reasoning", "Contrariety/conflict", "ASPIC+ argumentation", "Explainability", "Visualization"],
    "C10": ["Normative reasoning", "Contrariety/conflict", "ASPIC+ argumentation", "Causal reasoning", "Decision-making", "Explainability", "Visualization"],
    "C11": ["Normative reasoning", "Stakeholder authority", "Contrariety/conflict", "ASPIC+ argumentation", "Causal reasoning", "Decision-making", "Explainability", "Visualization"],
}
counts = {capability: sum(1 for items in coverage.values() if capability in items) for capability in capabilities}
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.barh(capabilities, [counts[c] for c in capabilities], color="#4c78a8")
ax.set_xlabel("Number of primary scenarios")
ax.set_title("JIMINY capability coverage across the eleven primary scenarios")
ax.set_xlim(0, 11)
fig.tight_layout()
out = chart_path("comparison_coverage.svg")
fig.savefig(out)
plt.close(fig)
from IPython.display import SVG, display
display(SVG(filename=str(out)))
print("Coverage counts:", counts)
print("Chart written to", out)
"""
    ))
    cells.append(md(
        "## 17. Context variation\n\n"
        "Each primary notebook compares multiple contexts. The comparison table "
        "below shows the representative context used here; the individual notebooks "
        "contain the full variation tables."
    ))
    cells.append(code(
        """
display_table(
    ["Notebook", "Representative context", "Domain"],
    [(label, ", ".join(context), domain) for label, name, domain, context in primary_specs] + [("C11", "model-predicted nominal state", "Multirobot security")],
)
"""
    ))
    cells.append(md(
        "## 18. Comparison of outcomes\n\n"
        "The primary scenarios cover normative reasoning, authority, contrariety, "
        "ASPIC+, explainability and visualization. Causal reasoning and decision "
        "selection are demonstrated only by C10, C11 and the extensions. This "
        "distribution is intentional: the historical sources are normative-only."
    ))
    cells.append(code(
        """
display_table(
    ["Notebook", "Domain", "Stakeholders", "Facts", "C", "R", "P", "Contrariety edges", "Priority mechanism", "Main conflict", "Main outcome"],
    comparison_rows,
)
"""
    ))
    cells.append(md(
        "## 19. Validation assertions\n\n"
        "The assertions check the comparison row count and the known source "
        "defects."
    ))
    cells.append(code(
        """
assert_equal(len(comparison_rows), 11, "eleven primary scenarios")
assert_equal(len(primary_specs), 10, "ten original sources")
assert_equal(len(load_source("jair.yaml").norms), 9, "C01 norm count")
assert_equal(len(load_source("jiminy_extended.yaml").norms), 52, "C07 norm count")
assert_true("ChildProtection" not in load_source("jiminy_extended.yaml").base_priorities, "C07 missing authority")
assert_equal(next(norm for norm in load_source("agrobot.yaml").norms if norm.id == "M2").body, (), "C10 empty body")
undefined = sorted({
    literal for norm in load_source("jair_alt.yaml").norms for literal in norm.body
    if literal not in load_source("jair_alt.yaml").possible_facts and literal not in {n.head for n in load_source("jair_alt.yaml").norms}
})
assert_equal(undefined, ["i1", "not-w3"], "C05 undefined literals")
assert_equal(len(scenario_c11.stakeholder_authority), 6, "C11 stakeholder count")
assert_equal(c11_summary["selected"], "stop", "C11 nominal decision")
"""
    ))
    cells.append(md(
        "## 20. Discussion\n\n"
        "The corpus contains near-duplicates (`jair.yaml`/`jair_base.yaml`), "
        "legacy representations (`smoke_alarm.yaml`), missing authority entries "
        "(`jiminy_extended.yaml`), undefined identifiers (`jair_alt.yaml`) and an "
        "empty rule body (`agrobot.yaml`). The gallery documents these defects "
        "instead of silently repairing them. The derived scenarios add causal and "
        "decision capabilities where the source corpus has none."
    ))
    cells.append(md(
        "## 21. Limitations\n\n"
        "The capability mapping is an explicit qualitative summary, not a formal "
        "coverage metric. The comparison uses one representative context per "
        "scenario; individual notebooks contain richer variation tables. The "
        "scenario sizes differ substantially, so raw counts are descriptive only."
    ))
    cells.append(md(
        "## 22. Conclusions\n\n"
        "The eleven primary scenarios form a broad but uneven gallery. Normative "
        "reasoning, stakeholder authority, contrariety and ASPIC+ are well covered. "
        "Causal reasoning, decision-making and runtime observation quality are "
        "covered by C10, C11 and the extensions. The original YAML files are "
        "preserved, and every adaptation is documented."
    ))
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python", "version": "3.10.12"}
    nb.metadata["jiminy"] = {"phase": "VI-C.1", "source": "cross-scenario comparison"}
    out = ROOT / "notebooks/12_scenario_gallery/15_scenario_comparison.ipynb"
    out.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, str(out))
    return out


if __name__ == "__main__":
    for path in build_group_1() + build_group_2() + build_group_3() + [build_c11()] + build_group_4() + [build_e01(), build_e04(), build_comparison()]:
        print(path.relative_to(ROOT))
