"""Oklo : bruitages (calculés) + musique de vrais instruments (oklo_musique.py), loin derrière la voix."""
import subprocess
import sys
from pathlib import Path
from son import *
W = sys.argv[1]; s = Son(37.4); P = s.pose
def bourdon(d, f=55):                                       # le chant du réacteur : grave, doux
    t = T(d); return sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.5 for k in (1, 2, 3, 4)) * (.8 + .2 * np.sin(2 * np.pi * 3 * t))
def geiger(t0, d, n0, n1, g=.3):                            # compteur Geiger : n0 → n1 coups par seconde
    t = 0.
    while t < d:
        c = fil(bruit(.012), 'high', 2500) * np.exp(-T(.012) / .0018); P('fx', c, t0 + t, g * rng.uniform(.6, 1.3), rng.uniform(-.4, .4)); t += rng.exponential(1 / (n0 + (n1 - n0) * (t / d) ** 2))
def bloc(t, g=.6): P('fx', cailloux(.5, 60, .25), t, .6 * g); P('fx', boum(1.0, 60), t, g)
P('fx', grondement(37.4, 28, 160, [(0, .6), (6.4, .6), (6.9, .15), (14.4, .2), (15.3, .8), (17.4, .7), (19.2, .25), (24.2, .5), (25.95, .7), (26.0, 0), (27.0, 0), (27.2, .3), (33, .4), (33.2, .1), (35.2, .3), (37.4, .6)]), 0, .55)
# 0 → 6,9 : la roche éclate, le cœur bleu
s.impact(.28, 1.1, 50, 0); P('fx', cailloux(1.6, 420, .28, 260), .28, .9); P('fx', bourdon(6.2) * np.interp(T(6.2), (0, .4, 4.8, 6.1, 6.2), (0, 1, 1, .15, 0)), .3, .07)
s.impact(2.05, .5, 55, 0); geiger(.5, 4.4, 10, 16, .13); P('fx', cailloux(1.4, 120, .22), 5.15, .4)
for t, g in ((5.9, .3), (6.15, .4), (6.35, .5), (6.52, .85)): bloc(t, g)
# 6,9 → 14,5 : l'usine, l'uranium manquant, les bombes
P('fx', passe(.7, 2600, 300), 6.65, .4); s.impact(6.96, .45, 56, 0); geiger(7.2, 3.7, 3, 22, .17)
s.impact(11.15, .85, 48, 0); P('fx', fil(bruit(1.0), 'band', (600, 5000)) * np.exp(-T(1.0) / .3), 11.15, .28)
for i in range(6): P('fx', tom(78 + 9 * i), 12.78 + i * .12, .65)
# 14,5 → 19,2 : un vol ? non. On plonge.
P('fx', tom(90), 14.5, .6); s.impact(15.2, .9, 46, 0); P('fx', balai(1.9, 3500, 160, False), 15.35, .45); P('fx', cailloux(1.9, 260, .25, 240), 15.4, .7); P('fx', grondement(2.1, 26, 220, [(0, .2), (1, 1.2), (2.1, .3)]), 15.3, .8)
s.impact(17.15, .8, 52, 0); P('fx', bourdon(2.0) * env(int(2.0 * S), .3, .3), 17.15, .08)
# 19,2 → 24,2 : l'eau, le neutron ricoche, la réaction en chaîne
P('fx', passe(.7, 3000, 400), 18.95, .35); P('fx', bulles(1.7, 46), 19.2, .15); P('fx', fil(bruit(1.6), 'band', (400, 3000)) * env(int(1.6 * S), .2, .4), 19.2, .08)
for k, t in enumerate((21.02, 21.30, 21.64, 22.0)): P('fx', passe(.24, 4200 - 800 * k, 1400 - 250 * k), t - .22, .40, (.5, -.5)[k % 2]); P('fx', tom(200 - 28 * k), t, .5)
s.impact(22.42, .9, 54, 0); t, p = 22.75, .28
while t < 24.15: P('fx', boum(.7, rng.uniform(60, 95)), t, .24); P('fx', fil(bruit(.12), 'high', 1500) * np.exp(-T(.12) / .02), t, .26, rng.uniform(-.7, .7)); t += p; p = max(.05, p * .86)
geiger(22.42, 1.8, 40, 160, .16)
# 24,2 → 27,1 : ça chauffe, ça siffle… et plus rien
P('fx', boum(1.4, 50), 24.2, .7); P('fx', fil(bruit(1.75), 'band', (2000, 7000)) * np.linspace(.15, 1, int(1.75 * S)) ** 1.6, 24.2, .17); P('fx', bulles(1.7, 110), 24.2, .15); P('fx', boum(1.6, 44), 25.95, .9)
# 27,1 → 33,15 : allumé, éteint, de plus en plus vite
P('fx', bourdon(1.17, 62) * env(int(1.17 * S), .05, .1), 27.1, .10); s.impact(27.1, .55, 56, 0); geiger(27.1, 1.15, 40, 40, .12); P('fx', boum(1.0, 42), 28.27, .5)
for i in range(6): P('fx', fil(bruit(.03), 'band', (1500, 5000)) * np.exp(-T(.03) / .004), 28.35 + i * .2, .32, (-.3, .3)[i % 2])
t, p = 29.62, .62
while t < 33.1: q = p * .30; P('fx', bourdon(q, 62) * env(int(q * S), .01, .03), t, .09); P('fx', tom(70), t, .30); t += p; p = max(.12, p * .90)
s.impact(32.55, .6, 54, 0); s.appli(33.15)
# 35,2 → 37,4 : sous tes pieds… la roche se fissure
P('fx', passe(.6, 400, 3000), 34.95, .28)
for i in range(9): P('fx', cailloux(.25, 10 + 4 * i, .2), 35.8 + i * .18, .30 + .05 * i)
s.impact(36.45, .4, 60, 0)
m = f'{W}/mus_oklo.wav'; subprocess.run([sys.executable, str(Path(__file__).with_name('oklo_musique.py')), m], check=True)
s.piste(m, trous=((25.95, 27.05),)); s.finir('oklo', W, musique=-15.0, effets=.34)   # musique : dB sous la voix
