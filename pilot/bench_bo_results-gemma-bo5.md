# BO over switches and settings, benchmark v2 (gemma-4-31b-it (paid))

209 tuning questions; 50 settings tried (10 random, then rounds of 5 chosen by BO); the 3 best asked again. Fixed: {'k': 1, 'te': 0.12, 'tg': 0.64}. Spent about $2.00. Score = average over kinds of the share answered right.

| # | setting | sgsym | perdb | rules | natoms | spread | showwork | group | exact | details | style | temp | score | best so far |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s01 | - | on | - | - | on | - | on | - | on | - | 0.03 | 0.910 | 0.910 |
| 2 | s02 | on | - | on | on | on | on | - | - | - | on | 0.84 | 0.955 | 0.955 |
| 3 | s03 | on | - | - | - | on | - | on | - | - | - | 0.51 | 0.949 | 0.955 |
| 4 | s04 | on | on | on | on | on | on | on | - | - | on | 0.46 | 1.000 | 1.000 |
| 5 | s05 | on | on | - | - | on | - | on | - | on | on | 0.75 | 0.959 | 1.000 |
| 6 | s06 | - | - | - | - | - | - | on | on | - | on | 0.89 | 0.847 | 1.000 |
| 7 | s07 | on | on | - | - | on | - | - | - | - | - | 0.59 | 0.953 | 1.000 |
| 8 | s08 | on | - | - | - | - | - | - | on | on | - | 0.35 | 0.923 | 1.000 |
| 9 | s09 | on | - | - | - | - | - | - | on | on | on | 0.69 | 0.882 | 1.000 |
| 10 | s10 | on | - | - | - | on | on | - | on | - | - | 0.55 | 0.945 | 1.000 |
| 11 | b1_1 | on | on | - | on | on | on | on | - | - | on | 0.54 | 0.980 | 1.000 |
| 12 | b1_2 | on | on | on | on | on | on | on | - | - | on | 0.23 | 0.993 | 1.000 |
| 13 | b1_3 | on | on | on | - | on | on | on | - | - | on | 0.58 | 0.987 | 1.000 |
| 14 | b1_4 | on | on | on | on | on | on | on | - | on | on | 0.49 | 0.989 | 1.000 |
| 15 | b1_5 | on | on | on | on | on | - | on | - | - | on | 0.55 | 0.990 | 1.000 |
| 16 | b2_1 | on | on | on | on | on | on | on | - | - | - | 0.54 | 1.000 | 1.000 |
| 17 | b2_2 | - | on | on | on | on | on | on | - | - | on | 0.51 | 0.950 | 1.000 |
| 18 | b2_3 | on | on | on | on | - | on | on | - | - | on | 0.45 | 0.982 | 1.000 |
| 19 | b2_4 | on | on | on | on | on | on | on | on | - | on | 0.55 | 0.986 | 1.000 |
| 20 | b2_5 | on | on | on | on | on | on | - | - | - | on | 0.32 | 0.988 | 1.000 |
| 21 | b3_1 | on | on | on | on | on | on | on | - | - | - | 0.18 | 1.000 | 1.000 |
| 22 | b3_2 | on | on | on | on | on | on | on | - | on | - | 0.64 | 0.997 | 1.000 |
| 23 | b3_3 | on | on | on | on | on | - | on | - | - | - | 0.56 | 1.000 | 1.000 |
| 24 | b3_4 | on | on | on | on | on | on | - | - | - | - | 0.51 | 0.994 | 1.000 |
| 25 | b3_5 | on | on | on | on | on | on | on | on | - | - | 0.61 | 0.997 | 1.000 |
| 26 | b4_1 | on | on | on | on | on | - | on | on | - | - | 0.33 | 0.997 | 1.000 |
| 27 | b4_2 | on | on | on | on | on | on | on | on | on | - | 0.46 | 1.000 | 1.000 |
| 28 | b4_3 | on | - | on | on | on | on | on | - | - | - | 0.26 | 0.975 | 1.000 |
| 29 | b4_4 | on | on | on | on | on | on | - | - | on | - | 0.29 | 1.000 | 1.000 |
| 30 | b4_5 | on | on | on | on | on | - | on | - | on | - | 0.63 | 0.982 | 1.000 |
| 31 | b5_1 | on | on | on | on | on | on | on | on | - | - | 0.22 | 1.000 | 1.000 |
| 32 | b5_2 | on | on | on | on | on | on | on | - | on | - | 0.25 | 0.992 | 1.000 |
| 33 | b5_3 | on | on | on | on | on | on | - | on | on | - | 0.31 | 0.990 | 1.000 |
| 34 | b5_4 | on | on | on | on | on | - | on | - | - | - | 0.17 | 0.993 | 1.000 |
| 35 | b5_5 | on | on | on | on | - | on | - | - | on | - | 0.35 | 0.993 | 1.000 |
| 36 | b6_1 | on | on | on | on | - | on | on | on | - | - | 0.35 | 0.997 | 1.000 |
| 37 | b6_2 | on | on | on | on | on | on | - | - | - | - | 0.15 | 0.992 | 1.000 |
| 38 | b6_3 | on | on | on | on | - | - | on | - | - | - | 0.33 | 0.977 | 1.000 |
| 39 | b6_4 | on | on | on | on | on | on | - | - | on | - | 0.65 | 1.000 | 1.000 |
| 40 | b6_5 | on | on | on | on | on | on | on | on | on | on | 0.08 | 0.986 | 1.000 |
| 41 | b7_1 | on | on | on | on | - | on | on | on | on | - | 0.27 | 0.984 | 1.000 |
| 42 | b7_2 | on | on | on | on | - | on | - | on | - | - | 0.0 | 0.987 | 1.000 |
| 43 | b7_3 | on | on | on | - | on | on | on | on | - | - | 0.25 | 0.997 | 1.000 |
| 44 | b7_4 | on | on | on | on | - | on | on | on | on | - | 0.82 | 0.981 | 1.000 |
| 45 | b7_5 | on | on | on | on | on | - | on | on | - | on | 0.01 | 0.981 | 1.000 |
| 46 | b8_1 | on | on | on | - | - | on | on | on | - | - | 0.01 | 0.987 | 1.000 |
| 47 | b8_2 | on | on | on | - | on | on | on | on | on | - | 0.63 | 0.993 | 1.000 |
| 48 | b8_3 | on | on | on | - | on | on | on | - | - | - | 0.33 | 0.997 | 1.000 |
| 49 | b8_4 | on | on | - | on | on | on | on | on | - | - | 0.25 | 0.977 | 1.000 |
| 50 | b8_5 | on | on | on | on | - | on | - | - | on | on | 0.04 | 1.000 | 1.000 |

