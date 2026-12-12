## @file explanations.py
## @brief Traceable ASPIC+ explanations and sensitivity analysis.

"""Traceable explanations and sensitivity analysis for ASPIC+ theories."""

from __future__ import annotations

from hashlib import sha1
from itertools import combinations
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from .arguments import Argument
from .attacks import Attack, Defeat
from .language import KnowledgeBase, Literal
from .preferences import is_weaker
from .theory import ArgumentationTheory


def _argument_ref(argument: Argument) -> Dict[str, Any]:
    return {
        "id": argument.id,
        "conclusion": str(argument.conclusion),
        "structure": argument.structure,
        "premises": sorted(str(p) for p in argument.premises),
        "defeasible_rules": sorted(argument.defeasible_rules),
        "top_rule": argument.top_rule.name if argument.top_rule is not None else None,
        "is_strict": argument.is_strict,
        "is_firm": argument.is_firm,
    }


def _attack_ref(attack: Attack) -> Dict[str, Any]:
    return {
        "id": attack.id,
        "attacker": _argument_ref(attack.attacker),
        "target": _argument_ref(attack.target),
        "witness": _argument_ref(attack.witness),
        "kind": attack.kind,
        "element": attack.element,
        "preference_independent": attack.preference_independent,
    }


def _defeat_ref(defeat: Defeat) -> Dict[str, Any]:
    return {
        "id": defeat.id,
        "attacker": _argument_ref(defeat.attacker),
        "target": _argument_ref(defeat.target),
        "kind": defeat.kind,
        "reason": defeat.reason,
        "preference": defeat.preference,
        "attack": _attack_ref(defeat.attack),
    }


def theory_hash(theory: ArgumentationTheory) -> str:
    """Deterministic identifier of the theory's serialised content."""
    from .serialization import theory_to_json

    return "T" + sha1(theory_to_json(theory).encode("utf-8")).hexdigest()


