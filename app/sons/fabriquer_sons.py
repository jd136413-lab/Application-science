"""Fabrique les sons de l'ouverture des pochettes (23/12/2026, demande de Maxime).

Tout est calculé ici, note par note : aucun son pris ailleurs, donc gratuit et sans droits à payer.
    pip install numpy ; python3 app/sons/fabriquer_sons.py      (demande ffmpeg ; écrit app/assets/sons/*.mp3)
    python3 app/sons/fabriquer_sons.py revele_9 montee_9        (seulement ceux-là)

Toutes les notes sont dans la même gamme (ré majeur) : des cartes retournées coup sur coup sonnent ensemble.
Durées à garder d'accord avec l'animation : montee.dart (_durees, _phaseCoeur) et ouverture_paquet.dart.
Android garde chaque son en mémoire (SoundPool) : jamais plus de 5,5 s.
"""

import subprocess
import sys
import zlib
from pathlib import Path

import numpy as np

SR = 44100
SORTIE = Path(__file__).resolve().parent.parent / "assets" / "sons"
MONTEES = {3: 0.30, 4: 0.45, 5: 0.90, 6: 1.25, 7: 1.70, 8: 2.40, 9: 3.10, 10: 4.00}  # montee.dart
rng = np.random.default_rng(1)


# ------------------------------------------------------------------ outils

def note(n):
    """Numéro MIDI en fréquence : 62 = ré du milieu."""
    return 440.0 * 2 ** ((n - 69) / 12)


def temps(d):
    return np.arange(int(d * SR)) / SR


def vide(d):
    return np.zeros((int(d * SR), 2))


def poser(piste, son, t=0.0, gain=1.0, pan=0.0):
    """Ajoute [son] à [piste] à l'instant [t]. pan : -1 à gauche, 1 à droite."""
    if son.ndim == 1:
        a = (pan + 1) * np.pi / 4
        son = np.stack([son * np.cos(a), son * np.sin(a)], 1) * 1.2
    i = int(t * SR)
    n = min(len(son), len(piste) - i)
    if n > 0:
        piste[i:i + n] += son[:n] * gain


def bruit_filtre(d, centre, largeur=0.6):
    """Souffle dont la hauteur suit [centre](u), u de 0 à 1 ; [largeur] en octaves."""
    n = int(d * SR)
    t, pas = 2048, 512
    x = rng.standard_normal(n + 2 * t)
    y = np.zeros_like(x)
    f = np.maximum(np.fft.rfftfreq(t, 1 / SR), 20)
    w = np.hanning(t)
    for i in range(0, len(x) - t, pas):
        c = centre(min(1.0, max(0.0, (i - t / 2) / max(1, n))))
        g = np.exp(-0.5 * (np.log2(f / c) / largeur) ** 2)
        y[i:i + t] += np.fft.irfft(np.fft.rfft(x[i:i + t] * w) * g) * w
    y = y[t:t + n]
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * 0.25


def filtre(x, bas=None, haut=None):
    """Garde les fréquences entre [bas] et [haut]."""
    n = len(x)
    f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1)
    g = np.ones_like(f)
    if bas:
        g *= 1 / (1 + (bas / f) ** 4)
    if haut:
        g *= 1 / (1 + (f / haut) ** 4)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * (g[:, None] if x.ndim == 2 else g), n, axis=0)


def salle(x, duree=1.2, part=0.25, aigu=6000):
    """Réverbération : l'espace autour du son."""
    n = int(duree * SR)
    r = rng.standard_normal((n, 2)) * np.exp(-6.0 * np.arange(n) / n)[:, None]
    r = filtre(r, 220, aigu)
    r /= np.sqrt((r ** 2).sum(0))
    t = len(x) + n
    m = np.fft.irfft(np.fft.rfft(x, t, axis=0) * np.fft.rfft(r, t, axis=0), t, axis=0)[:len(x)]
    return x * (1 - part * 0.4) + m * part


def attaque(n, a=0.004):
    return np.minimum(1, np.arange(n) / (a * SR))


