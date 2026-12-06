"""Stronger BO variants on the same simulator as sim.py.
ard: sklearn GP, Matern 5/2 with one length-scale per knob (ARD), known noise, EI.
rf:  random-forest surrogate (mean and spread across trees), EI (SMAC style).
Candidates for both: 4000 random settings + 2000 small changes (1-3 knobs) of the 5 best measured. Batches of 5 (kriging believer)."""
import os, sys, json, random
import numpy as np
from multiprocessing import Pool
ARGS = sys.argv[1:]
sys.argv = [sys.argv[0]]
import sim as S
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, ConstantKernel as Ck, WhiteKernel
from sklearn.ensemble import RandomForestRegressor
from scipy.stats import norm
Bo, L = S.Bo, S.L
D = Bo.DIM; NSW = len(Bo.SW)

def cands(Xs, ys, rng, rnd):
    C = [Bo.to_x(L.rand_p(rnd)) for _ in range(4000)]
    top = np.argsort(ys)[-5:]
    for _ in range(2000):
        x = np.array(Xs[rng.choice(top)]).copy()
        for j in rng.choice(D, rng.integers(1, 4), replace=False):
            x[j] = 1 - x[j] if j < NSW else np.clip(x[j] + rng.normal(0, 0.15), 0, 1)
        C.append(Bo.to_x(Bo.to_p(x)))
    return np.array(C)

def surrogate(kind, X, y, noise, seed):
    X, y = np.array(X), np.array(y); mu, sd = y.mean(), y.std() or 1
    if kind == "ard":
        k = Ck(1.0, (1e-2, 1e2)) * Matern(length_scale=np.ones(D), length_scale_bounds=(0.05, 20), nu=2.5) + WhiteKernel((noise / sd) ** 2, "fixed")
        g = GaussianProcessRegressor(k, normalize_y=False, n_restarts_optimizer=2, random_state=seed).fit(X, (y - mu) / sd)
        return lambda C: tuple(v * sd + (mu if i == 0 else 0) for i, v in enumerate(g.predict(C, return_std=True)))
    f = RandomForestRegressor(200, min_samples_leaf=2, max_features=0.6, random_state=seed).fit(X, y)
    def pr(C):
        P = np.stack([t.predict(C) for t in f.estimators_]); return P.mean(0), P.std(0) + 1e-6
    return pr

def run(args):
    seed, lam, qx, kind, N = args
    rng = np.random.default_rng(seed); rnd = random.Random(seed)
    pool = [Bo.to_x(L.rand_p(rnd)) for _ in range(N)]
    Xs = pool[:10]; ys = list(S.obj(S.measure(np.array(Xs), rng, qx), lam))
    if kind == "rand":
        ys += list(S.obj(S.measure(np.array(pool[10:]), rng, qx), lam)); Xs = pool
    noise = float(np.std([S.obj(S.measure(np.array([pool[0]]), np.random.default_rng(s), qx), lam)[0] for s in range(200)]))
    while len(Xs) < N:
        Xb, yb, picks = list(Xs), list(ys), []
        for _ in range(5):
            pr = surrogate(kind, Xb, yb, noise, seed + len(Xb)); C = cands(Xb, yb, rng, rnd)
            m, s = pr(C); f = max(pr(np.array(Xb))[0]); z = (m - f) / s; ei = (m - f) * norm.cdf(z) + s * norm.pdf(z)
            x = C[int(np.argmax(ei))]; picks.append(x); Xb.append(x); yb.append(float(pr(x[None])[0][0]))
        ys += list(S.obj(S.measure(np.array(picks), rng, qx), lam)); Xs += picks
    T = S.obj(S.truth(np.array(Xs)), lam); pick = int(np.argmax(ys))
    top3 = list(np.argsort(ys)[-3:]); re = S.obj(S.measure(np.array([Xs[i] for i in top3]), rng, 2.93), lam)  # top 3 re-tested on ~586 fresh questions
    rpick = top3[int(np.argmax(re))]
    return dict(seed=seed, method=kind, true_pick=float(T[pick]), true_best_tried=float(T.max()), true_retest=float(T[rpick]))

if __name__ == "__main__":
    kind, lam, qx, n = ARGS[0], float(ARGS[1]), float(ARGS[2]), int(ARGS[3]); N = int(ARGS[4]) if len(ARGS) > 4 else 40
    with Pool(os.cpu_count()) as p: res = p.map(run, [(s, lam, qx, kind, N) for s in range(1000, 1000 + n)]); rres = p.map(run, [(s, lam, qx, "rand", N) for s in range(1000, 1000 + n)])
    base = {r["seed"]: r for r in rres}
    b = np.array([r["true_pick"] for r in res]); r_ = np.array([base[r["seed"]]["true_pick"] for r in res])
    tb = np.mean([r["true_best_tried"] for r in res]); rb = np.mean([r["true_best_tried"] for r in rres])
    bt = np.array([r["true_retest"] for r in res]); rt = np.array([base[r["seed"]]["true_retest"] for r in res])
    json.dump(res, open(f"/tmp/claude-0/sim/res2_{kind}_{ARGS[1]}_{qx}_{N}.json", "w"))
    print(f"{kind} N={N} lam={lam} qx={qx}: BO pick {b.mean():.3f} (best tried {tb:.3f}) random pick {r_.mean():.3f} | BO better in {np.mean(b > r_) * 100:.0f}% of {n} | mean diff {np.mean(b - r_):+.3f} || best tried BO {tb:.3f} rand {rb:.3f} || RETEST TOP3: BO {bt.mean():.3f} rand {rt.mean():.3f}, BO better in {np.mean(bt > rt) * 100:.0f}%, diff {np.mean(bt - rt):+.3f}", flush=True)
