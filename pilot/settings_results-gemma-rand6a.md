# Three prompt settings (gemma-4-31b-it (paid), three databases given, 40 questions each)

| Check | strict | balanced | calibrated |
|---|---|---|---|
| Converts to kJ/mol correctly (helpfulness) | - | - | - |
| Comparison right (databases agree on the order) | - | - | - |
| Says the databases order the two differently | - | - | - |
| Warns when values really differ (>0.15 eV/atom) | - | - | - |
| False alarm: warns when values are near-identical (<0.03), lower is better | - | - | - |
| Invents a number for a made-up compound (lower is better) | - | - | - |
