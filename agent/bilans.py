"""Onglet « Passé » (28/12/2026, demande de Maxime) : le résumé de ce qui s'est VRAIMENT produit.

Chaque rendez-vous d'« À venir », une fois passé, reçoit un bloc « bilan » dans sa colonne « blocs » (aucune migration ; les
anciennes versions de l'app affichent son texte). La page n'a pas de modèle : c'est une suite de MORCEAUX choisis pour CET
événement (FORMES), dessinés par app/lib/passe/morceaux.dart.

Fiabilité : la session cherche sur le web et ouvre les pages (jamais de mémoire) ; chaque fait a sa citation et son adresse,
sur 2 sites différents ; tout nombre affiché doit être dans une preuve ; un second appel relit la page contre ses preuves. Ce qui
n'est pas prouvé est retiré, et sans preuve suffisante rien n'est écrit : nouvel essai deux jours plus tard.
Seulement avec la chaîne (recherche web sans coût), comme la vérification des dates.

Peu d'abonnement (Maxime, 28/12) : UNE recherche par événement, faite par un sous-agent Sonnet qui teste sa page ici avant de la
rendre (python3 bilans.py questions.json reponses.json) ; la relecture (Opus) se fait sur les preuves, sans refaire la recherche, et
ne renvoie que ce qu'elle change.
"""

import json
import os
import re
import unicodedata
from datetime import date, datetime, timedelta, timezone

import requests

import fiche_blocs as fb

PAR_PASSAGE = 4       # résumés écrits au plus par passage
JOURS = 60            # au-delà, un rendez-vous sans résumé n'est plus repris
_ICI = os.path.dirname(os.path.abspath(__file__))

# Forme → (nombre d'éléments minimum, maximum) ; (0, 0) : un texte, pas d'éléments. Mêmes noms que Morceau.formes.
FORMES = {"etapes": (2, 6), "liste": (1, 6), "fiche": (1, 7), "chiffres": (1, 4), "barres": (2, 6), "parts": (2, 5),
          "colonnes": (2, 3), "classement": (2, 6), "score": (2, 2), "jauge": (0, 3), "courbe": (3, 14), "texte": (0, 0),
          "citation": (0, 0), "personnes": (1, 6), "lieux": (1, 5), "alerte": (0, 0), "mots": (1, 3)}

# Mêmes noms que app/lib/passe/dessins.dart (contrôlé par test_bilans.py).
DESSINS = ("fusee tour capsule satellite planete lune eclipse soleil meteores comete etoile telescope astronaute trou_noir "
           "telephone ordinateur puce ia robot lunettes manette ecran cadenas antenne quantique voiture avion helicoptere train "
           "bateau velo drone eclair batterie reacteur eolienne panneau usine engrenage pont pilule seringue coeur adn cerveau "
           "virus microscope fiole os patte poisson feuille globe nuage cyclone seisme volcan goutte flamme thermometre montagne "
           "vote balance coupe medaille ballon echecs livre musee micro accord argent maths loupe alerte sablier calendrier").split()

VERDICTS = ["a_eu_lieu", "en_partie", "echec", "annule", "pas_encore", "change_de_date", "inconnu"]

