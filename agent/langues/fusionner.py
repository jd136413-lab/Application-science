"""fusionner.py neuf.json avant.json depose.json mode : ajoute au fichier déjà déposé (par une autre machine) ce que cette machine a
traduit, c'est-à-dire ce qui n'était pas dans avant.json : un texte retiré entre-temps par verifier.py ne revient pas.
En mode « fiches », retire aussi les textes qui ne sont plus dans l'appli."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import traduire as t

neuf, avant, depose = (t.ouvrir(f) for f in sys.argv[1:4])
faits = {**depose[0], **{c: x for c, x in neuf[0].items() if avant[0].get(c) != x}}
rates = {c: max(neuf[1].get(c, 0), depose[1].get(c, 0)) for c in {*neuf[1], *depose[1]}}
if sys.argv[4] == "fiches":
    utiles = {t.cle_texte(str(f)) for g in t.groupes("fiches") for f, _ in g if f}
    faits, rates = ({k: v for k, v in d.items() if k in utiles} for d in (faits, rates))
t.ecrire(sys.argv[3], faits, {k: v for k, v in rates.items() if k not in faits})
