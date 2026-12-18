# Plans de la vidéo « 23 personnes, même anniversaire ? » (15/12/2026), grille qualité v2.
# Exécuté par projets/anniversaires-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : 23 personnes en cercle ; l'intuition (365 jours, « quelqu'un né le même jour que moi ») contre la vraie
# question (toutes les paires : 23 × 22 / 2 = 253 traits qui se tracent) ; jauges 23 → 50,7 %, 30 → 70,6 %,
# 70 → 99,9 % ; fin : une classe de 30 où deux élèves s'allument avec un gâteau.
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

COUL = ["#3D7BFF", "#FF5A8A", "#3FCB6E", "#FFB020", "#5FE3FF", "#B98CFF", "#FF7A45"]

T = {
    "en": {"jours": "365 days", "toi": "you", "paires": "pairs", "piege": "every pair!", "classe": "class of 30",
           "p23": "50.7%", "p30": "70%", "p70": "99.9%", "pers": "people", "chance": "1 chance in 2", "qui": "who?",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"jours": "365 jours", "toi": "toi", "paires": "paires", "piege": "toutes les paires !", "classe": "classe de 30",
           "p23": "50,7 %", "p30": "70 %", "p70": "99,9 %", "pers": "personnes", "chance": "1 chance sur 2", "qui": "qui ?",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())

CX, CY, R = 270, 450, 150


def pos(i, n=23, cx=CX, cy=CY, r=R):
    a = -math.pi / 2 + 2 * math.pi * i / n
    return cx + r * math.cos(a), cy + r * math.sin(a)


def perso(x, y, e, coul, s=0.0, i=0, allume=0.0):
    """Petit personnage (tête + buste), (x, y) = centre de la tête."""
    b = 1.5 * math.sin(s * 3 + i)
    c = ""
    if allume > 0:
        c += f'<circle cx="0" cy="4" r="{26 * allume:.1f}" fill="{JAUNE}" opacity="{0.35 * allume:.2f}" filter="url(#flou)"/>'
    c += (f'<path d="M-13 22 Q -13 8 0 8 Q 13 8 13 22 Z" fill="{coul}"/>'
          f'<circle cx="0" cy="-2" r="10" fill="#f2c9a0"/>'
          f'<circle cx="-3.5" cy="-3" r="1.6" fill="#111"/><circle cx="3.5" cy="-3" r="1.6" fill="#111"/>')
    return groupe(c, x, y + b, e)


def gateau(x, y, e=1.0, s=0.0):
    fl = 1 + 0.15 * math.sin(s * 20)
    return groupe('<rect x="-14" y="-8" width="28" height="16" rx="3" fill="#FF5A8A"/>'
                  '<rect x="-14" y="-8" width="28" height="5" rx="2" fill="#fff"/>'
                  '<rect x="-1.5" y="-18" width="3" height="10" fill="#FFD84A"/>'
                  f'<ellipse cx="0" cy="-21" rx="{2.6 * fl:.1f}" ry="{4.2 * fl:.1f}" fill="#FFB020"/>', x, y, e)


def cercle_23(s, e=1.0, allumes=(), k_allume=0.0, apparait=0.0, duree=0.8):
    c = ""
    for i in range(23):
        x, y = pos(i)
        k = pop(s, apparait + duree * i / 23, 0.25)
        c += groupe(perso(0, 0, 1.0, COUL[i % len(COUL)], s, i, k_allume if i in allumes else 0), x, y, k * e * 1.25)
    return c


def jauge(x, y, l, v, coul, texte, k=1.0):
    """Barre de probabilité 0 → 100 %."""
    c = (f'<rect x="0" y="-14" width="{l}" height="28" rx="14" fill="#ffffff22"/>'
         f'<rect x="0" y="-14" width="{l * v * k:.1f}" height="28" rx="14" fill="{coul}"/>'
         f'<line x1="{l / 2}" y1="-20" x2="{l / 2}" y2="20" stroke="#fff" stroke-width="2" stroke-dasharray="3 3"/>')
    c += gros(l * v * k - 6 if v > 0.6 else l * v * k + 8, 8, texte, 20, "#0b0e26" if v > 0.6 else "#fff", "end" if v > 0.6 else "start", contour=v <= 0.6)
    return groupe(c, x, y)


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """« Dans un groupe de seulement 23 personnes, il y a plus d'une chance sur deux que deux soient nées le même jour. »"""
    a, b = 4, 15
    k = prog(s, D * 0.55, D * 0.7)
    c = cercle_23(s, 1.0, (a, b), k, 0.0, 0.9)
    if k > 0:
        (xa, ya), (xb, yb) = pos(a), pos(b)
        c += trait_progressif(f"M{xa:.1f} {ya:.1f} L {xb:.1f} {yb:.1f}", sortie(k), JAUNE, 4)
        c += gateau(xa, ya - 30, pop(s, D * 0.6, 0.3), s) + gateau(xb, yb - 30, pop(s, D * 0.62, 0.3), s)
    c += groupe(gros(0, 0, "23", 72, ORANGE) + gros(0, 30, T["pers"], 20, "#fff"), CX, CY + 10, pop(s, 0.1, 0.35) * (1 - 0.0))
    c += groupe(gros(0, 0, T["chance"], 30, JAUNE), CX, 300 - 10, pop(s, D * 0.75, 0.35)) if False else ""
    return ouvrir("#151a44", "#2a1f55", 30, 1, s) + camera(c, mix(1.12, 1.0, sortie(prog(s, 0, D * 0.6))) * zoom_coup(s, D * 0.6, 0.05), CX, CY) + fin()


def p2(s, D):
    """« Ça paraît impossible : il y a 365 jours dans l'année. »"""
    c = ""
    n = int(365 * sortie(prog(s, 0.0, D * 0.6)))
    for i in range(n):
        x, y = 60 + (i % 21) * 20, 300 + (i // 21) * 16
        c += f'<rect x="{x}" y="{y}" width="16" height="12" rx="2" fill="{COUL[(i // 31) % len(COUL)]}" opacity="0.85"/>'
    c += groupe('<rect x="-120" y="-34" width="240" height="64" rx="16" fill="#0b0e26" opacity="0.85"/>' + gros(0, 12, T["jours"], 34, JAUNE),
                270, 450, pop(s, D * 0.55, 0.35))
    c += mascotte(450, 630, 0.55, s, regard=(-1, -0.6), humeur="surpris") if False else ""
    c += groupe(point_interro(0, 0, 60), 470, 300, pop(s, D * 0.7, 0.3))
    return ouvrir("#151a44", "#2a1f55", 20, 2, s) + c + fin()


def p3(s, D):
    """« Le piège : on ne cherche pas quelqu'un né le même jour que toi. On compare toutes les paires. »"""
    cut = D * 0.5
    c = ""
    if s < cut:
        # « toi » relié aux 22 autres, puis barré
        x0, y0 = pos(0)
        for i in range(1, 23):
            x, y = pos(i)
            c += trait_progressif(f"M{x0:.1f} {y0:.1f} L {x:.1f} {y:.1f}", sortie(prog(s, 0.1 + i * 0.02, 0.6 + i * 0.02)), "#ffffff88", 2)
        c += cercle_23(s, 1.0, (0,), 1.0, 0.0, 0.01)
        c += etiq(x0 + 40, y0 - 10, T["toi"], s, 0.1, JAUNE, 18)
        k = pop(s, cut * 0.75, 0.3)
        c += groupe(f'<line x1="-60" y1="-60" x2="60" y2="60" stroke="{ROUGE}" stroke-width="12" stroke-linecap="round"/>'
                    f'<line x1="60" y1="-60" x2="-60" y2="60" stroke="{ROUGE}" stroke-width="12" stroke-linecap="round"/>', CX, CY, k)
        return ouvrir("#151a44", "#2a1f55", 20, 3, s) + c + fin()
    u = s - cut
    # toutes les paires se tracent
    paires = [(i, j) for i in range(23) for j in range(i + 1, 23)]
    m = int(len(paires) * sortie(prog(u, 0.05, D - cut)))
    for (i, j) in paires[:m]:
        (xa, ya), (xb, yb) = pos(i), pos(j)
        c += f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb:.1f}" stroke="{CYAN}" stroke-width="1" opacity="0.45"/>'
    c += cercle_23(s, 1.0, (), 0.0, -5, 0.01)
    c += groupe(gros(0, 0, T["piege"], 30, JAUNE), 270, 270, pop(u, 0.15, 0.35))
    return ouvrir("#151a44", "#2a1f55", 20, 3, s) + c + fin()


def p4(s, D):
    """« Avec 23 personnes, ça fait déjà 253 paires. Autant de chances de tomber juste. »"""
    paires = [(i, j) for i in range(23) for j in range(i + 1, 23)]
    c = ""
    for n, (i, j) in enumerate(paires):
        (xa, ya), (xb, yb) = pos(i), pos(j)
        clign = 0.3 + 0.5 * (0.5 + 0.5 * math.sin(s * 5 + n * 1.7)) * prog(s, D * 0.5, D * 0.7)
        c += f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb:.1f}" stroke="{CYAN}" stroke-width="1" opacity="{0.45 * (1 - prog(s, D*0.5, D*0.7)) + clign * prog(s, D*0.5, D*0.7):.2f}"/>'
    c += cercle_23(s, 1.0, (), 0.0, -5, 0.01)
    v = int(253 * sortie(prog(s, 0.1, D * 0.5)))
    c += groupe('<rect x="-120" y="-50" width="240" height="96" rx="20" fill="#0b0e26" opacity="0.88"/>'
                + gros(0, 10, f"{v}", 60, ORANGE) + gros(0, 38, T["paires"], 20, "#fff"), CX, CY, pop(s, 0.05, 0.35) * zoom_coup(s, D * 0.5, 0.08))
    c += eclat(s, D * 0.5, CX, CY, 120, ORANGE)
    return ouvrir("#151a44", "#2a1f55", 20, 4, s) + c + fin()


