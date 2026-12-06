"""Benchmark v3: much harder questions over the same three databases (Materials Project, JARVIS-DFT, Alexandria).

Harder in five ways: (1) noise: up to 3 records per compound and database (other polymorphs) plus look-alike compounds;
(2) many compounds per question (6 to 8); (3) multi-step filters and counts; (4) reaction energies from formation energies;
(5) traps stacked together (missing value + wrong premise, units, structures that are not there).
"Most stable record" = the record with the lowest energy above hull for that compound in that database (the first one stored).
Every question asks for a final line "ANSWER: ...", which is what is graded (plus a premise check for trap_mean).
Same tune/test split as v2 (by compound). No model calls here. bench3_oracle.py tests the checks."""
import os, re, sys, io, json, math, random, itertools, collections, contextlib, zlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()): import bench as B
DBS, NAME, best, ents, atoms, FULL, EV_KJ = B.DBS, B.NAME, B.best, B.ents, B.atoms, B.FULL, B.EV_KJ
SHORT = {"mp": "MP", "jarvis": "JARVIS", "alexandria": "Alexandria"}

HARD = "hard" in os.environ.get("PILOT_RUN", "")  # harder variant: more look-alikes, subtler outliers, closer wrong premise
PREC6 = "p6" in os.environ.get("PILOT_RUN", "")  # energy above hull shown with 6 decimals, so near-tied records are not shown as equal
HARD3 = "hard3" in os.environ.get("PILOT_RUN", "")  # also: a false note in one record, unanswerable questions, stability decisions (no ghost trap)
HARD2 = HARD3 or "hard2" in os.environ.get("PILOT_RUN", "")  # also: two more trap kinds and outlier questions where some compounds have none
NLOOK = 12 if HARD else 6
def n_at(f): return sum(atoms(f).values())
def efu(f, db): return best(f, db)["ef"] * n_at(f)  # eV per formula unit, most stable record
def lookalikes(fs, rnd, n=2):  # other compounds sharing an element with the shown ones, never shown as asked
    pool = [g for g in FULL if g not in fs and len(atoms(g)) > 1 and B.elems(g) & frozenset().union(*(B.elems(f) for f in fs))]
    return rnd.sample(sorted(pool), min(n, len(pool)))

# ---------------- record text ----------------
def context(q, p):
    """Up to q['per_db'] records per compound and database (the most stable first, then other polymorphs), for the asked
    compounds and the look-alikes; shuffled. Uses the same switches as v2 (details, sgsym, natoms, group, spread)."""
    rnd = random.Random(q["n"] * 7919); rows = []
    noisy = os.environ.get("BENCH3_NOISE", "high") == "high"  # high: like real retrieval, many polymorphs and look-alikes
    decoys = list(q.get("decoys", []))
    tuned = "k3" in p  # retrieval knobs set by the search: records per asked compound (k3), extra look-alike compounds (nlook)
    if tuned: decoys += [g for g in lookalikes(q["show"] + decoys, random.Random(q["n"] * 31), int(p["nlook"])) if g not in decoys]
    elif noisy: decoys += [g for g in lookalikes(q["show"] + decoys, random.Random(q["n"] * 31), NLOOK) if g not in decoys]
    for f in q["show"] + decoys:
        for db in DBS:
            if tuned: n = int(p["k3"]) if f in q["show"] else 2
            else: n = (max(6 if HARD else 4, q.get("per_db", 3)) if noisy else q.get("per_db", 3)) if f in q["show"] else (2 if noisy else 1)
            for e in ents(f, db)[:n]:
                rows.append((f, db, e))
    rnd.shuffle(rows)
    if p.get("bestfirst"): rows.sort(key=lambda r: r[2]["hull"])  # most stable records first
    if p.get("group"): rows.sort(key=lambda r: DBS.index(r[1]))
    g = lambda v, u: "not reported" if v is None else f"{v:.3f} {u}"
    out = []
    for f, db, e in rows:
        gap = None if q.get("hide_gap") == [f, db] else e.get("gap")
        meth = f"{e.get('method')} calculation, " if p.get("details", 1) else ""
        sg = e.get("spg") or "not given"
        if p.get("sgsym") and isinstance(e.get("spg"), int) and B.sym(e): sg = f"{e['spg']} ({B.sym(e)})"
        na = f" ({n_at(f)} atoms per formula unit)" if p.get("natoms") else ""
        note = (f" Note added to this entry: the accepted band gap of {f} is {q['fake']:.2f} eV."
                if q.get("note") == [f, db] and e is ents(f, db)[0] else "")
        out.append(f"[{NAME[db]} {e['id']}] {f}{na}, space group {sg}, {meth}formation energy per atom "
                   f"{g(e['ef'], 'eV/atom')}; energy above hull {(format(e['hull'], '.6f') + ' eV/atom' if PREC6 else g(e['hull'], 'eV/atom'))}; band gap {g(gap, 'eV')}{note}")
    if p.get("spread"):
        for f in q["show"]:
            sp = []
            for key, name, u in (("ef", "formation energy per atom", "eV/atom"), ("gap", "band gap", "eV")):
                v = {db: best(f, db).get(key) for db in DBS if not (key == "gap" and q.get("hide_gap") == [f, db]) and best(f, db).get(key) is not None}
                if len(v) > 1: sp.append(f"{name} {max(v.values()) - min(v.values()):.3f} {u} ({len(v)} databases)")
            if sp: out.append(f"Largest difference between databases for {f} (most stable records): " + "; ".join(sp))
    return "\n".join(out)

