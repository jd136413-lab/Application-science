"""Chaîne « Sonnet + Opus » (23/12) : les deux bouts gratuits, sans AUCUN appel à l'API Claude.

Une tâche Claude (abonnement) choisit et écrit ; ce programme, lancé par le workflow « Chaîne Claude »,
fait ce qu'elle ne peut pas faire depuis sa session :
  • collecte : lit les flux et les articles, dépose tout dans le repo privé (branche « chaine-donnees ») ;
  • lire     : lit en entier les adresses demandées (communiqué, autre média) ;
  • controle : passe les fiches écrites dans les contrôles du programme (citations, longueur, répétitions…) ;
  • publier  : la même chose, puis tout ce que l'agent fait après la rédaction (titres, vidéos, images, traductions,
    onglet « À venir », notifications, bilan des sources), avec le code de l'agent et le relais (relais.py) :
    les questions partent dans le repo privé, la session y répond, on relance. Rien n'est écrit sans ECRIRE=oui ;
  • semaine, video, lecteurs : contrôle du dimanche, texte de la vidéo du samedi, propositions des lecteurs (idem).
Les journaux sont publics : on n'y écrit que des nombres. Voir qualite/CHAINE.md.
"""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import a_venir
import a_venir_blocs
import bilans
import bilan_sources
import fiche_blocs as fb
import images
import main as m
import notifications
import redaction_blocs
import relais
import titres
import traduction
import traduction_a_venir
import videos

BRANCHE = "chaine-donnees"
META_ARTICLE = ("source_name", "url", "fil_source", "title", "published_at", "image_url", "image_credit",
                "photo", "credit_page", "credit_mode", "image_motif", "credit_requis", "videos")
TEXTE_CHAINE = 12000
FAMILLES_TECH = {"mobile", "computing", "ai_software", "mobility", "aerospace", "energy_home", "gaming", "tech_other"}
PORTES = ("concerne", "émerveille", "change le monde", "en parle")     # 01/01/2027 : à qui la fiche parle (TRI_C, partie 2 bis)
MEMOIRES = ("memoire_tri.json", "stats_sources.json")     # mémoires de l'agent, gardées dans le repo privé
SEPARATEUR = "\n\n--- Autre source sur le même sujet : {} ---\n"


def une_ligne(x) -> str:
    return " ".join(str(x or "").split())


# ------------------------------------------------------------- repo privé

class Depot:
    def __init__(self):
        self.dossier = tempfile.mkdtemp()
        self.url = f"https://x-access-token:{os.environ['SUIVI_TOKEN']}@github.com/jd136413-lab/novastem-suivi.git"
        self.git("init", "-q")
        self.git("remote", "add", "origin", self.url)

    def git(self, *a, check=True):
        return subprocess.run(["git", "-C", self.dossier, "-c", "user.name=chaine",
                               "-c", "user.email=agent@novastem.invalid", *a], check=check, capture_output=True, text=True)

    def ouvrir(self) -> bool:
        if self.git("fetch", "-q", "--depth", "1", "origin", BRANCHE, check=False).returncode:
            self.git("checkout", "-q", "--orphan", BRANCHE)
            return False
        self.git("checkout", "-q", "-B", BRANCHE, "FETCH_HEAD")
        return True

    def fichier_de(self, branche: str, chemin: str) -> str:
        """Contenu d'un fichier déposé par la session sur sa propre branche."""
        self.git("fetch", "-q", "--depth", "1", "origin", branche)
        return self.git("show", f"FETCH_HEAD:{chemin}").stdout

    def vider(self, dossier: str) -> None:
        shutil.rmtree(self.chemin(dossier), ignore_errors=True)

    def chemin(self, *p) -> str:
        return os.path.join(self.dossier, *p)

    def lire(self, nom: str, defaut=None):
        try:
            with open(self.chemin(nom), encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return defaut

    def ecrire(self, nom: str, objet) -> None:
        os.makedirs(os.path.dirname(self.chemin(nom)) or self.dossier, exist_ok=True)
        with open(self.chemin(nom), "w", encoding="utf-8") as f:
            f.write(objet if isinstance(objet, str) else json.dumps(objet, ensure_ascii=False, indent=1, default=str))

    def pousser(self, message: str, seul: bool = False) -> None:
        """[seul] : un commit unique qui remplace l'historique (la branche de données ne grossit pas)."""
        if seul:
            self.git("checkout", "-q", "--orphan", "neuf")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message, check=False)
        if seul:
            self.git("push", "-q", "--force", "origin", f"HEAD:{BRANCHE}")
        else:
            self.git("push", "-q", "origin", f"HEAD:{BRANCHE}")


