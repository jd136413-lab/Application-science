"""Catalogue de styles : une vignette par style, chacun sur un sujet qui lui convient."""
import math
import random
from dessin import *
import sujet1
import sujet2

CREME = "#fbf7ef"


def flat_colore():
    """Style « flat » coloré (aplats, dégradés doux, microbes à yeux) : biologie, corps, cellules."""
    fond = ('<linearGradient id="f1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff9a76"/>'
            '<stop offset="1" stop-color="#c8507a"/></linearGradient>')
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>{fond}'
         '<filter id="ombre"><feDropShadow dx="0" dy="4" stdDeviation="3" flood-color="#000" flood-opacity="0.35"/></filter></defs>'
         f'<rect width="{W}" height="{H}" fill="url(#f1)"/>')
    # paroi de cellule en couches
    for r, c in ((300, "#ffd3b5"), (285, "#ffb38f"), (265, "#ff8f73")):
        s += f'<circle cx="270" cy="450" r="{r}" fill="{c}"/>'
    rng = random.Random(4)

    def bestiole(x, y, corps, taille, angle=0, gentil=True):
        b = f'<g transform="translate({x},{y}) rotate({angle})">'
        b += f'<ellipse cx="0" cy="6" rx="{taille * 1.05}" ry="{taille * 0.9}" fill="#00000026"/>'
        b += f'<ellipse cx="0" cy="0" rx="{taille * 1.05}" ry="{taille * 0.9}" fill="{corps}"/>'
        b += f'<ellipse cx="{-taille * 0.3}" cy="{-taille * 0.35}" rx="{taille * 0.45}" ry="{taille * 0.25}" fill="#ffffff55"/>'
        for ox in (-0.32, 0.32):
            b += f'<circle cx="{ox * taille}" cy="{-taille * 0.05}" r="{taille * 0.22}" fill="#fff"/>'
            b += f'<circle cx="{ox * taille + 2}" cy="{-taille * 0.02}" r="{taille * 0.11}" fill="#222"/>'
        b += (f'<path d="M{-taille * 0.25} {taille * 0.35} Q 0 {taille * (0.55 if gentil else 0.2)} {taille * 0.25} {taille * 0.35}" '
              f'stroke="#222" stroke-width="3" fill="none" stroke-linecap="round"/>')
        return b + "</g>"

    for i in range(5):     # virus rouges, mécontents, bloqués
        a = i * 1.25 + 0.4
        x, y = 270 + 150 * math.cos(a), 450 + 150 * math.sin(a)
        for k in range(8):
            t = k * math.pi / 4
            s += f'<circle cx="{x + 30 * math.cos(t):.0f}" cy="{y + 30 * math.sin(t):.0f}" r="6" fill="#e63946"/>'
        s += bestiole(x, y, "#e63946", 24, 0, gentil=False)
        s += f'<path d="M{x - 30} {y - 30} L {x + 30} {y + 30}" stroke="#fff" stroke-width="7" stroke-linecap="round"/>'
    for i in range(6):     # bactéries vertes, contentes
        s += bestiole(270 + rng.uniform(-90, 90), 450 + rng.uniform(-80, 80), "#52c47a", 20, rng.uniform(-30, 30))
    s += sous_titre("the virus *can't multiply*", 830)
    return s + "</svg>"


