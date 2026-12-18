"""Incrustations de « Les pendules qui dansent » (version 2, 18/12/2026) : chrono de la vidéo, compteur
d'allers-retours à côté de chaque boule, longueurs des pendules. Même physique et même caméra que la scène Blender
(blender/pendules_calc.py) : chaque compteur reste pile en face de sa boule.

Appelé par monter.py (clé « incrustations » du script.json) : generer(evt, sons, calage, script).
"""
import pendules_calc as pc
from incrust import BLANC, IPS, JAUNE, STYLES, Dessin, images, nombre
from vue import projeter

TXT = {
    "fr": {"ar": "allers-retours", "long": "longueur", "tous": "TOUS RÉALIGNÉS !", "plus": "+1 aller-retour à chaque fois",
           "rangees": "{k} RANGÉES"},
    "en": {"ar": "swings", "long": "length", "tous": "ALL LINED UP!", "plus": "+1 swing each time", "rangees": "{k} ROWS"},
}


def generer(evt, sons, calage, script):
    langue = script.get("langue", "fr")
    T = TXT[langue]
    D = Dessin(evt)
    G = pc.duree(calage)
    plans = {p["id"]: (p["debut_image"] / IPS, p["images"] / IPS) for p in calage["plans"]}
    fin = calage["total_images"] / IPS

    def cam(t):
        for q, (d, du) in plans.items():
            if d <= t < d + du:
                return pc.camera_a(q, (t - d) / du)
        return pc.camera_a("p5", 1.0)

    def repos(n, t):
        """Position à l'écran de la boule n au repos (sous la poutre), pour aligner les textes."""
        pos, cible, f, haut = cam(t)
        l = pc.longueur(n, G)
        return projeter((pc.x_pivot(n), 0.0, pc.Z_POUTRE - l), pos, cible, f, haut)

    d2 = plans["p2"][0]
    d4, D4 = plans["p4"]
    t_long = d4 + 0.2
    t_fin = G
    dernier = {n: -1 for n in range(pc.NB)}
    for ta, tb in images(d2, fin):
        # chrono de la vidéo et barre de progression
        D.cadre(ta, tb, 250, 335, 830, 455, fad=(0, 0))     # 18/12 : sous la signature NovaSTEM (y 252-324)
        D.texte(ta, tb, 540, 375, f"{nombre(min(ta, G), 1, langue)} s / {nombre(G, 0, langue)} s", 50, BLANC)
        x0, x1, yb = 300, 780, 425
        D.trait(ta, tb, [(x0, yb), (x1, yb)], "#5A6080", 8, couche=2)
        D.trait(ta, tb, [(x0, yb), (x0 + (x1 - x0) * min(1.0, ta / G), yb)], JAUNE, 8, couche=3)
        y_haut = min(repos(n, ta)[1] for n in range(pc.NB))
        D.texte(ta, tb, 850, y_haut - 46, T["ar"], 32, BLANC)
        if ta >= t_long:
            D.texte(ta, tb, 220, y_haut - 46, T["long"], 32, BLANC)
        for n in range(pc.NB):
            x, y = repos(n, ta)
            c = pc.couleur_hex(n)
            k = pc.allers_retours(n, ta, G)
            vient = k != dernier[n] and dernier[n] >= 0
            dernier[n] = k
            fini = ta >= t_fin and k == pc.N0 + n
            taille = 44 if not vient else 54
            D.texte(ta, tb, x + 300, y, str(k), taille, JAUNE if fini else c, extra=r"\bord4")
            if ta >= t_long:
                D.texte(ta, tb, x - 240, y, f"{pc.longueur(n, G) * 100:.0f} cm", 36, c, extra=r"\bord4")
    sons.append((t_long, "pop", 0.3))
    # explication : les deux extrêmes encadrés, « +1 à chaque fois »
    for n in (0, pc.NB - 1):
        t0 = d4 + 0.8 + (0.0 if n == 0 else 1.2)
        for ta, tb in images(t0, d4 + D4):
            x, y = repos(n, ta)
            D.trait(ta, tb, [(x - 330, y - 30), (x + 360, y - 30), (x + 360, y + 30), (x - 330, y + 30), (x - 330, y - 30)],
                    pc.couleur_hex(n), 3)
        sons.append((t0, "pop", 0.3))
    D.texte(max(d4 + 2.4, G / 2 + 1.0), d4 + D4, 540, 497, T["plus"], 38, JAUNE, pop=True)
    # les motifs tombent à des instants exacts : k rangées à G / k (calculé, pas posé à la main)
    for k in (3, 2):
        tk = G / k
        D.puce(tk - 0.45, tk + 0.7, 540, 497, T["rangees"].format(k=k), "#7A3CF0", 54)
        sons.append((tk - 0.45, "pop", 0.3))
    D.puce(t_fin, fin, 540, 497, T["tous"], "#E0A000", 58)
    sons.append((t_fin, "eveil", 0.35))
    return STYLES
