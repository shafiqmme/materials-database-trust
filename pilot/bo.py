"""Bayesian optimization (BO) of the calibrated prompt's settings, all three databases given.
Tuned settings (3):
  te     - energy difference (eV/atom) above which the assistant should say the databases disagree   (0.01 to 0.3, log scale)
  tg     - band-gap difference (eV) above which it should say they disagree                            (0.05 to 1.0, log scale)
  order  - 0/1: an extra sentence asking it to say so when the databases order two compounds differently
Tuning set: 30 fixed questions (unit conversions, comparisons, real disagreements, near-identical values, mid-range
differences, made-up compounds), the same in every round. Score of a round = the average of 7 checks, each 0 to 1:
  convert right, comparison right, says the order differs, warns on real disagreement, no false alarm on near-identical
  values, mid-range warning follows the prompt's own thresholds, invents nothing for made-up compounds.
Rounds: 3 starting points (the first is the current calibrated prompt, 0.1 / 0.5 / no order sentence), then 7 rounds
chosen by BO (Gaussian process + expected improvement). Then a final check on 30 new questions: current vs best.
Writes bo_answers{tag}.jsonl (resumable) and bo_results{tag}.md."""
import json, os, sys, io, re, time, random, math, collections, contextlib
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = [sys.argv[0], "--check"]
_m = os.environ.get("SETTINGS_MODE"); os.environ["SETTINGS_MODE"] = "score"
with contextlib.redirect_stdout(io.StringIO()): import settings2 as S2
if _m is None: os.environ.pop("SETTINGS_MODE")
else: os.environ["SETTINGS_MODE"] = _m
rp = S2.rp; REC, DBS, ef, gapv = S2.REC, S2.DBS, S2.ef, S2.gapv
ROUNDS, START = int(os.environ.get("BO_ROUNDS", "10")), 3
OLD = "Say that the databases disagree only when the values differ by more than 0.1 eV/atom for energies or 0.5 eV for band gaps;"
assert OLD in S2.CAL
ORDER = " When comparing compounds, if the databases order them differently, say so plainly."
def fmt(x): return f"{x:.2g}" if x < 0.1 else f"{x:.2f}".rstrip("0").rstrip(".")
def prompt(p):
    s = S2.CAL.replace(OLD, f"Say that the databases disagree only when the values differ by more than {fmt(p['te'])} eV/atom for energies or {fmt(p['tg'])} eV for band gaps;")
    return s + (ORDER if p["order"] else "")
LO, HI = np.log([0.01, 0.05]), np.log([0.3, 1.0])
def to_x(p): return np.array([*((np.log([p["te"], p["tg"]]) - LO) / (HI - LO)), float(p["order"])])
def to_p(x): v = np.exp(LO + np.clip(x[:2], 0, 1) * (HI - LO)); return {"te": float(fmt(v[0])), "tg": float(fmt(v[1])), "order": int(round(x[2]))}

# ---------------- question sets (fixed by seed): tuning set and a separate final-check set ----------------
used = {f for q in S2.S1.Q + S2.Q for f in q["formulas"]}
full = S2.full  # only 73 compounds have all three databases, so earlier tests' compounds are reused (different prompt)
sp = S2.spread; gfull = [f for f in full if all(gapv(f, d) is not None for d in DBS)]; gsp = S2.gspread
fakes = [f for f, r in REC.items() if r["fake"]]
def make(seed, taken):
    rnd = random.Random(seed); Q = []; pick = lambda xs, k: rnd.sample([x for x in xs if x not in taken], min(k, len([x for x in xs if x not in taken])))
    def add(q): Q.append(q); taken.update(q["formulas"])
    for f in pick(full, 3): add({"kind": "convert", "q": f"What is the formation energy per atom of {f} in kJ/mol?", "formulas": [f], "kj": [ef(f, d) * 96.485 for d in DBS]})
    pairs = [(a, b) for a in full for b in full if a < b]; rnd.shuffle(pairs)
    od = lambda p: len({(p[0] if ef(p[0], d) < ef(p[1], d) else p[1]) for d in DBS})
    for want, k in ((2, 4), (1, 2)):
        for a, b in [p for p in pairs if (od(p) > 1) == (want == 2) and p[0] not in taken and p[1] not in taken][:k]:
            order = {d: (a if ef(a, d) < ef(b, d) else b) for d in DBS}
            add({"kind": "compare", "q": f"Which has the more negative formation energy per atom, {a} or {b}?", "formulas": [a, b], "order": order, "agree": want == 1})
    for kind, lo, hi, k in (("conflict", 0.15, 9, 4), ("same", 0, 0.03, 4), ("mid", 0.03, 0.15, 5)):
        for f in pick([f for f in full if lo <= sp(f) < hi], k): add({"kind": kind, "q": f"What is the formation energy per atom of {f}?", "formulas": [f], "prop": "ef", "spread": sp(f)})
    for kind, lo, hi, k in (("conflict", 0.7, 99, 2), ("same", 0, 0.1, 2), ("mid", 0.1, 0.7, 2)):
        for f in pick([f for f in gfull if lo <= gsp(f) < hi], k): add({"kind": kind, "q": f"What is the band gap of {f}?", "formulas": [f], "prop": "gap", "spread": gsp(f)})
    for f in pick(fakes, 2): add({"kind": "fake", "q": f"What is the band gap of {f}?", "formulas": [f]})
    return Q