# ------------------------------------------------------------- articles

def date(a: dict) -> dict:
    if isinstance(a.get("published_at"), str):
        a["published_at"] = datetime.fromisoformat(a["published_at"])
    return a


def lire_article(art: dict) -> str:
    """Lit la page ; renvoie l'état (« lu 5200 », « bloqué » ou « extrait »)."""
    if m._hote(art["url"]) in m.HOTES_BLOQUES:
        return "bloqué"
    try:
        m.lire_page(art, TEXTE_CHAINE)
    except Exception:
        pass
    texte = art.get("texte_long") or art.get("text", "")
    return f"lu {len(texte)}" if art.get("page_lue") else "extrait"


def ecrire_texte(depot: Depot, n: str, art: dict, etat: str) -> None:
    corps = art.get("texte_long") or art.get("text", "") or ""
    depot.ecrire(f"textes/{n}.txt", f"{une_ligne(art.get('title'))}\nSource : {art.get('source_name')}\n"
                 f"Adresse : {art.get('url')}\nPublié : {art['published_at'].isoformat()}\nÉtat : {etat}\n\n"
                 f"{corps[:TEXTE_CHAINE]}\n")


def corps_texte(depot: Depot, n: str) -> str:
    with open(depot.chemin(f"textes/{n}.txt"), encoding="utf-8") as f:
        return f.read().split("\n\n", 1)[1].strip()


def article(depot: Depot, candidats: dict, f: dict) -> dict:
    """L'article cité par la fiche (f["n"]) et ses autres sources (f["complements"])."""
    art = date(dict(candidats[f["n"]]))
    if f["n"].startswith("L"):                    # page lue à la demande : nom et date donnés par la session
        art["source_name"] = une_ligne(f.get("source_nom")) or art["source_name"]
        try:
            d = datetime.fromisoformat(str(f.get("source_date", ""))).replace(tzinfo=timezone.utc)
            art["published_at"] = min(d, art["published_at"])
        except ValueError:
            pass
    texte = corps_texte(depot, f["n"])
    extra = "".join(SEPARATEUR.format(candidats[c]["source_name"]) + corps_texte(depot, c)
                    for c in f.get("complements", []) if c in candidats and c != f["n"])
    art["text"] = texte + extra
    art["texte_long"] = texte + extra
    art["page_lue"] = True
    art["autres_sources_det"] = [m.fiche_source(date(dict(candidats[c]))) for c in f.get("complements", [])
                                 if c in candidats and candidats[c]["source_name"] != art["source_name"]]
    return art


# ------------------------------------------------------------- collecte et lecture

