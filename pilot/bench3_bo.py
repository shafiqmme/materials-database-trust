"""Step C: BO vs random search in the bigger search space (v3 hard3 questions, "rules" split into four switches).

The run name picks the method and seed: "boK-land2-hard3" or "randK-land2-hard3" (K = 1..5).
Both methods share the same 10 random starting settings for a seed. BO then adds batches of 5 chosen by expected
improvement (Gaussian process; its length-scales and noise are picked by marginal likelihood) up to BO_TRIES settings
(default 20); random search adds random settings up to RAND_TRIES (default 40). The runs can be resumed and extended:
running again with a bigger number only adds the missing settings.
Each setting is scored on the same 56 fixed tuning questions as the landscape check (bench3_land). Settings whose answers
already exist (in this run's file or in the landscape-check file) are reused, never paid twice.
Stops before the spend of this run passes C_BUDGET dollars (default: $1.50 for BO, $2.80 for random search).
Writes bench3_bo_answers{TAG}.jsonl and bench3_bo_results{TAG}.md."""
import os, sys, io, re, json, math, time, random, collections, contextlib
import numpy as np
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench3_land as L
rp, V = L.rp, L.V
RUN = os.environ.get("PILOT_RUN", "")
m = re.match(r"(bo|rand)(\d)", RUN)
METHOD, K = (m.group(1), int(m.group(2))) if m else ("bo", 1)
NSTART, BATCH = 10, 5
KN = "kn" in RUN  # "known noise": the GP is told the measured noise of a 56-question score (sd 0.053) instead of fitting it
NOISE_SD = 0.053
TRIES = int(os.environ.get("BO_TRIES" if METHOD == "bo" else "RAND_TRIES", "20" if METHOD == "bo" else "40"))
BUDGET = float(os.environ.get("C_BUDGET", "1.50" if METHOD == "bo" else "2.80"))
OUT = os.path.join(H, f"bench3_bo_answers{rp.TAG}.jsonl")
LAND = os.path.join(H, "bench3_land_answers-" + rp.TAG.split("-")[1] + "-land2-hard3.jsonl")  # e.g. -gemma -> ...-gemma-land2-hard3
SW = L.SW
CONT = [("temp", 0, 1, 2), ("te", 0, 0.5, 3), ("tg", 0, 2, 3)]  # name, low, high, decimals
INTS = [("k3", 1, 8), ("nlook", 0, 12)]
DIM = len(SW) + len(CONT) + len(INTS)

def seq_settings(k, n):  # the seed's random settings, in order; seed 1 repeats the landscape check's r01, r02, ...
    rnd = random.Random(L.SEED + k - 1); return [L.rand_p(rnd) for _ in range(n)]
def to_x(p):
    return np.array([p[s] for s in SW] + [(p[c] - lo) / (hi - lo) for c, lo, hi, _ in CONT] + [(p[c] - lo) / (hi - lo) for c, lo, hi in INTS], float)
def to_p(x):
    p = {s: int(round(v)) for s, v in zip(SW, x[:len(SW)])}; i = len(SW)
    for c, lo, hi, d in CONT: p[c] = round(lo + float(np.clip(x[i], 0, 1)) * (hi - lo), d); i += 1
    for c, lo, hi in INTS: p[c] = int(round(lo + float(np.clip(x[i], 0, 1)) * (hi - lo))); i += 1
    return p
def key(p): return json.dumps({k: p[k] for k in sorted(p) if k in set(SW) | {c for c, *_ in CONT} | {c for c, *_ in INTS}}, sort_keys=True)

def cache():  # answers already paid for, by setting (from any step C file of this model, so nothing is paid twice)
    C = collections.defaultdict(dict)
    import glob
    model = rp.TAG.split("-")[1]
    files = [LAND] + sorted(glob.glob(os.path.join(H, f"bench3_bo_answers-{model}-*-land2-hard3.jsonl"))) + sorted(glob.glob(os.path.join(H, f"bench3_recheck_answers-{model}-*-land2-hard3.jsonl")))
    qn = {q["n"] for q in L.QS}
    for f in dict.fromkeys(files + [OUT]):
        if os.path.exists(f):
            for r in rp.rd(f):
                if "answer" in r and r["n"] in qn: C[key(r["params"])][r["n"]] = r
    return C
