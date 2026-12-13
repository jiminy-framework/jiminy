## @file certificates.py
## @brief Independently checkable certificates for ASPIC+ results.

"""Certificate generation and independent verification for ASPIC+.

The certificates separate claims that can be checked as a *positive witness*
from claims that require completeness, universal conditions or maximality:

- Argument derivation certificates: a specific argument (premises, rules,
  conclusion) exists in the theory.
- Attack certificates: a specific attack exists, with the correct contrariness
  direction and witness subargument.
- Defeat certificates: a specific attack defeats under the stated ordering and
  comparison.
- Extension membership certificates: the claimed set satisfies the defining
  property of the semantics.  Membership in one extension is a positive
  witness; it does not establish that the extension family is complete.
- Acceptance certificates: credulous acceptance is a positive witness (one
  extension); skeptical acceptance is a universal condition over all
  extensions and is verified by recomputing the extension family.

The verifier recomputes from the theory.  It does not trust the generator's
``proves`` flags.
"""

from __future__ import annotations

from itertools import combinations
from typing import Any, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Set

from . import semantics as dung
from .arguments import Argument
from .attacks import Attack, Defeat, find_attacks
from .theory import ArgumentationTheory


def _arguments_by_id(theory: ArgumentationTheory) -> Dict[str, Argument]:
    return {a.id: a for a in theory.build_arguments()}


def build_argument_certificate(argument: Argument) -> Dict[str, Any]:
    return {
        "kind": "aspic_argument",
        "id": argument.id,
        "conclusion": str(argument.conclusion),
        "premises": sorted(str(p) for p in argument.premises),
        "ordinary_premises": sorted(str(p) for p in argument.ordinary_premises),
        "top_rule": (
            {
                "name": argument.top_rule.name,
                "kind": argument.top_rule.kind,
                "antecedents": [str(x) for x in argument.top_rule.antecedents],
                "consequent": str(argument.top_rule.consequent),
            }
            if argument.top_rule is not None
            else None
        ),
        "rules": sorted(rule.name for rule in argument.rules),
        "children": sorted(child.id for child in argument.children),
        "proves": {
            "derivation": True,
            "completeness": False,
            "note": (
                "a derivation certificate establishes one argument, not that "
                "the argument set is complete"
            ),
        },
    }


def verify_argument_certificate(
    theory: ArgumentationTheory, certificate: Mapping[str, Any]
) -> Dict[str, Any]:
    errors: List[str] = []
    checks: Dict[str, Any] = {}
    by_id = _arguments_by_id(theory)
    argument = by_id.get(certificate.get("id"))
    checks["argument_exists"] = argument is not None
    if argument is None:
        errors.append("argument id is not in the theory")
        return {
            "verified": False,
            "verification_status": "FAILED",
            "verification_kind": "independent_derivation_check",
            "errors": errors,
            "checks": checks,
            "proves": {"derivation": False, "completeness": False},
        }

    checks["conclusion_matches"] = (
        str(argument.conclusion) == certificate.get("conclusion")
    )
    checks["premises_match"] = sorted(str(p) for p in argument.premises) == list(
        certificate.get("premises", [])
    )
    checks["ordinary_premises_match"] = sorted(
        str(p) for p in argument.ordinary_premises
    ) == list(certificate.get("ordinary_premises", []))
    checks["rules_match"] = sorted(rule.name for rule in argument.rules) == list(
        certificate.get("rules", [])
    )
    checks["children_match"] = sorted(
        child.id for child in argument.children
    ) == list(certificate.get("children", []))
    claimed_top = certificate.get("top_rule")
    actual_top = argument.top_rule
    if claimed_top is None:
        checks["top_rule_matches"] = actual_top is None
    else:
        checks["top_rule_matches"] = (
            actual_top is not None
            and claimed_top.get("name") == actual_top.name
            and claimed_top.get("kind") == actual_top.kind
            and sorted(claimed_top.get("antecedents", []))
            == sorted(str(x) for x in actual_top.antecedents)
            and claimed_top.get("consequent") == str(actual_top.consequent)
        )
    for name, ok in checks.items():
        if not ok:
            errors.append(f"{name} failed")

    kb = theory.knowledge_base
    checks["premises_in_knowledge_base"] = all(
        kb.is_axiom(p) or kb.is_premise(p) for p in argument.premises
    )
    if not checks["premises_in_knowledge_base"]:
        errors.append("a premise is not in the knowledge base")
    theory_rule_names = {rule.name for rule in theory.rules}
    checks["rules_in_theory"] = all(
        rule.name in theory_rule_names for rule in argument.rules
    )
    if not checks["rules_in_theory"]:
        errors.append("a rule is not in the theory")

    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "independent_derivation_check",
        "errors": errors,
        "checks": checks,
        "proves": {
            "derivation": verified,
            "completeness": False,
            "note": (
                "the verifier rebuilds the argument set and checks the claimed "
                "derivation; it does not prove argument-set completeness"
            ),
        },
    }