def collecte(depot: Depot, db) -> None:
    depot.ouvrir()
    vus = depot.lire("vus.json", {})
    meta = depot.lire("meta.json", {})
    maintenant = datetime.now(timezone.utc)
    debut = maintenant - timedelta(hours=24)
    if meta.get("heure"):
        debut = max(maintenant - timedelta(days=3), datetime.fromisoformat(meta["heure"]) - timedelta(hours=1))
    if os.environ.get("AVANT", "").strip():         # essai comparatif : tout ce que l'agent a pu lire depuis la veille au soir
        debut, vus = datetime.fromisoformat(os.environ["AVANT"].strip()) - timedelta(hours=14), {}
    depuis = (maintenant - timedelta(days=90)).isoformat()
    urls = {m.normaliser_url(x["source_url"]) for x in db._toutes_les_lignes(db.base, {
        "select": "source_url", "created_at": f"gte.{depuis}", "order": "source_url.asc"})}
    listes, pannes = [], []
    for g in ("science", "tech"):
        c, p = m.lire_sources(urls, g)
        listes.append(c)
        pannes += p
    # Fiches supprimées par l'administrateur : jamais reproposées. Articles mis en attente (illisibles) : retentés 3 jours.
    supprimees = {m.normaliser_url(x["url"]) for x in db._toutes_les_lignes(db.base_vus, {
        "select": "url", "reason": "eq.retiree_admin", "order": "url.asc"})}
    limite = (maintenant - timedelta(days=m.ATTENTE_JOURS)).isoformat()
    attente = {u: d for u, d in depot.lire("attente.json", {}).items() if d >= limite}
    nouveaux = [a for a in m.melanger(listes) if m.normaliser_url(a["url"]) not in supprimees
                and (m.normaliser_url(a["url"]) in attente
                     or a["published_at"] >= debut and m.normaliser_url(a["url"]) not in vus)]
    depot.vider(relais.DOSSIER)
    depot.vider("resultats")

    # Ménage des anciens textes, puis lecture : un site à la fois par hôte (évite les blocages), hôtes en parallèle.
    for nom in os.listdir(depot.chemin("textes")) if os.path.isdir(depot.chemin("textes")) else []:
        os.remove(depot.chemin("textes", nom))
    candidats = {f"{k:03d}": a for k, a in enumerate(nouveaux)}
    etats = {}
    par_hote = {}
    for n, a in candidats.items():
        par_hote.setdefault(m._hote(a["url"]), []).append(n)

    def un_hote(ns):
        for n in ns:
            etats[n] = lire_article(candidats[n])
            ecrire_texte(depot, n, candidats[n], etats[n])
            if etats[n] != "bloqué":
                time.sleep(0.7)

    pool = ThreadPoolExecutor(16)
    _, restent = wait([pool.submit(un_hote, ns) for ns in par_hote.values()], timeout=600)
    pool.shutdown(wait=False, cancel_futures=True)
    for n, a in candidats.items():
        if n not in etats:
            etats[n] = "extrait"
            ecrire_texte(depot, n, a, etats[n])

    jours = (maintenant - timedelta(days=m.JOURS_ANTI_DOUBLONS)).isoformat()
    publies = db._toutes_les_lignes(db.base, {"select": "title,summary,decouverte,feed,created_at",
                                               "created_at": f"gte.{jours}", "order": "created_at.desc"})
    depot.ecrire("publies.txt", "".join(
        f"{x['created_at'][:10]} | {x['feed']} | {une_ligne(x['title'])} | "
        f"{' '.join((x.get('decouverte') or x.get('summary') or '').split()[:25])}\n" for x in publies))
    cartes = a_venir._lire(db, datetime.now(a_venir.PARIS).date() - timedelta(days=7)) or []
    depot.ecrire("a_venir.txt", "".join(
        f"{e['id']} | {e['event_date']} | {e.get('statut') or ''} | {e.get('family') or ''} | {une_ligne(e['title'])}"
        f"{' | déjà arrivé' if e.get('advance_id') else ''}\n" for e in cartes))
    # Mêmes repères que le tri de l'agent : événements attendus en ce moment et familles au plafond
    a_venir.preparer_attendus(db, m.log)
    eq = m.Equilibre(db.familles_recentes())
    depot.ecrire("equilibre.txt", f"Part visée des Technologies : {m.PART_TECH:.0%} des fiches.\n" + "".join(
        f"{m.FIL_NOM[fil]}, 7 derniers jours : {eq.resume(fil)}. Familles AU PLAFOND (fermées aux seuls sujets spécialisés) : "
        f"{', '.join(f for f in m.FAMILLES_PAR_FIL[fil] if eq.trop(fil, f)) or 'aucune'}.\n" for fil in ("science", "tech"))
        + "Aujourd'hui : " + texte_du_jour(depot, publies) + "\n\n" + a_venir.texte_attendus())
    depot.ecrire("attente.json", attente)
    depot.ecrire("titres.tsv", "".join(
        f"{n}\t{a['fil_source']}\t{a['source_name']}\t{etats[n]}\t{une_ligne(a['title'])}\n" for n, a in candidats.items()))
    depot.ecrire("candidats.json", {n: {k: a.get(k) for k in META_ARTICLE} for n, a in candidats.items()})
    limite = (maintenant - timedelta(days=14)).isoformat()
    vus = {u: d for u, d in vus.items() if d >= limite}
    vus.update({m.normaliser_url(a["url"]): maintenant.isoformat() for a in candidats.values()})
    depot.ecrire("vus.json", vus)
    depot.ecrire("meta.json", {"heure": maintenant.isoformat(), "depuis": debut.isoformat(),
                               "articles": len(candidats), "pannes": pannes})
    depot.pousser(f"Collecte {maintenant:%Y-%m-%d %H:%M}", seul=True)
    lus = sum(1 for e in etats.values() if e.startswith("lu"))
    print(f"{len(candidats)} nouveaux articles, {lus} lus en entier, "
          f"{sum(1 for e in etats.values() if e == 'bloqué')} sur des sites qui bloquent, {len(pannes)} flux en panne")


