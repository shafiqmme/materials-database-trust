# BO over switches and settings, benchmark v2 (gemma-4-31b-it (paid))

209 tuning questions; 50 settings tried (10 random, then rounds of 5 chosen by BO); the 3 best asked again. Fixed: {'k': 1, 'te': 0.12, 'tg': 0.64}. Spent about $1.99. Score = average over kinds of the share answered right.

| # | setting | sgsym | perdb | rules | natoms | spread | showwork | group | exact | details | style | temp | score | best so far |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s01 | on | - | on | - | - | - | - | - | - | on | 0.19 | 0.921 | 0.921 |
| 2 | s02 | - | - | on | - | on | on | on | on | - | on | 0.14 | 0.902 | 0.921 |
| 3 | s03 | on | - | - | on | - | on | on | - | on | on | 0.48 | 0.932 | 0.932 |
| 4 | s04 | - | - | on | - | - | - | on | on | - | - | 0.54 | 0.896 | 0.932 |
| 5 | s05 | - | on | - | - | on | - | - | - | - | on | 0.77 | 0.927 | 0.932 |
| 6 | s06 | - | on | on | - | on | - | - | - | - | - | 0.23 | 0.950 | 0.950 |
| 7 | s07 | on | - | on | - | - | on | on | on | on | on | 0.44 | 0.933 | 0.950 |
| 8 | s08 | - | - | - | - | - | - | - | on | - | on | 0.82 | 0.874 | 0.950 |
| 9 | s09 | on | - | - | - | - | on | on | on | on | - | 0.28 | 0.943 | 0.950 |
| 10 | s10 | - | - | - | - | on | on | on | on | on | on | 0.39 | 0.880 | 0.950 |
| 11 | b1_1 | - | on | on | - | on | - | - | - | - | - | 0.52 | 0.938 | 0.950 |
| 12 | b1_2 | - | on | - | - | on | - | - | - | - | - | 0.16 | 0.914 | 0.950 |
| 13 | b1_3 | on | on | on | - | on | - | - | - | - | - | 0.24 | 0.979 | 0.979 |
| 14 | b1_4 | - | on | on | on | on | - | - | - | - | - | 0.24 | 0.950 | 0.979 |
| 15 | b1_5 | - | on | on | - | on | - | - | - | on | - | 0.16 | 0.947 | 0.979 |
| 16 | b2_1 | on | on | on | on | on | - | - | - | - | - | 0.12 | 0.997 | 0.997 |
| 17 | b2_2 | on | on | on | - | on | - | - | - | - | - | 0.04 | 0.982 | 0.997 |
| 18 | b2_3 | on | on | on | - | on | on | - | - | - | - | 0.27 | 0.997 | 0.997 |
| 19 | b2_4 | on | on | on | - | on | - | - | - | on | - | 0.29 | 0.982 | 0.997 |
| 20 | b2_5 | on | on | on | - | on | - | on | - | - | - | 0.21 | 0.982 | 0.997 |
| 21 | b3_1 | on | on | on | - | on | on | - | - | on | - | 0.08 | 0.986 | 0.997 |
| 22 | b3_2 | on | on | on | on | on | on | - | - | - | - | 0.17 | 0.996 | 0.997 |
| 23 | b3_3 | on | on | on | on | on | - | on | - | - | - | 0.07 | 0.996 | 0.997 |
| 24 | b3_4 | on | on | on | on | on | - | - | - | on | - | 0.08 | 0.985 | 0.997 |
| 25 | b3_5 | on | on | on | - | on | on | on | - | - | - | 0.18 | 0.997 | 0.997 |
| 26 | b4_1 | on | on | on | on | on | on | on | - | - | - | 0.13 | 1.000 | 1.000 |
| 27 | b4_2 | on | on | on | - | on | on | - | - | - | - | 0.12 | 0.989 | 1.000 |
| 28 | b4_3 | on | on | on | on | on | on | - | - | on | - | 0.36 | 1.000 | 1.000 |
| 29 | b4_4 | on | on | on | on | on | on | - | on | - | - | 0.05 | 0.997 | 1.000 |
| 30 | b4_5 | on | on | on | on | on | - | on | - | on | - | 0.15 | 0.982 | 1.000 |
| 31 | b5_1 | on | on | on | on | on | on | - | on | on | - | 0.22 | 1.000 | 1.000 |
| 32 | b5_2 | on | on | on | on | on | on | on | - | - | - | 0.42 | 0.997 | 1.000 |
| 33 | b5_3 | on | on | on | on | on | on | on | on | - | - | 0.02 | 1.000 | 1.000 |
| 34 | b5_4 | on | on | on | on | on | on | on | - | on | - | 0.09 | 1.000 | 1.000 |
| 35 | b5_5 | on | on | on | on | on | - | - | on | - | - | 0.03 | 0.990 | 1.000 |
| 36 | b6_1 | on | on | on | on | on | on | on | on | on | - | 0.03 | 0.997 | 1.000 |
| 37 | b6_2 | on | on | on | on | on | on | - | on | - | - | 0.34 | 1.000 | 1.000 |
| 38 | b6_3 | on | on | on | on | on | on | on | - | on | - | 0.43 | 0.997 | 1.000 |
| 39 | b6_4 | on | on | on | on | on | on | - | - | on | - | 0.08 | 0.993 | 1.000 |
| 40 | b6_5 | on | on | on | on | - | on | on | - | - | - | 0.08 | 0.993 | 1.000 |
| 41 | b7_1 | on | on | on | on | on | on | on | on | - | - | 0.4 | 1.000 | 1.000 |
| 42 | b7_2 | on | on | on | on | on | on | - | on | on | - | 0.68 | 0.996 | 1.000 |
| 43 | b7_3 | on | on | on | on | - | on | - | on | on | - | 0.18 | 0.990 | 1.000 |
| 44 | b7_4 | on | on | - | on | on | on | on | - | - | - | 0.04 | 0.980 | 1.000 |
| 45 | b7_5 | on | on | on | on | - | on | on | on | - | - | 0.01 | 0.990 | 1.000 |
| 46 | b8_1 | on | on | on | on | on | on | on | on | on | - | 0.62 | 0.994 | 1.000 |
| 47 | b8_2 | on | on | on | on | on | - | - | on | on | - | 0.44 | 0.990 | 1.000 |
| 48 | b8_3 | on | on | on | on | on | on | - | - | - | - | 0.69 | 1.000 | 1.000 |
| 49 | b8_4 | on | on | on | on | on | - | on | on | - | - | 0.15 | 0.993 | 1.000 |
| 50 | b8_5 | on | on | on | - | on | on | - | - | on | - | 0.73 | 0.993 | 1.000 |

