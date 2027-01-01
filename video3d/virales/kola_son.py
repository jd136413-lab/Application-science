"""Le trou de Kola."""
from outil_son import *
s, D, P = debut('kola'); F = s.fond
vent(0, 2.9, [(0, .6), (1.2, .7), (2.9, .3)], (200, 1100), .45)
a = D['capot']; clac(a + .1, 190, .45, 1.2); grince(a + .3, .8, 160, 260, .13); monte_(a + 1.3, 1.5, 900, 200, .5); gronde(a + 1.35, 1.5, [(0, 0), (.5, 1.1), (1.5, .8)], 28, 180, .9)
a = D['assiette']; chute(a + .1, .5, 1200, 700, .08); clac(a + .62, 1500, .28, .9); va(a + 1.7, .9, 400, 2000, .4); gronde(a + 1.75, 1.6, [(0, 0), (.6, 1.3), (1.6, .1)], 28, 190, .9); bim(a + 2.9, 60, .9); debris(a + 2.9, .7, 70, .5); ding(a + 3.6, 86, .14)
a = D['urss']; vent(a, 4.2, [(0, .5), (4.2, .3)], (250, 1300), .4); notes(a + .2, (57, 60, 64), .16, .15, 1.6); clac(a + 1.0, 260, .3); bim(a + 2.1, 80, .9); moteur(a + 2.1, 2.1, [(0, 0), (.3, 1), (2.1, .8)], 46, .30); debris(a + 2.2, 1.9, 150, .6)
a = D['casse']; moteur(a, 1.55, [(0, .6), (1.4, 1.1), (1.55, 0)], 52, .28); grince(a + .5, 1.05, 150, 520, .18); clac(a + 1.55, 280, .9); s.impact(a + 1.55, .7, 56, 20); rebond(a + 1.9, 200, .3)
a = D['pointe']; u = T(3.0); P('fx', (np.sign(np.sin(2 * np.pi * (62 * u + 4 * u ** 2))) * .35 + fil(bruit(3.0), 'band', (300, 2400)) * .5) * env(len(u), .08, .15) * (.7 + .3 * np.sin(2 * np.pi * 15 * u)), a + .05, .24); debris(a + .1, 2.8, 320, .6); glou(a + .9, 2.1, 80, .16)
a = D['fossiles']; va(a + .1, .5, 2400, 400, .4); notes(a + 1.6, (72, 76, 79, 84, 88), .10, .14, 1.8); P('fx', cloche(hz(91), 2), a + 2.6, .07)
for k in range(5): goutte(a + 2.4 + .42 * k, .07)
a = D['source']
for k in range(4): goutte(a + .15 + .13 * k, .15)
plouf(a + .6, .5); glou(a + .6, 1.1, 90, .2)
a = D['coince']; moteur(a, 2.0, [(0, .5), (1.7, 1.1), (2.0, 0)], 50, .26); grince(a + .9, 1.15, 130, 560, .20); clac(a + 2.05, 240, .9); s.impact(a + 2.05, .9, 50, 30); gronde(a + 2.1, 2.0, [(0, 1.3), (1.5, .7), (2, 0)], 28, 200, .9)
for k in range(5): clac(a + 2.45 + .28 * k, 210 + 40 * (k % 3), .28, .7)
bim(a + 3.9, 60, .8)
a = D['detour']; va(a + .2, .6, 400, 2200, .4); moteur(a + .8, 3.5, [(0, 0), (.3, .8), (3.3, 1), (3.5, 0)], 54, .25); debris(a + .9, 3.3, 260, .5); notes(a + 4.42, (67, 72, 76, 79, 84), .08, .17, 1.4); bim(a + 4.42, 90, .6)
a = D['thermo']; monte_(a + 1.3, 1.0, 300, 3200, .4); gresille(a + 1.35, 1.3, [(0, 0), (.3, .8), (1.3, .5)], .5, (900, 6000)); gronde(a + 1.35, 1.35, [(0, 0), (.4, 1), (1.35, .8)], 35, 260, .8)
a = D['molle']; gronde(a, 4.4, [(0, .7), (2, 1), (4.4, .5)], 30, 200, .8); glou(a + .3, 1.6, 26, .22); moteur(a + 2.1, .9, [(0, 0), (.2, .8), (.9, 0)], 60, .22)
u = T(1.3); P('fx', fil(bruit(1.3), 'band', (90, 700)) * np.sin(np.pi * u / 1.3) * (1 + .6 * np.sin(2 * np.pi * 9 * u)), a + 3.0, .7); bim(a + 4.1, 70, .8)
a = D['ferme']; clac(a + .42, 180, .8, 1.3); bim(a + .42, 80, .9)
a = D['centre']; monte_(a + .1, 2.5, 2600, 120, .5); gronde(a + .4, 2.8, [(0, 0), (1.8, 1.3), (2.8, .6)], 28, 160, .9); notes(a + 2.2, (60, 67, 72), .16, .12, 1.8)
a = D['pomme']; pop(a + .1, .35); P('fx', fil(bruit(.16), 'band', (700, 5200)) * np.exp(-T(.16) / .05), a + 1.0, .5); va(a + 1.3, .7, 900, 3200, .35)
a = D['legende']; gronde(a, 3.0, [(0, .5), (2.4, 1.5), (3, .3)], 28, 150, 1.0); grince(a + 1.5, 1.3, 300, 190, .07); vent(a + .8, 2.2, [(0, 0), (1.3, 1), (2.2, 0)], (300, 900), .5); s.coeur(a + .9, .4); s.coeur(a + 1.9, .45)
a = D['cinema']; clac(a + .55, 900, .6, .4); P('fx', fil(bruit(.06), 'band', (700, 5000)) * np.exp(-T(.06) / .012), a + .55, 1.0); rebond(a + .95, 300, .35); pop(a + 1.3)
a = D['verifier']; vent(a, 2.5, [(0, .4), (2.5, .6)], (200, 1100), .4); grince(a + .9, .3, 260, 420, .14)
for t in (.95, 1.25, 1.50, 1.70): clac(a + t, 190, .35, .5); bim(a + t, 95, .5)
K = s.N / S
fin('kola', plan=[
 (0, D['assiette'], 'hidden-agenda', 0, -13, .02, .2),                             # le couvercle : mystère
 (D['assiette'], D['casse'] + 1.54, 'investigations', 12, -15, .3, .03),           # l'explication, coupée quand le tuyau casse
 (D['pointe'], D['coince'] + .1, 'investigations', 48, -15, .4, .3),               # la boue, les fossiles
 (D['coince'] + .1, D['coince'] + 2.04, 'hidden-agenda', 64, -12, .1, .03),        # ça se tord… cassé
 (D['detour'] + .05, D['detour'] + 4.42, 'mountain-king', 93, -9, .1, .03),        # la course au record
 (D['thermo'], D['ferme'] + .42, 'hitman', 15, -15, .4, .03),                      # la chaleur monte, le trou se referme
 (D['centre'], D['legende'] + .1, 'floating-cities', 64, -14, .4, .2),             # le centre de la Terre, la pomme
 (D['legende'] + .1, D['cinema'] + .54, 'hitman', 60, -12, .6, .03),               # la légende de l'enfer, coupée par le clap de cinéma
 (D['cinema'] + .75, D['verifier'], 'monkeys', 64, -9, .02, .1),                   # c'était un film
 (D['verifier'], D['verifier'] + 2.5, 'hidden-agenda', 0, -13, .1, .1), (D['verifier'] + 2.5, K, 'hidden-agenda', 2.5, -8, .1, .15)])
