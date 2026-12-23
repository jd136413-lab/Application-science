"""Musique de Bugorski : 17 mesures, piano, violoncelles, cordes ; tendue, puis lumineuse. python bugorski_musique.py sortie.wav"""
import sys
from orchestre import *

p = Partition(2.2)
P8 = (0, 2, 1, 2, 3, 2, 1, 2)
# 0 → 4,4 : le faisceau
for m, a in ((0, 'Am'), (1, 'F')): p.cordes(m, a, 70); p.arpege(m, a, 64, 1, PIA, P8); p.n(CB, ACC[a][0], m, 0, 7, 78)
# 4,4 → 11 : 1978, il marche vers la machine
for m, a in ((2, 'C'), (3, 'Am'), (4, 'Dm')): p.basse(m, a); p.pompe(m, a, 60); p.balais(m); p.arpege(m, a, 58, 2, PIA)
p.chant(3, ((0, 72, 2), (4, 76, 3)), VIB, 60); p.chant(4, ((0, 77, 2), (4, 74, 3)), VIB, 60)
# 11 → 16,5 : la course du faisceau, la tête
p.cordes(5, 'F', 82); p.basse(5, 'F'); p.pompe(5, 'F', 68); p.balais(5, 48); p.arpege(5, 'F', 76, 1, PIA, P8)
p.cordes(6, 'Dm', 74); p.arpege(6, 'Dm', 56, 2, HAR); p.n(CB, 38, 6, 0, 7, 80); p.cordes(7, 'Em', 78, 4); p.n(CB, 40, 7, 0, 4, 80)
# 16,5 → 19,8 : mille soleils
p.cordes(8, 'C', 84); p.arpege(8, 'C', 76); p.n(CB, 48, 8, 0, 7, 74); p.chant(8, ((0, 84, 3), (4, 79, 3)), VIB, 64)
# 19,8 → 26,4 : la dose, puis il se tait
for m, a in ((9, 'Am'), (10, 'Em')): p.cordes(m, a, 68); p.basse(m, a, 78); p.arpege(m, a, 60, 2, PIA)
p.cordes(11, 'Dm', 74); p.chant(11, ((0, 69, 2), (3, 65, 1), (4, 62, 4)), PIA, 68); p.n(CB, 38, 11, 0, 7, 70)
# 26,4 → 28,6 : les médecins attendent
p.cordes(12, 'G', 64); p.arpege(12, 'G', 54, 2, PIA); p.n(CB, 43, 12, 0, 7, 66)
# 28,6 → 35,2 : il vit, il finit sa thèse ; lumineux
for m, a, c in ((13, 'C', ((0, 76, 1), (2, 79, 2), (4, 84, 3))), (14, 'F', ((0, 81, 1), (2, 79, 1), (3, 77, 1), (4, 72, 3))), (15, 'G', ((0, 74, 1), (2, 79, 2), (4, 74, 3)))):
    p.cordes(m, a, 68); p.basse(m, a); p.pompe(m, a); p.balais(m); p.chant(m, c, PIA, 84); p.arpege(m, a, 50)
# 35,2 → 37,4 : retour au début
p.cordes(16, 'Em', 70); p.arpege(16, 'Em', 60, 1, PIA, P8); p.n(CB, 40, 16, 0, 7, 72)
p.jouer(sys.argv[1])
