"""After the BO run: which knobs matter? Fits a Gaussian process with one learned length-scale per knob (ARD) to all settings
tried in bench_bo (repeats included), by maximising the marginal likelihood from many starting points. A short length-scale
means the score changes a lot when that knob changes; a long one means the knob barely matters. Also reports a leave-one-out
check of how well the model predicts settings it has not seen. No model calls; reads bench_bo_answers{TAG}.jsonl.
Writes bench_bo_ard{TAG}.md."""
import os, sys, io, contextlib, collections
import numpy as np
from scipy.optimize import minimize
ARGS = sys.argv[1:]  # read before the imports below, which add to sys.argv
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench_bo as BB
KN = BB.SW + ["temp"]

def data(path):
    S = collections.OrderedDict()
    for r in BB.rp.rd(path): S.setdefault(r["sid"], []).append(r)
    X, y = [], []
    for sid, rows in S.items():
        if len(rows) == len(BB.B.TUNE): p = rows[0]["params"]; X.append(BB.to_x(p)); y.append(BB.score(rows, p)[0])
    return np.array(X), np.array(y)

def nll(th, X, y):  # th = log of (length-scales..., signal sd, noise sd); constant mean = data mean
    ls, sf, sn = np.exp(th[:-2]), np.exp(th[-2]), np.exp(th[-1])
    d = (X[:, None, :] - X[None, :, :]) / ls; K = sf ** 2 * np.exp(-0.5 * (d ** 2).sum(-1)) + (sn ** 2 + 1e-8) * np.eye(len(X))
    try: L = np.linalg.cholesky(K)
    except np.linalg.LinAlgError: return 1e10
    r = y - y.mean(); a = np.linalg.solve(L.T, np.linalg.solve(L, r))
    return 0.5 * r @ a + np.log(np.diag(L)).sum() + 0.5 * len(y) * np.log(2 * np.pi)

def fit(X, y, seed=0):
    rng = np.random.default_rng(seed); best = None; sdy = y.std() or 1e-3
    lo = np.r_[[np.log(0.05)] * X.shape[1], np.log(sdy * 0.05), np.log(1e-4)]; hi = np.r_[[np.log(50)] * X.shape[1], np.log(sdy * 5), np.log(sdy * 2)]
    for _ in range(40):
        r = minimize(nll, rng.uniform(lo, hi), args=(X, y), method="L-BFGS-B", bounds=list(zip(lo, hi)))
        if best is None or r.fun < best.fun: best = r
    return best.x

def predict(th, X, y, Xs):
    ls, sf, sn = np.exp(th[:-2]), np.exp(th[-2]), np.exp(th[-1])
    k = lambda A, C: sf ** 2 * np.exp(-0.5 * (((A[:, None, :] - C[None, :, :]) / ls) ** 2).sum(-1))
    K = k(X, X) + sn ** 2 * np.eye(len(X)); return y.mean() + k(Xs, X) @ np.linalg.solve(K, y - y.mean())

def main(path=BB.OUT, out=None):
    X, y = data(path); print(len(y), "settings with all answers")
    th = fit(X, y); ls = np.exp(th[:-2])
    loo = np.array([predict(fit(np.delete(X, i, 0), np.delete(y, i), seed=i)[:], np.delete(X, i, 0), np.delete(y, i), X[i:i + 1])[0] for i in range(len(y))])
    r2 = 1 - ((loo - y) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    L = [f"# Which knobs matter: GP with learned length-scales (ARD), {len(y)} settings from bench_bo", "",
         "Inputs: switches 0/1, temperature 0 to 1. Short length-scale = the knob matters; long (near the upper bound 50) = it barely does.",
         f"Fitted signal sd {np.exp(th[-2]):.3f}, noise sd {np.exp(th[-1]):.3f} (score units). Leave-one-out R² = {r2:.2f} "
         f"(how well the model predicts a setting it was not fitted on; 1 = perfect, 0 = no better than the mean).", "",
         "Effect = the model's predicted score with the knob on minus off (temperature: 0.9 minus 0.1), averaged over 4000 random settings of the other knobs.", "",
         "| knob | length-scale | effect on score |", "|---|---|---|"]
    rng = np.random.default_rng(1); C = np.array([BB.rand_x(rng) for _ in range(4000)])
    for i in np.argsort(ls):
        a, b = C.copy(), C.copy(); a[:, i], b[:, i] = (0.9, 0.1) if KN[i] == "temp" else (1, 0)
        L.append(f"| {KN[i]} | {ls[i]:.2f} | {np.mean(predict(th, X, y, a) - predict(th, X, y, b)):+.3f} |")
    out = out or os.path.join(H, f"bench_bo_ard{BB.rp.TAG}.md"); open(out, "w").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__": main(*ARGS)