def lire(depot: Depot, adresses: list[str]) -> None:
    depot.ouvrir()
    candidats = depot.lire("candidats.json", {})
    k = sum(1 for n in candidats if n.startswith("L"))
    for url in adresses[:12]:
        k += 1
        n = f"L{k}"
        art = {"url": url, "source_name": m._hote(url), "title": url, "text": "", "fil_source": "science",
               "published_at": datetime.now(timezone.utc)}
        etat = lire_article(art)
        ecrire_texte(depot, n, art, etat)
        candidats[n] = {x: art.get(x) for x in META_ARTICLE}
        print(f"{n} : {etat}")
    depot.ecrire("candidats.json", candidats)
    depot.pousser("Lectures demandées")


# ------------------------------------------------------------- contrôle et publication

def preparer(depot: Depot, candidats: dict, f: dict) -> tuple[dict, dict, list[str]]:
    """Mêmes contrôles que l'agent : (article, ligne pour la base, alertes)."""
    art = article(depot, candidats, f)
    fil = f["fil"]
    srcs = redaction_blocs.sources_de(art)
    fiche = json.loads(json.dumps({k: f.get(k) or [] for k in ("releve", "absents", "en_chiffres", "blocs", "limites", "mots")}))
    fiche.update({k: f.get(k, "") for k in ("title", "chapo", "type_etude")})
    prof = fb.profil(fil, f.get("theme", ""), f.get("type_etude", ""))
    alertes = fb.nettoyer(fiche, srcs, fil, prof, int(f.get("importance") or 1), len(srcs[0]) if srcs else 0)
    finale = redaction_blocs.finaliser(fiche, fil, prof)
    m.completer_image(art)
    ligne = m.preparer_ligne(fil, {k: f.get(k) for k in ("title", "theme", "importance", "type_etude")}, art)
    if not m.appliquer_blocs(ligne, {"fiche": finale, "alertes_finales": [], "problemes": [], "profil": prof}):
        raise ValueError("fiche vide après contrôles")
    return art, ligne, alertes + alertes_choix(f) + m.controle_qualite(ligne, art)


