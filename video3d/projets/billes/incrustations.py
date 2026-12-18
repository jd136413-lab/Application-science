"""Incrustations de « Quelle bille gagne ? » (version 2, 18/12/2026) : cotes, noms des pistes, graphique de vitesse
en direct, chronos, flèches de vitesse, hauteurs de départ. Calculées image par image avec la même physique et la
même caméra que la scène Blender (blender/billes_calc.py) : tout tombe pile sur les billes.

Appelé par monter.py (clé « incrustations » du script.json) : generer(evt, sons, calage, script).
Repère de l'image finale : 1080 × 1920. Zones : panneau du haut y 250-600, scène y 650-1250, sous-titres ≈ 1300-1380.
"""
import math

import billes_calc as bc

IPS = 30
BLANC, NOIR = "#FFFFFF", "#0B0E26"
JAUNE = "#FFD84A"

TXT = {
    "fr": {"A": "ligne droite", "B": "courbe", "C": "plongée", "ralenti": "AU RALENTI ×{k}", "kmh": "km/h",
           "temps": "temps", "vitesse": "vitesse", "gagne": "B GAGNE !", "cyclo": "cycloïde", "rangs": ["1er", "2e", "3e"],
           "ensemble": "EN MÊME TEMPS !", "secret": "elle prend de la vitesse tout de suite", "pareil": "même arrivée"},
    "en": {"A": "straight", "B": "curve", "C": "dip", "ralenti": "SLOW MOTION ×{k}", "kmh": "km/h",
           "temps": "time", "vitesse": "speed", "gagne": "B WINS!", "cyclo": "cycloid", "rangs": ["1st", "2nd", "3rd"],
           "ensemble": "AT THE SAME TIME!", "secret": "it picks up speed right away", "pareil": "same finish"},
}

STYLES = [
    "Style: Txt,{POLICE},48,&H00FFFFFF,&H00FFFFFF,&H00260E0B,&H90000000,-1,0,0,0,100,100,0,0,1,5,0,5,0,0,0,1",
    "Style: Trace,{POLICE},20,&HFF000000,&HFF000000,&H00FFFFFF,&HFF000000,0,0,0,0,100,100,0,0,1,3,0,7,0,0,0,1",
    "Style: Plein,{POLICE},20,&H00FFFFFF,&H00FFFFFF,&H00000000,&HFF000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
    "Style: Puce2,{POLICE},56,&H00FFFFFF,&H00FFFFFF,&H40260E0B,&H90000000,-1,0,0,0,100,100,1,0,3,18,0,5,0,0,0,1",
]


def c_ass(h):
    h = h.lstrip("#")
    return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&"


def nombre(v, nd, langue):
    s = f"{v:.{nd}f}"
    return s.replace(".", ",") if langue == "fr" else s


def cm(v_m, langue):
    v = v_m * 100
    return f"{v:.0f} cm" if v < 99.5 else f"{nombre(v_m, 2, langue)} m"


