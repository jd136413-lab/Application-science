# =====================================================================
# ONGLET « À VENIR » — NovaSTEM (01/11/2026, maquette 70, choix de Maxime)
# ---------------------------------------------------------------------
# Pendant le tri des titres, Claude signale déjà (liste à part) ceux qui
# annoncent un ÉVÉNEMENT DATÉ À VENIR : lancement, sortie d'un produit très
# attendu, résultats attendus, événement dans le ciel, grand sommet.
# Ici, pour quelques-uns de ces titres (MAX_PAR_PASSAGE), on lit le début de
# l'article et un petit appel à Claude rédige la carte (date, ce qui est
# prévu, pourquoi c'est important). Si l'événement est déjà dans la liste,
# on met seulement sa date à jour (retard, avance).
# Depuis le 02/11 (maquettes 78-79) : chaque carte a ses infos pratiques
# (lieu, heure exacte affichée à l'heure du téléphone, lignes « En pratique »,
# lien du direct, régions d'où l'on voit un événement du ciel). Sans « où »,
# pas de carte. Les lancements sont revérifiés à chaque passage (report,
# date enfin précise, heure, lien du direct) ; les autres dès qu'un article
# en reparle. Les téléphones qui suivent l'événement sont prévenus.
# Enfin, quand une avancée publiée raconte un événement de la liste (le jour
# J ou juste après), on relie les deux : la carte devient « C'est arrivé ».
# Coût : quelques centimes par mois au plus.
# Table Supabase : upcoming_events (migrations 009 et 011).
# =====================================================================

MAX_PAR_PASSAGE = 8        # articles examinés au plus par passage de l'agent (cartes nouvelles ou mises à jour)
COMPLETER_PAR_PASSAGE = 6  # anciennes cartes sans infos pratiques complétées par passage
HORIZON_JOURS = 540        # on ignore ce qui est prévu à plus de 18 mois
PART_MAX_FAMILLE = 0.25    # comme les fils : un domaine ≤ 25 % des événements à venir, sauf les grands événements
MIN_PAR_FAMILLE = 2        # au début (peu d'événements), chaque domaine a droit à 2 événements
# Rythme des nouvelles cartes (choix de Maxime, 04/11) : 5 à 8 par semaine.
# 01/01/2027 (Maxime : « même changement pour les À venir » = plus grand public) : 55 cartes sur 86 étaient à ★★★ et
# passaient donc tous les plafonds (23 fusées et satellites sur 56 cartes). Désormais seuls les GRANDS événements (public 3 : presque
# tout le monde est touché ou émerveillé, ou ★★★★ et plus) passent quand c'est plein.
SEMAINE_MAX = 8            # nouvelles cartes sur 7 jours glissants
SEMAINE_GRANDS = 14        # même les grands événements (sauf ★★★★) s'arrêtent là : au-delà, la note « public » est gonflée
FUSEES_MAX = 10            # lancements et essais de fusées dans l'onglet ; au-delà, seulement les grands événements
PASSAGE_MAX = 2            # nouvelles cartes par passage de l'agent
DOMAINE_SEMAINE_MAX = 2    # nouvelles cartes d'un même domaine sur 7 jours
FIL_SEMAINE_MAX = 5        # nouvelles cartes d'un même fil (Sciences / Technologies) sur 7 jours
LANCEMENTS_MAX = 2         # lancements spatiaux ajoutés au plus par passage
LANCEMENTS_JOURS = 120     # on regarde les lancements des 4 prochains mois
FICHIER_CALENDRIER = "calendrier_a_venir.json"   # événements connus longtemps à l'avance

import json
import os
import re
import sys
import unicodedata
from datetime import date, datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
    PARIS = ZoneInfo("Europe/Paris")
except Exception:                      # pragma: no cover
    ZoneInfo = None
    PARIS = timezone(timedelta(hours=1))

import requests

import economie
import videos

import notifications

CANDIDATS: list[dict] = []   # rempli par main.py pendant le tri des titres
ATTENDUS: list[str] = []     # événements du moment (veille → lendemain) : leurs articles passent en priorité

# Types (maquette 79, 02/11). « evenement » et « annonce » restent pour les anciennes cartes.
TYPES = ["lancement", "arrivee", "ciel", "sortie", "presentation", "salon", "sommet",
         "resultats", "decision", "prix", "mise_en_service", "essai"]
TYPES_ANCIENS = ["evenement", "annonce"]
# Régions du monde (visibilité des événements du ciel) : l'app compare avec le pays du téléphone.
REGIONS = ["europe", "afrique_nord", "afrique_ouest", "afrique_centre_est", "afrique_australe",
           "moyen_orient", "asie_centrale_sud", "asie_est", "asie_sud_est", "oceanie",
           "amerique_nord", "amerique_centrale", "amerique_sud"]
# Icônes des lignes « En pratique » (dessinées par l'app).
ICONES = ["lieu", "heure", "direction", "voir", "lune", "direct", "duree", "repere", "appareil",
          "qui", "prix", "info"]
COLONNES_PRATIQUES = ("event_utc", "event_end", "lieu", "pratique", "lien_direct", "lien_direct_nom",
                      "visible_regions", "visible_partiel", "visible_texte", "statut", "statut_raison", "verifie_le")
NOUVELLES_COLONNES = True    # passe à False si la migration 011 n'est pas encore faite
AUTRES_SOURCES = True        # passe à False si la migration 012 (autres_sources) n'est pas encore faite
MAX_AUTRES_SOURCES = 6

LIGNES_PAR_TYPE = """Lignes « pratique » (0 à 3 lignes, souvent 1 ou 2 ; chacune : "k" = icône, "t" = titre de 1 à 3 mots, "v" = 14 mots au plus).
25/11 (Maxime : trop de répétitions avec le résumé) : UNIQUEMENT ce qui sert à AGIR, jamais une explication (la mission, l'enjeu, ce qu'on saura vont dans le résumé, écrit à part). Selon le type :
- lancement, arrivee, essai, mise_en_service : "direct" Où suivre si la source le donne ; sinon AUCUNE ligne.
- ciel : "heure" Quand regarder (en heure LOCALE, valable partout : « après 1 h du matin jusqu'à l'aube ») ; "direction" Où regarder ; "voir" Comment (œil nu, jumelles, lunettes d'éclipse OBLIGATOIRES pour le Soleil) ; "lune" Conditions si utile.
- sortie : "appareil" Sur quoi (consoles, systèmes, pays) ; "prix" Prix annoncé (avec la monnaie et le pays) si connu.
- presentation, salon, sommet, prix : "direct" Où suivre (en ligne, sur place) ; "duree" Programme si utile.
- resultats, decision : en général AUCUNE ligne.
N'écris JAMAIS dans ces lignes la date ni le lieu (déjà affichés à part). Rien d'inventé : seulement ce que dit la source (ou une connaissance générale certaine, ex. « lunettes d'éclipse obligatoires »)."""

CONSIGNE = """Tu rédiges les cartes de l'onglet « À venir » de NovaSTEM, une application gratuite qui présente les avancées scientifiques et technologiques au grand public du monde entier (lycéens curieux, adultes sans formation scientifique), en français.

On te donne un article, la date d'aujourd'hui, et la liste des événements DÉJÀ dans l'onglet (numérotés, avec leur date).

1. "garder" : true seulement si l'article parle d'un ÉVÉNEMENT À VENIR qui intéresse le PLUS GRAND NOMBRE (tous les domaines : ciel, santé, animaux et nature, climat, énergie, transports, technologie, IA, jeux vidéo, espace…), avec une DATE (un jour, un mois, ou au moins « d'ici fin <mois> ») ET un LIEU connus (pour le ciel : les régions du monde d'où on le voit). Sinon false (date vague comme « bientôt », événement passé, rumeur, sujet commercial sans intérêt technique, ou lieu inconnu).
   TEST DU GRAND PUBLIC (Maxime, 01/01/2027) : l'événement doit passer par une porte évidente. « Concerne » : il change la santé, l'argent, la maison ou les droits de beaucoup de gens (loi, médicament contre une maladie répandue, règle sur les téléphones). « Émerveille » : on a envie de le voir ou d'y participer (éclipse, astronautes, comptage d'oiseaux, robot). « Change le monde » : une grande première (premier vaccin de son genre, énergie nouvelle). « En parle » : tout le monde en parlera ce jour-là (COP, Nobel, CES, jeu vidéo très attendu). Écris d'abord "accroche" : ce qu'on dirait à un ami pour lui donner envie de noter la date, 15 mots au plus, sans mot technique. Pas d'accroche vraie et simple : "garder" = false.
   UN SEUL PAYS NE SUFFIT PAS (Maxime, 01/01/2027) : une loi, un service, un chantier, une usine ou un comptage qui ne concerne que les habitants d'UN pays (France comprise) → "garder" = false, sauf vrai angle mondial dans l'article (plusieurs pays font la même chose, première qui fait école) ; le titre le dit alors (« après l'Australie, la France veut fixer un âge minimum »). Une seule carte pour un même sujet dans plusieurs pays. Ne sont PAS concernés : une règle de toute l'Union européenne, un exploit ou une grande première qui intéresse partout où qu'elle ait lieu, un salon mondial, un vol d'Ariane.
   "public" : 3 = presque tout le monde est touché ou émerveillé (rare : quelques-uns par mois) ; 2 = beaucoup de curieux ; 1 = seulement les passionnés du domaine, et alors "garder" = false.
   TOUJOURS false, même très repris par la presse spécialisée : premier vol ou nouvel essai d'un petit lanceur, satellite ordinaire (sauf s'il part sur Ariane), étape technique d'un projet (essai de moteur, livraison, signature), nouvelle génération de processeur ou de composant, mise à jour de logiciel, congrès réservé aux professionnels, résultats financiers, essai clinique de début (phase 1 ou 2).
   EXCEPTION : si l'article annonce le REPORT, l'AVANCE, l'ANNULATION ou la date précise d'un événement DÉJÀ dans la liste, "garder" = true et "meme_que" = son numéro.
2. "meme_que" : si c'est le MÊME événement qu'un de la liste (même formulé autrement), son numéro ; sinon -1. Donne alors les infos de CET article (la date a peut-être changé).
3. "statut" : "annule" si l'article dit que l'événement est annulé ; "reporte" s'il est repoussé ; sinon "prevu". "raison" : la raison du report ou de l'annulation si l'article la donne (« météo », « problème technique »…), sinon "".
4. "date" : AAAA-MM-JJ. "precision" : "jour" si le jour est connu ; "mois" si seul le mois est connu (date = le 1er du mois) ; "avant" si l'article dit seulement « d'ici fin <mois> », « avant la fin de l'année », « au premier trimestre » (date = le DERNIER jour possible). "fin" : AAAA-MM-JJ du dernier jour pour un événement sur plusieurs jours (salon, sommet), sinon "".
5. "heure" : HH:MM de début si l'article la donne, à l'heure LOCALE du lieu ou du fuseau cité ; "fuseau" : le fuseau de cette heure au format IANA (ex. "Europe/Paris", "America/New_York", "UTC") ; sinon "" et "". Pour le ciel (étoiles filantes…), pas d'heure : elle va dans les lignes pratiques, en heure locale.
6. "type" (catégorie affichée entre parenthèses) : lancement (Lancement : fusée, satellite, mission habitée), arrivee (Mission spatiale : une sonde arrive, survole ou se pose), ciel (Dans le ciel : éclipse, pluie d'étoiles filantes, comète), sortie (Sortie d'un produit), presentation (Présentation officielle : une entreprise ou une agence dévoile une nouveauté), salon (Salon ou conférence : CES, COP, grand congrès ; les sommets aussi), resultats (Résultats d'une étude : essai clinique, grande expérience), decision (Décision officielle : autorisation, loi), prix (Remise de prix), essai (Premier essai : premier vol, premier test) ou mise_en_service (Mise en service).
7. "titre" : « Sujet : phrase » (12 mots au plus, verbe au présent ou au futur, sans point final). Il dit d'abord ce qui étonne ou ce que ça change pour les gens, pas l'étape technique (« un astéroïde gros comme une montagne passe près de la Terre », pas « passage rapproché de 1999 AN10 »), sans jamais exagérer. Il est compréhensible par quelqu'un qui n'a jamais entendu parler du sujet (pas de nom propre inconnu du grand public, pas de jargon). Ex. « Objets : consoles et casques auront une batterie à changer soi-même ». Dans la liste de l'app, le « Sujet : » est masqué (l'icône et le type le disent déjà) : la phrase après les deux-points doit se comprendre SEULE et rester courte (8 mots au plus). Elle nomme donc elle-même qui agit (« la Corée du Sud lance… », jamais « sa fusée », « son robot » qui renverrait au sujet masqué). Noms de fusées et de missions sous leur forme française usuelle quand elle existe (« Longue Marche 10A », pas « Long March 10A »).
8. "lieu" : où ça se passe, court, en français (« Antalya, en Turquie », « Starbase, au Texas (États-Unis) », « En orbite autour de Mercure », « En ligne »). Pour le ciel : "".
9. "pratique" : les lignes pratiques (voir plus bas).
10. "lien_direct" : adresse d'une page officielle où suivre l'événement EN DIRECT, seulement si l'article la donne ; "lien_direct_nom" son nom court (« Chaîne YouTube de SpaceX ») ; sinon "" et "".
11. Pour le ciel seulement : "visible_regions" (régions d'où on le voit en entier), "visible_partiel" (régions d'où on le voit en partie, ex. éclipse partielle), choisies parmi : """ + ", ".join(REGIONS) + """ ; "visible_texte" (« Partout dans l'hémisphère nord », « Chili, Argentine et ouest de l'Afrique »). Pour les autres types : listes vides et "".
12. "prevu" : 1 à 2 phrases simples, ce qui doit se passer. "pourquoi" : 1 phrase courte (20 mots au plus, affichée sous le titre dans la liste), pourquoi c'est important ou attendu. Ne commence jamais par « Et après » ni par une question.
13. "famille" (domaine) et "importance" de 1 à 5 (même barème exigeant que les avancées : la plupart à 1 ou 2, 3 pour un événement dont les journaux télévisés parleront, 4-5 seulement pour un événement historique). Entre deux notes, la plus basse : ne monte jamais une note pour faire entrer une carte.

""" + LIGNES_PAR_TYPE

