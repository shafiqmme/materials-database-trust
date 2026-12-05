# BO over switches and settings, benchmark v2 (gemma-4-31b-it (paid))

209 tuning questions; 50 settings tried (10 random, then rounds of 5 chosen by BO); the 3 best asked again. Fixed: {'k': 1, 'te': 0.12, 'tg': 0.64}. Spent about $1.95. Score = average over kinds of the share answered right.

| # | setting | sgsym | perdb | rules | natoms | spread | showwork | group | exact | details | style | temp | score | best so far |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s01 | on | on | - | - | - | on | - | - | - | - | 0.75 | 0.963 | 0.963 |
| 2 | s02 | - | on | - | - | on | on | on | - | on | - | 0.72 | 0.924 | 0.963 |
| 3 | s03 | on | - | - | on | - | on | on | on | - | on | 0.08 | 0.944 | 0.963 |
| 4 | s04 | - | - | - | on | - | - | on | on | on | - | 0.25 | 0.898 | 0.963 |
| 5 | s05 | on | on | - | on | on | - | on | - | on | - | 0.87 | 0.963 | 0.963 |
| 6 | s06 | on | on | - | - | on | on | on | - | - | on | 0.41 | 0.972 | 0.972 |
| 7 | s07 | - | - | - | on | - | - | - | on | on | - | 0.67 | 0.884 | 0.972 |
| 8 | s08 | - | - | - | - | on | - | - | on | on | - | 0.84 | 0.889 | 0.972 |
| 9 | s09 | on | - | - | on | on | on | - | on | - | - | 0.89 | 0.958 | 0.972 |
| 10 | s10 | on | on | - | - | on | - | on | - | - | - | 0.08 | 0.967 | 0.972 |
| 11 | b1_1 | on | on | - | - | on | on | on | - | - | - | 0.32 | 0.967 | 0.972 |
| 12 | b1_2 | on | on | - | - | on | - | on | - | - | on | 0.23 | 0.951 | 0.972 |
| 13 | b1_3 | on | on | - | - | on | on | - | - | - | on | 0.45 | 0.974 | 0.974 |
| 14 | b1_4 | on | on | - | on | on | on | on | - | - | on | 0.5 | 0.950 | 0.974 |
| 15 | b1_5 | on | on | - | - | - | on | on | - | - | on | 0.54 | 0.972 | 0.974 |
| 16 | b2_1 | on | on | - | - | - | on | - | - | - | on | 0.37 | 0.980 | 0.980 |
| 17 | b2_2 | on | on | - | - | on | on | - | - | - | - | 0.24 | 0.969 | 0.980 |
| 18 | b2_3 | on | on | on | - | on | on | - | - | - | on | 0.51 | 1.000 | 1.000 |
| 19 | b2_4 | on | on | - | - | - | on | on | - | - | - | 0.24 | 0.973 | 1.000 |
| 20 | b2_5 | on | on | - | - | on | on | - | - | - | on | 0.85 | 0.970 | 1.000 |
| 21 | b3_1 | on | on | on | - | - | on | - | - | - | on | 0.48 | 0.987 | 1.000 |
| 22 | b3_2 | on | on | on | - | on | on | - | - | - | on | 0.26 | 0.986 | 1.000 |
| 23 | b3_3 | on | on | on | - | on | on | - | on | - | on | 0.52 | 0.982 | 1.000 |
| 24 | b3_4 | on | - | on | - | on | on | - | - | - | on | 0.67 | 0.947 | 1.000 |
| 25 | b3_5 | - | on | on | - | on | on | - | - | - | on | 0.52 | 0.948 | 1.000 |
| 26 | b4_1 | on | on | on | - | on | on | - | - | on | on | 0.32 | 0.982 | 1.000 |
| 27 | b4_2 | on | on | on | - | on | on | - | - | - | - | 0.5 | 0.990 | 1.000 |
| 28 | b4_3 | on | on | on | - | on | - | - | - | - | on | 0.56 | 0.982 | 1.000 |
| 29 | b4_4 | on | on | on | - | - | on | on | - | - | on | 0.22 | 0.979 | 1.000 |
| 30 | b4_5 | on | on | on | - | - | on | - | on | - | on | 0.27 | 0.990 | 1.000 |
| 31 | b5_1 | on | on | on | - | - | on | - | - | - | - | 0.11 | 0.990 | 1.000 |
| 32 | b5_2 | on | on | on | - | - | on | - | on | on | on | 0.33 | 0.970 | 1.000 |
| 33 | b5_3 | on | on | on | - | on | on | - | on | - | - | 0.16 | 0.990 | 1.000 |
| 34 | b5_4 | on | on | on | - | - | - | - | on | - | on | 0.31 | 0.973 | 1.000 |
| 35 | b5_5 | on | on | on | - | - | on | on | on | - | on | 0.55 | 0.983 | 1.000 |
| 36 | b6_1 | on | on | on | - | - | on | - | on | - | - | 0.37 | 0.993 | 1.000 |
| 37 | b6_2 | on | on | on | - | on | on | on | on | - | - | 0.28 | 0.990 | 1.000 |
| 38 | b6_3 | on | on | on | on | on | on | - | - | - | - | 0.24 | 1.000 | 1.000 |
| 39 | b6_4 | on | on | on | - | on | - | - | - | - | - | 0.09 | 0.978 | 1.000 |
| 40 | b6_5 | on | on | on | - | on | on | - | - | on | - | 0.0 | 0.997 | 1.000 |
| 41 | b7_1 | on | on | on | on | on | on | - | - | on | - | 0.0 | 0.990 | 1.000 |
| 42 | b7_2 | on | on | on | on | - | on | - | - | - | - | 0.28 | 0.990 | 1.000 |
| 43 | b7_3 | on | on | on | on | on | on | - | on | - | - | 0.28 | 1.000 | 1.000 |
| 44 | b7_4 | on | on | on | - | on | on | on | - | on | - | 0.01 | 0.997 | 1.000 |
| 45 | b7_5 | on | on | on | - | - | on | on | on | - | - | 0.02 | 0.987 | 1.000 |
| 46 | b8_1 | on | on | on | on | - | on | - | on | - | - | 0.14 | 0.993 | 1.000 |
| 47 | b8_2 | on | on | on | on | on | on | on | - | - | - | 0.01 | 1.000 | 1.000 |
| 48 | b8_3 | on | on | on | on | on | on | - | on | - | - | 0.02 | 0.990 | 1.000 |
| 49 | b8_4 | on | on | on | - | on | on | on | on | on | - | 0.08 | 0.993 | 1.000 |
| 50 | b8_5 | on | on | on | - | - | on | on | - | on | - | 0.01 | 0.977 | 1.000 |

