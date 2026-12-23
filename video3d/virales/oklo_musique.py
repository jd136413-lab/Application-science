"""Musique d'Oklo : 17 mesures, piano, harpe, cordes ; un mystère sous la terre. python oklo_musique.py sortie.wav"""
import sys
from orchestre import *

p = Partition(2.2)
T1 = ((0, 76, 1), (2, 74, 1), (3, 72, 1), (4, 69, 3))
T2 = ((0, 77, 1), (2, 76, 1), (3, 72, 1), (4, 69, 3))
T3 = ((0, 79, 1), (2, 76, 1), (3, 74, 1), (4, 72, 3))
# 0 → 6,6 : la roche bleue
for m, a, c in ((0, 'Am', T1), (1, 'F', T2), (2, 'C', T3)): p.cordes(m, a, 66); p.chant(m, c, PIA, 74); p.n(CB, ACC[a][0], m, 0, 7, 74); p.arpege(m, a, 46, 2)
# 6,6 → 15,4 : l'usine, l'enquête
for m, a in ((3, 'Am'), (4, 'F'), (5, 'Dm'), (6, 'G')): p.basse(m, a); p.pompe(m, a, 62); p.balais(m); p.arpege(m, a, 58, 1, PIA, (0, 2, 1, 3, 0, 2, 1, 3))
# 15,4 → 19,8 : on plonge sous terre
for m, a in ((7, 'Am'), (8, 'F')): p.cordes(m, a, 78); p.arpege(m, a, 66, 1, HAR, (4, 3, 2, 1, 3, 2, 1, 0)); p.n(CB, ACC[a][0], m, 0, 7, 80)
# 19,8 → 22 : l'eau
p.cordes(9, 'C', 58); p.arpege(9, 'C', 72); p.chant(9, ((0, 84, 3), (4, 79, 3)), VIB, 62)
# 22 → 26 : la réaction s'emballe, puis s'arrête
for m, a in ((10, 'Am'), (11, 'F')): p.cordes(m, a, 80); p.basse(m, a); p.pompe(m, a, 66); p.balais(m); p.arpege(m, a, 72, 1, PIA, (0, 2, 1, 3, 2, 3, 1, 3))
# 27,1 → 33 : allumé, éteint
p.arpege(12, 'C', 58, 2); p.n(CB, 48, 12, 0, 7, 66)
for m, a, c in ((13, 'F', T2), (14, 'C', T3)): p.basse(m, a); p.pompe(m, a, 62); p.balais(m); p.cordes(m, a, 64); p.chant(m, c, PIA, 80)
# 33 → 37,4 : l'appli, puis le retour au début
p.basse(15, 'G'); p.pompe(15, 'G'); p.balais(15); p.chant(15, ((0, 79, 1), (2, 74, 1), (4, 71, 2), (6, 74, 1)), PIA, 76)
p.cordes(16, 'Em', 66); p.arpege(16, 'Em', 60, 2); p.n(CB, 40, 16, 0, 7, 72)
p.jouer(sys.argv[1])
