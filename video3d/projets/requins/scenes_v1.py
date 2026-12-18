# Plans de la vidéo « Les requins sont plus vieux que les arbres » (15/12/2026), grille qualité v2.
# Exécuté par projets/requins-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : écran coupé en deux (mer en bas, terre en haut). Un compteur remonte le temps à -450 millions d'années :
# des requins dans la mer, rien que des mousses sur la terre. Le temps avance : les premiers arbres poussent
# 60 millions d'années plus tard. Puis l'astéroïde des dinosaures : le requin continue de nager.
# Faits (Live Science, Discover Wildlife) : écailles de requins ≈ 450 millions d'années ; premiers arbres
# (Archaeopteris, Eospermatopteris) ≈ 385-393 millions d'années.
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

MER = "#1c5fa8"
MER_F = "#0c2f63"
SOL = "#6b4a2e"

T = {
    "en": {"ma": "million years ago", "il_y_a": "", "arbre": "trees", "requin": "sharks", "pas_arbre": "no trees",
           "mousses": "mosses · a few cm", "plus60": "+60 million years", "premiers": "first trees",
           "survecu": "survived!", "dinos": "dinosaurs", "avant": "before forests",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"ma": "millions d'années", "il_y_a": "il y a", "arbre": "arbres", "requin": "requins", "pas_arbre": "aucun arbre",
           "mousses": "mousses · quelques cm", "plus60": "+60 millions d'années", "premiers": "premiers arbres",
           "survecu": "survécu !", "dinos": "dinosaures", "avant": "avant les forêts",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


def requin(x, y, e=1.0, s=0.0, sens=1, coul="#7f93a8"):
    """Requin (dessin original) vu de côté, qui ondule ; (x, y) = centre. sens = 1 nage vers la droite."""
    q = 8 * math.sin(s * 6)
    c = (f'<path d="M-120 0 Q -60 -38 40 -26 Q 100 -18 128 4 Q 100 22 40 24 Q -60 30 -120 0 Z" fill="{coul}"/>'
         '<path d="M-120 0 Q -60 22 40 22 Q 100 18 128 4 Q 100 14 40 14 Q -60 16 -120 0 Z" fill="#e8eef5"/>'
         f'<path d="M-10 -28 L 18 -80 L 36 -24 Z" fill="{coul}"/>'
         f'<path d="M10 16 L -18 54 L 40 20 Z" fill="#6c8096"/>'
         f'<path d="M-116 0 L {-168:.1f} {-46 + q:.1f} L -150 0 L {-164:.1f} {36 + q:.1f} Z" fill="{coul}"/>'
         '<circle cx="92" cy="-4" r="4" fill="#111"/>'
         '<path d="M66 -6 l -4 16 M58 -6 l -4 16 M50 -6 l -4 16" stroke="#5d6f84" stroke-width="2"/>')
    return groupe(f'<g transform="scale({sens},1) rotate({2 * math.sin(s * 3):.1f})">{c}</g>', x, y, e)


def arbre_ancien(x, y, h, k=1.0, s=0.0):
    """Premier arbre (type Archaeopteris) : tronc droit et frondes en étages ; grandit avec k."""
    if k <= 0:
        return ""
    hh = h * k
    c = f'<rect x="{x - 5:.1f}" y="{y - hh:.1f}" width="10" height="{hh:.1f}" fill="#5a3a22"/>'
    for i in range(5):
        if hh < h * (0.35 + i * 0.13):
            continue
        yy = y - h * (0.35 + i * 0.13) * k
        l = h * 0.32 * (1 - i * 0.14) * k
        sw = 2 * math.sin(s * 2 + i)
        c += (f'<path d="M{x:.1f} {yy:.1f} Q {x - l * 0.6:.1f} {yy - 10 + sw:.1f} {x - l:.1f} {yy + 6:.1f}" stroke="#2f8f4a" stroke-width="7" fill="none" stroke-linecap="round"/>'
              f'<path d="M{x:.1f} {yy:.1f} Q {x + l * 0.6:.1f} {yy - 10 - sw:.1f} {x + l:.1f} {yy + 6:.1f}" stroke="#3fa85a" stroke-width="7" fill="none" stroke-linecap="round"/>')
    return c


def decor(s, y_eau=430, terre_coul=SOL, mousses=0.0, arbres=0.0, ciel=("#2a3a6a", "#8aa6c8")):
    """Ciel + terre en haut, mer en bas (ligne d'eau à y_eau)."""
    c = (f'<rect x="0" y="0" width="{W}" height="{y_eau}" fill="url(#ciel)"/>'
         f'<linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ciel[0]}"/><stop offset="1" stop-color="{ciel[1]}"/></linearGradient>')
    c += f'<path d="M0 {y_eau - 10} Q 120 {y_eau - 40} 260 {y_eau - 22} T {W} {y_eau - 30} L {W} {y_eau + 5} L 0 {y_eau + 5} Z" fill="{terre_coul}"/>'
    r = random.Random(4)
    for i in range(int(40 * mousses)):
        x = r.uniform(10, 530)
        c += f'<ellipse cx="{x:.1f}" cy="{y_eau - 24 + r.uniform(-6, 8):.1f}" rx="{r.uniform(3, 7):.1f}" ry="3" fill="#5fbf6a"/>'
    for i, xa in enumerate((70, 160, 400, 480)):
        c += arbre_ancien(xa, y_eau - 22, 120 - i * 8, sortie(prog(arbres, i * 0.15, i * 0.15 + 0.5)), s)
    # la mer
    pts = " ".join(f"{x},{y_eau + 4 * math.sin(x / 40 + s * 2):.1f}" for x in range(0, W + 20, 20))
    c += (f'<linearGradient id="mer" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{MER}"/><stop offset="1" stop-color="{MER_F}"/></linearGradient>'
          f'<polygon points="{pts} {W},{H} 0,{H}" fill="url(#mer)"/>')
    # rayons de lumière sous l'eau
    for k in range(4):
        x = 80 + k * 130 + 20 * math.sin(s * 0.7 + k)
        c += f'<polygon points="{x:.0f},{y_eau} {x + 40:.0f},{y_eau} {x + 110:.0f},{H} {x + 30:.0f},{H}" fill="#fff" opacity="0.05"/>'
    return c


def horloge_ma(x, y, v, k=1.0):
    """Compteur « il y a … millions d'années »."""
    c = ('<rect x="-150" y="-44" width="300" height="92" rx="18" fill="#0b0e26" opacity="0.88" stroke="#ffffff33"/>'
         + (f'<text x="0" y="-16" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="15" fill="#aab3d6">{T["il_y_a"]}</text>' if T["il_y_a"] else "")
         + gros(0, 22, f"{v}", 44, ORANGE) + f'<text x="0" y="42" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="13" fill="#fff">{T["ma"]}</text>')
    return groupe(c, x, y, k)


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """« Les requins sont plus vieux que les arbres. »"""
    c = decor(s, 430, mousses=0.0, arbres=1.0, ciel=("#4a77b8", "#a8cbe8"))
    c += requin(mix(120, 330, prog(s, 0, D)), 560, 1.05, s)
    c += groupe(gros(0, 0, "&gt;", 64, ORANGE), 270, 520 - 20, pop(s, D * 0.55, 0.3) * zoom_coup(s, D * 0.55, 0.1))
    c += etiq(110, 640 - 20, T["requin"], s, D * 0.2, "#fff", 18) + etiq(110, 300, T["arbre"], s, D * 0.4, "#fff", 18)
    c += eclat(s, D * 0.55, 270, 480, 70, ORANGE)
    return ouvrir("#4a77b8", "#a8cbe8", 0, 1, s) + camera(c, mix(1.1, 1.0, sortie(prog(s, 0, D))), 270, 480) + fin()


def p2(s, D):
    """« Les premiers requins nageaient déjà il y a environ 450 millions d'années. »"""
    v = int(mix(0, 450, sortie(prog(s, 0.0, D * 0.55))))
    c = decor(s, 430, terre_coul="#5a4a3e", mousses=0.6, arbres=0.0, ciel=("#3a2f5a", "#b88a6a"))
    c += requin(mix(420, 160, prog(s, 0, D)), 580, 0.9, s, -1, "#8a9a7a")
    c += requin(mix(560, 330, prog(s, 0, D)), 520, 0.5, s + 1, -1, "#8a9a7a")
    c += horloge_ma(270, 320, f"-{v}" if LANGUE == "en" else f"{v}")
    return ouvrir("#3a2f5a", "#b88a6a", 0, 2, s) + c + fin()


def p3(s, D):
    """« À cette époque, sur la terre ferme, pas un seul arbre. Juste des mousses de quelques centimètres. »"""
    cut = D * 0.5
    z = mix(1.0, 2.2, doux(prog(s, cut * 0.8, cut * 1.3)))
    c = decor(s, 520, terre_coul="#5a4a3e", mousses=1.0, arbres=0.0, ciel=("#3a2f5a", "#b88a6a"))
    # pancarte « aucun arbre » avec un arbre barré
    k = pop(s, 0.2, 0.35)
    panneau = (arbre_ancien(0, 30, 80, 1.0, s) + f'<circle cx="0" cy="-10" r="56" fill="none" stroke="{ROUGE}" stroke-width="8"/>'
               f'<line x1="-40" y1="30" x2="40" y2="-50" stroke="{ROUGE}" stroke-width="8"/>')
    c += groupe(panneau, 270, 340, k * (1 - prog(s, cut * 0.8, cut)))
    c += etiq(270, 430, T["pas_arbre"], s, 0.4, "#fff", 22) if s < cut * 0.85 else ""
    c = camera(c, z, 270, 495)
    if s > cut:
        c += etiq(270, 360, T["mousses"], s, cut + 0.2, "#7fe08a", 22)
    return ouvrir("#3a2f5a", "#b88a6a", 0, 3, s) + c + fin()


def p4(s, D):
    """« Les premiers arbres sont apparus environ 60 millions d'années plus tard. »"""
    v = int(mix(450, 390, doux(prog(s, 0.1, D * 0.6))))
    c = decor(s, 470, terre_coul="#5a4a3e", mousses=1.0, arbres=prog(s, D * 0.35, D * 0.95), ciel=("#3a5a8a", "#c8b48a"))
    c += requin(mix(140, 380, prog(s, 0, D)), 600, 0.7, s, 1, "#8a9a7a")
    c += horloge_ma(270, 240, f"-{v}" if LANGUE == "en" else f"{v}")
    c += groupe('<rect x="-170" y="-26" width="340" height="44" rx="14" fill="#0b0e26" opacity="0.8"/>' + gros(0, 8, T["plus60"], 22, JAUNE),
                270, 530, pop(s, D * 0.55, 0.35))
    return ouvrir("#3a5a8a", "#c8b48a", 0, 4, s) + c + fin()


def dino(x, y, e=1.0, op=1.0):
    """Dinosaure à long cou (silhouette originale)."""
    c = ('<ellipse cx="0" cy="-40" rx="60" ry="30" fill="#3d5a3a"/>'
         '<path d="M40 -52 Q 80 -120 110 -130 Q 122 -132 120 -122 Q 96 -110 62 -40 Z" fill="#3d5a3a"/>'
         '<path d="M-56 -40 Q -110 -30 -140 -10 Q -100 -26 -50 -26 Z" fill="#3d5a3a"/>'
         '<rect x="-40" y="-20" width="14" height="22" fill="#3d5a3a"/><rect x="24" y="-20" width="14" height="22" fill="#3d5a3a"/>')
    return groupe(c, x, y, e, opacite=op)


def p5(s, D):
    """« Depuis, les requins ont survécu à plusieurs extinctions de masse, dont celle des dinosaures. »"""
    imp = D * 0.45
    c = decor(s, 450, terre_coul="#6b5a3a", mousses=0.5, arbres=1.0, ciel=("#2a2040", "#d98a5a"))
    c += dino(360, 432, 0.9, 1 - prog(s, imp + 0.3, imp + 1.2))
    # l'astéroïde qui arrive en haut à droite, puis l'éclair
    if s < imp:
        a = prog(s, 0.2, imp)
        x, y = mix(560, 330, a), mix(120, 400, a)
        c += f'<line x1="{x + 60:.1f}" y1="{y - 70:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="#ffb35c" stroke-width="10" opacity="0.6" stroke-linecap="round"/>'
        c += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="#5a4a3e" stroke="#ffb35c" stroke-width="4"/>'
    else:
        u = s - imp
        c += f'<rect width="{W}" height="450" fill="#ffd08a" opacity="{0.85 * (1 - prog(u, 0, 0.8)):.2f}"/>'
        fx_ajoute(ca=0.9 * (1 - prog(u, 0, 0.5)))
        c += groupe(gros(0, 0, T["survecu"], 46, JAUNE), 270, 330, pop(u, 0.4, 0.35))
    c += requin(mix(130, 400, prog(s, 0, D)), 600, 0.85, s)
    dx, dy = secousse(s, imp, 0.6, 7)
    return ouvrir("#2a2040", "#d98a5a", 0, 5, s) + camera(c, 1.0, 270, 480, dx, dy) + fin()


def p6(s, D):
    """« Il y avait des requins dans la mer avant qu'il y ait des forêts sur Terre. » puis bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    c = decor(s, 430, mousses=0.0, arbres=1.0, ciel=("#4a77b8", "#a8cbe8"))
    c += requin(mix(120, 330, prog(s, 0, Dv)), 560, 1.05, s)
    c += groupe('<rect x="-170" y="-34" width="340" height="62" rx="16" fill="#0b0e26" opacity="0.85"/>' + gros(0, 10, T["avant"], 32, JAUNE),
                270, 470, pop(s, Dv * 0.5, 0.35))
    c += eclat(s, Dv * 0.5, 270, 465, 120, JAUNE)
    c = fondu_fin(c, s, Dv)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#4a77b8", "#a8cbe8", 0, 6, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
