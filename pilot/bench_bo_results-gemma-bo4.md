# BO over switches and settings, benchmark v2 (gemma-4-31b-it (paid))

209 tuning questions; 50 settings tried (10 random, then rounds of 5 chosen by BO); the 3 best asked again. Fixed: {'k': 1, 'te': 0.12, 'tg': 0.64}. Spent about $2.00. Score = average over kinds of the share answered right.

| # | setting | sgsym | perdb | rules | natoms | spread | showwork | group | exact | details | style | temp | score | best so far |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s01 | - | on | on | - | - | - | on | on | - | - | 0.08 | 0.921 | 0.921 |
| 2 | s02 | - | on | on | on | - | - | on | - | - | on | 0.76 | 0.938 | 0.938 |
| 3 | s03 | on | on | on | - | - | on | - | on | - | - | 0.88 | 0.963 | 0.963 |
| 4 | s04 | on | - | - | on | on | - | on | - | on | - | 0.72 | 0.960 | 0.963 |
| 5 | s05 | on | on | - | - | - | - | - | - | on | on | 0.21 | 0.969 | 0.969 |
| 6 | s06 | on | on | on | on | on | - | - | - | on | - | 0.91 | 0.996 | 0.996 |
| 7 | s07 | on | on | on | on | - | on | - | on | - | on | 0.88 | 0.977 | 0.996 |
| 8 | s08 | on | - | on | on | - | on | - | on | on | - | 0.99 | 0.962 | 0.996 |
| 9 | s09 | on | on | - | on | on | - | - | - | - | - | 0.18 | 0.960 | 0.996 |
| 10 | s10 | - | - | on | on | on | on | - | on | on | - | 0.44 | 0.921 | 0.996 |
| 11 | b1_1 | on | on | on | - | on | - | - | - | on | - | 0.94 | 0.993 | 0.996 |
| 12 | b1_2 | on | on | on | on | - | - | - | - | on | - | 0.97 | 0.987 | 0.996 |
| 13 | b1_3 | on | on | on | on | on | - | - | - | on | on | 0.99 | 0.993 | 0.996 |
| 14 | b1_4 | on | on | on | on | on | on | - | - | on | - | 0.97 | 1.000 | 1.000 |
| 15 | b1_5 | on | on | on | on | on | - | - | - | - | - | 0.99 | 0.997 | 1.000 |
| 16 | b2_1 | on | on | on | on | on | on | - | - | - | on | 0.99 | 0.996 | 1.000 |
| 17 | b2_2 | on | on | on | - | on | on | - | - | on | - | 0.92 | 0.990 | 1.000 |
| 18 | b2_3 | on | on | on | on | on | on | - | - | - | - | 0.97 | 0.997 | 1.000 |
| 19 | b2_4 | on | on | on | on | on | on | - | - | on | on | 0.95 | 0.987 | 1.000 |
| 20 | b2_5 | on | on | - | on | on | on | - | - | on | - | 1.0 | 0.956 | 1.000 |
| 21 | b3_1 | on | on | on | - | on | - | - | - | - | on | 0.92 | 0.987 | 1.000 |
| 22 | b3_2 | on | - | on | on | on | - | - | - | - | on | 0.99 | 0.940 | 1.000 |
| 23 | b3_3 | on | on | on | on | on | on | on | - | - | - | 0.92 | 1.000 | 1.000 |
| 24 | b3_4 | on | on | on | on | on | - | - | on | on | - | 0.99 | 0.984 | 1.000 |
| 25 | b3_5 | on | on | on | on | on | - | - | on | - | on | 0.95 | 0.989 | 1.000 |
| 26 | b4_1 | on | on | on | - | on | on | on | - | - | - | 0.97 | 0.989 | 1.000 |
| 27 | b4_2 | on | on | on | on | on | on | on | - | on | - | 0.88 | 0.994 | 1.000 |
| 28 | b4_3 | on | on | on | on | on | on | on | on | - | - | 0.97 | 0.997 | 1.000 |
| 29 | b4_4 | on | on | on | on | on | on | on | - | - | on | 0.88 | 0.996 | 1.000 |
| 30 | b4_5 | on | on | on | on | on | - | on | - | - | - | 0.98 | 0.997 | 1.000 |
| 31 | b5_1 | on | on | on | on | on | on | on | on | - | on | 0.95 | 0.993 | 1.000 |
| 32 | b5_2 | on | on | on | on | on | - | on | on | - | - | 0.89 | 0.978 | 1.000 |
| 33 | b5_3 | on | on | on | on | on | - | on | - | on | - | 1.0 | 0.993 | 1.000 |
| 34 | b5_4 | on | on | on | - | on | - | on | on | on | on | 0.98 | 0.982 | 1.000 |
| 35 | b5_5 | - | on | on | on | on | on | on | - | - | - | 0.98 | 0.944 | 1.000 |
| 36 | b6_1 | on | on | on | - | on | on | on | - | on | on | 0.93 | 0.969 | 1.000 |
| 37 | b6_2 | on | on | on | - | on | - | - | - | - | - | 0.94 | 0.987 | 1.000 |
| 38 | b6_3 | on | on | on | on | on | on | on | - | - | - | 0.6 | 1.000 | 1.000 |
| 39 | b6_4 | on | on | on | - | on | on | - | on | - | on | 0.99 | 0.993 | 1.000 |
| 40 | b6_5 | on | on | - | - | on | on | on | - | - | on | 0.97 | 0.967 | 1.000 |
| 41 | b7_1 | on | on | on | on | on | on | - | - | - | - | 0.67 | 1.000 | 1.000 |
| 42 | b7_2 | on | on | on | on | on | on | - | on | - | on | 0.99 | 1.000 | 1.000 |
| 43 | b7_3 | on | on | on | on | on | on | on | - | - | on | 0.35 | 0.994 | 1.000 |
| 44 | b7_4 | on | on | on | on | on | on | on | - | - | - | 0.77 | 0.994 | 1.000 |
| 45 | b7_5 | on | on | on | - | on | - | - | on | on | on | 0.98 | 0.990 | 1.000 |
| 46 | b8_1 | on | on | on | on | on | on | - | - | - | on | 0.51 | 0.993 | 1.000 |
| 47 | b8_2 | on | on | on | on | on | on | - | on | - | on | 0.69 | 1.000 | 1.000 |
| 48 | b8_3 | on | on | on | on | on | on | - | on | - | - | 0.96 | 0.994 | 1.000 |
| 49 | b8_4 | on | on | on | on | on | on | on | - | on | - | 0.25 | 0.997 | 1.000 |
| 50 | b8_5 | on | on | on | - | on | on | - | - | - | - | 0.53 | 0.997 | 1.000 |

