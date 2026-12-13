# Plans de la vidéo « Ton ADN jusqu'à Pluton » (13/12/2026), grille qualité v2.
# Exécuté par projets/adn-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : la première image montre déjà le fil d'ADN qui sort d'une cellule et se déroule ; comparaison avec la
# taille de la mascotte (2 m), le noyau dans la coupe d'un cheveu, la foule de cellules, le rebondissement des
# globules rouges sans ADN, puis le fil qui file de la Terre jusqu'à Pluton. Fin : retour à la mascotte (boucle).
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

ADN1 = "#FF5A8A"
ADN2 = "#5FE3FF"

T = {
    "en": {"m2": "6 ft", "cheveu": "a hair", "noyau": "nucleus", "x10": "10× smaller", "cellules": "30 trillion",
           "u_cell": "cells", "pct": "84%", "rouges": "no DNA", "km": "4 billion miles", "pluton": "PLUTO", "terre": "Earth",
           "toi": "inside you", "neptune": "Neptune", "jupiter": "Jupiter",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"m2": "2 m", "cheveu": "un cheveu", "noyau": "noyau", "x10": "10× plus petit", "cellules": "30 000 milliards",
           "u_cell": "de cellules", "pct": "84 %", "rouges": "pas d'ADN", "km": "6 milliards de km", "pluton": "PLUTON",
           "terre": "Terre", "toi": "dans ton corps", "neptune": "Neptune", "jupiter": "Jupiter",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


# ----------------------------------------------------------------------------- dessins
def helice(points, s, ep=5, phase=0.0):
    """Double hélice le long d'une liste de points (x, y) : deux brins qui s'enroulent + barreaux."""
    if len(points) < 2:
        return ""
    b1, b2, bar = [], [], ""
    for i, (x, y) in enumerate(points):
        if i == 0:
            nx, ny = points[1][0] - x, points[1][1] - y
        else:
            nx, ny = x - points[i - 1][0], y - points[i - 1][1]
        n = math.hypot(nx, ny) or 1
        px, py = -ny / n, nx / n
        o = math.sin(i * 0.55 + phase + s * 4) * ep * 1.6
        b1.append(f"{x + px * o:.1f},{y + py * o:.1f}")
        b2.append(f"{x - px * o:.1f},{y - py * o:.1f}")
        if i % 3 == 0:
            bar += f'<line x1="{x + px * o:.1f}" y1="{y + py * o:.1f}" x2="{x - px * o:.1f}" y2="{y - py * o:.1f}" stroke="#ffffff88" stroke-width="2"/>'
    return (bar + f'<polyline points="{" ".join(b1)}" fill="none" stroke="{ADN1}" stroke-width="{ep * 0.8:.1f}" stroke-linecap="round"/>'
            f'<polyline points="{" ".join(b2)}" fill="none" stroke="{ADN2}" stroke-width="{ep * 0.8:.1f}" stroke-linecap="round"/>')


def cellule(x, y, r, s=0.0, noyau=True, coul="#7c6cf0"):
    c = (f'<circle cx="{x}" cy="{y}" r="{r * 1.05:.1f}" fill="{coul}" opacity="0.25"/>'
         f'<circle cx="{x}" cy="{y}" r="{r}" fill="{coul}" opacity="0.55" stroke="#c9c2ff" stroke-width="{max(1, r * 0.05):.1f}"/>')
    if noyau:
        c += f'<circle cx="{x + r * 0.1:.1f}" cy="{y - r * 0.05:.1f}" r="{r * 0.38:.1f}" fill="#3b2a8f" stroke="#e7e2ff" stroke-width="{max(1, r * 0.04):.1f}"/>'
    return c


def globule(x, y, r):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 0.92:.1f}" fill="#e2364b"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="{r * 0.5:.1f}" ry="{r * 0.45:.1f}" fill="#b51f33"/>')


def pluton(x, y, r):
    return (f'<circle cx="{x}" cy="{y}" r="{r * 1.2:.1f}" fill="#ffe2c0" opacity="0.15" filter="url(#lueur)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#c9a985"/>'
            f'<path d="M{x - r * 0.1:.1f} {y + r * 0.55:.1f} C {x - r * 0.75:.1f} {y + r * 0.05:.1f} {x - r * 0.5:.1f} {y - r * 0.55:.1f} {x - r * 0.1:.1f} {y - r * 0.2:.1f} '
            f'C {x + r * 0.3:.1f} {y - r * 0.6:.1f} {x + r * 0.75:.1f} {y - r * 0.1:.1f} {x - r * 0.1:.1f} {y + r * 0.55:.1f} Z" fill="#f3e6d0"/>'
            f'<circle cx="{x + r * 0.45:.1f}" cy="{y - r * 0.45:.1f}" r="{r * 0.12:.1f}" fill="#a88b6a"/>')


def spirale_fil(cx, cy, avance, s, tours=3.0, r0=10, r1=150):
    """Fil d'ADN qui sort du noyau en spirale qui s'élargit (avance 0 → 1)."""
    n = int(10 + 170 * avance)
    pts = []
    for i in range(n):
        t = i / 180 * tours * 2 * math.pi
        r = r0 + (r1 - r0) * i / 180
        pts.append((cx + r * math.cos(t + s * 0.6), cy + r * math.sin(t + s * 0.6)))
    return adn3d(pts[::2], s, 7.0, tour=1.1)


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """Accroche : « Dans chacune de tes cellules, il y a 2 mètres de fil. »"""
    cut = D * 0.55
    if s < cut:
        c = cellule(270, 430, 120, s)
        c += spirale_fil(282, 424, 0.15 + 0.85 * sortie(prog(s, 0, cut)), s)
        c = camera(c, zoom_coup(s, 0.02, 0.08) * mix(1.15, 1.0, sortie(prog(s, 0, 0.7))), 270, 430)
        return ouvrir("#120c2e", "#2a1650", 40, 1, s) + c + fin()
    u = s - cut
    # le fil tendu à côté de la mascotte : plus grand qu'elle
    h = 330 * sortie(prog(u, 0, 0.5))
    n = max(2, int(41 * h / 330))
    pts = [(330, 580 - k * 330 / 40) for k in range(n)]
    c = mascotte(200, 580, 1.0, s, regard=(1, -1), humeur="surpris")
    c += adn3d(pts, s, 15.0, tour=0.5, vitesse=2.0) if n > 1 else ""
    c += f'<line x1="380" y1="580" x2="380" y2="{580 - h:.1f}" stroke="{JAUNE}" stroke-width="3"/>'
    c += groupe(gros(0, 0, T["m2"], 48, JAUNE), 430, 420, pop(u, 0.35, 0.35))
    c = camera(c, zoom_coup(u, 0.0, 0.07), 270, 450)
    return ouvrir("#120c2e", "#2a1650", 40, 1, s) + c + fin()


def p2(s, D):
    """« C'est ton ADN, rangé dans un noyau 10 fois plus petit que l'épaisseur d'un cheveu. »"""
    # coupe d'un cheveu (grand disque brun) et, posé dessus, un noyau 10 fois plus petit, plein de fil
    k = pop(s, 0.0, 0.35)
    c = groupe('<circle cx="0" cy="0" r="170" fill="#6b4a2f"/><circle cx="0" cy="0" r="150" fill="#7d5838"/>'
               '<circle cx="-50" cy="-60" r="40" fill="#8f6a47" opacity="0.6"/>', 270, 420, k)
    c += etiq(270, 615 - 30, T["cheveu"], s, 0.3, "#f0d9c0", 22)
    kz = pop(s, D * 0.35, 0.35)
    if kz > 0:
        r = 17
        c += groupe(f'<circle cx="0" cy="0" r="{r}" fill="#3b2a8f" stroke="#fff" stroke-width="2.5"/>'
                    + "".join(f'<path d="M{-12 + 3 * i} {-8 + (i % 3) * 6} q 6 -8 12 0 t 12 0" stroke="{ADN1 if i % 2 else ADN2}" stroke-width="1.6" fill="none"/>' for i in range(5)),
                    330, 380, kz)
        c += anneau(330, 380, s, D * 0.4, 30)
        c += etiq(420, 330, T["noyau"], s, D * 0.45, "#fff", 20)
        c += groupe(gros(0, 0, T["x10"], 34, JAUNE), 270, 300, pop(s, D * 0.6, 0.35))
    return ouvrir("#120c2e", "#2a1650", 30, 2, s) + c + fin()


def grille_cellules(s, n_vis, rouges=0.0, t_rouge=0.0):
    c = ""
    r = random.Random(3)
    cols, rows = 9, 9
    k = 0
    for j in range(rows):
        for i in range(cols):
            x = 40 + i * 58 + (29 if j % 2 else 0)
            y = 300 + j * 34
            if x > 520:
                continue
            if k < n_vis:
                rouge = r.random() < 0.84
                if rouge and rouges > 0 and r.random() < rouges * 1.2:
                    c += globule(x, y, 15)
                else:
                    c += cellule(x, y, 15, s)
            k += 1
    return c


def p3(s, D):
    """« Et ton corps compte environ 30 000 milliards de cellules. »"""
    n = int(80 * sortie(prog(s, 0, D * 0.7)))
    z = mix(1.6, 1.0, doux(prog(s, 0, D * 0.8)))
    c = camera(grille_cellules(s, n), z, 270, 440)
    c += groupe('<rect x="-200" y="-46" width="400" height="96" rx="20" fill="#0b0e26" opacity="0.85"/>' + gros(0, 0, T["cellules"], 44, "#fff") + gros(0, 34, T["u_cell"], 22, CYAN), 270, 255, pop(s, D * 0.4, 0.4))
    return ouvrir("#120c2e", "#2a1650", 0, 3, s) + c + fin()


def p4(s, D):
    """Relance : « Mais attention : la plupart, tes globules rouges, n'ont pas d'ADN du tout. »"""
    rouges = prog(s, 0.2, D * 0.6)
    c = grille_cellules(s, 80, rouges)
    k = pop(s, D * 0.55, 0.35)
    c += groupe(f'<rect x="-140" y="-46" width="280" height="92" rx="14" fill="#0b0e26" stroke="{ROUGE}" stroke-width="5" transform="rotate(-8)"/>'
                + gros(0, 4, T["pct"], 46, ROUGE).replace("<text", '<text transform="rotate(-8)"')
                + gros(0, 36, T["rouges"], 20, "#fff").replace("<text", '<text transform="rotate(-8)"'), 270, 450, k * zoom_coup(s, D * 0.6, 0.12))
    c += eclat(s, D * 0.55, 270, 450, 150, ROUGE)
    return ouvrir("#120c2e", "#2a1650", 0, 4, s) + c + fin()


def p5(s, D):
    """« Même sans elles, tout ton ADN mis bout à bout ferait plus de 6 milliards de km. »"""
    # le fil part de la Terre vers la droite ; la caméra file : Jupiter, Neptune défilent
    av = doux(prog(s, 0.2, D))
    dx = -1900 * av
    c = ""
    if -80 < 90 + dx < 620:
        c += terre3d(90 + dx, 430, 40, s, tourne=20, nuages=0.6, villes=0.5, lumiere=(-1, -0.3, -0.5)) + etiq(90 + dx, 495, T["terre"], s, 0, "#fff", 16)
    if -100 < 820 + dx < 650:
        c += planete3d(820 + dx, 430, 58, s, "jupiter") + etiq(820 + dx, 512, T["jupiter"], s, 0, "#fff", 16)
    if -80 < 1600 + dx < 620:
        c += planete3d(1600 + dx, 430, 36, s, "neptune") + etiq(1600 + dx, 492, T["neptune"], s, 0, "#fff", 16)
    pts = [(x, 430 + 6 * math.sin((x - dx) / 40)) for x in range(int(max(-20, 130 + dx)), 300, 12)]
    c += adn3d(pts, s, 6.0, tour=0.9) if len(pts) > 2 else ""
    km = sortie(prog(s, 0.2, D))
    c += groupe(gros(0, 0, T["km"], 34, JAUNE), 270, 320, pop(s, 0.2, 0.3))
    c += f'<rect x="120" y="345" width="{300 * km:.1f}" height="8" rx="4" fill="{JAUNE}"/>'
    return ouvrir("#05061a", "#120c2e", 140, 5, s) + c + fin()


def p6(s, D):
    """Chute et boucle : « De quoi relier la Terre à Pluton… avec ce que tu as dans le corps, là, maintenant. »"""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    cut = Dv * 0.5
    if s < cut:
        pts = [(x, 430 + 6 * math.sin(x / 40)) for x in range(-20, 300, 12)]
        c = adn3d(pts, s, 6.0, tour=0.9) + planete3d(360, 430, 70, s, "pluton", tourne=10)
        # le « cœur » clair de Pluton, posé en douceur sur la sphère
        c += (f'<path d="M352 470 C 318 446 324 404 350 414 C 360 396 396 402 388 432 C 384 450 366 462 352 470 Z" '
              f'fill="#f6ead8" opacity="0.55" filter="url(#flou)"/>')
        c += groupe(gros(0, 0, T["pluton"], 46, "#f3e6d0"), 360, 330, pop(s, 0.1, 0.35))
        c += eclat(s, 0.1, 360, 430, 120, "#f3e6d0")
        return ouvrir("#05061a", "#120c2e", 140, 6, s) + c + fin()
    u = s - cut
    # retour à la mascotte : le fil revient s'enrouler en elle (boucle avec le début)
    c = spirale_fil(270, 470, 0.75, s, r0=70, r1=175) + mascotte(270, 600, 1.15, s, regard=(0, 0), humeur="content")
    if s < Dv + 0.4:
        c += fondu_fin(groupe(gros(0, 0, T["toi"], 36, JAUNE), 270, 300, pop(u, 0.3, 0.35)), s, Dv)
    c = camera(c, mix(0.7, 1.0, sortie(prog(u, 0, 0.8))), 270, 450)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#120c2e", "#2a1650", 40, 1, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
