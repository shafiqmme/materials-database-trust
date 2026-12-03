"""How much credit this OpenRouter account has ever bought (decides 50 vs 1000 free calls a day). No model calls."""
import json, os, urllib.request
K = os.environ.get("OPENROUTER_FREE_KEY") or os.environ.get("OPENROUTER_API_KEY", "")
for u in ("https://openrouter.ai/api/v1/credits", "https://openrouter.ai/api/v1/key"):
    try: print(u.rsplit("/", 1)[1], json.dumps(json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": f"Bearer {K}"}), timeout=60)).get("data"))[:300])
    except Exception as e: print(u, "error", str(e)[:150])
