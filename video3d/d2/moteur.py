"""Moteur de vidéo 2D NovaSTEM : chaque image est dessinée en SVG par le code du projet, puis convertie en PNG
(rsvg-convert, ou cairosvg en secours) et assemblée par ffmpeg en un segment par plan, au même format que le
rendu 3D (seg_<plan>_0001.mp4) : le montage (voix, karaoké, bruitages, musique, fondus) est donc le même.

python d2/moteur.py --projet asteroide --calage sorties/calage.json --sortie segments [--largeur 1080] [--apercu]
Le projet fournit projets/<projet>/scenes.py avec PLANS = {"p1": fonction(s, D) -> SVG complet} où s = secondes
depuis le début du plan et D = durée du plan (calée sur la voix ; le plan est dessiné un peu au-delà pour le fondu).
"""
import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
PLANS = {}
LARGEUR = 1080


def charger(projet):
    chemin = os.path.join(ICI, "..", "projets", projet, "scenes.py")
    spec = importlib.util.spec_from_file_location("scenes", chemin)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["scenes"] = mod
    spec.loader.exec_module(mod)
    return mod.PLANS


def en_png(svg: str, chemin: str, largeur: int):
    hauteur = largeur * 16 // 9
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-w", str(largeur), "-h", str(hauteur), "-o", chemin],
                       input=svg.encode(), check=True)
    else:
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode(), write_to=chemin, output_width=largeur, output_height=hauteur)


def _une_image(args):
    plan, i, s, D, chemin = args
    svg = PLANS[plan](s, D)
    en_png(svg, chemin, LARGEUR)
    if "<!--fx" in svg:                  # effets de cinéma demandés par la scène (halo, reflets, chocs…)
        import postfx
        postfx.traiter_fichier(chemin, svg)
    return i


def main():
    global PLANS, LARGEUR
    a = argparse.ArgumentParser()
    a.add_argument("--projet", required=True)
    a.add_argument("--calage", required=True)
    a.add_argument("--sortie", required=True)
    a.add_argument("--largeur", type=int, default=1080)
    a.add_argument("--apercu", action="store_true", help="seulement 4 images par plan, en planche")
    a.add_argument("--plans", default="", help="liste de plans à dessiner (p1,p3…), tous par défaut")
    x = a.parse_args()
    LARGEUR = x.largeur
    os.environ["R3D_LARGEUR"] = str(LARGEUR)      # le moteur 3D calcule ses images à la bonne finesse
    PLANS = charger(x.projet)
    calage = json.load(open(x.calage))
    ips = calage["ips"]
    os.makedirs(x.sortie, exist_ok=True)
    voulus = [p for p in x.plans.split(",") if p]
    for p in calage["plans"]:
        if voulus and p["id"] not in voulus:
            continue
        D = p["images"] / ips
        # 17/12 : les scènes peuvent lire le calage et le début du plan (mouvement continu d'un plan à l'autre)
        mod = sys.modules.get("scenes")
        if mod is not None:
            mod.CALAGE, mod.T0 = calage, p["debut_image"] / ips
        n = p.get("rendu", p["images"])
        tmp = tempfile.mkdtemp()
        if x.apercu:
            taches = [(p["id"], k, D * f, D, os.path.join(tmp, f"{k:05d}.png")) for k, f in enumerate((0.05, 0.35, 0.65, 0.95))]
        else:
            taches = [(p["id"], k, k / ips, D, os.path.join(tmp, f"{k:05d}.png")) for k in range(n)]
        with Pool(os.cpu_count() or 2) as pool:
            for _ in pool.imap_unordered(_une_image, taches, chunksize=4):
                pass
        if x.apercu:
            sh = ["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "%05d.png"),
                  "-vf", "scale=270:480,tile=4x1", "-frames:v", "1", os.path.join(x.sortie, f"apercu_{p['id']}.png")]
        else:
            sh = ["ffmpeg", "-v", "error", "-y", "-framerate", str(ips), "-i", os.path.join(tmp, "%05d.png"),
                  "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
                  os.path.join(x.sortie, f"seg_{p['id']}_0001.mp4")]
        subprocess.run(sh, check=True)
        shutil.rmtree(tmp)
        print(f"{p['id']} : {len(taches)} images dessinées")


if __name__ == "__main__":
    main()
