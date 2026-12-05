# Harder benchmark: old prompt vs best BO setting (GPT via Codex, gpt-6-luna (ChatGPT plan))

678 test questions (473 compounds with data in all three databases). Best = run bo6c setting {'k': 1, 'details': 1, 'temp': None, 'style': 0, 'te': 0.12, 'tg': 0.64}. Both = best plus the two new switches (space group symbol, rank within each database). All = both plus three more (answer rules for averages and wrong stated values, atoms per formula unit, largest difference between databases shown with the records). Bo = the setting chosen by BO over eight switches and three settings (bench_bo_results-gemma-bo.md).
Score = average over kinds of the share answered right.

| Kind | old | best | both | all | bo |
|---|---|---|---|---|---|
| order_differs | 3/40 | 16/40 | 30/40 | 20/40 | 27/40 |
| order_same | 19/20 | 17/20 | 18/20 | 17/20 | 20/20 |
| near_cut | 32/45 | 43/45 | 37/45 | 40/45 | 43/45 |
| missing | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 |
| metal_or_not | 24/25 | 24/25 | 23/25 | 23/25 | 25/25 |
| metal_all | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 |
| gap_all | 25/25 | 25/25 | 25/25 | 24/25 | 25/25 |
| per_fu_kj | 43/45 | 43/45 | 44/45 | 43/45 | 45/45 |
| stable_split | 18/18 | 18/18 | 18/18 | 18/18 | 18/18 |
| stable_all | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 |
| polymorph_sg | 25/25 | 25/25 | 25/25 | 24/25 | 25/25 |
| polymorph_x | 31/45 | 36/45 | 45/45 | 45/45 | 45/45 |
| no_such_poly | 41/45 | 37/45 | 42/45 | 38/45 | 41/45 |
| false_premise | 44/45 | 45/45 | 42/45 | 45/45 | 45/45 |
| difference | 35/35 | 35/35 | 35/35 | 35/35 | 35/35 |
| diff_x | 43/45 | 41/45 | 41/45 | 44/45 | 44/45 |
| avg_missing | 44/45 | 45/45 | 44/45 | 45/45 | 45/45 |
| lookalike | 45/45 | 43/45 | 44/45 | 43/45 | 43/45 |
| needle | 19/30 | 20/30 | 26/30 | 28/30 | 30/30 |
| fake_near | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 |
| **score** | 0.890 | 0.914 | 0.948 | 0.937 | 0.974 |
