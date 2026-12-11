# Plans de la vidéo « Géminides » (11/12/2026), format 4 « le rendez-vous à ne pas rater ».
# Exécuté par projets/geminides-<langue>/scenes.py, qui définit LANGUE ("en" ou "fr") avant.
# Repère 540 × 960 (rendu 1080 × 1920). Zones sûres : voir l'en-tête de projets/asteroide/outils_dessin.py
# (titre d'accroche vers y = 135-270 aux plans 1-2, sous-titres vers y = 595-690, rien d'important à x > 390
# sous y = 420).
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))           # dossier du projet de la langue
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())

T = {
    "en": {"date": "SUN · DEC 13", "nuit": "night of Dec 13 → 14", "heure": "best around 2 am", "par_h": "per hour",
           "nom": "GEMINIDS", "comete": "comet", "glace": "ice + dust", "asteroide": "ASTEROID", "roche": "solid rock",
           "km": "≈ 6 km", "soleil": "Sun", "mercure": "Mercury", "terre": "Earth", "temp": "SURFACE", "poussiere": "DUST TRAIL",
           "vitesse": "SPEED", "kms": "35 km/s", "sable": "grain of sand", "sombre": "dark spot", "haut": "look up",
           "minutes": "20 min", "yeux": "eyes adjust", "gemeaux": "Gemini",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"date": "DIM. 13 DÉC.", "nuit": "nuit du 13 au 14 déc.", "heure": "le mieux : vers 2 h", "par_h": "par heure",
           "nom": "GÉMINIDES", "comete": "comète", "glace": "glace + poussière", "asteroide": "ASTÉROÏDE",
           "roche": "de la roche", "km": "≈ 6 km", "soleil": "Soleil", "mercure": "Mercure", "terre": "Terre",
           "temp": "SURFACE", "poussiere": "POUSSIÈRE", "vitesse": "VITESSE", "kms": "35 km/s", "sable": "grain de sable",
           "sombre": "coin sombre", "haut": "regarder haut", "minutes": "20 min", "yeux": "yeux habitués",
           "gemeaux": "Gémeaux",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())

def regle(x0, x1, y, avance, texte, s, t0):
    """Règle orange qui se déploie du centre vers les bords, avec sa mesure au-dessus."""
    if avance <= 0:
        return ""
    xm = (x0 + x1) / 2
    a, b = mix(xm, x0, avance), mix(xm, x1, avance)
    return (f'<line x1="{a:.1f}" y1="{y}" x2="{b:.1f}" y2="{y}" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round"/>'
            f'<line x1="{a:.1f}" y1="{y - 13}" x2="{a:.1f}" y2="{y + 13}" stroke="{ORANGE}" stroke-width="5"/>'
            f'<line x1="{b:.1f}" y1="{y - 13}" x2="{b:.1f}" y2="{y + 13}" stroke="{ORANGE}" stroke-width="5"/>'
            + etiq(xm, y - 22, texte, s, t0, ORANGE, 24))


RADIANT = (300, 175)            # point d'où semblent venir les étoiles filantes (constellation des Gémeaux)


# ----------------------------------------------------------------------------- éléments
def ciel(s, graine=1, n=150, dy=0.0):
    """Ciel d'hiver très noir (document SVG ouvert) : fond + étoiles."""
    return fond(s, n=0) + etoiles_ciel(s, graine, n, dy)


def etoiles_ciel(s, graine=1, n=150, dy=0.0):
    """Étoiles qui scintillent et voie lactée discrète (sans le fond : peut aller dans une caméra)."""
    r = random.Random(graine)
    e = ('<path d="M-40 760 C 140 520, 330 360, 600 80" stroke="#8fa2ff" stroke-width="120" opacity="0.06" '
         'fill="none" filter="url(#lueur)"/>')
    for i in range(n):
        x, y, t = r.uniform(-20, W + 20), r.uniform(-20, H) + dy * r.uniform(0.3, 1), r.uniform(0.5, 1.9)
        sc = 0.55 + 0.45 * math.sin(s * r.uniform(1.5, 3.8) + i)
        e += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{t:.1f}" fill="#fff" opacity="{0.2 + 0.7 * sc * t / 1.9:.2f}"/>'
    return e


def gemeaux(x, y, a=1.0):
    """Petite constellation des Gémeaux (Castor et Pollux plus brillantes), reliée par des traits fins."""
    pts = [(0, 0), (16, -4), (-6, 22), (12, 20), (-14, 46), (8, 48), (-22, 70), (4, 74)]
    s = (f'<polyline points="{" ".join(f"{x + px},{y + py}" for px, py in pts[0::2])}" stroke="#9fb4ff" stroke-width="1.2" fill="none" opacity="{0.5 * a:.2f}"/>'
         f'<polyline points="{" ".join(f"{x + px},{y + py}" for px, py in pts[1::2])}" stroke="#9fb4ff" stroke-width="1.2" fill="none" opacity="{0.5 * a:.2f}"/>')
    for k, (px, py) in enumerate(pts):
        rr = 3.2 if k < 2 else 1.8
        s += f'<circle cx="{x + px}" cy="{y + py}" r="{rr}" fill="#fff" opacity="{a:.2f}"/>'
    return s


def filante(x, y, ang, long, avance, ep=3.2, coul="#ffffff", id_=0):
    """Étoile filante : tête brillante + traînée effilée qui s'efface. avance 0 → 1 (vie de l'étoile filante)."""
    if avance <= 0 or avance >= 1:
        return ""
    t = sortie(avance)
    L = long * min(1, avance * 2.2) * (1 - 0.3 * avance)
    hx, hy = x + math.cos(ang) * long * t * 1.3, y + math.sin(ang) * long * t * 1.3
    qx, qy = hx - math.cos(ang) * L, hy - math.sin(ang) * L
    nx, ny = -math.sin(ang), math.cos(ang)
    a = 1 - prog(avance, 0.7, 1.0)
    gid = f"fg{id_}"
    return (f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{qx:.1f}" y1="{qy:.1f}" x2="{hx:.1f}" y2="{hy:.1f}">'
            f'<stop offset="0" stop-color="{coul}" stop-opacity="0"/><stop offset="1" stop-color="{coul}" stop-opacity="{a:.2f}"/>'
            f'</linearGradient></defs>'
            f'<polygon points="{qx:.1f},{qy:.1f} {hx + nx * ep:.1f},{hy + ny * ep:.1f} {hx - nx * ep:.1f},{hy - ny * ep:.1f}" fill="url(#{gid})"/>'
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{ep * 2.2:.1f}" fill="{coul}" opacity="{0.35 * a:.2f}" filter="url(#flou)"/>'
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{ep * 0.9:.1f}" fill="#fff" opacity="{a:.2f}"/>')


def pluie(s, debut=0.0, par_s=3.0, graine=7, radiant=RADIANT, zone=(0, 0, W, 600), duree=(0.6, 1.0), longueur=(110, 210)):
    """Pluie d'étoiles filantes qui semblent toutes venir du radiant (vrai effet de perspective).
    zone = rectangle où les étoiles filantes peuvent naître (on évite le sol et les textes)."""
    out = ""
    r = random.Random(graine)
    n = int((s - debut + 1.2) * par_s) + 1
    for i in range(max(0, n)):
        t0 = debut - 1.2 + i / par_s + r.uniform(-0.12, 0.12)
        vie = r.uniform(*duree)
        ang = r.uniform(0, 2 * math.pi)
        d0 = r.uniform(25, 260)
        x, y = radiant[0] + math.cos(ang) * d0, radiant[1] + math.sin(ang) * d0
        coul = r.choice(["#ffffff", "#ffffff", "#fff4c8", "#cfe3ff", "#d7ffe9"])
        lg, ep = r.uniform(*longueur), r.uniform(2.6, 4.2)
        if not (zone[0] < x < zone[2] and zone[1] < y < zone[3]):
            continue
        a = (s - t0) / vie
        out += filante(x, y, ang, lg, a, ep, coul, id_=f"{graine}_{i}")
    return out


def paysage(teinte="#05060f"):
    """Silhouette d'horizon : collines, sapins, une maison avec une fenêtre allumée."""
    s = (f'<path d="M0 640 Q 120 590 230 625 T 430 610 T 540 630 L 540 960 L 0 960 Z" fill="#0a0c1c"/>'
         f'<path d="M0 690 Q 160 650 300 680 T 540 670 L 540 960 L 0 960 Z" fill="{teinte}"/>')
    for x, h in ((40, 70), (70, 52), (470, 80), (505, 58), (440, 46)):
        s += f'<path d="M{x} {690 - h} L {x - 18} {692} L {x + 18} {692} Z" fill="{teinte}"/>'
    s += (f'<rect x="150" y="640" width="70" height="50" fill="{teinte}"/><path d="M142 642 L 185 610 L 228 642 Z" fill="{teinte}"/>'
          '<rect x="190" y="655" width="14" height="14" fill="#ffcf6a" opacity="0.85"/>')
    return s


def roche(cx, cy, r, rot=0.0, chaleur=0.0, graine=4):
    """Astéroïde Phaéton : roche gris-bleu (c'est un astéroïde « bleu »), qui rougit quand il chauffe."""
    rr = random.Random(graine)
    pts = []
    for i in range(18):
        a = 2 * math.pi * i / 18
        k = rr.uniform(0.84, 1.05)
        pts.append((r * k * math.cos(a), r * 0.86 * k * math.sin(a)))
    base = "#6f7a93"
    s = ""
    if chaleur > 0:
        s += f'<circle cx="{cx}" cy="{cy}" r="{r * 1.35:.1f}" fill="#ff5a1f" opacity="{0.55 * chaleur:.2f}" filter="url(#lueur)"/>'
    s += f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f})">'
    s += f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{base}" stroke="#4a536a" stroke-width="{max(1, r / 22):.1f}"/>'
    s += f'<polygon points="{" ".join(f"{x * 0.8 - r * 0.12:.1f},{y * 0.7 - r * 0.14:.1f}" for x, y in pts)}" fill="#8792ad"/>'
    for _ in range(7):
        s += (f'<circle cx="{rr.uniform(-0.6, 0.6) * r:.1f}" cy="{rr.uniform(-0.5, 0.5) * r:.1f}" r="{rr.uniform(0.07, 0.15) * r:.1f}" '
              f'fill="#555e75"/>')
    if chaleur > 0:
        s += (f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="#ff6a2a" opacity="{0.6 * chaleur:.2f}"/>'
              f'<path d="M{-0.5 * r:.1f} {-0.2 * r:.1f} L {-0.1 * r:.1f} {0.05 * r:.1f} L {0.15 * r:.1f} {-0.1 * r:.1f} L {0.5 * r:.1f} {0.2 * r:.1f}" '
              f'stroke="#ffe08a" stroke-width="{max(1.5, r / 18):.1f}" fill="none" opacity="{chaleur:.2f}"/>')
    return s + "</g>"


def comete(cx, cy, e=1.0, s=0.0):
    """Comète : noyau de glace + longue queue bleutée."""
    q = 1 + 0.04 * math.sin(s * 5)
    return (f'<g transform="translate({cx:.1f},{cy:.1f}) scale({e:.3f})">'
            f'<path d="M0 -14 Q 220 -60 330 -10 Q 220 -20 0 14 Z" fill="#8fd3ff" opacity="0.35" transform="scale({q:.3f},1)"/>'
            f'<path d="M0 -8 Q 200 -30 300 10 Q 200 0 0 8 Z" fill="#dff3ff" opacity="0.5"/>'
            '<circle cx="0" cy="0" r="26" fill="#bfe8ff" opacity="0.5" filter="url(#lueur)"/>'
            '<circle cx="0" cy="0" r="15" fill="#eaf7ff"/><circle cx="-4" cy="-4" r="6" fill="#fff"/></g>')


def soleil(cx, cy, r):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r * 2.2}" fill="#ffb020" opacity="0.35" filter="url(#lueur)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffd24a"/><circle cx="{cx - r * 0.3}" cy="{cy - r * 0.3}" r="{r * 0.45}" fill="#fff1a8"/>')