## The best settings asked again

| setting | first ask | second ask | mean |
|---|---|---|---|
| b2_3 | 1.000 | 0.987 | 0.993 |
| b6_3 | 1.000 | 1.000 | 1.000 |
| b7_3 | 1.000 | 1.000 | 1.000 |

**Chosen setting** (best mean of the two asks): b6_3 = {'k': 1, 'te': 0.12, 'tg': 0.64, 'sgsym': 1, 'perdb': 1, 'rules': 1, 'natoms': 1, 'spread': 1, 'showwork': 1, 'group': 0, 'exact': 0, 'details': 0, 'style': 0, 'temp': 0.24}

## How much each knob matters (average score with it on minus off, over all settings tried)

| knob | on | off | on minus off |
|---|---|---|---|
| sgsym | 0.980 (45) | 0.909 (5) | +0.071 |
| perdb | 0.980 (44) | 0.920 (6) | +0.060 |
| rules | 0.986 (31) | 0.951 (19) | +0.035 |
| natoms | 0.966 (13) | 0.975 (37) | -0.008 |
| spread | 0.974 (31) | 0.970 (19) | +0.004 |
| showwork | 0.979 (41) | 0.943 (9) | +0.036 |
| group | 0.968 (19) | 0.975 (31) | -0.008 |
| exact | 0.967 (18) | 0.975 (32) | -0.008 |
| details | 0.955 (12) | 0.978 (38) | -0.023 |
| style | 0.973 (21) | 0.972 (29) | +0.000 |
