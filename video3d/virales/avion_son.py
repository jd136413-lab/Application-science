"""L'avion espion qui fuit."""
from outil_son import *
s, D, P = debut('avion'); F = s.fond
def gouttes(a, b, pas=.31, g=.15):
    for k in range(int((b - a) / pas)): goutte(a + k * pas + .05 * (k % 3), g * (1, .7, .85)[k % 3])
def reacteurs(t, d, c, g=.9): gronde(t, d, c, 40, 900, g); gronde(t, d, c, 28, 130, .8 * g)
a = D['fuite']; gouttes(a + .05, a + 3.4, .24, .20); clac(a + .25, 480, .2); rebond(a + 2.0, 260, .35)
a = D['rapide']; s.impact(a + .02, .5, 48, 0); reacteurs(a, 4.6, [(0, 1.2), (1, .9), (4.6, .8)]); va(a + .0, .8, 3800, 500, .8); va(a + 2.3, .9, 700, 4200, .5)
a = D['chauffe']; reacteurs(a, 6.2, [(0, .5), (6.2, .7)], .6); P('fx', bulles(2.2, 120), a + .3, .07); monte_(a + .4, 1.9, 300, 3600, .4); gresille(a + 3.2, 3.0, [(0, 0), (.8, .9), (3, .7)], .5, (900, 7000)); gronde(a + 3.2, 3.0, [(0, 0), (1.2, 1.2), (3, .6)], 30, 240, .8)
a = D['titane']; gresille(a, 2.9, [(0, .6), (2.9, .5)], .4, (600, 5000)); chute(a + .5, .9, 620, 220, .13); grince(a + .5, .8, 200, 110, .09); va(a + 1.33, .3, 600, 3000, .5); clac(a + 1.58, 680, .5, 1.1); notes(a + 1.95, (76, 79, 84), .08, .14)
a = D['allonge']; reacteurs(a, 4.1, [(0, .5), (4.1, .5)], .5); grince(a + 1.35, 1.5, 120, 300, .15); ding(a + 2.95, 86, .15)
a = D['fentes']; grince(a + .3, 1.2, 180, 700, .17); clac(a + .6, 300, .35, .5); clac(a + .9, 360, .4, .5); clac(a + 1.25, 250, .5, .6); s.impact(a + 1.4, .4, 60, 0); va(a + 1.9, .3, 600, 2600, .4); clac(a + 1.98, 820, .25); notes(a + 2.2, (72, 79), .12, .12); gouttes(a + 2.5, a + 4.0, .4, .10)
a = D['reservoir']; va(a + .1, .7, 2200, 500, .4); glou(a + .7, 2.3, 34, .22); va(a + 2.7, .6, 500, 2400, .35); goutte(a + 3.72, .3); bim(a + 3.76, 220, .35); rebond(a + 3.95, 240, .35)
a = D['allumette']; gresille(a, .5, [(0, 1.2), (.5, .2)], .8, (1500, 9000)); va(a + .6, .8, 700, 2400, .5); chute(a + .7, 1.1, 1300, 420, .15); rebond(a + .25, 460, .35)
a = D['eteint']; goutte(a + .42, .35); gresille(a + .42, .9, [(0, 1.3), (.25, .7), (.9, 0)], 1.0); glou(a + .5, .5, 14, .16); P('fx', cloche(hz(67), .5), a + 1.5, .10); P('fx', cloche(hz(62), .7), a + 1.68, .10)
a = D['demarre']; va(a + .1, .6, 1600, 400, .35); tique(a + .9, 4, .22, .15); goutte(a + 1.95, .2); s.impact(a + 2.15, .6, 70, 0); gronde(a + 2.15, 1.7, [(0, 1.6), (.4, 1), (1.7, .7)], 80, 1400, .8); rebond(a + 2.35, 420, .3)
a = D['verte']; gronde(a + .05, 1.85, [(0, 1), (.5, 1), (.9, 2), (1.85, 1.2)], 40, 1100, 1.0); s.impact(a + .62, .8, 46, 0); monte_(a + .6, 1.2, 250, 5000, .6)
a = D['referme']; reacteurs(a, 3.8, [(0, .4), (2, .9), (3.8, .7)], .6); gouttes(a, a + 1.4, .22, .12); grince(a + .8, 1.5, 140, 320, .15); clac(a + 2.25, 260, .6); bim(a + 2.3, 80, .9); notes(a + 2.6, (72, 76, 79), .09, .13)
a = D['missiles']; bips(a + .1, 9, .22, 1900, .09); reacteurs(a, 3.9, [(0, .6), (2.3, .8), (2.8, 1.8), (3.9, 1)], .8)
for t in (.2, .7, 1.1, 1.6): va(a + t, .7, 800, 3600, .4)
s.impact(a + 2.38, .8, 44, 0); monte_(a + 2.3, 1.3, 300, 6000, .6)
a = D['aucun']
for t, g in ((.1, .7), (.45, .5), (.85, .45)): s.impact(a + t, g, 50, 0)
ding(a + 1.2, 88, .16)
a = D['atlantique']; monte_(a, 2.3, 300, 3400, .4); notes(a + .1, (67, 72), .1, .14); notes(a + 2.25, (79, 84, 88), .08, .16)
a = D['atterrit']; va(a, 1.1, 3200, 400, .6); grince(a + .10, .25, 900, 700, .16); bim(a + .1, 80, .7); vent(a + .1, 1.4, [(0, 0), (.3, 1), (1.4, 0)], (200, 1800), .6); grince(a + 1.4, 1.1, 300, 130, .12); gresille(a + 1.2, 1.5, [(0, .6), (1.5, 0)], .35)
a = D['refuit']; goutte(a + .25, .32); rebond(a + .55, 230, .4); gouttes(a + .7, a + 1.5, .22, .18)
K = s.N / S
fin('avion', plan=[
 (0, D['rapide'] - .02, 'spy-glass', 16, -12, .02, .03),                           # l'espion qui fuit
 (D['rapide'] + .1, D['chauffe'] + .2, 'movement-proposition', 16, -11, .05, .4),  # la vitesse
 (D['chauffe'], D['allumette'], 'spy-glass', 48, -15, .5, .1),                     # l'explication : jazz d'espion, tout bas
 (D['allumette'], D['eteint'] + .42, 'hidden-agenda', 76, -10, .05, .03),          # l'allumette tombe… plouf
 (D['demarre'], D['demarre'] + 2.14, 'spy-glass', 56, -14, .3, .03),              # comment démarrer ?
 (D['verte'] + .62, D['aucun'] + .08, 'movement-proposition', 117, -10, .03, .05), # il décolle, il accélère, les missiles
 (D['aucun'] + 1.15, D['atterrit'], 'carefree', 0, -11, .02, .1),                  # aucun ne l'a touché
 (D['atterrit'], D['refuit'] + .25, 'spy-glass', 140, -14, .2, .03),               # il atterrit, il refroidit
 (D['refuit'] + .5, K, 'spy-glass', 16, -8, .02, .15)])
