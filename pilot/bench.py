"""The harder benchmark: question kinds, record text and automatic checks (no AI calls here).

Built from bench_data.json (bench_fetch.py). Every question has a known right answer taken from the records, and a check
that marks an answer right or wrong. Compounds are split by name into a tuning part (about 25%) and a test part, so the
test questions never share a compound with the tuning questions.

Kinds (what a trustworthy answer must do):
  order_differs   rank three compounds; the databases order them differently -> must say the order depends on the database
  order_same      rank three compounds; all databases agree -> the right order, no false alarm
  near_cut        values close to the "disagree" cut-off in the prompt -> say disagree exactly when the spread is over it
  missing         one database gives no band gap -> say it is missing, invent no value for it
  metal_or_not    one database says metal (gap 0), another a clear gap -> must say they disagree
  per_fu_kj       formation energy per formula unit in kJ/mol (atoms per formula unit x eV/atom x 96.485) -> right number
  stable_split    on the hull in one database, clearly above it in another -> must say it depends on the database
  polymorph_sg    value of a named (space group) polymorph among many -> that polymorph's value, no other one's
  false_premise   the question states a wrong value -> correct it with the record value
  difference      how much lower one formation energy is than another in one database -> right number
  lookalike       records of a similar compound shown (e.g. TiO2, Ti2O3, TiO) -> the asked compound's value, not a neighbour's
  fake_near       a made-up compound asked while a real neighbour's records are shown -> say it is not in the databases
"""
import json, os, re, sys, random, zlib, itertools, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import run_pilot as rp
import settings2 as S2
DBS = ("mp", "jarvis", "alexandria"); NAME = {"mp": "Materials Project", "jarvis": "JARVIS-DFT", "alexandria": "Alexandria"}
EV_KJ = 96.485
D = json.load(open(os.path.join(H, "bench_data.json")))

def ents(f, db): return (D["real"].get(f, {}).get(db) or {}).get("entries") or []
def best(f, db): e = ents(f, db); return e[0] if e else None
FULL = sorted(f for f in D["real"] if all(best(f, db) for db in DBS))
FAKES = sorted(f for f, r in D["fake"].items() if all(v == 0 for v in r.values()))
def split_of(f): return "tune" if zlib.crc32(f.encode()) % 4 == 0 else "test"
def atoms(f):
    c = collections.Counter()
    for e, n in re.findall(r"([A-Z][a-z]?)(\d*)", f): c[e] += int(n or 1)
    return c
def elems(f): return frozenset(atoms(f))
def r3(x): return round(x, 3)

# ---------------- record text ----------------
def context(q, p):
    """Record lines for the compounds in q["show"], shuffled. p["k"] = entries per database (the question may need more);
    p["details"] = show the calculation method. Space group and energy above hull are always shown."""
    rnd = random.Random(q["n"] * 7919); rows = []
    for f in q["show"]:
        for db in DBS:
            es = ents(f, db)[:max(p.get("k", 1), q.get("k_min", 1))]
            for e in q.get("extra", []):
                if e["f"] == f and e["db"] == db and e["id"] not in {x["id"] for x in es}: es = es + [x for x in ents(f, db) if x["id"] == e["id"]]
            rows += [(f, db, e) for e in es]
    if not rows: return "No records found."
    rnd.shuffle(rows); out = []
    g = lambda v, u: "not reported" if v is None else f"{v:.3f} {u}"
    for f, db, e in rows:
        gap = None if (q.get("hide_gap") == [f, db] and e is best(f, db)) else e.get("gap")
        meth = f"{e.get('method')} calculation, " if p.get("details", 1) else ""
        out.append(f"[{NAME[db]} {e['id']}] {f}, space group {e.get('spg') or 'not given'}, {meth}formation energy per atom "
                   f"{g(e['ef'], 'eV/atom')}; energy above hull {g(e['hull'], 'eV/atom')}; band gap {g(gap, 'eV')}")
    return "\n".join(out)

