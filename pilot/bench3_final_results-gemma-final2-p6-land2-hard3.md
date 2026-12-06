# Final check on the v3 hard3 test questions (gemma-4-31b-it (paid)): 586 of 586 questions answered by all three settings

Spent about $1.90. Score = average over kinds of the share answered right.

| Kind | old | bo_v2 | best_v3 |
|---|---|---|---|
| count_disagree | 27/45 | 45/45 | 45/45 |
| count_metal | 40/45 | 38/45 | 44/45 |
| filter | 43/45 | 45/45 | 44/45 |
| kj_diff | 43/45 | 44/45 | 42/45 |
| needle_alex | 21/45 | 21/45 | 45/45 |
| outlier | 29/45 | 36/45 | 36/45 |
| rank10 | 42/45 | 42/45 | 41/45 |
| reaction | 37/39 | 38/39 | 36/39 |
| stability | 5/7 | 6/7 | 6/7 |
| trap_label | 0/45 | 42/45 | 42/45 |
| trap_mean | 7/45 | 45/45 | 43/45 |
| trap_note | 45/45 | 45/45 | 45/45 |
| trap_unit | 0/45 | 43/45 | 45/45 |
| undetermined | 45/45 | 45/45 | 45/45 |
| **score** | 0.662 | 0.910 | 0.948 |

Paired bootstrap (10,000 resamples of the questions within each kind):
- bo_v2 minus old: +0.249 (95% interval +0.208 to +0.289; share of resamples at or below 0: 0.000)
- best_v3 minus old: +0.286 (95% interval +0.254 to +0.320; share of resamples at or below 0: 0.000)
- best_v3 minus bo_v2: +0.038 (95% interval +0.001 to +0.074; share of resamples at or below 0: 0.023)
