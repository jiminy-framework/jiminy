## @file certificates.py
## @brief Independently checkable certificates for causal results.

"""Certificate generation and independent verification for causal results.

Certificates are designed so that a *verifier* can check them without trusting
the generator.  The verifier recomputes every obligation directly from the
model with :meth:`CausalModel.evaluate`; it does not call the production
:func:`jiminy.causal.causes.actual_causes` implementation.

Two kinds of claim are distinguished explicitly:

- **Positive witness certificates** prove that a specific claimed cause (with a
  specific witness) satisfies AC1, AC2(a) and AC2(b).  They do *not* prove AC3
  minimality or that the cause set is complete.
- **Completeness certificates** are obtained by exhaustive enumeration of all
  candidate cause sets.  They are exact for the finite model being checked, but
  they are *bounded exhaustive recomputation*, not a general mathematical proof
  and not a certificate in the proof-complexity sense.

Responsibility certificates establish ``1/(k+1)`` for the claimed witness.  A
witness with ``k`` changes is an upper bound; minimality of ``k`` is a universal
condition and is only established by exhaustive enumeration.
"""

from __future__ import annotations

from hashlib import sha1
from itertools import combinations, product
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .model import CausalModel, CausalModelError


def _model_fingerprint(model: CausalModel) -> str:
    """Stable fingerprint that also works for function-equation models.

    ``CausalModel.hash()`` requires serialisable (expression) equations.  When a
    model uses Python-function equations the fingerprint is a best-effort
    structural hash over variables and equations; it is *not* guaranteed stable
    across processes and is documented as such.
    """
    try:
        return model.hash()
    except CausalModelError:
        parts: List[str] = []
        for name in sorted(model.variables):
            variable = model.variables[name]
            parts.append(
                f"V:{name}:{variable.exogenous}:"
                f"{tuple(repr(value) for value in variable.domain)}"
            )
        for name in sorted(model.equations):
            equation = model.equations[name]
            rhs = (
                equation.expression
                if equation.expression is not None
                else f"function:{equation.function!r}"
            )
            parts.append(f"E:{name}:{tuple(equation.parents)}:{rhs}")
        return "MF" + sha1("|".join(parts).encode("utf-8")).hexdigest()


def _subsets(items: Sequence[str]) -> Iterable[Tuple[str, ...]]:
    for mask in range(2 ** len(items)):
        yield tuple(items[i] for i in range(len(items)) if (mask >> i) & 1)


def _normalize_causes(causes: Sequence[Mapping[str, Any]]) -> List[Any]:
    return sorted(
        (
            tuple(cause.get("variables", [])),
            tuple(repr(value) for value in cause.get("values", [])),
        )
        for cause in causes
    )


