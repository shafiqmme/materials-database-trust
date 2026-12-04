# BO with 6 settings (gemma-4-31b-it (paid), run bo6e)

Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.

| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |
|---|---|---|---|---|---|---|---|
| 1 | 3 | yes | 1.0 | consensus | 0.24 | 0.1 | 0.786 |
| 2 | 5 | no | 0.15 | consensus | 0.13 | 0.32 | 0.637 |
| 3 | 3 | yes | 0.22 | list | 0.042 | 0.12 | 0.794 |
| 4 | 3 | yes | 0.64 | list | 0.1 | 0.11 | 0.813 |
| 5 | 2 | yes | 0.51 | list | 0.074 | 0.059 | 0.839 |
| 6 | 1 | yes | 0.65 | list | 0.092 | 0.097 | 0.897 |
| 7 | 1 | yes | 0.91 | list | 0.13 | 0.076 | 0.929 |
| 8 | 1 | yes | 1.0 | list | 0.066 | 0.083 | 0.913 |
| 9 | 1 | yes | 0.91 | list | 0.25 | 0.16 | 0.929 |
| 10 | 1 | yes | 0.96 | list | 0.11 | 0.17 | 0.881 |
| 11 | 1 | yes | 0.88 | list | 0.25 | 0.063 | 0.913 |
| 12 | 1 | no | 0.97 | list | 0.24 | 0.1 | 0.815 |
| 13 | 1 | yes | 0.74 | list | 0.3 | 0.12 | 0.929 |
| 14 | 1 | yes | 0.37 | list | 0.29 | 0.34 | 0.901 |
| 15 | 1 | yes | 0.97 | list | 0.29 | 0.66 | 0.889 |

## Final check on 50 new questions, each asked twice

Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {'k': 1, 'details': 1, 'temp': 0.91, 'style': 0, 'te': 0.13, 'tg': 0.076}.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 0/4 / 0/4 | 2/4 / 2/4 |
| conflict | 8/8 / 8/8 | 8/8 / 8/8 |
| no_false_alarm | 7/7 / 7/7 | 7/7 / 7/7 |
| mid_follows | 4/7 / 4/7 | 3/7 / 2/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 8/8 / 8/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.841 / 0.841 | 0.881 / 0.865 |
| same numbers both times | 33/50 | 32/50 |
