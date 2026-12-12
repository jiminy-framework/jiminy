## @file integration.py
## @brief Jiminy to ASPIC+ conversion adapter with explicit policies.

"""Adapter from the Jiminy normative engine to an ASPIC+ theory.

The conversion is deliberately *not* claimed to be an equivalence.  JIMINY is
a normative, greedy, stakeholder-authority procedure; ASPIC+ is a structured
argumentation theory evaluated by Dung semantics.  This module exposes the
mapping choices explicitly, records diagnostics, and keeps the JIMINY engine
untouched.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple

from .language import Contrariness, KnowledgeBase, Rule
from .preferences import PreferenceRelation
from .theory import ArgumentationTheory


CONTEXT_MODES = ("axiom", "premise")
RULE_MODES = ("strict", "defeasible")
PREFERENCE_MODES = ("auto", "combined", "conclusion", "stakeholder", "none")
CHAINING_MODES = ("recursive", "single_step")


def _object_literals(jim, context: Iterable[str]) -> set:
    literals = {str(f) for f in context}
    for norm in jim.norms:
        literals.update(str(b) for b in norm.body)
        literals.add(str(norm.head))
    for source, targets in (jim.contrariness or {}).items():
        literals.add(str(source))
        literals.update(str(t) for t in targets)
    return literals


def _unique_rule_names(jim, reserved: Iterable[str]) -> List[Tuple[Any, str]]:
    used = set(reserved)
    pairs: List[Tuple[Any, str]] = []
    for index, norm in enumerate(jim.norms):
        base = str(norm.id or f"norm{index}")
        name = base
        suffix = 1
        while name in used:
            name = f"{base}_{suffix}"
            suffix += 1
        used.add(name)
        pairs.append((norm, name))
    return pairs


def _constitutive_closure(jim, context: Iterable[str]) -> set:
    closure = {str(f) for f in context}
    changed = True
    while changed:
        changed = False
        for norm in jim.norms:
            if norm.tau == "c" and all(str(b) in closure for b in norm.body):
                if str(norm.head) not in closure:
                    closure.add(str(norm.head))
                    changed = True
    return closure


def _kind_for(norm, constitutive_mode: str, regulative_mode: str, permissive_mode: str) -> str:
    if norm.tau == "c":
        return constitutive_mode
    if norm.tau == "r":
        return regulative_mode
    if norm.tau == "p":
        return permissive_mode
    return "defeasible"


def _derive_preferences(
    jim,
    name_by_norm: List[Tuple[Any, str]],
    stakeholder_priorities: Mapping[str, float],
    preference_mode: str,
) -> Tuple[PreferenceRelation, List[str], bool, str]:
    """Derive rule preferences and record diagnostics.

    Returns ``(relation, warnings, cycle_fallback, effective_mode)``.
    """
    warnings: List[str] = []
    effective_mode = preference_mode
    if preference_mode == "auto":
        has_priorities = bool(jim.priorities)
        has_authority = bool(
            getattr(jim, "base_priorities", None)
            or getattr(jim, "meta_priorities", None)
        )
        if has_priorities and not has_authority:
            effective_mode = "conclusion"
        elif has_authority and not has_priorities:
            effective_mode = "stakeholder"
        elif has_priorities and has_authority:
            effective_mode = "combined"
            warnings.append(
                "both conclusion priorities and stakeholder authority are "
                "present; preference_mode='auto' chose 'combined'.  This is "
                "ambiguous: JIMINY's 'jiminy' semantics uses authority while "
                "'priority' semantics uses conclusion priorities.  Pass an "
                "explicit preference_mode if the intended semantics is known."
            )
        else:
            effective_mode = "none"

    preference_pairs = set()
    conclusion_pairs = set()
    stakeholder_pairs = set()

    for index, (norm_a, name_a) in enumerate(name_by_norm):
        for norm_b, name_b in name_by_norm[index + 1 :]:
            head_a, head_b = norm_a.head, norm_b.head
            conflicting = (
                head_b in jim.contrary(head_a)
                or head_a in jim.contrary(head_b)
            )
            if not conflicting:
                continue

            prio_a = float(jim.priorities.get(head_a, 0))
            prio_b = float(jim.priorities.get(head_b, 0))
            if prio_a > prio_b:
                conclusion_pairs.add((name_a, name_b))
            elif prio_b > prio_a:
                conclusion_pairs.add((name_b, name_a))

            authority_a = stakeholder_priorities.get(norm_a.stakeholder, 0.0)
            authority_b = stakeholder_priorities.get(norm_b.stakeholder, 0.0)
            if authority_a > authority_b:
                stakeholder_pairs.add((name_a, name_b))
            elif authority_b > authority_a:
                stakeholder_pairs.add((name_b, name_a))

            if effective_mode == "conclusion":
                if prio_a > prio_b:
                    preference_pairs.add((name_a, name_b))
                elif prio_b > prio_a:
                    preference_pairs.add((name_b, name_a))
            elif effective_mode == "stakeholder":
                if authority_a > authority_b:
                    preference_pairs.add((name_a, name_b))
                elif authority_b > authority_a:
                    preference_pairs.add((name_b, name_a))
            elif effective_mode == "combined":
                if prio_a > prio_b:
                    preference_pairs.add((name_a, name_b))
                elif prio_b > prio_a:
                    preference_pairs.add((name_b, name_a))
                elif authority_a > authority_b:
                    preference_pairs.add((name_a, name_b))
                elif authority_b > authority_a:
                    preference_pairs.add((name_b, name_a))

    cycle_fallback = False
    try:
        relation = PreferenceRelation(preference_pairs)
    except ValueError:
        cycle_fallback = True
        warnings.append(
            "combined preference relation contains a cycle; fell back to "
            "conclusion priorities only"
        )
        relation = PreferenceRelation(conclusion_pairs)
    return relation, warnings, cycle_fallback, effective_mode


def from_jiminy(
    jim,
    context: Iterable[str],
    *,
    context_mode: str = "axiom",
    constitutive_mode: str = "strict",
    regulative_mode: str = "defeasible",
    permissive_mode: str = "defeasible",
    preference_mode: str = "auto",
    chaining: str = "recursive",
    transposition: bool = False,
    transposition_limit: int = 1000,
) -> ArgumentationTheory:
    """Convert a Jiminy engine and an active context into an ASPIC+ theory.

    Policy parameters
    -----------------
    context_mode
        ``"axiom"`` (default) maps brute facts to non-attackable axioms, which
        matches JIMINY's treatment of context.  ``"premise"`` maps them to
        attackable ordinary premises for uncertain-context experiments.
    constitutive_mode
        ``"strict"`` (default) maps ``tau='c'`` norms to strict rules, matching
        JIMINY's monotonic institutional closure.  ``"defeasible"`` is the
        legacy all-defeasible mapping.
    regulative_mode, permissive_mode
        ``"defeasible"`` (default) or ``"strict"``.  Strict regulative rules
        lose defeasibility and are documented as an experimental choice.
    preference_mode
        ``"auto"`` (default) selects ``"conclusion"`` when only conclusion
        priorities are present, ``"stakeholder"`` when only stakeholder
        authority is present, ``"combined"`` when both are present (with an
        ambiguity warning), and ``"none"`` when neither is present.
        ``"combined"`` uses conclusion priorities first and stakeholder
        authority as a tie-breaker.  ``"conclusion"``, ``"stakeholder"`` and
        ``"none"`` are explicit alternatives.
    chaining
        ``"recursive"`` (default) lets ASPIC+ chain all rules.  ``"single_step"``
        only includes regulative/permissive norms whose bodies are satisfied by
        the constitutive closure, approximating ``generate_arguments``.
    transposition
        If True, close strict rules under transposition before evaluation.

    Diagnostics are stored in ``theory.metadata["conversion"]``.
    """
    if context_mode not in CONTEXT_MODES:
        raise ValueError(f"context_mode must be one of {CONTEXT_MODES}")
    if constitutive_mode not in RULE_MODES:
        raise ValueError(f"constitutive_mode must be one of {RULE_MODES}")
    if regulative_mode not in RULE_MODES:
        raise ValueError(f"regulative_mode must be one of {RULE_MODES}")
    if permissive_mode not in RULE_MODES:
        raise ValueError(f"permissive_mode must be one of {RULE_MODES}")
    if preference_mode not in PREFERENCE_MODES:
        raise ValueError(f"preference_mode must be one of {PREFERENCE_MODES}")
    if chaining not in CHAINING_MODES:
        raise ValueError(f"chaining must be one of {CHAINING_MODES}")

    context_set = {str(f) for f in context}
    reserved = _object_literals(jim, context_set)
    name_by_norm = _unique_rule_names(jim, reserved)

    closure = _constitutive_closure(jim, context_set)
    defeasible_heads = {
        str(norm.head) for norm in jim.norms if norm.tau in ("r", "p")
    }

    warnings: List[str] = []
    dropped_rules: List[str] = []
    rules: List[Rule] = []
    for norm, name in name_by_norm:
        if chaining == "single_step" and norm.tau in ("r", "p"):
            if not all(str(b) in closure for b in norm.body):
                dropped_rules.append(name)
                continue
        kind = _kind_for(
            norm, constitutive_mode, regulative_mode, permissive_mode
        )
        rules.append(
            Rule(
                name=name,
                antecedents=tuple(norm.body),
                consequent=norm.head,
                kind=kind,
                description=jim.norm_desc.get(norm.head, ""),
            )
        )
        if norm.tau == "c" and any(str(b) in defeasible_heads for b in norm.body):
            warnings.append(
                f"constitutive norm {name} depends on a regulative/permissive "
                "conclusion; ASPIC+ may chain it while JIMINY's institutional "
                "closure does not"
            )

    if chaining == "single_step" and dropped_rules:
        warnings.append(
            f"single_step chaining dropped {len(dropped_rules)} regulative/"
            "permissive norm(s) whose bodies are not in the constitutive closure"
        )
    if context_mode == "axiom":
        warnings.append(
            "context facts are axioms: undermining attacks on context are "
            "unavailable (matches JIMINY's non-attackable brute facts)"
        )
    if regulative_mode == "strict" or permissive_mode == "strict":
        warnings.append(
            "strict regulative/permissive rules lose defeasibility; this is an "
            "experimental mapping, not standard JIMINY"
        )
    contrariness = Contrariness.from_attack_mapping(jim.contrariness or {})

    stakeholder_priorities: Dict[str, float] = {}
    if getattr(jim, "base_priorities", None) or getattr(jim, "meta_priorities", None):
        try:
            stakeholder_priorities = dict(
                jim._derive_stakeholder_priorities(set(context_set))
            )
        except Exception:
            stakeholder_priorities = {}
            warnings.append("could not derive stakeholder priorities")

    (
        rule_preferences,
        preference_warnings,
        cycle_fallback,
        effective_preference_mode,
    ) = _derive_preferences(
        jim, name_by_norm, stakeholder_priorities, preference_mode
    )
    warnings.extend(preference_warnings)

    if effective_preference_mode == "conclusion" and (
        getattr(jim, "base_priorities", None) or getattr(jim, "meta_priorities", None)
    ):
        warnings.append(
            "stakeholder authority is present but ignored by the effective "
            "preference mode 'conclusion'"
        )
    if effective_preference_mode == "stakeholder" and jim.priorities:
        warnings.append(
            "conclusion priorities are present but ignored by the effective "
            "preference mode 'stakeholder'"
        )
    if effective_preference_mode == "none":
        warnings.append("all preference information is discarded")

    kb = KnowledgeBase(
        axioms=context_set if context_mode == "axiom" else frozenset(),
        premises=frozenset() if context_mode == "axiom" else context_set,
        premise_descriptions={
            fact: jim.context_desc.get(fact, "") for fact in context_set
        },
    )

    diagnostics: Dict[str, Any] = {
        "source": "jiminy",
        "context_mode": context_mode,
        "constitutive_mode": constitutive_mode,
        "regulative_mode": regulative_mode,
        "permissive_mode": permissive_mode,
        "preference_mode": preference_mode,
        "effective_preference_mode": effective_preference_mode,
        "chaining": chaining,
        "transposition": bool(transposition),
        "norm_count": len(jim.norms),
        "rule_count": len(rules),
        "mapped_norms": [
            {"norm_id": norm.id, "rule_name": name, "tau": norm.tau}
            for norm, name in name_by_norm
        ],
        "dropped_rules_single_step": dropped_rules,
        "warnings": warnings,
        "preference_pairs": sorted(list(p) for p in rule_preferences.pairs),
        "preference_cycle_fallback": cycle_fallback,
        "stakeholder_priorities": stakeholder_priorities,
        "constitutive_closure": sorted(closure),
        "assumptions": [
            "JIMINY norms are not automatically ASPIC+ strict rules; the "
            "constitutive/regulative distinction is a mapping policy",
            "argument acceptance is not evidence of causal or moral truth",
            "the greedy stakeholder-authority procedure is not a Dung semantics",
        ],
        "unsupported_features": [
            "JIMINY's greedy obligation selection has no direct ASPIC+ analogue",
            "permission semantics (P) are approximated as defeasible conclusions",
            "meta-priority escalation is reduced to static rule preferences",
        ],
    }

    metadata: Dict[str, Any] = {
        "source": "jiminy",
        "context": sorted(context_set),
        "stakeholders": sorted({n.stakeholder for n in jim.norms}),
        "base_priorities": dict(getattr(jim, "base_priorities", {})),
        "meta_priorities": list(getattr(jim, "meta_priorities", [])),
        "conversion": diagnostics,
    }

    return ArgumentationTheory(
        kb,
        rules,
        contrariness=contrariness,
        rule_preferences=rule_preferences,
        premise_preferences=PreferenceRelation(),
        metadata=metadata,
        description="ASPIC+ conversion of a Jiminy normative scenario",
        transposition=transposition,
        transposition_limit=transposition_limit,
    )


def conversion_diagnostics(theory: ArgumentationTheory) -> Dict[str, Any]:
    """Return the conversion diagnostics stored by :func:`from_jiminy`."""
    return dict(theory.metadata.get("conversion", {}))
