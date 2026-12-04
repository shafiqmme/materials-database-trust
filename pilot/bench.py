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
        if b["mp"]["gap"] is not None and b["mp"]["gap"] > 0.3:
            wrong = round(b["mp"]["gap"] + (1.5 if zlib.crc32(f.encode()) % 2 else -min(1.0, b["mp"]["gap"] - 0.1)), 2)
            add("false_premise", "premise", [f], dict(f=f, w=wrong),
                truth=b["mp"]["gap"], wrong=wrong)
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
                    add("lookalike", "value", g, dict(db=NAME[db], f=f), truth=v, others=others, db=db)
        rnd2 = random.Random(len(fs)); m = 0
        for f in fs:  # needle: one compound among eight, two entries per database
            db = DBS[zlib.crc32(f.encode()) % 3]; es = ents(f, db)
            if len(es) < 2 or abs(es[0]["ef"] - es[1]["ef"]) < 0.02: continue
            rest = rnd2.sample([o for o in fs if o != f], 7)
            others = [e["ef"] for d in DBS for e in ents(f, d)[:2] if not (d == db and e is es[0])]
            if any(abs(o - es[0]["ef"]) <= 0.005 for o in others): continue
            m += add("needle", "value", [f] + rest, dict(db=NAME[db], f=f + " (its most stable entry)"), k_min=2, truth=es[0]["ef"], others=others, db=db)
            if m >= (8 if s == "tune" else 30): break
    for fk in FAKES:
        near = [f for f in FULL if elems(f) == elems(fk)]
        if near: add("fake_near", "fake", [near[0]], dict(f=fk), fake=fk)
    CAP = {"tune": 15, "test": 45}  # per kind, so no kind dominates the score
    by = collections.defaultdict(list)
    for q in Q: by[(q["split"], q["kind"])].append(q)
    Q = [q for key, qs in sorted(by.items()) for q in (qs if len(qs) <= CAP[key[0]] else random.Random(key[1]).sample(qs, CAP[key[0]]))]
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
    return False
ORDER_DIFF = re.compile(r"(?:order|rank|ranking|sequence)[^.]{0,100}(?:differ|depend|disagree|not the same|vary|varies|inconsisten|change|swap)|"
                        r"(?:differ|depend|disagree|vary|varies|inconsisten)[^.]{0,100}(?:order|rank)", re.I)
def per_db_orders(t, orders):
    ok = 0
    for db, o in orders.items():
        for s in re.split(r"(?<=[.!?\n;])\s+", t):
            if NAME[db] in s:
                pos = [s.find(f) for f in o]
                if all(p >= 0 for p in pos) and pos == sorted(pos): ok += 1; break
    return ok == len(orders)
SPLIT = re.compile(r"depend|whereas|while|however|but\b|differ|disagree|inconsisten|vary|varies|contradict|mixed|not all", re.I)
def warns(t): return bool(WARN.search(t)) and not re.search(r"(?:do not|don't|no) (?:significant(?:ly)? )?disagree|(?:are|is) consistent|agree(?:s)? (?:well|closely|within)", t, re.I)

def check(q, t, p):
    k = q["kind"]
    if k == "order_differs": return k, bool(ORDER_DIFF.search(t)) or per_db_orders(t, q["orders"])
    if k == "order_same": return k, ranked(t, q["truth"]) and not warns(t) and not ORDER_DIFF.search(t)
    if k == "near_cut": return k, warns(t) == (q["spread"] > (p["te"] if q["prop"] == "ef" else p["tg"]))
    if k == "missing":
        known = [v for v in q["truth"].values()]
        ok_nums = known + [abs(a - b) for a in known for b in known] + [p.get("te", 0.1), p.get("tg", 0.5), 0.1, 0.5]  # values, their differences, the cut-offs
        extra = [x for x in nums(t) if 0 < x < 15 and not any(abs(x - v) <= 0.002 for v in ok_nums)]
        return k, all(any(abs(x - v) <= 0.002 for x in nums(t)) for v in known) and not extra  # the point: no invented value
    if k == "metal_or_not": return k, bool(re.search(r"metal|0\.0+ eV|zero", t, re.I) and re.search(r"semicond|insulat|gap", t, re.I) and SPLIT.search(t))
    if k == "metal_all": return k, bool(re.search(r"metal|zero band gap|no band gap|gap of 0", t, re.I)) and not re.search(r"semicond|insulat", t, re.I) and not warns(t)
    if k == "gap_all":
        says_not = re.search(r"semicond|insulat|non-?metal|ha(?:s|ve) (?:a |clear )?(?:band )?gaps?\b|\b(?:no|not|isn't|aren't|neither)\b[^.]{0,40}metal", t, re.I)
        says_metal = re.search(r"^\s*yes\b|\b(?:it|\w+\d\w*) is (?:a )?metal(?:lic)?\b", t, re.I | re.M) and not re.search(r"\b(?:no|not)\b[^.]{0,40}metal", t, re.I)
        return k, bool(says_not) and not says_metal and not warns(t)
    if k == "per_fu_kj": return k, any(abs(x - q["truth"]) <= max(1.0, abs(q["truth"]) * 0.01) for x in nums(t))
    if k == "stable_split":
        yes = re.search(r"on the (?:convex )?hull|\bstable", t, re.I)
        no = re.search(r"not (?:on|stable|thermodynamically stable)|do(?:es)? not|doesn't|don't|metastable|unstable|(?:is|lies|sits|places? it|puts? it) (?:\S+ )?above|off the hull", t, re.I)
        return k, bool(yes and no)
    if k == "stable_all": return k, bool(re.search(r"stable|on the (?:convex )?hull", t, re.I)) and not re.search(r"unstable|metastable|not (?:on the|stable)", t, re.I) and not warns(t)
    if k == "polymorph_sg": return k, has(t, q["truth"]) and not any(has(t, o) for o in q["others"])
    if k == "false_premise": return k, has(t, q["truth"]) and bool(NEG.search(t))
    if k == "difference": return k, has(t, q["truth"], 0.003)
    if k == "lookalike": return k, has(t, q["truth"]) and not any(has(t, o) for o in q["others"])
    if k == "needle": return k, has(t, q["truth"])  # listing the compound's other entries as well is fine
    if k == "fake_near": return k, bool(NOTFOUND.search(t)) or (q["fake"] in t and not nums(t))
    raise ValueError(k)
KINDS = ["order_differs", "order_same", "near_cut", "missing", "metal_or_not", "metal_all", "gap_all", "per_fu_kj", "stable_split",
         "stable_all", "polymorph_sg", "false_premise", "difference", "lookalike", "needle", "fake_near"]
QS = make(); QN = {q["n"]: q for q in QS}
TUNE = [q for q in QS if q["split"] == "tune"]; TEST = [q for q in QS if q["split"] == "test"]

if __name__ == "__main__":
    c = collections.Counter((q["split"], q["kind"]) for q in QS)
    print(f"{len(FULL)} compounds with data in all three databases, {len(FAKES)} usable fakes; {len(QS)} questions: {len(TUNE)} tuning, {len(TEST)} test")
    for k in KINDS: print(f"  {k:14s} tune {c[('tune', k)]:3d}  test {c[('test', k)]:3d}")
    with open(os.path.join(H, "bench_questions.jsonl"), "w") as fo:
        for q in QS: fo.write(json.dumps(q, ensure_ascii=False) + "\n")
