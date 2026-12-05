# Harder benchmark v2: old prompt vs best BO setting (gemma-4-31b-it (paid))

678 test questions (473 compounds with data in all three databases). Best = run bo6c setting {'k': 1, 'details': 1, 'temp': 0.64, 'style': 0, 'te': 0.12, 'tg': 0.64}.
Score = average over kinds of the share answered right (re-scored with bench_score.py after one check fix: kJ/mol differences of either sign).

| Kind | old | best |
|---|---|---|
| order_differs | 0/40 | 20/40 |
| order_same | 20/20 | 17/20 |
| near_cut | 34/45 | 38/45 |
| missing | 25/25 | 25/25 |
| metal_or_not | 24/25 | 23/25 |
| metal_all | 25/25 | 25/25 |
| gap_all | 25/25 | 25/25 |
| per_fu_kj | 41/45 | 43/45 |
| stable_split | 13/18 | 14/18 |
| stable_all | 25/25 | 25/25 |
| polymorph_sg | 25/25 | 25/25 |
| polymorph_x | 25/45 | 22/45 |
| no_such_poly | 40/45 | 38/45 |
| false_premise | 44/45 | 44/45 |
| difference | 35/35 | 33/35 |
| diff_x | 41/45 | 41/45 |
| avg_missing | 37/45 | 39/45 |
| lookalike | 44/45 | 44/45 |
| needle | 18/30 | 18/30 |
| fake_near | 25/25 | 25/25 |
| **score** | 0.854 | 0.873 |