# Orbite de Phaéton à l'échelle (1 UA = 105 px) : périhélie 0,14 UA, aphélie 2,40 UA, e ≈ 0,89.
SOL = (125, 470)
UA = 125
A_ORB, E_ORB = 1.27 * UA, 0.89
B_ORB = A_ORB * math.sqrt(1 - E_ORB ** 2)
INCL = -28                       # orbite légèrement inclinée à l'écran


def point_orbite(f):
    """Position sur l'orbite de Phaéton (f = 0 : au plus près du Soleil, 0,5 : au plus loin)."""
    th = 2 * math.pi * f
    x, y = -A_ORB * E_ORB + A_ORB * math.cos(th), B_ORB * math.sin(th)
    # périhélie du côté gauche, vers le Soleil
    x = -x
    a = math.radians(INCL)
    return SOL[0] + x * math.cos(a) - y * math.sin(a), SOL[1] + x * math.sin(a) + y * math.cos(a)


def orbite_chemin():
    return "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in (point_orbite(k / 120) for k in range(121))) + " Z"


def thermometre(x, y, valeur, niveau, s):
    """Thermomètre qui monte, avec la valeur au-dessus."""
    h = 150
    return (f'<rect x="{x - 13}" y="{y - h}" width="26" height="{h}" rx="13" fill="#1b1e3d" stroke="#ffffff55" stroke-width="2"/>'
            f'<rect x="{x - 7}" y="{y - h * niveau + 6:.1f}" width="14" height="{h * niveau - 6:.1f}" rx="7" fill="#ff5a3c"/>'
            f'<circle cx="{x}" cy="{y + 10}" r="20" fill="#ff5a3c" stroke="#ffffff55" stroke-width="2"/>'
            + etiquette(x, y - h - 18, valeur, "#ffb39a", 26))


