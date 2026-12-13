## @file end_to_end.py
## @brief End-to-end scenario harness exercising all three reasoning paradigms.

"""End-to-end scenario harness.

A scenario bundles a causal model, an exogenous context, JIMINY norms, a
contrariness relation, stakeholder authority, candidate actions and an outcome
variable.  Running it exercises:

- causal prediction (`do`-interventions);
- normative evaluation (JIMINY semantics);
- the optional decision engine (criteria, Pareto frontier, abstention);
- causal analysis (Halpern–Pearl responsibility);
- counterfactual analysis;
- a structured explanation;
- accountability provenance and replay.

Simulated outcomes are labelled ``simulated``; they are not real-world
experimental results.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Sequence

from .aspic.integration import from_jiminy
from .causal.aspic_bridge import (
    claims_from_model,
    claims_to_aspic_theory,
    merge_theories,
)
from .causal.causes import causal_explanation, responsibility_report
from .causal.coordination import (
    counterfactual_structural_intervention,
    theory_hash,
)
from .causal.model import CausalModel
from .causal.normative import AuditTrail
from .causal.verification import verify_causal_explanation
from .decision import CandidateAction, DecisionEngine
from .engine import Jiminy
from .norms import Norm


@dataclass(frozen=True)
class Scenario:
    """A reproducible end-to-end scenario."""

    scenario_id: str
    description: str
    model: CausalModel
    exogenous: Mapping[str, Any]
    norms: Sequence[Norm]
    contrariness: Mapping[str, Any]
    base_priorities: Mapping[str, float]
    candidate_actions: Sequence[CandidateAction]
    outcome_variable: str
    risk: Mapping[str, float] = field(default_factory=dict)
    stakeholder_authority: Mapping[str, float] = field(default_factory=dict)
    policy: str = "pareto_unique"


def run_scenario(scenario: Scenario) -> Dict[str, Any]:
    """Run a scenario through the full pipeline and return a structured record."""
    jim = Jiminy(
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
    engine = DecisionEngine(
        jim,
        scenario.model,
        scenario.exogenous,
        stakeholder_authority=scenario.stakeholder_authority,
        risk=scenario.risk,
    )
    baseline_world = scenario.model.evaluate(exogenous=scenario.exogenous)
    decision = engine.decide(
        list(scenario.candidate_actions),
        policy=scenario.policy,
        baseline_outcome=baseline_world[scenario.outcome_variable],
        outcome_variable=scenario.outcome_variable,
    )

    predicted: Dict[str, Dict[str, Any]] = {
        candidate.action_id: scenario.model.evaluate(
            exogenous=scenario.exogenous,
            interventions=candidate.interventions,
        )
        for candidate in scenario.candidate_actions
    }

    actual = scenario.model.evaluate(exogenous=scenario.exogenous)
    outcome_value = actual[scenario.outcome_variable]
    causal = responsibility_report(
        scenario.model,
        scenario.exogenous,
        scenario.outcome_variable,
        outcome_value,
    )

    counterfactuals: Dict[str, Any] = {}
    for candidate in scenario.candidate_actions:
        result = scenario.model.counterfactual(
            observations=dict(actual),
            interventions=candidate.interventions,
            query=scenario.outcome_variable,
        )
        counterfactuals[candidate.action_id] = {
            "values": list(result["values"]),
            "unique": result["unique"],
        }

    # --- ASPIC+ argumentative analysis -----------------------------------
    # Norms become an argumentation theory; causal claims become defeasible
    # conclusions with evidence axioms.  Argument acceptance is *not* proof of
    # causation; the two layers are kept separate.
    selected_interventions = (
        dict(decision.selected.interventions)
        if decision.selected is not None
        else {}
    )
    context_facts = [
        f"{variable}={actual[variable]}"
        for variable in sorted(scenario.model.variables)
    ]
    causal_claims = claims_from_model(
        scenario.model,
        scenario.exogenous,
        variables=[scenario.outcome_variable],
        interventions=selected_interventions,
        observations=dict(actual),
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
    aspic_arguments = merged_theory.build_arguments()
    aspic_attacks = merged_theory.attacks(aspic_arguments)
    aspic_defeats = merged_theory.defeats(
        aspic_arguments, attacks=aspic_attacks
    )
    # The merged theory is deliberately evaluated under grounded semantics:
    # it is tractable for the combined theory, whereas preferred enumeration is
    # exponential.  Preferred/credulous/skeptical acceptance for the individual
    # (small) normative and causal theories is exercised in the dedicated tests.
    aspic_acceptance = merged_theory.acceptance(
        "grounded",
        arguments=aspic_arguments,
        defeats=aspic_defeats,
        backend="reference",
    )
    aspic_record = {
        "theory_hash": theory_hash(merged_theory),
        "arguments": [
            {
                "id": argument.id,
                "conclusion": str(argument.conclusion),
                "premises": sorted(str(p) for p in argument.premises),
                "ordinary_premises": sorted(
                    str(p) for p in argument.ordinary_premises
                ),
                "defeasible_rules": sorted(argument.defeasible_rules),
            }
            for argument in aspic_arguments
        ],
        "attacks": [
            {
                "id": attack.id,
                "attacker": attack.attacker.id,
                "target": attack.target.id,
                "kind": attack.kind,
                "element": attack.element,
                "preference_independent": attack.preference_independent,
            }
            for attack in aspic_attacks
        ],
        "defeats": [
            {
                "id": defeat.id,
                "attacker": defeat.attacker.id,
                "target": defeat.target.id,
                "kind": defeat.kind,
                "reason": defeat.reason,
                "preference": defeat.preference,
            }
            for defeat in aspic_defeats
        ],
        "acceptance": {
            "semantics": "grounded",
            "no_extensions": aspic_acceptance.no_extensions,
            "skeptical_conclusions": sorted(
                str(c) for c in aspic_acceptance.skeptical_conclusions
            ),
            "credulous_conclusions": sorted(
                str(c) for c in aspic_acceptance.credulous_conclusions
            ),
            "extensions": [
                sorted(argument.id for argument in extension)
                for extension in aspic_acceptance.extensions
            ],
        },
        "causal_claims": [claim.to_dict() for claim in causal_claims],
        "note": (
            "argument acceptance is not proof of causation; causal claims are "
            "encoded as defeasible conclusions with evidence axioms, and the "
            "causal and normative layers remain distinct"
        ),
    }

    # --- Independent causal explanation verification ----------------------
    explanation_record = causal_explanation(
        scenario.model,
        scenario.exogenous,
        scenario.outcome_variable,
        outcome_value,
    )
    explanation_verification = verify_causal_explanation(
        scenario.model, explanation_record
    )

    # --- Separated structural counterfactual query (C32) ------------------
    separated_counterfactual = counterfactual_structural_intervention(
        scenario.model,
        scenario.exogenous,
        selected_interventions,
        scenario.outcome_variable,
    )

    explanation = {
        "kind": "contrastive",
        "reason": decision.reason,
        "selected": decision.selected.action_id if decision.selected else None,
        "criteria": [
            {"action_id": candidate.action_id, "criteria": criteria.to_dict()}
            for candidate, _, criteria in decision.ranked
        ],
        "pareto_frontier": list(decision.pareto_frontier),
        "unresolved": list(decision.unresolved),
        "assumptions": [
            "finite deterministic acyclic causal model",
            "JIMINY normative semantics, not a deontic logic",
            "predicted outcomes are model-relative; simulated outcomes are labelled simulated",
        ],
    }

    trail = AuditTrail()
    accountability_record = None
    verification: Dict[str, Any] = {
        "records": 0,
        "all_verified": True,
        "results": [],
    }
    if decision.selected_result is not None:
        accountability_record = trail.append_result(
            decision.selected_result,
            decision_id=f"{scenario.scenario_id}:decision",
            event_id=f"{scenario.scenario_id}:event",
            agent_id=f"{scenario.scenario_id}:agent",
            model_version=scenario.model.hash(),
        )
        verification = trail.replay(
            jim, scenario.model, dict(scenario.exogenous)
        )

    simulated_outcome = (
        predicted[decision.selected.action_id]
        if decision.selected is not None
        else actual
    )

    return {
        "scenario_id": scenario.scenario_id,
        "description": scenario.description,
        "simulated": True,
        "observations": dict(scenario.exogenous),
        "causal_model_hash": scenario.model.hash(),
        "causal_graph": [list(edge) for edge in scenario.model.graph()],
        "candidate_actions": [
            {"action_id": candidate.action_id, "interventions": dict(candidate.interventions)}
            for candidate in scenario.candidate_actions
        ],
        "predicted_consequences": predicted,
        "decision": decision.to_dict(),
        "simulated_observed_outcome": simulated_outcome,
        "causal_analysis": causal,
        "counterfactual_analysis": counterfactuals,
        "explanation": explanation,
        "verification": verification,
        "accountability_record": accountability_record,
        "aspic": aspic_record,
        "causal_explanation": explanation_record,
        "causal_explanation_verification": explanation_verification,
        "separated_counterfactual": separated_counterfactual,
        "engine_contributions": {
            "causal": (
                "predicts the consequences of each candidate intervention with "
                "the do-operator and computes actual causes and responsibility"
            ),
            "normative": (
                "selects obligations under stakeholder authority with the "
                "JIMINY procedure; causal prediction alone cannot decide which "
                "action is normatively required"
            ),
            "argumentative": (
                "exposes the support/attack/defeat structure and grounded "
                "acceptance of norms and causal claims; neither the SCM nor the "
                "greedy normative procedure provides this"
            ),
            "non_substitutability": (
                "each engine answers a different question; argument acceptance "
                "is not proof of causation and causal prediction is not a "
                "normative decision"
            ),
        },
    }
