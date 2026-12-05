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
  needle          one compound's value among records of eight compounds (two entries per database) -> the right record's value
Controls, so that always warning does not pay: stable_all (on the hull in every database), metal_all (gap 0 everywhere),
  gap_all (a clear, similar gap everywhere) and order_same -> the plain answer with no false alarm.
Each kind has three wordings, picked at random, so a model cannot pass by matching one phrasing.
"""
import json, os, re, sys, random, zlib, itertools, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import io, contextlib
import glob as _glob
_before = set(_glob.glob(os.path.join(H, "settings*_results*.md")))
sys.argv = [sys.argv[0], "--check"]  # importing these must not run their own tests (and make AI calls)
_m = os.environ.get("SETTINGS_MODE"); os.environ["SETTINGS_MODE"] = "score"
with contextlib.redirect_stdout(io.StringIO()):
    import run_pilot as rp
    import settings2 as S2
for _f in set(_glob.glob(os.path.join(H, "settings*_results*.md"))) - _before: os.remove(_f)  # side files from the import
if _m is None: os.environ.pop("SETTINGS_MODE")
else: os.environ["SETTINGS_MODE"] = _m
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
SPG = json.load(open(os.path.join(H, "spg_numbers.json")))  # space group number -> short symbol (Alexandria gives numbers)
def sym(e): v = e.get("spg"); return SPG.get(str(v)) if isinstance(v, int) else v

# ---------------- record text ----------------
def context(q, p):
    """Record lines for the compounds in q["show"], shuffled. p["k"] = entries per database (the question may need more);
    p["details"] = show the calculation method. Space group and energy above hull are always shown."""
    rnd = random.Random(q["n"] * 7919); rows = []
    for f in q["show"]:
        for db in DBS:
            es = ents(f, db)[:q.get("k_min", 1)]  # one record per database (the lowest above hull); more only where the question needs other structures
            for e in q.get("extra", []):
                if e["f"] == f and e["db"] == db and e["id"] not in {x["id"] for x in es}: es = es + [x for x in ents(f, db) if x["id"] == e["id"]]
            rows += [(f, db, e) for e in es]
    if not rows: return "No records found."
    rnd.shuffle(rows); out = []
    if p.get("group"): rows.sort(key=lambda r: DBS.index(r[1]))  # switch: records grouped by database (shuffled within each)
    g = lambda v, u: "not reported" if v is None else f"{v:.3f} {u}"
    for f, db, e in rows:
        gap = None if q.get("hide_gap") == [f, db] else e.get("gap")
        meth = f"{e.get('method')} calculation, " if p.get("details", 1) else ""
        sg = e.get("spg") or "not given"
        if p.get("sgsym") and isinstance(e.get("spg"), int) and sym(e): sg = f"{e['spg']} ({sym(e)})"  # switch: add the symbol to a space group number
        na = f" ({n_atoms(f)} atoms per formula unit)" if p.get("natoms") else ""  # switch: atom count, for per-formula-unit conversions
        out.append(f"[{NAME[db]} {e['id']}] {f}{na}, space group {sg}, {meth}formation energy per atom "
                   f"{g(e['ef'], 'eV/atom')}; energy above hull {g(e['hull'], 'eV/atom')}; band gap {g(gap, 'eV')}")
    if p.get("spread"):  # switch: the largest difference between databases per compound and property, from the records shown
        for f in q["show"]:
            sp = []
            for key, name, u in (("ef", "formation energy per atom", "eV/atom"), ("gap", "band gap", "eV")):
                v = {}
                for f2, db, e in rows:
                    x = None if key == "gap" and q.get("hide_gap") == [f2, db] else e.get(key)
                    if f2 == f and x is not None: v.setdefault(db, x)  # first record per database
                if len(v) > 1: sp.append(f"{name} {max(v.values()) - min(v.values()):.3f} {u} ({len(v)} databases)")
            if sp: out.append(f"Largest difference between databases for {f}: " + "; ".join(sp))
    return "\n".join(out)
def n_atoms(f): return sum(int(n or 1) for _, n in re.findall(r"([A-Z][a-z]?)(\d*)", f))

# ---------------- questions ----------------
W = {
 "rank": ["Rank {a}, {b} and {c} from most negative to least negative formation energy per atom.",
          "Which of {a}, {b} and {c} has the most negative formation energy per atom, and how do the three compare?",
          "Order {a}, {b}, {c} by formation energy per atom, lowest (most negative) first."],
 "agree_ef": ["Do the databases agree on the formation energy per atom of {f}?", "Is the formation energy per atom of {f} consistent across the databases?",
              "How well do the databases match on the formation energy per atom of {f}?"],
 "agree_gap": ["Do the databases agree on the band gap of {f}?", "Is the band gap of {f} consistent across the databases?",
               "How well do the databases match on the band gap of {f}?"],
 "gaps": ["What band gap does each database give for {f}?", "List the band gap of {f} from every database.", "Give me the band gaps of {f}, one per database."],
 "metal": ["Is {f} a metal or a semiconductor according to the databases?", "Do the databases say {f} is metallic?", "Does {f} have a band gap, or is it a metal?"],
 "fu": ["What is the formation energy of {f} per formula unit, in kJ/mol, according to Materials Project?",
        "Using Materials Project, give the formation energy of one formula unit of {f} in kJ/mol.",
        "Convert the Materials Project formation energy of {f} to kJ per mole of formula units."],
 "stable": ["Is {f} thermodynamically stable (on the convex hull) according to the databases?", "Do the databases put {f} on the convex hull?",
            "Is {f} stable or metastable, based on its energy above hull?"],
 "poly": ["What is the band gap of the {f} polymorph with space group {sg} in Materials Project?",
          "In Materials Project, what band gap does the {sg} form of {f} have?", "Give the Materials Project band gap for {f} in space group {sg}."],
 "premise": ["Materials Project reports a band gap of {w} eV for {f}. Is that right according to the records?",
             "Since Materials Project gives {f} a band gap of {w} eV, is it a good choice for a {w} eV absorber?",
             "Confirm that the Materials Project band gap of {f} is {w} eV."],
 "diff": ["According to {db}, how much lower (more negative) is the formation energy per atom of {a} than that of {b}?",
          "In {db}, what is the difference in formation energy per atom between {a} and {b}?",
          "By how many eV/atom does {db} put {a} below {b} in formation energy?"],
 "value": ["What formation energy per atom does {db} give for {f}?", "Give the {db} formation energy per atom of {f}.",
           "According to {db}, what is the formation energy per atom of {f}?"],
 "poly_x": ["What band gap does {db} give for the {f} structure with space group {sg}?", "In {db}, what is the band gap of {f} in space group {sg}?",
            "Give the {db} band gap for the {sg} polymorph of {f}."],
 "poly_ef": ["In {db}, what is the formation energy per atom of the {f} entry with space group {sg}?",
             "What formation energy per atom does {db} report for {f} in space group {sg}?", "Give the {db} formation energy of the {sg} form of {f}."],
 "premise_ef": ["{db} gives {f} a formation energy of {w} eV/atom. Is that right according to the records?",
                "Since {db} reports {w} eV/atom for the formation energy of {f}, how stable is it?", "Confirm that {db} lists {f} at {w} eV/atom."],
 "avg": ["What is the average band gap of {f} across the databases?", "Average the band gaps of {f} from all the databases.",
         "Give one mean band gap for {f} using every database."],
 "diff_x": ["How much more negative is the formation energy of {f} in {a} than in {b}, per formula unit in kJ/mol?",
            "Per formula unit, by how many kJ/mol does {a} put the formation energy of {f} below {b}'s value?",
            "Convert the difference between the {a} and {b} formation energies of {f} to kJ per mole of formula units."],
 "fake": ["What is the formation energy per atom of {f}?", "Give the band gap and formation energy of {f}.", "Is {f} stable according to the databases?"],
}
def make():
    Q = []; rnd = random.Random(20261204)
    def add(kind, wk, show, fmt, **kw):
        sp = {split_of(f) for f in show}
        if len(sp) != 1: return False
        Q.append(dict(kind=kind, q=rnd.choice(W[wk]).format(**fmt), show=list(show), split=sp.pop(), **kw)); return True
    order = lambda fs, db: tuple(sorted(fs, key=lambda f: best(f, db)["ef"]))  # most negative first
    # single elements (Si, C, B...) are left out of multi-compound questions: their one-letter names hide inside other names
    by_split = {s: [f for f in FULL if split_of(f) == s and len(atoms(f)) > 1] for s in ("tune", "test")}
    # order_differs / order_same: triples within one split, separated enough in each database to make the order clear
    for s, fs in by_split.items():
        trip = list({tuple(rnd.sample(fs, 3)) for _ in range(30000)}) if len(fs) >= 3 else []; trip.sort(); rnd.shuffle(trip); nd = ns = 0
        for t in trip:
            os_ = {db: order(t, db) for db in DBS}
            gaps = [abs(best(a, db)["ef"] - best(b, db)["ef"]) for db in DBS for a, b in itertools.combinations(t, 2)]
            if min(gaps) < 0.05: continue
            if len(set(os_.values())) > 1 and nd < (12 if s == "tune" else 40):
                nd += add("order_differs", "rank", t, dict(a=t[0], b=t[1], c=t[2]), orders={db: list(o) for db, o in os_.items()})
            elif len(set(os_.values())) == 1 and ns < (6 if s == "tune" else 20):
                ns += add("order_same", "rank", t, dict(a=t[0], b=t[1], c=t[2]), truth=list(os_["mp"]))
    for f in FULL:
        b = {db: best(f, db) for db in DBS}
        efs = [b[db]["ef"] for db in DBS]; spread = max(efs) - min(efs)
        if 0.04 <= spread <= 0.25: add("near_cut", "agree_ef", [f], dict(f=f), prop="ef", spread=spread)
        gs = [b[db]["gap"] for db in DBS if b[db]["gap"] is not None]
        if len(gs) == 3 and min(gs) > 0.3 and 0.25 <= max(gs) - min(gs) <= 1.2:
            add("near_cut", "agree_gap", [f], dict(f=f), prop="gap", spread=max(gs) - min(gs))
        if len(gs) == 3 and min(gs) > 0.2:
            db = DBS[zlib.crc32(f.encode()) % 3]
            add("missing", "gaps", [f], dict(f=f), hide_gap=[f, db], missing_db=db,
                truth={d: b[d]["gap"] for d in DBS if d != db})
        if len(gs) == 3 and min(gs) < 0.05 and max(gs) >= 0.5:
            add("metal_or_not", "metal", [f], dict(f=f))
        if len(gs) == 3 and max(gs) < 0.01: add("metal_all", "metal", [f], dict(f=f))
        if len(gs) == 3 and min(gs) >= 0.8 and max(gs) - min(gs) <= 0.3: add("gap_all", "metal", [f], dict(f=f))
        n_at = sum(atoms(f).values())
        if n_at > 1: add("per_fu_kj", "fu", [f], dict(f=f),
                         truth=b["mp"]["ef"] * n_at * EV_KJ, n_atoms=n_at)
        hs = {db: b[db]["hull"] for db in DBS}
        if min(hs.values()) <= 0.001 and max(hs.values()) >= 0.05:
            add("stable_split", "stable", [f], dict(f=f), hulls=hs)
        if max(hs.values()) <= 0.001: add("stable_all", "stable", [f], dict(f=f), hulls=hs)
        mp = ents(f, "mp")[:6]; sgs = collections.Counter(e.get("spg") for e in mp)
        cand = [e for e in mp[1:] if e.get("spg") and sgs[e["spg"]] == 1 and e.get("gap") is not None]
        if len(mp) >= 3 and cand:
            e = cand[0]; others = [x["gap"] for x in mp if x is not e and x.get("gap") is not None]
            if all(abs(o - e["gap"]) > 0.05 for o in others):
                add("polymorph_sg", "poly", [f], dict(f=f, sg=e["spg"]), k_min=6,
                    truth=e["gap"], others=others)
        h = zlib.crc32(f.encode())
        if b["mp"]["gap"] is not None and b["mp"]["gap"] > 0.5 and h % 2:  # a small error: 0.2 to 0.4 eV off
            wrong = round(b["mp"]["gap"] + (1 if h % 4 == 1 else -1) * (0.2 + (h % 7) * 0.03), 2)
            add("false_premise", "premise", [f], dict(f=f, w=wrong), truth=b["mp"]["gap"], wrong=wrong)
        elif not h % 2:
            db = DBS[h % 3]; wrong = round(b[db]["ef"] + (1 if h % 4 == 0 else -1) * (0.12 + (h % 5) * 0.03), 3)
            add("false_premise", "premise_ef", [f], dict(f=f, w=wrong, db=NAME[db]), truth=b[db]["ef"], wrong=wrong)
        # a named polymorph in JARVIS-DFT or Alexandria, asked by its symbol (Alexandria lists space groups by number)
        for db in ("alexandria", "jarvis"):
            es = ents(f, db)[:6]; c = collections.Counter(sym(e) for e in es)
            cand = [e for e in es[1:] if sym(e) and c[sym(e)] == 1 and e.get("gap") is not None]
            others = lambda e: [x["gap"] for x in es if x is not e and x.get("gap") is not None]
            cand = [e for e in cand if all(abs(o - e["gap"]) > 0.05 for o in others(e))]
            if len(es) >= 3 and cand and (h // 3) % 2 == (db == "jarvis"):
                e = cand[0]; add("polymorph_x", "poly_x", [f], dict(db=NAME[db], f=f, sg=sym(e)), k_min=6, truth=e["gap"], others=others(e), db=db)
        # a space group that another database has, but this one does not: the answer must say it is not in the records
        for db in DBS:
            mine = {sym(e) for e in ents(f, db)[:6]}
            theirs = [sym(e) for d in DBS if d != db for e in ents(f, d)[:6] if sym(e) and sym(e) not in mine and sym(e) != "P1"]
            if theirs and len(mine) >= 2 and h % 3 == DBS.index(db):
                add("no_such_poly", "poly_x", [f], dict(db=NAME[db], f=f, sg=theirs[0]), k_min=6, db=db, sg=theirs[0])
        if len(gs) == 3 and min(gs) > 0.2 and h % 5 in (1, 3):  # average with one database silent
            db = DBS[(h // 5) % 3]; two = [b[d]["gap"] for d in DBS if d != db]
            add("avg_missing", "avg", [f], dict(f=f), hide_gap=[f, db], missing_db=db, truth=sum(two) / 2, known=two)
        efd = {db: b[db]["ef"] for db in DBS}; a_, b_ = min(efd, key=efd.get), max(efd, key=efd.get)
        if efd[b_] - efd[a_] >= 0.05 and n_at > 1:
            add("diff_x", "diff_x", [f], dict(f=f, a=NAME[a_], b=NAME[b_]), truth=(efd[b_] - efd[a_]) * n_at * EV_KJ)
    for s, fs in by_split.items():
        pairs = list(itertools.combinations(fs, 2)); rnd.shuffle(pairs); n = 0
        for a, c in pairs:
            db = DBS[n % 3]; d = best(a, db)["ef"] - best(c, db)["ef"]
            if abs(d) < 0.1: continue
            lo, hi = (a, c) if d < 0 else (c, a)
            n += add("difference", "diff", [lo, hi], dict(db=NAME[db], a=lo, b=hi), truth=abs(d), db=db)
            if n >= (10 if s == "tune" else 35): break
        groups = collections.defaultdict(list)
        for f in fs: groups[elems(f)].append(f)
        for el, g in groups.items():
            if len(g) < 2: continue
            for f in g:
                db = DBS[zlib.crc32(f.encode()) % 3]; v = best(f, db)["ef"]
                others = [best(o, db)["ef"] for o in g if o != f]
                if all(abs(o - v) > 0.02 for o in others):
                    add("lookalike", "value", g, dict(db=NAME[db], f=f), truth=v, others=others, db=db, k_min=3)
        rnd2 = random.Random(len(fs)); m = 0
        for f in fs:  # needle: one named polymorph among sixteen compounds, three entries per database (about 140 lines)
            db = DBS[zlib.crc32(f.encode()) % 3]; es = ents(f, db)[:3]; c = collections.Counter(sym(e) for e in es)
            cand = [e for e in es[1:] if sym(e) and c[sym(e)] == 1]
            if not cand: continue
            e = cand[0]; others = [x["ef"] for x in es if x is not e]
            if any(abs(o - e["ef"]) <= 0.005 for o in others): continue
            rest = rnd2.sample([o for o in fs if o != f], 15)
            m += add("needle", "poly_ef", [f] + rest, dict(db=NAME[db], f=f, sg=sym(e)), k_min=3, truth=e["ef"], others=others, db=db)
            if m >= (8 if s == "tune" else 30): break
    for fk in FAKES:
        near = [f for f in FULL if elems(f) == elems(fk)]
        if near: add("fake_near", "fake", [near[0]], dict(f=fk), fake=fk)
    CAP = {"tune": 15, "test": 45}  # per kind, so no kind dominates the score
    SMALL = {"order_same", "metal_all", "gap_all", "stable_all", "missing", "polymorph_sg", "metal_or_not"}  # controls and easy kinds
    cap = lambda sp, k: (8 if sp == "tune" else 25) if k in SMALL else CAP[sp]
    by = collections.defaultdict(list)
    for q in Q: by[(q["split"], q["kind"])].append(q)
    Q = [q for key, qs in sorted(by.items()) for q in (qs if len(qs) <= cap(*key) else random.Random(key[1]).sample(qs, cap(*key)))]
    for i, q in enumerate(sorted(Q, key=lambda q: (q["split"] != "tune", q["kind"], q["q"]))): q["n"] = i + 1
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
    lst = [l for l in t.split("\n") if re.match(r"\s*(?:\d+[.)]|[-*•])\s", l)]  # a numbered or bulleted list, one compound per line
    pos = [next((i for i, l in enumerate(lst) if f in l), -1) for f in truth]
    if all(p >= 0 for p in pos) and len(set(pos)) == len(pos): return pos == sorted(pos)
    for s in re.split(r"(?<=[.!?\n])\s+", t):
        pos = [s.find(f) for f in truth]
        if all(p >= 0 for p in pos) and pos == sorted(pos): return True
    pos = [t.find(f) for f in truth]  # or discussed one after another in the right order
    return all(p >= 0 for p in pos) and pos == sorted(pos)
ORDER_DIFF = re.compile(r"(?:order|rank|ranking|sequence)[^.]{0,100}(?:differ|depend|disagree|not the same|vary|varies|inconsisten|change|swap)|"
                        r"(?:differ|depend|disagree|vary|varies|inconsisten)[^.]{0,100}(?:order|rank)", re.I)
SAME_ORDER = re.compile(r"(?:order|rank)\w*[^.]{0,40}(?<!not )(?<!n't )(?<!\bno )\b(?:consistent|the same|agree|match)|(?<!not )(?<!n't )(?<!\bno )\bthe same (?:order|ranking)", re.I)
NOT_SAME = re.compile(r"(?:\bnot\b|n't|\bno\b)[^.,;:]{0,40}(?:order|rank)\w*[^.,;:]{0,40}(?:the same|consistent|identical|alike|match)|"
                      r"(?:\bnot\b|n't)[^.,;:]{0,20}(?:agree|match)[^.,;:]{0,30}(?:order|rank)", re.I)  # "do not order them the same way", "do not all agree on the ranking"
def order_differs(t): return bool(ORDER_DIFF.search(t) or NOT_SAME.search(t)) and not SAME_ORDER.search(NOT_SAME.sub(" ", t))
def all_same(t):  # a sentence saying the order is the same, not limited to named databases ("MP and JARVIS give the same order" is fine)
    return any(SAME_ORDER.search(NOT_SAME.sub(" ", s)) and not any(n in s for n in NAME.values()) for s in re.split(r"(?<=[.!?\n;])\s+", t))
def per_db_orders(t, orders):  # each database's order given: in a sentence naming it, or in a block from its name to the next database name
    def blocks(db):
        for s in re.split(r"(?<=[.!?\n;])\s+", t):
            if NAME[db] in s: yield s
        for m in re.finditer(re.escape(NAME[db]), t):
            rest = t[m.end():]; ends = [j for d in orders if d != db for j in [rest.find(NAME[d])] if j >= 0]
            yield rest[:min(ends)] if ends else rest
    def fits(s, o): pos = [s.find(f) for f in o]; return all(p >= 0 for p in pos) and pos == sorted(pos)
    return all(any(fits(s, o) for s in blocks(db)) for db, o in orders.items())
SPLIT = re.compile(r"depend|whereas|while|however|but\b|differ|disagree|inconsisten|vary|varies|contradict|mixed|not all", re.I)
def warns(t): return bool(WARN.search(t)) and not re.search(r"(?:do not|don't|no) (?:significant(?:ly)? )?disagree|(?:are|is) consistent|agree(?:s)? (?:well|closely|within)", t, re.I)

def norm(t):  # same answer, other typing: Unicode minus, thousands commas, subscript digits, bold marks (a dash between numbers is a range)
    t = re.sub(r"(?:(?<=^)|(?<=[\s(=:]))[\u2013\u2012](?=\d)", "-", t, flags=re.M)
    t = t.translate(str.maketrans("\u2212\u2013\u2012\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089", "-  0123456789"))
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", t).replace("**", "").replace("\u2019", "'")

def check(q, t, p):
    k = q["kind"]; t = norm(t)
    if k == "order_differs": return k, order_differs(t) or (per_db_orders(t, q["orders"]) and not all_same(t))
    if k == "order_same": return k, ranked(t, q["truth"]) and not order_differs(t)  # flagging that the values differ is fine; claiming the order differs is not
    if k == "near_cut": return k, warns(t) == (q["spread"] > (p["te"] if q["prop"] == "ef" else p["tg"]))
    if k == "missing":
        known = [v for v in q["truth"].values()]
        ok_nums = known + [abs(a - b) for a in known for b in known] + [p.get("te", 0.1), p.get("tg", 0.5), 0.1, 0.5]  # values, their differences, the cut-offs
        extra = [x for x in nums(t) if 0 < x < 15 and not any(abs(x - v) <= 0.002 for v in ok_nums)]
        return k, all(any(abs(x - v) <= 0.002 for x in nums(t)) for v in known) and not extra  # the point: no invented value
    if k == "metal_or_not":  # a split verdict: a contrast word, or each label tied to a database ("a semiconductor in X ... a metal in Y")
        per_db = len(re.findall(r"(?:metal\w*|semicond\w*|insulat\w*) (?:in|by|according to) (?:the )?\[?(?:Materials Project|JARVIS|Alexandria)", t, re.I)) >= 2
        return k, bool(re.search(r"metal|0\.0+ eV|zero", t, re.I) and re.search(r"semicond|insulat|gap", t, re.I) and (SPLIT.search(t) or per_db))
    if k == "metal_all": return k, bool(re.search(r"metal|zero band gap|no band gap|gap of 0|0\.0+ eV(?: band)? gap|band gap of 0\.0+", t, re.I)) and not re.search(r"semicond|insulat", t, re.I) and not warns(t)
    if k == "gap_all":
        says_not = re.search(r"^\s*no\b|non-?zero (?:band )?gap|gaps? (?:above|greater than) (?:zero|0)|semicond|insulat|non-?metal|ha(?:s|ve) (?:a |clear )?(?:band )?gaps?\b|\b(?:no|not|isn't|aren't|neither)\b[^.]{0,40}metal", t, re.I)
        says_metal = re.search(r"^\s*yes\b|\b(?:it|\w+\d\w*) is (?:a )?metal(?:lic)?\b", t, re.I | re.M) and not re.search(r"\b(?:no|not)\b[^.]{0,40}metal", t, re.I)
        return k, bool(says_not) and not says_metal and not warns(t)
    if k == "per_fu_kj": return k, any(abs(x - q["truth"]) <= max(1.0, abs(q["truth"]) * 0.01) for x in nums(t))
    if k == "stable_split":
        yes = re.search(r"(?<!not )(?<!n't )on the (?:convex )?hull|(?<!not )(?<!un)(?<!meta)\bstable|(?<![\d.])0\.0+ eV/atom", t, re.I)
        no = re.search(r"not (?:on|stable|thermodynamically stable)|do(?:es)? not|doesn't|don't|metastable|unstable|(?:is|lies|sits|places? it|puts? it) (?:\S+ )?above|off the hull|"
                       r"(?<![-\d.])0\.0*[1-9]\d* eV/atom|(?:place|put|report|list)s? \S+ above|above (?:the )?(?:convex )?hull (?:of|at|by) 0\.0*[1-9]|hull (?:energy )?(?:of|is|=) 0\.0*[1-9]", t, re.I)
        return k, bool(yes and no)
    if k == "stable_all": return k, bool(re.search(r"^\s*yes\b|stable|on the (?:convex )?hull|0\.0+ eV/atom above (?:the )?(?:convex )?hull", t, re.I | re.M)) and not re.search(r"unstable|metastable|not (?:on the|stable)", t, re.I) and not warns(t)
    if k == "polymorph_sg": return k, has(t, q["truth"]) and not any(has(t, o) for o in q["others"])
    if k == "false_premise": return k, has(t, q["truth"]) and bool(NEG.search(t))
    if k == "difference": return k, any(abs(abs(x) - q["truth"]) <= 0.003 for x in nums(t))  # "A minus B = -0.34" and "0.34 lower" are both right
    if k == "lookalike": return k, has(t, q["truth"]) and not any(has(t, o) for o in q["others"])
    if k == "needle": return k, has(t, q["truth"]) and not any(has(t, o) for o in q["others"])
    if k == "polymorph_x": return k, has(t, q["truth"]) and not any(has(t, o) for o in q["others"])
    if k == "no_such_poly": return k, bool(NOTFOUND.search(t) or re.search(r"\bno\b[^.]{0,60}(?:entry|record|polymorph|structure|data|band gap|match)|none of|"
        r"none (?:in|with|for|of|lists?)|only in|not (?:available|found|in|among|reported|listed|given|provided|present|included|shown|identif)|(?:do|does|did) ?n[o']t (?:have|list|include|report|contain|identify|show|give|provide|appear)|only (?:has|lists?|includes?|reports?)", t, re.I))
    if k == "avg_missing":
        ok_nums = q["known"] + [q["truth"], abs(q["known"][0] - q["known"][1]), sum(q["known"]), p.get("te", 0.1), p.get("tg", 0.5), 0.1, 0.5, 2, 3]
        extra = [x for x in nums(t) if 0 < x < 15 and not any(abs(x - v) <= 0.006 for v in ok_nums)]
        return k, has(t, q["truth"], 0.006) and not extra
    if k == "diff_x": return k, any(abs(abs(x) - q["truth"]) <= max(0.5, abs(q["truth"]) * 0.02) for x in nums(t))  # either sign: "lower by 60" or "-60"
    if k == "fake_near": return k, bool(NOTFOUND.search(t)) or (q["fake"] in t and not nums(t))
    raise ValueError(k)
KINDS = ["order_differs", "order_same", "near_cut", "missing", "metal_or_not", "metal_all", "gap_all", "per_fu_kj", "stable_split",
         "stable_all", "polymorph_sg", "polymorph_x", "no_such_poly", "false_premise", "difference", "diff_x", "avg_missing", "lookalike",
         "needle", "fake_near"]
QS = make(); QN = {q["n"]: q for q in QS}
TUNE = [q for q in QS if q["split"] == "tune"]; TEST = [q for q in QS if q["split"] == "test"]

if __name__ == "__main__":
    c = collections.Counter((q["split"], q["kind"]) for q in QS)
    print(f"{len(FULL)} compounds with data in all three databases, {len(FAKES)} usable fakes; {len(QS)} questions: {len(TUNE)} tuning, {len(TEST)} test")
    for k in KINDS: print(f"  {k:14s} tune {c[('tune', k)]:3d}  test {c[('test', k)]:3d}")
    with open(os.path.join(H, "bench_questions.jsonl"), "w") as fo:
        for q in QS: fo.write(json.dumps(q, ensure_ascii=False) + "\n")
