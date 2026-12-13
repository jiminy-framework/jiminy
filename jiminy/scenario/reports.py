## @file reports.py
## @brief Scenario report generation (JSON, Markdown, graphs, certificates).

"""Scenario reports (Phase V §9).

For each scenario the reporter writes a machine-readable result, a
human-readable Markdown report, the reasoning graphs, explanation records and
certificates, a verification report and the accountability record.  Simulated
outcomes are labelled explicitly.  The output directory is configurable.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Union

from ..aspic.certificates import (
    build_acceptance_certificate,
    build_argument_certificate,
    build_attack_certificate,
    build_defeat_certificate,
    verify_acceptance_certificate,
    verify_argument_certificate,
    verify_attack_certificate,
    verify_defeat_certificate,
)
from ..aspic.explanations import theory_hash
from ..aspic.integration import from_jiminy
from ..causal.aspic_bridge import (
    claims_from_model,
    claims_to_aspic_theory,
    merge_theories,
)
from ..causal.model import CausalModel
from ..decision import DecisionEngine
from ..engine import Jiminy
from ..explanation import (
    apply_verification,
    assess_completeness,
    build_accountability_explanation,
    build_argumentative_explanation,
    build_causal_explanation,
    build_contrastive_explanation,
    build_counterfactual_explanation,
    build_decision_explanation,
    build_logical_explanation,
    build_normative_explanation,
    verify_explanation_record,
)
from ..visualization import views
from ..visualization.graph import (
    BackendUnavailable,
    ReasoningGraph,
    VisualizationError,
    render_graph,
)
from .runner import run_scenario_object
from .schema import Scenario, load_scenario_file


def _jiminy(scenario: Scenario) -> Jiminy:
    return Jiminy(
        list(scenario.norms),
        dict(scenario.contrariness),
        {},
        context_desc={},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities=dict(scenario.base_priorities),
        meta_priorities=[],
    )


def _actual_world(scenario: Scenario) -> Dict[str, Any]:
    return scenario.model.evaluate(exogenous=dict(scenario.exogenous))


def _context_facts(world: Mapping[str, Any]) -> List[str]:
    return [f"{name}={world[name]}" for name in sorted(world)]


def _selected_interventions(decision: Any) -> Dict[str, Any]:
    return dict(decision.selected.interventions) if decision.selected else {}


def _render_views(
    graphs: Mapping[str, ReasoningGraph], directory: Path
) -> Dict[str, Dict[str, Optional[str]]]:
    directory.mkdir(parents=True, exist_ok=True)
    rendered: Dict[str, Dict[str, Optional[str]]] = {}
    for name, graph in graphs.items():
        issues = graph.validate()
        if issues:
            rendered[name] = {"error": "; ".join(issues)}
            continue
        entry: Dict[str, Optional[str]] = {}
        dot_path = render_graph(graph, directory / f"{name}.dot", format="dot")
        entry["dot"] = str(dot_path)
        json_path = render_graph(
            graph, directory / f"{name}.json", format="json"
        )
        entry["json"] = str(json_path)
        mermaid_path = render_graph(
            graph, directory / f"{name}.mmd", format="mermaid"
        )
        entry["mermaid"] = str(mermaid_path)
        for fmt in ("svg", "png"):
            try:
                path = render_graph(
                    graph, directory / f"{name}.{fmt}", format=fmt
                )
                entry[fmt] = str(path)
            except BackendUnavailable as exc:
                entry[fmt] = None
                entry["backend_error"] = str(exc)
            except VisualizationError as exc:
                entry[fmt] = None
                entry["render_error"] = str(exc)
        rendered[name] = entry
    return rendered


def _build_graphs(
    scenario: Scenario,
    record: Mapping[str, Any],
    jim: Jiminy,
    decision: Any,
    merged_theory: Any,
    aspic_arguments: List[Any],
    aspic_attacks: List[Any],
    aspic_defeats: List[Any],
    aspic_acceptance: Any,
    world: Mapping[str, Any],
    context_facts: List[str],
    selected_interventions: Mapping[str, Any],
) -> Dict[str, ReasoningGraph]:
    arguments = jim.generate_arguments(context_facts)
    accepted, rejected = jim.compute_extension(arguments, semantics="priority")
    graphs: Dict[str, ReasoningGraph] = {
        "normative_reasoning": views.normative_reasoning_graph(
            jim, context_facts, accepted=accepted, rejected=rejected
        ),
        "stakeholder_preference": views.stakeholder_preference_graph(
            jim, arguments
        ),
        "aspic_argument_construction": views.aspic_argument_graph(
            merged_theory, arguments=aspic_arguments
        ),
        "attack_graph": views.attack_graph(
            merged_theory, attacks=aspic_attacks, arguments=aspic_arguments
        ),
        "defeat_graph": views.defeat_graph(
            merged_theory, defeats=aspic_defeats, arguments=aspic_arguments
        ),
        "argument_acceptance": views.argument_acceptance_graph(
            merged_theory, aspic_acceptance, arguments=aspic_arguments
        ),
        "structural_causal": views.causal_graph(scenario.model),
        "decision_justification": views.decision_justification_graph(decision),
    }
    graphs["intervention"] = views.intervention_graph(
        scenario.model,
        selected_interventions,
        exogenous=scenario.exogenous,
        query=scenario.outcome_variable,
    )
    counterfactual = record.get("counterfactual_analysis", {}).get(
        decision.selected.action_id if decision.selected else ""
    )
    if counterfactual is None:
        counterfactual = scenario.model.counterfactual(
            observations=dict(world),
            interventions=dict(selected_interventions),
            query=scenario.outcome_variable,
        )
    graphs["counterfactual_comparison"] = (
        views.counterfactual_comparison_graph(
            scenario.model,
            observations=world,
            interventions=selected_interventions,
            query=scenario.outcome_variable,
            values=counterfactual.get("values", []),
            observed_value=world.get(scenario.outcome_variable),
        )
    )
    accountability_record = record.get("accountability_record")
    if not accountability_record:
        accountability_record = {
            "decision_id": f"{scenario.scenario_id}:decision",
            "event_id": f"{scenario.scenario_id}:event",
            "agent_id": f"{scenario.scenario_id}:agent",
            "action": {},
            "world": dict(world),
            "norm_statuses": [],
        }
    graphs["accountability_provenance"] = views.accountability_graph(
        accountability_record
    )
    integrated_input: Dict[str, Any] = dict(record)
    integrated_input["model"] = scenario.model
    integrated_input["graph"] = [list(edge) for edge in scenario.model.graph()]
    graphs["integrated_explanation"] = views.integrated_explanation_graph(
        integrated_input
    )
    return graphs


def _render_markdown(
    scenario: Scenario,
    record: Mapping[str, Any],
    decision: Any,
    explanations: Mapping[str, Any],
    verification: Mapping[str, Any],
    rendered: Mapping[str, Any],
) -> str:
    lines: List[str] = []
    lines.append(f"# Scenario report — {scenario.scenario_id}")
    lines.append("")
    lines.append(f"> {scenario.description}")
    lines.append("")
    lines.append(
        "> **Simulated.** Outcomes in this report are model predictions labelled "
        "`simulated`; they are not real-world experimental results."
    )
    lines.append("")
    lines.append("## Metadata")
    lines.append("")
    lines.append(f"- Scenario schema version: `1.0`")
    lines.append(f"- Causal model: `{scenario.model.name}`")
    lines.append(f"- Model hash: `{scenario.model.hash()}`")
    lines.append(f"- Outcome variable: `{scenario.outcome_variable}`")
    lines.append("")
    lines.append("## Observations")
    lines.append("")
    for name, value in sorted(record.get("observations", {}).items()):
        lines.append(f"- `{name}={value}`")
    lines.append("")
    lines.append("## Candidate actions")
    lines.append("")
    for candidate in record.get("candidate_actions", []):
        lines.append(
            f"- `{candidate['action_id']}`: {candidate['interventions']}"
        )
    lines.append("")
    lines.append("## Decision")
    lines.append("")
    lines.append(f"- Policy: `{record['decision'].get('policy')}`")
    lines.append(
        f"- Selected: `{record['decision'].get('selected')}`"
    )
    lines.append(
        f"- Abstained: `{record['decision'].get('abstained')}`"
    )
    lines.append(f"- Reason: {record['decision'].get('reason')}")
    lines.append("")
    lines.append("| Action | Violations | Risk | Authority | Activated |")
    lines.append("|---|---|---|---|---|")
    for entry in record["decision"].get("ranked", []):
        criteria = entry.get("criteria", {})
        lines.append(
            f"| {entry.get('action_id')} | {criteria.get('violations')} | "
            f"{criteria.get('risk')} | {criteria.get('authority')} | "
            f"{criteria.get('activated')} |"
        )
    lines.append("")
    lines.append("## Predicted consequences (simulated)")
    lines.append("")
    for action_id, values in sorted(
        record.get("predicted_consequences", {}).items()
    ):
        lines.append(f"- `{action_id}`: {values}")
    lines.append("")
    lines.append("## Counterfactual analysis")
    lines.append("")
    for action_id, values in sorted(
        record.get("counterfactual_analysis", {}).items()
    ):
        lines.append(f"- `{action_id}`: {values}")
    lines.append("")
    lines.append("## Causal analysis")
    lines.append("")
    causal = record.get("causal_analysis", {})
    lines.append(f"- Outcome: `{causal.get('outcome_variable')}={causal.get('outcome_value')}`")
    lines.append(f"- Responsibility: {causal.get('responsibility')}")
    for cause in causal.get("causes", []):
        lines.append(
            f"- Cause: {cause.get('variables')} = {cause.get('values')}"
        )
    lines.append("")
    lines.append("## ASPIC+ argumentation")
    lines.append("")
    aspic = record.get("aspic", {})
    lines.append(f"- Arguments: {len(aspic.get('arguments', []))}")
    lines.append(f"- Attacks: {len(aspic.get('attacks', []))}")
    lines.append(f"- Defeats: {len(aspic.get('defeats', []))}")
    acceptance = aspic.get("acceptance", {})
    lines.append(
        f"- Skeptical conclusions: {acceptance.get('skeptical_conclusions')}"
    )
    lines.append(
        "- **Note:** Argument acceptance is not proof of causation."
    )
    lines.append("")
    lines.append("## Explanations")
    lines.append("")
    for kind, explanation in sorted(explanations.items()):
        lines.append(
            f"### {kind.capitalize()} (`{explanation.explanation_id}`)"
        )
        lines.append("")
        lines.append(f"- Question: {explanation.question}")
        lines.append(f"- Answer: {explanation.answer}")
        lines.append(
            f"- Verification: `{explanation.verification_status}`; "
            f"completeness: `{explanation.completeness_status}`"
        )
        lines.append("")
    lines.append("## Verification")
    lines.append("")
    lines.append(f"- All verified: `{verification.get('all_verified')}`")
    lines.append(
        f"- Causal explanation verified: "
        f"`{(record.get('causal_explanation_verification') or {}).get('verified')}`"
    )
    lines.append(
        f"- Separated counterfactual composition claimed: "
        f"`{(record.get('separated_counterfactual') or {}).get('composition_claimed')}`"
    )
    lines.append("")
    lines.append("| Explanation | Verification | Completeness |")
    lines.append("|---|---|---|")
    for kind, status in sorted(verification.get("explanation_statuses", {}).items()):
        completeness = verification.get("completeness_statuses", {}).get(kind)
        lines.append(f"| {kind} | `{status}` | `{completeness}` |")
    lines.append("")
    lines.append("## Accountability")
    lines.append("")
    accountability = record.get("accountability_record")
    if accountability:
        lines.append(f"- Decision id: `{accountability.get('decision_id')}`")
        lines.append(f"- Event id: `{accountability.get('event_id')}`")
        lines.append(f"- Agent id: `{accountability.get('agent_id')}`")
        lines.append(f"- Model hash: `{accountability.get('model_hash')}`")
    else:
        lines.append("_No accountability record (no action selected)._")
    lines.append("")
    lines.append("## Graphs")
    lines.append("")
    for name, entry in sorted(rendered.items()):
        if "dot" in entry:
            lines.append(f"- `{name}`: `{entry['dot']}`")
        elif "error" in entry:
            lines.append(f"- `{name}`: ERROR — {entry['error']}")
    lines.append("")
    return "\n".join(lines) + "\n"


def generate_scenario_report(
    scenario_or_path: Union[str, Path, Scenario],
    output_dir: Union[str, Path] = "reports",
) -> Dict[str, Any]:
    """Generate all artifacts for one scenario under ``output_dir``."""
    if isinstance(scenario_or_path, Scenario):
        scenario = scenario_or_path
    else:
        scenario = load_scenario_file(scenario_or_path)

    record = run_scenario_object(scenario)
    jim = _jiminy(scenario)
    world = _actual_world(scenario)
    context_facts = _context_facts(world)
    decision_engine = DecisionEngine(
        jim,
        scenario.model,
        dict(scenario.exogenous),
        stakeholder_authority=dict(scenario.stakeholder_authority),
        risk=dict(scenario.risk),
    )
    baseline_world = scenario.model.evaluate(
        exogenous=dict(scenario.exogenous)
    )
    decision = decision_engine.decide(
        list(scenario.candidate_actions),
        policy=scenario.policy,
        baseline_outcome=baseline_world[scenario.outcome_variable],
        outcome_variable=scenario.outcome_variable,
    )
    selected_interventions = _selected_interventions(decision)

    causal_claims = claims_from_model(
        scenario.model,
        scenario.exogenous,
        variables=[scenario.outcome_variable],
        interventions=selected_interventions,
        observations=dict(world),
        include_causes_for=scenario.outcome_variable,
    )
    normative_theory = from_jiminy(
        jim, context_facts, preference_mode="stakeholder"
    )
    merged_theory = merge_theories(
        normative_theory,
        claims_to_aspic_theory(causal_claims),
        description=f"{scenario.scenario_id}: normative + causal theory",
    )
    aspic_arguments = merged_theory.build_arguments()
    aspic_attacks = merged_theory.attacks(aspic_arguments)
    aspic_defeats = merged_theory.defeats(
        aspic_arguments, attacks=aspic_attacks
    )
    aspic_acceptance = merged_theory.acceptance(
        "grounded",
        arguments=aspic_arguments,
        defeats=aspic_defeats,
        backend="reference",
    )

    explanations: Dict[str, Any] = {}
    outcome_value = world.get(scenario.outcome_variable)
    explanations["causal"] = build_causal_explanation(
        scenario.model,
        scenario.exogenous,
        scenario.outcome_variable,
        outcome_value,
        record=record.get("causal_explanation"),
    )
    if decision.selected is not None:
        counterfactual = record.get("counterfactual_analysis", {}).get(
            decision.selected.action_id, {}
        )
        explanations["counterfactual"] = build_counterfactual_explanation(
            scenario.model,
            observations=world,
            interventions=selected_interventions,
            query=scenario.outcome_variable,
            values=counterfactual.get("values", []),
            unique=counterfactual.get("unique"),
        )
    explanations["decision"] = build_decision_explanation(decision)
    explanations["contrastive"] = build_contrastive_explanation(
        question=(
            f"Why was {decision.selected.action_id} selected rather than "
            "the alternatives?"
            if decision.selected is not None
            else "Why did the decision abstain?"
        ),
        answer=decision.reason,
        chosen=(
            decision.selected.action_id if decision.selected is not None else None
        ),
        alternatives=[
            candidate.action_id
            for candidate, _, _ in decision.ranked
            if decision.selected is None
            or candidate.action_id != decision.selected.action_id
        ],
        criteria={
            candidate.action_id: criteria.to_dict()
            for candidate, _, criteria in decision.ranked
        },
        pareto_frontier=decision.pareto_frontier,
        unresolved=decision.unresolved,
        assumptions=decision.evidence.get("assumptions", []),
        reason=decision.reason,
    )
    if decision.selected_result is not None:
        result = decision.selected_result
        norm_statuses = [status.to_dict() for status in result.norm_statuses]
        explanations["normative"] = build_normative_explanation(
            question="Which norms apply to the selected action?",
            answer=(
                f"Selected action {decision.selected.action_id} activates "
                f"{len(result.activated)} norm(s) and violates "
                f"{len(result.violations)} norm(s)."
            ),
            applicable_norms=[
                status
                for status in norm_statuses
                if status.get("applicable")
            ],
            obligations=sorted(result.obligations),
            permissions=sorted(result.permissions),
            violations=[status.norm_id for status in result.violations],
            activated=[status.norm_id for status in result.activated],
            context={fact: True for fact in result.context},
            stakeholders=sorted(
                {
                    status.stakeholder
                    for status in result.norm_statuses
                }
            ),
        )
        explanations["logical"] = build_logical_explanation(
            question="Which facts and norms support the selected action?",
            answer=(
                f"The selected action {decision.selected.action_id} is supported "
                f"by the active context and the institutional closure."
            ),
            context={fact: True for fact in result.context},
            evidence=[
                {"kind": "fact", "value": fact}
                for fact in sorted(result.context)
            ],
            conclusions=sorted(result.obligations | result.permissions),
            derivation_steps=[
                {
                    "norm_id": status.norm_id,
                    "head": status.reason,
                }
                for status in result.activated
            ],
            rules=[status.norm_id for status in result.activated],
        )
    explanations["argumentative"] = build_argumentative_explanation(
        question="Which arguments support or attack the selected action?",
        answer=(
            "The ASPIC+ theory exposes the support, attack and defeat structure; "
            "acceptance is not proof of causation."
        ),
        conclusion=(
            decision.selected.action_id if decision.selected is not None else ""
        ),
        arguments=record["aspic"]["arguments"],
        attacks=record["aspic"]["attacks"],
        defeats=record["aspic"]["defeats"],
        acceptance=record["aspic"]["acceptance"],
        semantics="grounded",
        provenance={"theory_hash": theory_hash(merged_theory)},
    )
    if record.get("accountability_record"):
        explanations["accountability"] = build_accountability_explanation(
            record["accountability_record"],
            verification=record.get("verification"),
        )

    verification_reports: Dict[str, Any] = {}
    completeness_reports: Dict[str, Any] = {}
    for kind, explanation in explanations.items():
        if kind in {"causal", "counterfactual"}:
            report = verify_explanation_record(explanation, model=scenario.model)
            completeness = assess_completeness(
                explanation, model=scenario.model
            )
        elif kind == "argumentative":
            report = verify_explanation_record(
                explanation, theory=merged_theory
            )
            completeness = assess_completeness(
                explanation, theory=merged_theory
            )
        else:
            report = verify_explanation_record(explanation)
            completeness = assess_completeness(explanation)
        verification_reports[kind] = report
        completeness_reports[kind] = completeness
        apply_verification(explanation, report)
        apply_verification(explanation, completeness)

    verification = {
        "causal_explanation": verification_reports.get("causal"),
        "argumentative_explanation": verification_reports.get("argumentative"),
        "counterfactual_explanation": verification_reports.get("counterfactual"),
        "decision_explanation": verification_reports.get("decision"),
        "accountability_explanation": verification_reports.get("accountability"),
        "explanations": verification_reports,
        "completeness": completeness_reports,
        "explanation_statuses": {
            kind: explanation.verification_status
            for kind, explanation in explanations.items()
        },
        "completeness_statuses": {
            kind: explanation.completeness_status
            for kind, explanation in explanations.items()
        },
        "record_all_verified": bool(record.get("verification", {}).get("all_verified")),
        "causal_engine_verified": bool(
            (record.get("causal_explanation_verification") or {}).get("verified")
        ),
        "simulated": True,
    }

    graphs = _build_graphs(
        scenario,
        record,
        jim,
        decision,
        merged_theory,
        aspic_arguments,
        aspic_attacks,
        aspic_defeats,
        aspic_acceptance,
        world,
        context_facts,
        selected_interventions,
    )

    output = Path(output_dir) / scenario.scenario_id
    output.mkdir(parents=True, exist_ok=True)
    graphs_dir = output / "graphs"
    rendered = _render_views(graphs, graphs_dir)

    (output / "result.json").write_text(
        json.dumps(record, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    (output / "explanations.json").write_text(
        json.dumps(
            {kind: explanation.to_dict() for kind, explanation in explanations.items()},
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
    )
    aspic_certificates: Dict[str, Any] = {
        "arguments": [],
        "attacks": [],
        "defeats": [],
        "acceptance": None,
    }
    for argument in aspic_arguments:
        certificate = build_argument_certificate(argument)
        certificate["verification"] = verify_argument_certificate(
            merged_theory, certificate
        )
        aspic_certificates["arguments"].append(certificate)
    for attack in aspic_attacks:
        certificate = build_attack_certificate(
            merged_theory, attack, rebut="restricted"
        )
        certificate["verification"] = verify_attack_certificate(
            merged_theory, certificate
        )
        aspic_certificates["attacks"].append(certificate)
    for defeat in aspic_defeats:
        certificate = build_defeat_certificate(
            merged_theory, defeat, rebut="restricted"
        )
        certificate["verification"] = verify_defeat_certificate(
            merged_theory, certificate
        )
        aspic_certificates["defeats"].append(certificate)
    acceptance_conclusion = None
    if aspic_acceptance.skeptical_conclusions:
        acceptance_conclusion = sorted(
            str(conclusion) for conclusion in aspic_acceptance.skeptical_conclusions
        )[0]
    elif aspic_arguments:
        acceptance_conclusion = str(aspic_arguments[0].conclusion)
    if acceptance_conclusion is not None:
        try:
            certificate = build_acceptance_certificate(
                merged_theory,
                acceptance_conclusion,
                "grounded",
                mode="skeptical",
            )
            certificate["verification"] = verify_acceptance_certificate(
                merged_theory, certificate
            )
            aspic_certificates["acceptance"] = certificate
        except Exception as exc:  # noqa: BLE001 - record, do not hide
            aspic_certificates["acceptance"] = {
                "error": f"{type(exc).__name__}: {exc}"
            }
    certificates = {
        "causal": explanations["causal"].certificates,
        "causal_verification": explanations["causal"].payload.get("causes", []),
        "aspic": aspic_certificates,
    }
    (output / "certificates.json").write_text(
        json.dumps(certificates, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    (output / "verification.json").write_text(
        json.dumps(verification, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )
    (output / "accountability.json").write_text(
        json.dumps(
            record.get("accountability_record"),
            indent=2,
            sort_keys=True,
            default=str,
        ),
        encoding="utf-8",
    )
    (output / "counterfactual.json").write_text(
        json.dumps(
            {
                "counterfactual_analysis": record.get("counterfactual_analysis"),
                "separated_counterfactual": record.get("separated_counterfactual"),
            },
            indent=2,
            sort_keys=True,
            default=str,
        ),
        encoding="utf-8",
    )
    (output / "report.md").write_text(
        _render_markdown(
            scenario, record, decision, explanations, verification, rendered
        ),
        encoding="utf-8",
    )

    return {
        "scenario_id": scenario.scenario_id,
        "simulated": True,
        "output_dir": str(output),
        "result": str(output / "result.json"),
        "report": str(output / "report.md"),
        "explanations": str(output / "explanations.json"),
        "certificates": str(output / "certificates.json"),
        "verification": str(output / "verification.json"),
        "accountability": str(output / "accountability.json"),
        "counterfactual": str(output / "counterfactual.json"),
        "graphs": rendered,
        "graph_views": sorted(graphs),
    }


def generate_all_scenario_reports(
    scenario_dir: Union[str, Path] = "scenarios/phase_v",
    output_dir: Union[str, Path] = "reports",
) -> Dict[str, Any]:
    """Generate reports for every scenario file in ``scenario_dir``."""
    directory = Path(scenario_dir)
    reports = {}
    for path in sorted(directory.glob("*.yaml")) + sorted(directory.glob("*.yml")):
        reports[path.stem] = generate_scenario_report(path, output_dir)
    return {"reports": reports, "count": len(reports)}