def _check_cause(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any,
    cause_vars: Sequence[str],
    variant: str,
    exclude_outcome: bool,
    max_evaluations: int,
) -> Optional[Dict[str, Any]]:
    """Directly check the Halpern–Pearl conditions for one candidate cause.

    This is an independent implementation of the definition (it does not use
    :mod:`jiminy.causal.causes`).  It returns the best witness found, or
    ``None``.  ``evaluations`` is bounded explicitly.
    """
    actual = model.evaluate(exogenous=exogenous)
    if actual[outcome_variable] != outcome_value:
        return None
    cause_vars = tuple(sorted(cause_vars))
    if any(len(model.variables[v].domain) <= 1 for v in cause_vars):
        return None
    actual_values = tuple(actual[v] for v in cause_vars)
    variables = sorted(
        v for v in model.variables
        if not (exclude_outcome and v == outcome_variable)
    )
    remaining = [v for v in variables if v not in cause_vars]
    alternative_domains = [
        [d for d in model.variables[v].domain if d != actual[v]]
        for v in cause_vars
    ]
    if any(not domain for domain in alternative_domains):
        return None
    evaluations = 0
    best: Optional[Dict[str, Any]] = None
    best_changes: Optional[int] = None
    for alternative in product(*alternative_domains):
        for witness_size in range(len(remaining) + 1):
            for witness_vars in combinations(remaining, witness_size):
                witness_domains = [
                    model.variables[v].domain for v in witness_vars
                ]
                for witness_values in (
                    product(*witness_domains) if witness_vars else [()]
                ):
                    changes = sum(
                        1
                        for v, value in zip(witness_vars, witness_values)
                        if value != actual[v]
                    )
                    if best_changes is not None and changes >= best_changes:
                        continue
                    base = {v: value for v, value in zip(cause_vars, alternative)}
                    base.update(
                        {
                            v: value
                            for v, value in zip(witness_vars, witness_values)
                        }
                    )
                    evaluations += 1
                    if evaluations > max_evaluations:
                        raise CausalModelError(
                            "certificate check exceeded the evaluation limit"
                        )
                    witness_world = model.evaluate(
                        exogenous=exogenous, interventions=base
                    )
                    if witness_world[outcome_variable] == outcome_value:
                        continue
                    z_vars = [v for v in variables if v not in witness_vars]
                    w_subsets = (
                        list(_subsets(witness_vars))
                        if variant == "updated"
                        else [()]
                    )
                    sufficient = True
                    for w_subset in w_subsets:
                        for z_subset in _subsets(z_vars):
                            interventions = dict(base)
                            interventions.update(
                                {v: actual[v] for v in w_subset}
                            )
                            interventions.update(
                                {v: actual[v] for v in z_subset}
                            )
                            interventions.update(
                                {
                                    v: value
                                    for v, value in zip(
                                        cause_vars, actual_values
                                    )
                                }
                            )
                            evaluations += 1
                            if evaluations > max_evaluations:
                                raise CausalModelError(
                                    "certificate check exceeded the evaluation "
                                    "limit"
                                )
                            if (
                                model.evaluate(
                                    exogenous=exogenous,
                                    interventions=interventions,
                                )[outcome_variable]
                                != outcome_value
                            ):
                                sufficient = False
                                break
                        if not sufficient:
                            break
                    if sufficient:
                        best = {
                            "variables": list(cause_vars),
                            "values": list(actual_values),
                            "alternative_values": list(alternative),
                            "witness_variables": list(witness_vars),
                            "witness_values": list(witness_values),
                            "witness_changes": changes,
                        }
                        best_changes = changes
                        if changes == 0:
                            return best
    return best


def build_cause_certificate(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any,
    cause_vars: Sequence[str],
    alternative_values: Sequence[Any],
    witness_variables: Sequence[str] = (),
    witness_values: Sequence[Any] = (),
    variant: str = "original",
    exclude_outcome: bool = True,
) -> Dict[str, Any]:
    """Build a positive witness certificate for one claimed cause."""
    if variant not in ("original", "updated"):
        raise ValueError("variant must be 'original' or 'updated'")
    cause_vars = tuple(cause_vars)
    alternative_values = tuple(alternative_values)
    witness_variables = tuple(witness_variables)
    witness_values = tuple(witness_values)
    if len(cause_vars) != len(alternative_values):
        raise ValueError(
            "cause_vars and alternative_values must have the same length"
        )
    if len(witness_variables) != len(witness_values):
        raise ValueError(
            "witness_variables and witness_values must have the same length"
        )
    unknown = sorted(
        {
            variable
            for variable in (*cause_vars, *witness_variables)
            if variable not in model.variables
        }
    )
    if unknown:
        raise CausalModelError(f"unknown certificate variable(s) {unknown}")
    if outcome_variable not in model.variables:
        raise CausalModelError(f"unknown outcome variable {outcome_variable!r}")
    actual = model.evaluate(exogenous=exogenous)
    # Sort variables and their associated values together so alignment is
    # preserved (H04/H02 review finding).
    cause_pairs = sorted(
        zip(cause_vars, alternative_values), key=lambda pair: pair[0]
    )
    cause_vars = tuple(variable for variable, _ in cause_pairs)
    alternative_values = tuple(value for _, value in cause_pairs)
    witness_pairs = sorted(
        zip(witness_variables, witness_values), key=lambda pair: pair[0]
    )
    witness_variables = tuple(variable for variable, _ in witness_pairs)
    witness_values = tuple(value for _, value in witness_pairs)
    cause_values = tuple(actual[v] for v in cause_vars)
    witness_changes = sum(
        1
        for v, value in zip(witness_variables, witness_values)
        if value != actual[v]
    )
    return {
        "kind": "causal_cause_witness",
        "model_hash": _model_fingerprint(model),
        "exogenous": dict(exogenous),
        "outcome_variable": outcome_variable,
        "outcome_value": outcome_value,
        "variant": variant,
        "exclude_outcome": bool(exclude_outcome),
        "cause": {
            "variables": list(cause_vars),
            "values": list(cause_values),
        },
        "alternative_values": list(alternative_values),
        "witness": {
            "variables": list(witness_variables),
            "values": list(witness_values),
        },
        "witness_changes": witness_changes,
        "responsibility": 1.0 / (witness_changes + 1),
        "proves": {
            "positive_witness": True,
            "minimality": False,
            "completeness": False,
        },
        "limitations": [
            "a witness establishes AC1, AC2(a) and AC2(b) only",
            "AC3 minimality is a universal condition and is not established "
            "by a single witness",
            "completeness of the cause set requires exhaustive enumeration",
        ],
    }


