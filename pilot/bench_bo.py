"""BO over the benchmark v2 prompt: which switches to turn on, and which settings, chosen on the 209 TUNING questions only.

Tuned (11 knobs):
  switches, each on/off: sgsym (space group symbol), perdb (rank within each database), rules (averages, wrong stated values),
    natoms (atoms per formula unit), spread (largest difference between databases), showwork (write calculation steps),
    group (records grouped by database), exact (answer only about the exact formula)
  details (show the calculation method), style (also give a consensus value and range), temp (0 to 1)
Fixed: one record per database; agreement thresholds 0.12 eV/atom and 0.64 eV (they also define the right answer, so they are not tuned).

Plan: 10 random settings, then rounds of 5 chosen by a Gaussian-process model (expected improvement; a batch is filled by
pretending the earlier picks scored their predicted value), then the 3 best settings asked again to check for luck.
Settings in a batch run in parallel. Stops before the spend passes BO_BUDGET dollars (default 2.80).
Repeats: a run named bo2, bo3, ... uses seed 20261205 + (k - 1) for its 10 random starts and BO's own sampling; rand2, rand3, ...
use seed 20261299 + (k - 1) for their 40 random settings and are compared with the 10 starts of the BO run with the same k.
A run named "rand..." is the random-search baseline instead: 40 random settings (plus BO's 10 random starts when compared).
Writes bench_bo_answers{TAG}.jsonl (resumable) and bench_bo_results{TAG}.md. The test questions are never used here.
"""
import json, os, re, sys, io, math, time, contextlib, collections
from concurrent.futures import ProcessPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench_run as R
B, rp = R.B, R.rp
SW = ["sgsym", "perdb", "rules", "natoms", "spread", "showwork", "group", "exact", "details", "style"]  # on/off knobs
FIXED = dict(k=1, te=0.12, tg=0.64)
START, BATCH, ROUNDS, REPEAT = 10, 5, int(os.environ.get("BO_ROUNDS", "8")), 3
BUDGET = float(os.environ.get("BO_BUDGET", "2.80"))
OUT = os.path.join(H, f"bench_bo_answers{rp.TAG}.jsonl")

def to_p(x): return dict(FIXED, **{s: int(round(v)) for s, v in zip(SW, x[:-1])}, temp=round(float(np.clip(x[-1], 0, 1)), 2))
def to_x(p): return np.array([p[s] for s in SW] + [p["temp"]], float)
def rand_x(rng): return np.r_[rng.integers(0, 2, len(SW)), rng.random()]

def run_setting(job):  # one setting on all tuning questions, in its own process (the model call uses module-level prompt settings)
    sid, p = job
    rp.SYSTEM = R.system(p); rp.TEMP = p["temp"]; rows = []
    for q in B.TUNE:
        for t in range(3):
            try: a, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{B.context(q, p)}"); rows.append({"sid": sid, "params": p, "n": q["n"], "answer": a, "usage": u}); break
            except SystemExit as e: return sid, rows, str(e)[:200]
            except Exception as e: err = str(e)[:200]; time.sleep(10)
        else: return sid, rows, err
        time.sleep(0.5)
    return sid, rows, None

def load():
    S = collections.OrderedDict()
    for r in rp.rd(OUT): S.setdefault(r["sid"], []).append(r)
    return S
def spent(S): return sum((r.get("usage") or {}).get("cost") or 0 for rows in S.values() for r in rows)
def score(rows, p): return R.score(rows, p)

def gp(X, y):
    X, y = np.array(X), np.array(y); m, sd = y.mean(), (y.std() or 1.0); z = (y - m) / sd
    ls = np.r_[[0.9] * len(SW), 0.4]; noise = 0.15
    k = lambda A, C: np.exp(-0.5 * (((A[:, None, :] - C[None, :, :]) / ls) ** 2).sum(-1))
    Kinv = np.linalg.inv(k(X, X) + noise * np.eye(len(X)))
    def pred(C):
        Ks = k(C, X); mu = Ks @ Kinv @ z; s = np.sqrt(np.clip(1 - np.einsum("ij,jk,ik->i", Ks, Kinv, Ks), 1e-9, None)); return mu * sd + m, s * sd
    return pred
def next_batch(X, y, rng, n):
    X, y, picks = list(X), list(y), []
    for _ in range(n):
        pred = gp(X, y); C = np.array([rand_x(rng) for _ in range(8000)])
        C = C[[not any(np.allclose(c, x) for x in X) for c in C]]
        mu, s = pred(C); g = (mu - max(y) - 0.002) / s
        ei = s * (g * 0.5 * (1 + np.vectorize(math.erf)(g / math.sqrt(2))) + np.exp(-g * g / 2) / math.sqrt(2 * math.pi))
        c = C[int(np.argmax(ei))]; picks.append(c); X.append(c); y.append(float(pred(c[None])[0][0]))  # pretend it scored its prediction
    return picks

def run_batch(jobs):
    S = load(); jobs = [(sid, p) for sid, p in jobs if len(S.get(sid, [])) < len(B.TUNE)]
    if not jobs: return True
    if spent(S) + 0.06 * len(jobs) > BUDGET: print(f"stopping: spent ${spent(S):.2f}, the next batch could pass ${BUDGET:.2f}"); return False
    import multiprocessing as mp
    with ProcessPoolExecutor(len(jobs), mp_context=mp.get_context("fork")) as ex:
        res = list(ex.map(run_setting, jobs))
    ok = True
    with open(OUT, "a") as fo:
        for sid, rows, err in res:
            if len(rows) == len(B.TUNE):
                for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + "\n")
            else: ok = False; print(f"setting {sid} stopped after {len(rows)} answers: {err}")
    return ok