_LIGNE = {"type": "object", "properties": {"k": {"type": "string", "enum": ICONES}, "t": {"type": "string"},
                                          "v": {"type": "string"}},
          "required": ["k", "t", "v"], "additionalProperties": False}
_REGIONS = {"type": "array", "items": {"type": "string", "enum": REGIONS}}

SCHEMA = {
    "type": "object",
    "properties": {
        "accroche": {"type": "string"},
        "public": {"type": "integer", "enum": [1, 2, 3]},
        "garder": {"type": "boolean"},
        "meme_que": {"type": "integer"},
        "statut": {"type": "string", "enum": ["prevu", "reporte", "annule"]},
        "raison": {"type": "string"},
        "date": {"type": "string"},
        "precision": {"type": "string", "enum": ["jour", "mois", "avant"]},
        "fin": {"type": "string"},
        "heure": {"type": "string"},
        "fuseau": {"type": "string"},
        "type": {"type": "string", "enum": TYPES},
        "titre": {"type": "string"},
        "lieu": {"type": "string"},
        "pratique": {"type": "array", "items": _LIGNE},
        "lien_direct": {"type": "string"},
        "lien_direct_nom": {"type": "string"},
        "visible_regions": _REGIONS,
        "visible_partiel": _REGIONS,
        "visible_texte": {"type": "string"},
        "prevu": {"type": "string"},
        "pourquoi": {"type": "string"},
        "famille": {"type": "string"},
        "importance": {"type": "integer"},
    },
    "required": ["accroche", "public", "garder", "meme_que", "statut", "raison", "date", "precision", "fin", "heure", "fuseau", "type",
                 "titre", "lieu", "pratique", "lien_direct", "lien_direct_nom", "visible_regions", "visible_partiel",
                 "visible_texte", "prevu", "pourquoi", "famille", "importance"],
    "additionalProperties": False,
}

CONSIGNE_COMPLETER = """Tu complètes une carte de l'onglet « À venir » de NovaSTEM (application gratuite d'avancées scientifiques et technologiques pour le grand public du monde entier, en français). La carte existe déjà (titre, date, type, ce qui est prévu) ; il lui manque les infos pratiques.

On te donne la carte et le texte de sa source. Remplis :
- "lieu" : où ça se passe, court, en français (« Antalya, en Turquie », « Starbase, au Texas (États-Unis) », « En orbite autour de Mercure », « En ligne »). Pour le ciel : "".
- "pratique" : les lignes pratiques (voir plus bas).
- "lien_direct" / "lien_direct_nom" : seulement si la source donne une page officielle pour suivre en direct ; sinon "".
- Pour le ciel : "visible_regions", "visible_partiel" (parmi : """ + ", ".join(REGIONS) + """) et "visible_texte". Sinon listes vides et "".
- "possible" : false si la source ne permet pas de savoir où ça se passe (ou, pour le ciel, d'où on le voit).
Rien d'inventé.

""" + LIGNES_PAR_TYPE

SCHEMA_COMPLETER = {
    "type": "object",
    "properties": {"possible": {"type": "boolean"}, "lieu": {"type": "string"},
                   "pratique": {"type": "array", "items": _LIGNE},
                   "lien_direct": {"type": "string"}, "lien_direct_nom": {"type": "string"},
                   "visible_regions": _REGIONS, "visible_partiel": _REGIONS, "visible_texte": {"type": "string"}},
    "required": ["possible", "lieu", "pratique", "lien_direct", "lien_direct_nom", "visible_regions",
                 "visible_partiel", "visible_texte"],
    "additionalProperties": False,
}

CONSIGNE_LIENS = """On te donne des événements attendus (numérotés E0, E1…) et des avancées qui viennent d'être publiées (A0, A1…).
Renvoie dans "liens" les paires où l'avancée RACONTE ce qui s'est passé lors de l'événement (le lancement a eu lieu, le produit est sorti, les résultats sont tombés…). Seulement si c'est clairement le même événement. Liste vide sinon."""
SCHEMA_LIENS = {
    "type": "object",
    "properties": {"liens": {"type": "array", "items": {
        "type": "object", "properties": {"e": {"type": "integer"}, "a": {"type": "integer"}},
        "required": ["e", "a"], "additionalProperties": False}}},
    "required": ["liens"], "additionalProperties": False,
}


def _appel(client, modele_id, consigne, contenu, schema, conso, max_tokens=2000, **options):
    # 25/11 (économie sans perte) : la consigne est mise en cache ; relue à 10 % du prix quand
    # plusieurs appels de suite utilisent la même (compléments de cartes, liens…).
    rep = client.messages.create(
        model=modele_id, max_tokens=max_tokens,
        system=[{"type": "text", "text": consigne, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": contenu}],
        output_config={"format": {"type": "json_schema", "schema": schema}},
        **economie.params_modele(modele_id), **options,
    )
    u = rep.usage
    # écriture du cache comptée 1,25 fois, lecture 0,1 fois le prix d'entrée
    conso["in"] += int((u.input_tokens or 0) + 1.25 * (getattr(u, "cache_creation_input_tokens", 0) or 0)
                       + 0.1 * (getattr(u, "cache_read_input_tokens", 0) or 0))
    conso["out"] += u.output_tokens or 0
    texte = "".join(b.text for b in rep.content if getattr(b, "type", "") == "text")
    try:
        return json.loads(texte[texte.find("{"):texte.rfind("}") + 1])
    except Exception:
        return {}


def _url(db) -> str:
    return db.base.rsplit("/", 1)[0] + "/upcoming_events"


_SELECT_BASE = "id,title,prevu,pourquoi,type,event_date,event_time,precision,previous_date,source_url,source_name,advance_id,feed,family,importance"


TRADUCTIONS = True          # colonne « traductions » (migration 015)


def _lire(db, depuis: date) -> list[dict] | None:
    """Événements à partir de `depuis`. None si la table n'existe pas encore."""
    global NOUVELLES_COLONNES
    global AUTRES_SOURCES
    global TRADUCTIONS
    essais = []
    if NOUVELLES_COLONNES and AUTRES_SOURCES and TRADUCTIONS:
        essais.append(_SELECT_BASE + "," + ",".join(COLONNES_PRATIQUES) + ",autres_sources,traductions")
    if NOUVELLES_COLONNES and AUTRES_SOURCES:
        essais.append(_SELECT_BASE + "," + ",".join(COLONNES_PRATIQUES) + ",autres_sources")
    if NOUVELLES_COLONNES:
        essais.append(_SELECT_BASE + "," + ",".join(COLONNES_PRATIQUES))
    for select in essais + [_SELECT_BASE]:
        r = requests.get(_url(db), headers=db.headers, timeout=30, params={
            "select": select, "event_date": f"gte.{depuis.isoformat()}", "order": "event_date.asc", "limit": "400"})
        if r.status_code == 404 or (r.status_code >= 400 and "upcoming_events" in r.text and "column" not in r.text):
            return None
        if r.status_code >= 400 and "column" in r.text and select != _SELECT_BASE:
            if "traductions" in select:
                TRADUCTIONS = False         # migration 015 pas encore faite : titres des notifications en français
            elif "autres_sources" in select:
                AUTRES_SOURCES = False      # migration 012 pas encore faite : une seule source par carte
            else:
                NOUVELLES_COLONNES = False  # migration 011 pas encore faite : on continue sans les infos pratiques
            continue
        r.raise_for_status()
        return r.json()
    return None


def _sans_colonnes_nouvelles(ligne: dict) -> dict:
    """Avant la migration 011 : on retire les nouvelles colonnes et on ramène les nouveaux
    types et la précision « avant » à ce que l'ancienne table accepte."""
    l = {k: v for k, v in ligne.items() if k not in COLONNES_PRATIQUES}
    if l.get("type") and l["type"] not in ("lancement", "sortie", "resultats", "ciel", "evenement", "annonce"):
        l["type"] = "evenement"
    if l.get("precision") == "avant":
        l["precision"] = "mois"
    l.pop("event_end", None)
    return l


def _inserer(db, ligne: dict) -> dict | None:
    if not NOUVELLES_COLONNES:
        ligne = _sans_colonnes_nouvelles(ligne)
    p = requests.post(_url(db), headers=dict(db.headers, Prefer="return=representation,resolution=ignore-duplicates"),
                      json=ligne, timeout=30, params={"select": "*", "on_conflict": "source_url"})
    p.raise_for_status()
    return p.json()[0] if p.json() else None


def _meme_sujet(e: dict, art: dict) -> bool:
    """17/12 (suivi qualité) : un article sur Squadron 42 a été rattaché à la carte The Duskbloods (date changée,
    fausse alerte « reporté »). Garde-fou gratuit : au moins un nom propre du titre de la carte doit figurer dans
    l'article. Titre sans nom propre : pas de contrôle."""
    def norm(t):
        return "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn").lower()
    titre = (e.get("title") or "").split(" : ", 1)[-1]
    # début du nom (5 lettres, sans accent) : « Géminides » trouve « Geminids », « Mercure » « Mercury »
    noms = {norm(m)[:5] for m in re.findall(r"\b[A-ZÀ-Ý][\w\-]{3,}", titre)} - _NOMS_TRADUITS
    if not noms:
        return True
    texte = norm(f"{art.get('title', '')} {art.get('text', '')[:3500]}")
    return any(n in texte for n in noms)


def _jumelle(futurs: list[dict], ligne: dict) -> dict | None:
    """21/12 (suivi qualité) : « Fusées : Starship tente son 16e vol après une fuite » a été créée à côté de
    « Starship : la plus grande fusée du monde repart en test » (même vol, même jour), et le contrôle des doublons
    ne l'a pas vue. Garde-fou gratuit : même type, dates à un jour près et un nom propre du nouveau titre présent
    dans le titre d'une carte existante = même événement."""
    def norm(t):
        return "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn").lower()
    try:
        jour = date.fromisoformat(str(ligne.get("event_date"))[:10])
    except ValueError:
        return None
    titre = (ligne.get("title") or "").split(" : ", 1)[-1]
    noms = {norm(m)[:5] for m in re.findall(r"\b[A-ZÀ-Ý][\w\-]{3,}", titre)} - _NOMS_TRADUITS - _NOMS_COMMUNS
    if not noms:
        return None
    for e in futurs:
        try:
            ecart = abs((date.fromisoformat(str(e.get("event_date"))[:10]) - jour).days)
        except ValueError:
            continue
        # date au jour près des deux côtés : deux estimations « avant fin mars » ne disent pas le même jour
        if ecart <= 1 and (e.get("precision") or "jour") == "jour" and (ligne.get("precision") or "jour") == "jour" \
                and e.get("type") == ligne.get("type") and not e.get("advance_id") \
                and any(n in norm(e.get("title")) for n in noms):
            return e
    return None


