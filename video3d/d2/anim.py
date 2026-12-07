"""Petits outils d'animation pour le moteur 2D : temps, courbes d'accélération, apparitions."""
import math


def borne(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(s, debut, fin):
    """Avancement 0 → 1 entre deux instants (en secondes)."""
    if fin <= debut:
        return 1.0 if s >= fin else 0.0
    return borne((s - debut) / (fin - debut))


def lisse(x):
    x = borne(x)
    return x * x * (3 - 2 * x)


def doux(x):          # ease in-out plus marqué
    x = borne(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def sortie(x):        # ease out (décélère)
    x = borne(x)
    return 1 - (1 - x) ** 3


def rebond(x):        # ease out back : dépasse un peu puis se pose (apparitions « pop »)
    x = borne(x)
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def mix(a, b, t):
    return a + (b - a) * t


def pop(s, t0, duree=0.35):
    """Échelle d'apparition : 0 avant t0, rebondit jusqu'à 1."""
    return 0.0 if s < t0 else rebond(prog(s, t0, t0 + duree))


def fondu(s, t0, duree=0.25, t1=None, sortie_d=0.25):
    """Opacité : apparaît à t0, disparaît à t1 si donné."""
    a = prog(s, t0, t0 + duree)
    if t1 is not None:
        a *= 1 - prog(s, t1, t1 + sortie_d)
    return a


def groupe(contenu, x=0.0, y=0.0, echelle=1.0, rotation=0.0, opacite=1.0, cx=None, cy=None):
    """Enveloppe SVG : déplace, tourne et met à l'échelle autour de (cx, cy) (par défaut le point (x, y))."""
    if opacite <= 0.001 or echelle <= 0.001:
        return ""
    cx = x if cx is None else cx
    cy = y if cy is None else cy
    tr = f"translate({x:.2f},{y:.2f})"
    if rotation:
        tr += f" rotate({rotation:.2f})"
    if echelle != 1:
        tr += f" scale({echelle:.4f})"
    op = f' opacity="{opacite:.3f}"' if opacite < 0.999 else ""
    return f'<g transform="{tr}"{op}>{contenu}</g>'


def camera(contenu, zoom=1.0, cx=270, cy=480, dx=0.0, dy=0.0):
    """Mouvement de caméra : zoom autour de (cx, cy) puis décalage."""
    return (f'<g transform="translate({cx + dx:.2f},{cy + dy:.2f}) scale({zoom:.4f}) translate({-cx},{-cy})">'
            f'{contenu}</g>')


def trait_progressif(d, avance, couleur="#fff", epaisseur=4, longueur=1000, pointilles=None):
    """Chemin SVG qui se dessine (avance 0 → 1)."""
    if avance <= 0:
        return ""
    dash = f'stroke-dasharray="{longueur}" stroke-dashoffset="{longueur * (1 - avance):.1f}"'
    if pointilles:
        # pointillés + révélation progressive : masque via une copie pleine découpée
        return (f'<path d="{d}" stroke="{couleur}" stroke-width="{epaisseur}" fill="none" stroke-linecap="round" '
                f'stroke-dasharray="{pointilles}" opacity="{min(1, avance * 3):.2f}"/>')
    return (f'<path d="{d}" pathLength="{longueur}" stroke="{couleur}" stroke-width="{epaisseur}" fill="none" '
            f'stroke-linecap="round" {dash}/>')


def secousse(s, t0, duree=0.5, force=6.0):
    """Petit tremblement de caméra (décalage x, y)."""
    if not (t0 <= s <= t0 + duree):
        return 0.0, 0.0
    k = (1 - (s - t0) / duree) * force
    return k * math.sin(s * 83), k * math.cos(s * 71)
