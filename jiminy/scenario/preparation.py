## @file preparation.py
## @brief Versioned-scenario preparation shared by the CLI and the TUI.

"""Preparation of versioned scenarios for decision and ASPIC+ analysis.

The CLI and the TUI must use exactly the same preparation pipeline; keeping it
here prevents the reasoning logic from being duplicated in the interface
layer.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from ..aspic.integration import from_jiminy
from ..causal.aspic_bridge import (
    claims_from_model,
    claims_to_aspic_theory,
    merge_theories,
)
from ..decision import DecisionEngine
from ..engine import Jiminy


def _jiminy(scenario: Any) -> Jiminy:
    return Jiminy(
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


def prepare_scenario(scenario: Any) -> SimpleNamespace:
    """Prepare a versioned scenario exactly as the consolidated CLI does."""
    jim = _jiminy(scenario)
    world = scenario.model.evaluate(exogenous=dict(scenario.exogenous))
    context_facts = [f"{name}={world[name]}" for name in sorted(world)]
    engine = DecisionEngine(
        jim,
        scenario.model,
        dict(scenario.exogenous),
        stakeholder_authority=dict(scenario.stakeholder_authority),
        risk=dict(scenario.risk),
    )
    decision = engine.decide(
        list(scenario.candidate_actions),
        policy=scenario.policy,
        baseline_outcome=world[scenario.outcome_variable],
        outcome_variable=scenario.outcome_variable,
    )
    selected_interventions = (
        dict(decision.selected.interventions)
        if decision.selected is not None
        else {}
    )
    causal_claims = claims_from_model(
        scenario.model,
        scenario.exogenous,
        variables=[scenario.outcome_variable],
        interventions=selected_interventions,
        observations=dict(world),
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
    arguments = merged_theory.build_arguments()
    attacks = merged_theory.attacks(arguments)
    defeats = merged_theory.defeats(arguments, attacks=attacks)
    acceptance = merged_theory.acceptance(
        "grounded",
        arguments=arguments,
        defeats=defeats,
        backend="reference",
    )
    return SimpleNamespace(
        scenario=scenario,
        jim=jim,
        world=world,
        context_facts=context_facts,
        decision=decision,
        selected_interventions=selected_interventions,
        merged_theory=merged_theory,
        arguments=arguments,
        attacks=attacks,
        defeats=defeats,
        acceptance=acceptance,
        causal_claims=causal_claims,
    )