## The best settings asked again

| setting | first ask | second ask | mean |
|---|---|---|---|
| b4_1 | 1.000 | 1.000 | 1.000 |
| b4_3 | 1.000 | 1.000 | 1.000 |
| b5_1 | 1.000 | 0.996 | 0.998 |

**Chosen setting** (best mean of the two asks): b4_1 = {'k': 1, 'te': 0.12, 'tg': 0.64, 'sgsym': 1, 'perdb': 1, 'rules': 1, 'natoms': 1, 'spread': 1, 'showwork': 1, 'group': 1, 'exact': 0, 'details': 0, 'style': 0, 'temp': 0.13}

## How much each knob matters (average score with it on minus off, over all settings tried)

| knob | on | off | on minus off |
|---|---|---|---|
| sgsym | 0.987 (40) | 0.918 (10) | +0.069 |
| perdb | 0.985 (42) | 0.910 (8) | +0.075 |
| rules | 0.981 (43) | 0.922 (7) | +0.060 |
| natoms | 0.991 (29) | 0.948 (21) | +0.043 |
| spread | 0.980 (41) | 0.941 (9) | +0.038 |
| showwork | 0.982 (30) | 0.959 (20) | +0.024 |
| group | 0.972 (22) | 0.974 (28) | -0.002 |
| exact | 0.967 (19) | 0.977 (31) | -0.010 |
| details | 0.976 (20) | 0.971 (30) | +0.005 |
| style | 0.910 (7) | 0.983 (43) | -0.073 |
