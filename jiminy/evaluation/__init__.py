## @file __init__.py
## @brief Reproducible evaluation infrastructure (C0-C5 ablations).

from .config import (
    CONFIGURATION_STAGES,
    EvaluationError,
    ExperimentConfig,
    capture_environment,
    new_experiment_id,
)
from .harness import EvaluationHarness
from .policy_comparison import (
    compare_policies,
    evaluate_policy_on_scenario,
    run_policy_comparison,
    to_markdown,
)
from .visualization_acceptance import regenerate_acceptance

__all__ = [
    "CONFIGURATION_STAGES",
    "EvaluationError",
    "EvaluationHarness",
    "ExperimentConfig",
    "capture_environment",
    "new_experiment_id",
    "compare_policies",
    "evaluate_policy_on_scenario",
    "run_policy_comparison",
    "to_markdown",
    "regenerate_acceptance",
]
