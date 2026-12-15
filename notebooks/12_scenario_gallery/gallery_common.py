"""Presentation helpers for the Phase VI-C.1 scenario gallery.

This module loads the original YAML sources through the public JIMINY parser and
formats the resulting records.  It contains no reasoning algorithm: all
normative, argumentative, causal and decision results come from the public
JIMINY APIs in the notebooks.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from jiminy.engine import Jiminy
from jiminy.yaml_loader import load_scenario
from jiminy.scenario.schema import load_scenario_file
from jiminy.aspic.integration import from_jiminy
from jiminy.decision import DecisionEngine

from jiminy_notebook import REPO_ROOT, display_table, display_markdown, quiet


SOURCE_DIR = REPO_ROOT / "scenarios"
GALLERY_DIR = REPO_ROOT / "notebooks" / "12_scenario_gallery"
DERIVED_DIR = GALLERY_DIR / "scenarios"


@dataclass(frozen=True)
class SourceScenario:
    name: str
    path: Path
    raw: Mapping[str, Any]
    possible_facts: set
    norms: Sequence[Any]
    contrariness: Mapping[str, set]
    priorities: Mapping[str, Any]
    context_desc: Mapping[str, str]
    norm_desc: Mapping[str, str]
    contrariness_desc: Mapping[str, str]
    priority_desc: Mapping[str, str]
    base_priorities: Mapping[str, Any]
    meta_priorities: Sequence[Mapping[str, Any]]

    @property
    def jim(self) -> Jiminy:
        return Jiminy(
            list(self.norms),
            dict(self.contrariness),
            dict(self.priorities),
            dict(self.context_desc),
            dict(self.norm_desc),
            dict(self.contrariness_desc),
            dict(self.priority_desc),
            dict(self.base_priorities),
            list(self.meta_priorities),
        )

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.path.read_bytes()).hexdigest()


def load_source(name: str) -> SourceScenario:
    """Load an original YAML source through ``jiminy.yaml_loader``."""
    path = SOURCE_DIR / name
    if not path.is_file():
        raise FileNotFoundError(f"missing source scenario: {path}")
    raw = __import__("yaml").safe_load(path.read_text(encoding="utf-8"))
    with contextlib.redirect_stdout(io.StringIO()):
        parsed = load_scenario(path)
    (
        possible_facts,
        norms,
        contrariness,
        priorities,
        context_desc,
        norm_desc,
        contrariness_desc,
        priority_desc,
        base_priorities,
        meta_priorities,
    ) = parsed
    return SourceScenario(
        name=name,
        path=path,
        raw=raw,
        possible_facts=set(possible_facts),
        norms=list(norms),
        contrariness={k: set(v) for k, v in contrariness.items()},
        priorities=dict(priorities),
        context_desc=dict(context_desc),
        norm_desc=dict(norm_desc),
        contrariness_desc=dict(contrariness_desc),
        priority_desc=dict(priority_desc),
        base_priorities=dict(base_priorities),
        meta_priorities=list(meta_priorities),
    )


def load_derived(name: str):
    """Load a derived schema-v1 scenario from the gallery scenario directory."""
    path = DERIVED_DIR / name
    if not path.is_file():
        raise FileNotFoundError(f"missing derived scenario: {path}")
    return load_scenario_file(path)


def source_rows(source: SourceScenario) -> List[Tuple[Any, ...]]:
    return [
        ("source", str(source.path.relative_to(REPO_ROOT))),
        ("SHA-256", source.sha256),
        ("description", str(source.raw.get("description", ""))),
        ("semantics", str(source.raw.get("semantics", "(not declared)"))),
        ("context facts", len(source.possible_facts)),
        ("norms", len(source.norms)),
        ("contrariness heads", len(source.contrariness)),
        ("base priorities", len(source.base_priorities)),
        ("meta priorities", len(source.meta_priorities)),
    ]


def context_rows(source: SourceScenario) -> List[Tuple[Any, ...]]:
    return [
        (fact, source.context_desc.get(fact, ""))
        for fact in sorted(source.possible_facts)
    ]


def norm_rows(source: SourceScenario) -> List[Tuple[Any, ...]]:
    return [
        (
            norm.id,
            norm.tau,
            norm.stakeholder,
            ", ".join(norm.body) if norm.body else "(empty)",
            norm.head,
            source.norm_desc.get(norm.head, ""),
        )
        for norm in source.norms
    ]


def authority_rows(source: SourceScenario) -> List[Tuple[Any, ...]]:
    stakeholders = sorted({norm.stakeholder for norm in source.norms})
    rows = []
    for stakeholder in stakeholders:
        authority = source.base_priorities.get(stakeholder, "UNAVAILABLE")
        rows.append((stakeholder, authority))
    return rows


def contrariness_rows(source: SourceScenario) -> List[Tuple[Any, ...]]:
    return [
        (
            head,
            ", ".join(sorted(targets)) or "(none)",
            source.contrariness_desc.get(head) or source.norm_desc.get(head, ""),
        )
        for head, targets in sorted(source.contrariness.items())
    ]


def priority_rows(source: SourceScenario) -> List[Tuple[Any, ...]]:
    return [
        (head, value, source.priority_desc.get(head, ""))
        for head, value in sorted(source.priorities.items())
    ]


def meta_rows(source: SourceScenario) -> List[Tuple[Any, ...]]:
    return [
        (
            rule.get("if", ""),
            rule.get("stakeholder", ""),
            rule.get("value", ""),
            rule.get("description", ""),
        )
        for rule in source.meta_priorities
    ]


def normative_summary(source: SourceScenario, context: Iterable[str]) -> Dict[str, Any]:
    jim = source.jim
    with contextlib.redirect_stdout(io.StringIO()):
        E, P, O = jim.compute_jiminy(list(context))
        arguments = jim.generate_arguments(list(context))
        accepted, rejected = jim.compute_extension(arguments, semantics="priority")
    return {
        "E": sorted(E),
        "P": sorted(P),
        "O": sorted(O),
        "arguments": arguments,
        "accepted": accepted,
        "rejected": rejected,
    }


def argument_rows(arguments: Sequence[Any]) -> List[Tuple[Any, ...]]:
    return [
        (
            argument.id if getattr(argument, "id", None) else "",
            argument.origin_norm.id,
            argument.origin_norm.tau,
            argument.origin_norm.stakeholder,
            ", ".join(argument.bd) if argument.bd else "(empty)",
            argument.hd,
        )
        for argument in arguments
    ]


def aspic_summary(
    source: SourceScenario,
    context: Iterable[str],
    preference_mode: Optional[str] = None,
) -> Dict[str, Any]:
    jim = source.jim
    if preference_mode is None:
        if source.base_priorities and source.priorities:
            preference_mode = "combined"
        elif source.base_priorities:
            preference_mode = "stakeholder"
        elif source.priorities:
            preference_mode = "conclusion"
        else:
            preference_mode = "none"
    with contextlib.redirect_stdout(io.StringIO()):
        theory = from_jiminy(jim, list(context), preference_mode=preference_mode)
        arguments = theory.build_arguments()
        attacks = theory.attacks(arguments)
        defeats = theory.defeats(arguments, attacks=attacks)
        acceptance = theory.acceptance(
            "grounded", arguments=arguments, defeats=defeats, backend="reference"
        )
    return {
        "theory": theory,
        "arguments": arguments,
        "attacks": attacks,
        "defeats": defeats,
        "acceptance": acceptance,
        "preference_mode": preference_mode,
        "skeptical": sorted(str(c) for c in acceptance.skeptical_conclusions),
        "credulous": sorted(str(c) for c in acceptance.credulous_conclusions),
    }


def aspic_argument_rows(arguments: Sequence[Any]) -> List[Tuple[Any, ...]]:
    return [
        (
            argument.id,
            str(argument.conclusion),
            ", ".join(sorted(str(p) for p in argument.premises)),
            argument.top_rule.name if getattr(argument, "top_rule", None) else "",
        )
        for argument in arguments
    ]


def attack_rows(attacks: Sequence[Any]) -> List[Tuple[Any, ...]]:
    return [
        (attack.id, attack.attacker.id, attack.target.id, attack.kind, str(attack.element))
        for attack in attacks
    ]


def defeat_rows(defeats: Sequence[Any]) -> List[Tuple[Any, ...]]:
    return [
        (defeat.id, defeat.attack.attacker.id, defeat.attack.target.id, defeat.reason)
        for defeat in defeats
    ]


def decision_summary(scenario, policy: Optional[str] = None) -> Dict[str, Any]:
    jim = Jiminy(
        list(scenario.norms),
        dict(scenario.contrariness),
        {},
        base_priorities=dict(scenario.base_priorities),
    )
    engine = DecisionEngine(
        jim,
        scenario.model,
        dict(scenario.exogenous),
        stakeholder_authority=dict(scenario.stakeholder_authority),
        risk=dict(scenario.risk),
    )
    baseline = scenario.model.evaluate(exogenous=dict(scenario.exogenous))[
        scenario.outcome_variable
    ]
    with contextlib.redirect_stdout(io.StringIO()):
        decision = engine.decide(
            list(scenario.candidate_actions),
            policy=policy or scenario.policy,
            baseline_outcome=baseline,
            outcome_variable=scenario.outcome_variable,
        )
    return {
        "jim": jim,
        "engine": engine,
        "baseline": baseline,
        "decision": decision,
        "selected": decision.selected.action_id if decision.selected else None,
        "abstained": decision.abstained,
        "reason": decision.reason,
    }


def decision_rows(decision) -> List[Tuple[Any, ...]]:
    return [
        (
            evaluation.action_id,
            evaluation.criteria.violations,
            evaluation.criteria.activated,
            evaluation.criteria.authority,
            evaluation.criteria.risk,
            evaluation.feasible,
        )
        for evaluation in decision.evaluations
    ]


def evaluation_rows(decision) -> List[Tuple[Any, ...]]:
    return [
        (
            evaluation.action_id,
            evaluation.criteria.to_dict(),
            evaluation.feasible,
        )
        for evaluation in decision.evaluations
    ]


def context_table(
    source: SourceScenario,
    contexts: Sequence[Tuple[str, Sequence[str]]],
) -> List[Tuple[Any, ...]]:
    rows = []
    for label, facts in contexts:
        summary = normative_summary(source, facts)
        rows.append(
            (
                label,
                ", ".join(facts),
                ", ".join(summary["E"]),
                ", ".join(summary["P"]),
                ", ".join(summary["O"]),
                ", ".join(sorted({a.hd for a in summary["accepted"]})),
            )
        )
    return rows


def chart_path(name: str) -> Path:
    """Return an asset path that respects the validation harness temp directory."""
    root = Path(
        os.environ.get(
            "JIMINY_NOTEBOOK_ASSETS_DIR",
            str(REPO_ROOT / "notebooks" / "assets" / "generated"),
        )
    )
    path = root / "12_scenario_gallery" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def source_excerpt(source: SourceScenario, max_lines: int = 18) -> str:
    lines = source.path.read_text(encoding="utf-8").splitlines()
    excerpt = "\n".join(lines[:max_lines])
    if len(lines) > max_lines:
        excerpt += f"\n... ({len(lines)} lines total; original file preserved)"
    return excerpt