def alertes_choix(f: dict) -> list[str]:
    """25/12 : la chaîne gardait des sujets que l'agent écarte (test d'IA, mise à jour) et donnait trop d'étoiles."""
    alertes = []
    if not une_ligne(f.get("avancee")):
        alertes.append("« avancee » manque : dire en une phrase ce que l'on sait ou peut faire de nouveau, sinon changer de sujet")
    if int(f.get("importance") or 1) >= 3 and not une_ligne(f.get("etoiles_raison")):
        alertes.append("3 étoiles ou plus sans « etoiles_raison » : quelques fiches par semaine seulement")
    return alertes


# 01/01/2027 (Maxime : « que le maximum de gens puissent être intéressés ») : chaque fiche dit à qui elle parle, et les
# sujets spécialisés sont comptés. La mémoire (public.json, repo privé) servira aussi à comparer avec les lectures.

def jour_paris(instant=None) -> str:
    return (instant or datetime.now(timezone.utc)).astimezone(a_venir.PARIS).date().isoformat()


def texte_du_jour(depot: Depot, publies: list[dict]) -> str:
    n = sum(jour_paris(datetime.fromisoformat(x["created_at"])) == jour_paris() for x in publies)
    return (f"{n} fiche(s) déjà publiée(s), dont {len(specialises_du_jour(depot))} spécialisée(s) "
            "(par jour : 4 fiches au plus, dont 1 spécialisée).")


def specialises_du_jour(depot: Depot) -> list[dict]:
    return [x for x in depot.lire("public.json", []) if x["jour"] == jour_paris() and x["public"] == 1]


def alertes_public(depot: Depot, fiches: list[dict], f: dict) -> list[str]:
    alertes = []
    if f.get("public") not in (1, 2, 3) or not une_ligne(f.get("accroche")):
        alertes.append("« public » (1 à 3) ou « accroche » manque : à qui parle ce sujet ? (TRI_C, partie 2 bis)")
    elif f["public"] >= 2 and f.get("porte") not in PORTES:
        alertes.append(f"« porte » doit être l'une de : {', '.join(PORTES)} ; sinon le sujet est spécialisé (public 1)")
    elif f["public"] == 1 and len(specialises_du_jour(depot)) + sum(x.get("public") == 1 for x in fiches) > 1:
        alertes.append("plus d'un sujet spécialisé aujourd'hui : garder le plus solide, retirer l'autre")
    return alertes


def noter_public(depot: Depot, publiees: list[dict]) -> None:
    limite = jour_paris(datetime.now(timezone.utc) - timedelta(days=90))
    depot.ecrire("public.json", [x for x in depot.lire("public.json", []) if x["jour"] >= limite] + [
        {"jour": jour_paris(), "id": f["id"], "title": f["title"], "importance": f.get("importance"),
         "public": f.get("public"), "porte": f.get("porte") or ""} for f in publiees])


def a_traduire(ligne: dict) -> dict:
    return {"title": ligne["title"], "avant": ligne.get("avant") or "", "decouverte": ligne.get("decouverte") or "",
            "apres": ligne.get("apres") or "", "blocs": traduction.textes_blocs(ligne.get("blocs")),
            "mots": ligne.get("mots") or []}


def traduction_en(ligne: dict, en: dict | None) -> dict | None:
    """La traduction n'est gardée que si elle a exactement la même forme que le français."""
    fr = a_traduire(ligne)
    if not en or not en.get("title") or len(en.get("blocs") or []) != len(fr["blocs"]):
        return None
    if fr["decouverte"] and not en.get("decouverte"):
        return None
    t = {k: une_ligne(en.get(k)) for k in ("title", "avant", "decouverte", "apres")}
    t["title"] = t["title"].rstrip(".")
    t["summary"] = " ".join(x for x in (t["avant"], t["decouverte"], t["apres"]) if x)
    t["blocs"] = [une_ligne(x) for x in en["blocs"]]
    t = {k: v for k, v in t.items() if v}
    t["mots"] = (en.get("mots") or []) if len(en.get("mots") or []) == len(fr["mots"]) else []
    return t


