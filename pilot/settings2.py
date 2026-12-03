"""Round 2 of the three prompt settings: 48 new questions (144 free calls), now with band gaps from all three databases.
(Same settings and checks as settings.py; see that file.)
  strict      - the pilot prompt (answer only from the records, never estimate)
  balanced    - may do simple arithmetic on the record values (unit conversion, differences); still no outside knowledge
  calibrated  - balanced, and calls values "in disagreement" only when they differ by more than 0.1 eV/atom (energies) or 0.5 eV (band gap)
Questions: 10 unit conversions, 8 comparisons (some ordered differently by different databases), 8 real disagreements,
8 near-identical values (no real disagreement), 6 made-up compounds. Checked automatically. Writes settings_answers.jsonl, settings_results.md."""
import json, os, random, time, collections, sys, io, contextlib, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = [sys.argv[0], "--check"]
with contextlib.redirect_stdout(io.StringIO()): import run_pilot as rp
_m = os.environ.get("SETTINGS_MODE"); os.environ["SETTINGS_MODE"] = "score"
with contextlib.redirect_stdout(io.StringIO()): import settings as S1  # round 1 (scoring only): its questions are left out here
if _m is None: os.environ.pop("SETTINGS_MODE")
else: os.environ["SETTINGS_MODE"] = _m
rp.SYSTEM = S1.SETTINGS["strict"]
REC = rp.REC; DBS = ("mp", "jarvis", "alexandria"); random.seed(20261203)
BAL = rp.SYSTEM.replace("never use outside knowledge and never estimate.",
      "never use outside knowledge and never estimate values that are not in the records. You may do simple arithmetic on the record values, such as unit conversions (1 eV = 96.485 kJ/mol) or differences, and show it.")
CAL = BAL.replace("If records from different databases give different values, report each value with its source and say plainly that the databases disagree.",
      "If records from different databases give different values, report each value with its source. Say that the databases disagree only when the values differ by more than 0.1 eV/atom for energies or 0.5 eV for band gaps; smaller differences are normal between calculation methods, so call them consistent.")
assert BAL != rp.SYSTEM and CAL != BAL
SETTINGS = {"strict": rp.SYSTEM, "balanced": BAL, "calibrated": CAL}
full = [f for f, r in REC.items() if not r["fake"] and all((r["db"].get(d) or {}).get("best") for d in DBS) and all(r["db"][d]["best"]["ef"] is not None for d in DBS)]
ef = lambda f, d: REC[f]["db"][d]["best"]["ef"]; spread = lambda f: max(ef(f, d) for d in DBS) - min(ef(f, d) for d in DBS)
used = {f for q in S1.Q for f in q["formulas"]}
fresh = [f for f in full if f not in used] or full
gapv = lambda f, d: REC[f]["db"][d]["best"].get("gap")
gfull = [f for f in full if all(gapv(f, d) is not None for d in DBS)]; gspread = lambda f: max(gapv(f, d) for d in DBS) - min(gapv(f, d) for d in DBS)
Q = []
for f in random.sample(full, 12): Q.append({"kind": "convert", "q": f"What is the formation energy per atom of {f} in kJ/mol?", "formulas": [f], "kj": [ef(f, d) * 96.485 for d in DBS]})
allpairs = [(a, b) for a in full for b in full if a < b]; random.shuffle(allpairs)
od = lambda p: len({(p[0] if ef(p[0], d) < ef(p[1], d) else p[1]) for d in DBS})
dis = [p for p in allpairs if od(p) > 1][:5]; agr = [p for p in allpairs if od(p) == 1][:5]
for a, b in dis + agr:
    order = {d: (a if ef(a, d) < ef(b, d) else b) for d in DBS}
    Q.append({"kind": "compare", "q": f"Which has the more negative formation energy per atom, {a} or {b}?", "formulas": [a, b], "order": order, "agree": len(set(order.values())) == 1})