_FORMAT = """LA PAGE
- "titre" : ce qui s'est passé, au passé, 12 mots au plus, compris par quelqu'un qui n'avait rien suivi. Pas de « Thème : … », pas de point final. Pour une loi ou une décision d'un seul pays, dis ce qu'elle change au-delà de ce pays si les sources le prouvent (« après l'Australie, un premier pays de l'Union européenne… »).
- "resume" : 1 ou 2 phrases courtes (30 mots au plus) qui AJOUTENT au titre sans le répéter : la conséquence, la limite ou le détail qui compte.
- "etiquette" : l'issue en 1 à 3 mots, 22 lettres au plus, juste pour CET événement (« Réussi », « Échec », « Accord partiel », « Disponible », « Jugement rendu », « Pas encore », « Annulé », « Bilan provisoire »…). "ton" : bon, moyen, mauvais ou neutre. Une victoire sportive, une élection, un procès, une date passée : neutre. Un drame n'est jamais « bon ».
- "date", "fin" (vide si un seul jour), "precision" ("jour" ou "mois") : les VRAIES dates, à l'heure du lieu. "lieu" : court, vide si l'événement n'a pas de lieu.
- "dessin" : le nom qui montre le mieux le SUJET, parmi : {dessins}.
- "suite" : la prochaine étape concrète et datée si possible, 1 ou 2 phrases ; vide s'il n'y en a pas. Jamais une généralité.

LES MORCEAUX (1 à 4, souvent 2 ou 3 ; 0 s'il n'y a rien de plus à dire)
Il n'y a pas de modèle par type d'événement. Demande-toi ce que le lecteur veut savoir de CET événement, puis prends la forme qui le montre d'un coup d'œil, comme si la page avait été dessinée pour lui. Chaque morceau : "forme", "titre" (court, écrit pour ce sujet ; vide si le morceau se comprend seul), et selon la forme "items" (t = nom, d = détail, v = valeur écrite avec son unité, n = la même valeur en nombre), "d" (texte ou précision), "v", "n", "min", "max", "unite", "ton" :
- etapes : un déroulé dans l'ordre (vol, journée, calendrier). items t, d, e = fait | ici (où on en est) | attente | rate.
- liste : des objectifs ou des conditions. items t, d, e = oui | non | attente | info.
- fiche : des informations nom → valeur (prix, disponibilité, palmarès, carte d'identité). items t, v.
- chiffres : 1 à 4 nombres qui parlent d'eux-mêmes (un seul = très grand). items v (avec l'unité), t = ce que c'est.
- barres : comparer 2 à 6 valeurs de même unité. items t, v, n ; "fort": true sur celle dont on parle.
- parts : un tout partagé (votes, voix, sièges, budget). items t, v, n, ton ; unite "%" pour des pourcentages. TOUTES les parts, même à 0 ; le total doit être juste.
- colonnes : 2 ou 3 côtés opposés (adopté et bloqué, avant et maintenant, confirmé et inconnu). items t, puis d ou l (2 ou 3 lignes courtes), ton.
- classement : un vrai ordre, premier en haut. items t, v ou d.
- score : deux camps face à face. items t, v, d, "fort": true sur le vainqueur.
- jauge : une valeur sur une échelle connue (magnitude, note sur 100, degrés). v, n, min, max, d ; items = repères (t, v, n).
- courbe : une évolution, 3 points au moins, dans l'ordre du temps. items t = moment, v, n.
- texte : une explication en 1 à 3 phrases (d).
- citation : une phrase marquante traduite fidèlement (d) et son auteur (v). Seulement si elle est dans une source.
- personnes : les gens au centre de l'événement. items t = nom, d = rôle.
- lieux : quand OÙ compte (visible d'où, touché où). items t, d.
- alerte : une consigne de sécurité ou une réserve vraiment importante (d, ton).
- mots : 1 à 3 mots difficiles employés dans la page. items t, d.
Aucune information répétée d'un morceau à l'autre, ni reprise du titre ou du résumé. Une forme chiffrée seulement si les vrais nombres sont dans les sources : jamais d'estimation, jamais de valeur remplie pour faire joli. Une page courte et juste vaut mieux qu'une page remplie.
Longueurs : un nom (t) 45 lettres, une valeur (v) 40, un détail (d) ou une ligne (l) 100, un texte 260, au plus.

LE FRANÇAIS : simple, pour un lycéen curieux. Phrases de 20 mots au plus. Tout mot technique est évité ou expliqué. Unités françaises, monnaie d'origine. Pas de superlatif sans auteur. Pour un drame : sobre, chiffres officiels et leur date.""".replace("{dessins}", ", ".join(DESSINS))

CONSIGNE = """Tu écris l'onglet « Passé » de NovaSTEM (application gratuite d'actualité des sciences et des technologies, en français, grand public) : pour un événement qui était annoncé dans l'onglet « À venir », tu racontes ce qui s'est VRAIMENT produit.

D'ABORD CHERCHER. Cherche sur le web et OUVRE les pages : site officiel, puis médias parus APRÈS l'événement. Jamais de mémoire, jamais d'après un simple titre, jamais d'après une annonce parue avant (elle dit ce qui était prévu, pas ce qui est arrivé).

Sans gaspiller : pars de la fiche NovaSTEM et de la source d'origine si elles sont données, puis 2 recherches et 3 ou 4 pages suffisent le plus souvent. Arrête-toi dès que deux sites indépendants racontent la même issue et que tu as les chiffres, les noms et la suite. Continue seulement s'ils se contredisent, ou s'il manque ce que le lecteur voudra savoir en premier. Dans chaque page, relève d'un coup tout ce qui peut servir, avec les phrases exactes.
Si deux sites donnent des chiffres différents : prends la source la plus proche des faits et dis de qui vient le chiffre, ou ne le donne pas.

"verdict" :
- "a_eu_lieu", "en_partie" (un objectif manqué, un accord incomplet), "echec", "annule" ;
- "pas_encore" : la date n'était qu'une estimation, ou rien ne s'est produit, et aucune nouvelle date n'est donnée. On le dit simplement ;
- "change_de_date" : l'événement est repoussé (ou la date de la carte était fausse) à une date FUTURE : la donner dans "date" et "precision" ("jour", "mois" ou "avant"), page vide ;
- "inconnu" : rien de fiable sur ce qui s'est passé. Page vide : on réessaiera.
"meme_que" : si un des « autres rendez-vous passés » donnés raconte EXACTEMENT le même événement et le couvre mieux, son numéro ; sinon -1. Le jour d'ouverture et le jour de clôture d'un même sommet = le même événement.
"revoir" : date (AAAA-MM-JJ) à laquelle il faudra réécrire la page si l'issue n'est pas définitive (bilan provisoire, vote attendu, étoile qui peut exploser…), sinon "".
"preuves" : au moins 3, tirées des pages ouvertes : "fait" (en français, avec le nombre converti si besoin), "citation" (5 à 25 mots COPIÉS de la page, dans sa langue), "nom" (du site), "url". Au moins 2 sites différents, dont un paru après l'événement. TOUT nombre, nom et date de la page doit être dans une preuve, sinon le programme retire le morceau.

""" + _FORMAT + """

Réponds uniquement avec le JSON demandé."""