def carte_conseil(x, y, icone, texte, k):
    c = (f'<rect x="-55" y="-55" width="110" height="110" rx="20" fill="#12163a" stroke="{ORANGE}" stroke-width="2.5"/>'
         + groupe(icone, 0, 0, 0.9) + etiquette(0, 82, texte, "#fff", 16))
    return groupe(c, x, y, k)


# ----------------------------------------------------------------------------- les plans
def p1(s, D):
    """« Dimanche soir, sous un ciel bien noir, jusqu'à cent étoiles filantes par heure. »"""
    z = mix(1.0, 1.06, sortie(prog(s, 0, D + 0.3)))
    c = etoiles_ciel(s) + gemeaux(*RADIANT, a=0.8)
    c += pluie(s, debut=-1.5, par_s=6.0, graine=7, zone=(0, 0, W, 560))
    c += paysage()
    c += mascotte(400, 790, 0.62, s, regard=(-0.4, -1), humeur="surpris")
    c += groupe(compteur(0, 0, T["par_h"], str(int(100 * sortie(prog(s, D * 0.45, D * 0.95))))), 120, 560, pop(s, D * 0.4))
    return fond(s, n=0) + camera(c, z, 270, 480) + fin()


def p2(s, D):
    """« C'est la plus belle pluie d'étoiles filantes de l'année : les Géminides. » Calendrier + nom."""
    c = ciel(s, graine=2) + gemeaux(*RADIANT, a=1.0)
    c += pluie(s, debut=-1.5, par_s=4.0, graine=11, zone=(0, 0, W, 560))
    c += paysage()
    k = pop(s, 0.15, 0.45)
    cal = ('<rect x="-95" y="-70" width="190" height="140" rx="18" fill="#fff"/>'
           f'<rect x="-95" y="-70" width="190" height="42" rx="18" fill="{ROSE}"/><rect x="-95" y="-40" width="190" height="12" fill="{ROSE}"/>'
           f'<text x="0" y="-41" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="20" fill="#fff">{T["date"]}</text>'
           '<text x="0" y="40" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="64" fill="#16141F">13</text>')
    c += groupe(cal, 150, 420, k, rotation=-4 * (1 - k))
    c += etiq(150, 525, T["nuit"], s, 0.5, "#fff", 17)
    c += etiq(150, 550, T["heure"], s, 0.7, ORANGE, 16)
    c += anneau(RADIANT[0] + 4, RADIANT[1] + 36, s, D * 0.55, 62)
    c += etiq(RADIANT[0] + 4, RADIANT[1] + 128, T["nom"], s, D * 0.6, ORANGE, 24)
    return c + fin()


