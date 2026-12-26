"""fusionner.py neuf.json avant.json depose.json mode : ajoute au fichier déjà déposé (par une autre machine) ce que cette machine a
traduit, c'est-à-dire ce qui n'était pas dans avant.json, et en retire ce que verifier.py y a refusé. Un texte retiré entre-temps par
verifier.py ne revient pas. S'il n'y a que des listes (dossier verifies), les réunit.
En mode « fiches », retire aussi les textes qui ne sont plus dans l'appli."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import traduire as t

if os.path.basename(os.path.dirname(sys.argv[1])) == "verifies":
    listes = [set(json.load(open(f))) if os.path.exists(f) else set() for f in sys.argv[1:4]]
    os.makedirs(os.path.dirname(sys.argv[3]), exist_ok=True)
    json.dump(sorted((listes[2] - (listes[1] - listes[0])) | listes[0]), open(sys.argv[3], "w"), separators=(",", ":"))
    raise SystemExit

neuf, avant, depose = (t.ouvrir(f) for f in sys.argv[1:4])
faits = {**depose[0], **{c: x for c, x in neuf[0].items() if avant[0].get(c) != x}}
for c, x in avant[0].items():
    if c not in neuf[0] and depose[0].get(c) == x:
        faits.pop(c, None)
rates = {c: max(neuf[1].get(c, 0), depose[1].get(c, 0)) for c in {*neuf[1], *depose[1]}}
if sys.argv[4] == "fiches":
    utiles = {t.cle_texte(str(f)) for g in t.groupes("fiches") for f, _ in g if f}
    faits, rates = ({k: v for k, v in d.items() if k in utiles} for d in (faits, rates))
t.ecrire(sys.argv[3], faits, {k: v for k, v in rates.items() if k not in faits})
