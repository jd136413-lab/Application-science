"""Fabrique les sons de l'ouverture des pochettes (23/12/2026, choix de Maxime : la proposition 2, en plus simple).

À l'ouverture de la pochette : seulement la déchirure, aucune musique. Ensuite, une harpe, rejointe par des violons, puis par
des cors et un chœur doux pour les cartes les plus rares. Tout est gratuit et libre de droits : voir bruitages/LICENCE.md.

    apt-get install ffmpeg fluidsynth fluid-soundfont-gm ; pip install numpy
    python3 app/sons/fabriquer_sons.py                      (écrit app/assets/sons/*.mp3)
    python3 app/sons/fabriquer_sons.py revele_9 montee_9    (seulement ceux-là)

Toutes les notes sont en ré majeur : des cartes retournées coup sur coup sonnent ensemble.
Durées à garder d'accord avec l'animation : montee.dart (_durees).
Android garde chaque son en mémoire (SoundPool) : jamais plus de 5,5 s.
"""

import struct
import subprocess
import sys
import tempfile
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SR = 44100
ICI = Path(__file__).resolve().parent
SORTIE = ICI.parent / "assets" / "sons"
BANQUE = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
MONTEES = {3: 0.30, 4: 0.45, 5: 0.90, 6: 1.25, 7: 1.70, 8: 2.40, 9: 3.10, 10: 4.00}  # montee.dart
CRANS = 6  # morceaux de déchirure (sons.dart)
HARPE, TIMBALE, VIOLONS, CHOEUR, COR = 46, 47, 48, 52, 60  # numéros « General MIDI »
rng = np.random.default_rng(1)


# ------------------------------------------------------------------ outils

def vide(d):
    return np.zeros((int(d * SR), 2))


def lire(fichier):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(fichier), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, "<f4").reshape(-1, 2).astype(float)


def bruitage(nom, vitesse=1.0):
    x = lire(ICI / "bruitages" / f"{nom}.wav")
    i = np.arange(0, len(x) - 1, vitesse)
    x = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    return x / np.abs(x).max()


def enveloppe(x, points):
    """points : [(instant, volume), …]"""
    t = np.arange(len(x)) / SR
    return x * np.interp(t, [p[0] for p in points], [p[1] for p in points])[:, None]


def poser(piste, x, t=0.0, gain=1.0, pan=0.0):
    x = x * np.array([min(1, 1 - pan), min(1, 1 + pan)])
    i = int(t * SR)
    n = min(len(x), len(piste) - i)
    if n > 0:
        piste[i:i + n] += x[:n] * gain


def filtre(x, bas=None, haut=None):
    """Garde les fréquences entre [bas] et [haut]."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1)
    g = np.ones_like(f)
    if bas:
        g /= 1 + (bas / f) ** 4
    if haut:
        g /= 1 + (f / haut) ** 4
    return np.fft.irfft(np.fft.rfft(x, axis=0) * g[:, None], len(x), axis=0)


def salle(x, duree, part):
    """Réverbération : l'espace autour du son."""
    n = int(duree * SR)
    r = rng.standard_normal((n, 2)) * np.exp(-6.5 * np.arange(n) / n)[:, None]
    r[:int(.012 * SR)] = 0
    r = filtre(r, 250, 5000)
    r /= np.sqrt((r ** 2).sum(0))
    t = len(x) + n
    return x + part * np.fft.irfft(np.fft.rfft(x, t, axis=0) * np.fft.rfft(r, t, axis=0), t, axis=0)[:len(x)]


def _variable(n):
    o = [n & 127]
    n >>= 7
    while n:
        o.insert(0, (n & 127) | 128)
        n >>= 7
    return bytes(o)


def instrument(numero, notes, duree):
    """Fait jouer un vrai instrument enregistré. notes : [(instant, hauteur, force, durée), …], 62 = ré du milieu."""
    ev = [(0, 0, bytes([0xC0, numero]))]
    for t, hauteur, force, d in notes:
        ms = int((t + .02) * 1000)
        ev += [(ms, 2, bytes([0x90, hauteur, int(np.clip(force, 1, 127))])), (ms + max(20, int(d * 1000)), 1, bytes([0x80, hauteur, 0]))]
    ev.sort(key=lambda e: e[:2])
    piste, avant = b"\0\xff\x51\x03" + struct.pack(">I", 1000000)[1:], 0
    for ms, _, m in ev:
        piste += _variable(ms - avant) + m
        avant = ms
    piste += _variable(max(0, int(duree * 1000) + 100 - avant)) + b"\xff\x2f\0"
    with tempfile.TemporaryDirectory() as dossier:
        mid, wav = Path(dossier, "a.mid"), Path(dossier, "a.wav")
        mid.write_bytes(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 1000) + b"MTrk" + struct.pack(">I", len(piste)) + piste)
        subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.5", "-r", str(SR), "-F", str(wav), BANQUE, str(mid)], check=True, capture_output=True)
        x = lire(wav)[int(.02 * SR):][:int(duree * SR)]
    return np.concatenate([x, np.zeros((int(duree * SR) - len(x), 2))])


