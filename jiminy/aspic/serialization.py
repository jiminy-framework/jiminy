## @file serialization.py
## @brief ASPIC+ serialization and DOT graph export.

"""Serialization and graph export for ASPIC+ theories and frameworks."""

from __future__ import annotations

import json
from typing import Any, Dict

import yaml

from .language import Contrariness, KnowledgeBase, Rule
from .preferences import PreferenceRelation
from .theory import ArgumentationFramework, ArgumentationTheory


def theory_to_dict(theory: ArgumentationTheory) -> Dict[str, Any]:
    return {
        "description": theory.description,
        "knowledge_base": {
            "axioms": sorted(str(x) for x in theory.knowledge_base.axioms),
            "premises": sorted(str(x) for x in theory.knowledge_base.premises),
            "premise_descriptions": dict(theory.knowledge_base.premise_descriptions),
        },
        "rules": [
            {
                "name": r.name,
                "antecedents": [str(a) for a in r.antecedents],
                "consequent": str(r.consequent),
                "kind": r.kind,
                "description": r.description,
            }
            for r in theory.rules
        ],
        "contrariness": [list(pair) for pair in sorted(theory.contrariness.pairs)],
        "rule_preferences": [
            list(pair) for pair in sorted(theory.rule_preferences.pairs)
        ],
        "premise_preferences": [
            list(pair) for pair in sorted(theory.premise_preferences.pairs)
        ],
        "metadata": dict(theory.metadata),
    }


def theory_from_dict(data: Dict[str, Any]) -> ArgumentationTheory:
    kb_data = data.get("knowledge_base", {})
    kb = KnowledgeBase(
        axioms=kb_data.get("axioms", []),
        premises=kb_data.get("premises", []),
        premise_descriptions=kb_data.get("premise_descriptions", {}),
    )
    rules = [
        Rule(
            r["name"],
            r.get("antecedents", []),
            r["consequent"],
            r.get("kind", "defeasible"),
            r.get("description", ""),
        )
        for r in data.get("rules", [])
    ]
    return ArgumentationTheory(
        kb,
        rules,
        contrariness=Contrariness(data.get("contrariness", [])),
        rule_preferences=PreferenceRelation(data.get("rule_preferences", [])),
        premise_preferences=PreferenceRelation(data.get("premise_preferences", [])),
        metadata=data.get("metadata", {}),
        description=data.get("description", ""),
    )


def theory_to_json(theory: ArgumentationTheory) -> str:
    return json.dumps(theory_to_dict(theory), sort_keys=True, indent=2)


def theory_from_json(text: str) -> ArgumentationTheory:
    return theory_from_dict(json.loads(text))


def theory_to_yaml(theory: ArgumentationTheory) -> str:
    return yaml.safe_dump(theory_to_dict(theory), sort_keys=True)


def theory_from_yaml(text: str) -> ArgumentationTheory:
    return theory_from_dict(yaml.safe_load(text))


def framework_to_dict(framework: ArgumentationFramework) -> Dict[str, Any]:
    return framework.to_dict()


def framework_to_json(framework: ArgumentationFramework) -> str:
    return json.dumps(framework.to_dict(), sort_keys=True, indent=2)


def write_dot(framework: ArgumentationFramework, path: str) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(framework.to_dot())
