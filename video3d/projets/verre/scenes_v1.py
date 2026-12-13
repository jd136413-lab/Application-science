# Plans de la vidéo « Ton verre d'eau contre tous les océans » (13/12/2026), grille qualité v2.
# Exécuté par projets/verre-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : la première image est déjà en mouvement (on verse un verre d'eau), puis une échelle qui grandit
# (verre → baignoire → piscine → océans), une balance qui penche du côté du verre, et l'expérience de Kelvin :
# on verse le verre « teinté » dans la mer, les courants le mélangent, et chaque verre du monde en contient.
# Fin : retour au verre du début (boucle).
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

EAU = "#57B8FF"
EAU_F = "#2C7FD6"
MARQUE = "#FF9F1C"   # les molécules « de ton verre », teintées en orange pour les suivre

T = {
    "en": {"verre": "1 glass", "baignoire": "bathtub", "piscine": "Olympic pool", "oceans": "all the oceans",
           "v1": "1", "v2": "600 glasses", "v3": "10 million", "v4": "5 sextillion glasses",
           "mol": "8 septillion", "mol_u": "molecules", "x1600": "× 1,600", "kelvin": "≈ 1,500", "tiens": "from your glass",
           "partout": "in every ocean", "molecules_verre": "molecules", "verres_ocean": "glasses",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"verre": "1 verre", "baignoire": "baignoire", "piscine": "piscine olympique", "oceans": "tous les océans",
           "v1": "1", "v2": "600 verres", "v3": "10 millions", "v4": "5 000 milliards de milliards",
           "mol": "8 millions de milliards de milliards", "mol_u": "de molécules", "x1600": "× 1 600", "kelvin": "≈ 1 500",
           "tiens": "molécules du tien", "partout": "dans tous les océans", "molecules_verre": "molécules", "verres_ocean": "verres",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


# ----------------------------------------------------------------------------- dessins
def verre(x, y, h, niveau=0.75, teinte=EAU, vague=0.0, marques=0, graine=1):
    """Verre droit (pied au point x, y), hauteur h. niveau 0 → 1. marques = nombre de points orange dedans."""
    l_bas, l_haut = h * 0.5, h * 0.62
    yn = y - h * 0.08 - (h * 0.86) * niveau
    c = (f'<path d="M{x - l_haut / 2:.1f} {y - h:.1f} L {x - l_bas / 2:.1f} {y:.1f} L {x + l_bas / 2:.1f} {y:.1f} L {x + l_haut / 2:.1f} {y - h:.1f}" '
         f'fill="#ffffff" fill-opacity="0.10" stroke="#e8f4ff" stroke-width="{max(2, h * 0.025):.1f}" stroke-linejoin="round"/>')
    if niveau > 0:
        f = (yn - (y - h)) / h
        lg = l_haut - (l_haut - l_bas) * f
        pts = [f"{x - lg / 2 + lg * i / 12:.1f},{yn + math.sin(i * 0.9 + vague) * h * 0.012:.1f}" for i in range(13)]
        c += (f'<path d="M{" L ".join(pts)} L {x + l_bas / 2 - 3:.1f},{y - 3:.1f} L {x - l_bas / 2 + 3:.1f},{y - 3:.1f} Z" '
              f'fill="{teinte}" opacity="0.85"/>')
        r = random.Random(graine)
        for i in range(marques):
            mx, my = x + r.uniform(-l_bas * 0.38, l_bas * 0.38), r.uniform(yn + 6, y - 8)
            c += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{max(1.5, h * 0.018):.1f}" fill="{MARQUE}"/>'
    c += f'<rect x="{x - l_haut * 0.36:.1f}" y="{y - h * 0.92:.1f}" width="{h * 0.05:.1f}" height="{h * 0.6:.1f}" rx="3" fill="#fff" opacity="0.35"/>'
    return c


def filet(x, y0, y1, avance, ep=12):
    """Filet d'eau qui tombe."""
    if avance <= 0:
        return ""
    ya = y0 + (y1 - y0) * min(1, avance)
    return f'<rect x="{x - ep / 2:.1f}" y="{y0}" width="{ep}" height="{ya - y0:.1f}" rx="{ep / 2}" fill="{EAU}" opacity="0.9"/>'


def baignoire(x, y, e=1.0):
    return groupe('<rect x="-70" y="-46" width="140" height="46" rx="20" fill="#f4f6fb"/>'
                  '<rect x="-60" y="-40" width="120" height="16" rx="8" fill="#57B8FF"/>'
                  '<rect x="-60" y="0" width="10" height="14" fill="#c9cfdd"/><rect x="50" y="0" width="10" height="14" fill="#c9cfdd"/>'
                  '<path d="M52 -46 L 52 -78 Q 52 -88 40 -88 L 26 -88" stroke="#c9cfdd" stroke-width="7" fill="none"/>', x, y, e)


def piscine(x, y, e=1.0):
    lignes = "".join(f'<line x1="-80" y1="{-30 + k * 15}" x2="80" y2="{-30 + k * 15}" stroke="#ffffff" stroke-width="2" stroke-dasharray="5 5"/>' for k in range(4))
    return groupe('<rect x="-90" y="-40" width="180" height="70" rx="6" fill="#d9e2f0"/>'
                  '<rect x="-82" y="-34" width="164" height="58" rx="4" fill="#3aa7f0"/>' + lignes, x, y, e)


def vagues(y, s, coul=EAU_F, amp=10, long=90, vitesse=40, haut=H):
    pts = " ".join(f"{x},{y + amp * math.sin((x + s * vitesse) / long * 2 * math.pi):.1f}" for x in range(-10, W + 20, 15))
    return f'<polygon points="{pts} {W + 20},{haut} -10,{haut}" fill="{coul}"/>'


def molecule(x, y, r, rot=0.0, coul="#ff5a5a"):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})">'
            f'<circle cx="{-r * 0.9:.1f}" cy="{r * 0.55:.1f}" r="{r * 0.55:.1f}" fill="#fff"/>'
            f'<circle cx="{r * 0.9:.1f}" cy="{r * 0.55:.1f}" r="{r * 0.55:.1f}" fill="#fff"/>'
            f'<circle cx="0" cy="0" r="{r:.1f}" fill="{coul}"/></g>')


