"""Lac Nyos : bruitages et fond musical discret (SM=1 : sans musique)."""
import sys
from son import *
W = sys.argv[1]; s = Son(60.0, 58.300, 2.700); P = s.pose
def pop(t, f=480, g=.35): u = T(.2); P('fx', np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * u / .2)) / S) * np.exp(-u / .06), t, g)
def souffle(t, d, g=.5, f=(90, 700)): x = fil(bruit(d), 'band', f); P('fx', x / np.std(x) * .22 * np.interp(T(d)[:len(x)], (0, .35 * d, .8 * d, d), (0, 1, .8, 0)), t, g)
def jet(t, d, c, g=.6): x = fil(bruit(d), 'band', (250, 5000)); P('fx', x / np.std(x) * .18 * np.interp(T(d)[:len(x)], *zip(*c)), t, g)
def grillons(t, d, g=.05):
    u = T(d); P('fx', np.sin(2 * np.pi * 4300 * u) * (np.sin(2 * np.pi * 21 * u) > .2) * (np.sin(2 * np.pi * 1.15 * u) > -.1) * env(len(u), .3, .3), t, g, .4)
# 0 → 4,7 : le lac explose, le gaz dévale
s.impact(.02, 1.3, 46, 0); jet(0, 2.6, [(0, 1.6), (.8, 1), (2.6, 0)], .8); P('fx', cailloux(1.2, 90, .14), .1, .5); P('fx', grondement(4.6, 26, 170, [(0, 1.4), (1.5, .9), (4.6, .4)]), 0, 1.0); souffle(1.2, 3.4, .6)
# 4,7 → 11,2 : le volcan, le gaz, le soda
P('fx', passe(.7, 2200, 350), 4.45, .4); P('fx', cloche(900, 1.0), 5.0, .10); P('fx', balai(1.1, 1800, 200, False), 6.9, .4); P('fx', grondement(2.9, 28, 240, [(0, 0), (.6, 1.3), (2.6, 1), (2.9, 0)]), 7.4, 1.0); P('fx', bulles(2.6, 70), 7.7, .12)
pop(10.02, 520, .3); P('fx', fil(bruit(1.1), 'high', 3500) * np.exp(-T(1.1) / .5), 10.05, .10); P('fx', bulles(1.1, 70), 10.05, .14)
# 11,2 → 19 : l'eau appuie, le gaz s'accumule, la bouteille
P('fx', passe(.5, 400, 1800), 11.1, .3); P('fx', grondement(5.3, 30, 200, [(0, .5), (5.3, .6)]), 11.25, .6)
for t in (11.85, 12.3, 12.75): P('fx', tom(72), t, .55)
for k in range(9): P('fx', bulles(.35, 6 + 4 * k), 14.7 + .22 * k, .07 + .008 * k)
for k in range(9): P('fx', passe(.18, (700, 1500)[k % 2], (1500, 700)[k % 2]), 16.85 + .21 * k, .30 + .03 * k); P('fx', bulles(.2, 14), 16.9 + .21 * k, .10)
# 19 → 24,6 : la nuit, l'éboulement, les bulles
grillons(19.0, 2.2); P('fx', cailloux(1.9, 200, .30, 220), 20.1, 1.0); P('fx', grondement(1.9, 28, 200, [(0, .1), (1.0, 1.4), (1.9, .2)]), 20.1, 1.0); s.impact(20.95, .6, 52, 0); P('fx', bulles(.8, 40), 21.0, .14)
pop(22.1, 300, .4)
for k in range(12): P('fx', bulles(.25, 3 + 5 * k), 22.4 + .19 * k, .08 + .012 * k)
P('fx', balai(2.4, 120, 4500), 22.2, .65)
# 24,6 → 27,2 : l'explosion
s.impact(24.65, 1.5, 44, 0); jet(24.62, 2.7, [(0, 1.8), (1, 1.3), (2.4, .7), (2.7, 0)], .9); P('fx', grondement(2.8, 26, 180, [(0, 1.8), (1.4, 1), (2.8, .3)]), 24.62, 1.1); P('fx', cailloux(1.8, 120, .14), 25.2, .5)
# 27,2 → 37,7 : le gaz coule, tout s'éteint
souffle(27.3, 5.8, .75, (60, 480)); P('fx', grondement(8.8, 26, 110, [(0, .4), (4, 1), (8.0, .9), (8.8, 0)]), 27.3, .8); grillons(27.3, 1.7, .035); souffle(33.0, 3.2, .8, (70, 520))
for t in (28.2, 29.3, 30.4, 31.5, 32.6, 33.7, 34.8, 35.6): s.coeur(t, .30)
u = T(1.0); P('fx', fil(bruit(1.0), 'band', (400, 2600)) * np.exp(-u / .22) * np.minimum(1, u / .05), 37.05, .16); P('fx', cloche(420, 1.4), 37.1, .10)
# 37,7 → 47,5 : il se recharge ; le tuyau
P('fx', passe(.5, 400, 1800), 37.6, .3); pop(39.8, 260, .3); P('fx', bulles(1.6, 50), 39.9, .12); P('fx', grondement(1.7, 30, 200, [(0, 0), (.5, .9), (1.7, .1)]), 39.7, .7)
P('fx', metal(520, .4), 41.75, .22); P('fx', balai(1.5, 1600, 220, False), 43.5, .35)
for k in range(8): P('fx', metal(900 - 50 * k, .12), 43.6 + .17 * k, .16)
P('fx', cloche(300, .8), 44.95, .15); u = T(1.45); P('fx', np.sign(np.sin(2 * np.pi * 47 * u)) * env(len(u), .06, .10) * (.5 + .5 * np.sin(2 * np.pi * 9 * u)), 45.42, .14); P('fx', metal(300, .3), 46.87, .4); P('fx', bulles(1.2, 40), 45.9, .10)
# 47,5 → 53,9 : la fontaine
P('fx', balai(.5, 250, 3500), 47.1, .4); s.impact(47.55, .7, 54, 0); jet(47.5, 6.4, [(0, 1.2), (.8, 1.0), (4.0, .7), (6.0, .5), (6.4, 0)], .8)
for k, m in enumerate((72, 76, 79)): P('fx', cloche(hz(m), 1.2), 48.0 + .10 * k, .14)
# 53,9 → 60 : le lac Kivu, puis ça gronde
P('fx', passe(.8, 1800, 350), 53.7, .35); s.impact(55.9, .45, 50, 0); P('fx', grondement(4.6, 26, 140, [(0, .1), (2.4, .8), (4.0, 1.4), (4.6, 1.6)]), 55.4, 1.0); P('fx', bulles(1.6, 90), 58.3, .14); P('fx', balai(1.5, 120, 4200), 58.5, .6)
s.pause_appli('F G', 0.2)
F = s.fond
F(1.2, 4.65, 'Am', 'tendu', .5); F(4.7, 16.7, 'Am F C G Dm E', 'marche', .5); F(16.7, 19.0, 'E', 'tendu', .3); F(22.0, 24.55, 'E', 'tendu', .26, 1.1)
F(27.25, 37.0, 'Am F Dm E', 'doux', .61, 1.1); F(37.8, 47.45, 'F G Am Am C', 'marche', .5); F(47.55, 53.9, 'C G F', 'marche', .5); F(54.0, 58.3, 'Am E', 'tendu', .5)
s.finir('nyos', W, musique=.30, effets=.40)
