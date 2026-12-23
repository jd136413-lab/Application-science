import sys
from son import *
W = sys.argv[1]; s = Son(34.0); P = s.pose
sous = lambda x, f=900: fil(x, 'low', f)
def clac(g=1.):                                           # le claquement de la pince : sec, puis l'eau qui résonne
    P('fx', fil(bruit(.10), 'high', 1500) * np.exp(-T(.10) / .012), t0, 1.3 * g); P('fx', boum(1.0, 70), t0, .8 * g); P('fx', metal(1250, .35), t0, .30 * g); P('fx', cloche(3100, .25), t0, .15 * g)
def cran(t, f=900, g=.4): P('fx', metal(f, .10), t, g); P('fx', tom(160), t, .5 * g)
# l'eau autour de nous, tout du long
P('fx', grondement(34, 40, 300, [(0, .35), (9.2, .35), (10, .55), (14.9, .35), (16.8, .8), (16.85, 0), (17.15, 0), (17.25, .8), (19.6, .8), (20.5, .9), (22, .3), (24.8, .5), (31, .4), (34, .35)]), 0, .55)
for t, d, n, g in ((0, 5, 30, .05), (5.1, 3, 22, .06), (12.95, 2, 60, .13), (21.95, 2.4, 40, .10)): P('fx', bulles(d, n), t, g)
# 0 → 5,1 : tir, éclair, elle réarme
t0 = .42; clac(1.1); P('fx', balai(.7, 3500, 350, False), .43, .30); s.impact(1.19, .8, 56, 24); P('fx', cloche(hz(88), 1.2), 1.19, .20)
s.nappe('Dm', 0, 2.2, 700, .09); s.nappe('F', 2.15, 1.5, 1000, .09); s.nappe('A', 3.6, 1.55, 1400, .09)
for i in range(18): P('mus', pluck(hz((50, 57, 62, 65, 62, 57)[i % 6] + (12 if i > 8 else 0)), .3, 1700), 1.6 + i * .19, .17 + .008 * i, (-.4, .4)[i % 2])
for i, t in enumerate((2.05, 2.4, 2.75, 3.1)): cran(t, 700 + 160 * i, .30)
P('fx', balai(1.7, 250, 6000), 3.2, .32); s.impact(4.28, .75, 54, 24)
for k, m in enumerate((74, 81, 86)): P('fx', cloche(hz(m), 1.4), 4.28 + .05 * k, .22, (-.4, .4)[k % 2])
# 5,1 → 8,2 : la règle, la pince ; petit rythme malicieux
P('fx', passe(.5, 500, 4000), 5.05, .35); P('fx', tom(190), 5.52, .6); P('fx', claque(), 5.52, .25)
for j, a in enumerate(('Dm', 'Dm', 'F', 'G', 'A')):
    t = 5.12 + j * .64
    s.basse(a, t, .22, .30); s.basse(a, t + .32, .14, .22); s.coup(t, .46); P('bat', claque(), t + .32, .22)
    for i in range(4): P('mus', pluck(hz(ACC[a][(0, 2, 1, 3)[i]] + 12), .22), t + i * .16, .24, (-.5, .5)[i % 2]); P('bat', charl(), t + .08 + i * .16, .25)
P('fx', cloche(hz(86), .6), 6.1, .18); P('fx', passe(.8, 300, 3500), 6.75, .45)
# 8,2 → 9,97 : elle arme… clac
s.nappe('A', 8.23, 1.05, 900, .12)
for i in range(9): cran(8.33 + .62 * (i / 9) ** .8, 620 + 90 * i, .32 + .03 * i)
x = scie(110, .95, 2400).mean(1) * np.linspace(.1, 1, int(.95 * S)) ** 1.5 * (1 + .4 * np.sin(2 * np.pi * 34 * T(.95))); P('mus', x, 8.33, .16)
P('fx', balai(.9, 300, 6000), 8.36, .30); t0 = 9.283; clac(1.5); s.impact(9.283, .9, 62, 24); P('fx', bulles(.6, 40), 9.3, .15)
# 9,97 → 14,93 : ralenti, le jet, la déchirure, la bulle
P('fx', passe(1.3, 3800, 250), 9.92, .60); P('fx', fil(bruit(3.0), 'band', (300, 2400)) * np.linspace(1, .2, int(3 * S)) ** 1.4, 9.97, .15)
for a, t, d in (('Dm', 9.97, 1.5), ('F', 11.45, 1.52), ('A#', 12.95, 1.0), ('G', 13.93, 1.05)):
    s.nappe(a, t, d, 1300, .10); s.basse(a, t, d * .9, .28)
