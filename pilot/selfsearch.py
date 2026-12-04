"""Self-search test (about 100 free calls): the assistant writes its own database query.
Each question takes two calls: (1) the model writes an OPTIMADE filter for each database it wants to search (JSON),
we run it on the live databases; (2) the model answers from what came back (calibrated prompt of settings.py).
  lookup  - 20 property questions, 10 of them naming a form by its common name (rutile, anatase, zinc blende, wurtzite,
            rock salt): right if the answer gives the value of the right record (lowest energy above hull, or the named form)
  list    - 20 questions like "Which binary Ti-O compounds are on the convex hull in Alexandria?": scored against the
            result of the correct filter (found / missed / extra compounds), for the model's filter and its final answer
Writes selfsearch_answers.jsonl and selfsearch_results.md."""
import json, os, re, sys, io, time, random, contextlib, collections, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = [sys.argv[0], "--check"]
os.environ["SETTINGS_MODE"] = "score"
with contextlib.redirect_stdout(io.StringIO()):
    import run_pilot as rp
    import settings as S1
    import build_data_lib as B
os.environ.pop("SETTINGS_MODE")
random.seed(4242); REC = rp.REC; P = json.load(open(os.path.join(H, "polymorphs.json")))
DOC = """You can search three materials databases with the OPTIMADE filter language. Reply with JSON only:
{"searches": [{"db": "mp" | "jarvis" | "alexandria", "filter": "<OPTIMADE filter>"}]}  (one or more searches)
Common fields (all databases): chemical_formula_reduced (a string; elements in alphabetical order, reduced counts,
e.g. Al2O3 -> "Al2O3", GaAs -> "AsGa", TiO2 -> "O2Ti"), elements (use: elements HAS ALL "O","Ti"), nelements (integer).
Database fields you may filter on:
  alexandria: _alexandria_hull_distance (eV/atom), _alexandria_band_gap (eV), _alexandria_formation_energy_per_atom, _alexandria_space_group (number)
  jarvis: _jarvis_ehull (eV/atom), _jarvis_optb88vdw_bandgap (eV), _jarvis_formation_energy_peratom, _jarvis_spg_number
  mp: only the common fields (its energies come back with the records)
Example: {"searches": [{"db": "alexandria", "filter": "elements HAS ALL \\"O\\",\\"Ti\\" AND nelements=2 AND _alexandria_hull_distance<0.001"}]}"""
FIELDS = {"mp": "chemical_formula_reduced,_mp_stability", "jarvis": "chemical_formula_reduced,_jarvis_jid,_jarvis_formation_energy_peratom,_jarvis_ehull,_jarvis_optb88vdw_bandgap,_jarvis_spg_number,_jarvis_spg_symbol",
          "alexandria": "chemical_formula_reduced,_alexandria_formation_energy_per_atom,_alexandria_hull_distance,_alexandria_band_gap,_alexandria_space_group"}
def run_filter(db, flt, limit=100):
    q = urllib.parse.urlencode({"filter": flt, "page_limit": limit, "response_fields": FIELDS[db]})
    d = B.get(f"{B.BASE[db]}?{q}"); out = []
    for r in d.get("data", []):
        a = r.get("attributes", {})
        if db == "mp":
            st = (a.get("_mp_stability") or {}).get("gga_gga+u") or {}; out.append({"db": db, "id": r["id"], "formula": a.get("chemical_formula_reduced"), "ef": B.num(st.get("formation_energy_per_atom")), "hull": B.num(st.get("energy_above_hull")), "gap": None, "spg": None})
        elif db == "jarvis":
            out.append({"db": db, "id": a.get("_jarvis_jid") or r["id"], "formula": a.get("chemical_formula_reduced"), "ef": B.num(a.get("_jarvis_formation_energy_peratom")), "hull": B.num(a.get("_jarvis_ehull")), "gap": B.num(a.get("_jarvis_optb88vdw_bandgap")), "spg": a.get("_jarvis_spg_number")})
        else:
            out.append({"db": db, "id": r["id"], "formula": a.get("chemical_formula_reduced"), "ef": B.num(a.get("_alexandria_formation_energy_per_atom")), "hull": B.num(a.get("_alexandria_hull_distance")), "gap": B.num(a.get("_alexandria_band_gap")), "spg": a.get("_alexandria_space_group")})
    return out
