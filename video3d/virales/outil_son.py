"""Petits bruitages partagés par la série 2 (01/01/2027). Chaque partition : from outil_son import * ; s, D, P = debut('film')."""
import json, os, sys
from son import *

W = sys.argv[1]


def debut(film):
    """Son de la durée du film (l'animation Google Play est ajoutée à la fin) ; D[scène] = début en secondes."""
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), film + '.json')))
    L = (d['images'] - 75) / 30
    global s, P
    s = Son(L, L, 2.5)
    P = s.pose
    return s, {p['scene']: p['debut'] / 30 for p in d['plans']}, P


def vent(t, d, c, f=(180, 1500), g=.5):
    x = fil(bruit(d), 'band', f); x = x / np.std(x) * .22; P('fx', x * np.interp(T(d)[:len(x)], *zip(*c)), t, g)
def rebond(t, f=300, g=.4): u = T(.28); P('fx', np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * u / .28)) / S) * np.exp(-u / .10), t, g)
def pop(t, g=.30): rebond(t, 520, g)
def va(t, d=.5, a=500, b=2800, g=.4): P('fx', passe(d, a, b), t, g)                                   # quelque chose passe
def monte_(t, d, a=200, b=5000, g=.5): P('fx', balai(d, a, b), t, g)
def gronde(t, d, c, lo=30, hi=200, g=.7): P('fx', grondement(d, lo, hi, c), t, g)
def ding(t, m=84, g=.16, d=1.2): P('fx', cloche(hz(m), d), t, g)
def notes(*a, **k): pass                                                                            # plus de petites mélodies composées (règle de Maxime du 01/01/2027) : elles jureraient avec la vraie musique
def clac(t, f=420, g=.35, d=.8): P('fx', metal(f, d), t, g)
def bim(t, f=110, g=.6): P('fx', tom(f), t, g)
def verre_casse(t, g=.6, n=70): P('fx', eclats(.7, n), t, g); P('fx', fil(bruit(.18), 'high', 3500) * np.exp(-T(.18) / .035), t, .55 * g)
def debris(t, d=.6, n=70, g=.6, grave=300): P('fx', cailloux(d, n, .22, grave), t, g)
def grince(t, d=.8, a=240, b=420, g=.16):
    u = T(d); f = np.linspace(a, b, len(u)) * (1 + .05 * np.sin(2 * np.pi * 11 * u) + .03 * np.sin(2 * np.pi * 29 * u)); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / S)) * (.55 + .45 * np.sin(2 * np.pi * 37 * u))
    P('fx', fil(x, 'band', (300, 3200)) * env(len(u), .05, .15), t, g)
def gresille(t, d, c, g=.5, f=(1800, 9000)): x = fil(bruit(d), 'band', f); x *= (rng.random(len(x)) ** 3) * 1.8; P('fx', x * np.interp(T(d)[:len(x)], *zip(*c)), t, g)
def glou(t, d=1.0, n=40, g=.12): P('fx', bulles(d, n), t, g)
def plouf(t, g=.6): P('fx', fil(bruit(.5), 'band', (300, 4200)) * np.exp(-T(.5) / .11), t, .8 * g); glou(t + .05, .7, 34, .22 * g); bim(t, 90, .6 * g)
def goutte(t, g=.16): u = T(.12); P('fx', np.sin(2 * np.pi * np.cumsum(700 + 2600 * (u / .12) ** 2) / S) * np.sin(np.pi * u / .12), t, g)
def tonnerre(t, g=.8): P('fx', fil(bruit(.12), 'high', 1800) * np.exp(-T(.12) / .03), t, .5 * g); gronde(t + .02, 1.8, [(0, 1.5), (.3, .9), (1.8, 0)], 30, 420, g); bim(t, 70, .6 * g)
def moteur(t, d, c, f=70, g=.22):
    u = T(d); x = sum(np.sin(2 * np.pi * f * k * u + k) / k for k in range(1, 9)) * .3 + fil(bruit(d), 'band', (300, 3000)) * .25
    P('fx', x[:len(u)] * np.interp(u, *zip(*c)), t, g)
def bips(t, n=3, pas=.18, f=1900, g=.10):
    for k in range(n): u = T(.07); P('fx', np.sin(2 * np.pi * f * u) * env(len(u), .004, .02), t + k * pas, g)
def chute(t, d=.8, a=1100, b=300, g=.16): u = T(d); P('fx', np.sin(2 * np.pi * np.cumsum(a * (b / a) ** (u / d)) / S) * env(len(u), .03, .2) * (1 + .15 * np.sin(2 * np.pi * 7 * u)), t, g)
def tique(t, n=6, pas=.25, g=.16):
    for k in range(n): P('fx', fil(bruit(.03), 'band', (2000, 7000)) * np.exp(-T(.03) / .004), t + k * pas, g, (-.2, .2)[k % 2])
def extrait(cle, debut, duree, caler=True):
    """`duree` secondes d'une musique libre (<W>/musiques/<cle>.mp3) à partir de `debut`, calé sur l'attaque la plus nette autour, ramené à un niveau de 1."""
    import subprocess
    lit = lambda a, d: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, a):.3f}', '-i', f'{W}/musiques/{cle}.mp3', '-t', f'{d:.3f}', '-ac', '2', '-ar', str(S), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
    a0 = max(0, debut - .6); x = lit(a0, duree + 1.8)
    if caler:
        h = 480; z = x[:int(1.2 * S)].mean(1); e = np.sqrt(np.mean(z[:len(z) // h * h].reshape(-1, h) ** 2, 1) + 1e-9); f = np.diff(np.log(e + 1e-3)); k = max(0, int(np.argmax(f)) * h - 300)
    else: k = int((debut - a0) * S)
    x = x[k:k + int(duree * S)]; h = int(.4 * S); r = np.sort([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, max(1, len(x) - h), h)]); return x / (np.mean(r[len(r) // 2:]) + 1e-9)


def fin(film, suite='C G', plan=()):
    """plan : la musique change avec l'histoire (demande de Maxime du 01/01/2027, musiques libres déjà faites, plus rien de composé ici).
    Chaque ligne : (t0, t1, clé, début dans le morceau, dB par rapport à la voix, entrée en s, sortie en s). Une sortie courte (.03) = coupure nette sur un choc."""
    s.pause_appli(suite, .02); plan = [] if os.environ.get('SM') else plan
    m = np.zeros((s.N, 2))
    for t0, t1, cle, deb, db, e, r in plan:
        x = extrait(cle, deb, t1 - t0); n = len(x); u = np.arange(n) / S; g = np.minimum(1, u / max(e, .005)) * np.clip((n / S - u) / max(r, .005), 0, 1); i = int(t0 * S); n = min(n, s.N - i)
        m[i:i + n] += (x * g[:, None] * 10 ** (db / 20))[:n]
    s.enreg, s.montage = m, 1; s.finir(film, W, musique=0, effets=.40)
