## @file aspic_bridge.py
## @brief Bridge from causal query results to ASPIC+ structured arguments.

"""Bridge from causal results to ASPIC+ theories.

Causal claims are encoded as distinct literals (``causal:...``) supported by
defeasible rules whose antecedent is an evidence axiom.  Competing claims about
the same variable/value are made contrary so that ASPIC+ can reason about
them.  The bridge preserves the distinction between logical/normative rules and
causal mechanisms: a causal claim is an *argumentative* conclusion, not a
causal mechanism, and argument acceptance is not proof of causation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha1
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple
from urllib.parse import quote

from ..aspic.language import Contrariness, DefeasibleRule, KnowledgeBase, Literal, Rule
from ..aspic.preferences import PreferenceRelation
from ..aspic.theory import ArgumentationTheory

from .causes import actual_causes, causal_responsibility
from .model import CausalModel


def _encode_name(name: str) -> str:
    """Encode a name so that distinct names yield distinct tokens.

    Already-safe identifiers are left unchanged for readability and backwards
    compatibility (``F`` stays ``F``).  Any other name is percent-encoded,
    which is reversible and therefore collision-free.
    """
    if name and all(ch.isalnum() or ch in "_-" for ch in name):
        return name
    # ``~`` cannot start a safe name, so this branch cannot collide with one.
    return "~" + quote(name, safe="")


def _encode_value(value: Any) -> str:
    """Encode a causal value injectively.

    Bare integers keep their historical encoding (``1`` -> ``1``).  Every other
    type is tagged with its type name and its percent-encoded ``repr`` so that
    distinct values, including values that a lossy sanitiser would collapse
    (for example ``"a b"`` and ``"a_b"``, or ``1`` and ``"1"``), cannot produce
    identical identifiers (H02).
    """
    if type(value) is int:
        return str(value)
    type_name = f"{type(value).__module__}.{type(value).__qualname__}"
    return type_name + "_" + quote(repr(value), safe="")


def _canonical_value(value: Any) -> str:
    """Produce a stable, order-independent textual canonical form."""
    if isinstance(value, Mapping):
        items = sorted(value.items(), key=lambda item: repr(item[0]))
        return type(value).__name__ + "{" + ",".join(
            f"{_canonical_value(key)}:{_canonical_value(item)}"
            for key, item in items
        ) + "}"
    if isinstance(value, tuple):
        return "tuple(" + ",".join(
            _canonical_value(item) for item in value
        ) + ")"
    if isinstance(value, list):
        return "list[" + ",".join(
            _canonical_value(item) for item in value
        ) + "]"
    return repr(value)


def _context_token(prefix: str, mapping: Mapping[str, Any]) -> str:
    """Build an injective context token from a (possibly nested) mapping."""
    return prefix + ":" + quote(_canonical_value(mapping), safe="")


def causal_literal(kind: str, variable: str, value: Any, context: str = "") -> str:
    """Build a distinct literal for a causal claim.

    The encoding is injective: distinct kinds, variables, values (including
    values of different Python types) and contexts cannot collide.  See
    :func:`_encode_value` and :func:`_context_token`.
    """
    base = (
        f"causal:{_encode_name(kind)}:{_encode_name(variable)}="
        f"{_encode_value(value)}"
    )
    if context:
        base += f"@{quote(context, safe='')}"
    return base


@dataclass(frozen=True)
class CausalClaim:
    claim_id: str
    kind: str
    literal: str
    model_hash: str
    variable: str
    value: Any
    evidence: Mapping[str, Any] = field(default_factory=dict)
    intervention: Optional[Mapping[str, Any]] = None
    observations: Optional[Mapping[str, Any]] = None
    exogenous: Optional[Mapping[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "claim_id": self.claim_id,
            "kind": self.kind,
            "literal": self.literal,
            "model_hash": self.model_hash,
            "variable": self.variable,
            "value": self.value,
            "evidence": dict(self.evidence),
            "intervention": dict(self.intervention or {}),
            "observations": dict(self.observations or {}),
            "exogenous": dict(self.exogenous or {}),
        }


def claims_from_model(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    variables: Optional[Sequence[str]] = None,
    interventions: Optional[Mapping[str, Any]] = None,
    observations: Optional[Mapping[str, Any]] = None,
    include_causes_for: Optional[str] = None,
    max_worlds: int = 200_000,
) -> List[CausalClaim]:
    """Create causal claims from observed, interventional and causal results."""
    world = model.evaluate(exogenous=exogenous)
    if variables is None:
        variables = sorted(model.variables)
    claims: List[CausalClaim] = []
    model_hash = model.hash()

    for variable in variables:
        literal = causal_literal("observed", variable, world[variable])
        claim_id = "C" + sha1(
            f"{model_hash}|observed|{variable}|"
            f"{_encode_value(world[variable])}".encode("utf-8")
        ).hexdigest()[:12]
        claims.append(
            CausalClaim(
                claim_id=claim_id,
                kind="observed",
                literal=literal,
                model_hash=model_hash,
                variable=variable,
                value=world[variable],
                evidence={"world": dict(world)},
                exogenous=dict(exogenous),
            )
        )

    if interventions is not None:
        intervened = model.evaluate(exogenous=exogenous, interventions=interventions)
        for variable in variables:
            literal = causal_literal(
                "intervention",
                variable,
                intervened[variable],
                context=_context_token("do", interventions),
            )
            claim_id = "C" + sha1(
                f"{model_hash}|intervention|{variable}|"
                f"{_encode_value(intervened[variable])}|"
                f"{_context_token('do', interventions)}".encode("utf-8")
            ).hexdigest()[:12]
            claims.append(
                CausalClaim(
                    claim_id=claim_id,
                    kind="intervention",
                    literal=literal,
                    model_hash=model_hash,
                    variable=variable,
                    value=intervened[variable],
                    evidence={"world": dict(intervened)},
                    intervention=dict(interventions),
                    exogenous=dict(exogenous),
                )
            )

    if observations is not None:
        result = model.counterfactual(
            observations=observations,
            interventions=interventions or {},
            query=None,
            limit=max_worlds,
        )
        for variable in variables:
            distinct_values = sorted(
                {world[variable] for world in result["worlds"]}, key=repr
            )
            value = (
                distinct_values[0]
                if len(distinct_values) == 1
                else tuple(distinct_values)
            )
            literal = causal_literal(
                "counterfactual",
                variable,
                value,
                context=_context_token(
                    "cf",
                    {
                        "observations": observations,
                        "interventions": interventions or {},
                    },
                ),
            )
            claim_id = "C" + sha1(
                f"{model_hash}|counterfactual|{variable}|"
                f"{_canonical_value(value)}|"
                f"{_canonical_value(observations)}|"
                f"{_canonical_value(interventions or {})}".encode("utf-8")
            ).hexdigest()[:12]
            claims.append(
                CausalClaim(
                    claim_id=claim_id,
                    kind="counterfactual",
                    literal=literal,
                    model_hash=model_hash,
                        variable=variable,
                        value=value,
                        evidence={
                            "observations": dict(observations),
                        "worlds": result["worlds"],
                    },
                    intervention=dict(interventions or {}),
                    observations=dict(observations),
                    exogenous=dict(exogenous),
                )
            )

    if include_causes_for is not None:
        outcome_value = world[include_causes_for]
        search = actual_causes(
            model,
            exogenous,
            include_causes_for,
            outcome_value,
            max_worlds=max_worlds,
        )
        for cause in search.causes:
            label = _canonical_value(
                list(zip(cause.variables, cause.values))
            )
            literal = causal_literal(
                "cause",
                include_causes_for,
                label,
                context=_encode_value(outcome_value),
            )
            claim_id = "C" + sha1(
                f"{model_hash}|cause|{include_causes_for}|{label}|"
                f"{_encode_value(outcome_value)}".encode("utf-8")
            ).hexdigest()[:12]
            claims.append(
                CausalClaim(
                    claim_id=claim_id,
                    kind="cause",
                    literal=literal,
                    model_hash=model_hash,
                    variable=include_causes_for,
                    value=label,
                    evidence={
                        "cause": cause.as_dict(),
                        "responsibility": {
                            variable: causal_responsibility(
                                model,
                                exogenous,
                                include_causes_for,
                                outcome_value,
                                variable,
                                causes=search.causes,
                            )
                            for variable in sorted(model.variables)
                        },
                    },
                    exogenous=dict(exogenous),
                )
            )

    return claims


def _claim_context_key(claim: CausalClaim) -> Tuple[Any, ...]:
    """Identify the hypothetical context in which a claim is evaluated.

    Claims about the same variable in *different* contexts (for example
    alternative interventions) are distinct hypotheticals and must not be made
    contrary.  Only claims in the same context with different values compete.
    """
    def frozen(mapping: Optional[Mapping[str, Any]]) -> Tuple[Tuple[str, str], ...]:
        return tuple(
            sorted((str(k), repr(v)) for k, v in (mapping or {}).items())
        )

    if claim.kind == "observed":
        return ("observed", frozen(claim.exogenous))
    if claim.kind == "intervention":
        return ("intervention", frozen(claim.intervention))
    if claim.kind == "counterfactual":
        return (
            "counterfactual",
            frozen(claim.observations),
            frozen(claim.intervention),
        )
    return (claim.kind,)


def claims_to_aspic_theory(
    claims: Sequence[CausalClaim],
    extra_contrariness: Optional[Iterable[Tuple[str, str]]] = None,
    rule_preferences: Optional[Iterable[Tuple[str, str]]] = None,
    metadata: Optional[Mapping[str, Any]] = None,
) -> ArgumentationTheory:
    """Encode causal claims as an ASPIC+ theory.

    Each claim becomes an evidence axiom and a defeasible rule
    ``evidence_i => causal_claim_i``.  Claims about the same variable with
    different values are made contrary (symmetric).  This makes causal claims
    arguable without reinterpreting inference rules as causal mechanisms.
    """
    axioms = set()
    rules: List[Rule] = []
    contrariness_pairs: List[Tuple[str, str]] = []
    by_context: Dict[Tuple[Any, ...], List[CausalClaim]] = {}

    for index, claim in enumerate(claims):
        evidence_literal = f"causal_evidence:{claim.claim_id}"
        axioms.add(evidence_literal)
        rules.append(
            DefeasibleRule(
                f"causal_rule_{index}",
                [evidence_literal],
                claim.literal,
                description=(
                    f"{claim.kind} causal claim for {claim.variable} "
                    f"from model {claim.model_hash}"
                ),
            )
        )
        # Cause claims are complementary (several causes can coexist), so they
        # are not made contrary.  Observed/intervention/counterfactual claims
        # with different values for the same variable *in the same hypothetical
        # context* are competing claims.  Claims in different contexts (for
        # example alternative interventions) are distinct hypotheticals and
        # may all hold.
        if claim.kind != "cause":
            by_context.setdefault(
                (claim.variable, _claim_context_key(claim)), []
            ).append(claim)

    for context_claims in by_context.values():
        for i, first in enumerate(context_claims):
            for second in context_claims[i + 1 :]:
                if repr(first.value) != repr(second.value):
                    contrariness_pairs.append((first.literal, second.literal))
                    contrariness_pairs.append((second.literal, first.literal))

    if extra_contrariness:
        contrariness_pairs.extend(extra_contrariness)

    return ArgumentationTheory(
        KnowledgeBase(axioms=axioms),
        rules,
        contrariness=Contrariness(contrariness_pairs),
        rule_preferences=PreferenceRelation(rule_preferences or ()),
        metadata={
            "source": "causal",
            "claims": [claim.to_dict() for claim in claims],
            **(dict(metadata or {})),
        },
        description="ASPIC+ encoding of causal query results",
    )


def merge_theories(
    first: ArgumentationTheory,
    second: ArgumentationTheory,
    description: str = "merged theory",
) -> ArgumentationTheory:
    """Merge two ASPIC+ theories without renaming existing rules.

    Rule names are made unique by suffixing collisions.  Contrariness and
    preferences are unioned.  This is an engineering merge; no equivalence is
    claimed.
    """
    first_kb = first.knowledge_base
    second_kb = second.knowledge_base
    object_literals = {
        str(x) for x in first_kb.all() | second_kb.all()
    }
    for theory in (first, second):
        for rule in theory.rules:
            object_literals.update(str(a) for a in rule.antecedents)
            object_literals.add(str(rule.consequent))

    # Rule names must be unique and must not collide with any object literal in
    # the merged theory.  Rename only rules that actually collide (including a
    # first-theory rule that collides with a second-theory literal), and remap
    # every contrariness/preference reference to a renamed rule.
    used_names = set(object_literals)
    renamed_first: Dict[str, str] = {}
    renamed_second: Dict[str, str] = {}
    rules: List[Rule] = []

    def rename(rule: Rule, mapping: Dict[str, str]) -> None:
        name = rule.name
        suffix = 1
        while name in used_names:
            name = f"{rule.name}_{suffix}"
            suffix += 1
        used_names.add(name)
        if name != rule.name:
            mapping[rule.name] = name
        rules.append(
            Rule(
                name=name,
                antecedents=rule.antecedents,
                consequent=rule.consequent,
                kind=rule.kind,
                description=rule.description,
            )
        )

    for rule in first.rules:
        rename(rule, renamed_first)
    for rule in second.rules:
        rename(rule, renamed_second)

    def remap(
        pair: Tuple[str, str], mapping: Dict[str, str]
    ) -> Tuple[str, str]:
        return (mapping.get(pair[0], pair[0]), mapping.get(pair[1], pair[1]))

    contrariness_pairs = {
        remap(pair, renamed_first) for pair in first.contrariness.pairs
    } | {
        remap(pair, renamed_second) for pair in second.contrariness.pairs
    }
    preferences = {
        remap(pair, renamed_first)
        for pair in first.rule_preferences.pairs
    } | {
        remap(pair, renamed_second)
        for pair in second.rule_preferences.pairs
    }
    premise_preferences = set(first.premise_preferences.pairs) | set(
        second.premise_preferences.pairs
    )

    axioms = first_kb.axioms | second_kb.axioms
    # A literal that is an axiom in one theory and an ordinary premise in the
    # other cannot be both in the merged knowledge base (KnowledgeBase requires
    # disjointness).  An axiom is stronger (non-attackable), so the axiom wins
    # and the literal is removed from the merged premise set (H03).
    conflicts = sorted(
        str(literal)
        for literal in (first_kb.axioms & second_kb.premises)
        | (second_kb.axioms & first_kb.premises)
    )
    premises = (first_kb.premises | second_kb.premises) - axioms
    descriptions = dict(first_kb.premise_descriptions)
    for key, value in second_kb.premise_descriptions.items():
        descriptions.setdefault(key, value)
    descriptions = {
        key: value
        for key, value in descriptions.items()
        if Literal(key) in premises
    }
    metadata: Dict[str, Any] = {
        "source": "merged",
        "merged_from": [first.description, second.description],
        "first_metadata": dict(first.metadata),
        "second_metadata": dict(second.metadata),
        "rule_renames": {
            "first": dict(renamed_first),
            "second": dict(renamed_second),
        },
        "axiom_premise_conflicts": conflicts,
    }
    if conflicts:
        metadata["axiom_premise_resolution"] = "axiom_wins"
    return ArgumentationTheory(
        KnowledgeBase(
            axioms=axioms,
            premises=premises,
            premise_descriptions=descriptions,
        ),
        rules,
        contrariness=Contrariness(contrariness_pairs),
        rule_preferences=PreferenceRelation(preferences),
        premise_preferences=PreferenceRelation(premise_preferences),
        metadata=metadata,
        description=description,
    )
