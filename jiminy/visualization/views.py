## @file views.py
## @brief Builders for the twelve unified visualization views.

"""Visualization views (Phase V §6).

Each builder reads the *actual reasoning result* (engine, theory, model or
decision) and produces a :class:`~jiminy.visualization.graph.ReasoningGraph`.
Builders never invent edges: attacks come from the attack relation, defeats
from the defeat relation, and causal dependencies only from the structural
model.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from ..aspic import ArgumentationTheory
from ..causal.model import CausalModel
from ..decision.engine import Decision
from .graph import (
    EdgeType,
    GraphEdge,
    GraphNode,
    NodeStatus,
    NodeType,
    ReasoningGraph,
)


def _graph(view: str, graph_id: Optional[str] = None) -> ReasoningGraph:
    return ReasoningGraph(graph_id=graph_id or view, view=view)


def _add(graph: ReasoningGraph, node: GraphNode) -> None:
    graph.add_node(node)


def _conclusion_type(tau: str) -> NodeType:
    if tau == "r":
        return NodeType.OBLIGATION
    if tau == "p":
        return NodeType.PERMISSION
    return NodeType.FACT


# ---------------------------------------------------------------------------
# 1. Normative reasoning graph
# ---------------------------------------------------------------------------


def normative_reasoning_graph(
    jim: Any,
    context: Sequence[str],
    accepted: Optional[Sequence[Any]] = None,
    rejected: Optional[Sequence[Any]] = None,
    graph_id: Optional[str] = None,
    semantics: str = "priority",
) -> ReasoningGraph:
    if accepted is None or rejected is None:
        arguments = jim.generate_arguments(list(context))
        accepted, rejected = jim.compute_extension(
            arguments, semantics=semantics
        )
    accepted = list(accepted)
    rejected = list(rejected)
    accepted_heads = {argument.hd for argument in accepted}
    all_arguments = accepted + rejected
    graph = _graph("normative_reasoning", graph_id)

    for argument in all_arguments:
        status = (
            NodeStatus.ACCEPTED
            if argument.hd in accepted_heads
            else NodeStatus.REJECTED
        )
        argument_id = f"arg:{argument.hd}"
        _add(graph, GraphNode(argument_id, NodeType.ARGUMENT, argument.hd, status))
        norm = argument.origin_norm
        norm_id = f"norm:{norm.id or norm.head}"
        _add(
            graph,
            GraphNode(
                norm_id,
                NodeType.NORM,
                norm.id or f"{norm.body} -> {norm.head}",
                attributes={
                    "stakeholder": norm.stakeholder,
                    "tau": norm.tau,
                },
            ),
        )
        graph.add_edge(
            GraphEdge(norm_id, argument_id, EdgeType.NORM_APPLICABILITY)
        )
        for premise in argument.bd:
            fact_id = f"fact:{premise}"
            _add(graph, GraphNode(fact_id, NodeType.FACT, str(premise)))
            graph.add_edge(
                GraphEdge(fact_id, argument_id, EdgeType.LOGICAL_DERIVATION)
            )
        conclusion_id = f"conclusion:{argument.hd}"
        _add(
            graph,
            GraphNode(
                conclusion_id,
                _conclusion_type(argument.tau),
                argument.hd,
                status,
            ),
        )
        graph.add_edge(
            GraphEdge(argument_id, conclusion_id, EdgeType.LOGICAL_DERIVATION)
        )

    for attacker in all_arguments:
        for target in all_arguments:
            if attacker.hd == target.hd:
                continue
            if not jim.attacks(attacker, target):
                continue
            graph.add_edge(
                GraphEdge(
                    f"arg:{attacker.hd}", f"arg:{target.hd}", EdgeType.ATTACK
                )
            )
            if (
                attacker.hd in accepted_heads
                and target.hd not in accepted_heads
            ):
                graph.add_edge(
                    GraphEdge(
                        f"arg:{attacker.hd}",
                        f"arg:{target.hd}",
                        EdgeType.DEFEAT,
                    )
                )
    return graph


# ---------------------------------------------------------------------------
# 2. Stakeholder and preference graph
# ---------------------------------------------------------------------------


def stakeholder_preference_graph(
    jim: Any,
    arguments: Sequence[Any],
    priorities: Optional[Mapping[str, float]] = None,
    graph_id: Optional[str] = None,
    *,
    authority: Optional[Mapping[str, float]] = None,
) -> ReasoningGraph:
    # Head priorities drive preference edges.  Stakeholder authority is a
    # different quantity (``base_priorities`` plus optional context escalation);
    # reading one as the other produced spurious ``p=0`` labels.  Missing values
    # are left explicit rather than fabricated as zero.
    head_priorities = (
        dict(priorities)
        if priorities is not None
        else dict(getattr(jim, "priorities", {}) or {})
    )
    authority = (
        dict(authority)
        if authority is not None
        else dict(getattr(jim, "base_priorities", {}) or {})
    )
    contrariness = getattr(jim, "contrariness", {}) or {}
    graph = _graph("stakeholder_preference", graph_id)

    norm_ids: Dict[str, str] = {}
    for argument in arguments:
        norm = argument.origin_norm
        stakeholder_id = f"stakeholder:{norm.stakeholder}"
        stakeholder_attributes: Dict[str, Any] = {}
        if norm.stakeholder in authority:
            stakeholder_attributes["authority"] = authority[norm.stakeholder]
        else:
            stakeholder_attributes["authority"] = "UNAVAILABLE"
        _add(
            graph,
            GraphNode(
                stakeholder_id,
                NodeType.STAKEHOLDER,
                str(norm.stakeholder),
                attributes=stakeholder_attributes,
            ),
        )
        norm_id = f"norm:{norm.id or norm.head}"
        norm_ids[norm_id] = argument.hd
        if argument.hd in head_priorities:
            priority_value: Any = head_priorities[argument.hd]
            priority_source = "head_priority"
        else:
            # Do not fabricate a zero priority: report provenance explicitly.
            priority_value = "UNAVAILABLE"
            priority_source = "UNAVAILABLE"
        _add(
            graph,
            GraphNode(
                norm_id,
                NodeType.NORM,
                norm.id or norm.head,
                attributes={
                    "tau": norm.tau,
                    "head": norm.head,
                    "stakeholder": norm.stakeholder,
                    "priority": priority_value,
                    "priority_source": priority_source,
                },
            ),
        )
        graph.add_edge(
            GraphEdge(
                stakeholder_id, norm_id, EdgeType.STAKEHOLDER_OWNERSHIP
            )
        )

    priority_ordering = []
    for left in arguments:
        for right in arguments:
            if left.hd == right.hd:
                continue
            left_norm = f"norm:{left.origin_norm.id or left.hd}"
            right_norm = f"norm:{right.origin_norm.id or right.hd}"
            if left_norm not in norm_ids or right_norm not in norm_ids:
                continue
            if left.hd not in head_priorities or right.hd not in head_priorities:
                continue
            left_priority = head_priorities[left.hd]
            right_priority = head_priorities[right.hd]
            if left_priority <= right_priority:
                continue
            contrary = (
                right.hd in contrariness.get(left.hd, set())
                or left.hd in contrariness.get(right.hd, set())
            )
            if not contrary:
                continue
            priority_ordering.append(
                {
                    "higher": left.hd,
                    "lower": right.hd,
                    "higher_priority": left_priority,
                    "lower_priority": right_priority,
                    "source": "head_priority",
                }
            )
            graph.add_edge(
                GraphEdge(
                    left_norm,
                    right_norm,
                    EdgeType.PREFERENCE,
                    label=f"{left_priority} > {right_priority}",
                )
            )
    graph.metadata.update(
        {
            "priority_semantics": (
                "head priorities are conclusion priorities; stakeholder "
                "authority is a separate quantity shown on stakeholder nodes"
            ),
            "priority_ordering": priority_ordering,
            "priority_provenance": {
                "head_priorities_available": bool(head_priorities),
                "authority_available": bool(authority),
                "unavailable_priority_nodes": sorted(
                    node.node_id
                    for node in graph.nodes
                    if node.node_type is NodeType.NORM
                    and node.attributes.get("priority_source") == "UNAVAILABLE"
                ),
            },
        }
    )
    return graph


# ---------------------------------------------------------------------------
# 3-6. ASPIC+ argument construction, attack, defeat and acceptance
# ---------------------------------------------------------------------------


def _aspic_argument_nodes(
    graph: ReasoningGraph,
    arguments: Sequence[Any],
    statuses: Optional[Mapping[str, NodeStatus]] = None,
) -> None:
    statuses = statuses or {}
    for argument in arguments:
        _add(
            graph,
            GraphNode(
                f"aspic:arg:{argument.id}",
                NodeType.ARGUMENT,
                str(argument.conclusion),
                statuses.get(argument.id),
                attributes={
                    "premises": sorted(str(p) for p in argument.premises),
                },
            ),
        )


def aspic_argument_graph(
    theory: ArgumentationTheory,
    arguments: Optional[Sequence[Any]] = None,
    graph_id: Optional[str] = None,
) -> ReasoningGraph:
    arguments = list(arguments if arguments is not None else theory.build_arguments())
    graph = _graph("aspic_argument_construction", graph_id)
    _aspic_argument_nodes(graph, arguments)
    for argument in arguments:
        argument_id = f"aspic:arg:{argument.id}"
        for premise in sorted(argument.premises, key=str):
            premise_id = f"aspic:premise:{premise}"
            _add(
                graph,
                GraphNode(premise_id, NodeType.EVIDENCE, str(premise)),
            )
            graph.add_edge(
                GraphEdge(
                    premise_id, argument_id, EdgeType.ARGUMENTATIVE_SUPPORT
                )
            )
        for child in argument.children:
            child_id = f"aspic:arg:{child.id}"
            if not any(node.node_id == child_id for node in graph.nodes):
                _add(
                    graph,
                    GraphNode(
                        child_id,
                        NodeType.ARGUMENT,
                        str(child.conclusion),
                    ),
                )
            graph.add_edge(
                GraphEdge(
                    child_id, argument_id, EdgeType.ARGUMENTATIVE_SUPPORT
                )
            )
        if argument.top_rule is not None:
            rule_name = getattr(argument.top_rule, "name", str(argument.top_rule))
            rule_id = f"aspic:rule:{rule_name}"
            _add(graph, GraphNode(rule_id, NodeType.NORM, rule_name))
            graph.add_edge(
                GraphEdge(
                    rule_id, argument_id, EdgeType.NORM_APPLICABILITY
                )
            )
    return graph


def attack_graph(
    theory: ArgumentationTheory,
    attacks: Optional[Sequence[Any]] = None,
    arguments: Optional[Sequence[Any]] = None,
    graph_id: Optional[str] = None,
) -> ReasoningGraph:
    arguments = list(arguments if arguments is not None else theory.build_arguments())
    attacks = list(attacks if attacks is not None else theory.attacks(arguments))
    graph = _graph("attack_graph", graph_id)
    _aspic_argument_nodes(graph, arguments)
    for attack in attacks:
        graph.add_edge(
            GraphEdge(
                f"aspic:arg:{attack.attacker.id}",
                f"aspic:arg:{attack.target.id}",
                EdgeType.ATTACK,
                label=attack.kind,
                attributes={
                    "id": attack.id,
                    "element": str(attack.element),
                    "preference_independent": attack.preference_independent,
                },
            )
        )
    return graph


def defeat_graph(
    theory: ArgumentationTheory,
    defeats: Optional[Sequence[Any]] = None,
    arguments: Optional[Sequence[Any]] = None,
    graph_id: Optional[str] = None,
) -> ReasoningGraph:
    arguments = list(arguments if arguments is not None else theory.build_arguments())
    if defeats is None:
        attacks = theory.attacks(arguments)
        defeats = theory.defeats(arguments, attacks=attacks)
    defeats = list(defeats)
    graph = _graph("defeat_graph", graph_id)
    _aspic_argument_nodes(graph, arguments)
    for defeat in defeats:
        graph.add_edge(
            GraphEdge(
                f"aspic:arg:{defeat.attack.attacker.id}",
                f"aspic:arg:{defeat.attack.target.id}",
                EdgeType.DEFEAT,
                label=defeat.reason,
                attributes={
                    "id": defeat.id,
                    "preference": str(defeat.preference),
                },
            )
        )
    return graph


def argument_acceptance_graph(
    theory: ArgumentationTheory,
    acceptance: Any,
    arguments: Optional[Sequence[Any]] = None,
    graph_id: Optional[str] = None,
) -> ReasoningGraph:
    arguments = list(arguments if arguments is not None else theory.build_arguments())
    attacks = theory.attacks(arguments)
    defeats = theory.defeats(arguments, attacks=attacks)
    raw_status = dict(getattr(acceptance, "status", {}) or {})
    statuses: Dict[str, NodeStatus] = {}
    for argument in arguments:
        value = raw_status.get(argument.id)
        if value == "IN":
            statuses[argument.id] = NodeStatus.ACCEPTED
        elif value == "OUT":
            statuses[argument.id] = NodeStatus.REJECTED
        else:
            statuses[argument.id] = NodeStatus.UNDECIDED
    graph = _graph("argument_acceptance", graph_id)
    _aspic_argument_nodes(graph, arguments, statuses)
    for attack in attacks:
        graph.add_edge(
            GraphEdge(
                f"aspic:arg:{attack.attacker.id}",
                f"aspic:arg:{attack.target.id}",
                EdgeType.ATTACK,
                label=attack.kind,
            )
        )
    for defeat in defeats:
        graph.add_edge(
            GraphEdge(
                f"aspic:arg:{defeat.attack.attacker.id}",
                f"aspic:arg:{defeat.attack.target.id}",
                EdgeType.DEFEAT,
                label=defeat.reason,
            )
        )
    graph.metadata["semantics"] = getattr(acceptance, "semantics", "")
    return graph


def aspic_record_graph(
    aspic_record: Mapping[str, Any],
    view: str = "aspic_argument_construction",
    include_attacks: bool = True,
    include_defeats: bool = True,
    graph_id: Optional[str] = None,
) -> ReasoningGraph:
    """Build a graph from the serialized ASPIC+ record used by reports.

    Attack and defeat edges remain distinct edge types even when both are
    included in the same graph.
    """
    graph = _graph(view, graph_id)
    extensions = (
        (aspic_record.get("acceptance") or {}).get("extensions") or []
    )
    accepted_ids = set(extensions[0]) if len(extensions) == 1 else set()
    any_ids = {argument_id for extension in extensions for argument_id in extension}
    for argument in aspic_record.get("arguments", []):
        argument_id = str(argument.get("id"))
        if argument_id in accepted_ids:
            status = NodeStatus.ACCEPTED
        elif extensions and argument_id not in any_ids:
            status = NodeStatus.REJECTED
        else:
            status = NodeStatus.UNDECIDED if extensions else None
        _add(
            graph,
            GraphNode(
                f"aspic:arg:{argument_id}",
                NodeType.ARGUMENT,
                str(argument.get("conclusion", "")),
                status,
                attributes=dict(argument),
            ),
        )
    if include_attacks:
        for attack in aspic_record.get("attacks", []):
            graph.add_edge(
                GraphEdge(
                    f"aspic:arg:{attack.get('attacker')}",
                    f"aspic:arg:{attack.get('target')}",
                    EdgeType.ATTACK,
                    label=str(attack.get("kind", "")),
                    attributes=dict(attack),
                )
            )
    if include_defeats:
        for defeat in aspic_record.get("defeats", []):
            graph.add_edge(
                GraphEdge(
                    f"aspic:arg:{defeat.get('attacker')}",
                    f"aspic:arg:{defeat.get('target')}",
                    EdgeType.DEFEAT,
                    label=str(defeat.get("reason", "")),
                    attributes=dict(defeat),
                )
            )
    return graph


# ---------------------------------------------------------------------------
# 7-9. Structural causal, intervention and counterfactual comparison
# ---------------------------------------------------------------------------


def _causal_nodes(graph: ReasoningGraph, model: CausalModel) -> None:
    for name in sorted(model.variables):
        variable = model.variables[name]
        _add(
            graph,
            GraphNode(
                name,
                NodeType.CAUSAL_VARIABLE,
                name,
                attributes={
                    "domain": list(variable.domain),
                    "exogenous": variable.exogenous,
                    "description": variable.description,
                },
            ),
        )


def causal_graph(
    model: CausalModel, graph_id: Optional[str] = None
) -> ReasoningGraph:
    graph = _graph("structural_causal", graph_id)
    _causal_nodes(graph, model)
    for parent, target in model.graph():
        graph.add_edge(
            GraphEdge(parent, target, EdgeType.CAUSAL_DEPENDENCY)
        )
    return graph


def intervention_graph(
    model: CausalModel,
    interventions: Mapping[str, Any],
    exogenous: Optional[Mapping[str, Any]] = None,
    query: Optional[str] = None,
    graph_id: Optional[str] = None,
) -> ReasoningGraph:
    graph = _graph("intervention", graph_id)
    _causal_nodes(graph, model)
    action_id = "action:intervention"
    _add(
        graph,
        GraphNode(
            action_id,
            NodeType.CANDIDATE_ACTION,
            ", ".join(
                f"{name}={value}" for name, value in sorted(interventions.items())
            ),
        ),
    )
    for parent, target in model.graph():
        graph.add_edge(
            GraphEdge(parent, target, EdgeType.CAUSAL_DEPENDENCY)
        )
    for name in sorted(interventions):
        graph.add_edge(
            GraphEdge(action_id, name, EdgeType.INTERVENTION)
        )
    if query is not None:
        _add(graph, GraphNode(f"outcome:{query}", NodeType.OUTCOME, query))
        graph.add_edge(
            GraphEdge(action_id, f"outcome:{query}", EdgeType.INTERVENTION)
        )
    return graph


def counterfactual_comparison_graph(
    model: CausalModel,
    observations: Mapping[str, Any],
    interventions: Mapping[str, Any],
    query: str,
    values: Sequence[Any],
    observed_value: Any = None,
    graph_id: Optional[str] = None,
) -> ReasoningGraph:
    graph = _graph("counterfactual_comparison", graph_id)
    _causal_nodes(graph, model)
    for parent, target in model.graph():
        graph.add_edge(
            GraphEdge(parent, target, EdgeType.CAUSAL_DEPENDENCY)
        )
    action_id = "action:counterfactual"
    _add(
        graph,
        GraphNode(
            action_id,
            NodeType.CANDIDATE_ACTION,
            ", ".join(
                f"{name}={value}" for name, value in sorted(interventions.items())
            ),
        ),
    )
    for name in sorted(interventions):
        graph.add_edge(GraphEdge(action_id, name, EdgeType.INTERVENTION))
    observed = observed_value if observed_value is not None else observations.get(query)
    _add(
        graph,
        GraphNode(
            "outcome:observed",
            NodeType.OUTCOME,
            f"{query}={observed} (observed)",
            NodeStatus.VERIFIED if observed is not None else None,
        ),
    )
    rendered = ", ".join(str(value) for value in values)
    _add(
        graph,
        GraphNode(
            "outcome:counterfactual",
            NodeType.OUTCOME,
            f"{query}={rendered} (counterfactual)",
        ),
    )
    graph.add_edge(
        GraphEdge(action_id, "outcome:counterfactual", EdgeType.INTERVENTION)
    )
    graph.add_edge(
        GraphEdge(
            "outcome:observed",
            "outcome:counterfactual",
            EdgeType.PROVENANCE,
            label="compare",
        )
    )
    return graph


# ---------------------------------------------------------------------------
# 10. Decision justification graph
# ---------------------------------------------------------------------------


def _decision_graph_from_record(
    record: Mapping[str, Any], graph_id: Optional[str] = None
) -> ReasoningGraph:
    graph = _graph("decision_justification", graph_id)
    selected_id = record.get("selected")
    for entry in record.get("ranked", []):
        action_id = str(entry.get("action_id"))
        node_type = (
            NodeType.SELECTED_ACTION
            if action_id == selected_id
            else NodeType.CANDIDATE_ACTION
        )
        if action_id == selected_id:
            status = NodeStatus.ACCEPTED
        elif action_id in (record.get("pareto_frontier") or []):
            status = NodeStatus.UNDECIDED
        else:
            status = NodeStatus.REJECTED
        _add(
            graph,
            GraphNode(
                action_id,
                node_type,
                action_id,
                status,
                attributes=dict(entry),
            ),
        )
        criteria = entry.get("criteria") or {}
        criteria_id = f"criteria:{action_id}"
        _add(
            graph,
            GraphNode(
                criteria_id,
                NodeType.EVIDENCE,
                ", ".join(
                    f"{key}={value}" for key, value in sorted(criteria.items())
                ),
            ),
        )
        graph.add_edge(
            GraphEdge(
                action_id, criteria_id, EdgeType.DECISION_JUSTIFICATION
            )
        )
    if selected_id is not None:
        for entry in record.get("ranked", []):
            action_id = str(entry.get("action_id"))
            if action_id == selected_id:
                continue
            graph.add_edge(
                GraphEdge(
                    selected_id,
                    action_id,
                    EdgeType.DECISION_JUSTIFICATION,
                    label="outranks",
                )
            )
    else:
        _add(
            graph,
            GraphNode(
                "decision:abstain",
                NodeType.EVIDENCE,
                str(record.get("reason", "")),
                NodeStatus.INCOMPLETE,
            ),
        )
    graph.metadata.update(
        {
            "policy": record.get("policy"),
            "pareto_frontier": list(record.get("pareto_frontier") or []),
            "unresolved": list(record.get("unresolved") or []),
            "abstained": bool(record.get("abstained")),
        }
    )
    return graph


def decision_justification_graph(
    decision: Any, graph_id: Optional[str] = None
) -> ReasoningGraph:
    if isinstance(decision, Mapping):
        return _decision_graph_from_record(decision, graph_id)
    graph = _graph("decision_justification", graph_id)
    selected_id = (
        decision.selected.action_id if decision.selected is not None else None
    )
    for candidate, result, criteria in decision.ranked:
        node_type = (
            NodeType.SELECTED_ACTION
            if candidate.action_id == selected_id
            else NodeType.CANDIDATE_ACTION
        )
        if candidate.action_id == selected_id:
            status = NodeStatus.ACCEPTED
        elif candidate.action_id in decision.pareto_frontier:
            status = NodeStatus.UNDECIDED
        else:
            status = NodeStatus.REJECTED
        _add(
            graph,
            GraphNode(
                candidate.action_id,
                node_type,
                candidate.action_id,
                status,
                attributes={
                    "interventions": dict(candidate.interventions),
                    "criteria": criteria.to_dict(),
                },
            ),
        )
        criteria_id = f"criteria:{candidate.action_id}"
        _add(
            graph,
            GraphNode(
                criteria_id,
                NodeType.EVIDENCE,
                ", ".join(
                    f"{key}={value}"
                    for key, value in sorted(criteria.to_dict().items())
                ),
            ),
        )
        graph.add_edge(
            GraphEdge(
                candidate.action_id,
                criteria_id,
                EdgeType.DECISION_JUSTIFICATION,
            )
        )

    if selected_id is not None:
        for candidate, _, _ in decision.ranked:
            if candidate.action_id == selected_id:
                continue
            graph.add_edge(
                GraphEdge(
                    selected_id,
                    candidate.action_id,
                    EdgeType.DECISION_JUSTIFICATION,
                    label="outranks",
                )
            )
    else:
        _add(
            graph,
            GraphNode(
                "decision:abstain",
                NodeType.EVIDENCE,
                decision.reason,
                NodeStatus.INCOMPLETE,
            ),
        )
    graph.metadata.update(
        {
            "policy": decision.policy,
            "pareto_frontier": list(decision.pareto_frontier),
            "unresolved": list(decision.unresolved),
            "abstained": decision.abstained,
        }
    )
    return graph


# ---------------------------------------------------------------------------
# 11. Accountability and provenance graph
# ---------------------------------------------------------------------------


def accountability_graph(
    record: Mapping[str, Any], graph_id: Optional[str] = None
) -> ReasoningGraph:
    graph = _graph("accountability_provenance", graph_id)
    decision_id = f"decision:{record.get('decision_id', 'unknown')}"
    _add(
        graph,
        GraphNode(
            decision_id,
            NodeType.EVIDENCE,
            f"decision {record.get('decision_id', 'unknown')}",
            NodeStatus.VERIFIED,
        ),
    )
    for key in ("event_id", "agent_id"):
        if record.get(key) is not None:
            node_id = f"{key}:{record[key]}"
            _add(
                graph,
                GraphNode(node_id, NodeType.EVIDENCE, str(record[key])),
            )
            graph.add_edge(
                GraphEdge(decision_id, node_id, EdgeType.PROVENANCE)
            )
    action = record.get("action") or {}
    if action:
        action_id = "action:recorded"
        _add(
            graph,
            GraphNode(
                action_id,
                NodeType.CANDIDATE_ACTION,
                ", ".join(f"{key}={value}" for key, value in sorted(action.items())),
            ),
        )
        graph.add_edge(
            GraphEdge(decision_id, action_id, EdgeType.DECISION_JUSTIFICATION)
        )
    for variable, value in sorted((record.get("world") or {}).items()):
        outcome_id = f"outcome:{variable}"
        _add(
            graph,
            GraphNode(
                outcome_id, NodeType.OUTCOME, f"{variable}={value}"
            ),
        )
        graph.add_edge(
            GraphEdge(
                f"action:recorded", outcome_id, EdgeType.PROVENANCE
            ) if action else GraphEdge(decision_id, outcome_id, EdgeType.PROVENANCE)
        )
    for status in record.get("norm_statuses") or []:
        norm_id = f"norm:{status.get('norm_id', status.get('norm', 'unknown'))}"
        _add(
            graph,
            GraphNode(
                norm_id,
                NodeType.NORM,
                str(status.get("norm_id", status.get("norm", "unknown"))),
                attributes=dict(status),
            ),
        )
        graph.add_edge(
            GraphEdge(norm_id, decision_id, EdgeType.NORM_APPLICABILITY)
        )
    return graph


# ---------------------------------------------------------------------------
# 12. Integrated explanation graph
# ---------------------------------------------------------------------------


def _add_causal_layer(
    graph: ReasoningGraph,
    model: Optional[CausalModel],
    causal_graph_edges: Optional[Sequence[Sequence[str]]] = None,
) -> None:
    edges = []
    if causal_graph_edges is not None:
        edges = [(str(source), str(target)) for source, target in causal_graph_edges]
    elif model is not None:
        edges = list(model.graph())
    names = set()
    for source, target in edges:
        names.add(source)
        names.add(target)
    if model is not None:
        names.update(model.variables)
    for name in sorted(names):
        if not any(node.node_id == name for node in graph.nodes):
            attributes: Dict[str, Any] = {}
            if model is not None and name in model.variables:
                variable = model.variables[name]
                attributes = {
                    "domain": list(variable.domain),
                    "exogenous": variable.exogenous,
                }
            _add(
                graph,
                GraphNode(name, NodeType.CAUSAL_VARIABLE, name, attributes=attributes),
            )
    for source, target in edges:
        graph.add_edge(
            GraphEdge(source, target, EdgeType.CAUSAL_DEPENDENCY)
        )


def _add_aspic_layer(
    graph: ReasoningGraph,
    aspic_record: Mapping[str, Any],
) -> None:
    for argument in aspic_record.get("arguments", []):
        argument_id = f"aspic:arg:{argument.get('id')}"
        _add(
            graph,
            GraphNode(
                argument_id,
                NodeType.ARGUMENT,
                str(argument.get("conclusion", "")),
                attributes=dict(argument),
            ),
        )
    for attack in aspic_record.get("attacks", []):
        graph.add_edge(
            GraphEdge(
                f"aspic:arg:{attack.get('attacker')}",
                f"aspic:arg:{attack.get('target')}",
                EdgeType.ATTACK,
                label=str(attack.get("kind", "")),
                attributes=dict(attack),
            )
        )
    for defeat in aspic_record.get("defeats", []):
        graph.add_edge(
            GraphEdge(
                f"aspic:arg:{defeat.get('attacker')}",
                f"aspic:arg:{defeat.get('target')}",
                EdgeType.DEFEAT,
                label=str(defeat.get("reason", "")),
                attributes=dict(defeat),
            )
        )


def _add_decision_layer(
    graph: ReasoningGraph, decision_record: Mapping[str, Any]
) -> None:
    selected = decision_record.get("selected")
    for entry in decision_record.get("ranked", []):
        action_id = f"decision:action:{entry.get('action_id')}"
        node_type = (
            NodeType.SELECTED_ACTION
            if entry.get("action_id") == selected
            else NodeType.CANDIDATE_ACTION
        )
        status = (
            NodeStatus.ACCEPTED
            if entry.get("action_id") == selected
            else NodeStatus.REJECTED
        )
        _add(
            graph,
            GraphNode(
                action_id,
                node_type,
                str(entry.get("action_id")),
                status,
                attributes=dict(entry),
            ),
        )
        if entry.get("action_id") == selected:
            graph.metadata["selected_action"] = entry.get("action_id")


def _add_accountability_layer(
    graph: ReasoningGraph, record: Mapping[str, Any]
) -> None:
    decision_id = f"accountability:decision:{record.get('decision_id', 'unknown')}"
    _add(
        graph,
        GraphNode(
            decision_id,
            NodeType.EVIDENCE,
            f"decision {record.get('decision_id', 'unknown')}",
            NodeStatus.VERIFIED,
        ),
    )
    for key in ("event_id", "agent_id"):
        if record.get(key) is not None:
            node_id = f"accountability:{key}:{record[key]}"
            _add(graph, GraphNode(node_id, NodeType.EVIDENCE, str(record[key])))
            graph.add_edge(
                GraphEdge(decision_id, node_id, EdgeType.PROVENANCE)
            )


def integrated_explanation_graph(
    explanation: Any, graph_id: Optional[str] = None
) -> ReasoningGraph:
    """Combine layers while preserving each layer's identity and semantics."""
    graph = _graph("integrated_explanation", graph_id)

    # Explanation object path.
    if hasattr(explanation, "explanation_type") and hasattr(explanation, "payload"):
        payload = explanation.payload or {}
        for key, value in sorted((explanation.context or {}).items()):
            node_id = f"observation:{key}"
            _add(
                graph,
                GraphNode(
                    node_id,
                    NodeType.OBSERVATION,
                    f"{key}={value}",
                ),
            )
        _add_causal_layer(
            graph,
            None,
            causal_graph_edges=[
                (mechanism.get("source"), mechanism.get("target"))
                for mechanism in (explanation.causal_mechanisms or [])
            ],
        )
        for argument in explanation.supporting_arguments or []:
            argument_id = f"aspic:arg:{argument.get('id', argument)}"
            _add(
                graph,
                GraphNode(
                    argument_id,
                    NodeType.ARGUMENT,
                    str(argument.get("conclusion", "")),
                    attributes=dict(argument) if isinstance(argument, Mapping) else {},
                ),
            )
        for attack in explanation.attacking_arguments or []:
            graph.add_edge(
                GraphEdge(
                    f"aspic:arg:{attack.get('attacker')}",
                    f"aspic:arg:{attack.get('target')}",
                    EdgeType.ATTACK,
                    label=str(attack.get("kind", "")),
                )
            )
        for defeat in explanation.defeats or []:
            graph.add_edge(
                GraphEdge(
                    f"aspic:arg:{defeat.get('attacker')}",
                    f"aspic:arg:{defeat.get('target')}",
                    EdgeType.DEFEAT,
                    label=str(defeat.get("reason", "")),
                )
            )
        for norm in explanation.applicable_norms or []:
            norm_id = f"norm:{norm.get('norm_id', norm)}"
            _add(
                graph,
                GraphNode(
                    norm_id,
                    NodeType.NORM,
                    str(norm.get("norm_id", norm)),
                    attributes=dict(norm),
                ),
            )
        for stakeholder in explanation.stakeholders or []:
            stakeholder_id = f"stakeholder:{stakeholder}"
            _add(
                graph,
                GraphNode(
                    stakeholder_id, NodeType.STAKEHOLDER, str(stakeholder)
                ),
            )
        if explanation.provenance:
            _add(
                graph,
                GraphNode(
                    "provenance:explanation",
                    NodeType.EVIDENCE,
                    "provenance",
                    attributes=dict(explanation.provenance),
                ),
            )
        for index, certificate in enumerate(explanation.certificates or []):
            _add(
                graph,
                GraphNode(
                    f"certificate:{index}",
                    NodeType.CERTIFICATE,
                    f"certificate {index}",
                    attributes=dict(certificate)
                    if isinstance(certificate, Mapping)
                    else {},
                ),
            )
        graph.metadata["explanation_type"] = explanation.explanation_type.value
        graph.metadata["explanation_id"] = explanation.explanation_id
        return graph

    # Structured record path.
    if not isinstance(explanation, Mapping):
        raise TypeError(
            "integrated_explanation_graph expects an Explanation or a mapping"
        )
    model = explanation.get("model")
    _add_causal_layer(
        graph,
        model if isinstance(model, CausalModel) else None,
        causal_graph_edges=explanation.get("graph"),
    )
    if isinstance(explanation.get("aspic"), Mapping):
        _add_aspic_layer(graph, explanation["aspic"])
    if isinstance(explanation.get("decision"), Mapping):
        _add_decision_layer(graph, explanation["decision"])
    if isinstance(explanation.get("accountability_record"), Mapping):
        _add_accountability_layer(graph, explanation["accountability_record"])
    for cause in (explanation.get("causal_analysis") or {}).get("causes", []):
        for variable in cause.get("variables", []):
            node_id = f"cause:{variable}"
            _add(
                graph,
                GraphNode(node_id, NodeType.EVIDENCE, str(variable)),
            )
    graph.metadata["scenario_id"] = explanation.get("scenario_id")
    return graph
