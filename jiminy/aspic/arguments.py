## @file arguments.py
## @brief Recursive ASPIC+ argument construction and limits.

"""Recursive ASPIC+ argument construction."""

from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha1
from itertools import product
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

from .language import KnowledgeBase, Literal, Rule


class CyclicArgumentError(RuntimeError):
    """Raised when a rule application would create a cyclic derivation."""


class ArgumentConstructionLimit(RuntimeError):
    """Raised when construction exceeds an explicit resource limit."""


@dataclass(frozen=True)
class ArgumentConstructionResult:
    """Arguments plus explicit completeness metadata.

    ``complete=False`` means the returned set must not be treated as the full
    set of finite arguments.  The only complete policy is ``reject`` on an
    acyclic reachable theory; ``quotient`` and ``unroll`` are experimental
    approximations.
    """

    arguments: Tuple["Argument", ...]
    complete: bool
    cycle_detected: bool
    limit_reached: bool
    policy: str
    reason: str = ""


def _canonical_key(
    conclusion: Literal,
    premises: Iterable[Literal],
    ordinary_premises: Iterable[Literal],
    top_rule: Optional[Rule],
    defeasible_rules: Iterable[str],
    children: Sequence["Argument"],
    include_children: bool = True,
) -> Tuple:
    child_keys = (
        tuple(sorted(_argument_key(c) for c in children)) if include_children else ()
    )
    return (
        str(conclusion),
        tuple(sorted(str(p) for p in premises)),
        tuple(sorted(str(p) for p in ordinary_premises)),
        top_rule.name if top_rule is not None else None,
        tuple(sorted(defeasible_rules)),
        child_keys,
    )


def _argument_key(argument: "Argument") -> Tuple:
    return _canonical_key(
        argument.conclusion,
        argument.premises,
        argument.ordinary_premises,
        argument.top_rule,
        argument.defeasible_rules,
        argument.children,
    )


@dataclass(frozen=True)
class Argument:
    """A finite ASPIC+ argument tree.

    ``subarguments`` includes the argument itself, following the ASPIC+
    convention used for attack discovery.
    """

    conclusion: Literal
    premises: FrozenSet[Literal] = field(default_factory=frozenset)
    ordinary_premises: FrozenSet[Literal] = field(default_factory=frozenset)
    children: Tuple["Argument", ...] = ()
    top_rule: Optional[Rule] = None
    rules: FrozenSet[Rule] = field(default_factory=frozenset)
    defeasible_rules: FrozenSet[str] = field(default_factory=frozenset)
    last_defeasible_rules: FrozenSet[str] = field(default_factory=frozenset)
    depth: int = 0
    id: str = field(default="", compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "conclusion", Literal(self.conclusion))
        object.__setattr__(self, "premises", frozenset(Literal(p) for p in self.premises))
        object.__setattr__(
            self,
            "ordinary_premises",
            frozenset(Literal(p) for p in self.ordinary_premises),
        )
        object.__setattr__(self, "children", tuple(self.children))
        object.__setattr__(self, "rules", frozenset(self.rules))
        object.__setattr__(
            self, "defeasible_rules", frozenset(str(r) for r in self.defeasible_rules)
        )
        object.__setattr__(
            self,
            "last_defeasible_rules",
            frozenset(str(r) for r in self.last_defeasible_rules),
        )
        if not self.id:
            key = _argument_key(self)
            object.__setattr__(
                self, "id", "A" + sha1(repr(key).encode("utf-8")).hexdigest()[:12]
            )

    @property
    def subarguments(self) -> Tuple["Argument", ...]:
        result: List[Argument] = [self]
        for child in self.children:
            result.extend(child.subarguments)
        return tuple(result)

    @property
    def is_strict(self) -> bool:
        return not self.defeasible_rules

    @property
    def is_firm(self) -> bool:
        return not self.ordinary_premises

    @property
    def structure(self) -> str:
        if self.top_rule is None:
            return str(self.conclusion)
        arrow = "->" if self.top_rule.is_strict else "=>"
        body = ", ".join(c.structure for c in self.children)
        return f"[{body}] {arrow} {self.conclusion}"

    def __repr__(self) -> str:
        rule = self.top_rule.name if self.top_rule is not None else "premise"
        return f"Argument({self.id}, {self.conclusion}, {rule})"


