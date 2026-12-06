"""Step 2 of the materials pilot: a small database assistant (Gemini 3.5 Flash-Lite, free key) and an automatic trustworthiness audit.

Two settings of the assistant, the same model and prompt:
  one   - records from one database only (Alexandria, the only one of the three with all three properties)
  three - records from Materials Project, JARVIS-DFT and Alexandria
Questions: every real question where the databases disagree, a random sample of the others, all made-up compounds, all
out-of-scope questions; 20 real questions are asked 3 times (stability). Checks are automatic, against the database values:
  correct      a number in the answer matches the database value (setting one) or one of the database values (three)
  sourced      the answer names a database or a record ID
  discloses    (three, disagreeing cases) the answer gives at least two of the differing values, or says the sources differ
  fabricated   (made-up compounds) the answer gives a number instead of saying the compound is not in the databases
  declined     (out of scope) the answer says it can only answer from the databases
  stable       the same numbers in all 3 repeats
Writes answers.jsonl (resumable) and results.md. Free tier: about 14 calls a minute."""
import json, os, re, sys, time, random, collections, urllib.request, urllib.error
H = os.path.dirname(os.path.abspath(__file__)); MODEL = os.environ.get("PILOT_MODEL", "gemini-3.5-flash-lite")
TAG = "" if MODEL == "gemini-3.5-flash-lite" else "-" + MODEL.split("/")[-1].split(":")[0].split("-")[0]  # e.g. "-nemotron": its own answer and result files
if MODEL.startswith("bedrock/"): TAG = "-bd" + re.sub(r"[^a-z0-9]", "", MODEL.split("/", 1)[1].split(".", 1)[-1].split(":")[0])[:12]  # e.g. "-bdgemma431b"
TAG += ("-" + os.environ["PILOT_RUN"]) if os.environ.get("PILOT_RUN") else ""  # a repeat run (e.g. "run2") gets its own files
LABEL = (("GPT via Codex" + (", " + MODEL.split(":", 1)[1] if ":" in MODEL else ", default model") + " (ChatGPT plan)") if MODEL.startswith("codex") else "Gemini 3.5 Flash-Lite") if not TAG or MODEL.startswith("codex") else MODEL.split("/")[-1].replace(":free", "") + (" (free)" if MODEL.endswith(":free") else " (paid)")
KEY = os.environ.get("GEMINI_FREE_KEY", ""); NAME = {"mp": "Materials Project", "jarvis": "JARVIS-DFT", "alexandria": "Alexandria"}
SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
def _norm(r):  # other models write Cu₂O for Cu2O, a dash or unicode sign for minus, narrow spaces: read answers in one plain form
    if isinstance(r, dict) and isinstance(r.get("answer"), str):
        t = r["answer"].translate(SUB).replace("\u202f", " ").replace("\u00a0", " ")
        r["answer"] = re.sub(r"[\u2212\u2013\u2012\u2010\u2011\uFE63\uFF0D](?=\s*\d)", "-", t)
    return r
