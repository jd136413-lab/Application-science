"""Version avec la musique calculée (style de Lituya), plus basse. La version sans musique : oklo_son.py."""
import sys
from son import *
W = sys.argv[1]; s = Son(37.4); P = s.pose
def bourdon(d, f=55, g=1.):                                 # le chant du réacteur : grave, vibrant
    t = T(d); return sum(np.sin(2 * np.pi * f * k * t + k) / k for k in (1, 2, 3, 4, 6)) * (.7 + .3 * np.sin(2 * np.pi * 6.5 * t)) * g
def geiger(t0, d, n0, n1, g=.3):                            # compteur Geiger : n0 → n1 coups par seconde
    t = 0.
    while t < d:
        c = fil(bruit(.012), 'high', 2500) * np.exp(-T(.012) / .0018); P('fx', c, t0 + t, g * rng.uniform(.6, 1.3), rng.uniform(-.4, .4)); t += rng.exponential(1 / (n0 + (n1 - n0) * (t / d) ** 2))
def bloc(t, g=.6): P('fx', cailloux(.5, 60, .25), t, .6 * g); P('fx', boum(1.0, 60), t, g)
P('fx', grondement(37.4, 28, 160, [(0, .8), (6.4, .8), (6.9, .25), (14.4, .3), (15.3, 1), (17.4, 1), (19.2, .35), (24.2, .7), (25.95, .9), (26.0, 0), (27.0, 0), (27.2, .7), (33, .8), (33.2, .2), (35.2, .5), (37.4, .8)]), 0, .7)
# 0 → 6,9 : la roche éclate, le cœur bleu
s.impact(.28, 1.2, 50, 50); P('fx', cailloux(1.6, 420, .28, 260), .28, 1.0); P('fx', bourdon(6.2) * np.interp(T(6.2), (0, .4, 4.8, 6.1, 6.2), (0, 1, 1, .15, 0)), .3, .13)
P('fx', balai(1.1, 5200, 500, False), .3, .30)
for k, m in enumerate((69, 76, 81, 88)): P('fx', cloche(hz(m), 2.0), .34 + .07 * k, .17, (-.5, .5)[k % 2])
for a, t, d in (('Am', .28, 1.8), ('F', 2.05, 1.45), ('Em', 3.5, 1.5), ('Am', 4.95, 1.95)): s.nappe(a, t, d, 1300, .10); s.basse(a, t, d * .92, .26)
s.impact(2.05, .7, 55, 30); s.impact(4.15, .55, 58, 24)
for i in range(18): P('mus', pluck(hz((69, 72, 76, 81, 76, 72)[i % 6]), .4, 2000), .6 + i * .245, .16, (-.5, .5)[i % 2])
geiger(.5, 4.4, 14, 22, .16)
P('fx', balai(1.4, 300, 3500), 5.1, .40); P('fx', cailloux(1.4, 120, .22), 5.15, .5)
for t, g in ((5.9, .35), (6.15, .45), (6.35, .6), (6.52, 1.)): bloc(t, g)
# 6,9 → 14,5 : l'usine, l'uranium manquant, les bombes
P('fx', passe(.7, 2600, 300), 6.65, .5); P('fx', metal(140, 2.0), 6.96, .40); s.impact(6.96, .55, 56, 0)
for j in range(8):
    t = 7.4 + j * .47
    s.basse(('Am', 'Am', 'F', 'F', 'G', 'G', 'E', 'E')[j], t, .30, .30); s.coup(t, .44); P('bat', charl(), t + .235, .34); P('bat', charl(), t + .117, .16)
    for i in range(2): P('mus', pluck(hz((57, 64, 60, 65)[(j + 2 * i) % 4]), .24, 1300), t + i * .235, .24, (-.4, .4)[i])
