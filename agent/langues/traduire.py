"""Robot des langues (26/12/2026) : traduit à l'avance les fiches, les rendez-vous « À venir » et les questions des jeux dans
les 18 langues autres que le français et l'anglais, avec un modèle libre (Apache 2.0) qui tourne sur une machine GitHub gratuite.
Aucune clé, aucun appel payant. Lancé par .github/workflows/langues.yml, une machine par langue.

    python traduire.py fiches es fichier.json 60     # complète fichier.json pendant 60 minutes au plus
    python traduire.py jeux es fichier.json 300      # pareil pour les questions des deux jeux
    python traduire.py compter fiches es fichier.json   # affiche le nombre de textes à traduire

Le fichier : {"textes": {repère du texte français: traduction}, "rates": {repère: essais ratés}}. Le repère est le même que dans l'appli (cleTexte,
app/lib/traductions_pretes.dart). On part de l'anglais écrit par l'agent, avec le français à côté pour lever les doutes. Une
traduction douteuse (nombre changé, texte coupé, mauvaise écriture) est refaite, puis laissée de côté : l'appli la traduit alors
elle-même sur le téléphone.
"""
import concurrent.futures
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
CHIFFRES = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹०१२३४५६७८९০১২৩৪৫৬৭৮৯", "0123456789" * 4)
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
    en = (x.get("traductions") or {}).get("en") or {}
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
        evts = [e for e in lire("upcoming_events", "*") if e.get("statut") in (None, "prevu", "reporte")]
        bruts = [list(((e.get("traductions") or {}).get("en") or {}).items()) for e in evts]
        # le titre d'abord : il dit de quoi parle le reste
        bruts = [sorted(g, key=lambda p, t=e.get("title"): p[0] != t) for g, e in zip(bruts, evts)]
        fiches = [groupe_fiche(x) for x in lire("advances", "title,summary,avant,decouverte,apres,mots,blocs,traductions")]
        return fiches[:40] + bruts + fiches[40:]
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
    return d["textes"], d.get("rates") or {}


