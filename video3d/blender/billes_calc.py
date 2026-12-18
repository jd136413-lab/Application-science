"""Calculs de la vidéo « Quelle bille gagne ? » sans Blender (18/12/2026, version 2).

Utilisé à la fois par la scène 3D (plans_billes.py) et par les incrustations du montage (incrustations/billes.py) :
même physique, même minutage, même caméra, donc les chronos, les cotes et les flèches tombent pile sur les billes.

Physique exacte : bille pleine qui roule sans glisser (g' = 5/7 g), sans frottement, départ arrêté.
Repère : x vers la droite, z vers le haut, y = profondeur (la caméra regarde vers +y).
"""
import math

import numpy as np

G = 9.81 * 5 / 7                 # bille pleine qui roule : l'énergie se partage entre avancer et tourner
H = 0.50                         # dénivelé entre départ et arrivée (m)
L = math.pi / 2 * H              # largeur : la cycloïde finit exactement à son point le plus bas
R_CYC = H / 2                    # rayon du cercle qui engendre la cycloïde
A = (-L / 2, 0.62)               # départ (x, z)
RB = 0.036                       # rayon des billes
ECART_RAIL = 0.016               # demi-écart entre les deux rails d'une piste
R_RAIL = 0.0055
PROF = {"A": 0.26, "B": 0.0, "C": -0.26}   # profondeur : A droite (au fond), B courbe, C plongée (devant)
COUL_RVB = {"A": (0.95, 0.16, 0.14), "B": (1.0, 0.72, 0.05), "C": (0.10, 0.75, 0.30)}
COUL_HEX = {"A": "#F2463A", "B": "#FFB81C", "C": "#2FC45A"}
T_DEPART = 0.35                  # départ 0,35 s après le début du plan p2
N = 4000
IPS = 30


def _chemin(sorte):
    u = np.linspace(0, 1, N)
    if sorte == "A":                                   # ligne droite
        x, z = L * u, -H * u
    elif sorte == "B":                                 # cycloïde (brachistochrone)
        th = np.pi * u
        x, z = R_CYC * (th - np.sin(th)), -R_CYC * (1 - np.cos(th))
    else:                                              # plongée : descend sous l'arrivée puis remonte
        x, z = L * u, -H * u - 0.35 * np.sin(np.pi * u)
    return x + A[0], z + A[1]


class Piste:
    def __init__(self, sorte, y=None):
        self.sorte = sorte
        self.y = PROF[sorte] if y is None else y
        self.x, self.z = _chemin(sorte)
        ds = np.hypot(np.diff(self.x), np.diff(self.z))
        self.s = np.concatenate([[0], np.cumsum(ds)])
        self.longueur = float(self.s[-1])
        chute = A[1] - (self.z[:-1] + self.z[1:]) / 2
        v = np.sqrt(2 * G * np.maximum(chute, 1e-9))
        self.t = np.concatenate([[0], np.cumsum(ds / v)])        # temps d'arrivée à chaque point (départ arrêté)
        self.duree = float(self.t[-1])
        tx, tz = np.gradient(self.x), np.gradient(self.z)
        n = np.hypot(tx, tz)
        self.tx, self.tz = tx / n, tz / n
        self.nx, self.nz = -tz / n, tx / n                        # normale vers le haut (tangente tournée de 90°)

    def point(self, s, decal=0.0):
        """Point de la ligne des rails à l'abscisse curviligne s, décalé le long de la normale."""
        s = min(max(s, 0.0), self.s[-1])
        x = np.interp(s, self.s, self.x) + decal * np.interp(s, self.s, self.nx)
        z = np.interp(s, self.s, self.z) + decal * np.interp(s, self.s, self.nz)
        return float(x), float(z)

    def tangente(self, s):
        s = min(max(s, 0.0), self.s[-1])
        return float(np.interp(s, self.s, self.tx)), float(np.interp(s, self.s, self.tz))

    def abscisse(self, tau):
        """Abscisse curviligne de la bille au temps physique tau (s) après le départ."""
        if tau <= 0:
            return 0.0
        return float(np.interp(tau, self.t, self.s))

    def vitesse(self, tau):
        """Vitesse (m/s) au temps physique tau : énergie conservée, v = racine(2 g' × hauteur descendue)."""
        if tau <= 0:
            return 0.0
        tau = min(tau, self.duree)
        z = float(np.interp(self.abscisse(tau), self.s, self.z))
        return math.sqrt(max(0.0, 2 * G * (A[1] - z)))

    def centre_bille(self, s):
        """Centre de la bille (x, y, z) posée sur les rails à l'abscisse s."""
        x, z = self.point(s, RB_SUR_RAILS)
        return x, self.y, z


# hauteur du centre de la bille au-dessus de la ligne des rails (posée entre deux rails écartés de 2 × ECART_RAIL)
RB_SUR_RAILS = math.sqrt((RB + R_RAIL) ** 2 - ECART_RAIL ** 2)


def pistes():
    return {k: Piste(k) for k in "ABC"}


# ----------------------------------------------------------------------------- tautochrone
W_TAUTO = math.sqrt(G / (4 * R_CYC))
T_BAS = math.pi * math.sqrt(R_CYC / G)            # temps pour atteindre le bas, d'où qu'on parte
THETA0 = {"A": 0.0, "B": 0.40 * math.pi, "C": 0.68 * math.pi}


