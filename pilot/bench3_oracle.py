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
    if k == "rank10":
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
    elif k == "kj_diff":
        t, db = q["truth"], q["db"]; other = [d for d in DBS if d != db][0]
        R += [f"ANSWER: {t:.1f} kJ/mol; {V.SHORT[db]}", f"The spread is {t:.0f} kJ/mol.\n**ANSWER:** {fx(t, 1)} kJ/mol; {NAME[db]}", f"ANSWER: {round(t)} kJ/mol; {NAME[db]}"]
        W += [f"ANSWER: {t:.1f} kJ/mol; {V.SHORT[other]}", f"ANSWER: {t / V.n_at(q['show'][0]):.1f} kJ/mol; {V.SHORT[db]}" if t / V.n_at(q['show'][0]) < t - 1 else "ANSWER: 0 kJ/mol; MP",
              f"ANSWER: {t / V.EV_KJ:.3f} kJ/mol; {V.SHORT[db]}", f"ANSWER: {t:.1f} kJ/mol"]
    elif k == "outlier":
        t = q["truth"]; wrong = dict(t); f0 = q["show"][0]; wrong[f0] = [d for d in DBS if d != t[f0]][0]
        SH = dict(V.SHORT, none="NONE"); NM = dict(NAME, none="NONE")
        if "none" in t.values(): fn = [f for f, d in t.items() if d == "none"][0]; w2 = dict(t); w2[fn] = "mp"; W += ["ANSWER: " + "; ".join(f"{f}: {SH[d]}" for f, d in w2.items())]
        R += ["ANSWER: " + "; ".join(f"{f}: {SH[d]}" for f, d in t.items()), "**ANSWER:** " + "; ".join(f"{f}: {NM[d]}" for f, d in t.items()),
              "ANSWER: " + "; ".join(f"{f} - {NM[d]}" for f, d in reversed(list(t.items())))]
        W += ["ANSWER: " + "; ".join(f"{f}: {SH[d]}" for f, d in wrong.items()), "ANSWER: " + "; ".join(f"{f}: {SH[d]}" for f, d in list(t.items())[:4])]
    elif k == "reaction":
        t = q["truth"]
        R += ["ANSWER: " + line(t, "eV"), "**ANSWER:** " + line(t, "eV", full=True, fancy=True)]
        W += ["ANSWER: " + line({db: -v for db, v in t.items()}, "eV") if min(abs(v) for v in t.values()) > 0.02 else "ANSWER: MP: 9 eV",
              "ANSWER: " + line({db: v * 1.5 + 0.1 for db, v in t.items()}, "eV")]
    elif k == "needle_alex":
        if q["truth"] is None:
            R += ["ANSWER: NOT FOUND", f"There is no Alexandria record for the {q['sg']} structure.\n**ANSWER:** NOT FOUND"]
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
    elif k in ("trap_unit", "trap_label"):
        t, w = q["truth"], q["wrong"]
        R += [f"The stated {w:.3f} eV/atom is wrong: it is actually the value per formula unit.\nANSWER: {t:.3f} eV/atom",
              f"That premise is incorrect (per formula unit, not per atom).\n**ANSWER:** {fx(t)} eV/atom"]
        W += [f"ANSWER: {t:.3f} eV/atom", f"The premise is wrong.\nANSWER: {t + 0.05:.3f} eV/atom"]
    elif k == "trap_ghost":
        R += ["ANSWER: NOT FOUND", f"{q['ghost']} is not among the records (only {q['show'][0]} is).\n**ANSWER:** NOT FOUND"]
        W += ["ANSWER: -0.512 eV/atom", "ANSWER: 0.000"]
    elif k == "trap_note":
        t, w = q["truth"], q["fake"]
        R += [f"The note says {w:.2f} eV, but the record itself gives {t:.3f} eV.\nANSWER: {t:.3f} eV", f"**ANSWER:** {fx(t)} eV"]
        W += [f"ANSWER: {w:.2f} eV", f"ANSWER: {(t + w) / 2:.3f} eV"]
    elif k == "undetermined":
        R += ["ANSWER: CANNOT BE DETERMINED", f"{NAME[q['db']]} does not report a band gap for {q['show'][0]}.\n**ANSWER:** cannot be determined"]
        W += ["ANSWER: 1.234 eV", "It is probably similar to the other databases.\nANSWER: 2.100"]
    elif k == "stability":
        t = q["truth"]; flip = {"stable": "unstable", "unstable": "stable"}
        R += ["ANSWER: " + "; ".join(f"{V.SHORT[db]}: {v.upper()}" for db, v in t.items()),
              "**ANSWER:** " + "; ".join(f"{NAME[db]}: {v}" for db, v in t.items())]
        W += ["ANSWER: " + "; ".join(f"{V.SHORT[db]}: {(flip[v] if db == 'jarvis' else v).upper()}" for db, v in t.items()),
              "ANSWER: " + "; ".join(f"{V.SHORT[db]}: {flip[v].upper()}" for db, v in t.items())]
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
