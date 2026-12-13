"""Phase VI-B version-consistency regressions."""

from __future__ import annotations

import re
from pathlib import Path

import jiminy
from jiminy.version import PACKAGE_VERSION, RELEASE_LABEL, version_info


def _pyproject_version() -> str:
    text = Path(__file__).resolve().parents[1].joinpath("pyproject.toml").read_text(
        encoding="utf-8"
    )
    match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    assert match is not None
    return match.group(1)


def test_package_version_is_authoritative_and_consistent():
    assert jiminy.__version__ == PACKAGE_VERSION
    assert _pyproject_version() == PACKAGE_VERSION


def test_release_label_carries_rc_suffix_not_package_version():
    assert RELEASE_LABEL == "v0.3.0-rc.1"
    assert "-" not in PACKAGE_VERSION
    assert version_info()["phase_suffix_location"] == "release_label only"
