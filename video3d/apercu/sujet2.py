"""Aperçu du sujet 2 : des moustiques porteurs de Wolbachia contre la dengue (étude au Brésil)."""
import math
import random
from dessin import *

VERT = "#3ddc84"
ROUGE = "#ff4d4d"


def moustique(cx, cy, e=1.0, rot=0, ventre="#3a3f55", ailes=True):
    s = f'<g transform="translate({cx},{cy}) rotate({rot}) scale({e})">'
    for k, (a, b) in enumerate(((-18, 34), (-4, 40), (10, 34))):        # pattes longues et fines
        for sgn in (-1, 1):
            s += (f'<path d="M{a} 2 Q {a + sgn * 6 - 10} {b * 0.6 * sgn + 4} {a + sgn * 4 - 26} {b * sgn}" '
                  f'stroke="#1b1e2e" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    if ailes:
        s += '<ellipse cx="-6" cy="-18" rx="24" ry="9" fill="#cfe6ff" opacity="0.55" transform="rotate(-20 -6 -18)"/>'
        s += '<ellipse cx="2" cy="-20" rx="22" ry="8" fill="#cfe6ff" opacity="0.45" transform="rotate(-35 2 -20)"/>'
    s += f'<ellipse cx="-30" cy="0" rx="26" ry="8" fill="{ventre}"/>'             # abdomen rayé
    s += ''.join(f'<line x1="{x}" y1="-7" x2="{x}" y2="7" stroke="#fff" stroke-width="2" opacity="0.6"/>' for x in (-44, -34, -24))
    s += '<ellipse cx="0" cy="-2" rx="12" ry="9" fill="#2b2f42"/>'               # thorax
    s += '<circle cx="15" cy="-4" r="7" fill="#2b2f42"/><circle cx="17" cy="-6" r="2.5" fill="#fff"/>'
    s += '<line x1="21" y1="-2" x2="44" y2="6" stroke="#1b1e2e" stroke-width="2"/>'  # trompe
    return s + "</g>"


def virus(cx, cy, r=9, c=ROUGE):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>'
    for i in range(8):
        a = i * math.pi / 4
        s += f'<circle cx="{cx + 1.35 * r * math.cos(a):.1f}" cy="{cy + 1.35 * r * math.sin(a):.1f}" r="{r * 0.22:.1f}" fill="{c}"/>'
    return s


def bacterie(cx, cy, l=26, rot=0):
    return (f'<rect x="{cx - l / 2}" y="{cy - 6}" width="{l}" height="12" rx="6" fill="{VERT}" '
            f'transform="rotate({rot} {cx} {cy})" stroke="#1d8a4e" stroke-width="1.5"/>')


def nuee(n, x0, y0, x1, y1, graine=1, e=0.45):
    r = random.Random(graine)
    return "".join(moustique(r.uniform(x0, x1), r.uniform(y0, y1), e * r.uniform(0.7, 1.1), r.uniform(-30, 30)) for _ in range(n))


def images():
    out = []
    # 1. accroche
    out.append(doc(etoiles(40, 11, 400), colline(800), ville(790, 4), nuee(26, 60, 240, 500, 560, 2),
                   nova(120, 830, 0.85, regard=(1, -1), humeur="surpris"),
                   titre(["THEY RELEASED", "MILLIONS OF", "MOSQUITOES"]),
                   sous_titre("on *purpose*", 880)))
    # 2. le cycle de la dengue
    cyc = (moustique(270, 300, 1.6, 0) + virus(210, 300, 7) + virus(230, 290, 6) +
           fleche(170, 360, 120, 470, "#fff", 4) + fleche(380, 470, 340, 360, "#fff", 4))
    out.append(doc(etoiles(30, 12, 300), cyc,
                   nova(110, 690, 0.65, humeur="normal", couleur="#8a8fa8"), etiquette(110, 720, "sick", ROUGE, 18),
                   nova(420, 690, 0.65, humeur="surpris"), etiquette(420, 720, "next person", "#fff", 18),
                   etiquette(270, 240, "virus multiplies inside", ROUGE, 18),
                   sous_titre("this mosquito|spreads *dengue*", 800)))
    # 3. zoom : la bactérie
    loupe = (f'<circle cx="300" cy="420" r="170" fill="#2a1e44" stroke="#fff" stroke-width="6"/>'
             f'<line x1="180" y1="540" x2="110" y2="610" stroke="#fff" stroke-width="12" stroke-linecap="round"/>')
    bac = "".join(bacterie(300 + random.Random(i).uniform(-110, 110), 420 + random.Random(i + 40).uniform(-110, 110), 30,
                           random.Random(i + 80).uniform(0, 180)) for i in range(14))
    out.append(doc(etoiles(30, 13, 300), moustique(110, 640, 1.3, -10), loupe, bac,
                   etiquette(300, 230, "WOLBACHIA", VERT, 24), etiquette(300, 615, "harmless to humans", "#ccd", 16),
                   sous_titre("they gave it|a *natural bacteria*", 760), fond="dedans"))
    # 4. le virus bloqué
    blk = ""
    for i in range(6):
        x = 150 + (i % 3) * 120
        y = 360 + (i // 3) * 150
        blk += virus(x, y, 18, "#ff4d4d88")
        blk += f'<path d="M{x - 26} {y - 26} L {x + 26} {y + 26} M {x + 26} {y - 26} L {x - 26} {y + 26}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
    blk += "".join(bacterie(130 + i * 45, 640 + (i % 2) * 20, 30, 20 * i) for i in range(7))
    out.append(doc(blk, etiquette(270, 260, "VIRUS BLOCKED", ORANGE, 28),
                   sous_titre("the virus *can't multiply*", 780), fond="dedans"))
    # 5. transmis aux petits
    oeufs = "".join(f'<ellipse cx="{190 + i * 32}" cy="560" rx="10" ry="16" fill="#e9e3d0" stroke="{VERT}" stroke-width="3"/>' for i in range(6))
    petits = "".join(moustique(150 + i * 120, 330, 0.8, 0, ventre="#1d8a4e") for i in range(3))
    out.append(doc(etoiles(30, 14, 250), moustique(270, 700, 1.4, 0, ventre="#1d8a4e"), oeufs,
                   fleche(270, 520, 270, 400, "#fff", 4), petits,
                   etiquette(270, 260, "every baby carries it", VERT, 20),
                   sous_titre("passed on|to their *babies*", 800)))
    # 6. la carte des quartiers
    carte = ""
    r = random.Random(7)
    for i in range(6):
        for j in range(8):
            x, y = 80 + i * 66, 240 + j * 62
            v = (i + j) % 2 == 0
            carte += f'<rect x="{x}" y="{y}" width="58" height="54" rx="6" fill="{VERT if v else "#4a4f6a"}" opacity="{0.9 if v else 0.7}"/>'
    out.append(doc(carte, etiquette(120, 225, "mosquitoes released", VERT, 16, "start"),
                   etiquette(120, 760, "grey = no release", "#aab", 15, "start"),
                   sous_titre("the study: *half* the|neighborhoods got them", 830)))
    # 7. résultat
    barres = (f'<rect x="130" y="{640 - 14 * 24}" width="110" height="{14 * 24}" rx="8" fill="#4a4f6a"/>'
              f'<rect x="300" y="{640 - 4 * 24}" width="110" height="{4 * 24}" rx="8" fill="{VERT}"/>'
              f'<line x1="100" y1="640" x2="440" y2="640" stroke="#fff" stroke-width="3"/>')
    out.append(doc(barres, etiquette(185, 280, "14 %", "#fff", 34), etiquette(355, 525, "4 %", VERT, 34),
                   etiquette(185, 675, "no release", "#ccd", 16), etiquette(355, 675, "with mosquitoes", "#ccd", 16),
                   compteur(270, 140, "CHILDREN TESTED", "5,700"),
                   etiquette(270, 220, "positive blood tests", "#aab", 16),
                   sous_titre("*68 % fewer*|dengue infections", 780), fond="espace"))
    # 8. fin
    out.append(doc(etoiles(40, 15, 400), colline(800), ville(790, 4), moustique(330, 520, 1.6, -15, ventre="#1d8a4e"),
                   nova(170, 830, 0.95, regard=(1, -1), humeur="content", bras=(70, -230)),
                   sous_titre("fighting mosquitoes|*with mosquitoes*", 880)))
    return out
