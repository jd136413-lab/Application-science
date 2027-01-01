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
def notes(t, L, pas=.09, g=.15, d=1.2):
    for k, m in enumerate(L): P('fx', cloche(hz(m), d), t + pas * k, g, (-.3, .3)[k % 2])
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
def fin(film, suite='C G', forts=()):
    """MUS=<clé> (ou MUS=<clé>@<début en s>) : musique libre enregistrée (<W>/musiques/<clé>.mp3) à la place des instruments calculés (règle de Maxime du 01/01/2027).
    forts : moments (début, fin, dB) où la musique passe devant. NIV : niveau en dB par rapport à la voix."""
    s.pause_appli(suite, .02); m = os.environ.get('MUS')
    if not m: return s.finir(film, W, musique=.30, effets=.40)
    import subprocess
    cle, _, d = m.partition('@'); tmp = f'{W}/mus_{film}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', d or '0', '-i', f'{W}/musiques/{cle}.mp3', '-t', str(s.N / S + 2), '-ar', str(S), '-ac', '2', '-af', 'dynaudnorm=f=400:g=21:m=6', tmp], check=True)
    if forts:
        x, _ = sf.read(tmp); u = np.arange(len(x)) / S; g = np.zeros(len(x))
        for a, z, db in forts: g += db * np.clip((u - a) / .15, 0, 1) * np.clip((z - u) / .25, 0, 1)
        sf.write(tmp, x * (10 ** (g / 20))[:, None] * .5, S)
    s.piste(tmp); s.finir(film, W, musique=float(os.environ.get('NIV', -12)), effets=.40)
