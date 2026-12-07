"""Vidéo « Earth has a second moon » (Kamoʻoalewa, Tianwen-2) — style 2D mascotte + échelle + infographie.
Repère de dessin : 540 × 960 (rendu en 1080 × 1920). Zone des sous-titres : y ≈ 620-760, à laisser libre.
Chaque fonction de plan reçoit s (secondes depuis le début du plan) et D (durée du plan calée sur la voix)."""
import math
import random

from anim import *
from dessin import ORANGE, W, H, etiquette, nova, point_interro, cercle_rep, fleche, compteur

ROSE = "#FF5A8A"
BLEU = "#3D7BFF"


# ----------------------------------------------------------------------------- décor
def fond(s, dx=0.0, dy=0.0, graine=1, n=110):
    r = random.Random(graine)
    e = ""
    for i in range(n):
        x, y, t = r.uniform(-40, W + 40), r.uniform(-40, H + 40), r.uniform(0.6, 2.0)
        prof = r.uniform(0.2, 1.0)
        sc = 0.55 + 0.45 * math.sin(s * r.uniform(1.5, 3.5) + i)
        e += (f'<circle cx="{x + dx * prof:.1f}" cy="{y + dy * prof:.1f}" r="{t:.1f}" fill="#fff" '
              f'opacity="{0.25 + 0.6 * sc * prof:.2f}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>'
            '<radialGradient id="g" cx="0.5" cy="0.35" r="0.85"><stop offset="0" stop-color="#1b2152"/>'
            '<stop offset="1" stop-color="#070918"/></radialGradient>'
            '<filter id="lueur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="12"/></filter>'
            '<filter id="flou" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>'
            '<filter id="ombre"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000" flood-opacity="0.7"/></filter>'
            f'</defs><rect width="{W}" height="{H}" fill="url(#g)"/>{e}')


def fin():
    return "</svg>"


def terre(cx, cy, r, rot=0.0):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.07}" fill="#4aa3ff" opacity="0.28" filter="url(#lueur)"/>'
            f'<clipPath id="ct{int(cx)}{int(cy)}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#2f6fd6"/>'
            f'<g clip-path="url(#ct{int(cx)}{int(cy)})"><g transform="translate({rot % (2 * r) - r:.1f},0)">'
            + "".join(f'<path d="M{cx - r * 0.6 + k * 2 * r} {cy - r * 0.3} q {r * 0.3} {-r * 0.4} {r * 0.6} {-r * 0.1} '
                      f'q {r * 0.2} {r * 0.3} {-r * 0.1} {r * 0.5} q {-r * 0.4} {r * 0.1} {-r * 0.5} {-r * 0.4} Z" fill="#3fb26b"/>'
                      f'<path d="M{cx + r * 0.2 + k * 2 * r} {cy + r * 0.2} q {r * 0.4} {-r * 0.1} {r * 0.5} {r * 0.3} '
                      f'q {-r * 0.2} {r * 0.4} {-r * 0.5} {r * 0.2} Z" fill="#3fb26b"/>' for k in (-1, 0, 1))
            + f'<path d="M{cx - r * 0.25} {cy - r * 0.92} q {r * 0.25} {-r * 0.05} {r * 0.45} {r * 0.12} q {-r * 0.1} {r * 0.2} '
              f'{-r * 0.35} {r * 0.15} q {-r * 0.15} {-r * 0.1} {-r * 0.1} {-r * 0.27} Z" fill="#3fb26b"/>'
              f'<ellipse cx="{cx + r * 0.3}" cy="{cy - r * 0.8}" rx="{r * 0.22}" ry="{r * 0.04}" fill="#fff" opacity="0.7"/>'
              f'<ellipse cx="{cx - r * 0.55}" cy="{cy - r * 0.55}" rx="{r * 0.18}" ry="{r * 0.035}" fill="#fff" opacity="0.6"/>'
            + f'</g><circle cx="{cx - r * 0.35}" cy="{cy - r * 0.35}" r="{r}" fill="#fff" opacity="0.06"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#9fd0ff" stroke-width="3" opacity="0.6"/>')


def lune(cx, cy, r, cratere=0.0):
    s = (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.18}" fill="#fff3c4" opacity="0.35" filter="url(#lueur)"/>'
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#efe4bf"/>')
    for (dx, dy, k) in ((-0.3, -0.2, 0.22), (0.25, 0.1, 0.16), (-0.05, 0.35, 0.12), (0.35, -0.35, 0.1)):
        s += f'<circle cx="{cx + dx * r}" cy="{cy + dy * r}" r="{k * r}" fill="#d8cba0"/>'
    if cratere > 0:
        s += (f'<circle cx="{cx + 0.55 * r}" cy="{cy - 0.45 * r}" r="{0.16 * r * cratere}" fill="#bfae80"/>'
              f'<circle cx="{cx + 0.55 * r}" cy="{cy - 0.45 * r}" r="{0.1 * r * cratere}" fill="#a8976a"/>')
    return s


