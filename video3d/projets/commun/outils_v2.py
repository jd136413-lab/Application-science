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


# ---------------------------------------------------------------- effets de cinéma (voir d2/postfx.py)
# Les outils (zoom_coup, eclat, objets 3D lumineux…) déposent ici leurs effets pendant le calcul d'une image ;
# fin() les écrit dans le SVG puis remet à zéro pour l'image suivante.
FX_BASE = {"bloom": 0.5, "seuil": 205, "vignette": 0.35}
_FX = {}


def fx_ajoute(**kw):
    for k, v in kw.items():
        if k == "reflets":
            _FX.setdefault("reflets", []).extend(v)
        elif k in ("centre", "seuil"):
            _FX[k] = v
        else:
            _FX[k] = max(_FX.get(k, 0), v)


def fin():
    import json as _json
    fx = dict(FX_BASE)
    for k, v in _FX.items():
        fx[k] = v if k in ("reflets", "centre", "seuil") else max(fx.get(k, 0), v)
    _FX.clear()
    return "<!--fx " + _json.dumps(fx, separators=(",", ":")) + "--></svg>"


def gros(x, y, texte, taille=44, coul="#fff", ancre="middle", contour=True):
    """Gros texte (chiffres clés) avec contour sombre pour rester lisible partout."""
    st = 'stroke="#0b0e26" stroke-width="7" paint-order="stroke" stroke-linejoin="round" ' if contour else ""
    return (f'<text x="{x}" y="{y}" text-anchor="{ancre}" font-family="Montserrat" font-weight="900" '
            f'font-size="{taille}" fill="{coul}" {st}xml:space="preserve">{texte}</text>')


def eclat(s, t0, x, y, r=60, coul="#ffffff"):
    """Petit flash circulaire (0,35 s) pour ponctuer une apparition (« ça claque »), avec un léger choc optique."""
    u = prog(s, t0, t0 + 0.35)
    if u <= 0 or u >= 1:
        return ""
    fx_ajoute(ca=0.9 * (1 - u))
    return (f'<circle cx="{x}" cy="{y}" r="{r * (0.3 + u):.1f}" fill="none" stroke="{coul}" '
            f'stroke-width="{6 * (1 - u):.1f}" opacity="{1 - u:.2f}"/>')


def zoom_coup(s, t0, force=0.06, duree=0.25):
    """Facteur de zoom bref (punch-in) à l'instant t0 : 1 → 1+force → 1."""
    u = prog(s, t0, t0 + duree)
    if 0 < u < 1:
        fx_ajoute(zoomflou=min(0.8, 7 * force * math.sin(math.pi * u)))
        return 1 + force * math.sin(math.pi * u)
    return 1.0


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
        rk = random.Random(graine * 1000 + k)      # tout ce qui concerne l'étoile k dépend seulement de k (pas de saut)
        t0 = debut + k / par_s + rk.uniform(-0.1, 0.1)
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
        # les reflets d'objectif et les chocs optiques ne doivent pas passer sur le bandeau
        a = prog(s, Dv, Dv + 0.4)
        if "reflets" in _FX:
            _FX["reflets"] = [[r[0], r[1], r[2] * (1 - a)] + list(r[3:]) for r in _FX["reflets"] if a < 1]
        _FX.pop("ca", None)
        _FX.pop("zoomflou", None)
    return c, Dv


# ---------------------------------------------------------------- objets en vraie 3D (moteur d2/r3d.c)
def _r3d():
    import sys as _sys
    try:
        import r3d as _m
    except ImportError:
        _sys.path.insert(0, os.path.join(_COMMUN, "..", "..", "d2"))
        import r3d as _m
    return _m