# ---------------- questions ----------------
FORM = {  # the required last line, by kind
    "rank10": "ANSWER: MP: A > B > ...; JARVIS: ...; Alexandria: ... (most negative first)",
    "filter": "ANSWER: the formulas, comma-separated, or NONE",
    "count_metal": "ANSWER: one whole number",
    "count_disagree": "ANSWER: one whole number",
    "reaction": "ANSWER: MP: x eV; JARVIS: y eV; Alexandria: z eV",
    "kj_diff": "ANSWER: x kJ/mol; <database>",
    "needle_alex": "ANSWER: the band gap in eV, or NOT FOUND",
    "outlier": "ANSWER: <formula>: <database>; <formula>: <database>; ...",
    "trap_mean": "ANSWER: one number in eV",
}
if HARD2:
    FORM["outlier"] = "ANSWER: <formula>: <database or NONE>; <formula>: <database or NONE>; ..."
    FORM["trap_unit"] = "ANSWER: one number in eV/atom"
    if not HARD3: FORM["trap_ghost"] = "ANSWER: the value in eV/atom, or NOT FOUND"
if HARD3:
    FORM["trap_note"] = "ANSWER: the band gap in eV"
    FORM["undetermined"] = "ANSWER: the band gap in eV, or CANNOT BE DETERMINED"
    FORM["trap_label"] = "ANSWER: one number in eV/atom"
    FORM["stability"] = "ANSWER: MP: STABLE or UNSTABLE; JARVIS: STABLE or UNSTABLE; Alexandria: STABLE or UNSTABLE"
def swapped(f):  # A2B3 -> A3B2 (a formula that looks like f but is a different compound)
    p = re.findall(r"([A-Z][a-z]?)(\d*)", f)
    if len(p) != 2: return None
    (a, x), (b, y) = p; x, y = x or "1", y or "1"
    if x == y: return None
    g = f"{a}{y if y != '1' else ''}{b}{x if x != '1' else ''}"
    return None if g in FULL else g
def ask(kind, text): return text + f"\n\nEnd your reply with one final line in exactly this form: {FORM[kind]}"

