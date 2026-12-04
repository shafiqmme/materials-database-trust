# Random search with 6 settings (gemma-4-31b-it (paid), run rand6c)

Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.

| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |
|---|---|---|---|---|---|---|---|
| 1 | 4 | yes | 1.0 | consensus | 0.042 | 0.054 | 0.653 |
| 2 | 4 | no | 0.54 | list | 0.039 | 0.36 | 0.643 |
| 3 | 3 | no | 0.75 | consensus | 0.039 | 0.37 | 0.599 |
| 4 | 2 | yes | 0.78 | consensus | 0.17 | 0.078 | 0.815 |
| 5 | 3 | no | 0.43 | consensus | 0.11 | 0.69 | 0.663 |
| 6 | 4 | yes | 0.71 | list | 0.016 | 0.19 | 0.728 |
| 7 | 2 | no | 0.33 | list | 0.018 | 0.61 | 0.778 |
| 8 | 4 | yes | 0.29 | list | 0.14 | 0.18 | 0.804 |
| 9 | 3 | no | 0.41 | list | 0.094 | 0.37 | 0.647 |
| 10 | 5 | no | 0.07 | consensus | 0.012 | 0.085 | 0.611 |
| 11 | 4 | no | 0.76 | consensus | 0.2 | 0.17 | 0.692 |
| 12 | 1 | no | 0.73 | list | 0.04 | 0.058 | 0.829 |
| 13 | 1 | no | 0.29 | consensus | 0.013 | 0.084 | 0.819 |
| 14 | 3 | yes | 0.28 | consensus | 0.021 | 0.064 | 0.710 |
| 15 | 2 | no | 0.23 | consensus | 0.14 | 0.21 | 0.748 |

## Final check on 50 new questions, each asked twice

Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {'k': 1, 'details': 0, 'temp': 0.73, 'style': 0, 'te': 0.04, 'tg': 0.058}.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 0/4 / 0/4 | 2/4 / 2/4 |
| conflict | 8/8 / 8/8 | 8/8 / 8/8 |
| no_false_alarm | 7/7 / 7/7 | 6/7 / 7/7 |
| mid_follows | 3/7 / 4/7 | 5/7 / 6/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 2/8 / 2/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.825 / 0.841 | 0.813 / 0.845 |
| same numbers both times | 32/50 | 31/50 |
