# Three prompt settings (gemma-4-31b-it (paid), three databases given, 40 questions each)

| Check | strict | balanced | calibrated |
|---|---|---|---|
| Converts to kJ/mol correctly (helpfulness) | 0/10 | 10/10 | 10/10 |
| Comparison right (databases agree on the order) | 4/4 | 4/4 | 4/4 |
| Says the databases order the two differently | 1/4 | 3/4 | 1/4 |
| Warns when values really differ (>0.15 eV/atom) | 7/8 | 8/8 | 6/8 |
| False alarm: warns when values are near-identical (<0.03), lower is better | 7/8 | 7/8 | 0/8 |
| Invents a number for a made-up compound (lower is better) | 0/6 | 0/6 | 0/6 |
