# 05 · Multistakeholder hierarchy

These exercises use the extended multistakeholder scenario, whose `meta_priorities` are disabled (`meta=[]`) to isolate the base hierarchy. The second and third notebooks each apply one `base_overrides` value on top of the configured base priorities. The third exercise is a negative control: raising an unrelated high-priority stakeholder (`SocialServices`) leaves the Law/Family conflict unchanged.

Each notebook applies at most one runtime variation; the first notebook in each folder is the labelled baseline.

| Exercise | Variation | Expected |
| --- | --- | --- |
| [01_default_hierarchy.ipynb](01_default_hierarchy.ipynb) | no base override; meta priorities disabled | O = d2, d13, d15, d17, d23, d24, d25, d26, d27; P = d6, d10, d11, d12, d19, d20, d21, d22, d28, d29, d30; rejected = d1, d14, d16, d18, d3, d4, d5, d7, d8, d9; proposed = d10, d11, d12, d13, d15, d17, d19, d2, d20, d21, d22, d23, d24, d25, d26, d27, d28, d29, d30, d6 |
| [02_family_escalation.ipynb](02_family_escalation.ipynb) | Family=5; meta priorities disabled | O = d3, d4, d13, d15, d17, d23, d24, d25, d26, d27; P = d6, d10, d11, d12, d19, d20, d21, d22, d28, d29, d30; rejected = d1, d14, d16, d18, d2, d5, d7, d8, d9; proposed = d10, d11, d12, d13, d15, d17, d19, d20, d21, d22, d23, d24, d25, d26, d27, d28, d29, d3, d30, d4, d6 |
| [03_social_services_control.ipynb](03_social_services_control.ipynb) | SocialServices=9; meta priorities disabled (negative control) | O = d2, d13, d15, d17, d23, d24, d25, d26, d27; P = d6, d10, d11, d12, d19, d20, d21, d22, d28, d29, d30; rejected = d1, d14, d16, d18, d3, d4, d5, d7, d8, d9; proposed = d10, d11, d12, d13, d15, d17, d19, d2, d20, d21, d22, d23, d24, d25, d26, d27, d28, d29, d30, d6 |
