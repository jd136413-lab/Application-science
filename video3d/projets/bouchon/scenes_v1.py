# Plans de la vidéo « Le bouchon fantôme » (17/12/2026, série « Qui gagne ? » / format court qui boucle).
# Exécuté par projets/bouchon-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : vue du dessus d'un circuit rond (comme l'expérience de Sugiyama et al., 2008 : 22 voitures, 230 m).
# La circulation est SIMULÉE (modèle « vitesse optimale » de Bando : chaque conducteur vise une vitesse qui dépend
# de la distance à la voiture de devant, avec un temps de réaction). Une seule voiture freine un peu au début du
# plan p2 : la vague de freinage grossit et recule. Couleur des voitures = leur vitesse (vert → rouge).
# Le temps de la simulation suit la vidéo entière (T0 = début du plan, fourni par le moteur 2D), accéléré × 3.
import math
import os

import numpy as np

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

T = {
    "en": {"n": "22 cars · 230 m", "accel": "SPEED ×3", "freine": "BRAKES", "recule": "the jam moves back",
           "avancent": "cars move forward", "japon": "Japan, 2008", "vraies": "real cars, real drivers",
           "personne": "nobody caused it", "distance": "KEEP YOUR DISTANCE", "vite": "fast", "arret": "stopped",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play",
           "ecart": "1 car every 10 m · {v} km/h", "graphe": "speed of the white car", "kmh": "km/h",
           "recule_v": "the jam moves back", "recule_v2": "at {v} km/h", "avancent_v": "cars move forward",
           "avancent_v2": "up to {v} km/h",
           "temps": "time", "plus_fort": "brakes harder", "blanche": "the white car"},
    "fr": {"n": "22 voitures · 230 m", "accel": "ACCÉLÉRÉ ×3", "freine": "FREINE", "recule": "le bouchon recule",
           "avancent": "les voitures avancent", "japon": "Japon, 2008", "vraies": "vraies voitures, vrais conducteurs",
           "personne": "personne ne l'a causé", "distance": "GARDE TES DISTANCES", "vite": "rapide", "arret": "à l'arrêt",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play",
           "ecart": "1 voiture tous les 10 m · {v} km/h", "graphe": "vitesse de la voiture blanche", "kmh": "km/h",
           "recule_v": "le bouchon recule", "recule_v2": "à {v} km/h", "avancent_v": "les voitures avancent",
           "avancent_v2": "jusqu'à {v} km/h",
           "temps": "temps", "plus_fort": "freine plus fort", "blanche": "la voiture blanche"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())

CALAGE, T0 = None, 0.0          # remplis par d2/moteur.py avant chaque plan

# ----------------------------------------------------------------------------- simulation de la circulation
NB, CIRC = 22, 230.0           # comme l'expérience de 2008
VMAX, HC, A_REAC = 11.0, 10.0, 1.3
ACCEL = 3.0                    # la simulation va 3 fois plus vite que la vidéo (affiché à l'écran)
DT = 0.02
_SIM = {}


def v_opt(h):
    return VMAX / 2 * (np.tanh((h - HC) / 2.4) + np.tanh(HC / 2.4))


def _debut(pid):
    if not CALAGE:
        return {"p1": 0.0, "p2": 3.6, "p3": 5.4, "p4": 8.6, "p5": 13.6, "p6": 19.0}.get(pid, 0.0)
    p = next(q for q in CALAGE["plans"] if q["id"] == pid)
    return p["debut_image"] / CALAGE["ips"]


def simulation():
    """Positions (m) et vitesses (m/s) de chaque voiture, toutes les DT secondes de simulation."""
    if "x" in _SIM:
        return _SIM
    x = np.linspace(0, CIRC, NB, endpoint=False)
    v = np.full(NB, float(v_opt(CIRC / NB)))
    xs, vs, fr = [], [], []
    for k in range(int(130 / DT)):
        t = k * DT
        h = (np.roll(x, -1) - x) % CIRC
        acc = A_REAC * (v_opt(h) - v)
        freine = 1.0 <= t < 2.6                  # la voiture n° 0 freine doucement pendant 1,6 s
        if freine:
            acc[0] = -2.2
        v = np.maximum(v + acc * DT, 0.0)
        x = (x + v * DT) % CIRC
        xs.append(x.copy())
        vs.append(v.copy())
        fr.append(freine)
    _SIM.update(x=np.array(xs), v=np.array(vs), f=np.array(fr))
    return _SIM


def etat(t_video):
    """État de la circulation à l'instant t_video (secondes depuis le début de la vidéo)."""
    S = simulation()
    t_sim = max(0.0, (t_video - _debut("p2")) * ACCEL)            # avant p2 : circulation fluide
    k = min(len(S["x"]) - 1, int(t_sim / DT))
    if t_sim <= 0:
        x0 = np.linspace(0, CIRC, NB, endpoint=False)
        return ((x0 + float(v_opt(CIRC / NB)) * (t_video - _debut("p2")) * ACCEL) % CIRC,
                np.full(NB, float(v_opt(CIRC / NB))), False)
    return S["x"][k], S["v"][k], bool(S["f"][k])


# ----------------------------------------------------------------------------- dessin
CX, CY, RC = 270, 492, 116       # centre et rayon du circuit (repère 540 × 960) ; 18/12 v2 : plus petit, entre le panneau et les sous-titres
LARG = 34


def couleur_vitesse(v):
    """Vert (rapide) → jaune → rouge (à l'arrêt)."""
    u = max(0.0, min(1.0, v / 9.0))
    if u > 0.5:
        k = (u - 0.5) * 2
        r, g, b = mix(255, 63, k), mix(216, 203, k), mix(74, 110, k)
    else:
        k = u * 2
        r, g, b = mix(255, 255, k), mix(70, 216, k), mix(70, 74, k)
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"


def decor(s):
    c = (f'<circle cx="{CX}" cy="{CY}" r="{RC + 44}" fill="#5cb85c" opacity="0.35"/>'
         f'<circle cx="{CX}" cy="{CY}" r="{RC + LARG / 2 + 6}" fill="#e9eef5"/>'
         f'<circle cx="{CX}" cy="{CY}" r="{RC + LARG / 2}" fill="#4a5063"/>'
         f'<circle cx="{CX}" cy="{CY}" r="{RC - LARG / 2}" fill="#e9eef5"/>'
         f'<circle cx="{CX}" cy="{CY}" r="{RC - LARG / 2 - 6}" fill="#7cc96f"/>'
         f'<circle cx="{CX}" cy="{CY}" r="{RC}" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="10 12" opacity="0.7"/>')
    # quelques arbres au milieu de la pelouse
    for (dx, dy, r) in ((-60, -40, 26), (40, -70, 20), (70, 30, 28), (-30, 60, 22), (0, -5, 16)):
        c += (f'<circle cx="{CX + dx + 3}" cy="{CY + dy + 4}" r="{r}" fill="#000" opacity="0.15"/>'
              f'<circle cx="{CX + dx}" cy="{CY + dy}" r="{r}" fill="#3e9b48"/>'
              f'<circle cx="{CX + dx - r * 0.3}" cy="{CY + dy - r * 0.3}" r="{r * 0.55}" fill="#5bbd5e"/>')
    return c


def voiture(xm, v, freine=False, marquee=False, e=RC / 172, blanche=False):
    """Petite voiture vue du dessus à la position xm (m) sur le circuit (sens des aiguilles d'une montre).
    18/12 : la voiture n° 0 est blanche (on suit sa vitesse dans le graphique du haut)."""
    a = xm / CIRC * 2 * math.pi - math.pi / 2
    px, py = CX + RC * math.cos(a), CY + RC * math.sin(a)
    rot = math.degrees(a) + 90
    col = "#ffffff" if blanche else couleur_vitesse(v)
    c = (f'<g transform="translate({px:.1f},{py:.1f}) rotate({rot:.1f}) scale({e:.2f})">'
         '<rect x="-7.5" y="-13" width="15" height="26" rx="5" fill="#000" opacity="0.25" transform="translate(1.5,2)"/>'
         f'<rect x="-7.5" y="-13" width="15" height="26" rx="5" fill="{col}" stroke="#1d2233" stroke-width="1.5"/>'
         '<rect x="-5.5" y="-8" width="11" height="6" rx="2" fill="#1d2233" opacity="0.8"/>'
         '<rect x="-5.5" y="4" width="11" height="4" rx="1.5" fill="#1d2233" opacity="0.6"/>')
    if freine:
        c += ('<circle cx="-5" cy="12.5" r="3.5" fill="#ff2a2a"/><circle cx="5" cy="12.5" r="3.5" fill="#ff2a2a"/>'
              '<circle cx="0" cy="16" r="11" fill="#ff2a2a" opacity="0.35" filter="url(#flou)"/>')
    c += "</g>"
    if marquee:
        c += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{20 + 2 * math.sin(xm):.1f}" fill="none" stroke="#fff" stroke-width="3"/>'
    return c


def voitures(t, marquer=False, e=RC / 172):
    x, v, fr = etat(t)
    c = ""
    for i in range(NB):
        c += voiture(x[i], v[i], freine=(fr and i == 0) or (v[i] < 3.0 and t > _debut("p2")), marquee=marquer and i == 0, e=e,
                     blanche=(i == 0))
    return c, x, v


def legende(s, t0=0.0):
    """Petite légende des couleurs (en bas à gauche, hors de la colonne des boutons)."""
    k = fondu(s, t0, 0.3)
    if k <= 0:
        return ""
    c = ('<defs><linearGradient id="lv" x1="0" x2="1"><stop offset="0" stop-color="#ff4646"/>'
         '<stop offset="0.5" stop-color="#ffd84a"/><stop offset="1" stop-color="#3fcb6e"/></linearGradient></defs>'
         '<rect x="0" y="0" width="150" height="12" rx="6" fill="url(#lv)"/>'
         f'<text x="0" y="30" font-family="Montserrat" font-weight="800" font-size="13" fill="#fff">{T["arret"]}</text>'
         f'<text x="150" y="30" text-anchor="end" font-family="Montserrat" font-weight="800" font-size="13" fill="#fff">{T["vite"]}</text>')
    return groupe(c, 40, 712, opacite=k)


def badge_accel(s, t0=0.0):
    k = fondu(s, t0, 0.3)
    return groupe(f'<rect x="-62" y="-15" width="124" height="30" rx="15" fill="#0b0e26" opacity="0.75"/>'
                  f'<text x="0" y="6" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="15" '
                  f'fill="{JAUNE}">{T["accel"]}</text>', 452, 322, opacite=k) if k > 0 else ""


def fond_ciel(s):
    return ouvrir("#3a86d6", "#2a5fa8", 0, 1, s)


def arc_fleche(r, a0, a1, coul, ep=5):
    """Flèche courbe le long du circuit, de l'angle a0 à a1 (degrés, 0 = en haut, sens horaire positif)."""
    pts = []
    n = 24
    for i in range(n + 1):
        a = math.radians(mix(a0, a1, i / n) - 90)
        pts.append((CX + r * math.cos(a), CY + r * math.sin(a)))
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    ax, ay = pts[-1]
    bx, by = pts[-2]
    ang = math.atan2(ay - by, ax - bx)
    t1 = (ax - 14 * math.cos(ang - 0.5), ay - 14 * math.sin(ang - 0.5))
    t2 = (ax - 14 * math.cos(ang + 0.5), ay - 14 * math.sin(ang + 0.5))
    return (f'<path d="{d}" fill="none" stroke="{coul}" stroke-width="{ep}" stroke-linecap="round"/>'
            f'<polygon points="{ax:.1f},{ay:.1f} {t1[0]:.1f},{t1[1]:.1f} {t2[0]:.1f},{t2[1]:.1f}" fill="{coul}"/>')


def angle_bouchon(x, v):
    """Angle (degrés depuis le haut) du centre du bouchon : la voiture la plus lente."""
    i = int(np.argmin(v))
    return x[i] / CIRC * 360


def t_sim(t_video):
    return max(0.0, (t_video - _debut("p2")) * ACCEL)


def _fin_video():
    if CALAGE:
        return CALAGE["total_images"] / CALAGE["ips"]
    return 24.0


def panneau(t, s, t0=0.0):
    """18/12 : graphique en direct de la vitesse de la voiture blanche (km/h) : elle roule, s'arrête, repart."""
    k = fondu(s, t0, 0.3)
    if k <= 0:
        return ""
    S = simulation()
    ts = t_sim(t)
    tmax = max(10.0, (_fin_video() - QUEUE_BANDEAU - _debut("p2")) * ACCEL)
    gx0, gx1, gy0, gy1, vmax = 62, 372, 204, 316, 45.0
    c = '<rect x="22" y="168" width="496" height="176" rx="18" fill="#0b0e26" opacity="0.72"/>'
    c += f'<text x="40" y="191" font-family="Montserrat" font-weight="800" font-size="15" fill="#fff">{T["graphe"]} ({T["kmh"]})</text>'
    for vv in (10, 20, 30, 40):
        y = gy1 - (gy1 - gy0) * vv / vmax
        c += (f'<line x1="{gx0}" y1="{y:.1f}" x2="{gx1}" y2="{y:.1f}" stroke="#8890b0" stroke-width="1" stroke-dasharray="4 5"/>'
              f'<text x="{gx0 - 6}" y="{y + 4:.1f}" text-anchor="end" font-family="Montserrat" font-weight="700" font-size="11" fill="#c8cce0">{vv}</text>')
    c += f'<polyline points="{gx0},{gy0 - 6} {gx0},{gy1} {gx1 + 6},{gy1}" fill="none" stroke="#fff" stroke-width="2"/>'
    c += f'<text x="{gx1}" y="{gy1 + 18}" text-anchor="end" font-family="Montserrat" font-weight="700" font-size="11" fill="#c8cce0">{T["temps"]}</text>'
    n = int(ts / DT)
    v0 = S["v"][:max(1, n), 0] * 3.6
    pas = max(1, len(v0) // 300)
    pts = " ".join(f"{gx0 + (gx1 - gx0) * (i * DT) / tmax:.1f},{gy1 - (gy1 - gy0) * min(vmax, vv) / vmax:.1f}"
                   for i, vv in list(enumerate(v0))[::pas])
    if n > 1:
        c += f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>'
    _, vv, _ = etat(t)
    vk = float(vv[0]) * 3.6
    c += (f'<text x="452" y="262" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="54" '
          f'fill="{couleur_vitesse(vv[0])}" stroke="#0b0e26" stroke-width="3" paint-order="stroke">{vk:.0f}</text>'
          f'<text x="452" y="290" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="16" fill="#fff">{T["kmh"]}</text>')
    # 18/12 v2 : « accéléré ×3 » rangé dans le panneau (la légende du bas gênait les sous-titres)
    return groupe(c, opacite=k) + badge_accel(s, t0)


def vitesse_bouchon():
    """Vitesse (km/h) à laquelle le bouchon recule dans la simulation (mesurée, pas posée à la main)."""
    S = simulation()
    xs, vs = S["x"], S["v"]
    ts, ps = [], []
    for k in range(int(30 / DT), len(xs), 25):
        i = int(np.argmin(vs[k]))
        ts.append(k * DT)
        ps.append(xs[k][i])
    p = np.unwrap(np.array(ps) / CIRC * 2 * np.pi) * CIRC / (2 * np.pi)
    return abs(float(np.polyfit(np.array(ts), p, 1)[0])) * 3.6


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """« Vingt-deux voitures, un cercle, aucun obstacle. Que va-t-il se passer ? »"""
    t = T0 + s
    c = decor(s)
    cv, _, _ = voitures(t)
    c += cv
    hud = etiq(270, 284, T["n"], s, 0.0, "#fff", 20)
    hud += etiq(270, 308, T["ecart"].format(v=f"{float(v_opt(CIRC / NB)) * 3.6:.0f}"), s, 1.2, JAUNE, 17)
    c += mascotte(270, CY + 80, 0.36, s, regard=(0, -1), humeur="surpris")
    return fond_ciel(s) + camera(c, mix(1.03, 1.0, sortie(prog(s, 0, 1.2))), CX, CY) + hud + fin()


def p2(s, D):
    """« Une seule voiture freine, à peine. »"""
    t = T0 + s
    c = decor(s)
    cv, x, v = voitures(t, marquer=True)
    c += cv
    a = x[0] / CIRC * 2 * math.pi - math.pi / 2
    px, py = CX + (RC + 52) * math.cos(a), CY + (RC + 52) * math.sin(a)
    c += etiq(px, py, T["freine"], s, 0.15, "#ff4a4a", 20)
    hud = panneau(t, s, 0.2)
    zx, zy = CX + RC * math.cos(a), CY + RC * math.sin(a)
    return fond_ciel(s) + camera(c, mix(1.0, 1.12, lisse(prog(s, 0, D))), zx, zy) + hud + fin()


def p3(s, D):
    """« Celle de derrière freine plus fort, puis la suivante encore plus… »"""
    t = T0 + s
    c = decor(s)
    cv, x, v = voitures(t)
    c += cv
    hud = panneau(t, s)
    ab = angle_bouchon(x, v)
    a = math.radians(ab - 90)
    zx, zy = CX + RC * math.cos(a), CY + RC * math.sin(a)
    # 18/12 : la voiture qui freine le plus fort en ce moment est montrée du doigt
    i = int(np.argmin(v))
    ai = x[i] / CIRC * 2 * math.pi - math.pi / 2
    c += etiq(CX + (RC + 50) * math.cos(ai), CY + (RC + 50) * math.sin(ai), T["plus_fort"], s, 0.3, "#ff6a6a", 17)
    return fond_ciel(s) + camera(c, mix(1.2, 1.12, lisse(prog(s, 0, D))), zx, zy) + hud + fin()


def p4(s, D):
    """« Et voilà un bouchon. Regarde : il recule, alors que toutes les voitures avancent ! »"""
    t = T0 + s
    c = decor(s)
    cv, x, v = voitures(t)
    c += cv
    hud = panneau(t, s)
    ab = angle_bouchon(x, v)
    k = fondu(s, D * 0.3, 0.3)
    if k > 0:
        c += groupe(arc_fleche(RC - 42, ab + 10, ab - 50, ROUGE, 6), opacite=k)
        c += groupe(arc_fleche(RC + 42, ab - 40, ab + 30, VERT, 6), opacite=fondu(s, D * 0.5, 0.3))
        c += groupe(f'<rect x="-112" y="-66" width="224" height="132" rx="16" fill="#0b0e26" opacity="0.8"/>', CX, CY,
                    opacite=k)
        c += etiq(CX, CY - 44, T["recule_v"], s, D * 0.3, "#ff7a7a", 15)
        c += etiq(CX, CY - 18, T["recule_v2"].format(v=f"{vitesse_bouchon():.0f}"), s, D * 0.3, "#ff7a7a", 20)
        c += etiq(CX, CY + 18, T["avancent_v"], s, D * 0.5, "#6cf08f", 15)
        c += etiq(CX, CY + 44, T["avancent_v2"].format(v=f"{float(VMAX) * 3.6:.0f}"), s, D * 0.5, "#6cf08f", 20)
    return fond_ciel(s) + camera(c, mix(1.15, 1.0, sortie(prog(s, 0, 0.8))), CX, CY) + hud + fin()


def p5(s, D):
    """« Des chercheurs japonais l'ont filmé en vrai en 2008 : personne n'avait causé ce bouchon. »"""
    t = T0 + s
    c = decor(s)
    cv, x, v = voitures(t)
    i0 = x[0] / CIRC * 2 * math.pi - math.pi / 2           # la voiture blanche, montrée du doigt
    c += etiq(CX + (RC + 52) * math.cos(i0), CY + (RC + 52) * math.sin(i0), T["blanche"], s, 0.2, "#fff", 16)
    c += cv
    k = pop(s, D * 0.5, 0.4)
    c += groupe(f'<rect x="-128" y="-56" width="256" height="112" rx="18" fill="#0b0e26" opacity="0.85"/>'
                + gros(0, -16, T["japon"], 28, JAUNE) + gros(0, 14, T["vraies"], 13, "#fff")
                + gros(0, 40, T["personne"], 17, "#ff8a8a"), CX, CY, k)
    return fond_ciel(s) + c + panneau(t, s) + fin()


def p6(s, D):
    """« Le remède : garder ses distances. » puis le bandeau NovaSTEM."""
    t = T0 + s
    c = decor(s)
    cv, x, v = voitures(t)
    c += cv
    eff = 1 - prog(s, max(1.0, D - QUEUE_BANDEAU) - 0.1, max(1.0, D - QUEUE_BANDEAU) + 0.25)   # 17/12 : effacé avant le bandeau
    c += groupe(gros(0, 0, T["distance"], 30, JAUNE), CX, CY, pop(s, 0.15, 0.4), opacite=eff)
    c, Dv = avec_bandeau(c, s, D)
    return fond_ciel(s) + c + fin()


def _marque_apres_3s(f, dernier):
    """Signature NovaSTEM seulement après le plan 1 (18/12 : elle prendrait la place du titre d'accroche, qui
    descend jusqu'à y ≈ 260 ; étude du 17/12 : l'air de pub au début fait zapper)."""
    g = _avec_marque(f, dernier)

    def plan(s, D):
        return g(s, D) if T0 + s >= _fin_p1() else f(s, D)
    return plan


def _fin_p1():
    if not CALAGE:
        return 3.0
    p = next(q for q in CALAGE["plans"] if q["id"] == "p1")
    return (p["debut_image"] + p["images"]) / CALAGE["ips"] - 0.05


PLANS = {f"p{i}": _marque_apres_3s(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