def _argument_ref_matches(argument: Argument, ref: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    if ref.get("id") != argument.id:
        errors.append("argument id mismatch")
    if str(ref.get("conclusion")) != str(argument.conclusion):
        errors.append("argument conclusion mismatch")
    if ref.get("structure") != argument.structure:
        errors.append("argument structure mismatch")
    if sorted(ref.get("premises", [])) != sorted(str(p) for p in argument.premises):
        errors.append("argument premises mismatch")
    if sorted(ref.get("defeasible_rules", [])) != sorted(argument.defeasible_rules):
        errors.append("argument defeasible-rule set mismatch")
    expected_top = argument.top_rule.name if argument.top_rule is not None else None
    if ref.get("top_rule") != expected_top:
        errors.append("argument top-rule mismatch")
    if bool(ref.get("is_strict")) != argument.is_strict:
        errors.append("argument strictness mismatch")
    if bool(ref.get("is_firm")) != argument.is_firm:
        errors.append("argument firmness mismatch")
    return errors


def _attack_ref_errors(
    theory: ArgumentationTheory,
    attack_ref: Dict[str, Any],
    arguments_by_id: Dict[str, Argument],
) -> List[str]:
    errors: List[str] = []
    attacker = arguments_by_id.get(attack_ref.get("attacker", {}).get("id"))
    target = arguments_by_id.get(attack_ref.get("target", {}).get("id"))
    witness = arguments_by_id.get(attack_ref.get("witness", {}).get("id"))
    if attacker is None:
        errors.append("attack attacker is not a real argument")
    if target is None:
        errors.append("attack target is not a real argument")
    if witness is None:
        errors.append("attack witness is not a real argument")
    if attacker is not None:
        errors.extend(
            "attacker: " + e
            for e in _argument_ref_matches(attacker, attack_ref.get("attacker", {}))
        )
    if target is not None:
        errors.extend(
            "target: " + e
            for e in _argument_ref_matches(target, attack_ref.get("target", {}))
        )
    if witness is not None:
        errors.extend(
            "witness: " + e
            for e in _argument_ref_matches(witness, attack_ref.get("witness", {}))
        )
    if target is not None and witness is not None:
        if witness not in target.subarguments:
            errors.append("attack witness is not a subargument of the target")
    kind = attack_ref.get("kind")
    element = str(attack_ref.get("element"))
    contrariness = theory.contrariness
    if attacker is not None and witness is not None:
        if kind == "undermine":
            if witness.top_rule is not None:
                errors.append("undermining witness must be a premise argument")
            if not witness.ordinary_premises:
                errors.append("undermining witness has no ordinary premise")
            if element != str(witness.conclusion):
                errors.append("undermining element is not the premise")
            if not contrariness.is_contrary(witness.conclusion, attacker.conclusion):
                errors.append("undermining attacker conclusion is not contrary to premise")
        elif kind == "rebut":
            if witness.top_rule is None or not witness.top_rule.is_defeasible:
                errors.append("rebutting witness has no defeasible top rule")
            if element != str(witness.conclusion):
                errors.append("rebutting element is not the conclusion")
            if not contrariness.is_contrary(witness.conclusion, attacker.conclusion):
                errors.append("rebutting attacker conclusion is not contrary to conclusion")
        elif kind == "undercut":
            if witness.top_rule is None or not witness.top_rule.is_defeasible:
                errors.append("undercutting witness has no defeasible top rule")
            if witness.top_rule is not None and element != witness.top_rule.name:
                errors.append("undercutting element is not the rule name")
            if witness.top_rule is not None and not contrariness.is_contrary(
                witness.top_rule.name, attacker.conclusion
            ):
                errors.append("undercutting attacker conclusion is not contrary to rule name")
        else:
            errors.append("unknown attack kind")
    return errors


def _defeat_ref_errors(
    theory: ArgumentationTheory,
    defeat_ref: Dict[str, Any],
    attack_refs_by_id: Dict[str, Dict[str, Any]],
    arguments_by_id: Dict[str, Argument],
    ordering: str,
    comparison: str,
    undercut_independent: bool,
) -> List[str]:
    errors: List[str] = []
    attack_ref = defeat_ref.get("attack", {})
    attack_id = attack_ref.get("id")
    if attack_id not in attack_refs_by_id:
        errors.append("defeat references an attack that does not exist")
        return errors
    errors.extend(
        "attack: " + e
        for e in _attack_ref_errors(theory, attack_ref, arguments_by_id)
    )
    attacker = arguments_by_id.get(attack_ref.get("attacker", {}).get("id"))
    witness = arguments_by_id.get(attack_ref.get("witness", {}).get("id"))
    kind = attack_ref.get("kind")
    independent = bool(attack_ref.get("preference_independent"))
    if kind == "undercut" and undercut_independent:
        expected_independent = True
    else:
        expected_independent = independent
    if expected_independent:
        if not independent and kind != "undercut":
            errors.append("preference-independent attack marked as dependent")
    elif attacker is not None and witness is not None:
        if is_weaker(
            attacker,
            witness,
            theory.rule_preferences,
            theory.premise_preferences,
            ordering=ordering,
            comparison=comparison,
        ):
            errors.append("preference-dependent defeat attacker is strictly weaker")
    return errors


def _local_conflict_free(
    S: Iterable[Argument], defeat_pairs: Set[Tuple[Argument, Argument]]
) -> bool:
    members = set(S)
    return not any((a, b) in defeat_pairs for a in members for b in members)


def _local_defends(
    S: Iterable[Argument],
    A: Argument,
    defeat_pairs: Set[Tuple[Argument, Argument]],
) -> bool:
    members = set(S)
    attackers = {a for (a, b) in defeat_pairs if b == A}
    return all(any((m, a) in defeat_pairs for m in members) for a in attackers)


def _local_admissible(
    S: Iterable[Argument], defeat_pairs: Set[Tuple[Argument, Argument]]
) -> bool:
    members = set(S)
    return _local_conflict_free(members, defeat_pairs) and all(
        _local_defends(members, a, defeat_pairs) for a in members
    )


def _local_all_complete_extensions(
    arguments: Sequence[Argument], defeat_pairs: Set[Tuple[Argument, Argument]]
) -> List[FrozenSet[Argument]]:
    complete = []
    items = list(arguments)
    for r in range(len(items) + 1):
        for combo in combinations(items, r):
            S = frozenset(combo)
            if not _local_admissible(S, defeat_pairs):
                continue
            defended = {
                a
                for a in items
                if _local_defends(S, a, defeat_pairs)
            }
            if defended <= set(S):
                complete.append(S)
    return complete


def _local_extension_valid(
    semantics: str,
    extension: Iterable[Argument],
    arguments: Sequence[Argument],
    defeats: Sequence[Defeat],
) -> Tuple[bool, str]:
    """Independently validate a claimed extension by direct definitions."""
    defeat_pairs = {(d.attacker, d.target) for d in defeats}
    S = frozenset(extension)
    items = list(arguments)
    if semantics == "conflict_free":
        return _local_conflict_free(S, defeat_pairs), "not conflict-free"
    if semantics == "naive":
        if not _local_conflict_free(S, defeat_pairs):
            return False, "naive extension is not conflict-free"
        for T in _local_all_conflict_free(items, defeat_pairs):
            if S < T:
                return False, "naive extension is not maximal"
        return True, ""
    if semantics == "admissible":
        return _local_admissible(S, defeat_pairs), "not admissible"
    if semantics == "complete":
        if not _local_admissible(S, defeat_pairs):
            return False, "complete extension is not admissible"
        defended = {a for a in items if _local_defends(S, a, defeat_pairs)}
        if not defended <= set(S):
            return False, "complete extension omits a defended argument"
        return True, ""
    if semantics == "grounded":
        complete = _local_all_complete_extensions(items, defeat_pairs)
        grounded = frozenset.intersection(*complete) if complete else frozenset()
        if S != grounded:
            return False, "claimed extension is not the grounded extension"
        return True, ""
    if semantics == "preferred":
        if not _local_admissible(S, defeat_pairs):
            return False, "preferred extension is not admissible"
        for T in _local_all_admissible(items, defeat_pairs):
            if S < T:
                return False, "preferred extension is not maximal"
        return True, ""
    if semantics == "stable":
        if not _local_conflict_free(S, defeat_pairs):
            return False, "stable extension is not conflict-free"
        outside = [a for a in items if a not in S]
        if not all(any((m, a) in defeat_pairs for m in S) for a in outside):
            return False, "stable extension does not attack every outside argument"
        return True, ""
    return False, f"unknown semantics {semantics!r}"


def _local_all_conflict_free(
    arguments: Sequence[Argument], defeat_pairs: Set[Tuple[Argument, Argument]]
) -> List[FrozenSet[Argument]]:
    result = []
    for r in range(len(arguments) + 1):
        for combo in combinations(arguments, r):
            S = frozenset(combo)
            if _local_conflict_free(S, defeat_pairs):
                result.append(S)
    return result


def _local_all_admissible(
    arguments: Sequence[Argument], defeat_pairs: Set[Tuple[Argument, Argument]]
) -> List[FrozenSet[Argument]]:
    return [
        S
        for S in _local_all_conflict_free(arguments, defeat_pairs)
        if _local_admissible(S, defeat_pairs)
    ]


def explain_conclusion(
    theory: ArgumentationTheory,
    conclusion: str,
    semantics: str = "preferred",
    arguments: Optional[Sequence[Argument]] = None,
    defeats: Optional[Sequence[Defeat]] = None,
    ordering: str = "last_link",
    comparison: str = "elitist",
    undercut_independent: bool = True,
    rebut: str = "restricted",
    max_subsets: int = 1_000_000,
    verify: bool = False,
    **build_kwargs: Any,
) -> Dict[str, Any]:
    """Explain the acceptance status of a conclusion from the real theory state.

    The returned structure is *verifiable* (it carries the identifiers and
    witnesses needed for independent checking) but is not automatically
    *verified*: ``verified`` is False unless ``verify=True`` is passed and the
    verification procedure succeeds.
    """
    target = Literal(conclusion)
    if arguments is None:
        arguments = theory.build_arguments(**build_kwargs)
    if defeats is None:
        defeats = theory.defeats(
            arguments,
            ordering=ordering,
            comparison=comparison,
            undercut_independent=undercut_independent,
            rebut=rebut,
        )

    attacks = theory.attacks(arguments, rebut=rebut)
    result = theory.acceptance(
        semantics,
        arguments=arguments,
        defeats=defeats,
        max_subsets=max_subsets,
        ordering=ordering,
        comparison=comparison,
        undercut_independent=undercut_independent,
        rebut=rebut,
    )

    target_arguments = [a for a in arguments if a.conclusion == target]
    skeptical = [a for a in target_arguments if result.is_skeptically_accepted(a)]
    credulous = [a for a in target_arguments if result.is_credulously_accepted(a)]
    accepted_for_support = credulous or target_arguments

    supporting_premises = sorted(
        {str(p) for a in accepted_for_support for p in a.premises}
    )
    applied_rules = sorted(
        {r.name for a in accepted_for_support for r in a.rules}
    )

    attackers = [x for x in attacks if x.target in target_arguments]
    defeats_against = [d for d in defeats if d.target in target_arguments]
    defeats_by = [d for d in defeats if d.attacker in target_arguments]
    preferences_used = sorted(
        {d.preference for d in defeats_against + defeats_by if d.preference}
    )

    statuses = sorted({result.status.get(a.id, "UNDECIDED") for a in target_arguments})
    accepted = result.is_credulously_accepted(target)
    skeptical_accepted = result.is_skeptically_accepted(target)

    if accepted:
        narrative = (
            f"{target} is credulously accepted under {semantics}"
            + (" and skeptically accepted" if skeptical_accepted else "")
            + f". Supporting premises: {', '.join(supporting_premises) or 'none'}; "
            + f"applied rules: {', '.join(applied_rules) or 'none'}."
        )
    else:
        narrative = (
            f"{target} is not accepted under {semantics}. "
            f"It is attacked by {len(attackers)} argument(s) and defeated by "
            f"{len(defeats_against)} argument(s)."
        )

    explanation = {
        "explanation_id": "E"
        + sha1(
            repr(
                (
                    theory_hash(theory),
                    str(target),
                    semantics,
                    ordering,
                    comparison,
                    undercut_independent,
                    rebut,
                )
            ).encode("utf-8")
        ).hexdigest()[:12],
        "theory_hash": theory_hash(theory),
        "conclusion": str(target),
        "semantics": semantics,
        "ordering": ordering,
        "comparison": comparison,
        "undercut_independent": undercut_independent,
        "rebut": rebut,
        "accepted": accepted,
        "skeptically_accepted": skeptical_accepted,
        "credulously_accepted": accepted,
        "no_extensions": result.no_extensions,
        "statuses": statuses,
        "argument_ids": [a.id for a in target_arguments],
        "skeptical_argument_ids": [a.id for a in skeptical],
        "credulous_argument_ids": [a.id for a in credulous],
        "supporting_premises": supporting_premises,
        "applied_rules": applied_rules,
        "attackers": [_attack_ref(x) for x in attackers],
        "defeats_against": [_defeat_ref(d) for d in defeats_against],
        "defeats_by": [_defeat_ref(d) for d in defeats_by],
        "preferences_used": preferences_used,
        "extensions": [
            sorted(a.id for a in ext) for ext in result.extensions
        ],
        "narrative": narrative,
        "verifiable": True,
        "verified": False,
        "verification_status": "UNVERIFIED",
    }
    if verify:
        verification = verify_explanation(
            theory,
            explanation,
            semantics=semantics,
            arguments=arguments,
            defeats=defeats,
            ordering=ordering,
            comparison=comparison,
            undercut_independent=undercut_independent,
            rebut=rebut,
            max_subsets=max_subsets,
        )
        explanation["verified"] = verification["verified"]
        explanation["verification_status"] = verification["verification_status"]
        explanation["verification"] = verification
    return explanation


def verify_explanation(
    theory: ArgumentationTheory,
    explanation: Dict[str, Any],
    semantics: Optional[str] = None,
    arguments: Optional[Sequence[Argument]] = None,
    defeats: Optional[Sequence[Defeat]] = None,
    ordering: Optional[str] = None,
    comparison: Optional[str] = None,
    undercut_independent: Optional[bool] = None,
    rebut: Optional[str] = None,
    max_subsets: int = 1_000_000,
) -> Dict[str, Any]:
    """Independently verify a structured ASPIC+ explanation.

    The verifier recomputes the theory state from the theory, re-checks every
    claimed argument, attack, defeat, preference decision, extension and
    acceptance status, and returns machine-readable results.  It never trusts
    the ``verified`` flag of the explanation it is given.
    """
    errors: List[str] = []
    checks: Dict[str, Any] = {}

    sem = semantics or explanation.get("semantics", "preferred")
    ordering = ordering or explanation.get("ordering", "last_link")
    comparison = comparison or explanation.get("comparison", "elitist")
    if undercut_independent is None:
        undercut_independent = explanation.get("undercut_independent", True)
    rebut = rebut or explanation.get("rebut", "restricted")

    if arguments is None:
        arguments = theory.build_arguments()
    arguments = tuple(arguments)
    attacks = theory.attacks(arguments, rebut=rebut)
    if defeats is None:
        defeats = theory.defeats(
            arguments,
            attacks=attacks,
            ordering=ordering,
            comparison=comparison,
            undercut_independent=undercut_independent,
        )
    defeats = tuple(defeats)
    exts = theory.extensions(
        sem,
        arguments=arguments,
        defeats=defeats,
        max_subsets=max_subsets,
        ordering=ordering,
        comparison=comparison,
        undercut_independent=undercut_independent,
        rebut=rebut,
    )

    arguments_by_id = {a.id: a for a in arguments}
    attacks_by_id = {x.id: x for x in attacks}
    defeat_pairs = {(d.attacker, d.target) for d in defeats}

    claimed_hash = explanation.get("theory_hash")
    computed_hash = theory_hash(theory)
    checks["theory_hash_present"] = claimed_hash is not None
    checks["theory_hash_matches"] = claimed_hash == computed_hash
    if claimed_hash is not None and claimed_hash != computed_hash:
        errors.append("theory hash mismatch")

    try:
        target = Literal(explanation.get("conclusion", ""))
    except (TypeError, ValueError):
        target = None
        errors.append("invalid conclusion")
    target_arguments = [a for a in arguments if a.conclusion == target]
    checks["conclusion_exists"] = bool(target_arguments)
    if not target_arguments:
        errors.append("conclusion has no argument in the theory")

    claimed_argument_ids = list(explanation.get("argument_ids", []))
    checks["argument_ids_exist"] = all(
        aid in arguments_by_id for aid in claimed_argument_ids
    )
    if not checks["argument_ids_exist"]:
        errors.append("explanation references unknown argument ids")
    checks["argument_ids_match_target"] = set(claimed_argument_ids) == {
        a.id for a in target_arguments
    }
    if not checks["argument_ids_match_target"]:
        errors.append("argument_ids do not match the arguments for the conclusion")

    result = theory.acceptance(
        sem,
        arguments=arguments,
        defeats=defeats,
        max_subsets=max_subsets,
        ordering=ordering,
        comparison=comparison,
        undercut_independent=undercut_independent,
        rebut=rebut,
    )
    skeptical = [a for a in target_arguments if result.is_skeptically_accepted(a)]
    credulous = [a for a in target_arguments if result.is_credulously_accepted(a)]
    accepted_for_support = credulous or target_arguments
    expected_premises = sorted(
        {str(p) for a in accepted_for_support for p in a.premises}
    )
    expected_rules = sorted({r.name for a in accepted_for_support for r in a.rules})

    checks["supporting_premises_match"] = (
        sorted(explanation.get("supporting_premises", [])) == expected_premises
    )
    if not checks["supporting_premises_match"]:
        errors.append("supporting premises do not match the argument support")
    checks["applied_rules_match"] = (
        sorted(explanation.get("applied_rules", [])) == expected_rules
    )
    if not checks["applied_rules_match"]:
        errors.append("applied rules do not match the argument rules")

    checks["skeptical_argument_ids_match"] = set(
        explanation.get("skeptical_argument_ids", [])
    ) == {a.id for a in skeptical}
    if not checks["skeptical_argument_ids_match"]:
        errors.append("skeptical argument ids mismatch")
    checks["credulous_argument_ids_match"] = set(
        explanation.get("credulous_argument_ids", [])
    ) == {a.id for a in credulous}
    if not checks["credulous_argument_ids_match"]:
        errors.append("credulous argument ids mismatch")

    actual_attackers = [x for x in attacks if x.target in target_arguments]
    claimed_attackers = explanation.get("attackers", [])
    checks["attackers_count_match"] = len(claimed_attackers) == len(actual_attackers)
    if not checks["attackers_count_match"]:
        errors.append("attacker count mismatch")
    actual_attacker_ids = {x.id for x in actual_attackers}
    claimed_attacker_ids = {
        ref.get("id") for ref in claimed_attackers if isinstance(ref, dict)
    }
    checks["attacker_ids_match"] = claimed_attacker_ids == actual_attacker_ids
    if not checks["attacker_ids_match"]:
        errors.append("attacker ids mismatch")
    for ref in claimed_attackers:
        if not isinstance(ref, dict):
            errors.append("malformed attacker reference")
            continue
        if ref.get("id") not in attacks_by_id:
            errors.append("fabricated attacker reference")
            continue
        errors.extend(
            "attacker: " + e
            for e in _attack_ref_errors(theory, ref, arguments_by_id)
        )

    actual_defeats_against = [d for d in defeats if d.target in target_arguments]
    actual_defeats_by = [d for d in defeats if d.attacker in target_arguments]
    claimed_defeats_against = explanation.get("defeats_against", [])
    claimed_defeats_by = explanation.get("defeats_by", [])
    checks["defeats_against_count_match"] = (
        len(claimed_defeats_against) == len(actual_defeats_against)
    )
    if not checks["defeats_against_count_match"]:
        errors.append("defeats-against count mismatch")
    checks["defeats_by_count_match"] = (
        len(claimed_defeats_by) == len(actual_defeats_by)
    )
    if not checks["defeats_by_count_match"]:
        errors.append("defeats-by count mismatch")
    for ref in claimed_defeats_against + claimed_defeats_by:
        if not isinstance(ref, dict):
            errors.append("malformed defeat reference")
            continue
        errors.extend(
            "defeat: " + e
            for e in _defeat_ref_errors(
                theory,
                ref,
                {x.id: _attack_ref(x) for x in attacks},
                arguments_by_id,
                ordering,
                comparison,
                undercut_independent,
            )
        )

    actual_preferences = sorted(
        {d.preference for d in actual_defeats_against + actual_defeats_by if d.preference}
    )
    checks["preferences_used_match"] = (
        sorted(explanation.get("preferences_used", [])) == actual_preferences
    )
    if not checks["preferences_used_match"]:
        errors.append("preference decisions mismatch")

    actual_extensions = [sorted(a.id for a in ext) for ext in exts]
    claimed_extensions = explanation.get("extensions", [])
    checks["extensions_match"] = [sorted(x) for x in claimed_extensions] == [
        sorted(x) for x in actual_extensions
    ]
    if not checks["extensions_match"]:
        errors.append("extension list mismatch")
    extension_validity = []
    for index, claimed in enumerate(claimed_extensions):
        claimed_set = frozenset(
            arguments_by_id[aid] for aid in claimed if aid in arguments_by_id
        )
        valid, reason = _local_extension_valid(sem, claimed_set, arguments, defeats)
        extension_validity.append({"index": index, "valid": valid, "reason": reason})
        if not valid:
            errors.append(f"extension {index} is invalid: {reason}")
    checks["extensions_independently_valid"] = all(
        item["valid"] for item in extension_validity
    )

    checks["accepted_match"] = bool(explanation.get("accepted")) == bool(
        result.is_credulously_accepted(target)
    )
    if not checks["accepted_match"]:
        errors.append("accepted status mismatch")
    checks["skeptically_accepted_match"] = bool(
        explanation.get("skeptically_accepted")
    ) == bool(result.is_skeptically_accepted(target))
    if not checks["skeptically_accepted_match"]:
        errors.append("skeptical acceptance mismatch")
    checks["no_extensions_match"] = bool(
        explanation.get("no_extensions", result.no_extensions)
    ) == result.no_extensions
    if not checks["no_extensions_match"]:
        errors.append("no-extensions flag mismatch")

    expected_statuses = sorted(
        {result.status.get(a.id, "UNDECIDED") for a in target_arguments}
    )
    checks["statuses_match"] = sorted(explanation.get("statuses", [])) == expected_statuses
    if not checks["statuses_match"]:
        errors.append("acceptance statuses mismatch")

    verified = not errors
    return {
        "explanation_id": explanation.get("explanation_id"),
        "theory_hash": computed_hash,
        "claimed_theory_hash": claimed_hash,
        "semantics": sem,
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "errors": errors,
        "checks": checks,
        "extension_validity": extension_validity,
        "actual_extensions": actual_extensions,
        "actual_acceptance": {
            "accepted": result.is_credulously_accepted(target),
            "skeptically_accepted": result.is_skeptically_accepted(target),
            "credulously_accepted": result.is_credulously_accepted(target),
            "no_extensions": result.no_extensions,
        },
    }


def why_accepted(
    theory: ArgumentationTheory, value: Any, **kwargs: Any
) -> Dict[str, Any]:
    conclusion = value.conclusion if isinstance(value, Argument) else value
    info = explain_conclusion(theory, conclusion, **kwargs)
    return {
        "explanation_id": info["explanation_id"],
        "theory_hash": info["theory_hash"],
        "conclusion": info["conclusion"],
        "accepted": info["accepted"],
        "skeptically_accepted": info["skeptically_accepted"],
        "credulously_accepted": info["credulously_accepted"],
        "argument_ids": info["credulous_argument_ids"],
        "skeptical_argument_ids": info["skeptical_argument_ids"],
        "credulous_argument_ids": info["credulous_argument_ids"],
        "supporting_premises": info["supporting_premises"],
        "applied_rules": info["applied_rules"],
        "attackers": info["attackers"],
        "defeats_against": info["defeats_against"],
        "defeats_by": info["defeats_by"],
        "preferences_used": info["preferences_used"],
        "extensions": info["extensions"],
        "no_extensions": info["no_extensions"],
        "statuses": info["statuses"],
        "semantics": info["semantics"],
        "ordering": info["ordering"],
        "comparison": info["comparison"],
        "undercut_independent": info["undercut_independent"],
        "rebut": info["rebut"],
        "verifiable": True,
        "verified": info.get("verified", False),
        "verification_status": info.get("verification_status", "UNVERIFIED"),
        "verification": info.get("verification"),
    }


def why_rejected(
    theory: ArgumentationTheory, value: Any, **kwargs: Any
) -> Dict[str, Any]:
    conclusion = value.conclusion if isinstance(value, Argument) else value
    info = explain_conclusion(theory, conclusion, **kwargs)
    return {
        "explanation_id": info["explanation_id"],
        "theory_hash": info["theory_hash"],
        "conclusion": info["conclusion"],
        "rejected": not info["accepted"],
        "accepted": info["accepted"],
        "skeptically_accepted": info["skeptically_accepted"],
        "credulously_accepted": info["credulously_accepted"],
        "argument_ids": info["argument_ids"],
        "skeptical_argument_ids": info["skeptical_argument_ids"],
        "credulous_argument_ids": info["credulous_argument_ids"],
        "supporting_premises": info["supporting_premises"],
        "applied_rules": info["applied_rules"],
        "attackers": info["attackers"],
        "defeats_against": info["defeats_against"],
        "defeats_by": info["defeats_by"],
        "preferences_used": info["preferences_used"],
        "extensions": info["extensions"],
        "no_extensions": info["no_extensions"],
        "statuses": info["statuses"],
        "semantics": info["semantics"],
        "ordering": info["ordering"],
        "comparison": info["comparison"],
        "undercut_independent": info["undercut_independent"],
        "rebut": info["rebut"],
        "verifiable": True,
        "verified": info.get("verified", False),
        "verification_status": info.get("verification_status", "UNVERIFIED"),
        "verification": info.get("verification"),
    }


def sensitivity_analysis(
    theory: ArgumentationTheory,
    conclusion: str,
    semantics: str = "preferred",
    ordering: str = "last_link",
    comparison: str = "elitist",
    undercut_independent: bool = True,
    rebut: str = "restricted",
    max_subsets: int = 1_000_000,
) -> List[Dict[str, Any]]:
    """Find single premise/rule removals that change acceptance status."""
    target = Literal(conclusion)
    baseline = theory.acceptance(
        semantics,
        ordering=ordering,
        comparison=comparison,
        undercut_independent=undercut_independent,
        rebut=rebut,
        max_subsets=max_subsets,
    )
    base_skeptical = baseline.is_skeptically_accepted(target)
    base_credulous = baseline.is_credulously_accepted(target)

    changes: List[Dict[str, Any]] = []

    def check(new_theory: ArgumentationTheory, change: str, element: str) -> None:
        result = new_theory.acceptance(
            semantics,
            ordering=ordering,
            comparison=comparison,
            undercut_independent=undercut_independent,
            rebut=rebut,
            max_subsets=max_subsets,
        )
        skeptical = result.is_skeptically_accepted(target)
        credulous = result.is_credulously_accepted(target)
        if skeptical != base_skeptical or credulous != base_credulous:
            changes.append(
                {
                    "change": change,
                    "element": element,
                    "skeptical_before": base_skeptical,
                    "skeptical_after": skeptical,
                    "credulous_before": base_credulous,
                    "credulous_after": credulous,
                    "theory_hash": theory_hash(theory),
                    "verifiable": True,
                    "verified": False,
                    "verification_status": "UNVERIFIED",
                }
            )

    kb = theory.knowledge_base
    for premise in sorted(kb.axioms | kb.premises):
        new_kb = KnowledgeBase(
            axioms=kb.axioms - {premise},
            premises=kb.premises - {premise},
            premise_descriptions=kb.premise_descriptions,
        )
        new_theory = ArgumentationTheory(
            new_kb,
            theory.rules,
            contrariness=theory.contrariness,
            rule_preferences=theory.rule_preferences,
            premise_preferences=theory.premise_preferences,
            metadata=theory.metadata,
            description=theory.description,
        )
        check(new_theory, "remove_premise", str(premise))

    for rule in theory.rules:
        new_theory = ArgumentationTheory(
            kb,
            [r for r in theory.rules if r != rule],
            contrariness=theory.contrariness,
            rule_preferences=theory.rule_preferences,
            premise_preferences=theory.premise_preferences,
            metadata=theory.metadata,
            description=theory.description,
        )
        check(new_theory, "remove_rule", rule.name)

    return sorted(changes, key=lambda x: (x["change"], x["element"]))
