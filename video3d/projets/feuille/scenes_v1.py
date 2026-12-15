# Plans de la vidéo « Plie une feuille 42 fois » (15/12/2026), grille qualité v2.
# Exécuté par projets/feuille-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : une feuille qui se plie (l'épaisseur double à chaque pli, compteur en haut), puis une colonne de papier
# qui grandit à côté de repères connus : la main (10 cm), la plus haute tour du monde (23 plis), l'espace
# (30 plis), la Lune (42 plis), le Soleil (51 plis), l'Univers observable (103 plis). Fin : retour à la feuille.
# Faits : feuille de 0,1 mm ; 0,1 mm × 2^42 ≈ 440 000 km (Lune à 384 400 km) ; 2^23 × 0,1 mm ≈ 839 m (Burj Khalifa
# 828 m) ; 2^30 × 0,1 mm ≈ 107 km (espace ≈ 100 km) ; 2^51 × 0,1 mm ≈ 225 millions de km (Soleil à 150 millions) ;
# 2^103 × 0,1 mm ≈ 1,0 × 10^27 m ≈ 107 milliards d'années-lumière (Univers observable ≈ 93 milliards).
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())
from dessin import ville

PAPIER = "#F4F1E8"
PAPIER_F = "#D9D3C2"

T = {
    "en": {"plis": "FOLDS", "ep": "THICKNESS", "dixieme": "0.1 mm", "double": "× 2 every fold",
           "e10": "10 cm", "e23": "839 m", "e30": "107 km", "e42": "440,000 km", "e51": "225 million km",
           "tour": "tallest tower", "espace": "SPACE", "lune": "Moon", "soleil": "Sun", "univers": "observable universe",
           "plus": "thicker than the universe", "feuille": "1 sheet",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"plis": "PLIS", "ep": "ÉPAISSEUR", "dixieme": "0,1 mm", "double": "× 2 à chaque pli",
           "e10": "10 cm", "e23": "839 m", "e30": "107 km", "e42": "440 000 km", "e51": "225 millions de km",
           "tour": "plus haute tour", "espace": "ESPACE", "lune": "Lune", "soleil": "Soleil", "univers": "Univers observable",
           "plus": "plus épais que l'Univers", "feuille": "1 feuille",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


def epaisseur(n):
    """Texte de l'épaisseur après n plis (feuille de 0,1 mm)."""
    m = 0.0001 * 2 ** n
    fr = LANGUE == "fr"
    def nb(x, dec=0):
        t = f"{x:,.{dec}f}"
        return t.replace(",", " ").replace(".", ",") if fr else t
    if m < 0.01:
        return nb(m * 1000, 1) + " mm"
    if m < 1:
        return nb(m * 100, 0 if m >= 0.1 else 1) + " cm"
    if m < 1000:
        return nb(m, 0) + " m"
    if m < 1e9:
        km = m / 1000
        return nb(round(km, -4) if km > 100000 else km, 0) + " km"
    return (nb(m / 1e9, 0) + (" millions de km" if fr else " million km"))


# ----------------------------------------------------------------------------- dessins
def panneau(n, s, y=320, k=1.0):
    """Compteur en haut : nombre de plis et épaisseur."""
    c = ('<rect x="-200" y="-44" width="400" height="88" rx="18" fill="#0b0e26" opacity="0.85" stroke="#ffffff33"/>'
         f'<text x="-180" y="-12" font-family="Montserrat" font-weight="800" font-size="14" fill="#aab3d6">{T["plis"]}</text>'
         f'<text x="-180" y="28" font-family="Montserrat" font-weight="900" font-size="38" fill="{ORANGE}">{n}</text>'
         f'<text x="-70" y="-12" font-family="Montserrat" font-weight="800" font-size="14" fill="#aab3d6">{T["ep"]}</text>'
         f'<text x="-70" y="28" font-family="Montserrat" font-weight="900" font-size="{30 if len(epaisseur(n)) < 12 else 22}" fill="#fff">{epaisseur(n)}</text>')
    return groupe(c, 270, y, k)


def feuille(x, y, l, h, couches=1, rot=0.0, ombre=True):
    """Pile de papier vue de côté-dessus : couches visibles sur la tranche."""
    c = ""
    if ombre:
        c += f'<ellipse cx="0" cy="{h / 2 + 10:.1f}" rx="{l * 0.55:.1f}" ry="9" fill="#000" opacity="0.25"/>'
    c += f'<rect x="{-l / 2:.1f}" y="{-h / 2:.1f}" width="{l:.1f}" height="{h:.1f}" rx="3" fill="{PAPIER}" stroke="{PAPIER_F}" stroke-width="1.5"/>'
    n = min(couches, 64)
    for k in range(1, n):
        yy = -h / 2 + h * k / n
        c += f'<line x1="{-l / 2 + 2:.1f}" y1="{yy:.1f}" x2="{l / 2 - 2:.1f}" y2="{yy:.1f}" stroke="{PAPIER_F}" stroke-width="{1.2 if n < 20 else 0.6}"/>'
    return groupe(c, x, y, 1.0, rot)


def pli_anime(x, y, u, l, h):
    """Une feuille qui se plie en deux (u 0 → 1) : la moitié droite passe par-dessus la gauche."""
    a = math.pi * doux(u)
    lx = l / 2 * math.cos(a)                 # projection de la moitié qui tourne
    c = f'<rect x="{x - l / 2:.1f}" y="{y - h / 2:.1f}" width="{l / 2:.1f}" height="{h:.1f}" fill="{PAPIER}" stroke="{PAPIER_F}"/>'
    teinte = PAPIER if math.cos(a) > 0 else "#E6E0CF"
    lift = h * 3 * math.sin(a)
    c += (f'<path d="M{x:.1f} {y - h / 2:.1f} L {x + lx:.1f} {y - h / 2 - lift:.1f} L {x + lx:.1f} {y + h / 2 - lift:.1f} L {x:.1f} {y + h / 2:.1f} Z" '
          f'fill="{teinte}" stroke="{PAPIER_F}"/>')
    return c


def tour(x, y, h, coul="#3b4a7a"):
    """Silhouette de très haute tour effilée (pied en x, y)."""
    l = h * 0.14
    return (f'<path d="M{x - l / 2:.1f} {y} L {x - l * 0.32:.1f} {y - h * 0.45:.1f} L {x - l * 0.2:.1f} {y - h * 0.75:.1f} '
            f'L {x - l * 0.06:.1f} {y - h * 0.9:.1f} L {x:.1f} {y - h:.1f} L {x + l * 0.06:.1f} {y - h * 0.9:.1f} '
            f'L {x + l * 0.2:.1f} {y - h * 0.75:.1f} L {x + l * 0.32:.1f} {y - h * 0.45:.1f} L {x + l / 2:.1f} {y} Z" fill="{coul}"/>'
            + "".join(f'<rect x="{x - l * 0.25 + (k % 3) * l * 0.18:.1f}" y="{y - h * 0.08 - (k // 3) * h * 0.07:.1f}" width="3" height="4" fill="#ffd77a" opacity="0.8"/>'
                      for k in range(15)))


def colonne(x, y_bas, y_haut, larg=26):
    """Colonne de papier (vue de loin) avec de fines rayures."""
    if y_bas - y_haut < 1:
        return ""
    c = (f'<rect x="{x - larg / 2:.1f}" y="{y_haut:.1f}" width="{larg}" height="{y_bas - y_haut:.1f}" fill="{PAPIER}"/>'
         f'<rect x="{x + larg / 2 - 6:.1f}" y="{y_haut:.1f}" width="6" height="{y_bas - y_haut:.1f}" fill="{PAPIER_F}"/>')
    for yy in range(int(y_bas), int(y_haut), -9):
        c += f'<line x1="{x - larg / 2:.1f}" y1="{yy}" x2="{x + larg / 2:.1f}" y2="{yy}" stroke="{PAPIER_F}" stroke-width="0.8"/>'
    return c + f'<circle cx="{x}" cy="{y_haut:.1f}" r="{larg * 0.6:.1f}" fill="#fff" opacity="0.5" filter="url(#flou)"/>'


def galaxie(x, y, r, rot, coul="#b9a8ff"):
    c = f'<ellipse cx="0" cy="0" rx="{r:.1f}" ry="{r * 0.38:.1f}" fill="{coul}" opacity="0.25" filter="url(#flou)"/>'
    for k in range(2):
        c += (f'<path d="M0 0 Q {r * 0.5:.1f} {-r * 0.35:.1f} {r:.1f} 0" stroke="{coul}" stroke-width="{r * 0.12:.1f}" fill="none" opacity="0.6" '
              f'transform="rotate({k * 180})"/>')
    c += f'<circle cx="0" cy="0" r="{r * 0.14:.1f}" fill="#fff" opacity="0.9"/>'
    return groupe(c, x, y, 1.0, rot)


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """« Si tu pouvais plier une feuille de papier 42 fois, elle toucherait la Lune. »"""
    cut = D * 0.48
    if s < cut:
        # une feuille vue de face se plie déjà à la première image : à chaque pli elle rétrécit et s'épaissit
        per = 0.55
        n = min(5, int(s / per))
        u = (s % per) / per
        l, h = 230.0, 320.0
        for k in range(n):
            if k % 2 == 0:
                h /= 2
            else:
                l /= 2
        ep = 2 + 3 * n
        cx, cy = 290, 450
        c = mascotte(110, 610, 0.72, s, regard=(1, -0.4), humeur="surpris")
        a = doux(u)
        if n % 2 == 0:      # pli horizontal : la moitié du bas remonte sur celle du haut
            c += f'<rect x="{cx - l / 2:.1f}" y="{cy - h / 2:.1f}" width="{l:.1f}" height="{h / 2:.1f}" fill="{PAPIER}" stroke="{PAPIER_F}" stroke-width="{ep:.1f}"/>'
            hb = h / 2 * math.cos(math.pi * a)
            c += f'<rect x="{cx - l / 2:.1f}" y="{min(cy, cy + hb):.1f}" width="{l:.1f}" height="{abs(hb):.1f}" fill="{PAPIER if hb > 0 else "#E6E0CF"}" stroke="{PAPIER_F}" stroke-width="{ep:.1f}"/>'
        else:               # pli vertical : la moitié droite passe sur la gauche
            c += f'<rect x="{cx - l / 2:.1f}" y="{cy - h / 2:.1f}" width="{l / 2:.1f}" height="{h:.1f}" fill="{PAPIER}" stroke="{PAPIER_F}" stroke-width="{ep:.1f}"/>'
            lb = l / 2 * math.cos(math.pi * a)
            c += f'<rect x="{min(cx, cx + lb):.1f}" y="{cy - h / 2:.1f}" width="{abs(lb):.1f}" height="{h:.1f}" fill="{PAPIER if lb > 0 else "#E6E0CF"}" stroke="{PAPIER_F}" stroke-width="{ep:.1f}"/>'
        c += groupe(gros(0, 0, f"{n + 1}", 54, ORANGE) + gros(0, 28, T["plis"], 18, "#fff"), 440, 330, pop(s, 0.05, 0.3) * zoom_coup(s, n * per, 0.12))
        c = camera(c, mix(1.08, 1.0, sortie(prog(s, 0, cut))), 270, 470)
        return ouvrir("#121a46", "#2a1f55", 40, 1, s) + c + fin()
    u = s - cut
    # la colonne jaillit de la feuille vers une Lune en haut
    h = sortie(prog(u, 0.05, D - cut - 0.2))
    c = lune3d(400, 330, 70, s, halo=0.6)
    c += colonne(170, 600, mix(590, 300, h), 22)
    c += feuille(170, 604, 120, 10, 6)
    c += groupe(gros(0, 0, "42", 60, ORANGE) + gros(0, 36, T["plis"], 20, "#fff"), 320, 520, pop(u, 0.3, 0.35))
    c += eclat(s, cut + D * 0.9 - cut * 0.9, 400, 330, 90) if h > 0.95 else ""
    return ouvrir("#0a0f2e", "#1d1b48", 80, 2, s) + camera(c, zoom_coup(u, 0, 0.05), 270, 450) + fin()


def p2(s, D):
    """« Une feuille, c'est un dixième de millimètre. Mais à chaque pli, l'épaisseur double. »"""
    cut = D * 0.42
    if s < cut:
        # gros plan sur la tranche de la feuille, avec une règle
        c = feuille(270, 470, 380, 14, 1)
        c += '<g opacity="0.9">' + "".join(
            f'<line x1="{80 + k * 19}" y1="520" x2="{80 + k * 19}" y2="{532 if k % 5 else 542}" stroke="#fff" stroke-width="2"/>' for k in range(21)) + \
            '<line x1="80" y1="520" x2="460" y2="520" stroke="#fff" stroke-width="2"/></g>'
        c += etiq(270, 420, T["dixieme"], s, 0.2, JAUNE, 32)
        c += anneau(460, 470, s, 0.35, 26)
        c = camera(c, mix(1.0, 1.15, doux(prog(s, 0, cut))), 460, 470)
        return ouvrir("#121a46", "#2a1f55", 20, 3, s) + c + fin()
    u = s - cut
    # 1 → 2 → 4 → 8 couches : la pile double
    etape = min(4, int(u / ((D - cut) / 4.2)))
    loc = (u / ((D - cut) / 4.2)) % 1
    c = ""
    xs = [80, 175, 285, 410]
    for k in range(etape + 1):
        if k > 3:
            break
        couches = 2 ** k
        hh = 7 * couches
        c += groupe(feuille(0, 0, 80, hh, couches), xs[k], 520 - hh / 2, pop(u, k * (D - cut) / 4.2, 0.3))
        c += etiq(xs[k], 560, f"{couches}", u, k * (D - cut) / 4.2 + 0.1, ORANGE, 22)
        if k > 0:
            c += fleche(xs[k - 1] + 45, 470, xs[k] - 45, 470, "#ffffff88", 3)
    c += groupe(gros(0, 0, T["double"], 30, JAUNE), 270, 330, pop(u, 0.25, 0.35))
    return ouvrir("#121a46", "#2a1f55", 20, 3, s) + c + fin()


def p3(s, D):
    """« 10 plis : 10 centimètres. 23 plis : plus haut que la plus haute tour du monde. »"""
    cut = D * 0.42
    if s < cut:
        n = int(mix(4, 10, sortie(prog(s, 0, cut * 0.7))))
        hh = 0.0001 * 2 ** n * 1400            # Nova ≈ 1,7 m ≈ 240 px → 1 m ≈ 140 px ; ×10 pour bien voir
        c = mascotte(150, 600, 0.8, s, regard=(1, 0.6), humeur="surpris")
        c += feuille(330, 600 - hh / 2, 90, max(2, hh), min(2 ** n, 40))
        c += panneau(n, s, 330, pop(s, 0.05, 0.3))
        c += anneau(330, 600 - hh / 2, s, cut * 0.75, 34)
        return ouvrir("#121a46", "#2a1f55", 30, 4, s) + c + fin()
    u = s - cut
    # la colonne monte le long de la tour (vue de loin, ville en bas)
    n = int(mix(10, 23, sortie(prog(u, 0, (D - cut) * 0.75))))
    m = 0.0001 * 2 ** n
    ech = 380 / 839                                 # 839 m = 380 px
    top = 600 - m * ech
    c = ville(600, 5) + f'<rect x="0" y="600" width="{W}" height="{H - 600}" fill="#141632"/>'
    c += tour(250, 600, 828 * ech)
    c += etiq(250, 600 - 828 * ech - 14, T["tour"] + " · 828 m", u, 0.2, "#aab3d6", 15)
    c += colonne(330, 600, max(top, 220), 14)
    c += panneau(n, s, 300 if n < 23 else 300, 1.0)
    if n >= 23:
        c += eclat(s, cut + (D - cut) * 0.75, 330, top, 60, ORANGE)
    return ouvrir("#0f1538", "#28214f", 50, 4, s) + c + fin()


def p4(s, D):
    """« 30 plis : tu es dans l'espace. Et 42 plis : 440 000 kilomètres. La Lune. »"""
    cut = D * 0.4
    if s < cut:
        # bord de la Terre, la colonne traverse l'atmosphère et passe la ligne de l'espace
        n = int(mix(24, 30, sortie(prog(s, 0, cut * 0.8))))
        top = mix(560, 240, sortie(prog(s, 0, cut * 0.8)))
        c = f'<circle cx="270" cy="1650" r="1100" fill="#2f6fd6"/><circle cx="270" cy="1650" r="1130" fill="none" stroke="#5aaaff" stroke-width="40" opacity="0.4"/>'
        c += '<line x1="0" y1="330" x2="540" y2="330" stroke="#ffffff" stroke-width="2" stroke-dasharray="8 8" opacity="0.7"/>'
        c += etiq(90, 320, T["espace"], s, 0.2, CYAN, 18)
        c += colonne(270, 560, top, 16)
        c += panneau(n, s, 430, 1.0) if False else groupe(gros(0, 0, f"{n} {T['plis'].lower()}", 32, ORANGE) + gros(0, 34, epaisseur(n), 26, "#fff"), 400, 440, 1.0)
        return ouvrir("#05071a", "#0e1440", 90, 5, s) + c + fin()
    u = s - cut
    # dézoom : Terre et Lune, la colonne relie les deux
    z = mix(1.6, 1.0, doux(prog(u, 0, (D - cut) * 0.5)))
    lg = sortie(prog(u, 0.1, (D - cut) * 0.7))
    c = terre3d(120, 520, 46, s, tourne=15, villes=0.4)
    c += lune3d(430, 330, 18, s, halo=0.4)
    x2, y2 = mix(140, 425, lg), mix(505, 338, lg)
    c += f'<line x1="140" y1="505" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{PAPIER}" stroke-width="5" stroke-linecap="round"/>'
    c += f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="7" fill="#fff" opacity="0.7" filter="url(#flou)"/>'
    c = camera(c, z, 140, 505)
    c += groupe(gros(0, 0, "42 " + T["plis"].lower(), 40, ORANGE) + gros(0, 42, T["e42"], 34, "#fff"), 270, 250, pop(u, (D - cut) * 0.55, 0.4))
    c += eclat(s, cut + (D - cut) * 0.7, 430, 330, 60)
    return ouvrir("#05071a", "#0e1440", 110, 6, s) + c + fin()


def p5(s, D):
    """« Continue jusqu'à 51 plis, et tu dépasses le Soleil. »"""
    lg = sortie(prog(s, 0.1, D * 0.8))
    c = soleil3d(400, 420, 60, s, couronne=1.0)
    c += terre3d(70, 470, 10, s, villes=0)
    x2 = mix(78, 500, lg)
    y2 = mix(468, 412, lg)
    c += f'<line x1="78" y1="468" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{PAPIER}" stroke-width="4" stroke-linecap="round"/>'
    c += etiq(70, 500, "Terre" if LANGUE == "fr" else "Earth", s, 0.1, "#aab3d6", 14)
    n = int(mix(42, 51, lg))
    c += groupe(gros(0, 0, f"{n} {T['plis'].lower()}", 40, ORANGE) + gros(0, 40, epaisseur(n), 26 if LANGUE == "fr" else 30, "#fff"), 270, 290, 1.0)
    if lg > 0.97:
        c += eclat(s, D * 0.8, 400, 420, 100, ORANGE)
    return ouvrir("#05071a", "#120e30", 90, 7, s) + camera(c, mix(1.0, 1.06, prog(s, 0, D)), 270, 450) + fin()


def p6(s, D):
    """« Et avec 103 plis, ta feuille serait plus épaisse que tout l'Univers observable. » puis bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    c = ""
    r = random.Random(11)
    z = mix(2.2, 1.0, sortie(prog(s, 0, Dv * 0.6)))
    g = ""
    for i in range(38):
        g += galaxie(r.uniform(0, W), r.uniform(150, 640), r.uniform(6, 22), r.uniform(0, 180),
                     random.Random(i).choice(["#b9a8ff", "#8fd3ff", "#ffc6a8"]))
    # la bulle de l'Univers observable et la colonne qui la traverse de part en part
    g += f'<circle cx="270" cy="420" r="200" fill="none" stroke="{CYAN}" stroke-width="3" stroke-dasharray="10 8" opacity="0.8"/>'
    lg = sortie(prog(s, Dv * 0.3, Dv * 0.75))
    g += f'<rect x="{270 - 5}" y="{mix(420, 170, lg):.1f}" width="10" height="{mix(0, 500, lg):.1f}" fill="{PAPIER}" opacity="0.95"/>'
    c += fondu_fin(camera(g, z, 270, 420), s, Dv)
    c += fondu_fin(etiq(270, 650, T["univers"], s, Dv * 0.25, CYAN, 20), s, Dv)
    c += fondu_fin(groupe('<rect x="-230" y="-52" width="460" height="108" rx="22" fill="#0b0e26" opacity="0.85"/>'
                          + gros(0, 0, "103 " + T["plis"].lower(), 46, ORANGE) + gros(0, 40, T["plus"], 24, "#fff"), 270, 300,
                          pop(s, Dv * 0.65, 0.4)), s, Dv)
    c += eclat(s, Dv * 0.65, 270, 290, 140, ORANGE)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#05061a", "#0b0a26", 120, 8, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
