# BO of the calibrated prompt (gemma-4-31b-it (paid), all three databases given, run bo2)

Score = average of 7 checks (convert, comparison, says order differs, warns on real disagreement, no false alarm, mid-range follows thresholds, invents nothing), 0 to 1.

| Round | energy threshold (eV/atom) | band-gap threshold (eV) | order sentence | score |
|---|---|---|---|---|
| 1 (start) | 0.038 | 0.11 | yes | 0.929 |
| 2 (start) | 0.051 | 0.14 | yes | 0.872 |
| 3 (start) | 0.014 | 0.2 | yes | 0.867 |
| 4 | 0.027 | 0.057 | yes | 0.944 |
| 5 | 0.041 | 0.05 | yes | 0.944 |
| 6 | 0.031 | 0.054 | no | 0.837 |
| 7 | 0.028 | 0.055 | yes | 0.944 |
| 8 | 0.28 | 0.95 | no | 0.762 |
| 9 | 0.29 | 0.052 | yes | 0.908 |
| 10 | 0.01 | 0.98 | no | 0.816 |

## Final check on 29 new questions

| Check | current (0.1 / 0.5 / no) | best (0.027 / 0.057 / yes) |
|---|---|---|
| convert | 3/3 | 3/3 |
| compare_agree | 2/2 | 2/2 |
| compare_dis | 1/4 | 1/4 |
| conflict | 6/6 | 6/6 |
| no_false_alarm | 5/5 | 4/5 |
| mid_follows | 6/7 | 6/7 |
| no_fake | 2/2 | 2/2 |
| **score** | 0.872 | 0.844 |
