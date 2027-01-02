"""La vague de mélasse (Boston, 1919) : bruitages et musiques."""
from outil_son import *
s, D, P = debut('melasse'); F = s.fond
def pas(t, n, e=.19, g=.16):
    for k in range(n): bim(t + k * e, 170, g); debris(t + k * e, .08, 6, .14, 900)
def visqueux(t, d, g=.16, n=18): glou(t, d, n, g); gresille(t, d, [(0, 0), (.2 * d, .5), (d, 0)], .22, (200, 1400))
a = D['vague']; gronde(a, 2.5, [(0, 1.1), (1.2, 1.5), (2.5, 2.0)], 28, 240, .95); gresille(a, 2.5, [(0, .6), (2.5, 1)], .34, (300, 3200)); glou(a, 2.4, 70, .12); debris(a + .1, 2.3, 160, .34, 260); pas(a + .1, 12); clac(a + 1.1, 210, .2)
a = D['sprint']; pas(a, 12, .172, .20); va(a + .25, .9, 300, 1800, .5); gronde(a, 2.05, [(0, .9), (.9, 1.6), (2.05, 1.2)], 30, 260, .8); glou(a, 2.0, 50, .12); gresille(a, 2.05, [(0, .35), (2.05, .3)], .26, (400, 1600)); rebond(a + .45, 380, .22)
a = D['boston']; vent(a, 1.5, [(0, .25), (1.5, .2)], (250, 900), .25); tique(a + .1, 8, .17, .10); gronde(a, 1.5, [(0, .4), (1.5, .5)], 40, 200, .4); grince(a + 1.45, .5, 180, 420, .14); clac(a + 1.5, 190, .45, 1.2); va(a + 1.55, .6, 300, 1700, .45); visqueux(a + 1.7, 1.6, .16, 30); pop(a + 3.05, .28); grince(a + 3.3, .6, 260, 420, .04); glou(a + 3.2, .8, 10, .14)
a = D['bascule']; chute(a, .14, 900, 500, .12); s.impact(a + .15, 1.0, 46, 30); clac(a + .16, 150, .55, 1.2); debris(a + .17, .5, 60, .4, 300); va(a + .24, .7, 500, 3000, .45); chute(a + .3, .9, 420, 1250, .09); grince(a + .35, .4, 200, 300, .10)
a = D['dechire']; debris(a + .62, .25, 14, .3, 1400); debris(a + .84, .2, 10, .22, 1400); clac(a + 1.0, 1700, .40, .6); rebond(a + 1.14, 420, .22)
for t, f in ((1.30, 1400), (1.42, 1900), (1.55, 1500), (1.66, 2100), (1.76, 1300)): clac(a + t, f, .28, .5)
grince(a + 1.28, .55, 700, 180, .26); gronde(a + 1.2, 1.66, [(0, 0), (.5, .9), (.7, 2.0), (1.66, 1.6)], 28, 260, 1.0); s.impact(a + 1.80, 1.0, 44, 110); clac(a + 1.82, 120, .6, 1.4); visqueux(a + 1.85, 1.0, .2, 44); debris(a + 1.85, .9, 110, .5, 240); pas(a + 1.95, 5)
a = D['part']; s.impact(a + .05, .9, 42, 60); gronde(a, 2.1, [(0, 1.8), (2.1, 1.3)], 26, 240, 1.0); gresille(a, 2.1, [(0, .6), (2.1, .5)], .34, (250, 2400)); clac(a + .3, 140, .35, 1.3); clac(a + .9, 180, .3, 1.3); debris(a + .2, 1.8, 140, .4, 240); monte_(a + .28, .8, 200, 2600, .28)
a = D['attends']; tique(a + .05, 9, .26, .22); glou(a + .3, 1.8, 7, .10); pop(a + 1.38, .18)
a = D['cuillere']; visqueux(a, 1.9, .12, 20); grince(a + 1.72, .9, 150, 70, .06); glou(a + 1.9, 1.0, 6, .14); chute(a + 1.75, 1.0, 420, 150, .07)
a = D['montagne']; gronde(a, 1.57, [(0, .5), (1.1, 1.5), (1.57, 1.1)], 28, 170, .9); va(a + .5, .7, 200, 1300, .35); s.impact(a + 1.12, .55, 44, 0)
a = D['dense']; plouf(a + .12, .7); glou(a + .2, .95, 60, .18); bim(a + .62, 75, .6)
a = D['avalanche']; gronde(a, 2.57, [(0, .5), (.7, 1.0), (1.4, 1.9), (2.57, 2.0)], 26, 240, 1.0); moteur(a, 2.57, [(0, .6), (.5, 1), (2.57, 1.2)], 62, .20); rebond(a + .55, 320, .18); s.impact(a + 1.36, .8, 44, 60); glou(a + 1.3, 1.2, 60, .14); debris(a + 1.3, 1.2, 130, .4, 250); gresille(a + 1.2, 1.35, [(0, 0), (1.35, .8)], .32, (300, 2600))
a = D['arrache']; s.impact(a + .12, .9, 50, 90); grince(a + .15, .8, 160, 420, .18); debris(a + .18, .95, 170, .6, 300); verre_casse(a + .3, .35, 50); gronde(a, 1.17, [(0, 1.3), (1.17, 1.5)], 28, 240, .9)
a = D['metro']; grince(a, .95, 1300, 700, .13); s.impact(a + .25, .9, 46, 60); clac(a + .27, 150, .6, 1.3); grince(a + .32, .8, 110, 240, .2); gronde(a, 1.33, [(0, 1.2), (1.33, 1.0)], 28, 220, .9); gresille(a, .95, [(0, .8), (.95, .3)], .32, (2500, 9000)); clac(a + .9, 230, .3)
a = D['piege']; gronde(a, 1.5, [(0, 1.0), (.5, .35), (1.5, 0)], 28, 200, .8); glou(a, 1.0, 20, .12); va(a + .5, .4, 900, 400, .10); visqueux(a + 1.42, .6, .2, 16); grince(a + 1.45, .5, 120, 190, .07); glou(a + 2.0, .6, 14, .2); bim(a + 2.02, 62, .7); s.coeur(a + 2.15, .5)
a = D['froid']; vent(a, 2.73, [(0, .4), (2.73, .6)], (250, 900), .32); chute(a + .2, 1.6, 900, 260, .05); visqueux(a + .3, 1.2, .14, 18); grince(a + 1.0, .75, 130, 230, .06); bim(a + 1.95, 90, .5); glou(a + 1.9, .5, 10, .18)
a = D['secours']; vent(a, 1.87, [(0, .5), (1.87, .4)], (250, 800), .30)
for t in (.1, .85, 1.5): visqueux(a + t, .5, .14, 9)
a = D['lanternes']; vent(a, 2.6, [(0, .35), (2.6, .15)], (220, 600), .22)
a = D['fuites']; vent(a, 2.0, [(0, .15), (2, .1)], (400, 1500), .2)
for k, t in enumerate((.25, .55, .95, 1.3, 1.7, 2.1, 2.7, 3.2, 3.7, 4.2)): goutte(a + t, .10 + .03 * (k % 3))
glou(a + 2.6, 1.9, 24, .10); pop(a + 4.1, .2)
a = D['repare']; goutte(a + .1, .1); pop(a + .30, .32); tique(a + .34, 2, .12, .16); ding(a + .64, 88, .15)
a = D['marron']
for k in range(4): gresille(a + .14 + .38 * k, .36, [(0, .1), (.15, 1), (.36, .1)], .42, (700, 4200))
glou(a + .2, 1.2, 12, .07); bim(a + 1.74, 120, .5); clac(a + 1.78, 420, .2); pop(a + 2.20, .25); goutte(a + 2.42, .20); goutte(a + 2.62, .18); rebond(a + 2.68, 260, .28); goutte(a + 2.95, .16)
K = s.N / S
fin('melasse', plan=[
 (0, D['boston'], 'prelude-and-action', 20, -11, .01, .03),                        # la vague arrive, tout de suite
 (D['boston'], D['dechire'] + 1.28, 'the-entertainer', 0, -13, .02, .03),          # Boston tranquille, coupé net quand la tôle craque
 (D['part'] + .1, D['attends'], 'prelude-and-action', 69, -10, .02, .03),          # tout part
 (D['attends'], D['montagne'], 'the-entertainer', 30, -11, .02, .03),              # à table, le filet interminable
 (D['montagne'], D['piege'] + .28, 'prelude-and-action', 56, -11, .05, .03),       # la montagne, l'avalanche ; « elle s'arrête » : plus rien
 (D['lanternes'], D['fuites'] + .05, 'heartbreaking', 20, -14, .35, .30),          # après le silence du froid : les victimes, très sobre
 (D['fuites'] + .05, D['marron'] + 2.20, 'the-entertainer', 60, -13, .10, .03),    # avant, au soleil
 (D['marron'] + 2.72, K, 'the-entertainer', 140, -7, .02, .15)])                   # la fuite revient, et la musique avec
