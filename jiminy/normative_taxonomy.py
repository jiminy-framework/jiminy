## @file normative_taxonomy.py
## @brief Explicit, versioned classification of normative outcomes (Phase VII §7).

"""Normative-outcome taxonomy.

This is an *additional*, opt-in classification layer.  It does **not** change
JIMINY's historical normative semantics: :meth:`ActionResult.violations` still
contains exactly the norm statuses that the JIMINY engine marked ``violated``.
The taxonomy only annotates those violations with explicit, documented
categories.

Categories (a violation may belong to several; they are not mutually exclusive)
-----------------------------------------------------------------------------
``OBLIGATION_VIOLATION``
    A regulative norm that is applicable but whose head is not selected as an
    obligation.  This is the base JIMINY violation.
``PROHIBITION_VIOLATION``
    An obligation violation whose head is a prohibition.  A head is a
    prohibition when it is listed in ``TaxonomyConfig.prohibition_heads`` or,
    when ``negative_literal_convention`` is enabled, when it encodes a negative
    fact (``...=0``, ``...=False``, ``...=false`` or a ``not ...`` literal).
    The convention is explicit and configurable; it is not a deontic-logic
    prohibition operator.
``DEFEATED_OBLIGATION``
    An obligation violation where a contrary element is active in the resulting
    context: the obligation was applicable but lost the conflict.
``APPLICABLE_EXCEPTION``
    A defeated obligation where the active contrary element is a *permission*:
    an exception/permission applies.
``UNRESOLVED_NORMATIVE_CONFLICT``
    A defeated obligation with two or more active contrary elements, or with a
    contrary element whose stakeholder has equal authority to the violated
    norm's stakeholder.  The conflict is not resolved by authority.
``JUSTIFIED_VIOLATION``
    A violation whose defeating element belongs to a stakeholder with strictly
    greater authority than the violated norm's stakeholder, or a norm listed in
    ``TaxonomyConfig.justified_norms``.  "Justified" is relative to the supplied
    authority configuration, not a moral or legal judgement.
``AVOIDABLE_VIOLATION``
    A violation of norm ``N`` for which some *other* supplied candidate result
    does not violate ``N``.
``UNAVOIDABLE_VIOLATION``
    A violation of norm ``N`` for which no supplied alternative candidate result
    avoids ``N``.  When no alternatives are supplied, avoidability is unknown
    and neither AVOIDABLE nor UNAVOIDABLE is assigned.
``HARD_CONSTRAINT_VIOLATION``
    A violation of a norm listed in ``TaxonomyConfig.hard_constraint_norms``.
    This is an explicit configuration choice, independent of the JIMINY engine.

Authority defaults to ``jim.base_priorities`` when ``TaxonomyConfig.authority``
is empty; this reuses existing scenario data rather than inventing values.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Tuple


class NormativeCategory(str, Enum):
    OBLIGATION_VIOLATION = "OBLIGATION_VIOLATION"
    PROHIBITION_VIOLATION = "PROHIBITION_VIOLATION"
    DEFEATED_OBLIGATION = "DEFEATED_OBLIGATION"
    APPLICABLE_EXCEPTION = "APPLICABLE_EXCEPTION"
    UNRESOLVED_NORMATIVE_CONFLICT = "UNRESOLVED_NORMATIVE_CONFLICT"
    JUSTIFIED_VIOLATION = "JUSTIFIED_VIOLATION"
    AVOIDABLE_VIOLATION = "AVOIDABLE_VIOLATION"
    UNAVOIDABLE_VIOLATION = "UNAVOIDABLE_VIOLATION"
    HARD_CONSTRAINT_VIOLATION = "HARD_CONSTRAINT_VIOLATION"


TAXONOMY_VERSION = "1.0"


@dataclass(frozen=True)
class TaxonomyConfig:
    """Explicit configuration for the taxonomy extension."""

    version: str = TAXONOMY_VERSION
    prohibition_heads: FrozenSet[str] = frozenset()
    negative_literal_convention: bool = True
    hard_constraint_norms: FrozenSet[str] = frozenset()
    justified_norms: FrozenSet[str] = frozenset()
    authority: Mapping[str, float] = field(default_factory=dict)

    def resolved_authority(self, jim: Any) -> Dict[str, float]:
        if self.authority:
            return dict(self.authority)
        return dict(getattr(jim, "base_priorities", {}) or {})


@dataclass(frozen=True)
class ViolationClassification:
    """The classification of one violated norm."""

    norm_id: str
    norm_head: str
    stakeholder: str
    categories: Tuple[str, ...]
    contrary_active: Tuple[str, ...]
    defeating_stakeholders: Tuple[str, ...]
    justified: bool
    avoidable: Optional[bool]
    detail: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "norm_id": self.norm_id,
            "norm_head": self.norm_head,
            "stakeholder": self.stakeholder,
            "categories": list(self.categories),
            "contrary_active": list(self.contrary_active),
            "defeating_stakeholders": list(self.defeating_stakeholders),
            "justified": self.justified,
            "avoidable": self.avoidable,
            "detail": self.detail,
        }


@dataclass(frozen=True)
class TaxonomyResult:
    """The taxonomy annotation for one action result."""

    taxonomy_version: str
    action: Mapping[str, Any]
    violations: Tuple[ViolationClassification, ...]
    counts: Mapping[str, int]
    alternatives_supplied: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "taxonomy_version": self.taxonomy_version,
            "action": dict(self.action),
            "violations": [item.to_dict() for item in self.violations],
            "counts": dict(self.counts),
            "alternatives_supplied": self.alternatives_supplied,
        }

    def has(self, category: NormativeCategory) -> bool:
        return any(
            category.value in violation.categories
            for violation in self.violations
        )


def is_prohibition(head: str, config: TaxonomyConfig) -> bool:
    """Return True when ``head`` is treated as a prohibition under the config."""
    if head in config.prohibition_heads:
        return True
    if not config.negative_literal_convention:
        return False
    text = str(head).strip()
    return (
        text.startswith("not ")
        or text.endswith("=0")
        or text.endswith("=False")
        or text.endswith("=false")
    )


def _norm_lookup(jim: Any) -> Dict[str, Any]:
    lookup: Dict[str, Any] = {}
    for index, norm in enumerate(jim.norms):
        key = str(norm.id or f"#{index}")
        lookup[key] = norm
    return lookup


def _head_stakeholders(jim: Any) -> Dict[str, set]:
    mapping: Dict[str, set] = {}
    for norm in jim.norms:
        mapping.setdefault(str(norm.head), set()).add(str(norm.stakeholder))
    return mapping


def _violates(result: Any, norm_id: str) -> bool:
    return any(
        str(status.norm_id) == norm_id for status in result.violations
    )


def classify_result(
    result: Any,
    jim: Any,
    config: Optional[TaxonomyConfig] = None,
    *,
    alternatives: Optional[Sequence[Any]] = None,
) -> TaxonomyResult:
    """Classify every violated regulative norm in ``result``.

    ``alternatives`` are other candidate :class:`ActionResult` objects used to
    decide avoidability.  When omitted, avoidability is reported as unknown.
    """
    config = config or TaxonomyConfig()
    authority = config.resolved_authority(jim)
    norm_by_id = _norm_lookup(jim)
    heads = _head_stakeholders(jim)
    active = (
        set(result.institutional)
        | set(result.permissions)
        | set(result.obligations)
    )
    contrariness = getattr(jim, "contrariness", {}) or {}

    classifications: List[ViolationClassification] = []
    counts: Dict[str, int] = {
        category.value: 0 for category in NormativeCategory
    }
    for status, norm in zip(result.norm_statuses, jim.norms):
        if status.tau != "r" or not status.violated:
            continue
        norm_id = str(norm.id or status.norm_id or "")
        head = str(norm.head)
        contrary_active = sorted(
            str(element)
            for element in active
            if element in contrariness.get(head, set())
        )
        # Only elements that are themselves conclusions of some norm count as a
        # *normative* defeat.  A contrary brute fact (e.g. the action's own
        # resulting value) is the ordinary obligation-violation case, not a
        # defeated obligation.
        norm_derived_contrary = [
            element for element in contrary_active if element in heads
        ]
        defeating_stakeholders: set = set()
        for element in norm_derived_contrary:
            defeating_stakeholders.update(heads.get(element, set()))
        own_authority = float(authority.get(str(norm.stakeholder), 1.0))
        contrary_authorities = {
            stakeholder: float(authority.get(stakeholder, 1.0))
            for stakeholder in defeating_stakeholders
        }
        justified = norm_id in config.justified_norms or any(
            value > own_authority for value in contrary_authorities.values()
        )

        categories = {NormativeCategory.OBLIGATION_VIOLATION.value}
        if is_prohibition(head, config):
            categories.add(NormativeCategory.PROHIBITION_VIOLATION.value)
        if norm_derived_contrary:
            categories.add(NormativeCategory.DEFEATED_OBLIGATION.value)
            if any(
                element in set(result.permissions)
                for element in norm_derived_contrary
            ):
                categories.add(NormativeCategory.APPLICABLE_EXCEPTION.value)
            equal_or_multiple = len(norm_derived_contrary) >= 2 or any(
                value == own_authority
                for value in contrary_authorities.values()
            )
            if equal_or_multiple:
                categories.add(
                    NormativeCategory.UNRESOLVED_NORMATIVE_CONFLICT.value
                )
        if justified:
            categories.add(NormativeCategory.JUSTIFIED_VIOLATION.value)
        if norm_id in config.hard_constraint_norms:
            categories.add(NormativeCategory.HARD_CONSTRAINT_VIOLATION.value)

        avoidable: Optional[bool] = None
        if alternatives is not None:
            other_results = [
                other for other in alternatives if other is not result
            ]
            if other_results:
                avoidable = any(
                    not _violates(other, norm_id) for other in other_results
                )
                categories.add(
                    (
                        NormativeCategory.AVOIDABLE_VIOLATION.value
                        if avoidable
                        else NormativeCategory.UNAVOIDABLE_VIOLATION.value
                    )
                )

        ordered = tuple(
            category.value
            for category in NormativeCategory
            if category.value in categories
        )
        for category in ordered:
            counts[category] += 1
        detail = (
            f"{norm_id or head}: {status.reason}; active contrary element(s): "
            + (", ".join(contrary_active) if contrary_active else "none")
        )
        classifications.append(
            ViolationClassification(
                norm_id=norm_id,
                norm_head=head,
                stakeholder=str(norm.stakeholder),
                categories=ordered,
                contrary_active=tuple(contrary_active),
                defeating_stakeholders=tuple(
                    sorted(defeating_stakeholders)
                ),
                justified=justified,
                avoidable=avoidable,
                detail=detail,
            )
        )

    return TaxonomyResult(
        taxonomy_version=config.version,
        action=dict(result.action),
        violations=tuple(classifications),
        counts=counts,
        alternatives_supplied=alternatives is not None,
    )


def classify_candidate_set(
    results: Sequence[Any],
    jim: Any,
    config: Optional[TaxonomyConfig] = None,
) -> Dict[str, TaxonomyResult]:
    """Classify each candidate result with the others as alternatives."""
    return {
        str(index): classify_result(
            result, jim, config, alternatives=list(results)
        )
        for index, result in enumerate(results)
    }