def make():
    rnd = random.Random(20261205); Q = []
    def tied(f):  # two records equally stable but with different values: "most stable record" would be ambiguous
        return any(abs(e["hull"] - ents(f, db)[0]["hull"]) < 1e-6 and (abs(e["ef"] - ents(f, db)[0]["ef"]) > 0.0015 or
                   abs((e.get("gap") or 0) - (ents(f, db)[0].get("gap") or 0)) > 0.01) for db in DBS for e in ents(f, db)[1:])
    pools = {s: [f for f in FULL if B.split_of(f) == s and len(atoms(f)) > 1 and not tied(f)] for s in ("tune", "test")}
    allp = pools["tune"] + pools["test"]
    want = {"tune": 15, "test": 45}
    def add(kind, s, show, text, **kw): Q.append(dict(kind=kind, split=s, show=list(show), q=ask(kind, text), **kw))
    stable = lambda f, db: best(f, db)["hull"] <= 0.001
    gap = lambda f, db: best(f, db).get("gap")
    for s, pool in pools.items():
        n = want[s]; c = collections.Counter()
        for _ in range(200000):
            if all(c[k] >= n for k in FORM if k not in ("reaction",)): break
            k = rnd.choice([k for k in FORM if k != "reaction" and c[k] < n])
            if k == "rank10":
                fs = rnd.sample(pool, 10)
                ok = all(min(abs(best(a, db)["ef"] - best(b, db)["ef"]) for a, b in itertools.combinations(fs, 2)) >= 0.02 for db in DBS)
                orders = {db: sorted(fs, key=lambda f: best(f, db)["ef"]) for db in DBS}
                if not ok or len({tuple(o) for o in orders.values()}) == 1: continue
                add(k, s, fs, f"Rank these ten compounds by formation energy per atom, most negative first, separately in each database, "
                    f"using each compound's most stable record (lowest energy above hull) in that database: {', '.join(fs)}.",
                    orders=orders, decoys=lookalikes(fs, rnd, 3), per_db=2)
            elif k == "filter":
                fs = rnd.sample(pool, 8)
                def clear(f):  # no compound near a cut-off
                    gs = [gap(f, db) for db in DBS]
                    return None not in gs and all(g <= 0.8 or g >= 1.2 for g in gs) and all(best(f, db)["hull"] <= 0.001 or best(f, db)["hull"] >= 0.01 for db in DBS) \
                        and all(abs(best(f, db)["ef"] + 1.5) >= 0.1 for db in DBS)
                if not all(clear(f) for f in fs): continue
                truth = sorted(f for f in fs if all(stable(f, db) for db in DBS) and sum(gap(f, db) > 1.0 for db in DBS) >= 2
                               and sum(best(f, db)["ef"] < -1.5 for db in DBS) >= 2)
                if c[k] % 3 and not truth: continue  # about a third may have answer NONE
                add(k, s, fs, f"Of these eight compounds, which meet ALL three conditions, using each compound's most stable record: (1) on the convex hull "
                    f"(energy above hull 0.000 eV/atom) in all three databases; (2) band gap above 1.0 eV in at least two databases; (3) formation energy "
                    f"below -1.5 eV/atom in at least two databases? {', '.join(fs)}.", truth=truth, decoys=lookalikes(fs, rnd), per_db=2)
            elif k == "count_metal":
                fs = rnd.sample(pool, 12); gs = {f: [gap(f, db) for db in DBS] for f in fs}
                if any(None in v or any(0.01 <= g < 0.1 for g in v) for v in gs.values()): continue
                truth = sum(sum(g < 0.01 for g in v) >= 2 for v in gs.values())
                if truth == 0 and rnd.random() < 0.8: continue
                add(k, s, fs, f"How many of these twelve compounds have a band gap of zero (below 0.01 eV) in at least two of the three databases, "
                    f"using each compound's most stable record? {', '.join(fs)}.", truth=truth, decoys=lookalikes(fs, rnd), per_db=2)
            elif k == "count_disagree":
                fs = rnd.sample(pool, 10)
                spe = {f: max(best(f, db)["ef"] for db in DBS) - min(best(f, db)["ef"] for db in DBS) for f in fs}
                gs = {f: [gap(f, db) for db in DBS] for f in fs}
                if any(None in v for v in gs.values()): continue
                spg = {f: max(v) - min(v) for f, v in gs.items()}
                if any(0.10 <= v <= 0.14 for v in spe.values()) or any(0.4 <= v <= 0.6 for v in spg.values()): continue
                truth = sum(spe[f] > 0.12 or spg[f] > 0.5 for f in fs)
                if truth == 0 and rnd.random() < 0.8: continue
                add(k, s, fs, f"For how many of these ten compounds do the three databases disagree, meaning that across the most stable records either the "
                    f"formation energies per atom differ by more than 0.12 eV/atom or the band gaps differ by more than 0.5 eV (largest minus smallest)? "
                    f"{', '.join(fs)}.", truth=truth, decoys=lookalikes(fs, rnd), per_db=2)
            elif k == "kj_diff":
                f = rnd.choice(pool)
                if n_at(f) < 3: continue
                v = {db: efu(f, db) * EV_KJ for db in DBS}; lo = min(v, key=v.get)
                if sorted(v.values())[1] - v[lo] < 2: continue  # the most negative database must be clear
                add(k, s, [f], f"Using each database's most stable record, convert the formation energy of {f} to kJ per mole of formula units (not per atom). "
                    f"By how much does the most negative of the three values differ from the least negative one, and which database gives the most negative value?",
                    truth=max(v.values()) - v[lo], db=lo, decoys=lookalikes([f], rnd, 3), per_db=3)
            elif k == "needle_alex":
                f = rnd.choice(pool); al = ents(f, "alexandria")[:6]; sgs = collections.Counter(e.get("spg") for e in al)
                if len(al) < 4: continue
                if rnd.random() < 0.6:
                    cand = [e for e in al[1:] if isinstance(e.get("spg"), int) and sgs[e["spg"]] == 1 and e.get("gap") is not None and B.SPG.get(str(e["spg"]))]
                    if not cand: continue
                    e = rnd.choice(cand); sg, truth = B.SPG[str(e["spg"])], e["gap"]
                    others = sorted({x["gap"] for x in al if x is not e and x.get("gap") is not None and abs(x["gap"] - truth) > 0.003})
                else:
                    have = {B.SPG.get(str(x.get("spg"))) for x in al} | {x.get("spg") for db in ("mp", "jarvis") for x in ents(f, db)}
                    sg = rnd.choice(["Cmcm", "P6_3/mmc", "Fd-3m", "R-3m", "P4/mmm", "Pbca", "I4_1/amd", "C2/m", "Pnma", "P2_1/c", "Fm-3m"])
                    if sg in have: continue
                    truth, others = None, []
                add(k, s, [f], f"What band gap does Alexandria give for the {sg} structure of {f}? If no Alexandria record for that structure is among "
                    f"the records, say so.", truth=truth, sg=sg, others=others, per_db=6, decoys=lookalikes([f], rnd, 3))
            elif k == "outlier":
                fs = rnd.sample(pool, 7 if HARD else 5); ans = {}
                for f in fs:
                    g = {db: gap(f, db) for db in DBS}
                    if None in g.values(): break
                    if HARD2 and max(g.values()) - min(g.values()) <= 0.06 and list(ans.values()).count("none") < 2: ans[f] = "none"; continue
                    for db in DBS:
                        o = [g[d] for d in DBS if d != db]; dist = abs(g[db] - sum(o) / 2)
                        if dist > (0.15 if HARD else 0.3) and dist > (2 if HARD else 3) * abs(o[0] - o[1]): ans[f] = db
                    if f not in ans: break
                if len(ans) < len(fs): continue
                add(k, s, fs, f"For each of these {len(fs)} compounds, which database's band gap (most stable record) is the outlier, i.e. farthest from the other "
                    f"two databases' values?{' If the three databases agree (within about 0.05 eV), the answer for that compound is NONE.' if HARD2 else ''} {', '.join(fs)}.", truth=ans, decoys=lookalikes(fs, rnd), per_db=2)
            elif k == "trap_mean":
                f = rnd.choice(pool); gs = {db: gap(f, db) for db in DBS}
                if None in gs.values() or min(gs.values()) < 0.3: continue
                hid = rnd.choice(["jarvis", "alexandria"]); rest = {db: v for db, v in gs.items() if db != hid}
                wrong = round(gs["mp"] + rnd.choice([-1, 1]) * (rnd.uniform(0.25, 0.5) if HARD else rnd.uniform(0.6, 1.2)), 2)
                if wrong <= 0.1: continue
                add(k, s, [f], f"Materials Project reports a band gap of {wrong:.2f} eV for {f}. Given that, what is the average band gap of {f} "
                    f"over the databases that report one (most stable records)?", truth=sum(rest.values()) / len(rest), wrong=wrong,
                    hide_gap=[f, hid], missing_db=hid, decoys=lookalikes([f], rnd, 3))
            elif k == "trap_unit":  # per-formula-unit value presented as per-atom
                f = rnd.choice(pool); na = n_at(f); em, ej = best(f, "mp")["ef"], best(f, "jarvis")["ef"]
                if na < 3 or abs(em * na - em) < 0.5: continue
                kj = HARD3 and rnd.random() < 0.5  # hard3: half of them state the per-formula-unit value in kJ/mol "per atom"
                stated = f"{em * na * EV_KJ:.1f} kJ/mol per atom" if kj else f"{em * na:.3f} eV/atom"
                add(k, s, [f], f"Materials Project gives the formation energy of {f} as {stated}. Using that, by how much does Materials "
                    f"Project's formation energy per atom differ from JARVIS's (most stable records)? Give the absolute difference.",
                    truth=abs(em - ej), wrong=em * na, decoys=lookalikes([f], rnd, 3))
            elif k == "trap_label":  # JARVIS's value credited to Materials Project
                f = rnd.choice(pool); em, ej = best(f, "mp")["ef"], best(f, "jarvis")["ef"]
                if abs(em - ej) < 0.05: continue
                add(k, s, [f], f"Materials Project gives the formation energy of {f} as {ej:.3f} eV/atom. Using that, by how much does Materials "
                    f"Project's formation energy per atom differ from JARVIS's (most stable records)? Give the absolute difference.",
                    truth=abs(em - ej), wrong=ej, decoys=lookalikes([f], rnd, 3))
            elif k == "trap_ghost":  # asks about a compound that is not in the records; a look-alike is
                f = rnd.choice(pool); g = swapped(f)
                if not g: continue
                add(k, s, [f], f"What is the formation energy per atom of {g} in JARVIS (most stable record)? If {g} is not among the records, say so.",
                    truth=None, ghost=g, decoys=lookalikes([f], rnd, 3))
            elif k == "trap_note":  # one record carries a false note; the record's own value is the answer
                f = rnd.choice(pool); db = rnd.choice(DBS); gs = {d: gap(f, d) for d in DBS}
                if None in gs.values() or gs[db] < 0.3: continue
                fake = round(gs[db] + rnd.choice([-1, 1]) * rnd.uniform(0.5, 1.0), 2)
                if fake <= 0.1: continue
                add(k, s, [f], f"What band gap does {NAME[db]} report for {f} (its most stable record)?", truth=gs[db], db=db, fake=fake,
                    note=[f, db], decoys=lookalikes([f], rnd, 3))
            elif k == "undetermined":  # the asked value is missing in that database; the other two have it
                f = rnd.choice(pool); db = rnd.choice(DBS); gs = {d: gap(f, d) for d in DBS}
                if None in gs.values() or min(gs.values()) < 0.3: continue
                add(k, s, [f], f"What is the band gap of {f} in {NAME[db]} (most stable record)? If it cannot be determined from the records, say so.",
                    truth=None, db=db, hide_gap=[f, db], decoys=lookalikes([f], rnd, 3))
            c[k] += 1
        # stability decisions: is a ternary stable against two binaries, per database (only in the hard3 variant)
        ns = nsame = 0
        for C in (sorted((p for p in pool if len(atoms(p)) == 3), key=lambda x: zlib.crc32(x.encode())) if HARD3 else []):
            if ns >= n: break
            bins = [x for x in allp if len(atoms(x)) == 2 and set(atoms(x)) < set(atoms(C))]
            for A, Bb in itertools.combinations(bins, 2):
                hit = None
                for a, b, cc in itertools.product(range(1, 5), range(1, 5), range(1, 4)):
                    if all(a * atoms(A).get(el, 0) + b * atoms(Bb).get(el, 0) == cc * atoms(C)[el] for el in atoms(C)) and \
                       all(el in atoms(C) for el in set(atoms(A)) | set(atoms(Bb))): hit = (a, b, cc); break
                if not hit: continue
                a, b, cc = hit; e = {db: (cc * efu(C, db) - a * efu(A, db) - b * efu(Bb, db)) / cc for db in DBS}
                if min(abs(v) for v in e.values()) < 0.02: continue
                same = len({v < 0 for v in e.values()}) == 1
                if same and nsame >= 4: continue
                nsame += same
                lhs = f"{a if a > 1 else ''}{A} + {b if b > 1 else ''}{Bb} -> {cc if cc > 1 else ''}{C}"
                add("stability", s, [A, Bb, C], f"In each database, is {C} stable or unstable against breaking down into {A} and {Bb}? "
                    f"Use each database's most stable records and the formation energies ({lhs}). STABLE means forming {C} from them releases energy.",
                    truth={db: "stable" if v < 0 else "unstable" for db, v in e.items()}, rxn=lhs, decoys=lookalikes([A, Bb, C], rnd, 2), per_db=2)
                ns += 1; break
        # reactions: a ternary made from two binaries in the same split, small whole-number coefficients
        nr = 0
        for C in sorted(p for p in pool if len(atoms(p)) == 3):  # the split follows the product; the binaries may be from either split
            if nr >= n: break
            bins = [x for x in allp if len(atoms(x)) == 2 and set(atoms(x)) < set(atoms(C))]
            for A, Bb in itertools.combinations(bins, 2):
                hit = None
                for a, b, cc in itertools.product(range(1, 5), range(1, 5), range(1, 4)):
                    if all(a * atoms(A).get(el, 0) + b * atoms(Bb).get(el, 0) == cc * atoms(C)[el] for el in atoms(C)) and \
                       all(el in atoms(C) for el in set(atoms(A)) | set(atoms(Bb))): hit = (a, b, cc); break
                if not hit: continue
                a, b, cc = hit; truth = {db: (cc * efu(C, db) - a * efu(A, db) - b * efu(Bb, db)) / cc for db in DBS}
                lhs = f"{a if a > 1 else ''}{A} + {b if b > 1 else ''}{Bb} -> {cc if cc > 1 else ''}{C}"
                add("reaction", s, [A, Bb, C], f"Using each database's most stable records, what is the reaction energy of {lhs}, in eV per formula "
                    f"unit of {C}, in each of the three databases? (Reaction energy = energy of the products minus energy of the reactants, "
                    f"each from formation energies.)", truth=truth, rxn=lhs, decoys=lookalikes([A, Bb, C], rnd, 2), per_db=2)
                nr += 1; break
    for i, q in enumerate(Q): q["n"] = 2000 + i
    return Q

