# 07 · Decision flip

These exercises use a derived schema-v1 decision scenario. Both candidate actions tie on `violations` and `risk`, so the `lexicographic` policy resolves the tie by `authority`. The notebooks vary only `DecisionEngine.stakeholder_authority`: raising the Household authority above Law flips the selection from `report` to `protect`.

Each notebook applies at most one runtime variation; the first notebook in each folder is the labelled baseline.

| Exercise | Variation | Expected |
| --- | --- | --- |
| [01_law_authority.ipynb](01_law_authority.ipynb) | authority Law=5, Household=2, Manuf=1 | selected = report |
| [02_household_authority.ipynb](02_household_authority.ipynb) | authority Law=5, Household=9, Manuf=1 | selected = protect |
