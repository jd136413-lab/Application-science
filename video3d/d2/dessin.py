"""Aperçus 2D façon « explication simple » : petites fonctions qui écrivent du SVG (540 × 960)."""
import math
import random

W, H = 540, 960
ORANGE = "#FFB020"
ROSE = "#FF5A8A"     # couleurs du logo NovaSTEM
BLEU = "#3D7BFF"


def doc(*corps, fond="nuit"):
    fonds = {
        "nuit": ('<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1030"/>'
                 '<stop offset="0.6" stop-color="#1d1f4d"/><stop offset="1" stop-color="#2b2350"/></linearGradient>'),
        "espace": ('<radialGradient id="g" cx="0.5" cy="0.4" r="0.8"><stop offset="0" stop-color="#1a1f4a"/>'
                   '<stop offset="1" stop-color="#070918"/></radialGradient>'),
        "dedans": ('<radialGradient id="g" cx="0.5" cy="0.45" r="0.75"><stop offset="0" stop-color="#3a2a5c"/>'
                   '<stop offset="1" stop-color="#140f2a"/></radialGradient>'),
    }
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{fonds[fond]}<filter id="lueur" x="-50%" y="-50%" width="200%" height="200%">'
            f'<feGaussianBlur stdDeviation="14"/></filter>'
            f'<filter id="ombre"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000" flood-opacity="0.7"/></filter>'
            f'</defs><rect width="{W}" height="{H}" fill="url(#g)"/>' + "".join(corps) + "</svg>")


def etoiles(n=70, graine=1, haut=H):
    r = random.Random(graine)
    return "".join(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, haut):.0f}" r="{r.uniform(0.6, 1.8):.1f}" '
                   f'fill="#fff" opacity="{r.uniform(0.3, 0.9):.2f}"/>' for _ in range(n))


def sous_titre(texte, y=700):
    """Sous-titre court en minuscules ; *mot* = mot clé en orange."""
    lignes = texte.split("|")
    s = ""
    for i, l in enumerate(lignes):
        morceaux = []
        for k, m in enumerate(l.split("*")):
            if m:
                morceaux.append(f'<tspan fill="{ORANGE if k % 2 else "#fff"}">{m}</tspan>')
        s += (f'<text x="{W / 2}" y="{y + i * 34}" text-anchor="middle" font-family="Montserrat" font-weight="800" '
              f'font-size="27" filter="url(#ombre)" xml:space="preserve">{"".join(morceaux)}</text>')
    return s


def titre(lignes, y=110):
    s = ""
    for i, l in enumerate(lignes):
        c = ORANGE if i == len(lignes) - 1 else "#fff"
        s += (f'<text x="{W / 2}" y="{y + i * 52}" text-anchor="middle" font-family="Montserrat" font-weight="900" '
              f'font-size="46" fill="{c}" stroke="#000" stroke-width="5" paint-order="stroke">{l}</text>')
    return s


def etiquette(x, y, texte, couleur="#fff", taille=17, ancre="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{ancre}" font-family="Montserrat" font-weight="800" font-size="{taille}" '
            f'fill="{couleur}" filter="url(#ombre)">{texte}</text>')


def compteur(x, y, haut, valeur):
    l = max(150, 16 * len(str(valeur)) + 36)
    return (f'<rect x="{x - l / 2}" y="{y - 30}" width="{l}" height="58" rx="10" fill="#0b0e22" stroke="#ffffff33"/>'
            f'<text x="{x}" y="{y - 12}" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="11" '
            f'fill="#aab">{haut}</text><text x="{x}" y="{y + 16}" text-anchor="middle" font-family="Montserrat" '
            f'font-weight="800" font-size="24" fill="#fff">{valeur}</text>')


def cercle_rep(x, y, r=26):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{ORANGE}" stroke-width="4"/>'


def fleche(x1, y1, x2, y2, c="#fff", e=4):
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - 16 * math.cos(a - 0.45), y2 - 16 * math.sin(a - 0.45))
    p2 = (x2 - 16 * math.cos(a + 0.45), y2 - 16 * math.sin(a + 0.45))
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{e}" stroke-linecap="round"/>'
            f'<polygon points="{x2},{y2} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{c}"/>')