def cloche(f, d=1.4, brillance=1.0):
    """Une clochette de verre."""
    t = temps(d)
    y = np.zeros_like(t)
    for rapport, force, chute in [(1, 1, 3.2), (2.003, .45, 5), (3.01, .22 * brillance, 8), (4.17, .14 * brillance, 11), (6.8, .06 * brillance, 17)]:
        if f * rapport < 15000:
            y += force * np.sin(2 * np.pi * f * rapport * t) * np.exp(-chute * t * (f / 700) ** .35)
    return y * attaque(len(t), .002) * np.minimum(1, (d - t) / .05)


def bois(f, d=.35):
    """Une lame de bois, douce."""
    t = temps(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-13 * t) + .28 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-38 * t)) * attaque(len(t), .002)


def choeur(notes, d, montee=.35, chute=.5, clarte=1.0):
    """Des voix qui tiennent un accord sur « ah »."""
    t = temps(d)
    out = np.zeros((len(t), 2))
    for n in notes:
        for k in range(4):
            f = note(n) * 2 ** (rng.uniform(-7, 7) / 1200)
            ph = 2 * np.pi * f * t + rng.uniform(.03, .07) * f / 40 * np.sin(2 * np.pi * rng.uniform(4.6, 5.8) * t + rng.uniform(0, 6))
            y = np.zeros_like(t)
            for h in range(1, 26):
                fh = f * h
                if fh > 7500:
                    break
                formants = np.exp(-((fh - 760) / 260) ** 2) + .62 * np.exp(-((fh - 1180) / 240) ** 2) + .22 * clarte * np.exp(-((fh - 2850) / 480) ** 2) + .10 * clarte * np.exp(-((fh - 3900) / 700) ** 2)
                y += (formants + .10 / h) * np.sin(h * ph + rng.uniform(0, 6))
            a = (rng.uniform(-.8, .8) + 1) * np.pi / 4
            out += np.stack([y * np.cos(a), y * np.sin(a)], 1)
    env = np.minimum(1, t / montee) ** 1.4 * np.minimum(1, (d - t) / chute)
    return out * env[:, None] / (len(notes) ** .7 * 2.2)


def cuivre(n, d, force=1.0):
    """Un cor : le son s'éclaire à l'attaque puis se pose."""
    t = temps(d)
    y = np.zeros_like(t)
    eclat = (.45 + .55 * np.exp(-3.2 * t)) * np.minimum(1, t / .05)
    for det in (-4, 3):
        f = note(n) * 2 ** (det / 1200)
        for h in range(1, 18):
            if f * h > 9000:
                break
            y += np.sin(2 * np.pi * f * h * t + h * .3) / h * np.minimum(1, (eclat * 1.15) ** (h * .32))
    return y * np.minimum(1, t / .025) * np.minimum(1, (d - t) / .18) * np.exp(-.55 * t) * .34 * force


def choc(force=1.0, d=1.1):
    """Le coup sourd de l'impact, audible même sur un petit haut-parleur."""
    t = temps(d)
    f = 42 + 120 * np.exp(-26 * t)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-4.6 * t)
    y = np.tanh(y * (1.8 + 2.2 * force)) * .8  # des harmoniques : on entend le grave sans vraies basses
    clac = bruit_filtre(d, lambda u: 1500 * np.exp(-5 * u) + 130, 1.0) * np.exp(-15 * t) * 1.5
    return (y + clac) * attaque(len(t), .001)


def coeur(d=.36):
    t = temps(d)

    def bat(t0, g):
        u = np.maximum(0, t - t0)
        return g * np.tanh(3.2 * np.sin(2 * np.pi * (58 * u + 34 / 30 * (1 - np.exp(-30 * u)))) * np.exp(-17 * u)) * (t >= t0)
    return bat(0, .8) + bat(.15, .5)


def etincelles(piste, debut, fin, nombre, gain=.12, bas=86, haut=110, decroit=True):
    """Une pluie de petites clochettes dans la gamme."""
    gamme = [n for n in range(bas, haut) if (n - 62) % 12 in (0, 2, 4, 7, 9)]
    for _ in range(nombre):
        u = rng.random() ** (1.7 if decroit else 1)
        poser(piste, cloche(note(int(rng.choice(gamme))), rng.uniform(.25, .7), .5), debut + u * (fin - debut), gain * rng.uniform(.35, 1) * (1 - .6 * u if decroit else 1), rng.uniform(-.9, .9))


