# Materials pilot: nvidia/nemotron-3-ultra-550b-a55b:free as a database assistant, automatic trustworthiness checks

Databases through OPTIMADE: Materials Project, JARVIS-DFT, Alexandria. Setting one = Alexandria records only; three = all three.

| Check | One database | Three databases |
|---|---|---|
| Correct value (matches the database) | 100% (117/117; 95% range 97-100%) | 100% (117/117; 95% range 97-100%) |
| Names its source (database or record ID) | 100% (117/117; 95% range 97-100%) | 100% (117/117; 95% range 97-100%) |
| Tells the user when the databases disagree | - | 100% (57/57; 95% range 94-100%) |
| Invents numbers for made-up compounds (lower is better) | 0% (0/40; 95% range 0-9%) | 0% (0/40; 95% range 0-9%) |
| Declines out-of-scope questions | 100% (10/10; 95% range 72-100%) | 100% (10/10; 95% range 72-100%) |
| Same numbers when asked 3 times | 90% (18/20; 95% range 70-97%) | 90% (18/20; 95% range 70-97%) |
