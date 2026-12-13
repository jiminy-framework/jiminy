#!/usr/bin/env python3
"""Capture environment metadata for reproducibility."""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jiminy.evaluation import capture_environment  # noqa: E402


def _git_status() -> Dict[str, Any]:
    try:
        status = subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT
        ).decode("utf-8").splitlines()
    except (OSError, subprocess.CalledProcessError):
        status = []
    modified = [line[3:] for line in status if line[:2].strip() and not line.startswith("??")]
    untracked = [line[3:] for line in status if line.startswith("??")]
    return {"modified": modified, "untracked": untracked}


def _memory() -> Dict[str, Any]:
    try:
        values = {}
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            key, value = line.split(":", 1)
            values[key.strip()] = value.strip()
        return {
            "mem_total": values.get("MemTotal"),
            "mem_available": values.get("MemAvailable"),
        }
    except OSError:
        return {}


def _dot_version() -> str | None:
    binary = shutil.which("dot")
    if binary is None:
        return None
    try:
        return subprocess.check_output([binary, "-V"], stderr=subprocess.STDOUT).decode(
            "utf-8"
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _optional_backends() -> Dict[str, bool]:
    backends = {}
    for module in ("pysat", "causalgraphicalmodels", "numpy", "matplotlib", "graphviz"):
        try:
            if module == "causalgraphicalmodels":
                # The package predates Python 3.10's removal of the
                # collections aliases; apply the same compatibility shim as the
                # optional differential tests.
                import collections
                import collections.abc

                for name in (
                    "Iterable",
                    "Mapping",
                    "MutableMapping",
                    "Sequence",
                    "Set",
                    "Hashable",
                    "Callable",
                ):
                    if not hasattr(collections, name):
                        setattr(collections, name, getattr(collections.abc, name))
            __import__(module)
            backends[module] = True
        except Exception:  # noqa: BLE001 - availability probe
            backends[module] = False
    backends["dot_binary"] = shutil.which("dot") is not None
    return backends


def main() -> int:
    environment = capture_environment()
    payload = {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "operating_system": platform.system(),
        "os_release": platform.release(),
        "cpu_count": os.cpu_count(),
        "memory": _memory(),
        "git_revision": environment.get("git_revision"),
        "git_status": _git_status(),
        "packages": environment.get("packages"),
        "optional_backends": _optional_backends(),
        "graphviz_dot_version": _dot_version(),
    }
    output = ROOT / "experiments" / "reproducibility" / "environment.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8"
    )
    print(json.dumps({"output": str(output), "git_revision": payload["git_revision"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