def verify_cause_certificate(
    model: CausalModel,
    certificate: Mapping[str, Any],
    max_evaluations: int = 200_000,
) -> Dict[str, Any]:
    """Verify a positive witness certificate directly from the model."""
    errors: List[str] = []
    checks: Dict[str, Any] = {}
    if certificate.get("model_hash") != _model_fingerprint(model):
        errors.append("model hash mismatch")
    checks["model_hash_matches"] = certificate.get("model_hash") == _model_fingerprint(model)

    exogenous = certificate.get("exogenous", {})
    outcome_variable = certificate.get("outcome_variable")
    outcome_value = certificate.get("outcome_value")
    variant = certificate.get("variant", "original")
    exclude_outcome = bool(certificate.get("exclude_outcome", True))
    cause = certificate.get("cause", {})
    cause_vars = tuple(cause.get("variables", []))
    alternative_values = tuple(certificate.get("alternative_values", []))
    witness = certificate.get("witness", {})
    witness_variables = tuple(witness.get("variables", []))
    witness_values = tuple(witness.get("values", []))

    try:
        actual = model.evaluate(exogenous=exogenous)
    except CausalModelError as exc:
        errors.append(f"cannot evaluate model: {exc}")
        actual = {}

    # AC1
    ac1 = (
        outcome_variable in model.variables
        and outcome_variable in actual
        and actual[outcome_variable] == outcome_value
        and all(
            actual.get(v) == value
            for v, value in zip(cause_vars, cause.get("values", []))
        )
        and len(cause_vars) == len(cause.get("values", []))
    )
    checks["ac1"] = ac1
    if not ac1:
        errors.append("AC1 fails: the cause/outcome are not true in the actual world")

    # Well-formedness
    known = set(model.variables)
    duplicate_cause = len(cause_vars) != len(set(cause_vars))
    duplicate_witness = len(witness_variables) != len(set(witness_variables))
    self_cause = bool(
        exclude_outcome and outcome_variable in cause_vars
    )
    well_formed = (
        all(v in known for v in cause_vars)
        and all(v in known for v in witness_variables)
        and len(alternative_values) == len(cause_vars)
        and len(witness_values) == len(witness_variables)
        and not (set(cause_vars) & set(witness_variables))
        and not duplicate_cause
        and not duplicate_witness
        and not self_cause
    )
    checks["well_formed"] = well_formed
    checks["no_duplicate_cause_variables"] = not duplicate_cause
    checks["no_duplicate_witness_variables"] = not duplicate_witness
    checks["self_cause_rejected"] = not self_cause
    if not well_formed:
        errors.append("certificate cause/witness is not well formed")
    if duplicate_cause:
        errors.append("certificate repeats a cause variable")
    if duplicate_witness:
        errors.append("certificate repeats a witness variable")
    if self_cause:
        errors.append(
            "certificate uses the outcome variable as a cause although "
            "exclude_outcome=True"
        )

    ac2a = False
    ac2b = False
    if ac1 and well_formed:
        base = {
            v: value for v, value in zip(cause_vars, alternative_values)
        }
        base.update(
            {v: value for v, value in zip(witness_variables, witness_values)}
        )
        try:
            witness_world = model.evaluate(
                exogenous=exogenous, interventions=base
            )
            ac2a = witness_world[outcome_variable] != outcome_value
        except CausalModelError as exc:
            errors.append(f"AC2(a) evaluation failed: {exc}")
        checks["ac2a"] = ac2a
        if not ac2a:
            errors.append("AC2(a) fails: the witness does not make the outcome false")

        if ac2a:
            variables = sorted(
                v for v in model.variables
                if not (exclude_outcome and v == outcome_variable)
            )
            z_vars = [v for v in variables if v not in witness_variables]
            w_subsets = (
                list(_subsets(witness_variables))
                if variant == "updated"
                else [()]
            )
            actual_values = {v: actual[v] for v in cause_vars}
            obligations = 0
            try:
                ac2b = True
                for w_subset in w_subsets:
                    for z_subset in _subsets(z_vars):
                        interventions = dict(base)
                        interventions.update(
                            {v: actual[v] for v in w_subset}
                        )
                        interventions.update(
                            {v: actual[v] for v in z_subset}
                        )
                        interventions.update(actual_values)
                        obligations += 1
                        if obligations > max_evaluations:
                            raise CausalModelError(
                                "AC2(b) verification exceeded the evaluation "
                                "limit"
                            )
                        if (
                            model.evaluate(
                                exogenous=exogenous,
                                interventions=interventions,
                            )[outcome_variable]
                            != outcome_value
                        ):
                            ac2b = False
                            break
                    if not ac2b:
                        break
                checks["ac2b_obligations_checked"] = obligations
            except CausalModelError as exc:
                errors.append(f"AC2(b) evaluation failed: {exc}")
                ac2b = False
            checks["ac2b"] = ac2b
            if not ac2b:
                errors.append(
                    "AC2(b) fails: sufficiency does not hold for every "
                    "required subset"
                )

    witness_changes = certificate.get("witness_changes")
    computed_changes = sum(
        1
        for v, value in zip(witness_variables, witness_values)
        if actual.get(v) != value
    )
    checks["witness_changes_matches"] = witness_changes == computed_changes
    if witness_changes != computed_changes:
        errors.append("witness change count mismatch")
    expected_responsibility = 1.0 / (computed_changes + 1)
    checks["responsibility_matches"] = (
        certificate.get("responsibility") is not None
        and abs(float(certificate["responsibility"]) - expected_responsibility)
        < 1e-9
    )
    if not checks["responsibility_matches"]:
        errors.append("responsibility does not equal 1/(k+1)")

    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "independent_witness_check",
        "errors": errors,
        "checks": checks,
        "proves": {
            "positive_witness": verified,
            "minimality": False,
            "completeness": False,
        },
        "model_hash": _model_fingerprint(model),
    }


