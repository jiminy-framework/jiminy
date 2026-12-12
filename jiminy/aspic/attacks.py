## @file attacks.py
## @brief ASPIC+ attacks, witnesses and defeat resolution.

"""ASPIC+ attack discovery and preference-based defeat resolution."""

from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha1
from typing import Dict, Iterable, List, Optional, Tuple

from .arguments import Argument
from .language import Contrariness
from .preferences import PreferenceRelation, is_weaker


@dataclass(frozen=True)
class Attack:
    """An attack of ``attacker`` on ``target`` via a specific ``witness``."""

    attacker: Argument
    target: Argument
    witness: Argument
    kind: str
    element: str
    preference_independent: bool = False
    id: str = field(default="", compare=False)

    def __post_init__(self) -> None:
        if self.kind not in ("undermine", "rebut", "undercut"):
            raise ValueError("attack kind must be undermine, rebut or undercut")
        object.__setattr__(self, "element", str(self.element))
        if not self.id:
            key = (
                self.attacker.id,
                self.target.id,
                self.witness.id,
                self.kind,
                self.element,
                self.preference_independent,
            )
            object.__setattr__(
                self, "id", "X" + sha1(repr(key).encode("utf-8")).hexdigest()[:12]
            )

    def __repr__(self) -> str:
        return (
            f"Attack({self.attacker.conclusion} {self.kind} "
            f"{self.target.conclusion} via {self.witness.conclusion})"
        )


@dataclass(frozen=True)
class Defeat:
    """A successful attack under the selected preference ordering."""

    attack: Attack
    reason: str
    preference: Optional[str] = None
    id: str = field(default="", compare=False)

    def __post_init__(self) -> None:
        if not self.id:
            key = (self.attack.id, self.reason, self.preference)
            object.__setattr__(
                self, "id", "D" + sha1(repr(key).encode("utf-8")).hexdigest()[:12]
            )

    @property
    def attacker(self) -> Argument:
        return self.attack.attacker

    @property
    def target(self) -> Argument:
        return self.attack.target

    @property
    def kind(self) -> str:
        return self.attack.kind

    def __repr__(self) -> str:
        return (
            f"Defeat({self.attacker.conclusion} -> {self.target.conclusion}, "
            f"{self.kind})"
        )


def find_attacks(
    arguments: Iterable[Argument],
    contrariness: Contrariness,
    rebut: str = "restricted",
) -> List[Attack]:
    """Find undermining, rebutting and undercutting attacks.

    Following Modgil & Prakken (2014) Definition 8, an attack on a witness
    ``B0`` of ``B`` occurs when ``Conc(A)`` is a contrary (or contradictory) of
    the attacked element:

    - undermining: ``Conc(A) in \\overline{phi}`` for an ordinary premise ``phi``;
    - rebutting: ``Conc(A) in \\overline{Conc(B0)}`` where ``B0`` has a
      defeasible top rule (restricted) or is defeasible (unrestricted);
    - undercutting: ``Conc(A) in \\overline{n(r)}`` for a defeasible rule ``r``.

    Preference-independent attacks are undercuts, contrary-rebuts and
    contrary-undermines (Definition 9).  Contradictory rebuts/undermines are
    preference-dependent.

    ``rebut='restricted'`` attacks only defeasible top-rule conclusions.
    ``rebut='unrestricted'`` also allows rebuttals of defeasible subarguments
    whose top rule is strict.
    """
    if rebut not in ("restricted", "unrestricted"):
        raise ValueError("rebut must be 'restricted' or 'unrestricted'")

    arguments = tuple(arguments)
    found: Dict[Tuple[str, str, str, str, str], Attack] = {}

    def add(
        attacker: Argument,
        target: Argument,
        witness: Argument,
        kind: str,
        element: str,
        independent: bool,
    ) -> None:
        key = (attacker.id, target.id, witness.id, kind, element)
        if key not in found:
            found[key] = Attack(
                attacker=attacker,
                target=target,
                witness=witness,
                kind=kind,
                element=element,
                preference_independent=independent,
            )

    for attacker in arguments:
        for target in arguments:
            for witness in target.subarguments:
                if witness.top_rule is None:
                    if witness.ordinary_premises and contrariness.is_contrary(
                        witness.conclusion, attacker.conclusion
                    ):
                        # Definition 8: Conc(A) in \overline{phi}.  A contrary
                        # attack is preference-independent; a contradictory
                        # attack is preference-dependent (Definition 9).
                        independent = not contrariness.is_contradictory(
                            witness.conclusion, attacker.conclusion
                        )
                        add(
                            attacker,
                            target,
                            witness,
                            "undermine",
                            str(witness.conclusion),
                            independent,
                        )
                    continue

                if witness.top_rule.is_defeasible:
                    if contrariness.is_contrary(
                        witness.top_rule.name, attacker.conclusion
                    ):
                        add(
                            attacker,
                            target,
                            witness,
                            "undercut",
                            witness.top_rule.name,
                            True,
                        )
                    if contrariness.is_contrary(
                        witness.conclusion, attacker.conclusion
                    ):
                        independent = not contrariness.is_contradictory(
                            witness.conclusion, attacker.conclusion
                        )
                        add(
                            attacker,
                            target,
                            witness,
                            "rebut",
                            str(witness.conclusion),
                            independent,
                        )
                elif rebut == "unrestricted" and witness.defeasible_rules:
                    if contrariness.is_contrary(
                        witness.conclusion, attacker.conclusion
                    ):
                        independent = not contrariness.is_contradictory(
                            witness.conclusion, attacker.conclusion
                        )
                        add(
                            attacker,
                            target,
                            witness,
                            "rebut",
                            str(witness.conclusion),
                            independent,
                        )

    return sorted(found.values(), key=lambda a: a.id)


def resolve_defeats(
    attacks: Iterable[Attack],
    rule_preferences: PreferenceRelation,
    premise_preferences: PreferenceRelation,
    ordering: str = "last_link",
    comparison: str = "elitist",
    undercut_independent: bool = True,
) -> List[Defeat]:
    """Resolve attacks into defeats using ASPIC+ preference orderings.

    Definition 9 of Modgil & Prakken (2014): undercuts, contrary-rebuts and
    contrary-undermines are preference-independent and always defeat.  Other
    attacks are preference-dependent and defeat iff the attacker is not
    strictly weaker than the attacked subargument ``B0``.

    ``undercut_independent=False`` is a documented experimental variant that
    resolves undercuts through preferences as well.  Contrary attacks remain
    preference-independent.
    """
    defeats: List[Defeat] = []
    for attack in attacks:
        if attack.kind == "undercut":
            if undercut_independent:
                defeats.append(
                    Defeat(
                        attack=attack,
                        reason="undercutting attack is independent of preference",
                    )
                )
                continue
        elif attack.preference_independent:
            defeats.append(
                Defeat(
                    attack=attack,
                    reason="contrary attack is independent of preference",
                )
            )
            continue

        weaker = is_weaker(
            attack.attacker,
            attack.witness,
            rule_preferences,
            premise_preferences,
            ordering=ordering,
            comparison=comparison,
        )
        if not weaker:
            defeats.append(
                Defeat(
                    attack=attack,
                    reason="attacker is not weaker than the attacked subargument",
                    preference=f"{ordering}/{comparison}/not-weaker",
                )
            )
    return sorted(defeats, key=lambda d: d.id)
