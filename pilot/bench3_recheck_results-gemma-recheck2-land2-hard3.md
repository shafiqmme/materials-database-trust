# Step C2: chosen settings re-scored on all 200 tuning questions (gemma-4-31b-it (paid))

Spent in this run about $1.37 (reused answers are free).

| Setting | Score on 56 (when chosen) | Score on all | Answers |
|---|---|---|---|
| bo1@20-max | 0.893 | 0.805 | 200 |
| bo1@20-gp | 0.875 | 0.798 | 200 |
| bo2@20-max | 0.946 | 0.919 | 200 |
| bo2@20-gp | 0.911 | 0.917 | 200 |
| bo3@20-max | 0.964 | 0.861 | 200 |
| bo3@20-gp | 0.929 | 0.821 | 200 |
| bo4@20-max | 0.946 | 0.871 | 200 |
| bo4@20-gp | 0.946 | 0.839 | 200 |
| bo5@20-max | 0.946 | 0.931 | 200 |
| bo5@20-gp | 0.946 | 0.945 | 200 |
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

Choice by highest score, 20 tries each: BO 0.877, random 0.903; per seed BO minus random: -0.100, +0.036, -0.002, -0.064, +0.000; BO better in 1 of 5.

Choice by highest GP mean, 20 tries each: BO 0.864, random 0.903; per seed BO minus random: -0.107, +0.034, -0.042, -0.097, +0.014; BO better in 2 of 5.