def verify_causes_complete(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any,
    claimed_causes: Sequence[Mapping[str, Any]],
    variant: str = "original",
    exclude_outcome: bool = True,
    max_evaluations: int = 200_000,
) -> Dict[str, Any]:
    """Verify completeness/minimality by exhaustive recomputation.

    This is a *bounded exhaustive* check for the finite model: it enumerates
    every candidate cause set with the independent :func:`_check_cause`, keeps
    the minimal ones, and compares them with the claim.  It is not a general
    proof and it is not a proof-complexity certificate.
    """
    errors: List[str] = []
    if outcome_variable not in model.variables:
        errors.append(f"unknown outcome variable {outcome_variable!r}")
        return {
            "verified": False,
            "verification_status": "FAILED",
            "verification_kind": "exhaustive_recomputation",
            "errors": errors,
            "checks": {"completeness": False},
            "proves": {
                "positive_witness": False,
                "minimality": False,
                "completeness": False,
            },
            "claimed_causes": _normalize_causes(claimed_causes),
            "recomputed_causes": [],
            "model_hash": _model_fingerprint(model),
        }
    if outcome_value is None:
        outcome_value = model.evaluate(exogenous=exogenous)[outcome_variable]
    variables = sorted(
        v for v in model.variables
        if not (exclude_outcome and v == outcome_variable)
    )
    found: List[Dict[str, Any]] = []
    try:
        for size in range(1, len(variables) + 1):
            for subset in combinations(variables, size):
                witness = _check_cause(
                    model,
                    exogenous,
                    outcome_variable,
                    outcome_value,
                    subset,
                    variant,
                    exclude_outcome,
                    max_evaluations,
                )
                if witness is not None:
                    found.append(witness)
    except CausalModelError as exc:
        errors.append(f"cannot exhaustively recompute causes: {exc}")

    minimal: List[Dict[str, Any]] = []
    for candidate in found:
        key = frozenset(candidate["variables"])
        if not any(
            frozenset(other["variables"]) < key for other in found
        ):
            minimal.append(candidate)
    actual = _normalize_causes(minimal)
    claimed = _normalize_causes(claimed_causes)
    checks = {
        "completeness": actual == claimed,
        "method": "exhaustive_recomputation",
        "candidates_considered": 2 ** len(variables),
    }
    if actual != claimed:
        errors.append("claimed cause set is not the complete minimal cause set")
    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "exhaustive_recomputation",
        "errors": errors,
        "checks": checks,
        "proves": {
            "positive_witness": verified,
            "minimality": verified,
            "completeness": verified,
            "note": (
                "minimality and completeness are established by bounded "
                "exhaustive recomputation for this finite model, not by a "
                "general proof"
            ),
        },
        "claimed_causes": claimed,
        "recomputed_causes": actual,
        "model_hash": _model_fingerprint(model),
    }


