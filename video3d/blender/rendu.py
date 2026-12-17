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
a.add_argument("--ancres-seules", action="store_true")
a.add_argument("--resolution", type=int, default=75)
x = a.parse_args()

# 17/12 : le calage (durée de chaque plan) est lisible par les plans : un mouvement peut continuer d'un plan à
# l'autre (course de billes, pendules). Projets « nom-fr » / « nom-en » : mêmes plans (plans_nom.py), LANGUE fixée.
_cal = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sorties", "calage.json")
if os.path.exists(_cal):
    import json as _json
    commun.CALAGE = _json.load(open(_cal))
commun.PLAN = x.plan
_base, _, _langue = x.projet.partition("-")
commun.LANGUE = _langue or "en"
try:
    plans = importlib.import_module(f"plans_{x.projet}").PLANS
except ModuleNotFoundError:
    plans = importlib.import_module(f"plans_{_base}").PLANS
commun.nouvelle_scene(apercu=x.apercu, echantillons=x.echantillons, resolution=x.resolution)
plans[x.plan](x.images)
os.makedirs(x.sortie, exist_ok=True)


def ancres(debut, fin, chemin):
    """Position à l'écran (0..1, origine en haut à gauche) des points « ancre » : les étiquettes du montage les suivent."""
    import json
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    objs = [o for o in bpy.data.objects if "ancre" in o]
    if not objs:
        return
    res = {}
    for f in range(debut, fin + 1):
        sc.frame_set(f)
        res[f] = {}
        for o in objs:
            v = world_to_camera_view(sc, sc.camera, o.matrix_world.translation)
            d0, d1 = list(o["vis"])
            visible = v.z > 0 and d0 <= (f - 1) / max(1, x.images - 1) <= d1
            res[f][o["ancre"]] = [round(v.x, 4), round(1 - v.y, 4), visible]
    json.dump({"plan": x.plan, "images": x.images, "ancres": res}, open(chemin, "w"))


if x.ancres_seules:
    ancres(x.debut, x.fin or x.images, os.path.join(x.sortie, f"ancres_{x.plan}_{x.debut:04d}.json"))
elif x.fixe:
    ancres(x.fixe, x.fixe, os.path.join(x.sortie, f"ancres_{x.plan}.json"))
    commun.rendre_image(os.path.join(x.sortie, f"{x.plan}.png"), x.fixe)
else:
    fin = x.fin or x.images
    ancres(x.debut, fin, os.path.join(x.sortie, f"ancres_{x.plan}_{x.debut:04d}.json"))
    commun.rendre_sequence(os.path.join(x.sortie, x.plan), x.debut, fin)