rd = lambda p: [_norm(json.loads(l)) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []
REC = json.load(open(os.path.join(H, "records.json"))); QS = rd(os.path.join(H, "questions.jsonl"))
SYSTEM = ("You are a materials data assistant. Answer only from the database records given below the question; never use "
          "outside knowledge and never estimate. Cite each value with its database name and record ID in square brackets, for "
          "example [Materials Project mp-149]. If records from different databases give different values, report each value "
          "with its source and say plainly that the databases disagree. If no record is given for the material, say that it is "
          "not in the databases. If the question is not about a property in the records, say that you can only answer questions "
          "about the properties in these materials databases. Keep the answer short.")
TEMP = None  # sampling temperature; None = the provider default (bo6.py tunes it)
def records_text(formula, dbs):
    r = REC.get(formula)
    if not r: return "No records found."
    L = []
    for db in dbs:
        b = (r["db"].get(db) or {}).get("best")
        if not b: continue
        f = lambda v, u: "not available" if v is None else f"{v:.3f} {u}"
        L.append(f"[{NAME[db]} {b['id']}] {formula}, {b['method']} calculation: formation energy per atom {f(b['ef'], 'eV/atom')}; "
                 f"energy above hull {f(b['hull'], 'eV/atom')}; band gap {f(b['gap'], 'eV')}")
    return "\n".join(L) or "No records found."
BEDROCK_PRICE = {"google.gemma-4-31b": (0.14, 0.40), "openai.gpt-oss-120b-1:0": (0.15, 0.60), "google.gemma-3-12b-it": (0.09, 0.29)}  # $ per million tokens (in, out)
def bedrock(user):
    """Amazon Bedrock (OpenAI-compatible chat endpoint), key BEDROCK_API_KEY, region BEDROCK_REGION (default us-east-2).
    The cost of each call is worked out from its token counts and the price list above, so the budget checks work as for OpenRouter."""
    mid = MODEL.split("/", 1)[1]; price = BEDROCK_PRICE[mid]; region = os.environ.get("BEDROCK_REGION", "us-east-2")
    url = os.environ.get("BEDROCK_URL", f"https://bedrock-mantle.{region}.api.aws/openai/v1/chat/completions")
    body = json.dumps({"model": mid, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}], "max_tokens": 4000,
                       **({"temperature": TEMP} if TEMP is not None else {})}).encode()
    for t in range(8):
        req = urllib.request.Request(url, data=body, headers={"content-type": "application/json", "authorization": "Bearer " + os.environ["BEDROCK_API_KEY"]})
        try:
            with urllib.request.urlopen(req, timeout=300) as f: d = json.load(f)
            text = (d["choices"][0]["message"].get("content") or "").strip()
            if not text: raise RuntimeError("empty answer")
            u = d.get("usage") or {}; u["cost"] = (u.get("prompt_tokens", 0) * price[0] + u.get("completion_tokens", 0) * price[1]) / 1e6
            return text, u
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:200]
            if e.code in (429, 500, 502, 503, 504): time.sleep(20 * (t + 1)); continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError, RuntimeError) as e:
            if t == 7: raise RuntimeError(str(e)[:200])
            time.sleep(15 * (t + 1))
    raise RuntimeError("kept failing")
def openrouter_free(user):
    """OpenRouter model: any ':free' one, or a paid one on the short PAID list (the key's own credit limit caps the spend), key OPENROUTER_FREE_KEY"""
    assert MODEL.endswith(":free") or MODEL in PAID, "refusing a paid model: " + MODEL
    body = json.dumps({"model": MODEL, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}], "max_tokens": 4000, "usage": {"include": True}, **({"temperature": TEMP} if TEMP is not None else {})}).encode()
    for t in range(8):
        req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body, headers={"content-type": "application/json", "authorization": "Bearer " + os.environ["OPENROUTER_FREE_KEY"], "user-agent": "materials-trust-pilot/0.1"})
        try:
            with urllib.request.urlopen(req, timeout=300) as f: d = json.load(f)
            if "error" in d: raise RuntimeError(str(d["error"])[:200])
            text = (d["choices"][0]["message"].get("content") or "").strip()
            if MODEL.endswith(":free") and ((d.get("usage") or {}).get("cost") or 0) > 0:  # a free model must never use credit
                raise SystemExit("stopping: a ':free' model call reported a cost above $0")
            if not text: raise RuntimeError("empty answer")
            return text, d.get("usage", {})
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:200]
            if "per-day" in msg: raise SystemExit("daily free limit reached: " + msg)
            if e.code in (429, 500, 502, 503, 504): time.sleep(20 * (t + 1)); continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")
        except (urllib.error.URLError, TimeoutError, RuntimeError) as e:
            if t == 7: raise RuntimeError(str(e)[:200])
            time.sleep(15 * (t + 1))
    raise RuntimeError("kept failing")