def caillou(cx, cy, r, rot=0.0, graine=3):
    rr = random.Random(graine)
    pts = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        k = rr.uniform(0.82, 1.04) * (1.45 if abs(math.cos(a)) > 0.6 else 1.0)
        pts.append((r * k * math.cos(a), r * 0.62 * k * math.sin(a)))
    s = f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f})">'
    s += f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="#8a7a6a" stroke="#5f5246" stroke-width="{max(1, r / 25):.1f}"/>'
    s += f'<polygon points="{" ".join(f"{x * 0.85 - r * 0.12:.1f},{y * 0.7 - r * 0.12:.1f}" for x, y in pts)}" fill="#9d8d7c"/>'
    for _ in range(6):
        s += f'<circle cx="{rr.uniform(-0.8, 0.8) * r:.1f}" cy="{rr.uniform(-0.3, 0.3) * r:.1f}" r="{rr.uniform(0.06, 0.14) * r:.1f}" fill="#6e6155"/>'
    return s + "</g>"


def sonde(cx, cy, e=1.0, bras=0.0, rot=0.0):
    s = f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f}) scale({e:.3f})">'
    for sx in (-1, 1):
        x0 = -90 if sx < 0 else 28
        s += f'<rect x="{x0}" y="-14" width="62" height="28" fill="#2b4a9c" stroke="#9fb6ff" stroke-width="2"/>'
        s += "".join(f'<line x1="{x0 + k}" y1="-14" x2="{x0 + k}" y2="14" stroke="#9fb6ff" stroke-width="1"/>' for k in (20, 41))
    s += '<rect x="-26" y="-26" width="52" height="52" rx="4" fill="#d9a441" stroke="#8c6420" stroke-width="2"/>'
    s += '<rect x="-26" y="-26" width="52" height="16" rx="4" fill="#e8bd62"/>'
    s += '<path d="M-14 -26 Q 0 -54 14 -26 Z" fill="#ddd"/>'
    if bras > 0:
        L = 60 * bras
        s += f'<line x1="0" y1="26" x2="0" y2="{26 + L:.1f}" stroke="#ccc" stroke-width="6"/><circle cx="0" cy="{30 + L:.1f}" r="8" fill="#ccc"/>'
    return s + "</g>"


def stade(cx, cy, l=330):
    return (f'<ellipse cx="{cx}" cy="{cy + 8}" rx="{l / 2}" ry="{l / 5}" fill="#00000055"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{l / 2}" ry="{l / 5}" fill="#c9cfd8" stroke="#8a92a0" stroke-width="3"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{l / 2.6}" ry="{l / 7.5}" fill="#3e9a4a"/>'
            f'<line x1="{cx}" y1="{cy - l / 7.5}" x2="{cx}" y2="{cy + l / 7.5}" stroke="#fff" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{l / 22}" fill="none" stroke="#fff" stroke-width="2"/>')


def anneau(x, y, s, t0, r=34):
    """Cercle orange qui apparaît puis pulse doucement."""
    k = pop(s, t0, 0.3)
    if k <= 0:
        return ""
    puls = 1 + 0.08 * math.sin((s - t0) * 6)
    return f'<circle cx="{x}" cy="{y}" r="{r * k * puls:.1f}" fill="none" stroke="{ORANGE}" stroke-width="4"/>'


def etiq(x, y, texte, s, t0, couleur="#fff", taille=18, t1=None):
    a = fondu(s, t0, 0.2, t1)
    k = pop(s, t0, 0.3)
    return groupe(etiquette(0, 0, texte, couleur, taille), x, y, max(0.01, k), opacite=a)


def mascotte(x, y, e, s, regard=(1, -1), humeur="surpris", bras=None):
    bob = 2.5 * math.sin(s * 3.2)
    cligne = (s % 3.1) < 0.12
    return nova(x, y + bob, e, regard=(0, 0.3) if cligne else regard, humeur=humeur, bras=bras)


