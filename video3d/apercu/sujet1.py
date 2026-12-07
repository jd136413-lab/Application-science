"""Aperçu du sujet 1 : la « seconde lune » de la Terre (Kamoʻoalewa) et la sonde Tianwen-2."""
import math
import random
from dessin import *


def terre(cx, cy, r):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.08}" fill="#4aa3ff" opacity="0.25" filter="url(#lueur)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#2f6fd6"/>'
            f'<path d="M{cx - r * 0.6} {cy - r * 0.3} q {r * 0.3} {-r * 0.4} {r * 0.6} {-r * 0.1} q {r * 0.2} {r * 0.3} '
            f'{-r * 0.1} {r * 0.5} q {-r * 0.4} {r * 0.1} {-r * 0.5} {-r * 0.4} Z" fill="#3fb26b"/>'
            f'<path d="M{cx + r * 0.2} {cy + r * 0.2} q {r * 0.4} {-r * 0.1} {r * 0.5} {r * 0.3} q {-r * 0.2} {r * 0.4} '
            f'{-r * 0.5} {r * 0.2} Z" fill="#3fb26b"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#9fd0ff" stroke-width="3" opacity="0.6"/>')


def lune(cx, cy, r):
    s = (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.15}" fill="#fff3c4" opacity="0.35" filter="url(#lueur)"/>'
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#efe4bf"/>')
    for (dx, dy, k) in ((-0.3, -0.2, 0.22), (0.25, 0.1, 0.16), (-0.05, 0.35, 0.12), (0.35, -0.35, 0.1)):
        s += f'<circle cx="{cx + dx * r}" cy="{cy + dy * r}" r="{k * r}" fill="#d8cba0"/>'
    return s


def caillou(cx, cy, r, graine=5, rot=0):
    rr = random.Random(graine)
    pts = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        k = rr.uniform(0.75, 1.05) * (1.45 if abs(math.cos(a)) > 0.6 else 1.0)
        pts.append((cx + r * k * math.cos(a + rot), cy + r * 0.62 * k * math.sin(a + rot)))
    s = f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="#8a7a6a" stroke="#5f5246" stroke-width="2"/>'
    for _ in range(5):
        s += f'<circle cx="{cx + rr.uniform(-0.8, 0.8) * r:.1f}" cy="{cy + rr.uniform(-0.3, 0.3) * r:.1f}" r="{rr.uniform(0.07, 0.15) * r:.1f}" fill="#6e6155"/>'
    return s


def sonde(cx, cy, e=1.0, bras=False):
    s = f'<g transform="translate({cx},{cy}) scale({e})">'
    s += '<rect x="-90" y="-14" width="62" height="28" fill="#2b4a9c" stroke="#9fb6ff" stroke-width="2"/>'
    s += '<rect x="28" y="-14" width="62" height="28" fill="#2b4a9c" stroke="#9fb6ff" stroke-width="2"/>'
    s += ''.join(f'<line x1="{x}" y1="-14" x2="{x}" y2="14" stroke="#9fb6ff" stroke-width="1"/>' for x in (-70, -50, 48, 68))
    s += '<rect x="-26" y="-26" width="52" height="52" rx="4" fill="#d9a441" stroke="#8c6420" stroke-width="2"/>'
    s += '<path d="M-14 -26 Q 0 -54 14 -26 Z" fill="#ddd"/>'
    if bras:
        s += '<line x1="0" y1="26" x2="0" y2="70" stroke="#ccc" stroke-width="6"/><circle cx="0" cy="74" r="7" fill="#ccc"/>'
    return s + "</g>"


def stade(cx, cy, l=300):
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{l / 2}" ry="{l / 5}" fill="#c9cfd8" stroke="#8a92a0" stroke-width="3"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{l / 2.6}" ry="{l / 7.5}" fill="#3e9a4a"/>'
            f'<line x1="{cx}" y1="{cy - l / 7.5}" x2="{cx}" y2="{cy + l / 7.5}" stroke="#fff" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{l / 22}" fill="none" stroke="#fff" stroke-width="2"/>')


