# Plans de la vidéo « Une cuillère qui pèse l'Everest » (13/12/2026), grille qualité v2.
# Exécuté par projets/neutrons-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : première image = une balance déjà en mouvement, une petite cuillère d'un côté, l'Everest de l'autre,
# et elle s'équilibre. Puis l'explosion qui laisse une boule minuscule, la boule posée sur une ville, les atomes
# écrasés, la question du sucre, et toute l'humanité aspirée dans un morceau de sucre (chute).
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

NS = "#B9E6FF"   # couleur de la matière d'étoile à neutrons

T = {
    "en": {"everest": "Everest", "cuillere": "1 teaspoon", "km20": "12 miles", "ville": "a city", "soleil": "Sun",
           "vide": "almost no empty space", "humains": "8 billion", "u_h": "humans", "sucre": "1 sugar cube",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"everest": "Everest", "cuillere": "1 cuillère", "km20": "20 km", "ville": "une ville", "soleil": "Soleil",
           "vide": "presque plus de vide", "humains": "8 milliards", "u_h": "d'humains", "sucre": "1 sucre",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


def cuillere(x, y, e=1.0, s=0.0, lueur=True):
    g = (f'<circle cx="0" cy="0" r="30" fill="{NS}" opacity="{0.35 + 0.15 * math.sin(s * 6):.2f}" filter="url(#lueur)"/>' if lueur else "")
    g += ('<rect x="14" y="-5" width="90" height="10" rx="5" fill="#d7dbe6" transform="rotate(-18)"/>'
          '<ellipse cx="0" cy="0" rx="28" ry="18" fill="#e6e9f2"/>'
          f'<ellipse cx="0" cy="-3" rx="22" ry="11" fill="{NS}"/>'
          '<ellipse cx="-6" cy="-6" rx="7" ry="3" fill="#fff" opacity="0.8"/>')
    return groupe(g, x, y, e)


def everest(x, y, e=1.0):
    return groupe('<path d="M-90 0 L -30 -96 L -10 -70 L 18 -130 L 92 0 Z" fill="#6f7a96"/>'
                  '<path d="M-30 -96 L -18 -78 L -8 -86 L -10 -70 Z M18 -130 L 36 -98 L 22 -104 L 8 -94 Z" fill="#ffffff"/>', x, y, e)


def balance_pans(x, y, penche, gauche, droite, larg=150):
    a = math.radians(-10 * penche)
    dx, dy = math.cos(a) * larg, math.sin(a) * larg
    c = (f'<rect x="{x - 7}" y="{y}" width="14" height="170" fill="#c9cfdd"/><rect x="{x - 60}" y="{y + 170}" width="120" height="14" rx="7" fill="#c9cfdd"/>'
         f'<line x1="{x - dx:.1f}" y1="{y - dy:.1f}" x2="{x + dx:.1f}" y2="{y + dy:.1f}" stroke="#e8ecf6" stroke-width="9" stroke-linecap="round"/>'
         f'<circle cx="{x}" cy="{y}" r="10" fill="{ORANGE}"/>')
    for sx, cont in ((-1, gauche), (1, droite)):
        px, py = x + sx * dx, y + sx * dy
        c += (f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px - 50:.1f}" y2="{py + 70:.1f}" stroke="#e8ecf6" stroke-width="2"/>'
              f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + 50:.1f}" y2="{py + 70:.1f}" stroke="#e8ecf6" stroke-width="2"/>'
              f'<path d="M{px - 64:.1f} {py + 70:.1f} Q {px:.1f} {py + 98:.1f} {px + 64:.1f} {py + 70:.1f} Z" fill="#e8ecf6"/>')
        c += groupe(cont, px, py + 68, 1.0)
    return c


