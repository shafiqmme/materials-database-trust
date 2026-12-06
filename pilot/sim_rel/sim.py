"""Simulated BO vs random on a stand-in for the real problem.
Truth: an extra-trees model fitted to the 315 real settings, predicting each question kind's accuracy from the setting.
A 'measurement' of a setting draws each kind's score as binomial(n_k * QX, truth_k) / (n_k * QX), where n_k is the number of
tuning questions of that kind and QX scales the questions (QX=1: 200 questions as in the real run).
Both methods start from the same 10 random settings, then make 30 more tries (40 total). Final pick: highest measured score.
Reported: the TRUE score of each method's final pick, per seed."""
import os, sys, json, io, contextlib, random
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/materials-database-trust/pilot")
ARGS = sys.argv[1:]; sys.argv = ["run_pilot.py", "--check"]
os.environ.setdefault("PILOT_MODEL", "bedrock/google.gemma-4-31b"); os.environ.setdefault("PILOT_RUN", "relbo1-p6-land2-hard3")
with contextlib.redirect_stdout(io.StringIO()): import bench3_bo as Bo
from sklearn.ensemble import ExtraTreesRegressor
L, V = Bo.L, Bo.V
X = np.load("" + os.path.dirname(os.path.abspath(__file__)) + "/simX.npy"); ACC = np.load("" + os.path.dirname(os.path.abspath(__file__)) + "/simAcc.npy"); KINDS = json.load(open("" + os.path.dirname(os.path.abspath(__file__)) + "/simKinds.json"))
NK = np.array([sum(q["kind"] == k for q in V.TUNE) for k in KINDS])
ET = ExtraTreesRegressor(n_estimators=300, min_samples_leaf=2, random_state=0).fit(X, ACC)

def obj(acc, lam):
    acc = np.atleast_2d(acc)
    if lam == "min": return acc.min(1)
    return acc.mean(1) - lam * acc.std(1)
def truth(xs): return np.clip(ET.predict(np.atleast_2d(xs)), 0, 1)
def measure(xs, rng, qx):
    t = truth(xs); n = np.maximum(1, np.round(NK * qx)).astype(int)
    return rng.binomial(n, t) / n

def run(args):
    seed, lam, qx, method, xi = args
    rng = np.random.default_rng(seed); rnd = random.Random(seed)
    pool = [Bo.to_x(L.rand_p(rnd)) for _ in range(40)]
    Xs = pool[:10]; ys = list(obj(measure(np.array(Xs), rng, qx), lam))
    if method == "rand":
        Xs = pool; ys += list(obj(measure(np.array(pool[10:]), rng, qx), lam))
    else:
        noise = float(np.std([obj(measure(np.array([pool[0]]), np.random.default_rng(s), qx), lam)[0] for s in range(200)]))
        Bo.KN, Bo.NOISE_SD = True, max(noise, 0.01)
        while len(Xs) < 40:
            picks, _ = Bo.next_batch(Xs, ys, rng, 5)
            px = [Bo.to_x(p) for p in picks]
            if xi:  # one random setting per batch for exploration
                px[-1] = Bo.to_x(L.rand_p(rnd))
            ys += list(obj(measure(np.array(px), rng, qx), lam)); Xs += px
    T = obj(truth(np.array(Xs)), lam)
    pick = int(np.argmax(ys))
    return dict(seed=seed, lam=lam, qx=qx, method=method, xi=xi, true_pick=float(T[pick]), true_best_tried=float(T.max()),
                curve=[float(T[int(np.argmax(ys[:i]))]) for i in range(1, 41)])

if __name__ == "__main__":
    lam = ARGS[0]; lam = lam if lam == "min" else float(lam); qx = float(ARGS[1]); nseed = int(ARGS[2]); xi = int(ARGS[3]) if len(ARGS) > 3 else 0
    jobs = [(s, lam, qx, m, xi if m == "bo" else 0) for s in range(1000, 1000 + nseed) for m in ("bo", "rand")]
    with Pool(os.cpu_count()) as p: res = p.map(run, jobs)
    out = f"/tmp/claude-0/sim/res_{ARGS[0]}_{qx}_{xi}.json"; json.dump(res, open(out, "w"))
    b = np.array([r["true_pick"] for r in res if r["method"] == "bo"]); r_ = np.array([r["true_pick"] for r in res if r["method"] == "rand"])
    # truth-space reference: how rare is the top among random settings
    rr = random.Random(5); S = np.array([Bo.to_x(L.rand_p(rr)) for _ in range(20000)]); TS = obj(truth(S), lam); best = TS.max()
    print(f"lam={lam} qx={qx} xi={xi}: BO pick {b.mean():.3f} random pick {r_.mean():.3f} | BO better in {np.mean(b > r_ + 1e-9) * 100:.0f}% of {nseed} seeds, tie {np.mean(abs(b - r_) < 1e-9) * 100:.0f}% | mean diff {np.mean(b - r_):+.3f} | random space: best {best:.3f}, within 0.05: {np.mean(TS >= best - 0.05) * 100:.1f}%", flush=True)
