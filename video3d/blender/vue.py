"""Projection d'un point 3D sur l'image finale, avec la même convention que les caméras Blender de la chaîne
(capteur de 36 mm sur la hauteur de l'image verticale). Sans Blender : utilisable au montage (incrustations)."""
import math

CAPTEUR = 36.0


def _norm(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _vect(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def repere(pos, cible, haut=(0.0, 0.0, 1.0)):
    """(avant, droite, haut de l'image) de la caméra."""
    av = _norm(tuple(cible[i] - pos[i] for i in range(3)))
    dr = _norm(_vect(av, haut))
    hi = _vect(dr, av)
    return av, dr, hi


def projeter(p, pos, cible, f, haut=(0.0, 0.0, 1.0), largeur=1080, hauteur=1920):
    av, dr, hi = repere(pos, cible, haut)
    d = tuple(p[i] - pos[i] for i in range(3))
    prof = sum(d[i] * av[i] for i in range(3))
    e = f / CAPTEUR * hauteur
    return (largeur / 2 + sum(d[i] * dr[i] for i in range(3)) / prof * e,
            hauteur / 2 - sum(d[i] * hi[i] for i in range(3)) / prof * e)


def lisse(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def interpoler(a, b, u):
    """Mélange de deux poses (pos, cible, focale, haut) avec un départ et une arrivée en douceur."""
    k = lisse(u)
    m = lambda x, y: tuple(x[i] + (y[i] - x[i]) * k for i in range(3))
    return m(a[0], b[0]), m(a[1], b[1]), a[2] + (b[2] - a[2]) * k, _norm(m(a[3], b[3]))