geiger(7.2, 3.7, 3, 26, .20)
for t, f in ((8.65, 420), (9.35, 420)): n = int(.6 * S); u = T(.6) / .6; P('fx', np.sin(2 * np.pi * np.cumsum(f + 420 * u) / S) * np.sin(np.pi * u) ** .5, t, .09); P('fx', cloche(hz(84 if t < 9 else 77), .7), t + .6, .24)
P('fx', balai(.9, 300, 6000), 10.25, .40)
s.impact(11.15, 1.0, 48, 26); P('fx', fil(bruit(1.0), 'band', (600, 7000)) * np.exp(-T(1.0) / .3), 11.15, .40); P('fx', np.sin(2 * np.pi * np.cumsum(700 - 480 * T(.9) / .9) / S) * np.exp(-T(.9) / .4), 11.15, .13)
for t in (11.7, 12.2): P('fx', scie(220, .28, 1800).mean(1) * env(int(.28 * S), .01, .05), t, .13); P('fx', scie(233, .28, 1800).mean(1) * env(int(.28 * S), .01, .05), t, .13)
for i in range(6): P('fx', tom(78 + 9 * i), 12.78 + i * .12, .75); P('fx', metal(300 + 70 * i, .5), 12.78 + i * .12, .28, (-.5, 0, .5)[i % 3])
s.nappe('E', 11.15, 1.6, 900, .10); s.nappe('F', 12.75, 1.7, 1100, .10); s.basse('F', 12.75, 1.6, .30)
for t in (13.6, 14.1): s.coeur(t, .42)
# 14,5 → 19,2 : un vol ? non. On plonge.
P('fx', tom(90), 14.5, .7); P('fx', cloche(hz(75), .8), 14.52, .20); P('fx', cloche(hz(81), .8), 14.66, .20)
s.impact(15.2, 1.1, 46, 10); P('fx', metal(180, 1.0), 15.2, .4)
P('fx', balai(1.9, 4500, 160, False), 15.35, .65); P('fx', cailloux(1.9, 260, .25, 240), 15.4, .8); P('fx', grondement(2.1, 26, 220, [(0, .2), (1, 1.4), (2.1, .4)]), 15.3, .9)
for i in range(8): P('bat', tom(150 - 11 * i), 15.45 + i * .235, .42, .3 * (-1) ** i)
s.nappe('Am', 15.3, 2.0, 900, .11); s.impact(17.15, 1.0, 52, 50); s.accord('F', 17.15, 2.0, 3000, .055); s.basse('F', 17.15, 2.0, .34); P('fx', bourdon(2.0) * env(int(2.0 * S), .3, .3), 17.15, .16)
for k, m in enumerate((72, 77, 81, 84)): P('fx', cloche(hz(m), 1.8), 17.5 + k * .08, .18, (-.4, .4)[k % 2])
# 19,2 → 20,8 : l'eau
P('fx', passe(.7, 3000, 400), 18.95, .45); P('fx', bulles(1.7, 46), 19.2, .16); P('fx', fil(bruit(1.6), 'band', (400, 3000)) * env(int(1.6 * S), .2, .4), 19.2, .11); s.nappe('Dm', 19.2, 1.65, 1000, .11); s.basse('Dm', 19.2, 1.5, .24)
for i in range(7): P('mus', pluck(hz((86, 81, 77, 74, 69, 74, 77)[i]), .5, 2400), 19.3 + i * .21, .17, (-.5, .5)[i % 2])
# 20,8 → 24,2 : le neutron ricoche, puis la réaction en chaîne
s.nappe('E', 20.8, 1.62, 800, .11)
for k, t in enumerate((21.02, 21.30, 21.64, 22.0)):
    P('fx', passe(.24, 5200 - 900 * k, 1500 - 250 * k), t - .22, .55, (.5, -.5)[k % 2]); P('fx', cloche(hz(96 - 5 * k), .7), t, .32, (.4, -.4)[k % 2]); P('fx', tom(200 - 28 * k), t, .5)