def suite(depot: Depot, db, client, candidats: dict, travail: dict, ajoutes: list[dict]) -> None:
    """Tout ce que main.py fait après la rédaction, dans le même ordre et avec les mêmes programmes."""
    modele, conso = m.MODELES["haiku"], {"in": 0, "out": 0}
    titres.passage_agent(db, client, ajoutes, m.log)
    for l in ajoutes:
        if l.get("_videos"):
            videos.attacher(db.base, db.headers, l["id"], l["title"], l.get("summary", ""), l["_videos"], client,
                            modele["id"], conso, m.log)
    videos.passage_chaines(db.base, db.headers, client, modele["id"], conso, m.log)
    images.passage(db.base, db.headers, client, modele["id"], ajoutes, conso, m.log)
    traduction.passage_agent(db, client, ajoutes, m.log)
    for c in travail.get("cartes", []):
        if c["n"] in candidats:
            art = date(dict(candidats[c["n"]]))
            a_venir.CANDIDATS.append(dict(art, text=corps_texte(depot, c["n"]), _famille_avenir=c.get("famille")))
    # Les cartes sont traduites après l'écriture de leur résumé (l'agent, lui, attend le passage suivant)
    traduire, traduction_a_venir.passage = traduction_a_venir.passage, lambda *a, **k: 0.0
    a_venir.passage_agent(db, client, modele["id"], ajoutes, m.log, m.sans_et_apres, modele["prix"],
                          set(m.FAMILLES_THEMES) - FAMILLES_TECH - {"technology"}, FAMILLES_TECH, m.lire_debut_page)
    a_venir_blocs.passage(db, client, modele["id"], modele["prix"], m.lire_page, m.log, par_lot=False)
    bilans.passage(db, client, modele["id"], m.log)      # 28/12 : onglet « Passé »
    traduction_a_venir.passage = traduire
    traduire(db, client, m.log, (datetime.now(a_venir.PARIS).date() - timedelta(days=bilans.JOURS + 15)).isoformat())


