"""Pont Python ↔ moteur 3D en C (r3d.c) pour les vidéos 2D : on décrit des sphères et des capsules dans le repère
des scènes (540 × 960, y vers le bas, z = profondeur), le C les calcule en vraie 3D et l'image (PNG transparent) est
insérée dans le SVG à sa place, sous ou sur les autres calques.

    sc = Scene3D(temps=s, lumiere=(-1, -0.4, -0.7))
    sc.sphere(270, 430, 0, 120, "terre", rot=rot_y(s * 0.3) @ rot_z(23.4), nuages=0.8, villes=1)
    c += sc.svg()

Repère : x, y en unités de scène (le centre de l'écran est 270, 480) ; z > 0 s'éloigne, z < 0 se rapproche.
« recul » = distance de la caméra au plan z = 0 (plus grand = perspective plus plate).
"""
import base64
import hashlib
import math
import os
import subprocess

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.join(ICI, "r3d.c")
_CACHE = os.environ.get("R3D_CACHE", "/tmp/r3d_cache")
_BIN = None

MATS = {"plastique": 0, "soleil": 1, "terre": 2, "lune": 3, "neutrons": 4, "lumiere": 5, "verre": 6, "gazeuse": 7,
        "sucre": 8}


def _binaire():
    global _BIN
    if _BIN:
        return _BIN
    os.makedirs(_CACHE, exist_ok=True)
    h = hashlib.md5(open(_SRC, "rb").read()).hexdigest()[:10]
    b = os.path.join(_CACHE, f"r3d_{h}")
    if not os.path.exists(b):
        tmp = b + f".{os.getpid()}"
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-w", "-o", tmp, _SRC, "-lm"], check=True)
        os.replace(tmp, b)
    _BIN = b
    return b


