"""Step C2: each step C run's chosen setting (its best score on the 56 questions; the earliest one if tied), plus the old prompt
and BO's pick from v2, re-scored on all tuning questions of v3 hard3. Answers that already exist are reused, never paid twice.
Stops before the spend of this run passes C2_BUDGET dollars (default 2.50).
Writes bench3_recheck_answers{TAG}.jsonl and bench3_recheck_results{TAG}.md."""
import os, sys, io, json, time, glob, collections, contextlib
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench3_bo as Bo
L, V, rp = Bo.L, Bo.V, Bo.rp
QS = V.TUNE
OUT = os.path.join(H, f"bench3_recheck_answers{rp.TAG}.jsonl")
BUDGET = float(os.environ.get("C2_BUDGET", "2.50"))
MODEL = rp.TAG.split("-")[1]
SOURCES = sorted(glob.glob(os.path.join(H, f"bench3_bo_answers-{MODEL}-*-land2-hard3.jsonl"))) + [Bo.LAND]
SOURCES += [f for f in sorted(glob.glob(os.path.join(H, f"bench3_recheck_answers-{MODEL}-*-land2-hard3.jsonl"))) if f != os.path.join(H, f"bench3_recheck_answers{rp.TAG}.jsonl")]

def cache():
    C = collections.defaultdict(dict)
    for f in SOURCES + [OUT]:
        if os.path.exists(f):
            for r in rp.rd(f):
                if "answer" in r: C[Bo.key(r["params"])][r["n"]] = r
    return C
def spent_here(): return sum((r.get("usage") or {}).get("cost") or 0 for r in rp.rd(OUT)) if os.path.exists(OUT) else 0.0

import numpy as np
SECOND = "recheck2" in os.environ.get("PILOT_RUN", "")
THIRD = "recheck3" in os.environ.get("PILOT_RUN", "")  # known-noise BO runs (boKkn) vs random, 20 tries each; GP rule with the known noise for both
if THIRD: SECOND = True; Bo.KN = True  # fair 20 vs 20, and choices by the GP's predicted mean
def trials(m, k, n):  # the first n settings of a step C run, in order: [(sid, params, score on 56)]
    if THIRD and m == "bo": m, k = "bo", f"{k}kn"
    f = os.path.join(H, f"bench3_bo_results-{MODEL}-{m}{k}-land2-hard3.md")
    rows = [l.split("|") for l in open(f) if l.startswith("| ") and l.split("|")[1].strip().isdigit()][:n]
    src = os.path.join(H, f"bench3_bo_answers-{MODEL}-{m}{k}-land2-hard3.jsonl"); P = {}
    for r in rp.rd(src): P.setdefault(r["sid"], r["params"])
    out = []
    for c in rows:
        sid = c[2].strip(); i = int(sid[1:])
        p = P.get(sid) or Bo.seq_settings(int(str(k)[0]), i)[i - 1]
        out.append((sid, p, float(c[3])))
    return out
def chosen2():  # for each seed and method, at 20 tries: the highest score, and the highest GP mean
    out = []
    for m in ("bo", "rand"):
        for k in range(1, 6):
            T = trials(m, k, 20)
            out.append((f"{m}{k}@20-max", max(T, key=lambda t: t[2])[1], max(t[2] for t in T)))
            pred, _ = Bo.fit([Bo.to_x(p) for _, p, _ in T], [s for _, _, s in T]); mu = pred(np.array([Bo.to_x(p) for _, p, _ in T]))[0]
            i = int(np.argmax(mu)); out.append((f"{m}{k}@20-gp", T[i][1], T[i][2]))
    return out
def chosen():  # (label, params, score on the 56 questions) for every step C run, plus the two references
    out = []
    for m in ("bo", "rand"):
        for k in range(1, 6):
            f = os.path.join(H, f"bench3_bo_results-{MODEL}-{m}{k}-land2-hard3.md")
            rows = [l.split("|") for l in open(f) if l.startswith("| ") and l.split("|")[1].strip().isdigit()]
            best = max(rows, key=lambda c: (float(c[3]), -int(c[1])))
            sid = best[2].strip(); src = os.path.join(H, f"bench3_bo_answers-{MODEL}-{m}{k}-land2-hard3.jsonl")
            p = next((r["params"] for r in rp.rd(src) if r["sid"] == sid), None)
            if p is None:  # a reused start: take it from the seed's random settings
                p = Bo.seq_settings(k, int(sid[1:]))[int(sid[1:]) - 1]
            out.append((f"{m}{k}", p, float(best[3])))
    out.append(("old", L.REF["old"], None)); out.append(("bo_v2", L.REF["bo_v2"], None))
    return out

