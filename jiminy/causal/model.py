## @file model.py
## @brief Finite deterministic structural causal models (SCMs).

"""Finite deterministic structural causal models.

This module implements the core of Pearl's structural causal model framework
for finite, deterministic, acyclic models:

- variables with finite domains;
- structural equations (Python callables or restricted expressions);
- exogenous variables (roots whose values are given by a world/unit);
- evaluation in a context;
- interventions (the do-operator);
- counterfactual queries via exhaustive abduction over finite exogenous
  assignments;
- validation (DAG, equations, domains);
- serialization and DOT export.

Probabilistic, temporal and cyclic models are out of scope and are documented
as such.
"""

from __future__ import annotations

import ast
import json
import operator
from dataclasses import dataclass, field
from hashlib import sha1
from itertools import product
from typing import Any, Callable, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Set, Tuple


class CausalModelError(ValueError):
    """Raised when a causal model is invalid or a query is impossible."""


class _DependencyCheckedMapping(Mapping[str, Any]):
    """A read-only environment that rejects undeclared dependencies.

    Function structural equations receive only their declared parents.  Any
    attempt to read (or test membership of) another name is an undeclared
    dependency and raises :class:`CausalModelError`.  Iteration, ``keys``,
    ``items`` and ``values`` expose only the declared parents, so idioms such as
    ``dict(environment)`` remain usable without silently widening the
    dependency set.
    """

    def __init__(
        self, data: Mapping[str, Any], target: str, allowed: Iterable[str]
    ) -> None:
        self._data = dict(data)
        self._target = target
        self._allowed = frozenset(allowed)

    def _reject(self, key: Any) -> None:
        raise CausalModelError(
            f"equation for {self._target!r} accesses undeclared dependency "
            f"{key!r}; declare it in parents"
        )

    def __getitem__(self, key: str) -> Any:
        if key not in self._allowed:
            self._reject(key)
        return self._data[key]

    def get(self, key: str, default: Any = None) -> Any:
        if key not in self._allowed:
            self._reject(key)
        return self._data[key]

    def __contains__(self, key: object) -> bool:
        if key not in self._allowed:
            self._reject(key)
        return True

    def __iter__(self):
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def keys(self):
        return self._data.keys()

    def items(self):
        return self._data.items()

    def values(self):
        return self._data.values()


class CausalLimit(RuntimeError):
    """Raised when an exhaustive causal query exceeds an explicit limit."""


def _freeze(value: Any) -> Any:
    """Return a hashable, deterministic representation of ``value``."""
    if isinstance(value, Mapping):
        return tuple(
            sorted((str(key), _freeze(item)) for key, item in value.items())
        )
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, (set, frozenset)):
        return tuple(sorted(_freeze(item) for item in value))
    try:
        hash(value)
    except TypeError:
        return repr(value)
    return value


_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_COMPARE_OPS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
}


_ALLOWED_EXPRESSION_NODES = (
    ast.Expression,
    ast.Constant,
    ast.Name,
    ast.UnaryOp,
    ast.BinOp,
    ast.BoolOp,
    ast.Compare,
    ast.IfExp,
    ast.USub,
    ast.UAdd,
    ast.Not,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.FloorDiv,
    ast.Mod,
    ast.Pow,
    ast.Eq,
    ast.NotEq,
    ast.Lt,
    ast.LtE,
    ast.Gt,
    ast.GtE,
    ast.And,
    ast.Or,
    ast.Load,
)


def validate_expression(expression: str) -> None:
    """Statically reject unsupported constructs in a structural expression."""
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise CausalModelError(f"invalid expression {expression!r}: {exc}") from exc
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_EXPRESSION_NODES):
            raise CausalModelError(
                f"unsupported expression construct {type(node).__name__} "
                f"in {expression!r}"
            )


def expression_names(expression: str) -> FrozenSet[str]:
    """Return the variable names referenced by a restricted expression.

    Only ``ast.Name`` nodes count; constants and operators do not.  This is
    used to validate that a structural equation depends only on its declared
    parents (the causal graph must match the equation).
    """
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise CausalModelError(f"invalid expression {expression!r}: {exc}") from exc
    return frozenset(
        node.id for node in ast.walk(tree) if isinstance(node, ast.Name)
    )


