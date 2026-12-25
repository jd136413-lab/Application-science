"""Essai (25/12/2026) : quel modèle libre et gratuit traduit bien les fiches, et à quelle vitesse, sur une machine GitHub ?"""
import json, os, subprocess, sys, time, urllib.request, concurrent.futures as cf

NOMS = {"es": "Spanish", "de": "German", "pl": "Polish", "uk": "Ukrainian", "tr": "Turkish", "ar": "Arabic", "hi": "Hindi", "bn": "Bengali",
        "ur": "Urdu", "zh": "Chinese (Simplified)", "ja": "Japanese", "ko": "Korean", "vi": "Vietnamese", "ru": "Russian"}
modele, sortie, voies = sys.argv[1], sys.argv[2], int(sys.argv[3])


def get(u, h={}):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=60))


cle, base = os.environ["SUPABASE_CLE"], os.environ["SUPABASE_URL"].rstrip("/")
f = get(f"{base}/rest/v1/advances?select=title,traductions&order=created_at.desc&limit=20", {"apikey": cle, "Authorization": f"Bearer {cle}"})
textes = []
for x in [x for x in f if (x["traductions"] or {}).get("en", {}).get("blocs")][:2]:
    t = x["traductions"]["en"]
    textes += [t["title"], *t["blocs"][:7]]
q = json.load(open("app/assets/jeux/juste_chiffre.json", encoding="utf-8"))["questions"][:2]
for x in q:
    textes += [x["en"]["question"], x["en"]["explication"]]

srv = subprocess.Popen(["./llama/llama-server", "-m", modele, "-t", "4", "-c", str(2048 * voies), "-np", str(voies), "--port", "8099", "--jinja"],
                       stdout=open("srv.log", "w"), stderr=subprocess.STDOUT)
for _ in range(120):
    try:
        if get("http://127.0.0.1:8099/health").get("status") == "ok":
            break
    except Exception:
        time.sleep(2)


def tr(texte, code):
    n = NOMS[code]
    p = (f"<start_of_turn>user\nYou are a professional English (en) to {n} ({code}) translator. Your goal is to accurately convey the meaning and "
         f"nuances of the original English text while adhering to {n} grammar, vocabulary, and cultural sensitivities.\nProduce only the {n} "
         f"translation, without any additional explanations or commentary. Please translate the following English text into {n}:\n\n\n{texte}"
         "<end_of_turn>\n<start_of_turn>model\n")
    r = urllib.request.Request("http://127.0.0.1:8099/completion", json.dumps({"prompt": p, "temperature": 0, "n_predict": 1200, "cache_prompt": True}).encode(),
                               {"Content-Type": "application/json"})
    j = json.load(urllib.request.urlopen(r, timeout=900))
    return j["content"].strip(), j["tokens_predicted"]


res = {"modele": modele, "en": textes}
for code in (sys.argv[4].split(",")):
    t0 = time.time()
    with cf.ThreadPoolExecutor(voies) as ex:
        l = list(ex.map(lambda t: tr(t, code), textes))
    s = time.time() - t0
    res[code] = [a for a, _ in l]
    res[code + "_vitesse"] = [round(s), sum(b for _, b in l), round(sum(b for _, b in l) / s, 1)]
    json.dump(res, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
srv.kill()
