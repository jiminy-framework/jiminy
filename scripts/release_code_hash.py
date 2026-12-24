#!/usr/bin/env python3
## @file release_code_hash.py
## @brief Compute reproducible hashes of the executed code and write a release manifest.

"""Release manifest generator.

Computes two deterministic SHA-256 tree hashes over the working tree:

- ``executed_code_hash``: the package, CLI, TUI, tests, scenario inputs and
  packaging files that constitute the code exercised by the test suite.
- ``source_tree_hash``: the same set plus the repository scripts.

Generated artifacts (``.venv``, ``__pycache__``, ``*.png``, reports, experiment
outputs) and the pre-existing user files are excluded.  The manifest records the
base commit, the hashes, the test command/result, the environment and the file
hashes so the executed code can be verified independently of the base commit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


ROOT = Path(__file__).resolve().parents[1]

EXECUTED_GLOBS = (
    "jiminy/**/*.py",
    "cli/**/*.py",
    "tui/**/*.py",
    "tests/**/*.py",
    "scenarios/**/*.yaml",
    "scenarios/**/*.json",
    "pyproject.toml",
    "requirements.txt",
)

SOURCE_EXTRA_GLOBS = ("scripts/**/*.py",)

# Pre-existing user files that are deliberately not part of the package.
EXCLUDED = {
    "Example.md",
    "notebooks/Example.py",
    "scenarios/jair_alt.yaml",
}


def _collect(globs: Iterable[str]) -> List[str]:
    files = set()
    for pattern in globs:
        for path in ROOT.glob(pattern):
            if not path.is_file():
                continue
            relative = path.relative_to(ROOT).as_posix()
            if relative in EXCLUDED:
                continue
            files.add(relative)
    return sorted(files)


def _hash_files(files: Iterable[str]) -> Tuple[str, Dict[str, str]]:
    tree = hashlib.sha256()
    per_file: Dict[str, str] = {}
    for relative in files:
        data = (ROOT / relative).read_bytes()
        digest = hashlib.sha256(data)
        per_file[relative] = digest.hexdigest()
        tree.update(relative.encode("utf-8"))
        tree.update(b"\0")
        tree.update(digest.digest())
    return tree.hexdigest(), per_file


def _git_revision() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, stderr=subprocess.DEVNULL
        ).decode("utf-8").strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def _environment() -> Dict[str, object]:
    try:
        from jiminy.evaluation import capture_environment

        return capture_environment()
    except Exception:  # pragma: no cover - keep the script standalone
        return {
            "python": sys.version,
            "python_executable": sys.executable,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "git_revision": _git_revision(),
        }


def build_manifest(
    release: str,
    test_command: str,
    test_result: str,
    release_commit: str,
) -> Dict[str, object]:
    executed_files = _collect(EXECUTED_GLOBS)
    source_files = _collect(tuple(EXECUTED_GLOBS) + SOURCE_EXTRA_GLOBS)
    executed_hash, executed_hashes = _hash_files(executed_files)
    source_hash, _ = _hash_files(source_files)
    return {
        "manifest_version": "1.0",
        "release": release,
        "base_commit": _git_revision(),
        "release_commit": release_commit,
        "hash_algorithm": "sha256-tree (sorted relative path + NUL + file sha256 digest)",
        "executed_code_hash": executed_hash,
        "source_tree_hash": source_hash,
        "executed_file_count": len(executed_files),
        "source_file_count": len(source_files),
        "test_command": test_command,
        "test_result": test_result,
        "environment": _environment(),
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": {
            "executed_code": list(EXECUTED_GLOBS),
            "source_tree_extra": list(SOURCE_EXTRA_GLOBS),
            "excluded": sorted(EXCLUDED),
            "excluded_generated": [
                ".venv/",
                "__pycache__/",
                "*.png",
                "*.svg",
                "*.dot",
                "*.egg-info/",
                "reports/",
                "experiments/",
            ],
        },
        "files": executed_hashes,
    }


def render_markdown(manifest: Dict[str, object]) -> str:
    lines = [
        "# JIMINY Release Manifest",
        "",
        f"- Release: `{manifest['release']}`",
        f"- Base commit: `{manifest['base_commit']}`",
        f"- Release commit: `{manifest['release_commit']}`",
        f"- Hash algorithm: {manifest['hash_algorithm']}",
        "",
        "## Executed code hash",
        "",
        f"`{manifest['executed_code_hash']}`",
        "",
        "This hash covers the package, CLI, TUI, tests, scenario inputs and "
        "packaging files that were exercised by the test suite. It is the hash "
        "of the code actually executed, not merely the base commit.",
        "",
        "## Source tree hash",
        "",
        f"`{manifest['source_tree_hash']}`",
        "",
        "This hash additionally covers the repository scripts.",
        "",
        "## Verification",
        "",
        f"- Command: `{manifest['test_command']}`",
        f"- Result: {manifest['test_result']}",
        f"- Executed files: {manifest['executed_file_count']}",
        f"- Source files: {manifest['source_file_count']}",
        "",
        "## Scope",
        "",
    ]
    scope = manifest["scope"]
    for pattern in scope["executed_code"]:
        lines.append(f"- included: `{pattern}`")
    for pattern in scope["source_tree_extra"]:
        lines.append(f"- source-only: `{pattern}`")
    for path in scope["excluded"]:
        lines.append(f"- excluded user file: `{path}`")
    for path in scope["excluded_generated"]:
        lines.append(f"- excluded generated: `{path}`")
    lines.append("")
    lines.append("## Environment")
    lines.append("")
    environment = manifest["environment"]
    for key in ("python", "platform", "machine", "git_revision"):
        if key in environment:
            lines.append(f"- {key}: `{environment[key]}`")
    packages = environment.get("packages")
    if isinstance(packages, dict):
        lines.append("- packages:")
        for name, version in sorted(packages.items()):
            lines.append(f"  - {name}: `{version}`")
    lines.append("")
    lines.append(
        "Per-file SHA-256 digests are recorded in "
        "`docs/releases/JIMINY_RELEASE_MANIFEST.json`."
    )
    lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", default="v0.2.0-phase-v")
    parser.add_argument(
        "--test-command", default=".venv/bin/python -m pytest -q"
    )
    parser.add_argument("--test-result", default="not run")
    parser.add_argument(
        "--release-commit",
        default="recorded in the annotated release tag",
    )
    parser.add_argument(
        "--json-output", default="docs/releases/JIMINY_RELEASE_MANIFEST.json"
    )
    parser.add_argument(
        "--md-output", default="docs/releases/JIMINY_RELEASE_MANIFEST.md"
    )
    args = parser.parse_args(argv)

    manifest = build_manifest(
        args.release, args.test_command, args.test_result, args.release_commit
    )
    json_path = ROOT / args.json_output
    md_path = ROOT / args.md_output
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    md_path.write_text(render_markdown(manifest), encoding="utf-8")
    print(f"executed_code_hash: {manifest['executed_code_hash']}")
    print(f"source_tree_hash:   {manifest['source_tree_hash']}")
    print(f"executed files:     {manifest['executed_file_count']}")
    print(f"source files:       {manifest['source_file_count']}")
    print(f"manifest:           {json_path}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