def images():
    out = []
    # 1. accroche
    out.append(doc(etoiles(80, 1), terre(270, 980, 330), lune(420, 300, 46),
                   nova(330, 690, 0.8, regard=(-1, -1), humeur="surpris", bras=(-60, -250)),
                   caillou(150, 470, 24, 3), cercle_rep(150, 470, 40), etiquette(150, 530, "???", ORANGE, 18),
                   titre(["EARTH HAS A", "SECOND MOON?"]),
                   sous_titre("earth has a *second moon*", 720), fond="espace"))
    # 2. échelle
    out.append(doc(etoiles(60, 2), stade(270, 560, 330), caillou(270, 420, 90, 3),
                   f'<line x1="150" y1="320" x2="390" y2="320" stroke="{ORANGE}" stroke-width="5"/>'
                   f'<line x1="150" y1="305" x2="150" y2="335" stroke="{ORANGE}" stroke-width="5"/>'
                   f'<line x1="390" y1="305" x2="390" y2="335" stroke="{ORANGE}" stroke-width="5"/>',
                   etiquette(270, 300, "40 – 100 m", ORANGE, 24), etiquette(270, 640, "stadium", "#ccd", 16),
                   etiquette(270, 270, "KAMOʻOALEWA", "#fff", 18),
                   sous_titre("about the size|of a *stadium*", 740), fond="espace"))
    # 3. orbite
    orb = (f'<circle cx="270" cy="440" r="190" fill="none" stroke="#ffffff55" stroke-width="2" stroke-dasharray="6 6"/>'
           f'<circle cx="270" cy="440" r="34" fill="#ffcf4a" filter="url(#lueur)"/><circle cx="270" cy="440" r="30" fill="#ffcf4a"/>')
    loop = '<ellipse cx="420" cy="320" rx="36" ry="20" fill="none" stroke="' + ORANGE + '" stroke-width="3" stroke-dasharray="5 4" transform="rotate(-38 420 320)"/>'
    out.append(doc(etoiles(50, 3), orb, terre(405, 318, 14), caillou(437, 300, 5, 4), loop,
                   etiquette(270, 500, "Sun", "#ffcf4a", 18), etiquette(395, 362, "Earth", "#9fd0ff", 16),
                   etiquette(470, 285, "rock", ORANGE, 16),
                   '<path d="M 110 560 A 190 190 0 0 1 95 420" stroke="#ffffff99" stroke-width="3" fill="none"/>',
                   fleche(98, 440, 95, 410, "#ffffff99", 3),
                   sous_titre("it circles the sun|*right beside us*", 740), fond="espace"))
    # 4. éclat de Lune
    out.append(doc(etoiles(70, 4), lune(200, 430, 130),
                   f'<circle cx="300" cy="360" r="26" fill="#fff" opacity="0.9" filter="url(#lueur)"/>',
                   caillou(420, 260, 18, 6), fleche(330, 330, 395, 280, ORANGE, 4), point_interro(450, 220),
                   etiquette(200, 600, "Moon", "#efe4bf", 18),
                   sous_titre("maybe a *chunk*|of our moon", 740), fond="espace"))
    # 5. lancement
    fusee = ('<g transform="translate(270,560)"><rect x="-16" y="-170" width="32" height="170" rx="6" fill="#eee"/>'
             '<path d="M-16 -170 Q 0 -215 16 -170 Z" fill="#d33"/><rect x="-30" y="-30" width="14" height="30" fill="#bbb"/>'
             '<rect x="16" y="-30" width="14" height="30" fill="#bbb"/>'
             f'<path d="M-14 0 Q 0 90 14 0 Z" fill="{ORANGE}"/><path d="M-8 0 Q 0 50 8 0 Z" fill="#fff6c0"/></g>')
    out.append(doc(etoiles(60, 5, 500), colline(800, "#16183a"), fusee, compteur(270, 130, "DISTANCE", "1 billion km"),
                   etiquette(330, 450, "TIANWEN-2", "#fff", 16, "start"),
                   sous_titre("so china sent|*a probe*", 860), fond="nuit"))
    # 6. plus petit objet visité
    out.append(doc(etoiles(60, 6), caillou(270, 560, 80, 3, 0.2), sonde(270, 300, 1.2),
                   fleche(270, 360, 270, 450, "#ffffff99", 3),
                   etiquette(270, 680, "smallest object ever visited", ORANGE, 19),
                   sous_titre("the *smallest* thing|a probe ever visited", 760), fond="espace"))
    # 7. prélèvement
    pouss = "".join(f'<circle cx="{270 + random.Random(i).uniform(-60, 60):.0f}" cy="{560 + random.Random(i + 9).uniform(-30, 10):.0f}" '
                    f'r="{random.Random(i + 3).uniform(4, 10):.0f}" fill="#b3a38f" opacity="0.8"/>' for i in range(16))
    out.append(doc(etoiles(60, 7), caillou(270, 640, 150, 3, 0.1), sonde(270, 450, 1.2, bras=True), pouss,
                   etiquette(360, 545, "SAMPLE", ORANGE, 20, "start"), cercle_rep(270, 548, 30),
                   sous_titre("and it just|*grabbed a sample*", 830), fond="espace"))
    # 8. retour
    capsule = ('<g transform="translate(330,330) rotate(35)"><path d="M-22 -10 L 22 -10 L 14 26 L -14 26 Z" fill="#ddd"/>'
               f'<path d="M-30 -10 Q 0 -60 30 -10 Z" fill="{ORANGE}" opacity="0.9"/></g>')
    out.append(doc(etoiles(60, 8, 600), terre(270, 1060, 380), capsule, compteur(270, 130, "SAMPLE RETURN", "2027"),
                   nova(150, 740, 0.9, regard=(1, -1), humeur="surpris"), point_interro(170, 470),
                   sous_titre("is it really|*a piece of the moon?*", 840), fond="espace"))
    return out