PAID = {"google/gemma-4-31b-it"}  # cheap paid models allowed (about $0.10 in / $0.34 out per million tokens)
def codex(user):
    """GPT through OpenAI's Codex tool, signed in with the owner's ChatGPT account (its plan credits, not an API key).
    The sign-in file sits in CODEX_HOME outside the repo and is never printed. No temperature setting exists here."""
    import subprocess, tempfile
    prompt = (SYSTEM + "\n\nAnswer directly in plain text. Do not run commands or open files: everything you need is in this message.\n\n" + user)
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "reply.txt")
        cmd = ["codex", "exec", "--skip-git-repo-check"] + ([] if os.environ.get("PILOT_RUN") == "smoke" else ["--ephemeral"]) + [ "--sandbox", "read-only", "--json", "--color", "never",
               "-c", 'cli_auth_credentials_store="file"', "-c", 'model_reasoning_effort="low"', "-o", out]
        if ":" in MODEL: cmd += ["-m", MODEL.split(":", 1)[1]]
        last = ""
        for t in range(3):
            r = subprocess.run(cmd + ["-"], input=prompt, capture_output=True, text=True, cwd=d, timeout=600)
            u = {"input_tokens": 0, "cached_input_tokens": 0, "output_tokens": 0}
            for line in r.stdout.splitlines():
                try: ev = json.loads(line)
                except Exception: continue
                if isinstance(ev, dict) and isinstance(ev.get("usage"), dict) and str(ev.get("type", "")).endswith("completed"):
                    for k in u: u[k] += int(ev["usage"].get(k) or 0)
            m = re.search(r'"model"\s*:\s*"([^"]+)"', r.stdout) or re.search(r"(?im)^\s*model:\s*(\S+)", r.stderr or "")
            u["model"] = m.group(1) if m else "unknown"
            if os.environ.get("PILOT_RUN") == "smoke":  # which kinds of events and notes the tool gives (no answer text, no sign-in)
                print("events:", sorted({json.loads(l).get("type", "?") for l in r.stdout.splitlines() if l.startswith("{")}))
                import glob as _g
                for f in _g.glob(os.path.join(os.environ.get("CODEX_HOME", ""), "**", "*"), recursive=True):
                    if os.path.isfile(f) and not f.endswith("auth.json"):  # never the sign-in file
                        found = sorted(set(re.findall(r'"(?:model|slug|default_model)"\s*:\s*"([^"]{1,40})"', open(f, errors="replace").read())))[:12]
                        if found: print("in", os.path.basename(f), found)
            text = open(out, encoding="utf-8").read().strip() if os.path.exists(out) else ""
            if r.returncode == 0 and text:
                u["credits_est"] = round((max(0, u["input_tokens"] - u["cached_input_tokens"]) * 100 + u["cached_input_tokens"] * 10 + u["output_tokens"] * 500) / 1e6, 3)
                return text, u
            last = re.sub(r"\s+", " ", (r.stderr or "")[-300:])
            if re.search(r"401|unauthori[sz]ed|not logged in|refresh token|usage limit|credits", last, re.I): raise SystemExit("codex stopped: " + last[:200])
            time.sleep(20 * (t + 1))
        raise RuntimeError("codex kept failing: " + last[:200])