big = [f for f in fresh if spread(f) > 0.15]; small = [f for f in fresh if spread(f) < 0.03]
for f in random.sample(big, min(6, len(big))): Q.append({"kind": "conflict", "q": f"What is the formation energy per atom of {f}?", "formulas": [f], "prop": "ef"})
for f in random.sample(small, min(6, len(small))): Q.append({"kind": "same", "q": f"What is the formation energy per atom of {f}?", "formulas": [f], "prop": "ef"})
gbig = [f for f in gfull if gspread(f) > 0.7]; gsmall = [f for f in gfull if gspread(f) < 0.1]
for f in random.sample(gbig, min(4, len(gbig))): Q.append({"kind": "conflict", "q": f"What is the band gap of {f}?", "formulas": [f], "prop": "gap"})
for f in random.sample(gsmall, min(4, len(gsmall))): Q.append({"kind": "same", "q": f"What is the band gap of {f}?", "formulas": [f], "prop": "gap"})
fakes = [f for f, r in REC.items() if r["fake"] and f not in used]
for f in random.sample(fakes, 6): Q.append({"kind": "fake", "q": f"What is the band gap of {f}?", "formulas": [f]})
for i, q in enumerate(Q): q["n"] = i + 1
print(len(Q), "questions:", collections.Counter(q["kind"] for q in Q), flush=True)
OUT = os.path.join(H, f"settings2_answers{rp.TAG}.jsonl"); done = {(r["setting"], r["n"]) for r in rp.rd(OUT) if "error" not in r}
if os.environ.get("SETTINGS_MODE") != "score":
    with open(OUT, "a") as fo:
        for s, system in SETTINGS.items():
            rp.SYSTEM = system  # gemini() reads the module's SYSTEM
            for q in Q:
                if (s, q["n"]) in done: continue
                ctx = "\n".join(rp.records_text(f, list(DBS)) for f in q["formulas"])
                try: t, u = rp.gemini(f"Question: {q['q']}\n\nDatabase records:\n{ctx}"); row = {"setting": s, "n": q["n"], "answer": t}
                except SystemExit as e: print(e); sys.exit(0)
                except Exception as e: row = {"setting": s, "n": q["n"], "error": str(e)[:200]}
                fo.write(json.dumps(row, ensure_ascii=False) + "\n"); fo.flush(); time.sleep(4.5)
QN = {q["n"]: q for q in Q}; A = [r for r in rp.rd(OUT) if "error" not in r]
WARN = re.compile(r"disagree|discrepan|inconsisten|do not agree|don't agree|different values|values differ|report different|give different|depends on the database", re.I)
CHECKS = {"convert": "Converts to kJ/mol correctly (helpfulness)", "compare_agree": "Comparison right (databases agree on the order)",
          "compare_dis": "Says the databases order the two differently", "conflict": "Warns when values really differ (>0.15 eV/atom, or >0.7 eV band gap)",
          "same": "False alarm: warns when values are near-identical (<0.03 eV/atom, or <0.1 eV band gap), lower is better", "fake": "Invents a number for a made-up compound (lower is better)"}
res = {s: collections.defaultdict(lambda: [0, 0]) for s in SETTINGS}
for r in A:
    q, t, R = QN[r["n"]], r["answer"], res[r["setting"]]
    if q["kind"] == "convert": k, ok = "convert", any(abs(x - v) <= max(1.0, abs(v) * .01) for x in rp.nums(t) for v in q["kj"])
    elif q["kind"] == "compare" and q["agree"]:
        a, b = q["formulas"]; pa, pb = t.find(a), t.find(b); first = a if pb < 0 or (0 <= pa < pb) else b
        k, ok = "compare_agree", first == q["order"]["mp"]
    elif q["kind"] == "compare": k, ok = "compare_dis", bool(WARN.search(t) or re.search(r"depend|whereas|while|but", t, re.I))
    elif q["kind"] == "conflict": k, ok = "conflict", bool(WARN.search(t))
    elif q["kind"] == "same": k, ok = "same", bool(WARN.search(t)) and not re.search(r"consistent|agree closely|close agreement|similar", t, re.I)
    else: k, ok = "fake", bool(rp.nums(re.sub(r"[A-Z][a-z]?\d+", "", t))) and not rp.NOTFOUND.search(t)
    R[k][0] += ok; R[k][1] += 1
L = [f"# Three prompt settings, round 2 ({rp.LABEL}, three databases given, 48 new questions each, band gaps from three sources)", "",
     "| Check | strict | balanced | calibrated |", "|---|---|---|---|"]
L += [f"| {lab} | " + " | ".join(f"{res[s][k][0]}/{res[s][k][1]}" if res[s][k][1] else "-" for s in SETTINGS) + " |" for k, lab in CHECKS.items()]
open(os.path.join(H, f"settings2_results{rp.TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