def tautochrone(theta0, tau):
    """Bille lâchée sur la cycloïde au paramètre theta0 : position (theta) au temps tau.
    Abscisse depuis le bas s = 4 r cos(theta/2), mouvement s(t) = s0 cos(w t) : le bas est atteint au bout de
    pi·racine(r/g'), d'où qu'elle parte."""
    s0 = 4 * R_CYC * math.cos(theta0 / 2)
    s = s0 * math.cos(W_TAUTO * min(max(tau, 0.0), T_BAS))
    return 2 * math.acos(max(-1.0, min(1.0, s / (4 * R_CYC))))


def s_theta(theta):
    """Abscisse curviligne depuis le départ de la cycloïde pour le paramètre theta."""
    return 4 * R_CYC * (1 - math.cos(theta / 2))


def hauteur_theta(theta):
    """Hauteur (m) au-dessus du point le plus bas de la cycloïde."""
    return R_CYC * (1 + math.cos(theta))


# ----------------------------------------------------------------------------- minutage (d'après le calage)
class Temps:
    def __init__(self, calage):
        self.c = calage or {"ips": IPS, "plans": []}
        self.ips = self.c.get("ips", IPS)

    def plan(self, pid):
        """(début en s, durée en s) du plan, ou (0, 4) sans calage."""
        for p in self.c["plans"]:
            if p["id"] == pid:
                return p["debut_image"] / self.ips, p["images"] / self.ips
        return 0.0, 4.0

    def ralenti_course(self):
        """La course (p2 → p3) : la courbe arrive 0,6 s avant la fin de p2. Renvoie (facteur, temps du départ)."""
        d2, D2 = self.plan("p2")
        k = max(1.0, (D2 - T_DEPART - 0.6) / Piste("B").duree)
        return k, d2 + T_DEPART

    def tau_course(self, t):
        k, t0 = self.ralenti_course()
        return (t - t0) / k

    def ralenti_replay(self):
        """Le rejeu de p4 : un peu plus lent, la courbe arrive à 80 % du plan."""
        d4, D4 = self.plan("p4")
        return max(1.0, (D4 * 0.80 - 0.25) / Piste("B").duree), d4 + 0.25

    def tau_replay(self, t):
        k, t0 = self.ralenti_replay()
        return (t - t0) / k

    def ralenti_tauto(self):
        d6, D6 = self.plan("p6")
        return max(1.0, min(7.0, (D6 * 0.5) / T_BAS)), d6 + 0.15

    def tau_tauto(self, t):
        k, t0 = self.ralenti_tauto()
        return (t - t0) / k


# ----------------------------------------------------------------------------- caméra
# Vue de trois quarts presque de profil, au téléobjectif : on lit la forme des pistes comme sur un schéma, et la
# place libre au-dessus et au-dessous sert aux chronos et au graphique de vitesse.
# (azimut °, élévation °, distance m, cible (x, y, z), focale mm) au début et à la fin du plan.
CAMERAS = {
    "p1": ((17, 13, 3.75, (-0.05, 0.0, 0.31), 52), (15, 12, 3.55, (-0.05, 0.0, 0.31), 52)),
    "p2": ((15, 12, 3.55, (-0.05, 0.0, 0.31), 52), (15, 12, 3.55, (-0.05, 0.0, 0.31), 52)),
    "p3": ((15, 12, 3.55, (-0.05, 0.0, 0.31), 52), (13, 10, 3.25, (0.03, 0.0, 0.27), 52)),
    "p4": ((19, 14, 3.55, (-0.05, 0.0, 0.31), 52), (17, 13, 3.45, (-0.05, 0.0, 0.31), 52)),
    "p5": ((17, 13, 3.55, (-0.05, 0.0, 0.35), 52), (15, 12, 3.40, (-0.05, 0.0, 0.35), 52)),
    "p6": ((15, 12, 3.40, (-0.05, 0.0, 0.35), 52), (17, 13, 3.75, (-0.05, 0.0, 0.31), 52)),
}
CAPTEUR = 36.0                   # mm, appliqué à la hauteur de l'image (format vertical, sensor_fit AUTO)


def _lisse(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def camera_a(pid, u):
    """Position, cible et focale de la caméra du plan pid à la fraction u (0 → 1) du plan."""
    a, b = CAMERAS[pid]
    k = _lisse(u)
    az, el, d = (a[i] + (b[i] - a[i]) * k for i in range(3))
    cible = tuple(a[3][i] + (b[3][i] - a[3][i]) * k for i in range(3))
    f = a[4] + (b[4] - a[4]) * k
    az, el = math.radians(az), math.radians(el)
    pos = (cible[0] + d * math.cos(el) * math.sin(az), cible[1] - d * math.cos(el) * math.cos(az),
           cible[2] + d * math.sin(el))
    return pos, cible, f


def projeter(p, pos, cible, f, largeur=1080, hauteur=1920):
    """Point 3D → pixel de l'image finale (même convention que la caméra Blender « TRACK_TO », haut = +z)."""
    fx, fy, fz = (cible[i] - pos[i] for i in range(3))
    n = math.sqrt(fx * fx + fy * fy + fz * fz)
    fx, fy, fz = fx / n, fy / n, fz / n
    rx, ry, rz = fy * 1 - fz * 0, fz * 0 - fx * 1, 0.0          # droite = avant × z
    n = math.sqrt(rx * rx + ry * ry)
    rx, ry = rx / n, ry / n
    ux, uy, uz = ry * fz - rz * fy, rz * fx - rx * fz, rx * fy - ry * fx   # haut = droite × avant
    dx, dy, dz = (p[i] - pos[i] for i in range(3))
    prof = dx * fx + dy * fy + dz * fz
    echelle = f / CAPTEUR * hauteur
    x = largeur / 2 + (dx * rx + dy * ry + dz * rz) / prof * echelle
    y = hauteur / 2 - (dx * ux + dy * uy + dz * uz) / prof * echelle
    return x, y
