# =====================================================================
# AGENT DE COLLECTE — Application science
# ---------------------------------------------------------------------
# Lit les flux RSS, demande à Claude de trier / résumer / classer,
# puis enregistre les avancées dans Supabase.
# Lancé à la main depuis l'onglet « Actions » de GitHub.
# =====================================================================

# ------------------------- RÉGLAGES ----------------------------------
# Nombre d'articles ajoutés par exécution si on ne précise rien.
# (Dans GitHub, le champ « Nombre d'articles » du bouton Run workflow
#  remplace cette valeur.)
NOMBRE_ARTICLES_PAR_DEFAUT = 4   # 25/11 (Maxime) : 4 fiches par passage, ≈ 8 par jour
# Part des places réservée au fil Technologies (5 articles → 3 Sciences + 2 Technologies).
# Si un fil n'a pas assez d'avancées, ses places restantes reviennent à l'autre.
PART_TECH = 0.4

# Plafond de sécurité : même si on tape 500 par erreur, on s'arrête là.
PLAFOND_ARTICLES = 30

# Nombre maximum d'appels à Claude = articles demandés x ce facteur.
# Évite de dépenser trop quand beaucoup d'articles sont ignorés.
FACTEUR_APPELS_MAX = 5

# Âge maximum d'un article pour être pris en compte (en jours).
AGE_MAX_JOURS = 30

# Combien de jours de titres déjà publiés on montre à Claude
# pour détecter les doublons.
JOURS_ANTI_DOUBLONS = 30   # 04/11 : 30 jours (essai A/B)

# Présélection : avant de résumer, Claude lit en un seul appel (très bon marché)
# les titres de tous les candidats récents et les classe du plus prometteur
# (avancée majeure probable) au moins prometteur. L'agent traite ensuite les
# articles dans cet ordre : plus de chances de trouver les avancées importantes.
PRESELECTION = True
PRESELECTION_JOURS = 7       # âge max des articles présélectionnés (jours)
PRESELECTION_MAX = 250       # nombre max de titres envoyés à Claude

# Équilibre des familles (choix de Maxime, 31/10/2026) : sur les 7 derniers jours,
# une famille ne dépasse pas environ 25 % des fiches de son fil (ex. la santé dans
# Sciences). Les avancées pré-notées ou notées ★★★ et plus passent TOUJOURS.
# À note égale, la famille la moins publiée passe en premier. Pas de minimum :
# on ne publie jamais une fiche faible juste pour remplir une famille.
PLAFOND_FAMILLE = 0.25   # ancien plafond fixe (avant le 25/11), gardé pour le journal
# 25/11 (Maxime : « des avancées plus réparties selon les domaines, sauf ★★★ et plus ») :
# plafond = part équitable × MARGE_EQUILIBRE, soit ≈ 22 % en Sciences (6 domaines) et ≈ 16 %
# en Technologies (8 domaines). Les ★★★ et plus passent toujours.
MARGE_EQUILIBRE = 1.3
FAMILLES_PAR_FIL = {"science": ("space", "environment", "health", "physics", "life", "earth"),
                    "tech": ("mobile", "computing", "ai_software", "mobility", "aerospace", "energy_home",
                             "gaming", "tech_other")}


def plafond_famille(fil: str) -> float:
    return MARGE_EQUILIBRE / len(FAMILLES_PAR_FIL.get(fil) or (1,) * 4)

# Plusieurs sources pour une même avancée (choix de Maxime, 31/10, maquette 49 B1) :
# l'agent garde chaque autre média qui parle de la même avancée (nom, lien, langue, date),
# affiché dans la fiche détaillée. Au plus ce nombre d'autres sources par fiche.
MAX_AUTRES_SOURCES = 8
JOURS_EQUILIBRE = 7

# Modèles Claude disponibles et tarifs en dollars par million de tokens
# (entrée, sortie). Tarifs vérifiés en octobre 2026.
MODELES = {
    "haiku":  {"id": "claude-haiku-5-5",  "prix": (0.10, 0.50)},
    "sonnet": {"id": "claude-sonnet-5-5", "prix": (2.00, 10.00)},
}
MODELE_PAR_DEFAUT = "haiku"

# Rédaction en deux temps (03/11/2026, demande de Maxime, mise au point sur 15 tests) :
# pour chaque fiche RETENUE (≈ 5 par passage), un 2e appel réécrit titre et paragraphes
# avec une consigne dédiée à l'écriture, puis un 3e appel relit la fiche comme un
# relecteur sévère et corrige les défauts (voir redaction.py). Coût mesuré ≈ 0,003 $
# par fiche. PLAFOND_REDACTION borne le coût par passage : au-delà, les fiches gardent
# le premier jet (déjà contrôlé comme avant).
REDACTION = True
PLAFOND_REDACTION = 0.03     # $ par passage
# 04/11 : avec la réécriture, le premier appel ne fait plus que TRIER (décision, thème,
# importance, type d'étude, titre provisoire) : il n'écrit plus la fiche, qui était refaite
# ensuite (double travail). Toutes les fiches retenues sont ensuite rédigées ensemble par le
# « traitement par lot » d'Anthropic (−50 %), attente au plus ATTENTE_LOT secondes en tout ;
# au-delà, fin en appels directs (prix normal) pour ne pas retarder les fiches.
PAR_LOT = True
# Format de fiche « pyramide à questions » (plan D, choix de Maxime du 25/11, essai noté : 5,1 → 7,1/10).
# Migration 024 lancée (colonne « blocs ») : l'agent écrit les blocs
# ET les anciennes colonnes (avant / decouverte / apres), lues par les versions déjà installées de l'app.
FORMAT_BLOCS = True   # activé le 25/11 (migration 024 lancée par Maxime)
ATTENTE_LOT = 900
# Budget (décision de Maxime, 04/11/2026) : 2 € par mois au maximum pour l'agent.
# 1) Réflexion cachée de Claude coupée partout (economie.py) : ≈ 2 fois moins cher.
# 2) Garde-fou mensuel : l'agent note ce qu'il dépense (mémoire du tri, clé « _depenses »).
#    - en avance sur le budget du mois (au prorata des jours) : pas de réécriture ni
#      d'« À venir » à ce passage (fiches du premier jet seulement) ;
#    - budget du mois atteint : aucun appel à Claude jusqu'au 1er du mois suivant.
BUDGET_MOIS = 2.30           # $ ≈ 1,95 € : rythme de croisière visé (1 $ ≈ 0,85 €)
# 04/11 soir (Maxime) : plus de « mode économie » ; dépasser un peu le rythme n'est pas grave.
# Seule sécurité : au-delà de PLAFOND_SECURITE dans le mois, l'agent s'arrête jusqu'au 1er.
PLAFOND_SECURITE = 3.50      # $ ≈ 3 €
DEPENSES_DEPART = {"2026-11": 0.40}   # passages du 1er au 4/11 avant la mise en place du suivi
# Décision de Maxime (03/11) : pas de fiche sur un article illisible ou trop court (moins de
# TEXTE_MIN caractères lus) : ces fiches plafonnaient à 6-7/10. L'article n'est pas envoyé
# à Claude (aucun coût) : s'il est prometteur, il attend 3 jours qu'une source lisible
# parle du même sujet ; sinon il est écarté.
TEXTE_MIN = 1500
# Leviers 1 et 2 (05/11) : jusqu'à NB_COMPLEMENTS autres articles du même sujet sont lus
# (gratuit) et donnés au rédacteur pour compléter les faits ; il faut au total au moins
# TEXTE_RICHE caractères (article principal + compléments), sinon pas de fiche.
NB_COMPLEMENTS = 2
TEXTE_RICHE = 2500
# Essai du 05/11 : sur des articles déjà longs (5 000 caractères et plus), les autres sources
# n'amélioraient pas la fiche (8,3 contre 8,3) et ajoutaient des détails superflus : on ne les
# lit que si l'article principal fait moins de TEXTE_COMPLEMENTS caractères.
TEXTE_COMPLEMENTS = 4000
# ---------------------------------------------------------------------

import html
import json
import math
import os
import random
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

import feedparser
import requests

import economie

import notifications
import traduction
import titres
import bilan_sources
import a_venir
import redaction
import redaction_blocs
import videos
import images
from anthropic import Anthropic

from prompt import SYSTEM_PROMPT, THEMES, TECH_THEMES, build_user_message
from consignes_v3 import TRI_C
import doublons
from doublons import indices as indices_doublon   # 02/12 : « doublons » est aussi une liste locale plus bas
from sources import SOURCES, TITRES_EXCLUS

MAINTENANT = datetime.now(timezone.utc)
USER_AGENT = "Mozilla/5.0 (compatible; ApplicationScienceBot/1.0)"


# ============================ OUTILS =================================

def log(msg: str) -> None:
    print(msg, flush=True)


def lire_entier(nom_env: str, defaut: int) -> int:
    try:
        return int(str(os.environ.get(nom_env, "")).strip() or defaut)
    except ValueError:
        return defaut


def normaliser_url(url: str) -> str:
    """Retire les paramètres de suivi (utm_...) et le # final, pour repérer
    deux fois le même lien écrit différemment."""
    try:
        p = urlsplit(url.strip())
        params = [(k, v) for k, v in parse_qsl(p.query)
                  if not k.lower().startswith(("utm_", "fbclid", "gclid", "rss"))]
        chemin = p.path.rstrip("/") or "/"
        return urlunsplit(("https", p.netloc.lower().removeprefix("www."),
                           chemin, urlencode(params), ""))
    except Exception:
        return url.strip()


def nettoyer_texte(brut: str, max_len: int = 1500) -> str:
    texte = re.sub(r"<[^>]+>", " ", brut or "")
    texte = html.unescape(texte)
    texte = re.sub(r"\s+", " ", texte).strip()
    return texte[:max_len]


def date_article(entree) -> datetime:
    """Date du flux si elle existe et est plausible, sinon maintenant.
    (published_at ne doit jamais être vide.)"""
    for champ in ("published_parsed", "updated_parsed"):
        t = entree.get(champ)
        if t:
            try:
                d = datetime(*t[:6], tzinfo=timezone.utc)
                if d <= MAINTENANT + timedelta(hours=12):
                    # 30/11 soir (suivi qualité) : un flux daté de quelques heures dans le futur (SLAC : 20h45 UTC
                    # pour un article lu à 17h36) plaçait la fiche au-dessus des autres : on la ramène à maintenant
                    return min(d, MAINTENANT)
            except Exception:
                pass
    return MAINTENANT


def mots_cles(titre: str) -> set[str]:
    return {m for m in re.findall(r"[a-zà-ÿ0-9]+", titre.lower()) if len(m) > 3}


def titres_proches(a: str, b: str) -> bool:
    """Comparaison simple et gratuite de deux titres d'origine."""
    ka, kb = mots_cles(a), mots_cles(b)
    if not ka or not kb:
        return False
    return len(ka & kb) / min(len(ka), len(kb)) >= 0.7


# =========================== SUPABASE ================================

