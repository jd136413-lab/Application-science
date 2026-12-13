# Plans de la vidéo « Le rayon de soleil a 170 000 ans » (13/12/2026), grille qualité v2.
# Exécuté par projets/lumiere-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : la première image montre déjà un rayon de soleil qui arrive sur le visage de la mascotte ; contraste
# 8 minutes / 170 000 ans ; le trajet Soleil → Terre chronométré ; l'intérieur du Soleil comme une foule où la
# lumière rebondit (marche au hasard) ; Néandertal au moment du départ ; fin sur le même rayon (boucle).
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

PHOTON = "#FFF3A0"

T = {
    "en": {"min8": "8 min", "ans": "170,000 years", "km": "93 million miles", "coeur": "core", "foule": "a crowd",
           "neander": "170,000 years ago", "der": "the last 8 minutes",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"min8": "8 min", "ans": "170 000 ans", "km": "150 millions de km", "coeur": "cœur", "foule": "une foule",
           "neander": "il y a 170 000 ans", "der": "les 8 dernières minutes",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


def rayon(x0, y0, x1, y1, s, larg=40, photons=True):
    """Faisceau de lumière du point 0 au point 1, avec des grains de lumière qui filent dedans."""
    a = math.atan2(y1 - y0, x1 - x0)
    px, py = -math.sin(a) * larg / 2, math.cos(a) * larg / 2
    c = (f'<path d="M{x0 - px * 0.4:.1f} {y0 - py * 0.4:.1f} L {x1 - px:.1f} {y1 - py:.1f} L {x1 + px:.1f} {y1 + py:.1f} L {x0 + px * 0.4:.1f} {y0 + py * 0.4:.1f} Z" '
         f'fill="{PHOTON}" opacity="0.28"/>')
    if photons:
        for k in range(6):
            f = (s * 0.9 + k / 6) % 1
            c += f'<circle cx="{x0 + (x1 - x0) * f:.1f}" cy="{y0 + (y1 - y0) * f:.1f}" r="5" fill="#fff" opacity="{0.9 * math.sin(math.pi * f):.2f}"/>'
    return c


def visage_soleil(s, zoom=1.0):
    """Image d'accroche et de fin : le Soleil en haut à gauche, un rayon jusqu'au visage de la mascotte."""
    c = soleil3d(70, 300, 70, s, reflet=0.45)
    c += rayon(110, 330, 300, 390, s)
    c += mascotte(320, 590, 1.0, s, regard=(-1, -1), humeur="content")
    return camera(c, zoom, 270, 480)


def chrono(x, y, sec, k=1.0, coul="#fff"):
    m, ss = int(sec // 60), int(sec % 60)
    return groupe(f'<rect x="-92" y="-40" width="184" height="64" rx="14" fill="#0b0e26" stroke="{coul}" stroke-width="3"/>'
                  + gros(0, 10, f"{m}:{ss:02d}", 40, coul, contour=False), x, y, max(0.01, k))


def neandertal(x, y, s):
    """Silhouette d'un Néandertal avec une lance, près d'un feu."""
    fl = 1 + 0.15 * math.sin(s * 18)
    return (f'<g transform="translate({x},{y})">'
            f'<path d="M80 0 Q 90 {-50 * fl:.1f} 100 0 Z" fill="{ORANGE}"/><path d="M86 0 Q 92 {-30 * fl:.1f} 96 0 Z" fill="#fff3a0"/>'
            '<rect x="70" y="-4" width="40" height="8" rx="4" fill="#6b4a2f"/>'
            '<circle cx="0" cy="-118" r="18" fill="#2a1f1a"/>'
            '<path d="M-22 -100 Q -30 -40 -18 0 L 18 0 Q 26 -50 16 -100 Z" fill="#2a1f1a"/>'
            '<line x1="30" y1="-150" x2="-10" y2="10" stroke="#5a3f28" stroke-width="5"/>'
            '<path d="M30 -150 L 26 -170 L 36 -152 Z" fill="#9aa3b5"/></g>')


def p1(s, D):
    """Accroche : « Ce rayon de soleil a mis 8 minutes à t'atteindre. Mais il est parti il y a 170 000 ans. »"""
    cut = D * 0.5
    if s < cut:
        c = visage_soleil(s, zoom_coup(s, 0.02, 0.07) * mix(1.12, 1.0, sortie(prog(s, 0, 0.7))))
        c += groupe(gros(0, 0, T["min8"], 56, JAUNE), 420, 330, pop(s, cut * 0.45, 0.35))
        return ouvrir("#1b2a5e", "#3c4f8f", 20, 1, s) + c + fin()
    u = s - cut
    # coupe : on remonte dans le Soleil, le gros chiffre claque
    c = soleil3d(270, 470, 170, s, rotation=6)
    c += groupe(gros(0, 0, T["ans"], 58, "#fff"), 270, 330, pop(u, 0.1, 0.35) * zoom_coup(u, 0.4, 0.1))
    c += eclat(s, cut + 0.1, 270, 320, 160)
    c = camera(c, zoom_coup(u, 0.0, 0.1), 270, 470)
    return ouvrir("#140a24", "#3a1a1a", 30, 2, s) + c + fin()


def p2(s, D):
    """« Les 8 minutes, c'est le trajet du Soleil jusqu'à toi : 150 millions de km. »"""
    c = soleil3d(40, 430, 60, s)
    f = prog(s, 0.1, D * 0.9)
    c += f'<line x1="100" y1="430" x2="480" y2="430" stroke="#ffffff55" stroke-width="3" stroke-dasharray="8 8"/>'
    px = 100 + 380 * f
    c += f'<line x1="100" y1="430" x2="{px:.1f}" y2="430" stroke="{PHOTON}" stroke-width="4"/>'
    c += f'<circle cx="{px:.1f}" cy="430" r="9" fill="#fff"/><circle cx="{px:.1f}" cy="430" r="20" fill="{PHOTON}" opacity="0.4" filter="url(#flou)"/>'
    c += terre3d(490, 430, 26, s, tourne=25, lumiere=(-1, 0, -0.3), nuages=0.6, villes=0.8)
    c += chrono(270, 330, 500 * f, pop(s, 0.0, 0.3), JAUNE)
    c += etiq(290, 485, T["km"], s, D * 0.4, "#fff", 24)
    return ouvrir("#05061a", "#140a24", 120, 3, s) + c + fin()


def foule(s, cx, cy, R, n=240, graine=4):
    r = random.Random(graine)
    c = ""
    for i in range(n):
        a, d = r.uniform(0, 2 * math.pi), R * math.sqrt(r.random())
        x, y = cx + d * math.cos(a) + 3 * math.sin(s * 9 + i), cy + d * math.sin(a) + 3 * math.cos(s * 8 + i)
        c += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{"#ff8a3c" if i % 3 else "#ffb35c"}"/>'
    return c


def marche(s, cx, cy, n, graine=9, pas=16):
    r = random.Random(graine)
    x, y = cx, cy
    pts = [(x, y)]
    for i in range(n):
        a = r.uniform(0, 2 * math.pi)
        x, y = x + pas * math.cos(a), y + pas * math.sin(a)
        pts.append((x, y))
    return pts


def p3(s, D):
    """« Le vrai voyage, c'est avant. Son énergie naît au cœur du Soleil, serrée comme dans une foule. »"""
    z = mix(1.0, 1.8, doux(prog(s, 0, D * 0.5)))
    # on plonge dans le Soleil : les couches défilent, puis la foule de particules du cœur en volume
    c = camera(f'<circle cx="270" cy="450" r="230" fill="#FF9A2E"/><circle cx="270" cy="450" r="160" fill="#FFB347"/>'
               f'<circle cx="270" cy="450" r="80" fill="#FFE07A"/>', z, 270, 450)
    c += plasma3d(s, 270, 450, 150, 170, 4, zoom=z, taille=4.5)
    pts = marche(s, 270, 450, int(40 * prog(s, D * 0.3, D)))
    pts = [(270 + (x - 270) * z, 450 + (y - 450) * z) for x, y in pts]
    c += f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>'
    x, y = pts[-1]
    c += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="#fff6c8" opacity="0.5" filter="url(#flou)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#fff"/>'
    c += groupe('<rect x="-150" y="-30" width="300" height="46" rx="16" fill="#3a1206" opacity="0.75"/>'
                + gros(0, 0, T["coeur"] + " · " + T["foule"], 26, "#fff"), 270, 300, pop(s, D * 0.35, 0.3))
    return ouvrir("#140a24", "#3a1a1a", 0, 4, s) + c + fin()


def p4(s, D):
    """« Elle rebondit, recule, repart… Sortir du Soleil lui prend environ 170 000 ans. »"""
    c = f'<circle cx="270" cy="450" r="250" fill="#FF9A2E" opacity="0.85"/>' + plasma3d(s, 270, 450, 225, 220, 5, taille=4.0)
    n = int(20 + 400 * prog(s, 0, D * 0.85))
    pts = marche(s, 270, 450, n, 11, 9)
    pts = [(270 + (x - 270) * 0.9, 450 + (y - 450) * 0.9) for x, y in pts]
    c += f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="#fff" stroke-width="1.8" opacity="0.9"/>'
    x, y = pts[-1]
    c += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#fff"/>'
    ans = int(170000 * sortie(prog(s, 0, D * 0.85)) / 1000) * 1000
    txt = f"{ans:,}".replace(",", " " if LANGUE == "fr" else ",")
    c += groupe(gros(0, 0, txt, 62, "#fff") + gros(0, 38, "ans" if LANGUE == "fr" else "years", 26, JAUNE), 270, 300, 1.0 * zoom_coup(s, D * 0.85, 0.1))
    return ouvrir("#140a24", "#3a1a1a", 0, 5, s) + c + fin()


def p5(s, D):
    """Relance : « Quand elle a commencé ce voyage, Néandertal chassait encore en Europe. »"""
    c = '<path d="M0 560 Q 140 530 280 550 T 540 545 L 540 960 L 0 960 Z" fill="#2a2040"/>'
    c += '<path d="M0 520 L 80 470 L 150 500 L 230 440 L 320 490 L 400 450 L 540 500 L 540 560 L 0 560 Z" fill="#3a2d55"/>'
    c += groupe(neandertal(0, 0, s), 200, 560, pop(s, 0.05, 0.35) * 1.4)
    c += soleil3d(450, 410, 30, s)
    c += groupe(gros(0, 0, T["neander"], 36, JAUNE), 270, 250, pop(s, D * 0.35, 0.35))
    c = camera(c, mix(1.1, 1.0, sortie(prog(s, 0, D))), 270, 480)
    return ouvrir("#3b2a5e", "#c9765a", 20, 6, s) + c + fin()


def p6(s, D):
    """Chute et boucle : « Alors le prochain rayon de soleil, savoure-le : il ne lui restait que 8 minutes. »"""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    c = visage_soleil(s, mix(1.25, 1.0, sortie(prog(s, 0, 0.9))))
    if s < Dv + 0.4:
        c += fondu_fin(chrono(410, 300, max(0, 480 - 480 * prog(s, 0.3, Dv)), pop(s, 0.2, 0.3), JAUNE), s, Dv)
        c += fondu_fin(etiq(270, 235, T["der"], s, Dv * 0.4, "#fff", 24), s, Dv)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#1b2a5e", "#3c4f8f", 20, 1, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