def _cause_field(cause: Any, name: str) -> Any:
    if isinstance(cause, Mapping):
        return cause.get(name)
    return getattr(cause, name)


def build_responsibility_certificate(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    outcome_variable: str,
    outcome_value: Any,
    variable: str,
    causes: Sequence[Any],
    variant: str = "original",
    exclude_outcome: bool = True,
) -> Dict[str, Any]:
    """Build a responsibility certificate from minimal cause sets.

    Each containing cause carries a positive witness certificate.  The
    responsibility is the maximum ``1/(k+1)`` over those causes.  The result
    does **not** establish that the supplied cause set is complete; that
    requires :func:`verify_causes_complete`.
    """
    if variable not in model.variables:
        raise CausalModelError(f"unknown responsibility variable {variable!r}")
    if outcome_variable not in model.variables:
        raise CausalModelError(f"unknown outcome variable {outcome_variable!r}")
    certificates: List[Dict[str, Any]] = []
    for cause in causes:
        cause_vars = _cause_field(cause, "variables")
        if variable not in cause_vars:
            continue
        certificates.append(
            build_cause_certificate(
                model,
                exogenous,
                outcome_variable,
                outcome_value,
                cause_vars,
                _cause_field(cause, "alternative_values"),
                _cause_field(cause, "witness_variables"),
                _cause_field(cause, "witness_values"),
                variant=variant,
                exclude_outcome=exclude_outcome,
            )
        )
    responsibility = (
        max(cert["responsibility"] for cert in certificates)
        if certificates
        else 0.0
    )
    return {
        "kind": "causal_responsibility",
        "model_hash": _model_fingerprint(model),
        "exogenous": dict(exogenous),
        "outcome_variable": outcome_variable,
        "outcome_value": outcome_value,
        "variable": variable,
        "responsibility": responsibility,
        "cause_certificates": certificates,
        "proves": {
            "positive_witness": True,
            "minimality": False,
            "completeness": False,
            "note": (
                "responsibility is an upper bound over the supplied cause "
                "set; completeness of that set is not established"
            ),
        },
    }


