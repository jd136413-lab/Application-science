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
def projette(wx, wy, wz, recul=1000.0):
    """Point 3D (unités de scène, z = profondeur) → position à l'écran et facteur de taille."""
    k = recul / (recul + wz)
    return 270 + (wx - 270) * k, 480 + (wy - 480) * k, k


SOL = (-30.0, 430.0)          # Soleil (à gauche, en partie hors de l'écran)
R_ORB, INCL_ORB = 330.0, 16.0  # rayon de l'orbite, inclinaison de la vue


def orbite(theta):
    t = math.radians(theta)
    wx = SOL[0] + R_ORB * math.cos(t)
    wy = SOL[1] + R_ORB * math.sin(t) * math.sin(math.radians(INCL_ORB))
    wz = -R_ORB * math.sin(t) * math.cos(math.radians(INCL_ORB))
    return wx, wy, wz


def espace_soleil_terre(s, avance=0.0, zoom=1.0):
    """Le Soleil géant (3D) à gauche, la Terre (3D) qui arrive au plus près sur son orbite en perspective :
    image d'accroche et de fin."""
    def trace(a0, a1):
        pts = [projette(*orbite(a)) for a in range(a0, a1 + 1, 3)]
        return (f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)}" fill="none" stroke="#fff" '
                f'stroke-opacity="0.38" stroke-width="2.5" stroke-dasharray="7 9" stroke-dashoffset="{-s * 14:.1f}"/>')
    c = trace(-180, 0)                                   # moitié de l'orbite derrière le Soleil
    c += soleil3d(SOL[0], SOL[1], 185, s, reflet=0.75)
    c += trace(0, 180)                                   # moitié devant
    th = mix(-25, 32, avance)
    wx, wy, wz = orbite(th)
    ex, ey, k = projette(wx, wy, wz)
    # la lumière vient du Soleil : direction Terre → Soleil
    lx, ly, lz = SOL[0] - wx, SOL[1] - wy, 0 - wz
    c += terre3d(ex, ey, 40 * k, s, tourne=18, depart=60, lumiere=(lx, ly, lz), nuages=0.7, villes=1.0)
    c += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{(58 + 4 * math.sin(s * 5)) * k:.1f}" fill="none" stroke="{JAUNE}" stroke-width="3"/>'
    return camera(c, zoom, 200, 430)


def sol_neige(teinte="#b9c7ea"):
    """Neige bleutée (assez sombre pour que les sous-titres blancs restent lisibles)."""
    return (f'<path d="M0 560 Q 120 540 250 556 T 540 548 L 540 960 L 0 960 Z" fill="{teinte}"/>'
            '<path d="M0 590 Q 140 575 300 588 T 540 580 L 540 960 L 0 960 Z" fill="#7d90c4"/>')


def voie_lactee(s, dy=0.0):
    """Bande laiteuse en diagonale : nuages très doux + poussière d'étoiles (positions fixes)."""
    r = random.Random(42)
    c = ""
    for i in range(9):
        t = i / 8
        x, y = mix(-40, 600, t), mix(520, 40, t) + dy * 0.3
        c += (f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r.uniform(70, 110):.0f}" ry="{r.uniform(30, 50):.0f}" '
              f'transform="rotate(-37 {x:.0f} {y:.0f})" fill="{"#6c5ca8" if i % 2 else "#4b6bb0"}" opacity="0.16" filter="url(#lueur)"/>')
    for i in range(160):
        t = r.random()
        x, y = mix(-40, 600, t) + r.gauss(0, 34), mix(520, 40, t) + r.gauss(0, 30) + dy * 0.3
        c += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r.uniform(0.5, 1.3):.1f}" fill="#fff" opacity="{0.3 + 0.4 * abs(math.sin(s * 2 + i)):.2f}"/>'
    return c


def montagnes(dy=0.0):
    """Deux plans de montagnes : le plus loin bouge moins (parallaxe quand la caméra monte)."""
    return (f'<path d="M0 {540 + dy * 0.5:.1f} L 70 {505 + dy * 0.5:.1f} L 150 {530 + dy * 0.5:.1f} L 240 {490 + dy * 0.5:.1f} '
            f'L 330 {525 + dy * 0.5:.1f} L 420 {498 + dy * 0.5:.1f} L 540 {528 + dy * 0.5:.1f} L 540 960 L 0 960 Z" fill="#161a3c"/>'
            f'<path d="M0 {580 + dy:.1f} L 60 {560 + dy:.1f} L 110 {572 + dy:.1f} L 170 {548 + dy:.1f} L 230 {566 + dy:.1f} '
            f'L 300 {552 + dy:.1f} L 360 {570 + dy:.1f} L 430 {556 + dy:.1f} L 540 {574 + dy:.1f} L 540 960 L 0 960 Z" fill="#070916"/>')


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
    c = neige_profonde(s, 3, couches=(0,)) + sol_neige() + neige_profonde(s, 3, couches=(1,), zone_y=(0, 700))
    c += grelotte(240, 566, 1.15, s) + souffle(240, 566, 1.15, s)
    c += thermometre(395, 420, "-3 °C", pop(u, 0.45, 0.3))
    c += neige_profonde(s, 3, couches=(2,))
    c = camera(c, zoom_coup(u, 0.0, 0.08), 270, 480)
    return ouvrir("#22305e", "#4a5d92", 30, 2, s) + c + fin()