def spent_here():
    return sum((r.get("usage") or {}).get("cost") or 0 for r in rp.rd(OUT)) if os.path.exists(OUT) else 0.0

def run_setting(job):
    sid, p, have = job
    rp.SYSTEM = L.system(p); rp.TEMP = p["temp"]; rows = []
    for q in L.QS:
        if q["n"] in have: continue
        for t in range(3):
            try: a, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{V.context(q, p)}"); rows.append({"sid": sid, "params": p, "n": q["n"], "answer": a, "usage": u}); break
            except SystemExit as e: return sid, rows, str(e)[:200]
            except Exception as e: err = str(e)[:200]; time.sleep(10)
        else: return sid, rows, err
        time.sleep(0.5)
    return sid, rows, None

def evaluate(named):  # [(sid, p)] -> scores; pays only for missing answers; False if the budget would be passed
    for _ in range(2):  # a second pass fills answers a failed call left out
        if not evaluate_once(named): return False
    return True
def evaluate_once(named):
    C = cache(); jobs = [(sid, p, set(C[key(p)])) for sid, p in named if len(C[key(p)]) < len(L.QS)]
    need = sum(len(L.QS) - len(h) for _, _, h in jobs) * 0.0013
    if jobs and spent_here() + need > BUDGET:
        print(f"stopping: spent ${spent_here():.2f} in this run, the next batch could pass ${BUDGET:.2f}"); return False
    if jobs:
        with ProcessPoolExecutor(min(4, len(jobs)), mp_context=mp.get_context("fork")) as ex:
            for sid, rows, err in ex.map(run_setting, jobs):
                with open(OUT, "a") as fo:
                    for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + "\n")
                if err: print(sid, "stopped:", err)
                if err and "cost above" in err: raise SystemExit(err)
    return True

def score_of(p):
    rows = list(cache()[key(p)].values())
    return L.score(rows) if len(rows) >= len(L.QS) else None

# ---------------- Gaussian process (fixed form, hyperparameters by marginal likelihood) ----------------
def kern(A, C, ls): return np.exp(-0.5 * (((A[:, None, :] - C[None, :, :]) / ls) ** 2).sum(-1))
def lsvec(a, b): return np.r_[[a] * len(SW), [b] * (DIM - len(SW))]
def fit(X, y):
    X, y = np.array(X), np.array(y); mu, sd = y.mean(), (y.std() or 1.0); z = (y - mu) / sd; best = None
    for a in (0.7, 1.0, 1.5, 2.5):
        for b in (0.15, 0.3, 0.6, 1.2):
            for nz in ((float(np.clip((NOISE_SD / sd) ** 2, 0.05, 5.0)),) if KN else (0.05, 0.15, 0.4, 0.8)):
                Kx = kern(X, X, lsvec(a, b)) + nz * np.eye(len(X))
                try: Lc = np.linalg.cholesky(Kx)
                except np.linalg.LinAlgError: continue
                al = np.linalg.solve(Lc.T, np.linalg.solve(Lc, z)); ll = -0.5 * z @ al - np.log(np.diag(Lc)).sum()
                if best is None or ll > best[0]: best = (ll, a, b, nz)
    _, a, b, nz = best; ls = lsvec(a, b); Kinv = np.linalg.inv(kern(X, X, ls) + nz * np.eye(len(X)))
    def pred(Cc):
        Ks = kern(Cc, X, ls); m_ = Ks @ Kinv @ z; s = np.sqrt(np.clip(1 - np.einsum("ij,jk,ik->i", Ks, Kinv, Ks), 1e-9, None))
        return m_ * sd + mu, s * sd
    return pred, (a, b, nz)
