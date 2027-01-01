"""python decoupe.py <film> [res] [ech] [fin s] : fabrique <film>.json à partir de ORDRE (dans <film>.py : scène → numéro de phrase, ou
(numéro, décalage en s)) et de <film>.voix.json. L'animation Google Play (75 images) est ajoutée tout à la fin, sur la dernière scène."""
import json, os, re, sys
f = sys.argv[1]
res, ech = (int(x) for x in (sys.argv[2:4] + ["100", "16"])[:2]) if len(sys.argv) > 3 else (100, 16)
fin = float(sys.argv[4]) if len(sys.argv) > 4 else .45
ici = os.path.dirname(os.path.abspath(__file__))
s = open(f"{ici}/{f}.py").read()
i = s.index("ORDRE = dict(")
O = eval(s[i + 8:s.index("\n\n", i) if "\n\n" in s[i:] else None].split("\nSCENES")[0])
V = json.load(open(f"{ici}/{f}.voix.json"))["phrases"]
T = []
for k, v in O.items():
    n, d = v if isinstance(v, tuple) else (v, 0)
    T.append((k, 0 if n == 1 and not d else round((V[n - 1]["t"] + d - .07) * 30)))
q = V[-1]
N = round((q["t"] + (q["a"] - q["de"]) / q.get("vite", 1) + fin) * 30)
L = [dict(scene=k, debut=a, n=(T[j + 1][1] if j + 1 < len(T) else N) - a) for j, (k, a) in enumerate(T)]
for p in L:
    p["duree"], p["poids"] = round(p["n"] / 30, 3), 1
    print(f"{p['scene']:12s} {p['debut'] / 30:6.2f} {p['duree']:5.2f}")
json.dump(dict(film=f, images=N + 75, res=res, ech=ech, montage=dict(apres=N, n=75, scene=L[-1]["scene"], centre=L[-1]["n"] - 13, amp=12, appli=.02, voix=.1, forme="sin"), plans=L), open(f"{ici}/{f}.json", "w"), indent=1)
print("images", N + 75, "durée", round((N + 75) / 30, 2))
