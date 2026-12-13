## @file coordination.py
## @brief Coordinated (two-step) structural + argumentative counterfactual queries.

"""Coordinated counterfactual queries.

This module implements the *two-step workflow* from
``docs/ARGUMENTATIVE_VS_CAUSAL_COUNTERFACTUALS.md`` (hypothesis H1) and nothing
stronger:

1. compute a structural (causal) counterfactual with the SCM;
2. encode the causal result as an ASPIC+ causal claim;
3. run argumentative sensitivity (premise/rule removal) on the resulting theory.

The two steps keep their independent meaning.  **No equivalence** between a
structural ``do``-counterfactual and premise/rule removal is claimed; a
composition API with a shared semantics is deliberately not provided.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from ..aspic.explanations import sensitivity_analysis
from ..aspic.language import KnowledgeBase, Literal, Rule
from ..aspic.preferences import PreferenceRelation
from ..aspic.theory import ArgumentationTheory
from .aspic_bridge import claims_from_model, claims_to_aspic_theory, merge_theories
from .model import CausalModel
from .sensitivity import Perturbation, apply_perturbation

COUNTERFACTUAL_KINDS = (
    "argumentative_premise_removal",
    "argumentative_rule_modification",
    "normative_policy_modification",
    "preference_modification",
    "structural_intervention",
    "structural_mechanism_modification",
    "exogenous_context_modification",
)


def coordinate_counterfactual(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    observations: Mapping[str, Any],
    interventions: Mapping[str, Any],
    query: str,
    base_theory: Optional[ArgumentationTheory] = None,
    semantics: str = "preferred",
    ordering: str = "last_link",
    comparison: str = "elitist",
    max_worlds: int = 200_000,
) -> Dict[str, Any]:
    """Run a structural counterfactual and an argumentative sensitivity query.

    Parameters
    ----------
    model, exogenous:
        The finite deterministic causal model and its actual context.
    observations, interventions, query:
        The counterfactual query: given ``observations``, what would ``query`` be
        under ``do(interventions)``?
    base_theory:
        Optional ASPIC+ theory (for example a JIMINY-derived theory) to merge
        with the causal claims.  When omitted, the causal claims form their own
        theory.
    semantics, ordering, comparison:
        ASPIC+ acceptance settings for the argumentative step.

    Returns
    -------
    A dictionary with the structural result, the encoded theory's claims, the
    argumentative sensitivity result, and an explicit statement that the two
    answers are independent and no equivalence is claimed.
    """
    structural = model.counterfactual(
        observations=observations,
        interventions=interventions,
        query=query,
        limit=max_worlds,
    )

    claims = claims_from_model(
        model,
        exogenous,
        variables=[query],
        interventions=interventions,
        observations=observations,
        max_worlds=max_worlds,
    )
    causal_theory = claims_to_aspic_theory(claims)
    theory = (
        merge_theories(base_theory, causal_theory)
        if base_theory is not None
        else causal_theory
    )

    counterfactual_claims = [
        claim for claim in claims if claim.kind == "counterfactual"
    ]
    if not counterfactual_claims:
        raise ValueError(
            "no counterfactual claim was produced for the query variable"
        )
    claim = counterfactual_claims[0]

    sensitivity = sensitivity_analysis(
        theory,
        claim.literal,
        semantics=semantics,
        ordering=ordering,
        comparison=comparison,
    )

    return {
        "query": query,
        "observations": dict(observations),
        "interventions": dict(interventions),
        "structural_counterfactual": {
            "values": list(structural["values"]),
            "unique": structural["unique"],
            "worlds": structural["worlds"],
            "exogenous_assignments": structural["exogenous_assignments"],
        },
        "causal_claim": claim.to_dict(),
        "argumentative_theory_hash": theory_hash(theory),
        "argumentative_sensitivity": sensitivity,
        "steps": [
            "1. structural counterfactual (do-operator + abduction)",
            "2. encode the result as a causal claim in an ASPIC+ theory",
            "3. argumentative sensitivity (premise/rule removal) on that theory",
        ],
        "assumptions": [
            "finite deterministic acyclic structural causal model",
            "the bridge encodes claims as defeasible argumentative conclusions",
            "argument acceptance is not proof of causation",
            "the two answers answer different questions; no equivalence is claimed",
        ],
        "note": (
            "coordinated queries, not a composed semantics; the structural and "
            "argumentative steps are independent and independently verifiable"
        ),
    }


def theory_hash(theory: ArgumentationTheory) -> str:
    """Stable hash of a theory's rules, knowledge base and contrariness."""
    from hashlib import sha1

    parts: List[str] = []
    kb = theory.knowledge_base
    parts.append("axioms=" + ",".join(sorted(str(x) for x in kb.axioms)))
    parts.append("premises=" + ",".join(sorted(str(x) for x in kb.premises)))
    parts.append(
        "rules=" + ",".join(sorted(str(rule) for rule in theory.rules))
    )
    parts.append(
        "contrariness="
        + ",".join(sorted(f"{a}->{b}" for a, b in theory.contrariness.pairs))
    )
    return "T" + sha1("|".join(parts).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Separated counterfactual queries (C32)
#
# Each query type changes a different object and keeps the semantics of the
# engine that owns that object.  No composition and no equivalence is claimed.
# ---------------------------------------------------------------------------
def _query_result(
    kind: str,
    engine: str,
    question: str,
    before: Any,
    after: Any,
    assumptions: Sequence[str],
) -> Dict[str, Any]:
    return {
        "kind": kind,
        "engine": engine,
        "question": question,
        "before": before,
        "after": after,
        "changed": before != after,
        "assumptions": list(assumptions),
        "composition_claimed": False,
        "equivalence_claimed": False,
        "note": (
            "this query changes one object with its own semantics; it is not "
            "equivalent to, and is not composed with, the other counterfactual "
            "notions"
        ),
    }


def _acceptance_snapshot(
    theory: ArgumentationTheory,
    target: str,
    semantics: str,
    ordering: str,
    comparison: str,
) -> Dict[str, Any]:
    result = theory.acceptance(
        semantics, ordering=ordering, comparison=comparison
    )
    return {
        "skeptically_accepted": result.is_skeptically_accepted(target),
        "credulously_accepted": result.is_credulously_accepted(target),
        "no_extensions": result.no_extensions,
        "extensions": [
            sorted(argument.id for argument in extension)
            for extension in result.extensions
        ],
    }


def _theory_without(
    theory: ArgumentationTheory,
    premise: Optional[str] = None,
    rule_name: Optional[str] = None,
    replacement_rule: Optional[Rule] = None,
    rule_preferences: Optional[Iterable[Tuple[str, str]]] = None,
) -> ArgumentationTheory:
    kb = theory.knowledge_base
    axioms = set(kb.axioms)
    premises = set(kb.premises)
    if premise is not None:
        literal = Literal(premise)
        axioms.discard(literal)
        premises.discard(literal)
    descriptions = {
        key: value
        for key, value in kb.premise_descriptions.items()
        if Literal(key) in premises
    }
    rules = [rule for rule in theory.rules if rule.name != rule_name]
    if replacement_rule is not None:
        rules.append(replacement_rule)
    preferences = (
        PreferenceRelation(rule_preferences)
        if rule_preferences is not None
        else theory.rule_preferences
    )
    metadata = dict(theory.metadata)
    metadata["counterfactual_modification"] = {
        "removed_premise": premise,
        "removed_rule": rule_name,
        "replaced_rule": (
            replacement_rule.name if replacement_rule is not None else None
        ),
    }
    return ArgumentationTheory(
        KnowledgeBase(
            axioms=axioms,
            premises=premises,
            premise_descriptions=descriptions,
        ),
        rules,
        contrariness=theory.contrariness,
        rule_preferences=preferences,
        premise_preferences=theory.premise_preferences,
        metadata=metadata,
        description=theory.description,
    )


def counterfactual_argumentative_premise_removal(
    theory: ArgumentationTheory,
    premise: str,
    target: str,
    semantics: str = "preferred",
    ordering: str = "last_link",
    comparison: str = "elitist",
) -> Dict[str, Any]:
    """Ask whether ``target`` stays accepted if ``premise`` is removed."""
    modified = _theory_without(theory, premise=premise)
    before = _acceptance_snapshot(theory, target, semantics, ordering, comparison)
    after = _acceptance_snapshot(
        modified, target, semantics, ordering, comparison
    )
    return _query_result(
        "argumentative_premise_removal",
        "argumentative",
        f"Argumentatively, would {target!r} still be accepted if premise "
        f"{premise!r} were absent?",
        before,
        after,
        [
            "ASPIC+ theory with the premise removed from the knowledge base",
            "argument acceptance is not proof of causation",
            "premise removal is not a structural intervention",
        ],
    )


def counterfactual_argumentative_rule_modification(
    theory: ArgumentationTheory,
    rule_name: str,
    target: str,
    replacement_rule: Optional[Rule] = None,
    semantics: str = "preferred",
    ordering: str = "last_link",
    comparison: str = "elitist",
) -> Dict[str, Any]:
    """Ask whether ``target`` stays accepted if a rule is removed/replaced."""
    modified = _theory_without(
        theory, rule_name=rule_name, replacement_rule=replacement_rule
    )
    before = _acceptance_snapshot(theory, target, semantics, ordering, comparison)
    after = _acceptance_snapshot(
        modified, target, semantics, ordering, comparison
    )
    return _query_result(
        "argumentative_rule_modification",
        "argumentative",
        f"Would {target!r} still be accepted if rule {rule_name!r} were "
        "removed or replaced?",
        before,
        after,
        [
            "ASPIC+ theory with the rule removed (and optionally replaced)",
            "argument acceptance is not proof of causation",
            "rule modification is not a structural mechanism modification",
        ],
    )


def counterfactual_preference_modification(
    theory: ArgumentationTheory,
    new_rule_preferences: Iterable[Tuple[str, str]],
    target: str,
    semantics: str = "preferred",
    ordering: str = "last_link",
    comparison: str = "elitist",
) -> Dict[str, Any]:
    """Ask whether ``target`` stays accepted under new rule preferences."""
    modified = _theory_without(
        theory, rule_preferences=new_rule_preferences
    )
    before = _acceptance_snapshot(theory, target, semantics, ordering, comparison)
    after = _acceptance_snapshot(
        modified, target, semantics, ordering, comparison
    )
    return _query_result(
        "preference_modification",
        "argumentative",
        f"Would {target!r} still be accepted under the modified preference "
        "relation?",
        before,
        after,
        [
            "ASPIC+ theory with a modified rule preference relation",
            "preference modification changes defeat resolution, not mechanisms",
        ],
    )


def counterfactual_normative_policy_modification(
    jim: Any,
    context: Iterable[str],
    modified_jim: Optional[Any] = None,
    modified_context: Optional[Iterable[str]] = None,
) -> Dict[str, Any]:
    """Ask how JIMINY's obligations change under a modified policy/context."""
    base_context = tuple(context)
    new_context = (
        tuple(modified_context)
        if modified_context is not None
        else base_context
    )
    other = modified_jim if modified_jim is not None else jim
    E0, P0, O0 = jim.compute_jiminy(base_context)
    E1, P1, O1 = other.compute_jiminy(new_context)
    before = {
        "institutional": sorted(E0),
        "permissions": sorted(P0),
        "obligations": sorted(O0),
    }
    after = {
        "institutional": sorted(E1),
        "permissions": sorted(P1),
        "obligations": sorted(O1),
    }
    return _query_result(
        "normative_policy_modification",
        "normative",
        "How do JIMINY's institutional facts, permissions and obligations "
        "change under the modified policy/context?",
        before,
        after,
        [
            "JIMINY two-phase greedy authority semantics",
            "normative policy modification is not a structural intervention",
            "no deontic-logic semantics is claimed",
        ],
    )


def counterfactual_structural_intervention(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    interventions: Mapping[str, Any],
    query: str,
) -> Dict[str, Any]:
    """Structural counterfactual by the do-operator (mechanism held fixed)."""
    before = model.evaluate(exogenous=exogenous)[query]
    after = model.evaluate(
        exogenous=exogenous, interventions=interventions
    )[query]
    return _query_result(
        "structural_intervention",
        "structural",
        f"Structurally, what would {query!r} be under "
        f"do({dict(interventions)!r})?",
        before,
        after,
        [
            "finite deterministic acyclic structural causal model",
            "do-operator holds the other mechanisms fixed",
            "this is not argumentative premise removal",
        ],
    )


def counterfactual_structural_mechanism_modification(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    perturbation: Perturbation,
    query: str,
) -> Dict[str, Any]:
    """Structural counterfactual that changes a structural equation."""
    before = model.evaluate(exogenous=exogenous)[query]
    perturbed = apply_perturbation(model, perturbation, exogenous)
    after = perturbed.evaluate(exogenous=exogenous)[query]
    result = _query_result(
        "structural_mechanism_modification",
        "structural",
        f"Structurally, what would {query!r} be if the structural mechanism "
        f"were modified ({perturbation.as_dict()!r})?",
        before,
        after,
        [
            "finite deterministic acyclic structural causal model",
            "the perturbation changes a structural equation, not an argument",
            "this is not a preference or policy modification",
        ],
    )
    result["perturbation"] = perturbation.as_dict()
    return result


def counterfactual_exogenous_context_modification(
    model: CausalModel,
    old_exogenous: Mapping[str, Any],
    new_exogenous: Mapping[str, Any],
    query: str,
) -> Dict[str, Any]:
    """Structural counterfactual that changes the exogenous context."""
    before = model.evaluate(exogenous=old_exogenous)[query]
    after = model.evaluate(exogenous=new_exogenous)[query]
    return _query_result(
        "exogenous_context_modification",
        "structural",
        f"What would {query!r} be in a different exogenous context?",
        before,
        after,
        [
            "finite deterministic acyclic structural causal model",
            "only the exogenous context changes; mechanisms are fixed",
        ],
    )


def run_counterfactual_query(kind: str, **kwargs: Any) -> Dict[str, Any]:
    """Dispatch a separated counterfactual query by kind.

    The supported kinds are listed in :data:`COUNTERFACTUAL_KINDS`.  Each is
    answered by its own engine; no cross-paradigm composition or equivalence is
    claimed.
    """
    if kind == "argumentative_premise_removal":
        return counterfactual_argumentative_premise_removal(
            kwargs["theory"],
            kwargs["premise"],
            kwargs["target"],
            semantics=kwargs.get("semantics", "preferred"),
            ordering=kwargs.get("ordering", "last_link"),
            comparison=kwargs.get("comparison", "elitist"),
        )
    if kind == "argumentative_rule_modification":
        return counterfactual_argumentative_rule_modification(
            kwargs["theory"],
            kwargs["rule_name"],
            kwargs["target"],
            replacement_rule=kwargs.get("replacement_rule"),
            semantics=kwargs.get("semantics", "preferred"),
            ordering=kwargs.get("ordering", "last_link"),
            comparison=kwargs.get("comparison", "elitist"),
        )
    if kind == "preference_modification":
        return counterfactual_preference_modification(
            kwargs["theory"],
            kwargs["new_rule_preferences"],
            kwargs["target"],
            semantics=kwargs.get("semantics", "preferred"),
            ordering=kwargs.get("ordering", "last_link"),
            comparison=kwargs.get("comparison", "elitist"),
        )
    if kind == "normative_policy_modification":
        return counterfactual_normative_policy_modification(
            kwargs["jim"],
            kwargs["context"],
            modified_jim=kwargs.get("modified_jim"),
            modified_context=kwargs.get("modified_context"),
        )
    if kind == "structural_intervention":
        return counterfactual_structural_intervention(
            kwargs["model"],
            kwargs["exogenous"],
            kwargs["interventions"],
            kwargs["query"],
        )
    if kind == "structural_mechanism_modification":
        return counterfactual_structural_mechanism_modification(
            kwargs["model"],
            kwargs["exogenous"],
            kwargs["perturbation"],
            kwargs["query"],
        )
    if kind == "exogenous_context_modification":
        return counterfactual_exogenous_context_modification(
            kwargs["model"],
            kwargs["old_exogenous"],
            kwargs["new_exogenous"],
            kwargs["query"],
        )
    raise ValueError(
        f"unknown counterfactual kind {kind!r}; expected one of "
        f"{COUNTERFACTUAL_KINDS}"
    )