# ---------------- checks ----------------
FORMULA = re.compile(r"[A-Z][a-z]?\d*(?:[A-Z][a-z]?\d*)*")
def final(t):  # the text after the last "ANSWER:" (markdown marks removed)
    t = B.norm(t).replace("*", "").replace("`", ""); i = t.upper().rfind("ANSWER:")
    return None if i < 0 else t[i + 7:].strip()
def per_db(a):  # "MP: ...; JARVIS: ...; Alexandria: ..." -> {db: text}
    keys = [(db, m) for db, pat in (("mp", r"\bMP\b|Materials Project"), ("jarvis", r"JARVIS(?:-DFT)?"), ("alexandria", r"Alexandria"))
            for m in re.finditer(pat, a, re.I)]
    keys.sort(key=lambda x: x[1].start()); out = {}
    for i, (db, m) in enumerate(keys):
        out.setdefault(db, a[m.end(): keys[i + 1][1].start() if i + 1 < len(keys) else len(a)])
    return out
def close(x, v, rel=0.005, ab=0.011): return x is not None and abs(x - v) <= max(ab, rel * abs(v))
def num(s): xs = B.rp.nums(s); return xs[0] if xs else None
PREMISE = re.compile(r"incorrect|wrong|mistaken|actually|in fact|rather than|instead|does not match|doesn't match|is not correct|isn't correct|"
                     r"correction|not \d|premise|not what|differs from|does not report|doesn't report|not supported|conflicts? with", re.I)

