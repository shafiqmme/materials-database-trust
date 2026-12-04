# BO with 6 settings (gemma-4-31b-it (paid), run bo6a)

Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.

| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |
|---|---|---|---|---|---|---|---|
| 1 | 4 | no | 0.7 | list | 0.025 | 0.064 | 0.669 |
| 2 | 2 | yes | 0.14 | consensus | 0.031 | 0.15 | 0.827 |
| 3 | 5 | no | 0.99 | consensus | 0.029 | 0.073 | 0.569 |
| 4 | 1 | yes | 0.06 | consensus | 0.021 | 0.15 | 0.869 |
| 5 | 1 | yes | 0.13 | consensus | 0.012 | 0.084 | 0.770 |
| 6 | 1 | yes | 0.0 | consensus | 0.017 | 0.32 | 0.825 |
| 7 | 1 | yes | 0.12 | consensus | 0.047 | 0.15 | 0.810 |
| 8 | 1 | yes | 0.05 | list | 0.025 | 0.18 | 0.897 |
| 9 | 2 | yes | 0.0 | list | 0.014 | 0.19 | 0.810 |
| 10 | 1 | yes | 0.37 | list | 0.025 | 0.21 | 0.841 |
| 11 | 1 | yes | 0.08 | list | 0.044 | 0.3 | 0.881 |
| 12 | 1 | yes | 0.01 | list | 0.048 | 0.11 | 0.897 |
| 13 | 1 | no | 0.0 | list | 0.035 | 0.18 | 0.770 |
| 14 | 1 | yes | 0.08 | list | 0.098 | 0.17 | 0.825 |
| 15 | 1 | yes | 0.02 | list | 0.034 | 0.05 | 0.885 |

## Final check on 50 new questions, each asked twice

Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {'k': 1, 'details': 1, 'temp': 0.05, 'style': 0, 'te': 0.025, 'tg': 0.18}.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 0/4 / 0/4 | 2/4 / 2/4 |
| conflict | 8/8 / 8/8 | 8/8 / 8/8 |
| no_false_alarm | 7/7 / 7/7 | 7/7 / 7/7 |
| mid_follows | 4/7 / 3/7 | 5/7 / 6/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 8/8 / 8/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.841 / 0.825 | 0.913 / 0.929 |
| same numbers both times | 37/50 | 36/50 |
