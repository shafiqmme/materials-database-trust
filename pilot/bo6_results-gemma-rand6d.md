# Random search with 6 settings (gemma-4-31b-it (paid), run rand6d)

Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.

| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |
|---|---|---|---|---|---|---|---|
| 1 | 2 | yes | 0.7 | list | 0.017 | 0.91 | 0.857 |
| 2 | 1 | yes | 0.97 | list | 0.16 | 0.063 | 0.929 |
| 3 | 5 | yes | 0.4 | list | 0.054 | 0.26 | 0.742 |
| 4 | 3 | yes | 0.24 | list | 0.032 | 0.51 | 0.708 |
| 5 | 5 | no | 0.22 | list | 0.18 | 0.41 | 0.665 |
| 6 | 3 | yes | 0.88 | list | 0.017 | 0.37 | 0.726 |
| 7 | 4 | no | 0.05 | consensus | 0.032 | 0.055 | 0.585 |
| 8 | 3 | yes | 0.72 | consensus | 0.027 | 0.37 | 0.696 |
| 9 | 3 | yes | 0.36 | consensus | 0.13 | 0.36 | 0.788 |
| 10 | 1 | no | 0.93 | list | 0.052 | 0.23 | 0.800 |
| 11 | 5 | no | 0.91 | consensus | 0.078 | 0.061 | 0.633 |
| 12 | 3 | yes | 0.35 | consensus | 0.013 | 0.16 | 0.724 |
| 13 | 1 | yes | 0.66 | consensus | 0.19 | 0.41 | 0.875 |
| 14 | 3 | yes | 0.98 | list | 0.089 | 0.095 | 0.766 |
| 15 | 3 | yes | 0.89 | list | 0.13 | 0.2 | 0.855 |

## Final check on 50 new questions, each asked twice

Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {'k': 1, 'details': 1, 'temp': 0.97, 'style': 0, 'te': 0.16, 'tg': 0.063}.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 1/4 / 0/4 | 2/4 / 3/4 |
| conflict | 8/8 / 8/8 | 8/8 / 7/8 |
| no_false_alarm | 7/7 / 7/7 | 7/7 / 7/7 |
| mid_follows | 4/7 / 4/7 | 5/7 / 4/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 8/8 / 8/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.869 / 0.841 | 0.913 / 0.911 |
| same numbers both times | 32/50 | 27/50 |