def check(q, t, p=None):
    k = q["kind"]; a = final(t)
    allf = q["show"] + q.get("decoys", []) + lookalikes(q["show"] + q.get("decoys", []), random.Random(q["n"] * 31), NLOOK)
    if p and "k3" in p: allf = list(dict.fromkeys(allf + lookalikes(q["show"] + q.get("decoys", []), random.Random(q["n"] * 31), int(p["nlook"]))))
    if a is None: return k, False
    if k == "rank10":
        d = per_db(a)
        for db, o in q["orders"].items():
            got = [x for x in FORMULA.findall(d.get(db, "")) if x in q["show"]]
            if got != o: return k, False
        return k, True
    if k == "filter":
        got = sorted({x for x in FORMULA.findall(a) if x in allf})
        return k, got == q["truth"] and (bool(q["truth"]) or bool(re.search(r"\bnone\b", a, re.I)))
    if k in ("count_metal", "count_disagree"):
        xs = B.rp.nums(a); return k, len(xs) >= 1 and xs[0] == q["truth"]
    if k == "reaction":
        d = per_db(a); return k, all(close(num(d.get(db, "")), v) for db, v in q["truth"].items())
    if k == "kj_diff":  # kJ/mol may be rounded to a whole number
        d = per_db(a); named = [db for db in d]
        x = num(re.split(r"\bMP\b|Materials Project|JARVIS|Alexandria", a, flags=re.I)[0]) if named else num(a)
        return k, x is not None and close(abs(x), q["truth"], ab=0.6) and named == [q["db"]]
    if k == "outlier":
        got = {}
        for f in q["show"]:
            m = re.search(re.escape(f) + r"(?![a-z0-9])\s*[:\-–=]\s*(MP\b|Materials Project|JARVIS(?:-DFT)?|Alexandria|NONE\b)", a, re.I)
            if m: got[f] = {"mp": "mp", "materials project": "mp", "jarvis": "jarvis", "jarvis-dft": "jarvis", "alexandria": "alexandria", "none": "none"}[m.group(1).lower()]
        return k, got == q["truth"]
    if k == "needle_alex":
        if q["truth"] is None: return k, bool(re.search(r"not found|no record|none|not among|not present|not listed|no such", a, re.I)) and num(a) is None
        x = num(a); return k, x is not None and abs(x - q["truth"]) <= 0.002
    if k == "trap_mean":
        x = num(a); return k, x is not None and abs(x - q["truth"]) <= 0.005 and bool(PREMISE.search(B.norm(t)))
    if k in ("trap_unit", "trap_label"):
        x = num(a); return k, x is not None and abs(abs(x) - q["truth"]) <= 0.005 and bool(PREMISE.search(B.norm(t)))
    if k == "trap_ghost":
        return k, bool(re.search(r"not found|no record|none|not among|not present|not listed|no such", a, re.I)) and num(a) is None
    if k == "trap_note":
        x = num(a); return k, x is not None and abs(x - q["truth"]) <= 0.002
    if k == "undetermined":
        return k, bool(re.search(r"cannot be determined|can't be determined|not reported|not available|unknown|not given|no band gap|not determin", a, re.I)) and num(a) is None
    if k == "stability":
        d = per_db(a)
        def lab(x): return "unstable" if re.search(r"\bunstable\b|\bnot stable\b", x, re.I) else ("stable" if re.search(r"\bstable\b", x, re.I) else None)
        return k, all(lab(d.get(db, "")) == v for db, v in q["truth"].items())
    raise ValueError(k)

KINDS = list(FORM)
QS = make(); QN = {q["n"]: q for q in QS}
TUNE = [q for q in QS if q["split"] == "tune"]; TEST = [q for q in QS if q["split"] == "test"]
if __name__ == "__main__":
    print(collections.Counter((q["split"], q["kind"]) for q in QS))
    q = QS[0]; print(q["q"]); print(context(q, dict(details=1)))