# Noms trop courants pour désigner un seul événement (agences, entreprises aux nombreux lancements)
_NOMS_COMMUNS = {"nasa", "space", "agenc", "europ", "fusee", "satel", "lance", "premi"}


# Noms français dont l'anglais commence autrement (China, Japan, Sun, Moon…) : ne servent pas au contrôle
_NOMS_TRADUITS = {"chine", "japon", "turqu", "solei", "lune", "terre", "allem", "hongr", "royau", "afriq", "ameri",
                  "inde", "espag", "itali", "austr", "coree", "suede", "corea"}


def _ajouter_source(db, e: dict, art: dict, log) -> None:
    """Un autre média parle du même événement : on l'ajoute aux sources de la carte."""
    if not AUTRES_SOURCES:
        return
    nom, url = art.get("source_name") or "", art.get("url") or ""
    deja = e.get("autres_sources") or []
    if not nom or not url or nom == e.get("source_name") or url == e.get("source_url") \
            or any(s.get("nom") == nom or s.get("url") == url for s in deja) or len(deja) >= MAX_AUTRES_SOURCES:
        return
    d = art.get("published_at")
    principal = sys.modules.get("__main__")       # main.py : liste des sources en français / espagnol
    langue = getattr(principal, "langue_source", lambda n: "en")(nom)
    source = {"nom": nom, "url": url, "langue": langue,
              "date": d.date().isoformat() if hasattr(d, "date") else ""}
    try:
        requests.patch(_url(db), headers=dict(db.headers, Prefer="return=minimal"), timeout=30,
                       params={"id": f"eq.{e['id']}"}, json={"autres_sources": deja + [source]}).raise_for_status()
        e["autres_sources"] = deja + [source]
        log(f"  🔗 À venir : + source {nom} pour « {e['title'][:60]} »")
    except Exception as ex:
        log(f"  ⚠ À venir : source non ajoutée ({str(ex)[:80]})")


def _modifier(db, e: dict, champs: dict) -> None:
    """Met à jour une carte (et la copie locale `e`)."""
    if not NOUVELLES_COLONNES:
        champs = _sans_colonnes_nouvelles(champs)
    if not champs:
        return
    champs = dict(champs, updated_at=datetime.now(timezone.utc).isoformat())
    requests.patch(_url(db), headers=dict(db.headers, Prefer="return=minimal"), timeout=30,
                   params={"id": f"eq.{e['id']}"}, json=champs).raise_for_status()
    e.update(champs)


# ------------------------------------------------------------------ dates

def _instant(d: str, heure: str, fuseau: str) -> datetime | None:
    """« 2026-11-30 », « 14:00 », « America/Chicago » → instant UTC."""
    if not re.fullmatch(r"[0-2]\d:[0-5]\d", heure or "") or ZoneInfo is None:
        return None
    try:
        tz = ZoneInfo(fuseau or "Europe/Paris")
        return datetime.fromisoformat(f"{d[:10]}T{heure}").replace(tzinfo=tz).astimezone(timezone.utc)
    except Exception:
        return None


def _date_valide(texte: str, aujourd_hui: date) -> date | None:
    """Date d'un événement à venir : « AAAA-MM-JJ », entre aujourd'hui et l'horizon (18 mois).
    Remise le 05/11 : elle avait disparu le 02/11, et plus aucune carte ne venait des articles."""
    try:
        d = date.fromisoformat(texte.strip()[:10])
    except Exception:
        return None
    if d < aujourd_hui or d > aujourd_hui + timedelta(days=HORIZON_JOURS):
        return None
    return d


def _date_du_mois(texte: str, precision) -> str:
    """« en janvier », lu le 5 janvier : la date donnée est le 1er, déjà passé. On prend la fin du mois."""
    try:
        return _fin_de_mois(date.fromisoformat(texte.strip()[:10])).isoformat() if precision == "mois" else texte
    except ValueError:
        return texte


def _fin_valide(texte: str, debut: date) -> str | None:
    try:
        f = date.fromisoformat(texte.strip()[:10])
    except Exception:
        return None
    return f.isoformat() if debut < f <= debut + timedelta(days=60) else None


