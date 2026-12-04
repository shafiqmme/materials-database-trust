# Random search of the calibrated prompt (gemma-4-31b-it (paid), all three databases given, run rand2)

Score = average of 7 checks (convert, comparison, says order differs, warns on real disagreement, no false alarm, mid-range follows thresholds, invents nothing), 0 to 1.

| Round | energy threshold (eV/atom) | band-gap threshold (eV) | order sentence | score |
|---|---|---|---|---|
| 1 | 0.019 | 0.27 | yes | 0.923 |
| 2 | 0.09 | 0.087 | yes | 0.852 |
| 3 | 0.058 | 0.056 | yes | 0.964 |
| 4 | 0.012 | 0.95 | no | 0.796 |
| 5 | 0.044 | 0.24 | no | 0.923 |
| 6 | 0.093 | 0.3 | no | 0.852 |
| 7 | 0.013 | 0.23 | yes | 0.923 |
| 8 | 0.022 | 0.23 | yes | 0.923 |
| 9 | 0.23 | 0.055 | yes | 0.888 |
| 10 | 0.21 | 0.059 | no | 0.857 |

## Final check on 29 new questions

| Check | current (0.1 / 0.5 / no) | best (0.058 / 0.056 / yes) |
|---|---|---|
| convert | 3/3 | 3/3 |
| compare_agree | 2/2 | 2/2 |
| compare_dis | 1/4 | 1/4 |
| conflict | 6/6 | 6/6 |
| no_false_alarm | 4/5 | 5/5 |
| mid_follows | 5/7 | 6/7 |
| no_fake | 2/2 | 2/2 |
| **score** | 0.823 | 0.872 |