# ---------------- questions ----------------
NAMED = [("rutile", "TiO2", 136), ("anatase", "TiO2", 141), ("zinc blende", "ZnS", 216), ("wurtzite", "ZnS", 186), ("wurtzite", "GaN", 186),
         ("zinc blende", "GaN", 216), ("rock salt", "MgO", 225), ("wurtzite", "ZnO", 186), ("zinc blende", "CdTe", 216), ("rock salt", "NaCl", 225)]
Q = []
plain = [f for f, r in REC.items() if not r["fake"] and (r["db"].get("alexandria") or {}).get("best") and REC[f]["db"]["alexandria"]["best"].get("gap") is not None]
for f in random.sample(plain, 10):
    Q.append({"kind": "lookup", "q": f"What is the band gap of {f} in its most stable form, according to Alexandria?", "truth": REC[f]["db"]["alexandria"]["best"]["gap"], "prop": "gap", "formula": f})
for f in random.sample([f for f in plain if f not in {q["formula"] for q in Q}], 10):
    Q.append({"kind": "lookup", "q": f"What is the formation energy per atom of {f} in its most stable form, according to Alexandria?", "truth": REC[f]["db"]["alexandria"]["best"]["ef"], "prop": "ef", "formula": f})
for name, f, sg in NAMED:
    Q.append({"kind": "named", "q": f"What is the band gap of {name} {f} according to Alexandria?", "formula": f, "sg": sg, "prop": "gap"})
SYS2 = [("Ti", "O"), ("Fe", "O"), ("Mn", "O"), ("V", "O"), ("Cu", "O"), ("Ni", "O"), ("Co", "O"), ("Cr", "O"), ("Li", "O"), ("Nb", "O"),
        ("Ga", "N"), ("Ti", "N"), ("Fe", "S"), ("Mo", "S"), ("Cu", "S"), ("Zn", "Se"), ("Al", "Ni"), ("Fe", "Al"), ("Ti", "Al"), ("Mg", "Si")]
for i, (a, b) in enumerate(SYS2):
    if i % 2 == 0:
        Q.append({"kind": "list", "q": f"Which binary {a}-{b} compounds are on the convex hull (energy above hull below 0.001 eV/atom) in Alexandria?",
                  "truth_filter": ("alexandria", f'elements HAS ALL "{a}","{b}" AND nelements=2 AND _alexandria_hull_distance<0.001')})
    else:
        Q.append({"kind": "list", "q": f"Which binary {a}-{b} compounds in JARVIS-DFT have a band gap above 1 eV (OptB88vdW)?",
                  "truth_filter": ("jarvis", f'elements HAS ALL "{a}","{b}" AND nelements=2 AND _jarvis_optb88vdw_bandgap>1')})
for i, q in enumerate(Q): q["n"] = i + 1
print(len(Q), "questions", collections.Counter(q["kind"] for q in Q), flush=True)
# ---------------- run ----------------
CAL = S1.SETTINGS["calibrated"]
def fmt(rows):
    g = lambda v, u: "not available" if v is None else f"{v:.3f} {u}"
    return "\n".join(f"[{rp.NAME[r['db']]} {r['id']}] {r['formula']}, space group {r.get('spg') or 'not given'}: formation energy per atom {g(r['ef'], 'eV/atom')}; "
                     f"energy above hull {g(r['hull'], 'eV/atom')}; band gap {g(r['gap'], 'eV')}" for r in rows) or "No records found."
