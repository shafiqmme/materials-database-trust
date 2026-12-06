"""Reliability run: BO vs random search on v3 (hard3 questions, "rules" split into four switches, 6-decimal energy above hull),
every setting scored on all tuning questions (about 200). Objective: reliability = mean minus standard deviation of the
per-kind accuracies (lambda 1, fixed before the run).

Run names: "relstartK-..." (the seed's 10 shared random starts), "relboK-..." (40 BO picks after the starts) or
"relrandK-..." (40 more random settings), K = 1..4; the name must also contain "p6-land2-hard3".
Run the starts first; BO and random runs then reuse the starts' answers (any answers already paid for, in any
bench3_rel_answers file of this model, are reused, never paid twice).
BO: Gaussian process with the measured noise of a 200-question reliability score (sd 0.04), expected improvement, batches of 5.
Stops before the spend of this run passes REL_BUDGET dollars (default: $3.00 for starts, $9.80 for BO or random).
Writes bench3_rel_answers{TAG}.jsonl and bench3_rel_results{TAG}.md."""
import os, sys, io, re, json, time, glob, random, collections, contextlib
import numpy as np
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench3_bo as Bo
L, V, rp = Bo.L, Bo.V, Bo.rp
RUN = os.environ.get("PILOT_RUN", "")
m = re.match(r"rel(start|bo|rand)(\d)", RUN)
PART, K = (m.group(1), int(m.group(2))) if m else ("start", 1)
QS = V.TUNE; QN = {q["n"] for q in QS}
NSTART, NMORE, BATCH = 10, int(os.environ.get("REL_TRIES", "35")), 5  # 35 after the starts: the measured cost per answer ($0.00135) keeps the whole run under $90
BUDGET = float(os.environ.get("REL_BUDGET", "3.00" if PART == "start" else "9.80"))
PER_ANSWER = 0.00135  # for the budget pre-check (measured in the starts: about $0.00130)
SEED = 20261210
Bo.KN, Bo.NOISE_SD = True, 0.04
OUT = os.path.join(H, f"bench3_rel_answers{rp.TAG}.jsonl")
MODEL = rp.TAG.split("-")[1]
key = Bo.key

def settings(k, n):  # the seed's random settings in order: the first 10 are the shared starts, the rest random search's
    rnd = random.Random(SEED + k); return [L.rand_p(rnd) for _ in range(n)]
def cache():
    C = collections.defaultdict(dict)
    for f in sorted(glob.glob(os.path.join(H, f"bench3_rel_answers-{MODEL}-*.jsonl"))) + [OUT]:
        if os.path.exists(f):
            for r in rp.rd(f):
                if "answer" in r and r["n"] in QN: C[key(r["params"])][r["n"]] = r
    return C
def spent_here(): return sum((r.get("usage") or {}).get("cost") or 0 for r in rp.rd(OUT)) if os.path.exists(OUT) else 0.0

def kinds(rows):
    A = collections.defaultdict(list)
    for r in rows: k, ok = V.check(V.QN[r["n"]], r["answer"], r["params"]); A[k].append(ok)
    return {k: float(np.mean(v)) for k, v in A.items()}
def reliability(p, C=None):
    rows = list((C or cache())[key(p)].values())
    if len(rows) < len(QS): return None
    a = np.array(list(kinds(rows).values())); return float(a.mean() - a.std())
def average(p, C=None):
    rows = list((C or cache())[key(p)].values())
    return float(np.mean(list(kinds(rows).values()))) if len(rows) >= len(QS) else None

def run_part(job):  # one setting on a slice of the questions
    sid, p, qs = job
    rp.SYSTEM = L.system(p); rp.TEMP = p["temp"]; rows = []
    for q in qs:
        for t in range(3):
            try: a, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{V.context(q, p)}"); rows.append({"sid": sid, "params": p, "n": q["n"], "answer": a, "usage": u}); break
            except SystemExit as e: return sid, rows, str(e)[:200]
            except Exception as e: err = str(e)[:200]; time.sleep(10)
        else: return sid, rows, err
    return sid, rows, None

