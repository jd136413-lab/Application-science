# Outils de dessin communs aux vidéos « grille qualité v2 » (13/12/2026, claude/etude-attention-videos.md).
# À exécuter APRÈS projets/asteroide/outils_dessin.py (W, H, ORANGE, groupe, pop, prog, mascotte, etiquette…).
# Repère 540 × 960. Titre d'accroche (plans 1-2) vers y = 135-270, sous-titres vers y = 595-690,
# rien d'important à x > 390 sous y = 420 (boutons des applis).
import math
import random

JAUNE = "#FFD84A"
CYAN = "#5FE3FF"
VERT = "#3FCB6E"
ROUGE = "#FF5A5A"


def ouvrir(haut="#141a4a", bas="#2a1f55", etoiles=0, graine=1, s=0.0):
    """Début du SVG : dégradé vertical + filtres communs + étoiles facultatives."""
    r = random.Random(graine)
    e = ""
    for i in range(etoiles):
        x, y, t = r.uniform(0, W), r.uniform(0, H * 0.8), r.uniform(0.5, 1.8)
        sc = 0.55 + 0.45 * math.sin(s * r.uniform(1.5, 3.5) + i)
        e += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{t:.1f}" fill="#fff" opacity="{0.2 + 0.6 * sc * t / 1.8:.2f}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>'
            f'<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{haut}"/>'
            f'<stop offset="1" stop-color="{bas}"/></linearGradient>'
            '<filter id="lueur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="12"/></filter>'
            '<filter id="flou" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>'
            '<filter id="ombre"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000" flood-opacity="0.7"/></filter>'
            f'</defs><rect width="{W}" height="{H}" fill="url(#g)"/>{e}')


def gros(x, y, texte, taille=44, coul="#fff", ancre="middle", contour=True):
    """Gros texte (chiffres clés) avec contour sombre pour rester lisible partout."""
    st = 'stroke="#0b0e26" stroke-width="7" paint-order="stroke" stroke-linejoin="round" ' if contour else ""
    return (f'<text x="{x}" y="{y}" text-anchor="{ancre}" font-family="Montserrat" font-weight="900" '
            f'font-size="{taille}" fill="{coul}" {st}xml:space="preserve">{texte}</text>')


def eclat(s, t0, x, y, r=60, coul="#ffffff"):
    """Petit flash circulaire (0,35 s) pour ponctuer une apparition (« ça claque »)."""
    u = prog(s, t0, t0 + 0.35)
    if u <= 0 or u >= 1:
        return ""
    return (f'<circle cx="{x}" cy="{y}" r="{r * (0.3 + u):.1f}" fill="none" stroke="{coul}" '
            f'stroke-width="{6 * (1 - u):.1f}" opacity="{1 - u:.2f}"/>')


def zoom_coup(s, t0, force=0.06, duree=0.25):
    """Facteur de zoom bref (punch-in) à l'instant t0 : 1 → 1+force → 1."""
    u = prog(s, t0, t0 + duree)
    return 1 + force * math.sin(math.pi * u) if 0 < u < 1 else 1.0