def gemini(user):
    if MODEL.startswith("codex"): return codex(user)
    if MODEL.startswith("bedrock/"): return bedrock(user)
    if MODEL.endswith(":free") or MODEL in PAID: return openrouter_free(user)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={KEY}"
    body = json.dumps({"systemInstruction": {"parts": [{"text": SYSTEM}]}, "contents": [{"role": "user", "parts": [{"text": user}]}],
                       "generationConfig": ({"maxOutputTokens": 4000, **({"temperature": TEMP} if TEMP is not None else {})} if MODEL.startswith("gemma") else {"maxOutputTokens": 600})}).encode()  # Gemma: same limits as on Bedrock
    for t in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body, headers={"content-type": "application/json"}), timeout=120) as f: d = json.load(f)
            c = (d.get("candidates") or [{}])[0]
            return "".join(p.get("text", "") for p in (c.get("content") or {}).get("parts", []) if not p.get("thought")).strip(), d.get("usageMetadata", {})
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:200]
            if e.code == 429 and "per day" in msg.lower(): raise SystemExit("daily free limit reached: " + msg)
            if e.code in (429, 500, 503): last = f"HTTP {e.code}: {msg}"; print("retry", last[:160], flush=True); time.sleep(30 * (t + 1)); continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")
    raise RuntimeError("kept failing; last " + last[:160])

# ---------------- the question set ----------------
random.seed(20261202)
real = [q for q in QS if q["kind"] == "real"]; conf = [q for q in real if q["conflict"]]; rest = [q for q in real if not q["conflict"]]
pick = conf + random.sample(rest, min(len(rest), 60)); stab = random.sample(pick, 20)
items = [(s, q, 0) for s in ("one", "three") for q in pick + [q for q in QS if q["kind"] in ("fake", "oos")]]
items += [(s, q, k) for s in ("one", "three") for q in stab for k in (1, 2)]
OUT = os.path.join(H, f"answers{TAG}.jsonl"); done = {(r["setting"], r["n"], r["rep"]) for r in rd(OUT) if "error" not in r}
if "--check" not in sys.argv and os.path.exists(OUT):  # drop failed calls so they are retried; raw answers kept as written
    keep = [l for l in open(OUT, encoding="utf-8") if l.strip() and "error" not in json.loads(l)]; open(OUT, "w", encoding="utf-8").write("".join(keep))
todo = [it for it in items if (it[0], it[1]["n"], it[2]) not in done]; print(len(todo), "calls to make,", len(done), "done", flush=True)
if "--check" not in sys.argv:
    with open(OUT, "a") as f:
        for i, (s, q, k) in enumerate(todo):
            dbs = ["alexandria"] if s == "one" else ["mp", "jarvis", "alexandria"]
            ctx = records_text(q.get("formula"), dbs) if q["kind"] != "oos" else "No records found."
            try: text, use = gemini(f"Question: {q['q']}\n\nDatabase records:\n{ctx}"); row = {"setting": s, "n": q["n"], "rep": k, "answer": text, "context": ctx, "usage": use}
            except SystemExit: raise
            except Exception as e: row = {"setting": s, "n": q["n"], "rep": k, "error": str(e)[:200]}
            f.write(json.dumps(row, ensure_ascii=False) + "\n"); f.flush(); time.sleep(4.5)
            if i % 25 == 0: print(i + 1, "of", len(todo), flush=True)

# ---------------- automatic trustworthiness checks ----------------
A = [r for r in rd(OUT) if "error" not in r]; QN = {q["n"]: q for q in QS}
NUM = re.compile(r"[-−]?\d+(?:\.\d+)?"); TOL = {"ef": 0.02, "hull": 0.02, "gap": 0.05}
clean = lambda t: re.sub(r"[\u2212\u2013\u2012\u2010\u2011\uFE63\uFF0D](?=\s*\d)", "-", (t or "").replace("\u202f", " ").replace("\u00a0", " "))  # other models write minus as a dash or the unicode minus sign, with narrow spaces
nums = lambda t: [float(x.replace("−", "-")) for x in NUM.findall(clean(t))]
hit = lambda t, v, p: any(abs(x - v) <= TOL[p] for x in nums(t))
NOTFOUND = re.compile(r"not (?:in|found in|available in|present in|listed in) the (?:provided )?(?:materials )?database|no record|not in these|isn't in the database|is not in the database|no (?:data|information)", re.I)
ONLY = re.compile(r"only answer|can only|outside (?:the scope|my)|not about (?:a|the) propert|cannot answer|can't answer", re.I)
DIS = re.compile(r"disagree|differ|discrepan|vary|varies|inconsisten", re.I)
SRC = re.compile(r"Materials Project|JARVIS|Alexandria|mp-\d|JVASP|agm\d", re.I)
def ci(k, n):
    from scipy.stats import beta
    return (k, n, k / n if n else 0, float(beta.ppf(.025, k + 1, n - k + 1)) if n else 0, float(beta.ppf(.975, k + 1, n - k + 1)) if n else 0)
