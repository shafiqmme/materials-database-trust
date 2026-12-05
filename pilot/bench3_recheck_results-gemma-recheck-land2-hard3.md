# Step C2: chosen settings re-scored on all 200 tuning questions (gemma-4-31b-it (paid))

Spent in this run about $1.86 (reused answers are free).

| Setting | Score on 56 (when chosen) | Score on all | Answers |
|---|---|---|---|
| bo1 | 0.893 | 0.805 | 200 |
| bo2 | 0.946 | 0.919 | 200 |
| bo3 | 0.964 | 0.861 | 200 |
| bo4 | 0.946 | 0.871 | 200 |
| bo5 | 0.946 | 0.931 | 200 |
| rand1 | 0.964 | 0.905 | 200 |
| rand2 | 0.964 | 0.883 | 200 |
| rand3 | 0.964 | 0.908 | 200 |
| rand4 | 0.964 | 0.936 | 200 |
| rand5 | 0.946 | 0.905 | 200 |
| old |  | 0.643 | 200 |
| bo_v2 |  | 0.866 | 200 |

Mean on all questions: BO's choices 0.877, random search's choices (after 40 tries) 0.907.
Per seed, BO minus random: -0.100, +0.036, -0.048, -0.064, +0.026; BO better in 2 of 5 seeds.
