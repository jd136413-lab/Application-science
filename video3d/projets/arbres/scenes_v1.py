# Plans de la vidéo « Plus d'arbres que d'étoiles » (11/12/2026), format 3 « pépite méconnue ».
# Exécuté par projets/arbres-<langue>/scenes.py, qui définit LANGUE ("en" ou "fr") avant.
# Idée de mise en scène : rendre « 3 000 milliards » palpable en COMPTANT, un arbre par seconde.
# Une frise du temps qui ne cesse de dézoomer (17 min → 12 jours → 32 ans → 13 000 ans → 90 000 ans), avec à
# chaque palier un repère du quotidien (pause café, calendrier, gâteau d'anniversaire, mammouth, Néandertal).
# Repère 540 × 960 (rendu 1080 × 1920). Zones sûres : titre d'accroche vers y = 135-270 (plans 1-2),
# sous-titres vers y = 595-690, rien d'important à x > 390 sous y = 420.
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())

VERT = "#3FCB6E"
VERT_F = "#1F8A4C"
CIEL_BLEU = "#8FB8FF"

T = {
    "en": {"etoiles": "STARS", "arbres": "TREES", "galaxie": "in our galaxy", "terre": "on Earth",
           "n_etoiles": "100–400 billion", "n_arbres": "≈ 3 trillion", "seconde": "1 tree = 1 second",
           "c1": "1,000", "c2": "1 million", "c3": "1 billion", "c4": "400 billion", "c5": "3 trillion",
           "d1": "17 min", "d2": "12 days", "d3": "32 years", "d4": "13,000 years", "d5": "&gt; 90,000 years",
           "u_arbres": "trees", "u_etoiles": "stars", "pause": "coffee break", "sans_dormir": "non-stop",
           "vie": "a lifetime", "mammouths": "mammoths", "neandertal": "Neanderthals", "par_etoile": "per star",
           "par_humain": "per person", "toi": "you",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"etoiles": "ÉTOILES", "arbres": "ARBRES", "galaxie": "dans notre galaxie", "terre": "sur Terre",
           "n_etoiles": "100 à 400 milliards", "n_arbres": "≈ 3 000 milliards", "seconde": "1 arbre = 1 seconde",
           "c1": "1 000", "c2": "1 million", "c3": "1 milliard", "c4": "400 milliards", "c5": "3 000 milliards",
           "d1": "17 min", "d2": "12 jours", "d3": "32 ans", "d4": "13 000 ans", "d5": "&gt; 90 000 ans",
           "u_arbres": "arbres", "u_etoiles": "étoiles", "pause": "pause café", "sans_dormir": "sans dormir",
           "vie": "une vie", "mammouths": "mammouths", "neandertal": "Néandertal", "par_etoile": "par étoile",
           "par_humain": "par humain", "toi": "toi",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


# ----------------------------------------------------------------------------- dessins de base
def fond_nuit(s, haut="#141a4a", bas="#2a1f55", etoiles=120, graine=1, dx=0.0):
    r = random.Random(graine)
    e = ""
    for i in range(etoiles):
        x, y, t = r.uniform(-20, W + 20), r.uniform(-20, H * 0.75), r.uniform(0.5, 1.8)
        sc = 0.55 + 0.45 * math.sin(s * r.uniform(1.5, 3.5) + i)
        e += f'<circle cx="{(x + dx * t) % (W + 40) - 20:.1f}" cy="{y:.1f}" r="{t:.1f}" fill="#fff" opacity="{0.2 + 0.6 * sc * t / 1.8:.2f}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>'
            f'<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{haut}"/>'
            f'<stop offset="1" stop-color="{bas}"/></linearGradient>'
            '<filter id="lueur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="12"/></filter>'
            '<filter id="flou" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>'
            '<filter id="ombre"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000" flood-opacity="0.7"/></filter>'
            f'</defs><rect width="{W}" height="{H}" fill="url(#g)"/>{e}')


def arbre(x, y, h, sorte=0, balance=0.0, teinte=0):
    """Arbre posé au point (x, y) (pied), hauteur h. sorte 0 = feuillu rond, 1 = sapin, 2 = feuillu haut."""
    v = ["#3FCB6E", "#34B562", "#4AD67A", "#2FA65A"][teinte % 4]
    vf = ["#22924F", "#1E7F45", "#2A9C56", "#1A7240"][teinte % 4]
    tr = f'<rect x="{-h * 0.06:.1f}" y="{-h * 0.36:.1f}" width="{h * 0.12:.1f}" height="{h * 0.36:.1f}" rx="{h * 0.03:.1f}" fill="#8a5a3b"/>'
    if sorte == 1:
        c = "".join(f'<path d="M{-h * w:.1f} {-h * b:.1f} L 0 {-h * t:.1f} L {h * w:.1f} {-h * b:.1f} Z" fill="{v if k % 2 else vf}"/>'
                    for k, (w, b, t) in enumerate(((0.36, 0.22, 0.62), (0.29, 0.45, 0.82), (0.21, 0.66, 1.0))))
    elif sorte == 2:
        c = (f'<ellipse cx="0" cy="{-h * 0.62:.1f}" rx="{h * 0.26:.1f}" ry="{h * 0.38:.1f}" fill="{vf}"/>'
             f'<ellipse cx="{-h * 0.05:.1f}" cy="{-h * 0.68:.1f}" rx="{h * 0.19:.1f}" ry="{h * 0.3:.1f}" fill="{v}"/>')
    else:
        c = (f'<circle cx="0" cy="{-h * 0.6:.1f}" r="{h * 0.34:.1f}" fill="{vf}"/>'
             f'<circle cx="{-h * 0.16:.1f}" cy="{-h * 0.52:.1f}" r="{h * 0.22:.1f}" fill="{vf}"/>'
             f'<circle cx="{h * 0.17:.1f}" cy="{-h * 0.5:.1f}" r="{h * 0.21:.1f}" fill="{vf}"/>'
             f'<circle cx="{-h * 0.05:.1f}" cy="{-h * 0.66:.1f}" r="{h * 0.25:.1f}" fill="{v}"/>'
             f'<circle cx="{h * 0.1:.1f}" cy="{-h * 0.74:.1f}" r="{h * 0.12:.1f}" fill="#7BE39B" opacity="0.6"/>')
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({balance:.2f})">{tr}{c}</g>'


def foret(s, y0, rangs=3, graine=2, densite=11, h0=60, couleurs_nuit=False, apparition=1.0):
    """Forêt en plusieurs rangs (le fond plus petit et plus sombre), qui ondule doucement au vent."""
    r = random.Random(graine)
    out = ""
    for k in range(rangs):
        n = densite + 3 * k
        hh = h0 * (0.55 + 0.25 * k)
        yy = y0 + 20 * k
        for i in range(n):
            x = (i + r.uniform(-0.3, 0.3)) * W / (n - 1)
            d = r.random()
            if d > apparition:
                continue
            b = 2.5 * math.sin(s * 1.6 + i * 0.7 + k)
            out += arbre(x, yy, hh * r.uniform(0.85, 1.15), r.choice((0, 0, 1, 2)), b, r.randint(0, 3))
        if k < rangs - 1:
            out += f'<rect x="0" y="{yy - 4}" width="{W}" height="{30}" fill="#0b1a2a" opacity="0.18"/>'
    return out


def etoile_forme(x, y, r, coul="#FFE38A", rot=0.0):
    pts = []
    for i in range(10):
        a = math.radians(-90 + rot + 36 * i)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{coul}"/>'


def galaxie(cx, cy, R, rot=0.0, graine=3, n=520, inclinaison=0.55):
    """Galaxie spirale vue en biais : bulbe lumineux + 2 bras de points (comme la Voie lactée)."""
    r = random.Random(graine)
    out = (f'<ellipse cx="{cx}" cy="{cy}" rx="{R * 1.05:.1f}" ry="{R * inclinaison:.1f}" fill="#7f8cff" opacity="0.12" filter="url(#lueur)"/>'
           f'<ellipse cx="{cx}" cy="{cy}" rx="{R * 0.32:.1f}" ry="{R * 0.32 * inclinaison:.1f}" fill="#ffe9b8" opacity="0.65" filter="url(#lueur)"/>')
    for i in range(n):
        bras = i % 2
        t = r.random() ** 0.8
        a = bras * math.pi + t * 3.4 + math.radians(rot) + r.gauss(0, 0.22)
        d = R * (0.12 + 0.88 * t) + r.gauss(0, R * 0.04)
        x = cx + d * math.cos(a)
        y = cy + d * math.sin(a) * inclinaison
        c = r.choice(("#ffffff", "#dfe6ff", "#ffe9c4", "#cfd8ff"))
        out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r.uniform(0.6, 1.9) * (1.3 - t * 0.5):.1f}" fill="{c}" opacity="{0.45 + 0.5 * (1 - t):.2f}"/>'
    out += f'<ellipse cx="{cx}" cy="{cy}" rx="{R * 0.12:.1f}" ry="{R * 0.12 * inclinaison:.1f}" fill="#fff6dc"/>'
    return out


