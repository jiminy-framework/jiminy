## @file config.py
## @brief Experiment configuration and ablation identifiers (C0-C5).

"""Evaluation configuration (Phase V §12).

The C0-C5 configurations from ``docs/JIMINY_EXPERIMENTAL_PROTOCOL.md`` are
encoded as explicit sets of reasoning stages.  A configuration never runs a
stage it does not declare, so ablation results reflect the actual subset.
"""

from __future__ import annotations

import importlib.metadata as importlib_metadata
import platform
import subprocess
import sys
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


CONFIGURATION_STAGES: Dict[str, frozenset] = {
    "C0": frozenset({"normative"}),
    "C1": frozenset({"aspic"}),
    "C2": frozenset({"causal"}),
    "C3": frozenset({"normative", "aspic"}),
    "C4": frozenset({"normative", "causal"}),
    "C5": frozenset({"normative", "aspic", "causal", "decision"}),
}


class EvaluationError(ValueError):
    """Raised for invalid evaluation configurations."""


@dataclass(frozen=True)
class ExperimentConfig:
    """A reproducible evaluation experiment."""

    experiment_id: str
    configuration: str
    scenario_dir: str = "scenarios/phase_v"
    output_dir: str = "experiments/results"
    seed: int = 0
    repeat: int = 1
    timeout_seconds: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.configuration not in CONFIGURATION_STAGES:
            raise EvaluationError(
                f"unknown configuration {self.configuration!r}; expected one of "
                f"{sorted(CONFIGURATION_STAGES)}"
            )
        if not isinstance(self.seed, int):
            raise EvaluationError("seed must be an integer")
        if not isinstance(self.repeat, int) or self.repeat < 1:
            raise EvaluationError("repeat must be a positive integer")
        if not self.experiment_id:
            raise EvaluationError("experiment_id must be non-empty")

    @property
    def stages(self) -> frozenset:
        return CONFIGURATION_STAGES[self.configuration]


def new_experiment_id(configuration: str, seed: int = 0) -> str:
    """Create a unique experiment identifier."""
    if configuration not in CONFIGURATION_STAGES:
        raise EvaluationError(f"unknown configuration {configuration!r}")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{configuration}-{stamp}-seed{seed}-{uuid.uuid4().hex[:8]}"


def capture_environment() -> Dict[str, Any]:
    """Capture the environment for reproducibility."""
    root = Path(__file__).resolve().parents[2]
    try:
        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, stderr=subprocess.DEVNULL
        ).decode("utf-8").strip()
    except (OSError, subprocess.CalledProcessError):
        revision = None
    packages: Dict[str, Optional[str]] = {}
    for name in (
        "jiminy-engine",
        "pyyaml",
        "pytest",
        "python-sat",
        "causalgraphicalmodels",
        "numpy",
        "graphviz",
        "matplotlib",
    ):
        try:
            packages[name] = importlib_metadata.version(name)
        except importlib_metadata.PackageNotFoundError:
            packages[name] = None
    return {
        "python": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "git_revision": revision,
        "packages": packages,
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
    }