class Supabase:
    def __init__(self, url: str, cle: str):
        self.base = url.rstrip("/") + "/rest/v1/advances"
        self.base_vus = url.rstrip("/") + "/rest/v1/seen_urls"
        self.memoire_ok = True
        self.headers = {"apikey": cle, "Content-Type": "application/json"}
        # Anciennes clés (JWT, commencent par eyJ) : il faut aussi ce champ.
        if cle.startswith("eyJ"):
            self.headers["Authorization"] = f"Bearer {cle}"

    def urls_connues(self) -> set[str]:
        depuis = (MAINTENANT - timedelta(days=AGE_MAX_JOURS + 60)).isoformat()
        lignes = self._toutes_les_lignes(self.base, {
            "select": "source_url", "created_at": f"gte.{depuis}", "order": "source_url.asc"})
        return {normaliser_url(x["source_url"]) for x in lignes}

    def _toutes_les_lignes(self, base: str, params: dict, maxi: int = 50000) -> list:
        """Supabase renvoie au plus 1 000 lignes par appel, même avec un « limit » plus grand :
        on lit donc par pages de 1 000 (08/12 : sans cela, au-delà de 1 000 lignes, des liens
        connus ou déjà écartés étaient oubliés et pouvaient être rejugés, donc repayés)."""
        lignes, debut = [], 0
        while True:
            r = requests.get(base, headers=self.headers, timeout=30,
                             params=dict(params, offset=str(debut), limit="1000"))
            r.raise_for_status()
            page = r.json()
            if not page:          # page vide = fin (marche même si Supabase plafonne sous 1 000)
                break
            lignes += page
            debut += len(page)
            if debut >= maxi:
                log(f"⚠ Lecture arrêtée à {maxi} lignes : la liste est peut-être incomplète")
                break
        return lignes

    def urls_deja_ecartees(self) -> set[str]:
        """Liens déjà jugés « pas une avancée » / doublon / refusés : on ne
        repaie pas Claude pour eux. Si la table n'existe pas, on continue."""
        try:
            # Seulement les liens récents : l'agent ignore de toute façon les articles de plus de
            # AGE_MAX_JOURS jours (même fenêtre que urls_connues).
            depuis = (MAINTENANT - timedelta(days=AGE_MAX_JOURS + 60)).isoformat()
            lignes = self._toutes_les_lignes(self.base_vus, {
                "select": "url", "seen_at": f"gte.{depuis}", "order": "url.asc"})
            # Comparés sous la même forme que les liens des flux (18/11 : les fiches supprimées par
            # l'administrateur sont notées avec leur adresse brute, www. ou / final compris).
            log(f"Mémoire : {len(lignes)} liens déjà écartés")
            return {normaliser_url(x["url"]) for x in lignes}
        except Exception as ex:
            self.memoire_ok = False
            log(f"⚠ Mémoire des articles écartés indisponible ({ex.__class__.__name__}) : "
                f"as-tu créé la table seen_urls ?")
            return set()

    def marquer_ecarte(self, url: str, raison: str) -> None:
        if not self.memoire_ok:
            return
        try:
            h = dict(self.headers, Prefer="resolution=ignore-duplicates,return=minimal")
            requests.post(self.base_vus, headers=h, timeout=30,
                          json={"url": normaliser_url(url), "reason": raison})
        except Exception:
            pass

    def sujets_recents(self, feed: str) -> list[str]:
        depuis = (MAINTENANT - timedelta(days=JOURS_ANTI_DOUBLONS)).isoformat()
        r = requests.get(self.base, headers=self.headers, timeout=30, params={
            "select": "title,summary,decouverte,source_name", "created_at": f"gte.{depuis}", "feed": f"eq.{feed}",
            "order": "created_at.desc", "limit": "300"})
        if r.status_code == 400 and "feed" in r.text:
            raise RuntimeError("colonne « feed » absente : lance d'abord "
                               "database/migration_002_tech_photos.sql dans Supabase")
        r.raise_for_status()
        sujets = []
        for x in r.json():
            FICHES_DEJA.append(x)                  # pour l'anti-doublon gratuit (doublons.py)
            if REDACTION:   # liste « déjà publié » avec source et indices d'identité (essai A/B, 04/11)
                ident = " ".join((x.get("decouverte") or x.get("summary") or "").split()[:30])
                sujets.append(f"{x['title']} — source : {x.get('source_name', '')} — {ident}…")
            else:
                debut = " ".join((x.get("summary") or "").split()[:14])
                sujets.append(f"{x['title']} — {debut}…")
        return sujets

    def fiches_recentes(self) -> list[dict]:
        """Fiches des JOURS_ANTI_DOUBLONS derniers jours (pour leur ajouter une source)."""
        try:
            depuis = (MAINTENANT - timedelta(days=JOURS_ANTI_DOUBLONS)).isoformat()
            r = requests.get(self.base, headers=self.headers, timeout=30, params={
                "select": "id,title,source_name,source_url,autres_sources", "created_at": f"gte.{depuis}",
                "limit": "2000"})
            r.raise_for_status()
            return r.json()
        except Exception:
            return []                       # colonne absente (migration 007) ou panne : tant pis

    def ajouter_source(self, fiche: dict, source: dict) -> bool:
        """Ajoute une source (même avancée, autre média) à une fiche déjà publiée."""
        deja = fiche.get("autres_sources") or []
        if source["nom"] == fiche.get("source_name") or source["url"] == fiche.get("source_url") \
                or any(s.get("nom") == source["nom"] or s.get("url") == source["url"] for s in deja) \
                or len(deja) >= MAX_AUTRES_SOURCES:
            return False
        fiche["autres_sources"] = deja + [source]
        try:
            r = requests.patch(self.base, headers=dict(self.headers, Prefer="return=minimal"), timeout=30,
                               params={"id": f"eq.{fiche['id']}"}, json={"autres_sources": fiche["autres_sources"]})
            return r.status_code < 300
        except Exception:
            return False

    def familles_recentes(self) -> dict[tuple[str, str], int] | None:
        """Nombre de fiches par (fil, famille) sur les JOURS_EQUILIBRE derniers jours."""
        try:
            depuis = (MAINTENANT - timedelta(days=JOURS_EQUILIBRE)).isoformat()
            r = requests.get(self.base, headers=self.headers, timeout=30, params={
                "select": "feed,family", "created_at": f"gte.{depuis}", "limit": "2000"})
            r.raise_for_status()
            compte = {}
            for x in r.json():
                k = (x.get("feed") or "science", x.get("family") or "other")
                compte[k] = compte.get(k, 0) + 1
            return compte
        except Exception as ex:
            log(f"⚠ Équilibre des familles indisponible ({ex.__class__.__name__}) : pas de plafond ce passage.")
            return None

    def corriger_credits(self) -> int:
        """Corrige les crédits d'image déjà enregistrés avec une parenthèse orpheline."""
        r = requests.get(self.base, headers=self.headers, timeout=30, params={
            "select": "id,image_credit,published_at", "image_credit": "like.*)", "limit": "500"})
        r.raise_for_status()
        n = 0
        for x in r.json():
            propre = nettoyer_credit(x["image_credit"])
            # Ancien bogue PLOS : « (Oct ) » au lieu de l'année → année de publication
            an = (x.get("published_at") or "")[:4]
            propre = re.sub(r"\((?:[A-Za-zéû]{3,9}\.?\s*)\)", f"({an})" if an.isdigit() else "", propre)
            propre = re.sub(r"\s+,", ",", propre)
            if propre != x["image_credit"]:
                requests.patch(self.base, headers=dict(self.headers, Prefer="return=minimal"),
                               params={"id": f"eq.{x['id']}"}, json={"image_credit": propre}, timeout=30)
                n += 1
        return n

    def inserer(self, ligne: dict) -> str:
        """Renvoie 'ok', 'doublon' ou lève une erreur. En cas de succès, ajoute à
        `ligne` son identifiant et sa famille (calculée par la base), utiles
        pour les notifications."""
        h = dict(self.headers, Prefer="return=representation")
        envoi = {k: v for k, v in ligne.items() if not k.startswith("_")}   # _qualite… : pas pour la base
        for _ in range(4):
            r = requests.post(self.base, headers=h, json=envoi, timeout=30, params={"select": "id,family"})
            if r.status_code != 400:
                break
            if "blocs" in r.text and "blocs" in envoi:
                print("⚠ Colonne blocs absente (lancer database/migration_024_blocs.sql).", flush=True)
                envoi.pop("blocs")
            elif "autres_sources" in r.text and "autres_sources" in envoi:
                # Migration 007 pas encore lancée : fiche enregistrée sans ses autres sources.
                print("⚠ Colonne autres_sources absente (lancer database/migration_007_familles_elargies.sql).", flush=True)
                envoi.pop("autres_sources")
            elif "column" in r.text and any(c in r.text for c in COLONNES_005 if c in envoi):
                # Migration 005 pas encore lancée : on enregistre sans les nouvelles colonnes.
                print("⚠ Colonnes du nouveau résumé absentes (lancer database/migration_005_resume.sql) : "
                      "fiche enregistrée avec son résumé d'un seul tenant.", flush=True)
                envoi = {k: v for k, v in envoi.items() if k not in COLONNES_005}
            elif "advances_theme_check" in r.text and envoi.get("theme") in THEME_DE_SECOURS:
                # Migration 007 pas encore lancée : thème d'avant l'élargissement des familles.
                print("⚠ Nouveaux thèmes refusés par la base (lancer database/migration_007_familles_elargies.sql) : "
                      f"{envoi['theme']} → {THEME_DE_SECOURS[envoi['theme']]}", flush=True)
                envoi["theme"] = ligne["theme"] = THEME_DE_SECOURS[envoi["theme"]]
            else:
                break
        if r.status_code == 409:
            return "doublon"
        if r.status_code >= 300:
            raise RuntimeError(f"Supabase {r.status_code} : {r.text[:200]}")
        try:
            cree = r.json()[0]
            ligne["id"], ligne["family"] = cree.get("id"), cree.get("family")
        except Exception:
            pass
        return "ok"


# 26/11/2026 (Maxime) : copie privée du texte source de chaque fiche publiée, jointe au passage sur GitHub
# (artefact « sources-du-passage », gardé 7 jours, jamais publié). Le suivi qualité y vérifie l'exactitude.
DOSSIER_SOURCES_SUIVI = "sources_suivi"


def garder_source(art: dict, ligne: dict) -> None:
    try:
        os.makedirs(DOSSIER_SOURCES_SUIVI, exist_ok=True)
        nom = re.sub(r"[^a-zA-Z0-9-]", "", str(ligne.get("id") or "")) or str(abs(hash(art.get("url", ""))))
        with open(os.path.join(DOSSIER_SOURCES_SUIVI, f"{nom}.json"), "w", encoding="utf-8") as f:
            json.dump({"id": ligne.get("id"), "titre": ligne.get("title"), "source_url": art.get("url"),
                       "source_name": art.get("source_name"),
                       "texte": (art.get("texte_long") or art.get("text") or "")[:20000]}, f, ensure_ascii=False)
    except Exception:
        pass                                   # jamais bloquant


RETENUS_PASSAGE: dict = {}     # 02/12 : articles retenus pendant ce passage (anti-doublon interne, gratuit)


# ============================ FLUX RSS ===============================

def image_libre(entree) -> str:
    """Adresse de l'image d'un article (seulement appelée pour les sources
    dont les images sont libres de droits). Chaîne vide si aucune."""
    candidats = []
    for m in entree.get("media_content", []) or []:
        if (m.get("medium") == "image" or str(m.get("type", "")).startswith("image/")
                or re.search(r"\.(jpe?g|png|webp)(\?|$)", m.get("url", ""), re.I)):
            candidats.append(m.get("url", ""))
    for m in entree.get("media_thumbnail", []) or []:
        candidats.append(m.get("url", ""))
    for l in entree.get("links", []) or []:
        if l.get("rel") == "enclosure" and str(l.get("type", "")).startswith("image/"):
            candidats.append(l.get("href", ""))
    contenu = " ".join(c.get("value", "") for c in entree.get("content", []) or [])
    contenu += " " + (entree.get("summary") or "")
    m = re.search(r'<img[^>]+src="([^"]+)"', contenu)
    if m:
        candidats.append(html.unescape(m.group(1)))
    for url in candidats:
        if url and url.startswith("https://"):
            return url
    return ""


def lire_sources(urls_connues: set[str], feed: str) -> tuple[list[dict], list[str]]:
    """Lit les sources d'un fil et renvoie les articles candidats,
    en alternant entre les sources pour varier chaque exécution."""
    par_source, pannes = [], []

    sources = [s for s in SOURCES if s.get("feed", "science") == feed]
    random.shuffle(sources)  # ordre différent à chaque exécution

    for src in sources:
        # Âge maximum : réglage général, ou « age_max » pour une source qui publie peu
        limite_age = MAINTENANT - timedelta(days=src.get("age_max", AGE_MAX_JOURS))
        try:
            r = requests.get(src["url"], timeout=30,
                             headers={"User-Agent": USER_AGENT})
            r.raise_for_status()
            flux = feedparser.parse(r.content)
            articles = []
            for e in flux.entries:
                lien = (e.get("link") or "").strip()
                titre = nettoyer_texte(e.get("title", ""), 300)
                if not lien or not titre:
                    continue
                if normaliser_url(lien) in urls_connues:
                    continue
                if any(x.lower() in titre.lower() for x in TITRES_EXCLUS):
                    continue
                d = date_article(e)
                if d < limite_age:
                    continue
                texte = nettoyer_texte(e.get("summary") or e.get("description") or "")
                image, credit = "", ""
                if src.get("photo"):
                    image = image_libre(e)
                    credit = src["photo"] if image else ""
                articles.append({"source_name": src["name"], "url": lien, "fil_source": feed,
                                 "title": titre, "text": texte or titre,
                                 "published_at": d, "image_url": image,
                                 "image_credit": credit, "photo": src.get("photo"),
                                 "credit_page": bool(src.get("credit_page")),
                                 "credit_mode": src.get("credit_mode", ""),
                                 "image_motif": src.get("image_motif", ""),
                                 "credit_requis": src.get("credit_requis", "")})
            articles.sort(key=lambda a: a["published_at"], reverse=True)
            log(f"  • {src['name']} : {len(flux.entries)} dans le flux, "
                f"{len(articles)} nouveaux")
            par_source.append(articles)
        except Exception as ex:
            log(f"  ⚠ {src['name']} : source injoignable ({ex.__class__.__name__})")
            pannes.append(src["name"])

    # Alternance : 1er de chaque source, puis 2e de chaque source, etc.
    candidats, vus = [], []
    for i in range(max((len(a) for a in par_source), default=0)):
        for articles in par_source:
            if i < len(articles):
                a = articles[i]
                # Doublon évident entre deux sources dans ce même lot : gratuit à repérer
                if any(titres_proches(a["title"], t) for t in vus):
                    continue
                vus.append(a["title"])
                candidats.append(a)
    return candidats, pannes


# Crédits d'agences photo : ces images ne sont jamais libres, même sur un site libre.
AGENCES = re.compile(r"Getty|Shutterstock|iStock|AP Photo|Associated Press|Reuters|AFP|Alamy",
                     re.I)


def nettoyer_credit(c: str) -> str:
    """Retire les parenthèses orphelines lues sur la page (ex. « ESO/GRAVITY collaboration) »)."""
    c = re.sub(r"\s+", " ", c or "").strip(" ,;")
    while c.endswith(")") and c.count(")") > c.count("("):
        c = c[:-1].rstrip(" ,;")
    while c.startswith("(") and c.count("(") > c.count(")"):
        c = c[1:].lstrip()
    return c


