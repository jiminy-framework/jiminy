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

from ..aspic.language import Contrariness, DefeasibleRule, KnowledgeBase, Literal, Rule
from ..aspic.preferences import PreferenceRelation
from ..aspic.theory import ArgumentationTheory

from .causes import actual_causes, causal_responsibility
from .model import CausalModel


def _sanitize(value: Any) -> str:
    text = str(value)
    return "".join(
        ch if ch.isalnum() or ch in "_-:" else "_" for ch in text
    )


def causal_literal(kind: str, variable: str, value: Any, context: str = "") -> str:
    """Build a distinct literal for a causal claim."""
    base = f"causal:{kind}:{variable}={_sanitize(value)}"
    if context:
        base += f"@{_sanitize(context)}"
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
            f"{model_hash}|observed|{variable}|{world[variable]}".encode("utf-8")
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
                context="do_" + "_".join(f"{k}={v}" for k, v in sorted(interventions.items())),
            )
            claim_id = "C" + sha1(
                f"{model_hash}|intervention|{variable}|{intervened[variable]}|"
                f"{sorted(interventions.items())}".encode("utf-8")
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
                context="obs_" + "_".join(f"{k}={v}" for k, v in sorted(observations.items())),
            )
            claim_id = "C" + sha1(
                f"{model_hash}|counterfactual|{variable}|{value!r}|"
                f"{sorted(observations.items())}|{sorted((interventions or {}).items())}".encode(
                    "utf-8"
                )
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
            label = ",".join(
                f"{v}={val}" for v, val in zip(cause.variables, cause.values)
            )
            literal = causal_literal(
                "cause", include_causes_for, label, context=str(outcome_value)
            )
            claim_id = "C" + sha1(
                f"{model_hash}|cause|{include_causes_for}|{label}|{outcome_value}".encode(
                    "utf-8"
                )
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
    used_names = {r.name for r in first.rules} | {r.name for r in second.rules}
    object_literals = {
        str(x)
        for x in first.knowledge_base.all() | second.knowledge_base.all()
    }
    for theory in (first, second):
        for rule in theory.rules:
            object_literals.update(str(a) for a in rule.antecedents)
            object_literals.add(str(rule.consequent))

    renamed: Dict[str, str] = {}
    rules = list(first.rules)
    for rule in second.rules:
        name = rule.name
        suffix = 1
        while name in used_names or name in object_literals:
            name = f"{rule.name}_{suffix}"
            suffix += 1
        used_names.add(name)
        renamed[rule.name] = name
        rules.append(
            Rule(
                name=name,
                antecedents=rule.antecedents,
                consequent=rule.consequent,
                kind=rule.kind,
                description=rule.description,
            )
        )
    contrariness_pairs = set(first.contrariness.pairs) | set(
        second.contrariness.pairs
    )
    # Rule preferences refer to rule names; remap the renamed second rules.
    second_preferences = {
        (renamed.get(a, a), renamed.get(b, b))
        for a, b in second.rule_preferences.pairs
    }
    preferences = set(first.rule_preferences.pairs) | second_preferences
    premise_preferences = set(first.premise_preferences.pairs) | set(
        second.premise_preferences.pairs
    )
    return ArgumentationTheory(
        KnowledgeBase(
            axioms=first.knowledge_base.axioms | second.knowledge_base.axioms,
            premises=first.knowledge_base.premises
            | second.knowledge_base.premises,
        ),
        rules,
        contrariness=Contrariness(contrariness_pairs),
        rule_preferences=PreferenceRelation(preferences),
        premise_preferences=PreferenceRelation(premise_preferences),
        metadata={"source": "merged", "merged_from": [first.description, second.description]},
        description=description,
    )
