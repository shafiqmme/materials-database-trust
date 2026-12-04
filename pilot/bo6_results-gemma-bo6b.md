# BO with 6 settings (gemma-4-31b-it (paid), run bo6b)

Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.

| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |
|---|---|---|---|---|---|---|---|
| 1 | 5 | no | 0.74 | consensus | 0.052 | 0.7 | 0.661 |
| 2 | 1 | yes | 0.08 | consensus | 0.26 | 0.47 | 0.917 |
| 3 | 3 | no | 0.09 | list | 0.24 | 0.25 | 0.718 |
| 4 | 1 | yes | 0.31 | consensus | 0.2 | 0.65 | 0.889 |
| 5 | 1 | yes | 0.01 | consensus | 0.11 | 0.52 | 0.843 |
| 6 | 1 | yes | 0.33 | consensus | 0.27 | 0.19 | 0.873 |
| 7 | 2 | yes | 0.01 | consensus | 0.29 | 0.47 | 0.819 |
| 8 | 1 | yes | 0.32 | list | 0.29 | 0.41 | 0.917 |
| 9 | 1 | yes | 0.32 | list | 0.27 | 0.82 | 0.889 |
| 10 | 1 | yes | 0.77 | list | 0.28 | 0.33 | 0.873 |
| 11 | 1 | yes | 0.26 | list | 0.13 | 0.32 | 0.929 |
| 12 | 1 | yes | 0.48 | list | 0.062 | 0.32 | 0.853 |
| 13 | 1 | yes | 0.08 | list | 0.21 | 0.3 | 0.901 |
| 14 | 1 | yes | 0.43 | list | 0.21 | 0.095 | 0.929 |
| 15 | 1 | yes | 0.11 | list | 0.099 | 0.083 | 0.897 |

## Final check on 50 new questions, each asked twice

Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {'k': 1, 'details': 1, 'temp': 0.26, 'style': 0, 'te': 0.13, 'tg': 0.32}.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 1/4 / 1/4 | 1/4 / 4/4 |
| conflict | 7/8 / 7/8 | 6/8 / 7/8 |
| no_false_alarm | 7/7 / 7/7 | 7/7 / 7/7 |
| mid_follows | 3/7 / 3/7 | 7/7 / 6/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 8/8 / 8/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.839 / 0.839 | 0.889 / 0.970 |
| same numbers both times | 32/50 | 37/50 |
