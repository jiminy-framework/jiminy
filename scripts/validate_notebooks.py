#!/usr/bin/env python
"""Execute the Phase VI-C notebooks with a fresh kernel and validate them.

The script is intentionally independent of pytest so that ordinary regression
tests remain fast.  It can be run directly or from CI:

    python scripts/validate_notebooks.py --category smoke
    python scripts/validate_notebooks.py --category scenario_gallery --timeout 600
    python scripts/validate_notebooks.py --category all --timeout 600
    python scripts/validate_notebooks.py --category all --json-out report.json

Each notebook is executed in its own directory with a new kernel.  A notebook
is marked verified only if every cell executed without an error; assertion
failures surface as cell errors and are therefore detected.  No outputs are
written back to the source notebooks by this script.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"

CATEGORY_DIRS = {
    "smoke": ["00_getting_started", "01_normative_reasoning", "02_structured_argumentation", "03_causal_reasoning", "05_decision_making", "09_visualization"],
    "standard": [
        "00_getting_started", "01_normative_reasoning", "02_structured_argumentation",
        "03_causal_reasoning", "04_integrated_reasoning", "05_decision_making",
        "06_runtime_reasoning", "07_runtime_accountability", "08_explainability",
        "09_visualization", "10_case_studies",
    ],
    "long": ["11_scientific_evaluation"],
    "scenario_gallery": ["12_scenario_gallery"],
    "authority_exercises": ["13_authority_exercises"],
}

RECURSIVE_DIRS = {"12_scenario_gallery", "13_authority_exercises"}


def discover(category: str) -> List[Path]:
    if category == "all":
        directories = sorted(
            path for path in NOTEBOOKS.iterdir()
            if path.is_dir() and path.name[:2].isdigit()
        )
    else:
        directories = [NOTEBOOKS / name for name in CATEGORY_DIRS[category]]
    paths: List[Path] = []
    for directory in directories:
        if directory.exists():
            if directory.name in RECURSIVE_DIRS:
                paths.extend(
                    sorted(
                        path
                        for path in directory.rglob("*.ipynb")
                        if ".ipynb_checkpoints" not in path.parts
                    )
                )
            else:
                paths.extend(sorted(directory.glob("*.ipynb")))
    return paths


def notebook_category(path: Path) -> str:
    if "12_scenario_gallery" in path.parts:
        return "scenario_gallery"
    if "13_authority_exercises" in path.parts:
        return "authority_exercises"
    try:
        nb = nbformat.read(path, as_version=4)
        metadata = nb.get("metadata", {}).get("jiminy", {})
        return str(metadata.get("category", "standard"))
    except Exception:
        return "unknown"


def asset_count(root: Path) -> Dict[str, int]:
    if not root.exists():
        return {"svg": 0, "png": 0, "dot": 0, "json": 0}
    return {
        suffix: len(list(root.rglob(f"*.{suffix}")))
        for suffix in ("svg", "png", "dot", "json")
    }


def notebook_tiers(path: Path) -> List[str]:
    directory = path.parent.name
    tiers: List[str] = []
    if directory in CATEGORY_DIRS["smoke"]:
        tiers.append("smoke")
    if directory in CATEGORY_DIRS["standard"]:
        tiers.append("standard")
    if directory in CATEGORY_DIRS["long"]:
        tiers.append("long")
    if "12_scenario_gallery" in path.parts:
        tiers.append("scenario_gallery")
    if "13_authority_exercises" in path.parts:
        tiers.append("authority_exercises")
    return tiers or ["standard"]


ASSERTION_HELPERS = {"assert_true", "assert_equal", "assert_outcome"}


def _call_name(node: ast.Call) -> Optional[str]:
    if isinstance(node.func, ast.Name):
        return node.func.id
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    return None


def has_assertions(nb: Any) -> bool:
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        try:
            tree = ast.parse(cell.source)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Assert):
                return True
            if isinstance(node, ast.Call) and _call_name(node) in ASSERTION_HELPERS:
                return True
    return False


def execute(path: Path, timeout: int) -> Dict[str, Any]:
    started = time.perf_counter()
    record: Dict[str, Any] = {
        "notebook": str(path.relative_to(ROOT)),
        "category": notebook_category(path),
        "tiers": notebook_tiers(path),
        "status": "FAILED",
        "duration_seconds": None,
        "cells": 0,
        "code_cells": 0,
        "errors": [],
        "assets": {"svg": 0, "png": 0, "dot": 0, "json": 0},
    }
    try:
        nb = nbformat.read(path, as_version=4)
        nbformat.validate(nb)
        record["cells"] = len(nb.cells)
        record["code_cells"] = sum(1 for cell in nb.cells if cell.cell_type == "code")
        if not has_assertions(nb):
            record["errors"] = ["no executable assertions found"]
            return record
        with tempfile.TemporaryDirectory(prefix="jiminy-notebook-assets-") as assets_dir:
            previous = os.environ.get("JIMINY_NOTEBOOK_ASSETS_DIR")
            os.environ["JIMINY_NOTEBOOK_ASSETS_DIR"] = assets_dir
            try:
                client = NotebookClient(
                    nb,
                    timeout=timeout,
                    kernel_name="python3",
                    allow_errors=False,
                    resources={"metadata": {"path": str(path.parent)}},
                )
                client.execute()
            finally:
                if previous is None:
                    os.environ.pop("JIMINY_NOTEBOOK_ASSETS_DIR", None)
                else:
                    os.environ["JIMINY_NOTEBOOK_ASSETS_DIR"] = previous
            record["assets"] = asset_count(Path(assets_dir))
        error_outputs = [
            output
            for cell in nb.cells
            if cell.cell_type == "code"
            for output in cell.get("outputs", [])
            if output.output_type == "error"
        ]
        if error_outputs:
            record["errors"] = [output.get("evalue", "") for output in error_outputs]
        else:
            record["status"] = "VERIFIED"
    except CellExecutionError as exc:
        record["errors"] = [str(exc)[:2000]]
    except Exception as exc:  # noqa: BLE001 - report, do not hide
        record["errors"] = [f"{type(exc).__name__}: {exc}"]
    record["duration_seconds"] = round(time.perf_counter() - started, 4)
    return record


def environment() -> Dict[str, Any]:
    try:
        import jiminy

        package = jiminy.PACKAGE_VERSION
        label = jiminy.RELEASE_LABEL
    except Exception:
        package = None
        label = None
    versions: Dict[str, Optional[str]] = {}
    try:
        from importlib import metadata

        for name in ("nbformat", "nbclient", "nbconvert", "graphviz", "matplotlib"):
            try:
                versions[name] = metadata.version(name)
            except metadata.PackageNotFoundError:
                versions[name] = None
    except Exception:
        versions = {}
    try:
        graphviz_dot = subprocess.check_output(
            ["dot", "-V"], stderr=subprocess.STDOUT, text=True
        ).strip()
    except Exception:
        graphviz_dot = "unavailable"
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        commit = None
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "jiminy_package_version": package,
        "jiminy_release_label": label,
        "git_commit": commit,
        "seed": 0,
        "python_executable": Path(sys.executable).name,
        "kernel_name": "python3",
        "notebook_stack": versions,
        "graphviz_dot": graphviz_dot,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--category", choices=["smoke", "standard", "long", "scenario_gallery", "authority_exercises", "all"], default="smoke")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--json-out", type=Path)
    parser.add_argument("--markdown-out", type=Path)
    args = parser.parse_args(argv)

    paths = discover(args.category)
    if not paths:
        print(f"no notebooks found for category {args.category}", file=sys.stderr)
        return 2
    records = []
    for path in paths:
        print(f"executing {path.relative_to(ROOT)} ...", flush=True)
        record = execute(path, args.timeout)
        records.append(record)
        print(f"  {record['status']} ({record['duration_seconds']}s)", flush=True)

    report = {
        "category": args.category,
        "environment": environment(),
        "notebooks": records,
        "verified": sum(1 for record in records if record["status"] == "VERIFIED"),
        "failed": sum(1 for record in records if record["status"] != "VERIFIED"),
        "total": len(records),
    }
    print(json.dumps({key: report[key] for key in ("verified", "failed", "total")}, indent=2))
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"wrote {args.json_out}")
    if args.markdown_out:
        lines = [
            "# Notebook validation report",
            "",
            f"- Category: `{args.category}`",
            f"- Verified: {report['verified']}",
            f"- Failed: {report['failed']}",
            f"- Total: {report['total']}",
            "",
            "| Notebook | Tiers | Status | Duration (s) | Code cells | Total cells | SVG | PNG | Errors |",
            "|---|---|---|---:|---:|---:|---:|---:|---|",
        ]
        for record in records:
            lines.append(
                f"| `{record['notebook']}` | {', '.join(record['tiers'])} | {record['status']} | "
                f"{record['duration_seconds']} | {record['code_cells']} | {record['cells']} | "
                f"{record['assets']['svg']} | {record['assets']['png']} | "
                f"{'; '.join(record['errors'])[:200]} |"
            )
        args.markdown_out.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_out.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"wrote {args.markdown_out}")
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