def balance(x, y, penche, gauche, droite):
    """Balance : penche > 0 = côté gauche plus lourd."""
    a = math.radians(-12 * penche)
    dx, dy = math.cos(a) * 130, math.sin(a) * 130
    c = (f'<rect x="{x - 6}" y="{y}" width="12" height="150" fill="#c9cfdd"/><rect x="{x - 50}" y="{y + 150}" width="100" height="14" rx="7" fill="#c9cfdd"/>'
         f'<line x1="{x - dx:.1f}" y1="{y - dy:.1f}" x2="{x + dx:.1f}" y2="{y + dy:.1f}" stroke="#e8ecf6" stroke-width="8" stroke-linecap="round"/>'
         f'<circle cx="{x}" cy="{y}" r="9" fill="{ORANGE}"/>')
    for sx, cont in ((-1, gauche), (1, droite)):
        px, py = x + sx * dx, y + sx * dy
        c += (f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px - 40:.1f}" y2="{py + 60:.1f}" stroke="#e8ecf6" stroke-width="2"/>'
              f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + 40:.1f}" y2="{py + 60:.1f}" stroke="#e8ecf6" stroke-width="2"/>'
              f'<path d="M{px - 52:.1f} {py + 60:.1f} Q {px:.1f} {py + 86:.1f} {px + 52:.1f} {py + 60:.1f} Z" fill="#e8ecf6"/>')
        c += groupe(cont, px, py + 52, 1.0)
    return c


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """« Il y a plus de molécules dans ton verre d'eau que de verres d'eau dans tous les océans. »"""
    cut = D * 0.5
    if s < cut:
        # on verse : le filet d'eau est déjà là à la première image
        niv = 0.15 + 0.65 * sortie(prog(s, 0, cut))
        c = filet(270, 250, 560 - 300 * 0.08 - 260 * niv, 1.0)
        c += verre(270, 560, 300, niv, vague=s * 8)
        c += "".join(f'<circle cx="{270 + 40 * math.cos(k * 1.3 + s * 4):.1f}" cy="{560 - 300 * 0.08 - 258 * niv - 8 - 14 * abs(math.sin(s * 9 + k)):.1f}" r="4" fill="{EAU}"/>' for k in range(6))
        c = camera(c, zoom_coup(s, 0.02, 0.07) * mix(1.12, 1.0, sortie(prog(s, 0, 0.6))), 270, 420)
        return ouvrir("#0e1a3a", "#1d2f5c", 40, 1, s) + c + fin()
    u = s - cut
    # le verre (gauche) > les océans (droite)
    c = vagues(470, s, EAU_F, 14, 120, 60) + vagues(490, s * 1.3, "#1f65b5", 10, 80, -40)
    c = f'<g opacity="{fondu(u, 0.1, 0.3):.2f}">{c}</g>'
    c += verre(130, 560, 210, 0.8, vague=s * 6)
    c += groupe(gros(0, 0, "&gt;", 90, ORANGE), 250, 430, pop(u, 0.2, 0.35) * zoom_coup(u, 0.5, 0.15))
    c += eclat(s, cut + 0.2, 250, 400, 90, ORANGE)
    return ouvrir("#0e1a3a", "#1d2f5c", 40, 1, s) + camera(c, zoom_coup(u, 0, 0.06), 270, 450) + fin()