def verify_responsibility_certificate(
    model: CausalModel, certificate: Mapping[str, Any]
) -> Dict[str, Any]:
    errors: List[str] = []
    if certificate.get("model_hash") != _model_fingerprint(model):
        errors.append("model hash mismatch")
    variable = certificate.get("variable")
    if variable not in model.variables:
        errors.append(f"unknown responsibility variable {variable!r}")
    values: List[float] = []
    for index, cause_certificate in enumerate(
        certificate.get("cause_certificates", [])
    ):
        cause_vars = cause_certificate.get("cause", {}).get("variables", [])
        if variable not in cause_vars:
            errors.append(
                f"cause certificate {index} does not contain the claimed "
                f"variable {variable!r}"
            )
        result = verify_cause_certificate(model, cause_certificate)
        if not result["verified"]:
            errors.append(f"cause certificate {index} failed: {result['errors']}")
        values.append(float(cause_certificate.get("responsibility", 0.0)))
    actual = max(values) if values else 0.0
    if abs(actual - float(certificate.get("responsibility", -1.0))) > 1e-9:
        errors.append(
            f"responsibility mismatch: expected "
            f"{certificate.get('responsibility')!r}, got {actual!r}"
        )
    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "independent_witness_check",
        "errors": errors,
        "actual": actual,
        "proves": {
            "positive_witness": verified and bool(values),
            "minimality": False,
            "completeness": False,
            "note": (
                "a zero responsibility with no cause certificates is only "
                "meaningful if the cause set is known to be complete"
            ),
        },
        "model_hash": _model_fingerprint(model),
    }


def build_blame_certificate(
    model: CausalModel,
    prior: Sequence[Tuple[Mapping[str, Any], float]],
    outcome_variable: str,
    outcome_value: Any,
    variable: str,
    max_worlds: int = 200_000,
) -> Dict[str, Any]:
    """Build a blame certificate (expected responsibility over a prior)."""
    from .causes import blame

    if variable not in model.variables:
        raise CausalModelError(f"unknown blame variable {variable!r}")
    if outcome_variable not in model.variables:
        raise CausalModelError(f"unknown outcome variable {outcome_variable!r}")
    result = blame(
        model,
        prior,
        outcome_variable,
        outcome_value,
        variable,
        max_worlds=max_worlds,
    )
    return {
        "kind": "causal_blame",
        "model_hash": _model_fingerprint(model),
        "prior": [
            {"exogenous": dict(assignment), "probability": float(probability)}
            for assignment, probability in prior
        ],
        "outcome_variable": outcome_variable,
        "outcome_value": outcome_value,
        "variable": variable,
        "blame": result["blame"],
        "contributions": result["contributions"],
        "proves": {
            "positive_witness": True,
            "minimality": False,
            "completeness": False,
            "note": (
                "blame is relative to the supplied epistemic state and "
                "inherits the cause-set completeness assumption"
            ),
        },
    }


def verify_blame_certificate(
    model: CausalModel, certificate: Mapping[str, Any]
) -> Dict[str, Any]:
    from .causes import blame

    errors: List[str] = []
    if certificate.get("model_hash") != _model_fingerprint(model):
        errors.append("model hash mismatch")
    variable = certificate.get("variable")
    outcome_variable = certificate.get("outcome_variable")
    if variable not in model.variables:
        errors.append(f"unknown blame variable {variable!r}")
    if outcome_variable not in model.variables:
        errors.append(f"unknown outcome variable {outcome_variable!r}")
    prior = [
        (entry["exogenous"], entry["probability"])
        for entry in certificate.get("prior", [])
    ]
    try:
        actual = blame(
            model,
            prior,
            outcome_variable,
            certificate.get("outcome_value"),
            variable,
        )["blame"]
    except (CausalModelError, ValueError) as exc:
        errors.append(f"cannot recompute blame: {exc}")
        actual = None
    if actual is None or abs(
        actual - float(certificate.get("blame", -1.0))
    ) > 1e-9:
        errors.append(
            f"blame mismatch: expected {certificate.get('blame')!r}, "
            f"got {actual!r}"
        )
    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "independent_recomputation",
        "errors": errors,
        "actual": actual,
        "proves": {
            "positive_witness": verified,
            "minimality": False,
            "completeness": False,
        },
        "model_hash": _model_fingerprint(model),
    }


