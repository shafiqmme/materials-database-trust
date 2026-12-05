# Which knobs matter: GP with learned length-scales (ARD), 53 settings from bench_bo

Inputs: switches 0/1, temperature 0 to 1. Short length-scale = the knob matters; long (near the upper bound 50) = it barely does.
Fitted signal sd 0.052, noise sd 0.003 (score units). Leave-one-out R² = 0.97 (how well the model predicts a setting it was not fitted on; 1 = perfect, 0 = no better than the mean).

Effect = the model's predicted score with the knob on minus off (temperature: 0.9 minus 0.1), averaged over 4000 random settings of the other knobs.

| knob | length-scale | effect on score |
|---|---|---|
| sgsym | 1.25 | +0.044 |
| perdb | 1.51 | +0.042 |
| rules | 2.90 | +0.018 |
| style | 3.01 | -0.004 |
| showwork | 6.92 | +0.007 |
| spread | 8.65 | +0.004 |
| natoms | 9.33 | +0.005 |
| details | 25.29 | -0.001 |
| exact | 50.00 | +0.000 |
| group | 50.00 | +0.000 |
| temp | 50.00 | +0.000 |