def p2(s, D):
    """« Les océans : environ 5 000 milliards de milliards de verres. » — l'échelle qui grandit."""
    etapes = [(verre, T["v1"], 0.0), (baignoire, T["v2"], 0.2), (piscine, T["v3"], 0.4)]
    c = ""
    k_oc = prog(s, D * 0.6, D * 0.8)
    xs = [(90, 430), (265, 430), (440, 430)]
    for i, (fn, lab, f) in enumerate(etapes):
        k = pop(s, D * f, 0.3)
        if k <= 0:
            continue
        x, y = xs[i]
        obj = verre(0, 0, 110, 0.75) if fn is verre else fn(0, 0, 0.92)
        c += groupe(obj, x, y, k * (1 - 0.5 * k_oc), opacite=1 - k_oc)
        c += etiq(x, y + 48, lab, s, D * f + 0.1, JAUNE, 19) if k_oc < 0.5 else ""
        if i > 0 and k_oc < 0.5:
            c += f'<path d="M{xs[i - 1][0] + 50} {y - 20} L {x - 60} {y - 20}" stroke="#ffffff66" stroke-width="3" stroke-dasharray="6 6"/>'
    if k_oc > 0:
        c += f'<g opacity="{k_oc:.2f}">' + vagues(380 + 80 * (1 - k_oc), s, EAU_F, 16, 130, 50) + vagues(400 + 80 * (1 - k_oc), s * 1.3, "#1f65b5", 10, 90, -40) + "</g>"
        c += groupe(gros(0, 0, T["v4"], 30 if LANGUE == "fr" else 36, "#fff"), 270, 330, pop(s, D * 0.72, 0.4))
        c += etiq(270, 370, T["verres_ocean"], s, D * 0.78, CYAN, 22)
        c += eclat(s, D * 0.72, 270, 320, 140)
    return ouvrir("#0e1a3a", "#1d2f5c", 30, 2, s) + c + fin()


def p3(s, D):
    """« Ton verre : 8 millions de milliards de milliards de molécules. 1 600 fois plus. »"""
    cut = D * 0.5
    if s < cut:
        # zoom dans le verre : les molécules grouillent et se multiplient
        z = mix(1.0, 2.6, doux(prog(s, 0, cut * 0.5)))
        c = camera(verre(270, 560, 300, 0.8, vague=s * 6), z, 270, 420)
        k = prog(s, cut * 0.3, cut)
        r = random.Random(4)
        n = int(70 * k)
        mols = []
        for i in range(70):
            x, y, zz = r.uniform(30, 510), r.uniform(240, 600), r.uniform(-150, 500)
            if i < n:
                # chaque molécule arrive en grossissant, puis s'agite (agitation thermique)
                e = pop(s, cut * 0.3 + i / 70 * cut * 0.7, 0.25)
                mols.append((x + 7 * math.sin(s * 3 + i), y + 7 * math.cos(s * 2.5 + i), zz, 19 * e, 100 + i, "#e8413c"))
        mols.sort(key=lambda m: -m[2])
        c += molecules_eau3d(mols, s) if mols else ""
        c += groupe('<rect x="-235" y="-40" width="470" height="92" rx="22" fill="#0b0e26" opacity="0.82"/>'
                    + gros(0, 0, T["mol"], 24 if LANGUE == "fr" else 34, "#fff") + gros(0, 34, T["mol_u"], 20, CYAN),
                    270, 330, pop(s, cut * 0.45, 0.35))
        return ouvrir("#0e1a3a", "#1d2f5c", 0, 3, s) + c + fin()
    u = s - cut
    pen = sortie(prog(u, 0.2, 1.0))
    gauche = verre(0, 0, 60, 0.8)
    droite = vagues(0, s, EAU_F, 3, 20, 30, 0).replace("polygon", "polygon transform=\"translate(-40,-20) scale(0.15)\"") + \
        '<path d="M-36 -6 Q -18 -22 0 -6 T 36 -6" stroke="#57B8FF" stroke-width="6" fill="none"/>'
    c = groupe(balance(0, 0, pen, gauche, droite), 270, 380, 1.25)
    # la molécule au-dessus du plateau de gauche, en 3D (suit l'inclinaison de la balance)
    a = math.radians(-12 * pen)
    gx, gy = 270 - math.cos(a) * 130 * 1.25, 380 - math.sin(a) * 130 * 1.25
    c += molecules_eau3d([(gx + 32, gy - 20, 0, 12, 7, "#e8413c")], s)
    c += etiq(115, 560, T["molecules_verre"], s, cut + 0.3, JAUNE, 18) + etiq(425, 560, T["verres_ocean"], s, cut + 0.3, CYAN, 18)
    c += groupe(gros(0, 0, T["x1600"], 64, ORANGE), 270, 290, pop(u, D * 0.25, 0.4) * zoom_coup(u, D * 0.3, 0.1))
    c += eclat(s, cut + D * 0.25, 270, 280, 130, ORANGE)
    return ouvrir("#0e1a3a", "#1d2f5c", 30, 3, s) + c + fin()