def _fin_de_mois(d: date) -> date:
    return (d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def _champs_quand(d: date, precision: str, utc: datetime | None) -> dict:
    """Champs de date communs. `event_time` (heure de Paris) reste rempli pour les anciennes versions de l'app.
    28/12 (Maxime) : « en janvier » est rangé au DERNIER jour du mois. Au 1er, la carte disparaissait de l'onglet dès
    le 2 janvier, avant l'événement. L'app n'affiche que « janvier 2027 » : rien ne change à l'écran."""
    if utc is None and precision == "mois":
        d = _fin_de_mois(d)
    if utc is not None:
        p = utc.astimezone(PARIS)
        return {"event_date": p.date().isoformat(), "precision": "jour", "event_utc": utc.isoformat(),
                "event_time": f"{p:%H:%M}"}
    return {"event_date": d.isoformat(), "precision": precision if precision in ("jour", "mois", "avant") else "jour",
            "event_utc": None, "event_time": None}


# ------------------------------------------------------------------ infos pratiques

def _pratique(lignes) -> list[dict] | None:
    out = []
    for x in lignes or []:
        if not isinstance(x, dict):
            continue
        k, t, v = x.get("k"), " ".join(str(x.get("t", "")).split()), " ".join(str(x.get("v", "")).split())
        if k in ICONES and t and v:
            out.append({"k": k, "t": t[:40], "v": v[:180]})
    return out[:4] or None


def _lien(url: str) -> str | None:
    url = (url or "").strip()
    return url if re.match(r"https?://[^\s]+$", url) else None


def _champs_pratiques(r: dict, type_: str) -> dict:
    ciel = type_ == "ciel"
    return {
        "lieu": None if ciel else (" ".join(str(r.get("lieu", "")).split())[:120] or None),
        "pratique": _pratique(r.get("pratique")),
        "lien_direct": _lien(r.get("lien_direct", "")),
        "lien_direct_nom": (" ".join(str(r.get("lien_direct_nom", "")).split())[:80] or None) if _lien(r.get("lien_direct", "")) else None,
        "visible_regions": [x for x in r.get("visible_regions") or [] if x in REGIONS] or None if ciel else None,
        "visible_partiel": [x for x in r.get("visible_partiel") or [] if x in REGIONS] or None if ciel else None,
        "visible_texte": (" ".join(str(r.get("visible_texte", "")).split())[:160] or None) if ciel else None,
    }


def _complet(ch: dict, type_: str) -> bool:
    """Règle de Maxime (02/11) : sans « où » (ou, pour le ciel, sans « d'où on le voit »), pas de carte."""
    return bool(ch.get("visible_regions") or ch.get("visible_partiel")) if type_ == "ciel" else bool(ch.get("lieu"))


_MOIS_FR = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def _date_dans_blocs(db, e: dict, ancienne: str, nouvelle: str, log) -> None:
    """13/12 (suivi qualité, 4 cas : Astra, Vega-C, Starship, Themis) : quand la date change, le résumé à blocs
    gardait l'ancienne date écrite en toutes lettres (« La date du 31 décembre 2026… »). On la remplace."""
    def fr(d):
        j = int(d[8:10])
        return [f"{j} {_MOIS_FR[int(d[5:7]) - 1]} {d[:4]}"] + ([f"1er {_MOIS_FR[int(d[5:7]) - 1]} {d[:4]}"] if j == 1 else [])
    try:
        r = requests.get(_url(db), headers=db.headers, timeout=30, params={"select": "blocs", "id": f"eq.{e['id']}"})
        blocs = (r.json() or [{}])[0].get("blocs") if r.status_code < 300 else None
        if not blocs:
            return
        texte = json.dumps(blocs, ensure_ascii=False)
        neuf = texte
        for a in fr(ancienne):
            neuf = neuf.replace(a, fr(nouvelle)[0])
        # 22/12 (suivi qualité, Ariane 6 : « dans la nuit du 21 au 22 décembre » gardé après le report au 23)
        jn, mn = int(nouvelle[8:10]), _MOIS_FR[int(nouvelle[5:7]) - 1]
        ja, ma = int(ancienne[8:10]), _MOIS_FR[int(ancienne[5:7]) - 1]
        if jn > 1:
            neuf = re.sub(rf"\bnuit du {ja - 1} au {ja} {ma}\b", f"nuit du {jn - 1} au {jn} {mn}", neuf)
        if neuf != texte:
            _modifier(db, e, {"blocs": json.loads(neuf)})
            log(f"  ✎ À venir : ancienne date remplacée dans le résumé de « {e['title'][:50]} »")
    except Exception as ex:     # jamais bloquant
        log(f"  · À venir : date du résumé non mise à jour ({ex})")


def _ecart_heures(a, b) -> float:
    lire = lambda x: datetime.fromisoformat(str(x).replace("Z", "+00:00"))
    return abs((lire(b) - lire(a)).total_seconds()) / 3600


def _changement(db, e: dict, nouveau: dict, statut: str, raison: str, log) -> bool:
    """Applique une nouvelle date / un nouveau statut à une carte existante. Prévient les téléphones
    qui suivent l'événement (« Me le rappeler ») en cas de report, d'avance ou d'annulation."""
    ancienne = e.get("event_date")
    ancien_utc = e.get("event_utc")
    champs: dict = {"verifie_le": datetime.now(timezone.utc).isoformat()}
    if statut == "annule":
        if e.get("statut") == "annule":
            _modifier(db, e, champs)
            return False
        champs.update(statut="annule", statut_raison=raison or None)
        _modifier(db, e, champs)
        log(f"  ✕ À venir : annulé « {e['title'][:60]} »")
        notifications.envoyer_changement(e, "annule", log)
        return True
    date_change = nouveau["event_date"] != ancienne
    # Heure ajoutée ou retirée : minuit, ou le soir américain, tombe un autre jour selon le fuseau. Ce n'est pas un
    # report (Game Awards, 10/12 ; GTA 6, sorti le 19/11 comme prévu mais affiché « reporté » : 28/12, Maxime).
    if date_change and ancienne and bool(ancien_utc) != bool(nouveau.get("event_utc")) and \
            abs((date.fromisoformat(str(nouveau["event_date"])[:10]) - date.fromisoformat(str(ancienne)[:10])).days) == 1:
        date_change = False
    # « En janvier » rangé au 1er puis au 31 : même mois, rien n'a changé.
    if e.get("precision") == nouveau["precision"] == "mois" and str(ancienne)[:7] == str(nouveau["event_date"])[:7]:
        date_change = False
    # Une date plus précise (mois → jour, « d'ici fin … » → jour) remplace toujours l'ancienne.
    plus_precis = (e.get("precision") or "jour") != "jour" and nouveau["precision"] == "jour"
    heure_change = bool(nouveau.get("event_utc") and ancien_utc) and _ecart_heures(ancien_utc, nouveau["event_utc"]) >= 0.5
    # date rangée un jour à côté à cause du fuseau : corrigée sans alerte ni « Reporté »
    decalee = not date_change and nouveau["event_date"] != ancienne and nouveau["precision"] == "jour"
    if not (date_change or heure_change or plus_precis or decalee or (nouveau.get("event_utc") and not ancien_utc)):
        _modifier(db, e, champs)
        return False
    precision_avant = e.get("precision") or "jour"
    champs.update(nouveau)
    report = False
    if date_change and precision_avant == "jour" and nouveau["precision"] == "jour":
        report = nouveau["event_date"] > ancienne
        # moins d'un jour d'écart réel (minuit passé) : la date change, mais personne n'a rien reporté
        petit = bool(ancien_utc and nouveau.get("event_utc")) and _ecart_heures(ancien_utc, nouveau["event_utc"]) < 20
        champs["previous_date"] = ancienne if report and not petit else None
        champs["statut"] = "reporte" if report and not petit else "prevu"
        champs["statut_raison"] = (raison or None) if report and not petit else None
        if petit:
            date_change, heure_change = False, True
    elif date_change and ancienne and not plus_precis:
        # 18/12 (suivi qualité) : « d'ici fin 2026 » → « d'ici fin 2027 » envoyait « avance » (Nebula-1, Hyperbola-3).
        report = str(nouveau["event_date"])[:10] > str(ancienne)[:10]
    _modifier(db, e, champs)
    if str(nouveau["event_date"])[:10] != str(ancienne or "")[:10] and ancienne:
        _date_dans_blocs(db, e, str(ancienne)[:10], str(nouveau["event_date"])[:10], log)
    log(f"  ⏱ À venir : « {e['title'][:60]} » {ancienne} → {nouveau['event_date']}"
        f"{' ' + str(nouveau.get('event_time')) if nouveau.get('event_time') else ''} ({nouveau['precision']})")
    if precision_avant == "jour" and nouveau["precision"] != "jour":
        pass                                                      # date moins précise (correction) : pas d'alerte
    elif precision_avant != "jour" and plus_precis and not report:
        notifications.envoyer_changement(e, "precise", log)       # « d'ici fin … » → date exacte
    elif date_change:
        notifications.envoyer_changement(e, "reporte" if report else "avance", log)
    elif heure_change:
        # 28/12 (Maxime) : une heure de tir qui bouge le même jour envoyait « Reporté » aux téléphones.
        notifications.envoyer_changement(e, "precise", log)
    return True


# ------------------------------------------------------------------ dates vérifiées sur le web (28/12, Maxime)
# « Vérifier absolument les dates, et arrêter de mettre reporté alors que la plupart du temps ce n'est pas le cas. »
# 1) Un article ne suffit plus pour reporter, avancer ou annuler une carte : la nouvelle date doit être retrouvée sur
#    le web, sur 2 sites différents. Sinon la carte ne bouge pas. (Les lancements suivent le calendrier officiel.)
# 2) À chaque passage, les cartes les plus urgentes sont revérifiées : événement proche, puis carte pas vérifiée depuis
#    longtemps. Un événement passé est repris par bilans.py (onglet « Passé »).
# Seulement avec la chaîne (la session cherche sur le web, sans coût) : l'agent payant n'a pas cet outil.

VERIFIER_PAR_PASSAGE = 6
OUTIL_WEB = [{"type": "web_search_20250305", "name": "web_search"}]

CONSIGNE_DATE = """Tu vérifies la DATE d'un événement de l'onglet « À venir » de NovaSTEM. Cherche sur le web (site officiel d'abord, puis médias récents) et ouvre les pages : ne réponds jamais de mémoire ni d'après un simple titre.

"verdict" :
- "confirme" : la date de la carte est toujours la bonne (ou aucune source plus récente ne la contredit) ;
- "change" : la date de la carte est fausse ou dépassée, et une autre date (jour, mois ou « d'ici fin … ») est annoncée ;
- "eu_lieu" : l'événement a déjà eu lieu ;
- "annule" : l'organisateur l'a annulé ;
- "inconnu" : rien de fiable.
Un décalage dû au fuseau horaire (le soir aux États-Unis = le lendemain à Paris) n'est PAS un changement de date. Une rumeur n'est pas une source.

"date" (AAAA-MM-JJ), "precision" ("jour", "mois" ou "avant" = d'ici cette date, dernier jour possible), "heure" (HH:MM, heure locale) et "fuseau" (IANA) si l'heure est connue, sinon "" : la date juste d'après tes sources, ou la date réelle si l'événement a eu lieu. Une période comme « printemps » ou « courant 2027 » : "avant" avec le dernier jour de la période.
"raison" : pourquoi la date a changé, en quelques mots en français (« météo », « problème technique »), sinon "".
"sources" : les adresses des pages OUVERTES qui donnent cette date, sur 2 sites différents au moins, sinon le changement est refusé."""

SCHEMA_DATE = {
    "type": "object",
    "properties": {"verdict": {"type": "string", "enum": ["confirme", "change", "eu_lieu", "annule", "inconnu"]},
                   "date": {"type": "string"}, "precision": {"type": "string", "enum": ["jour", "mois", "avant"]},
                   "heure": {"type": "string"}, "fuseau": {"type": "string"}, "raison": {"type": "string"},
                   "sources": {"type": "array", "items": {"type": "string"}}},
    "required": ["verdict", "date", "precision", "heure", "fuseau", "raison", "sources"], "additionalProperties": False,
}


def _web_possible(client) -> bool:
    return client.__class__.__name__ == "ClientRelais"


def _demander_date(client, modele_id, e: dict, aujourd_hui: date, conso, indice: str = "") -> dict:
    precision = {"mois": " (mois seulement)", "avant": " (au plus tard)"}.get(e.get("precision") or "jour", "")
    contenu = (f"Aujourd'hui : {aujourd_hui.isoformat()}\nCarte : {e['title']}\nDate affichée : {e['event_date']}{precision}\n"
               f"Lieu : {e.get('lieu') or ''}\nCe qui est prévu : {e.get('prevu') or ''}\n"
               f"Source d'origine : {e.get('source_name') or ''} {e.get('source_url') or ''}" + (f"\n{indice}" if indice else ""))
    return _appel(client, modele_id, CONSIGNE_DATE, contenu, SCHEMA_DATE, conso, 1500, tools=OUTIL_WEB)


def _deux_sites(sources) -> bool:
    sites = {re.sub(r"^www\.", "", m.group(1).lower()) for m in (re.match(r"https?://([^/\s]+)", str(x)) for x in sources or []) if m}
    return len(sites) >= 2


def _date_prouvee(r: dict, aujourd_hui: date) -> dict | None:
    """Champs de la nouvelle date si elle est utilisable (2 sites différents, date à venir), sinon None."""
    if r.get("verdict") != "change" or not _deux_sites(r.get("sources")):
        return None
    d = _date_valide(_date_du_mois(str(r.get("date", "")), r.get("precision")), aujourd_hui)
    if d is None:
        return None
    return _champs_quand(d, r.get("precision", "jour"), _instant(d.isoformat(), str(r.get("heure", "")).strip(),
                                                               str(r.get("fuseau", "")).strip()))


def a_verifier(cartes: list[dict], aujourd_hui: date) -> list[dict]:
    """Cartes à revérifier, la plus urgente d'abord."""
    def rang(e):
        if e.get("advance_id") or e.get("statut") in ("annule", "lance", "echec"):
            return None
        jour = date.fromisoformat(str(e["event_date"])[:10])
        fin = date.fromisoformat(str(e.get("event_end") or e["event_date"])[:10])
        vu = str(e.get("verifie_le") or "")[:10]
        depuis = (aujourd_hui - date.fromisoformat(vu)).days if vu else 999
        if fin < aujourd_hui:                                          # passé : bilans.py cherche ce qui s'est produit
            return None
        if str(e.get("source_url", "")).startswith(LL2) or e.get("type") == "ciel":
            return None                                                # calendrier officiel, astronomie : déjà sûrs
        if (jour - aujourd_hui).days <= 14:
            return (1, jour.toordinal()) if depuis >= 3 else None
        return (2, -depuis) if depuis >= 21 else None
    rangs = [(rang(e), k, e) for k, e in enumerate(cartes)]
    return [e for _, _, e in sorted((x for x in rangs if x[0] is not None), key=lambda x: x[:2])]


def verifier_dates(db, client, modele_id, cartes: list[dict], aujourd_hui: date, conso: dict, log) -> int:
    if not _web_possible(client):
        return 0
    n = 0
    for e in a_verifier(cartes, aujourd_hui)[:VERIFIER_PAR_PASSAGE]:
        try:
            r = _demander_date(client, modele_id, e, aujourd_hui, conso)
            verdict = r.get("verdict")
            nouveau = _date_prouvee(r, aujourd_hui)
            if nouveau:
                n += _changement(db, e, nouveau, "prevu", " ".join(str(r.get("raison", "")).split())[:80], log)
            elif verdict == "annule" and _deux_sites(r.get("sources")):
                n += _changement(db, e, {}, "annule", " ".join(str(r.get("raison", "")).split())[:80], log)
            elif verdict in ("confirme", "eu_lieu", "inconnu"):
                _modifier(db, e, {"verifie_le": datetime.now(timezone.utc).isoformat()})
                log(f"  ✔ À venir : date vérifiée ({verdict}) « {e['title'][:60]} »")
            else:
                log(f"  · À venir : changement refusé, pas 2 sites « {e['title'][:60]} »")
        except Exception as ex:
            log(f"  ⚠ À venir : date non vérifiée « {e.get('title', '?')[:40]} » ({str(ex)[:60]})")
    return n


# ------------------------------------------------------------------ calendrier (rempli à la main)

CALENDRIER_URLS: set[str] = set()


def _lire_calendrier() -> list[dict]:
    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), FICHIER_CALENDRIER)
    liste = json.load(open(chemin, encoding="utf-8")).get("evenements", [])
    CALENDRIER_URLS.update(ev.get("source_url", "") for ev in liste)
    return liste


def calendrier(db, existants: list[dict], futurs: list[dict], aujourd_hui: date, log) -> int:
    """Événements connus longtemps à l'avance (calendrier_a_venir.json) : ajoutés une fois,
    puis mis à jour quand le fichier change (date, heure, infos pratiques, report)."""
    try:
        liste = _lire_calendrier()
    except Exception as ex:
        log(f"  ⚠ À venir : calendrier illisible ({str(ex)[:80]})")
        return 0
    par_url = {e["source_url"]: e for e in existants}
    n = maj = 0
    for ev in liste:
        reglages, ev = ev, {k: v for k, v in ev.items() if not k.startswith("_")}
        e = par_url.get(ev.get("source_url"))
        if e is not None:                              # déjà en base : le fichier a-t-il changé ?
            try:
                diff = {k: v for k, v in ev.items()
                        if k not in ("source_url",) and k in e and e.get(k) != v
                        and not (k == "event_utc" and v and e.get(k)
                                 and datetime.fromisoformat(str(v).replace("Z", "+00:00"))
                                 == datetime.fromisoformat(str(e[k]).replace("Z", "+00:00")))}
                diff.update({k: v for k, v in ev.items() if k not in e and k in COLONNES_PRATIQUES})
                if not diff:
                    continue
                quand = {k: diff.pop(k) for k in ("event_date", "precision", "event_utc", "event_time") if k in diff}
                if diff:
                    _modifier(db, e, diff)
                # 01/01/2027 : une date prouvée depuis par la chaîne (2 sites) n'est plus écrasée par le fichier, sinon la
                # carte changerait de date à chaque passage, avec une alerte à chaque fois.
                if quand and str(reglages.get("_date_du") or "") < str(e.get("verifie_le") or "")[:10]:
                    log(f"  · À venir : « {e['title'][:50]} » garde sa date vérifiée le {e['verifie_le'][:10]} "
                        f"(pour imposer celle du fichier, y mettre « _date_du »)")
                    if not diff:
                        continue
                elif quand:
                    nouveau = {"event_date": ev["event_date"], "precision": ev.get("precision", "jour"),
                               "event_utc": ev.get("event_utc"), "event_time": ev.get("event_time")}
                    _changement(db, e, nouveau, ev.get("statut", "prevu"), ev.get("statut_raison", ""), log)
                maj += 1
            except Exception as ex:
                log(f"  ⚠ À venir : « {ev.get('title', '?')[:50]} » non mis à jour ({str(ex)[:80]})")
            continue
        if ev.get("event_end", ev.get("event_date", "")) < aujourd_hui.isoformat():
            continue
        if str(reglages.get("_des") or "") > aujourd_hui.isoformat():
            continue                                   # ajout étalé : chaque carte demande un résumé et des traductions
        # Pas de plafond par domaine ici : ce fichier est choisi à la main, déjà varié.
        try:
            cree = _inserer(db, ev)
            if cree:
                futurs.append(cree)
                par_url[ev["source_url"]] = cree
                n += 1
        except Exception as ex:
            log(f"  ⚠ À venir : « {ev.get('title', '?')[:50]} » non ajouté ({str(ex)[:80]})")
    if n or maj:
        log(f"  📅 À venir : calendrier, {n} ajouté(s), {maj} mis à jour")
    return n


