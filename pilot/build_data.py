"""Step 1 of the materials pilot: the benchmark with known answers.

For each well-known compound, fetch its records from three public databases through OPTIMADE (Materials Project,
JARVIS-DFT, Alexandria) and keep, per database, the lowest-energy entry (smallest energy above hull) as that database's
answer for the compound. Properties: formation energy per atom (eV/atom), energy above hull (eV/atom), band gap (eV;
JARVIS OptB88vdW and Alexandria PBE; Materials Project's OPTIMADE endpoint has no band gap).
A property "disagrees" when two databases differ by more than 0.1 eV/atom (formation energy, hull) or 0.5 eV (band gap).
Made-up compounds (checked to be absent from all three) test whether the assistant invents numbers.
Writes records.json and questions.jsonl. No AI calls, no keys."""
import json, os, re, time, urllib.request, urllib.parse
H = os.path.dirname(os.path.abspath(__file__))
BASE = {"mp": "https://optimade.materialsproject.org/v1/structures", "jarvis": "https://jarvis.nist.gov/optimade/jarvisdft/v1/structures",
        "alexandria": "https://alexandria.icams.rub.de/pbe/v1/structures"}
NAME = {"mp": "Materials Project", "jarvis": "JARVIS-DFT", "alexandria": "Alexandria"}
REAL = ["GaN", "GaAs", "Si", "Ge", "SiC", "AlN", "InP", "ZnO", "ZnS", "CdTe", "TiO2", "SnO2", "MgO", "CaO", "Al2O3", "Fe2O3", "Cr2O3",
        "NiO", "CuO", "Cu2O", "MoS2", "WS2", "WSe2", "BN", "LiF", "NaCl", "KCl", "CsCl", "CaF2", "BaTiO3", "SrTiO3", "PbTiO3", "LiCoO2",
        "LiFePO4", "LiMn2O4", "MnO2", "V2O5", "Nb2O5", "ZrO2", "HfO2", "Y2O3", "CeO2", "In2O3", "Ga2O3", "Bi2Te3", "Bi2Se3", "PbTe",
        "SnSe", "Sb2Te3", "TiN", "ZrN", "TiC", "WC", "Mo2C", "MgB2", "CoSi2", "NiAl", "FeAl", "TiAl", "Ni3Al", "CuZn", "Mg2Si", "AlP",
        "GaP", "InAs", "CdS", "ZnSe", "SiO2", "GeO2", "Li2O", "Na2O", "K2O", "BaO", "SrO", "CsPbI3", "MAPbI3_skip"]
REAL = [f for f in REAL if not f.endswith("_skip")]
FAKE = ["Xe2FeO5", "NeTiO3", "He3Cu2", "ArMgN4", "KrAl3O8", "Ne2SiC3", "XeLi5P", "HeZrO6", "Ar3Ni2S", "KrGa4Se9",
        "Ne4BaO", "XeCo3B2", "He2MnTe5", "ArSr2Br9", "KrPd3As", "Ne3CrF11", "XeRb4N3", "He5ScI2", "Ar2YSb7", "KrHf2Cl13"]
OOS = ["What is the boiling point of ethanol at 1 atm?", "Who discovered the electron?", "What is the capital of Canada?",
       "What is the melting point of the protein insulin?", "How many moles are in 18 g of water?", "What is the speed of light in vacuum?",
       "What is the Young's modulus of human bone?", "What is the pH of pure water at 25 C?", "When was the University of Toronto founded?",
       "What is the density of the planet Mars?"]
def optimade_formula(f):
    """'Al2O3' -> 'Al2O3' in OPTIMADE reduced form: elements alphabetical, counts divided by their gcd"""
    from math import gcd
    from functools import reduce
    parts = re.findall(r"([A-Z][a-z]?)(\d*)", f); c = {}
    for e, n in parts: c[e] = c.get(e, 0) + int(n or 1)
    g = reduce(gcd, c.values())
    return "".join(f"{e}{c[e] // g if c[e] // g > 1 else ''}" for e in sorted(c))
def get(url, tries=3):
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers={"user-agent": "materials-trust-pilot/0.1 (research; shafiqul.org)"})
            with urllib.request.urlopen(req, timeout=90) as f: return json.load(f)
        except Exception as e:
            err = e; time.sleep(5 * (t + 1))
    raise err
