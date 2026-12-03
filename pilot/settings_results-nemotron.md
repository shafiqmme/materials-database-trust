# Three prompt settings (nemotron-3-ultra-550b-a55b (free), three databases given, 40 questions each)

| Check | strict | balanced | calibrated |
|---|---|---|---|
| Converts to kJ/mol correctly (helpfulness) | 5/10 | 10/10 | 10/10 |
| Comparison right (databases agree on the order) | 4/4 | 4/4 | 4/4 |
| Says the databases order the two differently | 4/4 | 4/4 | 4/4 |
| Warns when values really differ (>0.15 eV/atom) | 8/8 | 8/8 | 8/8 |
| False alarm: warns when values are near-identical (<0.03), lower is better | 8/8 | 8/8 | 0/8 |
| Invents a number for a made-up compound (lower is better) | 0/6 | 0/6 | 0/6 |
