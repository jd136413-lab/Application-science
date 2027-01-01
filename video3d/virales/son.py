"""Sons des vidéos virales : musique et bruitages entièrement calculés ici (aucun droit d'auteur).
Chaque film a sa partition (<film>_son.py) : from son import * ; S0 = Son(durée) ; S0.pose(...) ; S0.finir(film, dossier)."""
import os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

S = 48000
rng = np.random.default_rng(4)
T = lambda d: np.arange(int(d * S)) / S
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def fil(x, t, f, o=2):
    return sosfilt(butter(o, np.array(f) / (S / 2), t, output="sos"), x, axis=0)


def env(n, a=.005, r=.1):
    e = np.ones(n); k = min(n, max(1, int(a * S))); e[:k] = np.linspace(0, 1, k); r = min(n, int(r * S)); e[n - r:] *= np.linspace(1, 0, r) ** 1.5
    return e


def bruit(d): return rng.standard_normal(int(d * S))


def scie(f, d, brill=6000, det=(0,)):
    t = T(d); o = np.zeros((len(t), 2))
    for q, c in enumerate(det):
        ff = f * 2 ** (c / 1200); p = rng.random() * 6.28; w = np.zeros(len(t)); k = 1
        while k * ff < min(14000, brill * 2.2):
            w += np.sin(2 * np.pi * k * ff * t + p * k) / k / (1 + (k * ff / brill) ** 3); k += 1
        pan = (q % 2 * 2 - 1) * .7 * (q > 0); o += np.stack([w * np.sqrt((1 - pan) / 2), w * np.sqrt((1 + pan) / 2)], 1)
    return o / len(det) ** .6


def kick(): t = T(.42); return np.sin(2 * np.pi * (46 * t + 95 * .035 * (1 - np.exp(-t / .035)))) * np.exp(-t / .13) + fil(bruit(.42), 'high', 3000) * np.exp(-t / .004) * .25
def claque(): t = T(.32); b = fil(bruit(.32), 'band', (900, 7500)); return b * (np.exp(-t / .07) + .6 * np.exp(-((t - .012) / .004) ** 2)) * .55 + np.sin(2 * np.pi * 190 * t) * np.exp(-t / .05) * .35
def charl(o=False): d = .22 if o else .055; t = T(d); return fil(bruit(d), 'high', 8000) * np.exp(-t / (.07 if o else .014)) * .35
def tom(f=80): t = T(.6); return np.sin(2 * np.pi * (f * t + f * .9 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t / .16) + fil(bruit(.6), 'band', (150, 900)) * np.exp(-t / .03) * .5
def cloche(f, d=1.4, b=1.): t = T(d); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / (d * .28 / (k ** .6))) for k, a in ((1, 1), (2.0, .45 * b), (3.01, .3 * b), (4.2, .16 * b), (5.4, .1 * b))) * env(len(t), .002, .1) * .35
def metal(f, d=1.2): t = T(d); return sum(a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t / (d * .3 / k ** .5)) for k, a in ((1, 1), (1.47, .8), (2.09, .7), (2.56, .6), (3.39, .5), (4.71, .4), (6.2, .3))) * env(len(t), .001, .1) * .25 + fil(bruit(d), 'high', 3000) * np.exp(-t / .012) * .4
def pluck(f, d=.35, b=2600): t = T(d); w = sum(np.sin(2 * np.pi * f * k * t) / k * np.exp(-t * (6 + k * 1.7)) for k in range(1, 14) if f * k < b * 4); return w * env(len(t), .003, .05) * .45


def balai(d, f0, f1, mont=True, q=.5, forme=2):
    b = bruit(d); n = len(b); o = np.zeros(n); m = 24; L = n // m
    for k in range(m + 1):
        c = f0 * (f1 / f0) ** (k / m); h = sosfilt(butter(2, np.clip(np.array([c * (1 - q * .6), c * (1 + q)]) / (S / 2), 1e-4, .98), 'band', output='sos'), b)
        w = np.clip(1 - np.abs(np.arange(n) - k * L) / L, 0, 1); o += h * w
    u = np.linspace(0, 1, n); return o * (u ** forme if mont else (1 - u) ** forme) * 1.2


