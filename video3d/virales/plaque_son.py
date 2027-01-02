"""Le couvercle du Nevada : bruitages et musiques."""
from outil_son import *
s, D, P = debut('plaque'); F = s.fond
def fusee(t, d, c, g=.8): gronde(t, d, c, 28, 420, g); vent(t, d, c, (300, 4200), .42 * g)
a = D['envol']; s.impact(a + .01, 1.0, 46, 90); fusee(a, 2.3, [(0, 1.5), (.5, 1.1), (1.8, 1.4), (2.3, .5)], 1.0); debris(a + .05, 1.3, 150, .55, 260); va(a + 1.8, .5, 700, 4200, .6)
a = D['poids']; chute(a, .30, 900, 400, .10); s.impact(a + .30, .9, 60, 60); clac(a + .30, 190, .55); grince(a + .45, .6, 240, 170, .10); rebond(a + .62, 160, .25)
a = D['cherche']; vent(a, 2.4, [(0, .4), (1.2, .5), (2.4, .2)], (250, 1100), .28)
for k in range(5): bim(a + .08 + .22 * k, 170, .12)
pop(a + 1.34, .40); goutte(a + 1.8, .10)
a = D['nevada_']; moteur(a, 1.5, [(0, .9), (1.0, .7), (1.5, 0)], 62, .22); grince(a + 1.15, .25, 700, 500, .08); grince(a + 1.35, 1.9, 150, 190, .09); va(a + 1.75, .9, 400, 1800, .25); clac(a + 3.35, 140, .5); bim(a + 3.35, 70, .7); bips(a + 3.55, 2, .2, 900, .10)
a = D['soude']; gresille(a, 2.2, [(0, 1), (1.1, 1.2), (2.2, 1)], .55, (1800, 9000)); clac(a + 1.42, 520, .40); pop(a + 1.44, .28)
for k in range(3): bim(a + 1.68 + .19 * k, 260, .16)
a = D['calcul']; tique(a + .05, 8, .14, .22); va(a + 1.38, .6, 500, 3600, .42); clac(a + 1.10, 2100, .10, .3); rebond(a + 1.42, 330, .35)
a = D['camera']; clac(a + .55, 320, .35); grince(a + .15, .4, 300, 200, .08); tique(a + .9, 9, .14, .14); tique(a + 2.18, 26, .038, .30); monte_(a + 2.15, .9, 300, 3800, .30); gresille(a + 2.3, .9, [(0, 0), (.2, .9), (.9, .7)], .30, (1500, 7000))
a = D['boum']; s.impact(a + .10, 1.5, 34, 130); gronde(a + .10, 2.1, [(0, 1.8), (.5, 1.5), (1.0, 1.6), (2.1, 0)], 24, 300, 1.0); monte_(a + .12, .38, 120, 2400, .45); clac(a + .50, 130, .8); debris(a + .5, .9, 130, .7, 240)
a = D['pellicule']; clac(a + .34, 900, .35, .3); ding(a + .38, 88, .16); clac(a + 1.34, 700, .30, .3); clac(a + 1.80, 620, .28, .3); goutte(a + 1.95, .12)
a = D['vitesse']; fusee(a, 3.03, [(0, .7), (1.5, 1.1), (3.03, 1.5)], .75); monte_(a + .2, 2.6, 180, 3600, .35); va(a + .75, .5, 900, 3600, .55)
a = D['marseille']; s.impact(a + .16, .5, 70, 30); va(a + .16, 1.2, 400, 3600, .55); grince(a + 1.42, .35, 190, 120, .12); clac(a + 1.43, 420, .25); tique(a + .16, 12, .105, .14)
a = D['quitte']; fusee(a, 1.95, [(0, 1.3), (1.3, .7), (1.8, .15), (1.95, 0)], .7); ding(a + 1.95, 91, .08, 1.6); pop(a + 2.10, .40)
a = D['air']; gresille(a + .40, .16, [(0, 1.4), (.16, 0)], .7, (500, 5000)); chute(a + .42, .7, 700, 200, .12); va(a + .45, .7, 1800, 400, .40); bim(a + 1.15, 110, .35); vent(a + 1.70, 1.25, [(0, 0), (.12, 1.5), (1.25, 1.1)], (250, 2400), .60); moteur(a + 1.6, 1.3, [(0, 0), (.2, .7), (1.3, .6)], 120, .10)
a = D['colonne']; vent(a, 1.3, [(0, .25), (1.3, .3)], (300, 900), .2); va(a + .6, .8, 300, 1300, .22); plouf(a + 1.36, .8); gronde(a + 1.30, 1.2, [(0, .2), (.3, 1.3), (1.2, .2)], 30, 260, .8); glou(a + 1.4, 1.2, 60, .18); rebond(a + 1.58, 120, .40); pop(a + 1.80, .22)
a = D['mur']; fusee(a, .86, [(0, .8), (.86, 1.5)], .8); s.impact(a + .86, 1.5, 42, 90); verre_casse(a + .87, 1.0, 150); debris(a + .9, .6, 130, .8, 260)
a = D['brule']; fusee(a, 2.75, [(0, .9), (2.0, 1.5), (2.72, 1.8), (2.75, 0)], .9); gresille(a + .3, 2.4, [(0, .2), (2.0, 1.3), (2.4, 1.5)], .55, (1200, 8000)); monte_(a + .7, 2.0, 200, 5200, .45); s.impact(a + 2.72, 1.3, 46, 40); verre_casse(a + 2.74, .45, 120)
a = D['etoile']
for k in range(9): clac(a + .1 + .17 * k, 2600 + 300 * (k % 3), .035, .15)
va(a + .1, 1.6, 500, 2600, .30); ding(a + .85, 96, .10, 1.8)
a = D['alien']; chute(a + .02, .52, 1500, 500, .16); s.impact(a + .55, 1.0, 58, 30); clac(a + .55, 210, .7); verre_casse(a + .57, .35, 50); grince(a + .8, .4, 300, 200, .07)
for k in range(2):                                                            # la sonnerie du vieux téléphone
    for j in range(12): ding(a + 2.52 + k * .40 + j * .026, (98, 101)[j % 2], .055, .25)
clac(a + 3.25, 700, .30, .3); pop(a + 3.5, .18)
K = s.N / S
fin('plaque', plan=[
 (D['envol'], D['poids'] + .30, 'hitman', 62, -10, .005, .03),                    # l'envol, coupé net quand le couvercle tombe sur la balance
 (D['poids'] + .34, D['boum'] + .08, 'funkorama', 30, -14, .03, .03),             # les recherches, le chantier, les préparatifs ; coupé par la bombe
 (D['pellicule'] + .30, D['quitte'] + 1.85, 'hitman', 50, -11, .05, .35),         # la seule image, la vitesse, l'espace
 (D['air'] + .45, D['mur'] + .84, 'funkorama', 60, -13, .03, .03),                # le rideau tombe, l'air ; coupé au choc
 (D['mur'] + .90, D['brule'] + 2.70, 'hitman', 70, -10, .03, .03),                # il brûle ; coupé à l'éclat, puis la nuit, le silence
 (D['alien'] + .60, K, 'pixel-peeker-polka-faster', 12, -9, .02, .15)])