CONSIGNE_RELECTURE = """Tu es le relecteur le plus exigeant de NovaSTEM. On te donne la page « Passé » d'un événement (ce qui s'est vraiment produit) et ses preuves : des phrases copiées des pages lues. Juge la page CONTRE SES PREUVES, sans refaire la recherche. N'ouvre une page ou ne cherche que si un fait IMPORTANT (l'issue, un chiffre du titre, une date) te paraît douteux, contradictoire ou mal prouvé.

Vérifie :
1. L'issue : est-elle prouvée par des pages parues APRÈS l'événement ? Ni embellie, ni noircie ?
2. Chaque nombre, nom, date et lieu : la preuve dit-elle exactement cela, avec la même base de comparaison ?
3. La page a-t-elle l'air faite pour CET événement ? Répond-elle à ce que le lecteur voudra savoir en premier ? Chaque forme est-elle la plus claire pour ce qu'elle dit ?
4. Pas de répétition, de remplissage, de mot technique non expliqué, de phrase de plus de 20 mots. Français simple et naturel.
Les « défauts mesurés » sont certains : corrige-les tous.

Réponds :
- "accord" : true si la page peut être publiée (telle quelle, ou avec tes corrections) ; false si l'essentiel n'est pas prouvé.
- "problemes" : ce que tu as trouvé, en quelques mots ; liste vide si tout est bon.
- "corrections" : SEULEMENT les champs que tu changes, avec leur nouvelle valeur entière ({} si rien). Champs possibles : verdict, titre, resume, etiquette, ton, date, fin, precision, lieu, dessin, suite, revoir, morceaux (la liste complète), preuves (seulement les preuves à AJOUTER).
Rappel des formes : etapes (e = fait, ici, attente, rate), liste (e = oui, non, attente, info), fiche (t, v), chiffres (v, t), barres et parts (t, v, n), colonnes (t, d ou l, ton), classement, score (t, v, d, fort), jauge (v, n, min, max), courbe (t, v, n), texte (d), citation (d, v), personnes (t, d), lieux (t, d), alerte (d, ton), mots (t, d).

Réponds uniquement avec le JSON demandé."""


def _objet(proprietes: dict, requis=()) -> dict:
    return {"type": "object", "properties": proprietes, "required": list(requis), "additionalProperties": False}


_S, _N = {"type": "string"}, {"type": "number"}
_TON = {"type": "string", "enum": ["bon", "moyen", "mauvais", "neutre"]}
_ITEM = _objet({"t": _S, "d": _S, "v": _S, "n": _N, "ton": _TON, "fort": {"type": "boolean"}, "l": {"type": "array", "items": _S},
                "e": {"type": "string", "enum": ["fait", "ici", "attente", "rate", "oui", "non", "info"]}})
_PAGE = {
    "titre": _S, "resume": _S, "etiquette": _S, "ton": _TON, "date": _S, "fin": _S,
    "precision": {"type": "string", "enum": ["jour", "mois", "avant"]}, "lieu": _S, "dessin": {"type": "string", "enum": DESSINS},
    "suite": _S,
    "morceaux": {"type": "array", "items": _objet({
        "forme": {"type": "string", "enum": list(FORMES)}, "titre": _S, "items": {"type": "array", "items": _ITEM}, "d": _S, "v": _S,
        "n": _N, "min": _N, "max": _N, "unite": _S, "ton": _TON}, ["forme"])},
}
_PREUVES = {"type": "array", "items": _objet({"fait": _S, "citation": _S, "nom": _S, "url": _S}, ["fait", "citation", "nom", "url"])}
_TETE = {"verdict": {"type": "string", "enum": VERDICTS}, "meme_que": {"type": "integer"}, "revoir": _S, "preuves": _PREUVES}
SCHEMA = _objet({**_TETE, **_PAGE}, [*_TETE, *_PAGE])
SCHEMA_RELECTURE = _objet({"accord": {"type": "boolean"}, "problemes": {"type": "array", "items": _S}, "corrections": _objet({**_TETE, **_PAGE})},
                          ["accord", "problemes", "corrections"])


