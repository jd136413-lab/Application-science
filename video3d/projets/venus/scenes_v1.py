# Plans de la vidéo « Sur Vénus, un jour dure plus qu'une année » (15/12/2026), grille qualité v2.
# Exécuté par projets/venus-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : deux compteurs côte à côte. Vénus fait le tour du Soleil (225 jours) pendant qu'un drapeau planté sur
# elle tourne au ralenti (243 jours pour un tour) ; quand l'année est finie, le drapeau n'a pas fini son tour.
# Puis la surface : le Soleil se lève à l'ouest (rotation rétrograde).
# Faits (NASA, Royal Museums Greenwich) : rotation sidérale 243 jours terrestres, rétrograde ; révolution 224,7 jours.
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

VENUS = "#E9C47A"

T = {
    "en": {"jour": "1 DAY", "annee": "1 YEAR", "jours": "days", "tour_soleil": "around the Sun", "tour_elle": "one spin",
           "ralenti": "slow motion", "ouest": "WEST", "est": "EAST", "envers": "backwards", "fini": "done!", "pasfini": "not yet",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"jour": "1 JOUR", "annee": "1 ANNÉE", "jours": "jours", "tour_soleil": "tour du Soleil", "tour_elle": "un tour sur elle-même",
           "ralenti": "au ralenti", "ouest": "OUEST", "est": "EST", "envers": "à l'envers", "fini": "fini !", "pasfini": "pas fini",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


def venus(cx, cy, r, s, angle=0.0, drapeau=True, lumiere=(-0.7, -0.3, -0.65)):
    """Vénus en volume (nuages jaunes) qui a tourné de « angle » degrés ; un drapeau planté à l'équateur."""
    R = _r3d()
    sc = R.Scene3D(temps=s, lumiere=lumiere)
    rot = R.rot_y(angle)
    sc.sphere(cx, cy, 0, r, "gazeuse", VENUS, rot=R.rot_z(4) @ rot, bandes=1.6)
    c = (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.12:.1f}" fill="#FFD27A" opacity="0.25" filter="url(#lueur)"/>' + sc.svg())
    # bandes de nuages (2D, légères) qui suivent la rotation
    cid = f"cv{int(cx)}{int(cy)}"
    c += f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath><g clip-path="url(#{cid})" opacity="0.12">'
    for k in range(5):
        y = cy - r * 0.7 + k * r * 0.35
        dx = (angle / 360 * 2 * r * 1.5 + k * 40) % (2 * r) - r
        c += f'<path d="M{cx - r * 2 + dx:.1f} {y:.1f} q {r * 0.5:.1f} {-r * 0.12:.1f} {r:.1f} 0 t {r:.1f} 0 t {r:.1f} 0 t {r:.1f} 0" stroke="#fff4d6" stroke-width="{r * 0.08:.1f}" fill="none"/>'
    c += "</g>"
    if drapeau:
        x, y, vis = point_sur_sphere(cx, cy, r, 0, 0, R.rot_z(4) @ rot)
        if vis:
            c += (f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y - r * 0.35:.1f}" stroke="#fff" stroke-width="{max(2, r * 0.03):.1f}"/>'
                  f'<path d="M{x:.1f} {y - r * 0.35:.1f} l {r * 0.22:.1f} {r * 0.06:.1f} l {-r * 0.22:.1f} {r * 0.06:.1f} Z" fill="{ROUGE}"/>')
    return c


def anneau_prog(x, y, r, v, coul, haut, bas, k=1.0):
    """Jauge circulaire (0 → 1)."""
    v = max(0.0, min(1.0, v))
    a = 2 * math.pi * v
    c = f'<circle cx="0" cy="0" r="{r}" fill="#0b0e26" opacity="0.85" stroke="#ffffff22" stroke-width="10"/>'
    if v > 0:
        if v >= 0.999:
            c += f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{coul}" stroke-width="10"/>'
        else:
            x1, y1 = r * math.sin(a), -r * math.cos(a)
            c += f'<path d="M0 {-r} A {r} {r} 0 {1 if v > 0.5 else 0} 1 {x1:.1f} {y1:.1f}" fill="none" stroke="{coul}" stroke-width="10" stroke-linecap="round"/>'
    c += gros(0, -2, haut, 24, "#fff") + gros(0, 20, bas, 12, "#aab3d6", contour=False)
    return groupe(c, x, y, k)


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """« Sur Vénus, un jour dure plus longtemps qu'une année. »"""
    c = venus(270, 470, 140, s, -s * 8)
    c += groupe(gros(0, 0, T["jour"], 40, JAUNE), 140, 340 - 20 + 0, pop(s, D * 0.2, 0.3))
    c += groupe(gros(0, 0, "&gt;", 54, ORANGE), 270, 320, pop(s, D * 0.45, 0.3))
    c += groupe(gros(0, 0, T["annee"], 40, CYAN), 400, 340 - 20, pop(s, D * 0.6, 0.3))
    c += eclat(s, D * 0.45, 270, 300, 80, ORANGE)
    return ouvrir("#140c2e", "#2a1640", 90, 1, s) + camera(c, mix(1.12, 1.0, sortie(prog(s, 0, D))) * zoom_coup(s, D * 0.45, 0.05), 270, 450) + fin()


def orbite(s, v, cx=270, cy=440, rx=190, ry=110, trace=True):
    """Soleil au centre, orbite en perspective, Vénus à la fraction v de son tour."""
    c = soleil3d(cx, cy, 46, s, couronne=0.8)
    c += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#ffffff33" stroke-width="2" stroke-dasharray="6 6"/>'
    a = math.pi / 2 - 2 * math.pi * v
    if trace and v > 0.005:
        n = 60
        pts = [(cx + rx * math.cos(math.pi / 2 - 2 * math.pi * v * k / n), cy + ry * math.sin(math.pi / 2 - 2 * math.pi * v * k / n)) for k in range(n + 1)]
        c += f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{CYAN}" stroke-width="4" stroke-linecap="round"/>'
    return c, (cx + rx * math.cos(a), cy + ry * math.sin(a))


def p2(s, D):
    """« Pour faire le tour du Soleil, Vénus met 225 jours terrestres. C'est son année. »"""
    v = doux(prog(s, 0.2, D * 0.85))
    c, (x, y) = orbite(s, v)
    c += venus(x, y, 26, s, drapeau=False)
    j = int(225 * v)
    c += anneau_prog(100, 320, 52, v, CYAN, f"{j}", T["jours"])
    c += etiq(100, 395, T["tour_soleil"], s, 0.2, CYAN, 15)
    if v > 0.99:
        c += groupe(gros(0, 0, T["annee"], 40, CYAN), 350, 320, pop(s, D * 0.85, 0.35))
        c += eclat(s, D * 0.85, 350, 310, 80, CYAN)
    return ouvrir("#140c2e", "#2a1640", 90, 2, s) + c + fin()


def p3(s, D):
    """« Mais pour faire un seul tour sur elle-même, il lui faut 243 jours. Elle tourne au ralenti. »"""
    v = doux(prog(s, 0.2, D * 0.85))
    c = venus(300, 480, 130, s, -360 * v + 20)
    c += anneau_prog(90, 310, 50, v, JAUNE, f"{int(243 * v)}", T["jours"])
    c += etiquette(40, 380, T["tour_elle"], JAUNE, 14, "start")
    c += groupe(gros(0, 0, T["ralenti"], 30, ORANGE), 400, 310, pop(s, D * 0.6, 0.35))
    return ouvrir("#140c2e", "#2a1640", 90, 3, s) + c + fin()


def p4(s, D):
    """« Elle a donc fini le tour du Soleil avant d'avoir fini un tour sur elle-même. »"""
    t = doux(prog(s, 0.1, D * 0.75))
    jours = 225 * t
    c, (x, y) = orbite(s, jours / 225, cy=470, rx=180, ry=100)
    c += venus(x, y, 34, s, -360 * jours / 243 + 20)
    c += anneau_prog(100, 320, 50, jours / 225, CYAN, f"{int(jours)}", T["tour_soleil"])
    c += anneau_prog(430, 320, 50, jours / 243, JAUNE, f"{int(jours)}", T["tour_elle"] if LANGUE == "en" else "sur elle-même")
    if t > 0.99:
        c += etiq(100, 395, T["fini"], s, D * 0.78, VERT, 20) + etiq(420, 395, T["pasfini"] + (" (93 %)" if LANGUE == "fr" else " (93%)"), s, D * 0.82, ROUGE, 14)
        c += eclat(s, D * 0.78, 100, 320, 70, VERT)
    return ouvrir("#140c2e", "#2a1640", 90, 4, s) + c + fin()


def paysage(s, lever):
    """Surface de Vénus (orangée, brumeuse) ; le Soleil se lève à gauche (ouest)."""
    sy = mix(600, 440, sortie(lever))
    c = (f'<circle cx="110" cy="{sy:.1f}" r="38" fill="#FFE8A8"/>'
         f'<circle cx="110" cy="{sy:.1f}" r="110" fill="#FFB020" opacity="0.35" filter="url(#lueur)"/>')
    c += ('<path d="M0 590 L 60 560 L 120 575 L 200 540 L 260 565 L 340 530 L 420 560 L 540 545 L 540 960 L 0 960 Z" fill="#8a4a1e"/>'
          '<path d="M0 620 L 90 600 L 200 615 L 300 595 L 420 612 L 540 600 L 540 960 L 0 960 Z" fill="#6e3612"/>')
    return c


def p5(s, D):
    """« Et elle tourne à l'envers : là-bas, le Soleil se lève à l'ouest. »"""
    cut = D * 0.4
    if s < cut:
        # Vénus tourne dans l'autre sens que la Terre (flèches)
        c = terre3d(150, 470, 70, s, tourne=40, villes=0.5)
        c += venus(390, 470, 70, s, -s * 40)
        c += fleche(110, 580, 190, 580, CYAN, 4) + fleche(430, 580, 350, 580, ORANGE, 5)
        c += etiq(150, 380, "Terre" if LANGUE == "fr" else "Earth", s, 0.1, "#aab3d6", 16)
        c += etiq(390, 380, "Vénus" if LANGUE == "fr" else "Venus", s, 0.1, "#aab3d6", 16)
        c += groupe(gros(0, 0, T["envers"], 34, ORANGE), 270, 300, pop(s, cut * 0.5, 0.3))
        return ouvrir("#140c2e", "#2a1640", 90, 5, s) + c + fin()
    u = s - cut
    c = paysage(s, prog(u, 0.0, D - cut))
    c += etiq(110, 330, "← " + T["ouest"], s, cut + 0.3, JAUNE, 24) + etiq(430, 330, T["est"] + " →", s, cut + 0.3, "#aab3d6", 20)
    return ouvrir("#5a2a18", "#d98a3a", 0, 5, s) + camera(c, mix(1.0, 1.05, prog(u, 0, D)), 270, 480) + fin()


def p6(s, D):
    """« Un jour plus long qu'une année, et un Soleil qui se lève du mauvais côté. » puis bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    c = paysage(s, 1.0)
    c += groupe(venus(0, 0, 70, s, -s * 8, drapeau=False), 400, 330, pop(s, 0.05, 0.4))
    c += groupe(gros(0, 0, T["jour"] + " &gt; " + T["annee"], 34, JAUNE), 250, 250 + 40, pop(s, Dv * 0.2, 0.35))
    c += groupe(f'<circle cx="0" cy="0" r="46" fill="none" stroke="{ORANGE}" stroke-width="5"/>', 110, 440, pop(s, Dv * 0.55, 0.3))
    c = fondu_fin(c, s, Dv)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#5a2a18", "#d98a3a", 0, 6, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
