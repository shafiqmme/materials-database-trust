"""Landscape check for the bigger search space (step B): how rare are good settings?

30 random settings (seeded) plus the old prompt and BO's pick from v2, each on the same fixed subset of 60 tuning questions
(stratified by kind) of the v3 benchmark. The search space has 10 on/off prompt switches, temperature, the two cut-offs te and tg,
records per asked compound (k3, 1-8), extra look-alike compounds (nlook, 0-12) and the record order (bestfirst, group).
Settings run in parallel. Stops before the spend passes LAND_BUDGET dollars (default 3.50).
Writes bench3_land_answers{TAG}.jsonl (resumable) and bench3_land_results{TAG}.md."""
import os, sys, io, json, time, random, collections, contextlib
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench_run as R, bench3 as V
rp = R.rp
OUT = os.path.join(H, f"bench3_land_answers{rp.TAG}.jsonl")
BUDGET = float(os.environ.get("LAND_BUDGET", "2.20"))
SPLIT = "land2" in os.environ.get("PILOT_RUN", "")  # the "rules" paragraph split into four separate instructions
SW = ["sgsym", "perdb", "rules", "natoms", "spread", "showwork", "group", "exact", "details", "style", "bestfirst"]
SUB = {  # the four parts (the first two together are the old "rules" paragraph)
    "r_avg": "\n\nIf the question asks for one average or mean, compute it from the values that are reported, give that one number, and say which database reports no value.",
    "r_check": "\n\nIf the question states a value, first compare it with the records; if it does not match, say plainly that the stated value is wrong and give the record value.",
    "r_units": "\n\nCheck units and sizes: formation energies in the records are per atom; a value per formula unit is the per-atom value times the number of atoms, and 1 eV = 96.485 kJ/mol. If a stated value has the wrong unit or size, say so.",
    "r_source": "\n\nCheck which database a stated value comes from: if the value matches a different database than the one named, say so and use the named database's own record.",
}
if SPLIT: SW = [s for s in SW if s != "rules"] + list(SUB)
def system(p): return R.system(dict(p, rules=0)) + "".join(t for k, t in SUB.items() if p.get(k))
NQ, NSET, SEED = 60, 30, 20261206

def subset():  # fixed, stratified by kind
    rnd = random.Random(SEED); by = collections.defaultdict(list)
    for q in V.TUNE: by[q["kind"]].append(q)
    per = max(1, round(NQ / len(by))); out = []
    for k in sorted(by): out += rnd.sample(by[k], min(per, len(by[k])))
    return sorted(out, key=lambda q: q["n"])
QS = subset()

def rand_p(rnd):
    p = {s: rnd.randint(0, 1) for s in SW}
    p.update(temp=round(rnd.random(), 2), te=round(rnd.uniform(0, 0.5), 3), tg=round(rnd.uniform(0, 2), 3), k3=rnd.randint(1, 8), nlook=rnd.randint(0, 12))
    return p
REF = {"old": dict({s: 0 for s in SW}, **R.OLD, k3=1, nlook=6), "bo_v2": dict(R.BOPICK, bestfirst=0, k3=1, nlook=6)}
if SPLIT:  # BO's pick from v2 had "rules" on, which is r_avg + r_check
    REF["bo_v2"] = dict({k: v for k, v in REF["bo_v2"].items() if k != "rules"}, r_avg=1, r_check=1, r_units=0, r_source=0)

def run_setting(job):
    sid, p = job
    rp.SYSTEM = system(p); rp.TEMP = p["temp"]; rows = []
    for q in QS:
        for t in range(3):
            try: a, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{V.context(q, p)}"); rows.append({"sid": sid, "params": p, "n": q["n"], "answer": a, "usage": u}); break
            except SystemExit as e: return sid, rows, str(e)[:200]
            except Exception as e: err = str(e)[:200]; time.sleep(10)
        else: return sid, rows, err
        time.sleep(0.5)
    return sid, rows, None

def load():
    S = collections.OrderedDict()
    for r in rp.rd(OUT): S.setdefault(r["sid"], []).append(r)
    return S
def spent(S): return sum((r.get("usage") or {}).get("cost") or 0 for rows in S.values() for r in rows)
def score(rows):
    K = collections.defaultdict(lambda: [0, 0])
    for r in rows: k, ok = V.check(V.QN[r["n"]], r["answer"], r["params"]); K[k][0] += ok; K[k][1] += 1
    return sum(a / b for a, b in K.values()) / max(1, len(K))

def main():
    rnd = random.Random(SEED)
    jobs = list(REF.items()) + [(f"r{i + 1:02d}", rand_p(rnd)) for i in range(NSET)]
    S = load(); todo = [(sid, p) for sid, p in jobs if len(S.get(sid, [])) < len(QS)]
    per = 0.0016 * len(QS)  # about $0.0016 per answer (v3hard2)
    for i in range(0, len(todo), 8):
        batch = todo[i:i + 8]; S = load()
        if spent(S) + per * len(batch) > BUDGET: print(f"stopping: spent ${spent(S):.2f}, the next batch could pass ${BUDGET:.2f}"); break
        done = {(r["sid"], r["n"]) for rows in S.values() for r in rows}
        with ProcessPoolExecutor(len(batch), mp_context=mp.get_context("fork")) as ex:
            for sid, rows, err in ex.map(run_setting, batch):
                with open(OUT, "a") as fo:
                    for r in rows:
                        if (r["sid"], r["n"]) not in done: fo.write(json.dumps(r, ensure_ascii=False) + "\n")
                if err: print(sid, "stopped:", err)
                if err and "cost above" in err: raise SystemExit(err)
    report(load(), dict(jobs))

def report(S, P):
    sc = {sid: score(rows) for sid, rows in S.items() if len(rows) >= len(QS)}
    rand = sorted((v for k, v in sc.items() if k.startswith("r")), reverse=True)
    best = max(sc.values()) if sc else 0
    L = [f"# Landscape check, v3 hard3 ({rp.LABEL}): {len(QS)} tuning questions, {len(rand)} random settings", "",
         f"Spent about ${spent(S):.2f}. Score = average over kinds of the share answered right.", ""]
    if rand:
        near = lambda d: sum(v >= best - d for v in rand)
        L += [f"Best random setting: {rand[0]:.3f}; median random setting: {rand[len(rand) // 2]:.3f}; worst: {rand[-1]:.3f}.",
              f"Random settings within 0.02 of the best seen: {near(0.02)}/{len(rand)}; within 0.05: {near(0.05)}/{len(rand)}.", ""]
    L += ["| Setting | Score | " + " | ".join(SW + ["temp", "te", "tg", "k3", "nlook"]) + " |", "|---|---|" + "---|" * (len(SW) + 5)]
    for sid, v in sorted(sc.items(), key=lambda x: -x[1]):
        p = P.get(sid) or S[sid][0]["params"]
        L.append(f"| {sid} | {v:.3f} | " + " | ".join(str(p.get(k)) for k in SW + ["temp", "te", "tg", "k3", "nlook"]) + " |")
    open(os.path.join(H, f"bench3_land_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
if __name__ == "__main__": main()
