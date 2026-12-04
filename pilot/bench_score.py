"""Re-score saved benchmark answers with the current checks (no AI calls). Usage: python3 bench_score.py bench_answers-gemma.jsonl"""
import sys, os, json, collections, io, contextlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
f = sys.argv[1]
with contextlib.redirect_stdout(io.StringIO()): import bench as B, bench_run as R
rows = [json.loads(l) for l in open(os.path.join(H, f)) if '"answer"' in l]
for tag, p in (("old", R.OLD), ("best", R.BEST)):
    s, C = R.score([r for r in rows if r["tag"] == tag], p)
    print(f"{tag:5s} {s:.3f}  " + "  ".join(f"{k}:{C[k][0]}/{C[k][1]}" for k in B.KINDS if C[k][1]))
