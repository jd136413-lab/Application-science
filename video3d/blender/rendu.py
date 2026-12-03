"""Rendu d'un plan : python rendu.py --projet tardigrade --plan p3 --images 150 --sortie dossier [--apercu] [--fixe N]
--fixe N : une seule image (la N-ième), pour le storyboard."""
import argparse
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun  # noqa: E402

a = argparse.ArgumentParser()
a.add_argument("--projet", required=True)
a.add_argument("--plan", required=True)
a.add_argument("--images", type=int, required=True)
a.add_argument("--sortie", required=True)
a.add_argument("--apercu", action="store_true")
a.add_argument("--fixe", type=int)
a.add_argument("--debut", type=int, default=1)
a.add_argument("--fin", type=int)
a.add_argument("--echantillons", type=int, default=48)
x = a.parse_args()

plans = importlib.import_module(f"plans_{x.projet}").PLANS
commun.nouvelle_scene(apercu=x.apercu, echantillons=x.echantillons)
plans[x.plan](x.images)
commun.lisser_tout() if False else None
os.makedirs(x.sortie, exist_ok=True)
if x.fixe:
    commun.rendre_image(os.path.join(x.sortie, f"{x.plan}.png"), x.fixe)
else:
    commun.rendre_sequence(os.path.join(x.sortie, x.plan), x.debut, x.fin or x.images)