def rot_x(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def _rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


class Scene3D:
    def __init__(self, temps=0.0, lumiere=(-1.0, -0.5, -0.8), recul=1000.0, finesse=2, echelle=1.4):
        self.temps, self.lumiere, self.recul, self.ss, self.e = temps, lumiere, recul, finesse, echelle
        self.prims = []        # (ligne de commande, centre écran x, y, rayon écran) en unités de scène

    # --- conversions (unités de scène → caméra) : à la profondeur z = 0, 1 unité de x vaut 1 unité à l'écran
    def _cam(self, x, y, z):
        Z = self.recul + z
        return ((x - 270) * Z / self.recul, (y - 480) * Z / self.recul, Z)

    def _ecran(self, X, Y, Z):
        return (270 + X * self.recul / Z, 480 + Y * self.recul / Z)

    def sphere(self, x, y, z, r, mat="plastique", couleur="#ffffff", rot=None, brillance=0.4, bord=0.0, p=None,
               nuages=0.0, villes=0.0, crateres=3.0, grains=7.0, intensite=1.0, opacite=0.35, bandes=7.0):
        """(x, y) = position À L'ÉCRAN du centre, r = rayon à l'écran (unités de scène), z = profondeur."""
        X, Y, Z = self._cam(x, y, z)
        R = r * Z / self.recul
        m = MATS[mat]
        if p is None:
            p = {0: (brillance, bord, 0), 1: (grains, 0, 0), 2: (nuages, villes, 0), 3: (crateres, 0, 0),
                 4: (0, 0, 0), 5: (intensite, 0, 0), 6: (opacite, 0, 0), 7: (bandes, 0, 0), 8: (0, 0, 0)}[m]
        rot = np.eye(3) if rot is None else np.asarray(rot)
        mm = " ".join(f"{v:.6f}" for v in rot.T.flatten())      # le C veut monde → objet
        rr, gg, bb = _rgb(couleur)
        self.prims.append((f"S {X:.3f} {Y:.3f} {Z:.3f} {R:.3f} {m} {rr:.4f} {gg:.4f} {bb:.4f} {p[0]} {p[1]} {p[2]} {mm}",
                           x, y, r))

    def boite(self, x, y, z, demi, mat="plastique", couleur="#ffffff", rot=None, brillance=0.3, arete=0.0):
        """Boîte centrée en (x, y) à l'écran, profondeur z ; demi = (hx, hy, hz) demi-côtés en unités de scène."""
        X, Y, Z = self._cam(x, y, z)
        f = Z / self.recul
        hx, hy, hz = (v * f for v in demi)
        m = MATS[mat]
        rot = np.eye(3) if rot is None else np.asarray(rot)
        mm = " ".join(f"{v:.6f}" for v in rot.T.flatten())
        rr, gg, bb = _rgb(couleur)
        self.prims.append((f"B {X:.3f} {Y:.3f} {Z:.3f} {hx:.3f} {hy:.3f} {hz:.3f} {m} {rr:.4f} {gg:.4f} {bb:.4f} "
                           f"{brillance} {arete * f} 0 {mm}", x, y, math.sqrt(sum(v * v for v in demi))))

    def capsule(self, a, b, r, mat="plastique", couleur="#ffffff", brillance=0.4, bord=0.0, intensite=1.0):
        """a, b = (x, y, z) en unités de scène (x, y vus à la profondeur 0) ; r = rayon à la profondeur 0."""
        A, B = self._cam(*a), self._cam(*b)
        zc = (A[2] + B[2]) / 2
        m = MATS[mat]
        p = (intensite, 0, 0) if m == 5 else (brillance, bord, 0)
        rr, gg, bb = _rgb(couleur)
        sa, sb = self._ecran(*A), self._ecran(*B)
        R = r * zc / self.recul
        self.prims.append((f"C {A[0]:.3f} {A[1]:.3f} {A[2]:.3f} {B[0]:.3f} {B[1]:.3f} {B[2]:.3f} {R:.3f} {m} "
                           f"{rr:.4f} {gg:.4f} {bb:.4f} {p[0]} {p[1]} {p[2]}",
                           (sa[0] + sb[0]) / 2, (sa[1] + sb[1]) / 2, math.dist(sa, sb) / 2 + r * 1.2))

    def svg(self, opacite=1.0):
        if not self.prims or opacite <= 0.001:
            return ""
        k = float(os.environ.get("R3D_LARGEUR", "1080")) / 540 * self.e   # pixels par unité de scène
        # une sphère hors de l'axe se projette en ellipse un peu plus grande que son rayon : marge large
        def m(p):
            return p[3] * (1.12 + 0.6 * math.hypot(p[1] - 270, p[2] - 480) / self.recul) + 6
        x0 = min(p[1] - m(p) for p in self.prims)
        x1 = max(p[1] + m(p) for p in self.prims)
        y0 = min(p[2] - m(p) for p in self.prims)
        y1 = max(p[2] + m(p) for p in self.prims)
        x0, y0 = max(x0, -60), max(y0, -60)
        x1, y1 = min(x1, 600), min(y1, 1020)
        if x1 <= x0 or y1 <= y0:
            return ""
        px0, py0 = int(math.floor(x0 * k)), int(math.floor(y0 * k))
        pw, ph = int(math.ceil(x1 * k)) - px0, int(math.ceil(y1 * k)) - py0
        FW, FH = int(540 * k), int(960 * k)
        # la zone peut déborder de l'écran : on décale l'origine du cadre au lieu de couper
        entree = (f"CADRE {FW} {FH} {self.recul * k:.3f}\nZONE {px0} {py0} {pw} {ph}\nSS {self.ss}\n"
                  f"LUMIERE {self.lumiere[0]} {self.lumiere[1]} {self.lumiere[2]}\nTEMPS {self.temps:.4f}\n"
                  + "\n".join(p[0] for p in self.prims) + "\n")
        cle = hashlib.md5(entree.encode()).hexdigest()
        chemin = os.path.join(_CACHE, cle + ".png")
        if os.path.exists(chemin):
            data = open(chemin, "rb").read()
        else:
            brut = subprocess.run([_binaire()], input=entree.encode(), capture_output=True, check=True).stdout
            img = np.frombuffer(brut, np.uint8).reshape(ph, pw, 4)
            import cv2
            ok, enc = cv2.imencode(".png", cv2.cvtColor(img, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 1])
            data = enc.tobytes()
            try:
                with open(chemin + f".{os.getpid()}", "wb") as f:
                    f.write(data)
                os.replace(chemin + f".{os.getpid()}", chemin)
            except OSError:
                pass
        b64 = base64.b64encode(data).decode()
        op = f' opacity="{opacite:.3f}"' if opacite < 0.999 else ""
        return (f'<image x="{px0 / k:.3f}" y="{py0 / k:.3f}" width="{pw / k:.3f}" height="{ph / k:.3f}"{op} '
                f'preserveAspectRatio="none" href="data:image/png;base64,{b64}"/>')