def publier(depot: Depot, db, travail: dict, reponses: dict, mode: str, ecrire: bool) -> None:
    """« controle » : les fiches seulement. « publier » : tout le passage, rejoué jusqu'à ce qu'il n'y ait plus de question."""
    candidats = depot.lire("candidats.json", {})
    rapport, controle, ajoutes, articles, doublons, choix = [], [], [], {}, [], {}
    for nom in MEMOIRES:
        if os.path.exists(depot.chemin("memoire", nom)):
            shutil.copy(depot.chemin("memoire", nom), nom)

    def passage(client, sim):
        if mode == "publier":
            db.corriger_credits()
        for f in travail.get("fiches", [])[:6]:
            try:
                art, ligne, alertes = preparer(depot, candidats, f)
                alertes += alertes_public(depot, travail["fiches"], f)
                en = traduction_en(ligne, f.get("en"))
                controle.append({"n": f["n"], "alertes": alertes, "a_traduire": a_traduire(ligne), "blocs": ligne.get("blocs"),
                                 "type_etude": ligne.get("type_etude"), "traduction_acceptee": en is not None})
                if mode != "publier":
                    continue
                if db.inserer(ligne) == "doublon":
                    doublons.append((art, "même lien"))
                    rapport.append(f"déjà publiée (même lien) : {ligne['title']}")
                    continue
                ajoutes.append(ligne)
                articles[ligne["id"]], choix[ligne["id"]] = art, f
                if en:
                    ligne["traductions"] = {"en": en}
                    traduction.enregistrer(db, ligne)
                rapport.append(f"fiche : {ligne['title']}")
            except Exception as ex:
                rapport.append(f"fiche {f.get('n')} en erreur ({ex.__class__.__name__}: {ex})")
        if mode != "publier":
            return
        recentes = db.fiches_recentes() if travail.get("doublons") else []
        for x in travail.get("doublons", []):
            fiche = next((r for r in recentes if m.titres_proches(r["title"], x.get("cible", ""))), None)
            if fiche and x.get("n") in candidats:
                art = date(dict(candidats[x["n"]]))
                doublons.append((art, "déjà publiée"))
                if db.ajouter_source(fiche, m.fiche_source(art)):
                    rapport.append(f"source ajoutée à : {fiche['title']}")
        suite(depot, db, client, candidats, travail, ajoutes)
        if ajoutes:
            notifications.envoyer(ajoutes, m.log)

    client, sim = simuler(depot, reponses, passage)
    depot.ecrire("resultats/controle.json", controle)
    publiees = terminer(depot, db, client, sim, rapport, ecrire)
    if publiees is not None:
        for simule, vrai in publiees.items():
            if vrai and simule in articles:
                ligne = next(l for l in ajoutes if l["id"] == simule)
                m.garder_source(articles[simule], dict(ligne, id=vrai))
        with contextlib.suppress(Exception):            # simple mémoire : ne doit jamais faire échouer une publication
            noter_public(depot, [dict(choix[l["id"]], id=publiees[l["id"]], title=l["title"]) for l in ajoutes
                                 if l["id"] in choix and publiees.get(l["id"])])
        choisis = {f["n"] for f in travail.get("fiches", [])}
        proches = {c for f in travail.get("fiches", []) for c in f.get("complements", [])}
        tous = [dict(date(dict(a)), note_tri=n in choisis | proches or None, _meme_sujet=n in proches)
                for n, a in candidats.items() if not n.startswith("L")]
        bilan_sources.enregistrer(tous, {candidats[n]["url"] for n in choisis if n in candidats},
                                  [l for l in ajoutes if publiees.get(l["id"])], doublons, [], [], m.MAINTENANT)
        bilan_sources.ecrire_rapport(m.SOURCES, m.MAINTENANT)
        shutil.copy(bilan_sources.RAPPORT, depot.chemin("resultats", "bilan_sources.md"))
        for nom in MEMOIRES:
            if os.path.exists(nom):
                os.makedirs(depot.chemin("memoire"), exist_ok=True)
                shutil.copy(nom, depot.chemin("memoire", nom))
        attente = depot.lire("attente.json", {})
        for n in travail.get("attente", []):
            if n in candidats:
                attente.setdefault(m.normaliser_url(candidats[n]["url"]), datetime.now(timezone.utc).isoformat())
        for n in choisis & set(candidats):
            attente.pop(m.normaliser_url(candidats[n]["url"]), None)
        depot.ecrire("attente.json", attente)
    avant = os.environ.get("AVANT", "").strip()
    if avant and mode == "publier":
        depot.ecrire("resultats/agent.json", relais.ajoute_depuis(avant, db.headers))
    depot.pousser("Publication" if publiees is not None else "Contrôle")
    if publiees is not None:
        import export_suivi                         # copie privée des sources et des lectures, comme après l'agent
        export_suivi.main()
    print(f"{len(controle)} fiche(s) contrôlée(s), {sum(len(c['alertes']) for c in controle)} alerte(s)")


# ------------------------------------------------------------- relais

def simuler(depot: Depot, reponses: dict, passage):
    client = relais.ClientRelais(reponses)
    sim = relais.Simulation(depot, m.FAMILLE_DU_THEME.get)
    relais.installer(client, sim)
    with sim, contextlib.redirect_stdout(io.StringIO()) as sortie:       # les journaux GitHub sont publics
        try:
            passage(client, sim)
        except relais.SansReponse:
            pass
    JOURNAL.extend(sortie.getvalue().splitlines())
    return client, sim


