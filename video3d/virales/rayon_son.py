"""Le gratte-ciel qui a fait fondre une voiture : bruitages et musiques."""
from outil_son import *
s, D, P = debut('rayon'); F = s.fond
a = D['fond']; gronde(a, 2.3, [(0, .8), (2.3, 1.1)], 50, 260, .5); gresille(a, 2.3, [(0, .8), (2.3, 1.1)], .42, (1800, 8000)); ding(a + .02, 91, .12)
for t in (.25, .7, 1.15, 1.6, 2.0): goutte(a + t, .16); glou(a + t, .25, 8, .10)
a = D['forme']; va(a + .05, .65, 300, 2600, .5); ding(a + .64, 88, .16); va(a + .3, .5, 900, 2200, .15)
a = D['gare']; moteur(a, 1.2, [(0, 1), (.8, .7), (1.2, 0)], 78, .17); grince(a + .75, .40, 900, 1250, .12); pop(a + 1.38, .30); va(a + 1.68, .25, 500, 1500, .2); va(a + 2.0, .4, 900, 2600, .22)
for k in range(3): bim(a + 2.45 + .18 * k, 170, .14)
moteur(a + 1.0, 1.9, [(0, .2), (.8, .7), (1.9, .3)], 52, .10)
a = D['retour']; gresille(a, 1.9, [(0, .4), (1.9, .6)], .25, (2200, 8000)); goutte(a + .5, .16); goutte(a + .95, .16); grince(a + 1.0, .85, 330, 170, .12); chute(a + 1.93, .38, 900, 320, .12); plouf(a + 2.37, .5); bim(a + 2.37, 90, .6); va(a + 2.05, .3, 600, 2200, .3); pop(a + 2.1, .25)
a = D['tour']; va(a + .1, .4, 400, 1500, .28); grince(a + .6, .9, 150, 190, .06); gronde(a, 1.7, [(0, .2), (1.7, .7)], 35, 180, .5)
a = D['cuillere']; chute(a, .33, 1300, 500, .10); s.impact(a + .34, .7, 60, 30); clac(a + .34, 640, .50, 1.3); clac(a + .60, 820, .18); ding(a + .80, 93, .18)
a = D['rayons']; va(a + .1, .7, 500, 3400, .45); monte_(a + .7, 1.0, 200, 4200, .40); ding(a + 1.95, 88, .15); gronde(a + 1.4, 1.2, [(0, 0), (.7, 1.3), (1.2, 1)], 40, 240, .7); gresille(a + 1.6, 1.0, [(0, 0), (.5, 1), (1, 1)], .45, (1500, 8000))
a = D['oeuf']; clac(a + .22, 1900, .12, .2); debris(a + .24, .15, 14, .3, 900); chute(a + .30, .24, 900, 500, .08); bim(a + .55, 160, .35); gresille(a + .56, 1.67, [(0, 1.6), (.3, 1), (1.2, 1.1), (1.67, .8)], .60, (2200, 10000)); pop(a + .92, .32); va(a + .95, .25, 900, 2400, .2); pop(a + 1.5, .12)
a = D['attends']; grince(a + .02, .16, 500, 260, .14); va(a + .04, .2, 500, 1700, .3); clac(a + .97, 1500, .16, .3)
a = D['lames']; pop(a + .06, .3); va(a + 1.1, .45, 400, 1600, .2)
for k in range(9): clac(a + 1.62 + .07 * k, 620 + 60 * k, .17, .25)
chute(a + 1.7, .7, 900, 300, .07); ding(a + 2.3, 86, .14)
a = D['supprime']
for k in range(9): va(a + .08 + .09 * k, .12, 700, 2400, .16); ding(a + .60 + .09 * k, 93 + (k % 3) * 2, .10, .5); clac(a + .60 + .09 * k, 2100 + 90 * k, .10, .25)
va(a + .15, .3, 600, 1800, .25); gresille(a + 1.0, .62, [(0, 0), (.62, 1)], .35, (1800, 8000))
a = D['degres']; glou(a + .5, .7, 26, .14); ding(a + 1.15, 81, .12); vent(a + .2, 2.1, [(0, .3), (2.1, .3)], (400, 1400), .12); monte_(a + 2.4, 1.2, 160, 4800, .60); glou(a + 2.45, 1.1, 60, .20); gresille(a + 2.5, 1.5, [(0, 0), (1, 1.1), (1.5, .6)], .42, (1500, 8000)); pop(a + 3.62, .55); verre_casse(a + 3.62, .35, 40); plouf(a + 3.64, .5); pop(a + 2.5, .25)
a = D['vegas']; va(a + .05, .8, 400, 2000, .35); ding(a + .15, 84, .10); ding(a + .30, 88, .10); ding(a + .45, 91, .10); pop(a + .6, .2); monte_(a + 2.05, .5, 300, 4000, .35); ding(a + 2.58, 93, .18); gresille(a + 2.5, .7, [(0, 0), (.3, 1), (.7, 1)], .4, (1800, 8000)); clac(a + 2.66, 900, .16, .2)
a = D['piscine']; glou(a, 2.9, 50, .10); plouf(a + .05, .2); va(a + .3, 1.3, 300, 1500, .25); gresille(a + 1.7, 1.25, [(0, 0), (.3, 1.3), (1.25, .5)], .55, (2000, 9500)); s.impact(a + 2.29, .5, 70, 40); pop(a + 2.30, .5)
a = D['ajoute']; moteur(a + .6, 1.1, [(0, .5), (1.1, .3)], 110, .08)
for k in range(13): clac(a + .78 + .055 * k, 900 - 35 * k, .20, .3)
chute(a + .8, .8, 1000, 250, .09); ding(a + 1.55, 86, .15); pop(a + 1.45, .22)
a = D['calcul']; tique(a + .05, 9, .09, .30); va(a + .35, .55, 600, 3200, .3); ding(a + .97, 90, .18); pop(a + .95, .25)
a = D['toits']; va(a, .55, 400, 2600, .45); gresille(a + .5, 1.2, [(0, 0), (.2, 1.3), (1.2, .9)], .55, (1800, 9000)); grince(a + .80, .30, 700, 1100, .10); va(a + 1.12, .2, 900, 2400, .3); va(a + 1.32, .2, 900, 2400, .3)
a = D['nuages']; vent(a, 2.3, [(0, .2), (.8, 1), (2.3, .5)], (200, 1100), .40); chute(a + .7, .8, 800, 200, .10); pop(a + 1.1, .25); gronde(a, 1.2, [(0, .8), (1.2, 0)], 40, 220, .5)
a = D['passants']; gresille(a, 1.5, [(0, .6), (.7, 1.4), (1.5, .9)], .5, (1500, 8500)); gronde(a, 1.5, [(0, .5), (.7, 1.2), (1.5, .6)], 35, 220, .7); va(a + .62, .25, 500, 2200, .4); bim(a + .72, 80, .6); va(a + .70, .18, 300, 1200, .35)
a = D['pluie']; gresille(a, 2.28, [(0, .7), (2.28, .8)], .34, (900, 7000)); va(a + .12, .22, 250, 1400, .5); bim(a + .36, 120, .5); tonnerre(a + .02, .30)
for k in range(4): plouf(a + .72 + .50 * k, .16)
K = s.N / S
fin('rayon', plan=[
 (0, D['gare'], 'ice-flow', 62, -11, .01, .05),                                    # le rayon, la forme
 (D['gare'], D['retour'] + 2.37, 'onion-capers', 0, -13, .05, .03),                # Londres, tout va bien ; coupé net quand le rétroviseur tombe
 (D['tour'], D['oeuf'], 'ice-flow', 20, -12, .10, .05),                            # la tour, la cuillère, le rayon
 (D['oeuf'], D['attends'], 'merry-go', 0, -9, .02, .03),                           # l'œuf ; silence sur « Attends »
 (D['lames'], D['degres'] + 2.42, 'onion-capers', 24, -13, .05, .05),              # l'architecte, la tirelire, 36 degrés
 (D['degres'] + 2.42, D['vegas'], 'ice-flow', 70, -9, .05, .03),                   # le double
 (D['vegas'], D['piscine'] + 2.29, 'merry-go', 30, -11, .02, .03),                 # Las Vegas ; coupé quand les cheveux se dressent
 (D['ajoute'], D['passants'] + 1.5, 'ice-flow', 36, -12, .05, .10),                # les lames, le calcul, le danger
 (D['pluie'] + .05, K, 'onion-capers', 40, -6, .05, .15)])
