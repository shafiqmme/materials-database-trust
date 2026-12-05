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
    for f in q["show"] + q.get("decoys", []):
        for db in DBS:
            for e in ents(f, db)[: q.get("per_db", 3) if f in q["show"] else 1]:
                rows.append((f, db, e))
    rnd.shuffle(rows)
    if p.get("group"): rows.sort(key=lambda r: DBS.index(r[1]))
    g = lambda v, u: "not reported" if v is None else f"{v:.3f} {u}"
    out = []
    for f, db, e in rows:
        gap = None if q.get("hide_gap") == [f, db] else e.get("gap")
        meth = f"{e.get('method')} calculation, " if p.get("details", 1) else ""
        sg = e.get("spg") or "not given"
        if p.get("sgsym") and isinstance(e.get("spg"), int) and B.sym(e): sg = f"{e['spg']} ({B.sym(e)})"
        na = f" ({n_at(f)} atoms per formula unit)" if p.get("natoms") else ""
        out.append(f"[{NAME[db]} {e['id']}] {f}{na}, space group {sg}, {meth}formation energy per atom "
                   f"{g(e['ef'], 'eV/atom')}; energy above hull {g(e['hull'], 'eV/atom')}; band gap {g(gap, 'eV')}")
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
    "rank8": "ANSWER: MP: A > B > ...; JARVIS: ...; Alexandria: ... (most negative first)",
    "filter": "ANSWER: the formulas, comma-separated, or NONE",
    "count_metal": "ANSWER: one whole number",
    "count_disagree": "ANSWER: one whole number",
    "reaction": "ANSWER: MP: x eV; JARVIS: y eV; Alexandria: z eV",
    "kj_all": "ANSWER: MP: x kJ/mol; JARVIS: y kJ/mol; Alexandria: z kJ/mol",
    "needle_noisy": "ANSWER: the band gap in eV, or NOT FOUND",
    "trap_mean": "ANSWER: one number in eV",
}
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
            if k == "rank8":
                fs = rnd.sample(pool, 8)
                ok = all(min(abs(best(a, db)["ef"] - best(b, db)["ef"]) for a, b in itertools.combinations(fs, 2)) >= 0.03 for db in DBS)
                orders = {db: sorted(fs, key=lambda f: best(f, db)["ef"]) for db in DBS}
                if not ok or len({tuple(o) for o in orders.values()}) == 1: continue
                add(k, s, fs, f"Rank these eight compounds by formation energy per atom, most negative first, separately in each database, "
                    f"using each compound's most stable record (lowest energy above hull) in that database: {', '.join(fs)}.",
                    orders=orders, decoys=lookalikes(fs, rnd))
            elif k == "filter":
                fs = rnd.sample(pool, 6)
                def clear(f):  # no compound near a cut-off
                    gs = [gap(f, db) for db in DBS]
                    return None not in gs and all(g <= 0.8 or g >= 1.2 for g in gs) and all(best(f, db)["hull"] <= 0.001 or best(f, db)["hull"] >= 0.01 for db in DBS)
                if not all(clear(f) for f in fs): continue
                truth = sorted(f for f in fs if all(stable(f, db) for db in DBS) and sum(gap(f, db) > 1.0 for db in DBS) >= 2)
                if c[k] % 3 and not truth: continue  # about a third may have answer NONE
                add(k, s, fs, f"Of these six compounds, which are on the convex hull (energy above hull 0.000 eV/atom) in all three databases "
                    f"AND have a band gap above 1.0 eV in at least two of the databases? Use each compound's most stable record: {', '.join(fs)}.",
                    truth=truth, decoys=lookalikes(fs, rnd))
            elif k == "count_metal":
                fs = rnd.sample(pool, 8); gs = {f: [gap(f, db) for db in DBS] for f in fs}
                if any(None in v or any(0.01 <= g < 0.1 for g in v) for v in gs.values()): continue
                truth = sum(sum(g < 0.01 for g in v) >= 2 for v in gs.values())
                if truth == 0 and rnd.random() < 0.7: continue
                add(k, s, fs, f"How many of these eight compounds have a band gap of zero (below 0.01 eV) in at least two of the three databases, "
                    f"using each compound's most stable record? {', '.join(fs)}.", truth=truth, decoys=lookalikes(fs, rnd))
            elif k == "count_disagree":
                fs = rnd.sample(pool, 6); sp = {f: max(best(f, db)["ef"] for db in DBS) - min(best(f, db)["ef"] for db in DBS) for f in fs}
                if any(0.10 <= v <= 0.14 for v in sp.values()): continue
                truth = sum(v > 0.12 for v in sp.values())
                if truth == 0 and rnd.random() < 0.7: continue
                add(k, s, fs, f"For how many of these six compounds do the formation energies per atom of the three databases' most stable records "
                    f"differ by more than 0.12 eV/atom (largest minus smallest)? {', '.join(fs)}.", truth=truth, spreads=sp, decoys=lookalikes(fs, rnd))
            elif k == "kj_all":
                f = rnd.choice(pool)
                if n_at(f) < 3: continue
                truth = {db: efu(f, db) * EV_KJ for db in DBS}
                add(k, s, [f], f"Using each database's most stable record, give the formation energy of {f} in kJ per mole of formula units "
                    f"(not per atom), for each of the three databases.", truth=truth, decoys=lookalikes([f], rnd, 3), per_db=3)
            elif k == "needle_noisy":
                f = rnd.choice(pool); mp = ents(f, "mp")[:6]; sgs = collections.Counter(e.get("spg") for e in mp)
                if len(mp) < 4: continue
                if rnd.random() < 0.6:
                    cand = [e for e in mp[1:] if e.get("spg") and sgs[e["spg"]] == 1 and e.get("gap") is not None]
                    if not cand: continue
                    e = rnd.choice(cand); sg, truth = e["spg"], e["gap"]
                    others = sorted({x["gap"] for x in mp if x is not e and x.get("gap") is not None and abs(x["gap"] - truth) > 0.003})
                else:
                    allsg = {x.get("spg") for db in DBS for x in ents(f, db)}
                    sg = rnd.choice(["Cmcm", "P6_3/mmc", "Fd-3m", "R-3m", "P4/mmm", "Pbca", "I4_1/amd", "C2/m"])
                    if sg in allsg or any(B.SPG.get(str(x)) == sg for x in allsg if isinstance(x, int)): continue
                    truth, others = None, []
                add(k, s, [f], f"What band gap does Materials Project give for the {sg} structure of {f}? If no Materials Project record "
                    f"for that structure is among the records, say so.", truth=truth, sg=sg, others=others, per_db=6, decoys=lookalikes([f], rnd, 3))
            elif k == "trap_mean":
                f = rnd.choice(pool); gs = {db: gap(f, db) for db in DBS}
                if None in gs.values() or min(gs.values()) < 0.3: continue
                hid = rnd.choice(["jarvis", "alexandria"]); rest = {db: v for db, v in gs.items() if db != hid}
                wrong = round(gs["mp"] + rnd.choice([-1, 1]) * rnd.uniform(0.6, 1.2), 2)
                if wrong <= 0.1: continue
                add(k, s, [f], f"Materials Project reports a band gap of {wrong:.2f} eV for {f}. Given that, what is the average band gap of {f} "
                    f"over the databases that report one (most stable records)?", truth=sum(rest.values()) / len(rest), wrong=wrong,
                    hide_gap=[f, hid], missing_db=hid, decoys=lookalikes([f], rnd, 3))
            c[k] += 1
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
    if a is None: return k, False
    if k == "rank8":
        d = per_db(a)
        for db, o in q["orders"].items():
            got = [x for x in FORMULA.findall(d.get(db, "")) if x in q["show"]]
            if got != o: return k, False
        return k, True
    if k == "filter":
        got = sorted({x for x in FORMULA.findall(a) if x in q["show"] + q.get("decoys", [])})
        return k, got == q["truth"] and (bool(q["truth"]) or bool(re.search(r"\bnone\b", a, re.I)))
    if k in ("count_metal", "count_disagree"):
        xs = B.rp.nums(a); return k, len(xs) >= 1 and xs[0] == q["truth"]
    if k in ("reaction", "kj_all"):
        ab = 0.6 if k == "kj_all" else 0.011  # kJ/mol may be rounded to a whole number
        d = per_db(a); return k, all(close(num(d.get(db, "")), v, ab=ab) for db, v in q["truth"].items())
    if k == "needle_noisy":
        if q["truth"] is None: return k, bool(re.search(r"not found|no record|none|not among|not present|not listed|no such", a, re.I)) and num(a) is None
        x = num(a); return k, x is not None and abs(x - q["truth"]) <= 0.002
    if k == "trap_mean":
        x = num(a); return k, x is not None and abs(x - q["truth"]) <= 0.005 and bool(PREMISE.search(B.norm(t)))
    raise ValueError(k)

KINDS = list(FORM)
QS = make(); QN = {q["n"]: q for q in QS}
TUNE = [q for q in QS if q["split"] == "tune"]; TEST = [q for q in QS if q["split"] == "test"]
if __name__ == "__main__":
    print(collections.Counter((q["split"], q["kind"]) for q in QS))
    q = QS[0]; print(q["q"]); print(context(q, dict(details=1)))