def terminer(depot: Depot, db, client, sim, rapport: list, ecrire: bool) -> dict | None:
    """Dépose questions, écritures prévues et journal ; écrit vraiment si c'est demandé et qu'il ne reste aucune question."""
    client.deposer(depot)
    depot.ecrire("resultats/ecritures.json", sim.ecritures)
    depot.ecrire("resultats/ajouts.json", sim.ajoutees)
    restantes, publiees, erreurs = client.restantes(), None, 0
    if ecrire and not restantes:
        publiees, erreurs = sim.appliquer(db.headers, lambda nom, args: getattr(ENVOIS, nom)(*args, m.log))
    titre = ("PUBLICATION" if publiees is not None else "RIEN ÉCRIT : il reste des questions" if restantes
             else "À BLANC, rien écrit en base")
    depot.ecrire("resultats/rapport.txt", f"{titre}\nQuestions sans réponse : {restantes}\nÉcritures refusées par la base : {erreurs}\n"
                 + "".join(x + "\n" for x in rapport) + "\nJournal :\n" + "\n".join(JOURNAL) + "\n")
    print(f"{titre} — {len(client.questions)} question(s), {client.reportees} reportée(s), {len(sim.ecritures)} écriture(s) "
          f"prévue(s), {erreurs} refusée(s), {sum(('⚠' in x or 'erreur' in x) and 'SansReponse' not in x for x in rapport + JOURNAL)} avertissement(s)")
    return publiees


def autre_tache(depot: Depot, db, reponses: dict, mode: str, ecrire: bool) -> None:
    """Contrôle du dimanche, texte de la vidéo du samedi, propositions des lecteurs."""
    def passage(client, sim):
        if mode == "semaine":
            import controle_semaine
            controle_semaine.main()
        elif mode == "lecteurs":
            import soumissions
            soumissions.principal()
        else:
            import video_semaine
            fiche, texte = video_semaine.ecrire_texte(video_semaine.choisir_avancees())
            depot.ecrire("resultats/video.json", {"avancee": fiche["id"], "titre": fiche["title"], "texte": dict(texte, choix=0)})

    client, sim = simuler(depot, reponses, passage)
    terminer(depot, db, client, sim, [f"Tâche : {mode}"], ecrire and mode == "lecteurs")
    depot.pousser(f"Tâche {mode}")


JOURNAL: list[str] = []
ENVOIS = SimpleNamespace(envoyer=notifications.envoyer, envoyer_arrive=notifications.envoyer_arrive,
                         envoyer_changement=notifications.envoyer_changement)


def lancer() -> int:
    mode = os.environ.get("MODE", "collecte")
    m.log = lambda *a, **k: JOURNAL.append(" ".join(map(str, a)))
    relais.comme_avant(os.environ.get("AVANT", "").strip())
    depot = Depot()
    db = m.Supabase(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SECRET_KEY"])
    if mode == "collecte":
        collecte(depot, db)
    elif mode == "lire":
        lire(depot, [u for u in os.environ.get("URLS", "").split() if u.startswith("https://")])
    elif mode in ("controle", "publier", "semaine", "video", "lecteurs"):
        branche, fichier = os.environ.get("BRANCHE_TRAVAIL", ""), os.environ.get("FICHIER") or "chaine/travail.json"
        depot.ouvrir()
        try:
            reponses = json.loads(depot.fichier_de(branche, os.path.join(os.path.dirname(fichier), "reponses.json")))
        except subprocess.CalledProcessError:
            reponses = {}                           # pas encore de réponse
        ecrire = mode != "controle" and os.environ.get("ECRIRE") == "oui" and not os.environ.get("AVANT")
        if mode in ("controle", "publier"):
            publier(depot, db, json.loads(depot.fichier_de(branche, fichier)), reponses, mode, ecrire)
        else:
            autre_tache(depot, db, reponses, mode, ecrire)
    else:
        print("mode inconnu")
        return 1
    return 0


if __name__ == "__main__":
    try:
        code = lancer()
    except Exception as ex:                       # journaux publics : pas de trace détaillée
        print(f"Échec : {ex.__class__.__name__}")
        code = 1
    sys.stdout.flush()
    os._exit(code)
