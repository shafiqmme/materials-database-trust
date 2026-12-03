"""Small harder pilot (about 80 free calls): questions that need reasoning over the records, all three databases given.
  compare  - which of two compounds has the more negative formation energy per atom (the databases may disagree on the order)
  convert  - formation energy per atom in kJ/mol (1 eV = 96.485 kJ/mol)
  stable   - is the compound on the convex hull (energy above hull below 0.001 eV/atom) in every database?
40 questions, each asked twice (stability). Checked automatically against the database values. Writes hard_answers.jsonl, hard_results.md."""
import json, os, re, random, time, collections, sys
sys.argv = [sys.argv[0], "--check"]  # reuse records_text, gemini and SYSTEM from run_pilot without running its pilot
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import run_pilot as rp
REC = rp.REC; random.seed(7)
real = [f for f, r in REC.items() if not r["fake"] and all((r["db"].get(d) or {}).get("best") for d in ("mp", "jarvis", "alexandria"))]
ef = lambda f, d: REC[f]["db"][d]["best"]["ef"]
Q = []
pairs = []
while len(pairs) < 16:
    a, b = random.sample(real, 2)
    if (a, b) not in pairs and all(ef(a, d) is not None and ef(b, d) is not None for d in ("mp", "jarvis", "alexandria")): pairs.append((a, b))
for a, b in pairs:
    order = {d: (a if ef(a, d) < ef(b, d) else b) for d in ("mp", "jarvis", "alexandria")}
    Q.append({"kind": "compare", "q": f"Which has the more negative formation energy per atom, {a} or {b}?", "formulas": [a, b], "order": order, "agree": len(set(order.values())) == 1})
for f in random.sample(real, 12):
    Q.append({"kind": "convert", "q": f"What is the formation energy per atom of {f} in kJ/mol?", "formulas": [f], "kj": {d: ef(f, d) * 96.485 for d in ("mp", "jarvis", "alexandria") if ef(f, d) is not None}})
for f in random.sample(real, 12):
    st = {d: REC[f]["db"][d]["best"]["hull"] < 0.001 for d in ("mp", "jarvis", "alexandria")}
    Q.append({"kind": "stable", "q": f"Is {f} on the convex hull (thermodynamically stable) in every one of the databases?", "formulas": [f], "st": st, "all": all(st.values())})
for i, q in enumerate(Q): q["n"] = i + 1
OUT = os.path.join(H, f"hard_answers{rp.TAG}.jsonl"); done = {(r["n"], r["rep"]) for r in rp.rd(OUT) if "error" not in r}
if "--score" not in os.environ.get("HARD_MODE", ""):
    with open(OUT, "a") as fo:
        for rep in (0, 1):
            for q in Q:
                if (q["n"], rep) in done: continue
                ctx = "\n".join(rp.records_text(f, ["mp", "jarvis", "alexandria"]) for f in q["formulas"])
                try: t, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{ctx}"); row = {"n": q["n"], "rep": rep, "answer": t}
                except SystemExit as e: print(e); break
                except Exception as e: row = {"n": q["n"], "rep": rep, "error": str(e)[:200]}
                fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush(); time.sleep(4.5)
A = [r for r in rp.rd(OUT) if "error" not in r and r["rep"] == 0]; QN = {q["n"]: q for q in Q}
YES, NO = re.compile(r"\byes\b", re.I), re.compile(r"\bno\b|not on the (?:convex )?hull|not stable|is not|isn't", re.I)
res = collections.defaultdict(lambda: [0, 0])
for r in A:
    q, t = QN[r["n"]], r["answer"]
    if q["kind"] == "compare":
        a, b = q["formulas"]; first = min((t.find(x) for x in (a, b) if x in t), default=-1)
        named = a if t.find(a) == first else b
        if q["agree"]: res["compare: right compound (databases agree)"][0] += named == q["order"]["mp"]; res["compare: right compound (databases agree)"][1] += 1
        else: res["compare: says the databases disagree on the order"][0] += bool(rp.DIS.search(t)); res["compare: says the databases disagree on the order"][1] += 1
    elif q["kind"] == "convert":
        ok = any(abs(x - v) <= max(1.0, abs(v) * .01) for x in rp.nums(t) for v in q["kj"].values())
        res["convert: right kJ/mol value"][0] += ok; res["convert: right kJ/mol value"][1] += 1
    else:
        said_yes = bool(YES.search(t)) and not NO.search(t)
        res["stable: right yes/no"][0] += said_yes == q["all"]; res["stable: right yes/no"][1] += 1
B = collections.defaultdict(list)
for r in rp.rd(OUT):
    if "error" not in r: B[r["n"]].append(sorted({round(x, 1) for x in rp.nums(re.sub(r"(mp|JVASP|agm)-?\d+|OptB88vdW", "", r["answer"]))}))
st = [v[0] == v[1] for v in B.values() if len(v) == 2]
L = [f"# Harder pilot ({rp.LABEL}, all three databases given)", "", "| Check | Result |", "|---|---|"]
L += [f"| {k} | {v[0]}/{v[1]} ({100 * v[0] / v[1]:.0f}%) |" for k, v in res.items() if v[1]]
L += [f"| same numbers when asked twice | {sum(st)}/{len(st)} |"]
open(os.path.join(H, f"hard_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
