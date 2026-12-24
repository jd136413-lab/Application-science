"""python rendre.py --film lituya --scene accroche --duree 5 --t 0,2.5 --res 40 --ech 12 --sortie dossier
ou --images 0-149 (30 images/s, t local à la scène). Écrit <scene>/0000.jpg…  --ancres : positions des repères seulement."""
import argparse, importlib, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base, bpy

a = argparse.ArgumentParser()
a.add_argument("--film"); a.add_argument("--scene"); a.add_argument("--duree", type=float)
a.add_argument("--t", default=""); a.add_argument("--images", default="", help="numéros dans la scène, ex. 0-35"); a.add_argument("--pas", type=int, default=1)
a.add_argument("--res", type=int, default=100); a.add_argument("--ech", type=int, default=24); a.add_argument("--sortie", default="/tmp/rendu")
a.add_argument("--ancres", action="store_true"); a.add_argument("--fils", type=int, default=0)
x = a.parse_args()
j = os.path.join(os.path.dirname(os.path.abspath(__file__)), x.film + ".json")
if x.res == 75 and x.ech == 20 and os.path.exists(j):                  # calcul final sur GitHub : le film peut fixer sa propre qualité
    d = json.load(open(j))
    x.res, x.ech = d.get("res", 75), d.get("ech", 20)
s = base.scene(x.ech, x.res)
if x.fils:
    s.render.threads_mode, s.render.threads = "FIXED", x.fils
t0 = time.time()
im = importlib.import_module(x.film).SCENES[x.scene](x.duree)
print("décor %.1f s" % (time.time() - t0), flush=True)
d = os.path.join(x.sortie, x.scene)
os.makedirs(d, exist_ok=True)
if x.t:
    L = [(f"t{float(v):05.2f}", float(v)) for v in x.t.split(",")]
else:
    i, j = map(int, x.images.split("-"))
    L = [(f"{k:04d}", k / 30) for k in range(i, j + 1, x.pas)]
anc = {}
for nom, t in L:
    t0 = time.time()
    r = im(t)
    if x.ancres:
        anc[nom] = {k: base.ecran(p) for k, p in (r or {}).items()}
        continue
    t1 = time.time()
    s.render.filepath = os.path.join(d, nom + ".jpg")
    bpy.ops.render.render(write_still=True)
    print("%s %s pose %.1f rendu %.1f" % (x.scene, nom, t1 - t0, time.time() - t1), flush=True)
if x.ancres:
    json.dump(anc, open(os.path.join(x.sortie, x.scene + ".ancres.json"), "w"))
