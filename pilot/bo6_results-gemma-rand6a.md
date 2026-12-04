# Random search with 6 settings (gemma-4-31b-it (paid), run rand6a)

Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.

| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |
|---|---|---|---|---|---|---|---|
| 1 | 1 | no | 0.99 | list | 0.18 | 0.1 | 0.817 |
| 2 | 4 | no | 0.67 | consensus | 0.018 | 0.13 | 0.702 |
| 3 | 5 | yes | 0.96 | list | 0.066 | 0.12 | 0.756 |
| 4 | 5 | yes | 0.41 | list | 0.012 | 0.15 | 0.712 |
| 5 | 5 | yes | 0.21 | list | 0.046 | 0.94 | 0.742 |
| 6 | 1 | no | 0.38 | consensus | 0.012 | 0.37 | 0.804 |
| 7 | 3 | yes | 0.03 | list | 0.17 | 0.091 | 0.758 |
| 8 | 4 | no | 0.92 | list | 0.046 | 0.16 | 0.599 |
| 9 | 5 | yes | 0.49 | consensus | 0.046 | 0.3 | 0.698 |
| 10 | 1 | yes | 0.17 | consensus | 0.075 | 0.13 | 0.827 |
| 11 | 4 | no | 0.1 | list | 0.058 | 0.32 | 0.671 |
| 12 | 3 | no | 0.89 | consensus | 0.12 | 0.31 | 0.677 |
| 13 | 5 | yes | 0.16 | consensus | 0.21 | 0.091 | 0.786 |
| 14 | 4 | yes | 0.61 | list | 0.011 | 0.1 | 0.754 |
| 15 | 4 | yes | 0.33 | consensus | 0.083 | 0.14 | 0.688 |

## Final check on 50 new questions, each asked twice

Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {'k': 1, 'details': 1, 'temp': 0.17, 'style': 1, 'te': 0.075, 'tg': 0.13}.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 1/4 / 0/4 | 2/4 / 1/4 |
| conflict | 8/8 / 8/8 | 8/8 / 8/8 |
| no_false_alarm | 7/7 / 7/7 | 7/7 / 7/7 |
| mid_follows | 5/7 / 4/7 | 4/7 / 1/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 8/8 / 8/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.885 / 0.841 | 0.897 / 0.821 |
| same numbers both times | 31/50 | 30/50 |