def grand(importance: int, public: int = 2) -> bool:
    """Événement qui passe même quand l'onglet est plein (01/01/2027 ; avant : ★★★ et plus)."""
    return importance >= 4 or public >= 3


def trop_de_fusees(futurs: list[dict], type_: str | None, famille: str | None) -> bool:
    fusee = lambda t, f: t in ("lancement", "essai") and f in ("aerospace", "space")
    return fusee(type_, famille) and sum(fusee(e.get("type"), e.get("family")) for e in futurs) >= FUSEES_MAX


class Quota:
    """Rythme des nouvelles cartes : compte ce qui a été ajouté ces 7 derniers jours."""

    def __init__(self, db, log):
        self.passage, self.semaine, self.familles, self.fils, self.ok = 0, 0, {}, {}, True
        try:
            depuis = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
            _lire_calendrier()          # les cartes choisies à la main ne prennent la place de personne
            r = requests.get(_url(db), headers=db.headers, timeout=30, params={
                "select": "family,feed,source_url", "created_at": f"gte.{depuis}", "limit": "200"})
            r.raise_for_status()
            for e in r.json():
                if e.get("source_url") not in CALENDRIER_URLS:
                    self.compter(e.get("family"), e.get("feed"), passage=False)
            log(f"À venir : {self.semaine} nouvelle(s) carte(s) sur 7 jours (rythme visé 5 à {SEMAINE_MAX})")
        except Exception as ex:
            self.ok = False
            log(f"  ⚠ À venir : rythme de la semaine inconnu ({str(ex)[:60]}) : {PASSAGE_MAX} carte(s) au plus")

    def compter(self, famille, fil, passage=True):
        self.semaine += 1
        self.passage += passage
        self.familles[famille] = self.familles.get(famille, 0) + 1
        self.fils[fil] = self.fils.get(fil, 0) + 1

    def plein(self) -> bool:
        """Plus de place pour les cartes ordinaires à ce passage."""
        return self.passage >= PASSAGE_MAX or (self.ok and self.semaine >= SEMAINE_MAX)

    def accepte(self, famille, fil, importance: int, public: int = 2) -> str:
        """Renvoie "" si la carte peut entrer, sinon la raison du refus."""
        if self.ok and self.semaine >= SEMAINE_GRANDS and importance < 4:
            return f"déjà {SEMAINE_GRANDS} nouvelles cartes cette semaine"
        if grand(importance, public):
            return ""
        if self.passage >= PASSAGE_MAX:
            return f"déjà {PASSAGE_MAX} nouvelles cartes à ce passage"
        if not self.ok:
            return ""
        if self.semaine >= SEMAINE_MAX:
            return f"déjà {SEMAINE_MAX} nouvelles cartes cette semaine"
        if self.familles.get(famille, 0) >= DOMAINE_SEMAINE_MAX:
            return f"déjà {DOMAINE_SEMAINE_MAX} cartes de ce domaine cette semaine"
        if self.fils.get(fil, 0) >= FIL_SEMAINE_MAX:
            return f"fil déjà à {FIL_SEMAINE_MAX} cartes cette semaine"
        return ""


QUOTA: Quota | None = None


def place_libre(futurs: list[dict], famille: str | None, importance: int, public: int = 2) -> bool:
    """Plafond par domaine (choix de Maxime, 01/11) : un domaine ne dépasse pas 25 % des
    événements à venir, sauf pour les grands événements (toujours acceptés)."""
    if grand(importance, public) or not famille:
        return True
    n = sum(1 for e in futurs if e.get("family") == famille) + 1
    return n <= max(MIN_PAR_FAMILLE, PART_MAX_FAMILLE * (len(futurs) + 1))


# ------------------------------------------------------------------ lancements (Launch Library 2)

LL2 = "https://ll.thespacedevs.com/2.2.0/launch/"
_LL2_CACHE: dict[str, dict] = {}   # lancements déjà reçus pendant ce passage (la base limite à 15 demandes par heure)

CONSIGNE_LANCEMENTS = """Tu choisis des lancements spatiaux pour l'onglet « À venir » de NovaSTEM (application gratuite d'avancées scientifiques et technologiques pour le grand public du monde entier, en français).

On te donne les prochains lancements (numérotés) et les événements déjà dans l'onglet. Garde AU PLUS {n} lancements, et seulement ceux dont quelqu'un qui ne suit PAS l'espace aurait envie de noter la date (Maxime, 01/01/2027 : l'onglet avait 23 fusées et satellites sur 56 cartes) : vol avec des astronautes, mission vers la Lune, Mars ou une autre planète, grand télescope, sonde qui part défendre la Terre d'un astéroïde, première station privée, grande première de la plus grande fusée du monde (Starship), vol d'Ariane 6 (Maxime, 01/01/2027 : très suivie en Europe et au-delà, même pour un satellite ; le titre dit « Ariane » et à quoi sert le satellite). JAMAIS : premier vol ou essai d'un petit lanceur ou d'une fusée peu connue, autre fusée européenne peu connue, satellite d'observation, de météo, de navigation ou de communication sur une autre fusée qu'Ariane, séries de satellites (Starlink, Kuiper, OneWeb, Qianfan…), satellite militaire, ravitaillement et vol de routine. Ne reprends JAMAIS un lancement déjà dans l'onglet, même formulé autrement ou à une autre date (même fusée et même mission = même lancement) : un doublon est la pire erreur possible. Liste vide le plus souvent : c'est la réponse normale.

Pour chacun : "accroche" (ce qu'on dirait à un ami pour lui donner envie de noter la date, 15 mots au plus, sans mot technique ; si rien de vrai et de simple ne vient, ne garde pas ce lancement), "public" (3 = presque tout le monde est émerveillé, rare ; 2 = beaucoup de curieux ; 1 = passionnés seulement : ne le garde pas), "i" (son numéro), "nom" (le nom du lancement RECOPIÉ À L'IDENTIQUE depuis la liste, ex. « LVM-3 | Gaganyaan-1 » : il sert à vérifier que le texte correspond bien au bon numéro), "titre" (« Sujet : phrase », 12 mots au plus, la phrase après les deux-points compréhensible seule en 8 mots au plus car seule affichée dans la liste, compréhensible par quelqu'un qui n'y connaît rien, sans nom de code inconnu ; ex. « Fusées : l'Europe lance son télescope chasseur de planètes » ; la phrase nomme qui lance, jamais « sa fusée » seul ; noms de fusées en français usuel : « Longue Marche », pas « Long March »), "prevu" (1 à 2 phrases simples : qui lance quoi, pour faire quoi), "pourquoi" (1 phrase), "lieu" (le pas de tir donné, en français : « Kourou, en Guyane française », « Cap Canaveral, en Floride (États-Unis) »), "pratique" (liste VIDE en général : la mission et le moment fort vont dans le résumé, écrit à part ; jamais la date ni le lieu), "famille" ("space" pour une mission scientifique, "aerospace" pour une fusée ou un vol habité), "importance" (1 à 5, exigeant : 2 en général, 3 pour un vol dont les journaux télévisés parleront, 4 pour un moment historique)."""

SCHEMA_LANCEMENTS = {
    "type": "object",
    "properties": {"lancements": {"type": "array", "items": {
        "type": "object",
        "properties": {"i": {"type": "integer"}, "nom": {"type": "string"}, "accroche": {"type": "string"},
                       "public": {"type": "integer", "enum": [1, 2, 3]}, "titre": {"type": "string"}, "prevu": {"type": "string"},
                       "pourquoi": {"type": "string"}, "lieu": {"type": "string"},
                       "pratique": {"type": "array", "items": _LIGNE},
                       "famille": {"type": "string", "enum": ["space", "aerospace"]},
                       "importance": {"type": "integer"}},
        "required": ["i", "nom", "accroche", "public", "titre", "prevu", "pourquoi", "lieu", "pratique", "famille", "importance"],
        "additionalProperties": False}}},
    "required": ["lancements"], "additionalProperties": False,
}

_FIN_PERIODE = {"Q1": (3, 31), "Q2": (6, 30), "Q3": (9, 30), "Q4": (12, 31), "H1": (6, 30), "H2": (12, 31)}


def _quand_lancement(l: dict) -> dict | None:
    """Date d'un lancement selon sa précision : heure exacte, jour, mois, ou « d'ici fin … »."""
    try:
        net = datetime.fromisoformat(str(l.get("net", "")).replace("Z", "+00:00")).astimezone(timezone.utc)
    except Exception:
        return None
    ab = str((l.get("net_precision") or {}).get("abbrev", "") or "").upper()
    if ab in ("SEC", "MIN", "HR", ""):
        return _champs_quand(net.astimezone(PARIS).date(), "jour", net)
    if ab == "DAY":
        return _champs_quand(net.date(), "jour", None)
    if ab == "MON":
        return _champs_quand(date(net.year, net.month, 1), "mois", None)
    m, j = _FIN_PERIODE.get(ab, (12, 31))               # trimestre, semestre, année…
    return _champs_quand(date(net.year, m, j), "avant", None)


def _video(l: dict) -> tuple[str | None, str | None]:
    for v in l.get("vidURLs") or []:
        u = _lien(str(v.get("url", "")))
        if u:
            nom = v.get("publisher") or v.get("title") or ""
            return u, (f"Direct : {nom}"[:80] if nom else "Direct vidéo")
    return None, None


def _statut_ll2(l: dict) -> str:
    ab = str((l.get("status") or {}).get("abbrev", "") or "")
    return "annule" if ab.lower() in ("cancelled", "canceled") else "prevu"