def p2(s, D):
    """« 5 millions de km de moins, sur 147 millions : ça ne change presque rien. »"""
    c = ""
    y1, y2 = 320, 450
    for k, (y, lab, km, lon, t0) in enumerate(((y1, T["jan"], T["km147"], 290, 0.0), (y2, T["juil"], T["km152"], 300, 0.5))):
        a = sortie(prog(s, t0, t0 + 0.8))
        c += soleil3d(52, y, 30, s, couronne=0.8) if a > 0 else ""
        c += f'<rect x="86" y="{y - 9}" width="{lon * a:.1f}" height="18" rx="9" fill="{JAUNE if k == 0 else CYAN}"/>'
        c += terre3d(96 + lon * a, y, 26, s, tourne=25, depart=k * 90, lumiere=(-1, 0, -0.35), nuages=0.6, villes=0.6) if a > 0 else ""
        c += etiq(96, y - 34, lab, s, t0 + 0.2, "#fff", 20).replace('text-anchor="middle"', 'text-anchor="start"')
        c += etiq(240, y + 50, km, s, t0 + 0.6, JAUNE if k == 0 else CYAN, 24)
    # l'écart minuscule entouré, puis « à peine 3 % »
    t3 = D * 0.55
    c += anneau(391, 385, s, t3, 80)
    c += groupe(gros(0, 0, T["pct"], 46, "#fff"), 270, 545, pop(s, t3 + 0.25, 0.4))
    c += eclat(s, t3 + 0.25, 270, 530, 120)
    c += mascotte(62, 650, 0.5, s, regard=(1, -1), humeur="normal")
    return ouvrir("#0b0f2e", "#1d1446", 70, 3, s) + c + fin()


def p3(s, D):
    """« L'hiver vient de l'inclinaison de la Terre : en janvier, chez nous, le Soleil reste bas. »"""
    cut = D * 0.45
    if s < cut:
        # la Terre penchée de 23° sous des rayons parallèles venus de la gauche : chez nous, ils arrivent de biais
        c = "".join(f'<line x1="0" y1="{y}" x2="{220 + 40 * math.sin((y - 300) / 80):.0f}" y2="{y}" stroke="{JAUNE}" '
                    f'stroke-width="3" opacity="0.7" stroke-dasharray="14 10" stroke-dashoffset="{-s * 60:.0f}"/>' for y in range(300, 560, 32))
        inc = 23.4 * sortie(prog(s, 0.0, 0.8))
        R3 = _r3d()
        rot = R3.rot_z(inc) @ R3.rot_y(-20 + s * 10)
        cx, cy, r = 330, 430, 115
        c += terre3d(cx, cy, r, s, tourne=10, depart=-20, incl=inc, lumiere=(-1, 0, -0.12), nuages=0.6, villes=1.0)
        # axe des pôles : seulement les bouts qui dépassent de la sphère
        a = math.radians(inc)
        ux, uy = math.sin(a), -math.cos(a)
        for sg in (1, -1):
            c += (f'<line x1="{cx + sg * ux * r * 1.02:.1f}" y1="{cy + sg * uy * r * 1.02:.1f}" x2="{cx + sg * ux * r * 1.38:.1f}" '
                  f'y2="{cy + sg * uy * r * 1.38:.1f}" stroke="#fff" stroke-width="4" stroke-linecap="round"/>')
        c += etiq(cx + ux * r * 1.5, cy + uy * r * 1.5 - 8, "N", s, 0.3, "#fff", 18)
        # repère « toi » (latitude de la France), sur la face visible
        px, py, vis = point_sur_sphere(cx, cy, r, 46, 25, rot)
        if vis:
            c += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="8" fill="{ROUGE}" stroke="#fff" stroke-width="3"/>'
            c += etiq(px - 34, py - 22, T["toi"], s, 0.9, "#fff", 18)
        c += etiq(330, 600, "23°", s, 1.0, JAUNE, 26)
        return ouvrir("#0b0f2e", "#1d1446", 60, 4, s) + c + fin()
    u = s - cut
    # la lampe de poche : droite (tache petite et forte) puis penchée (grande et pâle)
    ang = 55 * doux(prog(u, D * 0.18, D * 0.38))
    c = '<rect x="0" y="540" width="540" height="420" fill="#2a3150"/>'
    c += lampe(270, 320, ang, 1.0)
    lab = T["droit"] if ang < 25 else T["biais"]
    c += groupe(gros(0, 0, lab, 34, JAUNE), 270, 300, 1.0)
    c += etiq(270, 240, T["meme"] + " · " + T["etale"], s, cut + D * 0.42, "#fff", 26) if ang > 40 else ""
    c = camera(c, zoom_coup(u, 0.0, 0.07), 270, 480)
    return ouvrir("#1a1f3a", "#141830", 0, 5, s) + c + fin()


