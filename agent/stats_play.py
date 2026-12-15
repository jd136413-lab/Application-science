"""Statistiques officielles Google Play (15/12/2026, demandé par Maxime).

Chaque jour, copie dans le repo PRIVÉ `novastem-suivi`, dossier `play/`, les rapports que Google Play
dépose dans le dossier Cloud Storage du compte développeur :
  • play/stats/…   : installations, désinstallations, mises à jour (par jour, et par pays, langue,
                     téléphone, version d'Android, version de l'appli), notes, plantages, visites de la fiche… ;
  • play/reviews/… : les avis écrits ;
  • play/resume.md : un résumé lisible (installations des 30 derniers jours, pays du mois).
Les fichiers de Google sont en UTF-16 : ils sont réécrits en UTF-8 pour être lisibles sur GitHub.
Seuls les fichiers nouveaux ou modifiés depuis le dernier passage sont téléchargés (play/index.json).

Rien n'est écrit dans les journaux publics : ni chiffre, ni adresse du dossier.
Gratuit, aucun appel à Claude. Secrets : FIREBASE_SERVICE_ACCOUNT (compte de service autorisé dans la
Play Console à « télécharger les rapports groupés »), PLAY_RAPPORTS_URI (« Copier l'URI Cloud Storage »),
SUIVI_TOKEN (écriture dans novastem-suivi).
"""
import csv
import io
import json
import os
import subprocess
import sys
import tempfile
from collections import defaultdict
from datetime import datetime, timezone
from urllib.parse import quote

import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

PAQUET = "fr.novum.novum"
DEPOT = os.environ.get("SUIVI_DEPOT", "jd136413-lab/novastem-suivi")
DOSSIERS = ("stats/", "reviews/")
API = "https://storage.googleapis.com/storage/v1/b"


def jeton() -> str:
    info = json.loads(os.environ["FIREBASE_SERVICE_ACCOUNT"])
    cred = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/devstorage.read_only"])
    cred.refresh(Request())
    return cred.token


def nom_dossier(uri: str) -> str:
    """« gs://pubsite_prod_rev_123/stats » → « pubsite_prod_rev_123 »."""
    return uri.strip().removeprefix("gs://").strip("/").split("/")[0]


def lister(dossier: str, h: dict, prefixe: str) -> list:
    objets, page = [], None
    while True:
        p = {"prefix": prefixe, "fields": "items(name,updated),nextPageToken"}
        if page:
            p["pageToken"] = page
        r = requests.get(f"{API}/{dossier}/o", headers=h, params=p, timeout=60)
        if r.status_code in (401, 403):
            raise PermissionError(r.status_code)
        r.raise_for_status()
        d = r.json()
        objets += d.get("items", [])
        page = d.get("nextPageToken")
        if not page:
            return objets