# ----------------------------------------------------------------------------- les plans
def p1(s, D):
    """Accroche : une petite lune cachée près de la Terre (le titre est ajouté au montage)."""
    z = mix(1.0, 1.1, sortie(prog(s, 0, D + 0.3)))
    c = terre(270, 1010, 360, rot=s * 20) + lune(440, 330, 42)
    c += groupe(caillou(0, 0, 22, rot=s * 30), 150, 430, pop(s, 0.15, 0.45))
    c += anneau(150, 430, s, 0.35, 44)
    c += etiq(150, 498, "???", s, 0.5, ORANGE, 20)
    c += mascotte(340, 660, 0.78, s, regard=(-1, -1), bras=(-60, -250))
    return fond(s) + camera(c, z, 270, 520) + fin()


def p2(s, D):
    """Un astéroïde pas plus grand qu'un stade."""
    arrive = sortie(prog(s, 0, 0.7))
    c = groupe(caillou(0, 0, 92, rot=10 + s * 9), 270, mix(440, 400, arrive), mix(0.25, 1, arrive))
    st = sortie(prog(s, D * 0.35, D * 0.35 + 0.6))
    c += groupe(stade(0, 0), 270, mix(1000, 560, st))
    r = prog(s, D * 0.55, D * 0.55 + 0.5)
    if r > 0:
        x0, x1 = 135, 405
        xm = 270
        c += (f'<line x1="{mix(xm, x0, r):.1f}" y1="292" x2="{mix(xm, x1, r):.1f}" y2="292" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round"/>'
              f'<line x1="{mix(xm, x0, r):.1f}" y1="278" x2="{mix(xm, x0, r):.1f}" y2="306" stroke="{ORANGE}" stroke-width="5"/>'
              f'<line x1="{mix(xm, x1, r):.1f}" y1="278" x2="{mix(xm, x1, r):.1f}" y2="306" stroke="{ORANGE}" stroke-width="5"/>')
        c += etiq(270, 268, "40 – 100 m", s, D * 0.55 + 0.3, ORANGE, 24)
    return fond(s, dy=-s * 6) + c + fin()


def p3(s, D):
    """Il tourne autour du Soleil, juste à côté de la Terre : vu d'ici, il fait une boucle autour de nous."""
    k = prog(s, D * 0.5, D * 0.5 + 0.9)                     # passage à la vue « depuis la Terre »
    ang = math.radians(-115 + 28 * s / D)
    ex, ey = 270 + 190 * math.cos(ang), 400 + 190 * math.sin(ang)
    phi = 2 * math.pi * s / (D * 0.9)
    rx, ry = ex + 30 * math.cos(phi), ey + 16 * math.sin(phi)
    vue1 = (f'<circle cx="270" cy="400" r="190" fill="none" stroke="#ffffff44" stroke-width="2" stroke-dasharray="6 7"/>'
            f'<circle cx="270" cy="400" r="40" fill="#ffcf4a" filter="url(#lueur)"/><circle cx="270" cy="400" r="31" fill="#ffcf4a"/>'
            + etiquette(270, 462, "Sun", "#ffcf4a", 18)
            + terre(ex, ey, 17, s * 10) + caillou(rx, ry, 7, s * 40)
            + etiquette(ex - 30, ey + 44, "Earth", "#9fd0ff", 16)
            + etiq(ex + 30, ey - 46, "Kamoʻoalewa", s, D * 0.12, ORANGE, 16))
    c = groupe(vue1, opacite=1 - k)
    if k > 0:
        # vue centrée sur la Terre : la boucle se dessine
        bouc = 'M 270 285 A 160 115 0 1 1 269.9 285'
        av = prog(s, D * 0.55, D * 0.98)
        t = 2 * math.pi * av
        bx, by = 270 + 160 * math.sin(t), 400 - 115 * math.cos(t)
        vue2 = (terre(270, 400, 70, s * 15)
                + trait_progressif(bouc, av, ORANGE, 4, 1200)
                + caillou(bx, by, 14, s * 50)
                + etiquette(270, 270, "seen from Earth", "#fff", 18))
        c += groupe(vue2, opacite=k)
    return fond(s, dx=-s * 4) + c + fin()


