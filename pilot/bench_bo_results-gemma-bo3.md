# BO over switches and settings, benchmark v2 (gemma-4-31b-it (paid))

209 tuning questions; 50 settings tried (10 random, then rounds of 5 chosen by BO); the 3 best asked again. Fixed: {'k': 1, 'te': 0.12, 'tg': 0.64}. Spent about $2.08. Score = average over kinds of the share answered right.

| # | setting | sgsym | perdb | rules | natoms | spread | showwork | group | exact | details | style | temp | score | best so far |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s01 | - | on | - | on | on | - | on | - | - | - | 0.39 | 0.923 | 0.923 |
| 2 | s02 | - | - | on | on | on | on | - | - | - | on | 0.32 | 0.900 | 0.923 |
| 3 | s03 | on | on | - | on | on | on | - | on | - | on | 0.28 | 0.981 | 0.981 |
| 4 | s04 | on | - | - | - | on | - | - | on | - | - | 0.31 | 0.953 | 0.981 |
| 5 | s05 | - | - | - | on | on | on | - | on | on | - | 0.11 | 0.898 | 0.981 |
| 6 | s06 | - | - | on | - | on | on | - | on | on | - | 0.76 | 0.911 | 0.981 |
| 7 | s07 | on | on | on | on | on | - | - | on | on | - | 0.98 | 0.990 | 0.990 |
| 8 | s08 | on | on | - | - | - | on | on | on | - | - | 0.77 | 0.960 | 0.990 |
| 9 | s09 | - | - | - | on | on | - | on | - | on | on | 0.86 | 0.881 | 0.990 |
| 10 | s10 | on | - | on | on | on | on | - | - | on | - | 0.65 | 0.983 | 0.990 |
| 11 | b1_1 | on | on | on | on | on | on | - | - | on | - | 0.8 | 1.000 | 1.000 |
| 12 | b1_2 | on | on | on | on | on | - | - | on | on | - | 0.73 | 0.990 | 1.000 |
| 13 | b1_3 | on | - | on | on | on | - | - | - | on | - | 0.88 | 0.952 | 1.000 |
| 14 | b1_4 | on | on | on | on | on | - | - | on | - | - | 0.83 | 0.990 | 1.000 |
| 15 | b1_5 | on | on | - | on | on | on | - | on | - | on | 0.81 | 0.979 | 1.000 |
| 16 | b2_1 | on | on | on | on | on | on | - | on | on | - | 0.84 | 0.994 | 1.000 |
| 17 | b2_2 | on | on | on | on | on | on | - | - | - | - | 0.88 | 0.994 | 1.000 |
| 18 | b2_3 | on | on | on | on | - | on | - | - | on | - | 0.56 | 0.984 | 1.000 |
| 19 | b2_4 | on | on | - | on | on | on | - | - | on | - | 0.86 | 0.973 | 1.000 |
| 20 | b2_5 | on | on | on | on | on | on | - | - | on | on | 0.83 | 0.985 | 1.000 |
| 21 | b3_1 | on | on | on | on | on | on | - | on | - | - | 0.98 | 0.996 | 1.000 |
| 22 | b3_2 | on | on | on | on | - | on | - | - | on | - | 0.99 | 0.983 | 1.000 |
| 23 | b3_3 | on | on | on | on | on | on | on | - | on | - | 0.84 | 0.996 | 1.000 |
| 24 | b3_4 | on | on | on | on | on | on | - | - | on | - | 0.58 | 0.990 | 1.000 |
| 25 | b3_5 | on | on | on | on | - | on | - | on | - | - | 0.68 | 0.997 | 1.000 |
| 26 | b4_1 | on | on | on | on | on | on | on | on | - | - | 0.82 | 1.000 | 1.000 |
| 27 | b4_2 | on | on | on | on | - | on | - | on | - | on | 0.95 | 0.993 | 1.000 |
| 28 | b4_3 | on | on | on | on | - | - | - | on | - | - | 0.98 | 0.965 | 1.000 |
| 29 | b4_4 | on | on | on | on | on | on | - | on | - | - | 0.63 | 1.000 | 1.000 |
| 30 | b4_5 | on | on | on | on | - | on | on | on | on | - | 0.85 | 0.990 | 1.000 |
| 31 | b5_1 | on | on | on | on | on | on | on | on | on | - | 0.76 | 1.000 | 1.000 |
| 32 | b5_2 | on | on | on | on | on | on | on | on | - | on | 0.84 | 1.000 | 1.000 |
| 33 | b5_3 | on | on | on | on | - | on | - | on | - | on | 0.5 | 0.997 | 1.000 |
| 34 | b5_4 | on | on | on | on | - | on | on | on | - | - | 0.55 | 0.997 | 1.000 |
| 35 | b5_5 | on | on | on | on | on | on | on | - | - | - | 0.75 | 0.994 | 1.000 |
| 36 | b6_1 | on | on | on | on | - | on | on | on | - | on | 0.8 | 0.997 | 1.000 |
| 37 | b6_2 | on | on | on | on | on | on | on | on | on | on | 0.8 | 1.000 | 1.000 |
| 38 | b6_3 | on | on | on | on | on | on | on | on | - | on | 0.5 | 1.000 | 1.000 |
| 39 | b6_4 | on | on | on | on | on | on | - | on | - | on | 0.7 | 0.988 | 1.000 |
| 40 | b6_5 | on | on | on | on | - | on | - | on | on | on | 0.65 | 0.990 | 1.000 |
| 41 | b7_1 | on | on | on | on | - | on | on | on | on | on | 0.37 | 0.993 | 1.000 |
| 42 | b7_2 | on | on | on | on | on | on | on | on | - | - | 0.5 | 1.000 | 1.000 |
| 43 | b7_3 | on | on | on | - | on | on | on | on | - | on | 0.68 | 0.987 | 1.000 |
| 44 | b7_4 | on | on | on | on | - | on | on | on | - | on | 0.25 | 0.989 | 1.000 |
| 45 | b7_5 | on | on | on | on | on | - | on | on | - | on | 0.7 | 0.993 | 1.000 |
| 46 | b8_1 | on | on | on | on | on | on | on | on | on | on | 0.47 | 0.996 | 1.000 |
| 47 | b8_2 | on | on | on | on | - | on | - | on | - | - | 0.23 | 0.990 | 1.000 |
| 48 | b8_3 | on | on | on | on | - | on | on | - | - | on | 0.75 | 0.986 | 1.000 |
| 49 | b8_4 | on | on | on | on | - | - | on | on | on | on | 0.47 | 0.982 | 1.000 |
| 50 | b8_5 | on | - | on | on | - | on | on | on | - | on | 0.73 | 0.944 | 1.000 |

