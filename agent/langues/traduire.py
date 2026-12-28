"""Robot des langues (26/12/2026) : traduit à l'avance les fiches, les rendez-vous « À venir » et les questions des jeux dans
les 18 langues autres que le français et l'anglais, avec un modèle libre (Apache 2.0) qui tourne sur une machine GitHub gratuite.
Aucune clé, aucun appel payant. Lancé par .github/workflows/langues.yml.
Chaque lot de textes est lu une seule fois par le modèle, puis traduit dans toutes les langues à la suite : 3 fois plus rapide.

    python traduire.py fiches es,hi dossier 60 0/4   # complète dossier/es.json et dossier/hi.json pendant 60 minutes au plus ;
                                                     # « 0/4 » : cette machine est la première de quatre, qui se partagent les textes
    python traduire.py jeux es,hi dossier 300 0/1    # pareil pour les questions des deux jeux
    python traduire.py compter fiches es,hi dossier  # affiche le nombre de textes à traduire

Le fichier : {"textes": {repère du texte français: traduction}, "rates": {repère: essais ratés}}. Le repère est le même que dans l'appli (cleTexte,
app/lib/traductions_pretes.dart). On part de l'anglais écrit par l'agent, avec le français à côté pour lever les doutes. Une
traduction douteuse (nombre changé, texte coupé, mauvaise écriture) est refaite, puis laissée de côté : l'appli la traduit alors
elle-même sur le téléphone.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

LANGUES = {  # nom, consigne propre à la langue, écriture attendue
    "es": ("Spanish", "Neutral Spanish understood in Spain and Latin America; address the reader as tú. Numbers like 12.400 and 1,3.", ""),
    "pt": ("Brazilian Portuguese", "Address the reader as você.", ""),
    "de": ("German", "Address the reader as du.", ""),
    "it": ("Italian", "Address the reader as tu.", ""),
    "nl": ("Dutch", "Address the reader as je.", ""),
    "pl": ("Polish", "Address the reader as ty.", ""),
    "ru": ("Russian", "Address the reader as ты.", r"[а-яё]"),
    "uk": ("Ukrainian", "Address the reader as ти. Never use Russian words.", r"[а-яіїєґ]"),
    "tr": ("Turkish", "Address the reader as sen.", ""),
    "ar": ("Modern Standard Arabic", "Always write digits as 0-9.", r"[\u0600-\u06ff]"),
    "hi": ("Hindi", "Use everyday Hindi in Devanagari, address the reader as आप, always write digits as 0-9. Mice and rats are both चूहे.", r"[\u0900-\u097f]"),
    "bn": ("Bengali", "Address the reader as আপনি, always write digits as 0-9. Mice and rats are both ইঁদুর. Write the title of a journal or a university in Bengali letters.", r"[\u0980-\u09ff]"),
    "ur": ("Urdu", "Use the Urdu script, address the reader as آپ, always write digits as 0-9. Mice and rats are both چوہے.", r"[\u0600-\u06ff]"),
    "zh": ("Simplified Chinese", "Use full-width Chinese punctuation.", r"[\u4e00-\u9fff]"),
    "ja": ("Japanese", "Use the polite です・ます style, but short noun phrases for titles and key figures.", r"[\u3040-\u30ff\u4e00-\u9fff]"),
    "ko": ("Korean", "Use the polite 해요 style, but short noun phrases for titles and key figures.", r"[\uac00-\ud7af]"),
    "id": ("Indonesian", "Address the reader as Anda.", ""),
    "vi": ("Vietnamese", "Address the reader as bạn.", ""),
}
ECRITURES = {"cyrillique": r"[а-яёіїєґ]", "arabe": r"[\u0620-\u064a\u0671-\u06d3]", "hindi": r"[\u0904-\u0939]", "bengali": r"[\u0985-\u09b9]",
             "chinois": r"[\u4e00-\u9fff]", "japonais": r"[\u3040-\u30fa\u30fc-\u30ff]", "coréen": r"[\uac00-\ud7af]", "thaï": r"[\u0e00-\u0e7f]"}
CHIFFRES = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹०१२३४५६७८९০১২৩৪৫৬৭৮৯", "0123456789" * 4)
CONTROLES = 3  # à augmenter quand on change les contrôles (douteux)
RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def cle_texte(fr):
    return hashlib.md5(fr.strip().encode()).hexdigest()[:12]


# ------------------------------------------------------------------ les textes à traduire

def lire(table, colonnes):
    base, cle = os.environ["SUPABASE_URL"].rstrip("/"), os.environ["SUPABASE_CLE"]
    lignes, debut = [], 0
    while True:
        u = f"{base}/rest/v1/{table}?select={colonnes}&order=created_at.desc&limit=500&offset={debut}"
        r = urllib.request.Request(u, headers={"apikey": cle, "Authorization": f"Bearer {cle}"})
        page = json.load(urllib.request.urlopen(r, timeout=60))
        lignes += page
        if len(page) < 500:
            return lignes
        debut += 500


def textes_blocs(blocs):
    """Même ordre que textesBlocs (app/lib/modele.dart)."""
    r = []
    for b in blocs or []:
        items = [(str(c.get("valeur") or "").strip(), str(c.get("sens") or "").strip()) for c in b.get("items") or [] if str(c.get("valeur") or "").strip()]
        puces = [str(x).strip() for x in b.get("puces") or [] if str(x).strip()]
        texte, question = str(b.get("texte") or "").strip(), str(b.get("question") or "").strip()
        if not b.get("cle") or not (texte or items or puces):
            continue
        r += [question] if question else []
        r += [texte] if texte else []
        for v, s in items:
            r += [v, s]
        r += puces
    return r


def groupe_fiche(x):
    en = x.get("en") or {}
    paires = [(x.get("title"), en.get("title"))]
    bf, bt = textes_blocs(x.get("blocs")), en.get("blocs") or []
    if bf and len(bf) == len(bt):
        paires += zip(bf, bt)  # le résumé (summary) n'est alors qu'une copie de tous les blocs, l'appli ne l'affiche pas
    else:
        paires += [(x.get(c), en.get(c)) for c in ("summary", "avant", "decouverte", "apres")]
    mf, mt = x.get("mots") or [], en.get("mots") or []
    if len(mf) == len(mt):
        for f, t in zip(mf, mt):
            paires += [(f.get("mot"), t.get("mot")), (f.get("definition"), t.get("definition"))]
    return paires


def groupes(sorte):
    """Listes de paires (français, anglais) qui vont ensemble : une fiche, un rendez-vous, une question."""
    if sorte == "fiches":
        lu = os.environ.get("LECTURE", "")  # la base n'est lue qu'une fois par passage, puis gardée dans ce fichier
        if lu and os.path.exists(lu):
            return json.load(open(lu, encoding="utf-8"))
        evts = [e for e in lire("upcoming_events", "title,statut,blocs,en:traductions->en")
                if e.get("statut") in (None, "prevu", "reporte") or any(b.get("cle") == "bilan" for b in e.get("blocs") or [])]  # 28/12 : « Passé »
        # le titre d'abord : il dit de quoi parle le reste
        bruts = [sorted((e.get("en") or {}).items(), key=lambda p, t=e.get("title"): p[0] != t) for e in evts]
        fiches = [groupe_fiche(x) for x in lire("advances", "title,summary,avant,decouverte,apres,mots,blocs,en:traductions->en")]
        r = fiches[:40] + bruts + fiches[40:]
        if lu:
            json.dump(r, open(lu, "w", encoding="utf-8"), ensure_ascii=False)
        return r
    jeux = os.path.join(RACINE, "app/assets/jeux")
    r = []
    for q in json.load(open(f"{jeux}/juste_chiffre.json", encoding="utf-8"))["questions"]:
        r.append([(q["fr"][c], q["en"][c]) for c in ("question", "explication")])
    for f in ("ce_jour_la_1", "ce_jour_la_2"):
        for jour in json.load(open(f"{jeux}/{f}.json", encoding="utf-8"))["jours"].values():
            for q in jour:
                r.append([(q["fr"]["question"], q["en"]["question"]), *zip(q["fr"]["choix"], q["en"]["choix"]), (q["fr"]["explication"], q["en"]["explication"])])
    return r


def ouvrir(chemin):
    """(textes traduits, essais ratés par texte) d'un fichier de langue ; vides s'il n'existe pas encore."""
    if not os.path.exists(chemin):
        return {}, {}
    d = json.load(open(chemin, encoding="utf-8"))
    # contrôles changés : les textes ratés avec les anciens méritent un nouvel essai
    return d["textes"], (d.get("rates") or {}) if d.get("controles") == CONTROLES else {}


