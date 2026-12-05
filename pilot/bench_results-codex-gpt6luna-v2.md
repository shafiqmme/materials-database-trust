# Harder benchmark: old prompt vs best BO setting (GPT via Codex, gpt-6-luna (ChatGPT plan))

678 test questions (473 compounds with data in all three databases). Best = run bo6c setting {'k': 1, 'details': 1, 'temp': None, 'style': 0, 'te': 0.12, 'tg': 0.64}.
Score = average over kinds of the share answered right.

| Kind | old | best |
|---|---|---|
| order_differs | 3/40 | 19/40 |
| order_same | 12/20 | 14/20 |
| near_cut | 32/45 | 43/45 |
| missing | 25/25 | 25/25 |
| metal_or_not | 24/25 | 24/25 |
| metal_all | 22/25 | 24/25 |
| gap_all | 16/25 | 15/25 |
| per_fu_kj | 32/45 | 32/45 |
| stable_split | 5/18 | 6/18 |
| stable_all | 24/25 | 20/25 |
| polymorph_sg | 25/25 | 25/25 |
| polymorph_x | 31/45 | 36/45 |
| no_such_poly | 6/45 | 8/45 |
| false_premise | 44/45 | 45/45 |
| difference | 30/35 | 33/35 |
| diff_x | 43/45 | 41/45 |
| avg_missing | 44/45 | 45/45 |
| lookalike | 45/45 | 43/45 |
| needle | 19/30 | 20/30 |
| fake_near | 25/25 | 25/25 |
| **score** | 0.752 | 0.797 |
