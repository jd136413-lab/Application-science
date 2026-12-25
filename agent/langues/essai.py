"""Essai n° 2 (25/12/2026) : quel modèle libre et gratuit traduit bien les fiches, et à quelle vitesse, sur une machine GitHub ?"""
import glob, json, os, re, subprocess, sys, time, urllib.request

NOMS = {"es": "Spanish (neutral Latin American, informal tú)", "tr": "Turkish", "ar": "Modern Standard Arabic (Western digits 0-9)", "hi": "Hindi",
        "bn": "Bengali", "ur": "Urdu", "zh": "Simplified Chinese", "ja": "Japanese", "ko": "Korean", "vi": "Vietnamese", "ru": "Russian"}
modele, sortie = sys.argv[1], sys.argv[2]


def get(u, h={}):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=60))


cle, base = os.environ["SUPABASE_CLE"], os.environ["SUPABASE_URL"].rstrip("/")
f = get(f"{base}/rest/v1/advances?select=title,traductions&order=created_at.desc&limit=20", {"apikey": cle, "Authorization": f"Bearer {cle}"})
groupes = []
for x in [x for x in f if (x["traductions"] or {}).get("en", {}).get("blocs")][:2]:
    t = x["traductions"]["en"]
    groupes.append([t["title"], *t["blocs"][:7]])
q = json.load(open("app/assets/jeux/juste_chiffre.json", encoding="utf-8"))["questions"][:2]
groupes.append([y for x in q for y in (x["en"]["question"], x["en"]["explication"])])
res = {"en": [t for g in groupes for t in g]}

if os.path.isdir(modele):  # MADLAD-400 (CTranslate2)
    import ctranslate2, sentencepiece
    tr = ctranslate2.Translator(modele, device="cpu", compute_type="int8", intra_threads=4)
    sp = sentencepiece.SentencePieceProcessor(glob.glob(modele + "/*.model")[0])

    def traduire(code):
        phrases, plan = [], []
        for t in res["en"]:
            p = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", t)
            plan.append(len(p)); phrases += p
        r = tr.translate_batch([sp.encode(f"<2{code}> {p}", out_type=str) for p in phrases], beam_size=2, batch_type="tokens", max_batch_size=1024,
                               no_repeat_ngram_size=0, max_decoding_length=300)
        s = [sp.decode(x.hypotheses[0]) for x in r]
        out, i = [], 0
        for n in plan:
            out.append(" ".join(s[i:i + n])); i += n
        return out, sum(len(x.hypotheses[0]) for x in r)
else:
    subprocess.Popen(["./llama/llama-server", "-m", modele, "-t", "4", "-c", "6000", "-np", "1", "--port", "8099", "--jinja", "--reasoning-budget", "0"],
                     stdout=open("srv.log", "w"), stderr=subprocess.STDOUT)
    for _ in range(300):
        try:
            if get("http://127.0.0.1:8099/health").get("status") == "ok":
                break
        except Exception:
            pass
        time.sleep(2)

    def traduire(code):
        out, n = [], 0
        for g in groupes:
            schema = {"type": "array", "items": {"type": "string"}, "minItems": len(g), "maxItems": len(g)}
            corps = {"temperature": 0, "max_tokens": 2500, "chat_template_kwargs": {"enable_thinking": False},
                     "response_format": {"type": "json_schema", "json_schema": {"name": "t", "schema": schema}},
                     "messages": [{"role": "user", "content":
                        f"Translate these texts of a popular-science app from English into {NOMS[code]}. They belong together: the first is the title, the others are "
                        "the summary and key figures of the same article (or quiz questions with their answers). Write natural, simple, precise sentences, as a native "
                        "science journalist would, with the usual scientific terms. Keep every number and proper name. Never add or drop information. "
                        f"Answer only with a JSON array of {len(g)} strings, in the same order.\n\n" + json.dumps(g, ensure_ascii=False)}]}
            j = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8099/v1/chat/completions", json.dumps(corps).encode(),
                                                                        {"Content-Type": "application/json"}), timeout=1500))
            n += j["usage"]["completion_tokens"]
            t = j["choices"][0]["message"]["content"]
            try:
                out += json.loads(t)
            except ValueError:
                out.append(t)
        return out, n

for code in sys.argv[3].split(","):
    t0 = time.time()
    res[code], n = traduire(code)
    s = time.time() - t0
    res[code + "_vitesse"] = [round(s), n, round(n / s, 1)]
    json.dump(res, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
subprocess.run(["pkill", "llama-server"])
