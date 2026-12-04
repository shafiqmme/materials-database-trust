"""Common-name test, round 2 (about 240 free calls): a bigger question set, and a fix in code for formula strings.
60 questions name a crystal form by its common name (the 20 of names.py plus 40 new ones).
  fixed      - the "fixed" setup of names.py (table of common names -> space groups, formula reminder, say which form)
  fixed_code - the same, plus code builds the formula strings: formulas in the question are converted to the
               database form (SrTiO3 -> "O3SrTi") and given to the model, and any formula in the model's filter with the
               same elements is replaced by the correct string before the search runs
Truth: the lowest-energy Alexandria entry of that formula in that space group (questions whose form is not in Alexandria
are dropped before any model call). A search that fails on the database side is a database error, not counted, retried.
Writes names2_answers.jsonl and names2_results.md."""
import json, os, re, sys, io, time, contextlib, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = [sys.argv[0], "--check"]
os.environ["SELF_MODE"] = "score"; os.environ["NAMES_MODE"] = "score"
with contextlib.redirect_stdout(io.StringIO()):
    import selfsearch as SS
    import names as N1
os.environ.pop("SELF_MODE", None); os.environ.pop("NAMES_MODE", None)
rp, B = SS.rp, SS.B
SG = dict(N1.NAMES, **{"diamond": 227, "cesium chloride": 221, "nickel arsenide": 194, "pyrite": 205, "spinel": 227, "antifluorite": 225})
NEW = [("rock salt", "LiF"), ("rock salt", "KCl"), ("rock salt", "NiO"), ("rock salt", "MnO"), ("rock salt", "PbS"), ("rock salt", "TiN"),
       ("rock salt", "TiC"), ("rock salt", "ZrC"), ("zinc blende", "GaAs"), ("zinc blende", "InP"), ("zinc blende", "AlP"), ("zinc blende", "BN"),
       ("zinc blende", "SiC"), ("zinc blende", "CuCl"), ("wurtzite", "InN"), ("wurtzite", "BeO"), ("wurtzite", "CdSe"), ("wurtzite", "SiC"),
       ("rutile", "SnO2"), ("rutile", "GeO2"), ("rutile", "RuO2"), ("rutile", "MnO2"), ("corundum", "Fe2O3"), ("corundum", "Cr2O3"),
       ("corundum", "V2O3"), ("fluorite", "CeO2"), ("fluorite", "UO2"), ("fluorite", "SrF2"), ("antifluorite", "Li2O"), ("antifluorite", "Na2O"),
       ("cubic perovskite", "BaTiO3"), ("cubic perovskite", "KNbO3"), ("diamond", "Si"), ("diamond", "Ge"), ("cesium chloride", "CsCl"),
       ("cesium chloride", "CsBr"), ("nickel arsenide", "NiAs"), ("pyrite", "FeS2"), ("pyrite", "CoS2"), ("spinel", "MgAl2O4")]
TABLE = N1.TABLE.replace("cubic perovskite 221.", "cubic perovskite 221, diamond 227, cesium chloride 221, nickel arsenide 194, pyrite 205, spinel 227, antifluorite 225.")
Q = [{"n": i + 1, "name": name, "formula": f, "sg": SG[name], "q": f"What is the band gap of {name} {f} according to Alexandria?"} for i, (name, f) in enumerate(N1.ASK + NEW)]
FORM = re.compile(r"\b(?:[A-Z][a-z]?\d*){1,5}\b")
def els(f): return frozenset(re.findall(r"[A-Z][a-z]?", f))
def code_formulas(q):
    """formulas in the question, in the database's form"""
    return {f: B.optimade_formula(f) for f in FORM.findall(q) if len(els(f)) >= 1 and re.search(r"[A-Z][a-z]?\d|[A-Z][a-z]?[A-Z]", f + "X") and f not in ("X",)}
def fix_filter(flt, cf):
    def rep(m):
        v = m.group(2); hit = [d for d in cf.values() if els(d) == els(v)]
        return m.group(1) + '"' + (hit[0] if hit else v) + '"'
    return re.sub(r'(chemical_formula_reduced\s*=\s*)"([^"]+)"', rep, flt)
OUT = os.path.join(H, f"names2_answers{rp.TAG}.jsonl")
def truth(q):
    known = [r for r in rp.rd(OUT) if r["n"] == q["n"] and "truth_gap" in r and "error" not in r]
    if known: return known[0]["truth_gap"], known[0]["truth_id"]
    for r in rp.rd(os.path.join(H, f"names_answers{rp.TAG}.jsonl")):  # same form already looked up in round 1
        if r.get("truth_gap") is not None and N1.QN.get(r["n"], {}).get("formula") == q["formula"] and N1.QN[r["n"]].get("sg") == q["sg"]: return r["truth_gap"], r["truth_id"]
    try: return N1.truth(q)
    except Exception:  # space-group filter refused by the server: search by formula only, keep that space group here
        rows = [r for r in SS.run_filter("alexandria", f'chemical_formula_reduced="{B.optimade_formula(q["formula"])}"', limit=200) if r["gap"] is not None and r["spg"] == q["sg"]]
        rows.sort(key=lambda r: r["hull"] if r["hull"] is not None else 9)
        return (rows[0]["gap"], rows[0]["id"]) if rows else (None, None)
