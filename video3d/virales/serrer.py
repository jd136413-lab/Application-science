"""python serrer.py <film-en> <dossier de travail> [silence max, s] : raccourcit les silences de la prise (voix/<film>.wav) et décale les
mots (.mots.json) d'autant. La prise d'origine est gardée dans <film>.brut.wav et .brut.json."""
import json, os, sys
import numpy as np
import soundfile as sf

film, W = sys.argv[1:3]
G = float(sys.argv[3]) if len(sys.argv) > 3 else .12
b = f"{W}/voix/{film}"
if not os.path.exists(b + ".brut.wav"):
    os.rename(b + ".wav", b + ".brut.wav"); os.rename(b + ".mots.json", b + ".brut.json")
x, sr = sf.read(b + ".brut.wav")
x = x if x.ndim == 1 else x[:, 0]
h = int(.01 * sr)
n = len(x) // h
e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1))
bas = e < 10 ** (-56 / 20)     # la fin des phrases est très douce (−45 dB) : seuil bas
garde, i = np.ones(len(x), bool), 0
while i < n:
    if bas[i]:
        j = i
        while j < n and bas[j]:
            j += 1
        d = (j - i) * h - int(G * sr)
        if d > 0:                                                         # on enlève le milieu du silence
            m = (i * h + j * h) // 2
            garde[m - d // 2:m - d // 2 + d] = False
        i = j
    else:
        i += 1
c = np.r_[0, np.cumsum(garde)] / sr
M = json.load(open(b + ".brut.json"))
u = lambda t: round(float(c[min(len(x), max(0, int(t * sr)))]), 3)
json.dump([dict(m, de=u(m["de"]), a=u(m["a"])) for m in M], open(b + ".mots.json", "w"), ensure_ascii=False, indent=0)
y = x[garde]
sf.write(b + ".wav", y, sr)
print(film, round(len(x) / sr, 1), "→", round(len(y) / sr, 1), "s")
