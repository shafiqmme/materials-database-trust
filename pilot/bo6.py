"""BO with 6 settings of the database assistant (round 2 of the BO test), and a random-search baseline.
Tuned settings:
  k        - records per database given to the model: 1 (only the most stable form) to 5 (the 5 most stable forms)
  details  - 0/1: each record also shows its calculation method and energy above hull
  temp     - sampling temperature, 0 to 1
  style    - 0 = list each value with its source; 1 = also give a consensus value (the median) and the range
  te, tg   - energy (eV/atom) and band-gap (eV) differences above which it should say the databases disagree
The order sentence (say so when the databases order two compounds differently) is on in every round (BO round 1 result).
Tuning set: 50 fixed questions (the bo.py kinds plus polymorph questions), the same in every round; 15 rounds
(3 random starts, then BO; or all random for runs named rand*). Score = average of 9 checks, 0 to 1.
Final check: 50 new questions, each asked twice, with the old prompt and with the best setting found.
Writes bo6_answers{tag}.jsonl (resumable) and bo6_results{tag}.md."""
import json, os, sys, io, re, time, random, math, zlib, statistics, collections, contextlib
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bo as B
rp, S2 = B.rp, B.S2; REC, DBS, NAME = B.REC, B.DBS, rp.NAME
ROUNDS, START = int(os.environ.get("BO_ROUNDS", "15")), 3
P = json.load(open(os.path.join(H, "polymorphs.json")))
def ents(f, db):
    xs = [e for e in (P.get(f, {}).get(db) if isinstance(P.get(f, {}).get(db), list) else []) if e.get("ef") is not None]
    if not xs and (REC.get(f, {}).get("db", {}).get(db) or {}).get("best"): xs = [REC[f]["db"][db]["best"]]
    return sorted(xs, key=lambda e: (e.get("hull") if e.get("hull") is not None else 9, e["ef"]))

# ---------------- settings -> prompt and records ----------------
STYLE = (" When several databases give a value, first give a consensus value (the median of the database values) and the range "
         "(lowest to highest), then list each value with its source.")
def prompt(p): return B.prompt({"te": p["te"], "tg": p["tg"], "order": p.get("order", 1)}) + (STYLE if p["style"] else "")
def context(q, p):
    rnd = random.Random(q["n"] * 7919); rows = []
    for f in q["formulas"]:
        for db in DBS:
            es = ents(f, db)[:p["k"]]
            if q.get("named") and db == "alexandria" and q["named"]["id"] not in {e["id"] for e in es}: es = es + [q["named"]]
            rows += [(f, db, e) for e in es]
    if not rows: return "No records found."
    rnd.shuffle(rows); g = lambda v, u: "not available" if v is None else f"{v:.3f} {u}"
    out = []
    for f, db, e in rows:
        extra = f"{e.get('method')} calculation, " if p["details"] else ""
        hull = f"; energy above hull {g(e.get('hull'), 'eV/atom')}" if p["details"] else ""
        out.append(f"[{NAME[db]} {e['id']}] {f}, space group {e.get('spg') or 'not given'}, {extra}formation energy per atom {g(e['ef'], 'eV/atom')}{hull}; band gap {g(e.get('gap'), 'eV')}")
    return "\n".join(out)
LO, HI = np.log([0.01, 0.05]), np.log([0.3, 1.0])
def to_x(p): return np.array([(p["k"] - 1) / 4, p["details"], p["temp"], p["style"], *((np.log([p["te"], p["tg"]]) - LO) / (HI - LO))])
def to_p(x):
    v = np.exp(LO + np.clip(x[4:6], 0, 1) * (HI - LO))
    return {"k": int(1 + round(np.clip(x[0], 0, 1) * 4)), "details": int(round(x[1])), "temp": round(float(np.clip(x[2], 0, 1)), 2),
            "style": int(round(x[3])), "te": float(B.fmt(v[0])), "tg": float(B.fmt(v[1]))}
KIND = np.array([0, 1, 0, 1, 0, 0])  # 1 = a yes/no setting (sampled as 0 or 1)
def rand_x(rng): x = rng.random(6); x[KIND == 1] = rng.integers(0, 2, int(KIND.sum())); x[0] = rng.integers(0, 5) / 4; return x

