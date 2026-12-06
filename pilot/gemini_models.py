"""Lists the Gemma models the Gemini API offers to this key (model names only; free, no answers generated)."""
import os, json, urllib.request
key = os.environ.get("GEMINI_FREE_KEY", "")
url = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=1000&key=" + key
try:
    d = json.load(urllib.request.urlopen(url, timeout=30))
    names = [m["name"] for m in d.get("models", [])]
    print("models listed:", len(names))
    for n in names:
        if "gemma" in n: print(n)
except Exception as e:
    print("error:", str(e).replace(key, "***")[:200] if key else str(e)[:200])
