"""Harder benchmark, baseline: the old prompt vs the best BO setting from Gemma (run bo6c) on the TEST questions.

Each question is asked once per prompt. A run named "smoke" asks 2 questions of each kind with the best prompt only.
Writes bench_answers{TAG}.jsonl and bench_results{TAG}.md (score per kind, and the average over kinds).
"""
import json, os, sys, time, collections, glob
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
before = set(glob.glob(os.path.join(H, "settings*_results*.md")))
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import bench as B
    import bo6 as S
for f in set(glob.glob(os.path.join(H, "settings*_results*.md"))) - before: os.remove(f)  # empty side files from the imports
rp = B.rp
OLD = {"k": 1, "details": 1, "temp": None, "style": 0, "te": 0.1, "tg": 0.5, "order": 0}
BEST = {"k": 1, "details": 1, "temp": 0.64, "style": 0, "te": 0.12, "tg": 0.64}  # run bo6c, chosen by tuning score only
if rp.MODEL.startswith("codex"): OLD, BEST = dict(OLD, temp=None), dict(BEST, temp=None)
BOTH = dict(BEST, sgsym=1, perdb=1)  # best BO setting plus the two new switches (chosen on the tuning questions, bench_spread setting 12)
SMOKE = os.environ.get("PILOT_RUN") == "smoke"
OUT = os.path.join(H, f"bench_answers{rp.TAG}.jsonl")

PERDB = ("\n\nWhen you compare or rank compounds, rank them separately within each database first. If the order is not the same in every "
         "database, say so and give each database's order; if it is the same, say that.")  # switch "perdb"

RULES = ("\n\nIf the question asks for one average or mean, compute it from the values that are reported, give that one number, and say "
         "which database reports no value. If the question states a value, first compare it with the records; if it does not match, say "
         "plainly that the stated value is wrong and give the record value.")  # switch "rules"

SHOWWORK = ("\n\nWhen you calculate, write each step with its numbers before the final result, for example: -1.500 eV/atom x 4 atoms "
            "= -6.000 eV; -6.000 eV x 96.485 = -578.9 kJ/mol. Check the size of the result.")  # switch "showwork"
EXACT = ("\n\nAnswer only about the exact formula in the question. If no record has that exact formula, say it is not in the databases, "
         "even if a similar formula is listed; never treat two different formulas as the same compound.")  # switch "exact"
def system(p):
    return (S.prompt(p) + (PERDB if p.get("perdb") else "") + (RULES if p.get("rules") else "") + (SHOWWORK if p.get("showwork") else "")
            + (EXACT if p.get("exact") else ""))

def ask(tag, p, Qs):
    have = {(r["tag"], r["n"]) for r in rp.rd(OUT) if "error" not in r}
    rp.SYSTEM = system(p); rp.TEMP = p["temp"]
    with open(OUT, "a") as fo:
        for q in Qs:
            if (tag, q["n"]) in have: continue
            try: t, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{B.context(q, p)}"); row = {"tag": tag, "n": q["n"], "answer": t, "usage": u}
            except SystemExit as e:
                if "cost above" in str(e): raise  # end the whole run, not just this prompt
                print(e); break
            except Exception as e: row = {"tag": tag, "n": q["n"], "error": str(e)[:200]}
            fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush()
            time.sleep(float(os.environ.get("BO_SLEEP", "0" if rp.MODEL.startswith("codex") else "1.0")))
    return [r for r in rp.rd(OUT) if r["tag"] == tag and "error" not in r]

def score(rows, p):
    R = collections.defaultdict(lambda: [0, 0])
    for r in rows: k, ok = B.check(B.QN[r["n"]], r["answer"], p); R[k][0] += ok; R[k][1] += 1
    return sum(R[k][0] / R[k][1] for k in R) / max(1, len(R)), R

ALL = dict(BOTH, rules=1, natoms=1, spread=1)  # plus answer rules, atoms per formula unit, largest difference (bench_spread setting 16)
BOPICK = dict(k=1, te=0.12, tg=0.64, sgsym=1, perdb=1, rules=1, natoms=1, spread=1, showwork=1, group=1, exact=0, details=0, style=0,
              temp=None if rp.MODEL.startswith("codex") else 0.13)  # chosen by bench_bo (setting b4_1) on the tuning questions
TAGS = (("old", OLD), ("best", BEST), ("both", BOTH), ("all", ALL), ("bo", BOPICK))

def main():
    if SMOKE:
        Qs = [q for k in B.KINDS for q in [x for x in B.TEST if x["kind"] == k][:2]]
        rows = ask("smoke", BEST, Qs)
        for r in rows:
            q = B.QN[r["n"]]; k, ok = B.check(q, r["answer"], BEST)
            print(f"{k:14s} {'pass' if ok else 'FAIL'} | {r['answer'][:220]!r}")
        return

    tags = TAGS if rp.MODEL in rp.PAID or rp.MODEL.startswith("codex") else [t for t in TAGS if t[0] in ("old", "bo")]  # other models: old prompt vs BO's pick only
    res = {tag: score(ask(tag, p, B.TEST), p) for tag, p in tags}
    L = [f"# Harder benchmark: old prompt vs best BO setting ({rp.LABEL})", "",
         f"{len(B.TEST)} test questions ({len(B.FULL)} compounds with data in all three databases). Best = run bo6c setting {BEST}. Both = best plus the two new switches (space group symbol, rank within each database). All = both plus three more (answer rules for averages and wrong stated values, atoms per formula unit, largest difference between databases shown with the records). Bo = the setting chosen by BO over eight switches and three settings (bench_bo_results-gemma-bo.md).",
         "Score = average over kinds of the share answered right.", "", "| Kind | " + " | ".join(t for t, _ in tags) + " |", "|---" * (len(tags) + 1) + "|"]
    for k in B.KINDS:
        L.append(f"| {k} | " + " | ".join(f"{res[t][1][k][0]}/{res[t][1][k][1]}" if res[t][1][k][1] else "-" for t, _ in tags) + " |")
    L.append("| **score** | " + " | ".join(f"{res[t][0]:.3f}" for t, _ in tags) + " |")
    open(os.path.join(H, f"bench_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__": main()
