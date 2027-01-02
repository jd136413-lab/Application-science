"""Tomber dans un trou noir : bruitages et musiques."""
from outil_son import *
s, D, P = debut('trounoir'); F = s.fond
def etire(t, d=.5, g=.16): grince(t, d, 180, 620, g); rebond(t + d * .8, 260, .40)                    # la pâte qui s'étire
a = D['spaghetti']; gronde(a, 3.07, [(0, .9), (1.7, 1.1), (2.1, 1.7), (3.07, 1.0)], 28, 190, .85); vent(a, 3.05, [(0, .5), (1.8, .8), (3.05, 1.1)], (200, 1600), .42); va(a + .02, .6, 500, 2400, .45); etire(a + 1.70, .55, .18); s.impact(a + 2.0, .55, 48, 30)
a = D['minuscule']; pop(a + .12, .30); va(a + .1, .5, 300, 1100, .22); gresille(a + .2, 2.5, [(0, .4), (2.5, .5)], .16, (1200, 6000)); rebond(a + .74, 460, .28); ding(a + 1.5, 86, .12); pop(a + 1.5, .28)
a = D['pieds']; vent(a, 2.4, [(0, .4), (1, .8), (2.4, .8)], (200, 1500), .36); pop(a + .25, .30); etire(a + .80, .40, .15); bim(a + 1.0, 80, .65); pop(a + 1.85, .22)
a = D['nouille']; etire(a + .40, .42, .17); rebond(a + .95, 200, .45); rebond(a + 1.15, 240, .25); chute(a + .5, .8, 900, 260, .10); gronde(a, 2.7, [(0, .6), (1, 1.1), (2.7, .8)], 28, 180, .7); pop(a + 1.55, .28); tique(a + 1.3, 5, .07, .15)
a = D['vise']; va(a + .4, .6, 400, 2000, .40); ding(a + .3, 88, .09); ding(a + 1.0, 91, .08); monte_(a + 1.0, 1.2, 200, 2800, .38)
a = D['geant']; grince(a + .25, .9, 150, 90, .10); clac(a + 1.16, 240, .35)
for k in range(16): clac(a + .02 + .07 * k, 900 + 90 * (k * 7 % 5), .07, .25); debris(a + .02 + .07 * k, .09, 5, .22, 800)
ding(a + 1.18, 84, .15)
a = D['bord']; chute(a + .02, .72, 1300, 420, .12); vent(a, 1.3, [(0, 1), (.7, .8), (1.3, 0)], (250, 1900), .42); goutte(a + 1.28, .16); rebond(a + 1.42, 420, .18); pop(a + 2.5, .20)
a = D['pareil']; va(a, .7, 250, 900, .18); glou(a + .35, .5, 12, .10); pop(a + 1.32, .32); pop(a + 1.92, .32); ding(a + 2.35, 84, .14)
a = D['hublot']; moteur(a, 1.2, [(0, .35), (1.2, 0)], 60, .08); bips(a + .15, 2, .14, 1300, .05); chute(a + .9, 2.1, 760, 130, .12); gronde(a + 1.9, 2.5, [(0, 0), (1.1, 1.2), (2.5, .7)], 26, 130, .8); s.coeur(a + 2.05, .45); s.coeur(a + 2.95, .55); debris(a + 3.5, .45, 22, .35, 900); s.coeur(a + 3.8, .40)
a = D['doute']; rebond(a + .05, 380, .22); tique(a + .35, 3, .16, .14); pop(a + 1.05, .25); pop(a + 1.55, .25)
a = D['lumiere']; bim(a + .05, 90, .35); ding(a + 1.1, 79, .07, 1.8); ding(a + 1.5, 76, .07, 1.8); ding(a + 1.95, 72, .08, 2.0); monte_(a + .9, 1.5, 200, 1200, .16)
a = D['demitour']; va(a + .2, .45, 500, 2600, .45); gronde(a + .95, 1.55, [(0, 0), (.12, 1.8), (1.55, 1.6)], 32, 420, 1.0); gresille(a + .95, 1.55, [(0, 0), (.1, 1), (1.55, .8)], .42, (500, 6500)); bim(a + 1.0, 65, .8); vent(a, 2.5, [(0, .4), (1, .6), (2.5, 1)], (250, 2000), .35)
a = D['tombe']; clac(a + .55, 1900, .22, .25); tique(a + .55, 1, .1, .4); bips(a + .60, 1, .1, 900, .04); chute(a + 1.35, .75, 1500, 260, .16); rebond(a + 2.0, 170, .35)
a = D['futur']; rebond(a + .10, 260, .35); bim(a + .2, 120, .35); P('fx', fil(bruit(.45), 'band', (250, 3500)) * np.exp(-T(.45) / .10), a + 1.12, .85); pop(a + 1.12, .35); rebond(a + 1.45, 200, .35); tique(a + 1.5, 7, .14, .26)
def sonne(t, d, g):
    for k in range(int(d / .055)): P('fx', cloche((2350, 2800)[k % 2], .30), t + k * .055, g)
sonne(a + 2.42, .55, .050)
a = D['demain']; sonne(a + .02, 1.7, .030); gronde(a, 1.9, [(0, .7), (1.9, 1.4)], 30, 210, .7)
for k in range(10): bim(a + .05 + .182 * k, 150, .20); clac(a + .05 + .182 * k, 500, .05, .15)
a = D['minute']; tique(a + .03, 15, .18, .40); gronde(a + 1.2, 1.9, [(0, 0), (1.9, 1)], 28, 150, .6); grince(a + .5, 1.6, 200, 330, .05); ding(a + 2.80, 91, .22)
a = D['echappe']; P('fx', fil(bruit(.5), 'band', (400, 2200)) * np.sin(np.pi * T(.5) / .5), a + .12, .22); clac(a + .72, 1500, .10, .5); va(a + .8, .4, 300, 900, .16); s.impact(a + 1.58, .8, 50, 20); clac(a + 1.72, 1250, .35, 1.4); clac(a + 1.73, 1870, .22, 1.2); etire(a + 2.1, .45, .12)
a = D['dixieme']; clac(a + .02, 1100, .25, 1.0); etire(a + .42, .30, .20); rebond(a + .78, 160, .55); rebond(a + 1.0, 210, .30); P('fx', fil(bruit(.3), 'band', (250, 2600)) * np.exp(-T(.3) / .07), a + .70, .8); va(a + .6, .9, 700, 2200, .30); va(a + 1.3, .8, 600, 1900, .20); ding(a + .80, 88, .14)
K = s.N / S
fin('trounoir', plan=[
 (0, D['vise'], 'rynos-theme', 31, -11, .02, .05),                                 # la chute : pieds, tête, nouille
 (D['vise'], D['bord'] + .72, 'lightless-dawn', 170, -13, .05, .03),               # la galaxie, le géant ; coupé net au passage du bord…
 (D['bord'] + 1.27, D['hublot'] + 1.05, 'cheery-monday', 0, -11, .02, .25),        # … et rien : tout va bien
 (D['hublot'] + 1.05, D['demitour'], 'lightless-dawn', 176, -12, .3, .05),         # les amis le voient se figer
 (D['demitour'], D['echappe'], 'rynos-theme', 122, -11, .02, .04),                 # moteurs, la lumière qui tombe, demain, la minute
 (D['echappe'], D['echappe'] + 1.56, 'cheery-monday', 19, -9, .02, .03),           # ouf… coupé net par « Non »
 (D['dixieme'] + .62, K, 'cheery-monday', 38, -5, .02, .15)])
