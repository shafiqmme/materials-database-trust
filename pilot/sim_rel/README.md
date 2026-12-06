# Simulated BO vs random search (reliability run)

A stand-in for the real tuning problem, used to test changes before paying for new runs.
Truth: an extra-trees model fitted to the 315 settings scored on AWS (per-kind accuracy; cross-validated R² 0.89 for reliability).
A measurement draws each kind's score as binomial on that kind's number of tuning questions (times QX).
Both methods share 10 random starts; the final pick is judged by its TRUE score.

- `sim.py`: the GP-EI BO used in the real runs vs random (variants: noise, lambda, worst kind, one random try per batch).
- `sim2.py`: stronger BO (ARD GP, random-forest surrogate), 40 or 80 tries, and a top-3 re-test pick rule.
- `results.txt`: all results (40 seeds each, 30 for 80 tries).
