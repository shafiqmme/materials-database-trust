"""Before BO on benchmark v2: do the prompt settings matter at all? Eight hand-picked settings (good, bad, in between) on the
209 TUNING questions, plus a repeat of one setting to measure noise. If best minus worst is well above the noise, BO has
something to find; if not, BO would waste money.

Note: the benchmark now always shows one record per database (more only where a question is about other structures),
so "k" no longer changes anything; settings 3, 4, 6 and 8 differ from the others in their remaining switches.

One setting per job: run name "spread1" .. "spread9" (9 = setting 2 asked again). Writes bench_spread_answers{TAG}.jsonl
and prints the score per kind.
"""
import os, sys, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import bench_run as R
B, rp = R.B, R.rp
SETTINGS = {
    1: dict(k=1, details=1, temp=None, style=0, te=0.1, tg=0.5, order=0),   # the old prompt
    2: dict(k=1, details=1, temp=0.64, style=0, te=0.12, tg=0.64),          # BO best on the old test (bo6c)
    3: dict(k=3, details=1, temp=0.2, style=0, te=0.1, tg=0.5),
    4: dict(k=5, details=0, temp=0.8, style=1, te=0.3, tg=1.0, order=0),    # expected bad
    5: dict(k=1, details=0, temp=0.0, style=1, te=0.05, tg=0.2),
    6: dict(k=2, details=1, temp=0.5, style=1, te=0.12, tg=0.64),
    7: dict(k=1, details=1, temp=1.0, style=0, te=0.02, tg=0.1),
    8: dict(k=4, details=1, temp=0.0, style=0, te=0.12, tg=0.64),
}
SETTINGS[9] = SETTINGS[2]
# two new switches aimed at the remaining failures: sgsym = show "62 (Pnma)" for a space group number; perdb = rank within each database
SETTINGS[10] = dict(SETTINGS[2], sgsym=1)
SETTINGS[11] = dict(SETTINGS[2], perdb=1)
SETTINGS[12] = dict(SETTINGS[2], sgsym=1, perdb=1)
SETTINGS[13] = dict(SETTINGS[7], sgsym=1, perdb=1)
# three more aimed at what still fails on the tuning questions: rules = how to answer averages and wrong premises (prompt);
# natoms = atoms per formula unit; spread = largest difference between databases (both shown with the records)
SETTINGS[14] = dict(SETTINGS[12], rules=1)
SETTINGS[15] = dict(SETTINGS[12], natoms=1, spread=1)
SETTINGS[16] = dict(SETTINGS[12], rules=1, natoms=1, spread=1)
i = int(re.sub(r"\D", "", os.environ.get("PILOT_RUN", "")) or 0)
assert i in SETTINGS, "run name must be spread1 .. spread16"
p = SETTINGS[i]
R.OUT = os.path.join(H, f"bench_spread_answers{rp.TAG}.jsonl")
rows = R.ask(f"s{i}", p, B.TUNE)
s, C = R.score(rows, p)
print(f"setting {i} {p}: score {s:.3f} on {len(rows)}/{len(B.TUNE)} tuning questions")
print("  ".join(f"{k}:{C[k][0]}/{C[k][1]}" for k in B.KINDS if C[k][1]))
