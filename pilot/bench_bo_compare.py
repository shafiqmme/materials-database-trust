"""BO vs random search on the tuning questions: 5 paired repeats, 50 settings per method per repeat.

Repeat k: BO run bo{k} (seed 20261205 + k - 1; the first run is named "bo") and random run rand{k} (seed 20261299 + k - 1; the first
is "rand"). Within a repeat both methods share the same 10 random starting settings (from the BO run), then BO chooses 40 settings
and random search draws 40 at random. BO's 3 repeat asks are left out. No model calls: reads bench_bo_answers-gemma-{bo,rand}{k}.jsonl.
Compares (1) best score so far and (2) how good the 40 chosen settings are, which still shows learning when the best-so-far curves
are flat. Writes bench_bo_compare.md and bench_bo_compare.png."""
import os, sys, io, contextlib, collections
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench_bo as BB

def scores(path, keep):
    S = collections.OrderedDict()
    if not os.path.exists(path): return S
    for r in BB.rp.rd(path): S.setdefault(r["sid"], []).append(r)
    return collections.OrderedDict((sid, BB.score(rows, rows[0]["params"])[0]) for sid, rows in S.items() if len(rows) == len(BB.B.TUNE) and keep(sid))

def first(curve, t): i = int(np.argmax(curve >= t)); return i + 1 if curve[i] >= t else None
R = []
for k in range(1, 6):
    sfx = "" if k == 1 else str(k)
    bo = scores(os.path.join(H, f"bench_bo_answers-gemma-bo{sfx}.jsonl"), lambda s: not s.startswith("r_"))
    rd = scores(os.path.join(H, f"bench_bo_answers-gemma-rand{sfx}.jsonl"), lambda s: s.startswith("x"))
    start = [v for s, v in bo.items() if s.startswith("s")]; bp = [v for s, v in bo.items() if s.startswith("b")]; rp_ = list(rd.values())
    if len(start) < 10 or len(bp) < 40 or len(rp_) < 40: print(f"repeat {k}: incomplete ({len(start)} starts, {len(bp)} BO, {len(rp_)} random); left out"); continue
    R.append(dict(k=k, start=start, bo=bp, rd=rp_, cb=np.maximum.accumulate(start + bp), cr=np.maximum.accumulate(start + rp_)))

L = [f"# BO vs random search (Gemma, {len(BB.B.TUNE)} tuning questions): {len(R)} paired repeats, 50 settings per method each", "",
     "Each repeat: the same 10 random starting settings for both methods, then 40 chosen by BO or drawn at random.", "",
     "| repeat | best of the 10 starts | BO: best of 50 | random: best of 50 | BO: settings to reach 0.99 | random: settings to reach 0.99 | "
     "BO's 40: mean | random's 40: mean | BO's 40: at or above 0.99 | random's 40: at or above 0.99 |", "|---" * 10 + "|"]
for r in R:
    L.append(f"| {r['k']} | {max(r['start']):.3f} | {r['cb'][-1]:.3f} | {r['cr'][-1]:.3f} | {first(r['cb'], 0.99) or 'never'} | {first(r['cr'], 0.99) or 'never'} | "
             f"{np.mean(r['bo']):.3f} | {np.mean(r['rd']):.3f} | {sum(v >= 0.99 for v in r['bo'])} | {sum(v >= 0.99 for v in r['rd'])} |")
if R:
    d = np.array([np.mean(r["bo"]) - np.mean(r["rd"]) for r in R]); wins = int((d > 0).sum())
    hb, hr = [first(r["cb"], 0.99) for r in R], [first(r["cr"], 0.99) for r in R]
    L += ["", "## Summary over repeats", "",
          f"- BO's 40 settings scored higher on average than random's 40 in {wins} of {len(R)} repeats; mean difference {d.mean():+.3f} "
          f"(smallest {d.min():+.3f}, largest {d.max():+.3f}). Chance of {wins} or more wins out of {len(R)} if neither method were better "
          f"(sign test, one-sided): {sum(__import__('math').comb(len(R), j) for j in range(wins, len(R) + 1)) / 2 ** len(R):.3f}.",
          f"- Reached 0.99 within 50 settings: BO in {sum(h is not None for h in hb)} of {len(R)} repeats, random search in {sum(h is not None for h in hr)} of {len(R)}.",
          f"- Best of 50, mean over repeats: BO {np.mean([r['cb'][-1] for r in R]):.3f}, random search {np.mean([r['cr'][-1] for r in R]):.3f}.",
          f"- Settings at or above 0.99 among the 40 chosen, total over repeats: BO {sum(sum(v >= 0.99 for v in r['bo']) for r in R)} of {40 * len(R)}, "
          f"random search {sum(sum(v >= 0.99 for v in r['rd']) for r in R)} of {40 * len(R)}."]
open(os.path.join(H, "bench_bo_compare.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
x = np.arange(1, 51); fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for r in R: ax[0].plot(x, r["cr"], color="#888", lw=0.8, alpha=0.6); ax[0].plot(x, r["cb"], color="#c0392b", lw=0.8, alpha=0.6)
if R:
    ax[0].plot(x, np.mean([r["cr"] for r in R], 0), color="#555", lw=2.2, label=f"random search (mean of {len(R)})")
    ax[0].plot(x, np.mean([r["cb"] for r in R], 0), color="#c0392b", lw=2.2, label=f"BO (mean of {len(R)})")
ax[0].axvline(10.5, color="k", ls=":", lw=1); ax[0].set(xlabel="settings tried", ylabel="best tuning score so far", title="Best so far (thin: each repeat)")
ax[0].legend(fontsize=8, loc="lower right")
for i, r in enumerate(R):
    ax[1].scatter(np.full(40, i + 0.85) + np.random.default_rng(i).uniform(-0.08, 0.08, 40), r["rd"], color="#888", s=10, marker="x")
    ax[1].scatter(np.full(40, i + 1.15) + np.random.default_rng(i + 9).uniform(-0.08, 0.08, 40), r["bo"], color="#c0392b", s=10)
    ax[1].hlines([np.mean(r["rd"]), np.mean(r["bo"])], [i + 0.72, i + 1.02], [i + 0.98, i + 1.28], colors=["#333", "#7b241c"], lw=2)
ax[1].set(xticks=range(1, len(R) + 1), xlabel="repeat (grey: random's 40, red: BO's 40; bars = means)", ylabel="tuning score", title="The 40 chosen settings")
fig.tight_layout(); fig.savefig(os.path.join(H, "bench_bo_compare.png"), dpi=150)
