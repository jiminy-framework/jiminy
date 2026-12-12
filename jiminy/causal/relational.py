## @file relational.py
## @brief Isolated first-order/relational causal layer (C29).

"""A limited first-order/relational layer over finite propositional SCMs.

The layer is deliberately small and isolated from the propositional core.  It
describes *schemas* parameterised by typed object variables and grounds them to
a finite :class:`~jiminy.causal.model.CausalModel`:

- object domains are finite sets of constants;
- a relational variable (fluent) has a name, a tuple of parameter types and a
  finite value domain; its ground instances are ``Name(c1, ..., ck)`` for every
  tuple of constants from the parameter domains;
- a relational equation is a template ``Target(params) <- Expression`` where the
  expression is a safe quantifier-free formula over fluent terms and bound
  parameters;
- grounding instantiates every template over all object assignments and returns
  a propositional model that is validated with ``CausalModel.validate``.

Supported fragment
------------------
- Finite object domains and finite fluent domains.
- Quantifier-free expressions built from ``and``/``or``/``not``, comparisons,
  arithmetic and conditionals (the same restricted expression language as the
  propositional core), plus fluent terms ``Fluent(param, ...)``.
- Grounding enumerates all object assignments; equations must be non-overlapping
  (the target parameters must cover every varying parameter).

Limitations
-----------
- No general first-order inference, unification, recursion or quantifiers.
- No function symbols, equality over objects, or open domains.
- Grounding is exhaustive and guarded by explicit limits, which raise
  :class:`FirstOrderCausalLimit` instead of returning a partial model.
- Object domains must be finite and known in advance; the layer does not learn
  them or the relational structure from data.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from itertools import product
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

from .model import (
    CausalModel,
    CausalModelError,
    StructuralEquation,
    Variable,
    validate_expression,
)


class FirstOrderCausalError(ValueError):
    """Raised when the relational schema or its grounding is invalid."""


class FirstOrderCausalLimit(RuntimeError):
    """Raised when grounding exceeds an explicit limit."""


_ALLOWED_TEMPLATE_NODES = (
    ast.Expression,
    ast.Constant,
    ast.Name,
    ast.Call,
    ast.BoolOp,
    ast.UnaryOp,
    ast.BinOp,
    ast.Compare,
    ast.IfExp,
    ast.And,
    ast.Or,
    ast.Not,
    ast.USub,
    ast.UAdd,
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
    ast.Load,
)


def _require_identifier(value: str, what: str) -> None:
    if not isinstance(value, str) or not value.isidentifier():
        raise FirstOrderCausalError(
            f"{what} must be a non-empty identifier, got {value!r}"
        )


def _unique(values: Sequence[Any], what: str) -> None:
    try:
        distinct = len(set(values))
    except TypeError as exc:
        raise FirstOrderCausalError(f"{what} must be hashable") from exc
    if distinct != len(values):
        raise FirstOrderCausalError(f"{what} must be unique")


@dataclass(frozen=True)
class ObjectDomain:
    """A finite object domain (type name plus constants)."""

    name: str
    constants: Tuple[Any, ...]

    def __post_init__(self) -> None:
        _require_identifier(self.name, "domain name")
        constants = tuple(self.constants)
        if not constants:
            raise FirstOrderCausalError(
                f"domain {self.name!r} must have at least one constant"
            )
        _unique(constants, f"constants of domain {self.name!r}")
        object.__setattr__(self, "constants", constants)

    def __repr__(self) -> str:
        return f"ObjectDomain({self.name!r}, {self.constants!r})"


@dataclass(frozen=True)
class RelationalVariable:
    """A fluent schema parameterised by typed object variables."""

    name: str
    parameter_types: Tuple[str, ...]
    domain: Tuple[Any, ...]
    exogenous: bool = False
    description: str = ""

    def __post_init__(self) -> None:
        _require_identifier(self.name, "fluent name")
        parameter_types = tuple(self.parameter_types)
        for type_name in parameter_types:
            _require_identifier(type_name, f"parameter type of {self.name!r}")
        domain = tuple(self.domain)
        if not domain:
            raise FirstOrderCausalError(
                f"fluent {self.name!r} must have a non-empty domain"
            )
        object.__setattr__(self, "parameter_types", parameter_types)
        object.__setattr__(self, "domain", domain)
        object.__setattr__(self, "description", str(self.description or ""))

    def __repr__(self) -> str:
        return (
            f"RelationalVariable({self.name!r}, {self.parameter_types!r}, "
            f"{self.domain!r}, exogenous={self.exogenous!r})"
        )


@dataclass(frozen=True)
class RelationalTerm:
    """A fluent term ``Name(p1, ..., pk)`` in a template."""

    name: str
    parameters: Tuple[str, ...]

    def __post_init__(self) -> None:
        _require_identifier(self.name, "term fluent name")
        parameters = tuple(self.parameters)
        for parameter in parameters:
            _require_identifier(parameter, f"parameter of term {self.name!r}")
        _unique(parameters, f"parameters of term {self.name!r}")
        object.__setattr__(self, "parameters", parameters)

    def __repr__(self) -> str:
        return f"RelationalTerm({self.name!r}, {self.parameters!r})"


@dataclass(frozen=True)
class RelationalEquation:
    """A template ``target <- expression`` over relational terms."""

    target: RelationalTerm
    parents: Tuple[RelationalTerm, ...]
    expression: str
    description: str = ""

    def __post_init__(self) -> None:
        parents = tuple(self.parents)
        if not isinstance(self.expression, str) or not self.expression.strip():
            raise FirstOrderCausalError("relational equation needs an expression")
        object.__setattr__(self, "parents", parents)
        object.__setattr__(self, "description", str(self.description or ""))

    def __repr__(self) -> str:
        return (
            f"RelationalEquation({self.target!r}, {self.parents!r}, "
            f"{self.expression!r})"
        )


class _Registry:
    """Assigns stable, readable identifiers to ground fluent terms."""

    def __init__(self) -> None:
        self._by_key: Dict[Tuple[str, Tuple[Any, ...]], str] = {}
        self._used: Dict[str, Tuple[str, Tuple[Any, ...]]] = {}

    def identifier(self, fluent: str, constants: Tuple[Any, ...]) -> str:
        key = (fluent, tuple(constants))
        existing = self._by_key.get(key)
        if existing is not None:
            return existing
        base = _ground_name(fluent, constants)
        candidate = base
        counter = 1
        while candidate in self._used and self._used[candidate] != key:
            candidate = f"{base}__{counter}"
            counter += 1
        self._used[candidate] = key
        self._by_key[key] = candidate
        return candidate


def _ground_name(fluent: str, constants: Tuple[Any, ...]) -> str:
    parts = [fluent]
    for constant in constants:
        token = re.sub(r"[^0-9A-Za-z_]", "_", str(constant))
        if not token or token[0].isdigit():
            token = "c_" + token
        parts.append(token)
    return "_".join(parts)


def _bind(
    bound: Dict[str, str], parameter: str, type_name: str
) -> None:
    existing = bound.get(parameter)
    if existing is not None and existing != type_name:
        raise FirstOrderCausalError(
            f"parameter {parameter!r} is used with conflicting types "
            f"{existing!r} and {type_name!r}"
        )
    bound[parameter] = type_name


def _parse_template(expression: str) -> ast.Expression:
    try:
        return ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise FirstOrderCausalError(
            f"invalid relational expression {expression!r}: {exc}"
        ) from exc


def _validate_template(
    tree: ast.Expression,
    variables_by_name: Mapping[str, RelationalVariable],
    bound: Dict[str, str],
) -> None:
    call_function_ids: Set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise FirstOrderCausalError(
                    "fluent terms must be plain name calls"
                )
            if node.keywords:
                raise FirstOrderCausalError(
                    "fluent terms must not use keyword arguments"
                )
            if any(not isinstance(arg, ast.Name) for arg in node.args):
                raise FirstOrderCausalError(
                    "fluent arguments must be bound parameters"
                )
            schema = variables_by_name.get(node.func.id)
            if schema is None:
                raise FirstOrderCausalError(
                    f"unknown fluent {node.func.id!r} in expression"
                )
            if len(node.args) != len(schema.parameter_types):
                raise FirstOrderCausalError(
                    f"fluent {node.func.id!r} expects "
                    f"{len(schema.parameter_types)} argument(s), "
                    f"got {len(node.args)}"
                )
            call_function_ids.add(id(node.func))
            for argument, type_name in zip(node.args, schema.parameter_types):
                _bind(bound, argument.id, type_name)

    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_TEMPLATE_NODES):
            raise FirstOrderCausalError(
                f"unsupported expression construct {type(node).__name__} "
                f"in {ast.unparse(tree)!r}"
            )
        if isinstance(node, ast.Name) and id(node) not in call_function_ids:
            if node.id not in bound:
                raise FirstOrderCausalError(
                    f"unbound parameter {node.id!r} in expression"
                )


class _Grounder(ast.NodeTransformer):
    def __init__(
        self,
        assignment: Mapping[str, Any],
        registry: _Registry,
    ) -> None:
        self.assignment = assignment
        self.registry = registry

    def visit_Call(self, node: ast.Call) -> ast.Name:
        assert isinstance(node.func, ast.Name)
        constants = tuple(self.assignment[arg.id] for arg in node.args)
        identifier = self.registry.identifier(node.func.id, constants)
        return ast.copy_location(
            ast.Name(id=identifier, ctx=ast.Load()), node
        )

    def visit_Name(self, node: ast.Name) -> ast.Constant:
        if node.id not in self.assignment:
            raise FirstOrderCausalError(
                f"unbound parameter {node.id!r} during grounding"
            )
        return ast.copy_location(
            ast.Constant(value=self.assignment[node.id]), node
        )


def _ground_expression(
    expression: str,
    assignment: Mapping[str, Any],
    registry: _Registry,
) -> str:
    tree = _parse_template(expression)
    grounder = _Grounder(assignment, registry)
    grounded = grounder.visit(tree)
    ast.fix_missing_locations(grounded)
    text = ast.unparse(grounded)
    try:
        validate_expression(text)
    except CausalModelError as exc:
        raise FirstOrderCausalError(
            f"grounded expression {text!r} is unsafe: {exc}"
        ) from exc
    return text


class FirstOrderCausalModel:
    """A finite relational schema that grounds to a propositional SCM."""

    def __init__(
        self,
        domains: Iterable[ObjectDomain],
        variables: Iterable[RelationalVariable],
        equations: Iterable[RelationalEquation],
        name: str = "",
        description: str = "",
    ) -> None:
        self.domains: Dict[str, ObjectDomain] = {}
        for domain in domains:
            if domain.name in self.domains:
                raise FirstOrderCausalError(
                    f"duplicate object domain {domain.name!r}"
                )
            self.domains[domain.name] = domain

        self.variables: Tuple[RelationalVariable, ...] = tuple(variables)
        self.variables_by_name: Dict[str, RelationalVariable] = {}
        for variable in self.variables:
            if variable.name in self.variables_by_name:
                raise FirstOrderCausalError(
                    f"duplicate fluent {variable.name!r}"
                )
            self.variables_by_name[variable.name] = variable

        self.equations: Tuple[RelationalEquation, ...] = tuple(equations)
        self.name = str(name or "")
        self.description = str(description or "")
        self._validate_schema()

    def _validate_schema(self) -> None:
        for variable in self.variables:
            for type_name in variable.parameter_types:
                if type_name not in self.domains:
                    raise FirstOrderCausalError(
                        f"fluent {variable.name!r} uses unknown object type "
                        f"{type_name!r}"
                    )
        for equation in self.equations:
            if equation.target.name not in self.variables_by_name:
                raise FirstOrderCausalError(
                    f"equation targets unknown fluent {equation.target.name!r}"
                )
            target_schema = self.variables_by_name[equation.target.name]
            if target_schema.exogenous:
                raise FirstOrderCausalError(
                    f"exogenous fluent {equation.target.name!r} must not have "
                    "an equation"
                )
            self._equation_parameters(equation)

    def _equation_parameters(
        self, equation: RelationalEquation
    ) -> Dict[str, str]:
        bound: Dict[str, str] = {}
        terms = (equation.target, *equation.parents)
        for term in terms:
            schema = self.variables_by_name.get(term.name)
            if schema is None:
                raise FirstOrderCausalError(
                    f"equation references unknown fluent {term.name!r}"
                )
            if len(term.parameters) != len(schema.parameter_types):
                raise FirstOrderCausalError(
                    f"term {term!r} has {len(term.parameters)} parameter(s), "
                    f"but fluent {term.name!r} expects "
                    f"{len(schema.parameter_types)}"
                )
            for parameter, type_name in zip(
                term.parameters, schema.parameter_types
            ):
                _bind(bound, parameter, type_name)

        tree = _parse_template(equation.expression)
        _validate_template(tree, self.variables_by_name, bound)
        return bound

    def ground(
        self,
        max_variables: int = 100_000,
        max_equations: int = 100_000,
    ) -> CausalModel:
        """Instantiate the schema into a finite propositional causal model."""
        if max_variables < 0 or max_equations < 0:
            raise FirstOrderCausalLimit(
                "grounding limits must be non-negative"
            )

        registry = _Registry()
        variables: List[Variable] = []
        for schema in self.variables:
            domain_values = [
                self.domains[type_name].constants
                for type_name in schema.parameter_types
            ]
            for constants in product(*domain_values):
                identifier = registry.identifier(schema.name, constants)
                variables.append(
                    Variable(
                        identifier,
                        schema.domain,
                        exogenous=schema.exogenous,
                        description=schema.description,
                    )
                )
                if len(variables) > max_variables:
                    raise FirstOrderCausalLimit(
                        f"grounding exceeded max_variables={max_variables}"
                    )

        equations: List[StructuralEquation] = []
        seen_targets: Set[str] = set()
        for equation in self.equations:
            parameter_types = self._equation_parameters(equation)
            parameter_names = sorted(parameter_types)
            domain_values = [
                self.domains[parameter_types[parameter]].constants
                for parameter in parameter_names
            ]
            for values in product(*domain_values):
                assignment = dict(zip(parameter_names, values))
                target_id = registry.identifier(
                    equation.target.name,
                    tuple(assignment[p] for p in equation.target.parameters),
                )
                if target_id in seen_targets:
                    raise FirstOrderCausalError(
                        f"grounding produced multiple equations for "
                        f"{target_id!r}; the target parameters must cover "
                        "every varying parameter"
                    )
                seen_targets.add(target_id)
                parent_ids = tuple(
                    registry.identifier(
                        term.name,
                        tuple(assignment[p] for p in term.parameters),
                    )
                    for term in equation.parents
                )
                expression = _ground_expression(
                    equation.expression, assignment, registry
                )
                equations.append(
                    StructuralEquation(
                        target_id,
                        parent_ids,
                        expression=expression,
                        description=equation.description,
                    )
                )
                if len(equations) > max_equations:
                    raise FirstOrderCausalLimit(
                        f"grounding exceeded max_equations={max_equations}"
                    )

        try:
            model = CausalModel(
                variables,
                equations,
                name=self.name,
                description=self.description
                or "Grounded from a finite relational causal schema.",
            )
        except CausalModelError as exc:
            raise FirstOrderCausalError(
                f"grounded model is invalid: {exc}"
            ) from exc
        issues = model.validate()
        if issues:
            raise FirstOrderCausalError(
                "grounded model is invalid: " + "; ".join(issues)
            )
        return model
