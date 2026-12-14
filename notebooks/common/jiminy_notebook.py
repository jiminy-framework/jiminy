"""Shared utilities for the JIMINY demonstration notebooks.

This module deliberately contains *presentation and reproducibility helpers*
only.  The reasoning itself is always performed by the public JIMINY APIs in the
notebook cells; no reasoning algorithm is reimplemented here.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import platform
import random
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple


def _find_repo_root() -> Path:
    """Locate the repository root without assuming an absolute machine path."""
    candidates = [Path.cwd().resolve(), Path(__file__).resolve().parents[2]]
    for start in candidates:
        current = start
        while True:
            if (current / "pyproject.toml").is_file() and (current / "jiminy").is_dir():
                return current
            if current == current.parent:
                break
            current = current.parent
    raise RuntimeError(
        "Could not locate the JIMINY repository root from the current working "
        "directory or the notebook helper location."
    )


REPO_ROOT = _find_repo_root()
NOTEBOOKS_DIR = REPO_ROOT / "notebooks"
SCENARIOS_DIR = REPO_ROOT / "scenarios"
ASSETS_DIR = NOTEBOOKS_DIR / "assets"
GENERATED_ASSETS_DIR = Path(
    os.environ.get("JIMINY_NOTEBOOK_ASSETS_DIR", ASSETS_DIR / "generated")
)


class GraphOutputs(dict):
    """A path mapping whose printed representation stays repository-relative."""

    def __repr__(self) -> str:
        rendered = {}
        for fmt, path in self.items():
            try:
                rendered[fmt] = str(path.relative_to(GENERATED_ASSETS_DIR))
            except ValueError:
                rendered[fmt] = path.name
        return repr(rendered)


for path in (str(REPO_ROOT), str(NOTEBOOKS_DIR), str(NOTEBOOKS_DIR / "common")):
    if path not in sys.path:
        sys.path.insert(0, path)


def repo_path(*parts: str) -> Path:
    """Return a repository-relative path as an absolute path."""
    return REPO_ROOT.joinpath(*parts)


def scenario_path(relative: str) -> Path:
    """Resolve a scenario path relative to the repository root."""
    candidate = REPO_ROOT / relative
    if not candidate.exists():
        raise FileNotFoundError(f"scenario not found: {relative}")
    return candidate


def environment_info() -> Dict[str, Any]:
    """Collect reproducibility metadata without machine-specific paths."""
    import jiminy

    info: Dict[str, Any] = {
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "platform": platform.system(),
        "jiminy_package_version": jiminy.PACKAGE_VERSION,
        "jiminy_release_label": jiminy.RELEASE_LABEL,
        "random_seed": 0,
    }
    try:
        info["git_commit"] = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=REPO_ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        info["git_commit"] = "unavailable"
    try:
        import graphviz  # noqa: F401

        info["graphviz_python"] = getattr(graphviz, "__version__", "installed")
    except Exception:
        info["graphviz_python"] = "unavailable"
    try:
        info["graphviz_dot"] = subprocess.check_output(
            ["dot", "-V"], stderr=subprocess.STDOUT, text=True
        ).strip()
    except Exception:
        info["graphviz_dot"] = "unavailable"
    try:
        import numpy as np

        info["numpy"] = np.__version__
    except Exception:
        info["numpy"] = "unavailable"
    return info


def display_environment() -> Dict[str, Any]:
    """Display the reproducibility metadata in a notebook."""
    info = environment_info()
    rows = [(key, value) for key, value in sorted(info.items())]
    display_table(["field", "value"], rows)
    return info


def display_table(headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> None:
    """Render a compact table in Jupyter (Markdown fallback outside Jupyter)."""
    rows = [list(row) for row in rows]
    try:
        from IPython.display import Markdown, display

        lines = [
            "| " + " | ".join(str(header) for header in headers) + " |",
            "|" + "|".join("---" for _ in headers) + "|",
        ]
        for row in rows:
            lines.append("| " + " | ".join(str(value) for value in row) + " |")
        display(Markdown("\n".join(lines)))
    except Exception:
        print(" | ".join(str(header) for header in headers))
        for row in rows:
            print(" | ".join(str(value) for value in row))


def display_markdown(text: str) -> None:
    try:
        from IPython.display import Markdown, display

        display(Markdown(text))
    except Exception:
        print(text)


@contextlib.contextmanager
def quiet():
    """Suppress diagnostic prints from the reasoning engines.

    The suppression is only for notebook readability; the returned values are
    the actual reasoning results.
    """
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        yield buffer


def load_jiminy_scenario(relative_path: str):
    """Load a legacy JIMINY YAML scenario and build a Jiminy engine."""
    from jiminy.engine import Jiminy
    from jiminy.yaml_loader import load_scenario

    parts = load_scenario(str(scenario_path(relative_path)))
    jim = Jiminy(
        parts[1],
        parts[2],
        parts[3],
        parts[4],
        parts[5],
        parts[6],
        parts[7],
        parts[8],
        parts[9],
    )
    return jim, parts


def load_phase_v_scenario(relative_path: str):
    """Load a versioned Phase V scenario file."""
    from jiminy.scenario import load_scenario_file

    return load_scenario_file(str(scenario_path(relative_path)))


def run_phase_v_scenario(relative_path: str) -> Dict[str, Any]:
    """Execute a versioned Phase V scenario through the public runner."""
    from jiminy.scenario import run_scenario_file

    return run_scenario_file(str(scenario_path(relative_path)))


def display_graph(
    graph,
    name: str,
    *,
    notebook_id: Optional[str] = None,
    formats: Sequence[str] = ("svg",),
    show: bool = True,
) -> Dict[str, Path]:
    """Render a ReasoningGraph with the unified engine and display it inline.

    Assets are written under ``notebooks/assets/generated/<notebook>/``.  SVG is
    preferred for publication-quality figures.  If Graphviz is unavailable the
    DOT/JSON data remains available and the notebook reports the limitation
    rather than silently substituting an image.
    """
    from jiminy.visualization import render_graph

    issues = graph.validate()
    if issues:
        raise AssertionError(f"invalid graph {name}: {issues}")
    folder = GENERATED_ASSETS_DIR / (notebook_id or "shared")
    folder.mkdir(parents=True, exist_ok=True)
    outputs: Dict[str, Path] = {}
    for fmt in formats:
        path = folder / f"{name}.{fmt}"
        try:
            outputs[fmt] = render_graph(graph, path, format=fmt)
        except Exception as exc:  # report, do not hide
            outputs[fmt] = path
            print(f"[visualization] {fmt} backend unavailable for {name}: {exc}")
            for fallback_fmt in ("dot", "json"):
                fallback_path = folder / f"{name}.{fallback_fmt}"
                try:
                    outputs[fallback_fmt] = render_graph(
                        graph, fallback_path, format=fallback_fmt
                    )
                except Exception:  # best-effort fallback
                    pass
    if show:
        try:
            from IPython.display import Image, SVG, display

            if "svg" in outputs and outputs["svg"].exists():
                display(SVG(filename=str(outputs["svg"])))
            elif "png" in outputs and outputs["png"].exists():
                display(Image(filename=str(outputs["png"])))
        except Exception:
            print(f"graph {name} written to {GraphOutputs(outputs)}")
    return GraphOutputs(outputs)


def display_explanation(explanation) -> None:
    """Render a versioned explanation record as Markdown."""
    from jiminy.explanation import render_markdown

    display_markdown(render_markdown(explanation))


def seed_everything(seed: int = 0) -> int:
    """Set deterministic seeds for the standard library and NumPy if present."""
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    try:
        import numpy as np

        np.random.seed(seed)
    except Exception:
        pass
    return seed


def timed(function, *args, **kwargs) -> Tuple[Any, float]:
    """Run a callable and return its result plus elapsed wall-clock seconds."""
    started = time.perf_counter()
    result = function(*args, **kwargs)
    return result, time.perf_counter() - started


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def assert_equal(actual: Any, expected: Any, message: str) -> None:
    if actual != expected:
        raise AssertionError(f"{message}: expected {expected!r}, got {actual!r}")


def as_json(data: Any) -> str:
    return json.dumps(data, indent=2, sort_keys=True, default=str)