def etoile_neutrons(x, y, r, s, faisceaux=True):
    c = ""
    if faisceaux:
        a = s * 140
        c += (f'<g transform="translate({x},{y}) rotate({a:.1f})">'
              f'<path d="M0 0 L -24 -320 L 24 -320 Z" fill="{NS}" opacity="0.35"/><path d="M0 0 L -24 320 L 24 320 Z" fill="{NS}" opacity="0.35"/></g>')
    # halo en dégradé radial (aucun bord visible), puis la boule en vraie 3D qui tourne très vite
    gid = f"ns{int(x * 7 + y * 13 + r) % 100000}"
    rh = r * (2.6 if r < 40 else 1.45)            # une grosse étoile garde un halo serré (la ville reste visible)
    c += (f'<radialGradient id="{gid}" cx="{x:.1f}" cy="{y:.1f}" r="{rh:.1f}" gradientUnits="userSpaceOnUse">'
          f'<stop offset="{r / rh * 0.95:.2f}" stop-color="{NS}" stop-opacity="0.55"/><stop offset="1" stop-color="{NS}" stop-opacity="0"/></radialGradient>'
          f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rh:.1f}" fill="url(#{gid})"/>')
    if r < 3:
        return c + f'<circle cx="{x}" cy="{y}" r="{r}" fill="#eaf7ff"/>'
    R3 = _r3d()
    sc = R3.Scene3D(temps=s)
    sc.sphere(x, y, 0, r, "neutrons", rot=R3.rot_x(20) @ R3.rot_y(s * 140))
    return c + sc.svg()


def skyline(y, e=1.0, coul="#1b2245"):
    r = random.Random(4)
    c, x = "", -10
    while x < W + 10:
        w, h = r.uniform(26, 50), r.uniform(50, 170) * e
        c += f'<rect x="{x:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h + 400:.1f}" fill="{coul}"/>'
        for k in range(int(h / 22)):
            if r.random() < 0.5:
                c += f'<rect x="{x + 6:.1f}" y="{y - h + 10 + k * 22:.1f}" width="6" height="8" fill="#ffd96b" opacity="0.7"/>'
        x += w + 4
    return c


def sucre3d(x, y, a, s, e=1.0, tourne=14.0):
    """Morceau de sucre en volume (cube cristallin aux arêtes brillantes), qui tourne doucement."""
    if e <= 0.01:
        return ""
    R3 = _r3d()
    sc = R3.Scene3D(temps=s, lumiere=(-0.7, -1.0, -0.8))
    h = a * 0.62 * e
    sc.boite(x, y, 0, (h, h, h), "sucre", "#ffffff", rot=R3.rot_x(-24) @ R3.rot_y(38 + s * tourne), arete=h * 0.08)
    return sc.svg()


def sucre(x, y, a, e=1.0):
    g = (f'<path d="M{-a} {-a * 0.4:.1f} L 0 {-a * 0.9:.1f} L {a} {-a * 0.4:.1f} L 0 {a * 0.1:.1f} Z" fill="#ffffff"/>'
         f'<path d="M{-a} {-a * 0.4:.1f} L 0 {a * 0.1:.1f} L 0 {a * 1.1:.1f} L {-a} {a * 0.6:.1f} Z" fill="#e3e8f3"/>'
         f'<path d="M{a} {-a * 0.4:.1f} L 0 {a * 0.1:.1f} L 0 {a * 1.1:.1f} L {a} {a * 0.6:.1f} Z" fill="#cdd5e6"/>')
    r = random.Random(2)
    g += "".join(f'<circle cx="{r.uniform(-a * 0.8, a * 0.8):.1f}" cy="{r.uniform(-a * 0.5, a * 0.9):.1f}" r="1.6" fill="#b9c3da"/>' for _ in range(18))
    return groupe(g, x, y, e)


def humain(x, y, h, coul):
    return (f'<circle cx="{x:.1f}" cy="{y - h * 0.82:.1f}" r="{h * 0.16:.1f}" fill="{coul}"/>'
            f'<rect x="{x - h * 0.15:.1f}" y="{y - h * 0.64:.1f}" width="{h * 0.3:.1f}" height="{h * 0.64:.1f}" rx="{h * 0.1:.1f}" fill="{coul}"/>')


def p1(s, D):
    """Accroche : « Cette cuillère pèse autant que l'Everest. »"""
    pen = 0.9 * math.cos(s * 5) * math.exp(-s * 0.9)    # la balance oscille puis s'équilibre
    c = balance_pans(270, 330, pen, cuillere(0, -14, 1.0, s), everest(0, 0, 0.75))
    c += etiq(120, 560, T["cuillere"], s, 0.3, NS, 22) + etiq(420, 560, T["everest"], s, 0.3, "#fff", 22)
    c += eclat(s, 0.0, 120, 400, 70, NS)
    c = camera(c, zoom_coup(s, 0.02, 0.07) * mix(1.1, 1.0, sortie(prog(s, 0, 0.6))), 270, 420)
    return ouvrir("#0a0d28", "#1a1440", 90, 1, s) + c + fin()


def p2(s, D):
    """« Elle est remplie d'étoile à neutrons : ce qui reste quand une étoile géante explose. »"""
    t_b = D * 0.35
    c = ""
    if s < t_b:
        r = 120 + 15 * math.sin(s * 9)
        c += soleil3d(270, 430, r, s, couronne=1.2, rotation=12)
    else:
        u = s - t_b
        rr = 40 + 600 * sortie(prog(u, 0, 1.2))
        c += f'<circle cx="270" cy="430" r="{rr:.1f}" fill="none" stroke="#ffd2a0" stroke-width="{max(2, 30 * (1 - prog(u, 0, 1.2))):.1f}" opacity="{1 - prog(u, 0.4, 1.4):.2f}"/>'
        c += f'<rect width="{W}" height="{H}" fill="#fff" opacity="{max(0, 0.8 - u * 3):.2f}"/>'
        c += etoile_neutrons(270, 430, 14 * pop(u, 0.2, 0.4) + 0.1, s)
        c += eclat(s, t_b, 270, 430, 200, NS)
        # débris de l'explosion qui filent vers l'extérieur
        rg = random.Random(3)
        for i in range(40):
            a, v = rg.uniform(0, 2 * math.pi), rg.uniform(250, 520)
            d = v * sortie(prog(u, 0, 1.4))
            op = 1 - prog(u, 0.5, 1.6)
            if op > 0:
                c += (f'<circle cx="{270 + d * math.cos(a):.1f}" cy="{430 + d * math.sin(a):.1f}" r="{rg.uniform(2, 5):.1f}" '
                      f'fill="{"#ffd2a0" if i % 2 else "#ff8a4c"}" opacity="{op:.2f}"/>')
    return ouvrir("#0a0d28", "#1a1440", 120, 2, s) + camera(c, zoom_coup(s, t_b, 0.12), 270, 430) + fin()


def p3(s, D):
    """« Plus lourde que le Soleil, mais tassée dans une boule de 20 km. La taille d'une ville. »"""
    cut = D * 0.45
    if s < cut:
        pen = sortie(prog(s, 0.2, cut))
        c = balance_pans(270, 330, pen, etoile_neutrons(0, -14, 10, s, False), soleil3d(0, -40, 46, s, couronne=0.7))
        c += etiq(420, 560, T["soleil"], s, 0.2, JAUNE, 22)
        return ouvrir("#0a0d28", "#1a1440", 90, 3, s) + c + fin()
    u = s - cut
    c = skyline(590, 1.0)
    c += etoile_neutrons(270, 430, 120, s, False)
    c += f'<line x1="150" y1="575" x2="390" y2="575" stroke="{JAUNE}" stroke-width="4"/>'
    c += groupe(gros(0, 0, T["km20"], 40, JAUNE), 270, 300, pop(u, 0.2, 0.35))
    c = camera(c, mix(1.5, 1.0, sortie(prog(u, 0, 0.8))), 270, 450)
    return ouvrir("#0a0d28", "#1a1440", 60, 3, s) + c + fin()


def p4(s, D):
    """« Là-dedans, les atomes sont écrasés : il ne reste presque plus de vide. »"""
    k = doux(prog(s, 0.3, D * 0.75))
    c = ""
    noyaux = []
    for j in range(3):
        for i in range(3):
            cx0, cy0 = 120 + i * 150, 300 + j * 140
            cx, cy = mix(cx0, 240 + i * 30, k), mix(cy0, 400 + j * 30, k)
            rn = 15
            rc = mix(62, 0, k)
            if rc > 2:
                c += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rc:.1f}" fill="none" stroke="#9fb4ff" stroke-width="2" stroke-dasharray="4 6"/>'
                a = s * 4 + i + j
                c += f'<circle cx="{cx + rc * math.cos(a):.1f}" cy="{cy + rc * math.sin(a):.1f}" r="4" fill="{CYAN}"/>'
            noyaux.append((cx, cy, mix(rn, 17, k)))
    # chaque noyau : un petit amas de protons (rouges) et de neutrons (bleutés), en volume
    R3 = _r3d()
    sc = R3.Scene3D(temps=s, lumiere=(-0.6, -0.9, -1.0))
    for j, (cx, cy, rr) in enumerate(noyaux):
        m = R3.rot_y(s * 50 + j * 40) @ R3.rot_x(j * 25)
        for q, (dx, dy, dz) in enumerate(((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
            v = m @ [dx * rr * 0.55, dy * rr * 0.55, dz * rr * 0.55]
            sc.sphere(cx + v[0], cy + v[1], v[2], rr * 0.5, "plastique", "#e8504a" if q % 2 else "#9fc4ff", brillance=0.5)
    c += sc.svg()
    c += groupe(gros(0, 0, T["vide"], 30, JAUNE), 270, 570 - 20, pop(s, D * 0.75, 0.35))
    return ouvrir("#0a0d28", "#1a1440", 40, 4, s) + camera(c, zoom_coup(s, D * 0.75, 0.08), 270, 420) + fin()


def p5(s, D):
    """Relance : « Et à cette densité, tu sais ce qui tiendrait dans un morceau de sucre ? »"""
    c = sucre3d(270, 430, 70, s, pop(s, 0.05, 0.4) * 1.3)
    c += groupe(gros(0, 0, "?", 110, ORANGE), 400, 330, pop(s, D * 0.5, 0.35) * (1 + 0.05 * math.sin(s * 8)))
    c += mascotte(120, 585, 0.8, s, regard=(1, -1), humeur="surpris")
    return ouvrir("#0a0d28", "#1a1440", 60, 5, s) + c + fin()


def p6(s, D):
    """Chute : « Les 8 milliards d'humains. Toute l'humanité… dans un sucre. » puis bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    c = ""
    r = random.Random(8)
    asp = doux(prog(s, 0.4, Dv * 0.85))
    coul = ["#FF5A8A", "#3D7BFF", "#FFD84A", "#3FCB6E", "#ff9f1c", "#b18cff"]
    for i in range(260):
        x0, y0 = r.uniform(10, 530), r.uniform(300, 600)
        x, y = mix(x0, 270, asp ** 1.5), mix(y0, 430, asp ** 1.5)
        h = 22 * (1 - 0.9 * asp)
        if h > 1.5:
            c += humain(x, y, h, coul[i % 6])
    c += sucre3d(270, 430, 60, s, 1.0 + 0.15 * zoom_coup(s, Dv * 0.85, 1.0, 0.3) - 0.15)
    if s < Dv + 0.4:
        c += fondu_fin(groupe(gros(0, 0, T["humains"], 46, "#fff") + gros(0, 34, T["u_h"], 24, CYAN), 270, 285, pop(s, 0.1, 0.35)), s, Dv)
        c += fondu_fin(groupe(gros(0, 0, "= " + T["sucre"], 36, JAUNE), 270, 560, pop(s, Dv * 0.85, 0.35)), s, Dv)
        c += fondu_fin(eclat(s, Dv * 0.85, 270, 430, 120), s, Dv)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#0a0d28", "#1a1440", 60, 6, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
