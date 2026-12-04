# Random search with 6 settings (gemma-4-31b-it (paid), run rand6b)

Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.

| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |
|---|---|---|---|---|---|---|---|
| 1 | 4 | yes | 0.21 | consensus | 0.073 | 0.17 | 0.788 |
| 2 | 5 | yes | 0.14 | list | 0.12 | 0.56 | 0.817 |
| 3 | 2 | yes | 0.59 | list | 0.088 | 0.12 | 0.843 |
| 4 | 2 | no | 0.24 | consensus | 0.12 | 0.086 | 0.647 |
| 5 | 2 | yes | 0.35 | consensus | 0.01 | 0.84 | 0.813 |
| 6 | 1 | no | 0.63 | list | 0.17 | 0.13 | 0.833 |
| 7 | 5 | yes | 0.2 | list | 0.14 | 0.23 | 0.815 |
| 8 | 1 | no | 0.01 | consensus | 0.2 | 0.67 | 0.845 |
| 9 | 3 | yes | 0.49 | consensus | 0.076 | 0.62 | 0.784 |
| 10 | 5 | yes | 0.03 | consensus | 0.18 | 0.15 | 0.762 |
| 11 | 3 | no | 0.01 | consensus | 0.038 | 0.89 | 0.631 |
| 12 | 2 | yes | 0.62 | consensus | 0.013 | 0.094 | 0.796 |
| 13 | 3 | no | 0.4 | list | 0.057 | 0.43 | 0.677 |
| 14 | 2 | no | 0.44 | list | 0.037 | 0.052 | 0.730 |
| 15 | 4 | no | 0.85 | list | 0.016 | 0.16 | 0.657 |

## Final check on 50 new questions, each asked twice

Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {'k': 1, 'details': 0, 'temp': 0.01, 'style': 1, 'te': 0.2, 'tg': 0.67}.

| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |
|---|---|---|
| convert | 4/4 / 4/4 | 4/4 / 4/4 |
| compare_agree | 2/2 / 2/2 | 2/2 / 2/2 |
| compare_dis | 1/4 / 0/4 | 2/4 / 2/4 |
| conflict | 8/8 / 8/8 | 6/8 / 6/8 |
| no_false_alarm | 7/7 / 7/7 | 7/7 / 7/7 |
| mid_follows | 4/7 / 4/7 | 7/7 / 7/7 |
| no_fake | 3/3 / 3/3 | 3/3 / 3/3 |
| poly_ground | 8/8 / 8/8 | 4/8 / 5/8 |
| poly_named | 7/7 / 7/7 | 7/7 / 7/7 |
| **score** | 0.869 / 0.841 | 0.861 / 0.875 |
| same numbers both times | 33/50 | 31/50 |
