"""Benchmark v3 difficulty check: the old prompt and BO's pick from v2, on the v3 questions (TUNE by default; BENCH3_SET=test for
the test questions). Writes bench3_answers{TAG}.jsonl (resumable) and bench3_results{TAG}.md."""
import os, sys, io, json, time, contextlib, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench_run as R, bench3 as V
rp = R.rp; SET = os.environ.get("BENCH3_SET", "tune"); Qs = V.TEST if SET == "test" else V.TUNE
OUT = os.path.join(H, f"bench3_answers{rp.TAG}.jsonl"); TAGS = (("old", R.OLD), ("bo", R.BOPICK))

def ask(tag, p):
    have = {(r["tag"], r["n"]) for r in rp.rd(OUT) if "error" not in r}
    rp.SYSTEM = R.system(p); rp.TEMP = p["temp"]
    with open(OUT, "a") as fo:
        for q in Qs:
            if (tag, q["n"]) in have: continue
            try: t, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{V.context(q, p)}"); row = {"tag": tag, "n": q["n"], "answer": t, "usage": u}
            except SystemExit as e:
                if "cost above" in str(e): raise
                print(e); break
            except Exception as e: row = {"tag": tag, "n": q["n"], "error": str(e)[:200]}
            fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush(); time.sleep(0.5)
    return [r for r in rp.rd(OUT) if r["tag"] == tag and "error" not in r and r["n"] in {q["n"] for q in Qs}]

def score(rows):
    S = collections.defaultdict(lambda: [0, 0])
    for r in rows: k, ok = V.check(V.QN[r["n"]], r["answer"]); S[k][0] += ok; S[k][1] += 1
    return sum(a / b for a, b in S.values()) / max(1, len(S)), S

def main():
    res = {tag: score(ask(tag, p)) for tag, p in TAGS}
    cost = sum((r.get("usage") or {}).get("cost") or 0 for r in rp.rd(OUT))
    L = [f"# Benchmark v3 ({SET} questions, {len(Qs)}): old prompt vs BO's pick from v2 ({rp.LABEL})", "",
         f"Score = average over kinds of the share answered right (graded from the final ANSWER line). Spent about ${cost:.2f}.", "",
         "| Kind | old | bo |", "|---|---|---|"]
    for k in V.KINDS: L.append(f"| {k} | " + " | ".join(f"{res[t][1][k][0]}/{res[t][1][k][1]}" for t, _ in TAGS) + " |")
    L.append("| **score** | " + " | ".join(f"{res[t][0]:.3f}" for t, _ in TAGS) + " |")
    open(os.path.join(H, f"bench3_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
if __name__ == "__main__": main()
