"""Chaîne « Sonnet + Opus » (23/12) : les deux bouts gratuits, sans AUCUN appel à l'API Claude.

Une tâche Claude (abonnement) choisit et écrit ; ce programme, lancé par le workflow « Chaîne Claude »,
fait ce qu'elle ne peut pas faire depuis sa session :
  • collecte : lit les flux et les articles, dépose tout dans le repo privé (branche « chaine-donnees ») ;
  • lire     : lit en entier les adresses demandées (communiqué, autre média) ;
  • controle : passe les fiches écrites dans les contrôles du programme (citations, longueur, répétitions…) ;
  • publier  : la même chose puis, seulement avec ECRIRE=oui, écrit en base et envoie les notifications.
Les journaux sont publics : on n'y écrit que des nombres. Voir qualite/CHAINE.md.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, timedelta, timezone

import requests

import a_venir
import fiche_blocs as fb
import main as m
import notifications
import redaction_blocs
import traduction

BRANCHE = "chaine-donnees"
META_ARTICLE = ("source_name", "url", "fil_source", "title", "published_at", "image_url", "image_credit",
                "photo", "credit_page", "credit_mode", "image_motif", "credit_requis", "videos")
TEXTE_CHAINE = 12000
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
    depuis = (maintenant - timedelta(days=90)).isoformat()
    urls = {m.normaliser_url(x["source_url"]) for x in db._toutes_les_lignes(db.base, {
        "select": "source_url", "created_at": f"gte.{depuis}", "order": "source_url.asc"})}
    listes, pannes = [], []
    for g in ("science", "tech"):
        c, p = m.lire_sources(urls, g)
        listes.append(c)
        pannes += p
    nouveaux = [a for a in m.melanger(listes) if a["published_at"] >= debut and m.normaliser_url(a["url"]) not in vus]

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
    return art, ligne, alertes + m.controle_qualite(ligne, art)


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


def cartes(db, depot: Depot, candidats: dict, demandes: list, arrives: list, ajoutes: dict, ecrire: bool,
           rapport: list) -> None:
    """Onglet « À venir » : mêmes règles que a_venir.passage_agent, les décisions venant de la session."""
    aujourd_hui = datetime.now(a_venir.PARIS).date()
    existants = a_venir._lire(db, aujourd_hui - timedelta(days=7)) or []
    futurs = [e for e in existants if e["event_date"] >= aujourd_hui.isoformat()]
    par_id = {str(e["id"]): e for e in existants}
    a_venir.QUOTA = a_venir.Quota(db, m.log)
    a_venir.lire_refus(db, m.log)
    if ecrire:
        a_venir.calendrier(db, existants, futurs, aujourd_hui, m.log)
    for r in demandes:
        try:
            art = date(dict(candidats[r["n"]]))
            d = a_venir._date_valide(str(r.get("date", "")), aujourd_hui)
            statut = r.get("statut") if r.get("statut") in ("prevu", "reporte", "annule") else "prevu"
            type_ = r.get("type") if r.get("type") in a_venir.TYPES else "evenement"
            utc = a_venir._instant(d.isoformat(), str(r.get("heure", "")).strip(), str(r.get("fuseau", "")).strip()) if d else None
            if r.get("meme_que"):
                e = par_id.get(str(r["meme_que"]))
                if e and (d or statut == "annule"):
                    rapport.append(f"carte mise à jour : {e['title']}")
                    if ecrire:
                        quand = a_venir._champs_quand(d, r.get("precision", "jour"), utc) if d else \
                            {"event_date": e["event_date"], "precision": e.get("precision") or "jour"}
                        a_venir._changement(db, e, quand, statut, une_ligne(r.get("raison"))[:80], m.log)
                continue
            ch = a_venir._champs_pratiques(r, type_)
            fam = r.get("famille") or None
            tech = {"mobile", "computing", "ai_software", "mobility", "aerospace", "energy_home", "gaming", "tech_other"}
            ligne = {"title": str(r.get("titre", "")).strip().rstrip(".")[:200], "prevu": une_ligne(r.get("prevu")) or None,
                     "pourquoi": une_ligne(r.get("pourquoi")) or None, "type": type_, "family": fam,
                     "feed": "tech" if fam in tech else "science",
                     **(a_venir._champs_quand(d, r.get("precision", "jour"), utc) if d else {}),
                     "event_end": a_venir._fin_valide(str(r.get("fin", "")), d) if d else None,
                     "importance": max(1, min(5, int(r.get("importance") or 2))),
                     "source_url": art["url"], "source_name": art["source_name"], **ch, "statut": "prevu",
                     "verifie_le": datetime.now(timezone.utc).isoformat()}
            motif = ("date manquante ou passée" if not d else "sans titre" if not ligne["title"]
                     else "lieu ou visibilité manquants" if not a_venir._complet(ch, type_)
                     else "même événement qu'une carte existante" if a_venir._jumelle(futurs, ligne)
                     else "domaine déjà à 25 %" if not a_venir.place_libre(futurs, fam, ligne["importance"])
                     else a_venir.QUOTA.accepte(fam, ligne["feed"], ligne["importance"]))
            if motif:
                rapport.append(f"carte refusée ({motif}) : {ligne['title']}")
                continue
            rapport.append(f"carte ajoutée : {ligne['event_date']} {ligne['title']}")
            if ecrire:
                cree = a_venir._inserer(db, ligne)
                if cree:
                    futurs.append(cree)
                    a_venir.QUOTA.compter(fam, ligne["feed"])
        except Exception as ex:
            rapport.append(f"carte en erreur ({ex.__class__.__name__}: {ex})")
    for x in arrives:
        e, fiche = par_id.get(str(x.get("carte"))), ajoutes.get(x.get("n"))
        if e and not e.get("advance_id") and fiche:
            rapport.append(f"c'est arrivé : {e['title']} → {fiche['title']}")
            if ecrire:
                requests.patch(a_venir._url(db), headers=dict(db.headers, Prefer="return=minimal"), timeout=30,
                               params={"id": f"eq.{e['id']}"}, json={"advance_id": fiche["id"]}).raise_for_status()
                notifications.envoyer_arrive(e, fiche, m.log)


def publier(depot: Depot, db, travail: dict, ecrire: bool) -> None:
    depot.ouvrir()
    candidats = depot.lire("candidats.json", {})
    rapport, controle, ajoutes, traduites = [], [], {}, 0
    for f in travail.get("fiches", [])[:6]:
        try:
            art, ligne, alertes = preparer(depot, candidats, f)
            entree = {"n": f["n"], "alertes": alertes, "a_traduire": a_traduire(ligne),
                      "blocs": ligne.get("blocs"), "type_etude": ligne.get("type_etude")}
            en = traduction_en(ligne, f.get("en"))
            entree["traduction_acceptee"] = en is not None
            controle.append(entree)
            if not ecrire:
                ajoutes[f["n"]] = ligne
                continue
            if db.inserer(ligne) == "doublon":
                rapport.append(f"déjà publiée (même lien) : {ligne['title']}")
                continue
            ajoutes[f["n"]] = ligne
            if en:
                ligne["traductions"] = {"en": en}
                traduction.enregistrer(db, ligne)
                traduites += 1
            rapport.append(f"publiée : {ligne['title']}")
        except Exception as ex:
            rapport.append(f"fiche {f.get('n')} en erreur ({ex.__class__.__name__}: {ex})")
    if travail.get("doublons"):
        recentes = db.fiches_recentes()
        for x in travail["doublons"]:
            fiche = next((r for r in recentes if m.titres_proches(r["title"], x.get("cible", ""))), None)
            if fiche and x.get("n") in candidats:
                rapport.append(f"source ajoutée à : {fiche['title']}")
                if ecrire:
                    db.ajouter_source(fiche, m.fiche_source(date(dict(candidats[x["n"]]))))
    try:
        cartes(db, depot, candidats, travail.get("a_venir", []), travail.get("arrives", []), ajoutes, ecrire, rapport)
    except Exception as ex:
        rapport.append(f"onglet À venir en erreur ({ex.__class__.__name__}: {ex})")
    envoyees = 0
    if ecrire and ajoutes:
        envoyees, _ = notifications.envoyer(list(ajoutes.values()), m.log)
    depot.ecrire("resultats/controle.json", controle)
    depot.ecrire("resultats/rapport.txt", f"{'PUBLICATION' if ecrire else 'À BLANC, rien écrit en base'}\n"
                 + "".join(x + "\n" for x in rapport))
    depot.pousser("Publication" if ecrire else "Contrôle")
    print(f"{len(controle)} fiche(s) contrôlée(s), {sum(len(c['alertes']) for c in controle)} alerte(s), "
          f"{len(ajoutes) if ecrire else 0} publiée(s), {traduites} traduite(s), {envoyees} notification(s), "
          f"{sum(1 for x in rapport if 'erreur' in x)} erreur(s)")


def lancer() -> int:
    mode = os.environ.get("MODE", "collecte")
    m.log = lambda *a, **k: None
    depot = Depot()
    db = m.Supabase(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SECRET_KEY"])
    if mode == "collecte":
        collecte(depot, db)
    elif mode == "lire":
        lire(depot, [u for u in os.environ.get("URLS", "").split() if u.startswith("https://")])
    elif mode in ("controle", "publier"):
        travail = json.loads(depot.fichier_de(os.environ["BRANCHE_TRAVAIL"], os.environ["FICHIER"]))
        publier(depot, db, travail, mode == "publier" and os.environ.get("ECRIRE") == "oui")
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
