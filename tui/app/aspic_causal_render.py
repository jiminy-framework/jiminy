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
    acceptance = theory.acceptance(
        semantics, arguments=arguments, defeats=defeats
    )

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
    if acceptance.extensions:
        for index, extension in enumerate(acceptance.extensions, 1):
            conclusions = (
                ", ".join(sorted(str(a.conclusion) for a in extension))
                or "(empty)"
            )
            lines.append(f"  E{index}: {conclusions}")
    else:
        lines.append("  (no extensions)")

    lines.append("")
    lines.append("SKEPTICALLY ACCEPTED:")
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
