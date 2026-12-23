"""Version avec la musique calculée (style de Lituya), plus basse. La version sans musique : bugorski_son.py."""
import sys
from son import *
W = sys.argv[1]; s = Son(37.4); P = s.pose
def ligne50(d, f=50, g=1.):                                # ronflement électrique de la machine
    t = T(d); return sum(np.sin(2 * np.pi * f * k * t + k * k) * a for k, a in ((1, .8), (2, 1), (3, .5), (4, .6), (6, .35), (8, .2))) * (.85 + .15 * np.sin(2 * np.pi * 3.1 * t)) * g
def arc(d, g=1.): t = T(d); return (fil(bruit(d), 'band', (900, 8000)) * (rng.random(len(t)) > .35) * .6 + scie(100, d, 5200).mean(1) * .7) * g
def bip(t, f=988, g=.16, d=.11): P('fx', np.sin(2 * np.pi * f * T(d)) * env(int(d * S), .004, .02), t, g)
def alarme(t, g=.12): P('fx', (scie(440, .22, 2200).mean(1) + scie(554, .22, 2200).mean(1)) * env(int(.22 * S), .01, .04), t, g)
P('fx', ligne50(37.4) * np.interp(T(37.4), (0, 3, 5, 9.4, 9.5, 11, 11.1, 16, 16.4, 16.6, 19.9, 20.1, 23, 23.2, 30, 30.3, 33.4, 35.4, 35.6, 37.4), (1, .5, .45, .25, 1, 1, .5, .6, .2, 0, 0, .4, .3, .08, .08, .15, .05, .05, .7, 1)), 0, .085)
P('fx', grondement(37.4, 26, 120, [(0, .7), (5, .4), (9.5, 1), (13, .8), (16.5, .2), (20, .5), (23, .3), (30, .4), (35.5, .5), (37.4, .8)]), 0, .6)
# 0 → 5 : le faisceau traverse
s.impact(.38, 1.25, 52, 30); P('fx', arc(1.9) * np.exp(-T(1.9) / .75), .38, .40); P('fx', np.sin(2 * np.pi * np.cumsum(3200 * np.exp(-T(1.2) * 1.2) + 500) / S) * np.exp(-T(1.2) / .4), .38, .13)
s.nappe('Am', 0, 2.0, 800, .10); s.nappe('F', 2.0, 1.55, 900, .10)
for i in range(13): P('mus', pluck(hz((57, 60, 64, 60)[i % 4]), .35, 1300), .75 + i * .215, .22, (-.4, .4)[i % 2]); s.basse('Am' if i < 6 else 'F', .75 + i * .215, .15, .22)
P('fx', balai(.7, 300, 5000), 1.35, .25); s.impact(2.04, .75, 56, 24)
P('fx', balai(.6, 3000, 300, False), 3.42, .30)
for t in (3.6, 4.1, 4.55): s.coeur(t, .60)
s.accord('C', 4.1, .95, 3400, .060); s.basse('C', 4.1, .9, .32); s.impact(4.1, .6, 60, 30)
for k, m in enumerate((72, 76, 79, 84)): P('fx', cloche(hz(m), 1.5), 4.1 + .05 * k, .24, (-.4, .4)[k % 2])
# 5 → 11 : 1978, le tunnel
P('fx', passe(.7, 2600, 250), 4.72, .5); P('fx', metal(130, 2.2), 5.02, .45); s.impact(5.02, .55, 50, 0)
for j in range(9):
    t = 5.4 + j * .45; a = ('Am', 'Am', 'F', 'F', 'Dm', 'Dm', 'E', 'E', 'E')[j]
    s.basse(a, t, .30, .30); s.coup(t, .46); P('bat', charl(), t + .225, .32)
    P('fx', passe(.35, 700, 1400), t - .05, .16, (-.7, .7)[j % 2])                      # les aimants défilent
    for i in range(2): P('mus', pluck(hz((57, 64, 60, 65)[(j + 2 * i) % 4]), .24, 1300), t + i * .225, .22, (-.4, .4)[i])
