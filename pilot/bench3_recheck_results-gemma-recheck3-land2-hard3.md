# Step C2: chosen settings re-scored on all 200 tuning questions (gemma-4-31b-it (paid))

Spent in this run about $1.68 (reused answers are free).

| Setting | Score on 56 (when chosen) | Score on all | Answers |
|---|---|---|---|
| bo1@20-max | 0.929 | 0.846 | 200 |
| bo1@20-gp | 0.911 | 0.871 | 200 |
| bo2@20-max | 0.929 | 0.884 | 200 |
| bo2@20-gp | 0.929 | 0.884 | 200 |
| bo3@20-max | 0.911 | 0.888 | 200 |
| bo3@20-gp | 0.911 | 0.850 | 200 |
| bo4@20-max | 0.929 | 0.836 | 200 |
| bo4@20-gp | 0.893 | 0.897 | 200 |
| bo5@20-max | 0.982 | 0.919 | 200 |
| bo5@20-gp | 0.964 | 0.950 | 200 |
| rand1@20-max | 0.964 | 0.905 | 200 |
| rand1@20-gp | 0.964 | 0.905 | 200 |
| rand2@20-max | 0.964 | 0.883 | 200 |
| rand2@20-gp | 0.964 | 0.883 | 200 |
| rand3@20-max | 0.911 | 0.863 | 200 |
| rand3@20-gp | 0.911 | 0.863 | 200 |
| rand4@20-max | 0.964 | 0.936 | 200 |
| rand4@20-gp | 0.964 | 0.936 | 200 |
| rand5@20-max | 0.929 | 0.931 | 200 |
| rand5@20-gp | 0.929 | 0.931 | 200 |

Choice by highest score, 20 tries each: BO 0.875, random 0.903; per seed BO minus random: -0.059, +0.001, +0.025, -0.099, -0.012; BO better in 2 of 5.

Choice by highest GP mean, 20 tries each: BO 0.890, random 0.903; per seed BO minus random: -0.033, +0.001, -0.013, -0.039, +0.019; BO better in 2 of 5.
