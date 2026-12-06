"""Bedrock vs OpenRouter check: the same 20 test questions (stratified by kind) with BO's pick from v2, asked on this model,
compared with the OpenRouter answers of the final check (run final2-p6-land2-hard3). Also gives the cost per answer."""
import os, sys, io, json, collections, contextlib, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench3_land as L
rp, V = L.rp, L.V
P = L.REF["bo_v2"]; rnd = random.Random(7); by = collections.defaultdict(list)
for q in V.TEST: by[q["kind"]].append(q)
QS = [q for k in sorted(by) for q in rnd.sample(by[k], min(2, len(by[k])))][:20]
OR = {r["n"]: r for r in rp.rd(os.path.join(H, "bench3_final_answers-gemma-final2-p6-land2-hard3.jsonl")) if r.get("sid") == "bo_v2" and "answer" in r}
rp.SYSTEM = L.system(P); rp.TEMP = P["temp"]; rows = []; cost = 0.0; tin = tout = 0
for q in QS:
    a, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{V.context(q, P)}"); cost += u.get("cost", 0); tin += u.get("prompt_tokens", 0); tout += u.get("completion_tokens", 0)
    rows.append((q, a))
ok_bd = [V.check(q, a, P)[1] for q, a in rows]; ok_or = [V.check(q, OR[q["n"]]["answer"], P)[1] for q, _ in rows if q["n"] in OR]
fin = lambda t: (V.final(t) or "").strip().lower()
same = sum(fin(a) == fin(OR[q["n"]]["answer"]) for q, a in rows if q["n"] in OR)
print(f"Bedrock right {sum(ok_bd)}/{len(ok_bd)} | OpenRouter right {sum(ok_or)}/{len(ok_or)} | identical final answers {same}/{len(rows)}")
print(f"tokens per answer: in {tin / len(rows):.0f}, out {tout / len(rows):.0f}; cost per answer about ${cost / len(rows):.5f}")