def gros_nombre(x, y, texte, taille=40, coul="#fff", ancre="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{ancre}" font-family="Montserrat" font-weight="900" font-size="{taille}" '
            f'fill="{coul}" stroke="#0a0d26" stroke-width="{taille / 9:.1f}" paint-order="stroke">{texte}</text>')


# ----------------------------------------------------------------------------- les repères du quotidien
def tasse(s):
    vap = "".join(f'<path d="M{-14 + 14 * k} -44 q 8 -12 0 -24 q -8 -12 0 -24" stroke="#ffffff" stroke-width="4" fill="none" '
                  f'stroke-linecap="round" opacity="{0.35 + 0.3 * math.sin(s * 3 + k):.2f}" transform="translate(0,{-6 * ((s * 0.6 + k * 0.3) % 1):.1f})"/>'
                  for k in range(3))
    return (vap + '<ellipse cx="0" cy="58" rx="78" ry="14" fill="#00000044"/>'
            '<path d="M-50 -30 L 50 -30 L 40 50 Q 0 62 -40 50 Z" fill="#fff"/>'
            '<path d="M50 -14 q 34 0 30 26 q -4 22 -36 18" stroke="#fff" stroke-width="10" fill="none"/>'
            '<ellipse cx="0" cy="-30" rx="50" ry="10" fill="#6b3b1f"/><ellipse cx="-12" cy="-32" rx="14" ry="3" fill="#a5643a"/>'
            f'<path d="M-46 0 L 46 0 L 44 14 L -44 14 Z" fill="{ROSE}"/>')