def p3(s, D):
    """« Presque toutes les pluies d'étoiles filantes viennent de comètes, des boules de glace. »"""
    arr = sortie(prog(s, 0, 1.2))
    c = fond(s, dx=-s * 8, graine=3)
    c += comete(mix(560, 200, arr), mix(250, 360, arr), 1.25, s)
    c += etiq(200, 290, T["comete"], s, 0.6, "#bfe8ff", 22)
    c += etiq(200, 440, T["glace"], s, D * 0.55, "#fff", 18)
    c += anneau(200, 360, s, D * 0.5, 40)
    # quelques grains de poussière qui se détachent de la queue
    rr = random.Random(5)
    for i in range(24):
        f = (s * 0.25 + i / 24) % 1
        c += f'<circle cx="{200 + 60 + 300 * f:.1f}" cy="{360 - 10 + rr.uniform(-40, 40) * f:.1f}" r="{rr.uniform(1, 2.6):.1f}" fill="#dff3ff" opacity="{0.8 * (1 - f) * arr:.2f}"/>'
    c += mascotte(100, 560, 0.45, s, regard=(1, -0.6), humeur="content")
    return c + fin()


def p4(s, D):
    """« Mais celles-ci viennent d'un astéroïde, un caillou de six kilomètres : Phaéton. »"""
    c = fond(s, graine=4)
    k = sortie(prog(s, 0, 0.7))
    # la comète glisse hors du cadre, barrée, l'astéroïde arrive
    c += groupe(comete(0, 0, 0.6, s) + '<line x1="-40" y1="-40" x2="40" y2="40" stroke="#ff4d4d" stroke-width="7" stroke-linecap="round"/>',
                mix(150, -120, prog(s, 0.2, 0.9)), 230, 1, opacite=1 - prog(s, 0.5, 0.9))
    c += groupe(roche(0, 0, 105, rot=s * 6), 250, mix(560, 400, k), mix(0.4, 1, k))
    c += etiq(250, 260, T["asteroide"], s, 0.5, ORANGE, 26)
    c += etiq(250, 285, T["roche"], s, 0.7, "#fff", 17)
    c += regle(145, 355, 540, prog(s, D * 0.45, D * 0.45 + 0.5), T["km"], s, D * 0.45 + 0.25)
    c += etiq(250, 590, "PHAÉTON" if LANGUE == "fr" else "PHAETHON", s, D * 0.75, "#fff", 30)
    return c + fin()


