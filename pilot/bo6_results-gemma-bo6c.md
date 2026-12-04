# BO with 6 settings (gemma-4-31b-it (paid), run bo6c)

Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.

| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |
|---|---|---|---|---|---|---|---|
| 1 | 2 | yes | 0.72 | list | 0.017 | 0.56 | 0.827 |
| 2 | 4 | no | 0.17 | list | 0.13 | 0.12 | 0.720 |
| 3 | 4 | yes | 0.96 | consensus | 0.015 | 0.19 | 0.740 |
| 4 | 1 | yes | 0.64 | list | 0.02 | 0.67 | 0.897 |
| 5 | 1 | yes | 0.55 | list | 0.04 | 0.96 | 0.897 |
| 6 | 1 | yes | 0.32 | list | 0.02 | 0.79 | 0.869 |
| 7 | 1 | yes | 0.53 | list | 0.06 | 0.4 | 0.897 |
| 8 | 1 | yes | 0.77 | list | 0.051 | 0.52 | 0.897 |
| 9 | 1 | no | 0.71 | list | 0.059 | 0.72 | 0.800 |
| 10 | 1 | yes | 0.47 | consensus | 0.048 | 0.64 | 0.810 |
| 11 | 1 | yes | 0.64 | list | 0.12 | 0.64 | 0.944 |
| 12 | 1 | yes | 0.66 | list | 0.22 | 0.47 | 0.944 |
| 13 | 1 | yes | 0.56 | list | 0.26 | 0.98 | 0.917 |
| 14 | 1 | yes | 0.95 | list | 0.19 | 0.65 | 0.931 |
| 15 | 2 | yes | 0.79 | list | 0.21 | 0.51 | 0.833 |

## Final check on 50 new questions, each asked twice

Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {'k': 1, 'details': 1, 'temp': 0.64, 'style': 0, 'te': 0.12, 'tg': 0.64}.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 0/4 / 0/4 | 1/4 / 0/4 |
| conflict | 7/8 / 7/8 | 6/8 / 7/8 |
| no_false_alarm | 7/7 / 7/7 | 7/7 / 7/7 |
| mid_follows | 3/7 / 4/7 | 6/7 / 6/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 8/8 / 8/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.812 / 0.827 | 0.873 / 0.859 |
| same numbers both times | 30/50 | 39/50 |
