"""python placer_en.py <film> <dossier de travail> : repère chaque phrase anglaise dans la prise (voix/<film>-en.wav + .mots.json) et
la pose à l'heure de la phrase française → <film>-en.voix.json (à relire), à donner ensuite à voix.py <film>-en.
Quand l'anglais est plus long, les phrases se décalent un peu (0,22 s au plus) puis sont accélérées (« vite », 1,2 au plus)."""
import difflib, json, os, re, sys

film, W = sys.argv[1:3]
VMAX = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
ici = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(f"{ici}/{film}.voix.json"))["phrases"]
D = json.load(open(f"{ici}/{film}.json"))["images"] / 30
S = json.load(open(f"{ici}/../projets/{film}-en/script.json"))
T = [p["texte"] for p in S["plans"]]
M = [m for m in json.load(open(f"{W}/voix/{film}-en.mots.json")) if re.search(r"\w", m["mot"])]
let = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
assert len(T) == len(F), (len(T), len(F))
# alignement par lettres cumulées : robuste aux nombres écrits autrement
A, B, ia, ib = "", "", [], []
tout = "".join(let(m["mot"]) for m in M)
note = lambda c: difflib.SequenceMatcher(None, "".join(map(let, c)), tout, autojunk=False).ratio()
for i, t in enumerate(max(T, [p.get("dit", p["texte"]) for p in S["plans"]], key=note)):
    A += let(t); ia += [i] * len(let(t))
for j, m in enumerate(M):
    B += let(m["mot"]); ib += [j] * len(let(m["mot"]))
prem, der = {}, {}
for a, b, n in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
    for k in range(n):
        i, j = ia[a + k], ib[b + k]; prem.setdefault(i, j); der[i] = j
Q = []
for i, (t, f) in enumerate(zip(T, F)):
    j0 = prem[i] if i == 0 else der.get(i - 1, prem[i] - 1) + 1
    j1 = der[i]
    de = max(M[j0]["de"] - .04, 0 if j0 == 0 else M[j0 - 1]["a"] - .02)
    a = min(M[j1]["a"] + .1, M[j1 + 1]["de"] - .02 if j1 + 1 < len(M) else 1e9)
    Q.append(dict(de=round(de, 3), a=round(a, 3), t=f["t"], texte=t, vite=1.0, **({"titre": True} if f.get("titre") else {})))
# chaque coupe tombe dans le vrai silence le plus long autour de la limite trouvée par la transcription (souvent fausse de 0,2 s)
import numpy as np, soundfile as sf
_x, _sr = sf.read(f"{W}/voix/{film}-en.wav"); _h = int(.01 * _sr); _x = _x if _x.ndim == 1 else _x[:, 0]
_b = np.sqrt((_x[:len(_x) // _h * _h].reshape(-1, _h) ** 2).mean(1)) < 10 ** (-54 / 20)
_S, _i = [], 0
while _i < len(_b):
    if _b[_i]:
        _j = _i
        while _j < len(_b) and _b[_j]: _j += 1
        if _j - _i >= 4: _S.append((_i / 100, _j / 100))
        _i = _j
    else: _i += 1
for i in range(1, len(Q)):
    c = Q[i]["de"]; L = [(min(b - a, .12) - .25 * abs((a + b) / 2 - c), a, b) for a, b in _S if abs((a + b) / 2 - c) < .32]
    if L:
        _, a, b = max(L); Q[i]["de"], Q[i - 1]["a"] = round(max(a, b - .03), 3), round(min(b, a + .08), 3)
        if abs(b - c) > .1: print("  coupe", i, c, "→", Q[i]["de"])
def heures():
    """heures les plus proches du français sans que deux phrases se chevauchent (régression isotone)"""
    L = [(q["a"] - q["de"]) / q["vite"] + .03 for q in Q] + [0]; c, blocs = 0, []
    for f, l in zip([f["t"] for f in F] + [D - .05], L):
        k = 1e4 if not blocs or l == 0 else 1                                            # début et fin de la vidéo : fixes
        blocs.append([(f - c) * k, k, 1]); c += l
        while len(blocs) > 1 and blocs[-2][0] / blocs[-2][1] > blocs[-1][0] / blocs[-1][1]:
            b = blocs.pop(); blocs[-1] = [x + y for x, y in zip(blocs[-1], b)]
    h, c, i = [], 0, 0
    for s, k, n in blocs:
        for _ in range(n): h.append(s / k + c); c += L[i]; i += 1
    return h, blocs
ECART = .22
while True:
    h, blocs = heures()
    pire = max(range(len(F)), key=lambda i: abs(h[i] - F[i]["t"]))
    if abs(h[pire] - F[pire]["t"]) <= ECART: break
    n0 = 0
    for _, _, n in blocs:
        if n0 <= pire < n0 + n: break
        n0 += n
    ok = [i for i in range(n0, min(n0 + n, len(F))) if Q[i]["vite"] < VMAX]
    if not ok: print("!! ne tient pas autour de la phrase", pire); break
    for i in ok: Q[i]["vite"] = round(Q[i]["vite"] + .01, 2)
for i, q in enumerate(Q):
    q["t"] = round(max(0, h[i]), 3)
    print(i, f'{q["t"]:.2f} ({q["t"] - F[i]["t"]:+.2f}) x{q["vite"]}', q["texte"])
open(f"{ici}/{film}-en.voix.json", "w").write('{"phrases":[\n' + ",\n".join(json.dumps(q, ensure_ascii=False) for q in Q) + "\n]}\n")
