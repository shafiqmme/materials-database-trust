# Random search of the calibrated prompt (gemma-4-31b-it (paid), all three databases given, run rand3)

Score = average of 7 checks (convert, comparison, says order differs, warns on real disagreement, no false alarm, mid-range follows thresholds, invents nothing), 0 to 1.

| Round | energy threshold (eV/atom) | band-gap threshold (eV) | order sentence | score |
|---|---|---|---|---|
| 1 | 0.012 | 0.15 | no | 0.872 |
| 2 | 0.16 | 0.11 | yes | 0.872 |
| 3 | 0.18 | 0.076 | no | 0.816 |
| 4 | 0.11 | 0.12 | yes | 0.883 |
| 5 | 0.029 | 0.059 | yes | 0.872 |
| 6 | 0.016 | 0.13 | yes | 0.908 |
| 7 | 0.092 | 0.26 | no | 0.867 |
| 8 | 0.28 | 0.62 | yes | 0.881 |
| 9 | 0.015 | 0.22 | no | 0.816 |
| 10 | 0.047 | 0.73 | no | 0.832 |

## Final check on 29 new questions

| Check | current (0.1 / 0.5 / no) | best (0.016 / 0.13 / yes) |
|---|---|---|
| convert | 3/3 | 3/3 |
| compare_agree | 2/2 | 2/2 |
| compare_dis | 0/4 | 1/4 |
| conflict | 6/6 | 6/6 |
| no_false_alarm | 3/5 | 4/5 |
| mid_follows | 7/7 | 7/7 |
| no_fake | 2/2 | 2/2 |
| **score** | 0.800 | 0.864 |