def evaluate_expression(expression: str, environment: Mapping[str, Any]) -> Any:
    """Evaluate a restricted arithmetic/boolean expression.

    Only constants, variable names, arithmetic, comparisons, boolean operators
    and conditional expressions are allowed.  There are no function calls,
    attribute accesses or subscripts, so the evaluator cannot execute arbitrary
    code.
    """
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise CausalModelError(f"invalid expression {expression!r}: {exc}") from exc

    def ev(node: ast.AST) -> Any:
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Name):
            if node.id not in environment:
                raise CausalModelError(
                    f"unknown variable {node.id!r} in expression {expression!r}"
                )
            return environment[node.id]
        if isinstance(node, ast.UnaryOp):
            value = ev(node.operand)
            if isinstance(node.op, ast.USub):
                return -value
            if isinstance(node.op, ast.UAdd):
                return +value
            if isinstance(node.op, ast.Not):
                return not value
        if isinstance(node, ast.BinOp):
            operation = _BINARY_OPS.get(type(node.op))
            if operation is None:
                raise CausalModelError("unsupported binary operator")
            return operation(ev(node.left), ev(node.right))
        if isinstance(node, ast.BoolOp):
            values = [ev(value) for value in node.values]
            if isinstance(node.op, ast.And):
                # Python semantics: return the first falsy value, else the last.
                result = values[0]
                for value in values[1:]:
                    if not result:
                        return result
                    result = value
                return result
            if isinstance(node.op, ast.Or):
                # Python semantics: return the first truthy value, else the last.
                result = values[0]
                for value in values[1:]:
                    if result:
                        return result
                    result = value
                return result
        if isinstance(node, ast.Compare):
            left = ev(node.left)
            for op, comparator in zip(node.ops, node.comparators):
                operation = _COMPARE_OPS.get(type(op))
                if operation is None:
                    raise CausalModelError("unsupported comparison")
                right = ev(comparator)
                if not operation(left, right):
                    return False
                left = right
            return True
        if isinstance(node, ast.IfExp):
            return ev(node.body) if ev(node.test) else ev(node.orelse)
        raise CausalModelError(
            f"unsupported expression construct {type(node).__name__}"
        )

    return ev(tree.body)


@dataclass(frozen=True)
class Variable:
    """A causal variable with a finite domain."""

    name: str
    domain: Tuple[Any, ...]
    exogenous: bool = False
    description: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name:
            raise CausalModelError("variable name must be a non-empty string")
        domain = tuple(self.domain)
        if not domain:
            raise CausalModelError(f"variable {self.name!r} has an empty domain")
        object.__setattr__(self, "domain", domain)
        object.__setattr__(self, "description", str(self.description or ""))

    def __repr__(self) -> str:
        kind = "exogenous" if self.exogenous else "endogenous"
        return f"Variable({self.name!r}, {self.domain!r}, {kind})"


@dataclass(frozen=True)
class StructuralEquation:
    """A deterministic structural equation for one endogenous variable."""

    target: str
    parents: Tuple[str, ...] = ()
    expression: Optional[str] = None
    function: Optional[Callable[[Mapping[str, Any]], Any]] = None
    description: str = ""

    def __post_init__(self) -> None:
        if not self.target:
            raise CausalModelError("equation target must be non-empty")
        parents = tuple(str(p) for p in self.parents)
        if len(parents) != len(set(parents)):
            raise CausalModelError("equation parents must be unique")
        if self.expression is None and self.function is None:
            raise CausalModelError(
                f"equation for {self.target!r} needs an expression or function"
            )
        if self.expression is not None and self.function is not None:
            raise CausalModelError(
                f"equation for {self.target!r} cannot have both expression and function"
            )
        object.__setattr__(self, "parents", parents)
        object.__setattr__(self, "description", str(self.description or ""))

    def evaluate(self, environment: Mapping[str, Any]) -> Any:
        missing = [p for p in self.parents if p not in environment]
        if missing:
            raise CausalModelError(
                f"equation for {self.target!r} is missing parents: {missing}"
            )
        if self.expression is not None:
            return evaluate_expression(self.expression, environment)
        assert self.function is not None
        # Python functions cannot be dependency-checked statically.  Restrict
        # the environment to the declared parents so that reading any other
        # variable is rejected as an undeclared dependency (H04).
        allowed = frozenset(self.parents)
        restricted = _DependencyCheckedMapping(
            {parent: environment[parent] for parent in self.parents},
            self.target,
            allowed,
        )
        return self.function(restricted)

    def __repr__(self) -> str:
        rhs = self.expression or "<function>"
        return f"StructuralEquation({self.target!r}, {self.parents!r}, {rhs!r})"