def calendrier(s, page):
    """Calendrier dont les pages défilent (page = numéro du jour affiché)."""
    return ('<rect x="-70" y="-70" width="140" height="150" rx="16" fill="#fff"/>'
            f'<rect x="-70" y="-70" width="140" height="44" rx="16" fill="{ROSE}"/><rect x="-70" y="-40" width="140" height="14" fill="{ROSE}"/>'
            '<circle cx="-36" cy="-74" r="7" fill="#ccc"/><circle cx="36" cy="-74" r="7" fill="#ccc"/>'
            f'<text x="0" y="-38" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="18" fill="#fff">{"JOUR" if LANGUE == "fr" else "DAY"}</text>'
            f'<text x="0" y="52" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="72" fill="#16141F">{page}</text>')


def gateau(s, bougies=32, allume=1.0):
    out = ('<ellipse cx="0" cy="62" rx="110" ry="16" fill="#00000044"/>'
           '<rect x="-95" y="-10" width="190" height="70" rx="14" fill="#f6d1a8"/>'
           f'<rect x="-95" y="-10" width="190" height="22" rx="10" fill="{ROSE}"/>'
           '<path d="M-95 12 q 12 16 24 0 q 12 16 24 0 q 12 16 24 0 q 12 16 24 0 q 12 16 24 0 q 12 16 24 0 q 12 16 24 0 q 12 16 22 0" fill="#ff8fb0"/>')
    for i in range(bougies):
        rang = i // 16
        x = -84 + (i % 16) * 11.2 + rang * 5
        y = -10 - rang * 6
        out += f'<rect x="{x - 2.5:.1f}" y="{y - 26:.1f}" width="5" height="24" rx="2" fill="{["#7cc7ff", "#ffe38a", "#a7f3a0"][i % 3]}"/>'
        if allume > i / bougies:
            fl = 1 + 0.2 * math.sin(s * 14 + i)
            out += f'<ellipse cx="{x:.1f}" cy="{y - 31:.1f}" rx="3.4" ry="{6 * fl:.1f}" fill="#ffb020"/>'
    out += gros_nombre(0, 44, "32", 38, "#16141F").replace('stroke="#0a0d26"', 'stroke="#f6d1a8"')
    return out