## The best settings asked again

| setting | first ask | second ask | mean |
|---|---|---|---|
| b1_4 | 1.000 | 1.000 | 1.000 |
| b3_3 | 1.000 | 1.000 | 1.000 |
| b6_3 | 1.000 | 0.985 | 0.993 |

**Chosen setting** (best mean of the two asks): b1_4 = {'k': 1, 'te': 0.12, 'tg': 0.64, 'sgsym': 1, 'perdb': 1, 'rules': 1, 'natoms': 1, 'spread': 1, 'showwork': 1, 'group': 0, 'exact': 0, 'details': 1, 'style': 0, 'temp': 0.97}

## How much each knob matters (average score with it on minus off, over all settings tried)

| knob | on | off | on minus off |
|---|---|---|---|
| sgsym | 0.986 (46) | 0.931 (4) | +0.056 |
| perdb | 0.985 (46) | 0.946 (4) | +0.039 |
| rules | 0.984 (45) | 0.962 (5) | +0.022 |
| natoms | 0.983 (36) | 0.978 (14) | +0.005 |
| spread | 0.986 (43) | 0.959 (7) | +0.026 |
| showwork | 0.985 (30) | 0.977 (20) | +0.008 |
| group | 0.980 (20) | 0.983 (30) | -0.003 |
| exact | 0.978 (16) | 0.984 (34) | -0.006 |
| details | 0.980 (19) | 0.983 (31) | -0.003 |
| style | 0.983 (20) | 0.981 (30) | +0.001 |