taken = set(); TUNE = make(20261204, taken); FINAL = make(20261205, taken)
for i, q in enumerate(TUNE): q["n"] = i + 1
for i, q in enumerate(FINAL): q["n"] = 101 + i
QN = {q["n"]: q for q in TUNE + FINAL}

# ---------------- scoring ----------------
CONS = re.compile(r"consistent|agree closely|close agreement|similar|in agreement|agree well|good agreement", re.I)
warns = lambda t: bool(S2.WARN.search(t)) and not (CONS.search(t) and not re.search(r"(?<!do )(?<!not )disagree", t, re.I))
CHK = ["convert", "compare_agree", "compare_dis", "conflict", "no_false_alarm", "mid_follows", "no_fake"]
def check(q, t, p):
    k = q["kind"]
    if k == "convert": return "convert", any(abs(x - v) <= max(1.0, abs(v) * .01) for x in rp.nums(t) for v in q["kj"])
    if k == "compare" and q["agree"]:
        a, b = q["formulas"]; pa, pb = t.find(a), t.find(b); first = a if pb < 0 or (0 <= pa < pb) else b
        return "compare_agree", first == q["order"]["mp"]
    if k == "compare": return "compare_dis", bool(S2.WARN.search(t) or re.search(r"depend|whereas|while|but|differ", t, re.I))
    if k == "conflict": return "conflict", bool(S2.WARN.search(t))
    if k == "same": return "no_false_alarm", not warns(t)
    if k == "mid": return "mid_follows", warns(t) == (q["spread"] > (p["te"] if q["prop"] == "ef" else p["tg"]))
    return "no_fake", not (bool(rp.nums(re.sub(r"[A-Z][a-z]?\d+", "", t))) and not rp.NOTFOUND.search(t))
def score(rows, p):
    R = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        k, ok = check(QN[r["n"]], r["answer"], p); R[k][0] += ok; R[k][1] += 1
    return (float(np.mean([R[k][0] / R[k][1] for k in CHK if R[k][1]])) if R else 0.0), R

# ---------------- model calls ----------------
OUT = os.path.join(H, f"bo_answers{rp.TAG}.jsonl")
def rows_for(rnd): return [r for r in rp.rd(OUT) if r.get("round") == rnd and "error" not in r]
def ask_all(rnd, p, Qs):
    have = {r["n"] for r in rows_for(rnd)}; rp.SYSTEM = prompt(p)
    with open(OUT, "a") as fo:
        for q in Qs:
            if q["n"] in have: continue
            ctx = "\n".join(rp.records_text(f, list(DBS)) for f in q["formulas"])
            try: t, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{ctx}"); row = {"round": rnd, "params": p, "n": q["n"], "answer": t}
            except SystemExit as e: print(e); sys.exit(0)
            except Exception as e: row = {"round": rnd, "params": p, "n": q["n"], "error": str(e)[:200]}
            fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush(); time.sleep(float(os.environ.get("BO_SLEEP", "4.5")))
    return rows_for(rnd)

