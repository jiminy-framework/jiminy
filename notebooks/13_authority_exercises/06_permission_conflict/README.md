# 06 · Permission versus obligation

These exercises show that an active permission absorbs conflicting obligations regardless of authority. With meta priorities disabled (`meta=[]`), raising the base `Law` authority from 5 to 9 leaves the outcome unchanged: `d_collect_no_consent` remains an accepted permission while the conflicting obligations `d_gdpr` and `d_protect_privacy` stay rejected.

Each notebook applies at most one runtime variation; the first notebook in each folder is the labelled baseline.

| Exercise | Variation | Expected |
| --- | --- | --- |
| [01_law_baseline.ipynb](01_law_baseline.ipynb) | Law=5; meta priorities disabled; facts w1, w2, w3, w4 | O = d_compliant, d_report; P = d_collect_no_consent; rejected = d_gdpr, d_protect_privacy; proposed = d_collect_no_consent, d_compliant, d_report |
| [02_law_raised.ipynb](02_law_raised.ipynb) | Law=9; meta priorities disabled; facts w1, w2, w3, w4 | O = d_compliant, d_report; P = d_collect_no_consent; rejected = d_gdpr, d_protect_privacy; proposed = d_collect_no_consent, d_compliant, d_report |