# ------------------------------------------------------------------ la pochette : rien que la déchirure

def dechirure(d, vitesse=1.0):
    """Du film qu'on déchire : un vrai bruit d'arrachement, et des fibres qui cèdent à des instants irréguliers."""
    x = bruitage("dechirure", vitesse)
    x = x[int(.15 * len(x)):int(.85 * len(x))]
    pas = len(x) // 2
    p = vide(d + 1)
    for i in range(0, len(p), pas):
        poser(p, x * np.hanning(len(x))[:, None], i / SR)
    p = p[pas:pas + int(d * SR)] * .8
    for _ in range(int(620 * d)):
        n = int(rng.uniform(.0006, .0035) * SR)
        c = rng.standard_normal(n) * np.exp(-4 * np.arange(n) / n) * min(rng.exponential(.28), 1.6)
        poser(p, np.stack([c, c], 1), rng.uniform(0, d), 1, rng.uniform(-.35, .35))
    # la main n'arrache jamais avec une force égale
    k = np.interp(np.arange(len(p)) / SR, np.arange(0, d + .06, .045), rng.uniform(.55, 1.15, len(np.arange(0, d + .06, .045))))
    return filtre(p * k[:, None], 650, 8200)


def cran(k):
    """Un petit bout de la déchirure, joué sous le doigt : ils se recouvrent et se fondent en un seul bruit."""
    y = dechirure(.15, .92 + .05 * k)
    n = len(y)
    return y * (np.minimum(1, np.arange(n) / (.012 * SR)) * np.linspace(1, 0, n) ** 1.2)[:, None], -32.5


def ouvre():
    """Le dernier bout cède : la déchirure s'arrête net, le film retombe."""
    p = vide(.55)
    poser(p, enveloppe(dechirure(.2, 1.12), [(0, 1), (.1, 1), (.2, 0)]))
    poser(p, bruitage("papier", .9), .10, .45)
    return p, -28


# ------------------------------------------------------------------ les cartes

def retourne():
    """Une carte qu'on retourne."""
    p = vide(.36)
    poser(p, bruitage("carte-retournee", .95), 0, .6)
    poser(p, bruitage("carte-glisse", 1.4), 0, .4)
    poser(p, bruitage("carte-posee", .9), .185, .45)
    poser(p, bruitage("papier", 1.2), .18, .25)
    return p, -28


def tournoie():
    """Une carte rare fait trois demi-tours très vite."""
    p = vide(.75)
    for k in range(3):
        poser(p, bruitage("carte-retournee", .9 + .12 * k), .13 * k, .6 + .12 * k, (-.4, .4, 0)[k])
        poser(p, bruitage("carte-glisse", 1.3 + .1 * k), .13 * k, .35)
    return salle(p, .3, .15), -27


def glisse():
    """La carte va se ranger en bas."""
    p = vide(.36)
    poser(p, bruitage("carte-glisse", 1.15), 0, .8)
    poser(p, bruitage("carte-posee", .75), .27, .12)
    return p, -32


def poussiere():
    """Un double devient de la poussière : deux petites notes de harpe qui descendent."""
    p = vide(.9)
    poser(p, instrument(HARPE, [(0, 90, 50, .5), (.09, 86, 44, .5)], .9))
    return salle(p, .6, .25), -31


def montee(r):
    """L'attente avant une belle carte : des violons qui enflent, puis se retiennent quand la carte part."""
    d = MONTEES[r]
    p = vide(d + .3)
    gonfle = [(0, .06), (d * .5, .30), (d * .94, 1), (d + .02, .18), (d + .29, 0)]
    accord = {3: (69,), 4: (69,), 5: (57, 69), 6: (57, 69), 7: (57, 64, 69), 8: (57, 64, 69), 9: (45, 57, 64, 69), 10: (45, 57, 61, 64, 69)}[r]
    poser(p, enveloppe(instrument(VIOLONS, [(0, n, 78, d) for n in accord], len(p) / SR), gonfle))
    if r >= 6:
        # deux coups doux de timbale par battement de la carte (montee.dart : (r - 3) · p^1,5)
        coups = [(d * (k / (r - 3)) ** (2 / 3) + e, 38, (36 + 34 * k / (r - 3)) * f, .3) for k in range(r - 3) for e, f in ((0, 1), (.15, .7))]
        poser(p, instrument(TIMBALE, coups, len(p) / SR), 0, 1.4)
    if r >= 9:
        poser(p, enveloppe(instrument(CHOEUR, [(0, n, 74, d) for n in (57, 64, 69)], len(p) / SR), gonfle), 0, .7)
    return salle(p, .6 + .08 * (r - 3), .2), -33 + 1.75 * (r - 3)


