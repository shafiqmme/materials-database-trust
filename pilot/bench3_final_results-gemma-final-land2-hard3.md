# Final check on the v3 hard3 test questions (gemma-4-31b-it (paid)): 586 of 586 questions answered by all three settings

Spent about $1.88. Score = average over kinds of the share answered right.

| Kind | old | bo_v2 | best_v3 |
|---|---|---|---|
| count_disagree | 30/45 | 45/45 | 45/45 |
| count_metal | 38/45 | 39/45 | 42/45 |
| filter | 45/45 | 45/45 | 45/45 |
| kj_diff | 41/45 | 44/45 | 43/45 |
| needle_alex | 21/45 | 21/45 | 45/45 |
| outlier | 32/45 | 37/45 | 33/45 |
| rank10 | 44/45 | 41/45 | 41/45 |
| reaction | 30/39 | 36/39 | 35/39 |
| stability | 6/7 | 6/7 | 7/7 |
| trap_label | 0/45 | 40/45 | 43/45 |
| trap_mean | 4/45 | 45/45 | 32/45 |
| trap_note | 45/45 | 45/45 | 45/45 |
| trap_unit | 0/45 | 42/45 | 45/45 |
| undetermined | 45/45 | 45/45 | 45/45 |
| **score** | 0.664 | 0.903 | 0.936 |

Paired bootstrap (10,000 resamples of the questions within each kind):
- bo_v2 minus old: +0.240 (95% interval +0.201 to +0.277; share of resamples at or below 0: 0.000)
- best_v3 minus old: +0.272 (95% interval +0.238 to +0.308; share of resamples at or below 0: 0.000)
- best_v3 minus bo_v2: +0.032 (95% interval +0.002 to +0.065; share of resamples at or below 0: 0.018)
