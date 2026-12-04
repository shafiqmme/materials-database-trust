"""Cross-model check: the old prompt vs the best setting BO found on Gemma, on the same 50 final questions, each asked twice.

The best setting is the one with the highest TUNING score across the five BO runs (run bo6c), chosen without looking at
the final questions. Temperature is left out when the model has no such setting (Codex).
A run named "smoke" asks only 3 questions once, to check the set-up and the cost.
Writes crosscheck_answers{TAG}.jsonl and crosscheck_results{TAG}.md.
"""
import io, os, sys, contextlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import glob
before = set(glob.glob(os.path.join(H, "settings*_results*.md")))
with contextlib.redirect_stdout(io.StringIO()): import bo6 as S
for f in set(glob.glob(os.path.join(H, "settings*_results*.md"))) - before: os.remove(f)  # empty side files from the imports
rp = S.rp

OLD = {"k": 1, "details": 1, "temp": None, "style": 0, "te": 0.1, "tg": 0.5, "order": 0}
BEST = {"k": 1, "details": 1, "temp": 0.64, "style": 0, "te": 0.12, "tg": 0.64}  # run bo6c, tuning score 0.944
NOTEMP = rp.MODEL.startswith("codex")
SMOKE = os.environ.get("PILOT_RUN") == "smoke"
S.OUT = os.path.join(H, f"crosscheck_answers{rp.TAG}.jsonl")
if NOTEMP: os.environ.setdefault("BO_SLEEP", "0")  # Codex is slow enough; no pause between calls

def run(p):
    q = dict(p, temp=None) if NOTEMP else p
    return q

if SMOKE:  # 3 questions, once: prints only OK/error, token counts and the estimated credits, never the sign-in
    p = run(BEST); rp.SYSTEM = S.prompt(p); rp.TEMP = p["temp"]; tot = 0.0
    for q in [next(q for q in S.FINAL if q['kind'] == k) for k in ('convert',)]:
        try:
            t, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{S.context(q, p)}")
            k, ok = S.check(q, t, p); tot += u.get("credits_est", 0)
            print(f"OK  {q['kind']:8s} check {k}={'pass' if ok else 'fail'}  tokens in {u.get('input_tokens')} (cached {u.get('cached_input_tokens')}) out {u.get('output_tokens')}  credits~{u.get('credits_est')}  model {u.get('model')}  | {t[:160]!r}")
        except Exception as e: print("ERROR", str(e)[:200])
    print(f"estimated credits for 3 calls: {tot:.2f}; for the full check (200 calls): {tot / 3 * 200:.0f}")
    sys.exit(0)

fin, L = {}, []
for tag, p, base in (("old", run(OLD), 101), ("best", run(BEST), 103)):
    reps = [S.ask_all(base + i, p, S.FINAL) for i in (0, 1)]
    if any(len(r) < len(S.FINAL) for r in reps): print(tag, "incomplete:", [len(r) for r in reps], "of", len(S.FINAL))
    sc = [S.score(r, p) for r in reps]
    a, b = ({r["n"]: tuple(sorted(rp.nums(r["answer"]))) for r in rows} for rows in reps)
    fin[tag] = (sc, (sum(a[n] == b[n] for n in a if n in b), len([n for n in a if n in b])), [len(r) for r in reps])
L += [f"# Cross-model check ({rp.LABEL})", "",
      f"Old prompt vs the best BO setting from Gemma (run bo6c: {BEST}), on the same {len(S.FINAL)} final questions, each asked twice."
      + (" No temperature setting for this model." if NOTEMP else ""), "",
      "| Check | old (1st / 2nd ask) | best (1st / 2nd ask) |", "|---|---|---|"]
for k in S.CHK: L.append(f"| {k} | " + " | ".join(" / ".join(f"{s[1][k][0]}/{s[1][k][1]}" if s[1][k][1] else "-" for s in fin[t][0]) for t in ("old", "best")) + " |")
L.append("| **score** | " + " | ".join(" / ".join(f"{s[0]:.3f}" for s in fin[t][0]) for t in ("old", "best")) + " |")
L.append("| same numbers both times | " + " | ".join(f"{fin[t][1][0]}/{fin[t][1][1]}" for t in ("old", "best")) + " |")
L.append("| answered | " + " | ".join(" / ".join(str(n) for n in fin[t][2]) for t in ("old", "best")) + " |")
open(os.path.join(H, f"crosscheck_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
