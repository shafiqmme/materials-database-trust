"""Step 0 of the materials pilot: which property fields do the public OPTIMADE endpoints of the materials databases
offer? Writes discover.json (field names and one sample record per database). No AI calls, no keys."""
import json, os, urllib.request, urllib.parse
H = os.path.dirname(os.path.abspath(__file__))
BASES = {"mp": "https://optimade.materialsproject.org", "oqmd": "https://oqmd.org/optimade", "jarvis": "https://jarvis.nist.gov/optimade/jarvisdft",
         "aflow": "https://aflow.org/API/optimade", "alexandria": "https://alexandria.icams.rub.de/pbe"}
def get(url):
    req = urllib.request.Request(url, headers={"user-agent": "materials-trust-pilot/0.1 (research; shafiqul.org)"})
    with urllib.request.urlopen(req, timeout=60) as f: return json.load(f)
out = {}
for k, b in BASES.items():
    o = {"base": b}
    for path in ("/v1/info/structures", "/info/structures"):
        try:
            d = get(b + path); props = d.get("data", {}).get("properties", {})
            o["fields"] = {n: (v.get("description", "")[:120] if isinstance(v, dict) else "") for n, v in props.items() if n.startswith("_") or n in ("chemical_formula_reduced", "nelements")}
            o["info_path"] = path; break
        except Exception as e: o["info_error"] = str(e)[:200]
    for path in ("/v1/structures", "/structures"):
        try:
            q = urllib.parse.urlencode({"filter": 'chemical_formula_reduced="GaN"', "page_limit": 3})
            d = get(f"{b}{path}?{q}"); recs = d.get("data", [])
            o["sample_n"] = len(recs); o["sample"] = [{"id": r.get("id"), **{a: v for a, v in r.get("attributes", {}).items() if a.startswith("_") or a == "chemical_formula_reduced"}} for r in recs[:2]]
            o["structures_path"] = path; break
        except Exception as e: o["sample_error"] = str(e)[:200]
    out[k] = o; print(k, "fields:", len(o.get("fields", {})), "sample:", o.get("sample_n"), o.get("info_error", "")[:80], o.get("sample_error", "")[:80], flush=True)
json.dump(out, open(os.path.join(H, "discover.json"), "w"), indent=1)
