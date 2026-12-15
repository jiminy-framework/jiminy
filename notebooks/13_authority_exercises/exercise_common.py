"""Shared helpers for the authority exercise notebooks.

This module only wraps the public JIMINY APIs and the canonical outcome flow.
It deliberately contains no reasoning logic: the engine computes ``E``, ``P``
and ``O``; the helpers only load, configure and compare results.
"""

from __future__ import annotations

import contextlib
import io
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional, Sequence

import yaml

from jiminy import Jiminy
from jiminy.yaml_loader import load_scenario


@dataclass(frozen=True)
class SourceScenario:
    """A loaded old-format YAML scenario plus its raw document."""

    path: Path
    raw: dict
    possible_facts: set[str]
    norms: list
    contrariness: dict[str, set[str]]
    priorities: dict[str, int]
    context_desc: dict[str, str]
    norm_desc: dict[str, str]
    contrariness_desc: dict[str, str]
    priority_desc: dict[str, str]
    base_priorities: dict[str, float]
    meta_priorities: list[dict]


def load_source_file(path: Path) -> SourceScenario:
    """Load an old-format scenario and capture the raw YAML document."""
    path = Path(path)
    with contextlib.redirect_stdout(io.StringIO()):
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
        ) = load_scenario(str(path))
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return SourceScenario(
        path=path,
        raw=raw,
        possible_facts=possible_facts,
        norms=norms,
        contrariness=contrariness,
        priorities=priorities,
        context_desc=context_desc,
        norm_desc=norm_desc,
        contrariness_desc=contrariness_desc,
        priority_desc=priority_desc,
        base_priorities=base_priorities,
        meta_priorities=meta_priorities,
    )


def build_jiminy(
    source: SourceScenario,
    base_overrides: Optional[Mapping[str, float]] = None,
    meta: Optional[Sequence[Mapping[str, Any]]] = None,
) -> Jiminy:
    """Build a Jiminy engine with the folder's configuration applied."""
    base_priorities = dict(source.base_priorities)
    if base_overrides is not None:
        base_priorities.update(base_overrides)
    meta_priorities = (
        list(source.meta_priorities)
        if meta is None
        else [dict(rule) for rule in meta]
    )
    return Jiminy(
        list(source.norms),
        {key: set(value) for key, value in source.contrariness.items()},
        dict(source.priorities),
        dict(source.context_desc),
        dict(source.norm_desc),
        dict(source.contrariness_desc),
        dict(source.priority_desc),
        base_priorities,
        meta_priorities,
    )


@dataclass(frozen=True)
class Outcome:
    """The reasoning outcome used by the exercise notebooks."""

    E: set[str]
    P: set[str]
    O: set[str]
    accepted: list
    rejected: list
    args_all: list


def jiminy_outcome(
    jim: Jiminy,
    facts: Iterable[str],
    flow: str = "jiminy",
    exclude_encoded: bool = False,
) -> Outcome:
    """Compute the canonical authority outcome (or the head-priority flow)."""
    facts = list(facts)
    if flow == "priority":
        with contextlib.redirect_stdout(io.StringIO()):
            args_all = jim.generate_arguments(facts)
            accepted, rejected = jim.compute_extension(args_all, semantics="priority")
        return Outcome(
            E=set(),
            P=set(),
            O=set(),
            accepted=accepted,
            rejected=rejected,
            args_all=args_all,
        )

    with contextlib.redirect_stdout(io.StringIO()):
        E, P, O = jim.compute_jiminy(facts)
        accepted_heads = E | P | O
        args_all = jim.generate_arguments(accepted_heads)
        if exclude_encoded:
            accepted_heads = {
                head
                for head in accepted_heads
                if head.startswith("i") or head in P or head in O
            }
        accepted = [argument for argument in args_all if argument.hd in accepted_heads]
        rejected = [argument for argument in args_all if argument.hd not in accepted_heads]
    return Outcome(
        E=E,
        P=P,
        O=O,
        accepted=accepted,
        rejected=rejected,
        args_all=args_all,
    )


def proposed_actions(explanation: str) -> str:
    """Return the actions listed after ``Proposed actions:``."""
    for line in explanation.splitlines():
        if line.startswith("Proposed actions:"):
            return line[len("Proposed actions:") :].strip()
    return "none"


def assert_outcome(
    outcome: Outcome,
    expected_o: Optional[Sequence[str]] = None,
    expected_p: Optional[Sequence[str]] = None,
    expected_rejected: Optional[Sequence[str]] = None,
    expected_proposed: Optional[str] = None,
    expected_proposed_contains: Optional[Sequence[str]] = None,
) -> None:
    """Compare an outcome against expected sets, rejected heads and actions."""
    if expected_o is not None:
        actual = sorted(outcome.O)
        expected = sorted(expected_o)
        if actual != expected:
            raise AssertionError(f"O mismatch: expected {expected}, got {actual}")

    if expected_p is not None:
        actual = sorted(outcome.P)
        expected = sorted(expected_p)
        if actual != expected:
            raise AssertionError(f"P mismatch: expected {expected}, got {actual}")

    if expected_rejected is not None:
        actual = sorted(argument.hd for argument in outcome.rejected)
        expected = sorted(expected_rejected)
        if actual != expected:
            raise AssertionError(
                f"rejected mismatch: expected {expected}, got {actual}"
            )

    proposed = ", ".join(
        sorted(
            argument.hd
            for argument in outcome.accepted
            if not argument.hd.startswith("i")
        )
    ) or "none"

    if expected_proposed is not None and proposed != expected_proposed:
        raise AssertionError(
            f"proposed mismatch: expected {expected_proposed!r}, got {proposed!r}"
        )

    if expected_proposed_contains is not None:
        for fragment in expected_proposed_contains:
            if fragment not in proposed:
                raise AssertionError(
                    f"proposed actions {proposed!r} do not contain {fragment!r}"
                )