def build_attack_certificate(
    theory: ArgumentationTheory, attack: Attack, rebut: str = "restricted"
) -> Dict[str, Any]:
    return {
        "kind": "aspic_attack",
        "id": attack.id,
        "attacker": attack.attacker.id,
        "target": attack.target.id,
        "witness": attack.witness.id,
        "attack_kind": attack.kind,
        "element": attack.element,
        "preference_independent": attack.preference_independent,
        "rebut": rebut,
        "proves": {"positive_witness": True, "completeness": False},
    }


def _recompute_attacks(
    theory: ArgumentationTheory, rebut: str
) -> List[Attack]:
    return find_attacks(
        theory.build_arguments(), theory.contrariness, rebut=rebut
    )


def verify_attack_certificate(
    theory: ArgumentationTheory, certificate: Mapping[str, Any]
) -> Dict[str, Any]:
    errors: List[str] = []
    checks: Dict[str, Any] = {}
    by_id = _arguments_by_id(theory)
    attacker = by_id.get(certificate.get("attacker"))
    target = by_id.get(certificate.get("target"))
    witness = by_id.get(certificate.get("witness"))
    checks["arguments_exist"] = None not in (attacker, target, witness)
    if not checks["arguments_exist"]:
        errors.append("attacker/target/witness argument is not in the theory")
    else:
        checks["witness_is_subargument_of_target"] = (
            witness in target.subarguments
        )
        if not checks["witness_is_subargument_of_target"]:
            errors.append("witness is not a subargument of the target")
        element = certificate.get("element")
        checks["contrariness_direction"] = theory.contrariness.is_contrary(
            element, str(attacker.conclusion)
        )
        if not checks["contrariness_direction"]:
            errors.append(
                "the attacker conclusion is not a contrary of the attacked "
                "element"
            )

    attacks = _recompute_attacks(theory, certificate.get("rebut", "restricted"))
    matching = [a for a in attacks if a.id == certificate.get("id")]
    checks["attack_exists"] = bool(matching)
    if not matching:
        errors.append("attack id is not produced by the theory")
    else:
        attack = matching[0]
        checks["attack_kind_matches"] = (
            attack.kind == certificate.get("attack_kind")
        )
        checks["element_matches"] = attack.element == certificate.get("element")
        checks["preference_independence_matches"] = (
            attack.preference_independent
            == certificate.get("preference_independent")
        )
        for name in (
            "attack_kind_matches",
            "element_matches",
            "preference_independence_matches",
        ):
            if not checks[name]:
                errors.append(f"{name} failed")

    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "independent_attack_check",
        "errors": errors,
        "checks": checks,
        "proves": {"positive_witness": verified, "completeness": False},
    }


def build_defeat_certificate(
    theory: ArgumentationTheory,
    defeat: Defeat,
    ordering: str = "last_link",
    comparison: str = "elitist",
    rebut: str = "restricted",
) -> Dict[str, Any]:
    return {
        "kind": "aspic_defeat",
        "id": defeat.id,
        "attack": build_attack_certificate(theory, defeat.attack, rebut=rebut),
        "reason": defeat.reason,
        "preference": defeat.preference,
        "ordering": ordering,
        "comparison": comparison,
        "rebut": rebut,
        "proves": {"positive_witness": True, "completeness": False},
    }


def verify_defeat_certificate(
    theory: ArgumentationTheory, certificate: Mapping[str, Any]
) -> Dict[str, Any]:
    errors: List[str] = []
    checks: Dict[str, Any] = {}
    attack_certificate = certificate.get("attack", {})
    checks["rebut_consistent"] = (
        attack_certificate.get("rebut", "restricted")
        == certificate.get("rebut", "restricted")
    )
    if not checks["rebut_consistent"]:
        errors.append(
            "defeat certificate rebut mode does not match the attack "
            "certificate rebut mode"
        )
    attack_result = verify_attack_certificate(theory, attack_certificate)
    checks["attack_verified"] = attack_result["verified"]
    if not attack_result["verified"]:
        errors.append("attack certificate failed: " + "; ".join(attack_result["errors"]))
        return {
            "verified": False,
            "verification_status": "FAILED",
            "verification_kind": "independent_defeat_check",
            "errors": errors,
            "checks": checks,
            "proves": {"positive_witness": False, "completeness": False},
        }

    by_id = _arguments_by_id(theory)
    attacker = by_id[attack_certificate["attacker"]]
    target = by_id[attack_certificate["target"]]
    witness = by_id[attack_certificate["witness"]]
    attack = Attack(
        attacker=attacker,
        target=target,
        witness=witness,
        kind=attack_certificate["attack_kind"],
        element=attack_certificate["element"],
        preference_independent=attack_certificate["preference_independent"],
    )
    defeats = theory.defeats(
        arguments=tuple(by_id.values()),
        attacks=[attack],
        ordering=certificate.get("ordering", "last_link"),
        comparison=certificate.get("comparison", "elitist"),
        rebut=certificate.get("rebut", "restricted"),
    )
    matching = [d for d in defeats if d.id == certificate.get("id")]
    checks["defeat_exists"] = bool(matching)
    if not matching:
        errors.append("attack does not defeat under the stated ordering")
    else:
        defeat = matching[0]
        checks["reason_matches"] = defeat.reason == certificate.get("reason")
        checks["preference_matches"] = (
            defeat.preference == certificate.get("preference")
        )
        if not checks["reason_matches"]:
            errors.append("defeat reason mismatch")
        if not checks["preference_matches"]:
            errors.append("defeat preference mismatch")

    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "independent_defeat_check",
        "errors": errors,
        "checks": checks,
        "proves": {"positive_witness": verified, "completeness": False},
    }