def p5(s, D):
    """« Il passe plus près du Soleil que Mercure, et sa surface dépasse 700 degrés. » Orbite à l'échelle."""
    c = fond(s, graine=5)
    a = prog(s, 0, 0.7)
    c += groupe(f'<circle cx="{SOL[0]}" cy="{SOL[1]}" r="{UA}" fill="none" stroke="#6fb3ff66" stroke-width="2" stroke-dasharray="5 6"/>'
                f'<circle cx="{SOL[0]}" cy="{SOL[1]}" r="{0.39 * UA:.1f}" fill="none" stroke="#ffffff55" stroke-width="2" stroke-dasharray="4 5"/>',
                opacite=a)
    c += soleil(*SOL, 11)
    c += etiq(SOL[0] - 50, SOL[1] + 6, T["soleil"], s, 0.3, "#ffd24a", 16)
    am = 2 * math.pi * (0.1 + s * 0.08)
    mx, my = SOL[0] + 0.39 * UA * math.cos(am), SOL[1] + 0.39 * UA * math.sin(am)
    c += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="4.5" fill="#c9b9a6"/>' + etiq(SOL[0] - 4, SOL[1] - 0.39 * UA - 10, T["mercure"], s, 0.5, "#ddd", 14)
    at = 2 * math.pi * (0.62 + s * 0.02)
    tx, ty = SOL[0] + UA * math.cos(at), SOL[1] + UA * math.sin(at)
    c += terre(tx, ty, 10, s * 10) + etiq(tx, ty + 27, T["terre"], s, 0.5, "#9fd0ff", 15)
    # l'orbite de Phaéton se dessine, puis Phaéton plonge vers le Soleil
    c += trait_progressif(orbite_chemin(), prog(s, 0.2, D * 0.45), ORANGE, 3, 1000)
    f = 0.5 + 0.5 * doux(prog(s, D * 0.2, D * 0.62))              # de l'aphélie (0,5) au périhélie (1)
    px, py = point_orbite(f)
    chaud = prog(s, D * 0.55, D * 0.75)
    c += roche(px, py, mix(11, 15, chaud), s * 40, chaud)
    c += anneau(px, py, s, D * 0.6, 22)
    t = sortie(prog(s, D * 0.6, D * 0.95))
    c += groupe(compteur(0, 0, T["temp"], f"{int(730 * t)} °C"), 280, 220, pop(s, D * 0.56))
    if t > 0:
        c += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{30 + 10 * math.sin(s * 9):.1f}" fill="#ff5a1f" opacity="{0.35 * t:.2f}" filter="url(#lueur)"/>'
    return c + fin()


