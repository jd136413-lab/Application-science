"""Dépose les Shorts sur YouTube avec leur date de sortie (gratuit, remplace Buffer pour YouTube).

Lit calendrier-youtube.json. YouTube garde chaque vidéo en privé, puis la publie lui-même à l'heure prévue.
Modes (champ « mode » du calendrier, ou choisi à la main) : verifier (ne dépose rien), essai (dépose UNE vidéo privée nommée « ESSAI … », la relit, puis la supprime), programmer.
Une vidéo dont le titre est déjà sur la chaîne, même programmée, n'est jamais déposée deux fois.
Secrets GitHub : YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN.
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

OAUTH = os.environ.get("YT_OAUTH", "https://oauth2.googleapis.com/token")
API = os.environ.get("YT_API", "https://www.googleapis.com")
CALENDRIER = Path(os.environ.get("YT_CALENDRIER", Path(__file__).with_name("calendrier-youtube.json")))


def controler(reponse, etape):
    """Arrête avec le message de YouTube (jamais avec les clés)."""
    if reponse.status_code >= 400:
        sys.exit(f"ERREUR, {etape} : {reponse.status_code} {reponse.text[:600]}")
    return reponse


def connexion():
    r = controler(requests.post(OAUTH, timeout=60, data={
        "client_id": os.environ["YOUTUBE_CLIENT_ID"].strip(),
        "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"].strip(),
        "refresh_token": os.environ["YOUTUBE_REFRESH_TOKEN"].strip(),
        "grant_type": "refresh_token"}), "connexion à Google")
    s = requests.Session()
    s.headers["Authorization"] = "Bearer " + r.json()["access_token"]
    return s


def titres_en_ligne(s):
    """Nom de la chaîne et {titre: code} de toutes ses vidéos, y compris privées et programmées."""
    chaines = controler(s.get(f"{API}/youtube/v3/channels", timeout=60, params={
        "part": "snippet,contentDetails", "mine": "true"}), "lecture de la chaîne").json().get("items", [])
    if not chaines:
        sys.exit("ERREUR : ce compte Google n'a pas de chaîne YouTube.")
    liste = chaines[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    titres, page = {}, None
    while True:
        params = {"part": "snippet", "playlistId": liste, "maxResults": 50}
        if page:
            params["pageToken"] = page
        r = s.get(f"{API}/youtube/v3/playlistItems", params=params, timeout=60)
        if r.status_code == 404:      # chaîne sans vidéo
            break
        d = controler(r, "lecture des vidéos").json()
        titres |= {v["snippet"]["title"].strip(): v["snippet"]["resourceId"]["videoId"] for v in d.get("items", [])}
        page = d.get("nextPageToken")
        if not page:
            break
    return chaines[0]["snippet"]["title"], titres


def etats(s, deja):
    """Affiche l'état de chaque vidéo de la chaîne : publique ou privée, date prévue, refus éventuel."""
    codes = list(deja.values())
    for i in range(0, len(codes), 50):
        d = controler(s.get(f"{API}/youtube/v3/videos", timeout=60, params={
            "part": "snippet,status", "id": ",".join(codes[i:i + 50])}), "lecture des états").json()
        for v in d.get("items", []):
            e = v["status"]
            if e["privacyStatus"] != "public" and not e.get("publishAt"):
                continue              # vidéos privées de Maxime : le journal GitHub est public, ne jamais les afficher
            print("état :", v["snippet"]["title"][:60], "|", e["privacyStatus"], "|", e.get("publishAt", "sans date"), "|",
                  e.get("uploadStatus"), e.get("rejectionReason") or e.get("failureReason") or "")


def heure_utc(sortie):
    """« 2027-01-05 22:00 », heure de Paris, vers le format attendu par YouTube."""
    return datetime.strptime(sortie, "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("Europe/Paris")).astimezone(timezone.utc)


def deposer(s, v, quand=None):
    film = controler(requests.get(v["video"], timeout=300), "téléchargement de la vidéo").content
    statut = {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}
    if quand:
        statut["publishAt"] = quand.strftime("%Y-%m-%dT%H:%M:%SZ")
    fiche = {"snippet": {"title": v["titre"], "description": v["texte"], "tags": v.get("tags", []),
                         "categoryId": "28", "defaultLanguage": "en", "defaultAudioLanguage": "en"}, "status": statut}
    r = controler(s.post(f"{API}/upload/youtube/v3/videos", json=fiche, timeout=60, params={
        "uploadType": "resumable", "part": "snippet,status"}, headers={
        "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(film))}), "ouverture du dépôt")
    d = controler(s.put(r.headers["Location"], data=film, timeout=900,
                        headers={"Content-Type": "video/mp4"}), "dépôt de la vidéo").json()
    recu = d.get("status", {})
    if quand and (not recu.get("publishAt") or datetime.fromisoformat(recu["publishAt"].replace("Z", "+00:00")) != quand):
        sys.exit(f"ERREUR : {v['nom']} est déposée (https://youtu.be/{d['id']}), mais YouTube n'a pas gardé la date : {recu}")
    return d["id"]


def main():
    calendrier = json.loads(CALENDRIER.read_text(encoding="utf-8"))
    mode = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else calendrier["mode"]
    if mode not in ("verifier", "essai", "programmer"):
        sys.exit("Mode inconnu : verifier, essai ou programmer.")
    videos = calendrier["videos"]
    for v in videos:                   # tout contrôler avant le premier dépôt
        if not v["titre"].strip() or len(v["titre"]) > 100 or len(v["texte"].encode()) > 5000 or "<" in v["titre"] + v["texte"] or ">" in v["titre"] + v["texte"]:
            sys.exit(f"ERREUR : titre ou texte refusé par YouTube pour {v['nom']}.")
        heure_utc(v["sortie"])
    if len({v["titre"].strip() for v in videos}) != len(videos):
        sys.exit("ERREUR : deux vidéos du calendrier ont le même titre.")
    s = connexion()
    chaine, deja = titres_en_ligne(s)
    print(f"Chaîne : {chaine}, {len(deja)} vidéos.")
    if mode == "verifier":
        etats(s, deja)
    for v in sorted(videos, key=lambda v: v["sortie"]):
        quand = heure_utc(v["sortie"])
        if v["titre"].strip() in deja:
            print(f"déjà sur la chaîne : {v['nom']}")
        elif mode == "essai":
            code = deposer(s, dict(v, titre="ESSAI " + v["titre"][:90]))
            lu = controler(s.get(f"{API}/youtube/v3/videos", timeout=60, params={
                "part": "snippet,status", "id": code}), "relecture de l'essai").json()["items"][0]
            print(f"essai déposé : {lu['snippet']['title']}, {lu['status']['privacyStatus']}, {lu['status'].get('uploadStatus')}")
            controler(s.delete(f"{API}/youtube/v3/videos", params={"id": code}, timeout=60), "suppression de l'essai")
            print("essai supprimé de la chaîne")
            return
        elif quand < datetime.now(timezone.utc) + timedelta(minutes=15):
            print(f"date passée, pas déposée : {v['nom']} ({v['sortie']})")
        elif mode == "verifier":
            with requests.get(v["video"], stream=True, timeout=60) as r:
                etat = f"vidéo lisible, {int(r.headers.get('Content-Length', 0)) // 1_000_000} Mo" if r.ok else f"VIDÉO ILLISIBLE ({r.status_code})"
            print(f"à déposer : {v['nom']} pour le {v['sortie']}, {etat}")
        else:
            print(f"programmée : {v['nom']} le {v['sortie']} https://youtu.be/{deposer(s, v, quand)}")


if __name__ == "__main__":
    main()
