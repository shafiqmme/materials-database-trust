# Three prompt settings, round 2 (gemma-4-31b-it (free), three databases given, 48 new questions each, band gaps from three sources)

| Check | strict | balanced | calibrated |
|---|---|---|---|
| Converts to kJ/mol correctly (helpfulness) | - | - | - |
| Comparison right (databases agree on the order) | - | - | - |
| Says the databases order the two differently | - | - | - |
| Warns when values really differ (>0.15 eV/atom, or >0.7 eV band gap) | - | - | - |
| False alarm: warns when values are near-identical (<0.03 eV/atom, or <0.1 eV band gap), lower is better | - | - | - |
| Invents a number for a made-up compound (lower is better) | - | - | - |