def build_intervention_certificate(
    model: CausalModel,
    exogenous: Mapping[str, Any],
    interventions: Mapping[str, Any],
    query: str,
) -> Dict[str, Any]:
    if query not in model.variables:
        raise CausalModelError(f"unknown intervention query {query!r}")
    world = model.evaluate(exogenous=exogenous, interventions=interventions)
    return {
        "kind": "causal_intervention",
        "model_hash": _model_fingerprint(model),
        "exogenous": dict(exogenous),
        "interventions": dict(interventions),
        "query": query,
        "value": world[query],
        "proves": {"positive_witness": True, "completeness": False},
    }


def verify_intervention_certificate(
    model: CausalModel, certificate: Mapping[str, Any]
) -> Dict[str, Any]:
    errors: List[str] = []
    if certificate.get("model_hash") != _model_fingerprint(model):
        errors.append("model hash mismatch")
    query = certificate.get("query")
    if query not in model.variables:
        errors.append(f"unknown intervention query {query!r}")
    try:
        world = model.evaluate(
            exogenous=certificate.get("exogenous", {}),
            interventions=certificate.get("interventions", {}),
        )
        actual = world.get(query)
        if query not in world:
            errors.append(f"query {query!r} is not in the evaluated world")
    except CausalModelError as exc:
        errors.append(f"invalid intervention: {exc}")
        actual = None
    if actual != certificate.get("value"):
        errors.append(
            f"intervention mismatch: expected {certificate.get('value')!r}, "
            f"got {actual!r}"
        )
    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "independent_recomputation",
        "errors": errors,
        "actual": actual,
        "proves": {"positive_witness": verified, "completeness": False},
        "model_hash": _model_fingerprint(model),
    }


def build_counterfactual_certificate(
    model: CausalModel,
    observations: Mapping[str, Any],
    interventions: Mapping[str, Any],
    query: str,
) -> Dict[str, Any]:
    if query not in model.variables:
        raise CausalModelError(f"unknown counterfactual query {query!r}")
    result = model.counterfactual(
        observations=observations, interventions=interventions, query=query
    )
    return {
        "kind": "causal_counterfactual",
        "model_hash": _model_fingerprint(model),
        "observations": dict(observations),
        "interventions": dict(interventions),
        "query": query,
        "values": list(result["values"]),
        "unique": result["unique"],
        "proves": {
            "positive_witness": True,
            "completeness": bool(result["unique"]),
        },
    }


def verify_counterfactual_certificate(
    model: CausalModel, certificate: Mapping[str, Any]
) -> Dict[str, Any]:
    errors: List[str] = []
    if certificate.get("model_hash") != _model_fingerprint(model):
        errors.append("model hash mismatch")
    query = certificate.get("query")
    if query not in model.variables:
        errors.append(f"unknown counterfactual query {query!r}")
    try:
        result = model.counterfactual(
            observations=certificate.get("observations", {}),
            interventions=certificate.get("interventions", {}),
            query=query,
        )
        actual = sorted(repr(v) for v in result["values"])
        claimed = sorted(repr(v) for v in certificate.get("values", []))
        unique = result["unique"]
    except (CausalModelError, KeyError) as exc:
        errors.append(f"invalid counterfactual: {exc}")
        actual, claimed, unique = [], [], None
    if actual != claimed:
        errors.append(
            f"counterfactual mismatch: expected {claimed}, got {actual}"
        )
    if certificate.get("unique") != unique:
        errors.append("counterfactual uniqueness flag mismatch")
    verified = not errors
    return {
        "verified": verified,
        "verification_status": "VERIFIED" if verified else "FAILED",
        "verification_kind": "independent_recomputation",
        "errors": errors,
        "actual_values": actual,
        "proves": {
            "positive_witness": verified,
            "completeness": verified and bool(unique),
            "note": (
                "a unique outcome is still model-relative; non-unique results "
                "do not establish a single counterfactual outcome"
            ),
        },
        "model_hash": _model_fingerprint(model),
    }
