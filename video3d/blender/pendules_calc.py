"""Calculs de « Les pendules qui dansent » (version 2, 18/12/2026) sans Blender : partagés par la scène 3D
(plans_pendules.py) et les incrustations du montage (longueurs, compteurs d'allers-retours, chrono).

15 pendules indépendants. Le pendule n fait exactement N0 + n allers-retours pendant la vidéo (durée G = 30 s ; la vidéo
dure 31,5 s, « duree_totale ») : période T_n = G / (N0 + n). Longueur exacte pour l'amplitude choisie (correction des
grands angles : T = 2π·racine(l/g)·(1 + θ0²/16 + 11 θ0⁴/3072)). À la dernière image, tous ont fini un nombre entier
d'allers-retours : l'image est identique à la première, la vidéo boucle.
Repère : x le long de la poutre, y = sens du balancement, z vers le haut.
"""
import colorsys
import math

from vue import interpoler

NB, N0 = 15, 20
G_DEFAUT = 30.0
g = 9.81
ECART = 0.055                    # distance entre deux pendules le long de la poutre (m)
R_BOULE = 0.024
Z_POUTRE = 0.76
D_LACHER = 0.07                  # tous lâchés du même plan : même écart sur le côté (comme les vrais montages)
IPS = 30


def duree(calage=None):
    """Durée d'un cycle complet (réalignement) : 30 s. La vidéo dure 1,5 s de plus pour qu'on voie le réalignement
    (puis elle repart au début, où les pendules sont presque encore alignés)."""
    return G_DEFAUT


def periode(n, G):
    return G / (N0 + n)


def _longueur(n, G):
    T = periode(n, G)
    l = g * (T / (2 * math.pi)) ** 2
    for _ in range(30):                          # amplitude et longueur dépendent l'une de l'autre
        th = math.asin(min(0.99, D_LACHER / l))
        l = g * (T / (2 * math.pi * (1 + th ** 2 / 16 + 11 * th ** 4 / 3072))) ** 2
    return l


_CACHE = {}


def longueur(n, G):
    k = (n, round(G, 4))
    if k not in _CACHE:
        _CACHE[k] = _longueur(n, G)
    return _CACHE[k]


def theta0(n, G):
    return math.asin(D_LACHER / longueur(n, G))


def angle(n, t, G):
    return theta0(n, G) * math.cos(2 * math.pi * (N0 + n) * t / G)


def x_pivot(n):
    return (n - (NB - 1) / 2) * ECART


def boule(n, t, G):
    """Centre de la boule n à l'instant t (s depuis le début de la vidéo)."""
    l, a = longueur(n, G), angle(n, t, G)
    return x_pivot(n), l * math.sin(a), Z_POUTRE - l * math.cos(a)


def allers_retours(n, t, G):
    """Allers-retours terminés à l'instant t (affichage : la dernière image compte le dernier, qui finit pile)."""
    return min(N0 + n, int(math.floor(t / periode(n, G) + 1e-6)))


def couleur(n):
    return colorsys.hsv_to_rgb(n / NB * 0.85, 1.0, 0.85)


def couleur_hex(n):
    r, v, b = colorsys.hsv_to_rgb(n / NB * 0.85, 0.75, 1.0)
    return f"#{int(r * 255):02X}{int(v * 255):02X}{int(b * 255):02X}"


# ----------------------------------------------------------------------------- caméras (pos, cible, focale, haut)
def _dessus(d=2.75, el=80, cible=(0.0, 0.0, 0.40), f=50):
    e = math.radians(el)
    return ((cible[0], cible[1] - d * math.cos(e), cible[2] + d * math.sin(e)), cible, f, (-1.0, 0.0, 0.0))


BEAU_A = ((0.98, -1.50, 0.66), (0.03, 0.0, 0.43), 40, (0.0, 0.0, 1.0))
BEAU_B = ((0.88, -1.36, 0.62), (0.03, 0.0, 0.43), 40, (0.0, 0.0, 1.0))
DESSUS = _dessus()
DESSUS_PRES = _dessus(d=2.55)
CAMERAS = {"p1": (BEAU_A, BEAU_B), "p2": (DESSUS_PRES, DESSUS), "p3": (DESSUS, DESSUS), "p4": (DESSUS, DESSUS),
           "p5": (DESSUS, DESSUS_PRES)}


def camera_a(pid, u):
    a, b = CAMERAS.get(pid, (DESSUS, DESSUS))
    return interpoler(a, b, u)