def froisser(d, densite, aigu=5200):
    """Du film métallisé qu'on froisse : des centaines de petits craquements."""
    n = int(d * SR)
    y = np.zeros((n, 2))
    for _ in range(int(densite * d)):
        i = rng.integers(0, max(1, n - 700))
        lg = int(rng.integers(40, 500))
        g = rng.exponential(.5)
        c = rng.standard_normal(lg) * np.exp(-5 * np.arange(lg) / lg) * min(g, 2.2)
        a = rng.uniform(.2, np.pi / 2 - .2)
        y[i:i + lg, 0] += c * np.cos(a)
        y[i:i + lg, 1] += c * np.sin(a)
    return filtre(y, 1500, aigu * 1.8) * .5


def enveloppe(x, points):
    """points : [(instant, volume), …]"""
    t = np.arange(len(x)) / SR
    e = np.interp(t, [p[0] for p in points], [p[1] for p in points])
    return x * (e[:, None] if x.ndim == 2 else e)


# ------------------------------------------------------------------ les sons

def arrivee():
    """La pochette entre en tournant."""
    p = vide(1.5)
    poser(p, enveloppe(bruit_filtre(1.1, lambda u: 350 + 1500 * np.sin(np.pi * min(1, u * 1.1)) ** 2, .7), [(0, 0), (.5, .9), (1.1, 0)]), 0, .8)
    poser(p, enveloppe(froisser(.8, 260), [(0, 0), (.25, .5), (.8, 0)]), .45, .5)
    for k, n in enumerate((74, 78, 81)):
        poser(p, cloche(note(n), .8, .5), .72 + .07 * k, .16, -.3 + .3 * k)
    return salle(p, .9, .3), -25


def cran(k):
    """Un petit bout de la déchirure : joué sous le doigt, une vingtaine de fois."""
    p = vide(.16)
    poser(p, enveloppe(froisser(.14, 1500 + 200 * k, 5600 + 500 * k), [(0, 1), (.05, .7), (.14, 0)]), 0, 1)
    poser(p, enveloppe(bruit_filtre(.12, lambda u: 2300 + 350 * k + 1500 * u, .5), [(0, .9), (.12, 0)]), 0, .8)
    return p, -35


def ouvre():
    """La languette cède : un claquement, l'air qui s'échappe, un scintillement."""
    p = vide(1.9)
    poser(p, choc(.35, .5), 0, .5)
    poser(p, enveloppe(froisser(.5, 1300), [(0, 1), (.5, 0)]), 0, .9)
    poser(p, enveloppe(bruit_filtre(1.0, lambda u: 900 + 3600 * u, .9), [(0, 1), (.12, .8), (1.0, 0)]), 0, .9)
    for k, n in enumerate((74, 78, 81, 86, 90)):
        poser(p, cloche(note(n), 1.1, .8), .06 + .045 * k, .26, -.6 + .3 * k)
    etincelles(p, .15, 1.2, 16, .12)
    return salle(p, 1.1, .32), -23


def sortie():
    """Les cinq cartes glissent hors de la pochette, puis viennent vers nous (début : 0,22 s ; fin : 1,85 s)."""
    p = vide(2.0)
    for k in range(5):
        poser(p, enveloppe(bruit_filtre(.34, lambda u: 2400 + 1700 * u, .55), [(0, 0), (.08, 1), (.34, 0)]), .22 + .15 * k, .55, -.4 + .2 * k)
    poser(p, enveloppe(bruit_filtre(.9, lambda u: 500 + 1300 * np.sin(np.pi * u), .7), [(0, 0), (.45, 1), (.9, 0)]), 1.0, .7)
    poser(p, bois(note(62), .3), 1.80, .35)
    return salle(p, .5, .18), -27


