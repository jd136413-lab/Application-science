"""python caler.py <film> <dossier de travail> [écart s] [vitesse] : retrouve chaque phrase du texte (projets/<film>-fr/script.json) dans la
prise (voix/<film>.wav + .mots.json), resserre les silences et écrit <film>.voix.json. Affiche le début de chaque phrase (pour COUPES)."""
import difflib, json, os, re, sys, unicodedata
import numpy as np
import soundfile as sf

f, W = sys.argv[1:3]
E = float(sys.argv[3]) if len(sys.argv) > 3 else .13
VI = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
ici = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(f"{ici}/../projets/{f}-fr/script.json"))["plans"]
x, sr = sf.read(f"{W}/voix/{f}.wav")
M = json.load(open(f"{W}/voix/{f}.mots.json"))
n = lambda t: [q for q in re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode())]
A, ia, B, ib = [], [], [], []
for i, p in enumerate(P):
    for q in n(p.get("dit", p["texte"])):
        A.append(q); ia.append(i)
for j, m in enumerate(M):
    for q in n(m["mot"]):
        B.append(q); ib.append(j)
deb = {}
S = difflib.SequenceMatcher(None, A, B, autojunk=False)
pos = np.full(len(A), np.nan)
for a, b, k in S.get_matching_blocks():
    pos[a:a + k] = np.arange(b, b + k)
ok = ~np.isnan(pos)
pos = np.interp(np.arange(len(A)), np.where(ok)[0], pos[ok])
pr = []                                                                       # premier mot de chaque phrase
for i in range(len(P)):
    k = ia.index(i)
    if not ok[k] and k and ok[k - 1]:                                         # début non reconnu (nombre, date) : le mot qui suit la phrase d'avant
        pr.append(min(len(M) - 1, ib[int(pos[k - 1])] + 1))
    else:
        pr.append(ib[int(round(pos[k]))] if i else 0)
print("reconnu %.0f %%" % (100 * ok.mean()))
h = int(.005 * sr)
e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1))
fort = e > 10 ** (-50 / 20)
L, t = [], 0.0
for i, p in enumerate(P):
    a = M[pr[i]]["de"]
    b = M[pr[i + 1]]["de"] if i + 1 < len(P) else len(x) / sr
    u = lambda s: int(s * sr / h)
    # silence le plus long autour du début de la phrase suivante / précédente
    def coupure(s):
        lo, hi = max(0, u(s - .45)), min(len(fort), u(s + .30))
        best, k = (0, u(s), u(s)), lo
        while k < hi:
            if not fort[k]:
                j = k
                while j < len(fort) and not fort[j]:
                    j += 1
                if j - k > best[0]:
                    best = (j - k, k, j)
                k = j
            k += 1
        return best[1] * h / sr, best[2] * h / sr
    de = coupure(a)[1] if i else coupure(.1)[1]
    fi = coupure(b)[0] if i + 1 < len(P) else (np.where(fort)[0][-1] + 1) * h / sr
    de, fi = max(0, de - .03), min(len(x) / sr, fi + .05)
    L.append(dict(de=round(de, 3), a=round(fi, 3), t=round(t, 3), vite=VI, texte=p["texte"]))
    d = (fi - de) / VI
    print(f"{i + 1:2d}  t={t:6.2f}  durée={d:5.2f}  {p['texte'][:70]}  | {M[pr[i]]['mot']}")
    t += d + E
json.dump(dict(phrases=L), open(f"{ici}/{f}.voix.json", "w"), ensure_ascii=False, indent=1)
print("total", round(t, 2))
