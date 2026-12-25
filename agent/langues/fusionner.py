"""fusionner.py neuf.json depose.json : ajoute au fichier déjà déposé (par une autre machine) ce que cette machine a traduit.
Avec un 3e argument (« fiches »), retire aussi les textes qui ne sont plus dans l'appli."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import traduire as t

neuf, depose = t.ouvrir(sys.argv[1]), t.ouvrir(sys.argv[2])
faits, rates = {**depose[0], **neuf[0]}, {c: max(neuf[1].get(c, 0), depose[1].get(c, 0)) for c in {*neuf[1], *depose[1]}}
if len(sys.argv) > 3:
    utiles = {t.cle_texte(str(f)) for g in t.groupes(sys.argv[3]) for f, _ in g if f}
    faits, rates = ({k: v for k, v in d.items() if k in utiles} for d in (faits, rates))
t.ecrire(sys.argv[2], faits, {k: v for k, v in rates.items() if k not in faits})
