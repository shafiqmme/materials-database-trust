"""Step 3 (data only, no AI calls): Materials Project band gaps and all polymorphs.
1. Band gap of each Materials Project record already in records.json, from the Materials Project API (key in MP_API_KEY),
   so the band gap has three sources. Stored as best["gap"] for "mp" (the OPTIMADE endpoint has no band gap).
2. For every real compound, up to 8 entries per database (all polymorphs, lowest energy above hull first), with the space
   group where the database gives it. Stored in polymorphs.json for the polymorph test.
"""
import json, os, time, urllib.request, urllib.parse
import sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import build_data_lib as B
REC = json.load(open(os.path.join(H, "records.json"))); KEY = os.environ.get("MP_API_KEY", "")
def mp_api(params):
    url = "https://api.materialsproject.org/materials/summary/?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"X-API-KEY": KEY, "user-agent": "materials-trust-pilot/0.1"})
    with urllib.request.urlopen(req, timeout=90) as f: return json.load(f)
ids = [r["db"]["mp"]["best"]["id"] for r in REC.values() if (r["db"].get("mp") or {}).get("best")]
gaps = {}
def one(mid):
    """The API now answers with new-style IDs (mp-aaaa...), so ask one ID at a time and take its single result."""
    d = mp_api({"material_ids": mid, "_fields": "material_id,band_gap,symmetry"}).get("data", [])
    return (d[0].get("band_gap"), (d[0].get("symmetry") or {}).get("symbol"), d[0].get("material_id")) if len(d) == 1 else None
for mid in ids:
    try:
        g = one(mid)
        if g: gaps[mid] = g
    except Exception as e: print("mp api", mid, str(e)[:80])
    time.sleep(0.15)
n = 0
for r in REC.values():
    b = (r["db"].get("mp") or {}).get("best")
    if b and b["id"] in gaps: b["gap"], b["spg"], b["new_id"] = gaps[b["id"]]; n += 1
json.dump(REC, open(os.path.join(H, "records.json"), "w"), indent=1); print("Materials Project band gaps added:", n, "of", len(ids), flush=True)
# polymorphs
P = {}
for f, r in REC.items():
    if r["fake"]: continue
    P[f] = {}
    for db in B.BASE:
        try: P[f][db] = B.fetch(db, r["optimade"])[:8]
        except Exception as e: P[f][db] = {"error": str(e)[:150]}
    mp = [e for e in P[f].get("mp", []) if isinstance(e, dict) and "id" in e] if isinstance(P[f].get("mp"), list) else []
    for e in mp:  # band gaps and space groups of the Materials Project polymorphs, one ID at a time
        try:
            g = one(e["id"])
            if g: e["gap"], e["spg"], e["new_id"] = g
        except Exception as x: print("mp api", e["id"], str(x)[:80])
        time.sleep(0.15)
    print(f, {db: len(v) if isinstance(v, list) else "err" for db, v in P[f].items()}, flush=True)
json.dump(P, open(os.path.join(H, "polymorphs.json"), "w"), indent=1)
