"""Nettoyage ponctuel des cartes À venir déjà écrites (25/11, bilan du passage de 18h20).

Gratuit : aucun appel à Claude. Applique aux résumés à blocs déjà en base les règles ajoutées
le 25/11 (fiche_blocs) :
  • limites qui s'adressent à l'équipe (« à vérifier avant publication ») ou sur une étape passée : retirées ;
  • phrases qui s'adressent à l'équipe dans le chapô et les paragraphes : retirées ;
plus une correction de fond relevée à la relecture :
  • Europa Clipper : les 49 survols rapprochés concernent Europe, pas Ganymède.
Lancé à la main par le workflow « Corriger les cartes À venir ».
"""
import json
import os

import requests

import fiche_blocs as fb

URL = os.environ["SUPABASE_URL"].rstrip("/") + "/rest/v1/upcoming_events"
CLE = os.environ["SUPABASE_SECRET_KEY"]
ENTETES = {"apikey": CLE, "Authorization": f"Bearer {CLE}", "Content-Type": "application/json"}

# 26/11 (suivi qualité, validé par Maxime) : remplacements de texte, dans le titre et les paragraphes
TEXTES = [
    ("Fusées : Ariane 64 lance des satellites Internet européens",
     "Fusées : Ariane 64 lance des satellites Internet d'Amazon"),
    ("La fusée Vulcan doit aussi remplacer deux lanceurs de ULA, Atlas V et Delta IV Heavy, qui sont retirés.",
     "La fusée Vulcan doit à terme remplacer deux lanceurs de ULA : la Delta IV Heavy, retirée en 2024, et "
     "l'Atlas V, qui vole encore jusqu'à ses derniers exemplaires."),
]

CORRECTIONS = {   # (début du titre, ancien texte, nouveau texte)
    "europa": [("Nombre de passages prévus près de Ganymède", "Survols rapprochés d'Europe prévus")],
}


def nettoyer(blocs: list, titre: str) -> tuple[list, list]:
    notes, res = [], []
    for b in blocs:
        b = dict(b)
        if b.get("cle") == "bilan":      # 28/12 : résumé de l'onglet « Passé », contrôlé par bilans.py
            res.append(b)
            continue
        if b.get("cle") == "limites":
            garde = fb.limites_finales(b.get("puces"), notes)
            if garde:
                res.append({**b, "puces": garde})
            continue
        if b.get("cle") == "en_chiffres":
            items = []
            for it in b.get("items") or []:
                it = dict(it)
                for cle, corr in CORRECTIONS.items():
                    if cle in titre.lower():
                        for avant, apres in corr:
                            if it.get("sens") == avant:
                                notes.append(f"chiffre corrigé : {avant} → {apres}")
                                it["sens"] = apres
                items.append(it)
            res.append({**b, "items": items})
            continue
        if b.get("texte"):
            t = fb.sans_note_redacteur(b["texte"])
            if t != b["texte"]:
                notes.append(f"phrase pour l'équipe retirée ({b.get('cle')})")
            if not t:
                continue
            b["texte"] = t
        res.append(b)
    return res, notes


def refaire():
    """25/11 : les résumés déjà écrits sont vidés pour être réécrits avec les nouvelles lignes
    « En pratique » (seulement l'utile, sans répétition). Le prochain passage de l'agent les refait."""
    from datetime import date
    p = requests.patch(URL, headers=dict(ENTETES, Prefer="return=representation"), timeout=30,
                       params={"blocs": "neq.[]", "event_date": f"gte.{date.today().isoformat()}", "select": "title"},
                       json={"blocs": []})
    p.raise_for_status()
    for e in p.json():
        print(f"↺ à réécrire : {e['title'][:70]}")
    print(f"\n{len(p.json())} résumé(s) remis à réécrire au prochain passage.")


# 27/11 (Maxime : « tu peux appliquer les corrections de fiches en autonomie ») : le suivi qualité inscrit ses
# corrections de texte dans qualite/corrections_texte.json, puis lance ce workflow (gratuit). Chaque entrée :
#   {"table": "advances" | "upcoming_events", "avant": "texte exact", "apres": "texte corrigé", "fait": false}
#   + "id" (facultatif) : ne corriger que cette fiche ou carte (phrase identique ailleurs).
# Le remplacement touche le titre, les anciens champs et les blocs. Pour une fiche, ses traductions sont
# vidées : l'agent les refait au passage suivant (quelques dixièmes de centime).
FICHIER_TEXTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "qualite", "corrections_texte.json")
CHAMPS = {"advances": ["title", "summary", "avant", "decouverte", "apres"],
          "upcoming_events": ["title", "prevu", "pourquoi"]}