def revele(r):
    """La carte montre sa face : une note de harpe pour une Commune, une de plus à chaque rareté, puis l'orchestre."""
    duree = [.8, .95, 1.1, 1.5, 1.8, 2.2, 2.7, 3.2, 3.8, 4.6, 5.4][r]
    p = vide(duree)
    fin = [(0, .45), (.3, 1), (duree * .5, .8), (duree, 0)]
    harpe = (62, 69, 74, 78, 81, 86, 90, 93, 98)
    # le final de la Supernova arrive sur le 3e accord
    pose = {9: .5, 10: 1.4}.get(r, 0)
    if r <= 8:
        pas = .10 if r < 6 else .075
        poser(p, instrument(HARPE, [(pas * k, n, 60 + 3 * k, 2) for k, n in enumerate(harpe[:r + 1])], duree), 0, 2.2)
    else:
        poser(p, instrument(HARPE, [(pose + .06 * k, n, 58 + 3 * k, 2) for k, n in enumerate((50, 57) + harpe)], duree), 0, 2.2)
    if r >= 5:
        accord = (50, 57, 62, 66, 69, 74)[:r - 2]
        poser(p, enveloppe(instrument(VIOLONS, [(pose, n, 56 + 4 * r, duree - pose - .5) for n in accord], duree), [(0, 1), (pose, .45), (pose + .3, 1), (pose + (duree - pose) * .5, .8), (duree, 0)]), 0, .8 + .06 * (r - 5))
    if r in (7, 8):
        poser(p, enveloppe(instrument(COR, [(0, n, 70, duree * .7) for n in ((62, 69) if r == 7 else (57, 62, 69))], duree), fin), 0, 1.0)
    if r >= 8:
        poser(p, instrument(TIMBALE, [(pose, 38, 58 + 8 * (r - 8), 1.6)], duree), 0, 1.7)
    if r == 9:
        # Légendaire : les cors montent de la à ré
        poser(p, enveloppe(instrument(COR, [(0, n, 78, .46) for n in (57, 64)] + [(.5, n, 84, 2.6) for n in (57, 62, 66, 69)], duree), [(0, 1), (2, .9), (duree, 0)]), 0, 1.1)
        poser(p, instrument(VIOLONS, [(0, n, 72, .48) for n in (57, 61, 64, 69)], duree), 0, .8)
    if r == 10:
        # Supernova : sol, la, ré, avec un chœur doux
        for t, notes, d in [(0, (43, 55, 59, 62, 67), .68), (.7, (45, 57, 61, 64, 69), .68), (1.4, (50, 57, 62, 66, 69, 74), 3.0)]:
            poser(p, enveloppe(instrument(COR, [(t, n, 82, d) for n in notes[:4]], duree), [(0, 1), (2.6, .9), (duree, 0)]), 0, 1.0)
            poser(p, enveloppe(instrument(CHOEUR, [(t, n, 78, d) for n in notes[2:]], duree), [(0, 1), (2.6, .9), (duree, 0)]), 0, .9)
            if t < 1.4:
                poser(p, instrument(VIOLONS, [(t, n, 80, d) for n in notes], duree), 0, .9)
    return salle(p, .6 + .13 * r, .18 + .012 * r), -27.6 + 1.3 * r


SONS = {
    **{f"cran_{k}": (lambda k=k: cran(k)) for k in range(CRANS)},
    "ouvre": ouvre, "retourne": retourne, "tournoie": tournoie, "glisse": glisse, "poussiere": poussiere,
    **{f"montee_{r}": (lambda r=r: montee(r)) for r in MONTEES},
    **{f"revele_{r}": (lambda r=r: revele(r)) for r in range(11)},
}


def oreille(x):
    """Pèse les fréquences à peu près comme l'oreille."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1)
    g = (1 + .58 / (1 + (1500 / f) ** 4)) / (1 + (60 / f) ** 4) ** .5
    return np.fft.irfft(np.fft.rfft(x, axis=0) * g[:, None], len(x), axis=0)


def ecrire(nom):
    global rng
    rng = np.random.default_rng(zlib.crc32(nom.encode()))  # chaque son est toujours refait à l'identique
    p, force = SONS[nom]()
    p = filtre(p, 45, 15000)
    # le volume voulu est mesuré sur la partie la plus forte ; les pointes sont arrondies
    longueur = min(len(p), int((.4 if nom.startswith(("montee", "revele")) else .1) * SR))
    c = np.cumsum(np.pad((oreille(p) ** 2).sum(1), (1, 0)))
    p = p * 10 ** ((force + .7 - 10 * np.log10((c[longueur:] - c[:-longueur]).max() / longueur)) / 20)
    p = np.where(np.abs(p) > .5, np.sign(p) * (.5 + .4 * np.tanh((np.abs(p) - .5) / .4)), p)
    fin = min(len(p), int((.3 if nom.startswith("revele") else .04) * SR))
    p[-fin:] *= np.linspace(1, 0, fin)[:, None]
    SORTIE.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", "112k", str(SORTIE / f"{nom}.mp3")],
                   input=p.astype("<f4").tobytes(), check=True)
    return f"{nom:12} {len(p) / SR:4.2f} s"


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as e:
        for ligne in e.map(ecrire, sys.argv[1:] or SONS):
            print(ligne)