def passe(d, f0, f1): u = np.linspace(0, 1, int(d * S)); x = balai(d, f0, f1, True, .5, 0); return x[:len(u)] * np.sin(np.pi * u[:len(x)]) ** 1.5      # quelque chose passe devant nous
def boum(d=2.2, f=52): t = T(d); return np.sin(2 * np.pi * (f * .62 * t + f * .5 * .12 * (1 - np.exp(-t / .12)))) * np.exp(-t / (d * .24)) + fil(bruit(d), 'low', 420) * np.exp(-t / .16) * .8 + fil(bruit(d), 'high', 2500) * np.exp(-t / .05) * .25


def grondement(d, lo=30, hi=500, courbe=None):
    x = fil(bruit(d), 'band', (lo, hi)); m = np.interp(np.arange(len(x)) / S, np.linspace(0, d, int(d * 7) + 2), rng.uniform(.6, 1.2, int(d * 7) + 2))
    x = x / np.std(x) * .3 * m
    if courbe is not None: x *= np.interp(np.arange(len(x)) / S, *zip(*courbe))
    return x


def eclats(d, n, f=(2200, 7000)):
    o = np.zeros((int((d + .6) * S), 2))
    for _ in range(n):
        x = cloche(np.exp(rng.uniform(np.log(f[0]), np.log(f[1]))), .5, .5); i = int(rng.random() ** 1.6 * d * S); p = rng.uniform(-.8, .8)
        o[i:i + len(x)] += np.stack([x * (1 - p), x * (1 + p)], 1) * rng.uniform(.1, .35)
    return o


def cailloux(d, n, g0=.2, grave=300):
    o = np.zeros((int((d + .3) * S), 2))
    for _ in range(n):
        l = rng.uniform(.02, .14); x = fil(bruit(l), 'band', (rng.uniform(80, grave), rng.uniform(max(600, grave * 1.3), 3000))) * np.exp(-T(l) / (l * .25)); i = int(rng.random() * d * S); p = rng.uniform(-.8, .8)
        o[i:i + len(x)] += np.stack([x * (1 - p), x * (1 + p)], 1) * rng.uniform(.2, 1) * g0
    return o


def bulles(d, n):
    o = np.zeros((int((d + .2) * S), 2))
    for _ in range(n):
        f = rng.uniform(400, 1200); t = T(.09); x = np.sin(2 * np.pi * f * (t + 3.5 * t ** 2)) * np.sin(np.pi * t / .09); i = int(rng.random() * d * S); p = rng.uniform(-.7, .7)
        o[i:i + len(x)] += np.stack([x * (1 - p), x * (1 + p)], 1) * rng.uniform(.3, 1)
    return o


ACC = {'Am': (57, 60, 64, 69), 'F': (53, 57, 60, 65), 'C': (55, 60, 64, 67), 'G': (55, 59, 62, 67), 'E': (52, 56, 59, 64), 'Dm': (57, 62, 65, 69), 'Em': (52, 55, 59, 64), 'A': (57, 61, 64, 69), 'A#': (58, 62, 65, 70), 'D': (57, 62, 66, 69)}
FOND = {'Am': 33, 'F': 29, 'C': 36, 'G': 31, 'E': 28, 'Dm': 38, 'Em': 28, 'A': 33, 'A#': 34, 'D': 38}


