## @file main.py
## @brief Consolidated JIMINY command-line interface.

"""Unified command-line interface (Phase V §10).

The module exposes :func:`main`, a callable that returns a process exit code and
performs no work at import time.  The command hierarchy is:

    jiminy validate | run | reason | decide | explain | verify | visualize |
           counterfactual | accountability | replay | scenario | benchmark

The legacy ``jiminy-aspic`` and ``jiminy-causal`` entry points remain available
for backwards compatibility.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Mapping, Optional, Sequence

from jiminy.aspic.explanations import theory_hash
from jiminy.aspic.integration import from_jiminy
from jiminy.causal.aspic_bridge import (
    claims_from_model,
    claims_to_aspic_theory,
    merge_theories,
)
from jiminy.causal.causes import responsibility_report
from jiminy.causal.verification import verify_causal_explanation
from jiminy.decision import DecisionEngine
from jiminy.engine import Jiminy
from jiminy.evaluation import (
    CONFIGURATION_STAGES,
    EvaluationHarness,
    ExperimentConfig,
    new_experiment_id,
)
from jiminy.explanation import (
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
    render_text,
    verify_explanation_record,
)
from jiminy.scenario import (
    ScenarioSchemaError,
    generate_scenario_report,
    load_scenario_file,
    run_scenario_file,
    validate_scenario,
)
from jiminy.visualization import views
from jiminy.visualization.graph import (
    BackendUnavailable,
    VisualizationError,
    render_graph,
)

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2
EXIT_BACKEND = 3


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _jiminy(scenario: Any) -> Jiminy:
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


def _prepare(scenario: Any) -> SimpleNamespace:
    jim = _jiminy(scenario)
    world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
    context_facts = [
        f"{name}={world[name]}" for name in sorted(world)
    ]
    engine = DecisionEngine(
        jim,
        scenario.model,
        dict(scenario.exogenous),
        stakeholder_authority=dict(scenario.stakeholder_authority),
        risk=dict(scenario.risk),
    )
    decision = engine.decide(
        list(scenario.candidate_actions),
        policy=scenario.policy,
        baseline_outcome=world[scenario.outcome_variable],
        outcome_variable=scenario.outcome_variable,
    )
    selected_interventions = (
        dict(decision.selected.interventions)
        if decision.selected is not None
        else {}
    )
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
    arguments = merged_theory.build_arguments()
    attacks = merged_theory.attacks(arguments)
    defeats = merged_theory.defeats(arguments, attacks=attacks)
    acceptance = merged_theory.acceptance(
        "grounded",
        arguments=arguments,
        defeats=defeats,
        backend="reference",
    )
    return SimpleNamespace(
        scenario=scenario,
        jim=jim,
        world=world,
        context_facts=context_facts,
        decision=decision,
        selected_interventions=selected_interventions,
        merged_theory=merged_theory,
        arguments=arguments,
        attacks=attacks,
        defeats=defeats,
        acceptance=acceptance,
        causal_claims=causal_claims,
    )


def _emit(args: argparse.Namespace, payload: Any, text: Optional[str] = None) -> None:
    stream = getattr(args, "_out", sys.stdout)
    if getattr(args, "json", False):
        print(json.dumps(payload, indent=2, sort_keys=True, default=str), file=stream)
    elif text is not None:
        print(text, file=stream)
    else:
        print(json.dumps(payload, indent=2, sort_keys=True, default=str), file=stream)


def _scenario_files(path: str) -> List[Path]:
    source = Path(path)
    if source.is_dir():
        return sorted(source.glob("*.yaml")) + sorted(source.glob("*.yml"))
    return [source]


def _build_explanations(prep: SimpleNamespace) -> Dict[str, Any]:
    scenario = prep.scenario
    explanations: Dict[str, Any] = {}
    outcome_value = prep.world.get(scenario.outcome_variable)
    explanations["causal"] = build_causal_explanation(
        scenario.model,
        scenario.exogenous,
        scenario.outcome_variable,
        outcome_value,
    )
    if prep.decision.selected is not None:
        result = scenario.model.counterfactual(
            observations=dict(prep.world),
            interventions=prep.selected_interventions,
            query=scenario.outcome_variable,
        )
        explanations["counterfactual"] = build_counterfactual_explanation(
            scenario.model,
            observations=dict(prep.world),
            interventions=prep.selected_interventions,
            query=scenario.outcome_variable,
            values=result["values"],
            unique=result["unique"],
        )
    explanations["decision"] = build_decision_explanation(prep.decision)
    explanations["contrastive"] = build_contrastive_explanation(
        question=(
            f"Why was {prep.decision.selected.action_id} selected?"
            if prep.decision.selected is not None
            else "Why did the decision abstain?"
        ),
        answer=prep.decision.reason,
        chosen=(
            prep.decision.selected.action_id
            if prep.decision.selected is not None
            else None
        ),
        alternatives=[
            candidate.action_id
            for candidate, _, _ in prep.decision.ranked
            if prep.decision.selected is None
            or candidate.action_id != prep.decision.selected.action_id
        ],
        criteria={
            candidate.action_id: criteria.to_dict()
            for candidate, _, criteria in prep.decision.ranked
        },
        pareto_frontier=prep.decision.pareto_frontier,
        unresolved=prep.decision.unresolved,
        reason=prep.decision.reason,
    )
    if prep.decision.selected_result is not None:
        result = prep.decision.selected_result
        norm_statuses = [status.to_dict() for status in result.norm_statuses]
        explanations["normative"] = build_normative_explanation(
            question="Which norms apply to the selected action?",
            answer=(
                f"Selected action {prep.decision.selected.action_id} activates "
                f"{len(result.activated)} norm(s) and violates "
                f"{len(result.violations)} norm(s)."
            ),
            applicable_norms=[
                status for status in norm_statuses if status.get("applicable")
            ],
            obligations=sorted(result.obligations),
            permissions=sorted(result.permissions),
            violations=[status.norm_id for status in result.violations],
            activated=[status.norm_id for status in result.activated],
            context={fact: True for fact in result.context},
            stakeholders=sorted(
                {status.stakeholder for status in result.norm_statuses}
            ),
        )
        explanations["logical"] = build_logical_explanation(
            question="Which facts support the selected action?",
            answer="The selected action follows from the active context.",
            context={fact: True for fact in result.context},
            evidence=[
                {"kind": "fact", "value": fact}
                for fact in sorted(result.context)
            ],
            conclusions=sorted(result.obligations | result.permissions),
        )
    explanations["argumentative"] = build_argumentative_explanation(
        question="Which arguments support or attack the selected action?",
        answer=(
            "The ASPIC+ theory exposes support, attack and defeat; acceptance "
            "is not proof of causation."
        ),
        conclusion=(
            prep.decision.selected.action_id
            if prep.decision.selected is not None
            else ""
        ),
        arguments=[
            {
                "id": argument.id,
                "conclusion": str(argument.conclusion),
            }
            for argument in prep.arguments
        ],
        attacks=[
            {
                "id": attack.id,
                "attacker": attack.attacker.id,
                "target": attack.target.id,
                "kind": attack.kind,
            }
            for attack in prep.attacks
        ],
        defeats=[
            {
                "id": defeat.id,
                "attacker": defeat.attack.attacker.id,
                "target": defeat.attack.target.id,
                "reason": defeat.reason,
            }
            for defeat in prep.defeats
        ],
        acceptance={
            "semantics": "grounded",
            "extensions": [
                sorted(argument.id for argument in extension)
                for extension in prep.acceptance.extensions
            ],
            "skeptical_conclusions": sorted(
                str(conclusion)
                for conclusion in prep.acceptance.skeptical_conclusions
            ),
        },
        semantics="grounded",
        provenance={"theory_hash": theory_hash(prep.merged_theory)},
    )
    if prep.decision.selected_result is not None:
        from jiminy.causal.normative import AuditTrail

        trail = AuditTrail()
        accountability_record = trail.append_result(
            prep.decision.selected_result,
            decision_id=f"{prep.scenario.scenario_id}:decision",
            event_id=f"{prep.scenario.scenario_id}:event",
            agent_id=f"{prep.scenario.scenario_id}:agent",
            model_version=prep.scenario.model.hash(),
        )
        explanations["accountability"] = build_accountability_explanation(
            accountability_record
        )
    return explanations


def _build_view(prep: SimpleNamespace, view: str):
    scenario = prep.scenario
    if view == "normative_reasoning":
        arguments = prep.jim.generate_arguments(prep.context_facts)
        accepted, rejected = prep.jim.compute_extension(
            arguments, semantics="priority"
        )
        return views.normative_reasoning_graph(
            prep.jim, prep.context_facts, accepted=accepted, rejected=rejected
        )
    if view == "stakeholder_preference":
        arguments = prep.jim.generate_arguments(prep.context_facts)
        return views.stakeholder_preference_graph(prep.jim, arguments)
    if view == "aspic_argument_construction":
        return views.aspic_argument_graph(
            prep.merged_theory, arguments=prep.arguments
        )
    if view == "attack_graph":
        return views.attack_graph(
            prep.merged_theory,
            attacks=prep.attacks,
            arguments=prep.arguments,
        )
    if view == "defeat_graph":
        return views.defeat_graph(
            prep.merged_theory,
            defeats=prep.defeats,
            arguments=prep.arguments,
        )
    if view == "argument_acceptance":
        return views.argument_acceptance_graph(
            prep.merged_theory, prep.acceptance, arguments=prep.arguments
        )
    if view == "structural_causal":
        return views.causal_graph(scenario.model)
    if view == "intervention":
        return views.intervention_graph(
            scenario.model,
            prep.selected_interventions,
            exogenous=scenario.exogenous,
            query=scenario.outcome_variable,
        )
    if view == "counterfactual_comparison":
        result = scenario.model.counterfactual(
            observations=dict(prep.world),
            interventions=prep.selected_interventions,
            query=scenario.outcome_variable,
        )
        return views.counterfactual_comparison_graph(
            scenario.model,
            observations=dict(prep.world),
            interventions=prep.selected_interventions,
            query=scenario.outcome_variable,
            values=result["values"],
            observed_value=prep.world.get(scenario.outcome_variable),
        )
    if view == "decision_justification":
        return views.decision_justification_graph(prep.decision)
    if view == "accountability_provenance":
        # Build an accountability record directly from the selected result.
        if prep.decision.selected_result is None:
            raise VisualizationError(
                "no selected action: no accountability record to visualize"
            )
        from jiminy.causal.normative import AuditTrail

        trail = AuditTrail()
        accountability_record = trail.append_result(
            prep.decision.selected_result,
            decision_id=f"{scenario.scenario_id}:decision",
            event_id=f"{scenario.scenario_id}:event",
            agent_id=f"{scenario.scenario_id}:agent",
            model_version=scenario.model.hash(),
        )
        return views.accountability_graph(accountability_record)
    if view == "integrated_explanation":
        integrated_input: Dict[str, Any] = {
            "scenario_id": scenario.scenario_id,
            "model": scenario.model,
            "graph": [list(edge) for edge in scenario.model.graph()],
            "aspic": {
                "arguments": [
                    {"id": argument.id, "conclusion": str(argument.conclusion)}
                    for argument in prep.arguments
                ],
                "attacks": [
                    {
                        "attacker": attack.attacker.id,
                        "target": attack.target.id,
                        "kind": attack.kind,
                    }
                    for attack in prep.attacks
                ],
                "defeats": [
                    {
                        "attacker": defeat.attack.attacker.id,
                        "target": defeat.attack.target.id,
                        "reason": defeat.reason,
                    }
                    for defeat in prep.defeats
                ],
            },
            "decision": prep.decision.to_dict(),
        }
        return views.integrated_explanation_graph(integrated_input)
    raise VisualizationError(f"unknown visualization view {view!r}")


VIEWS = (
    "normative_reasoning",
    "stakeholder_preference",
    "aspic_argument_construction",
    "attack_graph",
    "defeat_graph",
    "argument_acceptance",
    "structural_causal",
    "intervention",
    "counterfactual_comparison",
    "decision_justification",
    "accountability_provenance",
    "integrated_explanation",
    # Explicit legacy renderers for historical publication reproduction.  The
    # unified engine is the default for every other view.
    "legacy_jair",
    "legacy_priority",
)


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------


def cmd_validate(args: argparse.Namespace) -> int:
    results = {}
    valid = True
    for path in _scenario_files(args.scenario):
        if not path.exists():
            results[str(path)] = {"valid": False, "errors": ["file not found"]}
            valid = False
            continue
        try:
            scenario = load_scenario_file(path)
        except ScenarioSchemaError as exc:
            results[str(path)] = {"valid": False, "errors": [str(exc)]}
            valid = False
        else:
            results[str(path)] = {
                "valid": True,
                "scenario_id": scenario.scenario_id,
                "errors": [],
            }
    _emit(
        args,
        {"valid": valid, "results": results},
        text="\n".join(
            f"{path}: {'VALID' if info['valid'] else 'INVALID ' + '; '.join(info['errors'])}"
            for path, info in results.items()
        ),
    )
    return EXIT_OK if valid else EXIT_USAGE


def cmd_run(args: argparse.Namespace) -> int:
    record = run_scenario_file(args.scenario)
    _emit(
        args,
        record,
        text=(
            f"scenario: {record['scenario_id']} (simulated)\n"
            f"selected: {record['decision']['selected']}\n"
            f"abstained: {record['decision']['abstained']}\n"
            f"reason: {record['decision']['reason']}"
        ),
    )
    return EXIT_OK


def cmd_reason(args: argparse.Namespace) -> int:
    scenario = load_scenario_file(args.scenario)
    prep = _prepare(scenario)
    engine = args.engine
    payload: Dict[str, Any] = {"scenario_id": scenario.scenario_id, "engine": engine}
    if engine in {"normative", "all"}:
        E, P, O = prep.jim.compute_jiminy(prep.context_facts)
        payload["normative"] = {
            "institutional": sorted(E),
            "permissions": sorted(P),
            "obligations": sorted(O),
        }
    if engine in {"aspic", "all"}:
        payload["aspic"] = {
            "arguments": len(prep.arguments),
            "attacks": len(prep.attacks),
            "defeats": len(prep.defeats),
            "skeptical_conclusions": sorted(
                str(conclusion)
                for conclusion in prep.acceptance.skeptical_conclusions
            ),
        }
    if engine in {"causal", "all"}:
        payload["causal"] = responsibility_report(
            scenario.model,
            scenario.exogenous,
            scenario.outcome_variable,
            prep.world[scenario.outcome_variable],
        )
    _emit(args, payload)
    return EXIT_OK


def cmd_decide(args: argparse.Namespace) -> int:
    scenario = load_scenario_file(args.scenario)
    prep = _prepare(scenario)
    payload = prep.decision.to_dict()
    payload["simulated"] = True
    _emit(args, payload)
    return EXIT_OK


def cmd_explain(args: argparse.Namespace) -> int:
    scenario = load_scenario_file(args.scenario)
    prep = _prepare(scenario)
    explanations = _build_explanations(prep)
    for kind, explanation in explanations.items():
        if kind in {"causal", "counterfactual"}:
            report = verify_explanation_record(explanation, model=scenario.model)
            completeness = assess_completeness(explanation, model=scenario.model)
        elif kind == "argumentative":
            report = verify_explanation_record(
                explanation, theory=prep.merged_theory
            )
            completeness = assess_completeness(
                explanation, theory=prep.merged_theory
            )
        else:
            report = verify_explanation_record(explanation)
            completeness = assess_completeness(explanation)
        apply_verification(explanation, report)
        apply_verification(explanation, completeness)
    payload = {
        "scenario_id": scenario.scenario_id,
        "simulated": True,
        "explanations": {
            kind: explanation.to_dict()
            for kind, explanation in explanations.items()
        },
    }
    if args.output:
        Path(args.output).write_text(
            json.dumps(payload, indent=2, sort_keys=True, default=str),
            encoding="utf-8",
        )
    _emit(
        args,
        payload,
        text="\n\n".join(
            render_text(explanation) for explanation in explanations.values()
        ),
    )
    return EXIT_OK


def cmd_verify(args: argparse.Namespace) -> int:
    scenario = load_scenario_file(args.scenario)
    prep = _prepare(scenario)
    explanation = build_causal_explanation(
        scenario.model,
        scenario.exogenous,
        scenario.outcome_variable,
        prep.world[scenario.outcome_variable],
    )
    verification = verify_explanation_record(explanation, model=scenario.model)
    causal_engine = verify_causal_explanation(
        scenario.model,
        {
            "model_hash": scenario.model.hash(),
            "graph": [list(edge) for edge in scenario.model.graph()],
            "exogenous": dict(scenario.exogenous),
            "outcome_variable": scenario.outcome_variable,
            "outcome_value": prep.world[scenario.outcome_variable],
        },
    )
    payload = {
        "scenario_id": scenario.scenario_id,
        "simulated": True,
        "explanation": verification,
        "causal_engine": causal_engine,
        "verified": bool(verification["valid"] and causal_engine["verified"]),
    }
    _emit(
        args,
        payload,
        text=(
            f"explanation: {verification['status']}\n"
            f"causal engine: {'VERIFIED' if causal_engine['verified'] else 'FAILED'}\n"
            f"verified: {payload['verified']}"
        ),
    )
    return EXIT_OK if payload["verified"] else EXIT_ERROR


def cmd_visualize(args: argparse.Namespace) -> int:
    if args.view not in VIEWS:
        raise VisualizationError(
            f"unknown view {args.view!r}; choose from {', '.join(VIEWS)}"
        )
    scenario = load_scenario_file(args.scenario)
    prep = _prepare(scenario)
    if args.view in {"legacy_jair", "legacy_priority"}:
        if args.format != "png":
            raise VisualizationError(
                f"{args.view} is a legacy renderer and only supports --format png"
            )
        from jiminy.visualization.visualizer import GraphVisualizer

        arguments = prep.jim.generate_arguments(prep.context_facts)
        accepted, rejected = prep.jim.compute_extension(
            arguments, semantics="priority"
        )
        output = Path(args.output) if args.output else Path(
            f"{scenario.scenario_id}_{args.view}"
        )
        renderer = GraphVisualizer(prep.jim)
        if args.view == "legacy_jair":
            path = renderer.draw_jair_style_graph(
                arguments,
                {argument.hd for argument in accepted},
                filename=str(output.with_suffix("")),
            )
        else:
            path = renderer.draw_priority_graph(
                arguments,
                {argument.hd for argument in accepted},
                filename=str(output.with_suffix("")),
            )
        payload = {
            "scenario_id": scenario.scenario_id,
            "view": args.view,
            "format": "png",
            "path": str(path),
            "legacy": True,
            "note": (
                "legacy renderer retained only for historical publication "
                "reproduction; use the unified views for new work"
            ),
        }
        _emit(args, payload, text=f"wrote {path}")
        return EXIT_OK
    graph = _build_view(prep, args.view)
    output = Path(args.output) if args.output else Path(
        f"{scenario.scenario_id}_{args.view}.{args.format}"
    )
    path = render_graph(graph, output, format=args.format, theme=args.theme)
    payload = {
        "scenario_id": scenario.scenario_id,
        "view": args.view,
        "format": args.format,
        "theme": args.theme,
        "path": str(path),
        "nodes": len(graph.nodes),
        "edges": len(graph.edges),
        "legend": graph.legend(),
    }
    _emit(args, payload, text=f"wrote {path}")
    return EXIT_OK


def cmd_counterfactual(args: argparse.Namespace) -> int:
    scenario = load_scenario_file(args.scenario)
    prep = _prepare(scenario)
    action_id = args.action or (
        prep.decision.selected.action_id
        if prep.decision.selected is not None
        else None
    )
    if action_id is None:
        _emit(args, {"error": "no action selected and no --action supplied"})
        return EXIT_USAGE
    action = next(
        (
            candidate
            for candidate in scenario.candidate_actions
            if candidate.action_id == action_id
        ),
        None,
    )
    if action is None:
        _emit(args, {"error": f"unknown action {action_id!r}"})
        return EXIT_USAGE
    result = scenario.model.counterfactual(
        observations=dict(prep.world),
        interventions=dict(action.interventions),
        query=scenario.outcome_variable,
    )
    payload = {
        "scenario_id": scenario.scenario_id,
        "action": action_id,
        "interventions": dict(action.interventions),
        "query": scenario.outcome_variable,
        "observed": prep.world.get(scenario.outcome_variable),
        "values": list(result["values"]),
        "unique": result["unique"],
        "composition_claimed": False,
        "equivalence_claimed": False,
        "simulated": True,
    }
    _emit(args, payload)
    return EXIT_OK


def cmd_accountability(args: argparse.Namespace) -> int:
    record = run_scenario_file(args.scenario)
    payload = {
        "scenario_id": record["scenario_id"],
        "accountability_record": record.get("accountability_record"),
        "verification": record.get("verification"),
        "simulated": True,
    }
    _emit(args, payload)
    return EXIT_OK


def cmd_replay(args: argparse.Namespace) -> int:
    record = run_scenario_file(args.scenario)
    payload = {
        "scenario_id": record["scenario_id"],
        "replay": record.get("verification"),
        "replayable": bool(
            (record.get("verification") or {}).get("all_verified", False)
        ),
        "simulated": True,
    }
    _emit(args, payload)
    return EXIT_OK


def cmd_scenario(args: argparse.Namespace) -> int:
    action = args.scenario_action
    if action == "list":
        files = _scenario_files(args.directory)
        payload = {"scenarios": [str(path) for path in files], "count": len(files)}
        _emit(args, payload, text="\n".join(str(path) for path in files))
        return EXIT_OK
    if action == "validate":
        return cmd_validate(args)
    if action == "run":
        return cmd_run(args)
    if action == "report":
        result = generate_scenario_report(
            args.scenario, args.output_dir
        )
        _emit(args, result, text=f"report: {result['report']}")
        return EXIT_OK
    raise VisualizationError(f"unknown scenario action {action!r}")


def cmd_benchmark(args: argparse.Namespace) -> int:
    config = ExperimentConfig(
        experiment_id=args.experiment_id
        or new_experiment_id(args.config, args.seed),
        configuration=args.config,
        scenario_dir=args.scenario_dir,
        output_dir=args.output_dir,
        seed=args.seed,
        repeat=args.repeat,
    )
    result = EvaluationHarness(config).run()
    payload = {
        "experiment_id": result["experiment_id"],
        "configuration": result["configuration"],
        "records": len(result["records"]),
        "summary": result["summary"],
        "files": result["files"],
        "environment": result["environment"],
        "simulated": True,
    }
    _emit(args, payload)
    return EXIT_OK


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jiminy",
        description="JIMINY normative, argumentative and causal reasoning CLI",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit machine-readable JSON output",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="validate scenario files")
    validate.add_argument("scenario", help="scenario file or directory")
    validate.set_defaults(func=cmd_validate)

    run = subparsers.add_parser("run", help="run a scenario end-to-end")
    run.add_argument("scenario", help="scenario file")
    run.set_defaults(func=cmd_run)

    reason = subparsers.add_parser("reason", help="run reasoning engines")
    reason.add_argument("scenario", help="scenario file")
    reason.add_argument(
        "--engine",
        choices=["normative", "aspic", "causal", "all"],
        default="all",
    )
    reason.set_defaults(func=cmd_reason)

    decide = subparsers.add_parser("decide", help="run the decision engine")
    decide.add_argument("scenario", help="scenario file")
    decide.set_defaults(func=cmd_decide)

    explain = subparsers.add_parser("explain", help="generate explanations")
    explain.add_argument("scenario", help="scenario file")
    explain.add_argument("--output", help="write explanations JSON to a file")
    explain.set_defaults(func=cmd_explain)

    verify = subparsers.add_parser("verify", help="verify explanations")
    verify.add_argument("scenario", help="scenario file")
    verify.set_defaults(func=cmd_verify)

    visualize = subparsers.add_parser("visualize", help="render a graph view")
    visualize.add_argument("scenario", help="scenario file")
    visualize.add_argument("--view", choices=list(VIEWS), required=True)
    visualize.add_argument(
        "--format",
        choices=["dot", "svg", "png", "json", "mermaid", "pdf"],
        default="dot",
    )
    visualize.add_argument(
        "--theme",
        choices=[
            "scientific",
            "presentation",
            "compact",
            "debug",
            "accessible",
            "legacy",
        ],
        default="scientific",
        help="rendering theme for unified views",
    )
    visualize.add_argument("--output", help="output path")
    visualize.set_defaults(func=cmd_visualize)

    counterfactual = subparsers.add_parser(
        "counterfactual", help="compute a counterfactual"
    )
    counterfactual.add_argument("scenario", help="scenario file")
    counterfactual.add_argument("--action", help="candidate action id")
    counterfactual.set_defaults(func=cmd_counterfactual)

    accountability = subparsers.add_parser(
        "accountability", help="show accountability record"
    )
    accountability.add_argument("scenario", help="scenario file")
    accountability.set_defaults(func=cmd_accountability)

    replay = subparsers.add_parser("replay", help="replay a decision")
    replay.add_argument("scenario", help="scenario file")
    replay.set_defaults(func=cmd_replay)

    scenario = subparsers.add_parser("scenario", help="scenario workflow")
    scenario_sub = scenario.add_subparsers(
        dest="scenario_action", required=True
    )
    scenario_list = scenario_sub.add_parser("list", help="list scenarios")
    scenario_list.add_argument(
        "directory", nargs="?", default="scenarios/phase_v"
    )
    scenario_list.set_defaults(func=cmd_scenario)
    scenario_validate = scenario_sub.add_parser(
        "validate", help="validate a scenario or directory"
    )
    scenario_validate.add_argument("scenario")
    scenario_validate.set_defaults(func=cmd_scenario)
    scenario_run = scenario_sub.add_parser("run", help="run a scenario")
    scenario_run.add_argument("scenario")
    scenario_run.set_defaults(func=cmd_scenario)
    scenario_report = scenario_sub.add_parser(
        "report", help="generate a scenario report"
    )
    scenario_report.add_argument("scenario")
    scenario_report.add_argument(
        "--output-dir", default="reports", dest="output_dir"
    )
    scenario_report.set_defaults(func=cmd_scenario)

    benchmark = subparsers.add_parser(
        "benchmark", help="run the C0-C5 evaluation harness"
    )
    benchmark.add_argument(
        "--config", choices=sorted(CONFIGURATION_STAGES), default="C5"
    )
    benchmark.add_argument("--scenario-dir", default="scenarios/phase_v")
    benchmark.add_argument("--output-dir", default="experiments/results")
    benchmark.add_argument("--seed", type=int, default=0)
    benchmark.add_argument("--repeat", type=int, default=1)
    benchmark.add_argument("--experiment-id")
    benchmark.set_defaults(func=cmd_benchmark)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run the CLI and return a process exit code."""
    parser = build_parser()
    try:
        args = parser.parse_args(list(argv) if argv is not None else None)
    except SystemExit as exc:  # argparse uses SystemExit for --help/errors
        return int(exc.code) if isinstance(exc.code, int) else EXIT_USAGE
    args._out = sys.stdout
    try:
        # Engine diagnostics print to stdout; keep machine-readable CLI output
        # clean by capturing that noise while handlers write to ``_out``.
        with contextlib.redirect_stdout(io.StringIO()):
            return int(args.func(args))
    except ScenarioSchemaError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    except BackendUnavailable as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_BACKEND
    except VisualizationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    except Exception as exc:  # noqa: BLE001 - CLI boundary
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