def _supersets(
    arguments: Sequence[Argument], members: FrozenSet[Argument]
) -> Iterable[FrozenSet[Argument]]:
    outside = [a for a in arguments if a not in members]
    for size in range(1, len(outside) + 1):
        for combo in combinations(outside, size):
            yield members | frozenset(combo)


def build_extension_certificate(
    theory: ArgumentationTheory,
    extension: Iterable[Argument],
    semantics: str,
) -> Dict[str, Any]:
    members = sorted(a.id for a in extension)
    return {
        "kind": "aspic_extension_membership",
        "semantics": semantics,
        "members": members,
        "proves": {
            "membership": True,
            "completeness": False,
            "maximality": semantics in ("preferred", "naive"),
            "note": (
                "membership in one extension is a positive witness; it does "
                "not establish that the extension family is complete"
            ),
        },
    }


def verify_extension_certificate(
    theory: ArgumentationTheory,
    certificate: Mapping[str, Any],
    max_subsets: int = 1_000_000,
) -> Dict[str, Any]:
    errors: List[str] = []
    checks: Dict[str, Any] = {}
    by_id = _arguments_by_id(theory)
    semantics = certificate.get("semantics")
    member_ids = list(certificate.get("members", []))
    unknown = [member for member in member_ids if member not in by_id]
    checks["members_exist"] = not unknown
    if unknown:
        errors.append(f"unknown member(s): {unknown}")
    members = frozenset(by_id[member] for member in member_ids if member in by_id)
    arguments = tuple(by_id.values())
    defeats = theory.defeats(arguments=arguments)

    checks["conflict_free"] = dung.conflict_free(members, defeats)
    if not checks["conflict_free"]:
        errors.append("the set is not conflict-free")

    maximality_checked = False
    if semantics == "conflict_free":
        checks["semantics_holds"] = checks["conflict_free"]
    elif semantics == "admissible":
        checks["semantics_holds"] = dung.admissible(members, arguments, defeats)
    elif semantics == "complete":
        defended = {
            a for a in arguments if dung.defends(members, a, defeats)
        }
        checks["defended_contained"] = defended <= set(members)
        checks["semantics_holds"] = (
            dung.admissible(members, arguments, defeats)
            and checks["defended_contained"]
        )
    elif semantics == "grounded":
        grounded = dung.grounded_extension(arguments, defeats)
        checks["semantics_holds"] = members == grounded
    elif semantics in ("preferred", "naive"):
        if semantics == "preferred":
            base_holds = dung.admissible(members, arguments, defeats)
        else:
            base_holds = checks["conflict_free"]
        supersets = list(_supersets(arguments, members))
        if len(supersets) > max_subsets:
            errors.append(
                f"maximality check requires {len(supersets)} supersets, "
                f"exceeding max_subsets={max_subsets}"
            )
            checks["maximality"] = None
        else:
            maximality_checked = True
            if semantics == "preferred":
                has_larger = any(
                    dung.admissible(superset, arguments, defeats)
                    for superset in supersets
                )
            else:
                has_larger = any(
                    dung.conflict_free(superset, defeats)
                    for superset in supersets
                )
            checks["maximality"] = not has_larger
        checks["semantics_holds"] = (
            base_holds and checks.get("maximality") is True
        )
    elif semantics == "stable":
        pairs = {(d.attacker, d.target) for d in defeats}
        outside = [a for a in arguments if a not in members]
        checks["attacks_every_outside_argument"] = all(
            any((s, a) in pairs for s in members) for a in outside
        )
        checks["semantics_holds"] = (
            checks["conflict_free"]
            and checks["attacks_every_outside_argument"]
        )
    else:
        errors.append(f"unknown semantics {semantics!r}")
        checks["semantics_holds"] = False

    if checks.get("semantics_holds") is not True:
        errors.append(f"the set does not satisfy {semantics} semantics")

    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "independent_membership_check",
        "errors": errors,
        "checks": checks,
        "proves": {
            "membership": verified,
            "completeness": False,
            "maximality": verified and maximality_checked,
            "note": (
                "membership and maximality are checked for the claimed set; "
                "the completeness of the extension family is not established"
            ),
        },
    }