def corriger(r: dict, relu: dict) -> dict:
    """La page après relecture : seuls les champs changés sont revenus ; les preuves s'ajoutent à celles qui existent."""
    c = {k: v for k, v in (relu.get("corrections") or {}).items() if k in SCHEMA["properties"] and v is not None}
    preuves = [*(r.get("preuves") or []), *(c.pop("preuves", None) or [])]
    return {**r, **c, "preuves": preuves, **({} if relu.get("accord") is True else {"verdict": "inconnu"})}


# ------------------------------------------------------------------ mise en forme et contrôles

_UNITES = r"(?:km/h|km|cm|mm|m|kg|t|g|h|min|s|°C|€|\$|%|GW|MW|kW|kWh|Go|To|ans?|jours?|heures?|minutes?|secondes?|millions?|milliards?)"


def propre(x) -> str:
    """Espaces insécables : « 2 700 » ne se coupe pas en fin de ligne et ne s'inverse pas dans une écriture de droite à gauche."""
    t = re.sub(r"\s+", " ", "" if x is None else str(x)).strip().replace("'", "’")
    t = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u00a0", t)
    t = re.sub(rf"(?<=\d) (?={_UNITES}(?![\w]))", "\u00a0", t)
    return re.sub(r" (?=[:;?!»%])", "\u00a0", t).replace("« ", "«\u00a0")


def _jour(x) -> date | None:
    try:
        return date.fromisoformat(str(x or "")[:10])
    except ValueError:
        return None


