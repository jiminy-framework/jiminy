#!/usr/bin/env python3
from tui.app import JiminyTUI
import sys

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(
            "Usage: python3 run_tui.py scenarios/candy_unified.yaml "
            "[scenarios/causal/hri_handover.json]"
        )
        sys.exit(1)

    scenario = sys.argv[1]
    causal_model = sys.argv[2] if len(sys.argv) > 2 else None

    app = JiminyTUI(scenario_path=scenario, causal_model_path=causal_model)
    app.run()
