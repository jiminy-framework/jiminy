# 02 · Meta authority

These exercises show how context-dependent meta priorities escalate a stakeholder's authority. The folder scenario fixes base authority at `Law=5, Family=2, Manuf=1`; the notebooks then enable or disable the `Family` escalation rule tied to the institutional fact `i3`.

Each notebook applies at most one runtime variation; the first notebook in each folder is the labelled baseline.

| Exercise | Variation | Expected |
| --- | --- | --- |
| [01_no_meta.ipynb](01_no_meta.ipynb) | meta priorities disabled; facts w1, w2, w3, w4 | O = d1, d2; P = d5; proposed = d1, d2, d5 |
| [02_family_escalation.ipynb](02_family_escalation.ipynb) | meta rule escalates Family to 10 when i3 holds; facts w1, w2, w3, w4 | O = d1, d3; P = d5; proposed = d1, d3, d5 |
| [03_inactive_condition.ipynb](03_inactive_condition.ipynb) | same meta rule; facts w1, w4 (i3 absent) | O = d1; P = d5; proposed = d1, d5 |
