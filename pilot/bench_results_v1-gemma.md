# Harder benchmark, version 1 (questions in bench_questions_v1.jsonl): old prompt vs best BO setting (gemma-4-31b-it (paid))

601 test questions (473 compounds with data in all three databases). Best = run bo6c setting {'k': 1, 'details': 1, 'temp': 0.64, 'style': 0, 'te': 0.12, 'tg': 0.64}.
Score = average over kinds of the share answered right. Re-scored with checks corrected after reading the first answers (bench_score.py).

| Kind | old | best |
|---|---|---|
| order_differs | 0/40 | 17/40 |
| order_same | 19/20 | 19/20 |
| near_cut | 34/45 | 39/45 |
| missing | 45/45 | 45/45 |
| metal_or_not | 28/28 | 27/28 |
| metal_all | 45/45 | 45/45 |
| gap_all | 45/45 | 44/45 |
| per_fu_kj | 40/45 | 39/45 |
| stable_split | 14/18 | 18/18 |
| stable_all | 45/45 | 45/45 |
| polymorph_sg | 45/45 | 45/45 |
| false_premise | 45/45 | 45/45 |
| difference | 34/35 | 35/35 |
| lookalike | 45/45 | 45/45 |
| needle | 30/30 | 30/30 |
| fake_near | 24/25 | 25/25 |
| **score** | 0.894 | 0.941 |
