from jiminy.aspic.language import Contrariness, DefeasibleRule, KnowledgeBase, StrictRule
from jiminy.aspic.theory import ArgumentationTheory


def test_subargument_closure_on_simple_chain():
    kb = KnowledgeBase(axioms={"a"})
    rules = [
        StrictRule("s1", ["a"], "b"),
        StrictRule("s2", ["b"], "c"),
    ]
    theory = ArgumentationTheory(kb, rules)
    ext = theory.grounded_extension()
    report = theory.rationality_postulates(ext, semantics="grounded")
    assert report["postulates"]["subargument_closure"] is True
    assert report["all_hold"] is True


def test_subargument_closure_detects_missing_subargument():
    kb = KnowledgeBase(axioms={"a"})
    rules = [
        StrictRule("s1", ["a"], "b"),
        StrictRule("s2", ["b"], "c"),
    ]
    theory = ArgumentationTheory(kb, rules)
    c = next(a for a in theory.build_arguments() if a.conclusion == "c")
    report = theory.rationality_postulates({c}, semantics="preferred")
    assert report["postulates"]["subargument_closure"] is False


def test_strict_closure_holds_for_closed_extension():
    kb = KnowledgeBase(axioms={"a", "b"})
    rules = [StrictRule("s1", ["a", "b"], "c")]
    theory = ArgumentationTheory(kb, rules)
    ext = theory.grounded_extension()
    report = theory.rationality_postulates(ext, semantics="grounded")
    assert report["postulates"]["strict_closure"] is True


def test_direct_consistency_detects_contrary_pair():
    kb = KnowledgeBase(axioms={"p", "-p"})
    theory = ArgumentationTheory(
        kb,
        [],
        contrariness=Contrariness([("p", "-p"), ("-p", "p")]),
    )
    args = theory.build_arguments()
    p = next(a for a in args if a.conclusion == "p")
    np = next(a for a in args if a.conclusion == "-p")
    report = theory.rationality_postulates({p, np}, semantics="preferred")
    assert report["postulates"]["direct_consistency"] is False


def test_indirect_consistency_detects_strict_derived_contradiction():
    kb = KnowledgeBase(axioms={"a", "-c"})
    rules = [
        StrictRule("s1", ["a"], "b"),
        StrictRule("s2", ["b"], "c"),
    ]
    theory = ArgumentationTheory(
        kb,
        rules,
        contrariness=Contrariness([("c", "-c"), ("-c", "c")]),
    )
    args = theory.build_arguments()
    a = next(x for x in args if x.conclusion == "a")
    nc = next(x for x in args if x.conclusion == "-c")
    report = theory.rationality_postulates({a, nc}, semantics="preferred")
    assert report["postulates"]["direct_consistency"] is True
    assert report["postulates"]["indirect_consistency"] is False


def test_transposition_precondition_is_reported():
    kb = KnowledgeBase(axioms={"a", "b"})
    rules = [StrictRule("s1", ["a", "b"], "c")]
    theory = ArgumentationTheory(kb, rules)
    report = theory.rationality_postulates(
        theory.grounded_extension(), semantics="grounded"
    )
    assert (
        report["preconditions"]["strict_rules_closed_under_transposition"]
        is False
    )
    assert report["preconditions"]["knowledge_base_consistent"] is True