def mammouth(s):
    """Mammouth laineux de profil, qui marche dans la neige."""
    p = math.sin(s * 4)
    jambes = ""
    for k, (x, ph) in enumerate(((-52, 0), (-24, math.pi), (34, math.pi), (60, 0))):
        a = 10 * math.sin(s * 4 + ph)
        jambes += f'<rect x="{x - 11}" y="20" width="22" height="58" rx="9" fill="{"#5a3520" if k % 2 else "#6b4127"}" transform="rotate({a:.1f},{x},20)"/>'
    corps = ('<path d="M-80 30 Q -100 -40 -30 -62 Q 40 -78 78 -40 Q 98 -10 84 34 Q 0 52 -80 30 Z" fill="#7b4a2a"/>'
             '<path d="M-70 10 q 10 18 20 0 q 10 18 20 0 q 10 18 20 0 q 10 18 20 0 q 10 18 20 0 q 10 18 20 0 q 10 18 20 0" fill="#6a3d22"/>'
             '<path d="M60 -56 Q 120 -90 128 -30 Q 132 10 112 30 Q 104 40 100 30 Q 112 0 100 -18 Z" fill="#7b4a2a"/>')
    trompe = (f'<path d="M118 -6 Q 140 {30 + 6 * p:.1f} 122 {70 + 4 * p:.1f} Q 116 {78 + 4 * p:.1f} 110 {70 + 4 * p:.1f} '
              f'Q 128 {32 + 6 * p:.1f} 102 6 Z" fill="#6b4127"/>')
    defense = '<path d="M104 14 Q 150 40 158 -4 Q 150 26 108 2 Z" fill="#f4ecd8"/>'
    oeil = '<circle cx="112" cy="-26" r="4" fill="#1b0f08"/>'
    return jambes + corps + trompe + defense + oeil


def neandertal(s):
    """Un feu dans une grotte, une silhouette assise : il y a 90 000 ans."""
    fl = [1 + 0.18 * math.sin(s * 11 + k) for k in range(3)]
    out = ('<path d="M-150 90 Q -160 -90 0 -110 Q 160 -90 150 90 Z" fill="#2b1d16"/>'
           '<path d="M-120 90 Q -126 -60 0 -78 Q 126 -60 120 90 Z" fill="#3c2a1f"/>'
           f'<circle cx="20" cy="60" r="{90 + 6 * math.sin(s * 7):.1f}" fill="#ff8a2a" opacity="0.28" filter="url(#lueur)"/>')
    out += ('<rect x="-14" y="66" width="70" height="10" rx="5" fill="#5b3a22" transform="rotate(12,20,70)"/>'
            '<rect x="-14" y="66" width="70" height="10" rx="5" fill="#4c2f1c" transform="rotate(-14,20,70)"/>')
    out += (f'<path d="M0 70 Q 20 {70 - 70 * fl[0]:.1f} 40 70 Z" fill="#ff7a1a"/>'
            f'<path d="M8 70 Q 20 {70 - 48 * fl[1]:.1f} 32 70 Z" fill="#ffb020"/>'
            f'<path d="M14 70 Q 20 {70 - 26 * fl[2]:.1f} 26 70 Z" fill="#fff1a8"/>')
    # silhouette assise, éclairée par le feu
    out += ('<g transform="translate(-62,40)"><ellipse cx="0" cy="-34" rx="15" ry="17" fill="#c98a5e"/>'
            '<path d="M-14 -40 Q 0 -58 16 -40 Q 6 -46 -14 -40 Z" fill="#4a2c1a"/>'
            '<path d="M-22 -18 Q 0 -26 24 -18 L 28 30 L -26 30 Z" fill="#8a5a33"/>'
            '<path d="M14 -10 Q 40 0 52 16" stroke="#c98a5e" stroke-width="9" fill="none" stroke-linecap="round"/>'
            '<path d="M-26 30 L 34 30 L 40 44 L -30 44 Z" fill="#6e4426"/></g>')
    return out