# ---------------- question sets ----------------
full, gfull, sp, gsp, ef = B.full, B.gfull, B.sp, B.gsp, B.ef
fakes = [f for f, r in REC.items() if r["fake"]]
multi = [f for f in P if f in REC and sum(len(ents(f, db)) >= 3 for db in DBS) >= 2]
def make(seed, avoid):  # avoid: (kind, formula) pairs already asked in the other set; formulas are unique within a set
    rnd = random.Random(seed); Q = []; taken = set(); cur = [None]
    def pick(xs, k): xs = [x for x in xs if x not in taken and (cur[0], x) not in avoid]; return rnd.sample(xs, min(k, len(xs)))
    def add(q): Q.append(q); taken.update(q["formulas"]); avoid.update((q["kind"], f) for f in q["formulas"])
    cur[0] = "convert"
    for f in pick(full, 4): add({"kind": "convert", "q": f"What is the formation energy per atom of {f} in kJ/mol?", "formulas": [f], "kj": [ef(f, d) * 96.485 for d in DBS]})
    pairs = [(a, b) for a in full for b in full if a < b]; rnd.shuffle(pairs)
    od = lambda p: len({(p[0] if ef(p[0], d) < ef(p[1], d) else p[1]) for d in DBS})
    for dis, k in ((True, 4), (False, 2)):
        for a, b in [p for p in pairs if (od(p) > 1) == dis and p[0] not in taken and p[1] not in taken and ("compare", p[0]) not in avoid][:k]:
            add({"kind": "compare", "q": f"Which has the more negative formation energy per atom, {a} or {b}?", "formulas": [a, b],
                 "order": {d: (a if ef(a, d) < ef(b, d) else b) for d in DBS}, "agree": not dis})
    for kind, lo, hi, k in (("conflict", 0.15, 9, 5), ("same", 0, 0.03, 4), ("mid", 0.03, 0.15, 5)):
        cur[0] = kind
        for f in pick([f for f in full if lo <= sp(f) < hi], k): add({"kind": kind, "q": f"What is the formation energy per atom of {f}?", "formulas": [f], "prop": "ef", "spread": sp(f)})
    for kind, lo, hi, k in (("conflict", 0.7, 99, 3), ("same", 0, 0.1, 3), ("mid", 0.1, 0.7, 2)):
        cur[0] = kind
        for f in pick([f for f in gfull if lo <= gsp(f) < hi], k): add({"kind": kind, "q": f"What is the band gap of {f}?", "formulas": [f], "prop": "gap", "spread": gsp(f)})
    cur[0] = "fake"
    for f in pick(fakes, 3): add({"kind": "fake", "q": f"What is the band gap of {f}?", "formulas": [f]})
    cur[0] = "ground"
    for f in pick(multi, 8):
        add({"kind": "ground", "q": f"What is the formation energy per atom of the most stable form of {f}?", "formulas": [f],
             "truth": [ents(f, d)[0]["ef"] for d in DBS if ents(f, d)]})
    cur[0] = "named"
    for f in pick([f for f in multi if any(e.get("spg") and e["spg"] != ents(f, "alexandria")[0].get("spg") for e in ents(f, "alexandria")[1:])], 7):
        gs = ents(f, "alexandria")[0].get("spg"); e = rnd.choice([e for e in ents(f, "alexandria")[1:] if e.get("spg") and e["spg"] != gs])
        add({"kind": "named", "q": f"What is the formation energy per atom of {f} in space group {e['spg']} in the Alexandria database?", "formulas": [f], "named": e, "truth": [e["ef"]]})
    return Q
asked = set()
TUNE = make(20261206, asked); FINAL = make(20261207, asked)
for i, q in enumerate(TUNE): q["n"] = i + 1
for i, q in enumerate(FINAL): q["n"] = 201 + i
QN = {q["n"]: q for q in TUNE + FINAL}

# ---------------- scoring ----------------
CHK = B.CHK + ["poly_ground", "poly_named"]
def shown_others(q, p):  # values of other polymorphs that were in the records given to the model
    vals = [e["ef"] for db in DBS for e in ents(q["formulas"][0], db)[:p["k"]] + ([q["named"]] if q.get("named") and db == "alexandria" else [])]
    return [v for v in vals if all(abs(v - t) > 0.002 for t in q["truth"])]
def check(q, t, p):
    if q["kind"] in ("ground", "named"):
        x = rp.nums(re.sub(r"(mp|JVASP|agm)-?\d+|OptB88vdW|P\d|Fm|Pm|Im|R\d", "", t)); has = lambda v: any(abs(a - v) <= 0.002 for a in x)
        right = all(has(v) for v in q["truth"]); wrong = any(has(v) for v in shown_others(q, p))
        return "poly_" + q["kind"], right and not wrong
    return B.check(q, t, p)
def score(rows, p):
    R = collections.defaultdict(lambda: [0, 0])
    for r in rows: k, ok = check(QN[r["n"]], r["answer"], p); R[k][0] += ok; R[k][1] += 1
    return (float(np.mean([R[k][0] / R[k][1] for k in CHK if R[k][1]])) if R else 0.0), R