P('fx', balai(.4, 300, 5000), 22.03, .40); s.impact(22.42, 1.1, 54, 60)
t, p = 22.75, .28
while t < 24.15: P('fx', boum(.7, rng.uniform(60, 95)), t, .34); P('fx', fil(bruit(.12), 'high', 1500) * np.exp(-T(.12) / .02), t, .40, rng.uniform(-.7, .7)); P('fx', cloche(hz(rng.choice((69, 72, 76, 81, 84, 88))), .4), t, .13, rng.uniform(-.7, .7)); t += p; p = max(.028, p * .86)
P('fx', balai(1.75, 200, 7500), 22.45, .55); s.accord('Am', 22.42, .85, 4000, .06); s.accord('F', 23.3, .9, 4600, .065); s.basse('Am', 22.42, .85, .36); s.basse('F', 23.3, .9, .36); geiger(22.42, 1.8, 40, 260, .22)
for i in range(4): s.coup(22.42 + i * .44, .55)
# 24,2 → 27,1 : ça chauffe, ça siffle… et plus rien
P('fx', boum(1.4, 50), 24.2, .8); x = fil(bruit(1.75), 'band', (2500, 9000)) * np.linspace(.15, 1, int(1.75 * S)) ** 1.6; P('fx', x, 24.2, .30); P('fx', bulles(1.7, 110), 24.2, .16); P('fx', grondement(1.75, 30, 200, [(0, .5), (1.75, 1.5)]), 24.2, .8)
s.nappe('E', 24.2, 1.75, 1800, .11); u = T(1.75) / 1.75; P('mus', np.sin(2 * np.pi * np.cumsum(220 * 2 ** (u * 1.3)) / S) * u, 24.2, .10); geiger(24.2, 1.75, 120, 200, .18)
P('fx', boum(1.6, 44), 25.95, 1.0); P('fx', metal(120, 1.4), 25.95, .35); P('fx', np.sin(2 * np.pi * np.cumsum(330 * np.exp(-T(.8) * 2.2)) / S) * np.exp(-T(.8) / .35), 25.97, .20)
for t in (26.35, 26.62, 26.86): P('fx', cloche(hz(93), .35), t, .10, .3)                 # gouttes
# 27,1 → 33,15 : allumé, éteint, de plus en plus vite
P('fx', bourdon(1.17, 62) * env(int(1.17 * S), .05, .1), 27.1, .22); s.impact(27.1, .7, 56, 20); s.nappe('F', 27.1, 1.17, 1900, .09); geiger(27.1, 1.15, 60, 60, .15)
P('fx', boum(1.0, 42), 28.27, .6)
for i in range(6): P('fx', fil(bruit(.03), 'band', (1500, 5000)) * np.exp(-T(.03) / .004), 28.35 + i * .2, .40, (-.3, .3)[i % 2])
t, p, j = 29.62, .62, 0
while t < 33.1:
    a = ('Am', 'F', 'C', 'G')[j % 4]; q = p * .30
    P('fx', bourdon(q, 62) * env(int(q * S), .01, .03), t, .20); s.coup(t, .55); s.basse(a, t, p * .8, .34)
    if p > .2: P('bat', claque(), t + p / 2, .34); s.accord(a, t, q, 4200, .055)
    P('fx', cloche(hz(69 + min(24, j * 2)), .4), t, .14, (-.5, .5)[j % 2]); t += p; p = max(.085, p * .90); j += 1
P('fx', balai(3.3, 200, 7000), 29.7, .40); s.impact(32.55, .8, 54, 60)
# 33,15 → 35,2 : l'appli
s.nappe('F', 33.15, 1.05, 1500, .08); s.nappe('G', 34.17, 1.05, 1500, .08); s.basse('F', 33.15, .9, .26); s.basse('G', 34.17, .9, .26)
for i in range(4): s.coup(33.15 + i * .51, .42); P('bat', charl(), 33.4 + i * .51, .3)
s.appli(33.15)
# 35,2 → 37,4 : sous tes pieds… la roche se fissure
P('fx', passe(.6, 400, 3000), 34.95, .35); s.nappe('Am', 35.2, 1.1, 800, .11); s.nappe('E', 36.25, 1.2, 1200, .11)
for t in (35.4, 36.05, 36.65, 37.1): s.coeur(t, .42)
for i in range(9): P('fx', cailloux(.25, 10 + 4 * i, .2), 35.8 + i * .18, .35 + .05 * i)
P('fx', bourdon(1.7) * np.linspace(0, 1, int(1.7 * S)) ** 1.5, 35.7, .16); P('fx', balai(1.5, 250, 5500), 35.9, .36); s.impact(36.45, .45, 60, 12)
s.finir('oklo', W, musique=.28, effets=.36, sortie=W + '/son_oklo_epique.wav')