def evaluate(named):
    for _ in range(2):  # a second pass fills answers a failed call left out
        C = cache(); jobs, seen = [], set()
        for sid, p in named:
            k = key(p)
            if k in seen: continue
            seen.add(k); miss = [q for q in QS if q["n"] not in C[k]]
            for i in range(0, len(miss), 50): jobs.append((sid, p, miss[i:i + 50]))  # slices of 50 questions run in parallel
        if not jobs: return True
        need = sum(len(j[2]) for j in jobs) * PER_ANSWER
        if spent_here() + need > BUDGET: print(f"stopping: spent ${spent_here():.2f} in this run, the next batch could pass ${BUDGET:.2f}"); return False
        with ProcessPoolExecutor(min(6, len(jobs)), mp_context=mp.get_context("fork")) as ex:
            for sid, rows, err in ex.map(run_part, jobs):
                with open(OUT, "a") as fo:
                    for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + "\n")
                if err: print(sid, "stopped:", err)
                if err and "cost above" in err: raise SystemExit(err)
    return True

def main():
    starts = [(f"s{i + 1:02d}", p) for i, p in enumerate(settings(K, NSTART))]
    print(f"{PART} seed {K}: budget ${BUDGET:.2f}, {len(QS)} questions per setting")
    if PART == "start":
        evaluate(starts); return report(starts)
    C = cache()
    if any(len(C[key(p)]) < len(QS) for _, p in starts): raise SystemExit("the starts of this seed are not complete yet: run relstart first")
    T = list(starts)
    if PART == "rand":
        more = settings(K, NSTART + NMORE)[NSTART:]
        for i in range(0, NMORE, 8):
            nxt = [(f"r{NSTART + j + 1:02d}", more[j]) for j in range(i, min(i + 8, NMORE))]
            if not evaluate(nxt): break
            T += nxt
    else:
        rng = np.random.default_rng(SEED + 100 + K)
        prev = []  # resume: earlier BO picks of this run, in order
        for r in (rp.rd(OUT) if os.path.exists(OUT) else []):
            if r["sid"].startswith("b") and key(r["params"]) not in [key(x) for x in prev]: prev.append(r["params"])
        T += [(f"b{i + 1:02d}", p) for i, p in enumerate(prev)]
        while len(T) < NSTART + NMORE:
            C = cache(); T = [(s, p) for s, p in T if reliability(p, C) is not None]
            X = [Bo.to_x(p) for _, p in T]; y = [reliability(p, C) for _, p in T]
            picks, hp = Bo.next_batch(X, y, rng, min(BATCH, NSTART + NMORE - len(T)))
            nxt = [(f"b{len(T) - NSTART + j + 1:02d}", p) for j, p in enumerate(picks)]
            if not evaluate(nxt): break
            T += nxt
    report(T)

def report(T):
    C = cache(); best = -9; cols = Bo.SW + [c for c, *_ in Bo.CONT] + [c for c, *_ in Bo.INTS]
    L_ = [f"# Reliability run, {PART} seed {K} ({rp.LABEL}): {len(QS)} tuning questions per setting", "",
          f"Spent in this run about ${spent_here():.2f} (reused answers are free). Reliability = mean minus standard deviation of the per-kind accuracies.", "",
          "| Try | Setting | Reliability | Average | Best reliability so far | " + " | ".join(cols) + " |", "|---|---|---|---|---|" + "---|" * len(cols)]
    for i, (sid, p) in enumerate(T):
        r, a = reliability(p, C), average(p, C)
        if r is None: continue
        best = max(best, r)
        L_.append(f"| {i + 1} | {sid} | {r:.3f} | {a:.3f} | {best:.3f} | " + " | ".join(str(p[c]) for c in cols) + " |")
    open(os.path.join(H, f"bench3_rel_results{rp.TAG}.md"), "w").write("\n".join(L_) + "\n"); print("\n".join(L_[:8]))
if __name__ == "__main__": main()
