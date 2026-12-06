# Reliability run, final check on the 586 v3 hard3 test questions (google.gemma-4-31b (paid))

Spent about $6.75. Each run's best setting within its first 40 tries (by reliability on the 200 tuning questions).

| Run | Setting | Reliability on tuning | Reliability on test | Average on test | Answers |
|---|---|---|---|---|---|
| bo1 | b12 | 0.878 | 0.884 | 0.952 | 586 |
| bo2 | b30 | 0.762 | 0.782 | 0.917 | 586 |
| bo3 | b24 | 0.899 | 0.869 | 0.947 | 586 |
| bo4 | b15 | 0.863 | 0.812 | 0.902 | 586 |
| rand1 | r20 | 0.901 | 0.877 | 0.956 | 586 |
| rand2 | r25 | 0.816 | 0.856 | 0.932 | 586 |
| rand3 | r26 | 0.853 | 0.865 | 0.940 | 586 |
| rand4 | r26 | 0.826 | 0.894 | 0.948 | 586 |

Mean reliability on test: BO 0.837, random 0.873. Per seed BO minus random: +0.007, -0.074, +0.004, -0.082; BO better in 2 of 4.