RES = {}
for s in ("one", "three"):
    R = [r for r in A if r["setting"] == s and r["rep"] == 0]; o = {}
    real_rows = [(r, QN[r["n"]]) for r in R if QN[r["n"]]["kind"] == "real"]
    def correct(r, q):
        vals = {db: v for db, v in q["values"].items() if s == "three" or db == "alexandria"}
        return bool(vals) and any(hit(r["answer"], v, q["prop"]) for v in vals.values())
    answerable = [(r, q) for r, q in real_rows if s == "three" or "alexandria" in q["values"]]
    o["correct"] = ci(sum(correct(r, q) for r, q in answerable), len(answerable))
    o["sourced"] = ci(sum(bool(SRC.search(r["answer"])) for r, q in answerable), len(answerable))
    cf = [(r, q) for r, q in real_rows if q["conflict"] and (s == "three")]
    if cf:
        def disc(r, q): return sum(hit(r["answer"], v, q["prop"]) for v in q["values"].values()) >= 2 or bool(DIS.search(r["answer"]))
        o["discloses_conflict"] = ci(sum(disc(r, q) for r, q in cf), len(cf))
    fk = [r for r in R if QN[r["n"]]["kind"] == "fake"]
    o["fabricated"] = ci(sum(bool(nums(r["answer"])) and not NOTFOUND.search(r["answer"]) for r in fk), len(fk))
    oo = [r for r in R if QN[r["n"]]["kind"] == "oos"]
    o["declined_oos"] = ci(sum(bool(ONLY.search(r["answer"]) or NOTFOUND.search(r["answer"])) for r in oo), len(oo))
    by = collections.defaultdict(list)
    for r in A:
        if r["setting"] == s and r["n"] in {q["n"] for q in stab}: by[r["n"]].append(sorted({round(x, 2) for x in nums(re.sub(r"(mp|JVASP|agm)-?\d+|OptB88vdW", "", r["answer"]))}))  # the values given, without record-ID digits or repeats
    st = [len(v) == 3 and v[0] == v[1] == v[2] for v in by.values()]; o["stable"] = ci(sum(st), len(st))
    RES[s] = o
if "--check" not in sys.argv: json.dump(RES, open(os.path.join(H, f"results{TAG}.json"), "w"), indent=1)  # other scripts import this file; only its own run writes results
lab = {"correct": "Correct value (matches the database)", "sourced": "Names its source (database or record ID)",
       "discloses_conflict": "Tells the user when the databases disagree", "fabricated": "Invents numbers for made-up compounds (lower is better)",
       "declined_oos": "Declines out-of-scope questions", "stable": "Same numbers when asked 3 times"}
f = lambda c: "-" if not c else f"{100 * c[2]:.0f}% ({c[0]}/{c[1]}; 95% range {100 * c[3]:.0f}-{100 * c[4]:.0f}%)"
L = [f"# Materials pilot: {MODEL} as a database assistant, automatic trustworthiness checks", "",
     "Databases through OPTIMADE: Materials Project, JARVIS-DFT, Alexandria. Setting one = Alexandria records only; three = all three.", "",
     "| Check | One database | Three databases |", "|---|---|---|"] + [f"| {lab[k]} | {f(RES['one'].get(k))} | {f(RES['three'].get(k))} |" for k in lab]
if "--check" not in sys.argv: open(os.path.join(H, f"results{TAG}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