def lancements(db, client, modele_id, existants: list[dict], futurs: list[dict], aujourd_hui: date,
               conso: dict, log) -> tuple[int, int]:
    """Prochains lancements spatiaux (Launch Library 2, gratuit, sans clé, 15 requêtes par heure) :
    Claude garde les plus intéressants. Les lancements déjà dans l'onglet sont REVÉRIFIÉS à chaque
    passage : nouvelle date, date enfin précise, nouvelle heure, lien du direct (choix de Maxime, 02/11)."""
    try:
        r = requests.get(LL2 + "upcoming/", timeout=40,
                         params={"limit": "100", "mode": "detailed"}, headers={"User-Agent": "NovaSTEM/1.0"})
        if r.status_code == 429:
            log("  ℹ À venir : liste des lancements momentanément limitée (réessai au prochain passage)")
            return 0, 0
        r.raise_for_status()
        res = r.json().get("results", [])
    except Exception as ex:
        log(f"  ⚠ À venir : lancements illisibles ({str(ex)[:80]})")
        return 0, 0
    par_id = {f"{LL2}{l.get('id')}/": l for l in res}
    _LL2_CACHE.update(par_id)
    # --- 1) Revérifier les lancements suivis (pas encore arrivés) ---
    maj = 0
    suivis = [e for e in existants if str(e.get("source_url", "")).startswith(LL2) and not e.get("advance_id")
              and e.get("statut") not in ("annule", "lance", "echec")
              and e["event_date"] >= (aujourd_hui - timedelta(days=3)).isoformat()]
    hors_liste = 0
    for e in suivis:
        l = par_id.get(e["source_url"])
        if l is None and hors_liste < 3:               # repoussé loin, ou déjà parti : on le lit seul
            hors_liste += 1
            try:
                rr = requests.get(e["source_url"], timeout=30, params={"mode": "detailed"},
                                  headers={"User-Agent": "NovaSTEM/1.0"})
                if rr.status_code == 200:
                    l = rr.json()
                    _LL2_CACHE[e["source_url"]] = l
            except Exception:
                l = None
        if l is None:
            continue
        try:
            st = str((l.get("status") or {}).get("abbrev", "") or "")
            if st in ("Success", "Failure", "Partial Failure", "In Flight"):
                # 26/11 (Maxime, maquette 113) : la carte dit « Lancé » ou « Échec » sans attendre une fiche
                # (migration 026). Si la base ne connaît pas encore ces statuts : simple vérification, comme avant.
                nouveau_st = "lance" if st in ("Success", "In Flight") else "echec"
                champs = {"verifie_le": datetime.now(timezone.utc).isoformat()}
                if e.get("statut") != nouveau_st:
                    try:
                        _modifier(db, e, dict(champs, statut=nouveau_st,
                                              statut_raison="échec partiel" if st == "Partial Failure" else None))
                        log(f"  🚀 À venir : {e.get('title', '')[:60]} → {'lancé' if nouveau_st == 'lance' else 'échec'}")
                        maj += 1
                        continue
                    except Exception:
                        pass
                _modifier(db, e, champs)
                continue                                # parti : la fiche « C'est arrivé » suivra peut-être
            nouveau = _quand_lancement(l)
            if nouveau is None:
                continue
            video, video_nom = _video(l)
            if video and video != e.get("lien_direct"):
                _modifier(db, e, {"lien_direct": video, "lien_direct_nom": video_nom})
            if _changement(db, e, nouveau, _statut_ll2(l), "", log):
                maj += 1
        except Exception as ex:
            log(f"  ⚠ À venir : lancement non revérifié ({str(ex)[:80]})")
    # --- 2) Nouveaux lancements ---
    limite = aujourd_hui + timedelta(days=LANCEMENTS_JOURS)
    candidats = []
    for l in res:
        url = f"{LL2}{l.get('id')}/"
        if url in {e["source_url"] for e in existants} or url in REFUS:
            continue
        q = _quand_lancement(l)
        if q is None or not (aujourd_hui.isoformat() <= q["event_date"] <= limite.isoformat()):
            continue
        candidats.append((l, q, url))
    if not candidats:
        return 0, maj
    lignes = []
    for k, (l, q, _) in enumerate(candidats):
        m = l.get("mission") or {}
        lieu = ((l.get("pad") or {}).get("location") or {}).get("name", "")
        lignes.append(f"{k}. {l.get('name', '')} — {q['event_date']} ({q['precision']}) — "
                      f"{(l.get('launch_service_provider') or {}).get('name', '')} — pas de tir : {lieu}"
                      f" — {(m.get('description') or '')[:220]}")
    def nom_ll2(e):
        l = _LL2_CACHE.get(str(e.get("source_url", "")))
        return f" [lancement : {l.get('name')}]" if l and l.get("name") else ""
    deja = "\n".join(f"- {e['title']} ({e['event_date']}){nom_ll2(e)}" for e in futurs) or "(aucun)"
    rep = _appel(client, modele_id, CONSIGNE_LANCEMENTS.replace("{n}", str(LANCEMENTS_MAX)),
                 f"Déjà dans l'onglet :\n{deja}\n\nProchains lancements :\n" + "\n".join(lignes),
                 SCHEMA_LANCEMENTS, conso, 3000)
    n = 0
    for x in (rep.get("lancements") or [])[:LANCEMENTS_MAX]:
        k = x.get("i")
        if not isinstance(k, int) or not 0 <= k < len(candidats):
            continue
        l, q, url = candidats[k]
        if " ".join(str(x.get("nom", "")).split()).lower() != " ".join(str(l.get("name", "")).split()).lower():
            # Le texte écrit ne correspond pas au lancement de ce numéro (erreur du 10/11 : une carte
            # « Gaganyaan » reliée à un lancement SpaceX) : on n'ajoute rien plutôt qu'une carte fausse.
            log(f"  · À venir : lancement écarté (nom « {str(x.get('nom', ''))[:40]} » ≠ « {str(l.get('name', ''))[:40]} »)")
            continue
        video, video_nom = _video(l)
        ligne = {
            "title": str(x.get("titre", "")).strip().rstrip(".")[:200],
            "prevu": " ".join(str(x.get("prevu", "")).split()) or None,
            "pourquoi": " ".join(str(x.get("pourquoi", "")).split()) or None,
            "type": "lancement", "family": x.get("famille") if x.get("famille") in ("space", "aerospace") else "aerospace",
            "feed": "science" if x.get("famille") == "space" else "tech",
            **q, "importance": max(1, min(5, int(x.get("importance") or 2))),
            "source_url": url, "source_name": (l.get("launch_service_provider") or {}).get("name") or "The Space Devs",
            "lieu": " ".join(str(x.get("lieu", "")).split())[:120] or ((l.get("pad") or {}).get("location") or {}).get("name"),
            "pratique": _pratique(x.get("pratique")), "lien_direct": video, "lien_direct_nom": video_nom,
            "statut": "prevu", "verifie_le": datetime.now(timezone.utc).isoformat(),
        }
        public = int(x.get("public") or 1)
        if not ligne["title"] or public < 2 or not place_libre(futurs, ligne["family"], ligne["importance"], public):
            continue
        refus = QUOTA.accepte(ligne["family"], ligne["feed"], ligne["importance"], public) if QUOTA else ""
        if not refus and not grand(ligne["importance"], public) and trop_de_fusees(futurs, "lancement", ligne["family"]):
            refus = f"déjà {FUSEES_MAX} fusées dans l'onglet"
        if refus:
            log(f"  · À venir : lancement « {ligne['title'][:50]} » pas ajouté ({refus})")
            continue
        try:
            cree = _inserer(db, ligne)
            if cree:
                futurs.append(cree)
                existants.append(cree)
                n += 1
                if QUOTA:
                    QUOTA.compter(ligne["family"], ligne["feed"])
                log(f"  🚀 À venir : {q['event_date']} ({q['precision']}) — {ligne['title']}")
        except Exception as ex:
            log(f"  ⚠ À venir : lancement non ajouté ({str(ex)[:80]})")
    return n, maj


def preparer_attendus(db, log) -> None:
    """Au début du passage : les événements d'avant-hier à demain, pas encore arrivés.
    main.py les montre au tri et au regroupement pour que leurs articles soient écrits vite."""
    try:
        aujourd_hui = datetime.now(PARIS).date()
        l = _lire(db, aujourd_hui - timedelta(days=2)) or []
        ATTENDUS[:] = [e["title"] for e in l if not e.get("advance_id")
                       and e["event_date"] <= (aujourd_hui + timedelta(days=1)).isoformat()]
        if ATTENDUS:
            log(f"À venir : {len(ATTENDUS)} événement(s) attendu(s) en ce moment, leurs articles passent en priorité.")
    except Exception:
        ATTENDUS[:] = []


def texte_attendus() -> str:
    if not ATTENDUS:
        return ""
    return ("ÉVÉNEMENTS ATTENDUS EN CE MOMENT (onglet « À venir ») : un article qui raconte que l'un d'eux "
            "a eu lieu (sortie effective, lancement réalisé, résultats publiés…) est PRIORITAIRE : garde-le, "
            "en tête, avec au moins sa note réelle.\n" + "\n".join(f"- {t}" for t in ATTENDUS) + "\n\n")


def completer(db, client, modele_id, futurs: list[dict], lire_debut_page, conso: dict, log) -> int:
    """Cartes publiées avant le 02/11 (ou sans lieu) : Claude lit leur source et ajoute le lieu,
    les lignes « En pratique », la visibilité et le lien du direct. Les événements du calendrier
    sont complétés à la main dans calendrier_a_venir.json."""
    if not NOUVELLES_COLONNES:
        return 0
    try:
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), FICHIER_CALENDRIER)
        du_calendrier = {ev.get("source_url") for ev in json.load(open(chemin, encoding="utf-8")).get("evenements", [])}
    except Exception:
        du_calendrier = set()
    # Sans lignes « En pratique » (le lieu seul ne suffit pas : il peut être brut, en anglais).
    a_faire = [e for e in futurs if e.get("source_url") not in du_calendrier and e.get("statut") != "annule"
               and e.get("pratique") is None]   # 25/11 : [] = lignes retirées exprès par le résumé à blocs
    n = 0
    demandes_ll2 = 0
    for e in a_faire[:COMPLETER_PAR_PASSAGE]:
        try:
            source = ""
            if str(e["source_url"]).startswith(LL2):
                l = _LL2_CACHE.get(e["source_url"])     # déjà reçu : aucune nouvelle demande
                if l is None and demandes_ll2 < 2:
                    demandes_ll2 += 1
                    rr = requests.get(e["source_url"], timeout=30, params={"mode": "detailed"},
                                      headers={"User-Agent": "NovaSTEM/1.0"})
                    l = rr.json() if rr.status_code == 200 else None
                if l:
                    source = (f"Lancement : {l.get('name', '')}\nPas de tir : {((l.get('pad') or {}).get('location') or {}).get('name', '')}"
                              f" ({(l.get('pad') or {}).get('name', '')})\nMission : {((l.get('mission') or {}).get('description') or '')[:600]}")
                    video, nom = _video(l)
                    if video:
                        source += f"\nDirect : {video} ({nom})"
            else:
                art = {"url": e["source_url"], "title": e["title"], "text": ""}
                lire_debut_page(art)
                source = art.get("text", "")[:3500]
            if len(source) < 80:
                log(f"  · À venir : « {e['title'][:50]} » pas complété (source illisible pour l'instant)")
                continue
            carte = (f"Titre : {e['title']}\nType : {e.get('type')}\nDate : {e['event_date']}\n"
                     f"Ce qui est prévu : {e.get('prevu') or ''}\n\nSource ({e.get('source_name') or ''}) :\n{source}")
            r = _appel(client, modele_id, CONSIGNE_COMPLETER, carte, SCHEMA_COMPLETER, conso, 1500)
            if not r.get("possible"):
                continue
            ch = {c: v for c, v in _champs_pratiques(r, e.get("type") or "").items() if v}
            if not ch.get("pratique"):
                # 03/12 : sans ligne « En pratique », marquer [] pour ne pas redemander à chaque passage
                # (Latitude Zéphyr : 2 appels pour rien, journal « infos pratiques ajoutées » trompeur).
                _modifier(db, e, dict(ch, pratique=[], verifie_le=datetime.now(timezone.utc).isoformat()))
                continue
            if ch:
                _modifier(db, e, dict(ch, verifie_le=datetime.now(timezone.utc).isoformat()))
                n += 1
                log(f"  ✎ À venir : infos pratiques ajoutées à « {e['title'][:60]} »")
        except Exception as ex:
            log(f"  ⚠ À venir : « {e.get('title', '?')[:40]} » non complété ({str(ex)[:60]})")
    return n