def p5(s, D):
    """« Dans une classe de 30, c'est 70 %. Avec 70 personnes : 99,9 %. »"""
    c = ""
    lignes = [("23", 0.507, T["p23"], CYAN, 0.0), ("30", 0.706, T["p30"], JAUNE, D * 0.1), ("70", 0.999, T["p70"], VERT, D * 0.5)]
    for k, (n, v, t, coul, t0) in enumerate(lignes):
        y = 340 + k * 90
        a = sortie(prog(s, t0, t0 + 0.8))
        if a <= 0:
            continue
        c += groupe(gros(0, 0, n, 34, "#fff") + gros(0, 22, T["pers"], 13, "#aab3d6"), 70, y + 8, pop(s, t0, 0.3))
        c += jauge(115, y, 380, v, coul, t, a)
    c += etiq(305, 610 - 300 + 10, "50 %", s, 0.0, "#ffffff88", 13) if False else ""
    c += eclat(s, D * 0.5 + 0.8, 470, 520, 70, VERT)
    return ouvrir("#151a44", "#2a1f55", 20, 5, s) + c + fin()


def p6(s, D):
    """« Alors, dans ta classe, qui est né le même jour que qui ? » puis bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    c = ""
    # une classe de 30 : 6 rangées de 5 tables
    a, b = 7, 22
    k = prog(s, Dv * 0.35, Dv * 0.5)
    for i in range(30):
        x, y = 95 + (i % 5) * 88, 300 + (i // 5) * 52
        c += f'<rect x="{x - 26}" y="{y + 14}" width="52" height="14" rx="4" fill="#8a5a3a"/>'
        c += perso(x, y, 1.3, COUL[i % len(COUL)], s, i, k if i in (a, b) else 0)
    if k > 0:
        for i in (a, b):
            c += gateau(95 + (i % 5) * 88 + 24, 300 + (i // 5) * 52 - 18, 1.3 * pop(s, Dv * 0.4, 0.3), s)
    c += groupe(point_interro(0, 0, 54), 270, 280, pop(s, Dv * 0.1, 0.3) * (1 - k))
    c = fondu_fin(c, s, Dv)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#151a44", "#2a1f55", 20, 6, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