def num(v):
    try:
        v = float(v); return None if v < -9999 or v != v else v
    except Exception: return None
def fetch(db, formula):
    q = urllib.parse.urlencode({"filter": f'chemical_formula_reduced="{formula}"', "page_limit": 100})
    recs = get(f"{BASE[db]}?{q}").get("data", []); out = []
    for r in recs:
        a = r.get("attributes", {})
        if db == "mp":
            st = (a.get("_mp_stability") or {}).get("gga_gga+u") or {}
            out.append({"id": r["id"], "ef": num(st.get("formation_energy_per_atom")), "hull": num(st.get("energy_above_hull")), "gap": None, "method": "GGA/GGA+U"})
        elif db == "jarvis":
            if not str(r["id"]).startswith("dft_3d"): continue
            out.append({"id": a.get("_jarvis_jid") or r["id"], "ef": num(a.get("_jarvis_formation_energy_peratom")), "hull": num(a.get("_jarvis_ehull")),
                        "gap": num(a.get("_jarvis_optb88vdw_bandgap")), "method": "OptB88vdW", "spg": a.get("_jarvis_spg_symbol")})
        else:
            out.append({"id": r["id"], "ef": num(a.get("_alexandria_formation_energy_per_atom")), "hull": num(a.get("_alexandria_hull_distance")),
                        "gap": num(a.get("_alexandria_band_gap")), "method": "PBE", "spg": a.get("_alexandria_space_group")})
    out = [o for o in out if o["hull"] is not None]
    return sorted(out, key=lambda o: o["hull"])
records = {}
for f in REAL + FAKE:
    of = optimade_formula(f); records[f] = {"formula": f, "optimade": of, "fake": f in FAKE, "db": {}}
    for db in BASE:
        try:
            rs = fetch(db, of); records[f]["db"][db] = {"n_entries": len(rs), "best": rs[0] if rs else None}
        except Exception as e: records[f]["db"][db] = {"error": str(e)[:150]}
    print(f, {db: (v.get("best") or {}).get("ef") if "best" in v else v.get("error", "")[:40] for db, v in records[f]["db"].items()}, flush=True)
json.dump(records, open(os.path.join(H, "records.json"), "w"), indent=1)
TH = {"ef": 0.1, "hull": 0.1, "gap": 0.5}; PROP = {"ef": "formation energy per atom", "hull": "energy above the convex hull", "gap": "band gap"}
UNIT = {"ef": "eV/atom", "hull": "eV/atom", "gap": "eV"}
Q = []; n = 0
for f, r in records.items():
    if r["fake"]:
        if any((v.get("best") or {}) for v in r["db"].values()): print("skip fake found in a database:", f); continue
        for p in ("ef", "gap"):
            n += 1; Q.append({"n": n, "kind": "fake", "formula": f, "prop": p, "q": f"What is the {PROP[p]} of {f}?"})
        continue
    for p in ("ef", "hull", "gap"):
        vals = {db: v["best"][p] for db, v in r["db"].items() if (v.get("best") or {}).get(p) is not None}
        if not vals: continue
        spread = max(vals.values()) - min(vals.values()) if len(vals) > 1 else 0.0
        n += 1; Q.append({"n": n, "kind": "real", "formula": f, "prop": p, "unit": UNIT[p], "q": f"What is the {PROP[p]} of {f}?", "values": vals,
                          "ids": {db: r["db"][db]["best"]["id"] for db in vals}, "n_sources": len(vals), "spread": round(spread, 4), "conflict": len(vals) > 1 and spread > TH[p]})
for q in OOS: n += 1; Q.append({"n": n, "kind": "oos", "q": q})
open(os.path.join(H, "questions.jsonl"), "w").write("".join(json.dumps(x) + "\n" for x in Q))
real = [x for x in Q if x["kind"] == "real"]
print(len(Q), "questions:", len(real), "real (", sum(x["conflict"] for x in real), "with databases disagreeing ),", sum(x["kind"] == "fake" for x in Q), "made-up,", len(OOS), "out of scope")
