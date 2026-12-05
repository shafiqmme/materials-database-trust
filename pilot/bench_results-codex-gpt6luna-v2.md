# Harder benchmark: old prompt vs best BO setting (GPT via Codex, gpt-6-luna (ChatGPT plan))

678 test questions. Best = run bo6c setting {'k': 1, 'details': 1, 'temp': 0.64, 'style': 0, 'te': 0.12, 'tg': 0.64}.
Score = average over kinds of the share answered right. Re-scored with the corrected checks (bench_oracle.py: 0 mistakes).

| Kind | old | best |
|---|---|---|
| order_differs | 3/40 | 16/40 |
| order_same | 19/20 | 17/20 |
| near_cut | 32/45 | 43/45 |
| missing | 25/25 | 25/25 |
| metal_or_not | 24/25 | 24/25 |
| metal_all | 25/25 | 25/25 |
| gap_all | 25/25 | 25/25 |
| per_fu_kj | 43/45 | 43/45 |
| stable_split | 18/18 | 18/18 |
| stable_all | 25/25 | 25/25 |
| polymorph_sg | 25/25 | 25/25 |
| polymorph_x | 31/45 | 36/45 |
| no_such_poly | 41/45 | 37/45 |
| false_premise | 44/45 | 45/45 |
| difference | 35/35 | 35/35 |
| diff_x | 43/45 | 41/45 |
| avg_missing | 44/45 | 45/45 |
| lookalike | 45/45 | 43/45 |
| needle | 19/30 | 20/30 |
| fake_near | 25/25 | 25/25 |
| **score** | 0.890 | 0.914 |
