"""Scenario and causal-model discovery for the JIMINY TUI.

Discovery classifies files without dropping invalid ones: every discovered
file becomes an entry, with an ``error`` describing why it cannot be used.
Legacy loader diagnostics are captured so they never pollute the terminal UI.
"""

from __future__ import annotations

import contextlib
import io
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, List, Optional, Union

import yaml

from jiminy.causal.model import CausalModel
from jiminy.scenario import ScenarioSchemaError, load_scenario_file
from jiminy.yaml_loader import load_scenario


@dataclass(frozen=True)
class ScenarioEntry:
    """One discovered scenario file."""

    path: Path
    label: str
    schema: str
    group: str
    error: Optional[str] = None


@dataclass(frozen=True)
class CausalModelEntry:
    """One discovered causal-model file."""

    path: Path
    label: str
    valid: bool
    error: Optional[str] = None


def _iter_files(
    directory: Union[str, Path], suffixes: tuple
) -> List[Path]:
    root = Path(directory)
    if not root.is_dir():
        return []
    files: List[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in suffixes:
            continue
        relative = path.relative_to(root)
        if any(
            part.startswith(".") or part == "__pycache__"
            for part in relative.parts[:-1]
        ):
            continue
        files.append(path)
    return files


def _read_yaml(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def _read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _label(data: Any, path: Path) -> str:
    if isinstance(data, dict):
        description = data.get("description")
        if isinstance(description, str) and description.strip():
            return description.strip()
    return path.stem


def _group(path: Path, root: Path) -> str:
    try:
        relative = path.parent.relative_to(root)
    except ValueError:
        return "."
    return relative.as_posix() if str(relative) != "." else "."


def _error_text(exc: BaseException) -> str:
    message = str(exc).strip()
    return f"{type(exc).__name__}: {message}" if message else type(exc).__name__


def detect_schema(path: Union[str, Path]) -> str:
    """Return ``"v1.0"`` for schema-versioned files, else ``"legacy"``."""
    data = _read_yaml(Path(path))
    if isinstance(data, dict) and "schema_version" in data:
        return "v1.0"
    return "legacy"


def _classify_scenario(path: Path, root: Path) -> ScenarioEntry:
    group = _group(path, root)
    try:
        data = _read_yaml(path)
    except Exception as exc:  # noqa: BLE001 - discovery reports, never raises
        return ScenarioEntry(
            path=path,
            label=path.stem,
            schema="invalid",
            group=group,
            error=_error_text(exc),
        )

    label = _label(data, path)
    versioned = isinstance(data, dict) and "schema_version" in data
    if versioned:
        try:
            load_scenario_file(path)
        except ScenarioSchemaError as exc:
            return ScenarioEntry(
                path=path,
                label=label,
                schema="invalid",
                group=group,
                error=_error_text(exc),
            )
        except Exception as exc:  # noqa: BLE001 - discovery reports, never raises
            return ScenarioEntry(
                path=path,
                label=label,
                schema="invalid",
                group=group,
                error=_error_text(exc),
            )
        return ScenarioEntry(
            path=path, label=label, schema="v1.0", group=group
        )

    try:
        with contextlib.redirect_stdout(io.StringIO()):
            load_scenario(path)
    except Exception as exc:  # noqa: BLE001 - discovery reports, never raises
        return ScenarioEntry(
            path=path,
            label=label,
            schema="invalid",
            group=group,
            error=_error_text(exc),
        )
    return ScenarioEntry(path=path, label=label, schema="legacy", group=group)


def discover_scenarios(directory: Union[str, Path]) -> List[ScenarioEntry]:
    """Discover and classify every ``.yaml``/``.yml`` file recursively."""
    root = Path(directory)
    entries = [
        _classify_scenario(path, root)
        for path in _iter_files(root, (".yaml", ".yml"))
    ]
    return sorted(entries, key=lambda entry: (entry.group, str(entry.path)))


def _classify_causal_model(path: Path) -> CausalModelEntry:
    try:
        data = _read_json(path)
    except Exception as exc:  # noqa: BLE001 - discovery reports, never raises
        return CausalModelEntry(
            path=path,
            label=path.stem,
            valid=False,
            error=_error_text(exc),
        )
    label = path.stem
    if isinstance(data, dict):
        name = data.get("name")
        if isinstance(name, str) and name.strip():
            label = name.strip()
    try:
        CausalModel.from_dict(data)
    except Exception as exc:  # noqa: BLE001 - discovery reports, never raises
        return CausalModelEntry(
            path=path,
            label=label,
            valid=False,
            error=_error_text(exc),
        )
    return CausalModelEntry(path=path, label=label, valid=True)


def discover_causal_models(
    directory: Union[str, Path],
) -> List[CausalModelEntry]:
    """Discover and validate every ``.json`` causal model recursively."""
    entries = [
        _classify_causal_model(path)
        for path in _iter_files(Path(directory), (".json",))
    ]
    return sorted(entries, key=lambda entry: str(entry.path))


def load_controller(
    path: Union[str, Path], causal_model_path: Optional[Union[str, Path]] = None
) -> Any:
    """Load the controller matching the scenario's schema version."""
    from .controllers import LegacyController, VersionedController

    if detect_schema(path) == "v1.0":
        return VersionedController(path, causal_model_path)
    return LegacyController(path, causal_model_path)