SEED_K = int(re.sub(r"\D", "", os.environ.get("PILOT_RUN", "")) or 1)  # repeat number: bo/rand = 1, bo2/rand2 = 2, ... (rand k pairs with bo k)

def main_random():  # baseline: 40 more random settings (the first 10 are BO's own random starts, shared by both methods)
    rng = np.random.default_rng(20261299 + SEED_K - 1); print(len(B.TUNE), f"tuning questions, random search, repeat {SEED_K}", flush=True)
    xs = [rand_x(rng) for _ in range(40)]; ok = True
    for b in range(8):
        if not ok: break
        ok = run_batch([(f"x{5 * b + j + 1:02d}", to_p(x)) for j, x in enumerate(xs[5 * b: 5 * b + 5])])
    print(f"random search done; spent ${spent(load()):.2f}")

def main():
    rng = np.random.default_rng(20261205 + SEED_K - 1); print(len(B.TUNE), f"tuning questions, BO repeat {SEED_K}", flush=True)
    starts = [(f"s{i+1:02d}", to_p(rand_x(rng))) for i in range(START)]
    ok = run_batch(starts)
    for rnd in range(ROUNDS):
        if not ok: break
        S = load(); done = [(sid, rows[0]["params"]) for sid, rows in S.items() if len(rows) == len(B.TUNE) and not sid.startswith("r")]
        X = [to_x(p) for _, p in done]; y = [score(S[sid], p)[0] for sid, p in done]
        n0 = len(done); mine = [sid for sid in S if sid.startswith(f"b{rnd+1}_")]
        if mine: jobs = [(sid, S[sid][0]["params"]) for sid in mine]  # resume a round that was asked before
        else: jobs = [(f"b{rnd+1}_{j+1}", to_p(c)) for j, c in enumerate(next_batch(X, y, rng, BATCH))]
        print(f"round {rnd+1}: best so far {max(y):.3f} after {n0} settings; asking {[p for _, p in jobs]}", flush=True)
        ok = run_batch(jobs)
    S = load(); done = [(sid, rows[0]["params"]) for sid, rows in S.items() if len(rows) == len(B.TUNE) and not sid.startswith("r")]
    sc = {sid: score(S[sid], p) for sid, p in done}
    top = sorted(done, key=lambda d: -sc[d[0]][0])[:REPEAT]
    if ok: run_batch([(f"r_{sid}", p) for sid, p in top])
    report(load())

def report(S):
    rows = {sid: r for sid, r in S.items() if len(r) == len(B.TUNE)}
    sc = {sid: score(r, r[0]["params"]) for sid, r in rows.items()}
    main_ids = [sid for sid in rows if not sid.startswith("r_")]
    L = [f"# BO over switches and settings, benchmark v2 ({rp.LABEL})", "",
         f"{len(B.TUNE)} tuning questions; {len(main_ids)} settings tried ({START} random, then rounds of {BATCH} chosen by BO); "
         f"the {REPEAT} best asked again. Fixed: {FIXED}. Spent about ${spent(S):.2f}. Score = average over kinds of the share answered right.", "",
         "| # | setting | " + " | ".join(SW) + " | temp | score | best so far |", "|---" * (len(SW) + 5) + "|"]
    best = 0
    for i, sid in enumerate(main_ids, 1):
        p = rows[sid][0]["params"]; s = sc[sid][0]; best = max(best, s)
        L.append(f"| {i} | {sid} | " + " | ".join("on" if p[x] else "-" for x in SW) + f" | {p['temp']} | {s:.3f} | {best:.3f} |")
    rep = [sid for sid in rows if sid.startswith("r_")]
    if rep:
        L += ["", "## The best settings asked again", "", "| setting | first ask | second ask | mean |", "|---|---|---|---|"]
        for sid in rep:
            a, b = sc[sid[2:]][0], sc[sid][0]; L.append(f"| {sid[2:]} | {a:.3f} | {b:.3f} | {(a + b) / 2:.3f} |")
        win = max(rep, key=lambda sid: sc[sid[2:]][0] + sc[sid][0])[2:]
        L += ["", f"**Chosen setting** (best mean of the two asks): {win} = {rows[win][0]['params']}"]
    L += ["", "## How much each knob matters (average score with it on minus off, over all settings tried)", "", "| knob | on | off | on minus off |", "|---|---|---|---|"]
    for x in SW:
        on = [sc[s][0] for s in main_ids if rows[s][0]["params"][x]]; off = [sc[s][0] for s in main_ids if not rows[s][0]["params"][x]]
        if on and off: L.append(f"| {x} | {np.mean(on):.3f} ({len(on)}) | {np.mean(off):.3f} ({len(off)}) | {np.mean(on) - np.mean(off):+.3f} |")
    open(os.path.join(H, f"bench_bo_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__":
    if os.environ.get("BO_MODE") == "report": report(load())
    elif os.environ.get("PILOT_RUN", "").startswith("rand"): main_random()
    else: main()
