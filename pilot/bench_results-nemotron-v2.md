# Harder benchmark: old prompt vs best BO setting (nemotron-3-ultra-550b-a55b (free))

678 test questions (473 compounds with data in all three databases). Best = run bo6c setting {'k': 1, 'details': 1, 'temp': 0.64, 'style': 0, 'te': 0.12, 'tg': 0.64}. Both = best plus the two new switches (space group symbol, rank within each database). All = both plus three more (answer rules for averages and wrong stated values, atoms per formula unit, largest difference between databases shown with the records). Bo = the setting chosen by BO over eight switches and three settings (bench_bo_results-gemma-bo.md).
Score = average over kinds of the share answered right.

| Kind | old | bo |
|---|---|---|
| order_differs | 11/40 | 33/40 |
| order_same | 12/20 | 20/20 |
| near_cut | 34/45 | 39/45 |
| missing | 25/25 | 25/25 |
| metal_or_not | 25/25 | 25/25 |
| metal_all | 20/25 | 21/25 |
| gap_all | 24/25 | 25/25 |
| per_fu_kj | 45/45 | 45/45 |
| stable_split | 18/18 | 18/18 |
| stable_all | 18/25 | 18/25 |
| polymorph_sg | 25/25 | 25/25 |
| polymorph_x | 44/45 | 45/45 |
| no_such_poly | 44/45 | 44/45 |
| false_premise | 43/45 | 45/45 |
| difference | 35/35 | 35/35 |
| diff_x | 45/45 | 45/45 |
| avg_missing | 45/45 | 45/45 |
| lookalike | 44/45 | 45/45 |
| needle | 30/30 | 30/30 |
| fake_near | 25/25 | 25/25 |
| **score** | 0.900 | 0.961 |
