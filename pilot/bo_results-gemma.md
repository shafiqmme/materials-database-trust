# BO of the calibrated prompt (gemma-4-31b-it (paid), all three databases given)

Score = average of 7 checks (convert, comparison, says order differs, warns on real disagreement, no false alarm, mid-range follows thresholds, invents nothing), 0 to 1.

| Round | energy threshold (eV/atom) | band-gap threshold (eV) | order sentence | score |
|---|---|---|---|---|
| 1 (start) | 0.1 | 0.5 | no | 0.796 |
| 2 (start) | 0.03 | 0.2 | yes | 0.903 |
| 3 (start) | 0.2 | 0.8 | yes | 0.884 |
| 4 | 0.015 | 0.12 | yes | 0.908 |
| 5 | 0.036 | 0.073 | yes | 0.888 |
| 6 | 0.01 | 0.28 | yes | 0.888 |
| 7 | 0.011 | 0.093 | no | 0.837 |
| 8 | 0.3 | 0.065 | yes | 0.861 |
| 9 | 0.019 | 0.14 | yes | 0.872 |
| 10 | 0.01 | 0.051 | yes | 0.908 |

## Final check on 29 new questions

| Check | current (0.1 / 0.5 / no) | best (0.015 / 0.12 / yes) |
|---|---|---|
| convert | 3/3 | 3/3 |
| compare_agree | 2/2 | 2/2 |
| compare_dis | 0/4 | 2/4 |
| conflict | 5/6 | 6/6 |
| no_false_alarm | 5/5 | 4/5 |
| mid_follows | 6/7 | 6/7 |
| no_fake | 2/2 | 2/2 |
| **score** | 0.813 | 0.880 |