def en_texte(brut: bytes) -> str:
    if brut[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return brut.decode("utf-16")
    return brut.decode("utf-8-sig", errors="replace")


def lire_csv(chemin: str) -> list:
    with open(chemin, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def nombre(v) -> int:
    try:
        return int(float(str(v).replace(",", "").strip() or 0))
    except ValueError:
        return 0


def colonne(ligne: dict, *noms):
    for n in noms:
        if n in ligne:
            return ligne[n]
    return None


def resume(racine: str) -> str:
    """Résumé lisible à partir des fichiers d'installations (vue d'ensemble et par pays)."""
    dossier = os.path.join(racine, "stats", "installs")
    if not os.path.isdir(dossier):
        return "# Statistiques Google Play\n\nAucun rapport d'installations reçu pour l'instant.\n"
    fichiers = sorted(os.listdir(dossier))
    jours = {}
    for f in (x for x in fichiers if x.endswith("_overview.csv") and PAQUET in x):
        for l in lire_csv(os.path.join(dossier, f)):
            jours[l.get("Date", "")] = l
    lignes = ["# Statistiques Google Play (chiffres officiels)", "",
              f"Mis à jour le {datetime.now(timezone.utc):%d/%m/%Y à %H:%M} UTC. "
              "Google publie ces chiffres avec quelques jours de retard.", "",
              "« Nouveaux utilisateurs » = Daily User Installs (comptes Google qui installent pour la première fois). "
              "« Installations appareil » = Daily Device Installs (y compris réinstallations et nouveaux téléphones). "
              "Les mises à jour (Daily Device Upgrades) ne sont jamais comptées comme installations.", ""]
    dates = sorted(d for d in jours if d)
    if dates:
        lignes += [f"Dernier jour disponible : **{dates[-1]}**.", "",
                   "| Jour | Nouveaux utilisateurs | Installations appareil | Désinstallations (utilisateurs) | Mises à jour | Total utilisateurs depuis le début |",
                   "|---|---|---|---|---|---|"]
        for d in reversed(dates[-30:]):
            l = jours[d]
            lignes.append("| {} | {} | {} | {} | {} | {} |".format(
                d, nombre(colonne(l, "Daily User Installs")), nombre(colonne(l, "Daily Device Installs")),
                nombre(colonne(l, "Daily User Uninstalls")), nombre(colonne(l, "Daily Device Upgrades")),
                colonne(l, "Total User Installs") or "?"))
        derniers = dates[-30:]
        lignes += ["", f"Total sur ces {len(derniers)} jours : **{sum(nombre(colonne(jours[d], 'Daily User Installs')) for d in derniers)}** "
                   "nouveaux utilisateurs.", ""]
    pays = [x for x in fichiers if x.endswith("_country.csv") and PAQUET in x]
    if pays:
        dernier = pays[-1]
        mois = dernier.split("_")[-2]
        somme = defaultdict(int)
        for l in lire_csv(os.path.join(dossier, dernier)):
            somme[colonne(l, "Country") or "?"] += nombre(colonne(l, "Daily User Installs"))
        lignes += [f"## Nouveaux utilisateurs par pays, mois {mois[4:]}/{mois[:4]}", "", "| Pays | Nouveaux utilisateurs |", "|---|---|"]
        for p, n in sorted(somme.items(), key=lambda x: -x[1]):
            if n:
                lignes.append(f"| {p} | {n} |")
    return "\n".join(lignes) + "\n"


def main():
    uri = os.environ.get("PLAY_RAPPORTS_URI", "").strip()
    token = os.environ.get("SUIVI_TOKEN", "").strip()
    if not uri or not os.environ.get("FIREBASE_SERVICE_ACCOUNT") or not token:
        print("::warning title=Statistiques Google Play::Secret PLAY_RAPPORTS_URI, FIREBASE_SERVICE_ACCOUNT ou SUIVI_TOKEN absent : rien à faire.")
        return 0
    dossier = nom_dossier(uri)
    h = {"Authorization": f"Bearer {jeton()}"}
    try:
        objets = [o for p in DOSSIERS for o in lister(dossier, h, p)]
    except PermissionError:
        print("::error title=Statistiques Google Play::Accès refusé au dossier des rapports. Vérifier dans la Play Console "
              "(Utilisateurs et autorisations) que le compte de service a le droit « télécharger les rapports groupés » "
              "au niveau du compte ; Google met parfois 1 à 2 jours à l'activer.")
        return 1

    tmp = tempfile.mkdtemp()
    url = f"https://x-access-token:{token}@github.com/{DEPOT}.git"
    if subprocess.run(["git", "clone", "--depth", "1", "-q", url, tmp], capture_output=True).returncode != 0:
        print("::error title=Statistiques Google Play::repo privé inaccessible (nom ou jeton SUIVI_TOKEN à vérifier).")
        return 1
    racine = os.path.join(tmp, "play")
    os.makedirs(racine, exist_ok=True)
    chemin_index = os.path.join(racine, "index.json")
    index = json.load(open(chemin_index, encoding="utf-8")) if os.path.exists(chemin_index) else {}

    nouveaux = 0
    for o in objets:
        nom = o["name"]
        if nom.endswith("/") or not nom.endswith(".csv") or index.get(nom) == o.get("updated"):
            continue
        r = requests.get(f"{API}/{dossier}/o/{quote(nom, safe='')}", headers=h, params={"alt": "media"}, timeout=120)
        r.raise_for_status()
        cible = os.path.join(racine, nom)
        os.makedirs(os.path.dirname(cible), exist_ok=True)
        with open(cible, "w", encoding="utf-8", newline="") as f:
            f.write(en_texte(r.content))
        index[nom] = o.get("updated")
        nouveaux += 1

    json.dump(index, open(chemin_index, "w", encoding="utf-8"), indent=1, sort_keys=True)
    with open(os.path.join(racine, "resume.md"), "w", encoding="utf-8") as f:
        f.write(resume(racine))

    git = ["git", "-C", tmp, "-c", "user.name=agent-novastem", "-c", "user.email=agent@novastem.invalid"]
    subprocess.run(git + ["add", "-A"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", f"Statistiques Google Play : {nouveaux} fichier(s) mis à jour"], capture_output=True)
    p = subprocess.run(git + ["push", "-q"], capture_output=True)
    if p.returncode != 0:
        print("::error title=Statistiques Google Play::envoi dans le repo privé refusé.")
        return 1
    # Aucun chiffre ici : les journaux de ce repo sont publics.
    print(f"::notice title=Statistiques Google Play::{len(objets)} rapport(s) trouvés, {nouveaux} mis à jour dans le repo privé (dossier play/).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
