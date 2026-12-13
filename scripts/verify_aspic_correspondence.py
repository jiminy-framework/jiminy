#!/usr/bin/env python3
"""Reproducible exhaustive check of the restricted JIMINY–ASPIC+ correspondence.

Usage:
    python scripts/verify_aspic_correspondence.py [--max-heads 4]

This is bounded exhaustive testing, not a general proof.  It prints the number
of enumerated cases and the first counterexample, if any, for each family.
"""

from __future__ import annotations

import argparse
import itertools
import sys

from jiminy.aspic.integration import from_jiminy
from jiminy.engine import Jiminy
from jiminy.norms import Norm


def make_engine(heads, authority_order, contrariness):
    norms = [
        Norm(["w1"], head, "r", f"S{index}", norm_id=f"n{index}")
        for index, head in enumerate(heads)
    ]
    base_priorities = {
        f"S{index}": len(heads) - authority_order.index(head)
        for index, head in enumerate(heads)
    }
    return Jiminy(
        norms,
        contrariness or {},
        {},
        context_desc={"w1": "obstacle"},
        norm_desc={},
        contrariness_desc={},
        priority_desc={},
        base_priorities=base_priorities,
        meta_priorities=[],
    )


def corresponds(jim, heads):
    _, _, obligations = jim.compute_jiminy({"w1"})
    theory = from_jiminy(jim, {"w1"}, preference_mode="stakeholder")
    acceptance = theory.acceptance("preferred")
    skeptical = {
        head for head in heads if acceptance.is_skeptically_accepted(head)
    }
    return set(obligations), skeptical


def enumerate_family(size, family):
    heads = [f"d{i}" for i in range(size)]
    cases = 0
    mismatches = []
    for order in itertools.permutations(heads):
        if family == "symmetric":
            pairs = list(itertools.combinations(heads, 2))
            for mask in range(1 << len(pairs)):
                contrariness = {head: set() for head in heads}
                for index, (a, b) in enumerate(pairs):
                    if (mask >> index) & 1:
                        contrariness[a].add(b)
                        contrariness[b].add(a)
                cases += 1
                jim = make_engine(heads, list(order), contrariness)
                obligations, skeptical = corresponds(jim, heads)
                if obligations != skeptical:
                    mismatches.append((order, contrariness, obligations, skeptical))
        else:
            edges = [
                (order[i], order[j])
                for i in range(size)
                for j in range(i + 1, size)
            ]
            for mask in range(1 << len(edges)):
                contrariness = {head: set() for head in heads}
                for index, (attacker, attacked) in enumerate(edges):
                    if (mask >> index) & 1:
                        contrariness[attacker].add(attacked)
                cases += 1
                jim = make_engine(heads, list(order), contrariness)
                obligations, skeptical = corresponds(jim, heads)
                if obligations != skeptical:
                    mismatches.append((order, contrariness, obligations, skeptical))
    return cases, mismatches


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-heads", type=int, default=4)
    args = parser.parse_args(argv)
    if args.max_heads < 1:
        parser.error("--max-heads must be positive")
    status = 0
    for family in ("symmetric", "authority_respecting_asymmetric"):
        for size in range(1, args.max_heads + 1):
            cases, mismatches = enumerate_family(size, family)
            print(
                f"family={family} heads={size} cases={cases} "
                f"mismatches={len(mismatches)}"
            )
            if mismatches:
                status = 1
                print("  first counterexample:", mismatches[0])
    print(
        "NOTE: bounded exhaustive testing only; no general correspondence is "
        "claimed."
    )
    return status


if __name__ == "__main__":
    sys.exit(main())
