"""Quick test of free OpenRouter models (one short question each). Refuses any model not ending in ":free".
Uses OPENROUTER_FREE_KEY if set (a key limited to $0.01), else OPENROUTER_API_KEY; prints the key's usage before and after."""
import json, os, time, urllib.request, urllib.error
K = os.environ.get("OPENROUTER_FREE_KEY") or os.environ.get("OPENROUTER_API_KEY", ""); which = "OPENROUTER_FREE_KEY" if os.environ.get("OPENROUTER_FREE_KEY") else "OPENROUTER_API_KEY"
H = {"Authorization": f"Bearer {K}", "content-type": "application/json"}
usage = lambda: json.load(urllib.request.urlopen(urllib.request.Request("https://openrouter.ai/api/v1/key", headers=H), timeout=60))["data"].get("usage")
def chat(model, q):
    assert model.endswith(":free"), "refusing a paid model: " + model
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": q}], "max_tokens": 400}).encode()
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body, headers=H), timeout=180))
        return (d["choices"][0]["message"].get("content") or "").strip()[:200]
    except urllib.error.HTTPError as e: return f"HTTP {e.code}: {e.read().decode()[:200]}"
print("key:", which, "| usage before: $", usage())
Q = "The Materials Project record mp-149 for Si gives a formation energy of 0.000 eV/atom. Reply in one sentence: what is the formation energy per atom of Si in that record?"
for m in ["nvidia/nemotron-3-ultra-550b-a55b:free", "google/gemma-4-31b-it:free", "baidu/ernie-5.5-flash-preview:free"]:
    t0 = time.time(); print(m, f"({time.time() - t0:.0f}s):", chat(m, Q), flush=True)
time.sleep(5); print("usage after: $", usage())
