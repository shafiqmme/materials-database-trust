# BO vs random search (Gemma, 209 tuning questions): 5 paired repeats, 50 settings per method each

Each repeat: the same 10 random starting settings for both methods, then 40 chosen by BO or drawn at random.

| repeat | best of the 10 starts | BO: best of 50 | random: best of 50 | BO: settings to reach 0.99 | random: settings to reach 0.99 | BO's 40: mean | random's 40: mean | BO's 40: at or above 0.99 | random's 40: at or above 0.99 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.950 | 1.000 | 1.000 | 16 | 39 | 0.987 | 0.939 | 27 | 1 |
| 2 | 0.972 | 1.000 | 0.996 | 18 | 24 | 0.982 | 0.934 | 16 | 3 |
| 3 | 0.990 | 1.000 | 1.000 | 7 | 7 | 0.989 | 0.930 | 27 | 5 |
| 4 | 0.996 | 1.000 | 0.996 | 6 | 6 | 0.988 | 0.936 | 26 | 4 |
| 5 | 1.000 | 1.000 | 1.000 | 4 | 4 | 0.990 | 0.937 | 23 | 0 |

## Summary over repeats

- BO's 40 settings scored higher on average than random's 40 in 5 of 5 repeats; mean difference +0.052 (smallest +0.047, largest +0.060). Chance of 5 or more wins out of 5 if neither method were better (sign test, one-sided): 0.031.
- Reached 0.99 within 50 settings: BO in 5 of 5 repeats, random search in 5 of 5.
- Best of 50, mean over repeats: BO 1.000, random search 0.998.
- Settings at or above 0.99 among the 40 chosen, total over repeats: BO 119 of 200, random search 13 of 200.
