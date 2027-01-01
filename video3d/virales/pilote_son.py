"""Le pilote aspiré dehors : le vent est le personnage principal."""
from outil_son import *
s, D, P = debut('pilote'); F = s.fond
def tempete(t, d, g=.8, c=None): vent(t, d, c or [(0, 1), (d / 2, 1.25), (d, 1)], (250, 2600), .55 * g); gronde(t, d, c or [(0, 1), (d, 1)], 40, 500, .7 * g)
def cabine(t, d, g=.5): gronde(t, d, [(0, 1), (d, 1)], 60, 420, g)
a = D['dehors']; tempete(a, 2.5, 1.1); va(a, .4, 3500, 700, .5); va(a + 1.1, .9, 900, 3200, .4)
a = D['depart']; cabine(a, 2.05, .35); notes(a + .05, (72, 76, 79, 84), .10, .16); rebond(a + .9, 330, .2); gronde(a + 2.05, 2.05, [(0, 1.2), (2.05, .7)], 40, 800, .8); va(a + 2.05, .9, 500, 3000, .5)
a = D['parebrise']; cabine(a, 2.6, .6)
for k in range(9): P('fx', metal(1500 + 180 * (k % 4), .25), a + .78 + .2 * k, .16, (-.3, .3)[k % 2])
grince(a + 1.9, .7, 400, 900, .12); s.impact(a + 2.62, 1.2, 50, 40); P('fx', fil(bruit(.9), 'band', (400, 7000)) * np.exp(-T(.9) / .25), a + 2.62, 1.0); tempete(a + 2.65, .9, 1.2)
a = D['pression']; cabine(a, 2.0, .6); P('fx', bulles(1.9, 90), a + .1, .07); tempete(a + 2.0, 2.45, 1.2, [(0, 0), (.15, 1.5), (1.6, 1.2), (2.45, 1)]); monte_(a + 2.0, 1.2, 400, 6000, .7); s.impact(a + 3.2, .7, 56, 0); va(a + 3.15, .5, 600, 4200, .7); chute(a + 3.2, .6, 600, 1400, .12)
a = D['genoux']; tempete(a, 2.45, .7); clac(a + .3, 300, .6); bim(a + .3, 110, .7); grince(a + .7, .6, 300, 200, .10); tempete(a + 2.45, 2.95, 1.3)
for k in range(8): bim(a + 2.6 + .33 * k, 160, .22)
a = D['plonge']; tempete(a, 2.1, .75)
for k in range(5): bim(a + .05 + .10 * k, 180, .4)
va(a + .5, .5, 500, 3000, .5); clac(a + 1.0, 500, .4); bim(a + 1.0, 90, .9); rebond(a + 1.1, 210, .25)
a = D['pique']; tempete(a, 2.6, .9); clac(a + .4, 240, .4); bips(a + .5, 10, .2, 950, .12); u = T(2.3); P('fx', np.sin(2 * np.pi * np.cumsum(190 + 330 * (u / 2.3) ** 1.5) / S) * env(len(u), .3, .2) * .6 + fil(bruit(2.3), 'band', (300, 1400)) * (u / 2.3) * .25, a + .3, .24)
a = D['copilote']; tempete(a, 3.5, .8); gresille(a + 1.3, 2.1, [(0, 0), (.1, 1), (2.1, .9)], .8, (600, 3600)); bips(a + 1.35, 3, .5, 700, .08)
a = D['inerte']; vent(a, 2.9, [(0, .7), (2.9, .5)], (200, 800), .5); s.coeur(a + .4, .5); s.coeur(a + 1.5, .38); s.coeur(a + 2.5, .22)
a = D['lacher']; tempete(a, 1.35, .7); grince(a + .45, .3, 500, 300, .14); bim(a + .85, 120, .6)
a = D['reacteur']; tempete(a, 2.0, .7); moteur(a, 2.0, [(0, .4), (.9, 1.2), (2, 1)], 210, .22); va(a + .2, .75, 700, 3800, .5); s.impact(a + .95, .9, 54, 0); debris(a + .95, .5, 90, .9); tempete(a + 2.0, 2.2, .7); tique(a + 2.1, 9, .23, .14); bim(a + 3.0, 130, .35)
a = D['pose_']; gronde(a, 2.3, [(0, 1.1), (.5, 1.4), (2.3, .5)], 40, 700, .8); grince(a + .42, .3, 1000, 750, .2); bim(a + .42, 70, .9); bim(a + .62, 80, .5)
for k in range(4): P('fx', np.sin(2 * np.pi * (700 if k % 2 else 930) * T(.3)) * env(int(.3 * S), .02, .05), a + .9 + .32 * k, .05)
a = D['vivant']; bips(a + .1, 3, .33, 1000, .09); pop(a + 1.05, .5); notes(a + 1.1, (72, 76, 79, 84, 88), .07, .18); P('fx', fil(bruit(1.5), 'high', 2500) * np.interp(T(1.5), (0, .1, 1.5), (0, 1, 0)) * (rng.random(int(1.5 * S)) > .55), a + 1.1, .10)
a = D['retour']; P('fx', fil(bruit(.7), 'band', (1500, 7000)) * np.abs(np.sin(2 * np.pi * 9 * T(.7))) * env(int(.7 * S), .02, .2), a + .02, .5); va(a + .6, .4, 500, 2000, .3); bim(a + 1.22, 200, .3); notes(a + 1.55, (76, 79, 84), .08, .14); cabine(a, 2.5, .3)
a = D['veille']; gronde(a, 3.2, [(0, .4), (3.2, .4)], 50, 130, .6); clac(a + 1.15, 620, .3)
for t in (1.4, 2.0, 2.45, 2.9): u = T(.34); P('fx', (np.sign(np.sin(2 * np.pi * np.cumsum(150 + 190 * u / .34) / S)) * .3 + fil(bruit(.34), 'band', (900, 5000)) * .35) * env(len(u), .03, .06), a + t, .22)
a = D['vis']
for k in range(28): P('fx', metal(900 + 70 * (k % 7), .2), a + .55 + .052 * k, .08, (-.5, .5)[k % 2])
notes(a + 2.05, (79, 84), .08, .15); va(a + 2.7, .3, 500, 2500, .4); clac(a + 2.8, 700, .3); va(a + 3.65, .5, 1800, 600, .35)
for k in range(5): clac(a + 4.35 + .11 * k, 800 + 90 * (k % 2), .22 - .02 * k, .3)
K = s.N / S
fin('pilote', plan=[
 (0, D['depart'], 'volatile-reaction', 32, -13, .02, .03),                         # dehors !
 (D['depart'], D['parebrise'] + .75, 'carefree', 0, -11, .05, .4),                 # les vacances
 (D['parebrise'] + .7, D['parebrise'] + 2.6, 'hidden-agenda', 76, -12, .2, .03),   # les vis lâchent
 (D['pression'], D['pression'] + 2.0, 'hidden-agenda', 28, -14, .3, .03),          # l'air sous pression
 (D['genoux'], D['inerte'] + .1, 'volatile-reaction', 64, -14, .1, .6),            # l'urgence ; quand il ne bouge plus, plus de musique
 (D['lacher'] + .1, D['pose_'] + .42, 'mountain-king', 91, -11, .2, .03),          # ils tiennent 20 minutes
 (D['vivant'] + 1.05, D['veille'] + .1, 'carefree', 0, -10, .02, .4),              # vivant !
 (D['veille'], K - 2.5, 'investigations', 12, -14, .3, .1), (K - 2.5, K, 'investigations', 20.6, -8, .1, .15)])
