"""Google vs AWS check for Gemma 4 31B: 20 tuning questions (stratified by kind) with BO seed 3's best setting of the
reliability run, asked on this model (gemma-4-31b-it on the Gemini API), compared with the Bedrock answers of the same
setting (run relbo3-p6-land2-hard3). Prints only counts, token use and the cost the API reports."""
import os, sys, io, json, time, collections, contextlib, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench3_bo as Bo
L, V, rp = Bo.L, Bo.V, Bo.rp
SRC = os.path.join(H, "bench3_rel_answers-bdgemma431b-relbo3-p6-land2-hard3.jsonl")
BD = {r["n"]: r for r in rp.rd(SRC) if r.get("sid") == "b24" and "answer" in r}
P = next(iter(BD.values()))["params"]
rnd = random.Random(7); by = collections.defaultdict(list)
for q in V.TUNE:
    if q["n"] in BD: by[q["kind"]].append(q)
QS = [q for k in sorted(by) for q in rnd.sample(by[k], min(2, len(by[k])))][:20]
rp.SYSTEM = L.system(P); rp.TEMP = P["temp"]; rows = []; tin = tout = 0
for q in QS:
    a, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{V.context(q, P)}")
    tin += u.get("promptTokenCount", 0); tout += u.get("candidatesTokenCount", 0); rows.append((q, a)); time.sleep(4)
ok_g = [V.check(q, a, P)[1] for q, a in rows]; ok_b = [V.check(q, BD[q["n"]]["answer"], P)[1] for q, _ in rows]
fin = lambda t: (V.final(t) or "").strip().lower()
same = sum(fin(a) == fin(BD[q["n"]]["answer"]) for q, a in rows)
print(f"Google right {sum(ok_g)}/{len(rows)} | AWS right {sum(ok_b)}/{len(rows)} | same right/wrong {sum(x == y for x, y in zip(ok_g, ok_b))}/{len(rows)} | identical final answers {same}/{len(rows)}")
print(f"tokens per answer: in {tin / len(rows):.0f}, out {tout / len(rows):.0f}")