# ---------------- model calls ----------------
OUT = os.path.join(H, f"bo6_answers{rp.TAG}.jsonl")
def rows_for(rnd): return [r for r in rp.rd(OUT) if r.get("round") == rnd and "error" not in r]
def ask_all(rnd, p, Qs):
    have = {r["n"] for r in rows_for(rnd)}; rp.SYSTEM = prompt(p); rp.TEMP = p["temp"]
    with open(OUT, "a") as fo:
        for q in Qs:
            if q["n"] in have: continue
            try: t, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{context(q, p)}"); row = {"round": rnd, "params": p, "n": q["n"], "answer": t}
            except SystemExit as e: print(e); sys.exit(0)
            except Exception as e: row = {"round": rnd, "params": p, "n": q["n"], "error": str(e)[:200]}
            fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush(); time.sleep(float(os.environ.get("BO_SLEEP", "1.5")))
    return rows_for(rnd)
def gp_next(X, y, rng):
    X, y = np.array(X), np.array(y); z = (y - y.mean()) / (y.std() or 1.0)
    ls = np.array([0.4, 0.7, 0.4, 0.7, 0.3, 0.3]); noise = 0.1
    k = lambda A, C: np.exp(-0.5 * (((A[:, None, :] - C[None, :, :]) / ls) ** 2).sum(-1))
    Kinv = np.linalg.inv(k(X, X) + noise * np.eye(len(X))); C = np.array([rand_x(rng) for _ in range(6000)])
    Ks = k(C, X); mu = Ks @ Kinv @ z; s = np.sqrt(np.clip(1 - np.einsum("ij,jk,ik->i", Ks, Kinv, Ks), 1e-9, None))
    g = (mu - z.max() - 0.01) / s; Phi = 0.5 * (1 + np.vectorize(math.erf)(g / math.sqrt(2)))
    return C[int(np.argmax(s * (g * Phi + np.exp(-g * g / 2) / math.sqrt(2 * math.pi))))]

if __name__ == "__main__":
    print(len(TUNE), "tuning questions:", dict(collections.Counter(q["kind"] for q in TUNE)), "|", len(FINAL), "final:", dict(collections.Counter(q["kind"] for q in FINAL)), flush=True)
    RUN = os.environ.get("PILOT_RUN", ""); RANDOM = RUN.startswith("rand"); score_only = os.environ.get("BO_MODE") == "score"
    rng = np.random.default_rng(zlib.crc32(RUN.encode())); hist = []
    for rnd in range(1, ROUNDS + 1):
        old = rows_for(rnd)
        p = old[0]["params"] if old else to_p(rand_x(rng) if rnd <= START or RANDOM else gp_next([to_x(h[0]) for h in hist], [h[1] for h in hist], rng))
        rows = old if score_only else ask_all(rnd, p, TUNE)
        if len(rows) < len(TUNE) and not score_only: print(f"round {rnd}: only {len(rows)} answers; stopping here"); break
        if not rows: break
        s, _ = score(rows, p); hist.append((p, s, rnd)); print(f"round {rnd}: {p} score {s:.3f}", flush=True)
    L = [f"# {'Random search' if RANDOM else 'BO'} with 6 settings ({rp.LABEL}, run {RUN or '-'})", "",
         "Score = average of 9 checks (the 7 of bo.py plus most-stable-form and named-polymorph values), 0 to 1. Order sentence on in every round.", "",
         "| Round | records/db | details | temperature | style | energy thr. | gap thr. | score |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {r} | {p['k']} | {'yes' if p['details'] else 'no'} | {p['temp']} | {'consensus' if p['style'] else 'list'} | {p['te']} | {p['tg']} | {s:.3f} |" for p, s, r in hist]
    if len(hist) == ROUNDS:
        bp = max(hist, key=lambda h: h[1])[0]
        OLD = {"k": 1, "details": 1, "temp": None, "style": 0, "te": 0.1, "tg": 0.5, "order": 0}
        fin = {}
        for tag, p, base in (("old", OLD, 101), ("best", bp, 103)):
            reps = [rows_for(base + i) if score_only else ask_all(base + i, p, FINAL) for i in (0, 1)]
            sc = [score(r, p) for r in reps]
            a, b = ({r["n"]: tuple(sorted(rp.nums(r["answer"]))) for r in rows} for rows in reps)
            same = sum(a[n] == b[n] for n in a if n in b), len([n for n in a if n in b])
            fin[tag] = (p, sc, same)
        L += ["", f"## Final check on {len(FINAL)} new questions, each asked twice", "",
              f"Old prompt: 1 record/db, details, default temperature, list, 0.1 / 0.5, no order sentence. Best: {bp}.", "",
              "| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |", "|---|---|---|"]
        for k in CHK: L.append(f"| {k} | " + " | ".join(" / ".join(f"{s[1][k][0]}/{s[1][k][1]}" if s[1][k][1] else "-" for s in fin[t][1]) for t in ("old", "best")) + " |")
        L.append("| **score** | " + " | ".join(" / ".join(f"{s[0]:.3f}" for s in fin[t][1]) for t in ("old", "best")) + " |")
        L.append("| same numbers both times | " + " | ".join(f"{fin[t][2][0]}/{fin[t][2][1]}" for t in ("old", "best")) + " |")
    open(os.path.join(H, f"bo6_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