def _remplacer_blocs(blocs, avant, apres):
    n = 0

    def partout(x):                       # un bilan range ses textes à plusieurs niveaux
        nonlocal n
        if isinstance(x, str) and avant in x:
            n += 1
            return x.replace(avant, apres)
        if isinstance(x, list):
            return [partout(y) for y in x]
        return {k: partout(y) for k, y in x.items()} if isinstance(x, dict) else x

    for b in blocs or []:
        if b.get("cle") == "bilan":
            b.update(partout(b))
            continue
        for k in ("texte", "question"):
            if avant in (b.get(k) or ""):
                b[k] = b[k].replace(avant, apres); n += 1
        if b.get("puces"):
            b["puces"] = [x.replace(avant, apres) if avant in x else x for x in b["puces"]]
            n += sum(1 for x in b["puces"] if apres in x)
        for it in b.get("items") or []:
            for k in ("valeur", "sens"):
                if avant in (it.get(k) or ""):
                    it[k] = it[k].replace(avant, apres); n += 1
    return n


# 25/12 (oui de Maxime) : remettre une carte À venir retirée à tort (4 cas depuis le 19/12). Entrée :
#   {"table": "upcoming_events", "remettre": "<id>", "raison": "…", "fait": false}
# La carte est relue dans la sauvegarde la plus récente qui la contient (repo privé), réinsérée telle quelle, et son adresse est retirée de la liste des refus.
FICHIER_RETIREES = os.path.join(os.path.dirname(FICHIER_TEXTES), "cartes_retirees.json")


