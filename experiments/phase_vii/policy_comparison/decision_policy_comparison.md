# Decision-policy comparison

All metrics are model-relative.  Declared expectations are scenario-author expectations, not empirical evidence.

| Policy | Opportunities | Selected | Abstained | Compliance (cond.) | Adverse (cond.) | Avoidable adverse (cond.) | Justified (cond.) | Harmful abstention (all) | Mean latency (ms) | p95 (ms) |
|---|---|---|---|---|---|---|---|---|---|---|
| abstain | 10 | 0 | 10 | n/a | n/a | n/a | n/a | 0.200 | 0.392 | 0.469 |
| argumentation_first | 10 | 8 | 2 | 0.000 | 0.000 | n/a | 1.000 | 0.200 | 0.176 | 0.191 |
| causal_effectiveness_first | 10 | 10 | 0 | 0.200 | 0.000 | n/a | 0.700 | 0.000 | 0.177 | 0.204 |
| conservative | 10 | 0 | 10 | n/a | n/a | n/a | n/a | 0.200 | 0.159 | 0.199 |
| lexicographic | 10 | 10 | 0 | 0.200 | 0.000 | n/a | 0.800 | 0.000 | 0.181 | 0.231 |
| norm_first | 10 | 0 | 10 | n/a | n/a | n/a | n/a | 0.200 | 0.147 | 0.186 |
| pareto_unique | 10 | 8 | 2 | 0.000 | 0.000 | n/a | 1.000 | 0.200 | 0.152 | 0.175 |
| risk_aware | 10 | 2 | 8 | 1.000 | 0.000 | n/a | 0.000 | 0.000 | 0.156 | 0.224 |
| safety_first | 10 | 10 | 0 | 0.200 | 0.000 | n/a | 0.800 | 0.000 | 0.164 | 0.179 |
