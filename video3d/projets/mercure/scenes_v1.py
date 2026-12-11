# Plans de la vidéo « De la glace sur Mercure » (11/12/2026), format 1 « l'actu en accroche, la pépite en chute ».
# Actu : BepiColombo en orbite autour de Mercure (fiche NovaSTEM du 28/11/2026).
# Pépite : de la glace d'eau dans les cratères polaires jamais éclairés (MESSENGER, 2012).
# Chute : assez de glace pour enfouir Paris sous une couche dix fois plus haute que la tour Eiffel.
# Exécuté par projets/mercure-<langue>/scenes.py (LANGUE = "fr" ou "en").
# Repère 540 × 960 ; titre d'accroche vers y = 135-270 (plans 1-2) ; sous-titres vers y = 595-690 ;
# rien d'important à x > 390 sous y = 420.
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())

GLACE = "#9FE8FF"
CHAUD = "#FF6A2A"

T = {
    "en": {"mercure": "MERCURY", "soleil": "Sun", "date": "NOV 2026", "sol": "GROUND", "plomb": "lead melts at 327 °C",
           "ombre": "SHADOW", "jamais": "never sunlit", "terre": "Earth", "axe_t": "23°", "axe_m": "≈ 0°",
           "glace": "WATER ICE", "tonnes": "tonnes", "tour": "Eiffel Tower · 330 m", "x10": "× 10", "km": "&gt; 3 km",
           "paris": "PARIS",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"mercure": "MERCURE", "soleil": "Soleil", "date": "NOV. 2026", "sol": "SOL", "plomb": "le plomb fond à 327 °C",
           "ombre": "OMBRE", "jamais": "jamais éclairé", "terre": "Terre", "axe_t": "23°", "axe_m": "≈ 0°",
           "glace": "GLACE D'EAU", "tonnes": "tonnes", "tour": "tour Eiffel · 330 m", "x10": "× 10", "km": "&gt; 3 km",
           "paris": "PARIS",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


# ----------------------------------------------------------------------------- dessins
def soleil_geant(cx, cy, r, s):
    puls = 1 + 0.02 * math.sin(s * 3)
    return (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.6 * puls:.1f}" fill="#ff8a1f" opacity="0.35" filter="url(#lueur)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 1.2:.1f}" fill="#ffb020" opacity="0.5" filter="url(#lueur)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffd24a"/><circle cx="{cx - r * 0.2}" cy="{cy - r * 0.2}" r="{r * 0.6}" fill="#ffe98a"/>')


def mercure(cx, cy, r, s, lumiere=1.0, glace=0.0, gid="m"):
    """Mercure : sphère grise criblée de cratères, éclairée par la gauche, avec de la glace au pôle nord."""
    rr = random.Random(5)
    cr = ""
    for _ in range(26):
        a, d = rr.uniform(0, 2 * math.pi), r * math.sqrt(rr.random()) * 0.92
        k = rr.uniform(0.04, 0.13) * r
        x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        cr += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{k:.1f}" fill="#8d8680"/><circle cx="{x + k * 0.2:.1f}" cy="{y + k * 0.2:.1f}" r="{k * 0.75:.1f}" fill="#a69e96"/>'
    out = (f'<defs><radialGradient id="o{gid}" cx="0.25" cy="0.45" r="0.85"><stop offset="0" stop-color="#000" stop-opacity="0"/>'
           f'<stop offset="0.55" stop-color="#000" stop-opacity="{0.15 * lumiere:.2f}"/><stop offset="1" stop-color="#05040a" stop-opacity="{0.85 * lumiere:.2f}"/></radialGradient>'
           f'<clipPath id="c{gid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>'
           f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#b3aba3"/><g clip-path="url(#c{gid})">{cr}</g>'
           f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#o{gid})"/>')
    if glace > 0:
        out += (f'<ellipse cx="{cx + r * 0.08:.1f}" cy="{cy - r * 0.9:.1f}" rx="{r * 0.2:.1f}" ry="{r * 0.06:.1f}" fill="{GLACE}" opacity="{glace:.2f}"/>'
                f'<circle cx="{cx + r * 0.08:.1f}" cy="{cy - r * 0.9:.1f}" r="{r * 0.2 * (1 + 0.15 * math.sin(s * 5)):.1f}" fill="{GLACE}" opacity="{0.35 * glace:.2f}" filter="url(#lueur)"/>')
    return out


def sonde_bepi(x, y, e=1.0, rot=0.0):
    s = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({e:.3f})">'
    s += '<rect x="-100" y="-9" width="70" height="18" fill="#2b4a9c" stroke="#9fb6ff" stroke-width="2"/>'
    s += '<rect x="30" y="-9" width="70" height="18" fill="#2b4a9c" stroke="#9fb6ff" stroke-width="2"/>'
    s += '<rect x="-28" y="-24" width="56" height="48" rx="5" fill="#d9d9e0" stroke="#8a8a96" stroke-width="2"/>'
    s += '<rect x="-28" y="-24" width="56" height="14" rx="5" fill="#f0c060"/>'
    s += '<circle cx="0" cy="-32" r="10" fill="#eee"/><line x1="0" y1="-24" x2="0" y2="-32" stroke="#ccc" stroke-width="3"/>'
    return s + "</g>"


def etoiles_fond(s, n=110, graine=1):
    r = random.Random(graine)
    e = ""
    for i in range(n):
        x, y, t = r.uniform(0, W), r.uniform(0, H), r.uniform(0.5, 1.7)
        e += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{t:.1f}" fill="#fff" opacity="{0.2 + 0.5 * (0.5 + 0.5 * math.sin(s * 2 + i)):.2f}"/>'
    return e


def ouvrir(s, graine=1, n=110):
    return fond(s, n=0) + etoiles_fond(s, n, graine)


def gros_nombre(x, y, texte, taille=40, coul="#fff"):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="{taille}" '
            f'fill="{coul}" stroke="#0a0d26" stroke-width="{taille / 9:.1f}" paint-order="stroke" xml:space="preserve">{texte}</text>')


def tour_eiffel(x, y, h, coul="#c9a27a"):
    """Silhouette de la tour Eiffel, pied au point (x, y), hauteur h : jambes avec arche, 2 plateformes, antenne."""
    l = h * 0.42
    return (f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<path d="M{-l / 2:.1f} 0 C {-l * 0.36:.1f} {-h * 0.2:.1f} {-l * 0.12:.1f} {-h * 0.5:.1f} {-h * 0.025:.1f} {-h * 0.9:.1f} '
            f'L {h * 0.025:.1f} {-h * 0.9:.1f} C {l * 0.12:.1f} {-h * 0.5:.1f} {l * 0.36:.1f} {-h * 0.2:.1f} {l / 2:.1f} 0 '
            f'L {l * 0.3:.1f} 0 Q {l * 0.27:.1f} {-h * 0.17:.1f} 0 {-h * 0.17:.1f} Q {-l * 0.27:.1f} {-h * 0.17:.1f} {-l * 0.3:.1f} 0 Z" fill="{coul}"/>'
            f'<rect x="{-l * 0.36:.1f}" y="{-h * 0.2:.1f}" width="{l * 0.72:.1f}" height="{h * 0.035:.1f}" rx="1" fill="{coul}"/>'
            f'<rect x="{-l * 0.18:.1f}" y="{-h * 0.47:.1f}" width="{l * 0.36:.1f}" height="{h * 0.03:.1f}" rx="1" fill="{coul}"/>'
            f'<rect x="{-l * 0.07:.1f}" y="{-h * 0.82:.1f}" width="{l * 0.14:.1f}" height="{h * 0.025:.1f}" fill="{coul}"/>'
            f'<line x1="0" y1="{-h * 0.9:.1f}" x2="0" y2="{-h:.1f}" stroke="{coul}" stroke-width="{max(1, h * 0.012):.1f}"/></g>')


def ville(y0, coul="#1b1f3f", graine=3):
    """Toits de Paris en silhouette."""
    r = random.Random(graine)
    out, x = "", -700
    while x < W + 700:
        w, h = r.uniform(26, 46), r.uniform(26, 62)
        out += f'<rect x="{x:.1f}" y="{y0 - h:.1f}" width="{w:.1f}" height="{h + 1400:.1f}" fill="{coul}"/>'
        out += f'<path d="M{x:.1f} {y0 - h:.1f} L {x + w / 2:.1f} {y0 - h - 12:.1f} L {x + w:.1f} {y0 - h:.1f} Z" fill="{coul}"/>'
        for k in range(int(h // 16)):
            if r.random() < 0.5:
                out += f'<rect x="{x + 6:.1f}" y="{y0 - h + 8 + k * 16:.1f}" width="6" height="8" fill="#ffcf6a" opacity="0.7"/>'
        x += w + 2
    return out


def regle_v(x, y0, y1, avance, texte, s, t0):
    """Règle verticale qui se déploie vers le haut, avec sa mesure à côté."""
    if avance <= 0:
        return ""
    y = mix(y0, y1, avance)
    return (f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y:.1f}" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round"/>'
            f'<line x1="{x - 12}" y1="{y0}" x2="{x + 12}" y2="{y0}" stroke="{ORANGE}" stroke-width="5"/>'
            f'<line x1="{x - 12}" y1="{y:.1f}" x2="{x + 12}" y2="{y:.1f}" stroke="{ORANGE}" stroke-width="5"/>'
            + etiq(x - 52, (y0 + y) / 2, texte, s, t0, ORANGE, 24))


# ----------------------------------------------------------------------------- les plans
def p1(s, D):
    """« Sur la planète la plus proche du Soleil, il y a de la glace. »"""
    z = mix(1.0, 1.08, sortie(prog(s, 0, D + 0.3)))
    c = soleil_geant(-60, 430, 170, s)
    c += mercure(330, 430, 125, s, glace=prog(s, D * 0.55, D * 0.8))
    c += anneau(330 + 125 * 0.08, 430 - 125 * 0.9, s, D * 0.6, 34)
    c += etiq(330, 610 - 30, T["mercure"], s, 0.3, "#ddd", 20)
    c += etiq(430, 300, T["glace"], s, D * 0.68, GLACE, 18)
    return ouvrir(s) + camera(c, z, 330, 400) + fin()


def p2(s, D):
    """« La sonde BepiColombo vient d'arriver en orbite autour de Mercure. »"""
    c = soleil_geant(-120, 300, 140, s)
    c += mercure(250, 470, 105, s, gid="m2")
    av = prog(s, 0.2, D * 0.9)
    orb = "M 100 470 A 150 70 0 1 1 100.1 470"
    c += trait_progressif(orb, av, "#ffffff88", 2.5, 1000)
    a = math.pi + 2 * math.pi * av
    sx, sy = 250 + 150 * math.cos(a), 470 + 70 * math.sin(a)
    c += sonde_bepi(sx, sy, 0.45, rot=10 * math.sin(s))
    c += groupe(compteur(0, 0, "BEPICOLOMBO", T["date"]), 250, 335, pop(s, D * 0.35))
    return ouvrir(s, 2) + c + fin()


def p3(s, D):
    """« En plein soleil, le sol y dépasse 400 degrés : de quoi faire fondre du plomb. »"""
    c = soleil_geant(270, 60, 120, s)
    # rayons qui tapent sur le sol
    for k in range(7):
        x = 40 + k * 75
        c += f'<line x1="{270 + (x - 270) * 0.2:.1f}" y1="140" x2="{x}" y2="520" stroke="#ffd24a" stroke-width="3" opacity="{0.25 + 0.15 * math.sin(s * 4 + k):.2f}"/>'
    c += '<path d="M0 520 Q 120 505 260 518 T 540 512 L 540 960 L 0 960 Z" fill="#8f877f"/>'
    c += '<path d="M0 520 Q 120 505 260 518 T 540 512 L 540 540 L 0 545 Z" fill="#b3aba3"/>'
    chaleur = prog(s, 0.2, D * 0.5)
    c += f'<rect x="0" y="480" width="{W}" height="60" fill="{CHAUD}" opacity="{0.25 * chaleur * (0.8 + 0.2 * math.sin(s * 8)):.2f}" filter="url(#lueur)"/>'
    c += groupe(compteur(0, 0, T["sol"], f"{int(430 * sortie(chaleur))} °C"), 380, 300, pop(s, 0.25))
    # le lingot de plomb qui fond
    f = sortie(prog(s, D * 0.5, D * 0.95))
    h = mix(46, 10, f)
    lx, ly = 170, 512
    lingot = (f'<ellipse cx="{lx}" cy="{ly}" rx="{mix(48, 95, f):.1f}" ry="{mix(6, 14, f):.1f}" fill="#7d8796"/>'
          f'<path d="M{lx - 48 + 10 * f:.1f} {ly:.1f} L {lx - 38 + 14 * f:.1f} {ly - h:.1f} L {lx + 38 - 14 * f:.1f} {ly - h:.1f} L {lx + 48 - 10 * f:.1f} {ly:.1f} Z" fill="#9aa3b2"/>'
          f'<rect x="{lx - 30 + 10 * f:.1f}" y="{ly - h:.1f}" width="{60 - 20 * f:.1f}" height="5" fill="#c5ccd8"/>')
    c += groupe(lingot, lx, ly, 1.6, cx=lx, cy=ly).replace(f'translate({lx:.2f},{ly:.2f}) scale(1.6000)', f'translate({lx},{ly}) scale(1.6) translate({-lx},{-ly})')
    c += etiq(lx, 405, T["plomb"], s, D * 0.5, "#fff", 16)
    return ouvrir(s, 3, 40) + c + fin()


def p4(s, D):
    """« Mais Mercure ne penche presque pas. Au fond de certains cratères, près des pôles, le Soleil ne se lève jamais. »"""
    cut = D * 0.42
    if s < cut:
        # comparaison des axes : la Terre penche de 23°, Mercure presque pas
        c = ""
        from_x = [(150, "terre", 23), (390, "mercure", 0.03)]
        for x, nom, ang in from_x:
            k = pop(s, 0.1 if nom == "terre" else 0.5, 0.4)
            if nom == "terre":
                corps = terre(0, 0, 62, s * 10)
            else:
                corps = mercure(0, 0, 62, s, lumiere=0.6, gid="m4")
            axe = f'<line x1="0" y1="-100" x2="0" y2="100" stroke="#fff" stroke-width="4" stroke-dasharray="8 6"/>'
            c += groupe(groupe(corps + axe, 0, 0, 1, rotation=ang), x, 380, k)
            c += etiq(x, 520, (T["terre"] if nom == "terre" else T["mercure"].capitalize()) + " · " + (T["axe_t"] if nom == "terre" else T["axe_m"]),
                      s, 0.3 if nom == "terre" else 0.7, "#fff", 18)
        return ouvrir(s, 4) + c + fin()
    u = s - cut
    # coupe d'un cratère près du pôle : le Soleil rase l'horizon, le fond reste dans l'ombre
    c = soleil_geant(-40, 330, 60, s)
    sol = 'M0 420 L 150 420 Q 175 420 195 470 Q 230 560 300 560 Q 370 560 405 470 Q 425 420 450 420 L 540 420 L 540 960 L 0 960 Z'
    c += f'<path d="{sol}" fill="#8f877f"/>'
    # rayons rasants : ils passent au-dessus du cratère
    for k in range(6):
        y = 340 + k * 14
        av = prog(u, 0.1 + 0.08 * k, 0.6 + 0.08 * k)
        c += f'<line x1="20" y1="{y}" x2="{mix(20, 540, av):.1f}" y2="{y + 60 * av:.1f}" stroke="#ffd24a" stroke-width="3" opacity="0.55"/>'
    om = prog(u, 0.6, 1.2)
    c += f'<path d="M195 470 Q 230 560 300 560 Q 370 560 405 470 Q 300 440 195 470 Z" fill="#0b1230" opacity="{0.85 * om:.2f}"/>'
    c += etiq(300, 515, T["ombre"], s, cut + 0.9, "#8fb8ff", 20)
    c += etiq(300, 640 - 40, T["jamais"], s, cut + 1.1, "#fff", 16)
    return ouvrir(s, 4, 60) + c + fin()


def p5(s, D):
    """« Dans cette ombre éternelle, il fait moins 170 degrés. »"""
    c = '<path d="M0 300 Q 120 300 160 420 Q 210 600 300 600 Q 390 600 440 420 Q 480 300 540 300 L 540 960 L 0 960 Z" fill="#6f6862"/>'
    c += '<path d="M160 420 Q 210 600 300 600 Q 390 600 440 420 Q 300 380 160 420 Z" fill="#0b1230"/>'
    f = sortie(prog(s, 0.2, D * 0.8))
    c += groupe(compteur(0, 0, T["ombre"], f"{int(mix(0, -170, f))} °C"), 300, 470, pop(s, 0.15))
    # givre qui gagne le fond du cratère
    rr = random.Random(7)
    for i in range(60):
        if rr.random() > f:
            continue
        x, y = rr.uniform(200, 400), rr.uniform(520, 590)
        c += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr.uniform(1.5, 3.5):.1f}" fill="{GLACE}" opacity="0.8"/>'
    return ouvrir(s, 5, 70) + c + fin()


def p6(s, D):
    """« En 2012, la sonde MESSENGER y a confirmé de la glace d'eau. »"""
    c = '<path d="M0 360 Q 120 360 160 470 Q 210 620 300 620 Q 390 620 440 470 Q 480 360 540 360 L 540 960 L 0 960 Z" fill="#6f6862"/>'
    c += '<path d="M160 470 Q 210 620 300 620 Q 390 620 440 470 Q 300 430 160 470 Z" fill="#0b1230"/>'
    sx = mix(80, 300, sortie(prog(s, 0, D * 0.4)))
    c += sonde(sx, 210, 0.6)
    las = prog(s, D * 0.35, D * 0.6)
    if las > 0:
        for k in range(3):
            c += f'<line x1="{sx}" y1="236" x2="{sx - 40 + 40 * k:.1f}" y2="{mix(236, 560, las):.1f}" stroke="#ff4d6a" stroke-width="2.5" opacity="0.8"/>'
    g = prog(s, D * 0.55, D * 0.85)
    c += f'<path d="M200 540 Q 300 600 400 540 Q 300 520 200 540 Z" fill="{GLACE}" opacity="{g:.2f}"/>'
    c += f'<ellipse cx="300" cy="560" rx="120" ry="34" fill="{GLACE}" opacity="{0.35 * g:.2f}" filter="url(#lueur)"/>'
    c += etiq(300, 500, T["glace"], s, D * 0.65, GLACE, 22)
    c += groupe(compteur(0, 0, "MESSENGER", "2012"), 150, 320, pop(s, 0.2))
    return ouvrir(s, 6, 70) + c + fin()


def p7(s, D):
    """« Il y en aurait peut-être mille milliards de tonnes. » Le compteur s'emballe, les blocs s'empilent."""
    f = sortie(prog(s, 0.1, D * 0.85))
    n = int(1e12 * f ** 3)
    txt = f"{n:,}".replace(",", " " if LANGUE == "fr" else ",")
    c = gros_nombre(270, 330, txt, 34 if n >= 1e11 else 40, GLACE)
    c += etiquette(270, 365, T["tonnes"], "#fff", 20)
    # cubes de glace qui s'empilent
    rr = random.Random(2)
    nb = int(40 * f)
    for i in range(nb):
        col, rang = i % 8, i // 8
        x = 72 + col * 34 + (17 if rang % 2 else 0)
        y = 570 - rang * 30
        k = pop(s, 0.1 + i * D * 0.85 / 40, 0.25)
        cube = ('<rect x="-15" y="-15" width="30" height="30" rx="5" fill="#cdf4ff" stroke="#6fd3f5" stroke-width="2"/>'
                '<rect x="-10" y="-11" width="9" height="5" rx="2" fill="#fff" opacity="0.8"/>')
        c += groupe(cube, x, y, k)
    return ouvrir(s, 7, 80) + c + fin()


def p8(s, D):
    """« Assez pour enfouir Paris sous une couche de glace dix fois plus haute que la tour Eiffel.
    Sur la planète la plus proche du Soleil. » + bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    cut = Dv * 0.68
    if s < cut:
        sol = 575
        H_T = 60                                            # hauteur d'une tour (330 m) dans le monde dessiné
        # la caméra part tout près de la tour et recule à mesure que les tours s'empilent
        n_f = 10 * sortie(prog(s, 0.4, cut * 0.62))
        # le zoom suit la pile : la tour du haut reste toujours dans l'image (sommet vers y ≈ 170)
        z_pile = 400 / ((max(1.0, n_f) + 1) * H_T)
        z = min(2.4, mix(2.4, z_pile, prog(s, 0.3, 0.9)))
        z = max(0.66, z)
        monde = ville(sol, graine=3)
        monde += tour_eiffel(200, sol, H_T, "#d9b27c")
        for k in range(1, int(n_f) + 1):
            monde += groupe(tour_eiffel(0, 0, H_T, "#f0d3a6"), 200, sol - k * H_T, pop(s, 0.4 + (k - 1) * cut * 0.062, 0.25))
        g = sortie(prog(s, cut * 0.62, cut * 0.95))
        hg = 10 * H_T * g
        monde += (f'<defs><linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e6fbff" stop-opacity="0.75"/>'
                  f'<stop offset="1" stop-color="{GLACE}" stop-opacity="0.5"/></linearGradient></defs>'
                  f'<rect x="-1500" y="{sol - hg:.1f}" width="3500" height="{hg:.1f}" fill="url(#gl)"/>'
                  f'<rect x="-1500" y="{sol - hg:.1f}" width="3500" height="6" fill="#fff" opacity="{0.95 * g:.2f}"/>')
        rr = random.Random(4)
        for k in range(14):                              # reflets et fissures dans la glace
            yk = sol - rr.uniform(0.05, 0.95) * hg
            xk = rr.uniform(-300, 700)
            monde += f'<path d="M{xk:.1f} {yk:.1f} l {rr.uniform(20, 60):.1f} {rr.uniform(-12, 12):.1f} l {rr.uniform(15, 40):.1f} {rr.uniform(-10, 10):.1f}" stroke="#fff" stroke-width="2" fill="none" opacity="{0.5 * g:.2f}"/>' if hg > 30 else ""
        c = camera(monde, z, 200, sol)
        # textes à l'écran (hors caméra) : compteur de tours, règle, épaisseur
        k10 = min(10, int(n_f + 0.0001))
        c += groupe(compteur(0, 0, T["tour"], f"× {k10}"), 330, 240, pop(s, 0.5))
        haut = sol - 10 * H_T * z
        c += regle_v(330, sol, mix(sol, haut, g), g, T["km"], s, cut * 0.75) if g > 0 else ""
        c += etiq(110, 555, T["paris"], s, 0.1, "#fff", 18)
        return ouvrir(s, 8, 70) + c + fin()
    # retour à l'image du début : Mercure, le Soleil… et la glace au pôle
    u = s - cut
    c = soleil_geant(-60, 430, 170, s)
    c += mercure(330, 430, 125, s, glace=1.0, gid="m8")
    c += anneau(330 + 125 * 0.08, 430 - 125 * 0.9, s, cut + 0.2, 34)
    out = ouvrir(s, 1) + groupe(c, opacite=prog(u, 0, 0.4))
    if s > Dv:
        out += f'<rect width="{W}" height="{H}" fill="#05061a" opacity="{0.6 * prog(s, Dv, Dv + 0.4):.2f}"/>'
        out += bandeau(s, Dv + 0.1)
    return out + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 8) for i in range(1, 9)}
