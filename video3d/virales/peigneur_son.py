"""Le lac Peigneur : bruitages et musiques."""
from outil_son import *
s, D, P = debut('peigneur'); F = s.fond
def couine(t, g=.13, a=900, b=1500, d=.13):                                         # le canard en plastique
    u = T(d); f = a + (b - a) * np.sin(np.pi * u / d); P('fx', fil(np.sign(np.sin(2 * np.pi * np.cumsum(f) / S)), 'band', (600, 4500)) * env(len(u), .012, .05), t, g)
def coin(t, g=.13): couine(t, g); couine(t + .17, g * .9, 800, 1250, .15)
a = D['bouchon']; P('fx', fil(bruit(.16), 'band', (200, 1800)) * np.exp(-T(.16) / .04), a + .02, .8); rebond(a + .02, 180, .7); gronde(a, 3.1, [(0, 1.2), (3.1, 1.5)], 28, 240, .85); gresille(a, 3.1, [(0, .7), (3.1, 1)], .45, (400, 5200)); glou(a + .1, 2.9, 110, .16); grince(a + .7, .8, 130, 85, .12); coin(a + .95, .12); coin(a + 2.1, .12); tique(a + .3, 9, .28, .12)
a = D['vide']; balai_ = monte_(a, 1.1, 2400, 250, .40); glou(a, 1.2, 60, .18); gresille(a, 1.3, [(0, 1), (1.3, 0)], .45, (400, 4200)); tique(a + .05, 7, .12, .22); bim(a + 1.0, 130, .4); pop(a + 1.15, .22); pop(a + 1.42, .18); couine(a + 1.25, .13)
a = D['louisiane']; glou(a, 4.5, 30, .06); moteur(a, 4.7, [(0, .4), (2.5, .7), (3.4, .2), (4.7, .1)], 62, .12); va(a + 1.7, 1.0, 1600, 300, .22); gronde(a + 2.0, 1.4, [(0, 0), (.7, 1), (1.4, 0)], 40, 220, .5); goutte(a + 3.6, .12); goutte(a + 4.2, .10); couine(a + .5, .08); pop(a + 3.87, .22)
a = D['bloque']; moteur(a, .95, [(0, .7), (.9, 1.3), (.95, 0)], 90, .24); grince(a + .35, .58, 200, 620, .16); gresille(a + .25, .7, [(0, 0), (.6, 1), (.7, 0)], .5, (2500, 9000)); s.impact(a + .92, 1.0, 46, 110); clac(a + .93, 210, .5); grince(a + 1.0, .45, 160, 90, .16); bips(a + 1.0, 3, .15, 1150, .09)
a = D['fuite']; moteur(a, 1.22, [(0, .9), (1.2, 1.3)], 118, .24); gresille(a, 1.2, [(0, .7), (1.2, 1)], .40, (600, 6000)); coin(a + .15); coin(a + .6); coin(a + .95, .10); grince(a + .2, .9, 110, 70, .14); bips(a + .05, 4, .28, 1150, .06)
a = D['tour']; gronde(a, 2.3, [(0, .6), (.7, 1.5), (1.8, 1.2), (2.3, 0)], 28, 230, .9); gresille(a + .1, 2.0, [(0, .2), (.5, 1), (2.0, .2)], .5, (400, 5000)); grince(a + .25, 1.5, 150, 60, .16); glou(a + .5, 1.6, 80, .18); plouf(a + 2.12, .55); pop(a + 2.3, .3)
a = D['attends']; glou(a, 1.0, 26, .12); gresille(a, .95, [(0, .5), (.95, .1)], .22, (700, 5000)); pop(a + 1.02, .5); goutte(a + 1.25, .16); goutte(a + 1.42, .12); couine(a + 1.18, .12)
a = D['mine']; va(a + .25, 1.1, 2600, 260, .5); gronde(a + .3, 2.6, [(0, 0), (.8, 1), (2.6, .3)], 30, 160, .6); moteur(a + 1.2, 1.8, [(0, 0), (.4, .6), (1.8, .5)], 48, .12); s.impact(a + 2.15, .55, 60, 60); rebond(a + 2.0, 220, .3); debris(a + 2.15, .5, 50, .35, 260)
a = D['mineurs']; debris(a, 1.0, 26, .20, 420); clac(a + .25, 700, .10, .4); goutte(a + .98, .35); clac(a + .98, 950, .16, .4); pop(a + 1.1, .15)
a = D['electricien']; P('fx', fil(np.sign(np.sin(2 * np.pi * 50 * T(3.2))), 'band', (90, 900)), a, .018); gronde(a + .5, 2.7, [(0, 0), (.8, .7), (2.7, 1.7)], 28, 300, .9); gresille(a + .7, 2.5, [(0, 0), (2.5, 1)], .42, (350, 3800)); s.impact(a + 1.15, .4, 60, 30)
for t in (2.10, 2.47, 2.84): clac(a + t, 330, .45, .4); bim(a + t, 120, .5); clac(a + t + .17, 520, .25, .3); bips(a + t, 1, .1, 950, .08)
a = D['monte']; moteur(a, 1.15, [(0, .9), (.95, 1.1), (1.15, 0)], 74, .22); grince(a + .1, .8, 260, 420, .08); gronde(a, 1.0, [(0, 1), (1, .1)], 30, 260, .7); clac(a + 1.04, 380, .4); bim(a + 1.04, 110, .5); ding(a + 1.06, 88, .16); coin(a + 1.2, .11)
a = D['sel']; gresille(a, 2.9, [(0, .5), (1.6, .9), (2.9, 1.3)], .5, (400, 5600)); gronde(a, 2.95, [(0, .4), (1.6, .8), (2.2, 1.6), (2.95, 1.3)], 28, 240, .9); debris(a + .1, 1.4, 90, .35, 900); debris(a + 1.6, 1.3, 190, .55, 320); glou(a, 2.8, 110, .14); coin(a + 2.2, .11)
a = D['avale']; gronde(a, 1.6, [(0, 1.4), (1.6, 1.6)], 28, 240, .9); gresille(a, 1.6, [(0, 1), (1.6, 1)], .48, (400, 5200)); monte_(a, 1.5, 1800, 200, .4)
for k in range(11): bim(a + .12 + .085 * k, 150 + 14 * k, .32); pop(a + .12 + .085 * k, .14)
coin(a + .5); coin(a + 1.1)
a = D['canal']; gresille(a, 2.7, [(0, .8), (2.7, .8)], .42, (400, 4800)); gronde(a, 2.7, [(0, .7), (2.7, .8)], 34, 220, .6); pop(a + .3, .25); va(a + 1.82, .45, 2800, 500, .5); clac(a + 2.1, 420, .18); grince(a + .8, .7, 150, 110, .09); coin(a + 1.3, .10); coin(a + 2.3, .12)
a = D['cascade']; gronde(a, 3.75, [(0, .9), (2.3, 1.5), (3.75, 1.3)], 28, 300, .95); gresille(a, 3.75, [(0, .8), (2.3, 1.2), (3.75, 1)], .55, (350, 6000)); coin(a + .45, .14); chute(a + 1.0, 1.35, 1300, 260, .14); plouf(a + 2.47, .8); couine(a + 2.95, .15)
a = D['remonte']; glou(a, 1.6, 70, .14); gronde(a, 1.6, [(0, 1), (1.6, .05)], 34, 200, .6); monte_(a, 1.5, 250, 1600, .25); tique(a + .1, 12, .12, .14)
for k, t in enumerate((2.05, 2.22, 2.42, 2.55, 2.70, 2.88, 3.02, 3.15, 3.28)): pop(a + t, .42); rebond(a + t, 260 + 24 * k, .35); plouf(a + t + .42, .22)
rebond(a + 3.72, 200, .7); pop(a + 3.72, .6); coin(a + 3.8, .17); plouf(a + 4.18, .5)
a = D['pizza']; va(a + .2, .6, 500, 1400, .2); pop(a + .37, .22); va(a + 1.95, .3, 1500, 400, .3); bim(a + 2.28, 105, .7); P('fx', fil(bruit(.12), 'band', (200, 1800)) * np.exp(-T(.12) / .03), a + 2.28, .7); ding(a + 2.34, 84, .14); tique(a + 2.85, 2, .1, .25); couine(a + 2.98, .09)
a = D['enquete']; glou(a, 2.5, 14, .06); rebond(a + 1.15, 240, .16); va(a + 2.55, .55, 1800, 350, .35); debris(a + 2.65, .5, 30, .15, 1200); plouf(a + 3.10, 1.0); couine(a + 3.3, .14); glou(a + 3.4, 1.0, 30, .14)
K = s.N / S
fin('peigneur', plan=[
 (0, D['bloque'] + .92, 'scheming-weasel', 0, -12, .01, .03),                        # le tourbillon, le matin calme ; coupé net quand la foreuse se coince
 (D['fuite'], D['attends'], 'run-amok', 10, -10, .02, .03),                          # on s'enfuit, la tour coule
 (D['attends'], D['electricien'] + 1.15, 'scheming-weasel', 30, -13, .03, .03),      # la piscine, la mine ; coupé net par l'eau
 (D['monte'], D['canal'] + 0, 'run-amok', 40, -10, .05, .03),                        # la cage, le sel, les barges
 (D['canal'], D['remonte'], 'run-amok', 60, -10, .02, .05),                          # le canal, la cascade
 (D['remonte'] + 1.95, D['enquete'] + 3.10, 'comic-hero', 8, -9, .05, .03),          # les barges remontent, la pizza, l'enquête ; coupé net par le plouf
 (D['enquete'] + 3.45, K, 'comic-hero', 20, -6, .05, .15)])
