# BO with 6 settings (gemma-4-31b-it (paid), run bo6d)

Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.

| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |
|---|---|---|---|---|---|---|---|
| 1 | 2 | yes | 0.8 | list | 0.064 | 0.082 | 0.796 |
| 2 | 5 | yes | 0.71 | consensus | 0.063 | 0.28 | 0.714 |
| 3 | 4 | yes | 0.95 | consensus | 0.013 | 0.075 | 0.726 |
| 4 | 1 | yes | 0.68 | list | 0.064 | 0.079 | 0.913 |
| 5 | 1 | yes | 0.41 | list | 0.079 | 0.064 | 0.885 |
| 6 | 1 | yes | 0.47 | list | 0.026 | 0.1 | 0.913 |
| 7 | 1 | yes | 0.38 | list | 0.057 | 0.22 | 0.881 |
| 8 | 1 | yes | 0.5 | list | 0.023 | 0.053 | 0.929 |
| 9 | 1 | no | 0.47 | list | 0.023 | 0.055 | 0.831 |
| 10 | 1 | yes | 0.32 | list | 0.011 | 0.057 | 0.881 |
| 11 | 1 | yes | 0.46 | consensus | 0.03 | 0.071 | 0.889 |
| 12 | 1 | yes | 0.94 | list | 0.019 | 0.054 | 0.897 |
| 13 | 1 | yes | 0.06 | consensus | 0.018 | 0.25 | 0.853 |
| 14 | 1 | yes | 0.54 | list | 0.036 | 0.051 | 0.913 |
| 15 | 1 | yes | 0.9 | list | 0.013 | 0.28 | 0.913 |

## Final check on 50 new questions, each asked twice

Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {'k': 1, 'details': 1, 'temp': 0.5, 'style': 0, 'te': 0.023, 'tg': 0.053}.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 0/4 / 0/4 | 3/4 / 2/4 |
| conflict | 8/8 / 8/8 | 8/8 / 8/8 |
| no_false_alarm | 7/7 / 7/7 | 6/7 / 7/7 |
| mid_follows | 5/7 / 4/7 | 6/7 / 6/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 8/8 / 8/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.857 / 0.841 | 0.940 / 0.929 |
| same numbers both times | 36/50 | 31/50 |
