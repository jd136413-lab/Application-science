"""La larme de verre : bruitages et musique discrète."""
from outil_son import *
s, D, P = debut('larme'); F = s.fond
a = D['marteau']
for t in (.22, 1.02, 1.80): clac(a + t, 620, .45, .9); bim(a + t, 130, .7)
a = D['pince']; grince(a + .45, .5, 500, 900, .12); s.impact(a + 1.02, .8, 60, 90); verre_casse(a + 1.02, .9, 110); debris(a + 1.1, .8, 110, .45, 900)
a = D['fonte']; gronde(a, 1.5, [(0, .6), (1.3, .6), (1.5, 0)], 60, 500, .5); va(a + .85, .45, 1400, 400, .35); plouf(a + 1.35, .9); gresille(a + 1.35, 1.7, [(0, 1), (.5, .7), (1.7, 0)], .7); glou(a + 1.5, 1.5, 60, .14)
a = D['durcit']; gresille(a, 2.0, [(0, .6), (.8, .35), (2, 0)], .5); P('fx', cloche(2400, .8), a + .75, .14); P('fx', cloche(3100, .8), a + .95, .11); gronde(a + 1.9, 1.8, [(0, 0), (.4, 1), (1.8, .4)], 40, 260, .7)
a = D['tire']; grince(a + .9, 1.1, 120, 260, .12); grince(a + 2.3, 1.4, 150, 340, .14); gronde(a + .8, 3.6, [(0, 0), (3, 1.2), (3.6, .2)], 30, 180, .7)
a = D['ecrase']; va(a + .2, .6, 2400, 300, .4); bim(a + .75, 70, .9); gronde(a + .7, 3.4, [(0, 1.2), (2.8, .8), (3.4, 0)], 28, 160, .8); clac(a + 2.0, 300, .25); bim(a + 2.0, 60, .7)
a = D['fissure']; verre_casse(a + .35, .22, 14); P('fx', fil(bruit(.05), 'band', (900, 5000)) * np.exp(-T(.05) / .012), a + .36, .8); bim(a + .8, 140, .4)
a = D['auto']; chute(a + .1, .6, 900, 300, .10); s.impact(a + .75, .8, 52, 0); clac(a + .78, 260, .4); grince(a + .95, .6, 200, 160, .10)
a = D['queue']; va(a + .1, .5); P('fx', cloche(hz(88), 1.2), a + .9, .12); tique(a + 1.6, 3, .2)
a = D['tendu']; P('fx', fil(bruit(.05), 'band', (1200, 6000)) * np.exp(-T(.05) / .01), a + .75, 1.0); verre_casse(a + .76, .35, 25); monte_(a + .9, 2.0, 300, 3500, .35); gronde(a + 2.9, 2.1, [(0, 0), (.3, 1), (2.1, 1.3)], 30, 220, .8); grince(a + 3.1, 1.6, 180, 520, .13); s.coeur(a + 3.3, .35); s.coeur(a + 4.1, .4)
a = D['course']; monte_(a, 2.2, 250, 6500, .8); gronde(a, 3.8, [(0, .4), (2.4, 1.4), (3.8, .2)], 30, 260, .8); va(a + 1.1, .4, 3000, 700, .5); va(a + 2.5, .5, 4500, 800, .6)
for k in range(9): verre_casse(a + .25 + .33 * k, .20, 14)
a = D['poudre']; s.impact(a - .03, .9, 50, 110); verre_casse(a, .8, 90); debris(a + .1, 1.0, 200, .5, 1100)
a = D['roi']; notes(a + .1, (67, 71, 74, 79), .11, .16, 1.0); clac(a + .5, 900, .2); verre_casse(a + 2.25, .8, 90); s.impact(a + 2.25, .5, 64, 20); rebond(a + 2.6, 330, .3); tique(a + 3.6, 8, .25, .14); ding(a + 5.5, 86, .15)
a = D['tel']; va(a + .05, .5); notes(a + .5, (79, 84, 88), .08, .13); clac(a + 1.5, 800, .25)
a = D['peur']; rebond(a + .1, 420, .35); s.coeur(a + .35, .4); s.coeur(a + .85, .45); s.coeur(a + 1.3, .5)
a = D['sansqueue']; pop(a + .86, .45); notes(a + 1.0, (76, 79, 84), .08, .14)
K = s.N / S
fin('larme', plan=[
 (0, D['pince'] + 1.0, 'sneaky-snitch', 0, -11, .01, .03),                        # le marteau : pas de farceur, coupé net par l'explosion
 (D['fonte'], D['fissure'] + .1, 'investigations', 12, -16, .5, .5),               # l'explication : petite ambiance curieuse
 (D['fissure'], D['tendu'] + .74, 'hidden-agenda', 28, -14, .3, .03),              # ça tient… puis la pince : coupé au claquement
 (D['tendu'] + .95, D['poudre'] + .0, 'mountain-king', 89.5, -9, .05, .03),        # la fissure file : ça monte jusqu'à l'explosion
 (D['roi'], D['tel'] + .2, 'monkeys', 64, -12, .02, .4),                           # le roi s'amuse
 (D['tel'], D['peur'] + .05, 'investigations', 40, -15, .3, .05),                  # retour à l'explication, puis silence et cœur qui bat
 (D['sansqueue'] + .86, K, 'sneaky-snitch', 47.5, -7, .02, .15)])                 # soulagement, puis Google Play