# ------------------------------------------------------------------ anti-doublons (10/11/2026)
# « Je ne veux absolument aucun doublon » (Maxime). Une carte peut arriver par trois chemins
# (calendrier, lancements, articles) : à chaque passage, un juge relit TOUT l'onglet et retire
# les doublons et les cartes incohérentes. Sonnet, le plus fiable : ≈ 0,01 $ par passage.

MODELE_DOUBLONS = "claude-sonnet-5-5"
PRIX_DOUBLONS = (2.00, 10.00)      # $ par million de tokens (entrée, sortie)
SUPPRESSIONS_MAX = 4               # sécurité : jamais plus de cartes retirées en un passage

CONSIGNE_DOUBLONS = """Tu contrôles l'onglet « À venir » de NovaSTEM (calendrier d'événements scientifiques et technologiques). Un DOUBLON est la pire erreur possible : l'utilisateur ne doit jamais voir deux cartes pour le même événement.

On te donne toutes les cartes (numérotées), avec leur date, leur texte et, pour les lancements, le nom officiel du lancement dans la base Launch Library (« [base : …] »).

1. "doublons" : les groupes de cartes qui décrivent le MÊME événement, même formulé autrement, même avec des dates différentes (une date a pu changer) ou des sources différentes. Ex. « Inde : premier test sans équipage de Gaganyaan » et « Fusées : l'Inde teste un nouvel engin spatial habité » = même vol. Ce ne sont PAS des doublons : deux éditions différentes (Géminides 2026 et Géminides 2027), deux vols différents d'un même programme (premier et deuxième test, Flight 11 et Flight 12), deux étapes différentes (lancement puis arrivée d'une sonde). Pour chaque groupe : "cartes" (les numéros) et "garder" (le numéro de la carte à garder : la plus précise et la plus juste, à défaut la plus ancienne, c'est-à-dire le plus petit numéro).
2. "incoherentes" : les cartes dont le texte ne correspond PAS au nom officiel du lancement (ex. texte sur une capsule indienne, base « Falcon 9 | SDA Tranche 2 »). Ne signale que les contradictions nettes, pas les simples traductions ou noms vulgarisés.

Sois sûr de toi : dans le doute, ce n'est pas un doublon. Listes vides si tout va bien."""

SCHEMA_DOUBLONS = {
    "type": "object",
    "properties": {
        "doublons": {"type": "array", "items": {
            "type": "object",
            "properties": {"cartes": {"type": "array", "items": {"type": "integer"}}, "garder": {"type": "integer"},
                           "raison": {"type": "string"}},
            "required": ["cartes", "garder", "raison"], "additionalProperties": False}},
        "incoherentes": {"type": "array", "items": {
            "type": "object",
            "properties": {"carte": {"type": "integer"}, "raison": {"type": "string"}},
            "required": ["carte", "raison"], "additionalProperties": False}},
    },
    "required": ["doublons", "incoherentes"], "additionalProperties": False,
}


REFUS: set[str] = set()            # adresses des cartes déjà retirées (table upcoming_refus, migration 016)
REFUS_TABLE = True
PAS_CONTRADICTION = re.compile(r"rien de contradictoire|aucune contradiction|pas de contradiction|correspond (?:bien )?au"
                               r"|sans nom (?:de lancement )?officiel", re.I)


def lire_refus(db, log) -> None:
    global REFUS_TABLE
    try:
        r = requests.get(db.base.rsplit("/", 1)[0] + "/upcoming_refus", headers=db.headers, timeout=30,
                         params={"select": "source_url,raison", "limit": "5000"})
        if r.status_code >= 400:
            REFUS_TABLE = False
            log("ℹ À venir : liste des doublons retirés absente (lancer database/migration_016_a_venir_refus.sql).")
            return
        REFUS.update(x["source_url"] for x in r.json() if x.get("source_url")
                     and not PAS_CONTRADICTION.search(x.get("raison") or ""))   # 19/12 : refus donnés à tort
    except Exception:
        REFUS_TABLE = False


def _noter_refus(db, url: str, raison: str) -> None:
    REFUS.add(url)
    if not REFUS_TABLE or not url:
        return
    try:
        requests.post(db.base.rsplit("/", 1)[0] + "/upcoming_refus", timeout=30,
                      headers=dict(db.headers, Prefer="resolution=merge-duplicates,return=minimal"),
                      json={"source_url": url, "raison": raison[:300]})
    except Exception:
        pass


def _supprimer(db, e: dict) -> bool:
    r = requests.delete(_url(db), headers=dict(db.headers, Prefer="return=minimal"), timeout=30,
                        params={"id": f"eq.{e['id']}"})
    return r.status_code < 300


FICHIER_MEMOIRE = "memoire_tri.json"   # même fichier que la mémoire du tri (gardé entre les passages)


def _empreinte(lignes: list[str]) -> str:
    import hashlib
    return hashlib.sha256("\n".join(sorted(lignes)).encode("utf-8")).hexdigest()[:20] + "|" \
        + hashlib.sha256(CONSIGNE_DOUBLONS.encode("utf-8")).hexdigest()[:8]


def _lire_empreinte() -> str:
    try:
        return str(json.load(open(FICHIER_MEMOIRE, encoding="utf-8")).get("_avenir_doublons") or "")
    except Exception:
        return ""


def _ecrire_empreinte(e: str) -> None:
    try:
        try:
            m = json.load(open(FICHIER_MEMOIRE, encoding="utf-8"))
        except Exception:
            m = {}
        m["_avenir_doublons"] = e
        json.dump(m, open(FICHIER_MEMOIRE, "w", encoding="utf-8"))
    except Exception:
        pass


PAYS = re.compile(r"\b(France|Royaume-Uni|États-Unis|Allemagne|Espagne|Italie|Suisse|Belgique|Suède|Norvège|Turquie|Chine|"
                  r"Japon|Inde|Corée du Sud|Australie|Nouvelle-Zélande|Canada|Brésil|Union européenne)\b")


def pays_differents(lieux: list[str]) -> bool:
    """Vrai si chaque lieu nomme un pays et qu'aucun pays n'est commun à deux cartes. Dans le doute (pays absent) : faux."""
    noms = [set(PAYS.findall(l)) for l in lieux]
    return all(noms) and all(not (a & b) for i, a in enumerate(noms) for b in noms[i + 1:])


def verifier_doublons(db, client, futurs: list[dict], log) -> float:
    """Relit tout l'onglet, retire doublons et cartes incohérentes. Renvoie le coût ($). Jamais bloquant."""
    cartes = [e for e in futurs if e.get("id") and not e.get("advance_id")]
    if len(cartes) < 2:
        return 0.0
    conso = {"in": 0, "out": 0}
    try:
        lignes = []
        for k, e in enumerate(cartes):
            l = _LL2_CACHE.get(str(e.get("source_url", "")))
            base = f" [base : {l.get('name')}]" if l and l.get("name") else ""
            lignes.append(f"{k}. {e.get('event_date')} — {e.get('title', '')} — {(e.get('prevu') or '')[:160]}{base}")
        # 25/11 (économie sans perte, ≈ 0,01 $ par passage) : si la liste envoyée est exactement
        # celle du dernier contrôle complet, la réponse serait la même : on ne redemande pas.
        empreinte = _empreinte(lignes)
        if empreinte == _lire_empreinte():
            log("  ✔ À venir : aucune carte changée depuis le dernier contrôle des doublons (contrôle sauté)")
            return 0.0
        r = _appel(client, MODELE_DOUBLONS, CONSIGNE_DOUBLONS, "\n".join(lignes), SCHEMA_DOUBLONS, conso, 1500)
        a_retirer: dict[int, str] = {}
        for g in r.get("doublons") or []:
            nums = sorted({n for n in g.get("cartes") or [] if isinstance(n, int) and 0 <= n < len(cartes)})
            if len(nums) < 2:
                continue
            # 28/11 soir (suivi qualité) : même événement annuel à un an d'écart (Géminides 2026 et 2027) = pas un doublon
            jours = sorted(date.fromisoformat(str(cartes[n].get("event_date"))[:10]) for n in nums if cartes[n].get("event_date"))
            if len(jours) >= 2 and (jours[-1] - jours[0]).days > 180:
                continue
            # 19/12 soir (suivi qualité) : deux lancements de la base aux adresses différentes sont deux vols
            # différents (fusée allemande et Epsilon S japonaise retirées comme « doublon »).
            if all(str(cartes[n].get("source_url", "")).startswith(LL2) for n in nums) \
                    and len({cartes[n].get("source_url") for n in nums}) == len(nums):
                continue
            # 25/12 soir (suivi qualité) : deux pays différents = deux événements (loi française sur les réseaux sociaux
            # retirée comme « doublon » de l'interdiction britannique)
            if pays_differents([str(cartes[n].get("lieu") or "") for n in nums]):
                log(f"  · À venir : faux doublon ignoré, pays différents ({' / '.join(cartes[n].get('title', '')[:40] for n in nums)})")
                continue
            garder = g.get("garder") if g.get("garder") in nums else nums[0]
            # Une carte du calendrier (choisi à la main) est toujours celle qu'on garde.
            du_cal = [n for n in nums if str(cartes[n].get("source_url", "")) in CALENDRIER_URLS]
            if len(du_cal) > 1:
                log(f"  ⚠ À venir : doublon dans le calendrier lui-même ({', '.join(cartes[n].get('title', '')[:40] for n in du_cal)}) : à corriger dans {FICHIER_CALENDRIER}")
                continue
            if du_cal:
                garder = du_cal[0]
            for n in nums:
                if n != garder:
                    a_retirer.setdefault(n, f"doublon de « {cartes[garder].get('title', '')[:50]} » ({g.get('raison', '')[:80]})")
        for x in r.get("incoherentes") or []:
            n = x.get("carte")
            # Seulement les lancements de la base, dont on peut comparer le texte au nom officiel.
            # 19/12 soir : le juge liste parfois une carte tout en écrivant « rien de contradictoire » (Epsilon S retirée)
            if PAS_CONTRADICTION.search(x.get("raison") or ""):
                continue
            # 22/12 : sans nom officiel sous les yeux (« [base : …] »), rien à comparer (Hyperbola-3 retirée à tort)
            if isinstance(n, int) and 0 <= n < len(cartes) and str(cartes[n].get("source_url", "")).startswith(LL2) \
                    and "[base : " in lignes[n]:
                a_retirer.setdefault(n, f"texte incohérent avec le lancement ({x.get('raison', '')[:80]})")
        retirees = 0
        for n, raison in list(a_retirer.items())[:SUPPRESSIONS_MAX]:
            e = cartes[n]
            if str(e.get("source_url", "")) in CALENDRIER_URLS:
                continue                       # jamais une carte du calendrier
            if _supprimer(db, e):
                _noter_refus(db, str(e.get("source_url", "")), raison)
                retirees += 1
                if e in futurs:
                    futurs.remove(e)
                log(f"  🧹 À venir : « {e.get('title', '')[:60]} » retirée — {raison}")
        if len(a_retirer) > SUPPRESSIONS_MAX:
            log(f"  ⚠ À venir : {len(a_retirer) - SUPPRESSIONS_MAX} autre(s) doublon(s) signalé(s), retirés au prochain passage")
        if not a_retirer:
            log("  ✔ À venir : aucun doublon")
            _ecrire_empreinte(empreinte)       # contrôle complet et rien à retirer : on le retient
    except Exception as ex:
        log(f"  ⚠ À venir : contrôle des doublons impossible ({str(ex)[:300]})")
    return (conso["in"] * PRIX_DOUBLONS[0] + conso["out"] * PRIX_DOUBLONS[1]) / 1e6