# ----------------------------------------------------------------------------- la frise du temps
PALIERS = [  # (secondes, libellé du nombre, durée, couleur)
    (1e3, "c1", "d1", "#7cc7ff"),
    (1e6, "c2", "d2", ROSE),
    (1e9, "c3", "d3", "#ffe38a"),
    (4e11, "c4", "d4", "#c9b2ff"),
    (2.9e12, "c5", "d5", VERT),
]
FX0, FX1, FY = 40, 385, 478          # la frise (reste hors de la colonne des boutons : x < 390)


def frise(echelle, remplissage, actif, s):
    """Frise du temps : barre de longueur proportionnelle à la durée, l'échelle = durée affichée en entier.
    remplissage = avancée du palier actif (0 → 1). Les paliers d'avant rétrécissent quand on dézoome."""
    L = FX1 - FX0
    out = (f'<rect x="{FX0}" y="{FY - 17}" width="{L}" height="34" rx="17" fill="#0b0e26" stroke="#ffffff44" stroke-width="2"/>')
    largeurs = {}
    for i in range(actif, -1, -1):
        sec, c, d, coul = PALIERS[i]
        f = (sec / echelle) * (remplissage if i == actif else 1)
        w = max(0.0, min(1.0, f)) * (L - 8)
        largeurs[i] = w
        if w <= 0.3:
            continue
        out += f'<rect x="{FX0 + 4}" y="{FY - 13}" width="{max(w, 3):.1f}" height="26" rx="13" fill="{coul}"/>'
    for k in range(1, 10):
        x = FX0 + L * k / 10
        out += f'<line x1="{x:.1f}" y1="{FY + 21}" x2="{x:.1f}" y2="{FY + 28}" stroke="#ffffff55" stroke-width="2"/>'
    out += etiquette(FX0, FY + 46, "0", "#aab", 14, "start")
    out += etiquette(FX1, FY + 46, T[PALIERS[actif][2]], "#fff", 15, "end")
    if actif == 4 and largeurs.get(3, 0) > 20:            # au dernier palier : on nomme les deux morceaux
        out += etiquette(FX0 + 4 + largeurs[3] / 2, FY + 5, "★", "#0b0e26", 15)
    return out


def souvenirs(actif, s, t_ajout):
    """Rangée des paliers déjà vus, sous la frise : 17 min · 12 jours · 32 ans… (l'échelle qui grandit)."""
    out = ""
    x = FX0
    for i in range(actif):
        sec, c, d, coul = PALIERS[i]
        k = pop(s, t_ajout if i == actif - 1 else -1, 0.35)
        w = len(T[d]) * 7.6 + 18
        chip = (f'<rect x="0" y="-12" width="{w:.0f}" height="24" rx="12" fill="{coul}"/>'
                f'<text x="{w / 2:.1f}" y="5" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="13" fill="#0b0e26">{T[d]}</text>')
        out += groupe(chip, x, FY + 76, k)
        x += w + 6
    return out