def rand_x(rng): return to_x(to_p(np.r_[rng.integers(0, 2, len(SW)), rng.random(DIM - len(SW))]))
def ei(m_, s, f):
    from math import erf
    zz = (m_ - f) / s; Phi = 0.5 * (1 + np.vectorize(erf)(zz / math.sqrt(2))); phi = np.exp(-0.5 * zz ** 2) / math.sqrt(2 * math.pi)
    return (m_ - f) * Phi + s * phi
def next_batch(X, y, rng, n):
    X, y, picks, info = list(X), list(y), [], None
    for _ in range(n):
        pred, info = fit(X, y); f = max(pred(np.array(X))[0])
        C = [rand_x(rng) for _ in range(6000)]
        for xb in sorted(range(len(X)), key=lambda i: -y[i])[:5]:  # also small changes of the best settings
            for _ in range(400):
                x = np.array(X[xb]).copy(); j = rng.integers(0, DIM, 2)
                for jj in j: x[jj] = 1 - x[jj] if jj < len(SW) else np.clip(x[jj] + rng.normal(0, 0.15), 0, 1)
                C.append(to_x(to_p(x)))
        C = np.array(C); mm, ss = pred(C); x = C[int(np.argmax(ei(mm, ss, f)))]
        picks.append(to_p(x)); X.append(x); y.append(float(pred(x[None])[0][0]))  # kriging believer
    return picks, info

def main():
    print(f"{METHOD} seed {K}: up to {TRIES} settings, budget ${BUDGET:.2f}")
    starts = seq_settings(K, NSTART if METHOD == "bo" else TRIES)
    T = [(f"s{i + 1:02d}", p) for i, p in enumerate(starts[:NSTART])]
    if not evaluate(T): return report(T, [])
    info = []
    if METHOD == "rand":
        for i in range(NSTART, TRIES, 8):
            nxt = [(f"s{j + 1:02d}", starts[j]) for j in range(i, min(i + 8, TRIES))]
            if not evaluate(nxt): break
            T += nxt
    else:
        rng = np.random.default_rng(20261205 + K)
        done_bo = [r["params"] for r in (rp.rd(OUT) if os.path.exists(OUT) else []) if r["sid"].startswith("b")]  # resume: earlier BO picks, in order
        seen = []
        for p in done_bo:
            if key(p) not in [key(q) for q in seen]: seen.append(p)
        T += [(f"b{i + 1:02d}", p) for i, p in enumerate(seen)]
        while len(T) < TRIES:
            T = [(sid, p) for sid, p in T if score_of(p) is not None]  # a setting with missing answers is left out
            X = [to_x(p) for _, p in T]; y = [score_of(p) for _, p in T]
            picks, hp = next_batch(X, y, rng, min(BATCH, TRIES - len(T))); info.append(hp)
            nxt = [(f"b{len(T) - NSTART + j + 1:02d}", p) for j, p in enumerate(picks)]
            if not evaluate(nxt): break
            T += nxt
    report(T, info)

def report(T, info):
    sc = [(sid, p, score_of(p)) for sid, p in T]; sc = [x for x in sc if x[2] is not None]
    best = -1; L_ = [f"# Step C, {METHOD} seed {K} ({rp.LABEL}): {len(sc)} settings, 56 tuning questions", "",
                     f"Spent in this run about ${spent_here():.2f} (reused answers are free). GP hyperparameters per batch "
                     f"(switch length-scale, other length-scale, noise): {info}", "",
                     "| Try | Setting | Score | Best so far | " + " | ".join(SW + [c for c, *_ in CONT] + [c for c, *_ in INTS]) + " |",
                     "|---|---|---|---|" + "---|" * DIM]
    for i, (sid, p, s) in enumerate(sc):
        best = max(best, s)
        L_.append(f"| {i + 1} | {sid} | {s:.3f} | {best:.3f} | " + " | ".join(str(p[k]) for k in SW + [c for c, *_ in CONT] + [c for c, *_ in INTS]) + " |")
    open(os.path.join(H, f"bench3_bo_results{rp.TAG}.md"), "w").write("\n".join(L_) + "\n"); print("\n".join(L_))
if __name__ == "__main__": main()
