#!/usr/bin/env python3

"""
Jiminy Engine — JAIR Scenario Example

Standalone script to:
 - Load a scenario
 - Run reasoning
 - Print explanation
 - Generate visualizations (argumentation + reasoning graph)
"""

import sys
import os
import yaml
from graphviz import Digraph

# ------------------------------------------------------------------
# Setup paths
# ------------------------------------------------------------------
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from jiminy.engine import Jiminy
from jiminy.yaml_loader import load_scenario
from jiminy.visualization.argumentation_visualizer import ArgumentationVisualizer


# ------------------------------------------------------------------
# Load scenario
# ------------------------------------------------------------------
SCENARIO_PATH = os.path.join(ROOT, "scenarios", "jair.yaml")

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
    meta_priorities
) = load_scenario(SCENARIO_PATH)

with open(SCENARIO_PATH, "r") as f:
    yaml_data = yaml.safe_load(f)
    SEMANTICS = yaml_data.get("semantics", "priority")

print(f"\nScenario: {SCENARIO_PATH}")
print(f"Semantics: {SEMANTICS}")
print(f"Facts: {list(possible_facts)}")


# ------------------------------------------------------------------
# Initialize Jiminy
# ------------------------------------------------------------------
jim = Jiminy(
    norms,
    contrariness,
    priorities,
    context_desc,
    norm_desc,
    contrariness_desc,
    priority_desc,
    base_priorities,
    meta_priorities
)


# ------------------------------------------------------------------
# Run scenario
# ------------------------------------------------------------------
context = {"w1", "w2", "w3", "w4"}
print("\nActive context:", context)

args = jim.generate_arguments(context)
accepted, rejected = jim.compute_extension(args, semantics=SEMANTICS)

winners = {A.hd for A in accepted}


# ------------------------------------------------------------------
# Print results
# ------------------------------------------------------------------
print("\n--- Accepted Decisions ---")
for A in accepted:
    if A.hd.startswith("d"):
        print(f"✔ {A.hd} — {norm_desc.get(A.hd, '')}")

print("\n--- Explanation ---\n")
print(
    jim.explain(
        accepted,
        rejected,
        context,
        generated_arguments=args,
        semantics=SEMANTICS
    )
)


# ------------------------------------------------------------------
# Argumentation Graph
# ------------------------------------------------------------------
print("\nGenerating argumentation graph...")

viz = ArgumentationVisualizer()

viz.build_graph(
    arguments=args,
    winners=winners,
    priorities=jim.priorities,
    contrariness=jim.contrariness
)

viz.render("jair_argumentation")
print("Saved: jair_argumentation.png")


# ------------------------------------------------------------------
# Reasoning Graph
# ------------------------------------------------------------------
def build_label(atom):
    if atom.startswith("w"):
        return f"{atom}\n[Fact]\n{context_desc.get(atom,'')}"
    if atom.startswith("i"):
        return f"{atom}\n[Institution]\n{norm_desc.get(atom,'')}"
    if atom.startswith("d"):
        return f"{atom}\n[Decision]\n{norm_desc.get(atom,'')}"
    return atom


def export_reasoning_graph(path):
    g = Digraph("Jiminy Reasoning", engine="dot")
    g.attr(rankdir="TB", ranksep="1.2", nodesep="0.6")

    facts, inst, decisions = set(), set(), set()
    edges = []

    for A in args:
        h = A.hd

        if h.startswith("w"):
            facts.add(h)
        elif h.startswith("i"):
            inst.add(h)
        elif h.startswith("d"):
            decisions.add(h)

        for b in getattr(A.origin_norm, "body", []):
            edges.append((b, h))

    # Nodes
    for w in facts:
        g.node(w, build_label(w), fillcolor="#b7dbe8", style="filled,rounded")

    for i in inst:
        g.node(i, build_label(i), fillcolor="#7bd77b", style="filled,rounded")

    for d in decisions:
        color = "#f4a100" if d in winners else "#cccccc"
        g.node(d, build_label(d), fillcolor=color, style="filled,rounded")

    # Derivation edges
    for a, b in edges:
        g.edge(a, b, color="blue")

    # Attack edges
    # for A in args:
    #     for B in args:
    #         if jim.attacks(A, B):
    #             g.edge(A.hd, B.hd, color="red", style="dashed")

    for a, b in edges:
        g.edge(a, b, color="blue")

    g.render(path, format="png", cleanup=True)
    return f"{path}.png"


print("\nGenerating reasoning graph...")
export_reasoning_graph("jiminy_reasoning")
print("Saved: jiminy_reasoning.png")


# ------------------------------------------------------------------
# Done
# ------------------------------------------------------------------
print("\n✔ Execution completed.\n")