def garder_copie(e: dict):
    try:
        copies = json.load(open(FICHIER_RETIREES, encoding="utf-8"))
    except FileNotFoundError:
        copies = []
    if all(x.get("id") != e["id"] for x in copies):
        json.dump(copies + [e], open(FICHIER_RETIREES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def carte_sauvegardee(id_: str) -> tuple[dict | None, str]:
    """(carte, date de la sauvegarde), ou (None, raison)."""
    import gzip
    import subprocess
    import tempfile
    try:                                  # 01/01/2027 : copie gardée au retrait (une 2e sauvegarde le même jour remplace la 1re)
        for e in json.load(open(FICHIER_RETIREES, encoding="utf-8")):
            if e.get("id") == id_:
                return e, "copie du repo"
    except FileNotFoundError:
        pass
    jeton = os.environ.get("SUIVI_TOKEN", "").strip()
    if not jeton:
        return None, "secret SUIVI_TOKEN absent"
    depot = os.environ.get("SUIVI_DEPOT", "jd136413-lab/novastem-suivi")
    with tempfile.TemporaryDirectory() as tmp:
        if subprocess.run(["git", "clone", "--depth", "1", "-q", f"https://x-access-token:{jeton}@github.com/{depot}.git",
                           tmp], capture_output=True).returncode != 0:
            return None, "repo privé inaccessible"
        dossier = os.path.join(tmp, "sauvegardes")
        for jour in sorted(os.listdir(dossier), reverse=True):
            f = os.path.join(dossier, jour, "upcoming_events.json.gz")
            if os.path.exists(f):
                for e in json.load(gzip.open(f, "rt", encoding="utf-8")):
                    if e.get("id") == id_:
                        return e, jour
    return None, "absente de toutes les sauvegardes"


def remettre_cartes(entrees: list) -> int:
    from datetime import date
    n = 0
    for c in [c for c in entrees if not c.get("fait") and c.get("remettre")]:
        e, info = carte_sauvegardee(c["remettre"])
        if not e:
            print(f"✖ carte {c['remettre'][:8]} non remise : {info}")
            continue
        if str(e.get("event_date") or "")[:10] < date.today().isoformat():
            print(f"✖ carte non remise, date passée : {e.get('title', '')[:70]}")
            continue
        # déjà là, ou recréée entre-temps à partir du même article : jamais deux cartes pour le même événement
        r = requests.get(URL, headers=ENTETES, timeout=30, params={"select": "id,source_url", "limit": "1000"})
        r.raise_for_status()
        if any(x["id"] == e["id"] or x["source_url"] == e["source_url"] for x in r.json()):
            print(f"· carte déjà présente : {e.get('title', '')[:70]}")
            c["fait"] = True
            continue
        p = requests.post(URL, headers=dict(ENTETES, Prefer="return=minimal"), timeout=30, json=e)
        if p.status_code >= 300:
            print(f"✖ carte non remise ({p.status_code}) {p.text[:150]}")
            continue
        d = requests.delete(URL.rsplit("/", 1)[0] + "/upcoming_refus", headers=dict(ENTETES, Prefer="return=minimal"),
                            timeout=30, params={"source_url": f"eq.{e['source_url']}"})
        print(f"✔ carte remise (sauvegarde du {info}) : {e.get('title', '')[:70]}"
              + ("" if d.status_code < 300 else f" — refus non effacé ({d.status_code})"))
        c["fait"] = True
        n += 1
    return n


# 01/01/2027 : retirer une carte À venir, sur décision de Maxime seulement. Entrée :
#   {"table": "upcoming_events", "retirer": "<id>", "raison": "…", "fait": false}
# Refusé si aucune sauvegarde ne contient la carte : « remettre » doit toujours pouvoir la ramener à l'identique.
def retirer_cartes(entrees: list) -> int:
    n = 0
    for c in [c for c in entrees if not c.get("fait") and c.get("retirer")]:
        e, info = carte_sauvegardee(c["retirer"])
        if not e:
            print(f"✖ carte {c['retirer'][:8]} non retirée, pas de retour possible : {info}")
            continue
        garder_copie(e)
        r = requests.post(URL.rsplit("/", 1)[0] + "/upcoming_refus", timeout=30,     # sinon le passage suivant la recréerait
                          headers=dict(ENTETES, Prefer="resolution=merge-duplicates,return=minimal"),
                          json={"source_url": e["source_url"], "raison": c.get("raison", "")[:300]})
        d = requests.delete(URL, headers=dict(ENTETES, Prefer="return=minimal"), timeout=30, params={"id": f"eq.{e['id']}"}) \
            if r.status_code < 300 else r
        print(f"{'✔' if d.status_code < 300 else '✖ ' + str(d.status_code)} carte retirée (sauvegarde du {info}) : {e.get('title', '')[:70]}")
        if d.status_code < 300:
            c["fait"] = True
            n += 1
    return n


def corriger_textes() -> int:
    try:
        entrees = json.load(open(FICHIER_TEXTES, encoding="utf-8"))
    except FileNotFoundError:
        return 0
    faites = remettre_cartes(entrees)      # d'abord, pour que les corrections de texte s'appliquent aussi à la carte remise
    faites += retirer_cartes(entrees)
    # 02/12 : {"table": "upcoming_events", "vider_blocs": "<id>", "fait": false} → résumé trop mince retiré
    # (la carte revient à son texte court d'origine ; l'agent ne le réécrit que si la source s'est enrichie).
    url_av = os.environ["SUPABASE_URL"].rstrip("/") + "/rest/v1/upcoming_events"
    for c in [c for c in entrees if not c.get("fait") and c.get("vider_blocs")]:
        p = requests.patch(url_av, headers=dict(ENTETES, Prefer="return=minimal"), timeout=30,
                           params={"id": f"eq.{c['vider_blocs']}"}, json={"blocs": []})
        print(f"{'✔' if p.status_code < 300 else '✖ ' + str(p.status_code)} résumé retiré : carte {c['vider_blocs'][:8]}")
        if p.status_code < 300:
            c["fait"] = True
            faites += 1
    for c in [c for c in entrees if not c.get("fait") and c.get("avant") and c.get("apres") is not None]:
        table = c.get("table", "advances")
        if table not in CHAMPS:
            continue
        url = os.environ["SUPABASE_URL"].rstrip("/") + f"/rest/v1/{table}"
        champs = CHAMPS[table]
        # recherche dans les lignes récentes (simple et sûr : pas de filtre JSON côté base)
        ordre = "created_at.desc" if table == "advances" else "event_date.desc"
        r = requests.get(url, headers=ENTETES, timeout=60,
                         params={"select": "id," + ",".join(champs + ["blocs"]), "order": ordre, "limit": "600"})
        r.raise_for_status()
        trouve = [x["id"] for x in r.json() if c["avant"] in json.dumps(x, ensure_ascii=False)]
        if c.get("id"):  # 16/12 : phrase présente dans plusieurs fiches → ne corriger que la fiche visée
            trouve = [i for i in trouve if i == c["id"]]
        for id_ in trouve:
            r = requests.get(url, headers=ENTETES, timeout=30,
                             params={"select": ",".join(champs + ["blocs"]), "id": f"eq.{id_}"})
            if not r.ok or not r.json():
                continue
            ligne = r.json()[0]
            maj, n = {}, 0
            for ch in champs:
                if c["avant"] in (ligne.get(ch) or ""):
                    maj[ch] = ligne[ch].replace(c["avant"], c["apres"]); n += 1
            blocs = ligne.get("blocs")
            if isinstance(blocs, str):
                blocs = json.loads(blocs or "[]")
            if blocs and _remplacer_blocs(blocs, c["avant"], c["apres"]):
                maj["blocs"] = blocs; n += 1
            if not maj:
                continue
            if table == "advances":
                maj["traductions"] = {}
            p = requests.patch(url, headers=dict(ENTETES, Prefer="return=minimal"), timeout=30,
                               params={"id": f"eq.{id_}"}, json=maj)
            print(f"{'✔' if p.status_code < 300 else '✖ ' + str(p.status_code)} {table} {id_} : "
                  f"« {c['avant'][:50]} » → « {c['apres'][:50]} »")
            if p.status_code < 300:
                faites += 1
                c["fait"] = True
        if not c.get("fait"):
            print(f"· introuvable : « {c['avant'][:60]} »")
    # 17/12 (suivi qualité, carte Duskbloods déplacée au 30/06 par un article sur un autre jeu) :
    # {"table": "upcoming_events", "id": "<id>", "champs": {"event_date": …}, "fait": false} répare les champs
    # d'une carte que le texte ne couvre pas (date, statut, infos pratiques, sources). Liste fermée de champs.
    for c in [c for c in entrees if not c.get("fait") and c.get("champs") and c.get("id")]:
        maj = {k: v for k, v in c["champs"].items() if k in CHAMPS_REPARABLES.get(c.get("table"), ())}
        if not maj:
            continue
        p = requests.patch(os.environ["SUPABASE_URL"].rstrip("/") + f"/rest/v1/{c['table']}",
                           headers=dict(ENTETES, Prefer="return=minimal"), timeout=30,
                           params={"id": f"eq.{c['id']}"}, json=maj)
        print(f"{'✔' if p.status_code < 300 else '✖ ' + str(p.status_code)} champs réparés {c['id'][:8]} : {', '.join(maj)}")
        if p.status_code < 300:
            c["fait"] = True
            faites += 1
    # 28/12 : {"table": "upcoming_events", "id": "<id>", "bilan": {…même format que bilans.SCHEMA…}, "fait": false} écrit ou remplace
    # le résumé d'un événement passé, avec les mêmes contrôles que la chaîne. {"bilan": {"masque": true}} : doublon caché.
    for c in [c for c in entrees if not c.get("fait") and c.get("bilan") and c.get("id")]:
        from datetime import date

        import bilans
        r = requests.get(url_av, headers=ENTETES, timeout=30, params={"select": "*", "id": f"eq.{c['id']}"})
        if not r.ok or not r.json():
            print(f"· bilan : carte introuvable {c['id'][:8]}")
            continue
        e = r.json()[0]
        if c["bilan"].get("masque"):
            b, graves = {"cle": "bilan", "masque": True, "ecrit_le": date.today().isoformat()}, []
        else:
            b, graves, al = bilans.controler(c["bilan"], e, date.today())
            graves += [x for x in al if "retiré" in x]
        if not b or graves:
            print(f"✖ bilan refusé {c['id'][:8]} : {' ; '.join(graves)[:300]}")
            continue
        p = requests.patch(url_av, headers=dict(ENTETES, Prefer="return=minimal"), timeout=30,
                           params={"id": f"eq.{c['id']}"}, json={"blocs": bilans.avec_bilan(e.get("blocs"), b)})
        print(f"{'✔' if p.status_code < 300 else '✖ ' + str(p.status_code)} bilan {c['id'][:8]} : {b.get('titre', '(doublon caché)')}")
        if p.status_code < 300:
            c["fait"] = True
            faites += 1
    json.dump(entrees, open(FICHIER_TEXTES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{faites} correction(s) de texte appliquée(s).")
    return faites


# 20/12 soir (suivi qualité) : badge d'une fiche publiée (« En vente » donné à des travaux de recherche).
# 23/12 (suivi qualité) : heure exacte effaçable quand un report n'en donne plus (Ariane 6 : « début janvier »), sinon
# l'app continue d'afficher l'ancien jour et l'ancienne heure.
CHAMPS_REPARABLES = {"upcoming_events": ("event_date", "event_end", "event_utc", "event_time", "previous_date", "precision", "statut",
                                         "statut_raison",
                                         # 29/12 : carte rattachée au mauvais vol (Long March 10A liée à un vol Long March 2D, donc
                                         # remise « Lancé » à chaque passage) : il faut pouvoir changer son adresse source.
                                         "source_url", "source_name",
                                         "pratique", "autres_sources", "lieu"),
                     "advances": ("type_etude", "autres_sources", "traductions")}   # 01/01/2027 : fiche réorientée (sources et anglais relus)


# 02/12 (Maxime) : doublons à fusionner. qualite/fusions.json, entrées :
#   {"supprimer": "<id de la fiche en trop>", "garder": "<id de la fiche gardée>", "raison": "…", "fait": false}
# La source de la fiche supprimée est ajoutée aux « autres sources » de la fiche gardée, puis la fiche est supprimée.
FICHIER_FUSIONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "qualite", "fusions.json")


def fusionner() -> int:
    try:
        entrees = json.load(open(FICHIER_FUSIONS, encoding="utf-8"))
    except FileNotFoundError:
        return 0
    url = os.environ["SUPABASE_URL"].rstrip("/") + "/rest/v1/advances"
    n = 0
    for c in [c for c in entrees if not c.get("fait") and c.get("supprimer") and c.get("garder")]:
        r = requests.get(url, headers=ENTETES, timeout=30, params={
            "select": "id,title,source_url,source_name,published_at,autres_sources",
            "id": f"in.({c['supprimer']},{c['garder']})"})
        r.raise_for_status()
        lignes = {x["id"]: x for x in r.json()}
        en_trop, gardee = lignes.get(c["supprimer"]), lignes.get(c["garder"])
        if not en_trop or not gardee:
            print(f"· fusion : fiche introuvable ({c['supprimer'][:8]} / {c['garder'][:8]})")
            continue
        autres = gardee.get("autres_sources") or []
        if not any(a.get("url") == en_trop["source_url"] for a in autres) and en_trop["source_url"] != gardee["source_url"]:
            autres.append({"nom": en_trop["source_name"], "url": en_trop["source_url"],
                           "date": (en_trop.get("published_at") or "")[:10], "langue": "en"})
            requests.patch(url, headers=dict(ENTETES, Prefer="return=minimal"), timeout=30,
                           params={"id": f"eq.{gardee['id']}"}, json={"autres_sources": autres}).raise_for_status()
        d = requests.delete(url, headers=dict(ENTETES, Prefer="return=minimal"), timeout=30,
                            params={"id": f"eq.{en_trop['id']}"})
        if d.status_code < 300:
            n += 1
            c["fait"] = True
            print(f"✔ fusion : « {en_trop['title'][:60]} » supprimée, source ajoutée à « {gardee['title'][:60]} »")
        else:
            print(f"✖ fusion : suppression refusée ({d.status_code}) {d.text[:150]}")
    json.dump(entrees, open(FICHIER_FUSIONS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{n} fusion(s) de doublon.")
    return n


def main():
    if os.environ.get("REFAIRE") == "oui":
        return refaire()
    fusionner()
    corriger_textes()
    r = requests.get(URL, headers=ENTETES, timeout=30,
                     params={"select": "id,title,blocs", "limit": "500"})
    r.raise_for_status()
    modifiees = 0
    for e in r.json():
        blocs = e["blocs"] if isinstance(e["blocs"], list) else json.loads(e["blocs"] or "[]")
        neufs, notes = nettoyer(blocs, e.get("title") or "")
        titre = e.get("title") or ""
        for avant, apres in TEXTES:
            if avant in titre:
                titre = titre.replace(avant, apres)
                notes.append("titre corrigé")
            for b in neufs:
                if avant in (b.get("texte") or ""):
                    b["texte"] = b["texte"].replace(avant, apres)
                    notes.append(f"texte corrigé ({b.get('cle')})")
        if neufs == blocs and titre == e.get("title"):
            continue
        maj = {"blocs": neufs}
        if titre != e.get("title"):
            maj["title"] = titre
        p = requests.patch(URL, headers=dict(ENTETES, Prefer="return=minimal"), timeout=30,
                           params={"id": f"eq.{e['id']}"}, json=maj)
        ok = p.status_code < 300
        modifiees += ok
        print(f"{'✔' if ok else '✖ ' + str(p.status_code)} {e['title'][:70]}")
        for n in notes:
            print(f"     · {n}")
    print(f"\n{modifiees} carte(s) corrigée(s).")


if __name__ == "__main__":
    main()
