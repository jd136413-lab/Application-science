"""Découpe un film (video3d/virales/<film>.json) en morceaux de durée de calcul comparable, pour les serveurs GitHub."""
import json
import os
import sys

film, choix = sys.argv[1], [s for s in (sys.argv[2] if len(sys.argv) > 2 else "").split(",") if s]
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), film + ".json")))
res = []
for p in d["plans"]:
    if choix and p["scene"] not in choix:
        continue
    k = max(1, round(p["n"] * p["poids"] / 48))
    bornes = [round(i * p["n"] / k) for i in range(k + 1)]
    for a, b in zip(bornes, bornes[1:]):
        res.append(dict(scene=p["scene"], duree=p["duree"], images=f"{a}-{b - 1}", nombre=b - a))
print(json.dumps(res))
