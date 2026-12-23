"""Bugorski : bruitages (calculés) + musique de vrais instruments (bugorski_musique.py), loin derrière la voix."""
import subprocess
import sys
from pathlib import Path
from son import *
W = sys.argv[1]; s = Son(37.4); P = s.pose
def arc(d): t = T(d); return fil(bruit(d), 'band', (900, 7000)) * (rng.random(len(t)) > .35) * .6      # grésillement électrique
def bip(t, f=880, g=.10, d=.11): P('fx', np.sin(2 * np.pi * f * T(d)) * env(int(d * S), .004, .02), t, g)
P('fx', grondement(37.4, 26, 120, [(0, .6), (5, .3), (9.5, .8), (13, .6), (16.5, .15), (20, .3), (23, .2), (30, .2), (35.5, .3), (37.4, .6)]), 0, .55)
# 0 → 5 : le faisceau traverse
s.impact(.38, 1.15, 52, 0); P('fx', arc(1.9) * np.exp(-T(1.9) / .75), .38, .35); s.impact(2.04, .55, 56, 0); s.impact(4.1, .45, 60, 0)
# 5 → 11 : 1978, le tunnel, la porte
P('fx', passe(.7, 2600, 250), 4.72, .4); s.impact(5.02, .45, 50, 0)
for j in range(9): P('fx', passe(.35, 700, 1400), 5.35 + j * .45, .12, (-.7, .7)[j % 2])     # les aimants défilent
for t in (6.3, 7.1, 8.4): P('fx', arc(.10), t, .15, .5)                                  # les néons grésillent
P('fx', metal(720, .4), 8.88, .28); P('fx', tom(80), 8.88, .5); s.impact(9.47, .85, 50, 0); P('fx', arc(.5) * np.exp(-T(.5) / .15), 9.47, .4)
for t in (9.55, 9.95, 10.35, 10.75): bip(t, 660, .10, .2)
# 11 → 13,2 : dans le tube
P('fx', passe(1.2, 4000, 300), 10.7, .5); P('fx', balai(2.3, 180, 6000), 10.95, .38)
for i in range(16): P('fx', passe(.16, 900 + 60 * i, 3000 + 100 * i), 11.0 + i * .135, .16, (-.7, .7)[i % 2])
# 13,2 → 16 : au ralenti, à travers la tête
s.impact(13.2, .5, 44, 0); P('fx', boum(1.4, 48), 13.55, .7); P('fx', arc(2.2) * np.linspace(.35, 1, int(2.2 * S)), 13.55, .12)
for t in (13.8, 14.5, 15.1, 15.5): s.coeur(t, .40)
P('fx', boum(1.0, 60), 15.65, .6); P('fx', balai(.55, 400, 7000), 16.0, .5)
# 16 → 19,95 : mille soleils, puis rien
s.impact(16.55, 1.2, 48, 0); P('fx', fil(bruit(1.9), 'band', (300, 4500)) * np.exp(-T(1.9) / .6), 16.55, .28); P('fx', fil(boum(.5, 80), 'low', 400), 18.60, .5)
# 19,95 → 23 : la dose
P('fx', passe(.6, 400, 3000), 19.65, .3); t, p = 20.1, .16
while t < 22.9: P('fx', fil(bruit(.012), 'high', 2500) * np.exp(-T(.012) / .0018), t, .26 * rng.uniform(.6, 1.2), rng.uniform(-.4, .4)); t += rng.exponential(p); p = max(.014, p * .985)
s.impact(22.2, .8, 48, 0)
# 23 → 30,1 : il se tait ; le cœur bat toujours ; la thèse
for t in (23.3, 24.0, 24.7, 25.4): s.coeur(t, .38)
P('fx', balai(1.1, 200, 1800), 24.55, .22)
for i in range(5): bip(26.40 + i / 1.35)
P('fx', passe(.42, 2800, 400), 28.2, .35); s.impact(28.60, .7, 62, 0); P('fx', fil(bruit(.25), 'low', 1400) * np.exp(-T(.25) / .05), 28.60, .8)
# 30,1 → 35,5 : les années, l'appli
P('fx', passe(.7, 400, 3000), 29.8, .3); t, p = 30.65, .26
while t < 32.6: P('fx', fil(bruit(.03), 'band', (1500, 5000)) * np.exp(-T(.03) / .004), t, .32, (-.4, .4)[int(t * 10) % 2]); t += p; p = max(.05, p * .90)
s.appli(33.45)
# 35,5 → 37,4 : la tête s'approche… et ça recommence
P('fx', boum(1.4, 54), 35.5, .6)
for t in (35.7, 36.4, 37.05): s.coeur(t, .38)
m = f'{W}/mus_bugorski.wav'; subprocess.run([sys.executable, str(Path(__file__).with_name('bugorski_musique.py')), m], check=True)
s.piste(m, trous=((18.7, 19.75),)); s.finir('bugorski', W, musique=-15.0, effets=.34)   # musique : dB sous la voix
