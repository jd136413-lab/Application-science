"""L'ascenseur spatial."""
from outil_son import *
s, D, P = debut('ascenseur'); F = s.fond
a = D['crochet']; va(a, .4, 600, 2600, .4); clac(a + .38, 540, .55, 1.0); bim(a + .38, 120, .6); notes(a + .9, (72, 76, 79, 84), .09, .15); va(a + 1.7, .8, 300, 1800, .35)
a = D['arrache']; va(a + .1, .9, 500, 3800, .5); grince(a + 1.5, .6, 200, 640, .14); s.impact(a + 2.1, .9, 50, 0); debris(a + 2.12, 1.1, 190, .8); monte_(a + 2.1, 1.1, 300, 4200, .4); chute(a + 2.3, .9, 500, 1300, .12)
a = D['haut']; monte_(a, 2.6, 160, 3000, .5); notes(a + 4.0, (79, 83, 86), .10, .15, 1.8)
a = D['deroule']; moteur(a + .1, 2.2, [(0, 0), (.2, .7), (2, .8), (2.2, 0)], 52, .25); va(a + .3, 1.6, 2600, 500, .35); clac(a + 1.55, 210, .4)
a = D['casse']; grince(a + .2, 1.5, 130, 420, .16); gronde(a, 2.0, [(0, .3), (1.7, 1.2), (2, 0)], 30, 200, .7); clac(a + 1.82, 330, .8); s.impact(a + 1.82, .6, 60, 0); va(a + 1.9, .5, 3500, 400, .5)
a = D['nano']; va(a + .1, .6, 400, 4200, .4); notes(a + .8, (72, 79, 84, 88, 91), .12, .11, 1.6); P('fx', cloche(hz(96), 2), a + 1.9, .07)
a = D['tire']; grince(a + .6, 1.0, 110, 200, .15); gronde(a + 1.0, 2.1, [(0, 0), (1.2, 1.2), (2.1, .2)], 28, 170, .8); chute(a + 1.1, 1.3, 900, 260, .14)
a = D['contre']; moteur(a + .1, 1.6, [(0, 0), (.2, .6), (1.6, 0)], 60, .2); va(a + .6, .8, 500, 2200, .35); clac(a + 2.2, 240, .5); bim(a + 2.2, 70, .8)
a = D['echelle']; monte_(a, 1.9, 200, 3600, .4); tique(a + .1, 12, .13, .10); notes(a + 2.3, (67, 72, 76, 79), .12, .13, 1.8)
a = D['fronde']
for k in range(5): va(a + .1 + .42 * k, .42, (600, 1800)[k % 2], (1800, 600)[k % 2], .4)
clac(a + 1.9, 700, .2)
a = D['monte']; ding(a + .05, 88, .18); clac(a + .25, 300, .3); moteur(a + .4, 3.5, [(0, 0), (.4, .7), (3.1, .7), (3.5, .2)], 64, .22); rebond(a + 2.85, 330, .35); bim(a + 3.3, 130, .5)
a = D['iss']; va(a + .05, .7, 400, 1800, .35); notes(a + .5, (76, 79, 83), .12, .10, 1.5)
a = D['tombe']; chute(a + .2, 1.6, 1100, 380, .10); va(a + .4, 1.2, 900, 2600, .35); bim(a + 2.5, 140, .5); rebond(a + 2.55, 300, .25)
a = D['semaine']; tique(a + .1, 8, .2, .2); bim(a + 1.1, 100, .25)
a = D['japon']; va(a + .1, .5); notes(a + .4, (76, 81, 83), .11, .13); chute(a + 1.55, .5, 1400, 500, .12); rebond(a + 1.95, 480, .35); ding(a + 2.5, 91, .10, .6)
a = D['boutons']
for k in range(12): P('fx', cloche(hz(72 + (0, 2, 4, 7, 9, 12)[k % 6] + 12 * (k // 6)), .5), a + .55 + .085 * k, .11, (-.3, .3)[k % 2])
clac(a + .55, 620, .3); rebond(a + 1.75, 240, .35)
K = s.N / S
fin('ascenseur', plan=[
 (0, D['arrache'] + 2.05, 'monkeys', 96, -12, .02, .03),                           # l'idée géniale, coupée net quand le satellite arrache tout
 (D['haut'], D['casse'] + 1.8, 'floating-cities', 64, -15, .6, .03),               # l'explication : ambiance calme de l'espace, coupée quand le câble casse
 (D['nano'], D['monte'] + .1, 'floating-cities', 104, -15, .4, .5),                # la solution
 (D['monte'] + .25, D['monte'] + 2.84, 'local-forecast-elevator', 0, -16, .1, .03),# on monte : la petite musique de la cabine, tout bas, coupée par la surprise
 (D['iss'], D['musique'], 'floating-cities', 148, -15, .5, .05),                   # pourquoi les astronautes flottent
 (D['musique'], D['japon'] + .15, 'local-forecast-elevator', 0, -2, .01, .3),     # LE gag : la musique d'ascenseur passe devant
 (D['japon'], D['boutons'] + .1, 'investigations', 12, -14, .3, .2),               # au laboratoire
 (D['boutons'] + .55, K, 'local-forecast-elevator', 0, -5, .02, .15)])            # tous les étages : elle revient, jusqu'à Google Play
