"""Which Bedrock models this key can use, and one tiny test call each. Prints HTTP codes, model IDs and token counts only (never the key)."""
import os, json, urllib.request, urllib.error
K = os.environ.get("BEDROCK_API_KEY", "")
print("BEDROCK_API_KEY", "OK" if K else "MISSING")
WANT = ("google.gemma-4-31b", "openai.gpt-oss-120b-1:0", "google.gemma-3-12b-it")
def call(url, data=None):
    req = urllib.request.Request(url, data=data, headers={"authorization": "Bearer " + K, "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as f: return f.status, json.load(f)
    except urllib.error.HTTPError as e: return e.code, e.read().decode("utf-8", "replace")[:160]
    except Exception as e: return None, str(e)[:160]
for region in ("us-east-2", "us-east-1", "us-west-2"):
    for name, base in (("mantle", f"https://bedrock-mantle.{region}.api.aws/openai/v1"), ("runtime", f"https://bedrock-runtime.{region}.amazonaws.com/openai/v1")):
        code, d = call(base + "/models")
        ids = sorted(m.get("id", "") for m in d.get("data", [])) if isinstance(d, dict) else []
        hits = [i for i in ids if "gemma" in i or "gpt-oss" in i]
        print(f"{region} {name}: list models HTTP {code}; {len(ids)} models; gemma/gpt-oss: {hits[:12]}" + ("" if code == 200 else f" | {d}"))
        for m in WANT:
            body = json.dumps({"model": m, "messages": [{"role": "user", "content": "Reply with the word OK."}], "max_tokens": 20}).encode()
            code, d = call(base + "/chat/completions", body)
            if code == 200: print(f"   {m}: OK, tokens in {d.get('usage',{}).get('prompt_tokens')} out {d.get('usage',{}).get('completion_tokens')}")
            else: print(f"   {m}: HTTP {code} | {str(d)[:120]}")
