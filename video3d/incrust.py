"""Outils communs des incrustations (18/12/2026) : petits dessins ASS dans le repère 1080 × 1920 de l'image finale,
nombres à la française, découpage du temps image par image. Utilisés par projets/<sujet>/incrustations.py."""
import math

IPS = 30
BLANC, NOIR, JAUNE = "#FFFFFF", "#0B0E26", "#FFD84A"

STYLES = [
    "Style: Txt,{POLICE},48,&H00FFFFFF,&H00FFFFFF,&H00260E0B,&H90000000,-1,0,0,0,100,100,0,0,1,5,0,5,0,0,0,1",
    "Style: Trace,{POLICE},20,&HFF000000,&HFF000000,&H00FFFFFF,&HFF000000,0,0,0,0,100,100,0,0,1,3,0,7,0,0,0,1",
    "Style: Plein,{POLICE},20,&H00FFFFFF,&H00FFFFFF,&H00000000,&HFF000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
    "Style: Puce2,{POLICE},56,&H00FFFFFF,&H00FFFFFF,&H40260E0B,&H90000000,-1,0,0,0,100,100,1,0,3,18,0,5,0,0,0,1",
]


def c_ass(h):
    h = h.lstrip("#")
    return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&"


def nombre(v, nd, langue):
    s = f"{v:.{nd}f}"
    return s.replace(".", ",") if langue == "fr" else s


def cm(v_m, langue):
    v = v_m * 100
    return f"{v:.0f} cm" if v < 99.5 else f"{nombre(v_m, 2, langue)} m"


def _fad(t0, t1, fad):
    """18/12 : pas de fondu sur un morceau trop court (dessins refaits à chaque image) : sinon tout clignote."""
    if not fad or (fad[0] == 0 and fad[1] == 0) or t1 - t0 < (fad[0] + fad[1]) / 1000 + 0.1:
        return ""
    return f"\\fad({fad[0]},{fad[1]})"


class Dessin:
    """Petites fonctions de dessin ASS : tout est posé dans un repère 1080 × 1920 (\\an7\\pos(0,0))."""

    def __init__(self, evt):
        self.evt = evt

    def texte(self, t0, t1, x, y, s, taille=48, coul=BLANC, an=5, fad=(80, 120), pop=False, couche=4, extra=""):
        anim = (r"\fscx60\fscy60\t(0,120,\fscx108\fscy108)\t(120,200,\fscx100\fscy100)"
                if pop and t1 - t0 > 0.3 else "")
        self.evt(couche, t0, t1, "Txt", f"{{{_fad(t0, t1, fad)}\\an{an}\\pos({x:.0f},{y:.0f})\\fs{taille}"
                                       f"\\c{c_ass(coul)}{anim}{extra}}}{s}")

    def puce(self, t0, t1, x, y, s, fond, taille=56, coul=BLANC, couche=5):
        self.evt(couche, t0, t1, "Puce2", f"{{\\fad(60,150)\\an5\\pos({x:.0f},{y:.0f})\\fs{taille}\\c{c_ass(coul)}"
                                          f"\\3c{c_ass(fond)}\\fscx60\\fscy60\\t(0,120,\\fscx108\\fscy108)"
                                          f"\\t(120,200,\\fscx100\\fscy100)}}{s}")

    def trait(self, t0, t1, pts, coul=BLANC, ep=3, alpha="00", couche=3, fad=(0, 0)):
        """Ligne (ouverte) : le chemin fait l'aller-retour, seul le contour est visible."""
        if len(pts) < 2:
            return
        aller = [f"{x:.1f} {y:.1f}" for x, y in pts]
        chemin = "m " + aller[0] + " l " + " ".join(aller[1:] + aller[-2::-1])
        self.evt(couche, t0, t1, "Trace", f"{{{_fad(t0, t1, fad)}\\an7\\pos(0,0)\\bord{ep}\\3c{c_ass(coul)}"
                                          f"\\3a&H{alpha}&\\p1}}{chemin}{{\\p0}}")

    def pointilles(self, t0, t1, p0, p1, coul=BLANC, ep=2.5, pas=16, couche=3, fad=(0, 0)):
        n = max(1, int(math.dist(p0, p1) / pas))
        for i in range(0, n, 2):
            a, b = i / n, min(1.0, (i + 1) / n)
            self.trait(t0, t1, [(p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a),
                                (p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b)], coul, ep, couche=couche,
                       fad=fad)

    def poly(self, t0, t1, pts, coul=BLANC, alpha="00", couche=2, fad=(0, 0)):
        chemin = "m " + " l ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        self.evt(couche, t0, t1, "Plein", f"{{{_fad(t0, t1, fad)}\\an7\\pos(0,0)\\c{c_ass(coul)}\\1a&H{alpha}&"
                                          f"\\p1}}{chemin}{{\\p0}}")

    def rond(self, t0, t1, x, y, r, coul, couche=4):
        k = 0.5523 * r
        chemin = (f"m {x - r:.1f} {y:.1f} b {x - r:.1f} {y - k:.1f} {x - k:.1f} {y - r:.1f} {x:.1f} {y - r:.1f} "
                  f"b {x + k:.1f} {y - r:.1f} {x + r:.1f} {y - k:.1f} {x + r:.1f} {y:.1f} "
                  f"b {x + r:.1f} {y + k:.1f} {x + k:.1f} {y + r:.1f} {x:.1f} {y + r:.1f} "
                  f"b {x - k:.1f} {y + r:.1f} {x - r:.1f} {y + k:.1f} {x - r:.1f} {y:.1f}")
        self.evt(couche, t0, t1, "Plein", f"{{\\an7\\pos(0,0)\\c{c_ass(coul)}\\p1}}{chemin}{{\\p0}}")

    def fleche(self, t0, t1, p0, p1, coul, ep=7, tete=22, couche=4):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        n = math.hypot(dx, dy)
        if n < 6:
            return
        ux, uy = dx / n, dy / n
        base = (p1[0] - ux * tete, p1[1] - uy * tete)
        self.trait(t0, t1, [p0, base], coul, ep / 2, couche=couche)
        self.poly(t0, t1, [p1, (base[0] - uy * tete * 0.6, base[1] + ux * tete * 0.6),
                           (base[0] + uy * tete * 0.6, base[1] - ux * tete * 0.6)], coul, couche=couche)

    def cadre(self, t0, t1, x0, y0, x1, y1, fad=(200, 200)):
        r = 26
        chemin = (f"m {x0 + r} {y0} l {x1 - r} {y0} b {x1} {y0} {x1} {y0} {x1} {y0 + r} l {x1} {y1 - r} "
                  f"b {x1} {y1} {x1} {y1} {x1 - r} {y1} l {x0 + r} {y1} b {x0} {y1} {x0} {y1} {x0} {y1 - r} "
                  f"l {x0} {y0 + r} b {x0} {y0} {x0} {y0} {x0 + r} {y0}")
        self.evt(1, t0, t1, "Plein", f"{{{_fad(t0, t1, fad)}\\an7\\pos(0,0)\\c{c_ass(NOIR)}\\1a&H50&\\p1}}"
                                     f"{chemin}{{\\p0}}")


def images(t0, t1):
    """Une tranche de temps par image entre t0 et t1."""
    i0, i1 = int(math.floor(t0 * IPS + 1e-6)), int(math.ceil(t1 * IPS - 1e-6))
    for i in range(i0, i1):
        yield i / IPS, (i + 1) / IPS