def gerbe():
    """Un gros lot : les cartes jaillissent (0,1 à 2,2 s) et se rangent en mosaïque."""
    p = vide(2.6)
    for k in range(46):
        u = k / 46
        poser(p, enveloppe(bruit_filtre(.16, lambda v: 2600 + 1600 * v, .5), [(0, 0), (.03, 1), (.16, 0)]), .1 + 1.95 * u, .42 * rng.uniform(.5, 1), rng.uniform(-.9, .9))
        if k % 3 == 0:
            poser(p, bois(note(int(rng.choice([74, 76, 78, 81, 83, 86]))), .2), 1.0 + 1.25 * u, .12, rng.uniform(-.8, .8))
    poser(p, enveloppe(bruit_filtre(2.0, lambda u: 400 + 1800 * u, .8), [(0, 0), (.7, .8), (2.0, 0)]), .05, .5)
    return salle(p, .6, .2), -28


def retourne():
    """Une carte qu'on retourne."""
    p = vide(.36)
    poser(p, enveloppe(bruit_filtre(.24, lambda u: 1100 + 2600 * u, .6), [(0, 0), (.12, 1), (.24, 0)]), 0, .9)
    poser(p, enveloppe(froisser(.03, 2200), [(0, 1), (.03, 0)]), .2, .9)
    poser(p, bois(note(69), .12), .2, .25)
    return p, -28


def tournoie():
    """Une carte rare fait trois demi-tours très vite."""
    p = vide(.75)
    for k in range(3):
        poser(p, enveloppe(bruit_filtre(.3, lambda u, k=k: (700 + 350 * k) + 2200 * np.sin(np.pi * u), .55), [(0, 0), (.12, 1), (.3, 0)]), .13 * k, .8 + .1 * k, (-.5, .5, 0)[k])
    return salle(p, .4, .15), -28


def glisse():
    """La carte va se ranger en bas."""
    p = vide(.34)
    poser(p, enveloppe(bruit_filtre(.28, lambda u: 2600 - 1500 * u, .55), [(0, 0), (.07, 1), (.28, 0)]), 0, 1)
    return p, -31


def poussiere():
    """Un double devient de la poussière."""
    p = vide(1.0)
    for k, n in enumerate((93, 90, 88, 86, 83, 81)):
        poser(p, cloche(note(n), .5, .3), .05 * k, .3 - .03 * k, -.5 + .2 * k)
    poser(p, enveloppe(bruit_filtre(.7, lambda u: 7000 - 3500 * u, .4), [(0, 0), (.1, .5), (.7, 0)]), 0, .3)
    return salle(p, .7, .3), -31


def montee(r):
    """La tension avant une belle carte. Finit pile quand la carte part."""
    d = MONTEES[r]
    p = vide(d + .35)
    # le souffle qui grimpe, puis se retient au tout dernier moment
    poser(p, enveloppe(bruit_filtre(d, lambda u: 260 * (2 + .9 * (r - 3)) ** (u ** 1.3 * 1.55), .55), [(0, 0), (d * .35, .22), (d * .93, 1), (d, .1)]), 0, .35 + .05 * r)
    # le tremblement de la carte
    t = temps(d)
    u = t / d
    poser(p, froisser(d, 500) * ((.5 + .5 * np.sin(2 * np.pi * 21 * t)) * u ** 2.2)[:, None], 0, .35)
    if r >= 5:
        # une note qui glisse d'une octave et demie
        f = note(50) * 2 ** (1.5 * u ** 1.6)
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = sum(np.sin(h * ph * (1 + .0015 * ((h % 3) - 1))) / h ** 1.1 for h in range(1, 9))
        y *= (.72 + .28 * np.sin(2 * np.pi * np.cumsum(5 + 15 * u) / SR)) * u ** 1.5 * np.minimum(1, (d - t) / .05)
        poser(p, filtre(y, 140, 3600), 0, .10 + .012 * r)
    if r >= 6:
        # les battements de cœur, aux instants où la carte bat (montee.dart : (r - 3) · p^1,5)
        for k in range(r - 3):
            poser(p, coeur(), d * (k / (r - 3)) ** (2 / 3), .50 + .32 * k / (r - 3))
    if r >= 7:
        # l'énergie qui se rassemble : des clochettes de plus en plus serrées et de plus en plus hautes
        gamme = [74, 76, 78, 81, 83, 86, 88, 90, 93, 95, 98, 100, 102, 105]
        nb = {7: 12, 8: 18, 9: 26, 10: 44}[r]
        for k in range(nb):
            v = (k / nb) ** .62
            poser(p, cloche(note(gamme[int(v * (len(gamme) - 1))]), .4, .6), v * d * .97, .05 + .13 * v, rng.uniform(-.8, .8))
    if r >= 8:
        # la carte se fissure
        for v in np.linspace(.35, .97, 5 + 2 * (r - 8)):
            poser(p, enveloppe(froisser(.12, 1800, 4200), [(0, 1), (.12, 0)]), v * d, .5 + .5 * v, rng.uniform(-.6, .6))
    if r >= 9:
        accord = (50, 57, 62, 64, 69) if r == 9 else (46, 53, 58, 62, 65, 70)
        poser(p, enveloppe(choeur(accord, d, d * .8, .06), [(0, 0), (d, 1)]), 0, .55)
    p[int(d * SR):] *= np.linspace(1, 0, len(p) - int(d * SR))[:, None] ** 2
    return salle(p, .6 + .1 * r, .2), {3: -29, 4: -28, 5: -27, 6: -26, 7: -25, 8: -24, 9: -23, 10: -22}[r]


