"""Small check of a paid OpenRouter model: 3 short calls, prints only OK/HTTP code, tokens and cost. No secrets printed."""
import json, os, urllib.request, urllib.error
M = os.environ.get("PILOT_MODEL", "google/gemma-4-31b-it"); K = os.environ["OPENROUTER_FREE_KEY"]
total = 0.0
for q in ["What is the band gap of MgO in eV? One line.", "Formation energy of NaCl in eV/atom? One line.", "Is Si a metal? One word."]:
    body = json.dumps({"model": M, "messages": [{"role": "user", "content": q}], "max_tokens": 100, "usage": {"include": True}}).encode()
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body, headers={"content-type": "application/json", "authorization": "Bearer " + K}), timeout=120))
        u = d.get("usage", {}); total += u.get("cost") or 0
        print("OK", u.get("prompt_tokens"), "in,", u.get("completion_tokens"), "out, cost $", u.get("cost"), "|", (d["choices"][0]["message"].get("content") or "")[:80].replace("\n", " "))
    except urllib.error.HTTPError as e: print("HTTP", e.code, e.read().decode("utf-8", "replace")[:150])
print("total cost $", round(total, 6))