def _acceptance_value_present(
    extension: FrozenSet[Argument], value: str
) -> bool:
    return any(
        str(argument.conclusion) == value or argument.id == value
        for argument in extension
    )


def build_acceptance_certificate(
    theory: ArgumentationTheory,
    value: str,
    semantics: str,
    mode: str = "skeptical",
    max_subsets: int = 1_000_000,
) -> Dict[str, Any]:
    if mode not in ("skeptical", "credulous"):
        raise ValueError("mode must be 'skeptical' or 'credulous'")
    extensions = theory.extensions(
        semantics, max_subsets=max_subsets
    )
    containing = [
        extension
        for extension in extensions
        if _acceptance_value_present(extension, value)
    ]
    if mode == "credulous":
        accepted = bool(containing)
        selected = containing[:1]
    else:
        accepted = bool(extensions) and len(containing) == len(extensions)
        selected = extensions
    return {
        "kind": "aspic_acceptance",
        "value": value,
        "semantics": semantics,
        "mode": mode,
        "accepted": accepted,
        "extensions": [
            {
                "members": sorted(a.id for a in extension),
                "certificate": build_extension_certificate(
                    theory, extension, semantics
                ),
            }
            for extension in selected
        ],
        "no_extensions": not extensions,
        "proves": {
            "positive_witness": mode == "credulous" and accepted,
            "completeness": mode == "skeptical" and accepted,
            "note": (
                "credulous acceptance is a positive witness (one extension); "
                "skeptical acceptance is a universal condition over all "
                "extensions and is verified by recomputation"
            ),
        },
    }


def verify_acceptance_certificate(
    theory: ArgumentationTheory,
    certificate: Mapping[str, Any],
    max_subsets: int = 1_000_000,
) -> Dict[str, Any]:
    errors: List[str] = []
    checks: Dict[str, Any] = {}
    value = certificate.get("value")
    semantics = certificate.get("semantics")
    mode = certificate.get("mode")
    if mode not in ("skeptical", "credulous"):
        errors.append("mode must be 'skeptical' or 'credulous'")
        return {
            "verified": False,
            "verification_status": "FAILED",
            "verification_kind": "independent_acceptance_check",
            "errors": errors,
            "checks": checks,
            "proves": {"positive_witness": False, "completeness": False},
        }

    extensions = theory.extensions(semantics, max_subsets=max_subsets)
    containing = [
        extension
        for extension in extensions
        if _acceptance_value_present(extension, value)
    ]
    if mode == "credulous":
        actual = bool(containing)
        positive = actual
        completeness = False
    else:
        actual = bool(extensions) and len(containing) == len(extensions)
        positive = actual
        completeness = actual
    checks["recomputed_acceptance"] = actual
    checks["claimed_acceptance_matches"] = (
        bool(certificate.get("accepted")) == actual
    )
    if not checks["claimed_acceptance_matches"]:
        errors.append("claimed acceptance does not match recomputation")
    if mode == "credulous" and bool(certificate.get("accepted")) and not certificate.get(
        "extensions"
    ):
        errors.append(
            "credulous acceptance certificate has no extension witness"
        )

    for index, entry in enumerate(certificate.get("extensions", [])):
        member_ids = entry.get("members", [])
        by_id = _arguments_by_id(theory)
        members = frozenset(
            by_id[member] for member in member_ids if member in by_id
        )
        extension_result = verify_extension_certificate(
            theory,
            {
                "semantics": semantics,
                "members": member_ids,
            },
            max_subsets=max_subsets,
        )
        checks[f"extension_{index}_valid"] = extension_result["verified"]
        if not extension_result["verified"]:
            errors.append(
                f"extension certificate {index} failed: "
                + "; ".join(extension_result["errors"])
            )
        if bool(certificate.get("accepted")) and not _acceptance_value_present(
            members, value
        ):
            errors.append(
                f"extension certificate {index} does not contain the value"
            )

    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "independent_acceptance_check",
        "errors": errors,
        "checks": checks,
        "proves": {
            "positive_witness": verified and positive,
            "completeness": verified and completeness,
            "note": (
                "skeptical acceptance is verified by recomputing all "
                "extensions; the certificate itself is a universal claim"
            ),
        },
    }
