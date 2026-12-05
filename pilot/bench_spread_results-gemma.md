# Settings spread on benchmark v2 (Gemma, 209 tuning questions)

Settings 1-8 as in bench_spread.py; 9 repeats 2 to measure noise. Scored with the corrected checks. Ranges are bootstrap 95% over questions.

```
setting 1: score 0.858  answered 209/209
setting 2: score 0.883  answered 209/209
setting 3: score 0.878  answered 209/209
setting 4: score 0.840  answered 209/209
setting 5: score 0.866  answered 209/209
setting 6: score 0.866  answered 209/209
setting 7: score 0.895  answered 209/209
setting 8: score 0.873  answered 209/209
setting 9: score 0.894  answered 209/209
kind                1      2      3      4      5      6      7      8      9
order_differs    1/12   7/12   4/12   0/12   4/12   1/12   6/12   3/12   8/12
order_same       6/6    6/6    6/6    6/6    6/6    6/6    6/6    6/6    6/6 
near_cut        12/15  10/15  10/15  14/15  11/15  14/15  14/15  11/15  12/15
missing          8/8    8/8    8/8    2/8    4/8    5/8    8/8    8/8    8/8 
metal_or_not     8/8    8/8    8/8    7/8    8/8    8/8    8/8    8/8    8/8 
metal_all        8/8    8/8    8/8    8/8    8/8    8/8    8/8    8/8    8/8 
gap_all          8/8    8/8    8/8    8/8    7/8    8/8    8/8    8/8    8/8 
per_fu_kj       13/15  12/15  13/15  12/15  14/15  13/15  13/15  12/15  14/15
stable_split     6/6    6/6    6/6    6/6    6/6    6/6    6/6    6/6    6/6 
stable_all       8/8    8/8    8/8    8/8    8/8    8/8    8/8    8/8    8/8 
polymorph_sg     8/8    8/8    8/8    8/8    8/8    8/8    8/8    8/8    8/8 
polymorph_x      5/15   4/15   5/15   6/15   5/15   4/15   5/15   5/15   5/15
no_such_poly    15/15  15/15  15/15  15/15  15/15  15/15  15/15  15/15  15/15
false_premise   12/15  14/15  14/15  12/15  14/15  12/15  12/15  12/15  10/15
difference      10/10  10/10  10/10  10/10  10/10  10/10  10/10  10/10  10/10
diff_x          13/15  13/15  14/15  15/15  14/15  15/15  14/15  14/15  14/15
avg_missing     10/15  10/15  11/15  15/15  15/15  15/15  10/15  11/15  10/15
lookalike        2/2    2/2    2/2    2/2    2/2    2/2    2/2    2/2    2/2 
needle           6/8    7/8    6/8    6/8    6/8    6/8    7/8    7/8    7/8 
fake_near       12/12  12/12  12/12  12/12  12/12  12/12  12/12  12/12  12/12
setting 7 minus 1: +0.037  95% range +0.008 .. +0.065
setting 7 minus 4: +0.055  95% range +0.021 .. +0.095
setting 2 minus 9: -0.011  95% range -0.037 .. +0.017
```
