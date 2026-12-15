# 01 · Base authority

These exercises isolate base stakeholder authority. The two contrary obligations are resolved by `base_priorities`, with meta priorities disabled (`meta=[]`) so the result depends only on the configured authority values.

Each notebook applies at most one runtime variation; the first notebook in each folder is the labelled baseline.

| Exercise | Variation | Expected |
| --- | --- | --- |
| [01_law_priority.ipynb](01_law_priority.ipynb) | Law=5, Household=2, Manuf=1; meta priorities disabled | O = d_disclose; P = p_monitor; rejected = d_quiet; proposed = d_disclose, p_monitor |
| [02_household_priority.ipynb](02_household_priority.ipynb) | Law=2, Household=5, Manuf=1; meta priorities disabled | O = d_quiet; P = p_monitor; rejected = d_disclose; proposed = d_quiet, p_monitor |
| [03_authority_tie.ipynb](03_authority_tie.ipynb) | Law=3, Household=3, Manuf=1 (tie); meta priorities disabled | O = d_quiet; P = p_monitor; rejected = d_disclose; proposed = d_quiet, p_monitor |
