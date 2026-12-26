"""Essai : ressemblance entre chaque texte anglais et sa traduction, comparée à celle avec les textes voisins."""
import json, os, subprocess, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import traduire as t

t.PORT = 8098
subprocess.Popen(["./llama/llama-server", "-m", "b.gguf", "--embedding", "-t", "4", "-c", "8192", "-b", "2048", "-ub", "2048", "-np", "4", "--port", "8098"],
                 stdout=open("srv2.log", "w"), stderr=subprocess.STDOUT)
for _ in range(120):
    if t.pret(): break
    time.sleep(1)


def vecteurs(textes):
    r = []
    for i in range(0, len(textes), 64):
        d = t.appel("/v1/embeddings", {"input": textes[i:i + 64]})["data"]
        r += [x["embedding"] for x in sorted(d, key=lambda x: x["index"])]
    v = np.array(r, dtype=np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


sorte, codes, dossier, minutes = sys.argv[1], sys.argv[2].split(","), sys.argv[3], float(sys.argv[4])
debut, G = time.time(), t.groupes(sorte)
G = [[(str(f).strip(), str(e).strip()) for f, e in g if f and e] for g in G]
plat = [(i, f, e) for i, g in enumerate(G) for f, e in g]
faits = {c: t.ouvrir(f"{dossier}/{c}.json")[0] for c in codes}
utiles = [x for x in plat if any(t.cle_texte(x[1]) in faits[c] for c in codes)]
print(len(utiles), "textes", flush=True)
A = vecteurs([e for _, _, e in utiles]); print(time.time() - debut, flush=True)
groupes = np.array([i for i, _, _ in utiles])
sortie = {}
for c in codes:
    if time.time() - debut > minutes * 60: break
    ici = [k for k, (_, f, _) in enumerate(utiles) if t.cle_texte(f) in faits[c]]
    B = vecteurs([faits[c][t.cle_texte(utiles[k][1])] for k in ici])
    s = {}
    for b, k in zip(B, ici):
        v = np.where(np.abs(groupes - groupes[k]) <= 1)[0]
        sims = A[v] @ b
        autres = [(float(x), int(j)) for x, j in zip(sims, v) if utiles[j][2] != utiles[k][2]]
        x, j = max(autres) if autres else (0, k)
        s[t.cle_texte(utiles[k][1])] = [round(float(A[k] @ b), 3), round(x, 3), t.cle_texte(utiles[j][1])]
    sortie[c] = s
    print(c, len(s), time.time() - debut, flush=True)
json.dump(sortie, open(sys.argv[5], "w"))