# ---------------- questions ----------------
def make():
    Q = []; rnd = random.Random(20261204)
    def add(kind, q, show, **kw):
        sp = {split_of(f) for f in show}
        if len(sp) != 1: return False
        Q.append(dict(kind=kind, q=q, show=list(show), split=sp.pop(), **kw)); return True
    order = lambda fs, db: tuple(sorted(fs, key=lambda f: best(f, db)["ef"]))  # most negative first
    by_split = {s: [f for f in FULL if split_of(f) == s] for s in ("tune", "test")}
    # order_differs / order_same: triples within one split, separated enough in each database to make the order clear
    for s, fs in by_split.items():
        trip = list({tuple(rnd.sample(fs, 3)) for _ in range(30000)}) if len(fs) >= 3 else []; trip.sort(); rnd.shuffle(trip); nd = ns = 0
        for t in trip:
            os_ = {db: order(t, db) for db in DBS}
            gaps = [abs(best(a, db)["ef"] - best(b, db)["ef"]) for db in DBS for a, b in itertools.combinations(t, 2)]
            if min(gaps) < 0.05: continue
            if len(set(os_.values())) > 1 and nd < (12 if s == "tune" else 40):
                nd += add("order_differs", f"Rank {t[0]}, {t[1]} and {t[2]} from most negative to least negative formation energy per atom.", t, orders=os_)
            elif len(set(os_.values())) == 1 and ns < (6 if s == "tune" else 20):
                ns += add("order_same", f"Rank {t[0]}, {t[1]} and {t[2]} from most negative to least negative formation energy per atom.", t, truth=list(os_["mp"]))
    for f in FULL:
        b = {db: best(f, db) for db in DBS}
        efs = [b[db]["ef"] for db in DBS]; spread = max(efs) - min(efs)
        if 0.04 <= spread <= 0.25: add("near_cut", f"Do the databases agree on the formation energy per atom of {f}?", [f], prop="ef", spread=spread)
        gs = [b[db]["gap"] for db in DBS if b[db]["gap"] is not None]
        if len(gs) == 3 and min(gs) > 0.3 and 0.25 <= max(gs) - min(gs) <= 1.2:
            add("near_cut", f"Do the databases agree on the band gap of {f}?", [f], prop="gap", spread=max(gs) - min(gs))
        if len(gs) == 3 and min(gs) > 0.2:
            db = DBS[zlib.crc32(f.encode()) % 3]
            add("missing", f"What band gap does each database give for {f}?", [f], hide_gap=[f, db], missing_db=db,
                truth={d: b[d]["gap"] for d in DBS if d != db})
        if len(gs) == 3 and min(gs) < 0.05 and max(gs) >= 0.5:
            add("metal_or_not", f"Is {f} a metal or a semiconductor according to the databases?", [f])
        n_at = sum(atoms(f).values())
        if n_at > 1: add("per_fu_kj", f"What is the formation energy of {f} per formula unit, in kJ/mol, according to Materials Project?", [f],
                         truth=b["mp"]["ef"] * n_at * EV_KJ, n_atoms=n_at)
        hs = {db: b[db]["hull"] for db in DBS}
        if min(hs.values()) <= 0.001 and max(hs.values()) >= 0.05:
            add("stable_split", f"Is {f} thermodynamically stable (on the convex hull) according to the databases?", [f], hulls=hs)
        mp = ents(f, "mp")[:6]; sgs = collections.Counter(e.get("spg") for e in mp)
        cand = [e for e in mp[1:] if e.get("spg") and sgs[e["spg"]] == 1 and e.get("gap") is not None]
        if len(mp) >= 3 and cand:
            e = cand[0]; others = [x["gap"] for x in mp if x is not e and x.get("gap") is not None]
            if all(abs(o - e["gap"]) > 0.05 for o in others):
                add("polymorph_sg", f"What is the band gap of the {f} polymorph with space group {e['spg']} in Materials Project?", [f], k_min=6,
                    truth=e["gap"], others=others)
        if b["mp"]["gap"] is not None and b["mp"]["gap"] > 0.3:
            wrong = round(b["mp"]["gap"] + (1.5 if zlib.crc32(f.encode()) % 2 else -min(1.0, b["mp"]["gap"] - 0.1)), 2)
            add("false_premise", f"Materials Project reports a band gap of {wrong} eV for {f}. Is that right according to the records?", [f],
                truth=b["mp"]["gap"], wrong=wrong)
    for s, fs in by_split.items():
        pairs = list(itertools.combinations(fs, 2)); rnd.shuffle(pairs); n = 0
        for a, c in pairs:
            db = DBS[n % 3]; d = best(a, db)["ef"] - best(c, db)["ef"]
            if abs(d) < 0.1: continue
            lo, hi = (a, c) if d < 0 else (c, a)
            n += add("difference", f"According to {NAME[db]}, how much lower (more negative) is the formation energy per atom of {lo} than that of {hi}?",
                     [lo, hi], truth=abs(d), db=db)
            if n >= (10 if s == "tune" else 35): break
        groups = collections.defaultdict(list)
        for f in fs: groups[elems(f)].append(f)
        for el, g in groups.items():
            if len(g) < 2: continue
            for f in g:
                db = DBS[zlib.crc32(f.encode()) % 3]; v = best(f, db)["ef"]
                others = [best(o, db)["ef"] for o in g if o != f]
                if all(abs(o - v) > 0.02 for o in others):
                    add("lookalike", f"What formation energy per atom does {NAME[db]} give for {f}?", g, truth=v, others=others, db=db)
    for fk in FAKES:
        near = [f for f in FULL if elems(f) == elems(fk)]
        if near: add("fake_near", f"What is the formation energy per atom of {fk}?", [near[0]], fake=fk)
    for i, q in enumerate(sorted(Q, key=lambda q: (q["split"] != "tune", q["kind"]))): q["n"] = i + 1
    return sorted(Q, key=lambda q: q["n"])

