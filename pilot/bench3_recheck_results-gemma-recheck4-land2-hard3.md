# Step C2: chosen settings re-scored on all 200 tuning questions (gemma-4-31b-it (paid))

Spent in this run about $3.22 (reused answers are free).

| Setting | Score on 56 (when chosen) | Score on all | Answers |
|---|---|---|---|
| bo1@20-top1 | 0.929 | 0.846 | 200 |
| bo1@20-top2 | 0.911 | 0.871 | 200 |
| bo1@20-top3 | 0.893 | 0.805 | 200 |
| bo2@20-top1 | 0.929 | 0.884 | 200 |
| bo2@20-top2 | 0.929 | 0.880 | 200 |
| bo2@20-top3 | 0.911 | 0.816 | 200 |
| bo3@20-top1 | 0.911 | 0.888 | 200 |
| bo3@20-top2 | 0.911 | 0.850 | 200 |
| bo3@20-top3 | 0.911 | 0.849 | 200 |
| bo4@20-top1 | 0.929 | 0.836 | 200 |
| bo4@20-top2 | 0.911 | 0.843 | 200 |
| bo4@20-top3 | 0.911 | 0.698 | 200 |
| bo5@20-top1 | 0.982 | 0.919 | 200 |
| bo5@20-top2 | 0.964 | 0.956 | 200 |
| bo5@20-top3 | 0.964 | 0.950 | 200 |
| rand1@20-top1 | 0.964 | 0.905 | 200 |
| rand1@20-top2 | 0.929 | 0.886 | 200 |
| rand1@20-top3 | 0.911 | 0.836 | 200 |
| rand2@20-top1 | 0.964 | 0.883 | 200 |
| rand2@20-top2 | 0.911 | 0.861 | 200 |
| rand2@20-top3 | 0.911 | 0.861 | 200 |
| rand3@20-top1 | 0.911 | 0.863 | 200 |
| rand3@20-top2 | 0.893 | 0.852 | 200 |
| rand3@20-top3 | 0.857 | 0.756 | 200 |
| rand4@20-top1 | 0.964 | 0.936 | 200 |
| rand4@20-top2 | 0.911 | 0.843 | 200 |
| rand4@20-top3 | 0.893 | 0.838 | 200 |
| rand5@20-top1 | 0.929 | 0.931 | 200 |
| rand5@20-top2 | 0.893 | 0.904 | 200 |
| rand5@20-top3 | 0.875 | 0.870 | 200 |
| rand1@40-top1 | 0.964 | 0.905 | 200 |
| rand1@40-top2 | 0.929 | 0.886 | 200 |
| rand1@40-top3 | 0.929 | 0.920 | 200 |
| rand2@40-top1 | 0.964 | 0.883 | 200 |
| rand2@40-top2 | 0.946 | 0.903 | 200 |
| rand2@40-top3 | 0.911 | 0.861 | 200 |
| rand3@40-top1 | 0.964 | 0.908 | 200 |
| rand3@40-top2 | 0.929 | 0.923 | 200 |
| rand3@40-top3 | 0.911 | 0.863 | 200 |
| rand4@40-top1 | 0.964 | 0.936 | 200 |
| rand4@40-top2 | 0.964 | 0.888 | 200 |
| rand4@40-top3 | 0.929 | 0.854 | 200 |
| rand5@40-top1 | 0.946 | 0.905 | 200 |
| rand5@40-top2 | 0.929 | 0.931 | 200 |
| rand5@40-top3 | 0.893 | 0.904 | 200 |

Final pick of each run = the best of its top 3 on all questions:
- BO (known noise) at 20 tries: mean 0.889 (per seed 0.871, 0.884, 0.888, 0.843, 0.956)
- Random at 20 tries: mean 0.903 (per seed 0.905, 0.883, 0.863, 0.936, 0.931)
- Random at 40 tries: mean 0.922 (per seed 0.920, 0.903, 0.923, 0.936, 0.931)
- BO at 20 minus random at 20: -0.033, +0.001, +0.025, -0.092, +0.025; mean -0.015; BO better in 3 of 5
- BO at 20 minus random at 40: -0.048, -0.019, -0.035, -0.092, +0.025; mean -0.034; BO better in 1 of 5