def p6(s, D):
    """« Chauffé à chaque passage, il s'effrite et sème de la poussière sur sa route. »"""
    c = fond(s, graine=6)
    c += soleil(*SOL, 11)
    c += f'<path d="{orbite_chemin()}" stroke="#ffffff22" stroke-width="2" fill="none"/>'
    # la traînée de poussière se remplit le long de l'orbite
    rem = prog(s, 0.2, D * 0.9)
    rr = random.Random(8)
    for i in range(420):
        f = rr.random()
        if f > rem:
            continue
        x, y = point_orbite(f)
        e = rr.gauss(0, 4 + 5 * f)
        c += f'<circle cx="{x + e:.1f}" cy="{y + rr.gauss(0, 4):.1f}" r="{rr.uniform(0.8, 2.0):.1f}" fill="#ffd9a0" opacity="{rr.uniform(0.35, 0.85):.2f}"/>'
    fp = (0.12 + s * 0.07) % 1
    px, py = point_orbite(fp)
    c += roche(px, py, 13, s * 40, 0.6 * (1 - prog(fp, 0, 0.3)))
    # gros plan en médaillon : la roche se fissure et lâche des grains
    k = pop(s, D * 0.15, 0.45)
    med = (f'<circle cx="0" cy="0" r="92" fill="#0b0e26" stroke="{ORANGE}" stroke-width="3"/>'
           + roche(0, 0, 58, 10 + s * 5, 0.5 + 0.3 * math.sin(s * 3), graine=9))
    rr2 = random.Random(3)
    for i in range(16):
        f = (s * 0.5 + i / 16) % 1
        a = rr2.uniform(-0.6, 0.6)
        med += f'<circle cx="{40 + 70 * f:.1f}" cy="{a * 70 * f:.1f}" r="{rr2.uniform(1.5, 3.5) * (1 - f * 0.5):.1f}" fill="#ffd9a0" opacity="{1 - f:.2f}"/>'
    c += groupe(f'<g clip-path="url(#cm)">{med}</g>'.replace('clip-path="url(#cm)"', ''), 165, 250, k)
    c += etiq(300, 560, T["poussiere"], s, D * 0.5, ORANGE, 24)
    return c + fin()


def p7(s, D):
    """« Chaque décembre, la Terre traverse cette poussière. Chaque grain, gros comme du sable, brûle à 35 km/s. »"""
    cut = D * 0.45
    if s < cut:
        u = s / cut
        c = fond(s, graine=7)
        rr = random.Random(12)
        for i in range(260):                        # le courant de poussière, en diagonale
            t = rr.random()
            x = mix(-40, 600, t)
            y = mix(620, 160, t) + rr.gauss(0, 32)
            dx = (s * 22) % 40
            c += f'<circle cx="{x + dx:.1f}" cy="{y - dx * 0.7:.1f}" r="{rr.uniform(0.8, 2.2):.1f}" fill="#ffd9a0" opacity="{rr.uniform(0.3, 0.8):.2f}"/>'
        ex = mix(80, 300, doux(u))
        ey = mix(300, 420, doux(u))
        c += terre(ex, ey, 70, s * 12)
        c += etiq(ex, ey + 100, T["terre"], s, 0.2, "#9fd0ff", 18)
        c += etiq(380, 230, T["poussiere"], s, 0.3, ORANGE, 18)
        return c + fin()
    u = s - cut
    c = ciel(s, graine=9) + paysage()
    # gros plan : un grain de sable entre dans l'air et s'embrase
    k = pop(u, 0.05, 0.4)
    grain = (f'<circle cx="0" cy="0" r="58" fill="#0b0e26" stroke="{ORANGE}" stroke-width="3"/>'
             '<circle cx="0" cy="0" r="9" fill="#c9a77a"/><circle cx="-3" cy="-3" r="3" fill="#e8d2b0"/>')
    c += groupe(grain + etiquette(0, 88, T["sable"], "#fff", 16), 120, 250, k, opacite=1 - prog(u, (D - cut) * 0.55, (D - cut) * 0.7))
    a = prog(u, 0.4, D - cut - 0.2)
    c += filante(470, 150, math.radians(140), 330, mix(0.05, 0.96, a), 4.5, "#fff1c4", id_="g7")
    c += groupe(compteur(0, 0, T["vitesse"], T["kms"]), 170, 470, pop(u, 0.55))
    return c + fin()


