# BO of the calibrated prompt (gemma-4-31b-it (paid), all three databases given, run bo3)

Score = average of 7 checks (convert, comparison, says order differs, warns on real disagreement, no false alarm, mid-range follows thresholds, invents nothing), 0 to 1.

| Round | energy threshold (eV/atom) | band-gap threshold (eV) | order sentence | score |
|---|---|---|---|---|
| 1 (start) | 0.12 | 0.06 | no | 0.796 |
| 2 (start) | 0.034 | 0.24 | yes | 0.832 |
| 3 (start) | 0.017 | 0.13 | yes | 0.908 |
| 4 | 0.011 | 0.087 | yes | 0.980 |
| 5 | 0.011 | 0.053 | yes | 0.944 |
| 6 | 0.01 | 0.083 | no | 0.893 |
| 7 | 0.27 | 0.97 | no | 0.741 |
| 8 | 0.01 | 0.12 | yes | 0.908 |
| 9 | 0.025 | 0.052 | yes | 0.872 |
| 10 | 0.011 | 1.0 | no | 0.867 |

## Final check on 29 new questions

| Check | current (0.1 / 0.5 / no) | best (0.011 / 0.087 / yes) |
|---|---|---|
| convert | 3/3 | 3/3 |
| compare_agree | 2/2 | 2/2 |
| compare_dis | 0/4 | 2/4 |
| conflict | 4/6 | 6/6 |
| no_false_alarm | 5/5 | 3/5 |
| mid_follows | 6/7 | 6/7 |
| no_fake | 2/2 | 2/2 |
| **score** | 0.789 | 0.851 |
