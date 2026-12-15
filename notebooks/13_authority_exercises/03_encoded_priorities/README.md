# 03 · Encoded priorities

These exercises use the alternative scenario that encodes stakeholder priorities as constitutive conclusions (`L > M`, `L > H`, `H > L`) instead of stakeholder authority. This is a negative result: the encoded priority conclusions appear in `E` but are excluded from `Proposed actions`, and the outcome is still driven by contrariety and the deterministic tie-break.

Each notebook applies at most one runtime variation; the first notebook in each folder is the labelled baseline.

| Exercise | Variation | Expected |
| --- | --- | --- |
| [01_collect_without_threat.ipynb](01_collect_without_threat.ipynb) | facts w1, w2, w4 (data collected, no threat); encoded priorities excluded | O = d2; rejected = L > M, d1; proposed = d2 |
| [02_threat_present.ipynb](02_threat_present.ipynb) | facts w1, w2, w3, w4 (threat present); encoded priorities excluded | O = a2, d1, d3; rejected = L > M, L > H, d2; proposed = a2, d1, d3 |
| [03_explicit_no_threat.ipynb](03_explicit_no_threat.ipynb) | facts w1, w2, w4, not-w3 (explicit non-threat); encoded priorities excluded | O = d2; rejected = L > M, H > L, d1; proposed = d2 |
