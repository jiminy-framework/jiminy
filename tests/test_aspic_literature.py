"""Reproductions of published ASPIC+ examples.

The first example is adapted from Garcia, Prakken & Simari's comparison paper
(Example 1), which itself uses the ASPIC+ running example. The second is the
classic Nixon diamond, a standard defeasible-argumentation example.
"""

from jiminy.aspic.attacks import find_attacks, resolve_defeats
from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase, StrictRule
from jiminy.aspic.preferences import PreferenceRelation
from jiminy.aspic.theory import ArgumentationTheory


def test_garcia_prakken_simari_example_arguments_and_attacks():
    kb = KnowledgeBase(axioms={"p", "u", "x"})
    rules = [
        DefeasibleRule("d1", ["p"], "q"),
        DefeasibleRule("d2", [], "t"),
        DefeasibleRule("d3", ["v", "x"], "-t"),
        StrictRule("s1", ["p", "q"], "r"),
        StrictRule("s2", ["t"], "-q"),
        StrictRule("s3", ["u"], "v"),
    ]
    theory = ArgumentationTheory(
        kb,
        rules,
        contrariness=Contrariness(
            [("q", "-q"), ("-q", "q"), ("t", "-t"), ("-t", "t")]
        ),
    )
    args = theory.build_arguments()
    conclusions = {str(a.conclusion) for a in args}
    assert {"p", "u", "x", "q", "t", "v", "-t", "r", "-q"}.issubset(conclusions)

    attacks = find_attacks(args, theory.contrariness)
    triples = {
        (str(a.attacker.conclusion), str(a.target.conclusion), str(a.witness.conclusion), a.kind)
        for a in attacks
    }
    assert ("-q", "q", "q", "rebut") in triples
    assert ("-q", "r", "q", "rebut") in triples
    assert ("-t", "t", "t", "rebut") in triples
    assert ("-t", "-q", "t", "rebut") in triples
    assert ("t", "-t", "-t", "rebut") in triples


def test_nixon_diamond_preferred_extensions():
    kb = KnowledgeBase(axioms={"quaker", "republican"})
    rules = [
        DefeasibleRule("d1", ["quaker"], "pacifist"),
        DefeasibleRule("d2", ["republican"], "-pacifist"),
    ]
    theory = ArgumentationTheory(
        kb,
        rules,
        contrariness=Contrariness(
            [("pacifist", "-pacifist"), ("-pacifist", "pacifist")]
        ),
    )
    exts = theory.preferred_extensions()
    assert len(exts) == 2
    pacifist_exts = [
        e for e in exts if any(a.conclusion == "pacifist" for a in e)
    ]
    anti_pacifist_exts = [
        e for e in exts if any(a.conclusion == "-pacifist" for a in e)
    ]
    assert len(pacifist_exts) == 1
    assert len(anti_pacifist_exts) == 1

    result = theory.acceptance("preferred")
    assert result.is_credulously_accepted("pacifist")
    assert not result.is_skeptically_accepted("pacifist")


def test_pollock_red_light_undercutting():
    """Pollock's red-light example, as discussed by Modgil & Prakken (2014).

    A rule ``looks red => red`` is undercut by the observation that a red
    light is shining.  The undercutting attack is preference-independent.
    """
    kb = KnowledgeBase(premises={"looks_red", "red_light_shining"})
    rules = [
        DefeasibleRule("r1", ["looks_red"], "red"),
        DefeasibleRule("r2", ["red_light_shining"], "-r1"),
    ]
    theory = ArgumentationTheory(
        kb,
        rules,
        # -r1 is a contrary of the rule name r1.
        contrariness=Contrariness([("r1", "-r1")]),
    )
    attacks = theory.attacks()
    undercuts = [a for a in attacks if a.kind == "undercut"]
    assert len(undercuts) == 1
    assert str(undercuts[0].attacker.conclusion) == "-r1"
    assert str(undercuts[0].target.conclusion) == "red"
    assert undercuts[0].witness.top_rule.name == "r1"
    assert undercuts[0].preference_independent is True

    # Undercuts defeat regardless of preferences.
    defeats = resolve_defeats(
        attacks,
        PreferenceRelation([("r1", "r2")]),
        PreferenceRelation(),
    )
    assert any(d.attack.kind == "undercut" for d in defeats)


def test_modgil_prakken_negation_as_failure_contrary():
    """Modgil & Prakken (2013), Example 1 / Section 3.2.

    Weak negation ``not_s`` is a one-way contrary of ``s``.  An argument for
    ``s`` therefore undermines the ordinary premise ``not_s`` and the attack is
    preference-independent (a contrary-undermine, not a contradictory one).
    """
    kb = KnowledgeBase(premises={"not_s"})
    rules = [DefeasibleRule("d1", ["base"], "s")]
    # Provide 'base' as an axiom so the argument for s exists.
    kb = KnowledgeBase(axioms={"base"}, premises={"not_s"})
    theory = ArgumentationTheory(
        kb,
        rules,
        # s is a contrary of not_s; not_s is not a contrary of s.
        contrariness=Contrariness([("not_s", "s")]),
    )
    attacks = theory.attacks()
    undermine = [a for a in attacks if a.kind == "undermine"]
    assert len(undermine) == 1
    assert str(undermine[0].attacker.conclusion) == "s"
    assert str(undermine[0].target.conclusion) == "not_s"
    assert undermine[0].preference_independent is True

    # Even if the attacker's rule is strictly weaker, it defeats.
    defeats = resolve_defeats(
        attacks,
        PreferenceRelation(),
        PreferenceRelation(),
    )
    assert any(d.attacker.conclusion == "s" for d in defeats)
