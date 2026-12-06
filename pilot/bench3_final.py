"""Step 5: final check on the v3 hard3 TEST questions (never used for tuning).
Three settings in the bigger search space: the old prompt, BO's pick from v2, and the best setting found on v3 (known-noise BO,
seed 5, chosen by the GP's predicted mean; 0.950 on all 200 tuning questions). Paired bootstrap within question kinds.
Stops before the spend passes FINAL_BUDGET dollars (default 3.50). Writes bench3_final_answers{TAG}.jsonl and bench3_final_results{TAG}.md."""
import os, sys, io, json, time, collections, contextlib
import numpy as np
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench3_land as L
rp, V = L.rp, L.V
QS = V.TEST
OUT = os.path.join(H, f"bench3_final_answers{rp.TAG}.jsonl")
BUDGET = float(os.environ.get("FINAL_BUDGET", "3.50"))
MODEL = rp.TAG.split("-")[1]
BEST_SRC = os.path.join(H, f"bench3_recheck_answers-{MODEL}-recheck3-land2-hard3.jsonl")
BEST = next(r["params"] for r in rp.rd(BEST_SRC) if r["sid"] == "bo5@20-gp")
SETS = [("old", L.REF["old"]), ("bo_v2", L.REF["bo_v2"]), ("best_v3", BEST)]

def done():
    D = collections.defaultdict(dict)
    if os.path.exists(OUT):
        for r in rp.rd(OUT):
            if "answer" in r: D[r["sid"]][r["n"]] = r
    return D
def spent(): return sum((r.get("usage") or {}).get("cost") or 0 for r in rp.rd(OUT)) if os.path.exists(OUT) else 0.0

def run_part(job):
    sid, p, qs = job
    rp.SYSTEM = L.system(p); rp.TEMP = p["temp"]; rows = []
    for q in qs:
        for t in range(3):
            try: a, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{V.context(q, p)}"); rows.append({"sid": sid, "params": p, "n": q["n"], "answer": a, "usage": u}); break
            except SystemExit as e: return sid, rows, str(e)[:200]
            except Exception as e: err = str(e)[:200]; time.sleep(10)
        else: return sid, rows, err
        time.sleep(0.5)
    return sid, rows, None

def main():
    for _ in range(2):
        D = done(); jobs = []
        for sid, p in SETS:
            miss = [q for q in QS if q["n"] not in D[sid]]
            for i in range(0, len(miss), 100): jobs.append((sid, p, miss[i:i + 100]))  # parts of 100 questions, in parallel
        if not jobs: break
        need = sum(len(j[2]) for j in jobs) * 0.0013
        if spent() + need > BUDGET: print(f"stopping: spent ${spent():.2f}, the rest could pass ${BUDGET:.2f}"); break
        with ProcessPoolExecutor(min(8, len(jobs)), mp_context=mp.get_context("fork")) as ex:
            for sid, rows, err in ex.map(run_part, jobs):
                with open(OUT, "a") as fo:
                    for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + "\n")
                if err: print(sid, "stopped:", err)
                if err and "cost above" in err: raise SystemExit(err)
    report()

def report():
    D = done(); ok = {}
    for sid, p in SETS:
        ok[sid] = {n: V.check(V.QN[n], r["answer"], r["params"]) for n, r in D[sid].items()}
    common = sorted(set.intersection(*(set(ok[s]) for s, _ in SETS)))
    kinds = collections.defaultdict(list)
    for n in common: kinds[ok["old"][n][0]].append(n)
    def sc(s, sel): return np.mean([np.mean([ok[s][n][1] for n in sel[k]]) for k in sel])
    L_ = [f"# Final check on the v3 hard3 test questions ({rp.LABEL}): {len(common)} of {len(QS)} questions answered by all three settings", "",
          f"Spent about ${spent():.2f}. Score = average over kinds of the share answered right.", "",
          "| Kind | " + " | ".join(s for s, _ in SETS) + " |", "|---|" + "---|" * len(SETS)]
    for k in sorted(kinds): L_.append(f"| {k} | " + " | ".join(f"{sum(ok[s][n][1] for n in kinds[k])}/{len(kinds[k])}" for s, _ in SETS) + " |")
    L_.append("| **score** | " + " | ".join(f"{sc(s, kinds):.3f}" for s, _ in SETS) + " |")
    rng = np.random.default_rng(1); L_ += ["", "Paired bootstrap (10,000 resamples of the questions within each kind):"]
    for a, b in (("bo_v2", "old"), ("best_v3", "old"), ("best_v3", "bo_v2")):
        ds = []
        for _ in range(10000):
            sel = {k: list(rng.choice(v, len(v))) for k, v in kinds.items()}; ds.append(sc(a, sel) - sc(b, sel))
        ds = np.array(ds); lo, hi = np.percentile(ds, [2.5, 97.5])
        L_.append(f"- {a} minus {b}: {sc(a, kinds) - sc(b, kinds):+.3f} (95% interval {lo:+.3f} to {hi:+.3f}; share of resamples at or below 0: {(ds <= 0).mean():.3f})")
    open(os.path.join(H, f"bench3_final_results{rp.TAG}.md"), "w").write("\n".join(L_) + "\n"); print("\n".join(L_))
if __name__ == "__main__": main()