def run_setting(job):
    label, p, have = job
    rp.SYSTEM = L.system(p); rp.TEMP = p["temp"]; rows = []
    for q in QS:
        if q["n"] in have: continue
        for t in range(3):
            try: a, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{V.context(q, p)}"); rows.append({"sid": label, "params": p, "n": q["n"], "answer": a, "usage": u}); break
            except SystemExit as e: return label, rows, str(e)[:200]
            except Exception as e: err = str(e)[:200]; time.sleep(10)
        else: return label, rows, err
        time.sleep(0.5)
    return label, rows, None

def main():
    S = chosen2() if SECOND else chosen()
    for _ in range(2):
        C = cache(); jobs = [(lab, p, set(C[Bo.key(p)])) for lab, p, _ in S if len(set(C[Bo.key(p)]) & {q["n"] for q in QS}) < len(QS)]
        need = sum(len(QS) - len(h & {q["n"] for q in QS}) for _, _, h in jobs) * 0.0013
        if not jobs: break
        if spent_here() + need > BUDGET: print(f"stopping: spent ${spent_here():.2f}, the rest could pass ${BUDGET:.2f}"); break
        with ProcessPoolExecutor(min(6, len(jobs)), mp_context=mp.get_context("fork")) as ex:
            for lab, rows, err in ex.map(run_setting, jobs):
                with open(OUT, "a") as fo:
                    for r in rows: fo.write(json.dumps(r, ensure_ascii=False) + "\n")
                if err: print(lab, "stopped:", err)
                if err and "cost above" in err: raise SystemExit(err)
    report(S)

def report(S):
    C = cache(); qn = {q["n"] for q in QS}; res = []
    for lab, p, s56 in S:
        rows = [r for n, r in C[Bo.key(p)].items() if n in qn]
        res.append((lab, s56, L.score(rows) if len(rows) == len(QS) else None, len(rows)))
    get = {lab: s for lab, _, s, _ in res}
    L_ = [f"# Step C2: chosen settings re-scored on all {len(QS)} tuning questions ({rp.LABEL})", "",
          f"Spent in this run about ${spent_here():.2f} (reused answers are free).", "",
          "| Setting | Score on 56 (when chosen) | Score on all | Answers |", "|---|---|---|---|"]
    for lab, s56, s, n in res: L_.append(f"| {lab} | {'' if s56 is None else f'{s56:.3f}'} | {'' if s is None else f'{s:.3f}'} | {n} |")
    if SECOND:
        for rule in ("max", "gp"):
            bo = [get.get(f"bo{k}@20-{rule}") for k in range(1, 6)]; ra = [get.get(f"rand{k}@20-{rule}") for k in range(1, 6)]
            if None in bo + ra: continue
            d = [b - r for b, r in zip(bo, ra)]
            L_ += ["", f"Choice by {'highest score' if rule == 'max' else 'highest GP mean'}, 20 tries each: BO {sum(bo) / 5:.3f}, random {sum(ra) / 5:.3f}; "
                   f"per seed BO minus random: {', '.join(f'{x:+.3f}' for x in d)}; BO better in {sum(x > 0 for x in d)} of 5."]
    bo = [get.get(f"bo{k}") for k in range(1, 6)]; ra = [get.get(f"rand{k}") for k in range(1, 6)]
    if not SECOND and None not in bo + ra:
        d = [b - r for b, r in zip(bo, ra)]
        L_ += ["", f"Mean on all questions: BO's choices {sum(bo) / 5:.3f}, random search's choices (after 40 tries) {sum(ra) / 5:.3f}.",
               f"Per seed, BO minus random: {', '.join(f'{x:+.3f}' for x in d)}; BO better in {sum(x > 0 for x in d)} of 5 seeds."]
    open(os.path.join(H, f"bench3_recheck_results{rp.TAG}.md"), "w").write("\n".join(L_) + "\n"); print("\n".join(L_))
if __name__ == "__main__": main()
