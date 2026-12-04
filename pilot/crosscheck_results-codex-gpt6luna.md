# Cross-model check (GPT via Codex, gpt-6-luna (ChatGPT plan))

Old prompt vs the best BO setting from Gemma (run bo6c: {'k': 1, 'details': 1, 'temp': 0.64, 'style': 0, 'te': 0.12, 'tg': 0.64}), on the same 50 final questions, each asked twice. No temperature setting for this model.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 3/4 / 1/4 | 3/4 / 3/4 |
| conflict | 8/8 / 8/8 | 7/8 / 8/8 |
| no_false_alarm | 7/7 / 7/7 | 7/7 / 7/7 |
| mid_follows | 5/7 / 6/7 | 5/7 / 6/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 8/8 / 8/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.940 / 0.901 | 0.927 / 0.956 |
| same numbers both times | 28/50 | 25/50 |
| answered | 50 / 50 | 50 / 50 |
