# Random search with 6 settings (gemma-4-31b-it (paid), run rand6e)

Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.

| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |
|---|---|---|---|---|---|---|---|
| 1 | 1 | no | 0.66 | list | 0.093 | 0.2 | 0.800 |
| 2 | 3 | yes | 0.63 | consensus | 0.014 | 0.64 | 0.770 |
| 3 | 3 | no | 0.0 | consensus | 0.04 | 0.26 | 0.641 |
| 4 | 4 | yes | 0.86 | consensus | 0.026 | 0.16 | 0.766 |
| 5 | 5 | no | 0.55 | consensus | 0.023 | 0.45 | 0.631 |
| 6 | 3 | yes | 0.94 | consensus | 0.033 | 0.15 | 0.754 |
| 7 | 4 | yes | 0.93 | list | 0.018 | 0.2 | 0.726 |
| 8 | 2 | yes | 0.74 | list | 0.041 | 0.18 | 0.853 |
| 9 | 2 | no | 0.66 | consensus | 0.048 | 0.14 | 0.685 |
| 10 | 4 | no | 0.24 | list | 0.041 | 0.36 | 0.655 |
| 11 | 1 | yes | 0.76 | consensus | 0.044 | 0.11 | 0.857 |
| 12 | 4 | no | 0.31 | consensus | 0.077 | 0.55 | 0.651 |
| 13 | 3 | no | 0.58 | consensus | 0.078 | 0.95 | 0.704 |
| 14 | 3 | yes | 0.77 | list | 0.024 | 0.65 | 0.827 |
| 15 | 5 | no | 0.31 | list | 0.24 | 0.24 | 0.649 |

## Final check on 50 new questions, each asked twice

Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {'k': 1, 'details': 1, 'temp': 0.76, 'style': 1, 'te': 0.044, 'tg': 0.11}.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 0/4 / 1/4 | 1/4 / 2/4 |
| conflict | 8/8 / 8/8 | 8/8 / 8/8 |
| no_false_alarm | 7/7 / 7/7 | 6/7 / 6/7 |
| mid_follows | 4/7 / 5/7 | 4/7 / 2/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 8/8 / 8/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.841 / 0.885 | 0.853 / 0.849 |
| same numbers both times | 35/50 | 26/50 |