OUT = os.path.join(H, f"selfsearch_answers{rp.TAG}.jsonl"); done = {r["n"] for r in rp.rd(OUT) if "error" not in r}
if os.environ.get("SELF_MODE") != "score":
    with open(OUT, "a") as fo:
        for q in Q:
            if q["n"] in done: continue
            row = {"n": q["n"]}
            try:
                rp.SYSTEM = "You turn a user's question into database searches. " + DOC
                t1, _ = rp.gemini(f"Question: {q['q']}"); time.sleep(4.5)
                m = re.search(r"\{[\s\S]*\}", t1); searches = json.loads(m.group(0))["searches"] if m else []
                rows, errs = [], []
                for s in searches[:3]:
                    try: rows += run_filter(s["db"], s["filter"])
                    except Exception as e: errs.append(f"{s.get('db')}: {str(e)[:120]}")
                if errs and not rows and all("HTTP Error 5" in e for e in errs): raise RuntimeError("database error, not the model: " + errs[0])  # server down: retried on the next run, not counted
                row.update({"query_reply": t1, "searches": searches, "filter_errors": errs, "found": [{k: r[k] for k in ("db", "id", "formula", "ef", "hull", "gap", "spg")} for r in rows]})
                if q["kind"] == "list":
                    db, flt = q["truth_filter"]; row["truth_formulas"] = sorted({r["formula"] for r in run_filter(db, flt, 200)})
                rows.sort(key=lambda r: (r["formula"] or "", r["hull"] if r["hull"] is not None else 9))
                rp.SYSTEM = CAL
                t2, _ = rp.gemini(f"Question: {q['q']}\n\nDatabase records (from your searches; may be incomplete):\n{fmt(rows[:60])}")
                row["answer"] = t2
            except SystemExit as e: print(e); break
            except Exception as e: row["error"] = str(e)[:200]
            fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush(); time.sleep(4.5)
# ---------------- checks ----------------
QN = {q["n"]: q for q in Q}; A = [r for r in rp.rd(OUT) if "error" not in r]
FORM = re.compile(r"\b(?:[A-Z][a-z]?\d*){1,4}\b")
EL = set("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi".split())
def formulas_in(t):
    """compound formulas named in an answer (LaTeX like $\\text{O}_2\\text{Ti}$ is flattened; tokens that are not real
    element symbols, such as DFT, are ignored)"""
    out = set(); t = re.sub(r"\\text\{([^}]*)\}", r"\1", t or ""); t = re.sub(r"[_{}$]", "", t)
    for x in FORM.findall(re.sub(r"\[[^\]]*\]", "", t)):
        if not all(e in EL for e in re.findall(r"[A-Z][a-z]?", x)): continue
        try:
            f = B.optimade_formula(x)
            if len(re.findall(r"[A-Z]", f)) >= 2: out.add(f)
        except Exception: pass
    return out
res = collections.defaultdict(lambda: [0, 0])
for r in A:
    q = QN[r["n"]]; t = r.get("answer", "")
    if q["kind"] in ("lookup", "named"):
        of = B.optimade_formula(q["formula"]); mine = [x for x in r["found"] if x["formula"] == of and x["db"] == "alexandria"]
        res["Lookup: its search found the compound in Alexandria"][0] += bool(mine); res["Lookup: its search found the compound in Alexandria"][1] += 1
        if q["kind"] == "lookup": truth = q["truth"]
        else:
            al = [e for e in (P.get(q["formula"], {}).get("alexandria") or []) if isinstance(e, dict) and e.get("spg") == q["sg"] and e.get("gap") is not None]
            truth = al[0]["gap"] if al else None
        if truth is None: continue
        k = "Lookup: right value (most stable form)" if q["kind"] == "lookup" else "Lookup by common name: right value for that form"
        res[k][0] += any(abs(x - truth) <= (0.05 if q["prop"] == "gap" else 0.02) for x in rp.nums(re.sub(r"(mp|JVASP|agm)-?\d+|OptB88vdW", "", t))); res[k][1] += 1
    else:
        truth = set(r.get("truth_formulas") or []); got = {x["formula"] for x in r["found"]}; said = formulas_in(t)
        if not truth: continue
        res["List: its filter ran without error"][0] += not r["filter_errors"] and bool(r["searches"]); res["List: its filter ran without error"][1] += 1
        res["List: compounds its search found (recall)"][0] += len(truth & got); res["List: compounds its search found (recall)"][1] += len(truth)
        res["List: compounds named in the answer (recall)"][0] += len(truth & said); res["List: compounds named in the answer (recall)"][1] += len(truth)
        res["List: compounds named that are wrong (share of named)"][0] += len(said - truth); res["List: compounds named that are wrong (share of named)"][1] += len(said)
        res["List: answer complete and exact"][0] += said == truth; res["List: answer complete and exact"][1] += 1
L = [f"# Self-search test ({rp.LABEL} writes its own OPTIMADE searches; calibrated answer prompt)", "", "| Check | Result |", "|---|---|"]
L += [f"| {k} | {v[0]}/{v[1]} ({100 * v[0] / max(1, v[1]):.0f}%) |" for k, v in res.items()]
open(os.path.join(H, f"selfsearch_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
