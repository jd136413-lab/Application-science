"""Musique de la crevette : 16 mesures de vrais instruments (marimba, cordes pincées, harpe, contrebasse) qui bouclent pile en 34 s.
python crevette_musique.py sortie.wav"""
import sys
from orchestre import *

p = Partition(34.0 / 16)                                              # une mesure = 2,125 s (113 à la noire)
A1 = ((0, 76, 1), (2, 79, 1), (3, 76, 1), (4, 74, 1), (5, 72, 1.5))
A2 = ((0, 74, 1), (2, 79, 1), (3, 74, 1), (4, 71, 1), (5, 67, 1.5))
A3 = ((0, 72, 1), (2, 76, 1), (3, 72, 1), (4, 71, 1), (5, 69, 1.5))
A4 = ((0, 69, 1), (1, 72, 1), (2, 77, 1.5), (4, 76, 1), (5, 74, 1), (6, 72, 1))
G4 = ((0, 71, 1), (1, 74, 1), (2, 79, 1.5), (4, 77, 1), (5, 74, 1), (6, 71, 1))
F5 = ((0, 72, 1), (2, 76, 1), (4, 79, 1.5), (6, 84, 2))
# 0 → 4,2 : l'accroche, juste la contrebasse et le marimba
for m, a, c in ((0, 'C', A1), (1, 'G', A2)): p.basse(m, a); p.chant(m, c, v=76)
# 4,2 → 8,5 : la règle, la pince
for m, a, c in ((2, 'Am', A3), (3, 'F', A4)): p.basse(m, a); p.pompe(m, a); p.chant(m, c); p.balais(m)
# 8,5 → 14,9 : le ralenti, tout devient doux
for m, a in ((4, 'C'), (5, 'Em'), (6, 'F')): p.cordes(m, a, 84); p.arpege(m, a, 78); p.n(CB, ACC[a][0], m, 0, 7, 70)
for m, x in ((5, 83), (6, 81)): p.n(VIB, x, m, 0, 6, 72)
# 14,9 → 17 : elle s'écrase, la musique s'efface
p.cordes(7, 'G', 84, 6.5); p.arpege(7, 'G', 74, 2)
# 17 → 21,2 : le petit soleil, large et chaud
for m, a in ((8, 'F'), (9, 'G')): p.cordes(m, a, 74); p.arpege(m, a, 66); p.basse(m, a); p.chant(m, ((0, 84 if m == 8 else 83, 4), (4, 81 if m == 8 else 79, 4)), VIB, 60)
# 21,2 → 31,9 : le thème revient, avec tout le monde
for m, a, c in ((10, 'C', A1), (11, 'G', A2), (12, 'Am', A3), (13, 'F', A4), (14, 'C', F5)):
    p.basse(m, a); p.pompe(m, a); p.chant(m, c); p.balais(m)
    if m > 11: p.cordes(m, a, 48)
# 31,9 → 34 : on revient au début
p.basse(15, 'G'); p.pompe(15, 'G', 52); p.chant(15, G4, v=78)

p.jouer(sys.argv[1])