def completer_image(art: dict) -> None:
    """Pour un article retenu d'une source aux images libres : ouvre la page
    de l'article pour trouver l'image principale (si le flux n'en donne pas),
    lire le crédit exact (ESO), et renoncer à l'image si elle vient d'une agence."""
    if not art.get("photo"):
        return
    try:
        r = requests.get(art["url"], timeout=20, headers={"User-Agent": USER_AGENT})
        page = r.text[:600000] if r.ok else ""
    except Exception:
        page = ""
    if not art.get("image_url") and page:
        m = (re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', page)
             or re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image', page))
        if m and html.unescape(m.group(1)).startswith("https://"):
            art["image_url"] = html.unescape(m.group(1))
    if not art.get("image_url"):
        art["image_credit"] = ""
        return
    credit = art["photo"]
    if art.get("credit_mode") in ("plos", "citation"):
        # Figures dessinées avec BioRender : licence contestée → pas d'image.
        if not page or re.search(r"biorender", page, re.I):
            log("    (image ignorée : page illisible ou figure BioRender)")
            art["image_url"], art["image_credit"] = "", ""
            return
        def meta(nom):
            m = re.search(r'<meta[^>]+name=["\']' + nom + r'["\'][^>]+content=["\']([^"\']+)', page)
            return html.unescape(m.group(1)).strip() if m else ""
        auteur = meta("citation_author")
        nom_famille = auteur.split(",")[0].split()[-1] if auteur else ""
        revue = meta("citation_journal_title") or art["source_name"]
        # La date peut être « 2026/10/16 » ou « Oct 16, 2026 » : on cherche l'année (4 chiffres).
        m_an = re.search(r"\b(19|20)\d{2}\b", meta("citation_date") or meta("citation_publication_date"))
        annee = m_an.group(0) if m_an else ""
        credit = (f"Image : {nom_famille + ' et al., ' if nom_famille else ''}{revue}"
                  f"{' (' + annee + ')' if annee else ''}, CC BY 4.0")
    elif art.get("credit_page") and page:
        m = re.search(r"Credit:\s*(?:<[^>]+>\s*)*([^<]{2,150})", page)
        if m:
            credit = "Image : " + nettoyer_credit(html.unescape(m.group(1)))
        else:
            credit = "Image : " + credit
    # L'image doit avoir la forme attendue (ex. une figure de l'article, pas un logo)
    if art.get("image_motif") and not re.search(art["image_motif"], art.get("image_url", "")):
        log("    (image ignorée : ce n'est pas une figure de l'article)")
        art["image_url"], art["image_credit"] = "", ""
        return
    # Le crédit doit nommer l'institution dont la licence est vérifiée (ex. NRAO) ;
    # sinon l'image peut appartenir à quelqu'un d'autre.
    if art.get("credit_requis") and art["credit_requis"].lower() not in credit.lower():
        log(f"    (image ignorée : crédit sans « {art['credit_requis']} »)")
        art["image_url"], art["image_credit"] = "", ""
        return
    # Contrôle agence photo autour de l'image dans la page, et dans le crédit
    fichier = art["image_url"].split("/")[-1].split("?")[0]
    i = page.find(fichier) if fichier else -1
    voisinage = page[max(0, i - 400): i + 800] if i >= 0 else ""
    if AGENCES.search(credit) or AGENCES.search(voisinage):
        log(f"    (image ignorée : crédit d'agence photo)")
        art["image_url"], art["image_credit"] = "", ""
        return
    art["image_credit"] = credit


# ============================ FAMILLES ===============================
# Même calcul que la base (fonction set_family, migration 002).
FAMILLES_THEMES = {
    "space": ("space", "astronomy"),
    "environment": ("environment", "climate", "ocean", "agriculture"),
    "health": ("health", "medicine", "neuroscience"),
    "technology": ("technology", "ai", "robotics", "energy", "transportation"),
    "physics": ("physics", "quantum", "chemistry", "materials", "mathematics"),
    "life": ("biology", "genetics"),
    "earth": ("geology", "paleontology", "archaeology"),
    "other": ("psychology", "society", "other"),
    "mobile": ("smartphones", "wearables", "gadgets", "cameras"),
    "computing": ("computers", "chips"),
    "ai_software": ("ai_products", "software", "cybersecurity"),
    "mobility": ("cars", "drones", "trains", "ships"),
    "aerospace": ("rockets", "aircraft", "satellites", "defense"),
    "energy_home": ("batteries", "solar", "nuclear", "smart_home"),
    "gaming": ("consoles", "video_games", "vr"),
    "tech_other": ("manufacturing", "construction", "agritech", "tech_other"),
}
FAMILLE_DU_THEME = {t: f for f, ts in FAMILLES_THEMES.items() for t in ts}

# Langue de chaque source (affichée dans la liste des sources d'une fiche) ; par défaut l'anglais.
SOURCES_FR = {"CNRS Le journal", "Inserm", "Futura Sciences", "Sciences et Avenir", "Le Monde Sciences",
              "Observatoire de Paris", "Pour la Science", "Techno-Science.net", "Ciel & Espace", "Presse-citron",
              "Journal du Geek", "Les Numériques", "Clubic", "Siècle Digital", "L'Usine Nouvelle",
              "L'Usine Digitale", "Gamekult"}
SOURCES_ES = {"El País Ciencia"}


def langue_source(nom: str) -> str:
    return "fr" if nom in SOURCES_FR else "es" if nom in SOURCES_ES else "en"


def fiche_source(a: dict) -> dict:
    """Une autre source d'une avancée : {nom, url, langue, date}."""
    d = a.get("published_at")
    return {"nom": a["source_name"], "url": a["url"], "langue": langue_source(a["source_name"]),
            "date": d.date().isoformat() if hasattr(d, "date") else ""}


def autres_sources_de(principal: dict, membres: list[dict]) -> list[dict]:
    """Autres médias du même sujet (une entrée par média, sans la source principale)."""
    vus, res = {principal["source_name"]}, []
    for m in sorted(membres, key=lambda m: m.get("published_at") or MAINTENANT):
        if m["source_name"] in vus or m["url"] == principal["url"]:
            continue
        vus.add(m["source_name"])
        res.append(fiche_source(m))
    return res[:MAX_AUTRES_SOURCES]
# Thèmes ajoutés le 31/10 (migration 007) → thème d'avant, si la base ne les connaît pas encore.
THEME_DE_SECOURS = {"psychology": "other", "society": "other", "cameras": "gadgets", "trains": "cars",
                    "ships": "cars", "defense": "aircraft", "nuclear": "solar", "manufacturing": "tech_other",
                    "construction": "tech_other", "agritech": "tech_other"}
FAMILLES_TEXTE = ("Sciences : space (espace, astronomie), environment (environnement, climat, océans, "
                  "agriculture), health (santé, médecine, cerveau), "
                  "physics (physique, chimie, matériaux, maths), life (biologie, génétique, animaux, plantes), "
                  "earth (géologie, fossiles, archéologie, origines humaines et sociétés du passé ; la psychologie et le comportement vont dans health). "
                  "Technologies : mobile (smartphones, objets, appareils photo), "
                  "computing (ordinateurs, puces), ai_software (IA, logiciels, cybersécurité), mobility (voitures, "
                  "drones, trains, bateaux), aerospace (fusées, avions, satellites, défense), energy_home (batteries, "
                  "solaire, nucléaire, maison), gaming (jeux vidéo, consoles, VR), tech_other (impression 3D, usines, "
                  "bâtiment, agriculture et alimentation de demain).")


class Equilibre:
    """Part de chaque famille dans son fil sur les JOURS_EQUILIBRE derniers jours."""

    def __init__(self, compte: dict[tuple[str, str], int] | None):
        self.actif = compte is not None
        self.compte = dict(compte or {})

    def total(self, fil: str) -> int:
        return sum(n for (f, _), n in self.compte.items() if f == fil)

    def part(self, fil: str, famille: str | None) -> float:
        if not famille:
            return 0.0
        return self.compte.get((fil, famille), 0) / max(1, self.total(fil))

    def trop(self, fil: str, famille: str | None) -> bool:
        """Vrai si une fiche de plus dépasserait le plafond (au moins 2 fiches permises)."""
        if not self.actif or not famille:
            return False
        permis = max(2, math.ceil(plafond_famille(fil) * (self.total(fil) + 1)))
        return self.compte.get((fil, famille), 0) >= permis

    def ajouter(self, fil: str, famille: str | None) -> None:
        if famille:
            self.compte[(fil, famille)] = self.compte.get((fil, famille), 0) + 1

    def resume(self, fil: str) -> str:
        t = self.total(fil)
        lignes = sorted(((n, f) for (fl, f), n in self.compte.items() if fl == fil), reverse=True)
        return ", ".join(f"{f} {round(100 * n / max(1, t))} %" for n, f in lignes) or "aucune fiche"


# ============================= CLAUDE ================================

def extraire_json(texte: str) -> dict | None:
    if not texte:
        return None
    texte = texte.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
    debut, fin = texte.find("{"), texte.rfind("}")
    if debut == -1 or fin <= debut:
        return None
    try:
        return json.loads(texte[debut:fin + 1])
    except json.JSONDecodeError:
        return None


TYPES_ETUDE = {
    "science": ["essai_clinique", "humain", "animal", "cellules", "laboratoire", "simulation",
                "observation", "terrain", "donnees"],
    "tech": ["en_vente", "annonce", "demonstration", "prototype", "mise_a_jour"],
}


def _fiche(themes: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "avant": {"type": "string"},
            "decouverte": {"type": "string"},
            "apres": {"type": "string"},
            "mots": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {"mot": {"type": "string"}, "definition": {"type": "string"}},
                    "required": ["mot", "definition"],
                    "additionalProperties": False,
                },
            },
            "type_etude": {"type": "string", "enum": TYPES_ETUDE["science"] + TYPES_ETUDE["tech"]},
            "theme": {"type": "string", "enum": themes},
            "importance": {"type": "integer", "enum": [1, 2, 3, 4, 5]},
        },
        "required": ["title", "avant", "decouverte", "apres", "mots", "type_etude", "theme", "importance"],
        "additionalProperties": False,
    }


# Format de réponse imposé à Claude : l'API garantit un JSON valide.
SCHEMA_REPONSE = {
    "type": "object",
    "properties": {
        "decision": {"type": "string", "enum": ["science", "tech", "both", "none",
                                                "undetermined", "duplicate"]},
        "duplicate_of": {"type": "string"},
        "explanation": {"type": "string"},
        "science": _fiche(THEMES),
        "tech": _fiche(TECH_THEMES),
    },
    "required": ["decision", "duplicate_of", "explanation", "science", "tech"],
    "additionalProperties": False,
}

# Le long document de classification est mis en cache par l'API :
# payé en entier au 1er appel, puis environ 10 fois moins cher ensuite.
# Consigne du tri : version C (consignes_v3.py). Essai A/B du 04/11 : B attrape 5 doublons sur 5
# contre 3 pour l'ancienne. Essai B/C : mêmes 17 décisions, mais C est 1/3 plus courte, écarte les
# étapes industrielles ordinaires et reçoit moins de fausses alertes. L'ancienne reste pour REDACTION = False.
FICHES_DEJA: list[dict] = []          # fiches publiées des 30 derniers jours (+ celles du passage)
SUJETS_PASSAGE: list[str] = []        # fiches retenues pendant ce passage (hors cache)
doublons.STRICT = True                # alertes « doublon probable » sans les noms trop courants (version C)
SYSTEME = [{"type": "text", "text": TRI_C if REDACTION else SYSTEM_PROMPT,
            "cache_control": {"type": "ephemeral"}}]


SCHEMA_PRESELECTION = {
    "type": "object",
    "properties": {"ordre": {"type": "array", "items": {"type": "integer"}}},
    "required": ["ordre"],
    "additionalProperties": False,
}

CONSIGNE_PRESELECTION = """Tu tries des titres d'articles pour une application qui présente les avancées scientifiques et technologiques les plus importantes du moment.

On te donne une liste numérotée (titre, source, début du texte). Renvoie dans "ordre" les numéros des articles qui ont une chance réelle d'être une VRAIE avancée, du plus important au moins important, en mettant en tête ceux qui pourraient valoir 4 ou 5 sur 5 :
- première mondiale, découverte majeure, résultat qui change la compréhension d'un domaine ;
- traitement ou vaccin validé chez l'humain, essai clinique de phase avancée réussi ;
- produit technologique majeur réellement annoncé ou sorti (nouvelle génération de puce, de téléphone, de modèle d'IA, de lanceur, de véhicule…) avec des nouveautés mesurables ;
- record mesurable, mission spatiale réussie, percée en énergie ou en informatique quantique.
Mets plus bas les études incrémentales, très spécialisées ou seulement chez l'animal/en simulation.
DOUBLONS : n'inclus PAS un article dont le sujet est déjà dans la liste « Déjà publié » (même découverte ou même produit, même formulé autrement), et si plusieurs articles de la liste parlent du même sujet, garde seulement le plus complet (de préférence la source d'origine : l'université, le laboratoire, l'agence ou l'entreprise qui annonce son propre résultat). N'inclus PAS : actualités sans avancée (politique, finances, procès, nominations, rumeurs, promos, tests de produits, tutoriels, opinions, rubriques récurrentes). Sois exigeant face aux titres racoleurs. Garde au maximum {k} numéros."""


STATS: dict = {}   # chiffres du passage, pour les annotations


def preselectionner(client, modele_id, candidats: list[dict], k: int,
                    deja: list[str] | None = None) -> tuple[list[dict], dict]:
    """Classe les candidats récents par importance probable (un seul appel bon marché).
    En cas de souci, renvoie la liste d'origine : la présélection n'est jamais bloquante."""
    conso = {"in": 0, "out": 0, "cache_w": 0, "cache_r": 0}
    limite = MAINTENANT - timedelta(days=PRESELECTION_JOURS)
    # (les sources aux photos libres, qui publient peu, gardent leur propre limite d'âge)
    pool = [a for a in candidats
            if a["published_at"] >= limite or a.get("photo")][:PRESELECTION_MAX]
    if len(pool) <= 3:
        return candidats, conso
    lignes = []
    for i, a in enumerate(pool):
        debut = " ".join(a["text"].split()[:30])
        lignes.append(f"{i}. {a['title'][:160]} [{a['source_name']}] — {debut}")
    try:
        rep = client.messages.create(
            model=modele_id,
            max_tokens=1500,
            system=CONSIGNE_PRESELECTION.replace("{k}", str(k)),
            messages=[{"role": "user", "content":
                       "Déjà publié ces derniers jours (titres) :\n"
                       + ("\n".join(f"- {t.split(' — ')[0]}" for t in (deja or [])[:150]) or "(rien)")
                       + "\n\nArticles à trier :\n" + "\n".join(lignes)}],
            output_config={"format": {"type": "json_schema", "schema": SCHEMA_PRESELECTION}, "effort": economie.EFFORT_TRI},
            **economie.PARAMS_TRI,
        )
        u = rep.usage
        conso["in"], conso["out"] = u.input_tokens or 0, u.output_tokens or 0
        texte = "".join(b.text for b in rep.content if getattr(b, "type", "") == "text")
        ordre = (extraire_json(texte) or {}).get("ordre", [])
    except Exception as ex:
        log(f"⚠ Présélection impossible ({ex.__class__.__name__}) : ordre habituel.")
        return candidats, conso
    choisis, vus = [], set()
    for i in ordre:
        if isinstance(i, int) and 0 <= i < len(pool) and i not in vus:
            vus.add(i)
            choisis.append(pool[i])
    if not choisis:
        return candidats, conso
    STATS["pool"], STATS["choisis"] = len(pool), len(choisis)
    STATS["top"] = [f"{a['title'][:70]} [{a['source_name']}]" for a in choisis[:15]]
    log(f"Présélection : {len(pool)} titres récents lus, {len(choisis)} retenus, "
        f"traités du plus prometteur au moins prometteur :")
    for a in choisis[:k]:
        log(f"  ↑ {a['title'][:90]} [{a['source_name']}]")
    log("")
    return choisis, conso


# ---------------------------------------------------------------------
# PRÉSÉLECTION COMPLÈTE (22/10/2026)
# 1) Tous les articles récents sont lus (titres seuls, par paquets de 150) :
#    Claude note chacun de 1 à 5 avec le même barème que la fiche, et
#    résume son sujet en quelques mots. Les non-avancées sont écartées.
# 2) Regroupement : les articles qui parlent du même sujet sont réunis ;
#    on garde la source d'origine, et le nombre de sources qui en parlent
#    compte dans la note. Les sujets déjà publiés sont écartés.
# 3) Les sujets sont traités de la meilleure note à la plus basse ; une
#    note de 4 ou 5 est toujours examinée, même au-delà du quota.
# ---------------------------------------------------------------------
PAQUET_PRESELECTION = 150      # titres par appel
FICHIER_MEMOIRE_TRI = "memoire_tri.json"   # notes déjà données (gardée entre les passages)
TRI_HEURES = 36                # on ne trie que les articles des 36 dernières heures :
                               # les plus anciens ont déjà été triés aux passages précédents
PRESELECTION_MAX_TOTAL = 1200  # sécurité
APPELS_EN_PLUS_MAJEURS = 3     # appels supplémentaires pour les notes 4-5

BAREME_COURT = """Barème (le même que pour les fiches ; sois TRÈS exigeant, en cas de doute prends la note la plus basse) :
1 « Intéressant » : vraie avancée mais incrémentale, très spécialisée ou préliminaire (cellules, simulation, petite étude ; nouvelle version, prototype de labo). C'est la note normale.
2 « Notable » : vrai pas en avant dans son domaine, résultat solide ; produit ou démonstration avec de vraies nouveautés mesurables.
3 « Important » : compte au-delà de son domaine, on en parlera largement ; nouveau record d'un secteur, beaucoup d'utilisateurs concernés.
4 « Majeur » : première mondiale, impact potentiel sur beaucoup de personnes ; saut majeur ou nouvelle catégorie de produits.
5 « Rupture » : exceptionnel (traitement validé chez l'humain d'une maladie incurable, moment historique comme le premier iPhone).
Preuves : essai chez l'humain > animal > cellules > simulation. Méfie-toi des superlatifs."""

JEUX_VIDEO = """Jeux vidéo (choix de Maxime, 31/10) : SONT des avancées technologiques (famille gaming) : la SORTIE effective d'un jeu très attendu dont parle toute la presse, notée selon ce qu'il apporte réellement (réalisme, ampleur et densité du monde, technologies graphiques, physiques ou d'IA, prouesse technique) — 1 ou 2 en général, 3 pour une sortie qui marque l'histoire du jeu vidéo par son ampleur et ses nouveautés techniques ; une mécanique de jeu ou une technologie de jeu jamais vue, réellement jouable ou démontrée ; une console, un casque de réalité virtuelle ou une manette réellement mis en vente ; un record technique. Restent écartés : annonces, bandes-annonces, dates de sortie, rumeurs, précommandes, extensions et mises à jour ordinaires, promos, tests et critiques, chiffres de ventes, e-sport, jeux ordinaires sans nouveauté."""

EXCEPTION_TECH = """Exception pour les technologies : un produit, un véhicule ou un engin RÉELLEMENT montré en fonctionnement, lancé ou mis en service par une entreprise (voiture dévoilée et conduite, fusée ou engin qui vole, essai en vol ou récupération de fusée réussis, smartphone ou appareil présenté et mis en vente) EST une avancée technologique, même si l'information vient de l'entreprise elle-même : note 1 ou 2, davantage seulement pour une vraie première. Restent écartés : rumeurs, fuites, promesses sans démonstration, simples dates de sortie ou de lancement annoncées.
""" + JEUX_VIDEO + """
Exceptions (choix de Maxime, 31/10) : l'autorisation d'un médicament EST une avancée si c'est une PREMIÈRE (premier traitement d'une maladie qui n'en avait pas, premier médicament d'un type nouveau). Prépublications (medRxiv, bioRxiv, pas encore relues) : note 2 au plus. Défense (DARPA) : seulement un résultat réellement démontré."""

