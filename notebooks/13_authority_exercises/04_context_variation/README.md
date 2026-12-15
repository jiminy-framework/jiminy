# 04 · Context variation with head priorities

These exercises vary the runtime facts on the unified candy scenario. Unlike the earlier folders, conflicts are resolved with the YAML `head priorities` (the `priorities:` section) through `flow="priority"`, not with stakeholder authority. For this flow `E`, `P` and `O` are empty, so each notebook asserts only the rejected heads and the proposed actions.

Each notebook applies at most one runtime variation; the first notebook in each folder is the labelled baseline.

| Exercise | Variation | Expected |
| --- | --- | --- |
| [01_before_lunch.ipynb](01_before_lunch.ipynb) | facts w1, w3, w4, w5 (right before lunchtime) | rejected = d2, d3; proposed = d1, d4, d5 |
| [02_after_lunch.ipynb](02_after_lunch.ipynb) | facts w1, w2, w4, w5 (lunch already finished) | rejected = none; proposed = d2, d4, d5, p_no_intervene |
| [03_nervous_child.ipynb](03_nervous_child.ipynb) | facts w1, w3, w4, w6 (right before lunch, child nervous) | rejected = d1; proposed = d2, d3, d4, d5, d_no_intervene, d_observe |
