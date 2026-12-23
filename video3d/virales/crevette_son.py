"""Crevette : bruitages (calculés) + musique de vrais instruments (crevette_musique.py). La musique reste loin derrière la voix."""
import subprocess
import sys
from pathlib import Path
from son import *
W = sys.argv[1]; s = Son(34.0); P = s.pose
def clac(g=1.):                                           # le claquement de la pince : sec, puis l'eau qui résonne
    P('fx', fil(bruit(.10), 'high', 1500) * np.exp(-T(.10) / .012), t0, 1.3 * g); P('fx', boum(1.0, 70), t0, .8 * g); P('fx', metal(1250, .35), t0, .22 * g)
def cran(t, f=900, g=.4): P('fx', metal(f, .10), t, g * .6); P('fx', tom(160), t, .4 * g)
# l'eau autour de nous, tout du long
P('fx', grondement(34, 40, 300, [(0, .25), (14.9, .25), (16.8, .5), (16.85, 0), (17.15, 0), (17.25, .5), (20.5, .6), (22, .25), (34, .25)]), 0, .55)
for t, d, n, g in ((0, 5, 30, .05), (5.1, 3, 22, .06), (12.95, 2, 60, .13), (21.95, 2.4, 40, .10)): P('fx', bulles(d, n), t, g)
# 0 → 5,1 : tir, éclair, elle réarme
t0 = .42; clac(1.1); P('fx', balai(.7, 3500, 350, False), .43, .25); s.impact(1.19, .6, 56, 0)
for i, t in enumerate((2.05, 2.4, 2.75, 3.1)): cran(t, 700 + 160 * i, .25)
s.impact(4.28, .55, 54, 0)
# 5,1 → 9,97 : la règle, la pince, clac
P('fx', passe(.5, 500, 4000), 5.05, .30); P('fx', tom(190), 5.52, .5); P('fx', claque(), 5.52, .22); P('fx', passe(.8, 300, 3500), 6.75, .35)
for i in range(9): cran(8.33 + .62 * (i / 9) ** .8, 620 + 90 * i, .28 + .03 * i)
t0 = 9.283; clac(1.5); s.impact(9.283, .8, 62, 0); P('fx', bulles(.6, 40), 9.3, .15)
# 9,97 → 14,93 : le jet, la déchirure, la bulle
P('fx', passe(1.3, 3800, 250), 9.92, .45); P('fx', fil(bruit(3.0), 'band', (300, 2400)) * np.linspace(1, .2, int(3 * S)) ** 1.4, 9.97, .11)
P('fx', fil(bruit(.45), 'band', (700, 7000)) * np.exp(-T(.45) / .10), 12.95, .6); P('fx', boum(1.2, 60), 12.95, .5)
# 14,93 → 17,2 : elle s'écrase, puis le silence
P('fx', balai(1.86, 160, 7000), 14.93, .50)
# 17,2 → 21,8 : mini-soleil, puis BANG
s.impact(17.2, 1.0, 50, 0); P('fx', fil(bruit(2.4), 'band', (120, 1200)) * (.5 + .5 * np.exp(-T(2.4) / .5)), 17.2, .24)
t0 = 19.66; clac(1.6); s.impact(19.66, 1.3, 46, 0); P('fx', grondement(1.9, 24, 160, [(0, 1.6), (.5, .9), (1.9, 0)]), 19.66, 1.2)
# 21,8 → 24,77 : la proie
P('fx', passe(.5, 2600, 300), 21.8, .4); P('fx', boum(1.0, 64), 21.93, .6); s.impact(22.43, .5, 70, 0)
# 24,77 → 31,23 : le sous-marin, les milliers de claquements, l'appli
P('fx', passe(1.2, 200, 1800), 24.6, .4); P('fx', grondement(6.6, 30, 130, [(0, .7), (4.2, .6), (4.5, .2), (6.6, .1)]), 24.77, .6)
for t in (24.95, 26.45): P('fx', np.sin(2 * np.pi * 1174.7 * T(1.5)) * np.exp(-T(1.5) / .38) * env(int(1.5 * S), .004, .2), t, .11)
x = eclats(4.0, 700, (2500, 7000)); P('fx', x * np.interp(np.arange(len(x)) / S, (0, .8, 2.2, 4.0, 4.2), (.15, .3, 1, 1, .1))[:, None], 24.9, .28)
s.impact(26.70, .5, 60, 0); s.appli(29.183)
# 31,23 → 34 : elle réarme, face à nous… et la boucle repart sur le tir
P('fx', boum(1.4, 56), 31.233, .5)
for i in range(10): cran(32.2 + i * .125, 620 + 80 * i, .20 + .02 * i)
s.impact(33.36, .4, 62, 0)
# la musique
m = f'{W}/mus_crevette.wav'; subprocess.run([sys.executable, str(Path(__file__).with_name('crevette_musique.py')), m], check=True)
s.piste(m, trous=((16.75, 17.2),))
s.finir('crevette', W, musique=-15.0, effets=.34)          # musique : dB sous la voix