def ecrire(chemin, faits, rates):
    json.dump({"textes": dict(faits), "rates": dict(rates)}, open(chemin, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


def a_faire(sorte, faits, rates):
    """Les groupes, réduits aux textes qui manquent (les questions se traduisent par lots). Raté deux fois : laissé au téléphone."""
    vus, res = set(faits) | {c for c, n in rates.items() if n >= 2}, []
    for g in groupes(sorte):
        l = []
        for fr, en in g:
            fr, en = str(fr or "").strip(), str(en or "").strip()
            if not fr or not en or cle_texte(fr) in vus:
                continue
            vus.add(cle_texte(fr))
            l.append((fr, en))
        if l:
            res.append(l)
    lots = []
    for g in res:
        if sorte == "jeux" and lots and len(lots[-1]) + len(g) <= 24:
            lots[-1] += g
        else:
            # une très longue fiche en plusieurs fois, sinon le modèle se perd
            for i in range(0, len(g), 24):
                lots.append(list(g[i:i + 24]))
    return lots


# ------------------------------------------------------------------ le modèle

PORT = 8099
VOIES = int(os.environ.get("VOIES", "1"))  # lots traduits en même temps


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
    if pret():  # déjà lancé pour la langue d'avant
        return
    subprocess.Popen([llama, "-m", modele, "-t", str(os.cpu_count() or 4), "-c", str(6144 * VOIES), "-np", str(VOIES), "--port", str(PORT), "--jinja", "--reasoning-budget", "0"],
                     stdout=open("srv.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(600):
        if pret():
            return
        time.sleep(1)
    raise SystemExit("le modèle ne démarre pas")


CONSIGNE = """You translate a popular-science app into {nom}. {propre}
Below is a JSON array of texts that belong together (a news item: title, summary, key figures and what they measure, questions, answers, glossary; or quiz questions with their possible answers). "en" is the text to translate, "fr" is the French original, to understand it exactly.
Rules:
- Write as a native {nom} science journalist would: natural, simple, correct sentences, the usual scientific terms. Never word for word.
- Keep every fact, name, number and date. Never add, explain or drop anything. Keep acronyms and product names.
- Write numbers, units and dates the {nom} way.
- Titles and short labels stay short, without a final period if the English has none.
Answer only with a JSON array of exactly {n} strings, the translations of the "en" texts in the same order.

{textes}"""


def traduire(lot, code, chaleur=0.0):
    nom, propre, _ = LANGUES[code]
    n = len(lot)
    textes = json.dumps([{"en": en, "fr": fr} for fr, en in lot], ensure_ascii=False, indent=0)
    schema = {"type": "array", "items": {"type": "string"}, "minItems": n, "maxItems": n}
    j = appel("/v1/chat/completions", {
        "temperature": chaleur, "max_tokens": 5000, "chat_template_kwargs": {"enable_thinking": False},
        "response_format": {"type": "json_schema", "json_schema": {"name": "t", "schema": schema}},
        "messages": [{"role": "user", "content": CONSIGNE.format(nom=nom, propre=propre, n=n, textes=textes)}]})
    try:
        r = json.loads(j["choices"][0]["message"]["content"])
    except ValueError:
        return None
    return [str(t).translate(CHIFFRES).strip() for t in r] if isinstance(r, list) and len(r) == n else None


# ------------------------------------------------------------------ les contrôles

def nombres(t):
    """Suites de chiffres, sans séparateurs : « 384,400 » et « 384 400 » sont pareils."""
    t = re.sub(r"(?<=\d)[ \u00a0\u202f.,٬٫](?=\d)", "", t.translate(CHIFFRES))
    return re.findall(r"\d+", t)


def douteux(fr, en, t, code):
    """Ce qui cloche dans une traduction, ou None."""
    if not t:
        return "vide"
    ecriture = LANGUES[code][2]
    lettres = len(re.findall(r"[^\W\d_]", en))
    if ecriture and lettres > 25 and len(re.findall(ecriture, t, re.I)) < 0.35 * len(re.findall(r"[^\W\d_]", t)):
        return "mauvaise écriture"
    if code != "ru" and code != "uk" and re.search(r"[а-яё]", t, re.I) and not re.search(r"[а-яё]", en, re.I):
        return "lettres étrangères"
    if code not in ("zh", "ja") and re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", t) and not re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", fr + en):
        return "lettres étrangères"
    if lettres > 40 and t.strip().lower() == en.lower():
        return "pas traduit"
    if lettres > 60:
        # nombre de lettres par rapport à l'anglais, selon l'écriture
        r, (bas, haut) = len(t) / len(en), (0.2, 1.0) if code in ("zh", "ja", "ko") else (0.55, 1.9)
        if not bas <= r <= haut:
            return f"longueur ({r:.2f})"
    grands = {n for n in nombres(en) if len(n) >= 2}  # les petits nombres s'écrivent parfois en lettres
    eux = set(nombres(t))
    if code in ("zh", "ja", "ko", "hi", "bn", "ur"):
        # 万, लाख… changent l'écriture des grands nombres : on ne garde que ceux qui doivent rester tels quels (jours, années, %)
        grands = set(re.findall(r"(?<![\d.,])\d{2,4}(?![\d]|[.,]\d|[ -](?:thousand|million|billion|trillion))", en))
    if grands - eux:
        return f"nombres {sorted(grands - eux)}"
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
    if sys.argv[1] == "compter":
        _, _, sorte, code, chemin = sys.argv
    else:
        _, sorte, code, chemin, minutes = sys.argv
    faits, rates = ouvrir(chemin)
    lots = a_faire(sorte, faits, rates)
    if sys.argv[1] == "compter":
        print(sum(len(l) for l in lots))
        return
    total = sum(len(l) for l in lots)
    print(f"{code} : {len(faits)} textes déjà traduits, {total} à faire en {len(lots)} lots", flush=True)
    if not lots:
        return
    demarrer(os.environ.get("MODELE", "m.gguf"), os.environ.get("LLAMA", "./llama/llama-server"))
    fin, debut, neufs, refus = time.time() + float(minutes) * 60, time.time(), 0, []

    def garder(paires, traductions):
        reste = []
        for (fr, en), t in zip(paires, traductions or [""] * len(paires)):
            t = separateurs(fr, en, t, code)
            p = douteux(fr, en, t, code)
            if p:
                reste.append((fr, en, p, t))
            else:
                faits[cle_texte(fr)] = t
        return reste

    def un_lot(lot):
        if time.time() > fin:
            return None
        try:
            reste = garder(lot, traduire(lot, code))
            if reste:
                reste = garder([(f, e) for f, e, _, _ in reste], traduire([(f, e) for f, e, _, _ in reste], code, 0.4))
            return lot, reste
        except Exception as e:  # une réponse perdue ne fait pas perdre le reste
            print("souci :", repr(e)[:200], flush=True)
            return None

    with concurrent.futures.ThreadPoolExecutor(VOIES) as voies:
        for i, r in enumerate(voies.map(un_lot, lots)):
            if r is None:
                continue
            neufs += len(r[0]) - len(r[1])
            refus += r[1]
            for fr, _, _, _ in r[1]:
                rates[cle_texte(fr)] = rates.get(cle_texte(fr), 0) + 1
            ecrire(chemin, faits, rates)
            if i % 10 == 0:
                print(f"lot {i + 1}/{len(lots)}, {neufs} textes, {round(time.time() - debut)} s", flush=True)
    print(f"{code} : {neufs} textes de plus, {len(refus)} laissés au téléphone")
    for fr, en, p, t in refus[:25]:
        print("  -", p, "|", en[:80], "→", t[:80])
    if sorte == "fiches":  # les textes qui n'existent plus partent du fichier
        utiles = {cle_texte(str(f)) for g in groupes(sorte) for f, _ in g if f}
        ecrire(chemin, {k: v for k, v in faits.items() if k in utiles}, {k: n for k, n in rates.items() if k in utiles})


if __name__ == "__main__":
    main()
