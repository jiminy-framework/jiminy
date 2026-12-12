## @file theory.py
## @brief ASPIC+ argumentation theory and abstract framework bridge.

"""ASPIC+ argumentation theory and abstract-framework bridge."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Tuple

from . import backends as backends_module
from . import semantics as dung
from .arguments import Argument, ArgumentBuilder
from .attacks import Attack, Defeat, find_attacks, resolve_defeats
from .language import Contrariness, KnowledgeBase, Literal, Rule, StrictRule
from .preferences import PreferenceRelation


def transposition_closure(
    rules: Iterable[Rule],
    max_generated: int = 1000,
    reserved_names: Optional[Iterable[str]] = None,
) -> Tuple[Tuple[Rule, ...], List[Dict[str, Any]], bool]:
    """Close a set of strict rules under transposition.

    For each strict rule ``a1,...,an -> c`` and each antecedent ``ai`` this
    generates ``(a1,...,a_{i-1},a_{i+1},...,an,-c) -> -ai`` (Modgil & Prakken
    2014, transposition closure).  Generated rules are strict and receive
    fresh names.  The closure is iterated to a fixed point; a limit raises
    ``ValueError`` rather than returning a partial closure.

    Returns ``(rules, provenance, complete)`` where ``provenance`` records the
    source rule and generated name for every new rule.
    """
    if max_generated <= 0:
        raise ValueError("max_generated must be positive")
    materialized = tuple(rules)
    strict = [r for r in materialized if r.is_strict]
    other = [r for r in materialized if not r.is_strict]
    reserved = set(reserved_names or ())
    reserved.update(r.name for r in materialized)

    existing = {(frozenset(r.antecedents), r.consequent) for r in strict}
    generated: List[Rule] = []
    provenance: List[Dict[str, Any]] = []
    queue = list(strict)
    index = 0
    while index < len(queue):
        rule = queue[index]
        index += 1
        for position, antecedent in enumerate(rule.antecedents):
            antecedents = (set(rule.antecedents) - {antecedent}) | {
                rule.consequent.negated
            }
            consequent = antecedent.negated
            key = (frozenset(antecedents), consequent)
            if key in existing:
                continue
            if len(generated) >= max_generated:
                raise ValueError(
                    f"transposition closure exceeded max_generated={max_generated}; "
                    "no complete closure is available"
                )
            base = f"{rule.name}__t{position}"
            name = base
            suffix = 1
            while name in reserved:
                name = f"{base}_{suffix}"
                suffix += 1
            reserved.add(name)
            new_rule = StrictRule(
                name,
                sorted(str(a) for a in antecedents),
                str(consequent),
                description=f"transposition of {rule.name} on {antecedent}",
            )
            existing.add(key)
            generated.append(new_rule)
            provenance.append(
                {
                    "name": name,
                    "source_rule": rule.name,
                    "antecedent": str(antecedent),
                    "antecedents": sorted(str(a) for a in antecedents),
                    "consequent": str(consequent),
                }
            )
            queue.append(new_rule)
    return tuple(other) + tuple(strict) + tuple(generated), provenance, True


def _as_contrariness(value: Any) -> Contrariness:
    if value is None:
        return Contrariness()
    if isinstance(value, Contrariness):
        return value
    if isinstance(value, Mapping):
        return Contrariness.from_mapping(value)
    return Contrariness(value)


def _as_preference(value: Any) -> PreferenceRelation:
    if value is None:
        return PreferenceRelation()
    if isinstance(value, PreferenceRelation):
        return value
    return PreferenceRelation(value)


@dataclass(frozen=True)
class ArgumentationFramework:
    """The abstract framework induced by a structured ASPIC+ theory."""

    arguments: Tuple[Argument, ...] = ()
    attacks: Tuple[Attack, ...] = ()
    defeats: Tuple[Defeat, ...] = ()
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "arguments", tuple(sorted(self.arguments, key=lambda a: a.id)))
        object.__setattr__(self, "attacks", tuple(sorted(self.attacks, key=lambda a: a.id)))
        object.__setattr__(self, "defeats", tuple(sorted(self.defeats, key=lambda d: d.id)))
        object.__setattr__(self, "metadata", dict(self.metadata))

    @property
    def by_id(self) -> Dict[str, Argument]:
        return {a.id: a for a in self.arguments}

    @property
    def adjacency(self) -> Dict[str, set]:
        result: Dict[str, set] = {a.id: set() for a in self.arguments}
        for defeat in self.defeats:
            result[defeat.attacker.id].add(defeat.target.id)
        return result

    @property
    def attack_adjacency(self) -> Dict[str, set]:
        result: Dict[str, set] = {a.id: set() for a in self.arguments}
        for attack in self.attacks:
            result[attack.attacker.id].add(attack.target.id)
        return result

    def to_dict(self) -> Dict[str, Any]:
        return {
            "arguments": [
                {
                    "id": a.id,
                    "conclusion": str(a.conclusion),
                    "premises": sorted(str(p) for p in a.premises),
                    "ordinary_premises": sorted(str(p) for p in a.ordinary_premises),
                    "top_rule": (
                        {
                            "name": a.top_rule.name,
                            "kind": a.top_rule.kind,
                            "antecedents": [str(x) for x in a.top_rule.antecedents],
                            "consequent": str(a.top_rule.consequent),
                        }
                        if a.top_rule is not None
                        else None
                    ),
                    "defeasible_rules": sorted(a.defeasible_rules),
                    "last_defeasible_rules": sorted(a.last_defeasible_rules),
                    "subarguments": sorted(s.id for s in a.subarguments),
                    "is_strict": a.is_strict,
                    "is_firm": a.is_firm,
                    "structure": a.structure,
                }
                for a in self.arguments
            ],
            "attacks": [
                {
                    "id": x.id,
                    "attacker": x.attacker.id,
                    "target": x.target.id,
                    "witness": x.witness.id,
                    "kind": x.kind,
                    "element": x.element,
                    "preference_independent": x.preference_independent,
                }
                for x in self.attacks
            ],
            "defeats": [
                {
                    "id": d.id,
                    "attack": d.attack.id,
                    "attacker": d.attacker.id,
                    "target": d.target.id,
                    "kind": d.kind,
                    "reason": d.reason,
                    "preference": d.preference,
                }
                for d in self.defeats
            ],
            "metadata": dict(self.metadata),
        }

    def to_dot(self) -> str:
        def escape(value: Any) -> str:
            return str(value).replace("\\", "\\\\").replace('"', '\\"')

        lines = ["digraph ASPIC {", "  rankdir=LR;", "  node [shape=box];"]
        for a in self.arguments:
            label = escape(a.id) + "\\n" + escape(a.conclusion)
            lines.append(f'  "{escape(a.id)}" [label="{label}"];')
        for d in self.defeats:
            lines.append(
                f'  "{escape(d.attacker.id)}" -> "{escape(d.target.id)}" '
                f'[label="{escape(d.kind)}", color="black"];'
            )
        lines.append("}")
        return "\n".join(lines)

    def __len__(self) -> int:
        return len(self.arguments)


@dataclass(frozen=True)
class AcceptanceResult:
    semantics: str
    extensions: Tuple[FrozenSet[Argument], ...]
    skeptical_arguments: FrozenSet[Argument]
    credulous_arguments: FrozenSet[Argument]
    skeptical_conclusions: FrozenSet[Literal]
    credulous_conclusions: FrozenSet[Literal]
    status: Mapping[str, str]
    conclusion_status: Mapping[str, str]
    no_extensions: bool = False

    @property
    def extensions_exist(self) -> bool:
        return not self.no_extensions

    @property
    def accepted_arguments(self) -> FrozenSet[Argument]:
        return self.skeptical_arguments

    def is_skeptically_accepted(self, value: Any) -> bool:
        if isinstance(value, Argument):
            return value in self.skeptical_arguments
        return Literal(value) in self.skeptical_conclusions

    def is_credulously_accepted(self, value: Any) -> bool:
        if isinstance(value, Argument):
            return value in self.credulous_arguments
        return Literal(value) in self.credulous_conclusions

    def is_vacuously_skeptically_accepted(self, value: Any) -> bool:
        """Skeptical acceptance under the vacuous-truth convention.

        If the selected semantics yields no extensions, the intersection of
        the extension family is conventionally the universal set.  This method
        makes that convention explicit; ``is_skeptically_accepted`` keeps the
        engineering convention (nothing accepted when no extension exists).
        """
        if not self.no_extensions:
            return self.is_skeptically_accepted(value)
        return True


class ArgumentationTheory:
    """A finite ASPIC+ theory with construction, defeat and semantics."""

    def __init__(
        self,
        knowledge_base: KnowledgeBase,
        rules: Iterable[Rule],
        contrariness: Any = None,
        rule_preferences: Any = None,
        premise_preferences: Any = None,
        metadata: Optional[Mapping[str, Any]] = None,
        description: str = "",
        transposition: bool = False,
        transposition_limit: int = 1000,
    ) -> None:
        self.knowledge_base = knowledge_base
        materialized = tuple(rules)

        object_literals = set(knowledge_base.all())
        for rule in materialized:
            object_literals.update(rule.antecedents)
            object_literals.add(rule.consequent)

        self.transposition_enabled = bool(transposition)
        self.transposition_provenance: List[Dict[str, Any]] = []
        self.transposition_complete = True
        if transposition:
            materialized, self.transposition_provenance, self.transposition_complete = (
                transposition_closure(
                    materialized,
                    max_generated=transposition_limit,
                    reserved_names={str(x) for x in object_literals}
                    | {r.name for r in materialized},
                )
            )

        self.rules = tuple(sorted(materialized, key=lambda r: (r.name, r.kind)))
        names = [r.name for r in self.rules]
        if len(names) != len(set(names)):
            raise ValueError("rule names must be unique")

        for rule in self.rules:
            object_literals.update(rule.antecedents)
            object_literals.add(rule.consequent)
        collision = {r.name for r in self.rules} & {str(x) for x in object_literals}
        if collision:
            raise ValueError(
                "rule names must not collide with object literals: "
                + ", ".join(sorted(collision))
            )

        self.contrariness = _as_contrariness(contrariness)
        self.rule_preferences = _as_preference(rule_preferences)
        self.premise_preferences = _as_preference(premise_preferences)
        self.metadata = dict(metadata or {})
        if self.transposition_provenance:
            self.metadata.setdefault("transposition", {})
            self.metadata["transposition"] = {
                "enabled": True,
                "complete": self.transposition_complete,
                "generated": list(self.transposition_provenance),
            }
        self.description = str(description or "")

    @property
    def strict_rules(self) -> Tuple[Rule, ...]:
        return tuple(r for r in self.rules if r.is_strict)

    @property
    def defeasible_rules(self) -> Tuple[Rule, ...]:
        return tuple(r for r in self.rules if r.is_defeasible)

    @property
    def language(self) -> FrozenSet[Literal]:
        """The object language, closed under classical negation.

        Defeasible rule names are atoms of the language (ASPIC+'s naming
        convention); strict rule names are implementation identifiers and are
        included for completeness of the explicit contrary relation.
        """
        literals = set(self.knowledge_base.all())
        for rule in self.rules:
            literals.update(rule.antecedents)
            literals.add(rule.consequent)
            literals.add(Literal(rule.name))
        for source, target in self.contrariness.pairs:
            literals.add(Literal(source))
            literals.add(Literal(target))
        for literal in list(literals):
            literals.add(literal.negated)
        return frozenset(literals)

    def contrary(self, value: str) -> FrozenSet[str]:
        return self.contrariness.of(value)

    def build_arguments(self, **kwargs: Any) -> List[Argument]:
        return ArgumentBuilder(self.knowledge_base, self.rules).build(**kwargs)

    def attacks(
        self,
        arguments: Optional[Sequence[Argument]] = None,
        rebut: str = "restricted",
    ) -> List[Attack]:
        if arguments is None:
            arguments = self.build_arguments()
        return find_attacks(arguments, self.contrariness, rebut=rebut)

    def defeats(
        self,
        arguments: Optional[Sequence[Argument]] = None,
        attacks: Optional[Sequence[Attack]] = None,
        ordering: str = "last_link",
        comparison: str = "elitist",
        undercut_independent: bool = True,
        rebut: str = "restricted",
    ) -> List[Defeat]:
        if arguments is None:
            arguments = self.build_arguments()
        if attacks is None:
            attacks = self.attacks(arguments, rebut=rebut)
        return resolve_defeats(
            attacks,
            self.rule_preferences,
            self.premise_preferences,
            ordering=ordering,
            comparison=comparison,
            undercut_independent=undercut_independent,
        )

    def framework(
        self,
        arguments: Optional[Sequence[Argument]] = None,
        ordering: str = "last_link",
        comparison: str = "elitist",
        undercut_independent: bool = True,
        rebut: str = "restricted",
        **build_kwargs: Any,
    ) -> ArgumentationFramework:
        if arguments is None:
            arguments = self.build_arguments(**build_kwargs)
        attacks = self.attacks(arguments, rebut=rebut)
        defeats = self.defeats(
            arguments,
            attacks=attacks,
            ordering=ordering,
            comparison=comparison,
            undercut_independent=undercut_independent,
        )
        return ArgumentationFramework(
            arguments=tuple(arguments),
            attacks=tuple(attacks),
            defeats=tuple(defeats),
            metadata=self.metadata,
        )

    def is_conflict_free(self, S: Iterable[Argument], defeats: Iterable[Defeat]) -> bool:
        return dung.conflict_free(S, defeats)

    def is_admissible(
        self,
        S: Iterable[Argument],
        arguments: Sequence[Argument],
        defeats: Iterable[Defeat],
    ) -> bool:
        return dung.admissible(S, arguments, defeats)

    def extensions(
        self,
        semantics: str,
        arguments: Optional[Sequence[Argument]] = None,
        defeats: Optional[Sequence[Defeat]] = None,
        max_subsets: int = 1_000_000,
        ordering: str = "last_link",
        comparison: str = "elitist",
        undercut_independent: bool = True,
        rebut: str = "restricted",
        backend: str = "reference",
        **build_kwargs: Any,
    ) -> List[FrozenSet[Argument]]:
        if arguments is None:
            arguments = self.build_arguments(**build_kwargs)
        if defeats is None:
            defeats = self.defeats(
                arguments,
                ordering=ordering,
                comparison=comparison,
                undercut_independent=undercut_independent,
                rebut=rebut,
            )
        return backends_module.compute_extensions(
            backend,
            semantics,
            arguments,
            defeats,
            max_subsets=max_subsets,
        )

    def conflict_free_sets(self, **kwargs: Any) -> List[FrozenSet[Argument]]:
        return self.extensions("conflict_free", **kwargs)

    def admissible_sets(self, **kwargs: Any) -> List[FrozenSet[Argument]]:
        return self.extensions("admissible", **kwargs)

    def complete_extensions(self, **kwargs: Any) -> List[FrozenSet[Argument]]:
        return self.extensions("complete", **kwargs)

    def grounded_extension(self, **kwargs: Any) -> FrozenSet[Argument]:
        return self.extensions("grounded", **kwargs)[0]

    def preferred_extensions(self, **kwargs: Any) -> List[FrozenSet[Argument]]:
        return self.extensions("preferred", **kwargs)

    def stable_extensions(self, **kwargs: Any) -> List[FrozenSet[Argument]]:
        return self.extensions("stable", **kwargs)

    def naive_extensions(self, **kwargs: Any) -> List[FrozenSet[Argument]]:
        return self.extensions("naive", **kwargs)

    def acceptance(
        self,
        semantics: str,
        arguments: Optional[Sequence[Argument]] = None,
        defeats: Optional[Sequence[Defeat]] = None,
        max_subsets: int = 1_000_000,
        ordering: str = "last_link",
        comparison: str = "elitist",
        undercut_independent: bool = True,
        rebut: str = "restricted",
        backend: str = "reference",
        **build_kwargs: Any,
    ) -> AcceptanceResult:
        if arguments is None:
            arguments = self.build_arguments(**build_kwargs)
        exts = self.extensions(
            semantics,
            arguments=arguments,
            defeats=defeats,
            max_subsets=max_subsets,
            ordering=ordering,
            comparison=comparison,
            undercut_independent=undercut_independent,
            rebut=rebut,
            backend=backend,
        )
        arguments = tuple(arguments)
        if exts:
            skeptical_args = frozenset.intersection(*exts)
            credulous_args = frozenset.union(*exts)
        else:
            skeptical_args = frozenset()
            credulous_args = frozenset()

        all_conclusions = {a.conclusion for a in arguments}
        skeptical_conclusions = frozenset(
            c
            for c in all_conclusions
            if exts and all(any(a.conclusion == c for a in e) for e in exts)
        )
        credulous_conclusions = frozenset(
            c
            for c in all_conclusions
            if any(any(a.conclusion == c for a in e) for e in exts)
        )

        status: Dict[str, str] = {}
        conclusion_status: Dict[str, str] = {}
        for a in arguments:
            if not exts:
                status[a.id] = "UNDECIDED"
            else:
                count = sum(1 for e in exts if a in e)
                status[a.id] = (
                    "IN" if count == len(exts) else "OUT" if count == 0 else "UNDECIDED"
                )
        for c in all_conclusions:
            if not exts:
                conclusion_status[str(c)] = "UNDECIDED"
            else:
                count = sum(1 for e in exts if any(a.conclusion == c for a in e))
                conclusion_status[str(c)] = (
                    "IN" if count == len(exts) else "OUT" if count == 0 else "UNDECIDED"
                )

        return AcceptanceResult(
            semantics=semantics,
            extensions=tuple(exts),
            skeptical_arguments=skeptical_args,
            credulous_arguments=credulous_args,
            skeptical_conclusions=skeptical_conclusions,
            credulous_conclusions=credulous_conclusions,
            status=status,
            conclusion_status=conclusion_status,
            no_extensions=not exts,
        )

    def _strict_closure(self, seed: Iterable[Literal]) -> FrozenSet[Literal]:
        closure = set(Literal(x) for x in seed)
        changed = True
        while changed:
            changed = False
            for rule in self.strict_rules:
                if all(a in closure for a in rule.antecedents) and rule.consequent not in closure:
                    closure.add(rule.consequent)
                    changed = True
        return frozenset(closure)

    def rationality_postulates(
        self, extension: Iterable[Argument], semantics: Optional[str] = None
    ) -> Dict[str, Any]:
        ext = set(extension)
        conclusions = {a.conclusion for a in ext}

        subargument_closure = all(s in ext for a in ext for s in a.subarguments)
        strict_closure_set = self._strict_closure(conclusions)
        strict_closure = strict_closure_set <= conclusions

        direct_consistency = not any(
            self.contrariness.is_contrary(a.conclusion, b.conclusion)
            for a in ext
            for b in ext
        )
        indirect_consistency = not any(
            self.contrariness.is_contrary(a, b)
            for a in strict_closure_set
            for b in strict_closure_set
        )

        strict_rule_keys = {
            (frozenset(r.antecedents), r.consequent) for r in self.strict_rules
        }
        transposition_closed = True
        for rule in self.strict_rules:
            for antecedent in rule.antecedents:
                transposed = (
                    set(rule.antecedents) - {antecedent}
                ) | {rule.consequent.negated}
                key = (frozenset(transposed), antecedent.negated)
                if key not in strict_rule_keys:
                    transposition_closed = False
                    break
            if not transposition_closed:
                break

        kb_consistent = not any(
            self.contrariness.is_contrary(a, b)
            for a in self.knowledge_base.all()
            for b in self.knowledge_base.all()
        )

        postulates = {
            "subargument_closure": subargument_closure,
            "strict_closure": strict_closure,
            "direct_consistency": direct_consistency,
            "indirect_consistency": indirect_consistency,
        }
        preconditions = {
            "strict_rules_closed_under_transposition": transposition_closed,
            "knowledge_base_consistent": kb_consistent,
            "preferences_empty": not self.rule_preferences.pairs
            and not self.premise_preferences.pairs,
        }
        return {
            "semantics": semantics,
            "extension": sorted(a.id for a in ext),
            "postulates": postulates,
            "preconditions": preconditions,
            "all_hold": all(postulates.values()),
        }

    def rationality_postulates_all(
        self, semantics: str = "preferred", **kwargs: Any
    ) -> Dict[str, Any]:
        """Check the postulates for every computed extension.

        This is stronger than checking one extension: it reports, per
        postulate, whether it holds for all extensions of the selected
        semantics.  It remains an empirical check over a finite theory, not a
        mathematical proof that a class of theories satisfies the postulate.
        """
        exts = self.extensions(semantics, **kwargs)
        reports = [self.rationality_postulates(ext, semantics) for ext in exts]
        postulate_names = (
            "subargument_closure",
            "strict_closure",
            "direct_consistency",
            "indirect_consistency",
        )
        holds_for_all = {
            name: bool(reports) and all(r["postulates"][name] for r in reports)
            for name in postulate_names
        }
        precondition_names = (
            "strict_rules_closed_under_transposition",
            "knowledge_base_consistent",
            "preferences_empty",
        )
        preconditions = {
            name: bool(reports) and all(r["preconditions"][name] for r in reports)
            for name in precondition_names
        }
        return {
            "semantics": semantics,
            "extension_count": len(exts),
            "no_extensions": not exts,
            "reports": reports,
            "postulates_hold_for_all_extensions": holds_for_all,
            "all_hold_for_all_extensions": bool(reports)
            and all(holds_for_all.values()),
            "preconditions": preconditions,
        }

    def postulate_holds_for_all_extensions(
        self, postulate: str, semantics: str = "preferred", **kwargs: Any
    ) -> bool:
        valid = {
            "subargument_closure",
            "strict_closure",
            "direct_consistency",
            "indirect_consistency",
        }
        if postulate not in valid:
            raise ValueError(
                "postulate must be one of " + ", ".join(sorted(valid))
            )
        report = self.rationality_postulates_all(semantics, **kwargs)
        return report["postulates_hold_for_all_extensions"][postulate]

    def all_conflict_free_sets(self, **kwargs: Any) -> List[FrozenSet[Argument]]:
        """Return every conflict-free set (not only the maximal ones)."""
        arguments = kwargs.pop("arguments", None)
        defeats = kwargs.pop("defeats", None)
        max_subsets = kwargs.pop("max_subsets", 1_000_000)
        if arguments is None:
            arguments = self.build_arguments(**kwargs)
        if defeats is None:
            defeats = self.defeats(arguments)
        return dung.all_conflict_free_sets(
            arguments, defeats, max_subsets=max_subsets
        )
