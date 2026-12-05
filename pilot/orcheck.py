"""Which free (:free) OpenRouter models exist now, and which daily free limit this account has. No model calls, no cost."""
import json, os, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); K = os.environ.get("OPENROUTER_FREE_KEY") or os.environ.get("OPENROUTER_API_KEY", "")
get = lambda u, auth=True: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": f"Bearer {K}"} if auth else {}), timeout=60))
key = get("https://openrouter.ai/api/v1/key").get("data", {})
info = {"is_free_tier": key.get("is_free_tier")}  # only what decides the daily free limit (50 vs 1000); never amounts in this public repo
models = get("https://openrouter.ai/api/v1/models", auth=False).get("data", [])
free = sorted(({"id": m["id"], "context": m.get("context_length"), "created": m.get("created")} for m in models if m["id"].endswith(":free")), key=lambda m: -(m["created"] or 0))
json.dump({"account": info, "free_models": free}, open(os.path.join(H, "openrouter_free.json"), "w"), indent=1)
print("account:", info); print(len(free), "free models"); [print(" ", m["id"], m["context"]) for m in free[:40]]