def soleil3d(cx, cy, r, s, couronne=1.0, reflet=0.0, rotation=4.0):
    """Soleil en volume qui bouillonne, avec couronne lumineuse ; reflet > 0 ajoute un reflet d'objectif."""
    R = _r3d()
    sc = R.Scene3D(temps=s, finesse=2 if r < 200 else 1)
    sc.sphere(cx, cy, 0, r, "soleil", rot=R.rot_y(s * rotation), grains=6.5)
    c = ""
    if couronne > 0:
        # couronne en dégradé radial (aucun bord visible), puis jets très doux qui tournent lentement
        gid = f"cour{int(cx * 7 + cy * 13 + r) % 100000}"
        c += (f'<radialGradient id="{gid}" cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 2.3:.1f}" gradientUnits="userSpaceOnUse">'
              f'<stop offset="0.38" stop-color="#FFB347" stop-opacity="{0.75 * couronne:.2f}"/>'
              f'<stop offset="0.5" stop-color="#FF8A2A" stop-opacity="{0.32 * couronne:.2f}"/>'
              f'<stop offset="0.72" stop-color="#FF6A10" stop-opacity="{0.10 * couronne:.2f}"/>'
              f'<stop offset="1" stop-color="#FF6A10" stop-opacity="0"/></radialGradient>'
              f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 2.3:.1f}" fill="url(#{gid})"/>')
        for k in range(10):
            a = math.radians(k * 36 + s * 3 + 9 * math.sin(s * 0.7 + k))
            l = r * (1.3 + 0.2 * math.sin(s * 1.3 + k * 1.7))
            c += (f'<line x1="{cx + math.cos(a) * r * 0.95:.1f}" y1="{cy + math.sin(a) * r * 0.95:.1f}" '
                  f'x2="{cx + math.cos(a) * l:.1f}" y2="{cy + math.sin(a) * l:.1f}" stroke="#FFC46B" '
                  f'stroke-width="{r * 0.1:.1f}" stroke-linecap="round" opacity="{0.16 * couronne:.2f}" filter="url(#lueur)"/>')
    if reflet > 0:
        fx_ajoute(reflets=[[cx, cy, reflet, "#ffc27a"]])
    return c + sc.svg()


def terre3d(cx, cy, r, s, tourne=12.0, depart=0.0, incl=23.4, lumiere=(-1.0, -0.25, -0.55), nuages=0.75, villes=1.0,
            atmo=1.0, z=0.0):
    """Terre en volume : continents, nuages qui glissent, villes allumées côté nuit, atmosphère bleue au bord.
    tourne = degrés par seconde ; incl = inclinaison de l'axe (vers la droite) ; lumiere = direction VERS le Soleil."""
    R = _r3d()
    sc = R.Scene3D(temps=s, lumiere=lumiere)
    sc.sphere(cx, cy, z, r, "terre", rot=R.rot_z(incl) @ R.rot_y(depart + s * tourne), nuages=nuages, villes=villes)
    c = ""
    if atmo > 0:
        gid = f"atm{int(cx * 7 + cy * 13 + r) % 100000}"
        c += (f'<radialGradient id="{gid}" cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.22:.1f}" gradientUnits="userSpaceOnUse">'
              f'<stop offset="0.78" stop-color="#5aaaff" stop-opacity="{0.55 * atmo:.2f}"/>'
              f'<stop offset="1" stop-color="#5aaaff" stop-opacity="0"/></radialGradient>'
              f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.22:.1f}" fill="url(#{gid})"/>')
    return c + sc.svg()


def lune3d(cx, cy, r, s, lumiere=(-0.6, -0.4, -0.7), teinte="#d6d0c2", tourne=2.0, crateres=2.6, halo=0.0):
    R = _r3d()
    sc = R.Scene3D(temps=s, lumiere=lumiere)
    sc.sphere(cx, cy, 0, r, "lune", couleur=teinte, rot=R.rot_y(20 + s * tourne), crateres=crateres)
    c = ""
    if halo > 0:
        gid = f"hal{int(cx * 7 + cy * 13 + r) % 100000}"
        c += (f'<radialGradient id="{gid}" cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.8:.1f}" gradientUnits="userSpaceOnUse">'
              f'<stop offset="0.5" stop-color="#fff2c4" stop-opacity="{0.4 * halo:.2f}"/>'
              f'<stop offset="1" stop-color="#fff2c4" stop-opacity="0"/></radialGradient>'
              f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.8:.1f}" fill="url(#{gid})"/>')
    return c + sc.svg()


def point_sur_sphere(cx, cy, r, lat, lon, rot):
    """Position à l'écran d'un lieu (latitude, longitude en degrés) d'une sphère tournée par « rot » ;
    renvoie (x, y, visible)."""
    la, lo = math.radians(lat), math.radians(lon)
    p = (math.cos(la) * math.sin(lo), -math.sin(la), -math.cos(la) * math.cos(lo))
    m = rot
    q = [m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] for i in range(3)]
    return cx + r * q[0], cy + r * q[1], q[2] < -0.05


def neige_profonde(s, graine=5, densite=1.0, zone_y=(0, H), vent=8.0, couches=(0, 1, 2)):
    """Neige en 3 profondeurs : loin (petits flocons lents), milieu, près (gros flocons flous et rapides)."""
    c = ""
    for couche, (n, taille, vit, op, flou) in enumerate(((50, 1.3, 22, 0.55, False), (34, 2.4, 42, 0.8, False),
                                                         (10, 7.0, 95, 0.75, True))):
        if couche not in couches:
            continue
        r = random.Random(graine * 10 + couche)
        h = zone_y[1] - zone_y[0] + 40
        for i in range(int(n * densite)):
            x0, y0, t = r.uniform(-20, W + 20), r.uniform(0, h), r.uniform(0.8, 1.25)
            y = (y0 + s * vit * t) % h + zone_y[0] - 20
            x = (x0 + s * vent * t * (1 + couche) + 10 * (1 + couche) * math.sin(s * 1.1 + i)) % (W + 40) - 20
            f = ' filter="url(#flou)"' if flou else ""
            c += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{taille * t:.1f}" fill="#fff" opacity="{op:.2f}"{f}/>'
    return c


def souffle(x, y, e, s, periode=1.6):
    """Petits nuages de buée qui sortent de la bouche de la mascotte (pieds en x, y ; échelle e)."""
    bob = 2.5 * math.sin(s * 3.2)
    bx, by = x + 6 * e, y + bob - 160 * e
    c = ""
    for k in range(2):
        u = ((s + k * periode / 2) % periode) / periode
        if u > 0.85:
            continue
        r = (6 + 22 * u) * e
        c += (f'<circle cx="{bx + 40 * u * e:.1f}" cy="{by - 30 * u * e:.1f}" r="{r:.1f}" fill="#eef4ff" '
              f'opacity="{0.55 * (1 - u / 0.85):.2f}" filter="url(#flou)"/>')
    return c


def molecules_eau3d(liste, s, lumiere=(-0.8, -1.0, -0.9)):
    """Molécules d'eau en volume (1 oxygène + 2 hydrogènes) qui tournent sur elles-mêmes.
    liste : (x, y, z, r, graine, couleur_oxygene) ; r = rayon de l'oxygène à l'écran ; z = profondeur."""
    R = _r3d()
    sc = R.Scene3D(temps=s, lumiere=lumiere)
    for (x, y, z, r, g, coul) in liste:
        rg = random.Random(g)
        ax, ay, az = rg.uniform(0, 360), rg.uniform(0, 360), rg.uniform(0, 360)
        va, vb = rg.uniform(-60, 60), rg.uniform(-60, 60)
        m = R.rot_y(ay + s * va) @ R.rot_x(ax + s * vb) @ R.rot_z(az)
        k = 1000.0 / (1000.0 + z)
        sc.sphere(x, y, z, r, "plastique", coul, brillance=0.55)
        for sg in (1, -1):
            d = m @ [sg * math.sin(math.radians(52)) * r * 1.05, math.cos(math.radians(52)) * r * 1.05, 0]
            # (d est en unités de scène à la profondeur de la molécule ; on le ramène à l'écran)
            sc.sphere(x + d[0] * k, y + d[1] * k, z + d[2], r * 0.62, "plastique", "#f4f6fb", brillance=0.55)
    return sc.svg()


def adn3d(points, s, ep=6.0, vitesse=3.0, brins=("#3D7BFF", "#FF5A8A"), bases=("#FFD84A", "#5FE3B0"), pas_barreau=3,
          tour=0.55, lumiere=(-0.7, -1.0, -0.9), scene=None):
    """Double hélice d'ADN en volume le long d'un chemin (liste de (x, y) à l'écran) : deux brins en tubes qui
    s'enroulent vraiment en 3D (l'un passe devant l'autre), et des barreaux bicolores (paires de bases).
    ep = demi-écart entre les brins ; tour = rotation (radians) entre deux points ; vitesse = rotation dans le temps."""
    if len(points) < 2:
        return ""
    R = _r3d()
    sc = scene or R.Scene3D(temps=s, lumiere=lumiere)
    b1, b2 = [], []
    for i, (x, y) in enumerate(points):
        a = points[max(0, i - 1)]
        b = points[min(len(points) - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        n = math.hypot(tx, ty) or 1
        nx, ny = -ty / n, tx / n
        ph = i * tour + s * vitesse
        ox, oy, oz = nx * ep * math.cos(ph), ny * ep * math.cos(ph), ep * math.sin(ph)
        b1.append((x + ox, y + oy, oz))
        b2.append((x - ox, y - oy, -oz))
    rt = ep * 0.32
    for i in range(len(points) - 1):
        sc.capsule(b1[i], b1[i + 1], rt, "plastique", brins[0], brillance=0.6)
        sc.capsule(b2[i], b2[i + 1], rt, "plastique", brins[1], brillance=0.6)
        if i % pas_barreau == 0:
            m = tuple((p + q) / 2 for p, q in zip(b1[i], b2[i]))
            sc.capsule(b1[i], m, rt * 0.55, "plastique", bases[0], brillance=0.4)
            sc.capsule(m, b2[i], rt * 0.55, "plastique", bases[1], brillance=0.4)
    return "" if scene else sc.svg()


def planete3d(cx, cy, r, s, sorte="jupiter", lumiere=(-1.0, -0.3, -0.6), tourne=15.0):
    """Jupiter, Neptune (planètes gazeuses à bandes) ou Pluton (glace beige cratérisée)."""
    R = _r3d()
    sc = R.Scene3D(temps=s, lumiere=lumiere)
    if sorte == "jupiter":
        sc.sphere(cx, cy, 0, r, "gazeuse", "#d9a46c", rot=R.rot_z(3) @ R.rot_y(s * tourne), bandes=9)
    elif sorte == "neptune":
        sc.sphere(cx, cy, 0, r, "gazeuse", "#4a78e6", rot=R.rot_z(28) @ R.rot_y(s * tourne), bandes=3)
    else:
        sc.sphere(cx, cy, 0, r, "lune", couleur="#d7bf9f", rot=R.rot_y(-30 + s * tourne * 0.3), crateres=1.6)
    return sc.svg()


def plasma3d(s, cx, cy, R, n=200, graine=4, zoom=1.0, couleurs=("#ff8a3c", "#ffb35c", "#ff6a2a"), taille=5.0, agite=3.0):
    """Nuée de particules en volume (plasma, foule d'atomes) dans une boule de rayon R : profondeur réelle,
    les plus proches sont plus grosses ; zoom > 1 rapproche la caméra (les particules s'écartent du centre)."""
    R3 = _r3d()
    sc = R3.Scene3D(temps=s, lumiere=(-0.6, -0.8, -1.0), finesse=2)
    r = random.Random(graine)
    pts = []
    for i in range(n):
        u, v, w = r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)
        while u * u + v * v + w * w > 1:
            u, v, w = r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)
        x = cx + (u * R + agite * math.sin(s * 9 + i)) * zoom
        y = cy + (v * R + agite * math.cos(s * 8 + i * 1.3)) * zoom
        z = w * R * 1.2 - (zoom - 1) * 300
        if z < -800:
            continue
        pts.append((z, x, y, i))
    for z, x, y, i in sorted(pts, reverse=True):
        sc.sphere(x, y, z, taille * zoom, "plastique", couleurs[i % len(couleurs)], brillance=0.5)
    return sc.svg()


def fondu_fin(svg, s, Dv, duree=0.4):
    """Fait disparaître en douceur un élément quand le bandeau de fin arrive (au lieu de le couper net)."""
    a = 1 - prog(s, Dv, Dv + duree)
    return "" if a <= 0.001 else (svg if a >= 0.999 else f'<g opacity="{a:.3f}">{svg}</g>')