CONSIGNE_TRI = """Tu tries des titres d'articles pour une application qui présente les vraies avancées scientifiques et technologiques du moment.

On te donne des titres numérotés (avec la source). Renvoie dans "articles" UNIQUEMENT ceux qui annoncent probablement une VRAIE avancée : découverte, résultat de recherche nouveau, première, record mesurable, mission réussie, produit ou technologie réellement annoncé ou sorti avec des nouveautés mesurables.
N'inclus PAS : politique, stratégie d'entreprise sans produit, anniversaires, rubriques récurrentes.
Écarte TOUJOURS (comme le fera ensuite la rédaction) : projet ou mission seulement à venir (un lancement dont les résultats restent à venir n'est PAS une avancée), rumeur ou fuite, promotion ou bon plan, test ou comparatif, guide d'achat, tutoriel, résultats financiers, procès ou régulation (une autorisation réglementaire seule n'est pas une avancée), nomination, partenariat, financement, prix, événement ou salon, vidéo ou article d'explication, synthèse de connaissances déjà établies, rétrospective, portrait, entretien, opinion, sondage, galerie d'images, mise à jour mineure, produit commercial sans innovation technique significative (option, nouvelle gamme, simple amélioration de fiche technique).
""" + EXCEPTION_TECH + """
Pour chaque article gardé : "i" (son numéro), "note" de 1 à 5, "sujet" (4 à 10 mots en français qui décrivent précisément LA découverte ou LE produit, pour reconnaître les articles qui parlent de la même chose), "famille" (le domaine de l'article, parmi : """ + FAMILLES_TEXTE + """).

""" + BAREME_COURT + """

Garde au plus 30 articles (les plus prometteurs).

À PART, dans "a_venir" (liste séparée, au plus 8 articles, souvent vide) : les titres qui annoncent un ÉVÉNEMENT DATÉ À VENIR d'intérêt général, même si ce n'est pas une avancée, avec son "famille". Seulement les PLUS NOTABLES de chaque domaine, et dans TOUS les domaines : fusées et missions spatiales les plus marquantes, événement dans le ciel (éclipse, pluie d'étoiles filantes, comète), résultats attendus d'un grand essai de vaccin ou de traitement, décision très attendue sur un médicament important, grand sommet sur le climat, mise en service d'une centrale, d'un réacteur ou d'un grand chantier d'énergie, premier vol d'un avion ou mise en service d'un train ou d'un véhicule marquant, présentation officielle datée d'un produit phare (smartphone, console, ordinateur, voiture), sortie annoncée d'une grande IA, sortie des plus gros jeux vidéo, grand salon ou grande conférence scientifique ou tech, arrivée d'une sonde (mise en orbite, survol, atterrissage), annonce d'un grand prix scientifique (Nobel…), vote ou entrée en vigueur d'une grande loi sur la tech ou l'IA. Signale AUSSI les articles qui annoncent le REPORT, l'AVANCE ou l'ANNULATION d'un tel événement, ou qui en donnent enfin la date précise. Pas les promotions, rumeurs, petits événements ni lancements de routine."""

CONSIGNE_REGROUPEMENT = """Tu prépares la sélection d'une application qui présente les vraies avancées scientifiques et technologiques du moment.

On te donne : la liste des sujets DÉJÀ PUBLIÉS ces derniers jours, puis des articles candidats numérotés (note provisoire, sujet, titre, source, début du texte).
1. Regroupe les articles qui parlent du MÊME sujet (même découverte, même étude, même produit), même formulés autrement.
2. Écarte les groupes dont le sujet est déjà publié, et ceux qui ne sont pas une vraie avancée.    (Pas une vraie avancée : projet ou mission seulement à venir (un lancement dont les résultats restent à venir n'est PAS une avancée), rumeur ou fuite, promotion ou bon plan, test ou comparatif, guide d'achat, tutoriel, résultats financiers, procès ou régulation (une autorisation réglementaire seule n'est pas une avancée), nomination, partenariat, financement, prix, événement ou salon, vidéo ou article d'explication, synthèse de connaissances déjà établies, rétrospective, portrait, entretien, opinion, sondage, galerie d'images, mise à jour mineure, produit commercial sans innovation technique significative (option, nouvelle gamme, simple amélioration de fiche technique).) """ + EXCEPTION_TECH + """
3. Pour chaque groupe : "articles" (tous ses numéros), "choisi" (le meilleur article à lire : de préférence la source d'origine — l'université, le laboratoire, l'agence, la revue ou l'entreprise qui annonce son propre résultat —, sinon le plus complet), "note" de 1 à 5. Un sujet repris par plusieurs sources indépendantes est probablement plus important : tiens-en compte, sans dépasser ce que justifie l'avancée elle-même.
4. Classe les groupes du plus important au moins important. Garde au plus {k} groupes (les plus importants). À importance proche, garde des domaines VARIÉS (pas seulement de la santé ou de l'IA) : l'application veut couvrir toute la science et toute la technologie.

""" + BAREME_COURT

SCHEMA_TRI = {
    "type": "object",
    "properties": {"articles": {"type": "array", "items": {
        "type": "object",
        "properties": {"i": {"type": "integer"}, "note": {"type": "integer"}, "sujet": {"type": "string"},
                       "famille": {"type": "string", "enum": list(FAMILLES_THEMES)}},
        "required": ["i", "note", "sujet", "famille"], "additionalProperties": False}},
        "a_venir": {"type": "array", "items": {
            "type": "object",
            "properties": {"i": {"type": "integer"}, "famille": {"type": "string", "enum": list(FAMILLES_THEMES)}},
            "required": ["i", "famille"], "additionalProperties": False}}},
    "required": ["articles", "a_venir"], "additionalProperties": False,
}
SCHEMA_REGROUPEMENT = {
    "type": "object",
    "properties": {"groupes": {"type": "array", "items": {
        "type": "object",
        "properties": {"articles": {"type": "array", "items": {"type": "integer"}},
                       "choisi": {"type": "integer"}, "note": {"type": "integer"}},
        "required": ["articles", "choisi", "note"], "additionalProperties": False}}},
    "required": ["groupes"], "additionalProperties": False,
}


