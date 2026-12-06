"""Final check of the reliability run: each run's best setting (highest reliability on the 200 tuning questions within its
first 40 tries; the earliest if tied), for BO and random search, seeds 1-4, scored on the v3 hard3 TEST questions (never
used for tuning). Score = reliability (mean minus standard deviation of the per-kind accuracies) and the average.
Answers that already exist for a setting are reused. Stops before the spend passes RELFINAL_BUDGET dollars (default 7.50).
Writes bench3_relfinal_answers{TAG}.jsonl and bench3_relfinal_results{TAG}.md."""
import os, sys, io, json, time, collections, contextlib
import numpy as np
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench3_bo as Bo
L, V, rp = Bo.L, Bo.V, Bo.rp
QS = V.TEST
OUT = os.path.join(H, f"bench3_relfinal_answers{rp.TAG}.jsonl")
BUDGET = float(os.environ.get("RELFINAL_BUDGET", "7.50"))
PER_ANSWER = 0.00135
MODEL = rp.TAG.split("-")[1]
TRIES = 40

def best_of(m, k):  # (sid, params, tuning reliability) of the run's best within its first TRIES tries
    f = os.path.join(H, f"bench3_rel_results-{MODEL}-rel{m}{k}-p6-land2-hard3.md")
    rows = [l.split("|") for l in open(f) if l.startswith("| ") and l.split("|")[1].strip().isdigit()][:TRIES]
    c = max(rows, key=lambda c: (float(c[3]), -int(c[1])))
    sid = c[2].strip(); P = {}
    for src in (f"bench3_rel_answers-{MODEL}-rel{m}{k}-p6-land2-hard3.jsonl", f"bench3_rel_answers-{MODEL}-relstart{k}-p6-land2-hard3.jsonl"):
        p = os.path.join(H, src)
        if os.path.exists(p):
            for r in rp.rd(p): P.setdefault(r["sid"], r["params"])
    return sid, P[sid], float(c[3])
SETS = [(f"{m}{k}", *best_of(m, k)) for m in ("bo", "rand") for k in (1, 2, 3, 4)]

def done():
    D = collections.defaultdict(dict)
    if os.path.exists(OUT):
        for r in rp.rd(OUT):
            if "answer" in r: D[Bo.key(r["params"])][r["n"]] = r
    return D
def spent(): return sum((r.get("usage") or {}).get("cost") or 0 for r in rp.rd(OUT)) if os.path.exists(OUT) else 0.0

def run_part(job):
    lab, p, qs = job
    rp.SYSTEM = L.system(p); rp.TEMP = p["temp"]; rows = []
    for q in qs:
        for t in range(3):
            try: a, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{V.context(q, p)}"); rows.append({"sid": lab, "params": p, "n": q["n"], "answer": a, "usage": u}); break
            except SystemExit as e: return lab, rows, str(e)[:200]
            except Exception as e: err = str(e)[:200]; time.sleep(10)
        else: return lab, rows, err
    return lab, rows, None

def main():
    for _ in range(2):
        D = done(); jobs, seen = [], set()
        for lab, sid, p, _ in SETS:
            k = Bo.key(p)
            if k in seen: continue
            seen.add(k); miss = [q for q in QS if q["n"] not in D[k]]
            for i in range(0, len(miss), 75): jobs.append((lab, p, miss[i:i + 75]))
        if not jobs: break
        need = sum(len(j[2]) for j in jobs) * PER_ANSWER
        if spent() + need > BUDGET: print(f"stopping: spent ${spent():.2f}, the rest could pass ${BUDGET:.2f}"); break
        with ProcessPoolExecutor(min(8, len(jobs)), mp_context=mp.get_context("fork")) as ex:
            for lab, rows, err in ex.map(run_part, jobs):
                with open(OUT, "a") as fo:
                    for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + "\n")
                if err: print(lab, "stopped:", err)
                if err and "cost above" in err: raise SystemExit(err)
    report()

def report():
    D = done(); res = {}
    L_ = [f"# Reliability run, final check on the {len(QS)} v3 hard3 test questions ({rp.LABEL})", "",
          f"Spent about ${spent():.2f}. Each run's best setting within its first {TRIES} tries (by reliability on the 200 tuning questions).", "",
          "| Run | Setting | Reliability on tuning | Reliability on test | Average on test | Answers |", "|---|---|---|---|---|---|"]
    for lab, sid, p, rt in SETS:
        rows = [r for n, r in D[Bo.key(p)].items()]
        A = collections.defaultdict(list)
        for r in rows: kk, ok = V.check(V.QN[r["n"]], r["answer"], r["params"]); A[kk].append(ok)
        acc = np.array([np.mean(v) for v in A.values()]) if A else np.array([np.nan])
        full = len(rows) >= len(QS)
        rel, avg = (float(acc.mean() - acc.std()), float(acc.mean())) if full else (None, None)
        res[lab] = rel
        L_.append(f"| {lab} | {sid} | {rt:.3f} | {'' if rel is None else f'{rel:.3f}'} | {'' if avg is None else f'{avg:.3f}'} | {len(rows)} |")
    bo = [res.get(f"bo{k}") for k in (1, 2, 3, 4)]; ra = [res.get(f"rand{k}") for k in (1, 2, 3, 4)]
    if None not in bo + ra:
        d = [b - r for b, r in zip(bo, ra)]
        L_ += ["", f"Mean reliability on test: BO {np.mean(bo):.3f}, random {np.mean(ra):.3f}. Per seed BO minus random: "
               + ", ".join(f"{x:+.3f}" for x in d) + f"; BO better in {sum(x > 0 for x in d)} of 4."]
    open(os.path.join(H, f"bench3_relfinal_results{rp.TAG}.md"), "w").write("\n".join(L_) + "\n"); print("\n".join(L_))
if __name__ == "__main__": main()