def p4(s, D):
    """Relance : « Mais ce froid a un cadeau : cette nuit, jusqu'à 100 étoiles filantes par heure. Les Quadrantides. »"""
    dy = 60 * (1 - sortie(prog(s, 0, D)))          # la caméra se lève doucement vers le ciel
    c = voie_lactee(s, dy)
    c += pluie(s, debut=-2.0, par_s=2.5 + 6 * prog(s, 0, D * 0.6), graine=11, radiant=(300, 120), zone=(0, 120, W, 520))
    # un bolide (très grosse étoile filante) au moment où le compteur atteint 100
    tb = D * 0.7
    ub = (s - tb + 0.15) / 0.9
    if 0 < ub < 1:
        c += filante(120, 150, 32, 330, ub, 7.0, id_="bolide")
        hx = 120 + math.cos(math.radians(32)) * 330 * ub * 1.4
        hy = 150 + math.sin(math.radians(32)) * 330 * ub * 1.4
        fx_ajoute(reflets=[[hx, hy, 0.6 * math.sin(math.pi * ub), "#bfe6ff"]])
    c += montagnes(dy)
    n = int(100 * sortie(prog(s, D * 0.25, D * 0.7)))
    k = pop(s, D * 0.25, 0.35)
    c += groupe(gros(0, 0, f"{n}", 76, "#fff") + gros(0, 40, T["parh"], 26, CYAN), 270, 400, max(0.01, k) * zoom_coup(s, D * 0.7, 0.12))
    c += eclat(s, D * 0.7, 270, 380, 130, CYAN)
    c += mascotte(90, 568 + dy, 0.55, s, regard=(1, -1), humeur="surpris")
    return ouvrir("#05071a", "#14123a", 160, 6, s) + c + fin()


def p5(s, D):
    """« Le pic ne dure que quelques heures : sors avant l'aube, et regarde vers le nord-est. »"""
    c = voie_lactee(s, 0)
    c += pluie(s, debut=-1, par_s=3.0, graine=12, radiant=(330, 200), zone=(120, 150, W, 520))
    c += montagnes(0)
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
    c += mascotte(90, 568, 0.55, s, regard=(1, -1), humeur="content")
    return ouvrir("#05071a", "#14123a", 160, 7, s) + c + fin()


def p6(s, D):
    """Chute et boucle : « …rappelle-toi : tu n'as jamais été aussi près du Soleil. » puis bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    cut = Dv * 0.5
    if s < cut:
        c = pluie(s, debut=-1, par_s=4.0, graine=13, radiant=(300, 120), zone=(0, 120, W, 500))
        c += sol_neige() + neige_profonde(s, 8, densite=0.6, couches=(0, 1), zone_y=(0, 700))
        c += grelotte(240, 566, 1.15, s, regard=(0.3, -1)) + souffle(240, 566, 1.15, s)
        c += bulle(360, 300, T["brr"], pop(s, 0.3, 0.3))
        c += neige_profonde(s, 8, densite=0.6, couches=(2,))
        return ouvrir("#05071a", "#1c2350", 120, 8, s) + c + fin()
    u = s - cut
    # retour à l'image du début : la Terre collée au Soleil (la boucle passe inaperçue)
    c = espace_soleil_terre(s, 0.5 + 0.5 * prog(u, 0, Dv - cut), mix(1.35, 1.0, sortie(prog(u, 0, 0.9))))
    if s < Dv + 0.4:
        c += fondu_fin(groupe(gros(0, 0, T["jamais"], 34, JAUNE), 300, 560, pop(u, 0.5, 0.4)), s, Dv)
    c += eclat(s, cut + 0.5, 300, 545, 150, JAUNE)
    c, Dv = avec_bandeau(c, s, D)
    return ouvrir("#0b0f2e", "#1d1446", 90, 1, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