def scene_frise(s, D, i):
    """Plans 4 à 8 : un même décor. Au début du plan, on dézoome depuis le palier précédent, puis la barre
    se remplit (on compte), et le repère du quotidien apparaît en grand au-dessus."""
    sec = PALIERS[i][0]
    prec = PALIERS[i - 1][0] if i > 0 else 1.0
    z = doux(prog(s, 0.0, 0.9))
    echelle = math.exp(mix(math.log(prec), math.log(sec), z)) if i > 0 else sec
    remp = sortie(prog(s, 0.5 if i > 0 else 0.1, D * 0.55))
    c = fond_nuit(s, graine=40 + i)
    nb = pop(s, 0.25, 0.4)
    c += groupe(gros_nombre(0, 0, T[PALIERS[i][1]], 40 if i < 4 else 36, PALIERS[i][3]) +
                etiquette(0, 28, T["u_etoiles"] if i == 3 else T["u_arbres"], "#fff", 19), 270, 352, nb)
    c += groupe(gros_nombre(0, 0, ("" if T[PALIERS[i][2]].startswith("&gt;") else "= ") + T[PALIERS[i][2]], 32, "#fff"), 212, 420, pop(s, D * 0.35, 0.4))
    c += frise(echelle, remp, i, s)
    c += souvenirs(i, s, 0.6)
    dens = mix(0.25 + 0.18 * i, 0.43 + 0.18 * i, remp) if i < 4 else 1.0
    if i == 3:
        dens = 0.85
    c += foret(s, 800, rangs=3, graine=21, densite=12, h0=70, apparition=min(1.0, dens))
    c += f'<rect x="0" y="842" width="{W}" height="130" fill="#0f2a1e"/>'
    # le repère du quotidien, en grand
    rep = pop(s, D * 0.3, 0.5)
    yrep = 205
    if i == 0:
        c += groupe(tasse(s), 270, yrep, rep * 1.1)
        c += etiq(270, yrep + 88, T["pause"], s, D * 0.4, "#fff", 18)
    elif i == 1:
        page = 1 + int(11 * sortie(prog(s, D * 0.3, D * 0.85)))
        c += groupe(calendrier(s, page), 270, yrep - 6, rep * 0.95)
        c += etiq(270, yrep + 92, T["sans_dormir"], s, D * 0.5, "#fff", 18)
    elif i == 2:
        c += groupe(gateau(s, 32, prog(s, D * 0.3, D * 0.8)), 270, yrep + 10, rep)
        c += etiq(270, yrep + 92, T["vie"], s, D * 0.5, "#fff", 18)
    elif i == 3:
        neige = ""
        rr = random.Random(4)
        for k in range(60):
            x = (rr.uniform(0, W) + 20 * math.sin(s + k)) % W
            y = (rr.uniform(0, 380) + s * rr.uniform(20, 45)) % 380 + 60
            neige += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr.uniform(1.2, 3):.1f}" fill="#fff" opacity="0.8"/>'
        c += groupe(neige, opacite=rep)
        c += groupe(mammouth(s), mix(-60, 230, sortie(prog(s, D * 0.3, D * 0.75))), yrep - 10, rep * 0.85)
        c += etiq(270, yrep + 92, T["mammouths"], s, D * 0.55, "#fff", 18)
    else:
        c += groupe(neandertal(s), 270, yrep - 6, rep * 0.85)
        c += etiq(270, yrep + 92, T["neandertal"], s, D * 0.5, "#fff", 18)
    return c + fin()