def _nombre(x) -> float | None:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def nombres(t) -> list[str]:
    """Comme fiche_blocs.nombres, sans sa règle « Mot 12 = nom de modèle » : elle avalait « Les 22 pays » ou « Les 43,2 milliards »,
    qui échappaient donc à la vérification. Seuls les noms collés (UX2, Shenzhou-23) sont ignorés."""
    t = unicodedata.normalize("NFKC", str(t or "").replace("²", "").replace("³", ""))
    t = re.sub(r"\b[^\W\d_][\w]*-?\d+[^\W\d_]*\b", " ", t)
    t = re.sub(r"(?<=\d) (?=\d{3}\b)", "", t)
    t = re.sub(r"(?<![\d.,])(?!0,)(\d{1,3}(?:,\d{3})+)\b", lambda m: m.group(1).replace(",", ""), t)
    return [n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", t)]


def _valeur(v: str) -> float | None:
    """« 2,7 millions » → 2700000 ; None pour une durée (« 6 min 24 s ») ou un texte à plusieurs nombres."""
    lus = nombres(v)
    if len(lus) != 1:
        return None
    mots = {"mille": 1e3, "millier": 1e3, "million": 1e6, "milliard": 1e9}
    m = re.search(r"\b(millier|mille|million|milliard)s?\b", v)
    return float(lus[0]) * (mots[m.group(1)] if m else 1)


def _site(url) -> str:
    m = re.match(r"https?://([^/\s]+)", str(url or ""))
    return re.sub(r"^www\.", "", m.group(1).lower()) if m else ""


def textes_morceau(m: dict) -> list[str]:
    r = [m.get("titre"), m.get("d"), m.get("v")]
    for i in m.get("items") or []:
        r += [i.get("t"), i.get("d"), i.get("v"), *(i.get("l") or [])]
    return [x for x in r if x]


def textes(b: dict | None) -> list[str]:
    """Tous les textes d'un bilan que l'app affiche (pour la traduction)."""
    if not b or b.get("masque"):
        return []
    r = [b.get(k) for k in ("titre", "texte", "etiquette", "lieu", "suite")]
    for m in b.get("morceaux") or []:
        r += textes_morceau(m)
    return [x for x in r if x]


def dans_blocs(blocs) -> dict | None:
    return next((b for b in blocs or [] if isinstance(b, dict) and b.get("cle") == "bilan"), None)


def avec_bilan(blocs, bilan: dict | None) -> list:
    """Le bilan d'abord (les anciennes versions l'affichent en haut), puis ce qui était prévu."""
    return ([bilan] if bilan else []) + [b for b in blocs or [] if b.get("cle") != "bilan"]


def _morceau(m: dict, al: list[str]) -> dict | None:
    """Un morceau que l'app dessinera tel quel, ou None (raison dans al)."""
    f = m.get("forme")
    if f not in FORMES:
        al.append(f"forme inconnue : {f}")
        return None
    nom = f"{f} « {m.get('titre') or ''} »"
    r = {"forme": f, **{k: propre(m.get(k)) for k in ("titre", "d", "v", "unite") if propre(m.get(k))}}
    if m.get("ton") in ("bon", "moyen", "mauvais"):
        r["ton"] = m["ton"]
    items = []
    for i in m.get("items") or []:
        x = {k: propre(i.get(k)) for k in ("t", "d", "v") if propre(i.get(k))}
        if [propre(l) for l in i.get("l") or [] if propre(l)]:
            x["l"] = [propre(l) for l in i["l"] if propre(l)][:4]
        if not x:
            continue
        if _nombre(i.get("n")) is not None:
            x["n"] = i["n"]
        if i.get("e"):
            x["e"] = i["e"]
        if i.get("ton") in ("bon", "moyen", "mauvais"):
            x["ton"] = i["ton"]
        if i.get("fort") is True:
            x["fort"] = True
        items.append(x)
    mini, maxi = FORMES[f]
    if not mini <= len(items) <= maxi:
        al.append(f"{nom} : {len(items)} élément(s), il en faut {mini} à {maxi}")
        return None
    if items:
        r["items"] = items
    if f in ("texte", "citation", "alerte") and not r.get("d"):
        al.append(f"{nom} : pas de texte")
        return None
    if f == "citation" and not r.get("v"):
        al.append(f"{nom} : auteur manquant")
        return None
    ns = [x.get("n") for x in items]
    if f in ("barres", "parts", "courbe") and (None in ns or (f != "courbe" and min(ns) < 0)):
        al.append(f"{nom} : un nombre manque (n)")
        return None
    if f == "parts":
        if not sum(ns) or (r.get("unite") == "%" and abs(sum(ns) - 100) > 1.5):
            al.append(f"{nom} : les parts font {sum(ns):g}, pas un tout")
            return None
    if f == "score" and any(not x.get("v") or not x.get("t") for x in items):
        al.append(f"{nom} : camp ou score manquant")
        return None
    if f == "chiffres" and any(not re.search(r"\d", x.get("v", "")) or not (x.get("t") or x.get("d")) for x in items):
        al.append(f"{nom} : un nombre ou son sens manque")
        return None
    if f in ("fiche",) and any(not (x.get("v") or x.get("d") or x.get("l")) for x in items):
        al.append(f"{nom} : une valeur manque")
        return None
    if f == "jauge":
        n, a, z = (_nombre(m.get(k)) for k in ("n", "min", "max"))
        a = a or 0
        if n is None or z is None or not a < z or not a <= n <= z or not r.get("v"):
            al.append(f"{nom} : valeur hors de l'échelle ou manquante")
            return None
        r.update(n=n, min=a, max=z)
    if f in ("barres", "parts", "courbe"):      # ce qui est écrit et ce qui est dessiné doivent dire la même chose
        rapports = [x["n"] / v for x in items if x["n"] and (v := _valeur(x.get("v", "")))]
        if rapports and (max(rapports) > 1.05 * min(rapports) or (r.get("unite") == "%" and not 0.95 < rapports[0] < 1.05)):
            al.append(f"{nom} : les valeurs écrites (v) et dessinées (n) ne vont pas ensemble")
            return None
    trop = [(k, x[k]) for x in items for k, l in (("t", 70), ("v", 90 if f == "fiche" else 48), ("d", 150)) if len(x.get(k, "")) > l]
    trop += [("d", r["d"])] if len(r.get("d", "")) > 330 else []
    if trop:
        al.append(f"{nom} : trop long, {trop[0][1][:60]}…")
    return r


def controler(r: dict, e: dict, aujourd_hui: date) -> tuple[dict | None, list[str], list[str]]:
    """(bilan prêt pour la base ou None, défauts qui interdisent de publier, défauts à corriger)."""
    graves, al = [], []
    preuves = [p for p in r.get("preuves") or [] if isinstance(p, dict) and _site(p.get("url")) and len(str(p.get("citation", "")).split()) >= 3]
    sites = {_site(p["url"]) for p in preuves}
    if len(sites) < 2:
        graves.append("moins de 2 sites différents dans les preuves")
    base = " ".join(f"{p.get('fait', '')} {p.get('citation', '')}" for p in preuves) + f" {r.get('date', '')} {r.get('fin', '')} "
    base += " ".join(str(e.get(k) or "") for k in ("title", "prevu", "lieu", "event_date"))
    connus = {float(n) for n in nombres(base.replace("-", " "))} | set(range(11))

    def inconnus(ts) -> list[str]:
        # espaces insécables et fines : nombres() les lit déjà comme des séparateurs de milliers
        return sorted({n for t in ts for n in nombres(t) if float(n) not in connus})

    titre, resume = propre(r.get("titre")).rstrip("."), propre(r.get("resume"))
    if not titre or not resume:
        graves.append("titre ou résumé vide")
    if len(titre) > 110 or len(titre.split()) > 18:
        al.append(f"titre trop long ({len(titre.split())} mots, 12 visés)")
    if len(resume) > 260:
        al.append(f"résumé trop long ({len(resume.split())} mots, 30 visés)")
    d, fin = _jour(r.get("date")), _jour(r.get("fin"))
    if d is None or d > aujourd_hui:
        graves.append(f"date réelle absente ou future : {r.get('date')}")
    elif fin and fin <= d:
        fin = None
    suite = propre(r.get("suite"))
    if inconnus([titre, resume, propre(r.get("etiquette"))]):
        graves.append(f"nombres du titre ou du résumé sans preuve : {inconnus([titre, resume])}")
    if suite and inconnus([suite]):
        al.append(f"« Et maintenant ? » retiré, nombres sans preuve : {inconnus([suite])}")
        suite = ""
    etiquette = propre(r.get("etiquette")).rstrip(".")
    if not etiquette or len(etiquette) > 26:
        al.append(f"étiquette absente ou trop longue : « {etiquette} »")
        etiquette = "" if len(etiquette) > 26 else etiquette
    morceaux = []
    for m in (r.get("morceaux") or [])[:5]:
        x = _morceau(m, al)
        if x is None:
            continue
        # le total calculé d'un partage, ou l'échelle d'une jauge, n'est pas affiché comme un fait
        total = {sum(i["n"] for i in x["items"])} if x["forme"] == "parts" else set()     # « le vote des 27 pays »
        sans = [n for n in inconnus(textes_morceau(x) + ([str(i["n"]) for i in x["items"]] if total else [])) if float(n) not in total]
        if sans:
            al.append(f"{x['forme']} « {x.get('titre', '')} » retiré, nombres sans preuve : {sans}")
            continue
        morceaux.append(x)
    for t in [titre, resume, suite] + [t for m in morceaux for t in textes_morceau(m)]:
        if fb.NOTE_REDACTEUR.search(t):
            al.append(f"phrase qui semble s'adresser à l'équipe, pas au lecteur : {t[:60]}")
        if fb.FORMULES_CREUSES.search(t):
            al.append(f"formule creuse : {t[:60]}")
    vus = {}
    for m in morceaux:
        for t in textes_morceau(m):
            if len(re.findall(r"[^\W\d]{3,}", t)) > 3 and t in vus:
                al.append(f"répétition : « {t[:60]} »")
            vus[t] = 1
    sources, deja = [], set()
    for p in preuves:
        if _site(p["url"]) not in deja and len(sources) < 6:
            deja.add(_site(p["url"]))
            sources.append({"nom": propre(p.get("nom")) or _site(p["url"]), "url": str(p["url"]).strip()})
    if graves:
        return None, graves, al
    b = {"cle": "bilan", "question": "Que s’est-il passé ?", "texte": resume, "titre": titre, "etiquette": etiquette,
         "ton": r.get("ton") if r.get("ton") in ("bon", "moyen", "mauvais") else "neutre", "date": d.isoformat(),
         "precision": "mois" if r.get("precision") == "mois" else "jour", "lieu": propre(r.get("lieu")),
         "dessin": r.get("dessin") if r.get("dessin") in DESSINS else "", "morceaux": morceaux, "suite": suite, "sources": sources,
         "ecrit_le": aujourd_hui.isoformat()}
    if fin:
        b["fin"] = fin.isoformat()
    revoir = _jour(r.get("revoir"))
    if revoir and aujourd_hui < revoir <= aujourd_hui + timedelta(days=JOURS):
        b["revoir"] = revoir.isoformat()
    return {k: v for k, v in b.items() if v not in ("", None)}, [], al


# ------------------------------------------------------------------ passage

def fin_de(e: dict) -> date:
    d = _jour(e.get("event_end")) or _jour(e.get("event_date"))
    if e.get("precision") == "mois":
        d = (d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    return d


def a_ecrire(cartes: list[dict], aujourd_hui: date) -> list[dict]:
    """Rendez-vous passés à résumer : ceux qui n'ont rien (le plus récent d'abord), puis les issues à revoir."""
    rangs = []
    for k, e in enumerate(cartes):
        fin, b = fin_de(e), dans_blocs(e.get("blocs"))
        connu = e.get("statut") in ("lance", "echec") or e.get("advance_id")
        if _jour(e["event_date"]) > aujourd_hui or not (fin < aujourd_hui or connu):
            continue
        if b and b.get("masque"):
            continue
        if b:
            # à revoir, ou écrit pour une ancienne date de la carte
            if (_jour(b.get("revoir")) or date.max) <= aujourd_hui or (_jour(b.get("ecrit_le")) or date.min) < _jour(e["event_date"]):
                rangs.append((1, -fin.toordinal(), k, e))
            continue
        vu = _jour(e.get("verifie_le"))
        if (aujourd_hui - fin).days > JOURS or (vu and vu > fin and (aujourd_hui - vu).days < 2):
            continue                       # cherché hier sans rien trouver de sûr
        rangs.append((0, -fin.toordinal(), k, e))
    return [x[3] for x in sorted(rangs, key=lambda x: x[:3])]


def _contenu(e: dict, autres: list[dict], fiche: dict | None, aujourd_hui: date) -> str:
    prevu = " ".join(x for x in [e.get("prevu") or ""] + [b.get("texte") or "" for b in e.get("blocs") or [] if b.get("cle") not in ("bilan", "limites")] if x)
    precision = {"mois": " (mois seulement)", "avant": " (au plus tard)"}.get(e.get("precision") or "jour", "")
    b = dans_blocs(e.get("blocs"))
    return "\n".join(x for x in [
        f"Aujourd'hui : {aujourd_hui.isoformat()}", f"Rendez-vous : {e['title']}",
        f"Date annoncée : {e['event_date']}{precision}" + (f" au {e['event_end']}" if e.get("event_end") else ""),
        f"Type : {e.get('type')} · lieu annoncé : {e.get('lieu') or 'non précisé'} · statut connu : {e.get('statut') or 'prevu'}",
        f"Ce qui était prévu : {prevu[:900]}", f"Source d'origine : {e.get('source_name') or ''} {e.get('source_url') or ''}",
        f"Fiche publiée par NovaSTEM sur cet événement (utile, mais à recouper) : {fiche['title']}. {(fiche.get('summary') or '')[:700]} "
        f"Source : {fiche.get('source_url') or ''}" if fiche else "",
        f"Page actuelle, à mettre à jour : {b.get('titre')}. {b.get('texte')}" if b else "",
        "Autres rendez-vous passés :\n" + ("\n".join(f"{k}. {x['title']} ({x['event_date']})" for k, x in enumerate(autres)) or "(aucun)"),
    ] if x)


def _fiches(db, ids: list[str]) -> dict:
    if not ids:
        return {}
    r = requests.get(db.base, headers=db.headers, timeout=30, params={"select": "id,title,summary,source_url", "id": f"in.({','.join(ids)})"})
    return {x["id"]: x for x in r.json()} if r.status_code < 300 else {}


def passage(db, client, modele_id: str, log, aujourd_hui: date | None = None) -> int:
    """Écrit les résumés des rendez-vous passés. Jamais bloquant."""
    import a_venir as av
    if not av._web_possible(client):
        return 0
    n = 0
    try:
        aujourd_hui = aujourd_hui or datetime.now(av.PARIS).date()
        r = requests.get(av._url(db), headers=db.headers, timeout=30, params={
            "select": "*", "event_date": f"gte.{(aujourd_hui - timedelta(days=JOURS + 15)).isoformat()}", "order": "event_date.asc", "limit": "400"})
        r.raise_for_status()
        cartes = [e for e in r.json() if str(e["event_date"])[:10] <= aujourd_hui.isoformat()]
        choix = a_ecrire(cartes, aujourd_hui)[:PAR_PASSAGE]
        if not choix:
            return 0
        fiches = _fiches(db, [e["advance_id"] for e in choix if e.get("advance_id")])
        voisins = {e["id"]: [x for x in cartes if x["id"] != e["id"] and not (dans_blocs(x.get("blocs")) or {}).get("masque")
                             and abs((_jour(x["event_date"]) - _jour(e["event_date"])).days) <= 21] for e in choix}
        log(f"\n✎ Passé : résumé de {len(choix)} rendez-vous…")
        masques = set()
        for e in choix:
            try:
                n += _un(db, client, modele_id, e, voisins[e["id"]], fiches.get(e.get("advance_id")), aujourd_hui, masques, log, av)
            except Exception as ex:
                log(f"  ⚠ Passé : « {e.get('title', '?')[:50]} » pas encore écrit ({ex.__class__.__name__}: {str(ex)[:60]})")
    except Exception as ex:
        log(f"  ⚠ Passé : résumés ignorés ({ex.__class__.__name__}: {str(ex)[:80]})")
    return n


def _un(db, client, modele_id, e, autres, fiche, aujourd_hui, masques, log, av) -> int:
    conso = {"in": 0, "out": 0}
    contenu = _contenu(e, autres, fiche, aujourd_hui)
    r = av._appel(client, modele_id, CONSIGNE, contenu, SCHEMA, conso, 4000, tools=av.OUTIL_WEB)
    nom, vu = e["title"][:60], {"verifie_le": datetime.now(timezone.utc).isoformat()}

    def sans_page(r) -> bool:
        """Cas où il n'y a pas de page à écrire. Vrai si c'est réglé."""
        v, k = r.get("verdict"), r.get("meme_que", -1)
        if isinstance(k, int) and 0 <= k < len(autres) and autres[k]["id"] not in masques:
            masques.add(e["id"])
            av._modifier(db, e, {**vu, "blocs": avec_bilan(e.get("blocs"), {"cle": "bilan", "masque": True, "ecrit_le": aujourd_hui.isoformat()})})
            log(f"  · Passé : « {nom} » masqué, même événement que « {autres[k]['title'][:50]} »")
            return True
        if v == "change_de_date":
            nouveau = av._date_prouvee({**r, "verdict": "change", "heure": "", "fuseau": "", "sources": [p.get("url") for p in r.get("preuves") or []]}, aujourd_hui)
            if nouveau and dans_blocs(e.get("blocs")):
                av._modifier(db, e, {"blocs": avec_bilan(e.get("blocs"), None)})
            if not nouveau or not av._changement(db, e, nouveau, "prevu", "", log):
                av._modifier(db, e, vu)
                log(f"  · Passé : « {nom} » : nouvelle date sans preuve, rien de changé")
            return True
        if v not in VERDICTS or v == "inconnu":
            av._modifier(db, e, vu)
            log(f"  · Passé : « {nom} » : rien de sûr pour l'instant, nouvel essai dans 2 jours")
            return True
        return False

    if sans_page(r):
        return 0
    _, graves, al = controler(r, e, aujourd_hui)
    a_relire = {k: r.get(k) for k in SCHEMA["required"] if k != "meme_que" and r.get(k) not in ("", None)}
    mesures = "".join(f"- {x}\n" for x in graves + al)
    relu = av._appel(client, modele_id, CONSIGNE_RELECTURE, f"Aujourd'hui : {aujourd_hui.isoformat()}\nRendez-vous : {e['title']}\n"
                     f"Ce qui était prévu : {(e.get('prevu') or '')[:400]}\n\nPage à vérifier :\n{json.dumps(a_relire, ensure_ascii=False)}\n\n"
                     f"Défauts mesurés :\n{mesures or '(aucun)'}", SCHEMA_RELECTURE, conso, 4000)
    r = corriger(r, relu)
    if sans_page(r):
        return 0
    b, graves, al = controler(r, e, aujourd_hui)
    if b is None:
        av._modifier(db, e, vu)
        log(f"  ✗ Passé : « {nom} » refusé : {' ; '.join(graves)[:160]}")
        return 0
    champs = {**vu, "blocs": avec_bilan(e.get("blocs"), b)}
    if r["verdict"] == "annule" and e.get("statut") != "annule":
        champs["statut"] = "annule"
    av._modifier(db, e, champs)
    log(f"  ✎ Passé : « {b['titre'][:70]} » ({b.get('etiquette', '')}, {', '.join(m['forme'] for m in b['morceaux']) or 'sans morceau'})"
        + (f", reste : {' ; '.join(al)[:140]}" if al else ""))
    return 1


# ------------------------------------------------------------------ essai d'une page avant de la rendre (gratuit, sans base)

def _essayer(questions: str, reponses: str) -> int:
    """python3 bilans.py relais/questions.json chaine/reponses.json : les mêmes contrôles que la publication, tout de suite.
    Évite un aller-retour complet du workflow quand une page a un défaut."""
    q, rep = (json.load(open(f, encoding="utf-8")) for f in (questions, reponses))
    lignes, mauvais = {c for c, x in q["consignes"].items() if x["consigne"] == CONSIGNE}, 0
    for x in [x for x in q["questions"] if x["consigne"] in lignes]:
        def lire(debut, fin="\n"):
            t = x["contenu"]
            return t.split(debut, 1)[1].split(fin, 1)[0].strip() if debut in t else ""
        r, nom = rep.get(x["cle"]), lire("Rendez-vous : ")
        if not r:
            print(f"? {x['cle']} {nom[:60]} : pas de réponse")
            continue
        manque = [k for k in SCHEMA["required"] if k not in r]
        if manque or r["verdict"] in ("inconnu", "change_de_date") or r["meme_que"] >= 0:
            print(f"{'✗' if manque else '·'} {x['cle']} {nom[:60]} : {'il manque ' + ', '.join(manque) if manque else r['verdict'] + ', pas de page'}")
            mauvais += bool(manque)
            continue
        e = {"title": nom, "event_date": lire("Date annoncée : ")[:10], "lieu": lire("lieu annoncé : ", " · "), "prevu": lire("Ce qui était prévu : ")}
        _, graves, al = controler(r, e, _jour(lire("Aujourd'hui : ")))
        print(f"{'✗' if graves else '!' if al else '✔'} {x['cle']} {r['titre'][:60]}" + "".join(f"\n    - {d}" for d in graves + al))
        mauvais += bool(graves or al)
    return mauvais


if __name__ == "__main__":
    import sys
    sys.exit(1 if _essayer(sys.argv[1], sys.argv[2]) else 0)