def p4(s, D):
    """Peut-être un éclat de notre Lune, arraché par un impact."""
    t_imp = D * 0.28
    dx, dy = secousse(s, t_imp, 0.45, 7)
    c = lune(210, 420, 140, cratere=sortie(prog(s, t_imp, t_imp + 0.3)))
    m = prog(s, D * 0.05, t_imp)
    if 0 < m < 1:                                               # météorite qui arrive
        mx, my = mix(560, 287, m), mix(80, 357, m)
        c += (f'<line x1="{mx + 70:.1f}" y1="{my - 70:.1f}" x2="{mx:.1f}" y2="{my:.1f}" stroke="#ffd38a" stroke-width="5" '
              f'stroke-linecap="round" opacity="0.8"/><circle cx="{mx:.1f}" cy="{my:.1f}" r="7" fill="#fff6d0"/>')
    f = prog(s, t_imp, t_imp + 0.5)
    if 0 < f < 1:                                               # éclair de l'impact
        c += f'<circle cx="287" cy="357" r="{30 + 120 * f:.1f}" fill="#fff" opacity="{(1 - f) * 0.9:.2f}" filter="url(#lueur)"/>'
    e = sortie(prog(s, t_imp + 0.05, t_imp + 1.6))
    if e > 0:                                                   # l'éclat s'envole
        ex, ey = mix(300, 450, e), mix(340, 190, e)
        c += f'<line x1="300" y1="340" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{ORANGE}" stroke-width="3" stroke-dasharray="6 6" opacity="0.7"/>'
        c += caillou(ex, ey, 16, s * 120, 6)
    c += groupe(f'<text x="0" y="0" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="56" fill="{ORANGE}">?</text>',
                470, 150, pop(s, D * 0.6))
    c += etiq(210, 590, "Moon", s, 0.1, "#efe4bf", 18)
    return fond(s) + groupe(c, dx, dy) + fin()


def fusee(x, y, s, poussee=1.0):
    fl = 1 + 0.15 * math.sin(s * 40)
    return (f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<path d="M-14 0 Q 0 {90 * fl * poussee:.1f} 14 0 Z" fill="{ORANGE}"/>'
            f'<path d="M-8 0 Q 0 {52 * fl * poussee:.1f} 8 0 Z" fill="#fff6c0"/>'
            '<rect x="-16" y="-170" width="32" height="170" rx="6" fill="#eee"/>'
            '<rect x="-16" y="-120" width="32" height="10" fill="#c33"/>'
            '<path d="M-16 -170 Q 0 -215 16 -170 Z" fill="#d33"/>'
            '<path d="M-16 -40 L -32 0 L -16 0 Z" fill="#bbb"/><path d="M16 -40 L 32 0 L 16 0 Z" fill="#bbb"/></g>')


def p5(s, D):
    """La Chine envoie une sonde : un milliard de kilomètres plus tard, elle le rattrape."""
    cut = D * 0.42
    if s < cut:
        u = s / cut
        dx, dy = secousse(s, 0.0, 0.9, 5)
        y = 590 - 460 * doux(prog(u, 0.15, 1.0)) ** 1.6
        fumee = "".join(f'<circle cx="{270 + random.Random(i).uniform(-60, 60) * (u + 0.2):.1f}" '
                        f'cy="{605 + random.Random(i + 5).uniform(-10, 25):.1f}" r="{18 + 30 * u + i % 5 * 4:.1f}" '
                        f'fill="#cfd3e0" opacity="{0.55 * (1 - u * 0.6):.2f}"/>' for i in range(14))
        sol = (f'<path d="M0 620 Q 190 575 540 610 L 540 960 L 0 960 Z" fill="#16183a"/>'
               f'<rect x="300" y="480" width="10" height="120" fill="#444a6a"/>')
        c = sol + fumee + fusee(270, y, s) + etiq(355, y - 120, "TIANWEN-2", s, 0.2, "#fff", 17)
        return fond(s, dy=s * 30) + groupe(c, dx, dy) + fin()
    u = (s - cut) / max(0.1, D - cut)
    km = int(1_000_000_000 * sortie(prog(u, 0.05, 0.85)))
    c = sonde(mix(120, 300, sortie(u)), 400 + 8 * math.sin(s * 2), 1.15, rot=-6)
    c += compteur(270, 160, "DISTANCE", f"{km:,} km")
    c += caillou(mix(600, 470, sortie(prog(u, 0.6, 1.0))), 470, 10, s * 40)
    return fond(s, dx=-s * 120, graine=4) + c + fin()


def p6(s, D):
    """C'est le plus petit objet jamais visité par une sonde (comparaison avec les autres)."""
    cut = D * 0.4
    if s < cut:
        u = s / cut
        c = groupe(caillou(0, 0, 80, rot=s * 8), 270, 470, mix(0.45, 1.0, sortie(u)))
        c += sonde(270, mix(160, 250, sortie(u)), 0.9)
        return fond(s) + c + fin()
    u = s - cut
    objets = [("Ryugu", 900, "#7d6e62"), ("Bennu", 490, "#857464"), ("Dimorphos", 160, "#8f7f6f"), ("Kamoʻoalewa", 70, "#8a7a6a")]
    c = etiquette(270, 150, "asteroids visited by probes", "#ccd", 17)
    y = 230
    for i, (nom, taille, coul) in enumerate(objets):
        k = pop(u, 0.15 * i, 0.4)
        r = max(3, taille / 900 * 95)
        cy = y + i * 125
        c += groupe(caillou(0, 0, r / 1.2, rot=i * 30 + s * 6, graine=i + 2), 170, cy, k)
        c += groupe(etiquette(0, 0, nom, ORANGE if i == 3 else "#fff", 20, "start") +
                    etiquette(0, 26, f"≈ {taille} m" if i < 3 else "40 – 100 m", "#aab", 16, "start"), 300, cy, opacite=k)
    c += anneau(170, y + 3 * 125, u, 0.9, 26)
    return fond(s) + c + fin()