# ----------------------------------------------------------------------------- les plans
def p1(s, D):
    """« Il y a plus d'arbres sur Terre que d'étoiles dans toute notre galaxie. »"""
    z = mix(1.0, 1.07, sortie(prog(s, 0, D + 0.3)))
    c = galaxie(270, 385, 200, rot=s * 6, n=700)
    c += foret(s, 600, rangs=3, graine=2, densite=11, h0=78)
    c += f'<rect x="0" y="640" width="{W}" height="320" fill="#0f2a1e"/>'
    # le signe « plus grand que » entre les arbres et la galaxie
    k = pop(s, D * 0.55, 0.45)
    signe = (f'<rect x="-150" y="-26" width="300" height="52" rx="26" fill="#0b0e26" stroke="{ORANGE}" stroke-width="3"/>'
             f'<text x="0" y="10" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="26" xml:space="preserve">'
             f'<tspan fill="{VERT}">{T["arbres"]}</tspan><tspan fill="{ORANGE}"> &gt; </tspan><tspan fill="#c9b2ff">{T["etoiles"]}</tspan></text>')
    c += groupe(signe, 270, 545, k)
    return fond_nuit(s, etoiles=90) + camera(c, z, 270, 470) + fin()


def p2(s, D):
    """« La Voie lactée compte 100 à 400 milliards d'étoiles. La Terre, environ 3 000 milliards d'arbres. »"""
    c = galaxie(270, 250, 120, rot=s * 6, n=300)
    c = groupe(c, opacite=0.35)
    base = 545
    hmax = 205
    # barre des étoiles (fourchette 100-400 milliards) puis barre des arbres
    e = sortie(prog(s, 0.2, D * 0.42))
    he = hmax * 400 / 2900 * e
    hb = hmax * 100 / 2900 * e
    c += f'<rect x="95" y="{base - he:.1f}" width="100" height="{he:.1f}" rx="10" fill="#c9b2ff" opacity="0.45"/>'
    c += f'<rect x="95" y="{base - hb:.1f}" width="100" height="{hb:.1f}" rx="10" fill="#c9b2ff"/>'
    c += groupe(etoile_forme(0, 0, 24, "#FFE38A", s * 20), 145, base - he - 40, pop(s, 0.15))
    c += etiq(145, base - he - 80, T["n_etoiles"], s, 0.35, "#c9b2ff", 17)
    a = sortie(prog(s, D * 0.5, D * 0.95))
    ha = hmax * a
    c += f'<rect x="250" y="{base - ha:.1f}" width="110" height="{ha:.1f}" rx="10" fill="{VERT}"/>'
    # petits arbres empilés dans la barre (texture)
    rr = random.Random(6)
    for k in range(int(ha / 22)):
        for j in range(4):
            c += arbre(262 + j * 26 + rr.uniform(-3, 3), base - 6 - k * 22, 20, rr.choice((0, 1)), 0, rr.randint(0, 3))
    c += groupe(arbre(0, 0, 54, 0, 2 * math.sin(s * 2), 1), 305, base - ha - 12, pop(s, D * 0.5))
    c += etiq(450, base - ha + 24, T["n_arbres"].replace(" milliards", "|milliards").split("|")[0], s, D * 0.55, VERT, 24)
    c += etiq(450, base - ha + 50, ("milliards" if LANGUE == "fr" else ""), s, D * 0.55, VERT, 20) if LANGUE == "fr" else ""
    c += etiquette(145, base + 28, T["etoiles"], "#c9b2ff", 18) + etiquette(305, base + 28, T["arbres"], VERT, 18)
    c += f'<line x1="70" y1="{base}" x2="385" y2="{base}" stroke="#ffffff66" stroke-width="3"/>'
    return fond_nuit(s, graine=2) + c + fin()