for t in (6.3, 7.1, 8.4): P('fx', arc(.10), t, .18, .5)                                # les néons grésillent
P('fx', metal(720, .4), 8.88, .35); P('fx', tom(80), 8.88, .5)
P('fx', balai(.5, 200, 5000), 8.97, .4); s.impact(9.47, 1.0, 50, 0); P('fx', arc(.5) * np.exp(-T(.5) / .15), 9.47, .5)
for t in (9.55, 9.95, 10.35, 10.75): alarme(t); s.coup(t, .5)
s.nappe('E', 9.47, 1.55, 1500, .10); P('fx', balai(1.4, 200, 6000), 9.6, .40)
# 11 → 13,2 : dans le tube
P('fx', passe(1.2, 4000, 300), 10.7, .6); s.accord('Am', 11.0, 1.1, 4000, .055); s.accord('F', 12.1, 1.1, 4600, .055); s.basse('Am', 11.0, 1.05, .34); s.basse('F', 12.1, 1.05, .34)
for i in range(16): P('fx', passe(.16, 900 + 60 * i, 3200 + 120 * i), 11.0 + i * .135, .20 + .01 * i, (-.7, .7)[i % 2]); P('bat', charl(), 11.0 + i * .135, .30)
for i in range(4): s.coup(11.0 + i * .54, .55); P('bat', claque(), 11.27 + i * .54, .32)
P('fx', balai(2.3, 180, 7500), 10.95, .50); P('fx', cloche(hz(88), .9), 12.25, .25)
# 13,2 → 16 : au ralenti, à travers la tête
s.impact(13.2, .6, 44, 0); s.nappe('Dm', 13.2, 1.5, 800, .12); s.nappe('E', 14.65, 1.4, 1200, .12)
P('fx', arc(2.2) * np.linspace(.35, 1, int(2.2 * S)), 13.55, .13); x = T(2.3) / 2.3; P('fx', np.sin(2 * np.pi * np.cumsum(140 + 420 * x ** 1.6) / S) * (.6 + .4 * np.sin(2 * np.pi * 14 * T(2.3))) * x, 13.55, .14)
P('fx', boum(1.4, 48), 13.55, .8)
for t in (13.8, 14.5, 15.1, 15.5): s.coeur(t, .46)
P('fx', boum(1.0, 60), 15.65, .7); P('fx', passe(.35, 800, 5000), 15.62, .5); P('fx', balai(.55, 400, 9000), 16.0, .7)
# 16 → 19,95 : mille soleils, puis rien
s.impact(16.55, 1.35, 48, 130); P('fx', fil(bruit(1.9), 'band', (300, 5000)) * np.exp(-T(1.9) / .6), 16.55, .40)
s.accord('F', 16.55, 1.1, 5200, .080); s.accord('C', 17.65, 1.05, 5200, .075); s.basse('F', 16.55, 1.05, .36); s.basse('C', 17.65, 1.0, .34)
for i in range(12): P('fx', cloche(hz((76, 79, 84, 88, 91, 96)[i % 6]), .7), 16.75 + i * .10, .14, (-.6, .6)[i % 2])
P('fx', np.sin(2 * np.pi * 5200 * T(2.6)) * np.interp(T(2.6), (0, .2, 1.8, 2.6), (0, 1, .7, 0)), 17.3, .030)
P('fx', fil(boum(.5, 80), 'low', 400), 18.60, .5)                                     # la paupière
P('fx', cloche(hz(69), 1.4), 19.22, .20)
# 19,95 → 23 : la dose
P('fx', passe(.6, 400, 3000), 19.65, .4); s.nappe('Am', 19.95, 1.55, 900, .10); s.nappe('E', 21.5, 1.55, 1300, .10); s.basse('Am', 19.95, 1.5, .28); s.basse('E', 21.5, 1.5, .30)
t, p = 20.1, .16
while t < 22.9: P('fx', fil(bruit(.012), 'high', 2500) * np.exp(-T(.012) / .0018), t, .32 * rng.uniform(.6, 1.2), rng.uniform(-.4, .4)); t += rng.exponential(p); p = max(.010, p * .985)
x = T(1.35) / 1.35; P('fx', np.sin(2 * np.pi * np.cumsum(260 + 800 * x) / S) * np.sin(np.pi * x) ** .4, 20.9, .09)
for i in range(6): s.coup(20.0 + i * .5, .42)
s.impact(22.2, .95, 48, 20); P('fx', metal(170, 1.0), 22.2, .35)
# 23 → 26,2 : il se tait, son visage gonfle
s.nappe('Dm', 23.0, 1.6, 500, .12); P('fx', cloche(hz(65), 1.8), 23.35, .20); P('fx', cloche(hz(64), 1.8), 23.95, .18)
for t in (23.3, 23.95, 24.55, 25.05, 25.45, 25.8): s.coeur(t, .46)
s.nappe('A#', 24.55, 1.65, 1000, .12); s.basse('A#', 24.55, 1.6, .32); x = T(1.2) / 1.2; P('fx', np.sin(2 * np.pi * np.cumsum(90 + 90 * x + 6 * np.sin(2 * np.pi * 8 * T(1.2))) / S) * np.sin(np.pi * x) ** .5, 24.55, .28); P('fx', balai(1.1, 200, 2500), 24.55, .35)
# 26,2 → 30,1 : le cœur bat toujours ; la thèse
for i in range(5): t = 26.2 + (i + .41 - .02) / 1.35 * 1.0; bip(26.40 + i / 1.35) if 26.40 + i / 1.35 < 29.6 else None
s.nappe('Am', 26.2, 1.45, 700, .10); s.nappe('G', 27.65, .95, 1300, .10); s.basse('Am', 26.2, 1.4, .24); s.basse('G', 27.65, .9, .26)
P('fx', tom(75), 26.35, .7); P('fx', metal(150, .9), 26.35, .3); P('fx', cloche(hz(79), .9), 27.95, .24); P('fx', cloche(hz(84), .9), 28.02, .22)
P('fx', passe(.42, 2800, 400), 28.2, .45); s.impact(28.60, .9, 62, 70); P('fx', fil(bruit(.25), 'low', 1400) * np.exp(-T(.25) / .05), 28.60, .9)
s.accord('F', 28.6, .75, 4600, .070); s.accord('C', 29.35, .78, 4600, .070); s.basse('F', 28.6, .72, .34); s.basse('C', 29.35, .75, .34)
for k, m in enumerate((72, 76, 79, 84, 88)): P('fx', cloche(hz(m), 1.4), 28.62 + k * .06, .24, (-.4, .4)[k % 2])
# 30,1 → 35,5 : les années, l'appli
P('fx', passe(.7, 400, 3000), 29.8, .4)
for j, a in enumerate(('Am', 'F', 'C', 'G', 'Am', 'F')):
    t = 30.1 + j * .9
    s.nappe(a, t, .93, 1500, .065); s.basse(a, t, .42, .28); s.basse(a, t + .45, .36, .24); s.coup(t, .46); P('bat', claque(), t + .45, .26)
    for i in range(4): P('mus', pluck(hz(ACC[a][(0, 2, 3, 1)[i]] + 12), .38), t + i * .225, .22, (-.5, .5)[i % 2]); P('bat', charl(), t + .11 + i * .225, .26)
t, p = 30.65, .26
while t < 32.6: P('fx', fil(bruit(.03), 'band', (1500, 5000)) * np.exp(-T(.03) / .004), t, .45, (-.4, .4)[int(t * 10) % 2]); t += p; p = max(.05, p * .90)
P('fx', cloche(hz(81), .9), 32.62, .22); s.appli(33.45)
# 35,5 → 37,4 : la tête s'approche… et ça recommence
P('fx', boum(1.4, 54), 35.5, .7); s.nappe('F', 35.5, .95, 800, .10); s.nappe('E', 36.4, 1.05, 1200, .11)
for t in (35.7, 36.3, 36.8, 37.15): s.coeur(t, .42)
s.impact(36.97, .5, 62, 14); P('fx', balai(1.1, 250, 5500), 36.35, .36)
s.finir('bugorski', W, musique=.28, effets=.36, sortie=W + '/son_bugorski_epique.wav')