def filante(x, y, ang, long, avance, ep=3.2, coul="#ffffff", id_=0):
    """Étoile filante : tête brillante + traînée dégradée. avance 0 → 1 (naissance → disparition)."""
    if avance <= 0 or avance >= 1:
        return ""
    a = math.radians(ang)
    d = long * min(1, avance * 2.2)
    hx, hy = x + math.cos(a) * long * avance * 1.4, y + math.sin(a) * long * avance * 1.4
    tx, ty = hx - math.cos(a) * d, hy - math.sin(a) * d
    op = min(1, (1 - avance) * 3)
    return (f'<linearGradient id="fg{id_}" gradientUnits="userSpaceOnUse" x1="{tx:.1f}" y1="{ty:.1f}" x2="{hx:.1f}" y2="{hy:.1f}">'
            f'<stop offset="0" stop-color="{coul}" stop-opacity="0"/><stop offset="1" stop-color="{coul}" stop-opacity="{op:.2f}"/></linearGradient>'
            f'<line x1="{tx:.1f}" y1="{ty:.1f}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="url(#fg{id_})" stroke-width="{ep}" stroke-linecap="round"/>'
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{ep * 0.9:.1f}" fill="#fff" opacity="{op:.2f}"/>')


def pluie(s, debut=0.0, par_s=4.0, graine=7, radiant=(270, 60), zone=(0, 80, W, 560), duree=(0.6, 1.0), longueur=(110, 210)):
    """Pluie d'étoiles filantes qui partent d'un radiant (densité par_s par seconde)."""
    r = random.Random(graine)
    c = ""
    n = int((s - debut) * par_s) + 3
    for k in range(max(0, n - 12), n):
        t0 = debut + k / par_s + r.uniform(-0.1, 0.1)
        rk = random.Random(graine * 1000 + k)
        x, y = rk.uniform(zone[0], zone[2]), rk.uniform(zone[1], zone[3])
        ang = math.degrees(math.atan2(y - radiant[1], x - radiant[0]))
        du = rk.uniform(*duree)
        c += filante(x, y, ang, rk.uniform(*longueur), (s - t0) / du, rk.uniform(2.4, 3.6), id_=f"{graine}_{k}")
    return c


def flocons(s, n=60, graine=5, vitesse=40, zone_y=(0, H)):
    r = random.Random(graine)
    c = ""
    for i in range(n):
        x0, y0, t = r.uniform(0, W), r.uniform(*zone_y), r.uniform(1.2, 3.2)
        y = (y0 + s * vitesse * t / 2) % (zone_y[1] - zone_y[0]) + zone_y[0]
        x = x0 + 12 * math.sin(s * 1.3 + i)
        c += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{t:.1f}" fill="#fff" opacity="0.85"/>'
    return c


def soleil(cx, cy, r, s=0.0):
    """Soleil vivant : halo, disque, rayons qui tournent lentement."""
    ray = "".join(f'<line x1="0" y1="{-r * 1.12:.1f}" x2="0" y2="{-r * 1.38:.1f}" stroke="#FFD84A" stroke-width="{r * 0.07:.1f}" '
                  f'stroke-linecap="round" transform="rotate({k * 30 + s * 12:.1f})"/>' for k in range(12))
    return (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.6:.1f}" fill="#FFB020" opacity="0.35" filter="url(#lueur)"/>'
            f'<g transform="translate({cx},{cy})">{ray}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFC23A"/>'
            f'<circle cx="{cx - r * 0.25:.1f}" cy="{cy - r * 0.25:.1f}" r="{r * 0.6:.1f}" fill="#FFE07A" opacity="0.7"/>')


def horloge(x, y, r, heures, minutes=0, coul="#fff"):
    ah = math.radians((heures % 12) * 30 + minutes * 0.5 - 90)
    am = math.radians(minutes * 6 - 90)
    g = "".join(f'<line x1="{x + math.cos(math.radians(k * 30)) * r * 0.82:.1f}" y1="{y + math.sin(math.radians(k * 30)) * r * 0.82:.1f}" '
                f'x2="{x + math.cos(math.radians(k * 30)) * r * 0.95:.1f}" y2="{y + math.sin(math.radians(k * 30)) * r * 0.95:.1f}" '
                f'stroke="#0b0e26" stroke-width="3"/>' for k in range(12))
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{coul}" stroke="#0b0e26" stroke-width="5"/>{g}'
            f'<line x1="{x}" y1="{y}" x2="{x + math.cos(ah) * r * 0.5:.1f}" y2="{y + math.sin(ah) * r * 0.5:.1f}" stroke="#0b0e26" stroke-width="6" stroke-linecap="round"/>'
            f'<line x1="{x}" y1="{y}" x2="{x + math.cos(am) * r * 0.75:.1f}" y2="{y + math.sin(am) * r * 0.75:.1f}" stroke="#0b0e26" stroke-width="4" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y}" r="5" fill="{ORANGE}"/>')


def bulle(x, y, texte, k=1.0, coul="#fff", taille=20):
    """Bulle de pensée/parole de la mascotte."""
    l = 18 + len(texte) * taille * 0.56
    return groupe(f'<rect x="{-l / 2:.1f}" y="-26" width="{l:.1f}" height="44" rx="22" fill="{coul}"/>'
                  f'<path d="M-8 16 L 0 34 L 10 16 Z" fill="{coul}"/>'
                  f'<text x="0" y="5" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="{taille}" '
                  f'fill="#0b0e26" xml:space="preserve">{texte}</text>', x, y, max(0.01, k))


def assombrir(s, t0, op=0.6):
    return f'<rect width="{W}" height="{H}" fill="#05061a" opacity="{op * prog(s, t0, t0 + 0.4):.2f}"/>'


def avec_bandeau(c, s, D):
    """À la fin du dernier plan : assombrit puis affiche le bandeau Google Play (fin_novastem.py)."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    if s > Dv:
        c += assombrir(s, Dv) + bandeau(s, Dv + 0.1)
    return c, Dv
