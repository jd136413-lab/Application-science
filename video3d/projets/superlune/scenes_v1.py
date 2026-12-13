# Plans de la vidéo « Super Lune du 22 janvier 2027 » (13/12/2026), grille qualité v2.
# Exécuté par projets/superlune-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : première image = une Lune énorme qui monte derrière une ville, en mouvement ; distance record ;
# comparaison 7 % / 15 % ; où regarder (à l'est, au coucher du soleil) ; le piège du petit doigt ;
# chute : même taille en haut et en bas, c'est le cerveau qui la gonfle, retour à l'image du début.
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

T = {
    "en": {"grosse": "BIGGEST", "annee": "of the year", "km": "222,229 miles", "moy": "average", "super": "super Moon",
           "plus7": "+7% bigger", "plus15": "+15% brighter", "est": "EAST", "ouest": "WEST", "piege": "a trap",
           "doigt": "little finger", "meme": "same size", "cerveau": "your brain", "date": "Jan 22",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"grosse": "LA PLUS GROSSE", "annee": "de l'année", "km": "357 644 km", "moy": "moyenne", "super": "super Lune",
           "plus7": "+7 % plus grande", "plus15": "+15 % plus lumineuse", "est": "EST", "ouest": "OUEST", "piege": "un piège",
           "doigt": "petit doigt", "meme": "même taille", "cerveau": "ton cerveau", "date": "22 janvier",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


def ville(y, coul="#141a3a", graine=4):
    r = random.Random(graine)
    c, x = "", -10
    while x < W + 10:
        w, h = r.uniform(24, 52), r.uniform(40, 150)
        c += f'<rect x="{x:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h + 500:.1f}" fill="{coul}"/>'
        for k in range(int(h / 20)):
            if r.random() < 0.45:
                c += f'<rect x="{x + 6:.1f}" y="{y - h + 10 + k * 20:.1f}" width="6" height="7" fill="#ffd96b" opacity="0.75"/>'
        x += w + 3
    return c


def lune_qui_monte(s, monte=1.0, r=150):
    """Grosse Lune orangée qui sort de derrière la ville (image d'accroche et de fin)."""
    y = mix(560, 420, monte)
    c = lune3d(270, y, r, s, lumiere=(-0.25, -0.2, -1.0), teinte="#f4cf96", crateres=1.8, halo=0.8)
    c += ville(600) + mascotte(110, 600, 0.75, s, regard=(1, -1), humeur="surpris")
    return c


def p1(s, D):
    """Accroche : « Demain soir, la Lune sera la plus grosse de toute l'année. »"""
    c = lune_qui_monte(s, sortie(prog(s, 0, D)))
    c += groupe(gros(0, 0, T["grosse"], 50, JAUNE) + gros(0, 38, T["annee"], 26, "#fff"), 270, 205 + 0, pop(s, 0.25, 0.35))
    c = camera(c, zoom_coup(s, 0.02, 0.07) * mix(1.15, 1.0, sortie(prog(s, 0, D))), 270, 480)
    return ouvrir("#0d1033", "#3a2a5a", 60, 1, s) + c + fin()


def p2(s, D):
    """« Elle passera à 357 644 km : la pleine Lune la plus proche de 2027. »"""
    # orbite en perspective autour d'une grande Terre ; la Lune passe derrière, puis arrive devant au plus près
    cx, cy, R, incl = 270.0, 470.0, 215.0, 14.0

    def orbite(th):
        t = math.radians(th)
        wx = cx + R * math.cos(t)
        wy = cy + R * math.sin(t) * math.sin(math.radians(incl))
        wz = -R * math.sin(t) * math.cos(math.radians(incl))
        k = 1000.0 / (1000.0 + wz)
        return 270 + (wx - 270) * k, 480 + (wy - 480) * k, wz, k

    def trace(a0, a1):
        pts = [orbite(a)[:2] for a in range(a0, a1 + 1, 3)]
        return (f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="#fff" '
                f'stroke-opacity="0.35" stroke-width="2.5" stroke-dasharray="7 9" stroke-dashoffset="{-s * 14:.1f}"/>')
    th = mix(-150, 55, sortie(prog(s, 0, D * 0.7)))
    lx, ly, lz, k = orbite(th)
    lune = lune3d(lx, ly, 24 * k, s, lumiere=(-1, -0.2, -0.4), crateres=2.0)
    c = trace(-180, 0)
    c += lune if lz > 0 else ""                       # derrière la Terre
    c += terre3d(cx, cy, 78, s, tourne=15, depart=40, lumiere=(-1, -0.2, -0.4), nuages=0.7, villes=0.9)
    c += trace(0, 180)
    c += lune if lz <= 0 else ""                      # devant la Terre
    # compteur de distance qui descend pendant que la Lune approche
    km = int(mix(406000, 357644, sortie(prog(s, 0, D * 0.7))))
    txt = f"{km:,}".replace(",", " " if LANGUE == "fr" else ",") + (" km" if LANGUE == "fr" else " km")
    if LANGUE == "en":
        txt = f"{int(mix(252300, 222229, sortie(prog(s, 0, D * 0.7)))):,} miles"
    c += groupe(gros(0, 0, txt, 44, JAUNE), 270, 255, pop(s, 0.1, 0.35) * zoom_coup(s, D * 0.7, 0.1))
    if s > D * 0.7:
        kk = prog(s, D * 0.7, D * 0.85)
        c += f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + (lx - cx) * kk:.1f}" y2="{cy + (ly - cy) * kk:.1f}" stroke="{JAUNE}" stroke-width="3" stroke-dasharray="6 6"/>'
    c += eclat(s, D * 0.7, lx, ly, 70)
    return ouvrir("#05061a", "#0d1033", 120, 2, s) + c + fin()


def p3(s, D):
    """« 7 % plus grande, 15 % plus lumineuse qu'une pleine Lune moyenne. »"""
    g = sortie(prog(s, 0.2, D * 0.5))
    c = lune3d(150, 420, 80, s, lumiere=(-0.25, -0.2, -1.0)) + etiq(150, 540, T["moy"], s, 0.1, "#cfd6ee", 22)
    r2 = 80 * mix(1.0, 1.07, g)
    c += lune3d(390, 420, r2, s, lumiere=(-0.25, -0.2, -1.0), halo=0.4 + 0.9 * prog(s, D * 0.5, D * 0.8)) + etiq(390, 540, T["super"], s, 0.1, JAUNE, 22)
    c += groupe(gros(0, 0, T["plus7"], 30, "#fff"), 270, 255, pop(s, 0.3, 0.3))
    c += groupe(gros(0, 0, T["plus15"], 30, JAUNE), 270, 300, pop(s, D * 0.5, 0.3))
    return ouvrir("#05061a", "#0d1033", 120, 3, s) + c + fin()


def p4(s, D):
    """« Le meilleur moment : quand elle se lève à l'est, au coucher du soleil. Là, elle a l'air énorme. »"""
    f = sortie(prog(s, 0, D))
    c = soleil3d(90, mix(470, 540, f), 34, s, reflet=0.3) + lune3d(400, mix(560, 470, f), 42, s, lumiere=(-1, 0.1, -0.5), teinte="#f4cf96")
    c += '<path d="M0 560 Q 140 540 270 552 T 540 548 L 540 960 L 0 960 Z" fill="#1d1830"/>'
    c += etiq(90, 395, T["ouest"], s, 0.2, "#ffd0a0", 20) + etiq(400, 395, T["est"], s, 0.2, JAUNE, 24)
    c += mascotte(250, 600, 0.8, s, regard=(1, -1), humeur="content")
    return ouvrir("#2a2a6a", "#e08a5a", 10, 4, s) + c + fin()


def bras(s, tend):
    """Bras tendu depuis le bas à gauche, petit doigt levé dont le bout arrive vers (270, 330)."""
    bx, by = mix(80, 240, tend), mix(700, 380, tend)
    c = f'<path d="M-40 760 Q {bx - 80:.1f} {by + 140:.1f} {bx:.1f} {by:.1f}" stroke="#f2b48a" stroke-width="46" fill="none" stroke-linecap="round"/>'
    c += f'<ellipse cx="{bx + 6:.1f}" cy="{by - 8:.1f}" rx="30" ry="26" fill="#f2b48a"/>'
    c += f'<rect x="{bx + 18:.1f}" y="{by - 60:.1f}" width="14" height="50" rx="7" fill="#f2b48a" stroke="#d7956c" stroke-width="2"/>'
    return c


def p5(s, D):
    """Relance : « Mais c'est un piège. Tends le bras, et cache-la avec le bout de ton petit doigt. »"""
    c = lune3d(277, 324, 12, s, lumiere=(-0.25, -0.2, -1.0), halo=0.6)
    tend = doux(prog(s, D * 0.3, D * 0.8))
    c += '<path d="M0 600 Q 140 585 270 595 T 540 590 L 540 960 L 0 960 Z" fill="#141a3a"/>'
    c += bras(s, tend)
    c += groupe(gros(0, 0, T["piege"], 46, ROUGE), 270, 200, pop(s, 0.05, 0.3) * zoom_coup(s, 0.05, 0.1))
    c += etiq(380, 330, T["doigt"], s, D * 0.8, JAUNE, 22)
    return ouvrir("#0d1033", "#24204a", 80, 5, s) + c + fin()


def p6(s, D):
    """Chute : « Au ras de l'horizon ou tout en haut, elle a la même taille. C'est ton cerveau qui la gonfle. »"""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    cut = Dv * 0.55
    if s < cut:
        c = ville(640) + lune3d(380, 230, 30, s, lumiere=(-0.25, -0.2, -1.0)) + lune3d(150, 470, 30, s, lumiere=(-0.25, -0.2, -1.0), teinte="#f4cf96")
        k = prog(s, 0.4, cut * 0.7)
        for (x, y) in ((380, 230), (150, 470)):
            c += f'<line x1="{x - 30}" y1="{y + 44}" x2="{x - 30 + 60 * k:.1f}" y2="{y + 44}" stroke="{JAUNE}" stroke-width="4"/>'
        c += groupe(gros(0, 0, "= " + T["meme"], 36, JAUNE), 270, 360, pop(s, cut * 0.7, 0.3))
    else:
        u = s - cut
        c = lune_qui_monte(s, 1.0, 150 * (1 + 0.04 * math.sin(u * 5)))
        if s < Dv + 0.4:
            c += fondu_fin(groupe(gros(0, 0, T["cerveau"], 44, "#fff"), 270, 210, pop(u, 0.05, 0.3) * zoom_coup(u, 0.05, 0.1)), s, Dv)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#0d1033", "#3a2a5a", 60, 6, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
