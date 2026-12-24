"""Trou à travers la Terre : bruitages et fond musical discret (SM=1 : sans musique)."""
import sys
from son import *
W = sys.argv[1]; s = Son(58.0, 56.633, 2.500); P = s.pose
def vent(t, d, c, f=(180, 1500), g=.5):                    # l'air qui siffle, suivant une courbe de force
    x = fil(bruit(d), 'band', f); x = x / np.std(x) * .22; P('fx', x * np.interp(T(d)[:len(x)], *zip(*c)), t, g)
def rebond(t, f=300, g=.4): u = T(.28); P('fx', np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * u / .28)) / S) * np.exp(-u / .10), t, g)
def pop(t, g=.35): rebond(t, 520, g)
# 0 → 3,7 : il saute, il traverse, il ressort
rebond(.05, 260, .45); P('fx', balai(1.1, 350, 2600), .25, .45); vent(.7, 2.5, [(0, 0), (.6, 1), (1.9, 1), (2.5, 0)], g=.6); P('fx', passe(.8, 2600, 400), 2.75, .5); rebond(3.05, 330, .3)
# 3,7 → 7,7 : l'océan se vide dans le trou
P('fx', passe(.5, 500, 2600), 3.55, .4); P('fx', bulles(1.8, 20), 3.8, .08)
P('fx', grondement(2.5, 60, 1400, [(0, 0), (.35, 1), (2.0, 1.1), (2.5, 0)]), 5.45, 1.0); s.impact(5.75, .6, 52, 0); P('fx', bulles(1.8, 80), 5.8, .12); P('fx', balai(.7, 3000, 300, False), 6.0, .4)
# 7,7 → 10,6 : Espagne, Nouvelle-Zélande
P('fx', passe(.6, 700, 3000), 7.6, .4); pop(7.95); P('fx', passe(.9, 300, 2600), 8.85, .5); pop(9.72)
# 10,6 → 15,2 : la Terre tourne, il s'écrase
P('fx', grondement(3.4, 30, 160, [(0, 0), (.6, 1), (3.0, 1.2), (3.4, 0)]), 10.9, .7); pop(12.58, .25); pop(13.05, .22); vent(13.6, 1.15, [(0, 0), (.9, 1.2), (1.15, 0)])
s.impact(14.75, .9, 58, 0); P('fx', tom(120), 14.75, .8); P('fx', cailloux(.6, 60, .22), 14.77, .6)
for k in range(4): P('fx', cloche(1800 + 260 * k, .3), 14.92 + .07 * k, .10)
# 15,2 → 17,5 : la foreuse
u = T(1.75); P('fx', (np.sign(np.sin(2 * np.pi * (58 * u + 9 * u ** 2))) * .4 + fil(bruit(1.75), 'band', (300, 2400)) * .5) * env(len(u), .06, .12) * (.7 + .3 * np.sin(2 * np.pi * 17 * u)), 15.25, .28); P('fx', cailloux(1.6, 220, .22), 15.3, .7); P('fx', metal(420, .8), 16.98, .3)
# 17,5 → 22 : l'air freine, coincé
vent(17.4, 3.2, [(0, .3), (.8, 1.3), (2.2, .9), (3.2, .15)], g=.8)
for k in range(3): rebond(20.55 + .42 * k, 210 - 25 * k, .30 - .06 * k)
# 22 → 26,9 : l'aspirateur, puis 35 000 km/h
u = T(1.5); P('fx', (np.sin(2 * np.pi * np.cumsum(170 + 260 * np.clip(u / .5, 0, 1)) / S) * .3 + fil(bruit(1.5), 'band', (500, 4500)) * .45) * env(len(u), .12, .12), 22.0, .34); pop(23.42, .3)
P('fx', balai(3.2, 160, 6500), 23.55, .75); P('fx', grondement(3.2, 28, 220, [(0, .1), (2.6, 1.3), (3.1, 1.6), (3.2, 0)]), 23.6, 1.0)
for t in (24.25, 25.05, 25.85): P('fx', passe(.45, 900, 5000), t, .4); P('fx', tom(100), t + .2, .5)
s.impact(26.2, .8, 48, 0)
# 26,9 → 30,4 : la chaleur
P('fx', fil(bruit(3.3), 'band', (900, 7000)) * np.interp(T(3.3), (0, .3, 2.8, 3.3), (0, .22, .16, 0)), 27.0, .55); P('fx', grondement(3.3, 40, 300, [(0, 0), (.4, 1), (3, 1), (3.3, 0)]), 27.0, .7); P('fx', cailloux(3.0, 120, .10, 900), 27.1, .5)
# 30,4 → 37 : la combinaison ; au centre, le silence
P('fx', metal(700, .5), 30.6, .35); P('fx', metal(980, .5), 31.0, .35); P('fx', metal(1400, .8), 31.45, .4); P('fx', passe(.7, 2400, 250), 32.0, .45)
for k, m in enumerate((72, 76, 79, 84)): P('fx', cloche(hz(m), 2.4), 33.45 + .16 * k, .15, (-.4, .4)[k % 2])
s.coeur(33.0, .35); s.coeur(34.1, .30); s.coeur(35.2, .26); s.coeur(36.2, .3)
for t in (35.45, 35.75, 36.05, 36.35): pop(t, .13)
# 37 → 40,7 : il remonte, la sortie
P('fx', balai(3.2, 300, 4200), 37.0, .5); P('fx', grondement(3.4, 28, 170, [(0, .8), (2, .8), (3.4, .1)]), 37.0, .8); P('fx', cloche(hz(79), 1.4), 39.6, .2); P('fx', cloche(hz(84), 1.6), 39.75, .2)
# 40,7 → 46,3 : la glace, il retombe
vent(40.8, 5.4, [(0, .5), (3, .5), (5.4, .2)], (300, 900), .35); P('fx', cloche(2300, 1.0), 42.4, .10); P('fx', cloche(2700, 1.0), 42.75, .09)
u = T(1.35); P('fx', np.sin(2 * np.pi * np.cumsum(900 * np.exp(-u * 1.25)) / S) * env(len(u), .03, .2) * (1 + .15 * np.sin(2 * np.pi * 7 * u)), 45.0, .20)
# 46,3 → 52 : il jaillit au-dessus de la banquise
P('fx', balai(2.35, 150, 6000), 46.4, .8); P('fx', grondement(2.4, 28, 200, [(0, .2), (2.2, 1.5), (2.4, 0)]), 46.4, 1.0)
s.impact(48.77, 1.3, 46, 40); P('fx', cailloux(1.6, 260, .25), 48.77, 1.0); vent(49.0, 2.8, [(0, 0), (.5, .7), (2.3, .5), (2.8, 0)], g=.5); P('fx', cloche(hz(88), 1.4), 50.4, .14)
# 52 → 58 : la balançoire, et la boucle
for k, t in enumerate((52.1, 52.85, 53.6, 54.35)): P('fx', passe(.7, (400, 1800)[k % 2], (1800, 400)[k % 2]), t, .42)
for k, m in enumerate((72, 76, 79, 84)): P('fx', cloche(hz(m), 1.0), 52.25 + .09 * k, .17)
rebond(55.15, 300, .35); vent(55.0, 3.0, [(0, 0), (.6, .5), (3, .5)], g=.4); rebond(56.75, 210, .35); P('fx', balai(.5, 300, 1800), 57.5, .25)
# musique : légère, elle s'arrête au centre de la Terre
s.pause_appli('C G', 0.02)
F = s.fond
F(0, 14.72, 'C G Am F'); F(15.2, 23.3, 'Am F C G'); F(23.3, 26.85, 'Am E', 'tendu', .3); F(26.9, 32.5, 'Dm Am', 'tendu', .5); F(33.4, 37.0, 'C F', 'doux', .6, .8)
F(37.0, 40.72, 'F G', 'marche', .47); F(40.8, 45.0, 'Am Em', 'doux', .55); F(46.4, 48.7, 'E', 'tendu', .3, 1.1); F(48.77, 52.0, 'C G', 'marche', .45); F(52.05, 58.0, 'F G C G', 'marche', .5)
s.finir('terre', W, musique=.30, effets=.40)
