# Plans de la vidéo « Cléopâtre est plus proche de nous que des pyramides » (15/12/2026), grille qualité v2.
# Exécuté par projets/cleopatre-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : une frise du temps À L'ÉCHELLE (2560 av. J.-C. → 2026) où Cléopâtre tombe plus près de nous que de la
# pyramide, puis la chute : au moment de la construction, des mammouths vivaient encore (île Wrangel).
# Faits : grande pyramide achevée vers 2560 av. J.-C. ; Cléopâtre née en 69 av. J.-C. (≈ 2 491 ans plus tard) ;
# de sa naissance à 2026 : ≈ 2 094 ans ; derniers mammouths laineux sur l'île Wrangel jusque vers 2000 av. J.-C.
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

SABLE = "#E8B864"
SABLE_F = "#C98F3E"
OR = "#F2C14E"

T = {
    "en": {"pyr": "Great Pyramid", "cleo": "Cleopatra", "nous": "us", "d_pyr": "≈ 2560 BC", "d_cleo": "69 BC", "d_nous": "2026",
           "a2500": "≈ 2,500 years", "a2100": "≈ 2,100 years", "vieille": "older for her", "wrangel": "Wrangel Island",
           "mammouths": "still mammoths!", "meme": "same time", "sib": "Siberia",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"pyr": "grande pyramide", "cleo": "Cléopâtre", "nous": "nous", "d_pyr": "≈ 2560 av. J.-C.", "d_cleo": "69 av. J.-C.", "d_nous": "2026",
           "a2500": "≈ 2 500 ans", "a2100": "≈ 2 100 ans", "vieille": "plus vieille pour elle", "wrangel": "île Wrangel",
           "mammouths": "encore des mammouths !", "meme": "même époque", "sib": "Sibérie",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


def xan(annee):
    """Position sur la frise (à l'échelle) : -2560 → 50, 2026 → 490."""
    return 50 + (annee + 2560) / 4586 * 440


# ----------------------------------------------------------------------------- dessins
def pyramide(x, y, l, fait=1.0, soleil_g=True):
    """Grande pyramide (base centrée en x, y), construite jusqu'à « fait » (0 → 1) en assises."""
    h = l * 0.64
    c = ""
    n = 14
    for k in range(int(n * fait + 0.999)):
        f0, f1 = k / n, min(fait, (k + 1) / n)
        y0, y1 = y - h * f0, y - h * f1
        a0, a1 = l / 2 * (1 - f0), l / 2 * (1 - f1)
        c += (f'<path d="M{x - a0:.1f} {y0:.1f} L {x - a1:.1f} {y1:.1f} L {x:.1f} {y1:.1f} L {x:.1f} {y0:.1f} Z" fill="{SABLE}"/>'
              f'<path d="M{x:.1f} {y0:.1f} L {x:.1f} {y1:.1f} L {x + a1:.1f} {y1:.1f} L {x + a0:.1f} {y0:.1f} Z" fill="{SABLE_F}"/>'
              f'<line x1="{x - a0:.1f}" y1="{y0:.1f}" x2="{x + a0:.1f}" y2="{y0:.1f}" stroke="#a8732e" stroke-width="0.8" opacity="0.5"/>')
    return c


def cleopatre(x, y, e=1.0, s=0.0, sens=1):
    """Reine égyptienne stylisée (dessin original, de profil vers la droite) : (x, y) = pieds."""
    b = 1.5 * math.sin(s * 3)
    c = (f'<path d="M-26 0 Q -22 -70 -14 -110 L 14 -110 Q 22 -70 26 0 Z" fill="#f4f1e8"/>'
         f'<path d="M-14 -110 L 14 -110 L 18 -96 L -18 -96 Z" fill="{OR}"/>'
         f'<rect x="-5" y="-126" width="10" height="18" fill="#c68a5a"/>'
         f'<circle cx="2" cy="-146" r="20" fill="#c68a5a"/>'
         f'<path d="M-22 -150 Q -20 -172 2 -172 Q 22 -170 20 -152 L 12 -150 L 12 -140 L -2 -138 L -6 -118 L -24 -118 Z" fill="#141018"/>'
         f'<rect x="-22" y="-162" width="42" height="5" rx="2" fill="{OR}"/>'
         f'<path d="M18 -166 q 6 -6 2 -12" stroke="{OR}" stroke-width="3" fill="none"/>'
         f'<circle cx="12" cy="-148" r="2.6" fill="#141018"/>'
         f'<path d="M12 -148 l 7 -1" stroke="#141018" stroke-width="1.6"/>'
         f'<circle cx="-4" cy="-132" r="3" fill="{OR}"/>'
         f'<path d="M-24 -100 Q -4 -92 24 -100" stroke="{OR}" stroke-width="4" fill="none"/>')
    return groupe(f'<g transform="scale({sens},1)">{c}</g>', x, y + b, e)


def telephone(x, y, e=1.0):
    return groupe('<rect x="-22" y="-40" width="44" height="80" rx="9" fill="#11131f" stroke="#c9cfdd" stroke-width="2.5"/>'
                  '<rect x="-17" y="-32" width="34" height="60" rx="3" fill="#3D7BFF"/>'
                  '<circle cx="0" cy="33" r="3" fill="#c9cfdd"/>', x, y, e)


def mammouth(x, y, e=1.0, s=0.0, sens=1):
    """Mammouth laineux (dessin original) vu de côté, (x, y) = sol sous les pattes. sens = 1 regarde à droite."""
    pas = math.sin(s * 4)
    c = ""
    for k, dx in enumerate((-46, -24, 22, 44)):
        dd = (3 * pas if k % 2 else -3 * pas)
        c += f'<rect x="{dx - 9 + dd:.1f}" y="-46" width="18" height="46" rx="7" fill="#5a3a22"/>'
    c += '<ellipse cx="0" cy="-70" rx="66" ry="44" fill="#7a4e2c"/>'
    c += '<path d="M-66 -70 Q -70 -40 -56 -30 M-40 -32 Q -36 -22 -30 -30 M30 -30 Q 36 -22 44 -32" stroke="#5a3a22" stroke-width="5" fill="none"/>'
    c += '<ellipse cx="54" cy="-92" rx="30" ry="30" fill="#7a4e2c"/><ellipse cx="44" cy="-118" rx="18" ry="12" fill="#7a4e2c"/>'
    c += '<path d="M78 -84 Q 98 -60 86 -24 Q 84 -14 92 -12" stroke="#6a4326" stroke-width="13" fill="none" stroke-linecap="round"/>'
    c += '<path d="M70 -70 Q 108 -64 112 -92" stroke="#f4ecd6" stroke-width="7" fill="none" stroke-linecap="round"/>'
    c += '<circle cx="64" cy="-98" r="3.5" fill="#111"/>'
    c += '<path d="M-60 -100 Q -50 -118 -30 -112 M-10 -114 Q 6 -122 20 -112" stroke="#8d5d36" stroke-width="5" fill="none" stroke-linecap="round"/>'
    return groupe(f'<g transform="scale({sens},1)">{c}</g>', x, y, e)


def desert(y=600):
    return (f'<path d="M0 {y} Q 140 {y - 24} 300 {y - 6} T {W} {y - 14} L {W} {H} L 0 {H} Z" fill="{SABLE}"/>'
            f'<path d="M0 {y + 30} Q 180 {y + 10} 360 {y + 28} T {W} {y + 20} L {W} {H} L 0 {H} Z" fill="{SABLE_F}" opacity="0.6"/>')


def neige_sol(y=600):
    return (f'<path d="M0 {y} Q 150 {y - 30} 300 {y - 8} T {W} {y - 18} L {W} {H} L 0 {H} Z" fill="#eef4ff"/>'
            f'<path d="M0 {y + 40} Q 200 {y + 20} 380 {y + 38} T {W} {y + 30} L {W} {H} L 0 {H} Z" fill="#cddcf2"/>')


def frise(s, t0, y=470, montre=(1, 1, 1)):
    """Frise à l'échelle avec les 3 repères."""
    a = sortie(prog(s, t0, t0 + 0.5))
    c = f'<line x1="40" y1="{y}" x2="{mix(40, 500, a):.1f}" y2="{y}" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
    for k in range(-2500, 2001, 500):
        if xan(k) < mix(40, 500, a):
            c += f'<line x1="{xan(k):.1f}" y1="{y - 6}" x2="{xan(k):.1f}" y2="{y + 6}" stroke="#ffffff88" stroke-width="2"/>'
    return c


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """« Cléopâtre a vécu plus près de nous que de la construction de la grande pyramide. »"""
    c = desert(610)
    c += f'<circle cx="420" cy="330" r="60" fill="#FFB020" opacity="0.25" filter="url(#lueur)"/>'
    xp, xc, xn = xan(-2560), xan(-69), xan(2026)
    c += groupe(pyramide(0, 0, 170), xp + 45, 575, pop(s, 0.0, 0.35))
    c += groupe(cleopatre(0, 0, 1.0, s), xc, 575, pop(s, D * 0.12, 0.35))
    c += groupe(telephone(0, 0, 1.1), xn - 30, 530, pop(s, D * 0.3, 0.35))
    c += etiq(xp + 45, 400 + 0, T["pyr"], s, 0.2, "#fff", 15) + etiq(xc, 375, T["cleo"], s, D * 0.15, "#fff", 15) + etiq(xn - 30, 470, T["nous"], s, D * 0.33, "#fff", 15)
    # deux flèches : la longue (pyramide → Cléopâtre) et la courte (Cléopâtre → nous)
    k1 = sortie(prog(s, D * 0.45, D * 0.7))
    k2 = sortie(prog(s, D * 0.6, D * 0.85))
    if k1 > 0:
        c += f'<line x1="{xp + 45}" y1="340" x2="{mix(xp + 45, xc - 8, k1):.1f}" y2="340" stroke="{ORANGE}" stroke-width="7" stroke-linecap="round"/>'
    if k2 > 0:
        c += f'<line x1="{xc + 8}" y1="340" x2="{mix(xc + 8, xn - 30, k2):.1f}" y2="340" stroke="{CYAN}" stroke-width="7" stroke-linecap="round"/>'
    c += etiq(xc - 10, 345, "&gt;" if False else "", s, D * 0.8)
    c += groupe(gros(0, 0, "&gt;", 64, ORANGE), xc, 318, pop(s, D * 0.82, 0.35))
    c += eclat(s, D * 0.82, xc, 300, 70, ORANGE)
    return ouvrir("#3a2a6a", "#d9895a", 10, 1, s) + camera(c, mix(1.1, 1.0, sortie(prog(s, 0, D))), 270, 480) + fin()


def p2(s, D):
    """« La grande pyramide a été achevée vers 2560 avant notre ère. »"""
    fait = sortie(prog(s, 0, D * 0.75))
    c = desert(600) + f'<circle cx="110" cy="320" r="46" fill="#FFD27A"/><circle cx="110" cy="320" r="80" fill="#FFB020" opacity="0.3" filter="url(#lueur)"/>'
    c += pyramide(280, 590, 330, fait)
    # petits blocs qui montent
    r = random.Random(3)
    for i in range(6):
        u = (s * 0.7 + i / 6) % 1
        hh = 330 * 0.64 * fait
        c += f'<rect x="{mix(120 + i * 8, 260, u):.1f}" y="{mix(588, 590 - hh, u) - 10:.1f}" width="12" height="9" fill="#d8a456" opacity="{1 - u * 0.5:.2f}"/>' if fait < 0.98 else ""
    c += groupe('<rect x="-150" y="-34" width="300" height="64" rx="16" fill="#0b0e26" opacity="0.8"/>' + gros(0, 12, T["d_pyr"], 32, JAUNE),
                270, 300, pop(s, D * 0.35, 0.4))
    return ouvrir("#3a2a6a", "#e39a5c", 0, 2, s) + camera(c, mix(1.0, 1.08, prog(s, 0, D)), 280, 500) + fin()


def p3(s, D):
    """« Cléopâtre est née presque 2 500 ans plus tard. Entre elle et nous ? Environ 2 100 ans. »"""
    y = 470
    xp, xc, xn = xan(-2560), xan(-69), xan(2026)
    c = frise(s, 0.0, y)
    c += groupe(pyramide(0, 0, 70), xp + 10, y - 14, pop(s, 0.15, 0.3)) + etiq(xp + 10, y + 34, T["d_pyr"], s, 0.25, "#aab3d6", 13)
    cut = D * 0.48
    k1 = sortie(prog(s, 0.35, cut * 0.9))
    c += f'<rect x="{xp:.1f}" y="{y - 120}" width="{(xc - xp) * k1:.1f}" height="16" rx="8" fill="{ORANGE}"/>'
    if k1 > 0.5:
        c += etiq((xp + xc) / 2, y - 132, T["a2500"], s, cut * 0.5, ORANGE, 22)
    c += groupe(cleopatre(0, 0, 0.42, s), xc, y - 8, pop(s, cut * 0.75, 0.3)) + etiq(xc, y + 34, T["d_cleo"], s, cut * 0.8, "#aab3d6", 13)
    k2 = sortie(prog(s, cut + 0.3, D * 0.9))
    c += f'<rect x="{xc:.1f}" y="{y - 160}" width="{(xn - xc) * k2:.1f}" height="16" rx="8" fill="{CYAN}"/>'
    if k2 > 0.5:
        c += etiq((xc + xn) / 2, y - 172, T["a2100"], s, cut + D * 0.25, CYAN, 22)
    c += groupe(telephone(0, 0, 0.5), xn - 12, y - 24, pop(s, cut + 0.2, 0.3)) + etiq(xn - 12, y + 34, T["d_nous"], s, cut + 0.3, "#aab3d6", 13)
    return ouvrir("#151a44", "#2a1f55", 30, 3, s) + c + fin()


def p4(s, D):
    """« Pour elle, la pyramide était déjà plus vieille qu'elle ne l'est pour nous. »"""
    c = desert(610) + pyramide(200, 600, 290)
    c += f'<path d="M150 470 L 160 500 M245 430 L 250 470" stroke="#a8732e" stroke-width="2"/>'   # quelques fissures
    c += cleopatre(420, 600, 0.95, s, -1)
    c += groupe(bulle(0, 0, "4 500 ?" if False else "😮", 1.0, "#fff", 26), 400, 360, 0)
    # deux barres comparées
    k = sortie(prog(s, D * 0.25, D * 0.65))
    yb = 320
    c += f'<rect x="70" y="{yb}" width="{230 * k:.1f}" height="18" rx="9" fill="{ORANGE}"/>'
    c += f'<rect x="70" y="{yb + 30}" width="{194 * k:.1f}" height="18" rx="9" fill="{CYAN}"/>'
    if k > 0.6:
        c += etiquette(70 + 230 * k + 10, yb + 15, T["a2500"], ORANGE, 15, "start")
        c += etiquette(70 + 194 * k + 10, yb + 45, T["a2100"], CYAN, 15, "start")
    c += groupe(gros(0, 0, T["vieille"], 30, JAUNE), 270, 290 - 10, pop(s, D * 0.6, 0.35))
    return ouvrir("#3a2a6a", "#d9895a", 0, 4, s) + camera(c, mix(1.0, 1.06, prog(s, 0, D)), 270, 480) + fin()


def p5(s, D):
    """« Et quand les Égyptiens ont bâti la grande pyramide… » : la caméra monte vers le nord."""
    m = doux(prog(s, D * 0.45, D))
    c = desert(600) + pyramide(270, 590, 300, 0.7 + 0.3 * prog(s, 0, D * 0.5))
    # ouvriers (petits points) qui tirent un bloc
    for i in range(5):
        x = 120 + i * 12 + 30 * prog(s, 0, D)
        c += f'<circle cx="{x:.1f}" cy="{585 - 6 * abs(math.sin(s * 6 + i)):.1f}" r="4" fill="#3a2a2a"/>'
    c += f'<rect x="{180 + 30 * prog(s, 0, D):.1f}" y="572" width="22" height="16" fill="#d8a456"/>'
    # la vue monte vers le nord : le désert descend et s'efface, la neige arrive d'en haut
    sc = f'<g transform="translate(0,{m * 260:.1f})" opacity="{1 - m:.3f}">{c}</g>'
    if m > 0:
        sc += (f'<g transform="translate(0,{-260 + m * 260:.1f})" opacity="{m:.3f}">' + neige_sol(600)
               + f'<rect x="0" y="640" width="{W}" height="400" fill="#1d3a66"/></g>')
        sc += neige_profonde(s, densite=0.6 * m, zone_y=(0, 640))
    return ouvrir(mix_hex("#3a2a6a", "#0e1f3d", m), mix_hex("#d9895a", "#5e7fae", m), int(40 * m), 5, s) + sc + fin()


def mix_hex(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(mix(x, y, t)):02x}" for x, y in zip(a, b))


def p6(s, D):
    """« … il restait encore des mammouths, sur une île au nord de la Sibérie. » puis bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    c = neige_sol(600) + f'<rect x="0" y="640" width="{W}" height="400" fill="#1d3a66"/>'
    c += neige_profonde(s, densite=0.6, zone_y=(0, 640))
    c += mammouth(mix(170, 230, prog(s, 0, Dv)), 600, 1.25, s)
    c += etiq(160, 320, T["wrangel"] + " · " + T["sib"], s, 0.3, CYAN, 18)
    c += groupe(gros(0, 0, T["mammouths"], 34 if LANGUE == "fr" else 40, JAUNE), 270, 290 - 20, pop(s, Dv * 0.3, 0.4))
    # incrustation : la pyramide en même temps (même époque)
    k = pop(s, Dv * 0.55, 0.35)
    enc = ('<rect x="-62" y="-60" width="124" height="104" rx="12" fill="#3a2a6a" stroke="#fff" stroke-width="3"/>'
           + desert(0).replace(f"L {W} {H} L 0 {H}", "L 60 40 L -60 40").replace("M0 0", "M-60 0") + pyramide(0, 20, 80)
           + etiq(0, 62, T["meme"], s, Dv * 0.6, "#fff", 14))
    c += groupe(f'<clipPath id="enc"><rect x="-62" y="-60" width="124" height="130" rx="12"/></clipPath>'
                '<rect x="-62" y="-60" width="124" height="104" rx="12" fill="#d9895a" stroke="#fff" stroke-width="3"/>'
                + pyramide(0, 40, 90) + f'<rect x="-62" y="40" width="124" height="4" fill="{SABLE}"/>', 400, 400, k)
    c += fondu_fin(etiq(400, 470, T["meme"], s, Dv * 0.62, "#fff", 15), s, Dv)
    c += eclat(s, Dv * 0.3, 270, 260, 120, JAUNE)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#0e1f3d", "#5e7fae", 30, 6, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