for i in range(10): s.coeur(10.0 + i * .5, .34) if i % 2 == 0 else P('bat', charl(), 10.0 + i * .5, .3)
for i in range(12): P('mus', pluck(hz((62, 65, 69, 74)[i % 4]), .5, 1500), 10.1 + i * .235, .15, (-.5, .5)[i % 2])
P('fx', cloche(hz(81), .8), 11.12, .20); P('fx', fil(bruit(.45), 'band', (700, 7000)) * np.exp(-T(.45) / .10), 12.95, .75); P('fx', boum(1.2, 60), 12.95, .55)
n = int(1.6 * S); u = T(1.6) / 1.6; P('fx', np.sin(2 * np.pi * np.cumsum(180 + 520 * u ** .6) / S) * np.sin(np.pi * u) ** .7, 13.0, .15)          # la bulle qui gonfle
for k, m in enumerate((74, 77, 81, 86)): P('fx', cloche(hz(m), 1.1), 14.0 + k * .08, .17, (-.4, .4)[k % 2])
# 14,93 → 17,2 : elle s'écrase, puis le silence
u = T(1.86) / 1.86; f = 700 * (.16 + u ** 3 * 4.5); P('fx', np.sin(2 * np.pi * np.cumsum(f) / S) * u ** 1.5, 14.93, .17); P('fx', balai(1.86, 160, 9000), 14.93, .75)
t, p = 14.95, .30
while t < 16.7: P('bat', tom(80 + 60 * (t - 14.95)), t, .32 + .14 * (t - 14.95), .3 * (-1) ** int(t * 9)); t += p; p = max(.05, p * .84)
s.nappe('A', 14.93, 1.86, 2200, .11)
P('fx', cloche(4200, .5), 16.80, .10)
# 17,2 → 21,8 : mini-soleil, puis BANG
s.impact(17.2, 1.2, 50, 80); P('fx', fil(bruit(2.4), 'band', (120, 1500)) * (.5 + .5 * np.exp(-T(2.4) / .5)), 17.2, .34)
s.accord('D', 17.2, 1.2, 4400, .075); s.accord('F', 18.4, 1.2, 4800, .070); s.basse('Dm', 17.2, 1.15, .36); s.basse('F', 18.4, 1.15, .34)
for i in range(9): s.coup(17.2 + i * .27, .5) if i % 2 == 0 else P('bat', claque(), 17.2 + i * .27, .28)
for k, (t, m) in enumerate(((18.15, 69), (18.35, 76), (18.55, 81))): P('fx', cloche(hz(m), .8), t, .24)
P('fx', balai(.55, 400, 8000), 19.08, .55)
t0 = 19.66; clac(1.6); s.impact(19.66, 1.35, 46, 120); P('fx', grondement(1.9, 24, 160, [(0, 1.6), (.5, .9), (1.9, 0)]), 19.66, 1.2)
P('fx', np.sin(2 * np.pi * 3900 * T(1.6)) * np.exp(-T(1.6) / .45), 19.72, .035); s.nappe('Dm', 20.2, 1.6, 700, .10)
for t in (20.4, 21.05): s.coeur(t, .40)
# 21,8 → 24,77 : la proie
P('fx', boum(1.0, 64), 21.93, .7); P('fx', passe(.5, 2600, 300), 21.8, .5); x = T(1.1); P('fx', np.sin(2 * np.pi * np.cumsum(900 - 560 * x + 60 * np.sin(2 * np.pi * 9 * x)) / S) * np.exp(-x / .5), 22.0, .14)
s.impact(22.43, .55, 70, 12)
for i in range(10): P('fx', cloche(hz((93, 96, 100, 98)[i % 4]), .35), 22.45 + i * .16, .085, (-.6, .6)[i % 2])
for j, a in enumerate(('Dm', 'F', 'G', 'A')):
    t = 22.2 + j * .64
    s.basse(a, t, .22, .28); s.coup(t, .42); P('bat', claque(), t + .32, .20)
    for i in range(4): P('mus', pluck(hz(ACC[a][(0, 2, 1, 3)[i]] + 12), .22), t + i * .16, .20, (-.5, .5)[i % 2])
P('fx', cloche(hz(86), .7), 23.25, .18)
# 24,77 → 31,23 : le sous-marin, les milliers de claquements, l'appli
P('fx', passe(1.2, 200, 1800), 24.6, .5); P('fx', grondement(6.6, 30, 130, [(0, .9), (4.2, .8), (4.5, .3), (6.6, .2)]), 24.77, .75)
for t in (24.95, 26.45, 27.95): P('fx', np.sin(2 * np.pi * 1180 * T(1.5)) * np.exp(-T(1.5) / .38) * env(int(1.5 * S), .004, .2), t, .17); P('fx', np.sin(2 * np.pi * 1180 * T(1.2)) * np.exp(-T(1.2) / .3), t + .42, .05, .5)
x = eclats(4.0, 900, (2500, 9000)); P('fx', x * np.interp(np.arange(len(x)) / S, (0, .8, 2.2, 4.0, 4.2), (.15, .3, 1, 1, .1))[:, None], 24.9, .50)
s.impact(26.70, .65, 60, 16)
for j, a in enumerate(('Dm', 'A#', 'F', 'G', 'Dm', 'F', 'A')):
    t = 24.77 + j * .92
    s.nappe(a, t, .94, 1300, .06); s.basse(a, t, .42, .28); s.basse(a, t + .46, .36, .24); s.coup(t, .46); P('bat', claque(), t + .46, .24)
    for i in range(4): P('mus', pluck(hz(ACC[a][(0, 2, 3, 1)[i]] + 12), .35), t + i * .23, .20, (-.5, .5)[i % 2])
s.appli(29.183)
# 31,23 → 34 : elle réarme, face à nous… et la boucle repart sur le tir
P('fx', balai(.4, 400, 3500), 30.9, .30); P('fx', boum(1.4, 56), 31.233, .7); s.nappe('F', 31.233, 1.3, 800, .09); s.nappe('A', 32.5, 1.5, 1300, .10)
for i in range(10): cran(32.2 + i * .125, 620 + 80 * i, .24 + .02 * i)
for t in (31.5, 32.2, 32.9, 33.5): s.coeur(t, .38)
s.impact(33.36, .5, 62, 14); P('fx', balai(1.2, 250, 5000), 32.8, .34)
s.finir('crevette', W)
