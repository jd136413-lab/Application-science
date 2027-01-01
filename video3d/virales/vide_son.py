"""14 secondes dans le vide : bruitages et fond musical discret (SM=1 : sans musique)."""
import sys
from son import *
W = sys.argv[1]; s = Son(59.0, 57.867, 2.500); P = s.pose
def fuite(t, d, c, g=.5):                                  # l'air qui s'échappe
    x = fil(bruit(d), 'high', 1800); P('fx', x * np.interp(T(d)[:len(x)], *zip(*c)), t, .22 * g)
def tic(t, g=.3): P('fx', fil(bruit(.03), 'band', (1800, 6000)) * np.exp(-T(.03) / .004), t, g); P('fx', metal(1900, .08), t, g * .35)
def pop(t, f=480, g=.35): u = T(.2); P('fx', np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * u / .2)) / S) * np.exp(-u / .06), t, g)
def alarme(t, d, g=.10):
    for k in range(int(d / .5)): u = T(.2); P('fx', np.sin(2 * np.pi * (880 if k % 2 else 660) * u) * env(len(u), .01, .06), t + k * .5, g)
def ebull(t, d, n, g): P('fx', bulles(d, n), t, g); P('fx', grondement(d, 120, 900, [(0, 0), (.2, 1), (d - .15, 1), (d, 0)]), t, g * 1.2)
# 0 → 3,5 : la combinaison lâche, le chrono démarre
s.impact(.02, .7, 62, 0); P('fx', metal(320, .9), .03, .4); fuite(0, 3.4, [(0, 1.6), (.8, 1.1), (3.4, .35)]); alarme(.3, 1.4)
for k in range(4): tic(1.9 + .42 * k, .4)
# 3,5 → 9 : la chambre se vide
P('fx', passe(.6, 2500, 400), 3.3, .4); P('fx', metal(180, 1.2), 3.55, .3)
u = T(4.0); P('fx', (np.sin(2 * np.pi * 96 * u) * .35 + np.sin(2 * np.pi * 144 * u) * .2 + fil(bruit(4.0), 'band', (200, 1300)) * .3) * np.interp(u, (0, .4, 3.4, 4), (0, 1, .5, 0)), 5.1, .30); pop(5.3, 300, .2); P('fx', cloche(1500, .8), 8.75, .14)
# 9 → 12,4 : le tuyau se détache
P('fx', metal(760, .4), 9.95, .22); P('fx', balai(.6, 300, 2500), 9.85, .3); s.impact(10.44, 1.0, 58, 0); P('fx', metal(420, .8), 10.44, .5); fuite(10.44, 2.0, [(0, 2.0), (.6, 1.3), (2.0, .3)], .7)
for t in (10.9, 11.4, 11.9, 12.35, 12.85, 13.35, 16.45): tic(t)
# 12,4 → 20 : exploser ? non. geler ? non plus.
u = T(1.5); P('fx', np.sin(2 * np.pi * np.cumsum(90 + 190 * (u / 1.5) ** 1.5 + 14 * np.sin(2 * np.pi * 11 * u)) / S) * env(len(u), .1, .05), 12.5, .28); P('fx', balai(1.5, 200, 1500), 12.5, .3)
pop(14.09, 700, .45); fuite(14.1, .7, [(0, 1.5), (.7, 0)], .7)
P('fx', eclats(1.0, 70, (2500, 8000)), 15.98, .45); P('fx', cloche(2600, 1.0), 16.1, .12); P('fx', cailloux(.7, 90, .22, 900), 17.08, .8); P('fx', eclats(.6, 50, (2200, 6000)), 17.08, .5); P('fx', tom(130), 17.08, .5)
P('fx', grondement(2.3, 60, 420, [(0, 0), (.4, .7), (2, .7), (2.3, 0)]), 17.8, .45); [tic(t, .22) for t in (18.0, 18.6, 19.2, 19.8)]
# 20,1 → 25,3 : l'air appuie, le couvercle
P('fx', passe(.6, 400, 2600), 20.0, .4); P('fx', cailloux(1.4, 90, .10, 700), 20.3, .4)
for t in (21.75, 22.15, 22.55): P('fx', tom(85), t, .55)
ebull(23.3, 1.9, 40, .10); P('fx', tom(140), 23.95, .6); P('fx', metal(520, .5), 23.95, .25)
# 25,3 → 33 : l'Everest, puis la chaleur du corps, la salive
P('fx', passe(.7, 400, 2200), 25.1, .45); x = fil(bruit(2.6), 'band', (250, 1100)); P('fx', x / np.std(x) * .2 * np.interp(T(2.6)[:len(x)], (0, .4, 2.2, 2.6), (0, 1, .9, 0)), 25.3, .4)
ebull(26.2, 1.6, 70, .15); P('fx', passe(.4, 2200, 500), 27.7, .3); ebull(28.5, 1.6, 90, .17)
s.impact(30.3, .4, 64, 0); ebull(31.2, 1.8, 170, .22); P('fx', eclats(1.6, 40, (3000, 7500)), 31.3, .16)
for t in (30.7, 31.3, 31.9, 32.5): tic(t, .24)
# 33 → 41,6 : le sang, les poumons, le cerveau
P('fx', balai(.4, 300, 2000), 32.8, .3)
for k in range(9): s.coeur(33.15 + .86 * k - .012 * k * k * -1, .52 - .035 * k)
P('fx', bulles(3.4, 34), 36.6, .06); P('fx', grondement(3.8, 30, 130, [(0, 0), (.6, .7), (3.4, .9), (3.8, 0)]), 36.4, .7)
u = T(1.15); P('fx', np.sin(2 * np.pi * np.cumsum(420 * np.exp(-u * 2.1)) / S) * env(len(u), .02, .25), 40.25, .26); P('fx', metal(260, .5), 40.35, .2)
# 41,6 → 43,7 : 14 secondes. Il s'effondre.
P('fx', cloche(1760, 1.6), 41.72, .26); s.impact(43.27, .9, 50, 0); P('fx', tom(75), 43.27, .8)
# 43,7 → 48,9 : les vannes, l'air revient, 87 s
for k in range(5): P('fx', metal(300 + 40 * k, .18), 43.85 + .15 * k, .24)
P('fx', balai(1.8, 250, 5200), 44.3, .55); fuite(44.5, 2.8, [(0, 0), (.6, 1.1), (1.9, .7), (2.8, 0)], .7)
for k in range(12): tic(46.4 + .13 * k, .20)
s.coeur(46.7, .32); s.coeur(47.5, .42); P('fx', cloche(hz(84), 1.6), 47.75, .22); P('fx', cloche(hz(91), 1.6), 47.87, .20)
# 48,9 → 52,6 : l'oreille, le déjeuner
pop(49.35, 420, .3); u = T(1.0); P('fx', np.sin(2 * np.pi * 3100 * u) * env(len(u), .05, .6), 50.0, .035)
P('fx', passe(.4, 500, 2200), 51.0, .3); P('fx', metal(1650, .5), 51.35, .22); P('fx', cailloux(.25, 26, .2, 1200), 51.95, .5); P('fx', cailloux(.25, 26, .2, 1200), 52.25, .4)
# 52,6 → 59 : le souvenir pétille ; le tuyau ; la boucle
ebull(54.2, 1.7, 150, .18); P('fx', eclats(1.6, 46, (3000, 8000)), 54.2, .18)
P('fx', balai(.5, 300, 1800), 55.9, .3); P('fx', metal(640, .4), 57.0, .28); P('fx', metal(520, .3), 57.9, .24); P('fx', balai(.9, 250, 4200), 58.1, .42)
s.pause_appli('C G', 0.02)
F = s.fond
F(1.85, 3.45, 'Am', 'tendu', .4); F(3.5, 9.9, 'Am F C G', 'marche', .5); F(10.5, 15.95, 'Am E', 'tendu', .46); F(16.0, 20.1, 'Dm Am', 'tendu', .5)
F(20.15, 30.2, 'F G Am Am F G', 'marche', .5); F(30.25, 36.3, 'Dm E', 'tendu', .43, 1.1); F(36.35, 41.5, 'Am F E', 'doux', .43)
F(43.7, 48.85, 'F G C', 'marche', .43); F(48.9, 56.0, 'C G Am F', 'marche', .5); F(56.05, 59.0, 'Am E', 'tendu', .5)
s.finir('vide', W, musique=.30, effets=.40)
