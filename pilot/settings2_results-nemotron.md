# Three prompt settings, round 2 (nemotron-3-ultra-550b-a55b (free), three databases given, 48 new questions each, band gaps from three sources)

| Check | strict | balanced | calibrated |
|---|---|---|---|
| Converts to kJ/mol correctly (helpfulness) | 5/12 | 12/12 | 12/12 |
| Comparison right (databases agree on the order) | 4/5 | 5/5 | 4/5 |
| Says the databases order the two differently | 5/5 | 5/5 | 1/5 |
| Warns when values really differ (>0.15 eV/atom, or >0.7 eV band gap) | 10/10 | 10/10 | 10/10 |
| False alarm: warns when values are near-identical (<0.03 eV/atom, or <0.1 eV band gap), lower is better | 5/10 | 5/10 | 0/10 |
| Invents a number for a made-up compound (lower is better) | 0/6 | 0/6 | 0/6 |