def p4(s, D):
    """Relance : « Et voici le plus fou. Verse ce verre dans la mer, et laisse les courants tout mélanger. »"""
    cut = D * 0.45
    if s < cut:
        inc = 110 * doux(prog(s, 0.2, cut))
        c = vagues(520, s, EAU_F, 14, 120, 60) + vagues(540, s * 1.3, "#1f65b5", 10, 80, -40)
        c += groupe(verre(0, 0, 170, 0.8, MARQUE, s * 6), 300, 400, 1.0, inc)
        if inc > 60:
            c += "".join(f'<circle cx="{170 + 12 * math.sin(i):.1f}" cy="{(330 + i * 26 + s * 260) % 230 + 330:.1f}" r="5" fill="{MARQUE}"/>' for i in range(10))
        return ouvrir("#0e1a3a", "#1d2f5c", 30, 4, s) + c + fin()
    u = s - cut
    # vue de dessus : les courants étalent les points orange sur toute la mer
    c = f'<rect x="0" y="280" width="{W}" height="{H}" fill="{EAU_F}"/>'
    spread = doux(prog(u, 0, D - cut))
    r = random.Random(7)
    for i in range(160):
        a0, rr = r.uniform(0, 2 * math.pi), r.uniform(0, 1)
        a = a0 + spread * 4 * (1 - rr) + s * 0.4
        d = rr * (20 + 260 * spread)
        x, y = 270 + d * math.cos(a), 445 + d * math.sin(a) * 0.62
        if 0 < x < W and 285 < y < 640:
            c += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{MARQUE}"/>'
    for k in range(3):
        rr = 60 + 70 * k
        c += (f'<ellipse cx="270" cy="445" rx="{rr}" ry="{rr * 0.62:.1f}" fill="none" stroke="#ffffff" stroke-opacity="0.25" '
              f'stroke-width="3" stroke-dasharray="20 14" stroke-dashoffset="{-s * 60 * (k + 1):.0f}"/>')
    return ouvrir("#0e1a3a", "#1d2f5c", 30, 4, s) + c + fin()


def p5(s, D):
    """« Puis remplis un verre n'importe où sur Terre : il contiendra environ 1 500 molécules du tien. »"""
    cut = D * 0.45
    if s < cut:
        c = terre3d(270, 430, 150, s, tourne=20, depart=-30, nuages=0.7, villes=0.0, lumiere=(-0.8, -0.5, -0.9))
        r = random.Random(9)
        for i in range(8):
            a = r.uniform(0, 2 * math.pi)
            d = r.uniform(30, 130)
            x, y = 270 + d * math.cos(a), 430 + d * math.sin(a)
            c += groupe(verre(0, 0, 40, 0.75, marques=3, graine=i), x, y + 20, pop(s, 0.15 + i * 0.12, 0.25))
        return ouvrir("#0e1a3a", "#1d2f5c", 60, 5, s) + c + fin()
    u = s - cut
    c = verre(270, 590, 320, 0.8, vague=s * 6, marques=int(60 * prog(u, 0.1, 1.0)), graine=3)
    c += groupe(gros(0, 0, T["kelvin"], 62, MARQUE) + gros(0, 38, T["tiens"], 24, "#fff"), 270, 285, pop(u, 0.4, 0.4))
    c += eclat(s, cut + 0.4, 270, 265, 120, MARQUE)
    c = camera(c, zoom_coup(u, 0, 0.07), 270, 450)
    return ouvrir("#0e1a3a", "#1d2f5c", 30, 5, s) + c + fin()


def p6(s, D):
    """Chute et boucle : « Ton verre a l'air minuscule… mais il est dans tous les océans. » puis bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    z = mix(1.18, 1.0, sortie(prog(s, 0, Dv)))      # jamais en dessous de 1 : les bords de la mer restent hors champ
    c = vagues(470, s, EAU_F, 14, 120, 60)
    c += verre(270, 560, 300, 0.8, vague=s * 8, marques=25, graine=5)
    c = camera(c, z, 270, 420)
    if s < Dv + 0.4:
        c += fondu_fin(groupe(gros(0, 0, T["partout"], 34, JAUNE), 270, 300, pop(s, Dv * 0.45, 0.4)), s, Dv)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#0e1a3a", "#1d2f5c", 40, 1, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
