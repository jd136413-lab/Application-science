import sys, importlib, subprocess, os
from PIL import Image
mod = importlib.import_module(sys.argv[1])
os.makedirs(sys.argv[1], exist_ok=True)
fichiers = []
for i, svg in enumerate(mod.images(), 1):
    p = f"{sys.argv[1]}/{i}.svg"; open(p, "w").write(svg)
    subprocess.run(["rsvg-convert", "-w", "540", "-h", "960", p, "-o", p[:-4] + ".png"], check=True)
    fichiers.append(p[:-4] + ".png")
ims = [Image.open(f) for f in fichiers]
t = Image.new("RGB", (540 * 4 + 30, 960 * 2 + 10), (20, 20, 30))
for i, im in enumerate(ims):
    t.paste(im, ((i % 4) * 550, (i // 4) * 970))
t.save(f"{sys.argv[1]}_planche.png")