class Dessin:
    """Petites fonctions de dessin ASS : tout est posé dans un repère 1080 × 1920 (\\an7\\pos(0,0))."""

    def __init__(self, evt):
        self.evt = evt

    def texte(self, t0, t1, x, y, s, taille=48, coul=BLANC, an=5, fad=(80, 120), pop=False, couche=4, extra=""):
        anim = r"\fscx60\fscy60\t(0,120,\fscx108\fscy108)\t(120,200,\fscx100\fscy100)" if pop else ""
        self.evt(couche, t0, t1, "Txt", f"{{\\fad({fad[0]},{fad[1]})\\an{an}\\pos({x:.0f},{y:.0f})\\fs{taille}"
                                       f"\\c{c_ass(coul)}{anim}{extra}}}{s}")

    def puce(self, t0, t1, x, y, s, fond, taille=56, coul=BLANC, couche=5):
        self.evt(couche, t0, t1, "Puce2", f"{{\\fad(60,150)\\an5\\pos({x:.0f},{y:.0f})\\fs{taille}\\c{c_ass(coul)}"
                                          f"\\3c{c_ass(fond)}\\fscx60\\fscy60\\t(0,120,\\fscx108\\fscy108)"
                                          f"\\t(120,200,\\fscx100\\fscy100)}}{s}")

    def trait(self, t0, t1, pts, coul=BLANC, ep=3, alpha="00", couche=3, fad=(0, 0)):
        """Ligne (ouverte) : le chemin fait l'aller-retour, seul le contour est visible."""
        if len(pts) < 2:
            return
        aller = [f"{x:.1f} {y:.1f}" for x, y in pts]
        chemin = "m " + aller[0] + " l " + " ".join(aller[1:] + aller[-2::-1])
        self.evt(couche, t0, t1, "Trace", f"{{\\fad({fad[0]},{fad[1]})\\an7\\pos(0,0)\\bord{ep}\\3c{c_ass(coul)}"
                                          f"\\3a&H{alpha}&\\p1}}{chemin}{{\\p0}}")

    def pointilles(self, t0, t1, p0, p1, coul=BLANC, ep=2.5, pas=16, couche=3, fad=(0, 0)):
        n = max(1, int(math.dist(p0, p1) / pas))
        for i in range(0, n, 2):
            a, b = i / n, min(1.0, (i + 1) / n)
            self.trait(t0, t1, [(p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a),
                                (p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b)], coul, ep, couche=couche,
                       fad=fad)

    def poly(self, t0, t1, pts, coul=BLANC, alpha="00", couche=2, fad=(0, 0)):
        chemin = "m " + " l ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        self.evt(couche, t0, t1, "Plein", f"{{\\fad({fad[0]},{fad[1]})\\an7\\pos(0,0)\\c{c_ass(coul)}\\1a&H{alpha}&"
                                          f"\\p1}}{chemin}{{\\p0}}")

    def rond(self, t0, t1, x, y, r, coul, couche=4):
        k = 0.5523 * r
        chemin = (f"m {x - r:.1f} {y:.1f} b {x - r:.1f} {y - k:.1f} {x - k:.1f} {y - r:.1f} {x:.1f} {y - r:.1f} "
                  f"b {x + k:.1f} {y - r:.1f} {x + r:.1f} {y - k:.1f} {x + r:.1f} {y:.1f} "
                  f"b {x + r:.1f} {y + k:.1f} {x + k:.1f} {y + r:.1f} {x:.1f} {y + r:.1f} "
                  f"b {x - k:.1f} {y + r:.1f} {x - r:.1f} {y + k:.1f} {x - r:.1f} {y:.1f}")
        self.evt(couche, t0, t1, "Plein", f"{{\\an7\\pos(0,0)\\c{c_ass(coul)}\\p1}}{chemin}{{\\p0}}")

    def fleche(self, t0, t1, p0, p1, coul, ep=7, tete=22, couche=4):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        n = math.hypot(dx, dy)
        if n < 6:
            return
        ux, uy = dx / n, dy / n
        base = (p1[0] - ux * tete, p1[1] - uy * tete)
        self.trait(t0, t1, [p0, base], coul, ep / 2, couche=couche)
        self.poly(t0, t1, [p1, (base[0] - uy * tete * 0.6, base[1] + ux * tete * 0.6),
                           (base[0] + uy * tete * 0.6, base[1] - ux * tete * 0.6)], coul, couche=couche)

    def cadre(self, t0, t1, x0, y0, x1, y1, fad=(200, 200)):
        r = 26
        chemin = (f"m {x0 + r} {y0} l {x1 - r} {y0} b {x1} {y0} {x1} {y0} {x1} {y0 + r} l {x1} {y1 - r} "
                  f"b {x1} {y1} {x1} {y1} {x1 - r} {y1} l {x0 + r} {y1} b {x0} {y1} {x0} {y1} {x0} {y1 - r} "
                  f"l {x0} {y0 + r} b {x0} {y0} {x0} {y0} {x0 + r} {y0}")
        self.evt(1, t0, t1, "Plein", f"{{\\fad({fad[0]},{fad[1]})\\an7\\pos(0,0)\\c{c_ass(NOIR)}\\1a&H50&\\p1}}"
                                     f"{chemin}{{\\p0}}")


def images(t0, t1):
    """Une tranche de temps par image entre t0 et t1."""
    i0, i1 = int(math.floor(t0 * IPS + 1e-6)), int(math.ceil(t1 * IPS - 1e-6))
    for i in range(i0, i1):
        yield i / IPS, (i + 1) / IPS


def generer(evt, sons, calage, script):
    langue = script.get("langue", "fr")
    T = TXT[langue]
    D = Dessin(evt)
    tm = bc.Temps(calage)
    P = bc.pistes()
    ordre = sorted("ABC", key=lambda k: P[k].duree)
    rang = {k: i for i, k in enumerate(ordre)}
    plans = {p["id"]: tm.plan(p["id"]) for p in calage["plans"]}

    def cam(t):
        """Caméra à l'instant t (même plan et même fraction que la scène 3D)."""
        pid = next((q for q, (d, du) in sorted(plans.items(), key=lambda kv: kv[1][0]) if d <= t < d + du), "p1")
        for q, (d, du) in plans.items():
            if d <= t < d + du:
                pid = q
        d, du = plans[pid]
        return pid, bc.camera_a(pid, (t - d) / du)

    def proj(p3, t):
        _, (pos, cible, f) = cam(t)
        return bc.projeter(p3, pos, cible, f)

    # ------------------------------------------------------------------ p1 : cotes et noms des pistes
    d1, D1 = plans["p1"]
    d2, D2 = plans["p2"]
    fin_cotes = d2 + 0.35
    yf = -0.30                                   # plan de devant (les cotes passent devant les pistes)
    x_dep = bc.A[0]
    x_arr = bc.A[0] + bc.L
    z_dep, z_arr = bc.A[1], bc.A[1] - bc.H
    t_c1, t_c2 = d1 + 0.5, d1 + 1.6
    for ta, tb in images(t_c1, fin_cotes):
        al = 1.0
        xg = x_dep - 0.10
        p_haut, p_bas = proj((xg, yf, z_dep), ta), proj((xg, yf, z_arr), ta)
        D.trait(ta, tb, [p_haut, p_bas], BLANC, 3)
        for p in (p_haut, p_bas):
            D.trait(ta, tb, [(p[0] - 16, p[1]), (p[0] + 16, p[1])], BLANC, 3)
        D.pointilles(ta, tb, p_bas, proj((x_arr + 0.06, yf, z_arr), ta), BLANC, 2)
        if ta >= t_c2:
            zh = z_dep + 0.10
            q0, q1 = proj((x_dep, yf, zh), ta), proj((x_arr, yf, zh), ta)
            D.trait(ta, tb, [q0, q1], BLANC, 3)
            for q in (q0, q1):
                D.trait(ta, tb, [(q[0], q[1] - 16), (q[0], q[1] + 16)], BLANC, 3)
    # textes des cotes (posés au milieu des traits, au début du plan)
    ph, pb = proj((x_dep - 0.10, yf, z_dep), t_c1), proj((x_dep - 0.10, yf, z_arr), t_c1)
    D.texte(t_c1, fin_cotes, ph[0] - 16, (ph[1] + pb[1]) / 2, cm(bc.H, langue), 46, JAUNE, an=6, pop=True)
    sons.append((t_c1, "pop", 0.3))
    q0, q1 = proj((x_dep, yf, z_dep + 0.10), t_c2), proj((x_arr, yf, z_dep + 0.10), t_c2)
    D.texte(t_c2, fin_cotes, (q0[0] + q1[0]) / 2, q0[1] - 34, cm(bc.L, langue), 46, JAUNE, pop=True)
    sons.append((t_c2, "pop", 0.3))
    D.texte(t_c2 + 0.4, fin_cotes, pb[0] + 140, pb[1] + 30, T["pareil"], 32, BLANC, an=4)
    # noms des pistes et longueurs
    pos_nom = {"A": (0.42, 10, -66), "B": (0.72, 30, 60), "C": (0.55, 0, 100)}
    for i, k in enumerate("ABC"):
        t0 = d1 + 0.9 + 0.35 * i
        fr, dx, dy = pos_nom[k]
        x, y = proj(P[k].centre_bille(P[k].longueur * fr), t0 + 0.3)
        D.texte(t0, fin_cotes, x + dx, y + dy, f"{k} · {T[k]} · {cm(P[k].longueur, langue)}", 44, bc.COUL_HEX[k],
                pop=True)
        sons.append((t0, "pop", 0.22))

    # ------------------------------------------------------------------ p2-p3 : graphique de vitesse et chronos
    d3, D3 = plans["p3"]
    d4, D4 = plans["p4"]
    k_lent, t_dep = tm.ralenti_course()
    gx0, gx1, gy0, gy1 = 150, 690, 300, 560
    TMAX, VMAX = 0.75, 14.0

    def gpt(tau, v_kmh):
        return gx0 + (gx1 - gx0) * min(tau, TMAX) / TMAX, gy1 - (gy1 - gy0) * min(v_kmh, VMAX) / VMAX

    def axes(t0, t1, titre_droite=True):
        D.cadre(t0, t1, 60, 240, 1020, 600)
        D.trait(t0, t1, [(gx0, gy0 - 10), (gx0, gy1), (gx1 + 10, gy1)], BLANC, 2.5, couche=2)
        for v in (5, 10):
            y = gpt(0, v)[1]
            D.pointilles(t0, t1, (gx0, y), (gx1, y), "#8890B0", 1.5, couche=2)
            D.texte(t0, t1, gx0 - 12, y, str(v), 32, "#C8CCE0", an=6)
        for tt in (0.2, 0.4, 0.6):
            x = gpt(tt, 0)[0]
            D.texte(t0, t1, x, gy1 + 24, f"{nombre(tt, 1, langue)} s", 30, "#C8CCE0")
        D.texte(t0, t1, gx0 - 70, gy0 - 22, f"{T['vitesse']} ({T['kmh']})", 34, BLANC, an=4)

    def courbes(t0, t1, tau, avec_v=False):
        for k in "ABC":
            p = P[k]
            fin = min(tau, p.duree)
            if fin <= 0:
                continue
            n = max(2, int(fin / 0.008))
            pts = [gpt(fin * i / n, p.vitesse(fin * i / n) * 3.6) for i in range(n + 1)]
            D.trait(t0, t1, pts, bc.COUL_HEX[k], 3.2, couche=3)
            D.rond(t0, t1, *pts[-1], 8, bc.COUL_HEX[k])

    def chronos(t0, t1, tau, vitesses=False):
        for i, k in enumerate("ABC"):
            y = 330 + 92 * i
            p = P[k]
            D.rond(t0, t1, 752, y, 15, bc.COUL_HEX[k], couche=3)
            D.texte(t0, t1, 752, y, k, 22, NOIR, extra=r"\bord0")
            if vitesses:
                v = p.vitesse(max(0.0, min(tau, p.duree))) * 3.6 if tau > 0 else 0.0
                D.texte(t0, t1, 785, y, f"{nombre(v, 1, langue)} {T['kmh']}", 40, BLANC, an=4)
            else:
                tt = max(0.0, min(tau, p.duree))
                fini = tau >= p.duree
                D.texte(t0, t1, 785, y, f"{nombre(tt, 2, langue)} s", 46, bc.COUL_HEX[k] if fini else BLANC, an=4)
                if fini:
                    D.texte(t0, t1, 1000, y, T["rangs"][rang[k]], 30, JAUNE, an=6)

    fin_course = d4
    for ta, tb in images(d2, fin_course):
        tau = tm.tau_course(ta)
        axes(ta, tb)
        courbes(ta, tb, tau)
        chronos(ta, tb, tau)
        if -0.05 < tau < P[ordre[-1]].duree + 0.15:
            D.texte(ta, tb, 540, 632, T["ralenti"].format(k=round(k_lent)), 36, JAUNE)
    for k in "ABC":                                         # un « tic » à chaque arrivée
        sons.append((t_dep + P[k].duree * k_lent, "tic", 0.35))
    t_b = t_dep + P["B"].duree * k_lent
    D.puce(t_b + 0.05, min(d4, t_b + 2.6), 540, 700, T["gagne"], "#E0A000", 64)
    sons.append((t_b + 0.05, "pop", 0.4))

    # ------------------------------------------------------------------ p4 : rejeu, flèches de vitesse
    d5, D5 = plans["p5"]
    k_r, t_r = tm.ralenti_replay()
    for ta, tb in images(d4, d5):
        tau = tm.tau_replay(ta)
        axes(ta, tb)
        courbes(ta, tb, tau)
        chronos(ta, tb, tau, vitesses=True)
        for k in "ABC":
            p = P[k]
            if 0 < tau < p.duree:
                s = p.abscisse(tau)
                c = p.centre_bille(s)
                tx, tz = p.tangente(s)
                v = p.vitesse(tau)
                long = 0.09 * v                              # 5 cm d'image par m/s, en vrai dans la scène
                q0, q1 = proj(c, ta), proj((c[0] + tx * long, c[1], c[2] + tz * long), ta)
                D.fleche(ta, tb, q0, q1, bc.COUL_HEX[k], ep=10, tete=28)
    # « cycloïde » le long de la courbe B, et la phrase-clé
    t_cy = d4 + D4 * 0.55
    x, y = proj(P["B"].centre_bille(P["B"].longueur * 0.30), t_cy)
    D.texte(t_cy, d5, x - 30, y + 60, T["cyclo"], 44, bc.COUL_HEX["B"], pop=True, extra=r"\frz-38")
    sons.append((t_cy, "pop", 0.3))
    D.texte(d4 + 0.3, d5, 540, 632, T["secret"], 36, JAUNE)

    # ------------------------------------------------------------------ p5-p6 : tautochrone
    d6, D6 = plans["p6"]
    k_t, t_lach = tm.ralenti_tauto()
    PT = {k: bc.Piste("B", bc.PROF[k]) for k in "ABC"}
    z_bas = bc.A[1] - bc.H
    for i, k in enumerate("ABC"):
        t0 = d5 + 0.6 + 0.45 * i
        h = bc.hauteur_theta(bc.THETA0[k])
        c = PT[k].centre_bille(bc.s_theta(bc.THETA0[k]))
        for ta, tb in images(t0, t_lach + 0.1):
            q0, q1 = proj((c[0], -0.30, c[2] - bc.RB_SUR_RAILS), ta), proj((c[0], -0.30, z_bas), ta)
            D.pointilles(ta, tb, q0, q1, bc.COUL_HEX[k], 3)
        q0 = proj(c, t0)
        D.texte(t0, t_lach + 0.1, q0[0] + 42, q0[1] - 34, cm(h, langue), 46, bc.COUL_HEX[k], an=4, pop=True)
        sons.append((t0, "pop", 0.25))
    t_arr = t_lach + bc.T_BAS * k_t
    fin = calage["total_images"] / IPS
    for ta, tb in images(d6, fin):
        tau = (ta - t_lach) / k_t
        D.cadre(ta, tb, 200, 250, 880, 560)
        for i, k in enumerate("ABC"):
            y = 330 + 92 * i
            tt = max(0.0, min(tau, bc.T_BAS))
            D.rond(ta, tb, 420, y, 15, bc.COUL_HEX[k], couche=3)
            D.texte(ta, tb, 455, y, f"{nombre(tt, 2, langue)} s", 50, bc.COUL_HEX[k] if tau >= bc.T_BAS else BLANC,
                    an=4)
    D.puce(t_arr + 0.05, fin - 0.4, 540, 650, T["ensemble"], "#E0A000", 58)
    sons.append((t_arr + 0.02, "tic", 0.5))
    return STYLES
