"""BO vs random search on the tuning questions, same budget (50 settings each; the first 10 random settings are shared).
No model calls: reads bench_bo_answers-gemma-bo.jsonl and bench_bo_answers-gemma-rand.jsonl.

Random search was run once (seed 20261299 for its own 40 settings). Its expected best-so-far curve and 95% range come from
1000 simulated random-search runs, each drawing 50 settings with replacement from its 50 scored settings (seed 1). Drawing with
replacement matters: plain reshuffling would put its one lucky 1.000 setting into every simulated run. BO is compared on first asks only (its 3 repeats are left out).
Also compares how good the 40 chosen settings are (BO's picks vs random's), which still shows learning when the best-so-far
curves are flat. Writes bench_bo_compare.md and bench_bo_compare.png."""
import os, sys, io, contextlib, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench_bo as BB

def scores(path, keep):
    S = collections.OrderedDict()
    for r in BB.rp.rd(path): S.setdefault(r["sid"], []).append(r)
    return collections.OrderedDict((sid, BB.score(rows, rows[0]["params"])[0]) for sid, rows in S.items() if len(rows) == len(BB.B.TUNE) and keep(sid))

bo = scores(os.path.join(H, "bench_bo_answers-gemma-bo.jsonl"), lambda s: not s.startswith("r_"))
rd = scores(os.path.join(H, "bench_bo_answers-gemma-rand.jsonl"), lambda s: s.startswith("x"))
start = [v for s, v in bo.items() if s.startswith("s")]; bo_picks = [v for s, v in bo.items() if s.startswith("b")]; rd_picks = list(rd.values())
bo_curve = np.maximum.accumulate(list(bo.values())); pool = np.array(start + rd_picks)
rng = np.random.default_rng(1); sims = np.array([np.maximum.accumulate(rng.choice(pool, 50)) for _ in range(1000)])  # with replacement: a new random run each time
r_mean, r_lo, r_hi = sims.mean(0), np.percentile(sims, 2.5, 0), np.percentile(sims, 97.5, 0)
best = max(pool.max(), bo_curve[-1])

def first(curve, t): i = np.argmax(curve >= t); return int(i) + 1 if curve[i] >= t else None
L = ["# BO vs random search (Gemma, 209 tuning questions, 50 settings each)", "",
     f"Shared start: the same 10 random settings (best {max(start):.3f}, mean {np.mean(start):.3f}). "
     f"Random search: 40 more random settings (best {max(rd_picks):.3f}). BO: 40 settings chosen by BO (best {max(bo_picks):.3f}).", "",
     "## Best score so far", "", "| settings tried | BO | random search: expected | random search: 95% range |", "|---|---|---|---|"]
for n in (10, 15, 20, 25, 30, 40, 50): L.append(f"| {n} | {bo_curve[n - 1]:.3f} | {r_mean[n - 1]:.3f} | {r_lo[n - 1]:.3f} to {r_hi[n - 1]:.3f} |")
L += ["", "## How good the 40 chosen settings are", "", "| | BO's 40 | random's 40 |", "|---|---|---|",
      f"| mean score | {np.mean(bo_picks):.3f} | {np.mean(rd_picks):.3f} |",
      f"| median score | {np.median(bo_picks):.3f} | {np.median(rd_picks):.3f} |",
      f"| settings scoring 0.99 or more | {sum(v >= 0.99 for v in bo_picks)} | {sum(v >= 0.99 for v in rd_picks)} |",
      f"| settings scoring 0.98 or more | {sum(v >= 0.98 for v in bo_picks)} | {sum(v >= 0.98 for v in rd_picks)} |"]
for t in (0.98, 0.99, 1.0):
    hit = (sims >= t).any(1); n = [first(s, t) for s in sims if (s >= t).any()]
    L.append(f"| settings needed to reach {t:.2f} | {first(bo_curve, t) or 'never'} | "
             + (f"{np.median(n):.0f} (median, when reached; reached in {hit.mean():.0%} of simulated runs)" if n else "never") + " |")
# difference in mean quality of the picks: bootstrap 95% range
d = [np.mean(rng.choice(bo_picks, len(bo_picks))) - np.mean(rng.choice(rd_picks, len(rd_picks))) for _ in range(2000)]
L += ["", f"BO's picks minus random's picks, mean score: {np.mean(bo_picks) - np.mean(rd_picks):+.3f} (95% range {np.percentile(d, 2.5):+.3f} to {np.percentile(d, 97.5):+.3f}).",
      f"Random settings at or above 0.99: {sum(pool >= 0.99)} of {len(pool)}."]
open(os.path.join(H, "bench_bo_compare.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
x = np.arange(1, 51); fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
ax[0].fill_between(x, r_lo, r_hi, color="#bbb", alpha=0.5, label="random search, 95% range"); ax[0].plot(x, r_mean, color="#666", label="random search, expected")
ax[0].plot(x, bo_curve, color="#c0392b", lw=2, label="BO"); ax[0].axvline(10.5, color="k", ls=":", lw=1)
ax[0].set(xlabel="settings tried", ylabel="best tuning score so far", title="Best so far"); ax[0].legend(fontsize=8, loc="lower right")
ax[1].scatter(np.arange(11, 51), bo_picks, color="#c0392b", s=18, label="BO's picks"); ax[1].scatter(np.arange(11, 51), rd_picks, color="#666", s=18, marker="x", label="random picks")
ax[1].scatter(np.arange(1, 11), start, color="k", s=18, marker="s", label="shared random start")
ax[1].set(xlabel="setting number", ylabel="tuning score", title="Every setting tried"); ax[1].legend(fontsize=8, loc="lower right")
fig.tight_layout(); fig.savefig(os.path.join(H, "bench_bo_compare.png"), dpi=150)
