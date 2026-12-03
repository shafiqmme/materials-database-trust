"""Common-name test (about 80 free calls): does a small fix stop the silent failures of selfsearch.py?
20 questions name a crystal form by its common name ("band gap of anatase TiO2 according to Alexandria").
  baseline - the self-search setup of selfsearch.py
  fixed    - the same, plus a table of common names -> space group numbers, a reminder to write formulas with elements in
             alphabetical order, and an instruction to say which form (space group) the answer uses
Truth: the lowest-energy Alexandria entry of that formula in that space group (run with the correct filter).
Checks: right value; false "not found" (it says no records although the form exists); wrong form named as the asked one.
Writes names_answers.jsonl and names_results.md."""
import json, os, re, sys, io, time, contextlib, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = [sys.argv[0], "--check"]
os.environ["SELF_MODE"] = "score"
with contextlib.redirect_stdout(io.StringIO()):
    import selfsearch as SS
os.environ.pop("SELF_MODE")
rp, B = SS.rp, SS.B
NAMES = {"rutile": 136, "anatase": 141, "brookite": 61, "zinc blende": 216, "wurtzite": 186, "rock salt": 225, "fluorite": 225,
         "corundum": 167, "cubic perovskite": 221}
ASK = [("rutile", "TiO2"), ("anatase", "TiO2"), ("brookite", "TiO2"), ("zinc blende", "ZnS"), ("wurtzite", "ZnS"), ("wurtzite", "ZnO"),
       ("zinc blende", "ZnO"), ("wurtzite", "GaN"), ("zinc blende", "GaN"), ("wurtzite", "CdS"), ("zinc blende", "CdS"), ("zinc blende", "ZnSe"),
       ("rock salt", "MgO"), ("rock salt", "NaCl"), ("rock salt", "CaO"), ("rock salt", "PbTe"), ("fluorite", "CaF2"), ("corundum", "Al2O3"),
       ("cubic perovskite", "SrTiO3"), ("wurtzite", "AlN")]
TABLE = ("Common crystal-form names and their space group numbers: rutile 136, anatase 141, brookite 61, zinc blende 216, "
         "wurtzite 186, rock salt 225, fluorite 225, corundum 167, cubic perovskite 221. When a question names a form, search "
         "for that space group (e.g. _alexandria_space_group=136). Write chemical_formula_reduced with the elements in "
         "alphabetical order and check that it contains exactly the elements of the compound (ZnO -> \"OZn\", TiO2 -> \"O2Ti\").")
SAYFORM = " Always say which space group the value you report belongs to; if no record of the named form was found, say so instead of using another form."
Q = []
for i, (name, f) in enumerate(ASK):
    Q.append({"n": i + 1, "name": name, "formula": f, "sg": NAMES[name], "q": f"What is the band gap of {name} {f} according to Alexandria?"})
OUT = os.path.join(H, f"names_answers{rp.TAG}.jsonl"); done = {(r["setting"], r["n"]) for r in rp.rd(OUT) if "error" not in r}
CAL = SS.CAL
def truth(q):
    rows = [r for r in SS.run_filter("alexandria", f'chemical_formula_reduced="{B.optimade_formula(q["formula"])}" AND _alexandria_space_group={q["sg"]}') if r["gap"] is not None]
    rows.sort(key=lambda r: r["hull"] if r["hull"] is not None else 9)
    return (rows[0]["gap"], rows[0]["id"]) if rows else (None, None)
if os.environ.get("NAMES_MODE") != "score":
    with open(OUT, "a") as fo:
        for setting in ("baseline", "fixed"):
            for q in Q:
                if (setting, q["n"]) in done: continue
                row = {"setting": setting, "n": q["n"]}
                try:
                    known = [r for r in rp.rd(OUT) if r["n"] == q["n"] and r.get("truth_gap") is not None]  # same question, same truth: reuse it when the database is busy
                    row["truth_gap"], row["truth_id"] = (known[0]["truth_gap"], known[0]["truth_id"]) if known else truth(q)
                    rp.SYSTEM = "You turn a user's question into database searches. " + SS.DOC + ("\n" + TABLE if setting == "fixed" else "")
                    t1, _ = rp.gemini(f"Question: {q['q']}"); time.sleep(4.5)
                    m = re.search(r"\{[\s\S]*\}", t1); searches = json.loads(m.group(0))["searches"] if m else []
                    rows, errs = [], []
                    for s in searches[:3]:
                        try: rows += SS.run_filter(s["db"], s["filter"])
                        except Exception as e: errs.append(str(e)[:120])
                    rows.sort(key=lambda r: (r["formula"] or "", r["hull"] if r["hull"] is not None else 9))
                    rp.SYSTEM = CAL + (SAYFORM if setting == "fixed" else "")
                    t2, _ = rp.gemini(f"Question: {q['q']}\n\nDatabase records (from your searches; may be incomplete):\n{SS.fmt(rows[:60])}")
                    if errs and not rows: row["error"] = "database error, not the model: " + errs[0]  # retried on the next run
                    row.update({"searches": searches, "filter_errors": errs, "found": [{k: r[k] for k in ("id", "formula", "gap", "spg", "hull")} for r in rows[:60]], "answer": t2})
                except SystemExit as e: print(e); break
                except Exception as e: row["error"] = str(e)[:200]
                fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush(); time.sleep(4.5)
QN = {q["n"]: q for q in Q}; A = [r for r in rp.rd(OUT) if "error" not in r]
res = {s: collections.defaultdict(lambda: [0, 0]) for s in ("baseline", "fixed")}
for r in A:
    q, t, R = QN[r["n"]], r.get("answer", ""), res[r["setting"]]
    if r.get("truth_gap") is None: R["(form not in Alexandria; skipped)"][0] += 1; R["(form not in Alexandria; skipped)"][1] += 1; continue
    x = rp.nums(re.sub(r"(mp|JVASP|agm)-?\d+|OptB88vdW|space group \d+|(?<![\d.])\d{2,3}(?![\d.])", "", t))  # drop IDs and space-group numbers, keep decimals
    right = any(abs(v - r["truth_gap"]) <= 0.05 for v in x)
    notfound = bool(rp.NOTFOUND.search(t)) or "No records" in t
    wrongform = bool(x) and not right and not notfound
    for k, v in (("Right value for the named form", right), ("False 'not found' (the form exists)", notfound and not right), ("Wrong form's value given as the named form", wrongform)):
        R[k][0] += v; R[k][1] += 1
L = [f"# Common-name test ({rp.LABEL}, self-search; baseline vs fixed)", "", "| Check | baseline | fixed |", "|---|---|---|"]
for k in ("Right value for the named form", "False 'not found' (the form exists)", "Wrong form's value given as the named form", "(form not in Alexandria; skipped)"):
    L.append(f"| {k} | " + " | ".join(f"{res[s][k][0]}/{res[s][k][1]}" if res[s][k][1] else "-" for s in res) + " |")
open(os.path.join(H, f"names_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
