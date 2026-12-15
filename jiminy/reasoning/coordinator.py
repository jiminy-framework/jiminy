## @file coordinator.py
## @brief Prospective (fast) and retrospective (deep) reasoning coordinator.

"""Reasoning coordinator (Phase VI-B §7).

Prospective reasoning answers *what should be done now*; retrospective analysis
answers *why something happened*.  They are separate, budgeted and replayable.

The fast path performs context validation, normative reasoning, causal
prediction, candidate interventions, risk evaluation, decision selection and a
minimal decision explanation.  The deep path performs actual-cause analysis,
alternative counterfactuals, causal responsibility, blame under an explicit
prior, explanation enrichment, certificate generation, completeness assessment,
accountability and replay.

Expensive stages are independently requestable.  Actual-cause analysis is not
required before every decision.  Retrospective results remain associated with
the exact decision context they analyse.

Incomplete searches are never presented as complete.  An interrupted search
cannot support skeptical-acceptance, minimality or completeness claims.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from ..causal.causes import actual_causes, responsibility_report
from ..causal.certificates import (
    build_cause_certificate,
    verify_cause_certificate,
)
from ..causal.model import CausalLimit, CausalModelError
from ..causal.normative import (
    ActionResult,
    AuditTrail,
    decision_provenance,
    evaluate_action,
    replay_decision,
)
from ..causal.observation import (
    ObservationQuality,
    ObservationSet,
    PossibleWorldResult,
    PossibleWorldStatus,
    conservative_outcome,
    evaluate_possible_worlds,
    observation_set_from_mapping,
    validate_observations,
)
from ..decision import (
    CandidateAction,
    Decision,
    DecisionCriteria,
    DecisionEngine,
    build_candidate_evaluation,
)
from ..decision.evaluation import ARGUMENT_REJECTED
from ..engine import Jiminy
from ..explanation import (
    assess_completeness,
    build_causal_explanation,
    build_decision_explanation,
    verify_explanation_record,
)
from .argumentation import (
    ArgumentationMode,
    build_argumentation_record,
    context_facts_for_argumentation,
    normalize_mode,
)
from .budgets import BudgetExceeded, ReasoningBudget, ReasoningStatus


@dataclass
class StageResult:
    """The result of one reasoning stage with an explicit status."""

    name: str
    status: ReasoningStatus
    value: Any = None
    errors: List[str] = field(default_factory=list)
    elapsed_seconds: float = 0.0
    detail: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status.value,
            "value": self.value,
            "errors": list(self.errors),
            "elapsed_seconds": self.elapsed_seconds,
            "detail": dict(self.detail),
        }


@dataclass
class FastReasoningResult:
    """Outcome of the prospective (fast) reasoning path."""

    status: ReasoningStatus
    decision: Optional[Decision]
    stages: Dict[str, StageResult]
    observation_quality: Dict[str, str]
    possible_worlds: Optional[Dict[str, Any]] = None
    explanation: Optional[Any] = None
    argumentation: Optional[Dict[str, Any]] = None
    budget: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status.value,
            "decision": self.decision.to_dict() if self.decision else None,
            "stages": {
                name: stage.to_dict() for name, stage in self.stages.items()
            },
            "observation_quality": dict(self.observation_quality),
            "possible_worlds": self.possible_worlds,
            "explanation": self.explanation,
            "argumentation": self.argumentation,
            "budget": dict(self.budget),
            "errors": list(self.errors),
        }


@dataclass
class DeepReasoningResult:
    """Outcome of the retrospective (deep) reasoning path."""

    status: ReasoningStatus
    decision: Optional[Decision]
    stages: Dict[str, StageResult]
    budget: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status.value,
            "decision": self.decision.to_dict() if self.decision else None,
            "stages": {
                name: stage.to_dict() for name, stage in self.stages.items()
            },
            "budget": dict(self.budget),
            "errors": list(self.errors),
        }


_STATUS_MAP = {
    PossibleWorldStatus.COMPLETE: ReasoningStatus.COMPLETE,
    PossibleWorldStatus.PARTIAL: ReasoningStatus.PARTIAL,
    PossibleWorldStatus.INCONCLUSIVE: ReasoningStatus.INCONCLUSIVE,
    PossibleWorldStatus.RESOURCE_LIMIT: ReasoningStatus.RESOURCE_LIMIT,
    PossibleWorldStatus.INVALID: ReasoningStatus.FAILED,
    PossibleWorldStatus.UNAVAILABLE: ReasoningStatus.INCONCLUSIVE,
}

DEEP_STAGES = (
    "actual_causes",
    "counterfactuals",
    "responsibility",
    "blame",
    "certificate",
    "completeness",
    "accountability",
    "replay",
)


class ReasoningCoordinator:
    """Coordinate fast and deep reasoning for one scenario context."""

    def __init__(
        self,
        scenario: Any,
        budget: Optional[ReasoningBudget] = None,
        stakeholder_authority: Optional[Mapping[str, float]] = None,
        risk: Optional[Mapping[str, float]] = None,
        *,
        argumentation_mode: Any = ArgumentationMode.OFF,
        argumentation_semantics: str = "grounded",
        argumentation_preference_mode: str = "stakeholder",
    ) -> None:
        self.scenario = scenario
        self.budget = budget or ReasoningBudget()
        self.argumentation_mode = normalize_mode(argumentation_mode)
        self.argumentation_semantics = argumentation_semantics
        self.argumentation_preference_mode = argumentation_preference_mode
        self.stakeholder_authority = dict(
            stakeholder_authority
            if stakeholder_authority is not None
            else scenario.stakeholder_authority
        )
        self.risk = dict(risk if risk is not None else scenario.risk)
        self._jim = Jiminy(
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

    # ------------------------------------------------------------------
    # Fast path
    # ------------------------------------------------------------------
    def fast_decide(
        self,
        policy: Optional[str] = None,
        observations: Optional[ObservationSet] = None,
        *,
        include_explanation: bool = True,
        conservative: bool = False,
        fallback_policy: Optional[str] = None,
        outcome_orientation: str = "lower_is_better",
    ) -> FastReasoningResult:
        """Run the prospective reasoning path under an explicit budget."""
        policy = policy or self.scenario.policy
        stages: Dict[str, StageResult] = {}
        errors: List[str] = []
        observation_set = observations or observation_set_from_mapping(
            dict(self.scenario.exogenous)
        )
        quality = {
            variable: observation.quality.value
            for variable, observation in observation_set.observations.items()
        }

        started = time.perf_counter()
        issues = validate_observations(self.scenario.model, observation_set)
        stages["context_validation"] = StageResult(
            name="context_validation",
            status=(
                ReasoningStatus.COMPLETE if not issues else ReasoningStatus.FAILED
            ),
            value={"issues": issues},
            errors=list(issues),
            elapsed_seconds=time.perf_counter() - started,
        )
        if issues:
            return FastReasoningResult(
                status=ReasoningStatus.FAILED,
                decision=None,
                stages=stages,
                observation_quality=quality,
                budget=self.budget.snapshot(),
                errors=issues,
            )

        known_all = all(
            name in observation_set.observations
            and observation_set.observations[name].quality
            is ObservationQuality.KNOWN
            for name in self.scenario.model.exogenous
        )

        if known_all:
            return self._fast_complete(
                policy,
                observation_set,
                stages,
                quality,
                include_explanation,
                outcome_orientation,
            )
        return self._fast_partial(
            policy,
            observation_set,
            stages,
            quality,
            include_explanation,
            conservative,
            fallback_policy,
            outcome_orientation,
        )

    def _argumentation(
        self,
        known_values: Mapping[str, Any],
        stages: Dict[str, StageResult],
        *,
        complete_context: bool,
    ) -> Tuple[
        Optional[Dict[str, Any]],
        Optional[Dict[str, str]],
        List[str],
        bool,
    ]:
        """Run the configured ASPIC+ integration stage.

        Returns ``(record, argumentative_status, rejected_ids, failed)``.
        ``failed`` is True when the stage could not be evaluated; callers decide
        whether that makes the overall reasoning partial.
        """
        if self.argumentation_mode is ArgumentationMode.OFF:
            return None, None, [], False
        started = time.perf_counter()
        try:
            self.budget.check_deadline()
            if complete_context:
                world = self.scenario.model.evaluate(exogenous=known_values)
                context_facts = context_facts_for_argumentation(
                    self.scenario.model,
                    world,
                    self.scenario.candidate_actions,
                )
            else:
                context_facts = [
                    f"{variable}={value}"
                    for variable, value in known_values.items()
                ]
            record = build_argumentation_record(
                self._jim,
                self.scenario.candidate_actions,
                context_facts,
                mode=self.argumentation_mode,
                semantics=self.argumentation_semantics,
                preference_mode=self.argumentation_preference_mode,
                max_subsets=self.budget.max_search_states or 1_000_000,
            )
            stages["argumentation"] = StageResult(
                name="argumentation",
                status=ReasoningStatus.COMPLETE,
                value=record,
                elapsed_seconds=time.perf_counter() - started,
                detail={
                    "context_facts": list(context_facts),
                    "complete_context": complete_context,
                },
            )
            statuses = record["candidate_status"]
            argumentative_status: Optional[Dict[str, str]] = None
            rejected_ids: List[str] = []
            if self.argumentation_mode in (
                ArgumentationMode.DELIBERATIVE,
                ArgumentationMode.RESTRICTIVE,
            ):
                argumentative_status = dict(statuses)
            if self.argumentation_mode is ArgumentationMode.RESTRICTIVE:
                rejected_ids = [
                    action_id
                    for action_id, status in statuses.items()
                    if status == ARGUMENT_REJECTED
                ]
            return record, argumentative_status, rejected_ids, False
        except BudgetExceeded as exc:
            stages["argumentation"] = StageResult(
                name="argumentation",
                status=exc.status,
                errors=[exc.reason],
                elapsed_seconds=time.perf_counter() - started,
            )
            return None, None, [], True
        except Exception as exc:  # noqa: BLE001 - report, do not hide
            stages["argumentation"] = StageResult(
                name="argumentation",
                status=ReasoningStatus.FAILED,
                errors=[f"{type(exc).__name__}: {exc}"],
                elapsed_seconds=time.perf_counter() - started,
            )
            return None, None, [], True

    def _fast_complete(
        self,
        policy: str,
        observations: ObservationSet,
        stages: Dict[str, StageResult],
        quality: Dict[str, str],
        include_explanation: bool,
        outcome_orientation: str,
    ) -> FastReasoningResult:
        errors: List[str] = []
        baseline = self.scenario.model.evaluate(
            exogenous=observations.known_values()
        )
        (
            argumentation_record,
            argumentative_status,
            rejected_ids,
            argumentation_failed,
        ) = self._argumentation(
            observations.known_values(), stages, complete_context=True
        )
        if argumentation_failed and self.argumentation_mode in (
            ArgumentationMode.DELIBERATIVE,
            ArgumentationMode.RESTRICTIVE,
        ):
            errors.append(
                "argumentation stage failed; the decision was taken without "
                "the configured argumentative integration"
            )

        decision_started = time.perf_counter()
        try:
            self.budget.consume_interventions(
                len(self.scenario.candidate_actions)
            )
            hard_constraints = None
            if rejected_ids:
                rejected = frozenset(rejected_ids)
                hard_constraints = (
                    lambda candidate, result: candidate.action_id
                    not in rejected
                )
            engine = DecisionEngine(
                self._jim,
                self.scenario.model,
                observations.known_values(),
                stakeholder_authority=self.stakeholder_authority,
                risk=self.risk,
                hard_constraints=hard_constraints,
            )
            decision = engine.decide(
                list(self.scenario.candidate_actions),
                policy=policy,
                baseline_outcome=baseline[self.scenario.outcome_variable],
                outcome_variable=self.scenario.outcome_variable,
                outcome_orientation=outcome_orientation,
                argumentative_status=argumentative_status,
            )
            stages["decision"] = StageResult(
                name="decision",
                status=ReasoningStatus.COMPLETE,
                value=decision.to_dict(),
                elapsed_seconds=time.perf_counter() - decision_started,
            )
        except BudgetExceeded as exc:
            stages["decision"] = StageResult(
                name="decision",
                status=exc.status,
                errors=[exc.reason],
            )
            return FastReasoningResult(
                status=exc.status,
                decision=None,
                stages=stages,
                observation_quality=quality,
                argumentation=argumentation_record,
                budget=self.budget.snapshot(),
                errors=[exc.reason],
            )
        except Exception as exc:  # noqa: BLE001 - report, do not hide
            stages["decision"] = StageResult(
                name="decision",
                status=ReasoningStatus.FAILED,
                errors=[f"{type(exc).__name__}: {exc}"],
            )
            return FastReasoningResult(
                status=ReasoningStatus.FAILED,
                decision=None,
                stages=stages,
                observation_quality=quality,
                argumentation=argumentation_record,
                budget=self.budget.snapshot(),
                errors=[f"{type(exc).__name__}: {exc}"],
            )

        explanation = None
        if include_explanation:
            explanation_started = time.perf_counter()
            explanation = build_decision_explanation(decision).to_dict()
            if argumentation_record is not None:
                explanation["argumentation"] = argumentation_record
            stages["explanation"] = StageResult(
                name="explanation",
                status=ReasoningStatus.COMPLETE,
                value=explanation,
                elapsed_seconds=time.perf_counter() - explanation_started,
            )
        status = ReasoningStatus.COMPLETE
        if argumentation_failed and self.argumentation_mode in (
            ArgumentationMode.DELIBERATIVE,
            ArgumentationMode.RESTRICTIVE,
        ):
            status = ReasoningStatus.PARTIAL
        return FastReasoningResult(
            status=status,
            decision=decision,
            stages=stages,
            observation_quality=quality,
            explanation=explanation,
            argumentation=argumentation_record,
            budget=self.budget.snapshot(),
            errors=errors,
        )

    def _fast_partial(
        self,
        policy: str,
        observations: ObservationSet,
        stages: Dict[str, StageResult],
        quality: Dict[str, str],
        include_explanation: bool,
        conservative: bool,
        fallback_policy: Optional[str],
        outcome_orientation: str,
    ) -> FastReasoningResult:
        max_worlds = self.budget.max_causal_worlds or 200_000
        started = time.perf_counter()
        possible = evaluate_possible_worlds(
            self.scenario.model,
            observations,
            query=self.scenario.outcome_variable,
            max_worlds=max_worlds,
        )
        stages["possible_worlds"] = StageResult(
            name="possible_worlds",
            status=_STATUS_MAP[possible.status],
            value=possible.to_dict(),
            errors=list(possible.errors),
            elapsed_seconds=time.perf_counter() - started,
        )
        if possible.status is not PossibleWorldStatus.COMPLETE:
            return FastReasoningResult(
                status=_STATUS_MAP[possible.status],
                decision=None,
                stages=stages,
                observation_quality=quality,
                possible_worlds=possible.to_dict(),
                budget=self.budget.snapshot(),
                errors=list(possible.errors),
            )
        (
            argumentation_record,
            argumentative_status,
            rejected_ids,
            argumentation_failed,
        ) = self._argumentation(
            observations.known_values(), stages, complete_context=False
        )
        if not conservative:
            message = (
                "partial or uncertain observations; no determinate decision is "
                "supported. Supply an explicit fallback policy or request a "
                "conservative decision."
            )
            stages["decision"] = StageResult(
                name="decision",
                status=ReasoningStatus.INCONCLUSIVE,
                errors=[message],
            )
            result_errors = [message]
            if argumentation_failed and self.argumentation_mode in (
                ArgumentationMode.DELIBERATIVE,
                ArgumentationMode.RESTRICTIVE,
            ):
                result_errors.append(
                    "argumentation stage failed; no argumentative integration "
                    "was available"
                )
            return FastReasoningResult(
                status=ReasoningStatus.INCONCLUSIVE,
                decision=None,
                stages=stages,
                observation_quality=quality,
                possible_worlds=possible.to_dict(),
                argumentation=argumentation_record,
                budget=self.budget.snapshot(),
                errors=result_errors,
            )

        # A conservative decision is only taken under an explicit policy.
        chosen_policy = fallback_policy or policy
        if fallback_policy is None:
            chosen_policy = "conservative"
        decision_started = time.perf_counter()
        decision, status, errors = self._conservative_decision(
            observations,
            possible,
            chosen_policy,
            outcome_orientation,
            argumentative_status=argumentative_status,
            rejected_ids=rejected_ids,
        )
        stages["decision"] = StageResult(
            name="decision",
            status=status,
            value=decision.to_dict() if decision else None,
            errors=errors,
            elapsed_seconds=time.perf_counter() - decision_started,
        )
        explanation = None
        if include_explanation and decision is not None:
            explanation_started = time.perf_counter()
            explanation = build_decision_explanation(decision).to_dict()
            if argumentation_record is not None:
                explanation["argumentation"] = argumentation_record
            stages["explanation"] = StageResult(
                name="explanation",
                status=ReasoningStatus.COMPLETE,
                value=explanation,
                elapsed_seconds=time.perf_counter() - explanation_started,
            )
        if argumentation_failed and self.argumentation_mode in (
            ArgumentationMode.DELIBERATIVE,
            ArgumentationMode.RESTRICTIVE,
        ):
            errors = list(errors) + [
                "argumentation stage failed; the decision was taken without "
                "the configured argumentative integration"
            ]
            if status is ReasoningStatus.COMPLETE:
                status = ReasoningStatus.PARTIAL
        return FastReasoningResult(
            status=status,
            decision=decision,
            stages=stages,
            observation_quality=quality,
            possible_worlds=possible.to_dict(),
            explanation=explanation,
            argumentation=argumentation_record,
            budget=self.budget.snapshot(),
            errors=errors,
        )

    def _conservative_decision(
        self,
        observations: ObservationSet,
        baseline: PossibleWorldResult,
        policy: str,
        outcome_orientation: str,
        *,
        argumentative_status: Optional[Mapping[str, str]] = None,
        rejected_ids: Optional[Iterable[str]] = None,
    ) -> Tuple[Optional[Decision], ReasoningStatus, List[str]]:
        errors: List[str] = []
        max_worlds = self.budget.max_causal_worlds or 200_000
        baseline_worst = conservative_outcome(baseline, outcome_orientation)
        rejected = frozenset(rejected_ids or ())
        evaluations = []
        engine = DecisionEngine(
            self._jim,
            self.scenario.model,
            observations.known_values(),
            stakeholder_authority=self.stakeholder_authority,
            risk=self.risk,
        )
        try:
            for candidate in self.scenario.candidate_actions:
                self.budget.consume_interventions(1)
                possible = evaluate_possible_worlds(
                    self.scenario.model,
                    observations,
                    interventions=dict(candidate.interventions),
                    query=self.scenario.outcome_variable,
                    max_worlds=max_worlds,
                )
                if possible.status is not PossibleWorldStatus.COMPLETE:
                    return (
                        None,
                        _STATUS_MAP[possible.status],
                        list(possible.errors)
                        or [f"cannot enumerate worlds for {candidate.action_id}"],
                    )
                results: List[ActionResult] = []
                for assignment in possible.assignments:
                    results.append(
                        evaluate_action(
                            self._jim,
                            self.scenario.model,
                            assignment,
                            candidate.interventions,
                        )
                    )
                if not results:
                    return (
                        None,
                        ReasoningStatus.INCONCLUSIVE,
                        [f"no possible world for {candidate.action_id}"],
                    )
                worst_violations = max(
                    len(result.violations) for result in results
                )
                min_activated = min(
                    len(result.activated) for result in results
                )
                min_authority = min(
                    sum(
                        self.stakeholder_authority.get(
                            status.stakeholder, 0.0
                        )
                        for status in result.activated
                    )
                    for result in results
                )
                predicted_worst = conservative_outcome(
                    possible, outcome_orientation
                )
                improvement = None
                if predicted_worst is not None and baseline_worst is not None:
                    if outcome_orientation == "lower_is_better":
                        improvement = float(baseline_worst) - float(
                            predicted_worst
                        )
                    else:
                        improvement = float(predicted_worst) - float(
                            baseline_worst
                        )
                criteria = DecisionCriteria(
                    violations=worst_violations,
                    activated=min_activated,
                    authority=min_authority,
                    risk=float(self.risk.get(candidate.action_id, 0.0)),
                )
                representative = results[0]
                candidate_rejected = candidate.action_id in rejected
                if candidate_rejected:
                    errors.append(
                        f"candidate {candidate.action_id!r} is argumentatively "
                        "rejected and excluded (restrictive mode)"
                    )
                evaluations.append(
                    build_candidate_evaluation(
                        candidate,
                        representative,
                        criteria,
                        feasible=not candidate_rejected,
                        argumentative_status=argumentative_status,
                        predicted_outcome=predicted_worst,
                        baseline_outcome=baseline_worst,
                        outcome_orientation=outcome_orientation,
                        evidence_quality={
                            candidate.action_id: "KNOWN_OR_PARTIAL"
                        },
                        reasoning_completeness="COMPLETE",
                        rejection_reason=(
                            "argumentatively rejected"
                            if candidate_rejected
                            else None
                        ),
                    )
                )
            decision = engine.decide_from_evaluations(
                evaluations, policy=policy
            )
            return decision, ReasoningStatus.COMPLETE, errors
        except BudgetExceeded as exc:
            return None, exc.status, [exc.reason]
        except (CausalModelError, CausalLimit) as exc:
            return None, ReasoningStatus.INCONCLUSIVE, [str(exc)]

    # ------------------------------------------------------------------
    # Deep path
    # ------------------------------------------------------------------
    def deep_analyze(
        self,
        decision: Optional[Decision] = None,
        *,
        stages: Optional[Iterable[str]] = None,
        prior: Optional[Sequence[Tuple[Mapping[str, Any], float]]] = None,
        observations: Optional[ObservationSet] = None,
        outcome_orientation: str = "lower_is_better",
    ) -> DeepReasoningResult:
        """Run requested retrospective stages against a decision context."""
        requested = set(stages or DEEP_STAGES)
        unknown = requested - set(DEEP_STAGES)
        if unknown:
            raise ValueError(f"unknown deep-reasoning stage(s): {sorted(unknown)}")
        errors: List[str] = []
        stage_results: Dict[str, StageResult] = {}

        if decision is None:
            fast = self.fast_decide(
                observations=observations,
                include_explanation=False,
                outcome_orientation=outcome_orientation,
            )
            decision = fast.decision
            if decision is None:
                return DeepReasoningResult(
                    status=fast.status,
                    decision=None,
                    stages=stage_results,
                    budget=self.budget.snapshot(),
                    errors=fast.errors
                    or ["no decision context for retrospective analysis"],
                )

        exogenous = dict(self.scenario.exogenous)
        actual_world = self.scenario.model.evaluate(exogenous=exogenous)
        outcome_variable = self.scenario.outcome_variable
        outcome_value = actual_world[outcome_variable]
        max_worlds = self.budget.max_causal_worlds or 200_000

        if "actual_causes" in requested:
            started = time.perf_counter()
            try:
                causes = actual_causes(
                    self.scenario.model,
                    exogenous,
                    outcome_variable,
                    outcome_value,
                    max_worlds=max_worlds,
                )
                stage_results["actual_causes"] = StageResult(
                    name="actual_causes",
                    status=ReasoningStatus.COMPLETE,
                    value=causes,
                    elapsed_seconds=time.perf_counter() - started,
                )
            except CausalLimit as exc:
                stage_results["actual_causes"] = StageResult(
                    name="actual_causes",
                    status=ReasoningStatus.RESOURCE_LIMIT,
                    errors=[str(exc)],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(str(exc))
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                stage_results["actual_causes"] = StageResult(
                    name="actual_causes",
                    status=ReasoningStatus.FAILED,
                    errors=[f"{type(exc).__name__}: {exc}"],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(f"{type(exc).__name__}: {exc}")

        if "counterfactuals" in requested:
            started = time.perf_counter()
            alternatives = {}
            try:
                if decision.selected is not None:
                    for candidate in self.scenario.candidate_actions:
                        if (
                            candidate.action_id
                            == decision.selected.action_id
                        ):
                            continue
                        self.budget.consume_interventions(1)
                        result = self.scenario.model.counterfactual(
                            observations=actual_world,
                            interventions=dict(candidate.interventions),
                            query=outcome_variable,
                            limit=max_worlds,
                        )
                        alternatives[candidate.action_id] = {
                            "values": result["values"],
                            "unique": result["unique"],
                        }
                    status = ReasoningStatus.COMPLETE
                else:
                    status = ReasoningStatus.INCONCLUSIVE
                    errors.append(
                        "no selected action; alternative counterfactuals are "
                        "not defined"
                    )
                stage_results["counterfactuals"] = StageResult(
                    name="counterfactuals",
                    status=status,
                    value=alternatives,
                    elapsed_seconds=time.perf_counter() - started,
                )
            except BudgetExceeded as exc:
                stage_results["counterfactuals"] = StageResult(
                    name="counterfactuals",
                    status=exc.status,
                    errors=[exc.reason],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(exc.reason)
            except CausalLimit as exc:
                stage_results["counterfactuals"] = StageResult(
                    name="counterfactuals",
                    status=ReasoningStatus.RESOURCE_LIMIT,
                    errors=[str(exc)],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(str(exc))
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                stage_results["counterfactuals"] = StageResult(
                    name="counterfactuals",
                    status=ReasoningStatus.FAILED,
                    errors=[f"{type(exc).__name__}: {exc}"],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(f"{type(exc).__name__}: {exc}")

        if "responsibility" in requested:
            started = time.perf_counter()
            try:
                report = responsibility_report(
                    self.scenario.model,
                    exogenous,
                    outcome_variable,
                    outcome_value,
                    prior=prior,
                    max_worlds=max_worlds,
                )
                stage_results["responsibility"] = StageResult(
                    name="responsibility",
                    status=ReasoningStatus.COMPLETE,
                    value=report,
                    elapsed_seconds=time.perf_counter() - started,
                )
            except CausalLimit as exc:
                stage_results["responsibility"] = StageResult(
                    name="responsibility",
                    status=ReasoningStatus.RESOURCE_LIMIT,
                    errors=[str(exc)],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(str(exc))
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                stage_results["responsibility"] = StageResult(
                    name="responsibility",
                    status=ReasoningStatus.FAILED,
                    errors=[f"{type(exc).__name__}: {exc}"],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(f"{type(exc).__name__}: {exc}")

        if "blame" in requested:
            if prior is None:
                stage_results["blame"] = StageResult(
                    name="blame",
                    status=ReasoningStatus.INCONCLUSIVE,
                    errors=[
                        "blame requires an explicit epistemic prior; none was "
                        "supplied"
                    ],
                )
            else:
                started = time.perf_counter()
                try:
                    report = responsibility_report(
                        self.scenario.model,
                        exogenous,
                        outcome_variable,
                        outcome_value,
                        prior=prior,
                        max_worlds=max_worlds,
                    )
                    stage_results["blame"] = StageResult(
                        name="blame",
                        status=ReasoningStatus.COMPLETE,
                        value=report.get("causal_blame"),
                        elapsed_seconds=time.perf_counter() - started,
                    )
                except Exception as exc:  # noqa: BLE001 - report, do not hide
                    stage_results["blame"] = StageResult(
                        name="blame",
                        status=ReasoningStatus.FAILED,
                        errors=[f"{type(exc).__name__}: {exc}"],
                        elapsed_seconds=time.perf_counter() - started,
                    )
                    errors.append(f"{type(exc).__name__}: {exc}")

        if "certificate" in requested:
            started = time.perf_counter()
            certificates = []
            try:
                causes_result = actual_causes(
                    self.scenario.model,
                    exogenous,
                    outcome_variable,
                    outcome_value,
                    max_worlds=max_worlds,
                )
                for cause in causes_result.causes:
                    certificate = build_cause_certificate(
                        self.scenario.model,
                        exogenous,
                        outcome_variable,
                        outcome_value,
                        cause.variables,
                        cause.alternative_values,
                        cause.witness_variables,
                        cause.witness_values,
                    )
                    verification = verify_cause_certificate(
                        self.scenario.model, certificate
                    )
                    certificates.append(
                        {
                            "certificate": certificate,
                            "verification": verification,
                        }
                    )
                stage_results["certificate"] = StageResult(
                    name="certificate",
                    status=ReasoningStatus.COMPLETE,
                    value=certificates,
                    elapsed_seconds=time.perf_counter() - started,
                )
            except CausalLimit as exc:
                stage_results["certificate"] = StageResult(
                    name="certificate",
                    status=ReasoningStatus.RESOURCE_LIMIT,
                    errors=[str(exc)],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(str(exc))
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                stage_results["certificate"] = StageResult(
                    name="certificate",
                    status=ReasoningStatus.FAILED,
                    errors=[f"{type(exc).__name__}: {exc}"],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(f"{type(exc).__name__}: {exc}")

        if "completeness" in requested:
            started = time.perf_counter()
            try:
                explanation = build_causal_explanation(
                    self.scenario.model,
                    exogenous,
                    outcome_variable,
                    outcome_value,
                )
                completeness = assess_completeness(
                    explanation, model=self.scenario.model
                )
                verification = verify_explanation_record(
                    explanation, model=self.scenario.model
                )
                stage_results["completeness"] = StageResult(
                    name="completeness",
                    status=ReasoningStatus.COMPLETE,
                    value={
                        "completeness": completeness,
                        "verification": verification,
                    },
                    elapsed_seconds=time.perf_counter() - started,
                )
            except CausalLimit as exc:
                stage_results["completeness"] = StageResult(
                    name="completeness",
                    status=ReasoningStatus.RESOURCE_LIMIT,
                    errors=[str(exc)],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(str(exc))
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                stage_results["completeness"] = StageResult(
                    name="completeness",
                    status=ReasoningStatus.FAILED,
                    errors=[f"{type(exc).__name__}: {exc}"],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(f"{type(exc).__name__}: {exc}")

        trail = None
        if "accountability" in requested:
            started = time.perf_counter()
            try:
                trail = AuditTrail()
                if decision.selected_result is not None:
                    provenance = decision_provenance(
                        decision.selected_result,
                        candidate_actions=[
                            dict(candidate.interventions)
                            for candidate in self.scenario.candidate_actions
                        ],
                    )
                    provenance["decision_policy"] = decision.policy
                    provenance["decision_policy_version"] = (
                        decision.policy_version
                    )
                    trail.append(provenance)
                chain = trail.verify_chain()
                stage_results["accountability"] = StageResult(
                    name="accountability",
                    status=ReasoningStatus.COMPLETE,
                    value={"chain": chain, "records": trail.to_dict()},
                    elapsed_seconds=time.perf_counter() - started,
                )
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                stage_results["accountability"] = StageResult(
                    name="accountability",
                    status=ReasoningStatus.FAILED,
                    errors=[f"{type(exc).__name__}: {exc}"],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(f"{type(exc).__name__}: {exc}")

        if "replay" in requested:
            started = time.perf_counter()
            try:
                if trail is None or decision.selected_result is None:
                    status = ReasoningStatus.INCONCLUSIVE
                    value = None
                    replay_errors = [
                        "no recorded decision to replay"
                    ]
                else:
                    record = trail.records[0]
                    value = replay_decision(
                        record,
                        self._jim,
                        self.scenario.model,
                        exogenous,
                    )
                    status = (
                        ReasoningStatus.COMPLETE
                        if value["verified"]
                        else ReasoningStatus.FAILED
                    )
                    replay_errors = list(value.get("errors", []))
                stage_results["replay"] = StageResult(
                    name="replay",
                    status=status,
                    value=value,
                    errors=replay_errors,
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.extend(replay_errors)
            except Exception as exc:  # noqa: BLE001 - report, do not hide
                stage_results["replay"] = StageResult(
                    name="replay",
                    status=ReasoningStatus.FAILED,
                    errors=[f"{type(exc).__name__}: {exc}"],
                    elapsed_seconds=time.perf_counter() - started,
                )
                errors.append(f"{type(exc).__name__}: {exc}")

        statuses = [stage.status for stage in stage_results.values()]
        if any(status is ReasoningStatus.FAILED for status in statuses):
            overall = ReasoningStatus.FAILED
        elif any(
            status in (ReasoningStatus.RESOURCE_LIMIT, ReasoningStatus.TIMEOUT)
            for status in statuses
        ):
            overall = ReasoningStatus.PARTIAL
        elif any(status is ReasoningStatus.INCONCLUSIVE for status in statuses):
            overall = ReasoningStatus.INCONCLUSIVE
        else:
            overall = ReasoningStatus.COMPLETE
        return DeepReasoningResult(
            status=overall,
            decision=decision,
            stages=stage_results,
            budget=self.budget.snapshot(),
            errors=errors,
        )
