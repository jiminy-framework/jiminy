## @file __init__.py
## @brief Optional causal reasoning subsystem for JIMINY.

"""Optional causal reasoning subsystem.

The package is independent of the normative and ASPIC+ cores.  It implements
finite deterministic structural causal models, interventions, counterfactuals,
actual causation (Halpern–Pearl), responsibility and blame (Chockler–Halpern),
verification, and bridges to ASPIC+ and the JIMINY normative engine.
"""

from .causes import (
    CauseSearchResult,
    CauseSet,
    actual_causes,
    blame,
    causal_explanation,
    causal_responsibility,
    cause_responsibility,
    intervention_sensitivity,
    minimal_causal_explanations,
    responsibility_report,
)
from .learning import LearningError, learn_model
from .relational import (
    FirstOrderCausalError,
    FirstOrderCausalLimit,
    FirstOrderCausalModel,
    ObjectDomain,
    RelationalEquation,
    RelationalTerm,
    RelationalVariable,
)
from .model import (
    CausalLimit,
    CausalModel,
    CausalModelError,
    StructuralEquation,
    Variable,
    evaluate_expression,
    expression_names,
    validate_expression,
)
from .verification import (
    verify_actual_causes,
    verify_blame,
    verify_causal_explanation,
    verify_counterfactual,
    verify_intervention,
    verify_model,
    verify_responsibility,
)

__all__ = [
    "CausalLimit",
    "CausalModel",
    "CausalModelError",
    "CauseSearchResult",
    "CauseSet",
    "StructuralEquation",
    "Variable",
    "actual_causes",
    "blame",
    "causal_explanation",
    "causal_responsibility",
    "cause_responsibility",
    "evaluate_expression",
    "expression_names",
    "FirstOrderCausalError",
    "FirstOrderCausalLimit",
    "FirstOrderCausalModel",
    "intervention_sensitivity",
    "learn_model",
    "LearningError",
    "minimal_causal_explanations",
    "ObjectDomain",
    "RelationalEquation",
    "RelationalTerm",
    "RelationalVariable",
    "validate_expression",
    "responsibility_report",
    "verify_actual_causes",
    "verify_blame",
    "verify_causal_explanation",
    "verify_counterfactual",
    "verify_intervention",
    "verify_model",
    "verify_responsibility",
]