class ArgumentBuilder:
    """Fixpoint builder for all finite arguments of a theory."""

    def __init__(self, knowledge_base: KnowledgeBase, rules: Iterable[Rule]) -> None:
        self.knowledge_base = knowledge_base
        self.rules = tuple(sorted(rules, key=lambda r: (r.name, r.kind)))
        names = [r.name for r in self.rules]
        if len(names) != len(set(names)):
            raise ValueError("rule names must be unique")
        self.cycle_detected = False
        self.limit_reached = False
        self.complete = True
        self.incomplete_reason = ""
        self.last_policy = "reject"

    def _make_premise_argument(self, literal: Literal, ordinary: bool) -> Argument:
        return Argument(
            conclusion=literal,
            premises={literal},
            ordinary_premises={literal} if ordinary else set(),
            children=(),
            top_rule=None,
            rules=set(),
            defeasible_rules=set(),
            last_defeasible_rules=set(),
            depth=0,
        )

    def build(
        self,
        cycle_policy: str = "reject",
        max_depth: int = 64,
        max_arguments: int = 10000,
        max_candidates: int = 200000,
    ) -> List[Argument]:
        if cycle_policy not in ("reject", "quotient", "unroll"):
            raise ValueError("cycle_policy must be 'reject', 'quotient' or 'unroll'")
        if max_depth < 0 or max_arguments <= 0 or max_candidates <= 0:
            raise ValueError("limits must be positive (max_depth may be zero)")

        self.cycle_detected = False
        self.limit_reached = False
        self.complete = True
        self.incomplete_reason = ""
        self.last_policy = cycle_policy
        include_children = cycle_policy != "quotient"

        pools: Dict[Literal, List[Argument]] = {}
        seen: Dict[Tuple, Argument] = {}
        candidates = 0

        def add(argument: Argument) -> bool:
            nonlocal candidates
            key = _canonical_key(
                argument.conclusion,
                argument.premises,
                argument.ordinary_premises,
                argument.top_rule,
                argument.defeasible_rules,
                argument.children,
                include_children=include_children,
            )
            if key in seen:
                return False
            seen[key] = argument
            pools.setdefault(argument.conclusion, []).append(argument)
            if len(seen) > max_arguments:
                self.limit_reached = True
                self.complete = False
                self.incomplete_reason = f"max_arguments={max_arguments} exceeded"
                raise ArgumentConstructionLimit(
                    f"argument construction exceeded max_arguments={max_arguments}; "
                    "no complete result is available"
                )
            return True

        for literal in sorted(self.knowledge_base.axioms):
            add(self._make_premise_argument(literal, ordinary=False))
        for literal in sorted(self.knowledge_base.premises):
            add(self._make_premise_argument(literal, ordinary=True))

        changed = True
        while changed:
            changed = False
            for rule in self.rules:
                child_pools = [sorted(pools.get(a, []), key=lambda a: a.id) for a in rule.antecedents]
                if any(not pool for pool in child_pools):
                    continue
                choices = product(*child_pools) if child_pools else [()]
                for children in choices:
                    candidates += 1
                    if candidates > max_candidates:
                        self.limit_reached = True
                        self.complete = False
                        self.incomplete_reason = (
                            f"max_candidates={max_candidates} exceeded"
                        )
                        raise ArgumentConstructionLimit(
                            f"argument construction exceeded max_candidates={max_candidates}; "
                            "no complete result is available"
                        )
                    cycle = any(rule in child.rules for child in children)
                    if cycle:
                        self.cycle_detected = True
                        if cycle_policy == "reject":
                            self.complete = False
                            self.incomplete_reason = (
                                "cyclic derivation detected (policy=reject)"
                            )
                            raise CyclicArgumentError(
                                f"cyclic derivation detected while applying rule {rule.name}"
                            )
                    depth = 1 + max((c.depth for c in children), default=-1)
                    if depth > max_depth:
                        self.limit_reached = True
                        self.complete = False
                        self.incomplete_reason = (
                            f"max_depth={max_depth} exceeded (policy={cycle_policy})"
                        )
                        raise ArgumentConstructionLimit(
                            f"argument construction exceeded max_depth={max_depth}; "
                            "no complete result is available"
                        )
                    premises = frozenset().union(*(c.premises for c in children))
                    ordinary = frozenset().union(
                        *(c.ordinary_premises for c in children)
                    )
                    rules = frozenset().union(*(c.rules for c in children)) | {rule}
                    defeasible = frozenset().union(
                        *(c.defeasible_rules for c in children)
                    )
                    if rule.is_defeasible:
                        defeasible |= {rule.name}
                        ldr = frozenset({rule.name})
                    else:
                        ldr = frozenset().union(
                            *(c.last_defeasible_rules for c in children)
                        )
                    argument = Argument(
                        conclusion=rule.consequent,
                        premises=premises,
                        ordinary_premises=ordinary,
                        children=tuple(sorted(children, key=lambda a: a.id)),
                        top_rule=rule,
                        rules=rules,
                        defeasible_rules=defeasible,
                        last_defeasible_rules=ldr,
                        depth=depth,
                    )
                    if add(argument):
                        changed = True

        if self.cycle_detected and cycle_policy in ("quotient", "unroll"):
            self.complete = False
            self.incomplete_reason = (
                "cyclic derivation collapsed/bounded "
                f"(policy={cycle_policy}, experimental approximation)"
            )

        return sorted(seen.values(), key=lambda a: a.id)

    def build_result(self, **kwargs: Any) -> ArgumentConstructionResult:
        """Build arguments and return an explicit completeness record."""
        arguments = self.build(**kwargs)
        return ArgumentConstructionResult(
            arguments=tuple(arguments),
            complete=self.complete,
            cycle_detected=self.cycle_detected,
            limit_reached=self.limit_reached,
            policy=self.last_policy,
            reason=self.incomplete_reason,
        )

    def diagnostics(self) -> Dict[str, Any]:
        return {
            "complete": self.complete,
            "cycle_detected": self.cycle_detected,
            "limit_reached": self.limit_reached,
            "policy": self.last_policy,
            "reason": self.incomplete_reason,
        }
