"""Télécharge les musiques libres de liste.json (accord de Maxime, 01/01/2027). Une à la fois, sans insister. Écrit <sortie>/<cle>.mp3 et infos.json."""
import json, os, re, shutil, sys, time
import requests

ici, sortie = os.path.dirname(os.path.abspath(__file__)), sys.argv[1]
os.makedirs(sortie, exist_ok=True)
S = requests.Session(); infos = []
try:
    cat = S.get("https://incompetech.com/music/royalty-free/pieces.json", timeout=60).json()
    cat = cat if isinstance(cat, list) else next(v for v in cat.values() if isinstance(v, list))
except Exception as e:
    print("catalogue :", e); cat = []
vieux = {}
if len(sys.argv) > 2 and os.path.exists(sys.argv[2] + "/infos.json"):                     # déjà sur la branche : on ne redemande rien au site
    vieux = {i["cle"]: i for i in json.load(open(sys.argv[2] + "/infos.json"))}
for m in json.load(open(os.path.join(ici, "liste.json"))):
    if m["cle"] in vieux and os.path.exists(f"{sys.argv[2]}/{m['cle']}.mp3"):
        shutil.copy(f"{sys.argv[2]}/{m['cle']}.mp3", sortie); infos.append({**vieux[m["cle"]], "n": m["n"]}); continue
    try:
        u = m["url"]
        if u.startswith("page:"):
            p = S.get(u[5:], timeout=60).text
            u = re.findall(r'https?://[^"\'\s]+?\.mp3', p)[0]
        r = S.get(u, timeout=180); r.raise_for_status()
        assert len(r.content) > 300000 and (r.content[:3] == b"ID3" or r.content[:1] == b"\xff"), "pas un mp3"
        open(os.path.join(sortie, m["cle"] + ".mp3"), "wb").write(r.content)
        f = next((c for c in cat if str(c.get("filename", "")).lower() == requests.utils.unquote(u.split("/")[-1]).lower()), {})
        infos.append({**m, "url": u, "catalogue": {k: f.get(k) for k in ("title", "length", "bpm", "feel", "description", "credit", "isrc", "license")}})
        print("ok", m["cle"], len(r.content))
    except Exception as e:
        print("RATÉ", m["cle"], e)
    time.sleep(2)
json.dump(infos, open(os.path.join(sortie, "infos.json"), "w"), ensure_ascii=False, indent=1)