def revele(r):
    """La carte montre sa face. Plus elle est rare, plus c'est grand."""
    duree = [.8, .95, 1.15, 1.5, 1.9, 2.4, 2.8, 3.3, 3.9, 4.8, 5.4][r]
    p = vide(duree)
    if r <= 2:
        for k, n in enumerate([(74,), (74, 81), (74, 78, 81)][r]):
            poser(p, bois(note(n), .5), .075 * k, .8, -.2 + .2 * k)
            poser(p, cloche(note(n + 12), .6, .3), .075 * k, .12 + .05 * r, .2)
        return salle(p, .5, .2), [-26, -25.5, -25][r]
    arpege = [74, 78, 81, 86, 90, 93, 98, 102][: 1 + r if r < 7 else 8]
    pas = .065 if r < 7 else .055
    if r >= 5:
        poser(p, choc((r - 4) / 6, .7 + .1 * r), 0, .38 + .07 * (r - 5))
    for k, n in enumerate(arpege):
        poser(p, cloche(note(n), 1.0 + .12 * r, .9), pas * k, .34 + .01 * r, -.7 + 1.4 * k / len(arpege))
        if r >= 4:
            poser(p, cloche(note(n - 12), 1.2, .3), pas * k, .16, .5 - k / len(arpege))
    if r >= 4:
        etincelles(p, .15, duree * .8, [0, 0, 0, 0, 10, 20, 30, 44, 60, 95, 130][r], .10 + .006 * r)
    if r >= 5:
        # un éclat de cymbale
        poser(p, enveloppe(bruit_filtre(duree * .7, lambda u: 8500 - 3500 * u, .8), [(0, 1), (.15, .45), (duree * .7, 0)]), 0, .16 + .035 * (r - 5))
    if r in (6, 7):
        poser(p, choeur((62, 66, 69, 74)[: r - 3], duree * .9, .12, duree * .55, .8), 0, .30 + .10 * (r - 6))
        if r == 7:
            for k, n in enumerate((62, 69)):
                poser(p, cuivre(n, 1.5), .02 + .12 * k, .32, -.3 + .6 * k)
    if r == 8:
        # Mythique : un accord de nuit (si mineur) qui s'ouvre en ré majeur
        poser(p, choeur((47, 54, 59, 62, 66), 1.35, .06, .4), 0, .62)
        poser(p, choeur((50, 57, 62, 66, 69, 74), duree - 1.0, .3, 1.5), .95, .62)
        for k, n in enumerate((59, 66, 71)):
            poser(p, cuivre(n, 1.1), .02 * k, .30, -.4 + .4 * k)
        for k, n in enumerate((62, 69, 74)):
            poser(p, cuivre(n, 1.9), 1.0 + .02 * k, .34, .4 - .4 * k)
        poser(p, choc(.4, .8), 1.0, .3)
    if r == 9:
        # Légendaire : une petite fanfare d'or, puis l'accord tenu sous la pluie
        for t0, notes, d in [(0, (50, 57, 62), .42), (.36, (57, 62, 66), .24), (.54, (57, 64, 69), .24), (.72, (62, 66, 69, 74), 3.2)]:
            for k, n in enumerate(notes):
                poser(p, cuivre(n, d + .12), t0, .40, -.5 + k / max(1, len(notes) - 1))
        poser(p, choeur((50, 57, 62, 66, 69, 74), 3.9, .15, 2.2, 1.2), .70, .75)
        poser(p, choc(.8, 1.2), .72, .55)
        etincelles(p, .7, 3.6, 60, .15, decroit=False)
    if r == 10:
        # Supernova : si bémol, do, ré majeur ; tout l'orchestre, puis la pluie arc-en-ciel
        for t0, ch, cu, d in [(0, (46, 53, 58, 62, 65), (46, 53, 58), .85), (.78, (48, 55, 60, 64, 67), (48, 55, 60, 64), .85), (1.56, (50, 57, 62, 66, 69, 74, 78), (50, 57, 62, 66, 69), 3.7)]:
            poser(p, choeur(ch, d + .1, .05, min(d * .3, 2.4) if d < 1 else 2.4, 1.3), t0, .85)
            for k, n in enumerate(cu):
                poser(p, cuivre(n, min(d, 2.6) + .1), t0, .36, -.6 + 1.2 * k / (len(cu) - 1))
            poser(p, choc(1, 1.3), t0, .50 + .12 * (t0 > 1))
        for k in range(26):
            poser(p, cloche(note([62, 66, 69, 74, 78, 81, 86, 90, 93, 98, 102, 105, 110][k // 2] if k % 2 else [74, 78, 81, 86, 90, 93, 98, 102, 105, 110, 110, 105, 102][k // 2]), .8, .9), 1.56 + .05 * k, .20, .8 * np.sin(k * .7))
        etincelles(p, 1.6, 4.8, 110, .16, decroit=False)
    return salle(p, 1.0 + .16 * r, .24 + .012 * r), [0, 0, 0, -25.5, -24.5, -23.5, -22.5, -21.7, -21, -20.2, -19.3][r]


SONS = {
    "arrivee": arrivee, "ouvre": ouvre, "sortie": sortie, "gerbe": gerbe, "retourne": retourne, "tournoie": tournoie, "glisse": glisse, "poussiere": poussiere,
    **{f"cran_{k}": (lambda k=k: cran(k)) for k in range(3)},
    **{f"montee_{r}": (lambda r=r: montee(r)) for r in MONTEES},
    **{f"revele_{r}": (lambda r=r: revele(r)) for r in range(11)},
}


def ecrire(nom):
    global rng
    rng = np.random.default_rng(zlib.crc32(nom.encode()))  # chaque son est toujours refait à l'identique
    p, force = SONS[nom]()
    p = filtre(p, 45, 15000)
    # même force pour tous les sons du même genre, mesurée sur leur partie la plus forte ; les pointes sont arrondies
    e = np.sqrt(np.convolve((p ** 2).mean(1), np.ones(4410) / 4410, "same").max())
    p = p / e * 10 ** ((force + 6) / 20)
    p = np.where(np.abs(p) > .6, np.sign(p) * (.6 + .35 * np.tanh((np.abs(p) - .6) / .35)), p)
    fin = min(len(p), int(.03 * SR))
    p[-fin:] *= np.linspace(1, 0, fin)[:, None]
    SORTIE.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", "112k", str(SORTIE / f"{nom}.mp3")],
                   input=p.astype("<f4").tobytes(), check=True)
    print(f"{nom:12} {len(p) / SR:4.2f} s")


if __name__ == "__main__":
    for n in sys.argv[1:] or SONS:
        ecrire(n)