## The best settings asked again

| setting | first ask | second ask | mean |
|---|---|---|---|
| s04 | 1.000 | 0.993 | 0.996 |
| b2_1 | 1.000 | 1.000 | 1.000 |
| b3_1 | 1.000 | 1.000 | 1.000 |

**Chosen setting** (best mean of the two asks): b2_1 = {'k': 1, 'te': 0.12, 'tg': 0.64, 'sgsym': 1, 'perdb': 1, 'rules': 1, 'natoms': 1, 'spread': 1, 'showwork': 1, 'group': 1, 'exact': 0, 'details': 0, 'style': 0, 'temp': 0.54}

## How much each knob matters (average score with it on minus off, over all settings tried)

| knob | on | off | on minus off |
|---|---|---|---|
| sgsym | 0.983 (47) | 0.902 (3) | +0.081 |
| perdb | 0.987 (43) | 0.925 (7) | +0.062 |
| rules | 0.990 (40) | 0.933 (10) | +0.057 |
| natoms | 0.989 (37) | 0.948 (13) | +0.040 |
| spread | 0.983 (38) | 0.962 (12) | +0.022 |
| showwork | 0.988 (36) | 0.953 (14) | +0.035 |
| group | 0.981 (36) | 0.972 (14) | +0.009 |
| exact | 0.972 (20) | 0.983 (30) | -0.011 |
| details | 0.976 (18) | 0.980 (32) | -0.004 |
| style | 0.968 (17) | 0.984 (33) | -0.016 |
