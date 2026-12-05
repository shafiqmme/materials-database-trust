# BO vs random search (Gemma, 209 tuning questions, 50 settings each)

Shared start: the same 10 random settings (best 0.950, mean 0.916). Random search: 40 more random settings (best 1.000). BO: 40 settings chosen by BO (best 1.000).

## Best score so far

| settings tried | BO | random search: expected | random search: 95% range |
|---|---|---|---|
| 10 | 0.950 | 0.976 | 0.950 to 1.000 |
| 15 | 0.979 | 0.981 | 0.958 to 1.000 |
| 20 | 0.997 | 0.985 | 0.963 to 1.000 |
| 25 | 0.997 | 0.987 | 0.963 to 1.000 |
| 30 | 1.000 | 0.989 | 0.965 to 1.000 |
| 40 | 1.000 | 0.992 | 0.970 to 1.000 |
| 50 | 1.000 | 0.994 | 0.976 to 1.000 |

## How good the 40 chosen settings are

| | BO's 40 | random's 40 |
|---|---|---|
| mean score | 0.987 | 0.939 |
| median score | 0.993 | 0.947 |
| settings scoring 0.99 or more | 27 | 1 |
| settings scoring 0.98 or more | 35 | 2 |
| settings needed to reach 0.98 | 16 | 14 (median, when reached; reached in 86% of simulated runs) |
| settings needed to reach 0.99 | 16 | 18 (median, when reached; reached in 64% of simulated runs) |
| settings needed to reach 1.00 | 26 | 18 (median, when reached; reached in 64% of simulated runs) |

BO's picks minus random's picks, mean score: +0.048 (95% range +0.037 to +0.059).
Random settings at or above 0.99: 1 of 50.