class CausalModel:
    """A finite deterministic acyclic structural causal model."""

    def __init__(
        self,
        variables: Iterable[Variable],
        equations: Iterable[StructuralEquation],
        name: str = "",
        description: str = "",
    ) -> None:
        self.variables: Dict[str, Variable] = {}
        for variable in variables:
            if variable.name in self.variables:
                raise CausalModelError(f"duplicate variable {variable.name!r}")
            self.variables[variable.name] = variable
        self.equations: Dict[str, StructuralEquation] = {}
        for equation in equations:
            if equation.target in self.equations:
                raise CausalModelError(
                    f"duplicate equation for {equation.target!r}"
                )
            self.equations[equation.target] = equation
        self.name = str(name or "")
        self.description = str(description or "")
        self.exogenous: FrozenSet[str] = frozenset(
            name for name, variable in self.variables.items() if variable.exogenous
        )
        # Structural evaluations are cached because actual-cause searches call
        # ``evaluate`` many times on repeated intervention worlds.  The model is
        # treated as immutable after construction; callers that mutate it must
        # call :meth:`clear_cache`.  The cache is bounded and never changes the
        # result of an evaluation.
        self._topological_cache: Optional[Tuple[str, ...]] = None
        self._evaluation_cache: Dict[Any, Dict[str, Any]] = {}
        self._hash_cache: Optional[str] = None
        self._cache_max_entries = 100_000
        self._validate()

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------
    def validate(self) -> List[str]:
        """Return a list of validation errors (empty when the model is valid)."""
        issues: List[str] = []
        for name, equation in self.equations.items():
            if name not in self.variables:
                issues.append(f"equation target {name!r} is not a variable")
            if name in self.exogenous:
                issues.append(
                    f"exogenous variable {name!r} must not have a structural equation"
                )
            for parent in equation.parents:
                if parent not in self.variables:
                    issues.append(
                        f"equation for {name!r} references unknown parent {parent!r}"
                    )
            if equation.expression is not None:
                try:
                    validate_expression(equation.expression)
                    names = expression_names(equation.expression)
                except CausalModelError as exc:
                    issues.append(f"equation for {name!r} has {exc}")
                else:
                    unknown = sorted(names - set(self.variables))
                    if unknown:
                        issues.append(
                            f"equation for {name!r} references unknown "
                            f"variable(s) {unknown}"
                        )
                    undeclared = sorted(names - set(equation.parents))
                    if undeclared:
                        issues.append(
                            f"equation for {name!r} references undeclared "
                            f"parent(s) {undeclared}; the causal graph must "
                            "match the equation"
                        )
        for name in self.variables:
            if name not in self.exogenous and name not in self.equations:
                issues.append(
                    f"endogenous variable {name!r} has no structural equation"
                )
        try:
            self.topological_order()
        except CausalModelError as exc:
            issues.append(str(exc))
        return issues

    def _validate(self) -> None:
        issues = self.validate()
        if issues:
            raise CausalModelError("invalid causal model: " + "; ".join(issues))

    def topological_order(self) -> Tuple[str, ...]:
        """Return a deterministic topological order of endogenous variables."""
        if self._topological_cache is not None:
            return self._topological_cache
        order: List[str] = []
        visiting: Set[str] = set()
        visited: Set[str] = set()

        def visit(name: str) -> None:
            if name in visited:
                return
            if name in visiting:
                raise CausalModelError(f"cycle detected involving {name!r}")
            visiting.add(name)
            equation = self.equations.get(name)
            if equation is not None:
                for parent in equation.parents:
                    visit(parent)
            visiting.remove(name)
            visited.add(name)
            if name not in self.exogenous:
                order.append(name)

        for name in sorted(self.variables):
            visit(name)
        self._topological_cache = tuple(order)
        return self._topological_cache

    def parents(self, name: str) -> Tuple[str, ...]:
        equation = self.equations.get(name)
        return equation.parents if equation is not None else ()

    def children(self, name: str) -> Tuple[str, ...]:
        return tuple(
            sorted(
                other
                for other, equation in self.equations.items()
                if name in equation.parents
            )
        )

    def graph(self) -> List[Tuple[str, str]]:
        return sorted(
            (parent, target)
            for target, equation in self.equations.items()
            for parent in equation.parents
        )

    # ------------------------------------------------------------------
    # Evaluation
    # ------------------------------------------------------------------
    def evaluate(
        self,
        exogenous: Optional[Mapping[str, Any]] = None,
        interventions: Optional[Mapping[str, Any]] = None,
        context: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Evaluate the model under exogenous values and interventions.

        ``exogenous`` supplies the world/unit (values of exogenous variables).
        ``interventions`` implements the do-operator: the intervened variables
        are fixed and their structural equations are not used.

        ``context`` is accepted for backwards compatibility.  It is applied
        before evaluation, but every model variable is either exogenous
        (supplied by ``exogenous``) or endogenous (recomputed), so ``context``
        does not override structural equations.  Use ``interventions`` for the
        do-operator and :meth:`abduct` for observations.
        """
        exogenous = dict(exogenous or {})
        interventions = dict(interventions or {})
        context_map = dict(context or {})
        cache_key = (
            _freeze(exogenous),
            _freeze(interventions),
            _freeze(context_map),
        )
        cached = self._evaluation_cache.get(cache_key)
        if cached is not None:
            return dict(cached)
        environment: Dict[str, Any] = dict(context_map)
        missing = [name for name in self.exogenous if name not in exogenous]
        if missing:
            raise CausalModelError(
                f"missing exogenous values for {sorted(missing)}"
            )
        environment.update({name: exogenous[name] for name in self.exogenous})
        for name, value in interventions.items():
            if name not in self.variables:
                raise CausalModelError(f"intervention on unknown variable {name!r}")
            environment[name] = value
        for name in self.topological_order():
            if name in interventions:
                continue
            equation = self.equations[name]
            environment[name] = equation.evaluate(environment)
        for name, variable in self.variables.items():
            if name in environment and environment[name] not in variable.domain:
                raise CausalModelError(
                    f"value {environment[name]!r} of {name!r} is outside its domain"
                )
        if len(self._evaluation_cache) >= self._cache_max_entries:
            self._evaluation_cache.clear()
        self._evaluation_cache[cache_key] = dict(environment)
        return environment

    def clear_cache(self) -> None:
        """Invalidate cached evaluations after an intentional model mutation."""
        self._evaluation_cache.clear()
        self._topological_cache = None
        self._hash_cache = None

    def do(
        self,
        interventions: Mapping[str, Any],
        exogenous: Optional[Mapping[str, Any]] = None,
        context: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        return self.evaluate(exogenous=exogenous, interventions=interventions, context=context)

    # ------------------------------------------------------------------
    # Abduction and counterfactuals
    # ------------------------------------------------------------------
    def exogenous_assignments(self, limit: int = 1_000_000) -> Iterable[Dict[str, Any]]:
        if not self.exogenous:
            yield {}
            return
        names = sorted(self.exogenous)
        domains = [self.variables[name].domain for name in names]
        total = 1
        for domain in domains:
            total *= len(domain)
        if total > limit:
            raise CausalLimit(
                f"exogenous enumeration requires {total} assignments, "
                f"exceeding limit={limit}"
            )
        for values in product(*domains):
            yield dict(zip(names, values))

    def abduct(
        self,
        observations: Mapping[str, Any],
        limit: int = 1_000_000,
    ) -> List[Dict[str, Any]]:
        """Return exogenous assignments consistent with the observations.

        Exhaustive over the finite exogenous domains; this is exact for finite
        deterministic models but exponential in the number of exogenous
        variables.  Observation variable names must be model variables and
        observation values must lie in the corresponding domains; otherwise a
        :class:`CausalModelError` is raised instead of silently returning no
        consistent assignment (H01).
        """
        unknown = sorted(set(observations) - set(self.variables))
        if unknown:
            raise CausalModelError(
                f"unknown observation variable(s) {unknown}; "
                f"model variables are {sorted(self.variables)}"
            )
        for name, value in observations.items():
            domain = self.variables[name].domain
            if value not in domain:
                raise CausalModelError(
                    f"observation {name}={value!r} is outside its domain "
                    f"{domain!r}"
                )
        solutions: List[Dict[str, Any]] = []
        for assignment in self.exogenous_assignments(limit=limit):
            # Do not swallow model errors: an assignment that cannot be
            # evaluated (undeclared dependency, out-of-domain value, ...) is a
            # model defect, not an inconsistent observation (H01/H04).
            world = self.evaluate(exogenous=assignment)
            if all(world.get(name) == value for name, value in observations.items()):
                solutions.append(assignment)
        return solutions

    def counterfactual(
        self,
        observations: Mapping[str, Any],
        interventions: Mapping[str, Any],
        query: Optional[str] = None,
        limit: int = 1_000_000,
    ) -> Dict[str, Any]:
        """Answer a counterfactual query by abduction, action and prediction.

        1. Abduction: find exogenous assignments consistent with the
           observations.
        2. Action: apply the interventions.
        3. Prediction: evaluate the resulting worlds.

        Returns the set of predicted values for ``query`` (or the full worlds)
        together with the abducted assignments.  When several exogenous
        assignments are consistent, all predicted outcomes are reported; no
        probability is invented.
        """
        assignments = self.abduct(observations, limit=limit)
        if not assignments:
            raise CausalModelError("no exogenous assignment is consistent with the observations")
        worlds = []
        values = []
        for assignment in assignments:
            world = self.evaluate(exogenous=assignment, interventions=interventions)
            worlds.append(world)
            if query is not None:
                values.append(world[query])
        return {
            "observations": dict(observations),
            "interventions": dict(interventions),
            "query": query,
            "exogenous_assignments": assignments,
            "worlds": worlds,
            "values": values,
            "unique": len(set(map(repr, values))) <= 1 if query is not None else None,
        }

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------
    def to_dict(self) -> Dict[str, Any]:
        variables = [
            {
                "name": variable.name,
                "domain": list(variable.domain),
                "exogenous": variable.exogenous,
                "description": variable.description,
            }
            for variable in sorted(self.variables.values(), key=lambda v: v.name)
        ]
        equations = []
        for name in sorted(self.equations):
            equation = self.equations[name]
            if equation.expression is None:
                raise CausalModelError(
                    f"equation for {name!r} uses a Python function and cannot be "
                    "serialized; use an expression"
                )
            equations.append(
                {
                    "target": equation.target,
                    "parents": list(equation.parents),
                    "expression": equation.expression,
                    "description": equation.description,
                }
            )
        return {
            "name": self.name,
            "description": self.description,
            "variables": variables,
            "equations": equations,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "CausalModel":
        variables = [
            Variable(
                name=item["name"],
                domain=tuple(item["domain"]),
                exogenous=bool(item.get("exogenous", False)),
                description=item.get("description", ""),
            )
            for item in data.get("variables", [])
        ]
        equations = [
            StructuralEquation(
                target=item["target"],
                parents=tuple(item.get("parents", [])),
                expression=item["expression"],
                description=item.get("description", ""),
            )
            for item in data.get("equations", [])
        ]
        return cls(
            variables,
            equations,
            name=data.get("name", ""),
            description=data.get("description", ""),
        )

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)

    def to_dot(self) -> str:
        def escape(value: Any) -> str:
            return str(value).replace("\\", "\\\\").replace('"', '\\"')

        lines = ["digraph CausalModel {", "  rankdir=LR;", "  node [shape=box];"]
        for name, variable in sorted(self.variables.items()):
            kind = "exogenous" if variable.exogenous else "endogenous"
            label = f"{escape(name)}\\n{kind}\\n{escape(variable.domain)}"
            lines.append(f'  "{escape(name)}" [label="{label}"];')
        for parent, target in self.graph():
            lines.append(f'  "{escape(parent)}" -> "{escape(target)}";')
        lines.append("}")
        return "\n".join(lines)

    def hash(self) -> str:
        if self._hash_cache is None:
            self._hash_cache = "M" + sha1(
                self.to_json().encode("utf-8")
            ).hexdigest()
        return self._hash_cache

    def __repr__(self) -> str:
        return (
            f"CausalModel({self.name!r}, variables={len(self.variables)}, "
            f"equations={len(self.equations)}, exogenous={sorted(self.exogenous)})"
        )
