## @file rendering.py
## @brief Human-readable rendering of unified explanations.

"""Explanation rendering (Phase V §4).

Rendering is presentation only.  It does not alter the record and is not an
independently verified artefact.
"""

from __future__ import annotations

from typing import Any, Dict, List

from .schema import Explanation


def _bullet_list(items: List[Any]) -> str:
    if not items:
        return "_(none)_"
    return "\n".join(f"- {item}" for item in items)


def _format_value(value: Any) -> str:
    if isinstance(value, dict):
        if not value:
            return "{}"
        return ", ".join(f"{key}={item}" for key, item in sorted(value.items()))
    return str(value)


def render_markdown(explanation: Explanation) -> str:
    """Render an explanation as a Markdown document."""
    lines: List[str] = []
    lines.append(f"# {explanation.explanation_type.value.capitalize()} explanation")
    lines.append("")
    lines.append(f"**Identifier:** `{explanation.explanation_id}`  ")
    lines.append(f"**Schema version:** `{explanation.schema_version}`  ")
    lines.append(f"**Reasoning engine:** {explanation.reasoning_engine or '—'}  ")
    lines.append(f"**Formal semantics:** {explanation.formal_semantics or '—'}  ")
    lines.append(
        f"**Verification:** {explanation.verification_status}  "
    )
    lines.append(
        f"**Completeness:** {explanation.completeness_status}"
    )
    lines.append("")
    lines.append("## Question")
    lines.append("")
    lines.append(explanation.question)
    lines.append("")
    lines.append("## Answer")
    lines.append("")
    lines.append(explanation.answer)
    lines.append("")
    if explanation.context:
        lines.append("## Context")
        lines.append("")
        lines.append(_format_value(explanation.context))
        lines.append("")
    if explanation.assumptions:
        lines.append("## Assumptions")
        lines.append("")
        lines.append(_bullet_list(explanation.assumptions))
        lines.append("")
    if explanation.evidence:
        lines.append("## Evidence")
        lines.append("")
        for item in explanation.evidence:
            lines.append(f"- `{_format_value(item)}`")
        lines.append("")
    if explanation.conclusions:
        lines.append("## Conclusions")
        lines.append("")
        lines.append(_bullet_list(explanation.conclusions))
        lines.append("")
    if explanation.supporting_arguments:
        lines.append("## Supporting arguments")
        lines.append("")
        lines.append(_bullet_list(explanation.supporting_arguments))
        lines.append("")
    if explanation.attacking_arguments:
        lines.append("## Attacking arguments")
        lines.append("")
        lines.append(_bullet_list(explanation.attacking_arguments))
        lines.append("")
    if explanation.defeats:
        lines.append("## Defeats")
        lines.append("")
        lines.append(_bullet_list(explanation.defeats))
        lines.append("")
    if explanation.applicable_norms:
        lines.append("## Applicable norms")
        lines.append("")
        lines.append(_bullet_list(explanation.applicable_norms))
        lines.append("")
    if explanation.stakeholders:
        lines.append("## Stakeholders")
        lines.append("")
        lines.append(_bullet_list(explanation.stakeholders))
        lines.append("")
    if explanation.causal_mechanisms:
        lines.append("## Causal mechanisms")
        lines.append("")
        lines.append(_bullet_list(explanation.causal_mechanisms))
        lines.append("")
    if explanation.interventions:
        lines.append("## Interventions")
        lines.append("")
        lines.append(_bullet_list(explanation.interventions))
        lines.append("")
    if explanation.counterfactual_outcomes:
        lines.append("## Counterfactual outcomes")
        lines.append("")
        lines.append(_format_value(explanation.counterfactual_outcomes))
        lines.append("")
    if explanation.certificates:
        lines.append("## Certificates")
        lines.append("")
        for index, certificate in enumerate(explanation.certificates, 1):
            lines.append(f"{index}. `{_format_value(certificate)}`")
        lines.append("")
    if explanation.provenance:
        lines.append("## Provenance")
        lines.append("")
        lines.append(_format_value(explanation.provenance))
        lines.append("")
    if explanation.limitations:
        lines.append("## Limitations")
        lines.append("")
        lines.append(_bullet_list(explanation.limitations))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_text(explanation: Explanation) -> str:
    """Render an explanation as plain text."""
    lines: List[str] = []
    lines.append(
        f"[{explanation.explanation_type.value.upper()}] "
        f"{explanation.explanation_id}"
    )
    lines.append(f"Question: {explanation.question}")
    lines.append(f"Answer: {explanation.answer}")
    lines.append(f"Engine: {explanation.reasoning_engine or '-'}")
    lines.append(
        f"Verification: {explanation.verification_status}; "
        f"Completeness: {explanation.completeness_status}"
    )
    if explanation.conclusions:
        lines.append("Conclusions: " + ", ".join(explanation.conclusions))
    if explanation.assumptions:
        lines.append("Assumptions:")
        for assumption in explanation.assumptions:
            lines.append(f"  - {assumption}")
    if explanation.limitations:
        lines.append("Limitations:")
        for limitation in explanation.limitations:
            lines.append(f"  - {limitation}")
    return "\n".join(lines) + "\n"