## The best settings asked again

| setting | first ask | second ask | mean |
|---|---|---|---|
| b1_1 | 1.000 | 1.000 | 1.000 |
| b4_1 | 1.000 | 1.000 | 1.000 |
| b4_4 | 1.000 | 0.988 | 0.994 |

**Chosen setting** (best mean of the two asks): b1_1 = {'k': 1, 'te': 0.12, 'tg': 0.64, 'sgsym': 1, 'perdb': 1, 'rules': 1, 'natoms': 1, 'spread': 1, 'showwork': 1, 'group': 0, 'exact': 0, 'details': 1, 'style': 0, 'temp': 0.8}

## How much each knob matters (average score with it on minus off, over all settings tried)

| knob | on | off | on minus off |
|---|---|---|---|
| sgsym | 0.988 (45) | 0.903 (5) | +0.085 |
| perdb | 0.989 (42) | 0.928 (8) | +0.061 |
| rules | 0.986 (42) | 0.944 (8) | +0.042 |
| natoms | 0.981 (46) | 0.953 (4) | +0.029 |
| spread | 0.976 (33) | 0.985 (17) | -0.008 |
| showwork | 0.983 (40) | 0.962 (10) | +0.021 |
| group | 0.982 (22) | 0.977 (28) | +0.005 |
| exact | 0.984 (35) | 0.968 (15) | +0.015 |
| details | 0.976 (22) | 0.982 (28) | -0.006 |
| style | 0.979 (21) | 0.979 (29) | +0.000 |
