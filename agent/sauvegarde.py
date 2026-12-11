"""Sauvegarde hebdomadaire de la base NovaSTEM (11/12/2026, études « sécurité »).

Supabase gratuit ne garde aucune sauvegarde : une erreur (ou « Repartir à zéro » lancé par
mégarde) effacerait toutes les fiches pour toujours. Ce script copie chaque semaine les tables
dans le repo PRIVÉ `novastem-suivi`, dossier sauvegardes/<date>/<table>.json.gz.
Les 8 dernières sauvegardes sont gardées (2 mois). Gratuit, aucun appel à Claude.
Sans le secret SUIVI_TOKEN, le script ne fait rien.

Pour restaurer : demander à Claude (il relit le fichier et réinsère les lignes).
"""
import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

import requests

TOKEN = os.environ.get("SUIVI_TOKEN", "").strip()
DEPOT = os.environ.get("SUIVI_DEPOT", "jd136413-lab/novastem-suivi")
GARDER = 8
# (table, colonne de tri stable). Pas la table des codes secrets (admin_secret).
TABLES = [("advances", "id"), ("upcoming_events", "id"), ("submissions", "id"),
          ("seen_urls", "url"), ("stats", "id")]


def lire_table(base, h, table, tri):
    lignes, debut = [], 0
    while True:
        r = requests.get(f"{base}/{table}", headers=h, timeout=120,
                         params={"select": "*", "order": f"{tri}.asc", "offset": str(debut), "limit": "1000"})
        if r.status_code == 404:
            return None                                   # table absente : ignorée
        r.raise_for_status()
        page = r.json()
        lignes += page
        if len(page) < 1000:
            return lignes
        debut += 1000
        if debut > 2_000_000:
            print(f"⚠ {table} : plus de 2 millions de lignes, sauvegarde partielle.")
            return lignes


def main():
    if not TOKEN:
        print("ℹ Sauvegarde : secret SUIVI_TOKEN absent, rien n'est fait.")
        return
    base = os.environ["SUPABASE_URL"].rstrip("/") + "/rest/v1"
    cle = os.environ["SUPABASE_SECRET_KEY"]
    h = {"apikey": cle, "Authorization": f"Bearer {cle}"}
    tmp = tempfile.mkdtemp()
    url = f"https://x-access-token:{TOKEN}@github.com/{DEPOT}.git"
    if subprocess.run(["git", "clone", "--depth", "1", "-q", url, tmp], capture_output=True).returncode != 0:
        print("⚠ Sauvegarde : repo privé inaccessible (nom ou jeton à vérifier).")
        sys.exit(1)
    jour = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    cible = os.path.join(tmp, "sauvegardes", jour)
    os.makedirs(cible, exist_ok=True)
    bilan = {}
    for table, tri in TABLES:
        try:
            lignes = lire_table(base, h, table, tri)
        except Exception as e:                            # une table en erreur n'empêche pas les autres
            print(f"⚠ {table} : {e}")
            bilan[table] = f"erreur : {str(e)[:120]}"
            continue
        if lignes is None:
            bilan[table] = "absente"
            continue
        with gzip.open(os.path.join(cible, f"{table}.json.gz"), "wt", encoding="utf-8") as f:
            json.dump(lignes, f, ensure_ascii=False)
        bilan[table] = len(lignes)
        print(f"✓ {table} : {len(lignes)} lignes")
    with open(os.path.join(cible, "bilan.json"), "w", encoding="utf-8") as f:
        json.dump({"le": datetime.now(timezone.utc).isoformat(), "lignes": bilan}, f, ensure_ascii=False, indent=1)
    # Garder les GARDER dernières sauvegardes
    dossiers = sorted(d for d in os.listdir(os.path.join(tmp, "sauvegardes")) if len(d) == 10)
    for vieux in dossiers[:-GARDER]:
        shutil.rmtree(os.path.join(tmp, "sauvegardes", vieux), ignore_errors=True)
    cmds = [["git", "-C", tmp, "config", "user.name", "github-actions[bot]"],
            ["git", "-C", tmp, "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"],
            ["git", "-C", tmp, "add", "-A"],
            ["git", "-C", tmp, "commit", "-q", "-m", f"Sauvegarde de la base du {jour}"],
            ["git", "-C", tmp, "push", "-q"]]
    for c in cmds:
        r = subprocess.run(c, capture_output=True, text=True)
        if r.returncode != 0 and "commit" not in c:
            print("⚠ Sauvegarde : envoi impossible :", (r.stderr or "")[:200].replace(TOKEN, "***"))
            sys.exit(1)
    if "advances" in bilan and not isinstance(bilan["advances"], int):
        sys.exit(1)                                       # la table principale n'a pas été copiée : en rouge
    print(f"Sauvegarde du {jour} terminée : {bilan}")


if __name__ == "__main__":
    main()