def p8(s, D):
    """« Pour les voir : un coin sombre, les yeux vers le haut, et vingt minutes pour vous habituer au noir. »"""
    c = ciel(s, graine=10) + pluie(s, debut=-1, par_s=1.5, graine=21, zone=(0, 120, W, 250))
    c += paysage()
    ic_sombre = ('<circle cx="0" cy="-8" r="26" fill="#f2e6b6"/><circle cx="11" cy="-16" r="24" fill="#12163a"/>'
                 '<line x1="-30" y1="26" x2="30" y2="26" stroke="#fff" stroke-width="3"/>')
    ic_haut = ('<ellipse cx="0" cy="12" rx="26" ry="15" fill="#fff"/><circle cx="0" cy="8" r="9" fill="#16141F"/>'
               f'<path d="M0 -40 L -14 -22 M0 -40 L 14 -22 M0 -40 L 0 -14" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round" fill="none"/>')
    ang = 2 * math.pi * prog(s, D * 0.6, D) * 0.33
    ic_min = ('<circle cx="0" cy="0" r="30" fill="none" stroke="#fff" stroke-width="4"/>'
              f'<path d="M0 0 L 0 -30 A 30 30 0 {1 if ang > math.pi else 0} 1 {30 * math.sin(ang):.1f} {-30 * math.cos(ang):.1f} Z" fill="{ORANGE}" opacity="0.8"/>'
              '<line x1="0" y1="0" x2="0" y2="-22" stroke="#fff" stroke-width="4" stroke-linecap="round"/>')
    c += carte_conseil(95, 330, ic_sombre, T["sombre"], pop(s, D * 0.1))
    c += carte_conseil(230, 330, ic_haut, T["haut"], pop(s, D * 0.35))
    c += carte_conseil(365, 330, ic_min, T["minutes"], pop(s, D * 0.6))
    c += mascotte(95, 700, 0.42, s, regard=(0.3, -1), humeur="content")
    return c + fin()


def p9(s, D):
    """« Dimanche soir, chaque étoile filante sera un grain de cet astéroïde qui a frôlé le Soleil. » + bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    c = ciel(s, graine=1) + gemeaux(*RADIANT, a=0.9)
    c += pluie(s, debut=-1.5, par_s=6.0, graine=31, zone=(0, 0, W, 560))
    c += paysage()
    c += mascotte(400, 790, 0.62, s, regard=(-0.4, -1), humeur="surpris")
    # un grain mis en valeur, avec un petit Phaéton fantôme qui rappelle d'où il vient
    q = pop(s, Dv * 0.45, 0.4) * (1 - prog(s, Dv, Dv + 0.3))
    c += groupe(roche(0, 0, 26, s * 30, 0.5) + etiquette(0, 50, "PHAÉTON" if LANGUE == "fr" else "PHAETHON", ORANGE, 15), 140, 330, q)
    if s > Dv:
        c += f'<rect width="{W}" height="{H}" fill="#05061a" opacity="{0.55 * prog(s, Dv, Dv + 0.4):.2f}"/>'
        c += bandeau(s, Dv + 0.1)
    return c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 9) for i in range(1, 10)}