def ecrire(chemin, faits, rates):
    json.dump({"controles": CONTROLES, "textes": dict(faits), "rates": dict(rates)}, open(chemin, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


def a_faire(sorte, langues, part=(0, 1)):
    """Lots de textes à traduire ensemble : [(paires, codes des langues où il en manque)]. [langues] : code → (faits, ratés).
    Un texte raté deux fois est laissé au téléphone. Un lot : 24 textes et 3 000 lettres au plus, sinon le modèle se perd."""
    faits = {l: set(f) | {c for c, n in r.items() if n >= 2} for l, (f, r) in langues.items()}
    vus, lots = set(), []
    for g in groupes(sorte):
        neufs = []
        for fr, en in g:
            fr, en = str(fr or "").strip(), str(en or "").strip()
            c = cle_texte(fr)
            if not fr or not en or c in vus or all(c in f for f in faits.values()):
                continue
            vus.add(c)
            neufs.append((fr, en))
        # chaque machine prend toujours les mêmes groupes
        if not neufs or int(cle_texte(str(g[0][0]))[:6], 16) % part[1] != part[0]:
            continue
        for paire in ([neufs] if sorte == "jeux" else [[x] for x in neufs]):
            plein = lots and (len(lots[-1]) + len(paire) > 24 or sum(len(e) for _, e in lots[-1] + paire) > 3000)
            if not lots or plein or (sorte != "jeux" and paire[0] is neufs[0]):
                lots.append([])
            lots[-1] += paire
    return [(lot, l) for lot in lots if (l := [c for c, f in faits.items() if any(cle_texte(fr) not in f for fr, _ in lot)])]


# ------------------------------------------------------------------ le modèle

PORT = 8099


def appel(chemin, corps=None, attente=1500):
    d = None if corps is None else json.dumps(corps).encode()
    r = urllib.request.Request(f"http://127.0.0.1:{PORT}{chemin}", d, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=attente))


def pret():
    try:
        return appel("/health", attente=5).get("status") == "ok"
    except Exception:
        return False


def demarrer(modele, llama):
    if pret():  # déjà lancé
        return
    subprocess.Popen([llama, "-m", modele, "-t", str(os.cpu_count() or 4), "-c", "8192", "-np", "1", "--swa-full", "--cache-ram", "0", "--port", str(PORT), "--jinja", "--reasoning-budget", "0", *os.environ.get("REGLAGES", "").split()],
                     stdout=open("srv.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(600):
        if pret():
            return
        time.sleep(1)
    raise SystemExit("le modèle ne démarre pas")


# La langue vient en dernier : tout ce qui précède n'est lu qu'une fois pour les 18 langues.
CONSIGNE = """You translate a popular-science app. Below is a numbered JSON array of texts that belong together (a news item: title, summary, key figures and what they measure, questions, answers, glossary; or quiz questions with their possible answers). "en" is the text to translate, "fr" is the French original, to understand it exactly.
Rules:
- Write as a native science journalist of the target language would: natural, simple, correct sentences, the usual scientific terms. Never word for word.
- Keep every fact, name, number and date. Never add, explain or drop anything. Keep acronyms and product names.
- Write numbers, units and dates the way the target language does.
- Titles and short labels stay short, without a final period if the English has none.

{textes}

Answer only with a JSON object with the keys "1" to "{n}": under each number, the translation of the "en" text that has this number, and nothing else. Never move a text to another number. Never answer a question: translate it.
Target language: {nom}. {propre}"""

mesures = {"lus": 0, "lecture": 0.0, "ecrits": 0, "ecriture": 0.0}


def traduire(lot, code, chaleur=0.0):
    nom, propre, _ = LANGUES[code]
    n = len(lot)
    textes = json.dumps([{"n": i + 1, "en": en, "fr": fr} for i, (fr, en) in enumerate(lot)], ensure_ascii=False)
    # Chaque traduction porte le numéro de son texte : dans une simple liste, le modèle sautait parfois un texte et décalait la suite.
    numeros = [str(i + 1) for i in range(n)]
    schema = {"type": "object", "properties": {i: {"type": "string"} for i in numeros}, "required": numeros, "additionalProperties": False}
    j = appel("/v1/chat/completions", {
        "temperature": chaleur, "max_tokens": 4000, "cache_prompt": True, "chat_template_kwargs": {"enable_thinking": False},
        "response_format": {"type": "json_schema", "json_schema": {"name": "t", "schema": schema}},
        "messages": [{"role": "user", "content": CONSIGNE.format(nom=nom, propre=propre, n=n, textes=textes)}]})
    t = j.get("timings") or {}
    for c, a, b in (("lus", "prompt_n", 1), ("lecture", "prompt_ms", 1000), ("ecrits", "predicted_n", 1), ("ecriture", "predicted_ms", 1000)):
        mesures[c] += t.get(a, 0) / b
    try:
        r = json.loads(j["choices"][0]["message"]["content"])
    except ValueError:
        return None
    return [str(r[i]).translate(CHIFFRES).strip() for i in numeros] if isinstance(r, dict) and all(i in r for i in numeros) else None


# ------------------------------------------------------------------ les contrôles

def nombres(t):
    """Suites de chiffres, sans séparateurs : « 384,400 » et « 384 400 » sont pareils."""
    # un espace ne sépare que des milliers : « 384 400 », mais pas « 1968 8,90 m »
    t = re.sub(r"(?<![\d.,])\d{1,3}(?:[ \u00a0\u202f]\d{3})+(?!\d)", lambda m: re.sub(r"\s", "", m[0]), t.translate(CHIFFRES))
    t = re.sub(r"(?<=\d)[.,٬٫](?=\d)", "", t)
    return re.findall(r"\d+", t)


def douteux(fr, en, t, code):
    """Ce qui cloche dans une traduction, ou None."""
    if not t:
        return "vide"
    ecriture = LANGUES[code][2]
    lettres = len(re.findall(r"[^\W\d_]", en))
    if ecriture and lettres > 25 and len(re.findall(ecriture, t, re.I)) < 0.35 * len(re.findall(r"[^\W\d_]", t)):
        return "mauvaise écriture"
    # le modèle glisse parfois un mot d'une autre langue : « 何を 발견しましたか »
    siennes = {"ru": "cyrillique", "uk": "cyrillique", "ar": "arabe", "ur": "arabe", "hi": "hindi", "bn": "bengali", "ko": "coréen chinois",
               "ja": "japonais chinois", "zh": "chinois"}.get(code, "")
    for nom, lettres_nom in ECRITURES.items():
        if nom not in siennes and re.search(lettres_nom, t, re.I) and not re.search(lettres_nom, fr + en, re.I):
            return "lettres étrangères"
    if code in ("ru", "uk", "ar", "hi", "bn", "ur") and re.search(r"[a-z]{3,}[а-яёіїєґ\u0620-\u064a\u0671-\u06d3\u0904-\u0939\u0985-\u09b9]", t, re.I):
        return "deux écritures dans un mot"
    if lettres > 40 and t.strip().lower() == en.lower():
        return "pas traduit"
    if lettres > 60:
        # nombre de lettres par rapport à l'anglais, selon l'écriture
        r, (bas, haut) = len(t) / len(en), (0.2, 1.0) if code in ("zh", "ja", "ko") else (0.55, 1.9)
        if not bas <= r <= haut:
            return f"longueur ({r:.2f})"
    # Les nombres qui doivent se retrouver : jours, années, mesures. Pas les milliards (« 13.8 billion » = « 13 800 millones »,
    # 138 億), ni les décennies (« 1950s » = « lata 50. »), ni les siècles (« siglo XX »), ni « 3.5 hours » (3 h 30), ni les
    # petits nombres, parfois écrits en lettres (« شهر واحد », un mois).
    exacts = code not in ("zh", "ja", "ko", "hi", "bn", "ur")
    en2 = re.sub(r"\d[\d.,]*(?: (?:to|or|and) \d[\d.,]*)?[ -](?:thousand|million|billion|trillion)|\b\d{3}0s|\d+(?:st|nd|rd|th)(?: and \d+(?:st|nd|rd|th))?[ -]centur|\d+\.5[ -]hours", " ", en)
    if code == "ar":
        en2 = re.sub(r"(?<![\d.,])[12](?![\d.,]*\d)", " ", en2)
    if not exacts:  # 万, लाख… : les grands nombres changent d'écriture
        en2 = re.sub(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{5,}", " ", en2)
    if len(en) <= 30 and exacts and set(nombres(en2)) - set(nombres(t)):  # réponse courte d'un quiz : chaque chiffre compte
        return "chiffre absent"
    sans0 = lambda n: n.rstrip("0")  # « 8.90 » = « 8,9 »
    perdus = {n for n in nombres(en2) if len(n) >= 2} - set(nombres(t))
    if {sans0(n) for n in perdus} - {sans0(n) for n in nombres(t)}:
        return f"nombres {sorted(perdus)}"
    if re.search(r"(.{12,}?)\1{2,}", t):
        return "répétition"
    return None


def separateurs(fr, en, t, code):
    """« 384,400 » et « 1.3 » laissés à l'anglaise : écrits à la manière de la langue (l'appli fait pareil partout)."""
    milliers = {"es": ".", "pt": ".", "de": ".", "it": ".", "nl": ".", "tr": ".", "id": ".", "vi": ".", "pl": "\u00a0", "ru": "\u00a0", "uk": "\u00a0"}.get(code)
    if milliers is None:
        return t
    for n in sorted(set(re.findall(r"(?<![\w.,-])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d.,]*\d)|(?<![\w.,-])\d+\.\d+(?![\d.,]*\d)", en)), key=len, reverse=True):
        if "," in n or n not in fr:  # « 5.6 » écrit pareil en français : une version, pas un nombre
            t = re.sub(rf"(?<![\d.,]){re.escape(n)}(?![\d]|[.,]\d)", n.replace(".", "#").replace(",", milliers).replace("#", ","), t)
    return t


def main():
    compter = sys.argv[1] == "compter"
    sorte, codes, dossier = sys.argv[2:5] if compter else sys.argv[1:4]
    codes = codes.split(",")
    langues = {c: ouvrir(f"{dossier}/{c}.json") for c in codes}
    part = (0, 1) if compter else tuple(int(x) for x in sys.argv[5].split("/"))
    lots = a_faire(sorte, langues, part)
    if compter:
        print(sum(len(lot) * len(l) for lot, l in lots))
        return
    print(f"{len(lots)} lots à faire sur cette machine", flush=True)
    if not lots:
        return
    demarrer(os.environ.get("MODELE", "m.gguf"), os.environ.get("LLAMA", "./llama/llama-server"))
    debut = time.time()
    fin, neufs, refus = debut + float(sys.argv[4]) * 60, 0, []

    def essayer(paires, code, chaleur):
        """Traduit, garde ce qui passe les contrôles, rend le reste."""
        faits, reste = langues[code][0], []
        neuves = [separateurs(fr, en, t, code) for (fr, en), t in zip(paires, traduire(paires, code, chaleur) or [""] * len(paires))]
        for (fr, en), t in zip(paires, neuves):
            # deux textes différents, une seule traduction : l'un des deux a pris la place de l'autre
            jumeau = any(t2.lower() == t.lower() and e2.lower() != en.lower() for (_, e2), t2 in zip(paires, neuves))
            p = douteux(fr, en, t, code) or (jumeau and "même traduction qu'un autre texte") or None
            if p:
                reste.append((fr, en, p, t))
            else:
                faits[cle_texte(fr)] = t
        return reste

    for i, (lot, codes_lot) in enumerate(lots):
        for code in codes_lot:
            if time.time() > fin:
                break
            faits, rates = langues[code]
            manque = [x for x in lot if cle_texte(x[0]) not in faits and rates.get(cle_texte(x[0]), 0) < 2]
            try:
                reste = essayer(manque, code, 0.0)
                if reste:
                    reste = essayer([(f, e) for f, e, _, _ in reste], code, 0.4)
            except Exception as e:  # une réponse perdue ne fait pas perdre le reste
                print("souci :", code, repr(e)[:200], flush=True)
                continue
            neufs += len(manque) - len(reste)
            refus += [(code, *r) for r in reste]
            for fr, _, _, _ in reste:
                rates[cle_texte(fr)] = rates.get(cle_texte(fr), 0) + 1
            ecrire(f"{dossier}/{code}.json", faits, rates)
        m = mesures
        print(f"lot {i + 1}/{len(lots)}, {neufs} textes, {round(time.time() - debut)} s ; lus {m['lus']} à {m['lus'] / (m['lecture'] or 1):.1f}/s, "
              f"écrits {m['ecrits']} à {m['ecrits'] / (m['ecriture'] or 1):.1f}/s", flush=True)
        if time.time() > fin:
            break
    print(f"{neufs} textes de plus, {len(refus)} à refaire ou laissés au téléphone")
    for code, fr, en, p, t in refus[:40]:
        print("  -", code, p, "|", en[:80], "→", t[:80])


if __name__ == "__main__":
    main()