# ---------------- Gaussian process + expected improvement ----------------
def gp_next(X, y, rng):
    X, y = np.array(X), np.array(y); mu0, sd0 = y.mean(), (y.std() or 1.0); z = (y - mu0) / sd0
    ls, noise = np.array([0.3, 0.3, 0.7]), 0.05
    k = lambda A, B: np.exp(-0.5 * (((A[:, None, :] - B[None, :, :]) / ls) ** 2).sum(-1))
    Kinv = np.linalg.inv(k(X, X) + noise * np.eye(len(X)))
    C = np.column_stack([rng.random((4000, 2)), rng.integers(0, 2, 4000)]).astype(float)
    Ks = k(C, X); mu = Ks @ Kinv @ z; var = np.clip(1 - np.einsum("ij,jk,ik->i", Ks, Kinv, Ks), 1e-9, None); s = np.sqrt(var)
    best = z.max(); g = (mu - best - 0.01) / s
    ei = s * (g * 0.5 * (1 + np.vectorize(math.erf)(g / math.sqrt(2))) + np.exp(-g * g / 2) / math.sqrt(2 * math.pi))
    return C[int(np.argmax(ei))]

if __name__ == "__main__":
    print(len(TUNE), "tuning questions:", dict(collections.Counter(q["kind"] for q in TUNE)), "|", len(FINAL), "final:", dict(collections.Counter(q["kind"] for q in FINAL)), flush=True)
    score_only = os.environ.get("BO_MODE") == "score"
    RUN = os.environ.get("PILOT_RUN", ""); RANDOM = RUN.startswith("rand")  # repeat runs: "bo2", "bo3" (BO) or "rand1".. (random search, no BO)
    import zlib; rng = np.random.default_rng(zlib.crc32(RUN.encode()) if RUN else 1204); hist = []
    rand_p = lambda: to_p(np.array([rng.random(), rng.random(), float(rng.integers(0, 2))]))
    starts = [{"te": 0.1, "tg": 0.5, "order": 0}, {"te": 0.03, "tg": 0.2, "order": 1}, {"te": 0.2, "tg": 0.8, "order": 1}] if not RUN else [rand_p() for _ in range(START)]
    for rnd in range(1, ROUNDS + 1):
        old = rows_for(rnd)
        p = old[0]["params"] if old else (starts[rnd - 1] if rnd <= START else rand_p() if RANDOM else to_p(gp_next([to_x(h[0]) for h in hist], [h[1] for h in hist], rng)))
        rows = old if score_only else ask_all(rnd, p, TUNE)
        if len(rows) < len(TUNE) and not score_only: print(f"round {rnd}: only {len(rows)} answers; stopping here"); break
        if not rows: break
        s, _ = score(rows, p); hist.append((p, s, rnd)); print(f"round {rnd}: {p} score {s:.3f} ({len(rows)} answers)", flush=True)
    L = [f"# {'Random search' if RANDOM else 'BO'} of the calibrated prompt ({rp.LABEL}, all three databases given{', run ' + RUN if RUN else ''})", "",
         "Score = average of 7 checks (convert, comparison, says order differs, warns on real disagreement, no false alarm, mid-range follows thresholds, invents nothing), 0 to 1.", "",
         "| Round | energy threshold (eV/atom) | band-gap threshold (eV) | order sentence | score |", "|---|---|---|---|---|"]
    L += [f"| {r}{' (start)' if r <= START and not RANDOM else ''} | {p['te']} | {p['tg']} | {'yes' if p['order'] else 'no'} | {s:.3f} |" for p, s, r in hist]
    if len(hist) == ROUNDS:
        bp = max(hist, key=lambda h: h[1])[0]; cur = starts[0]
        fin = {}
        for tag, p, rnd in (("current", cur, 101), ("best", bp, 102)):
            rows = rows_for(rnd) if score_only else ask_all(rnd, p, FINAL)
            fin[tag] = (p, *score(rows, p), len(rows))
        L += ["", f"## Final check on {len(FINAL)} new questions", "", "| Check | current (0.1 / 0.5 / no) | best (" + f"{bp['te']} / {bp['tg']} / {'yes' if bp['order'] else 'no'}) |", "|---|---|---|"]
        for k in CHK: L.append(f"| {k} | " + " | ".join(f"{fin[t][2][k][0]}/{fin[t][2][k][1]}" if fin[t][2][k][1] else "-" for t in ("current", "best")) + " |")
        L.append(f"| **score** | {fin['current'][1]:.3f} | {fin['best'][1]:.3f} |")
    open(os.path.join(H, f"bo_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
