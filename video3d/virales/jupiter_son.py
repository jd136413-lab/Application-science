"""Tomber dans Jupiter."""
from outil_son import *
s, D, P = debut('jupiter'); F = s.fond
a = D['saut']; va(a, .7, 400, 2600, .5); vent(a, 3.7, [(0, .6), (3.7, .9)], g=.4); rebond(a + 1.95, 300, .3); rebond(a + 2.6, 430, .4)
a = D['fournaise']; vent(a, 5.3, [(0, 1), (2.4, 1.8), (5.3, 1.4)], g=.6); gronde(a, 5.3, [(0, .4), (2.4, 1.7), (5.3, 1.2)], 30, 320, 1.0); gresille(a + .6, 4.6, [(0, 0), (1.6, .8), (4.6, .6)], .4, (900, 6000)); pop(a + 3.0, .45); ding(a + 3.1, 88, .15)
a = D['bouclier']; clac(a + .36, 260, .7, 1.1); bim(a + .36, 90, .9); gronde(a, 4.9, [(0, 1.2), (2.4, 1.4), (4.9, 1)], 30, 320, 1.0); va(a + 2.45, .35, 2800, 400, .5); s.impact(a + 2.83, 1.0, 44, 0); clac(a + 2.84, 150, .7, 1.4); rebond(a + 3.05, 180, .35)
a = D['ouvre']; vent(a, 2.2, [(0, 1.3), (1.05, 1.5), (1.5, .3), (2.2, .2)], g=.6); P('fx', fil(bruit(.35), 'band', (150, 2200)) * np.exp(-T(.35) / .08), a + 1.12, 1.1); bim(a + 1.15, 75, .8); rebond(a + 1.45, 260, .25)
a = D['ammoniac']; vent(a, 5, [(0, .3), (5, .3)], (300, 1100), .35); P('fx', cloche(2500, 1.2), a + .5, .08); P('fx', cloche(3000, 1.2), a + .8, .07)
for k in range(16): P('fx', fil(bruit(.02), 'band', (1800, 6000)) * np.exp(-T(.02) / .003), a + .7 + .075 * k, .30)
u = T(.55); P('fx', np.sin(2 * np.pi * np.cumsum(620 + 260 * np.sin(np.pi * u / .55)) / S) * env(len(u), .06, .2) * (1 + .5 * np.sin(2 * np.pi * np.cumsum(np.full(len(u), 1240)) / S)), a + 3.35, .10); rebond(a + 3.1, 240, .35)
a = D['descend']; chute(a + .1, 1.7, 900, 320, .09); vent(a, 2.1, [(0, .4), (2.1, 1)], g=.5); gronde(a + .5, 1.6, [(0, 0), (1.6, 1)], 35, 220, .6)
a = D['vingt']
for k, m in enumerate((72, 76, 79, 76, 81, 79, 76, 72, 74, 79, 76, 72)): P('mus', pluck(hz(m), .4, 2600), a + .05 + .245 * k, .75, (-.3, .3)[k % 2])
glou(a + .8, .5, 8, .12); ding(a + .35, 91, .09)
a = D['orage']; gronde(a, 2.85, [(0, .8), (2.85, 1)], 28, 200, .8); vent(a, 2.85, [(0, .8), (2.85, .8)], (200, 1200), .4)
for t, g in ((.12, .6), (1.05, .6), (1.5, .8), (2.4, .7)): tonnerre(a + t, g)
bim(a + .62, 110, .9); P('fx', fil(bruit(.4), 'band', (200, 1800)) * np.exp(-T(.4) / .1), a + .62, .5)
a = D['ecrase']; gronde(a, 4.7, [(0, .6), (2.9, 1.3), (4.7, .6)], 28, 170, .9); grince(a + 1.9, 1.0, 130, 420, .15); clac(a + 2.9, 170, 1.0, 1.2); s.impact(a + 2.9, .9, 52, 0); grince(a + 2.95, .3, 700, 300, .2); rebond(a + 3.2, 420, .3)
a = D['sonde']; bips(a + .1, 6, .225, 1500, .11); gresille(a + 1.35, .7, [(0, 1.4), (.5, .9), (.7, 0)], .9, (700, 9000)); clac(a + 1.36, 420, .4); chute(a + 1.6, 1.3, 1500, 130, .12); gronde(a, 3.2, [(0, .6), (3.2, .7)], 28, 170, .7)
a = D['noir']; gronde(a, 3.0, [(0, .5), (3, .5)], 28, 110, .9); s.coeur(a + .3, .5); s.coeur(a + 1.2, .5); s.coeur(a + 2.1, .5); clac(a + .08, 1300, .2, .3)
a = D['ocean']; vent(a, 3.0, [(0, .9), (1.4, .7), (3, 0)], g=.5); u = T(3.6); x = fil(bruit(3.6), 'low', 320); P('fx', x / np.std(x) * .16 * np.interp(u, (0, 1.2, 3.2, 3.6), (0, 1, 1, .2)), a + 1.5, .9); glou(a + 1.9, 3.2, 90, .14); notes(a + 2.6, (64, 71, 76), .25, .10, 2.4)
a = D['coule']; x = fil(bruit(3.0), 'low', 260); P('fx', x / np.std(x) * .15, a, .9)
for t, m in ((1.05, 72), (1.85, 67), (2.65, 60)): ding(a + t, m, .20, 1.0); bim(a + t, 70, .5)
chute(a + .55, 2.2, 700, 170, .09)
a = D['arret']; monte_(a, .95, 250, 1800, .5); rebond(a + .97, 150, .6); bim(a + .95, 60, 1.0); rebond(a + 1.35, 210, .25); rebond(a + 1.62, 240, .16)
a = D['balance']; clac(a + .1, 900, .2); gronde(a + .25, .95, [(0, 0), (.7, 1.3), (.95, 0)], 35, 260, .8); grince(a + .3, .85, 140, 360, .12); clac(a + 1.15, 300, .5); notes(a + 1.75, (76, 79, 84), .09, .16)
a = D['flotte']; notes(a + .1, (69, 76, 81, 84), .35, .09, 2.6); gronde(a, 3.1, [(0, .4), (3.1, .7)], 28, 120, .7)
a = D['mars']; chute(a, .3, 1400, 600, .14); s.impact(a + .32, .9, 52, 0); debris(a + .33, .7, 90, .6)
for t in (1.75, 2.13, 2.51): bim(a + t, 120, .8); debris(a + t, .2, 20, .5)
notes(a + 2.75, (72, 76, 79, 84), .08, .18)
K = s.N / S
fin('jupiter', plan=[
 (0, D['fournaise'], 'carefree', 0, -11, .02, .03),                                # un petit saut tranquille…
 (D['fournaise'], D['ouvre'] + 1.1, 'volatile-reaction', 32, -13, .03, .03),       # … la fournaise, coupée par le parachute
 (D['ammoniac'], D['vingt'], 'floating-cities', 64, -14, .6, .1),                  # les nuages
 (D['vingt'], D['orage'], 'carefree', 0, -7, .02, .03),                            # 20 degrés, transat
 (D['orage'], D['ecrase'] + 2.88, 'volatile-reaction', 64, -14, .03, .03),         # l'orage, puis le baril écrasé
 (D['sonde'], D['sonde'] + 1.34, 'floating-cities', 100, -13, .1, .03),            # la sonde meurt ; dans le noir, plus de musique
 (D['ocean'] + 1.0, D['arret'] + .94, 'space-1990', 84, -13, 1.2, .03),            # l'océan, la descente, coupée à l'arrêt
 (D['balance'], D['mars'] + .1, 'floating-cities', 120, -14, .5, .1),              # flotter pour toujours
 (D['mars'] + .4, K, 'carefree', 0, -8, .02, .15)])