def p3(s, D):
    """« Des nombres trop grands pour les imaginer. Alors comptons, un arbre par seconde. »"""
    c = foret(s, 760, rangs=2, graine=9, densite=9, h0=50)
    c += f'<rect x="0" y="770" width="{W}" height="200" fill="#0f2a1e"/>'
    c += mascotte(90, 600, 0.75, s, regard=(1, -0.2), humeur="content")
    # chronomètre
    tc = prog(s, D * 0.42, D)
    k = pop(s, D * 0.38, 0.4)
    ang = 2 * math.pi * ((s - D * 0.42) % 1) if tc > 0 else 0
    chrono = ('<circle cx="0" cy="0" r="56" fill="#fff"/><circle cx="0" cy="0" r="48" fill="#0b0e26"/>'
              '<rect x="-9" y="-74" width="18" height="16" rx="4" fill="#fff"/>'
              f'<line x1="0" y1="0" x2="{40 * math.sin(ang):.1f}" y2="{-40 * math.cos(ang):.1f}" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round"/>'
              '<circle cx="0" cy="0" r="5" fill="#fff"/>')
    c += groupe(chrono, 270, 300, k * 1.2)
    c += etiq(270, 410, T["seconde"], s, D * 0.45, ORANGE, 19)
    # un arbre qui pousse à chaque seconde, avec son numéro
    n = int((s - D * 0.42)) + 1 if tc > 0 else 0
    for j in range(min(n, 6)):
        t0 = D * 0.42 + j
        g = pop(s, t0, 0.4)
        c += groupe(arbre(0, 0, 74, j % 3, 0, j) + etiquette(0, 30, str(j + 1), "#fff", 22), 185 + j * 60, 540, g)
    return fond_nuit(s, graine=3) + c + fin()


def p4(s, D):
    return scene_frise(s, D, 0)


def p5(s, D):
    return scene_frise(s, D, 1)


def p6(s, D):
    return scene_frise(s, D, 2)


def p7(s, D):
    return scene_frise(s, D, 3)


def p8(s, D):
    return scene_frise(s, D, 4)


def p9(s, D):
    """« Pour chaque étoile de notre galaxie, la Terre a au moins sept arbres. Et environ 350 pour chacun de nous. »"""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    c = ""
    cut = Dv * 0.5
    if s < cut:
        # une étoile, et ses 7 arbres qui poussent en éventail
        k = pop(s, 0.05, 0.45)
        c += groupe(etoile_forme(0, 0, 46, "#FFE38A", s * 15) + f'<circle cx="0" cy="0" r="60" fill="#ffe38a" opacity="0.18" filter="url(#lueur)"/>',
                    212, 250, k)
        for j in range(7):
            t0 = 0.4 + j * 0.16
            a = math.radians(200 + j * 23.3)
            x, y = 212 + 150 * math.cos(a) * -1, 430 + 40 * math.sin(a * 2)
            x = 70 + j * 47
            y = 500
            g = pop(s, t0, 0.35)
            c += trait_progressif(f"M212 290 L {x:.1f} {y - 60:.1f}", prog(s, t0 - 0.1, t0 + 0.2), "#ffe38a88", 2, 300)
            c += groupe(arbre(0, 0, 56, j % 3, 2 * math.sin(s * 2 + j), j), x, y, g)
        c += etiq(212, 560, "× 7 " + T["par_etoile"], s, 1.6, VERT, 22)
        return fond_nuit(s, graine=9) + c + fin()
    u = s - cut
    # la mascotte au milieu d'un champ d'environ 350 petits arbres qui poussent en vague
    rr = random.Random(12)
    cols, rows = 25, 14
    cx, cy = 212, 470
    for j in range(rows):
        for i in range(cols):
            x = 18 + i * 15 + (7 if j % 2 else 0) + rr.uniform(-2, 2)
            y = 330 + j * 17 + rr.uniform(-2, 2)
            if abs(x - cx) < 34 and abs(y - cy) < 58:
                continue
            d = math.hypot(x - cx, y - cy)
            g = pop(u, d / 260 * 1.1, 0.3)
            if g > 0 and x < 390:
                c += groupe(arbre(0, 0, 17, (i + j) % 3, 0, i + j), x, y, g)
    c += mascotte(cx, cy + 40, 0.5, s, regard=(0, -0.3), humeur="surpris")
    c += groupe(gros_nombre(0, 0, "≈ 350", 44, VERT) + etiquette(0, 30, T["par_humain"], "#fff", 18), 212, 290, pop(u, 0.9))
    if s > Dv:
        c += f'<rect width="{W}" height="{H}" fill="#05061a" opacity="{0.6 * prog(s, Dv, Dv + 0.4):.2f}"/>'
        c += bandeau(s, Dv + 0.1)
    return fond_nuit(s, graine=10) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 9) for i in range(1, 10)}
