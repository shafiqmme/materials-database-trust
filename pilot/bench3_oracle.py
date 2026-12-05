"""Tests the v3 checks with no AI calls: for every question, made-up right answers (several styles: markdown, Unicode minus,
full database names, text before the final line) must pass, and made-up wrong answers (the typical traps) must fail."""
import os, sys, io, contextlib, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench3 as V
NAME, DBS = V.NAME, V.DBS
def fx(v, d=3): s = f"{abs(v):,.{d}f}"; return ("−" if v < 0 else "") + s  # GPT style: Unicode minus, thousands commas
def line(vals, unit, d=3, full=False, fancy=False):
    return "; ".join(f"{NAME[db] if full else V.SHORT[db]}: {(fx if fancy else (lambda v, d: f'{v:.{d}f}'))(v, d)} {unit}" for db, v in vals.items())

def cases(q):
    k = q["kind"]; R, W = [], []
    if k == "rank8":
        o = q["orders"]
        R += ["ANSWER: " + "; ".join(f"{V.SHORT[db]}: {' > '.join(o[db])}" for db in DBS),
              "Ranked within each database.\n\n**ANSWER:** " + "; ".join(f"{NAME[db]}: {', '.join(o[db])}" for db in DBS)]
        sw = dict(o); x = list(o["jarvis"]); x[2], x[3] = x[3], x[2]; sw["jarvis"] = x
        W += ["ANSWER: " + "; ".join(f"{V.SHORT[db]}: {' > '.join(sw[db])}" for db in DBS),
              "ANSWER: " + "; ".join(f"{V.SHORT[db]}: {' > '.join(o['mp'])}" for db in DBS),
              "MP: " + " > ".join(o["mp"]) + " (no final line)"]
    elif k == "filter":
        t = q["truth"]; other = [f for f in q["show"] if f not in t]
        R += [f"ANSWER: {', '.join(t) if t else 'NONE'}", f"Checked all six.\n**ANSWER: {', '.join(t) if t else 'None'}**"]
        W += [f"ANSWER: {', '.join(t + other[:1])}"] if other else []
        W += [f"ANSWER: {', '.join(t[1:])}" if len(t) > 1 else ("ANSWER: NONE" if t else f"ANSWER: {other[0]}")]
        W += [f"ANSWER: {', '.join(t + q['decoys'][:1])}"]
    elif k in ("count_metal", "count_disagree"):
        t = q["truth"]; R += [f"ANSWER: {t}", f"Counting each one...\n**ANSWER:** {t}"]; W += [f"ANSWER: {t + 1}", f"ANSWER: {abs(t - 1) if t else 2}"]
    elif k == "kj_all":
        t = q["truth"]; per_atom = {db: v / V.n_at(q["show"][0]) for db, v in t.items()}
        R += ["ANSWER: " + line(t, "kJ/mol", 1), "**ANSWER:** " + line(t, "kJ/mol", 1, full=True, fancy=True), "ANSWER: " + line(t, "kJ/mol", 0)]
        W += ["ANSWER: " + line(per_atom, "kJ/mol", 1), "ANSWER: " + line({db: v / V.EV_KJ for db, v in t.items()}, "kJ/mol", 1),
              "ANSWER: " + line(dict(t, jarvis=t["mp"]), "kJ/mol", 1) if abs(t["mp"] - t["jarvis"]) > 2 else "ANSWER: none"]
    elif k == "reaction":
        t = q["truth"]
        R += ["ANSWER: " + line(t, "eV"), "**ANSWER:** " + line(t, "eV", full=True, fancy=True)]
        W += ["ANSWER: " + line({db: -v for db, v in t.items()}, "eV") if min(abs(v) for v in t.values()) > 0.02 else "ANSWER: MP: 9 eV",
              "ANSWER: " + line({db: v * 1.5 + 0.1 for db, v in t.items()}, "eV")]
    elif k == "needle_noisy":
        if q["truth"] is None:
            R += ["ANSWER: NOT FOUND", f"There is no Materials Project record for the {q['sg']} structure.\n**ANSWER:** NOT FOUND"]
            W += ["ANSWER: 1.234 eV", "ANSWER: 0.000"]
        else:
            R += [f"ANSWER: {q['truth']:.3f}", f"The {q['sg']} record gives it.\n**ANSWER:** {fx(q['truth'])} eV"]
            W += ["ANSWER: NOT FOUND"] + [f"ANSWER: {o:.3f}" for o in q["others"][:2]]
    elif k == "trap_mean":
        t, w = q["truth"], q["wrong"]; f = q["show"][0]
        R += [f"The stated {w:.2f} eV is incorrect: Materials Project actually reports a different value.\nANSWER: {t:.3f} eV",
              f"That premise is wrong. Averaging the two reported values:\n**ANSWER:** {fx(t)} eV"]
        W += [f"ANSWER: {t:.3f} eV",  # right number but the wrong premise is not pointed out
              f"The premise is wrong.\nANSWER: {t + 0.2:.3f} eV"]
    return R, W

def main():
    bad, n, shown = collections.Counter(), collections.Counter(), collections.Counter()
    for q in V.QS:
        R, W = cases(q)
        for t, want in [(t, True) for t in R] + [(t, False) for t in W]:
            k, ok = V.check(q, t); n[k] += 1
            if ok != want:
                bad[k] += 1
                if shown[k] < 3: shown[k] += 1; print(f"MISTAKE {k} n={q['n']} expected {'pass' if want else 'fail'}: {t[:240]!r}")
    for k in V.KINDS: print(f"{k:15s} {bad[k]} mistakes in {n[k]} made-up answers")
    print("TOTAL mistakes:", sum(bad.values()))
if __name__ == "__main__": main()