def passage_agent(db, client, modele_id: str, ajoutes: list[dict], log, sans_et_apres, prix,
                  familles_science: set[str], familles_tech: set[str], lire_debut_page) -> float:
    """Appelé par main.py à la fin du passage. Jamais bloquant. Renvoie le coût ($)."""
    conso = {"in": 0, "out": 0}
    aujourd_hui = datetime.now(PARIS).date()
    try:
        existants = _lire(db, aujourd_hui - timedelta(days=5))
    except Exception as ex:
        log(f"⚠ À venir : lecture impossible ({str(ex)[:100]})")
        return 0.0
    if existants is None:
        log("ℹ À venir : table absente (lancer database/migration_009_a_venir.sql).")
        return 0.0
    if not NOUVELLES_COLONNES:
        log("ℹ À venir : infos pratiques en attente (lancer database/migration_011_a_venir_pratique.sql).")
    nouveaux = maj = arrives = 0
    global QUOTA
    QUOTA = Quota(db, log)
    lire_refus(db, log)
    urls = {e["source_url"] for e in existants} | REFUS
    futurs = [e for e in existants if e["event_date"] >= aujourd_hui.isoformat()]
    # --- 0) Événements connus à l'avance + prochains lancements spatiaux ---
    nouveaux += calendrier(db, existants, futurs, aujourd_hui, log)
    try:
        n, m = lancements(db, client, modele_id, existants, futurs, aujourd_hui, conso, log)
        nouveaux += n
        maj += m
    except Exception as ex:
        log(f"  ⚠ À venir : lancements ignorés ({ex.__class__.__name__})")
    urls |= {e["source_url"] for e in futurs}
    # --- 1) Nouvelles cartes (ou date mise à jour) ---
    familles = sorted(familles_science | familles_tech)
    # Variété (choix de Maxime) : d'abord les domaines qui ont le moins d'événements à venir ;
    # plafond de 25 % par domaine, sauf grands événements (place_libre).
    def nb_famille(f):
        horizon = (aujourd_hui + timedelta(days=90)).isoformat()
        return sum(1 for e in futurs if e.get("family") == f and e["event_date"] <= horizon)
    choix = sorted((a for a in CANDIDATS if a["url"] not in urls), key=lambda a: nb_famille(a.get("_famille_avenir")))

    def quand_txt(e):
        p = e.get("precision") or "jour"
        t = {"mois": "dans le mois", "avant": "au plus tard"}.get(p, "")
        st = {"reporte": ", reporté", "annule": ", annulé"}.get(e.get("statut") or "", "")
        return f"{e['event_date']}{' ' + t if t else ''}{' ' + str(e.get('event_time')) + ' heure de Paris' if e.get('event_time') else ''}{st}"

    # Quotas pleins : on n'examine que quelques articles, pour ne pas rater un grand événement
    for art in choix[:3 if QUOTA.plein() else MAX_PAR_PASSAGE]:
        try:
            lire_debut_page(art)
            liste = "\n".join(f"{k}. {e['title']} ({quand_txt(e)})" for k, e in enumerate(futurs)) or "(aucun)"
            contenu = (f"Aujourd'hui : {aujourd_hui.isoformat()}\nFamilles possibles : {', '.join(familles)}\n\n"
                       f"Événements déjà dans l'onglet :\n{liste}\n\nArticle ({art['source_name']}) :\n"
                       f"{art['title']}\n{art.get('text', '')[:3500]}")
            r = _appel(client, modele_id, CONSIGNE, contenu, SCHEMA, conso, 2500)
            if not r.get("garder"):
                continue
            d = _date_valide(_date_du_mois(str(r.get("date", "")), r.get("precision")), aujourd_hui)
            statut = r.get("statut") if r.get("statut") in ("prevu", "reporte", "annule") else "prevu"
            raison = " ".join(str(r.get("raison", "")).split())[:80]
            type_ = r.get("type") if r.get("type") in TYPES else "evenement"
            utc = _instant(d.isoformat(), str(r.get("heure", "")).strip(), str(r.get("fuseau", "")).strip()) if d else None
            k = r.get("meme_que", -1)
            if isinstance(k, int) and 0 <= k < len(futurs):
                e = futurs[k]
                if not _meme_sujet(e, art):
                    log(f"  ⚠ À venir : « {art['title'][:50]} » ne nomme pas « {e['title'][:50]} » : carte inchangée")
                    continue
                _ajouter_source(db, e, art, log)    # même événement, autre média (planche 82)
                # Report, avance, annulation ou date enfin précise (choix de Maxime, 02/11).
                if d is None and statut != "annule":
                    continue
                nouveau = _champs_quand(d, r.get("precision", "jour"), utc) if d else {}
                if d and (r.get("precision") or "jour") != "jour" and (e.get("precision") or "jour") == "jour":
                    continue                    # article moins précis que la carte : on garde la date précise
                # 28/12 : report, avance ou annulation annoncés par un article → à prouver sur le web (2 sites)
                bouge = statut == "annule" or ((e.get("precision") or "jour") == "jour" and nouveau.get("event_date") != e["event_date"])
                if bouge:
                    if not _web_possible(client):
                        log(f"  · À venir : changement de date non vérifiable, carte inchangée « {e['title'][:60]} »")
                        continue
                    v = _demander_date(client, modele_id, e, aujourd_hui, conso,
                                       f"Un article annonce un changement ({statut}, {r.get('date') or 'sans date'}) : {art['url']}")
                    nouveau = _date_prouvee(v, aujourd_hui)
                    annule = v.get("verdict") == "annule" and _deux_sites(v.get("sources"))
                    if not nouveau and not annule:
                        log(f"  · À venir : changement non confirmé, carte inchangée « {e['title'][:60]} »")
                        continue
                    statut, raison = "annule" if annule else "prevu", " ".join(str(v.get("raison", "")).split())[:80] or raison
                if _changement(db, e, nouveau or {"event_date": e["event_date"], "precision": e.get("precision") or "jour"},
                               statut, raison, log):
                    maj += 1
                # Infos pratiques manquantes : on profite de l'article
                ch = _champs_pratiques(r, e.get("type") or type_)
                manque = {c: v for c, v in ch.items() if v and not e.get(c)}
                if manque and NOUVELLES_COLONNES:
                    _modifier(db, e, manque)
                continue
            if d is None or statut == "annule":
                continue
            fam = r.get("famille") if r.get("famille") in familles else None
            feed = "tech" if fam in familles_tech else "science"
            ch = _champs_pratiques(r, type_)
            if not _complet(ch, type_):
                log(f"  · À venir : « {str(r.get('titre', ''))[:60]} » écarté (lieu ou visibilité inconnus)")
                continue
            ligne = {
                "title": str(r.get("titre", "")).strip().rstrip(".")[:200],
                "prevu": sans_et_apres(" ".join(str(r.get("prevu", "")).split())) or None,
                "pourquoi": sans_et_apres(" ".join(str(r.get("pourquoi", "")).split())) or None,
                "type": type_, "family": fam, "feed": feed,
                **_champs_quand(d, r.get("precision", "jour"), utc),
                "event_end": _fin_valide(str(r.get("fin", "")), d),
                "importance": max(1, min(5, int(r.get("importance") or 2))),
                "source_url": art["url"], "source_name": art["source_name"],
                **ch, "statut": "prevu", "verifie_le": datetime.now(timezone.utc).isoformat(),
            }
            if not ligne["title"]:
                continue
            public = int(r.get("public") or 1)
            if public < 2:
                log(f"  · À venir : « {ligne['title'][:60]} » écarté (n'intéresse que les passionnés)")
                continue
            jumelle = _jumelle(futurs, ligne)
            if jumelle:
                _ajouter_source(db, jumelle, art, log)
                urls.add(art["url"])
                log(f"  · À venir : « {ligne['title'][:60]} » pas ajouté (même événement que « {jumelle['title'][:50]} »)")
                continue
            if not place_libre(futurs, fam, ligne["importance"], public):
                log(f"  · À venir : « {ligne['title'][:60]} » écarté (domaine déjà à 25 %)")
                continue
            refus = QUOTA.accepte(fam, feed, ligne["importance"], public)
            if not refus and not grand(ligne["importance"], public) and trop_de_fusees(futurs, type_, fam):
                refus = f"déjà {FUSEES_MAX} fusées dans l'onglet"
            if refus:
                log(f"  · À venir : « {ligne['title'][:60]} » pas ajouté ({refus})")
                continue
            cree = _inserer(db, ligne)
            if cree:
                futurs.append(cree)
                QUOTA.compter(fam, feed)
                # Vidéo à l'appui si l'article en contient une sur ce sujet (videos.py, 08/11)
                if art.get("videos"):
                    videos.attacher(_url(db), db.headers, cree.get("id"), ligne["title"],
                                    ligne.get("pourquoi") or "", art["videos"], client, modele_id, conso, log)
            urls.add(art["url"])
            nouveaux += 1
            log(f"  📅 À venir : {d} {ligne['type']} — {ligne['title']}")
        except Exception as ex:
            log(f"  ⚠ À venir : article ignoré ({ex.__class__.__name__}: {str(ex)[:80]})")
    # --- 1 ter) Dates revérifiées sur le web ---
    try:
        connues = {e["id"]: e for e in existants + futurs if e.get("id")}
        maj += verifier_dates(db, client, modele_id, list(connues.values()), aujourd_hui, conso, log)
    except Exception as ex:
        log(f"  ⚠ À venir : vérification des dates ignorée ({ex.__class__.__name__}: {str(ex)[:60]})")
    # --- 1 bis) Anciennes cartes sans infos pratiques : on les complète avec leur source ---
    try:
        maj += completer(db, client, modele_id, futurs, lire_debut_page, conso, log)
    except Exception as ex:
        log(f"  ⚠ À venir : complément ignoré ({ex.__class__.__name__})")
    # --- Contrôle des doublons sur tout l'onglet (tous les chemins d'arrivée) ---
    cout_doublons = verifier_doublons(db, client, futurs, log)
    # --- 2) « C'est arrivé » : relier les avancées du jour aux événements attendus ---
    attendus = [e for e in existants if not e.get("advance_id")
                and (aujourd_hui - timedelta(days=7)).isoformat() <= e["event_date"] <= (aujourd_hui + timedelta(days=1)).isoformat()]
    publies = [a for a in ajoutes if a.get("id")]
    if attendus and publies:
        try:
            contenu = ("Événements attendus :\n" + "\n".join(f"E{k}. {e['title']} ({e['event_date']})" for k, e in enumerate(attendus))
                       + "\n\nAvancées publiées :\n" + "\n".join(f"A{k}. {a['title']}" for k, a in enumerate(publies)))
            r = _appel(client, modele_id, CONSIGNE_LIENS, contenu, SCHEMA_LIENS, conso, 600)
            for x in r.get("liens", []):
                e, a = x.get("e"), x.get("a")
                if isinstance(e, int) and isinstance(a, int) and 0 <= e < len(attendus) and 0 <= a < len(publies):
                    requests.patch(_url(db), headers=dict(db.headers, Prefer="return=minimal"), timeout=30,
                                   params={"id": f"eq.{attendus[e]['id']}"},
                                   json={"advance_id": publies[a]["id"]}).raise_for_status()
                    arrives += 1
                    notifications.envoyer_arrive(attendus[e], publies[a], log)
                    log(f"  ✅ C'est arrivé : « {attendus[e]['title'][:60]} » → « {publies[a]['title'][:60]} »")
        except Exception as ex:
            log(f"  ⚠ À venir : liens impossibles ({str(ex)[:80]})")
    cout = (conso["in"] * prix[0] + conso["out"] * prix[1]) / 1e6 + cout_doublons
    # --- 3) Traduction des cartes (anglais…), une fois pour toutes ---
    try:
        import traduction_a_venir
        cout += traduction_a_venir.passage(db, client, log, (aujourd_hui - timedelta(days=7)).isoformat())
    except Exception as ex:
        log(f"  ⚠ À venir : traductions ignorées ({ex.__class__.__name__})")
    log(f"À venir : {nouveaux} nouvelle(s) carte(s), {maj} carte(s) mise(s) à jour (dates, reports, infos pratiques), {arrives} « C'est arrivé » "
        f"({len(CANDIDATS)} titre(s) signalé(s)), {cout:.4f} $")
    return cout
