"""Bruitages synthétisés en code (aucun fichier à télécharger, aucun droit à payer).

Chaque fonction renvoie un tableau numpy mono à 44,1 kHz, valeurs entre -1 et 1.
piste(indices, duree) assemble tous les bruitages à leur instant : [(temps_s, nom, volume), ...].
"""
import wave

import numpy as np

SR = 44100
_rng = np.random.default_rng(7)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _passe_bas(x, fc):
    """Filtre passe-bas à une pôle, fréquence de coupure variable (tableau ou nombre)."""
    fc = np.broadcast_to(np.asarray(fc, dtype=float), x.shape)
    a = 1 - np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def _norm(x, crete=0.9):
    m = np.max(np.abs(x)) or 1.0
    return x / m * crete


def souffle(d=0.55, f0=300, f1=3500, grave=False):
    """« Whoosh » : un bruit qui passe devant (montée puis descente de l'aigu)."""
    t = _t(d)
    u = t / d
    fc = f0 * (f1 / f0) ** np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** 1.5
    x = _passe_bas(_rng.standard_normal(len(t)), fc)
    x = x - _passe_bas(x, 120)
    env = np.sin(np.pi * u) ** 2 * (u < 1)
    s = x * env
    if grave:
        s = _norm(s) + 0.5 * np.sin(2 * np.pi * (70 - 30 * u) * t) * np.sin(np.pi * u) ** 3
    return _norm(s)


def pop(f=1300):
    t = _t(0.11)
    freq = f * np.exp(-t * 28) + 380
    s = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 40)
    return _norm(s, 0.8)


def tic():
    t = _t(0.03)
    return _norm(np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 220) + 0.3 * _rng.standard_normal(len(t)) * np.exp(-t * 400), 0.6)


def verre(d=1.6, inverse=False):
    """Scintillement cristallin : petites notes aiguës qui s'égrènent, sur une nappe montante."""
    t = _t(d)
    s = np.zeros(len(t))
    for k in range(9):
        t0 = 0.07 * k + _rng.uniform(0, 0.04)
        f = _rng.choice([2093, 2637, 3136, 3520, 4186, 5274]) * _rng.uniform(0.995, 1.005)
        tt = np.clip(t - t0, 0, None)
        on = t >= t0
        s += on * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2.76 * f * tt)) * np.exp(-tt * 4.5) * 0.5
    nappe = _passe_bas(_rng.standard_normal(len(t)), 6000)
    nappe = nappe - _passe_bas(nappe, 2500)
    s = _norm(s) + 0.6 * _norm(nappe) * np.clip(t / 0.5, 0, 1) * np.exp(-np.clip(t - 0.5, 0, None) * 3)
    s = _norm(s)
    return s[::-1].copy() if inverse else s


def goutte():
    t = _t(0.45)
    freq = 1700 * np.exp(-t * 60) + 420
    plic = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 30)
    eclat = _passe_bas(_rng.standard_normal(len(t)), 2500) * np.exp(-t * 9) * (t > 0.02)
    return _norm(plic + 1.2 * _norm(eclat))


def craquement(d=1.2):
    """Feuilles qui sèchent : petits craquements secs aléatoires."""
    s = np.zeros(int(d * SR))
    for _ in range(26):
        i = int(_rng.uniform(0, d - 0.03) * SR)
        n = int(0.012 * SR)
        s[i:i + n] += _rng.standard_normal(n) * np.exp(-np.arange(n) / (0.003 * SR)) * _rng.uniform(0.3, 1)
    s = s - _passe_bas(s, 1500)
    return _norm(s, 0.7)


def eveil():
    """Petit « bloop » joyeux quand l'animal se réveille."""
    t = _t(0.35)
    freq = 300 + 500 * (t / 0.35) ** 0.6
    return _norm(np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.sin(np.pi * t / 0.35) ** 2, 0.7)


def boum():
    """Impact sourd : basse qui descend + souffle court."""
    t = _t(0.9)
    basse = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 3) + 35) / SR) * np.exp(-t * 4.5)
    bruit = _passe_bas(_rng.standard_normal(len(t)), 900) * np.exp(-t * 7)
    return _norm(basse + 0.8 * _norm(bruit))


def fusee(d=2.2):
    """Grondement de décollage : bruit grave qui monte puis s'éloigne."""
    t = _t(d)
    x = _passe_bas(_rng.standard_normal(len(t)), 400)
    env = np.clip(t / 0.3, 0, 1) * np.exp(-np.clip(t - 0.8, 0, None) * 1.6)
    return _norm(x * env + 0.3 * np.sin(2 * np.pi * 48 * t) * env)


SONS = {"boum": boum, "fusee": fusee, "souffle": souffle, "souffle_zoom": lambda: souffle(0.8, 150, 2800, grave=True), "pop": pop, "tic": tic,
        "verre": verre, "verre_inverse": lambda: verre(1.2, inverse=True), "goutte": goutte,
        "craquement": craquement, "eveil": eveil}


def piste(indices, duree, chemin):
    total = np.zeros(int((duree + 2) * SR))
    cache = {}
    for (t, nom, vol) in indices:
        if nom not in cache:
            cache[nom] = SONS[nom]()
        s = cache[nom] * vol
        i = int(max(0.0, t) * SR)
        j = min(len(total), i + len(s))
        total[i:j] += s[:j - i]
    total = np.tanh(total * 1.1) / np.tanh(1.1)
    total = total[:int(duree * SR)]
    with wave.open(chemin, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(total, -1, 1) * 32000).astype(np.int16).tobytes())
