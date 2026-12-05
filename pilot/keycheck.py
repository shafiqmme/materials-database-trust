"""Check that this repo's secrets work, printing only OK or the HTTP status (this repo's logs are public)."""
import json, os, urllib.request, urllib.error
def tryit(name, fn):
    try: fn(); print(name, "OK")
    except urllib.error.HTTPError as e: print(name, "HTTP", e.code)
    except Exception as e: print(name, "failed:", type(e).__name__)
def gemini():
    k = os.environ["GEMINI_FREE_KEY"]; body = json.dumps({"contents": [{"role": "user", "parts": [{"text": "Say OK"}]}]}).encode()
    urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={k}", data=body, headers={"content-type": "application/json"}), timeout=60).read()
def openrouter():
    d = json.loads(urllib.request.urlopen(urllib.request.Request("https://openrouter.ai/api/v1/key", headers={"Authorization": "Bearer " + os.environ["OPENROUTER_FREE_KEY"]}), timeout=60).read())["data"]
    left = d.get("limit_remaining")  # prints only yes/no, never the amounts
    print("OPENROUTER room left (range only):", "no limit set" if left is None else next((f"at least ${t}" for t in (20, 18, 16, 14, 12, 10, 8, 6, 5, 4, 3, 2, 1, 0.5) if left >= t), "under $0.50"))
def mp():
    urllib.request.urlopen(urllib.request.Request("https://api.materialsproject.org/materials/summary/?material_ids=mp-149&_fields=band_gap", headers={"X-API-KEY": os.environ["MP_API_KEY"], "user-agent": "materials-trust-pilot/0.1"}), timeout=60).read()
for n, f in (("GEMINI_FREE_KEY", gemini), ("OPENROUTER_FREE_KEY", openrouter), ("MP_API_KEY", mp)): tryit(n, f)