def _appel_json(client, modele_id, consigne, contenu, schema, conso, max_tokens=12000):
    # 25/11 (économie sans perte) : consigne en cache, relue à 10 % du prix d'un paquet à l'autre.
    rep = client.messages.create(
        model=modele_id, max_tokens=max_tokens,
        system=[{"type": "text", "text": consigne, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": contenu}],
        output_config={"format": {"type": "json_schema", "schema": schema}, "effort": economie.EFFORT_TRI},
        **economie.PARAMS_TRI,
    )
    u = rep.usage
    conso["in"] += int((u.input_tokens or 0) + 1.25 * (getattr(u, "cache_creation_input_tokens", 0) or 0)
                       + 0.1 * (getattr(u, "cache_read_input_tokens", 0) or 0))
    conso["out"] += u.output_tokens or 0
    texte = "".join(b.text for b in rep.content if getattr(b, "type", "") == "text")
    if getattr(rep, "stop_reason", "") == "max_tokens":
        STATS["coupees"] = STATS.get("coupees", 0) + 1   # réponse coupée : à surveiller
    return extraire_json(texte) or {}


def preselection_complete(client, modele_id, candidats: list[dict], deja: list[str]) -> tuple[list[dict], dict]:
    """Renvoie les articles à examiner, du plus important au moins important
    (chacun avec note_pre, nb_sources, autres_sources). Jamais bloquante."""
    conso = {"in": 0, "out": 0, "cache_w": 0, "cache_r": 0}
    limite = MAINTENANT - timedelta(days=PRESELECTION_JOURS)
    recent = MAINTENANT - timedelta(hours=TRI_HEURES)
    pool = [a for a in candidats
            if a["published_at"] >= recent or (a.get("photo") and a["published_at"] >= limite)]
    pool = pool[:PRESELECTION_MAX_TOTAL]
    STATS["pool"] = len(pool)
    if len(pool) <= 3:
        return candidats, conso
    # 1) Tri par paquets — seulement les articles jamais triés (mémoire des passages précédents)
    try:
        memoire = json.load(open(FICHIER_MEMOIRE_TRI, encoding="utf-8"))
    except Exception:
        memoire = {}
    notes = {}
    a_trier = []
    for i, a in enumerate(pool):
        m = memoire.get(a["url"])
        if not isinstance(m, (list, type(None))):
            m = None
        if m is None:
            a_trier.append(i)
        elif m[0] > 0:                       # déjà jugé prometteur : on le garde
            notes[i] = (m[0], m[1], m[3] if len(m) > 3 else None)
    STATS["deja_tries"] = len(pool) - len(a_trier)
    # Paquets séparés par fil (les titres tech ne sont pas comparés aux études scientifiques)
    paquets = []
    for fil in ("science", "tech"):
        du_fil = [i for i in a_trier if pool[i].get("fil_source", "science") == fil]
        paquets += [du_fil[d:d + PAQUET_PRESELECTION] for d in range(0, len(du_fil), PAQUET_PRESELECTION)]
    for paquet in paquets:
        lignes = [f"{i}. {pool[i]['title'][:150]} [{pool[i]['source_name']}]" for i in paquet]
        try:
            rep = _appel_json(client, modele_id, CONSIGNE_TRI, a_venir.texte_attendus() + "\n".join(lignes), SCHEMA_TRI, conso)
            for x in rep.get("articles", []):
                i = x.get("i")
                if isinstance(i, int) and i in paquet:
                    fam = x.get("famille") if x.get("famille") in FAMILLES_THEMES else None
                    notes[i] = (max(1, min(5, int(x.get("note") or 1))), str(x.get("sujet", ""))[:100], fam)
            for x in rep.get("a_venir", [])[:8]:   # onglet « À venir » (a_venir.py)
                i = x.get("i") if isinstance(x, dict) else None
                if isinstance(i, int) and i in paquet:
                    pool[i]["_famille_avenir"] = x.get("famille")
                    a_venir.CANDIDATS.append(pool[i])
            for i in paquet:                 # mémoire : note, ou 0 = pas une avancée
                memoire[pool[i]["url"]] = [notes[i][0], notes[i][1], MAINTENANT.isoformat(), notes[i][2]] if i in notes \
                    else [0, "", MAINTENANT.isoformat()]
        except Exception as ex:
            log(f"⚠ Tri d'un paquet impossible ({ex.__class__.__name__})")
    # On oublie ce qui a plus de 8 jours, puis on enregistre la mémoire
    seuil = (MAINTENANT - timedelta(days=8)).isoformat()
    avenir = memoire.get("_avenir_doublons")      # empreinte du contrôle des doublons de « À venir » (a_venir.py)
    pauvres = memoire.get("_avenir_pauvres")
    memoire = {u: m for u, m in memoire.items() if u != "_attente" and isinstance(m, list) and m[2] >= seuil}
    if avenir:
        memoire["_avenir_doublons"] = avenir
    if pauvres:
        memoire["_avenir_pauvres"] = pauvres      # cartes À venir à source trop pauvre (a_venir_blocs.py)
    memoire["_attente"] = ATTENTE
    memoire["_depenses"] = DEPENSES
    try:
        json.dump(memoire, open(FICHIER_MEMOIRE_TRI, "w", encoding="utf-8"))
    except Exception:
        pass
    for i in notes:
        pool[i]["note_tri"] = notes[i][0]       # bilan des sources : « prometteur »
    if not notes:
        log("⚠ Présélection vide : ordre habituel.")
        return candidats, conso
    # 100 meilleurs articles : 60 places pour les Sciences, 40 pour les Technologies
    # À note égale, les familles alternent (sinon la plus abondante, la santé, remplit tout).
    par_fil = {}
    for f in ("science", "tech"):
        rang, cles = {}, {}
        for i in sorted((i for i in notes if pool[i].get("fil_source", "science") == f), key=lambda i: -notes[i][0]):
            k = (notes[i][0], notes[i][2])
            rang[k] = rang.get(k, 0) + 1
            cles[i] = (-notes[i][0], rang[k])
        par_fil[f] = sorted(cles, key=lambda i: cles[i])
    liste = par_fil["science"][:60] + par_fil["tech"][:40]
    STATS["tries"] = len(notes)
    # 2) Regroupement par sujet (+ sujets déjà publiés), un appel par fil
    deja_txt = "\n".join(f"- {t.split(' — ')[0]}" for t in deja[:150]) or "(rien)"
    choisis = []
    nb_groupes = 0
    try:
        for fil, k_max in (("science", 15), ("tech", 10)):
            sous = [i for i in liste if pool[i].get("fil_source", "science") == fil]
            if not sous:
                continue
            lignes = []
            for k, i in enumerate(sous):
                a = pool[i]
                debut_txt = " ".join(a["text"].split()[:22])
                lignes.append(f"{k}. [{notes[i][0]}] {notes[i][1]} — {a['title'][:120]} [{a['source_name']}] — {debut_txt}")
            contenu = (a_venir.texte_attendus() + "Déjà publié ces derniers jours :\n" + deja_txt
                       + "\n\nArticles candidats :\n" + "\n".join(lignes))
            consigne = CONSIGNE_REGROUPEMENT.replace("{k}", str(k_max))
            rep = _appel_json(client, modele_id, consigne, contenu, SCHEMA_REGROUPEMENT, conso, 16000)
            if not rep.get("groupes"):
                raise ValueError(f"réponse vide ou coupée ({fil})")
            groupes = []
            for g in rep.get("groupes", []):
                membres = [k for k in g.get("articles", []) if isinstance(k, int) and 0 <= k < len(sous)]
                ch = g.get("choisi")
                if not isinstance(ch, int) or not 0 <= ch < len(sous):
                    ch = membres[0] if membres else None
                if ch is None:
                    continue
                if ch not in membres:
                    membres.append(ch)
                groupes.append((max(1, min(5, int(g.get("note") or 1))), membres, ch))
            groupes.sort(key=lambda g: (-g[0], -len(g[1])))
            nb_groupes += len(groupes)
            vus = set()
            for note, membres, ch in groupes:
                a = pool[sous[ch]]
                if a["url"] in vus:
                    continue
                vus.add(a["url"])
                sources = sorted({pool[sous[k]]["source_name"] for k in membres})
                for k in membres:
                    if k != ch:
                        pool[sous[k]]["_meme_sujet"] = True   # bilan des sources
                a["note_pre"], a["nb_sources"] = note, len(sources)
                a["famille_pre"] = notes[sous[ch]][2]
                a["autres_sources_det"] = autres_sources_de(a, [pool[sous[k]] for k in membres])
                a["autres_sources"] = [x for x in sources if x != a["source_name"]]
                a["_membres"] = [pool[sous[k]] for k in membres]   # versions de secours (02/11)
                choisis.append(a)
        choisis.sort(key=lambda a: -a["note_pre"])   # tri stable : l'ordre de chaque fil est gardé
        STATS["groupes"] = nb_groupes
    except Exception as ex:
        choisis = []
        STATS["erreur_regroupement"] = f"{ex.__class__.__name__}: {str(ex)[:120]}"
        log(f"⚠ Regroupement impossible ({ex.__class__.__name__}) : regroupement simple par sujet.")
    if not choisis:
        # Secours : regroupement local par mots communs du « sujet » (sans appel à Claude)
        vides = set("étude nouvelle nouveau nouveaux nouvelles découverte première premier chercheurs "
                    "scientifiques révèle révèlent montre montrent permet grâce avec pour dans plus leur "
                    "leurs cette entre sans sous selon mieux très après avant être fait font".split())

        def mots(t):
            return {m for m in re.findall(r"[a-zà-ÿ0-9]{4,}", t.lower())} - vides
        groupes_loc = []
        for i in liste:
            mi = mots(notes[i][1])
            for g in groupes_loc:
                commun = len(mi & g["mots"])
                if commun >= 3 and commun >= 0.6 * min(len(mi), len(g["mots"])):
                    g["membres"].append(i)
                    break
            else:
                groupes_loc.append({"mots": mi, "membres": [i]})
        for g in sorted(groupes_loc, key=lambda g: (-max(notes[i][0] for i in g["membres"]), -len(g["membres"]))):
            i = max(g["membres"], key=lambda i: notes[i][0])
            sources = sorted({pool[k]["source_name"] for k in g["membres"]})
            a = pool[i]
            a["note_pre"], a["nb_sources"] = notes[i][0], len(sources)
            a["famille_pre"] = notes[i][2]
            a["autres_sources_det"] = autres_sources_de(a, [pool[k] for k in g["membres"]])
            a["autres_sources"] = [x for x in sources if x != a["source_name"]]
            a["_membres"] = [pool[k] for k in g["membres"]]
            choisis.append(a)
        STATS["groupes"] = f"{len(groupes_loc)} (secours)"
    STATS["choisis"] = len(choisis)
    STATS["top"] = [f"{a['note_pre']}★ {a.get('famille_pre') or '?'} ×{a.get('nb_sources', 1)} {a['title'][:60]} [{a['source_name']}]"
                    for a in choisis[:15]]
    log(f"Présélection : {len(pool)} articles récents, {len(notes)} jugés prometteurs, "
        f"{len(choisis)} sujets distincts à examiner :")
    for a in choisis[:20]:
        log(f"  ↑ {a['note_pre']}★ ×{a['nb_sources']} {a['title'][:80]} [{a['source_name']}]")
    log("")
    return choisis, conso


def _meta(page: str, *noms: str) -> str:
    for nom in noms:
        m = (re.search(r'<meta[^>]+(?:property|name)=["\']' + re.escape(nom) + r'["\'][^>]+content=["\']([^"\']{2,300})', page, re.I)
             or re.search(r'<meta[^>]+content=["\']([^"\']{2,300})["\'][^>]+(?:property|name)=["\']' + re.escape(nom) + r'["\']', page, re.I))
        if m:
            return " ".join(html.unescape(m.group(1)).split())
    return ""


TEXTE_REDACTION = 10000   # 25/11 (choix de Maxime) : la rédaction lit 10 000 caractères de l'article (le tri garde 6 000)


# 23/12 soir (suivi qualité) : les commentaires des lecteurs, sous l'article, ne sont pas une source (lasers chinois :
# la fiche citait « un commentaire de l'article », celui d'un lecteur de Clubic).
DEBUT_COMMENTAIRES = re.compile(r"\b(?:Commentaires?|Comments?)\s*\(\d+\)")


def sans_commentaires(texte: str) -> str:
    """Coupe le texte au titre « Commentaires (2) », seulement dans sa seconde moitié (sinon c'est un lien de menu)."""
    m = DEBUT_COMMENTAIRES.search(texte, len(texte) // 2)
    return texte[:m.start()].rstrip() if m else texte


def lire_page(art: dict, n: int = 6000, page: str | None = None) -> None:
    """Qualité des résumés (02/11) : on lit l'article lui-même (chapeau et paragraphes,
    6 000 caractères au plus) au lieu du seul extrait du flux, pour que Claude ait les
    chiffres, la méthode et les limites.
    Coût : environ 1 000 mots de plus à lire par article examiné (≈ 0,001 $ par passage)."""
    # page : déjà téléchargée par l'appelant (soumissions.py, téléchargement contrôlé, 18/11)
    if page is None:
        try:
            r = requests.get(art["url"], timeout=20, headers={"User-Agent": USER_AGENT})
            art["statut_page"] = r.status_code
            if not r.ok or "html" not in r.headers.get("content-type", ""):
                return
            page = r.text[:1500000]
        except Exception as ex:
            art["statut_page"] = ex.__class__.__name__
            return
    else:
        art["statut_page"] = 200
    # Vidéos à l'appui (08/11) : liens YouTube / Vimeo / Dailymotion du corps de l'article (videos.py)
    try:
        deja = art.get("videos") or []
        art["videos"] = (deja + [v for v in videos.candidats(page) if v not in deja])[:videos.MAX_CANDIDATS]
    except Exception:
        pass
    n_court, n = n, max(n, TEXTE_REDACTION)   # on lit large, puis on coupe pour le tri
    morceaux = []
    desc = _meta(page, "og:description", "description", "dc.description", "citation_abstract")
    if len(desc) >= 40:
        morceaux.append(desc)
    corps = re.sub(r"(?is)<(script|style|nav|header|footer|aside|figure|form)[^>]*>.*?</\1>", " ", page)
    for para in re.findall(r"(?is)<p[^>]*>(.*?)</p>", corps):
        t = nettoyer_texte(para, 3000)
        if len(t) >= 80 and not re.search(
                r"cookie|subscribe|newsletter|copyright|all rights reserved|sign up|inscri|abonn|"
                r"this article (?:is|was) republished|more information:|provided by|explore further", t, re.I):
            if t not in morceaux:
                morceaux.append(t)
        if sum(len(x) for x in morceaux) > n:
            break
    texte = nettoyer_texte(" ".join(morceaux), n)
    # Lecture améliorée (04/11) : extracteur spécialisé (trafilatura), qui sait isoler le corps
    # de l'article sur bien plus de sites que la lecture « maison » ci-dessus. On garde le plus
    # riche des deux ; la lecture maison reste en secours si trafilatura échoue.
    art["lecture"] = "maison"
    try:
        import trafilatura
        tf = trafilatura.extract(page, url=art.get("url"), include_comments=False, include_tables=False,
                                 favor_recall=True, deduplicate=True) or ""
        tf = nettoyer_texte(tf.replace("\n", " "), n)
        if len(tf) >= 400 and len(tf) >= 0.8 * len(texte):
            if len(desc) >= 40 and desc[:60] not in tf:
                tf = nettoyer_texte(desc + " " + tf, n)
            texte = tf
            art["lecture"] = "trafilatura"
    except Exception:
        pass
    long_ = sans_commentaires(texte)
    texte = nettoyer_texte(long_, n_court)
    if len(texte) > len(art.get("text", "")):
        art["text"] = texte
        art["page_lue"] = True
    if len(long_) > len(art.get("texte_long", "")):
        art["texte_long"] = long_          # lu par la rédaction et la relecture (redaction.py)


# Sites qui refusent les robots (403) : on préfère une autre version du même sujet.
HOTES_BLOQUES = {"phys.org", "medicalxpress.com", "techxplore.com"}
_CHAMPS_SUJET = ("note_pre", "nb_sources", "famille_pre", "note_tri", "fil_source")


def _hote(url: str) -> str:
    try:
        return urlsplit(url).netloc.lower().removeprefix("www.")
    except Exception:
        return ""


def lire_meilleure_version(art: dict, db=None) -> None:
    """Amélioration 1 (02/11, gratuite) : on lit l'article choisi ; si sa page est bloquée
    ou trop courte, on prend un autre article du MÊME sujet dont la page est lisible
    (souvent le communiqué de l'université ou un autre média). La fiche cite alors
    l'article réellement lu, et l'ancien rejoint les « autres sources »."""
    membres = [m for m in art.get("_membres") or [] if m.get("url") and m["url"] != art["url"]]
    if _hote(art["url"]) not in HOTES_BLOQUES:
        lire_page(art)
        if art.get("page_lue") or not membres:
            return
    elif not membres:
        lire_page(art)
        return
    # Ordre d'essai : pages qui ne sont pas connues pour bloquer, puis texte le plus long
    for m in sorted(membres, key=lambda m: (_hote(m["url"]) in HOTES_BLOQUES, -len(m.get("text", "")))):
        if _hote(m["url"]) in HOTES_BLOQUES:
            continue
        essai = {k: v for k, v in m.items() if not k.startswith("_")}
        lire_page(essai)
        if not essai.get("page_lue"):
            continue
        ancien_url, ancien_nom = art["url"], art["source_name"]
        garde = {k: art[k] for k in _CHAMPS_SUJET if k in art}
        tous = art.get("_membres") or []
        for k in ("page_lue", "statut_page", "image_url", "image_credit", "photo"):
            art.pop(k, None)
        art.update({k: v for k, v in essai.items() if k not in _CHAMPS_SUJET})
        art.update(garde)
        art["autres_sources_det"] = autres_sources_de(art, tous)
        art["autres_sources"] = sorted({x["source_name"] for x in tous} - {art["source_name"]})
        art["_version_de"] = ancien_nom
        if db is not None:
            db.marquer_ecarte(ancien_url, "autre_version")
        log(f"  ⇄ version lisible : {ancien_nom} → {art['source_name']}")
        return
    if not art.get("page_lue") and not art.get("statut_page"):
        lire_page(art)


def lire_complements(art: dict) -> None:
    """Levier 1 (05/11, gratuit) : lit jusqu'à NB_COMPLEMENTS autres articles du MÊME sujet
    (trouvés par le regroupement) pour donner plus de faits au rédacteur.
    Résultat dans art["_complements"] = [(nom du média, texte)]."""
    art["_complements"] = []
    vus = {art["url"]}
    autres = [m for m in art.get("_membres") or [] if m.get("url") and m["url"] not in vus
              and _hote(m["url"]) not in HOTES_BLOQUES and m.get("source_name") != art.get("source_name")]
    for m in sorted(autres, key=lambda m: -len(m.get("text", ""))):
        if len(art["_complements"]) >= NB_COMPLEMENTS:
            break
        essai = {k: v for k, v in m.items() if not k.startswith("_")}
        try:
            lire_page(essai)
        except Exception:
            continue
        if essai.get("page_lue") and len(essai.get("text", "")) >= 800:
            art["_complements"].append((essai.get("source_name", "?"), essai["text"][:3500]))
            vus.add(m["url"])
    if art["_complements"]:
        log(f"  + {len(art['_complements'])} autre(s) source(s) lue(s) : {', '.join(n for n, _ in art['_complements'])}")


def texte_pour_redaction(art: dict) -> dict:
    """Article donné au rédacteur : texte principal + autres sources du même sujet."""
    if not art.get("_complements"):
        return art
    extra = "".join(f"\n\n--- Autre source sur le même sujet : {n} ---\n{t}" for n, t in art["_complements"])
    return dict(art, text=art.get("text", "") + extra, texte_long=(art.get("texte_long") or art.get("text", "")) + extra)


def lire_debut_page(art: dict) -> None:
    """Ancienne lecture courte, gardée pour « À venir » (même coût qu'avant)."""
    if len(art.get("text", "")) < 700:
        lire_page(art, 1800)


CONSIGNE_TRI_SEUL = """MODE TRI SEULEMENT (prioritaire sur la partie C) : la fiche sera rédigée ensuite par un autre rédacteur. Pour chaque fil retenu, remplis seulement "title" (titre provisoire, qui respecte la formule), "theme", "importance" et "type_etude" ; laisse "avant", "decouverte" et "apres" vides ("") et "mots" vide ([]). La décision, les doublons et le barème d'importance restent exactement les mêmes."""


def demander_a_claude(client, modele_id, article, sujets) -> tuple[dict | None, dict, str]:
    rep = client.messages.create(
        model=modele_id,
        max_tokens=8000,   # le modèle peut réfléchir avant la fiche
        system=SYSTEME,
        messages=[{"role": "user", "content": build_user_message(
            article, sujets["science"], sujets["tech"], doublons.alertes_doublon(article, FICHES_DEJA) if REDACTION else None,
            SUJETS_PASSAGE)}],
        output_config={"format": {"type": "json_schema", "schema": SCHEMA_REPONSE}, "effort": economie.EFFORT_TRI},
        **economie.PARAMS_TRI,
    )
    u = rep.usage
    conso = {"in": u.input_tokens or 0, "out": u.output_tokens or 0,
             "cache_w": getattr(u, "cache_creation_input_tokens", 0) or 0,
             "cache_r": getattr(u, "cache_read_input_tokens", 0) or 0}
    texte = "".join(b.text for b in rep.content if getattr(b, "type", "") == "text")
    if rep.stop_reason == "refusal":
        # Claude a refusé de traiter le sujet : on l'écarte, ce n'est pas une panne.
        return {"decision": "refused", "explanation": "refus de Claude"}, conso, "refus"
    diag = f"arrêt={rep.stop_reason}, début=« {texte[:80]} »"
    return extraire_json(texte), conso, diag


# ========================== TRAITEMENT ===============================

FIL_NOM = {"science": "Sciences", "tech": "Technologies"}
# 25/11 (Maxime) : plus de domaine « Humain & société » : ses thèmes rejoignent un domaine voisin.
SANS_HUMAIN_SOCIETE = {"psychology": "neuroscience", "society": "archaeology", "other": "biology"}
THEMES_PAR_FIL = {"science": (THEMES, "other"), "tech": (TECH_THEMES, "tech_other")}


# « Et après ? » est déjà le titre du 3e paragraphe dans l'app : jamais au début du texte.
_DEBUT_ET_APRES = re.compile(
    r"^[\s«»\"“”]*(et\s+apr[eè]s|and\s+next|and\s+after(?:wards)?|what\W?s\s+next)[\s«»\"“”?？!:：.…,;—–-]*",
    re.IGNORECASE)


def sans_et_apres(t: str) -> str:
    m = _DEBUT_ET_APRES.match(t or "")
    if not m or m.end() >= len(t):
        return t
    reste = t[m.end():]
    return reste[0].upper() + reste[1:]


# Filet de sécurité (02/11, choix de Maxime) : le résumé parle de l'avancée, jamais de
# la publication. On retire « publiés dans (la revue) Nature », « selon la revue … »…
_PUBLICATION = re.compile(
    r",\s*(?:publi[ée]e?s?|parue?s?)\s+(?:ce\s+\w+\s+|aujourd'hui\s+|récemment\s+)?dans\s+"
    r"(?:la\s+revue\s+|le\s+journal\s+)?[A-Z][^,;.()]{1,60},\s*", re.UNICODE)
_SELON = re.compile(r"(?:Selon|D'après|D’après)\s+(?:la\s+revue|le\s+journal|un\s+article\s+(?:de|du|publié\s+dans))\s+"
                    r"[A-Z][^,]{1,60},\s*", re.UNICODE)


def sans_publication(t: str) -> str:
    """Retire seulement les incises sûres : « L'étude, publiée dans Nature, porte… » →
    « L'étude porte… » ; « Selon la revue Science, les chercheurs… » → « Les chercheurs… ».
    Les autres cas sont réglés par la consigne donnée à Claude."""
    t2 = _PUBLICATION.sub(" ", t or "")
    t2 = _SELON.sub("", t2)
    t2 = re.sub(r"\s{2,}", " ", t2).strip()
    if t2 and t2[0].islower():
        t2 = t2[0].upper() + t2[1:]
    return t2


_CREUX = re.compile(r"ouvre (?:la|de nouvelles) (?:voie|perspectives)|pourrait révolutionner|"
                    r"avancée majeure|pas important|change la donne|nouvelle ère|"
                    r"reste à confirmer\s*[.!]|publi[ée]e?s? dans|selon la revue", re.I)
# Parler de l'article au lieu de l'avancée (03/11) : « l'article ne précise pas… »
_META = re.compile(r"\b(?:l'|cet |l’)(?:article|étude publiée|communiqué) (?:ne |n'|n’)|selon l'article|"
                   r"\b(?:l'|l’)article (?:indique|précise|mentionne|dit)|le texte ne (?:dit|précise)", re.I)
_NOMBRE = re.compile(r"\d+(?:[.,]\d+)?")


def _nombres(texte: str) -> set[str]:
    """Nombres d'un texte, écrits de façon comparable (1,795 ou 1 795 → 1795 ; 0,5 → 0.5)."""
    t = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}\b)", "", texte or "")
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    return {n.replace(",", ".") for n in _NOMBRE.findall(t)}


def controle_qualite(ligne: dict, art: dict) -> list[str]:
    """Améliorations 2 et 3 (02/11, gratuites, sans appel à Claude) : signale dans le
    journal les fiches à surveiller. Rien n'est bloqué : ce sont des alertes."""
    pbs = []
    textes = {"avant": ligne.get("avant") or "", "decouverte": ligne.get("decouverte") or "",
              "apres": ligne.get("apres") or ""}
    if ligne.get("blocs"):      # format D : forme et chiffres contrôlés par fiche_blocs.nettoyer
        return pbs if art.get("page_lue") else ["écrite à partir du seul extrait du flux"]
    if not textes["decouverte"]:
        return pbs
    # 2) chaque nombre du résumé doit venir de l'article lu (on ignore 0 à 10)
    source = _nombres(art.get("text", "") + " " + art.get("title", ""))
    inventes = sorted({n for t in textes.values() for n in _nombres(t)
                       if n not in source and not (n.isdigit() and int(n) <= 10)})
    if inventes:
        pbs.append(f"nombres absents de l'article : {', '.join(inventes[:5])}")
    # 3) forme
    for champ, maxi in (("avant", 50), ("decouverte", 95), ("apres", 60)):
        n = len(textes[champ].split())
        if n > maxi:
            pbs.append(f"{champ} trop long ({n} mots)")
        elif n < 8:
            pbs.append(f"{champ} trop court ({n} mots)")
    creux = sorted({m.group(0).lower() for t in textes.values() for m in _CREUX.finditer(t)})
    if creux:
        pbs.append(f"formules à éviter : {', '.join(creux)}")
    mots_titre = {w for w in re.findall(r"\w{5,}", _sans_accents(ligne.get("title", "").split(":", 1)[-1]))}
    if len(mots_titre) >= 3:
        communs = mots_titre & set(re.findall(r"\w{5,}", _sans_accents(textes["avant"])))
        if len(communs) >= 0.7 * len(mots_titre):
            pbs.append("« Avant » répète le titre")
    if not re.search(r"\d", textes["decouverte"]) and not re.search(r"(?<![.!?] )(?<!^)\b[A-Z][a-zà-ÿ]{2,}", textes["decouverte"][1:]):
        pbs.append("découverte sans fait précis (ni chiffre ni nom)")
    meta = sorted({m.group(0).lower() for t in textes.values() for m in _META.finditer(t)})
    if meta:
        pbs.append(f"parle de l'article au lieu de l'avancée : {', '.join(meta)}")
    if not art.get("page_lue"):
        pbs.append("écrite à partir du seul extrait du flux")
    return pbs


def trop_pauvre(pbs: list[str], art: dict) -> bool:
    """Point 2 (03/11) : une fiche écrite sur le seul extrait du flux n'est publiée que si
    l'extrait est riche et qu'aucun autre défaut n'est signalé. Sinon : en attente."""
    if art.get("page_lue"):
        return False
    autres = [p for p in pbs if p != "écrite à partir du seul extrait du flux"]
    return bool(autres) or len(art.get("text", "")) < 1500


# ---------- Point 3 (03/11) : sujets en attente d'une version lisible ----------
# Un sujet prometteur dont le site bloque la lecture (Medical Xpress…) n'est plus écarté :
# il attend qu'une source lisible en parle (le regroupement par sujet la trouve alors).
# Tant qu'aucune version lisible n'existe, il n'est pas renvoyé à Claude (aucun coût).
ATTENTE_JOURS = 3
ATTENTE: dict[str, str] = {}          # url → date de mise en attente (gardée dans memoire_tri.json)


def charger_attente() -> None:
    try:
        m = json.load(open(FICHIER_MEMOIRE_TRI, encoding="utf-8")).get("_attente") or {}
        ATTENTE.update({u: d for u, d in m.items() if isinstance(d, str)})
    except Exception:
        pass


def enregistrer_attente() -> None:
    try:
        try:
            m = json.load(open(FICHIER_MEMOIRE_TRI, encoding="utf-8"))
        except Exception:
            m = {}
        m["_attente"] = ATTENTE
        json.dump(m, open(FICHIER_MEMOIRE_TRI, "w", encoding="utf-8"))
    except Exception:
        pass


DEPENSES: dict[str, float] = {}       # mois « AAAA-MM » → dépense de l'agent en $ (memoire_tri.json)


def charger_depenses() -> None:
    try:
        m = json.load(open(FICHIER_MEMOIRE_TRI, encoding="utf-8")).get("_depenses") or {}
        DEPENSES.update({k: float(v) for k, v in m.items()})
    except Exception:
        pass
    for k, v in DEPENSES_DEPART.items():
        DEPENSES[k] = max(DEPENSES.get(k, 0.0), v)


def enregistrer_depense(cout: float) -> None:
    mois = MAINTENANT.strftime("%Y-%m")
    DEPENSES[mois] = round(DEPENSES.get(mois, 0.0) + cout, 4)
    for k in sorted(DEPENSES)[:-3]:              # on garde les 3 derniers mois
        DEPENSES.pop(k, None)
    try:
        try:
            m = json.load(open(FICHIER_MEMOIRE_TRI, encoding="utf-8"))
        except Exception:
            m = {}
        m["_depenses"] = DEPENSES
        json.dump(m, open(FICHIER_MEMOIRE_TRI, "w", encoding="utf-8"))
    except Exception:
        pass


def etat_budget() -> tuple[str, float, float]:
    """Renvoie (« normal » | « economie » | « stop », dépensé ce mois, prorata du budget)."""
    import calendar
    mois = MAINTENANT.strftime("%Y-%m")
    deja = DEPENSES.get(mois, 0.0)
    jours = calendar.monthrange(MAINTENANT.year, MAINTENANT.month)[1]
    prorata = BUDGET_MOIS * (MAINTENANT.day - 1 + MAINTENANT.hour / 24) / jours
    if deja >= PLAFOND_SECURITE:
        return "stop", deja, prorata
    return "normal", deja, prorata


def mettre_en_attente(art: dict, raison: str) -> None:
    ATTENTE.setdefault(art["url"], MAINTENANT.isoformat())
    log(f"  ⏳ en attente d'une version lisible ({raison}) : {art['title'][:70]}")


def fiche_du_fil(rep: dict, feed: str) -> dict:
    """La fiche que Claude a remplie pour ce fil. 20/11 : pour des sujets à la frontière (ARN conçu par
    IA, circuits photoniques…), le tri choisit parfois un fil mais remplit la fiche de l'autre ; l'article
    finissait en erreur (« fiche Sciences sans titre »). On reprend alors la fiche remplie."""
    fiche = rep.get(feed) or {}
    if not str(fiche.get("title", "")).strip():
        autre = rep.get("tech" if feed == "science" else "science") or {}
        if str(autre.get("title", "")).strip():
            return autre
    return fiche


def preparer_ligne(feed: str, fiche: dict, art: dict) -> dict:
    """Vérifie et nettoie une fiche renvoyée par Claude pour un fil."""
    titre = str(fiche.get("title", "")).strip().rstrip(".")
    avant = sans_publication(" ".join(str(fiche.get("avant", "")).split()))
    decouverte = sans_publication(" ".join(str(fiche.get("decouverte", "")).split()))
    apres = sans_publication(sans_et_apres(" ".join(str(fiche.get("apres", "")).split())))
    # Résumé d'un seul tenant, gardé pour les anciennes versions de l'app et la page de partage.
    resume = " ".join(x for x in (avant, decouverte, apres) if x) or str(fiche.get("summary", "")).strip()
    if not titre or (not resume and not REDACTION):
        raise ValueError(f"fiche {FIL_NOM[feed]} sans titre ou sans résumé")
    mots = mots_valides(fiche.get("mots") or [], " ".join((titre, avant, decouverte, apres)))

    type_etude = str(fiche.get("type_etude", "")).strip()
    if type_etude not in TYPES_ETUDE[feed]:
        type_etude = None
    # Prépublications (pas encore relues) : ★★ au plus (choix de Maxime, 31/10)
    prepublication = "Rxiv" in art.get("source_name", "")
    themes, defaut = THEMES_PAR_FIL[feed]
    theme = str(fiche.get("theme", "")).strip().lower()
    theme = SANS_HUMAIN_SOCIETE.get(theme, theme) if feed == "science" else theme
    if theme not in themes:
        theme = defaut
    try:
        importance = int(round(float(fiche.get("importance", 1))))
    except (TypeError, ValueError):
        importance = 1
    return {
        "feed": feed, "title": titre, "summary": resume, "theme": theme,
        "importance": max(1, min(2 if prepublication else 5, importance)), "source_url": art["url"],
        "source_name": art["source_name"],
        "published_at": art["published_at"].isoformat(),
        "image_url": art.get("image_url") or None,
        "image_credit": art.get("image_credit") or None,
        # Nouveau résumé (maquette 33) : colonnes de la migration 005.
        "avant": avant or None, "decouverte": decouverte or None, "apres": apres or None,
        "mots": mots, "type_etude": type_etude,
        # Autres médias qui parlent de la même avancée (migration 007, maquette 49 B1)
        "autres_sources": art.get("autres_sources_det") or [],
        # Vidéos trouvées dans l'article (pas envoyé à la base : la vidéo choisie est ajoutée après)
        "_videos": art.get("videos") or [],
    }


def appliquer_redaction(ligne: dict, res: dict | None) -> bool:
    """Reporte sur la fiche le résultat de redaction.rediger_lot. Faux si la rédaction a échoué."""
    if not res or not res.get("finale"):
        log(f"  ✖ rédaction impossible ({(res or {}).get('diag', '')[:80]}) : « {ligne['title'][:60]} »")
        return False
    finale, d, fil = res["finale"], res["redacteur"], ligne["feed"]
    titre = " ".join(str(finale.get("title", "")).split()).rstrip(".")
    avant = sans_publication(" ".join(str(finale.get("avant", "")).split()))
    decouverte = sans_publication(" ".join(str(finale.get("decouverte", "")).split()))
    apres = sans_publication(sans_et_apres(" ".join(str(finale.get("apres", "")).split())))
    if not titre or not decouverte:
        return False
    ancien = ligne["title"]
    ligne.update({
        "title": titre, "avant": avant or None, "decouverte": decouverte, "apres": apres or None,
        "summary": " ".join(x for x in (avant, decouverte, apres) if x),
        "mots": mots_valides(finale.get("mots") or [], " ".join((titre, avant, decouverte, apres))),
    })
    if d.get("type_etude") in TYPES_ETUDE[fil]:
        ligne["type_etude"] = d["type_etude"]
    elif d.get("type_etude") == "aucun":          # preuve mathématique, travail théorique : pas de badge
        ligne["type_etude"] = None
    log(f"  ✎ rédigée{' (lot)' if res.get('lot') else ''}, {res['relectures']} relecture(s), "
        f"{len(res['problemes'])} défaut(s) corrigé(s), {res['cout']:.4f} $"
        f"{', reste : ' + ' ; '.join(res['restants'])[:120] if res['restants'] else ''} : « {ancien[:45]} » → « {titre[:60]} »")
    return True


def appliquer_blocs(ligne: dict, res: dict | None) -> bool:
    """Reporte sur la fiche le résultat de redaction_blocs.rediger_lot (plan D). Faux si échec."""
    if not res or not res.get("fiche"):
        log(f"  ✖ rédaction impossible : « {ligne['title'][:60]} »")
        return False
    f, fil = res["fiche"], ligne["feed"]
    base = f["_base"]
    titre = " ".join(str(base.get("title", "")).split()).rstrip(".")
    if not titre or not base.get("decouverte"):
        return False
    import traduction
    tout = " ".join(traduction.textes_blocs(base["blocs"]))
    ancien = ligne["title"]
    ligne.update({
        "title": titre, "blocs": base["blocs"],
        # anciennes colonnes, pour les versions de l'app déjà installées (et les notifications)
        "avant": base.get("avant") or None, "decouverte": base["decouverte"], "apres": base.get("apres") or None,
        "summary": tout,
        "mots": mots_valides(f.get("mots") or [], titre + " " + tout),
    })
    if f.get("type_etude") in TYPES_ETUDE[fil]:
        ligne["type_etude"] = f["type_etude"]
    elif f.get("type_etude") == "aucun":
        ligne["type_etude"] = None
    restes = res.get("alertes_finales") or []
    log(f"  ✎ rédigée (format D, profil {res.get('profil')}), {len(res.get('problemes') or [])} défaut(s) corrigé(s)"
        f"{', reste : ' + ' ; '.join(restes)[:120] if restes else ''} : « {ancien[:45]} » → « {titre[:60]} »")
    return True


COLONNES_005 = ("avant", "decouverte", "apres", "mots", "type_etude")


def _sans_accents(t: str) -> str:
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def mots_valides(mots: list, texte_fiche: str) -> list[dict]:
    """Contrôle gratuit des « mots à connaître » (02/11) : le mot doit apparaître dans la
    fiche (à l'accord près), la définition ne doit pas le répéter ni dépasser 30 mots,
    et on écarte les mots que tout le monde connaît. 2 mots au plus."""
    texte = _sans_accents(texte_fiche)
    trop_simples = {"cellule", "gene", "virus", "bacterie", "planete", "etoile", "galaxie", "atome",
                    "molecule", "energie", "robot", "intelligence artificielle", "ia", "ordinateur",
                    "batterie", "satellite", "telescope", "cancer", "vaccin", "adn", "climat", "ocean",
                    "proteine", "cerveau", "neurone", "medicament", "laser", "fusee", "algorithme"}
    gardes = []
    for m in mots:
        if not isinstance(m, dict):
            continue
        mot = " ".join(str(m.get("mot", "")).split()).strip(" .,:;«»\"")
        definition = " ".join(str(m.get("definition", "")).split())
        if not mot or not definition or len(definition.split()) > 30:
            continue
        cle = _sans_accents(mot)
        if cle in trop_simples or cle in {_sans_accents(g["mot"]) for g in gardes}:
            continue
        # présent dans la fiche (racine de chaque mot : accord et pluriel tolérés)
        racines = [w[:max(4, len(w) - 2)] for w in re.findall(r"\w+", cle)]
        if not racines or not all(re.search(r"\b" + re.escape(r), texte) for r in racines):
            continue
        # la définition ne reprend pas le mot lui-même
        if all(re.search(r"\b" + re.escape(r), _sans_accents(definition)) for r in racines):
            continue
        # déjà expliqué dans le texte (« l'heme, la partie du sang… », « un aerogel, un materiau… »)
        if re.search(r"\b" + re.escape(racines[-1]) + r"\w*\s*(?:,|\(|:|—|-)\s*(?:c'est |soit |autrement dit )?"
                     r"(?:un|une|le|la|les|des|l'|l’|c'est)\b", texte):
            continue
        gardes.append({"mot": mot[:60], "definition": definition[:300]})
        if len(gardes) == 2:
            break
    return gardes


def melanger(listes: list[list[dict]]) -> list[dict]:
    """Alterne entre plusieurs listes de candidats (1er de chaque, 2e de chaque…)."""
    out = []
    for i in range(max((len(l) for l in listes), default=0)):
        for l in listes:
            if i < len(l):
                out.append(l[i])
    return out


# ============================== MAIN =================================

CHOIX_SOURCES = {
    "sciences": ["science"], "science": ["science"],
    "technologies": ["tech"], "tech": ["tech"],
    "les deux": ["science", "tech"], "les-deux": ["science", "tech"], "both": ["science", "tech"],
}


def main() -> int:
    # --- Réglages de l'exécution ---
    nb_voulu = lire_entier("NOMBRE_ARTICLES", NOMBRE_ARTICLES_PAR_DEFAUT)
    nb_voulu = max(1, min(nb_voulu, PLAFOND_ARTICLES))
    appels_max = nb_voulu * FACTEUR_APPELS_MAX
    groupes = CHOIX_SOURCES.get((os.environ.get("FIL") or "les deux").strip().lower(),
                                ["science", "tech"])
    cle_modele = (os.environ.get("MODELE") or MODELE_PAR_DEFAUT).strip().lower()
    if cle_modele not in MODELES:
        cle_modele = MODELE_PAR_DEFAUT
    modele = MODELES[cle_modele]

    for var in ("ANTHROPIC_API_KEY", "SUPABASE_URL", "SUPABASE_SECRET_KEY"):
        if not os.environ.get(var):
            log(f"❌ Secret manquant : {var} (à ajouter dans Settings → Secrets → Actions)")
            return 1

    log(f"▶ Objectif : {nb_voulu} article(s) — sources : "
        f"{' + '.join(FIL_NOM[g] for g in groupes)} — modèle : {cle_modele} ({modele['id']})")
    log(f"  Au plus {appels_max} appels à Claude.\n")

    db = Supabase(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SECRET_KEY"])
    client = Anthropic()  # lit ANTHROPIC_API_KEY

    try:
        urls = db.urls_connues()
        nb_base = len(urls)
        urls |= db.urls_deja_ecartees()
        nb_ecartes = len(urls) - nb_base
        sujets = {"science": db.sujets_recents("science"), "tech": db.sujets_recents("tech")}
        equilibre = Equilibre(db.familles_recentes())
        fiches_pub = db.fiches_recentes()     # pour leur ajouter les sources des doublons
        sources_ajoutees = 0
    except Exception as ex:
        log(f"❌ Impossible de lire Supabase : {ex}")
        return 1
    try:
        n = db.corriger_credits()
        if n:
            log(f"Crédits d'image corrigés : {n}")
    except Exception:
        pass
    charger_attente()
    charger_depenses()
    mode_budget, depense_mois, prorata = etat_budget()
    log(f"Budget du mois : {depense_mois:.2f} $ dépensés (rythme visé à ce jour : {prorata:.2f} $ ; "
        f"{BUDGET_MOIS:.2f} $ sur le mois, arrêt de sécurité à {PLAFOND_SECURITE:.2f} $)")
    if mode_budget == "stop":
        log("⛔ Plafond de sécurité du mois atteint : aucun appel à Claude jusqu'au 1er du mois prochain.")
        print(f"::warning::Plafond de sécurité atteint ({depense_mois:.2f} $ / {PLAFOND_SECURITE:.2f} $) : passage sans nouvelle fiche")
        return 0
    redaction_active = REDACTION and mode_budget == "normal"
    for u, d in list(ATTENTE.items()):          # trop vieux : abandonné
        if d < (MAINTENANT - timedelta(days=ATTENTE_JOURS)).isoformat():
            db.marquer_ecarte(u, "illisible")
            ATTENTE.pop(u, None)
    log(f"Base : {nb_base} articles publiés, {nb_ecartes} liens déjà écartés, "
        f"{len(sujets['science'])} + {len(sujets['tech'])} sujets récents.\n")

    listes, pannes = [], []
    for g in groupes:
        log(f"Lecture des sources {FIL_NOM[g]} :")
        cands, p = lire_sources(urls, g)
        listes.append(cands)
        pannes += p
    candidats = melanger(listes)
    tous = list(candidats)              # pour le bilan des sources
    log(f"\n{len(candidats)} article(s) candidat(s).\n")
    STATS["candidats"] = len(candidats)

    ajoutes = []                       # fiches enregistrées (1 ou 2 par article)
    nb_articles = 0                    # articles retenus (un « les deux » compte pour 1)
    ignores, doublons, erreurs = [], [], []
    conso = {"in": 0, "out": 0, "cache_w": 0, "cache_r": 0}
    cout_redaction = [0.0]             # coût de la rédaction en deux temps ($)
    a_rediger = []                     # (article, fiches, explication) retenus, rédigés après le tri
    appels = 0
    a_venir.preparer_attendus(db, log)      # événements du moment : articles prioritaires
    if PRESELECTION:
        candidats, c = preselection_complete(client, modele["id"], candidats,
                                             sujets["science"] + sujets["tech"])
        p_in, p_out = modele["prix"]
        STATS["cout_pre"] = (c["in"] * p_in + c["out"] * p_out) / 1_000_000
        for k in conso:
            conso[k] += c[k]
    decisions = {"science": 0, "tech": 0, "both": 0}

    # Places réservées par fil (ex. 5 → 3 Sciences + 2 Technologies). 1er tour avec ces
    # places ; 2e tour sans, pour donner à l'autre fil les places restées libres.
    if len(groupes) == 2:
        quota = {"tech": round(nb_voulu * PART_TECH)}
        quota["science"] = nb_voulu - quota["tech"]
    else:
        quota = {g: nb_voulu for g in groupes}
    par_fil = {"science": 0, "tech": 0}       # articles retenus par fil
    examines = set()

    def fil_plein(f: str) -> bool:
        return par_fil.get(f, 0) >= quota.get(f, 0)

    # Équilibre des familles : à note égale, la famille la moins publiée d'abord (tri stable).
    if equilibre.actif:
        log(f"Familles des {JOURS_EQUILIBRE} derniers jours (plafond ≈ {round(100 * plafond_famille('science'))} % en Sciences, "
            f"{round(100 * plafond_famille('tech'))} % en Technologies, sauf ★★★ et plus) :")
        for f in ("science", "tech"):
            log(f"  {FIL_NOM[f]} : {equilibre.resume(f)}")
        candidats.sort(key=lambda a: (-a.get("note_pre", 0),
                                      equilibre.part(a.get("fil_source", "science"), a.get("famille_pre"))))
    au_plafond = []

    ordre = [(a, True) for a in candidats] + [(a, False) for a in candidats]
    for art, avec_quota in ordre:
        if art["url"] in examines:
            continue
        majeur = art.get("note_pre", 0) >= 4   # amélioration 4 : toujours examiné
        if (nb_articles >= nb_voulu or appels >= appels_max) and not majeur:
            if avec_quota:
                continue        # fin du 1er tour : on passe directement au suivant
            break
        if appels >= appels_max + APPELS_EN_PLUS_MAJEURS:
            break
        # 1er tour : on n'examine pas un article dont le fil (d'après sa source) est déjà plein
        if avec_quota and fil_plein(art.get("fil_source", "science")) and not majeur:
            continue
        # Famille déjà au plafond sur 7 jours : pas examiné (sauf pré-noté ★★★ et plus).
        # Pas marqué comme écarté : il reste candidat aux prochains passages.
        if art.get("note_pre", 0) < 3 and equilibre.trop(art.get("fil_source", "science"), art.get("famille_pre")):
            if art["url"] not in {a["url"] for a in au_plafond}:
                au_plafond.append(art)
            continue
        examines.add(art["url"])
        deja_juge = art.pop("_reponse", None)   # jugé au 1er tour mais son fil était plein
        if deja_juge is None:
            url_avant = art["url"]
            lire_meilleure_version(art, db)         # article entier, version lisible (02/11)
            if art["url"] != url_avant:
                ATTENTE.pop(url_avant, None)        # une version lisible est arrivée
            elif not art.get("page_lue") and art["url"] in ATTENTE:
                log(f"  ⏳ toujours en attente d'une version lisible : {art['title'][:70]}")
                continue                            # pas d'appel à Claude : rien de neuf à lire
            longueur = len(art.get("text", "")) if art.get("page_lue") else 0
            if TEXTE_MIN <= longueur < TEXTE_COMPLEMENTS:
                lire_complements(art)        # essai du 05/11 : utile seulement quand l'article est court
            total = longueur + sum(len(t) for _, t in art.get("_complements", []))
            if longueur < TEXTE_MIN or total < TEXTE_RICHE:
                raison = (f"article trop court ({longueur} caractères"
                          f"{f', {total} avec les autres sources' if total > longueur else ''})" if art.get("page_lue")
                          else f"page illisible ({art.get('statut_page', '?')})")
                if art.get("note_pre", 0) >= 2:
                    if art["url"] not in ATTENTE:
                        mettre_en_attente(art, raison)
                    else:
                        log(f"  ⏳ toujours en attente ({raison}) : {art['title'][:70]}")
                else:
                    db.marquer_ecarte(art["url"], "illisible" if not art.get("page_lue") else "trop_court")
                    log(f"  – écarté ({raison}) : {art['title'][:70]}")
                STATS["trop_courts"] = STATS.get("trop_courts", 0) + 1
                continue                            # aucun appel à Claude
            appels += 1
        try:
            if deja_juge is not None:
                rep, diag = deja_juge, ""
            else:
                rep, c, diag = demander_a_claude(client, modele["id"], art, sujets)
                for k in conso:
                    conso[k] += c[k]
            if rep is None:
                raise ValueError(f"réponse illisible ({diag})")
            # 25/11 (Shenzhou-24 perdu) : le tri choisit parfois un fil mais renvoie une fiche vide.
            # Un seul nouvel essai, au lieu de compter le grand sujet du jour comme une erreur.
            if (deja_juge is None and rep.get("decision") in ("science", "tech", "both")
                    and any(not str(fiche_du_fil(rep, f).get("title", "")).strip()
                            for f in (["science", "tech"] if rep["decision"] == "both" else [rep["decision"]]))):
                log(f"  ↻ fiche vide renvoyée par le tri, nouvel essai : {art['title'][:70]}")
                rep2, c, diag = demander_a_claude(client, modele["id"], art, sujets)
                for k in conso:
                    conso[k] += c[k]
                appels += 1
                if rep2 is not None:
                    rep = rep2
            decision = rep.get("decision")
            explication = str(rep.get("explanation", "")).strip()

            if decision == "duplicate":
                db.marquer_ecarte(art["url"], "duplicate")
                # Même avancée qu'une fiche déjà publiée : ce média rejoint ses sources.
                cible = str(rep.get("duplicate_of", "")).split(" — ")[0].strip()
                fiche = next((f for f in fiches_pub if cible and (f["title"] == cible or titres_proches(f["title"], cible))), None)
                if fiche and db.ajouter_source(fiche, fiche_source(art)):
                    sources_ajoutees += 1
                    log(f"  + source ajoutée à « {fiche['title'][:60]} » : {art['source_name']}")
                doublons.append((art, rep.get("duplicate_of", "")))
                log(f"  ↺ doublon   : {art['title'][:80]}")
                continue
            if decision == "undetermined" and not art.get("page_lue") and art.get("note_pre", 0) >= 2:
                mettre_en_attente(art, "page bloquée, trop peu d'informations")
                continue
            if decision not in ("science", "tech", "both"):
                db.marquer_ecarte(art["url"], str(decision or "skip"))
                ignores.append((art, decision, explication))
                log(f"  – ignoré ({decision}) : {art['title'][:70]}")
                continue

            fils = ["science", "tech"] if decision == "both" else [decision]
            if avec_quota and not majeur and all(fil_plein(f) for f in fils):
                # Fil déjà plein : pas de fiche maintenant ; l'article n'est PAS marqué
                # comme écarté et reste candidat au 2e tour ou au prochain passage.
                examines.discard(art["url"])
                art["_reponse"] = rep             # réutilisée au 2e tour, sans nouvel appel
                log(f"  ⏸ fil {FIL_NOM[fils[0]]} plein : {art['title'][:70]}")
                continue
            lignes = [preparer_ligne(f, fiche_du_fil(rep, f), art) for f in fils]
            # Vérification avec la vraie famille (thème choisi par le juge) : au plafond et
            # moins de ★★★ → pas publiée maintenant, ni écartée (candidate plus tard).
            gardees = [l for l in lignes if l["importance"] >= 3
                       or not equilibre.trop(l["feed"], FAMILLE_DU_THEME.get(l["theme"]))]
            if not gardees:
                au_plafond.append(art)
                log(f"  ⚖ famille au plafond ({FAMILLE_DU_THEME.get(lignes[0]['theme'])}) : {art['title'][:70]}")
                continue
            lignes = gardees
            # 02/12 (Maxime, doublon cryptographie du 01/12) : un article retenu au 2e tour gardait le jugement du
            # 1er tour, sans voir les fiches retenues entre-temps dans le même passage. Contrôle gratuit : 3 indices
            # rares en commun (noms propres, nombres) avec un article déjà retenu ce passage → doublon.
            idx = indices_doublon(art["title"] + " " + art.get("text", "")[:3000])
            if "_df" not in RETENUS_PASSAGE:
                df = {}
                for f in FICHES_DEJA:
                    for x in indices_doublon(" ".join(str(f.get(k) or "") for k in ("title", "summary"))):
                        df[x] = df.get(x, 0) + 1
                RETENUS_PASSAGE["_df"] = df
            df = RETENUS_PASSAGE["_df"]
            meme, communs = None, []
            for t, ix in RETENUS_PASSAGE.get("liste", []):
                communs = sorted(x for x in idx & ix if df.get(x, 0) <= 3)
                if len(communs) >= 3:
                    meme = t
                    break
            if meme:
                doublons.append((art, f"même sujet qu'une fiche retenue dans ce passage : {meme[:60]}"))
                # 04/12 (suivi qualité) : indices affichés pour repérer les faux doublons (paludisme, drone ≠ wallabies)
                log(f"  ≡ doublon du passage (« {meme[:50]} ») : {art['title'][:60]} — indices : {', '.join(communs[:6])}")
                continue
            RETENUS_PASSAGE.setdefault("liste", []).append((lignes[0]["title"], idx))
            if REDACTION:
                # Rédaction différée : toutes les fiches retenues sont rédigées ensemble après le tri
                for l in lignes:
                    equilibre.ajouter(l["feed"], l.get("family") or FAMILLE_DU_THEME.get(l["theme"]))
                    SUJETS_PASSAGE.append(f"[{FIL_NOM[l['feed']]}] {l['title']} — source : {art['source_name']}")
                    FICHES_DEJA.append({"title": l["title"], "summary": art.get("text", "")[:800], "decouverte": ""})
                nb_articles += 1
                decisions[decision] += 1
                for f in {l["feed"] for l in lignes}:
                    par_fil[f] = par_fil.get(f, 0) + 1
                a_rediger.append((art, lignes, explication))
                log(f"  ✓ retenu ({' + '.join(FIL_NOM[l['feed']] for l in lignes)}, "
                    f"{lignes[0]['importance']}★) : {lignes[0]['title'][:70]}")
                continue
            for l in lignes:
                l["_qualite"] = controle_qualite(l, art)
            if any(trop_pauvre(l["_qualite"], art) for l in lignes):
                mettre_en_attente(art, "fiche trop pauvre : " + " ; ".join(lignes[0]["_qualite"]))
                continue
            ATTENTE.pop(art["url"], None)
            completer_image(art)
            enregistrees = []
            for ligne in lignes:
                if db.inserer(ligne) == "doublon":
                    doublons.append((art, f"même lien déjà dans {FIL_NOM[ligne['feed']]}"))
                    continue
                enregistrees.append(ligne)
                equilibre.ajouter(ligne["feed"], ligne.get("family") or FAMILLE_DU_THEME.get(ligne["theme"]))
                sujets[ligne["feed"]].insert(
                    0, f"{ligne['title']} — {' '.join(ligne['summary'].split()[:14])}…")
            if enregistrees:
                nb_articles += 1
                decisions[decision] += 1
                for f in {l["feed"] for l in enregistrees}:
                    par_fil[f] = par_fil.get(f, 0) + 1
                for ligne in enregistrees:
                    ligne["explication"] = explication
                    if ligne["_qualite"]:
                        log(f"  ⚠ qualité : {' ; '.join(ligne['_qualite'])}")
                    ajoutes.append(ligne)
                    garder_source(art, ligne)
                    log(f"  ✔ {FIL_NOM[ligne['feed']]:<12} [{ligne['importance']}★ {ligne['theme']}"
                        f"{' 📷' if ligne['image_url'] else ''}] : {ligne['title']}")
        except Exception as ex:
            msg = (str(ex) or ex.__class__.__name__)[:200]
            erreurs.append((art, msg))
            log(f"  ✖ erreur    : {art['title'][:70]} → {msg}")
            time.sleep(1)

    # --- Rédaction de toutes les fiches retenues (réécriture + relecture), par lot ---
    if a_rediger:
        items = [(f"f{k}-{j}", texte_pour_redaction(art), l["feed"], l) for k, (art, lignes, _) in enumerate(a_rediger)
                 for j, l in enumerate(lignes)]
        log(f"\n✎ Rédaction de {len(items)} fiche(s){' par lot' if PAR_LOT else ''}…")
        if FORMAT_BLOCS:
            resultats, c = redaction_blocs.rediger_lot(client, modele["id"], modele["prix"], items, par_lot=PAR_LOT,
                                                       attente_lot=ATTENTE_LOT, log=log)
            appliquer = appliquer_blocs
        else:
            resultats, c = redaction.rediger_lot(client, modele["id"], modele["prix"], items, par_lot=PAR_LOT,
                                                 relectures_max=2 if redaction_active else 0,
                                                 plafond=PLAFOND_REDACTION, attente_lot=ATTENTE_LOT, log=log)
            appliquer = appliquer_redaction
        cout_redaction[0] += c
        for k, (art, lignes, explication) in enumerate(a_rediger):
            pretes = [l for j, l in enumerate(lignes) if appliquer(l, resultats.get(f"f{k}-{j}"))]
            if not pretes:
                erreurs.append((art, "rédaction impossible"))   # pas écarté : repris au prochain passage
                continue
            for l in pretes:
                l["_qualite"] = controle_qualite(l, art)
            ATTENTE.pop(art["url"], None)
            completer_image(art)
            for ligne in pretes:
                if db.inserer(ligne) == "doublon":
                    doublons.append((art, f"même lien déjà dans {FIL_NOM[ligne['feed']]}"))
                    continue
                ligne["explication"] = explication
                if ligne["_qualite"]:
                    log(f"  ⚠ qualité : {' ; '.join(ligne['_qualite'])}")
                ajoutes.append(ligne)
                garder_source(art, ligne)
                log(f"  ✔ {FIL_NOM[ligne['feed']]:<12} [{ligne['importance']}★ {ligne['theme']}"
                    f"{' 📷' if ligne['image_url'] else ''}] : {ligne['title']}")

    # --- Relecture des titres (« test du passant », titres.py), avant traductions et notifications ---
    nb_titres, cout_titres = titres.passage_agent(db, client, ajoutes, log)
    cout_red = cout_redaction[0]

    # --- Vidéos à l'appui (videos.py, demande de Maxime du 08/11) : seulement si l'article en contient ---
    conso_videos = {"in": 0, "out": 0}
    if mode_budget == "normal":
        for l in ajoutes:
            if l.get("_videos"):
                videos.attacher(db.base, db.headers, l.get("id"), l["title"], l.get("summary", ""), l["_videos"],
                                client, modele["id"], conso_videos, log)
        # Vidéos des chaînes officielles (17/11) : fiches récentes encore sans vidéo (y compris des passages précédents)
        videos.passage_chaines(db.base, db.headers, client, modele["id"], conso_videos, log)
        # Images (images.py, 18/11) : image de la vidéo, sinon photo libre vérifiée (chose nommée), sinon rien
        try:
            images.passage(db.base, db.headers, client, MODELES["haiku"]["id"], ajoutes, conso_videos, log)
        except Exception as ex:
            log(f"⚠ Images non traitées ({ex.__class__.__name__})")
    cout_videos = (conso_videos["in"] * modele["prix"][0] + conso_videos["out"] * modele["prix"][1]) / 1e6

    # --- Traductions (anglais…) : nouvelles fiches + rattrapage d'anciennes (traduction.py) ---
    trad_nouv, trad_anc, cout_trad = traduction.passage_agent(db, client, ajoutes, log)

    # --- Onglet « À venir » : événements datés repérés au tri + « C'est arrivé » (a_venir.py) ---
    familles_tech = {"mobile", "computing", "ai_software", "mobility", "aerospace", "energy_home", "gaming", "tech_other"}
    try:
        if mode_budget != "normal":
            raise RuntimeError("mode économie du budget")
        cout_avenir = a_venir.passage_agent(db, client, modele["id"], ajoutes, log, sans_et_apres, modele["prix"],
                                            set(FAMILLES_THEMES) - familles_tech - {"technology"}, familles_tech, lire_debut_page)
        # 25/11 : résumé à blocs des cartes (format des fiches, paragraphes libres ; a_venir_blocs.py)
        import a_venir_blocs
        cout_avenir += a_venir_blocs.passage(db, client, modele["id"], modele["prix"], lire_page, log,
                                             par_lot=PAR_LOT, attente_lot=ATTENTE_LOT)
    except Exception as ex:                      # l'onglet « À venir » ne doit jamais bloquer le passage
        log(f"⚠ À venir : passage interrompu ({ex.__class__.__name__}: {str(ex)[:120]})")
        cout_avenir = 0.0

    # --- Coût (cache : écriture = 1,25 × le prix d'entrée, lecture = 0,1 ×) ---
    p_in, p_out = modele["prix"]
    cout = (conso["in"] * p_in + conso["cache_w"] * p_in * 1.25
            + conso["cache_r"] * p_in * 0.1 + conso["out"] * p_out) / 1e6 + cout_trad + cout_titres + cout_avenir + cout_red + cout_videos

    enregistrer_attente()
    enregistrer_depense(cout)
    if ATTENTE:
        log(f"Sujets en attente d'une version lisible : {len(ATTENTE)}")
    log("\n" + "=" * 60)
    log(f"RÉSUMÉ : {nb_articles} article(s) retenu(s) → {len(ajoutes)} fiche(s) "
        f"(sciences {decisions['science']}, tech {decisions['tech']}, les deux {decisions['both']}) ; "
        f"{len(ignores)} ignoré(s), {len(doublons)} doublon(s), {len(erreurs)} erreur(s)")
    log(f"Appels à Claude : {appels} — tokens : {conso['in']} entrée, {conso['cache_w']} mis en cache, "
        f"{conso['cache_r']} lus en cache, {conso['out']} sortie")
    log(f"Budget du mois après ce passage : {DEPENSES.get(MAINTENANT.strftime('%Y-%m'), 0):.2f} $ sur {BUDGET_MOIS:.2f} $")
    log(f"Rédaction en deux temps (réécriture + relecture) : {cout_red:.4f} $")
    log(f"Articles illisibles ou de moins de {TEXTE_MIN} caractères, sans fiche (ni appel à Claude) : "
        f"{STATS.get('trop_courts', 0)}")
    log(f"Titres simplifiés à la relecture (test du passant) : {nb_titres} sur {len(ajoutes)}, {cout_titres:.4f} $")
    log(f"Sources ajoutées à des fiches déjà publiées (même avancée, autre média) : {sources_ajoutees} ; "
        f"fiches publiées avec plusieurs sources : {sum(1 for a in ajoutes if a.get('autres_sources'))}")
    log(f"Traductions ({', '.join(traduction.LANGUES)}) : {trad_nouv} nouvelle(s) fiche(s), "
        f"{trad_anc} ancienne(s) rattrapée(s), {cout_trad:.4f} $")
    log(f"Coût estimé : {cout:.4f} $ (traductions comprises)")
    if pannes:
        log(f"Sources injoignables : {', '.join(pannes)}")
    log("=" * 60)

    # --- Notifications sur les téléphones (si Firebase est configuré) ---
    notif_ok, notif_ko = notifications.envoyer(ajoutes, log)

    # --- Bilan des sources (gratuit) : mémoire + agent/bilan_sources.md ---
    bilan_sources.enregistrer(tous, examines, ajoutes, doublons, ignores, au_plafond, MAINTENANT)
    try:
        resume_sources = bilan_sources.ecrire_rapport(SOURCES, MAINTENANT)
    except Exception as ex:
        resume_sources = f"bilan impossible ({ex.__class__.__name__})"

    # --- Résumé en annotations GitHub (lisibles par Claude sans ouvrir les journaux) ---
    if os.environ.get("GITHUB_ACTIONS"):
        notes = [a["importance"] for a in ajoutes]
        print(f"::notice title=Résultat::{nb_articles} article(s) retenu(s), {len(ajoutes)} fiche(s), "
              f"{len(ignores)} ignoré(s), {len(doublons)} doublon(s), {len(erreurs)} erreur(s), "
              f"coût {cout:.4f} $ (dont traductions {cout_trad:.4f} $, {trad_nouv} + {trad_anc} fiche(s)), "
              f"notifications {notif_ok} envoyée(s)", flush=True)
        print(f"::notice title=Notes::{', '.join('★' * n for n in sorted(notes, reverse=True)) or 'aucune'} ; "
              f"avec image : {sum(1 for a in ajoutes if a.get('image_url'))}", flush=True)
        for a in ajoutes[:8]:
            print(f"::notice title={a['importance']}★ {FIL_NOM[a['feed']]}::{a['title']} ({a['source_name']})", flush=True)
        # Contrôle qualité gratuit (02/11) : une ligne par fiche à surveiller
        signalees = [a for a in ajoutes if a.get("_qualite")]
        print(f"::notice title=Contrôle qualité::{len(ajoutes) - len(signalees)} fiche(s) sans remarque sur {len(ajoutes)}"
              + "".join(f"  ||  {a['title'][:60]} → {' ; '.join(a['_qualite'])}" for a in signalees), flush=True)
        # Pourquoi des articles ont été écartés (pour régler l'agent sans ouvrir les journaux)
        if ignores:
            from collections import Counter
            motifs = Counter(str(d or "skip") for _, d, _ in ignores)
            # (« warning » : GitHub n'affiche que 10 annotations de chaque niveau par étape)
            print(f"::warning title=Écartés::{', '.join(f'{m} × {n}' for m, n in motifs.most_common())}"
                  f" ; appels à Claude : {appels}/{appels_max}", flush=True)
            lignes_ec = [f"[{d}] {art['title'][:80]} ({art['source_name']}) — {expl[:150]}".replace("\n", " ")
                         for art, d, expl in ignores]
            for i in range(0, min(len(lignes_ec), 40), 8):
                print(f"::warning title=Écartés {i + 1}-{min(i + 8, len(lignes_ec))}::"
                      + "  ||  ".join(lignes_ec[i:i + 8]), flush=True)
        print(f"::warning title=Présélection::{STATS.get('candidats', '?')} articles lus dans les flux, "
              f"{STATS.get('pool', '?')} récents ({STATS.get('deja_tries', 0)} déjà triés avant), "
              f"{STATS.get('tries', '?')} prometteurs, "
              f"{STATS.get('groupes', '?')} sujets distincts, {STATS.get('choisis', '?')} à examiner, "
              f"coût de la présélection {STATS.get('cout_pre', 0):.4f} $"
              + (f" ; regroupement en erreur : {STATS['erreur_regroupement']}" if STATS.get("erreur_regroupement") else "")
              + (f" ; réponses coupées : {STATS['coupees']}" if STATS.get("coupees") else ""),
              flush=True)
        print(f"::notice title=Bilan des sources (14 jours)::{resume_sources} — détail : agent/bilan_sources.md", flush=True)
        if equilibre.actif:
            print(f"::warning title=Équilibre des familles (7 jours)::Sciences : {equilibre.resume('science')} ; "
                  f"Technologies : {equilibre.resume('tech')} ; "
                  f"{len(au_plafond)} article(s) laissé(s) de côté car leur famille est au plafond"
                  + (" : " + " | ".join(f"{a.get('famille_pre') or '?'} · {a['title'][:50]}" for a in au_plafond[:6])
                     if au_plafond else ""), flush=True)
        if STATS.get("top"):
            print("::warning title=Choix de la présélection (dans l'ordre)::" + "  ||  ".join(STATS["top"]), flush=True)

    # --- Résumé lisible dans la page GitHub de l'exécution ---
    fichier = os.environ.get("GITHUB_STEP_SUMMARY")
    if fichier:
        with open(fichier, "a", encoding="utf-8") as f:
            f.write("## Résultat de l'agent\n\n"
                    "| Articles retenus | Sciences seules | Tech seules | Les deux | "
                    "Ignorés | Doublons | Erreurs | Appels Claude | Coût estimé |\n"
                    "|---|---|---|---|---|---|---|---|---|\n"
                    f"| {nb_articles} | {decisions['science']} | {decisions['tech']} | "
                    f"{decisions['both']} | {len(ignores)} | {len(doublons)} | {len(erreurs)} | "
                    f"{appels} | {cout:.4f} $ |\n\n"
                    f"Modèle : `{modele['id']}` · Mémoire : {nb_base} articles déjà publiés et "
                    f"{nb_ecartes} liens déjà écartés ont été sautés sans appeler Claude"
                    f"{'' if db.memoire_ok else ' ⚠ (table seen_urls introuvable)'}.\n\n"
                    f"Notifications : {notif_ok} envoyée(s)"
                    f"{f', {notif_ko} échec(s)' if notif_ko else ''}"
                    f"{'' if os.environ.get('FIREBASE_SERVICE_ACCOUNT') else ' (Firebase pas encore configuré)'}.\n\n")
            for feed in ("science", "tech"):
                fiches = [a for a in ajoutes if a["feed"] == feed]
                if fiches:
                    f.write(f"### Fil {FIL_NOM[feed]}\n\n| Note | Thème | Titre | Photo | Source | Pourquoi |\n"
                            "|---|---|---|---|---|---|\n")
                    for a in fiches:
                        f.write(f"| {'★' * a['importance']} | {a['theme']} | {a['title']} | "
                                f"{'📷' if a['image_url'] else ''} | "
                                f"[{a['source_name']}]({a['source_url']}) | {a['explication']} |\n")
                    f.write("\n")
            if doublons:
                f.write("### Doublons écartés\n\n")
                for art, raison in doublons:
                    f.write(f"- {art['title']} → *{raison}*\n")
            if ignores:
                f.write("\n### Ignorés\n\n")
                for art, decision, explication in ignores:
                    f.write(f"- {art['title']} ({art['source_name']}) — *{decision}* : {explication}\n")
            if erreurs:
                f.write("\n### Erreurs\n\n")
                for art, msg in erreurs:
                    f.write(f"- {art['title']} → `{msg}`\n")
            if pannes:
                f.write(f"\n**Sources injoignables :** {', '.join(pannes)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
