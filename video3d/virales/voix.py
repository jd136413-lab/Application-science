"""python voix.py <film> <dossier de travail> : découpe la prise (voix/<film>.wav + .mots.json), place les phrases dans le temps
de la vidéo (découpe dans <film>.voix.json) → voix/<film>.place.wav et voix/<film>.json (mots avec leur heure)."""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf

film, W = sys.argv[1:3]
ici = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(f"{ici}/{film}.voix.json"))
D = json.load(open(f"{ici}/{film.removesuffix('-en')}.json"))["images"] / 30
x, sr = sf.read(f"{W}/voix/{film}.wav")
Wm = json.load(open(f"{W}/voix/{film}.mots.json"))
y, M = np.zeros(int(D * sr) + sr), []
for q in C["phrases"]:
    a, b, t = q["de"], q["a"], q["t"]
    s, v = x[int(a * sr):int(b * sr)].copy(), q.get("vite", 1)
    if v != 1:                                         # phrase un peu accélérée, même hauteur de voix (rubberband)
        sf.write("/tmp/ph_"+film+".wav", s, sr); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/ph_"+film+".wav", "-af", f"rubberband=tempo={v}", "/tmp/ph2_"+film+".wav"], check=True)
        s = sf.read("/tmp/ph2_"+film+".wav")[0]
    n = int(.012 * sr); s[:n] *= np.linspace(0, 1, n); n = int(.05 * sr); s[-n:] *= np.linspace(1, 0, n)
    i = int(t * sr); s = s[:max(0, len(y) - i)]; y[i:i + len(s)] += s
    aff = re.sub(r"\s+([!?])", "\u00a0\\1", q["texte"]).split(" ")
    m = []
    for w in Wm:
        if not (a - .1 <= w["de"] < b - .08) or not re.search(r"\w", w["mot"]):
            continue
        if m and (w["mot"][0] in "'-" or re.match(r",\d", w["mot"]) or m[-1]["mot"].lower() in ("l", "d", "s", "n", "c", "qu", "jusqu", "quelqu")):
            m[-1] = dict(m[-1], mot=m[-1]["mot"] + w["mot"]); continue
        m.append(w)
    if "heures" in q:
        h = q["heures"]
    elif len(m) == len(aff):
        h = [w["de"] for w in m]
    else:                                              # nombre de mots différent : on répartit selon la longueur des mots
        print("!!", len(aff), len(m), q["texte"], "|", " ".join(w["mot"] for w in m))
        lo = np.cumsum([0] + [len(z) + 1.5 for z in aff]); lw = np.cumsum([0] + [len(w["mot"]) + 1.5 for w in m])
        h = np.interp(lo[:-1] / lo[-1], lw / lw[-1], [w["de"] for w in m] + [m[-1]["a"]])
    if h[0] - a > .25 * v: h = [a + .05] + list(h[1:])                 # la transcription entend parfois le premier mot en retard
    M.append(dict(t=t, f=round(t + (b - a) / v, 3), texte=q["texte"], titre=q.get("titre", False), mots=[[z, round(max(0, float(u) - a) / v + t, 3)] for z, u in zip(aff, h)]))
# prise trop douce ou irrégulière (−31 dB pour « nyos-en », −20 d'habitude) : on remonte les passages faibles, puis tout au même niveau
db = lambda z: 20 * np.log10(np.sqrt(np.mean(z ** 2)) + 1e-6)
actif = np.concatenate([y[int(m["t"] * sr):int(m["f"] * sr)] for m in M])
if db(actif) < -26:
    n = int(.25 * sr); e = np.sqrt(np.convolve(y ** 2, np.ones(n) / n, "same") + 1e-12); ref = np.sqrt(np.mean(actif ** 2))
    g = np.where(e > 10 ** (-58 / 20), np.clip((ref / e) ** .65, .6, 4.5), 1); g = np.convolve(g, np.ones(n // 3) / (n // 3), "same"); y *= g
    y *= 10 ** (-20 / 20) / np.sqrt(np.mean((np.concatenate([y[int(m["t"] * sr):int(m["f"] * sr)] for m in M])) ** 2)); y = np.tanh(y / .8) * .8
sf.write(f"{W}/voix/{film}.place.wav", y[:int(D * sr)], sr)
json.dump(M, open(f"{W}/voix/{film}.json", "w"), ensure_ascii=False)
for m in M:
    print(m["t"], m["f"], " ".join(f"{w[0]}[{w[1]}]" for w in m["mots"]))
