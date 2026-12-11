# Plans de la vidéo « quasi-lune » v2 (10/12/2026). Exécuté par projets/asteroide-<langue>/scenes.py,
# qui définit LANGUE ("en" ou "fr") avant. Voir l'en-tête de outils_dessin.py pour les zones sûres.
import base64
import io
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))           # dossier du projet de la langue
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())

T = {
    "en": {"quasi": "QUASI-MOON", "court": "tennis court", "sun": "Sun", "earth": "Earth",
           "vu": "seen from Earth", "lune": "Moon?", "ceinture": "asteroid belt?", "distance": "DISTANCE",
           "km": "{:,} km", "graph": "asteroids sampled by spacecraft", "date": "DEC 5, 2026",
           "echantillon": "SAMPLE", "retour": "SAMPLE RETURN", "gratuit": "free on Google Play · Android",
           "installer": "Install", "editeur": "Science &amp; tech news", "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"quasi": "QUASI-LUNE", "court": "court de tennis", "sun": "Soleil", "earth": "Terre",
           "vu": "vu depuis la Terre", "lune": "Lune ?", "ceinture": "ceinture d'astéroïdes ?",
           "distance": "DISTANCE", "km": "{:,} km", "graph": "astéroïdes échantillonnés par une sonde",
           "date": "5 DÉC. 2026", "echantillon": "ÉCHANTILLON", "retour": "RETOUR SUR TERRE",
           "gratuit": "gratuit sur Google Play · Android",
           "installer": "Installer", "editeur": "Actus sciences et tech", "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]


def km(n):
    t = T["km"].format(n)
    return t.replace(",", " ") if LANGUE == "fr" else t     # 1 000 000 000 km en français


def _logo():
    try:
        from PIL import Image
        im = Image.open(os.path.join(_ICI, "..", "..", "..", "app", "assets", "icone", "icone.png")).convert("RGBA")
        im = im.resize((128, 128))
        b = io.BytesIO()
        im.save(b, "PNG")
        return base64.b64encode(b.getvalue()).decode()
    except Exception:
        return None


LOGO = _logo()


def court_tennis(cx, cy, l=260):
    """Court de tennis vu du dessus (23,8 m × 11 m), centré en (cx, cy), longueur l."""
    h = l * 10.97 / 23.77
    x0, y0 = cx - l / 2, cy - h / 2
    simple = h * 8.23 / 10.97
    ys0, ys1 = cy - simple / 2, cy + simple / 2
    srv = l * 6.40 / 23.77
    s = (f'<rect x="{x0 - 10:.1f}" y="{y0 - 10:.1f}" width="{l + 20:.1f}" height="{h + 20:.1f}" rx="6" fill="#2f6f4f"/>'
         f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{l:.1f}" height="{h:.1f}" fill="#3f8fd0" stroke="#fff" stroke-width="2.5"/>'
         f'<line x1="{x0:.1f}" y1="{ys0:.1f}" x2="{x0 + l:.1f}" y2="{ys0:.1f}" stroke="#fff" stroke-width="2"/>'
         f'<line x1="{x0:.1f}" y1="{ys1:.1f}" x2="{x0 + l:.1f}" y2="{ys1:.1f}" stroke="#fff" stroke-width="2"/>'
         f'<line x1="{cx - srv:.1f}" y1="{ys0:.1f}" x2="{cx - srv:.1f}" y2="{ys1:.1f}" stroke="#fff" stroke-width="2"/>'
         f'<line x1="{cx + srv:.1f}" y1="{ys0:.1f}" x2="{cx + srv:.1f}" y2="{ys1:.1f}" stroke="#fff" stroke-width="2"/>'
         f'<line x1="{cx - srv:.1f}" y1="{cy:.1f}" x2="{cx + srv:.1f}" y2="{cy:.1f}" stroke="#fff" stroke-width="2"/>'
         f'<line x1="{cx:.1f}" y1="{y0 - 6:.1f}" x2="{cx:.1f}" y2="{y0 + h + 6:.1f}" stroke="#eee" stroke-width="4"/>')
    return s


def regle(x0, x1, y, avance, texte, s, t0):
    """Règle orange qui se déploie du centre vers les bords, avec sa mesure au-dessus."""
    if avance <= 0:
        return ""
    xm = (x0 + x1) / 2
    a, b = mix(xm, x0, avance), mix(xm, x1, avance)
    return (f'<line x1="{a:.1f}" y1="{y}" x2="{b:.1f}" y2="{y}" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round"/>'
            f'<line x1="{a:.1f}" y1="{y - 13}" x2="{a:.1f}" y2="{y + 13}" stroke="{ORANGE}" stroke-width="5"/>'
            f'<line x1="{b:.1f}" y1="{y - 13}" x2="{b:.1f}" y2="{y + 13}" stroke="{ORANGE}" stroke-width="5"/>'
            + etiq(xm, y - 22, texte, s, t0, ORANGE, 24))


QUEUE_BANDEAU = 3.0      # durée du bandeau de fin (même valeur que « queue » dans script.json)


def logo_img(x, y, t):
    return (f'<image x="{x}" y="{y}" width="{t}" height="{t}" href="data:image/png;base64,{LOGO}"/>' if LOGO else
            f'<rect x="{x}" y="{y}" width="{t}" height="{t}" rx="{t * 0.22:.0f}" fill="{BLEU}"/>')


def bandeau(s, t0):
    """Bandeau de fin (11/12) : carte NovaSTEM, puis la recherche « NovaSTEM » tapée dans Google Play, le
    résultat et un doigt qui touche « Installer ». Le chemin vers l'app se voit DANS la vidéo, sans lien à
    cliquer (TikTok ne rend pas les liens cliquables sous 1 000 abonnés). Tout reste hors de la colonne des
    boutons à droite (x > 390 sous y = 420)."""
    k = pop(s, t0, 0.45)
    if k <= 0:
        return ""
    out = ""
    carte = (f'<rect x="-215" y="-52" width="430" height="104" rx="20" fill="#0d1030" stroke="{ORANGE}" stroke-width="3"/>'
             + logo_img(-200, -36, 72) +
             '<text x="-112" y="-6" font-family="Montserrat" font-weight="900" font-size="32" fill="#fff">NovaSTEM</text>'
             f'<text x="-112" y="24" font-family="Montserrat" font-weight="800" font-size="16" fill="{ORANGE}">{T["gratuit"]}</text>')
    out += groupe(carte, 270, 235, k)
    # barre de recherche de Google Play, le mot tapé lettre par lettre
    b = sortie(prog(s, t0 + 0.35, t0 + 0.65))
    if b > 0:
        mot = "NovaSTEM"
        n = int(round(len(mot) * prog(s, t0 + 0.6, t0 + 1.25)))
        curseur = "|" if (n < len(mot) or int(s * 3) % 2 == 0) else ""
        barre = ('<rect x="-230" y="-26" width="460" height="52" rx="26" fill="#fff"/>'
                 # triangle Google Play
                 '<path d="M-208 -13 L-208 13 L-186 0 Z" fill="#01875F"/>'
                 '<circle cx="-160" cy="-3" r="8" fill="none" stroke="#5f6368" stroke-width="3"/>'
                 '<line x1="-154" y1="3" x2="-147" y2="10" stroke="#5f6368" stroke-width="3" stroke-linecap="round"/>'
                 f'<text x="-132" y="8" font-family="Montserrat" font-weight="700" font-size="22" fill="#202124">{mot[:n]}'
                 f'<tspan fill="#01875F">{curseur}</tspan></text>')
        out += groupe(barre, 270, 346, mix(0.9, 1, b), opacite=b)
    # résultat : l'app, avec le bouton vert « Installer »
    r = pop(s, t0 + 1.35, 0.4)
    if r > 0:
        appui = prog(s, t0 + 1.95, t0 + 2.15)                     # le doigt touche le bouton
        enfonce = 1 - 0.08 * math.sin(math.pi * appui)
        res = ('<rect x="-172" y="-40" width="344" height="80" rx="18" fill="#fff"/>'
               + logo_img(-160, -28, 56) +
               '<text x="-92" y="-4" font-family="Montserrat" font-weight="800" font-size="21" fill="#202124">NovaSTEM</text>'
               f'<text x="-92" y="20" font-family="Montserrat" font-weight="600" font-size="13" fill="#5f6368">{T["editeur"]}</text>'
               + groupe('<rect x="-50" y="-19" width="100" height="38" rx="19" fill="#01875F"/>'
                        f'<text x="0" y="6" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="16" fill="#fff">{T["installer"]}</text>',
                        110, 0, enfonce))
        out += groupe(res, 212, 465, r)
        # le doigt (cercle de touche) puis l'onde
        d = sortie(prog(s, t0 + 1.55, t0 + 1.95))
        if d > 0:
            fx, fy = mix(330, 322, d), mix(560, 470, d)
            out += (f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="17" fill="#fff" opacity="{0.85 * d * (1 - 0.6 * prog(s, t0 + 2.3, t0 + 2.6)):.2f}" '
                    f'stroke="{ORANGE}" stroke-width="3"/>')
            o = prog(s, t0 + 2.0, t0 + 2.55)
            if 0 < o < 1:
                out += (f'<circle cx="322" cy="465" r="{20 + 46 * sortie(o):.1f}" fill="none" stroke="#3ddc84" '
                        f'stroke-width="4" opacity="{1 - o:.2f}"/>')
    # consigne écrite, pour ceux qui regardent sans le son
    c = prog(s, t0 + 1.6, t0 + 1.9)
    if c > 0:
        out += groupe(f'<text x="0" y="0" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="17" '
                      f'fill="#fff">{T["cherche"]}</text>', 220, 548, opacite=c)
    return out


def marque(s):
    """Petite signature NovaSTEM en haut à gauche, sur toute la vidéo (sous la zone de l'interface des réseaux)."""
    return groupe(logo_img(0, -20, 26) +
                  '<text x="33" y="-1" font-family="Montserrat" font-weight="800" font-size="15" fill="#fff">NovaSTEM</text>',
                  20, 140, opacite=0.8)


# ----------------------------------------------------------------------------- les plans
def p1(s, D):
    """« A probe just grabbed a piece of Earth's quasi-moon. » La sonde touche la petite quasi-lune."""
    z = mix(1.0, 1.08, sortie(prog(s, 0, D + 0.3)))
    c = terre(250, 1000, 360, rot=s * 20) + lune(450, 330, 30)
    rx, ry = 285, 440
    c += groupe(caillou(0, 0, 30, rot=s * 30), rx, ry, pop(s, 0.1, 0.45))
    c += anneau(rx, ry, s, 0.3, 54)
    c += etiq(rx, ry + 82, T["quasi"], s, 0.45, ORANGE, 20)
    v = doux(prog(s, 0.0, D * 0.62))                          # la sonde descend vers le caillou
    c += sonde(mix(470, rx + 4, v), mix(300, ry - 70, v), 0.55, bras=prog(s, D * 0.45, D * 0.62), rot=mix(-12, 0, v))
    p = prog(s, D * 0.62, D * 0.62 + 0.8)
    if 0 < p < 1:                                             # petit nuage de poussière au contact
        rr = random.Random(5)
        for i in range(14):
            a = rr.uniform(math.pi, 2 * math.pi)
            vv = rr.uniform(18, 50)
            c += (f'<circle cx="{rx + math.cos(a) * vv * sortie(p):.1f}" cy="{ry - 14 + math.sin(a) * vv * sortie(p):.1f}" '
                  f'r="{rr.uniform(2, 4.5):.1f}" fill="#c8b8a2" opacity="{1 - p:.2f}"/>')
    c += mascotte(95, 575, 0.55, s, regard=(1, -1), bras=(70, -230))
    return fond(s) + camera(c, z, 285, 440) + fin()


def p2(s, D):
    """« It's a rock about as long as a tennis court. » Le caillou (≈ 20 m) posé au-dessus d'un court de tennis."""
    arrive = sortie(prog(s, 0, 0.6))
    c = ""
    ct = sortie(prog(s, D * 0.4, D * 0.4 + 0.6))
    c += groupe(court_tennis(0, 0, 260) + etiquette(0, 6, T["court"], "#fff", 15), 240, mix(900, 520, ct))
    c += groupe(caillou(0, 0, 75, rot=6 + s * 4), 240, mix(420, 385, arrive), mix(0.3, 1, arrive))
    c += regle(131, 349, 312, prog(s, D * 0.62, D * 0.62 + 0.45), "≈ 20 m", s, D * 0.62 + 0.25)
    return fond(s, dy=-s * 5) + c + fin()


def p3(s, D):
    """« It circles the Sun right next to Earth, so from here it seems to loop around us. »"""
    k = prog(s, D * 0.5, D * 0.5 + 0.9)                     # passage à la vue « depuis la Terre »
    ang = math.radians(-115 + 28 * s / D)
    cx, cy, R = 240, 390, 165
    ex, ey = cx + R * math.cos(ang), cy + R * math.sin(ang)
    phi = 2 * math.pi * s / (D * 0.9)
    rx, ry = ex + 28 * math.cos(phi), ey + 15 * math.sin(phi)
    vue1 = (f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#ffffff44" stroke-width="2" stroke-dasharray="6 7"/>'
            f'<circle cx="{cx}" cy="{cy}" r="40" fill="#ffcf4a" filter="url(#lueur)"/><circle cx="{cx}" cy="{cy}" r="31" fill="#ffcf4a"/>'
            + etiquette(cx, cy + 62, T["sun"], "#ffcf4a", 18)
            + terre(ex, ey, 17, s * 10) + caillou(rx, ry, 7, s * 40)
            + etiquette(ex - 40, ey + 40, T["earth"], "#9fd0ff", 16)
            + etiq(ex + 40, ey - 44, T["quasi"], s, D * 0.12, ORANGE, 15))
    c = groupe(vue1, opacite=1 - k)
    if k > 0:
        bouc = f'M {cx} {cy - 105} A 150 105 0 1 1 {cx - 0.1} {cy - 105}'
        av = prog(s, D * 0.55, D * 0.98)
        t = 2 * math.pi * av
        bx, by = cx + 150 * math.sin(t), cy - 105 * math.cos(t)
        vue2 = (terre(cx, cy, 62, s * 15)
                + trait_progressif(bouc, av, ORANGE, 4, 1200)
                + caillou(bx, by, 13, s * 50)
                + etiquette(cx, cy - 135, T["vu"], "#fff", 19))
        c += groupe(vue2, opacite=k)
    return fond(s, dx=-s * 4) + c + fin()


def p4(s, D):
    """« It might be a chunk of our Moon, blasted off by an impact. Or just an asteroid. »"""
    t_imp = D * 0.24
    dx, dy = secousse(s, t_imp, 0.45, 7)
    mcx, mcy, mr = 185, 430, 125
    ix, iy = mcx + 0.55 * mr, mcy - 0.45 * mr                   # point d'impact (le cratère dessiné par lune())
    c = lune(mcx, mcy, mr, cratere=sortie(prog(s, t_imp, t_imp + 0.3)))
    m = prog(s, D * 0.04, t_imp)
    if 0 < m < 1:                                               # météorite qui arrive
        mx, my = mix(500, ix, m), mix(150, iy, m)
        c += (f'<line x1="{mx + 60:.1f}" y1="{my - 60:.1f}" x2="{mx:.1f}" y2="{my:.1f}" stroke="#ffd38a" stroke-width="5" '
              f'stroke-linecap="round" opacity="0.8"/><circle cx="{mx:.1f}" cy="{my:.1f}" r="7" fill="#fff6d0"/>')
    f = prog(s, t_imp, t_imp + 0.5)
    if 0 < f < 1:                                               # éclair de l'impact
        c += f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="{30 + 110 * f:.1f}" fill="#fff" opacity="{(1 - f) * 0.9:.2f}" filter="url(#lueur)"/>'
    e = sortie(prog(s, t_imp + 0.05, t_imp + 1.5))
    chx, chy = mix(ix, 370, e), mix(iy, 260, e)
    if e > 0:                                                   # l'éclat s'envole
        c += f'<line x1="{ix:.1f}" y1="{iy:.1f}" x2="{chx:.1f}" y2="{chy:.1f}" stroke="{ORANGE}" stroke-width="3" stroke-dasharray="6 6" opacity="0.7"/>'
        c += caillou(chx, chy, 16, s * 120, 6)
    # « Or just an asteroid » : la ceinture d'astéroïdes apparaît, deux origines possibles
    b = prog(s, D * 0.6, D * 0.6 + 0.6)
    if b > 0:
        rr = random.Random(9)
        ceint = "".join(caillou(rr.uniform(60, 500), 165 + rr.uniform(-18, 18), rr.uniform(3, 7), rr.uniform(0, 90), i)
                        for i in range(16))
        c += groupe(ceint, opacite=b)
        c += groupe(f'<path d="M 300 185 Q 360 200 368 238" stroke="#ffffffaa" stroke-width="2.5" fill="none" stroke-dasharray="5 6"/>',
                    opacite=b)
        c += etiq(270, 140, T["ceinture"], s, D * 0.6 + 0.15, "#fff", 18)
    c += etiq(mcx, mcy + mr + 32, T["lune"], s, D * 0.12, "#efe4bf", 19)
    c += groupe(point_interro(0, 0, 40), 405, 248, pop(s, D * 0.68))
    return fond(s) + groupe(c, dx, dy) + fin()


def p5(s, D):
    """« So China sent Tianwen-2. One billion kilometers later, it caught up. »"""
    cut = D * 0.4
    if s < cut:
        u = s / cut
        dx, dy = secousse(s, 0.0, 0.9, 5)
        y = 560 - 430 * doux(prog(u, 0.15, 1.0)) ** 1.6
        fumee = "".join(f'<circle cx="{230 + random.Random(i).uniform(-60, 60) * (u + 0.2):.1f}" '
                        f'cy="{575 + random.Random(i + 5).uniform(-10, 25):.1f}" r="{18 + 30 * u + i % 5 * 4:.1f}" '
                        f'fill="#cfd3e0" opacity="{0.55 * (1 - u * 0.6):.2f}"/>' for i in range(14))
        sol = (f'<path d="M0 585 Q 190 545 540 580 L 540 960 L 0 960 Z" fill="#16183a"/>'
               f'<rect x="270" y="440" width="10" height="130" fill="#444a6a"/>')
        c = sol + fumee + fusee(230, y, s) + etiq(330, y - 120, "TIANWEN-2", s, 0.2, "#fff", 17)
        return fond(s, dy=s * 30) + groupe(c, dx, dy) + fin()
    u = (s - cut) / max(0.1, D - cut)
    n = int(1_000_000_000 * sortie(prog(u, 0.05, 0.85)))
    c = sonde(mix(100, 255, sortie(u)), 400 + 8 * math.sin(s * 2), 1.1, rot=-6)
    c += compteur(240, 235, T["distance"], km(n))
    c += caillou(mix(600, 370, sortie(prog(u, 0.55, 1.0))), 440, 10, s * 40)
    return fond(s, dx=-s * 120, graine=4) + c + fin()


def p6(s, D):
    """« It's the smallest object ever sampled by a spacecraft. » Comparaison avec les autres astéroïdes échantillonnés."""
    cut = D * 0.25
    if s < cut:
        u = s / cut
        c = groupe(caillou(0, 0, 70, rot=s * 8), 240, 430, mix(0.5, 1.0, sortie(u)))
        c += sonde(240, mix(200, 270, sortie(u)), 0.85)
        return fond(s) + c + fin()
    u = s - cut
    objets = [("Ryugu", "≈ 900 m", 900, "#7d6e62"), ("Bennu", "≈ 490 m", 490, "#857464"),
              ("Itokawa", "≈ 330 m", 330, "#8f7f6f"), ("Kamoʻoalewa", "≈ 20 m", 20, "#8a7a6a")]
    c = etiq(240, 195, T["graph"], s, cut, "#ccd", 16)
    for i, (nom, txt, taille, coul) in enumerate(objets):
        k = pop(u, 0.12 * i, 0.4)
        r = max(3, taille / 900 * 40)
        cy = 260 + i * 90
        c += groupe(caillou(0, 0, r / 1.2, rot=i * 30 + s * 6, graine=i + 2), 100, cy, k)
        c += groupe(etiquette(0, 0, nom, ORANGE if i == 3 else "#fff", 20, "start") +
                    etiquette(0, 24, txt, ORANGE if i == 3 else "#aab", 16, "start"), 175, cy, opacite=k)
    c += anneau(100, 260 + 3 * 90, u, 0.75, 22)
    return fond(s) + c + fin()


def p7(s, D):
    """« On December 5th, it touched down and scooped up some dust. »"""
    t_c = D * 0.58
    desc = doux(prog(s, 0, t_c))
    remonte = sortie(prog(s, t_c + 0.6, D + 0.3))
    y = mix(250, 395, desc) - 110 * remonte
    bras = prog(s, t_c - 0.5, t_c)
    dx, dy = secousse(s, t_c, 0.35, 4)
    c = groupe(caillou(0, 0, 210, rot=4, graine=3), 250, 640)
    c += sonde(250, y, 1.05, bras=bras)
    p = prog(s, t_c, t_c + 1.2)
    if p > 0:
        rr = random.Random(11)
        for i in range(26):
            a = rr.uniform(math.pi * 1.05, math.pi * 1.95)
            v = rr.uniform(40, 120)
            px, py = 250 + math.cos(a) * v * sortie(p), 498 + math.sin(a) * v * sortie(p) + 60 * p * p
            c += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rr.uniform(3, 7) * (1 - 0.5 * p):.1f}" fill="#b3a38f" opacity="{1 - p:.2f}"/>'
    c += etiq(115, 420, T["echantillon"], s, t_c + 0.1, ORANGE, 21)
    c += anneau(250, 500, s, t_c + 0.05, 30)
    c += groupe(compteur(0, 0, "TIANWEN-2", T["date"]), 240, 175, pop(s, 0.05))
    return fond(s) + groupe(c, dx, dy) + fin()


def p8(s, D):
    """« In late 2027, that dust lands on Earth. And we'll finally know what this quasi-moon is. » + bandeau de fin."""
    Dv = max(1.0, D - QUEUE_BANDEAU)                              # partie parlée (bandeau de fin après)
    c = terre(250, 1080, 420, rot=s * 12)
    ch = sortie(prog(s, 0, Dv * 0.4))
    x, y = mix(470, 330, ch), mix(170, 340, ch)
    if ch < 1:                                                    # traînée de plasma derrière la capsule
        for i in range(12):
            f = i / 12
            c += (f'<circle cx="{x + 60 * f:.1f}" cy="{y - 75 * f:.1f}" r="{13 * (1 - f) + 3:.1f}" '
                  f'fill="{"#fff3c0" if i < 2 else ORANGE}" opacity="{0.75 * (1 - f) * (1 - ch * 0.6):.2f}"/>')
    para = sortie(prog(s, Dv * 0.4, Dv * 0.4 + 0.5))
    y2 = y + 70 * prog(s, Dv * 0.4, Dv)
    disp = 1 - prog(s, Dv * 0.72, Dv * 0.72 + 0.4)               # la capsule s'efface pour la question finale
    cap = ""
    if para > 0:
        cap += (f'<path d="M{x - 40 * para:.1f} {y2 - 60:.1f} Q {x:.1f} {y2 - 60 - 60 * para:.1f} {x + 40 * para:.1f} {y2 - 60:.1f} Z" fill="{ROSE}"/>'
                f'<line x1="{x - 40 * para:.1f}" y1="{y2 - 60:.1f}" x2="{x:.1f}" y2="{y2 - 10:.1f}" stroke="#fff" stroke-width="1.5"/>'
                f'<line x1="{x + 40 * para:.1f}" y1="{y2 - 60:.1f}" x2="{x:.1f}" y2="{y2 - 10:.1f}" stroke="#fff" stroke-width="1.5"/>')
    cap += (f'<g transform="translate({x:.1f},{y2:.1f}) rotate({35 * (1 - para):.1f})">'
            f'<path d="M-20 -10 L 20 -10 L 13 22 L -13 22 Z" fill="#ddd"/>'
            f'<path d="M-26 -10 Q 0 -50 26 -10 Z" fill="{ORANGE}" opacity="{0.9 * (1 - para):.2f}"/></g>')
    c += groupe(cap, opacite=disp)
    c += groupe(compteur(0, 0, T["retour"], "2027"), 240, 210, pop(s, Dv * 0.12) * (1 - prog(s, Dv * 0.72, Dv * 0.72 + 0.4)))
    # « what this quasi-moon is » : la quasi-lune revient avec un point d'interrogation (boucle vers l'accroche)
    q = pop(s, Dv * 0.74, 0.45)
    cache = 1 - prog(s, Dv, Dv + 0.35)                           # s'efface quand le bandeau arrive
    c += groupe(caillou(0, 0, 30, rot=s * 25) + point_interro(52, -20, 44) + anneau(0, 0, s, Dv * 0.8, 56),
                285, 440, q, opacite=cache)
    c += groupe(mascotte(95, 575, 0.55, s, regard=(1, -1), humeur="surpris"), opacite=1 - prog(s, Dv, Dv + 0.3))
    if s > Dv:                                                    # bandeau de fin sur une image assombrie
        c += f'<rect width="{W}" height="{H}" fill="#05061a" opacity="{0.55 * prog(s, Dv, Dv + 0.4):.2f}"/>'
        c += bandeau(s, Dv + 0.1)
    return fond(s) + c + fin()


def _avec_marque(f, dernier):
    def plan(s, D):
        svg = f(s, D)
        if dernier and s > D - QUEUE_BANDEAU:                   # pas de signature sur le bandeau de fin
            return svg
        i = svg.rfind("</svg>")
        return svg[:i] + marque(s) + svg[i:] if i >= 0 else svg
    return plan


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 8) for i in range(1, 9)}