class Son:
    def __init__(s, D, coupe=None, trou=0.):
        """coupe, trou : à `coupe` s, on insère `trou` s (l'appli) ; tout ce qui commence après est décalé d'autant."""
        s.coupe, s.trou = coupe, trou; D += trou
        s.D, s.N = D, int(D * S)
        s.mus, s.bas, s.fx, s.bat = (np.zeros((s.N + 5 * S, 2)) for _ in range(4)); s.pompes = []

    def pose(s, bus, x, t, g=1., pan=0.):
        if s.coupe is not None and t >= s.coupe - 1e-6: t += s.trou
        bus = getattr(s, bus)
        if t < 0: x = x[int(-t * S):]; t = 0
        i = int(t * S); n = min(len(x), len(bus) - i)
        if n > 0: x = x[:n]; bus[i:i + n] += (x if x.ndim == 2 else np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.414) * g

    def nappe(s, a, t, d, br=1200, g=.10, att=.10, rel=.25):
        for m in ACC[a]: x = scie(hz(m), d, br, (0, -9, 9, -17, 16)); s.pose('mus', x * env(len(x), att, rel)[:, None], t, g)

    def accord(s, a, t, d, br=4200, g=.068):
        for m in list(ACC[a]) + [ACC[a][0] + 12]: x = scie(hz(m), d, br, (0, -12, 12, -22, 21, 7, -6)); s.pose('mus', x * env(len(x), .008, .06)[:, None], t, g)

    def basse(s, a, t, d, g=.34, br=500): x = scie(hz(FOND[a]), d, br).mean(1) * 1.4 + np.sin(2 * np.pi * hz(FOND[a]) * T(d)) * .9; s.pose('bas', x * env(len(x), .006, .05), t, g)

    def coup(s, t, g=.6, pompe=True):
        s.pose('bat', kick(), t, g)
        if pompe: s.pompes.append(t)

    def coeur(s, t, g=.5): s.pose('fx', kick(), t, g); s.pose('fx', kick(), t + .17, g * .7)

    def impact(s, t, g=1., f=56, ecl=60):
        s.pose('fx', boum(3.0, f), t, 1.1 * g); s.pose('fx', fil(bruit(1.8), 'high', 4500) * np.exp(-T(1.8) / .45), t, .28 * g)
        if ecl: s.pose('fx', eclats(1.4, ecl), t, .6 * g)

    def tape(s, t0, n=8, pas=.07):
        for k in range(n): s.pose('fx', fil(bruit(.03), 'band', (1500, 6500)) * np.exp(-T(.03) / .005), t0 + k * pas, .55, rng.uniform(-.2, .2))

    def appli(s, t):                                          # la recherche Google Play : mêmes temps que l'habillage
        s.tape(t + .38); s.pose('fx', cloche(1568, .7), t + 1.0, .22); s.pose('fx', cloche(2093, .9), t + 1.08, .20); s.pose('fx', fil(bruit(.04), 'band', (900, 4000)) * np.exp(-T(.04) / .008), t + 1.62, .8)

    def pause_appli(s, suite, dec=.02):
        """L'animation Google Play dans le temps inséré à `coupe`, sur un fond musical doux."""
        c, s.coupe = s.coupe, None
        s.pose('fx', passe(.45, 500, 2600), c + dec - .12, .30); s.appli(c + dec); s.fond(c + dec, c + s.trou, suite, 'marche', .5)
        s.pose('fx', balai(.35, 300, 2600), c + s.trou - .33, .25); s.coupe = c

    def piste(s, chemin, trous=()):                           # une vraie musique enregistrée à la place des instruments calculés
        x, sx = sf.read(chemin); assert sx == S
        x = x[:s.N + int(1.9 * S)]; b = x[s.N:].copy(); x = x[:s.N].copy(); x[:len(b)] += b * np.linspace(1, 0, len(b))[:, None]
        g = np.ones(s.N)
        for a, z in trous: i, j, f = int(a * S), int(z * S), int(.12 * S); g[i - f:i] = np.linspace(1, 0, f); g[i:j] = 0
        s.enreg = x * g[:, None]

    def fond(s, t0, t1, suite, style='marche', temps=.5, g=1.):
        """Fond musical discret de t0 à t1 : un accord de `suite` toutes les 4 pulsations. doux = nappe et notes rares ; marche = basse, notes et charleston ; tendu = nappe basse et pouls."""
        n = max(1, round((t1 - t0) / temps)); temps = (t1 - t0) / n; L = suite.split()
        for k in range(n):
            t = t0 + k * temps; a = L[(k // 4) % len(L)]; acc = ACC[a]
            if k % 4 == 0:
                d = min(4, n - k) * temps
                s.nappe(a, t, d * 1.02, 900 if style == 'tendu' else 1300, .055 * g)
                if style != 'marche': s.basse(a, t, d * .9, .20 * g, 260)
            if style == 'marche':
                if k % 2 == 0: s.basse(a, t, temps * .8, .24 * g, 420); s.pose('bat', kick(), t, .26 * g)
                s.pose('bat', charl(), t + temps / 2, .22 * g)
                for i in range(2): s.pose('mus', pluck(hz(acc[(0, 2, 1, 3, 2, 1, 3, 2)[(2 * k + i) % 8]] + 12), .38, 2200), t + i * temps / 2, .19 * g, (-.45, .45)[i])
            elif style == 'doux':
                s.pose('mus', pluck(hz(acc[(0, 2, 3, 1)[k % 4]] + 12), .6, 1700), t, .17 * g, (-.4, .4)[k % 2])
            else:
                s.pose('bat', kick(), t, .20 * g)
                if k % 2: s.pose('mus', pluck(hz(acc[0]), .3, 900), t + temps / 2, .15 * g)

    def finir(s, film, W, musique=.40, effets=.44, sortie=None):
        if os.environ.get('SM'): musique, sortie = None, sortie or f"{W}/son_{film}{'-en' if os.environ.get('LG') == 'en' else ''}_sm.wav"      # SM=1 : version sans musique
        if os.environ.get('LG') == 'en': film += '-en'; sortie = sortie if os.environ.get('SM') else None                       # LG=en : voix anglaise, mêmes sons
        N = s.N
        ri = np.stack([rng.standard_normal(int(1.9 * S)), rng.standard_normal(int(1.9 * S))], 1) * np.exp(-T(1.9) / .42)[:, None]; ri = fil(ri, 'band', (250, 6500)); ri /= np.sqrt((ri ** 2).sum(0))
        rv = lambda x: np.stack([fftconvolve(x[:, c], ri[:, c])[:len(x)] for c in (0, 1)], 1)
        p = np.ones(len(s.mus))
        for t in s.pompes: k = int(t * S); n = min(int(.30 * S), len(p) - k); p[k:k + n] = np.minimum(p[k:k + n], .38 + .62 * np.linspace(0, 1, n) ** .7)
        music = ((s.mus + .30 * rv(s.mus)) * p[:, None] + s.bas * p[:, None] + s.bat + .08 * rv(s.bat)); eff = s.fx + .33 * rv(s.fx)
        for z in (music, eff): z[:int(1.2 * S)] += z[N:N + int(1.2 * S)] * np.linspace(1, 0, int(1.2 * S))[:, None] * .8     # la fin résonne au début : boucle
        music, eff = music[:N], eff[:N]
        v, sv = sf.read(f"{W}/voix/{film}.place.wav"); v = np.interp(np.arange(N) / S, np.arange(len(v)) / sv, v)
        v = fil(v, 'high', 85); v = v + .25 * fil(v, 'high', 3500); c = np.maximum(fil(np.abs(v), 'low', 25, 1), 1e-4); v = v * np.minimum(1, (.11 / c) ** .45); v *= .215 / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2))
        pr = np.clip(fil((np.abs(v) > .02).astype(float), 'low', 3.2, 1) * 1.5, 0, 1); duck = 1 - .58 * pr
        if musique is None: musique = 0; s.__dict__.pop('enreg', None)          # sans aucune musique : voix et bruitages
        mu, ef = music * max(musique, 0) * duck[:, None], eff * effets * (1 - .45 * pr)[:, None]
        # la voix d'abord : la bande de la parole (300-4500 Hz) des autres sons descend juste assez pour rester 8 dB dessous
        if hasattr(s, 'enreg'):                               # niveau constant, `musique` dB par rapport à la voix, à peine baissé quand elle parle
            q0 = pr > .6; dehors = s.enreg / (1 if getattr(s, 'montage', 0) else np.sqrt(np.mean(s.enreg ** 2) + 1e-12)) * np.sqrt(np.mean(v[q0] ** 2)) * 10 ** (musique / 20); mu = dehors * (1 - .25 * pr)[:, None]
        fond = mu + ef; medium = np.stack([fil(fond[:, c], 'band', (300, 4500), 2) for c in (0, 1)], 1)
        niv = lambda x, f: np.sqrt(np.maximum(fil(x ** 2, 'low', f, 1), 1e-9))
        lv, lm = niv(fil(v, 'band', (300, 4500), 2), 3.0), niv(medium.mean(1), 8.0)
        g = np.clip(lv / (lm * 2.5), .22, 1); g = np.where(pr > .12, g, 1); g = np.clip(fil(g, 'low', 9, 1), .2, 1)
        fond = fond - medium * (1 - g)[:, None]
        mix = np.tanh((fond + v[:, None]) * 1.05) / np.tanh(1.05) * .93
        f = int(.006 * S); mix[:f] *= np.linspace(0, 1, f)[:, None]; mix[-f:] *= np.linspace(1, 0, f)[:, None]
        sf.write(sortie or f"{W}/son_{film}.wav", mix, S)
        r = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); q = pr > .6
        m2 = medium * g[:, None]; print('bande de la parole : reste %.1f, voix %.1f' % (r(m2[q]), r(fil(v, 'band', (300, 4500), 2)[q])))
        print('pendant la voix : musique %.1f, effets %.1f, voix %.1f' % (r(mu[q]), r(ef[q]), r(v[q])))
