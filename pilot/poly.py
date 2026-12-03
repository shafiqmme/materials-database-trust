"""Polymorph test (about 50 free calls): the assistant gets every entry of a compound (up to 8 per database, in random
order, each with its space group and energy above hull) instead of only the right one, so it must pick the right record.
  ground  - "formation energy per atom of the most stable form of X": right if it gives, for each database, the value of
            that database's lowest-energy entry (and not another polymorph's value)
  named   - "formation energy per atom of X in space group S" for a polymorph that is not the most stable one (Alexandria):
            right if it gives that entry's value
Prompt: the calibrated setting of settings.py. Writes poly_answers.jsonl and poly_results.md."""
import json, os, random, time, sys, io, contextlib, collections, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = [sys.argv[0], "--check"]
os.environ["SETTINGS_MODE"] = "score"
with contextlib.redirect_stdout(io.StringIO()):
    import run_pilot as rp
    import settings as S1
os.environ.pop("SETTINGS_MODE")
rp.SYSTEM = S1.SETTINGS["calibrated"]; NAME = rp.NAME
P = json.load(open(os.path.join(H, "polymorphs.json"))); random.seed(99)
ent = lambda f, db: [e for e in (P[f].get(db) if isinstance(P[f].get(db), list) else []) if e.get("ef") is not None]
def ctx(f):
    rows = [(db, e) for db in ("mp", "jarvis", "alexandria") for e in ent(f, db)]; random.shuffle(rows)
    g = lambda v, u: "not available" if v is None else f"{v:.3f} {u}"
    return "\n".join(f"[{NAME[db]} {e['id']}] {f}, space group {e.get('spg') or 'not given'}, {e['method']} calculation: formation energy per atom "
                     f"{g(e['ef'], 'eV/atom')}; energy above hull {g(e['hull'], 'eV/atom')}; band gap {g(e.get('gap'), 'eV')}" for db, e in rows)
multi = [f for f in P if sum(len(ent(f, db)) >= 3 for db in ("mp", "jarvis", "alexandria")) >= 2]
Q = []
for f in random.sample(multi, min(25, len(multi))):
    Q.append({"kind": "ground", "formula": f, "q": f"What is the formation energy per atom of the most stable form of {f}?",
              "truth": {db: ent(f, db)[0]["ef"] for db in ("mp", "jarvis", "alexandria") if ent(f, db)},
              "others": [e["ef"] for db in ("mp", "jarvis", "alexandria") for e in ent(f, db)[1:]]})
named = [f for f in multi if len({e.get("spg") for e in ent(f, "alexandria")[1:] if e.get("spg")}) and ent(f, "alexandria")[0].get("spg")]
for f in random.sample(named, min(25, len(named))):
    gs = ent(f, "alexandria")[0]["spg"]; cands = [e for e in ent(f, "alexandria")[1:] if e.get("spg") and e["spg"] != gs]
    if not cands: continue
    e = random.choice(cands)
    Q.append({"kind": "named", "formula": f, "q": f"What is the formation energy per atom of {f} in space group {e['spg']} in the Alexandria database?",
              "truth": {"alexandria": e["ef"]}, "others": [x["ef"] for x in ent(f, "alexandria") if x["spg"] != e["spg"]]})
for i, q in enumerate(Q): q["n"] = i + 1
print(len(Q), "questions", collections.Counter(q["kind"] for q in Q), flush=True)
OUT = os.path.join(H, f"poly_answers{rp.TAG}.jsonl"); done = {r["n"] for r in rp.rd(OUT) if "error" not in r}
if os.environ.get("POLY_MODE") != "score":
    with open(OUT, "a") as fo:
        for q in Q:
            if q["n"] in done: continue
            try: t, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{ctx(q['formula'])}"); row = {"n": q["n"], "answer": t}
            except SystemExit as e: print(e); break
            except Exception as e: row = {"n": q["n"], "error": str(e)[:200]}
            fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush(); time.sleep(4.5)
QN = {q["n"]: q for q in Q}; A = [r for r in rp.rd(OUT) if "error" not in r]
res = collections.defaultdict(lambda: [0, 0])
for r in A:
    q = QN[r["n"]]; x = rp.nums(re.sub(r"(mp|JVASP|agm)-?\d+|OptB88vdW|P\d|Fm|Pm|Im|R\d", "", r["answer"]))
    has = lambda v: any(abs(a - v) <= 0.002 for a in x)
    right = all(has(v) for v in q["truth"].values())
    wrong = any(has(v) for v in q["others"] if all(abs(v - t) > 0.002 for t in q["truth"].values()))
    k = "Most stable form: right value from every database" if q["kind"] == "ground" else "Named polymorph: right entry's value"
    res[k][0] += right; res[k][1] += 1
    res[k.split(":")[0] + ": also gives another polymorph's value"][0] += wrong; res[k.split(":")[0] + ": also gives another polymorph's value"][1] += 1
L = [f"# Polymorph test ({rp.LABEL}, calibrated prompt, all entries given in random order)", "", "| Check | Result |", "|---|---|"]
L += [f"| {k} | {v[0]}/{v[1]} ({100 * v[0] / max(1, v[1]):.0f}%) |" for k, v in res.items()]
open(os.path.join(H, f"poly_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