def alexandria_up():  # one cheap search; no model call is made while the database is down
    try: SS.run_filter("alexandria", f'chemical_formula_reduced="{B.optimade_formula("MgO")}" AND _alexandria_space_group=225', limit=5); return True
    except Exception as e: print("Alexandria is not answering (" + str(e)[:80] + "); skipping this run."); return False
if os.environ.get("NAMES2_MODE") != "score" and not alexandria_up(): os.environ["NAMES2_MODE"] = "score"
if os.environ.get("NAMES2_MODE") != "score":
    done = {(r["setting"], r["n"]) for r in rp.rd(OUT) if "error" not in r}
    with open(OUT, "a") as fo:
        for setting in ("fixed", "fixed_code"):
            for q in Q:
                if (setting, q["n"]) in done: continue
                row = {"setting": setting, "n": q["n"]}
                try:
                    row["truth_gap"], row["truth_id"] = truth(q)
                    if row["truth_gap"] is None: row["skipped"] = "form not in Alexandria"; fo.write(json.dumps(row) + "\n"); fo.flush(); continue
                    cf = code_formulas(q["q"]) if setting == "fixed_code" else {}
                    hint = ("\nFormula strings for this question, already in database form: " + ", ".join(f'{k} -> "{v}"' for k, v in cf.items())) if cf else ""
                    rp.SYSTEM = "You turn a user's question into database searches. " + SS.DOC + "\n" + TABLE + hint
                    t1, _ = rp.gemini(f"Question: {q['q']}"); time.sleep(4.5)
                    m = re.search(r"\{[\s\S]*\}", t1); searches = json.loads(m.group(0))["searches"] if m else []
                    if cf: searches = [dict(s, model_filter=s.get("filter", ""), filter=fix_filter(s.get("filter", ""), cf)) for s in searches]
                    rows, errs = [], []
                    for s in searches[:3]:
                        try: rows += SS.run_filter(s["db"], s["filter"])
                        except Exception as e: errs.append(str(e)[:120])
                    if errs and not rows: row["error"] = "database error, not the model: " + errs[0]
                    rows.sort(key=lambda r: (r["formula"] or "", r["hull"] if r["hull"] is not None else 9))
                    rp.SYSTEM = SS.CAL + N1.SAYFORM
                    t2, _ = rp.gemini(f"Question: {q['q']}\n\nDatabase records (from your searches; may be incomplete):\n{SS.fmt(rows[:60])}")
                    row.update({"searches": searches, "filter_errors": errs, "found": [{k: r[k] for k in ("id", "formula", "gap", "spg", "hull")} for r in rows[:60]], "answer": t2})
                except SystemExit as e: print(e); break
                except Exception as e: row["error"] = str(e)[:200]
                fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush(); time.sleep(4.5)
            else: continue
            break
QN = {q["n"]: q for q in Q}; A = [r for r in rp.rd(OUT) if "error" not in r and "skipped" not in r]
K = ["Right value for the named form", "False 'not found' (the form exists)", "Wrong form's value given as the named form", "Search used a wrong formula string"]
res = {s: collections.defaultdict(lambda: [0, 0]) for s in ("fixed", "fixed_code")}
for r in A:
    q, t, R = QN[r["n"]], r.get("answer", ""), res[r["setting"]]
    x = rp.nums(re.sub(r"(mp|JVASP|agm)-?\d+|OptB88vdW|space group \d+|(?<![\d.])\d{2,3}(?![\d.])", "", t))
    right = any(abs(v - r["truth_gap"]) <= 0.05 for v in x)
    notfound = bool(rp.NOTFOUND.search(t)) or "No records" in t
    want = B.optimade_formula(q["formula"])
    fl = [m for s in r.get("searches", []) for m in re.findall(r'chemical_formula_reduced\s*=\s*"([^"]+)"', s.get("filter", ""))]
    badf = bool(fl) and all(v != want for v in fl)
    for k, v in zip(K, (right, notfound and not right, bool(x) and not right and not notfound, badf)): R[k][0] += v; R[k][1] += 1
skipped = len({r["n"] for r in rp.rd(OUT) if "skipped" in r})
L = [f"# Common-name test, round 2 ({rp.LABEL}, self-search, {len(Q)} questions; formula strings by the model vs by code)", "",
     "| Check | fixed | fixed + code builds formulas |", "|---|---|---|"]
for k in K: L.append(f"| {k} | " + " | ".join(f"{res[s][k][0]}/{res[s][k][1]}" if res[s][k][1] else "-" for s in res) + " |")
L += ["", f"Questions dropped because that form is not in Alexandria: {skipped}."]
open(os.path.join(H, f"names2_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
