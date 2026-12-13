# Plans de la vidéo « Au plus près du Soleil… et tu grelottes » + Quadrantides (13/12/2026), grille qualité v2.
# Exécuté par projets/perihelie-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : un contraste en 2 images (Terre collée au Soleil / mascotte qui grelotte sous la neige), puis
# l'explication par un objet du quotidien (lampe de poche droite / penchée), puis le cadeau (pluie d'étoiles
# filantes) et une fin qui revient à l'image du début (boucle). Un changement visuel toutes les 1-2 s.
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

T = {
    "en": {"proche": "CLOSEST", "km147": "91.4 M miles", "km152": "94.5 M miles", "jan": "January", "juil": "July",
           "pct": "only 3%", "meme": "same light", "etale": "spread out", "droit": "straight", "biais": "slanted",
           "parh": "/ hour", "aube": "BEFORE DAWN", "ne": "NORTHEAST", "brr": "brrr…", "jamais": "NEVER THIS CLOSE",
           "toi": "you", "ourse": "Big Dipper",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"proche": "AU PLUS PRÈS", "km147": "147 M km", "km152": "152 M km", "jan": "janvier", "juil": "juillet",
           "pct": "à peine 3 %", "meme": "même lumière", "etale": "étalée", "droit": "droite", "biais": "de biais",
           "parh": "/ heure", "aube": "AVANT L'AUBE", "ne": "NORD-EST", "brr": "brrr…", "jamais": "JAMAIS AUSSI PRÈS",
           "toi": "toi", "ourse": "Grande Ourse",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


# ----------------------------------------------------------------------------- décors
def espace_soleil_terre(s, avance=0.0, zoom=1.0):
    """Le Soleil géant à gauche, la Terre qui file sur son orbite au plus près (image d'accroche et de fin)."""
    c = soleil(-70, 430, 165, s)
    # orbite (arc d'ellipse) et Terre qui avance dessus, juste au bord du Soleil
    c += ('<ellipse cx="345" cy="430" rx="200" ry="150" fill="none" stroke="#ffffff" stroke-opacity="0.35" '
          'stroke-width="2.5" stroke-dasharray="7 9"/>')
    a = math.radians(205 - 50 * avance)
    ex, ey = 345 + 200 * math.cos(a), 430 + 150 * math.sin(a)
    c += terre(ex, ey, 36, rot=s * 30)
    c += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{52 + 4 * math.sin(s * 5):.1f}" fill="none" stroke="{JAUNE}" stroke-width="3"/>' 
    return camera(c, zoom, 200, 430)


def sol_neige(teinte="#b9c7ea"):
    """Neige bleutée (assez sombre pour que les sous-titres blancs restent lisibles)."""
    return (f'<path d="M0 560 Q 120 540 250 556 T 540 548 L 540 960 L 0 960 Z" fill="{teinte}"/>'
            '<path d="M0 590 Q 140 575 300 588 T 540 580 L 540 960 L 0 960 Z" fill="#7d90c4"/>')


def paysage_nuit():
    return ('<path d="M0 580 L 60 560 L 110 572 L 170 548 L 230 566 L 300 552 L 360 570 L 430 556 L 540 574 L 540 960 L 0 960 Z" '
            'fill="#070916"/>')


def grelotte(x, y, e, s, regard=(0, -0.2)):
    """La mascotte qui tremble (petit tremblement rapide) avec une écharpe rouge."""
    tx = 2.2 * math.sin(s * 55)
    c = mascotte(x + tx, y, e, s, regard=regard, humeur="surpris")
    c += (f'<g transform="translate({x + tx:.1f},{y - 150 * e:.1f}) scale({e})">'
          '<rect x="-34" y="0" width="68" height="16" rx="8" fill="#e8413b"/>'
          '<rect x="14" y="8" width="14" height="40" rx="6" fill="#e8413b"/></g>')
    return c


def thermometre(x, y, texte, k):
    g = ('<rect x="-12" y="-110" width="24" height="120" rx="12" fill="#fff" stroke="#0b0e26" stroke-width="4"/>'
         '<circle cx="0" cy="18" r="20" fill="#5FB4FF" stroke="#0b0e26" stroke-width="4"/>'
         '<rect x="-5" y="-30" width="10" height="45" fill="#5FB4FF"/>'
         + gros(32, -40, texte, 30, CYAN, "start"))
    return groupe(g, x, y, max(0.01, k))


def lampe(x, y, angle, eclaire):
    """Lampe de poche tenue au-dessus du sol, penchée de « angle » degrés, avec la tache de lumière au sol."""
    a = math.radians(angle)
    sol = 540
    d = (sol - y) / max(0.2, math.cos(a))
    cx = x + math.sin(a) * (sol - y)
    largeur = 46 / max(0.25, math.cos(a))
    lum = max(0.25, math.cos(a))
    c = (f'<path d="M{x:.1f} {y:.1f} L {cx - largeur:.1f} {sol} L {cx + largeur:.1f} {sol} Z" fill="#FFE68A" opacity="{0.22 * eclaire:.2f}"/>'
         f'<ellipse cx="{cx:.1f}" cy="{sol}" rx="{largeur:.1f}" ry="14" fill="#FFE68A" opacity="{lum * eclaire:.2f}"/>')
    c += (f'<g transform="translate({x},{y}) rotate({-angle})">'
          '<rect x="-14" y="-70" width="28" height="64" rx="6" fill="#3b4258"/>'
          '<path d="M-20 -8 L 20 -8 L 14 6 L -14 6 Z" fill="#59617e"/>'
          '<rect x="-6" y="-56" width="12" height="10" rx="3" fill="#ff6a5a"/></g>')
    return c


def grande_ourse(x, y, e=1.0):
    pts = [(0, 0), (40, 6), (78, 2), (112, 16), (122, 52), (166, 58), (176, 20)]
    l = " ".join(f"{x + px * e:.1f},{y + py * e:.1f}" for px, py in pts)
    c = f'<polyline points="{l}" fill="none" stroke="#9fb4ff" stroke-width="1.5" stroke-opacity="0.6"/>'
    c += "".join(f'<circle cx="{x + px * e:.1f}" cy="{y + py * e:.1f}" r="3.2" fill="#fff"/>' for px, py in pts)
    return c


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """Accroche : « Aujourd'hui, la Terre passe au plus près du Soleil. Et pourtant, tu grelottes. »"""
    cut = D * 0.48
    if s < cut:
        c = espace_soleil_terre(s, prog(s, 0, cut), zoom_coup(s, 0.02, 0.08) * mix(1.0, 1.08, prog(s, 0, cut)))
        c += etiq(300, 330, T["proche"], s, 0.25, JAUNE, 26) + eclat(s, 0.0, 160, 430, 90, JAUNE)
        return ouvrir("#0b0f2e", "#1d1446", 90, 1, s) + c + fin()
    u = s - cut
    c = sol_neige() + flocons(s, 70, 3, 55)
    c += grelotte(240, 566, 1.15, s)
    c += thermometre(395, 420, "-3 °C", pop(u, 0.45, 0.3))
    c = camera(c, zoom_coup(u, 0.0, 0.08), 270, 480)
    return ouvrir("#22305e", "#4a5d92", 30, 2, s) + c + fin()


def p2(s, D):
    """« 5 millions de km de moins, sur 147 millions : ça ne change presque rien. »"""
    c = ""
    y1, y2 = 330, 430
    for k, (y, lab, km, lon, t0) in enumerate(((y1, T["jan"], T["km147"], 290, 0.0), (y2, T["juil"], T["km152"], 300, 0.5))):
        a = sortie(prog(s, t0, t0 + 0.8))
        c += soleil(48, y, 22, s) if a > 0 else ""
        c += f'<rect x="78" y="{y - 9}" width="{lon * a:.1f}" height="18" rx="9" fill="{JAUNE if k == 0 else CYAN}"/>'
        c += terre(88 + lon * a, y, 20, rot=s * 20) if a > 0 else ""
        c += etiq(90, y - 28, lab, s, t0 + 0.2, "#fff", 18).replace('text-anchor="middle"', 'text-anchor="start"')
        c += etiq(240, y + 42, km, s, t0 + 0.6, JAUNE if k == 0 else CYAN, 22)
    # l'écart minuscule entouré, puis « à peine 3 % »
    t3 = D * 0.55
    c += anneau(388, 380, s, t3, 40)
    c += groupe(gros(0, 0, T["pct"], 46, "#fff"), 270, 545, pop(s, t3 + 0.25, 0.4))
    c += eclat(s, t3 + 0.25, 270, 530, 120)
    c += mascotte(70, 940, 0.45, s, regard=(1, -1), humeur="normal")
    return ouvrir("#0b0f2e", "#1d1446", 70, 3, s) + c + fin()


def p3(s, D):
    """« L'hiver vient de l'inclinaison de la Terre : en janvier, chez nous, le Soleil reste bas. »"""
    cut = D * 0.45
    if s < cut:
        # la Terre penchée de 23° sous des rayons parallèles venus de la gauche : chez nous, ils arrivent de biais
        c = "".join(f'<line x1="0" y1="{y}" x2="{220 + 40 * math.sin((y - 300) / 80):.0f}" y2="{y}" stroke="{JAUNE}" '
                    f'stroke-width="3" opacity="0.7" stroke-dasharray="14 10" stroke-dashoffset="{-s * 60:.0f}"/>' for y in range(300, 560, 32))
        inc = 23 * sortie(prog(s, 0.0, 0.8))
        c += groupe(terre(0, 0, 110, rot=s * 25) +
                    '<line x1="0" y1="-150" x2="0" y2="150" stroke="#fff" stroke-width="4" stroke-dasharray="8 6"/>',
                    330, 430, 1.0, inc)
        # repère « toi » sur l'hémisphère nord
        ang = math.radians(-90 + inc - 48)
        px, py = 330 + 110 * math.cos(ang + math.pi / 2 - math.pi / 2), 430 + 110 * math.sin(ang)
        c += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="8" fill="{ROUGE}" stroke="#fff" stroke-width="3"/>'
        c += etiq(px - 30, py - 26, T["toi"], s, 0.9, "#fff", 18)
        c += etiq(330, 585, "23°", s, 1.0, JAUNE, 26)
        return ouvrir("#0b0f2e", "#1d1446", 60, 4, s) + c + fin()
    u = s - cut
    # la lampe de poche : droite (tache petite et forte) puis penchée (grande et pâle)
    ang = 55 * doux(prog(u, D * 0.18, D * 0.38))
    c = '<rect x="0" y="540" width="540" height="420" fill="#2a3150"/>'
    c += lampe(270, 320, ang, 1.0)
    lab = T["droit"] if ang < 25 else T["biais"]
    c += groupe(gros(0, 0, lab, 34, JAUNE), 270, 300, 1.0)
    c += etiq(270, 600, T["meme"] + " · " + T["etale"], s, cut + D * 0.42, "#fff", 26) if ang > 40 else ""
    c = camera(c, zoom_coup(u, 0.0, 0.07), 270, 480)
    return ouvrir("#1a1f3a", "#141830", 0, 5, s) + c + fin()


def p4(s, D):
    """Relance : « Mais ce froid a un cadeau : cette nuit, jusqu'à 100 étoiles filantes par heure. Les Quadrantides. »"""
    c = pluie(s, debut=-0.5, par_s=2.5 + 6 * prog(s, 0, D * 0.6), graine=11, radiant=(300, 120), zone=(0, 120, W, 520))
    c += paysage_nuit()
    n = int(100 * sortie(prog(s, D * 0.25, D * 0.7)))
    k = pop(s, D * 0.25, 0.35)
    c += groupe(gros(0, 0, f"{n}", 76, "#fff") + gros(0, 40, T["parh"], 26, CYAN), 270, 400, max(0.01, k) * zoom_coup(s, D * 0.7, 0.12))
    c += eclat(s, D * 0.7, 270, 380, 130, CYAN)
    c += mascotte(110, 935, 0.42, s, regard=(1, -1), humeur="surpris")
    return ouvrir("#05071a", "#14123a", 160, 6, s) + c + fin()


def p5(s, D):
    """« Le pic ne dure que quelques heures : sors avant l'aube, et regarde vers le nord-est. »"""
    c = pluie(s, debut=-1, par_s=3.0, graine=12, radiant=(330, 200), zone=(120, 150, W, 520))
    c += paysage_nuit()
    t1, t2 = D * 0.32, D * 0.6
    if s < t2:
        c += groupe(horloge(0, 0, 62, 5, 0), 270, 380, pop(s, 0.05, 0.35))
        c += etiq(270, 480, T["aube"], s, 0.3, JAUNE, 28)
    else:
        u = s - t2
        c += grande_ourse(80, 210, 1.1)
        c += etiq(170, 190, T["ourse"], s, t2 + 0.1, "#9fb4ff", 16)
        c += f'<circle cx="330" cy="200" r="{12 + 3 * math.sin(s * 6):.1f}" fill="none" stroke="{ORANGE}" stroke-width="3"/>'
        c += groupe(fleche(140, 470, 300, 250, ORANGE, 6), 0, 0, 1.0, opacite=pop(u, 0.0, 0.3))
        c += etiq(200, 505, T["ne"], s, t2 + 0.25, ORANGE, 30)
    c += mascotte(110, 935, 0.42, s, regard=(1, -1), humeur="content")
    return ouvrir("#05071a", "#14123a", 160, 7, s) + c + fin()


def p6(s, D):
    """Chute et boucle : « …rappelle-toi : tu n'as jamais été aussi près du Soleil. » puis bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    cut = Dv * 0.5
    if s < cut:
        c = pluie(s, debut=-1, par_s=4.0, graine=13, radiant=(300, 120), zone=(0, 120, W, 500))
        c += sol_neige() + flocons(s, 40, 8, 40, (0, 560))
        c += grelotte(240, 566, 1.15, s, regard=(0.3, -1))
        c += bulle(360, 300, T["brr"], pop(s, 0.3, 0.3))
        return ouvrir("#05071a", "#1c2350", 120, 8, s) + c + fin()
    u = s - cut
    # retour à l'image du début : la Terre collée au Soleil (la boucle passe inaperçue)
    c = espace_soleil_terre(s, 0.5 + 0.5 * prog(u, 0, Dv - cut), mix(1.35, 1.0, sortie(prog(u, 0, 0.9))))
    if s < Dv:
        c += groupe(gros(0, 0, T["jamais"], 34, JAUNE), 300, 560, pop(u, 0.5, 0.4))
    c += eclat(s, cut + 0.5, 300, 545, 150, JAUNE)
    c, Dv = avec_bandeau(c, s, D)
    return ouvrir("#0b0f2e", "#1d1446", 90, 1, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
