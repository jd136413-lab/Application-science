"""Apollo 12 : bruitages et musiques."""
from outil_son import *
s, D, P = debut('foudre'); F = s.fond
def zap(t, g=.5, d=.35): gresille(t, d, [(0, 1.2), (.08, .8), (d, 0)], g, (1500, 9500)); clac(t, 1500, .12 * g, .3)
def reac(t, d, c, g=.8): gronde(t, d, c, 28, 240, g); gresille(t, d, [(x, y * .6) for x, y in c], .34 * g, (200, 2600))
a = D['frappe']; reac(a, 1.75, [(0, 1.0), (1.75, .9)]); tonnerre(a + .02, 1.0); s.impact(a + .02, .7, 46, 20)
for t, g in ((.10, .5), (.62, .8), (.74, .5), (1.15, .6)): zap(a + t, g)
tonnerre(a + .62, .7)
a = D['dedans']; grince(a, 1.1, 180, 130, .12); debris(a, 1.1, 50, .35, 400); zap(a + .40, .6); bips(a + .1, 6, .18, 900, .07); gronde(a, 1.2, [(0, 1), (1.2, .7)], 30, 160, .7)
a = D['depart']; reac(a, 2.45, [(0, .3), (.25, 1.2), (2.45, 1.3)], 1.0); s.impact(a + .10, .55, 44, 0); grince(a + .15, .6, 140, 90, .10); gresille(a, 2.45, [(0, .5), (2.45, .4)], .12, (3000, 9000)); pop(a + .12, .2)
a = D['trente']; reac(a, 2.3, [(0, .5), (1.6, .9), (2.3, .5)], .7); monte_(a + .6, 1.1, 200, 4200, .30); tique(a + .15, 6, .24, .18); tonnerre(a + 1.72, 1.1); s.impact(a + 1.72, .9, 44, 30); zap(a + 1.84, .7); zap(a + 2.0, .5)
a = D['piles']; zap(a, .7, .5); zap(a + .46, .6)
for t, f in ((.62, 300), (.76, 340), (.90, 390)): pop(a + t, .45); clac(a + t, f, .28, .5); gresille(a + t, .35, [(0, 1), (.35, 0)], .35)
chute(a + .9, .28, 700, 160, .10)
a = D['alarmes']; bips(a + .12, 9, .11, 1400, .10); bips(a + .18, 5, .2, 940, .10); tique(a + .1, 9, .09, .2)
a = D['second']; va(a, .4, 400, 2400, .4); tonnerre(a + .36, 1.1); s.impact(a + .36, .9, 48, 30); zap(a + .46, .7); zap(a + .66, .6)
a = D['haut']; bips(a, 8, .2, 940, .05); va(a + .1, .5, 300, 1200, .32); va(a + .55, .45, 350, 1500, .36); va(a + .95, .5, 400, 1900, .40); grince(a + .2, 1.2, 300, 520, .05)
a = D['arret']; s.coeur(a + .08, .55); s.coeur(a + .62, .65); bips(a, 5, .24, 940, .04)
a = D['houston']; gresille(a, 2.6, [(0, .7), (2.6, .5)], .22, (1200, 6000)); bips(a + .2, 10, .23, 1250, .05); va(a + 1.2, .4, 500, 1800, .3); debris(a + 1.3, .9, 60, .22, 1400)
a = D['reconnait']; gresille(a, 1.0, [(0, .5), (1, .2)], .18, (1200, 6000)); pop(a + .97, .35); ding(a + .98, 88, .20)
a = D['essai']; vent(a, 1.5, [(0, .2), (1.5, .2)], (200, 700), .2); bips(a + .1, 5, .3, 1800, .04); goutte(a + .7, .10)
for k in range(3): bim(a + .2 + .43 * k, 160, .14)
clac(a + 1.52, 240, .45); zap(a + 1.53, .8, .5); chute(a + 1.56, .5, 420, 60, .16); bim(a + 1.84, 90, .55); gresille(a + 1.6, .95, [(0, .6), (.95, .4)], .2, (1200, 6000))
a = D['bouton']; tique(a + .05, 9, .09, .16); va(a + .3, .7, 500, 2800, .42); clac(a + .96, 600, .30, .4); ding(a + .98, 79, .14)
a = D['chef']; pop(a + .46, .30); rebond(a + .62, 260, .25); rebond(a + .74, 230, .2)
a = D['quoi']; bips(a, 7, .26, 940, .035); pop(a + .88, .36); va(a + .85, .3, 500, 1500, .2)
a = D['clic']; va(a + .65, .45, 400, 1200, .18); clac(a + 1.47, 900, .55, .35); clac(a + 1.50, 380, .40, .3); s.pose('fx', claque(), a + 1.48, .5); ding(a + 1.54, 91, .14)
a = D['sauves']; gresille(a, .62, [(0, .5), (.62, .5)], .2, (1200, 6000)); bips(a + .62, 4, .07, 1900, .10); ding(a + .64, 84, .16)
va(a + 1.05, .4, 500, 2400, .35); debris(a + 1.1, .8, 90, .25, 1400)
for k in range(3): bim(a + 1.42 + .2 * k, 130, .22)
a = D['toile']; vent(a, 2.8, [(0, .15), (2.8, .2)], (100, 500), .25); va(a + .7, .6, 400, 1600, .25); zap(a + 1.42, .8); zap(a + 1.74, .9, .5); gresille(a + 1.8, 1.0, [(0, .8), (1, .1)], .22, (900, 5000))
a = D['secret']; va(a + .1, .25, 500, 900, .12); va(a + .5, .25, 500, 900, .12); vent(a + 1.1, .45, [(0, 0), (.08, 1), (.45, 0)], (2500, 8000), .35); grince(a + 1.52, .20, 700, 1400, .10); clac(a + 1.72, 1100, .25, .2); rebond(a + 1.73, 420, .3)
a = D['lune']; reac(a, 1.37, [(0, .7), (1.37, .5)], .6); va(a, .8, 300, 2000, .35)
a = D['ouvrent']; vent(a, 1.9, [(0, 1.4), (.8, 1.3), (1.1, .4), (1.9, .25)], (200, 2400), .55)
for k in range(3): bim(a + .80 + .09 * k, 80, .6); s.pose('fx', claque(), a + .80 + .09 * k, .45)
va(a + .78, .6, 2200, 400, .4); pop(a + 1.5, .18)
a = D['orage']; gresille(a, 2.25, [(0, .6), (2.25, .6)], .16, (2500, 9000)); gronde(a, 2.25, [(0, .35), (2.25, .3)], 30, 140, .35); pop(a + .97, .3); goutte(a + .4, .10); goutte(a + 1.7, .12)
a = D['declenche']; reac(a, 2.5, [(0, .6), (2.5, .6)], .7); gresille(a + .15, .6, [(0, .1), (.6, 1.2)], .4, (2500, 9500)); monte_(a + .1, .65, 300, 6000, .30)
tonnerre(a + .90, 1.0); s.impact(a + .90, .9, 44, 30); zap(a + .98, .7); tonnerre(a + 1.30, 1.1); zap(a + 1.32, .8); zap(a + 1.6, .4); zap(a + 1.95, .35)
K = s.N / S
fin('foudre', plan=[
 (D['frappe'], D['arret'], 'gothamlicious', 12, -10, .01, .03),                     # la foudre, le départ, les alarmes ; coupé net devant la poignée d'arrêt
 (D['houston'], D['reconnait'], 'gothamlicious', 24.5, -12, .05, .03),              # chiffres absurdes, panique
 (D['reconnait'], D['clic'] + 1.47, 'deuces', 20, -13, .05, .03),                   # jazz des années 60 : l'ingénieur, le bouton ; coupé net par le clic
 (D['sauves'] + .60, D['toile'] + .95, 'call-to-adventure', 82, -7, .02, .05),      # sauvés… presque
 (D['toile'] + 1.05, D['secret'] + 1.18, 'gothamlicious', 2, -14, .4, .05),         # le doute ; silence sur « chut »
 (D['lune'], D['orage'], 'call-to-adventure', 92, -9, .03, .03),                    # direction la Lune, les parachutes
 (D['orage'], D['declenche'], 'deuces', 50, -15, .05, .03),
 (D['declenche'] + .05, K, 'gothamlicious', 20, -8, .05, .15)])