def tableau_blanc():
    """Style « tableau blanc » (traits de feutre qui tremblent un peu) : mécanismes pas à pas, maths, logique."""
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs>'
         '<filter id="main"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3"/>'
         '<feDisplacementMap in="SourceGraphic" scale="4"/></filter></defs>'
         f'<rect width="{W}" height="{H}" fill="{CREME}"/><g filter="url(#main)" stroke="#1d1d1d" stroke-width="4" '
         'fill="none" stroke-linecap="round" stroke-linejoin="round">')
    # 1. moustique stylisé
    s += '<ellipse cx="140" cy="230" rx="55" ry="18"/><circle cx="205" cy="225" r="16"/><line x1="220" y1="230" x2="255" y2="245"/>'
    s += ''.join(f'<path d="M{110 + i * 25} 245 q -10 40 -30 60"/>' for i in range(3))
    s += '<ellipse cx="150" cy="200" rx="35" ry="12" transform="rotate(-20 150 200)"/>'
    # flèche 1 → 2
    s += '<path d="M270 260 q 60 40 40 120"/><path d="M300 365 l 10 18 l 14 -14"/>'
    # 2. bactérie dans un cercle
    s += '<circle cx="320" cy="480" r="85"/>'
    s += ''.join(f'<rect x="{280 + (i % 3) * 30}" y="{450 + (i // 3) * 30}" width="24" height="10" rx="5" stroke="#1f9d55"/>' for i in range(6))
    # flèche 2 → 3
    s += '<path d="M240 520 q -60 30 -40 110"/><path d="M190 615 l 10 18 l 14 -14"/>'
    # 3. virus barré
    s += '<circle cx="200" cy="720" r="40" stroke="#d62828"/>'
    s += ''.join(f'<line x1="{200 + 40 * math.cos(k * math.pi / 4):.0f}" y1="{720 + 40 * math.sin(k * math.pi / 4):.0f}" '
                 f'x2="{200 + 55 * math.cos(k * math.pi / 4):.0f}" y2="{720 + 55 * math.sin(k * math.pi / 4):.0f}" stroke="#d62828"/>' for k in range(8))
    s += '<path d="M150 670 L 250 770 M 250 670 L 150 770" stroke-width="6"/></g>'
    for x, y, t in ((70, 160, "1"), (420, 420, "2"), (90, 700, "3")):
        s += (f'<circle cx="{x}" cy="{y}" r="22" fill="#ffd166"/><text x="{x}" y="{y + 9}" text-anchor="middle" '
              f'font-family="Montserrat" font-weight="800" font-size="26" fill="#1d1d1d">{t}</text>')
    s += (f'<text x="{W / 2}" y="880" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="27" '
          f'fill="#1d1d1d" xml:space="preserve">the virus <tspan fill="#d62828">can\'t multiply</tspan></text>')
    return s + "</svg>"


def echelle():
    """Style « comparaison d'échelle » (objets connus alignés, règle, compteur) : tailles, distances, quantités."""
    k = 4.6                       # pixels par mètre
    sol = 640
    corps = etoiles(50, 21, 450)
    corps += f'<rect x="0" y="{sol}" width="{W}" height="{H - sol}" fill="#151834"/>'
    x = 30
    # humain 1,8 m
    corps += nova(x + 6, sol, 1.8 * k / 230 * 1.0)
    corps += etiquette(x + 6, sol - 30, "you", "#fff", 14)
    x += 30
    # bus 12 m
    corps += (f'<rect x="{x}" y="{sol - 3.2 * k}" width="{12 * k}" height="{3.2 * k}" rx="3" fill="#ffb020"/>'
              f'<circle cx="{x + 10}" cy="{sol}" r="4" fill="#222"/><circle cx="{x + 12 * k - 10}" cy="{sol}" r="4" fill="#222"/>')
    corps += etiquette(x + 6 * k, sol + 28, "bus 12 m", "#ccd", 14)
    x += 12 * k + 20
    # baleine bleue 30 m
    corps += f'<path d="M{x} {sol - 12} q {15 * k} {-40} {30 * k} {-8} l 10 -14 l 2 22 q {-15 * k} 30 {-30 * k} 0 Z" fill="#5b8bd6"/>'
    corps += etiquette(x + 15 * k + 20, sol + 50, "blue whale 30 m", "#ccd", 14)
    # rocher Kamoʻoalewa ~ 40-100 m, dessiné à 70 m, posé au-dessus
    corps += sujet1.caillou(270, 360, 70 * k / 2.9, 3)
    corps += (f'<line x1="{270 - 50 * k / 1.0 / 2 * 0.0 - 70 * k / 2}" y1="250" x2="{270 + 70 * k / 2}" y2="250" stroke="{ORANGE}" stroke-width="4"/>')
    corps += etiquette(270, 235, "the asteroid · 40 – 100 m", ORANGE, 18)
    corps += compteur(270, 120, "SCALE", "1 px = 0.2 m")
    corps += cercle_rep(36, sol - 10, 22)
    corps += sous_titre("bigger than|a *blue whale*", 760)
    return doc(corps, fond="espace")


def images():
    vignettes = []
    s1 = sujet1.images()
    s2 = sujet2.images()
    return [s1[0], flat_colore(), echelle(), s2[6], tableau_blanc()]