def p7(s, D):
    """Il s'est posé et a prélevé un échantillon."""
    t_c = D * 0.55
    desc = doux(prog(s, 0, t_c))
    remonte = sortie(prog(s, t_c + 0.6, D + 0.3))
    y = mix(170, 400, desc) - 120 * remonte
    bras = prog(s, t_c - 0.5, t_c)
    dx, dy = secousse(s, t_c, 0.35, 4)
    c = groupe(caillou(0, 0, 210, rot=4, graine=3), 270, 690)
    c += sonde(270, y, 1.15, bras=bras)
    p = prog(s, t_c, t_c + 1.2)
    if p > 0:
        rr = random.Random(11)
        for i in range(26):
            a = rr.uniform(math.pi * 1.05, math.pi * 1.95)
            v = rr.uniform(40, 130)
            px, py = 270 + math.cos(a) * v * sortie(p), 555 + math.sin(a) * v * sortie(p) + 60 * p * p
            c += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rr.uniform(3, 7) * (1 - 0.5 * p):.1f}" fill="#b3a38f" opacity="{1 - p:.2f}"/>'
    c += etiq(380, 520, "SAMPLE", s, t_c + 0.1, ORANGE, 22)
    c += anneau(270, 556, s, t_c + 0.05, 30)
    return fond(s) + groupe(c, dx, dy) + fin()


def p8(s, D):
    """En 2027, l'échantillon arrive sur Terre : est-ce vraiment un morceau de Lune ?"""
    c = terre(270, 1080, 420, rot=s * 12)
    ch = sortie(prog(s, 0, D * 0.45))
    x, y = mix(520, 330, ch), mix(40, 330, ch)
    if ch < 1:                                                    # traînée de plasma derrière la capsule
        for i in range(12):
            f = i / 12
            c += (f'<circle cx="{x + 75 * f:.1f}" cy="{y - 95 * f:.1f}" r="{14 * (1 - f) + 3:.1f}" '
                  f'fill="{"#fff3c0" if i < 2 else ORANGE}" opacity="{0.75 * (1 - f) * (1 - ch * 0.6):.2f}"/>')
    para = sortie(prog(s, D * 0.45, D * 0.45 + 0.5))
    y2 = y + 90 * prog(s, D * 0.45, D + 0.3)
    if para > 0:
        c += (f'<path d="M{x - 40 * para:.1f} {y2 - 60:.1f} Q {x:.1f} {y2 - 60 - 60 * para:.1f} {x + 40 * para:.1f} {y2 - 60:.1f} Z" fill="{ROSE}"/>'
              f'<line x1="{x - 40 * para:.1f}" y1="{y2 - 60:.1f}" x2="{x:.1f}" y2="{y2 - 10:.1f}" stroke="#fff" stroke-width="1.5"/>'
              f'<line x1="{x + 40 * para:.1f}" y1="{y2 - 60:.1f}" x2="{x:.1f}" y2="{y2 - 10:.1f}" stroke="#fff" stroke-width="1.5"/>')
    c += (f'<g transform="translate({x:.1f},{y2:.1f}) rotate({35 * (1 - para):.1f})">'
          f'<path d="M-20 -10 L 20 -10 L 13 22 L -13 22 Z" fill="#ddd"/>'
          f'<path d="M-26 -10 Q 0 -50 26 -10 Z" fill="{ORANGE}" opacity="{0.9 * (1 - para):.2f}"/></g>')
    c += groupe(compteur(0, 0, "SAMPLE RETURN", "2027"), 270, 140, pop(s, D * 0.3))
    c += mascotte(150, 700, 0.85, s, regard=(1, -1), humeur="surpris")
    c += groupe(lune(0, 0, 22) + f'<text x="34" y="14" font-family="Montserrat" font-weight="900" font-size="40" fill="{ORANGE}">?</text>',
                120, 430, pop(s, D * 0.62))
    return fond(s) + c + fin()


PLANS = {f"p{i}": globals()[f"p{i}"] for i in range(1, 9)}
