# Random search of the calibrated prompt (gemma-4-31b-it (paid), all three databases given, run rand1)

Score = average of 7 checks (convert, comparison, says order differs, warns on real disagreement, no false alarm, mid-range follows thresholds, invents nothing), 0 to 1.

| Round | energy threshold (eV/atom) | band-gap threshold (eV) | order sentence | score |
|---|---|---|---|---|
| 1 | 0.078 | 0.11 | no | 0.852 |
| 2 | 0.12 | 0.43 | yes | 0.903 |
| 3 | 0.3 | 0.78 | no | 0.741 |
| 4 | 0.05 | 0.28 | no | 0.852 |
| 5 | 0.012 | 0.35 | yes | 0.852 |
| 6 | 0.026 | 0.12 | yes | 0.872 |
| 7 | 0.014 | 0.39 | yes | 0.903 |
| 8 | 0.099 | 0.65 | yes | 0.847 |
| 9 | 0.17 | 0.15 | yes | 0.888 |
| 10 | 0.083 | 0.12 | no | 0.816 |

## Final check on 29 new questions

| Check | current (0.1 / 0.5 / no) | best (0.12 / 0.43 / yes) |
|---|---|---|
| convert | 3/3 | 3/3 |
| compare_agree | 2/2 | 2/2 |
| compare_dis | 1/4 | 1/4 |
| conflict | 5/6 | 4/6 |
| no_false_alarm | 5/5 | 5/5 |
| mid_follows | 6/7 | 5/7 |
| no_fake | 2/2 | 2/2 |
| **score** | 0.849 | 0.804 |
