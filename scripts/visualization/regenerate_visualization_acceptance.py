#!/usr/bin/env python3
"""Regenerate the JAIR and stakeholder-priority visualization acceptance set.

Examples::

    .venv/bin/python scripts/regenerate_visualization_acceptance.py
    .venv/bin/python scripts/regenerate_visualization_acceptance.py \
        --output experiments/phase_vii/visualization_acceptance
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from jiminy.evaluation.visualization_acceptance import regenerate_acceptance


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default="experiments/phase_vii/visualization_acceptance",
        help="output directory",
    )
    args = parser.parse_args()
    result = regenerate_acceptance(Path(args.output))
    print(json.dumps(result["files"], indent=2, sort_keys=True))
    for name, record in result["examples"].items():
        validation = record["validation"]
        print(
            f"{name}: valid={validation['valid']} "
            f"labels_match={validation['labels_match_reasoning_records']} "
            f"unified_p0={validation['unified_dot_contains_p0']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