def colline(y=760, couleur="#141632"):
    return f'<path d="M0 {y} Q {W * 0.35} {y - 60} {W} {y - 10} L {W} {H} L 0 {H} Z" fill="{couleur}"/>'


def ville(y=740, graine=3):
    r = random.Random(graine)
    s, x = "", 300
    while x < W:
        w, h = r.randint(26, 46), r.randint(40, 150)
        s += f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="#20234a"/>'
        for fy in range(int(y - h + 8), int(y - 6), 12):
            for fx in range(x + 5, x + w - 5, 9):
                if r.random() < 0.35:
                    s += f'<rect x="{fx}" y="{fy}" width="4" height="5" fill="#ffd77a" opacity="0.85"/>'
        x += w + r.randint(2, 10)
    return s


def nova(x, y, echelle=1.0, regard=(1, 0), bras=None, humeur="normal", couleur=ROSE):
    """Mascotte NovaSTEM « Nova » : tête ronde bleue avec un petit atome, sweat rose. (x, y) = pieds."""
    e = echelle
    t = f'<g transform="translate({x},{y}) scale({e})">'
    t += '<line x1="-12" y1="0" x2="-10" y2="-70" stroke="#111" stroke-width="7" stroke-linecap="round"/>'
    t += '<line x1="12" y1="0" x2="10" y2="-70" stroke="#111" stroke-width="7" stroke-linecap="round"/>'
    t += '<ellipse cx="-16" cy="2" rx="13" ry="6" fill="#fff"/><ellipse cx="16" cy="2" rx="13" ry="6" fill="#fff"/>'
    t += f'<path d="M-30 -66 Q -34 -140 0 -146 Q 34 -140 30 -66 Z" fill="{couleur}"/>'
    t += '<rect x="-18" y="-110" width="36" height="22" rx="6" fill="#00000022"/>'
    if bras:   # bras tendu vers un point relatif
        bx, by = bras
        t += f'<line x1="18" y1="-128" x2="{bx}" y2="{by}" stroke="{couleur}" stroke-width="13" stroke-linecap="round"/>'
        t += f'<circle cx="{bx}" cy="{by}" r="7" fill="#f2c9a0"/>'
    else:
        t += f'<line x1="22" y1="-126" x2="30" y2="-80" stroke="{couleur}" stroke-width="13" stroke-linecap="round"/>'
    t += f'<line x1="-22" y1="-126" x2="-30" y2="-80" stroke="{couleur}" stroke-width="13" stroke-linecap="round"/>'
    # tête
    t += f'<circle cx="0" cy="-182" r="40" fill="{BLEU}"/>'
    t += '<ellipse cx="0" cy="-226" rx="14" ry="5" fill="none" stroke="#fff" stroke-width="2.5" transform="rotate(25 0 -226)"/>'
    t += '<ellipse cx="0" cy="-226" rx="14" ry="5" fill="none" stroke="#fff" stroke-width="2.5" transform="rotate(-25 0 -226)"/>'
    t += '<circle cx="0" cy="-226" r="3" fill="#fff"/>'
    dx, dy = regard
    for ox in (-14, 14):
        ry = 13 if humeur == "surpris" else 11
        t += f'<ellipse cx="{ox}" cy="-186" rx="10" ry="{ry}" fill="#fff"/>'
        t += f'<circle cx="{ox + 3 * dx}" cy="{-186 + 3 * dy}" r="5" fill="#111"/>'
    if humeur == "content":
        t += '<path d="M-12 -164 Q 0 -152 12 -164" stroke="#111" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
    elif humeur == "surpris":
        t += '<ellipse cx="0" cy="-160" rx="6" ry="8" fill="#111"/>'
    else:
        t += '<line x1="-8" y1="-162" x2="8" y2="-162" stroke="#111" stroke-width="3.5" stroke-linecap="round"/>'
    return t + "</g>"


def point_interro(x, y, taille=46):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Montserrat" font-weight="900" '
            f'font-size="{taille}" fill="{ORANGE}">?</text>')
