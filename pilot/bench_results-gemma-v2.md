# Harder benchmark: old prompt vs best BO setting (gemma-4-31b-it (paid))

678 test questions (473 compounds with data in all three databases). Best = run bo6c setting {'k': 1, 'details': 1, 'temp': 0.64, 'style': 0, 'te': 0.12, 'tg': 0.64}. Both = best plus the two new switches (space group symbol, rank within each database). All = both plus three more (answer rules for averages and wrong stated values, atoms per formula unit, largest difference between databases shown with the records). Bo = the setting chosen by BO over eight switches and three settings (bench_bo_results-gemma-bo.md).
Score = average over kinds of the share answered right.

| Kind | old | best | both | all | bo |
|---|---|---|---|---|---|
| order_differs | 0/40 | 20/40 | 39/40 | 38/40 | 40/40 |
| order_same | 20/20 | 19/20 | 19/20 | 20/20 | 20/20 |
| near_cut | 34/45 | 38/45 | 38/45 | 44/45 | 45/45 |
| missing | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 |
| metal_or_not | 24/25 | 24/25 | 23/25 | 23/25 | 24/25 |
| metal_all | 25/25 | 25/25 | 25/25 | 24/25 | 25/25 |
| gap_all | 25/25 | 25/25 | 25/25 | 24/25 | 25/25 |
| per_fu_kj | 41/45 | 43/45 | 38/45 | 40/45 | 45/45 |
| stable_split | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 |
| stable_all | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 |
| polymorph_sg | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 |
| polymorph_x | 25/45 | 22/45 | 45/45 | 45/45 | 45/45 |
| no_such_poly | 41/45 | 42/45 | 45/45 | 45/45 | 44/45 |
| false_premise | 44/45 | 44/45 | 44/45 | 45/45 | 45/45 |
| difference | 35/35 | 35/35 | 35/35 | 35/35 | 35/35 |
| diff_x | 41/45 | 41/45 | 41/45 | 45/45 | 45/45 |
| avg_missing | 37/45 | 39/45 | 35/45 | 45/45 | 45/45 |
| lookalike | 44/45 | 44/45 | 44/45 | 44/45 | 44/45 |
| needle | 18/30 | 18/30 | 30/30 | 30/30 | 30/30 |
| fake_near | 25/25 | 25/25 | 25/25 | 24/25 | 25/25 |
| **score** | 0.869 | 0.898 | 0.959 | 0.980 | 0.996 |
