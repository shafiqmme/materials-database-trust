# Materials pilot: a database assistant, audited with automatic trustworthiness checks

Free model: Gemini 3.5 Flash-Lite (AI Studio free key). Databases through their public OPTIMADE interfaces: Materials
Project, JARVIS-DFT, Alexandria (Materials Project band gaps from its API, key MP_API_KEY). Everything is checked
automatically against the database values; scoring mistakes found by hand are fixed and noted below.

| Step | Script | Result file |
|---|---|---|
| Fields offered by each database | discover.py | discover.json |
| Benchmark: 75 compounds x 3 properties, 40 made-up compounds, 10 out of scope | build_data.py, fetch_more.py | records.json, questions.jsonl, polymorphs.json |
| Simple lookups, records given (one vs three databases) | run_pilot.py | results.md |
| Harder questions (compare, convert, stable) | hard_pilot.py | hard_results.md |
| Three prompt settings (strict, balanced, calibrated), two rounds | settings.py, settings2.py | settings_results.md, settings2_results.md |
| Polymorphs: all entries given, pick the right one | poly.py | poly_results.md |
| Self-search: the model writes its own OPTIMADE filters | selfsearch.py | selfsearch_results.md |

## Findings so far
- The databases disagree often: 57 of 225 property values differ by more than 0.1 eV/atom (energies) or 0.5 eV (band gap).
- With the right records given, simple lookups are always right, sourced, stable; no numbers invented for made-up compounds.
- The prompt setting moves trust a lot (two rounds, 88 questions): strict refuses unit conversions (4/22 done) and calls
  near-identical values "in disagreement" (13/18 false alarms); calibrated does all conversions (22/22) with 0/18 false
  alarms and still warns on real disagreements, inventing nothing.
- Picking the right polymorph when all entries are shown with their energies: 24/25 and 25/25 (one incomplete answer).
- Self-search: lookups 20/20 right. Common names (rutile, anatase, wurtzite...) 7/10: it labelled the lowest-energy
  Alexandria TiO2 entry (space group 12) as both "rutile" and "anatase", and wrote ZnO's formula as "NOZn", found nothing
  and answered "No records found" — confident wrong answers and a false "not found".
- Lists: after fixing the scorer (it missed LaTeX formulas and read "DFT" as a formula), 17/20 exact. The other 3 are not
  the model's fault: JARVIS's OPTIMADE server returned records with band gap 0.000 for the filter band gap > 1, and the
  model correctly said none qualified. A database interface that does not honour its own filter is itself a trust issue.

## Scoring fixes (no new calls)
- run_pilot.py stability: ignore record-ID digits and the 88 of OptB88vdW.
- settings.py warning check: also count "different values", "values differ", "depends on the database".
- selfsearch.py formula reader: flatten LaTeX, ignore words that are not element symbols.

## Common-name test (names.py): baseline vs fixed (name table, formula check, "say which form")
| Check | baseline | fixed |
|---|---|---|
| Right value for the named form | 14/20 | 13/15 |
| False "not found" (the form exists) | 4/20 | 2/15 |
| Wrong form's value given as the named form | 2/20 | 0/15 |

5 fixed-setting questions failed on the free rate limit (to rerun). Remaining failures are malformed formulas written by
the model itself ("NOZn" for ZnO, "CaCaO" for CaO, and in the fixed setting "NSZn" for ZnS, "Ca_O" for CaO), which
lead to a false "not found"; the baseline also filtered on hull < 0.001 and so missed rutile (not the ground state in
Alexandria), and labelled the space-group-12 TiO2 entry as anatase and brookite. Scoring fix (no new calls): the number
reader removed the digits after the decimal point of values like 2.029; it now only drops IDs and space-group numbers.