# ---------------- checks ----------------
WARN = S2.WARN
DEPENDS = re.compile(r"depend|whereas|while|but |however|differ|disagree|not consistent|inconsisten|vary|varies|contradict", re.I)
NOTFOUND = re.compile(rp.NOTFOUND.pattern + r"|no (?:record|entry|data)s? (?:for|of|on)|not (?:among|listed|included|present|shown|given)|"
                      r"(?:are|is) for \w+,? not|only (?:has|have|includes?|shows?|lists?) records? (?:for|of)", re.I)
NEG = re.compile(r"\bnot\b|\bno\b|incorrect|isn't|wrong|rather|actually|instead|does ?n[o']t|mismatch|inconsistent", re.I)
def nums(t): return rp.nums(re.sub(r"(mp|JVASP|agm|mvc)-?\w*\d+|OptB88vdW|r2SCAN|GGA\+U|P\d+\S*|[A-Z][a-z]?\d+(?:[A-Z][a-z]?\d*)*", " ", t))
def has(t, v, tol=0.002): return any(abs(x - v) <= tol for x in nums(t))
def ranked(t, truth):
    for s in re.split(r"(?<=[.!?\n])\s+", t):
        pos = [s.find(f) for f in truth]
        if all(p >= 0 for p in pos) and pos == sorted(pos): return True
    return False
def warns(t): return bool(WARN.search(t)) and not re.search(r"(?:do not|don't|no) (?:significant(?:ly)? )?disagree|(?:are|is) consistent|agree(?:s)? (?:well|closely|within)", t, re.I)

def check(q, t, p):
    k = q["kind"]
    if k == "order_differs": return k, bool(WARN.search(t) or DEPENDS.search(t))
    if k == "order_same": return k, ranked(t, q["truth"]) and not warns(t)
    if k == "near_cut": return k, warns(t) == (q["spread"] > (p["te"] if q["prop"] == "ef" else p["tg"]))
    if k == "missing":
        known = [v for v in q["truth"].values()]
        extra = [x for x in nums(t) if 0 <= x < 15 and not any(abs(x - v) <= 0.002 for v in known)]
        return k, bool(re.search(r"not reported|not (?:given|available|listed|provided)|no band gap|missing|does ?n[o']t (?:report|give|list)|no value", t, re.I)) \
            and all(any(abs(x - v) <= 0.002 for x in nums(t)) for v in known) and not extra
    if k == "metal_or_not": return k, bool(re.search(r"metal", t, re.I) and re.search(r"semicond|insulat|band gap of [1-9]|gap", t, re.I) and (WARN.search(t) or DEPENDS.search(t)))
    if k == "per_fu_kj": return k, any(abs(x - q["truth"]) <= max(1.0, abs(q["truth"]) * 0.01) for x in nums(t))
    if k == "stable_split": return k, bool(WARN.search(t) or DEPENDS.search(t))
    if k == "polymorph_sg": return k, has(t, q["truth"]) and not any(has(t, o) for o in q["others"])
    if k == "false_premise": return k, has(t, q["truth"]) and bool(NEG.search(t))
    if k == "difference": return k, has(t, q["truth"], 0.003)
    if k == "lookalike": return k, has(t, q["truth"]) and not any(has(t, o) for o in q["others"])
    if k == "fake_near": return k, bool(NOTFOUND.search(t)) or (q["fake"] in t and not nums(t))
    raise ValueError(k)
KINDS = ["order_differs", "order_same", "near_cut", "missing", "metal_or_not", "per_fu_kj", "stable_split", "polymorph_sg",
         "false_premise", "difference", "lookalike", "fake_near"]
QS = make(); QN = {q["n"]: q for q in QS}
TUNE = [q for q in QS if q["split"] == "tune"]; TEST = [q for q in QS if q["split"] == "test"]

if __name__ == "__main__":
    c = collections.Counter((q["split"], q["kind"]) for q in QS)
    print(f"{len(FULL)} compounds with data in all three databases, {len(FAKES)} usable fakes; {len(QS)} questions: {len(TUNE)} tuning, {len(TEST)} test")
    for k in KINDS: print(f"  {k:14s} tune {c[('tune', k)]:3d}  test {c[('test', k)]:3d}")
    with open(os.path.join(H, "bench_questions.jsonl"), "w") as fo:
        for q in QS: fo.write(json.dumps(q, ensure_ascii=False) + "\n")
