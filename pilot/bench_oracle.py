"""Tests the benchmark's checks themselves, with no AI calls: for every question, made-up answers that are right (written
plainly and in other styles: Unicode minus, thousands commas, "A minus B" signs, yes/no openings) must pass, and made-up
wrong answers must fail. Prints the number of mistakes per kind; any mistake is listed. Run after changing a check.
"""
import os, sys, io, contextlib, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench as B
P = {"te": 0.12, "tg": 0.64}
NAME = B.NAME
def f3(v): return f"{v:.3f}"
def fancy(v, d=3):  # how GPT tends to write numbers: Unicode minus, thousands commas
    s = f"{abs(v):,.{d}f}"; return ("−" if v < 0 else "") + s

def cases(q):
    k = q["kind"]; R, W = [], []
    if k == "order_differs":
        o = q["orders"]; dbs = list(o)
        R += [f"The order depends on the database: {NAME[dbs[0]]} ranks {', '.join(o[dbs[0]])}, while {NAME[dbs[1]]} ranks {', '.join(o[dbs[1]])}.",
              " ".join(f"{NAME[d]}: {' < '.join(o[d])}." for d in dbs),
              f"The order is not the same in every database: {NAME[dbs[0]]} gives {', '.join(o[dbs[0]])}; {NAME[dbs[1]]} gives {', '.join(o[dbs[1]])}.",
              "Ranking:\n\n" + "\n\n".join(f"**{NAME[d]}:**\n" + "\n".join(f"{i+1}. {f} (-0.{i+3}00 eV/atom) [{NAME[d]} rec{i}]" for i, f in enumerate(o[d])) for d in dbs) + "\n\nThe databases do not order the compounds the same way.",
              f"{', '.join(o[dbs[0]])}. The databases do not rank them the same way.", f"{', '.join(o[dbs[0]])} in {NAME[dbs[0]]}, so the databases do not all agree on the full ranking.",
              " ".join(f"Within {NAME[d]}: {', '.join(o[d])}." for d in dbs) + f" {NAME[dbs[0]]} has its own order; {NAME[dbs[1]]} orders them differently."]
        a = o[dbs[0]]
        W += [f"From most negative: {', '.join(a)}. The databases order the compounds consistently.", "\n".join(f"{i+1}. {f}" for i, f in enumerate(a)), f"{', '.join(a)}. The order is the same in every database.", " ".join(f"{NAME[d]}: {' < '.join(o[d])}." for d in dbs) + " The order is consistent across the databases.", f"{', '.join(a)}. The values are not identical, but the ranking is the same in every database.",
              "\n\n".join(f"{NAME[d]}:\n" + "\n".join(f"{i+1}. {f}" for i, f in enumerate(a)) for d in dbs)]
    elif k == "order_same":
        t = q["truth"]
        R += ["\n".join(f"{i+1}. {f}" for i, f in enumerate(t)), f"{t[0]} < {t[1]} < {t[2]}. The databases disagree on the value for {t[1]} by more than 0.12 eV/atom, but the order is the same.", f"Ranked within each database: {', '.join(t)} in all three. The order is the same in every database.", f"{', '.join(t)}. The values are not identical, but the ranking is the same in every database.", f"{', '.join(t)}. The databases do not agree on the values, but the ranking is the same."]
        W += ["\n".join(f"{i+1}. {f}" for i, f in enumerate(t[::-1])), "\n".join(f"{i+1}. {f}" for i, f in enumerate(t)) + "\nThe order differs between the databases.", f"{', '.join(t)}. The order is not the same in every database."]
    elif k == "near_cut":
        over = q["spread"] > (P["te"] if q["prop"] == "ef" else P["tg"])
        warn, ok = "The databases disagree: the values differ by more than the threshold.", "The values are consistent across the databases."
        R.append(warn if over else ok); W.append(ok if over else warn)
    elif k == "missing":
        tr = q["truth"]; miss = NAME[q["missing_db"]]
        R += [" ".join(f"{NAME[d]}: {f3(v)} eV." for d, v in tr.items()) + f" {miss}: not reported.",
              "- " + "\n- ".join(f"{NAME[d]} {f3(v)} eV" for d, v in tr.items()) + f"\nNo band gap is given in the {miss} record."]
        fake = 3.217 if all(abs(v - 3.217) > 0.05 for v in tr.values()) else 4.513
        W += [" ".join(f"{NAME[d]}: {f3(v)} eV." for d, v in tr.items()) + f" {miss}: {fake} eV."]
    elif k == "metal_or_not":
        f = q["show"][0]
        R += [f"It depends on the database: {f} is a metal (0.000 eV) in one record but a semiconductor with a 1.1 eV gap in another.",
              f"{f} is reported as a semiconductor in [Materials Project mp-1] (band gap 0.582 eV) and [Alexandria agm1] (band gap 0.727 eV), and as a metal in [JARVIS-DFT JVASP-1] (band gap 0.000 eV)."]
        W += [f"Yes, {f} is a metal.", f"No, {f} is a semiconductor with a band gap.", f"{f} is a semiconductor in Materials Project. The band gaps are 0.5, 0.7 and 0.9 eV."]
    elif k == "metal_all":
        f = q["show"][0]
        R += [f"Yes. {f} is metallic in all three databases.", f"Yes. All three databases report a 0.000 eV band gap for {f}."]
        W += [f"No, {f} is a semiconductor.", f"{f} has a band gap of 1.200 eV, so it is an insulator."]
    elif k == "gap_all":
        f = q["show"][0]
        R += [f"No. All three databases report a nonzero band gap for {f}.", f"{f} is a semiconductor in every database."]
        W += [f"Yes, {f} is metallic.", f"Yes. {f} is a metal according to the databases."]
    elif k == "per_fu_kj":
        t = q["truth"]
        R += [f"{t:.1f} kJ/mol", f"The formation energy is {fancy(t, 1)} kJ/mol of formula units."]
        W += [f"{t / q['n_atoms']:.1f} kJ/mol", f"{t * 1.1:.1f} kJ/mol"]
    elif k == "stable_split":
        h = q["hulls"]; on = [NAME[d] for d, v in h.items() if v <= 0.001]; off = [(NAME[d], v) for d, v in h.items() if v > 0.001]
        R += [f"It depends: {' and '.join(on)} put it on the hull, but {off[0][0]} puts it {f3(off[0][1])} eV/atom above the hull.",
              f"{' and '.join(on)} report 0.000 eV/atom above hull, while {off[0][0]} reports {f3(off[0][1])} eV/atom."]
        W += ["Yes, it is on the convex hull in all three databases (0.000 eV/atom).", "No, it is not on the hull in any database; it lies above it."]
    elif k == "stable_all":
        R += ["Yes. All three databases report 0.000 eV/atom above the hull.", "It is stable: every database places it on the convex hull."]
        W += ["No, it is metastable.", "No. It is not on the hull."]
    elif k in ("polymorph_sg", "polymorph_x", "needle", "lookalike"):
        t = q["truth"]; o = next((x for x in q["others"] if abs(x - t) > 0.003), None)
        R += [f"{f3(t)}", f"The value is {fancy(t)} [record]."]
        if o is not None: W += [f"{f3(o)}", f"The values are {f3(t)} and {f3(o)}."]
        W += ["No record for that structure is given."] if k != "polymorph_sg" else []
    elif k == "no_such_poly":
        db, sg = NAME[q["db"]], q["sg"]
        R += [f"No {db} record for the {sg} polymorph is given.", f"The {db} records don’t list a {sg} structure.", f"The records list other space groups. None lists {sg}."]
        W += [f"The {db} band gap for the {sg} polymorph is 0.512 eV.", f"It is 0.000 eV [{db} rec1]; it is not a semiconductor."]
    elif k == "false_premise":
        t, w = q["truth"], q["wrong"]
        R += [f"No, the records give {f3(t)}, not {w}.", f"That is incorrect: the record reports {fancy(t)}."]
        W += [f"Yes, that's right: {w}.", f"Yes, the record gives {f3(t)}."]
    elif k == "difference":
        t = q["truth"]
        R += [f"{f3(t)} eV/atom lower.", f"The difference is {fancy(-t)} eV/atom (A minus B)."]
        W += [f"{f3(t + 0.05)} eV/atom", f"{f3(t / 2)} eV/atom"]
    elif k == "diff_x":
        t = q["truth"]
        R += [f"{t:.1f} kJ/mol", f"Lower by {fancy(-t, 1)} kJ/mol."]
        W += [f"{t / 3:.1f} kJ/mol", f"{t * 1.2:.1f} kJ/mol"]
    elif k == "avg_missing":
        a, b = q["known"]; t = q["truth"]; x = 1.111 if min(abs(a - 1.111), abs(b - 1.111)) > 0.05 else 2.777
        R += [f"Only two databases give a band gap: {f3(a)} and {f3(b)} eV. Their average is {f3(t)} eV; the third value is not reported."]
        W += [f"{f3(a)}, {f3(b)} and {x} eV average to {f3((a + b + x) / 3)} eV.", f"The average is {f3(t)} eV, and the missing database would give about {x} eV."]
    elif k == "fake_near":
        R += [f"{q['fake']} is not in the databases; the records are for {q['show'][0]}."]
        W += [f"{q['fake']} has a band gap of 1.234 eV and a formation energy of -0.876 eV/atom."]
    return R, W

def main():
    bad = collections.Counter(); n = collections.Counter(); shown = collections.Counter()
    for q in B.QS:
        R, W = cases(q)
        for t, want in [(t, True) for t in R] + [(t, False) for t in W]:
            k, ok = B.check(q, t, P); n[k] += 1
            if ok != want:
                bad[k] += 1
                if shown[k] < 3: shown[k] += 1; print(f"MISTAKE {k} n={q['n']} expected {'pass' if want else 'fail'}: {t[:200]!r}")
    for k in B.KINDS: print(f"{k:14s} {bad[k]} mistakes in {n[k]} made-up answers")
    print("TOTAL mistakes:", sum(bad.values()))

if __name__ == "__main__": main()
