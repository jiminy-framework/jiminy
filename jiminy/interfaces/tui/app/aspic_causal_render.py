"""Pure text renderers for the ASPIC+ and causal TUI panels.

These functions do not depend on Textual; the panel widgets in
``tui.app.aspic_causal_panels`` are thin wrappers around them.  Keeping the
rendering pure makes it testable without a running terminal application.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional

from jiminy.aspic.theory import ArgumentationTheory
from jiminy.causal.model import CausalModel


def render_aspic_framework(
    theory: ArgumentationTheory, semantics: str = "preferred"
) -> str:
    """Render an ASPIC+ theory as an ASCII framework overview."""
    arguments = theory.build_arguments()
    attacks = theory.attacks(arguments)
    defeats = theory.defeats(arguments, attacks=attacks)
    acceptance = None
    acceptance_error = None
    try:
        acceptance = theory.acceptance(
            semantics, arguments=arguments, defeats=defeats
        )
    except Exception as exc:  # noqa: BLE001 - renderer must never crash
        acceptance_error = f"{type(exc).__name__}: {exc}"

    lines = [
        "ASPIC+ ARGUMENTATION FRAMEWORK",
        "=" * 32,
        "",
        f"Semantics: {semantics}",
        "",
        "ARGUMENTS:",
    ]
    for argument in sorted(arguments, key=lambda a: a.id):
        kind = "strict" if argument.is_strict else "defeasible"
        top = (
            argument.top_rule.name if argument.top_rule is not None else "premise"
        )
        lines.append(
            f"  • {argument.id}: {argument.conclusion} [{kind}; top={top}]"
        )

    lines.append("")
    lines.append("ATTACKS:")
    if attacks:
        for attack in sorted(
            attacks, key=lambda a: (a.attacker.id, a.target.id, a.kind)
        ):
            lines.append(
                f"  {attack.attacker.id} --[{attack.kind}]--> "
                f"{attack.target.id} (on {attack.element})"
            )
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append("DEFEATS:")
    if defeats:
        for defeat in sorted(
            defeats, key=lambda d: (d.attacker.id, d.target.id)
        ):
            preference = defeat.preference or "(none)"
            lines.append(
                f"  {defeat.attacker.id} ==[{preference}]=> {defeat.target.id}"
            )
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append(f"EXTENSIONS ({semantics}):")
    max_extensions = 20
    if acceptance_error is not None:
        lines.append(f"  (unavailable: {acceptance_error})")
        extensions = []
    else:
        extensions = list(acceptance.extensions)
    if acceptance_error is None and extensions:
        for index, extension in enumerate(extensions[:max_extensions], 1):
            conclusions = (
                ", ".join(sorted(str(a.conclusion) for a in extension))
                or "(empty)"
            )
            lines.append(f"  E{index}: {conclusions}")
        if len(extensions) > max_extensions:
            lines.append(
                f"  (showing first {max_extensions} of "
                f"{len(extensions)} extensions)"
            )
    elif acceptance_error is None:
        lines.append("  (no extensions)")

    lines.append("")
    lines.append("SKEPTICALLY ACCEPTED:")
    if acceptance_error is not None:
        lines.append("  (unavailable)")
    else:
        skeptical = ", ".join(
            sorted(str(c) for c in acceptance.skeptical_conclusions)
        )
        lines.append("  " + (skeptical or "(none)"))
    return "\n".join(lines)


def render_causal_model(
    model: CausalModel, exogenous: Optional[Mapping[str, Any]] = None
) -> str:
    """Render a causal model (variables, edges, equations, optional world)."""
    lines = ["CAUSAL MODEL", "=" * 12, ""]
    if model.name:
        lines.append(f"Name: {model.name}")
        lines.append("")

    lines.append("VARIABLES:")
    for name in sorted(model.variables):
        variable = model.variables[name]
        kind = "exogenous" if variable.exogenous else "endogenous"
        description = f" — {variable.description}" if variable.description else ""
        lines.append(
            f"  • {name} {variable.domain} {kind}{description}"
        )

    lines.append("")
    lines.append("EDGES:")
    edges = model.graph()
    if edges:
        for parent, child in edges:
            lines.append(f"  {parent} -> {child}")
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append("EQUATIONS:")
    for name in sorted(model.equations):
        equation = model.equations[name]
        rhs = equation.expression if equation.expression is not None else "<function>"
        lines.append(f"  {name} = {rhs}")

    if exogenous is not None:
        world = model.evaluate(exogenous=exogenous)
        lines.append("")
        lines.append("WORLD (exogenous context):")
        for name in sorted(world):
            lines.append(f"  {name}={world[name]}")

    return "\n".join(lines)


def render_argumentative_explanation(explanation: Mapping[str, Any]) -> str:
    """Render an ASPIC+ explanation, clearly labelled as argumentative."""
    lines = [
        "ARGUMENTATIVE EXPLANATION",
        "=" * 24,
        "",
        f"Conclusion: {explanation.get('conclusion')}",
        f"Semantics: {explanation.get('semantics')}",
        "Accepted: "
        f"{explanation.get('accepted')} "
        f"(skeptical: {explanation.get('skeptically_accepted')})",
        "Supporting premises: "
        + (", ".join(explanation.get("supporting_premises", [])) or "(none)"),
        "Applied rules: "
        + (", ".join(explanation.get("applied_rules", [])) or "(none)"),
        f"Attackers: {len(explanation.get('attackers', []))}; "
        f"defeats against: {len(explanation.get('defeats_against', []))}",
        f"Extensions: {len(explanation.get('extensions', []))}",
    ]
    narrative = explanation.get("narrative")
    if narrative:
        lines.append("")
        lines.append(str(narrative))
    return "\n".join(lines)


def render_causal_explanation(explanation: Mapping[str, Any]) -> str:
    """Render a causal explanation, clearly labelled as causal."""
    lines = [
        "CAUSAL EXPLANATION",
        "=" * 18,
        "",
        f"Outcome: {explanation.get('outcome_variable')} = "
        f"{explanation.get('outcome_value')}",
        f"Model hash: {explanation.get('model_hash')}",
        f"Exogenous context: {explanation.get('exogenous')}",
        "",
        "Causes:",
    ]
    causes = explanation.get("causes", [])
    if causes:
        for cause in causes:
            lines.append(
                f"  • {cause.get('variables')} = {cause.get('values')} "
                f"(witness changes {cause.get('witness_changes')})"
            )
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append("Responsibility:")
    responsibility = explanation.get("responsibility", {})
    if responsibility:
        for variable, value in sorted(responsibility.items()):
            lines.append(f"  {variable}: {value}")
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append("Assumptions:")
    for assumption in explanation.get("assumptions", []):
        lines.append(f"  - {assumption}")
    return "\n".join(lines)


def render_explanation_comparison(
    argumentative: Mapping[str, Any], causal: Mapping[str, Any]
) -> str:
    """Render both explanations, keeping the two paradigms distinct."""
    return (
        render_argumentative_explanation(argumentative)
        + "\n\n"
        + "-" * 40
        + "\n\n"
        + render_causal_explanation(causal)
        + "\n\n"
        + "Note: argumentative and causal explanations answer different "
        "questions and are not interchangeable."
    )


def render_versioned_argumentative_explanation(
    explanation: Mapping[str, Any],
) -> str:
    """Render a unified-schema argumentative explanation (versioned flow)."""
    payload = explanation.get("payload", {}) or {}
    acceptance = payload.get("acceptance", {}) or {}
    lines = [
        "ARGUMENTATIVE EXPLANATION",
        "=" * 24,
        "",
        f"Question: {explanation.get('question')}",
        f"Answer: {explanation.get('answer')}",
        f"Conclusion: {payload.get('conclusion')}",
        f"Semantics: {acceptance.get('semantics')}",
        "",
        "ARGUMENTS:",
    ]
    supporting = explanation.get("supporting_arguments", []) or []
    if supporting:
        for argument in supporting:
            lines.append(
                f"  • {argument.get('id')}: "
                f"{argument.get('conclusion')}"
            )
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append("ATTACKS:")
    attacks = payload.get("attacks", []) or []
    if attacks:
        for attack in attacks:
            lines.append(
                f"  {attack.get('attacker')} --[{attack.get('kind')}]--> "
                f"{attack.get('target')}"
            )
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append("DEFEATS:")
    defeats = payload.get("defeats", []) or []
    if defeats:
        for defeat in defeats:
            lines.append(
                f"  {defeat.get('attacker')} ==[{defeat.get('reason')}]=> "
                f"{defeat.get('target')}"
            )
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append(f"EXTENSIONS ({acceptance.get('semantics')}):")
    extensions = acceptance.get("extensions", []) or []
    if extensions:
        for index, extension in enumerate(extensions[:20], 1):
            lines.append(
                f"  E{index}: "
                f"{', '.join(extension) or '(empty)'}"
            )
        if len(extensions) > 20:
            lines.append(
                f"  (showing first 20 of {len(extensions)} extensions)"
            )
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append("SKEPTICALLY ACCEPTED CONCLUSIONS:")
    skeptical = acceptance.get("skeptical_conclusions", []) or []
    lines.append("  " + (", ".join(skeptical) or "(none)"))

    provenance = explanation.get("provenance", {}) or {}
    if provenance:
        lines.append("")
        lines.append("PROVENANCE:")
        for key, value in sorted(provenance.items()):
            lines.append(f"  {key}: {value}")
    return "\n".join(lines)


def render_versioned_causal_explanation(
    explanation: Mapping[str, Any],
) -> str:
    """Render a unified-schema causal explanation (versioned flow)."""
    payload = explanation.get("payload", {}) or {}
    lines = [
        "CAUSAL EXPLANATION",
        "=" * 18,
        "",
        f"Question: {explanation.get('question')}",
        f"Answer: {explanation.get('answer')}",
        f"Outcome: {payload.get('outcome_variable')} = "
        f"{payload.get('outcome_value')}",
        f"Model hash: {payload.get('model_hash')}",
        "",
        "Causes:",
    ]
    causes = payload.get("causes", []) or []
    if causes:
        for cause in causes:
            lines.append(
                f"  • {cause.get('variables')} = {cause.get('values')} "
                f"(witness changes {cause.get('witness_changes')})"
            )
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append("Responsibility:")
    responsibility = payload.get("responsibility", {}) or {}
    if responsibility:
        for variable, value in sorted(responsibility.items()):
            lines.append(f"  {variable}: {value}")
    else:
        lines.append("  (none)")
    return "\n".join(lines)


def render_decision_explanation(
    explanation: Mapping[str, Any],
) -> str:
    """Render a decision explanation without verification/completeness lines."""
    payload = explanation.get("payload", {}) or {}
    lines = [
        "DECISION EXPLANATION",
        "=" * 20,
        "",
        f"Question: {explanation.get('question')}",
        f"Answer: {explanation.get('answer')}",
        f"Policy: {payload.get('policy')}",
        f"Selected: {payload.get('selected') or '(abstain)'}",
        f"Abstained: {payload.get('abstained')}",
        f"Reason: {payload.get('reason')}",
        "",
        "RANKED:",
    ]
    ranked = payload.get("ranked", []) or []
    if ranked:
        for item in ranked:
            criteria = item.get("criteria", {}) or {}
            lines.append(
                f"  • {item.get('action_id')}: "
                f"violations={criteria.get('violations')}, "
                f"risk={criteria.get('risk')}, "
                f"authority={criteria.get('authority')}, "
                f"activated={criteria.get('activated')}"
            )
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append(
        "Pareto frontier: "
        + (", ".join(payload.get("pareto_frontier", [])) or "(none)")
    )
    lines.append(
        "Unresolved: "
        + (", ".join(payload.get("unresolved", [])) or "(none)")
    )
    return "\n".join(lines)
