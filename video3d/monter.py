"""Étape 3 : montage final (1080 × 1920).

Plans 3D enchaînés par des fondus, sous-titres « karaoké » (chaque mot devient jaune quand il est prononcé),
titre d'accroche, infographies (échelle, jauge, compteurs), légendes qui suivent les objets, bruitages,
musique, carton de fin.

python monter.py --projet tardigrade --entree sorties --segments segments --sortie sorties/final
"""
import argparse
import glob
import json
import os
import random
import re
import statistics
import subprocess
import sys
import unicodedata

import requests
from PIL import Image, ImageDraw, ImageFont

import effets

L, H, IPS = 1080, 1920, 30
JAUNE = "&H0000D4FF&"          # couleurs ASS : &HBBGGRR&
BLANC = "&H00FFFFFF&"
POLICE = "Montserrat Black"
FICHIER_POLICE = "Montserrat-Black.ttf"


def _echelle_titre(lignes, taille=128, largeur_max=960):
    """Échelle (%) pour que la ligne la plus longue du titre tienne dans l'écran, même au rebond (108 %)."""
    import glob
    try:
        from PIL import ImageFont
        polices = (glob.glob(os.path.expanduser("~/.local/share/fonts/Montserrat*.ttf"))
                   + glob.glob("/usr/share/fonts/**/Montserrat[[]wght[]].ttf", recursive=True))
        f = ImageFont.truetype(polices[0], taille)
        try:
            f.set_variation_by_axes([900])           # Montserrat Black, comme le style « Titre »
        except Exception:
            pass
        # libass dessine une police de taille T plus petite que Pillow (T = hauteur de ligne) : facteur mesuré 0,651
        w = max(f.getlength(l) * 0.651 + len(l) for l in lignes) + 16      # + espacement + contour
    except Exception:
        w = max(len(l) for l in lignes) * taille * 0.47 + 16
    return min(100, int(100 * largeur_max / w))


def sh(*c):
    subprocess.run(list(c), check=True)


def t_ass(s):
    cs = max(0, round(s * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def norm(m):
    m = unicodedata.normalize("NFKD", m.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", m)


def couleur_ass(hexa):
    r, g, b = hexa[0:2], hexa[2:4], hexa[4:6]
    return f"&H00{b}{g}{r}&"


def largeur(texte, taille):
    """Largeur approximative d'un texte à l'écran (taille ASS), mesurée avec la vraie police."""
    try:
        f = ImageFont.truetype(FICHIER_POLICE, int(taille * 0.82))
        return ImageDraw.Draw(Image.new("L", (10, 10))).textlength(texte, font=f)
    except OSError:
        return len(texte) * taille * 0.62


# ----------------------------------------------------------------------------- formes dessinées (ASS)
def _cercle(cx, cy, r, inverse=False):
    k = 0.552 * r
    pts = [(cx + r, cy), (cx + r, cy + k), (cx + k, cy + r), (cx, cy + r), (cx - k, cy + r), (cx - r, cy + k),
           (cx - r, cy), (cx - r, cy - k), (cx - k, cy - r), (cx, cy - r), (cx + k, cy - r), (cx + r, cy - k), (cx + r, cy)]
    if inverse:
        pts = pts[::-1]
    s = f"m {pts[0][0]:.1f} {pts[0][1]:.1f} "
    for i in range(1, 13, 3):
        s += "b " + " ".join(f"{x:.1f} {y:.1f}" for x, y in pts[i:i + 3]) + " "
    return s


def _trait(x1, y1, x2, y2, e=2.2):
    dx, dy = x2 - x1, y2 - y1
    lg = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    px, py = -dy / lg * e, dx / lg * e
    return (f"m {x1 + px:.1f} {y1 + py:.1f} l {x2 + px:.1f} {y2 + py:.1f} l {x2 - px:.1f} {y2 - py:.1f} "
            f"l {x1 - px:.1f} {y1 - py:.1f} ")


def _rect(x0, y0, x1, y1):
    return f"m {x0:.1f} {y0:.1f} l {x1:.1f} {y0:.1f} l {x1:.1f} {y1:.1f} l {x0:.1f} {y1:.1f} "


def _anneau(cx, cy):
    return _cercle(cx, cy, 17) + _cercle(cx, cy, 11, inverse=True) + _cercle(cx, cy, 6)


def _lisser(points, rayon=7):
    """Moyenne glissante centrée : les repères ne tremblent plus."""
    cles = sorted(points)
    res = {}
    for i in cles:
        voisins = [points[j] for j in cles if abs(j - i) <= rayon]
        res[i] = (sum(p[0] for p in voisins) / len(voisins), sum(p[1] for p in voisins) / len(voisins))
    return res


# ----------------------------------------------------------------------------- sous-titres karaoké
def _paquets(mots):
    """Groupes de 3 à 6 mots, coupés aux fins de phrase ; jamais un mot isolé en fin de phrase."""
    def finit(i):           # fin de phrase, ou dernier mot d'un plan (les plans sont des phrases ou des morceaux de phrase)
        return mots[i]["mot"].endswith((".", "…", "?", "!")) or (i + 1 < len(mots) and mots[i + 1]["plan"] != mots[i]["plan"])

    paquets, cur = [], []
    for i, m in enumerate(mots):
        cur.append(m)
        lettres = sum(len(x["mot"]) + 1 for x in cur)
        fin_phrase = finit(i)
        virgule = m["mot"].endswith(",") and len(cur) >= 2      # 10/12 : coupe aussi « to Earth, »
        suivant_finit = i + 1 < len(mots) and finit(i + 1)
        # 13/12 : jamais de coupure au milieu d'un nombre (« 30 | 000 milliards ») ni avant « % »
        colle = (i + 1 < len(mots) and re.match(r"^\d{1,3}$", m["mot"]) is not None
                 and re.match(r"^(\d{3}\b|%|°)", mots[i + 1]["mot"]) is not None)
        if not colle and (fin_phrase or virgule or ((len(cur) >= 6 or lettres >= 30) and not (suivant_finit and len(cur) < 7))):
            paquets.append(cur)
            cur = []
    if cur:
        if paquets and len(cur) <= 2 and len(paquets[-1]) + len(cur) <= 7:
            paquets[-1] += cur
        else:
            paquets.append(cur)
    return paquets


def _propre(mot):
    mot = mot.replace("…", "").strip()
    if mot.endswith((".", ",")) and not re.search(r"\d\.\d", mot):
        mot = mot[:-1]
    return mot


def _karaoke(p, debut):
    """Une ligne de sous-titre : chaque mot se remplit de jaune pendant qu'il est prononcé (\\kf)."""
    mots = [_propre(m["mot"]) for m in p]
    total = sum(len(m) for m in mots) + len(mots) - 1
    coupe = None
    if total > 16 and len(mots) >= 3:
        meilleur, cumul = None, 0
        for i, m in enumerate(mots[:-1]):
            cumul += len(m) + 1
            # 18/12 : jamais de retour à la ligne au milieu d'un nombre (« 1 | 000 parties »)
            if re.match(r"^\d{1,3}$", m) and re.match(r"^(\d{3}\b|%|°)", mots[i + 1]):
                continue
            if meilleur is None or abs(cumul - total / 2) < abs(meilleur[1] - total / 2):
                meilleur = (i + 1, cumul)
        coupe = meilleur[0] if meilleur else None
    s, pos = "", 0          # pos : centisecondes déjà décrites depuis le début de la ligne
    for i, (m, mot) in enumerate(zip(p, mots)):
        a = round((m["debut"] - debut) * 100)
        b = max(a + 6, round((m["fin"] - debut) * 100))
        if a > pos:
            s += f"{{\\k{a - pos}}}"
            pos = a
        s += f"{{\\kf{b - pos}}}{mot}"
        pos = b
        if i + 1 < len(mots):
            s += "\\N" if coupe == i + 1 else " "
    return s


def lire_ancres(dossier):
    """Positions à l'écran des repères, calculées au rendu : {plan: {image: {nom: [x, y, visible]}}}."""
    res = {}
    for f in glob.glob(os.path.join(dossier, "**", "ancres_*.json"), recursive=True):
        d = json.load(open(f))
        res.setdefault(d["plan"], {}).update({int(k): v for k, v in d["ancres"].items()})
    return res


# ----------------------------------------------------------------------------- tout l'habillage (ASS) + les bruitages
def habillage(calage, script, chemin, ancres):
    """Écrit le fichier de sous-titres ASS et renvoie la liste des bruitages [(temps, son, volume)]."""
    ev, sons = [], []
    ips = calage["ips"]
    plans = {p["id"]: p for p in calage["plans"]}
    defs = {p["id"]: p for p in script["plans"]}
    infos = script.get("etiquettes", {})

    def bornes(pid):
        p = plans[pid]
        return p["debut_image"] / ips, (p["debut_image"] + p["images"]) / ips

    def evt(couche, t0, t1, style, texte):
        ev.append(f"Dialogue: {couche},{t_ass(t0)},{t_ass(t1)},{style},,0,0,0,,{texte}")

    # 1. sous-titres karaoké (style 2D : minuscules, orange quand le mot est dit, un peu plus haut et plus petit)
    style_2d = script.get("sous_titres", {}).get("style") == "2d"
    paquets = _paquets(calage["mots"])
    for i, p in enumerate(paquets):
        debut = p[0]["debut"] - 0.06
        # 11/12 : avec le bandeau de fin, le dernier sous-titre s'arrête avec la voix (il chevauchait la carte).
        dernier = p[-1]["fin"] + (0.08 if script.get("fin") == "bandeau" else 0.6)
        fin = paquets[i + 1][0]["debut"] - 0.06 if i + 1 < len(paquets) else dernier
        fin = min(fin, p[-1]["fin"] + 0.8)
        ligne = _karaoke(p, debut)
        if style_2d:            # style 2D : minuscules, comme les vidéos de vulgarisation dessinées
            ligne = re.sub(r"(^|})([^{]+)", lambda m: m.group(1) + m.group(2).lower().replace("\\n", "\\N"), ligne)
        evt(0, debut, fin, "Mots", r"{\fad(60,0)\fscx88\fscy88\t(0,110,\fscx100\fscy100)}" + ligne)

    # 2. titre d'accroche
    if script.get("titre_ecran"):
        f = bornes("p2")[1] - 0.15 if "p2" in plans else bornes("p1")[1]
        if script.get("titre_jusqua") in plans:          # 17/12 : titre retiré plus tôt (ex. avant une course)
            f = bornes(script["titre_jusqua"])[1] - 0.1
        immediat = script.get("titre_immediat", False)   # 17/12 : titre déjà là sur l'image 0 (pas d'apparition)
        e = script.get("titre_echelle", 100)      # % (titres longs, ex. en français)
        e = min(e, _echelle_titre(script["titre_ecran"]))   # 13/12 : jamais plus large que l'écran (rebond compris)
        for k, l in enumerate(script["titre_ecran"]):
            c = JAUNE if k == len(script["titre_ecran"]) - 1 else BLANC
            t0 = 0.0 if immediat else 0.05 + 0.14 * k
            # 10/12 : centres à y = 330 et 470 (hors des onglets du haut de TikTok, Reels et Shorts)
            if immediat:
                evt(2, t0, f, "Titre", f"{{\\fad(0,250)\\pos(540,{330 + 140 * k})\\c{c}\\fscx{e}\\fscy{e}}}{l}")
                continue
            evt(2, t0, f, "Titre", f"{{\\fad(80,250)\\pos(540,{330 + 140 * k})\\c{c}\\fscx{0.6 * e:.0f}\\fscy{0.6 * e:.0f}"
                                   f"\\t(0,130,\\fscx{1.08 * e:.0f}\\fscy{1.08 * e:.0f})\\t(130,220,\\fscx{e}\\fscy{e})}}{l}")
            sons.append((t0, "pop", 0.3))

    # 3. transitions : un souffle à chaque changement de plan
    for pid, pl in defs.items():
        tr = pl.get("transition")
        if tr and pid in plans:
            coupe = bornes(pid)[0]
            if tr["type"] == "zoomin":
                sons.append((coupe - 0.45, "souffle_zoom", 0.55))
            elif tr["duree"] >= 0.2:
                sons.append((coupe - 0.28, "souffle", 0.18))
    if script.get("fin") != "boucle":          # en boucle, pas de souffle final (la vidéo repart sans coupure)
        sons.append((calage["total_images"] / ips - 0.3, "souffle", 0.25))

    # 2 bis. textes posés à l'écran (17/12) : choix « A / B / C », podium, « ralenti »… en coordonnées 1080 × 1920.
    # {"plan": "p1", "de": 0.2, "a": 1.0 (fractions du plan) ou "de_s"/"a_s" (secondes), "jusqua": "p3",
    #  "x": 540, "y": 1500, "texte": "…", "couleur": "#FFD84A", "taille": 60, "boite": "#0b0e26", "son": "pop"}
    for t in script.get("textes", []):
        if t["plan"] not in plans:
            continue
        d, f = bornes(t["plan"])
        t0 = d + (t["de_s"] if "de_s" in t else t.get("de", 0.0) * (f - d))
        if t.get("jusqua") in plans:
            t1 = bornes(t["jusqua"])[1]
        else:
            t1 = d + (t["a_s"] if "a_s" in t else t.get("a", 1.0) * (f - d))
        coul = couleur_ass(t.get("couleur", "#FFFFFF").lstrip("#"))
        taille = t.get("taille", 60)
        if t.get("boite"):
            style, extra = "Puce", f"\\3c{couleur_ass(t['boite'].lstrip('#'))}"
        else:
            style, extra = "Info", ""
        k = t.get("echelle", 100)
        anim = (f"\\fscx{0.6 * k:.0f}\\fscy{0.6 * k:.0f}\\t(0,130,\\fscx{1.08 * k:.0f}\\fscy{1.08 * k:.0f})"
                f"\\t(130,220,\\fscx{k}\\fscy{k})") if t.get("pop", True) else f"\\fscx{k}\\fscy{k}"
        evt(3, t0, t1, style, f"{{\\fad(60,180)\\an5\\pos({t['x']},{t['y']})\\fs{taille}\\c{coul}{extra}{anim}}}{t['texte']}")
        if t.get("son", "pop"):
            sons.append((t0, t.get("son", "pop"), 0.3))

    # 4. bruitages prévus dans le script
    for s in script.get("sons", []):
        if s["plan"] in plans:
            d, f = bornes(s["plan"])
            sons.append((d + s["a"] * (f - d), s["son"], {"verre": 0.45, "goutte": 0.7}.get(s["son"], 0.4)))

    # 5. infographies plan par plan
    for pid, pl in defs.items():
        if pid not in plans:
            continue
        d, f = bornes(pid)
        hud = pl.get("hud")
        a = ancres.get(pid, {})
        if hud == "eau":
            _jauge(evt, d, f)
        elif hud == "annees":
            _compteur(evt, sons, d, f, annees=True)
        elif hud == "cellules":
            _compteur(evt, sons, d, f, annees=False)
        if hud == "echelle" and a:
            _echelle(evt, d, f, a, ips)
        if a:
            _legendes(evt, sons, d, f, a, ips, infos)

    # 6. incrustations calculées image par image (18/12) : chronos, cotes, flèches, graphiques. Le module nommé dans
    # script.json (« incrustations » : chemin depuis video3d/) reçoit evt, sons, le calage et le script, et peut
    # renvoyer des styles ASS en plus. Pour la 3D, il reprend la physique et la caméra de la scène (ex. billes_calc).
    styles_sup = []
    if script.get("incrustations"):
        import importlib.util
        ici = os.path.dirname(os.path.abspath(__file__))
        sys.path.insert(0, os.path.join(ici, "blender"))
        spec = importlib.util.spec_from_file_location("incrustations", os.path.join(ici, script["incrustations"]))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        styles_sup = mod.generer(evt, sons, calage, script) or []

    styles_txt = "\n".join(st.replace("{POLICE}", POLICE) for st in styles_sup)
    # 18/12 : « sous_titres.marge_bas » descend ou monte les sous-titres (défaut 540 px depuis le bas)
    mb = int(script.get("sous_titres", {}).get("marge_bas", 540))
    style_mots = (f"Style: Mots,{POLICE},80,&H0020B0FF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,5,3,2,80,80,{mb},1"
                  if style_2d else
                  f"Style: Mots,{POLICE},90,&H0000D4FF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,6,3,2,70,70,{mb},1")
    entete = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {L}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{style_mots}
Style: Titre,{POLICE},128,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,8,4,5,40,40,40,1
Style: Info,{POLICE},66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,5,2,5,20,20,20,1
Style: Compteur,{POLICE},104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,7,3,5,20,20,20,1
Style: Legende,{POLICE},74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,4,3,1,0,0,0,1
Style: SousLegende,{POLICE},46,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,1,0,1,3,2,7,0,0,0,1
Style: Trait,{POLICE},20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,1.5,2,7,0,0,0,1
Style: Barre,{POLICE},20,&H0000D4FF,&H0000D4FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,3,0,7,0,0,0,1
Style: Cadre,{POLICE},20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,3,0,7,0,0,0,1
Style: Puce,{POLICE},60,&H00FFFFFF,&H00FFFFFF,&H40260E0B,&H90000000,-1,0,0,0,100,100,1,0,3,16,0,5,20,20,20,1
Style: Eau,{POLICE},20,&H00FFA040,&H00FFA040,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
{styles_txt}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(chemin, "w", encoding="utf-8").write(entete + "\n".join(ev) + "\n")
    return sons


def _jauge(evt, d, f):
    """Jauge d'eau qui se vide (à droite de l'écran)."""
    x0, x1, y0, y1 = 905, 975, 470, 1070
    vide = d + (f - d) * 0.8
    evt(1, d, f, "Cadre", f"{{\\fad(200,200)\\an7\\pos(0,0)\\p1}}{_rect(x0, y0, x1, y1)}"
                          f"m {x0 + 6} {y0 + 6} l {x0 + 6} {y1 - 6} l {x1 - 6} {y1 - 6} l {x1 - 6} {y0 + 6}{{\\p0}}")
    haut_fin = y1 - 6 - int((y1 - y0 - 12) * 0.04)
    ms = int((vide - d) * 1000)
    evt(1, d, f, "Eau", f"{{\\fad(200,200)\\an7\\pos(0,0)\\clip({x0},{y0 + 6},{x1},{y1})"
                        f"\\t(0,{ms},\\clip({x0},{haut_fin},{x1},{y1}))\\p1}}{_rect(x0 + 10, y0 + 10, x1 - 10, y1 - 10)}{{\\p0}}")
    evt(1, d, f, "Info", f"{{\\fad(200,200)\\pos({(x0 + x1) // 2},{y0 - 55})}}WATER")
    t, pas = d, 0.1
    while t < f - 0.01:
        v = max(0.0, min(1.0, (t - d) / max(0.1, vide - d)))
        pct = round(95 - 92 * (v * v * (3 - 2 * v)))
        c = "&H0050A0FF&" if pct < 20 else BLANC
        evt(1, t, min(f, t + pas), "Info", f"{{\\pos({(x0 + x1) // 2},{y1 + 55})\\c{c}}}{pct}%")
        t += pas


def _compteur(evt, sons, d, f, annees):
    t, pas, avant = d + 0.3, 0.08, None
    while t < f - 0.01:
        if annees:
            v = (t - d - 0.3) / max(0.1, (f - d) * 0.8)
            an = max(1, min(30, int(1 + 29 * min(1, v) ** 2.2)))
            txt = f"{an} {{\\c{JAUNE}}}YEAR{'S' if an > 1 else ''}"
            if an != avant:
                sons.append((t, "tic", 0.22))
            avant = an
        else:
            v = min(1.0, (t - d - 0.2) / max(0.1, (f - d) * 0.85))
            z = 10 ** (1 + 3.3 * v)
            txt = f"ZOOM {{\\c{JAUNE}}}×{f'{z:,.0f}'.replace(',', ' ')}"
        evt(1, t, min(f, t + pas), "Compteur", f"{{\\pos(540,300)}}{txt}")
        t += pas


def _echelle(evt, d, f, a, ips):
    """Barre d'échelle jaune posée sur le dos de l'animal, de la queue au museau."""
    q = {i: (a[i]["_queue"][0] * L, a[i]["_queue"][1] * H) for i in a if "_queue" in a[i] and a[i]["_queue"][2]}
    tt = {i: (a[i]["_tete"][0] * L, a[i]["_tete"][1] * H) for i in a if "_tete" in a[i] and a[i]["_tete"][2]}
    images = sorted(set(q) & set(tt))
    if not images:
        return
    q, tt = _lisser(q, 9), _lisser(tt, 9)
    for k, img in enumerate(images):
        t0 = d + (img - 1) / ips
        xa, xb = max(50, min(q[img][0], tt[img][0])), min(L - 50, max(q[img][0], tt[img][0]))
        y = min(q[img][1], tt[img][1]) - 45
        apparition = min(1.0, k / 10)
        al = _alpha_bord(k, len(images))
        xm = (xa + xb) / 2
        xa, xb = xm - (xm - xa) * apparition, xm + (xb - xm) * apparition
        evt(1, t0, t0 + 1 / ips, "Barre", f"{{\\an7\\pos(0,0){al}\\p1}}{_rect(xa, y - 4, xb, y + 4)}"
                                         f"{_rect(xa, y - 20, xa + 7, y + 20)}{_rect(xb - 7, y - 20, xb, y + 20)}{{\\p0}}")
        evt(1, t0, t0 + 1 / ips, "Info", f"{{\\an2\\pos({xm:.0f},{y - 22:.0f}){al}\\c{JAUNE}\\fscx120\\fscy120}}0.5 mm")


def _alpha_bord(k, n, fondu=8):
    m = min(k, n - 1 - k)
    return "" if m >= fondu else f"\\alpha&H{int(255 * (1 - m / fondu)):02X}&"


def _legendes(evt, sons, d, f, a, ips, infos):
    """Légendes façon documentaire : titre + sous-titre fixes, trait fin qui va jusqu'à l'objet (repère lissé)."""
    noms = sorted({k for v in a.values() for k in v if not k.startswith("_")})
    for nom in noms:
        pts = {i: (a[i][nom][0] * L, a[i][nom][1] * H) for i in a
               if nom in a[i] and a[i][nom][2] and 30 < a[i][nom][0] * L < L - 30 and 150 < a[i][nom][1] * H < H - 150}
        if len(pts) < 12:
            continue
        # la plus longue suite d'images consécutives
        images, cur = [], []
        for i in sorted(pts):
            if cur and i != cur[-1] + 1:
                images = max(images, cur, key=len)
                cur = []
            cur.append(i)
        images = max(images, cur, key=len)
        pts = _lisser({i: pts[i] for i in images}, 7)
        mx = statistics.median(p[0] for p in pts.values())
        my = statistics.median(p[1] for p in pts.values())
        info = infos.get(nom, {})
        sous = info.get("sous", "")
        teinte = couleur_ass(info.get("couleur", "8FD3FF"))
        w = max(largeur(nom, 74), largeur(sous, 46)) + 10
        ly = min(1150, max(330, my - 230))
        if mx < L / 2:
            x0 = min(L - 60 - w, max(60, mx + 40))
            coin = x0
        else:
            x0 = max(60, min(L - 60 - w, mx - 40 - w))
            coin = x0 + w
        x1 = x0 + w
        t_deb = d + (images[0] - 1) / ips
        t_fin = d + images[-1] / ips
        sons.append((t_deb, "pop", 0.38))
        fad = r"\fad(180,220)"
        evt(3, t_deb, t_fin, "Legende", f"{{{fad}\\pos({x0:.0f},{ly - 12:.0f})\\fscx85\\fscy85\\t(0,140,\\fscx100\\fscy100)}}{nom}")
        if sous:
            evt(3, t_deb + 0.1, t_fin, "SousLegende", f"{{{fad}\\pos({x0:.0f},{ly + 16:.0f})\\c{teinte}}}{sous}")
        # soulignement qui se déroule depuis le coin
        evt(3, t_deb, t_fin, "Trait", f"{{{fad}\\an7\\pos(0,0)\\clip({coin - 1:.0f},{ly - 5:.0f},{coin + 1:.0f},{ly + 5:.0f})"
                                      f"\\t(0,220,\\clip({x0:.0f},{ly - 5:.0f},{x1:.0f},{ly + 5:.0f}))\\p1}}{_rect(x0, ly - 3, x1, ly + 3)}{{\\p0}}")
        # trait jusqu'à l'objet, qui pousse pendant 8 images, puis anneau sur l'objet
        for k, img in enumerate(images):
            t0 = d + (img - 1) / ips
            ax, ay = pts[img]
            g = min(1.0, (k + 1) / 8)
            ex, ey = coin + (ax - coin) * g, ly + (ay - ly) * g
            al = _alpha_bord(k, len(images))
            dessin = _trait(coin, ly, ex, ey) + (_anneau(ax, ay) if g >= 1 else "")
            evt(2, t0, t0 + 1 / ips, "Trait", f"{{\\an7\\pos(0,0){al}\\p1}}{dessin}{{\\p0}}")


# ----------------------------------------------------------------------------- carton de fin
def marque_png(chemin_png, logo, police, langue):
    """18/12 : signature NovaSTEM (logo rond + « NovaSTEM » + « ▶ gratuit sur Google Play ») pour les vidéos 3D,
    même dessin que la signature des vidéos 2D (projets/commun/fin_novastem.py), sur une image 1080 × 1920
    transparente. Placée à y = 252-324 : SOUS la zone cachée par l'interface de TikTok (« Pour toi », en haut,
    ≈ 240 px), remarque de Maxime du 18/12."""
    from PIL import ImageFilter
    im = Image.new("RGBA", (L, H), (0, 0, 0, 0))
    x0, y0, k = 28, 252, 2.0
    calque = Image.new("RGBA", (L, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(calque)
    cx, cy, r = x0 + 18 * k, y0 + 18 * k, 15.5 * k
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(242, 242, 246, 255))
    try:
        lg = Image.open(logo).convert("RGBA").resize((int(30 * k), int(30 * k)))
        masque = Image.new("L", lg.size, 0)
        ImageDraw.Draw(masque).ellipse([0, 0, lg.size[0] - 1, lg.size[1] - 1], fill=255)
        calque.paste(lg, (int(cx - lg.size[0] / 2), int(cy - lg.size[1] / 2)), masque)
    except Exception:
        pass
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, 255), width=3)
    f1, f2 = ImageFont.truetype(police, int(15 * k)), ImageFont.truetype(police, int(10.5 * k))
    d.text((x0 + 41 * k, y0 + 17 * k), "NovaSTEM", font=f1, fill=(255, 255, 255, 255), anchor="ls")
    d.polygon([(x0 + 42 * k, y0 + 23.5 * k), (x0 + 42 * k, y0 + 31.5 * k), (x0 + 49 * k, y0 + 27.5 * k)], fill=(63, 203, 110, 255))
    sous = "gratuit sur Google Play" if langue == "fr" else "free on Google Play"
    d.text((x0 + 53 * k, y0 + 31.5 * k), sous, font=f2, fill=(230, 233, 247, 255), anchor="ls")
    ombre = Image.new("RGBA", (L, H), (0, 0, 0, 0))
    ombre.putalpha(calque.getchannel("A").point(lambda a: int(a * 0.85)))
    ombre = ombre.filter(ImageFilter.GaussianBlur(3.2))
    im.alpha_composite(ombre, (0, 2))
    im.alpha_composite(calque)
    im.save(chemin_png)


def carton(chemin_png, logo, police):
    im = Image.new("RGB", (L, H), (14, 14, 20))
    d = ImageDraw.Draw(im)
    lg = Image.open(logo).convert("RGBA").resize((360, 360))
    masque = Image.new("L", (360, 360), 0)
    ImageDraw.Draw(masque).rounded_rectangle((0, 0, 359, 359), 80, fill=255)
    im.paste(lg, (L // 2 - 180, 640), masque)
    f1 = ImageFont.truetype(police, 96)
    f2 = ImageFont.truetype(police, 48)
    for txt, f, y, c in (("NovaSTEM", f1, 1060, (255, 255, 255)),
                         ("Science news, explained.", f2, 1190, (200, 200, 215)),
                         ("Free app on Google Play", f2, 1270, (255, 212, 0))):
        w = d.textlength(txt, font=f)
        d.text(((L - w) / 2, y), txt, font=f, fill=c)
    im.save(chemin_png)


# ----------------------------------------------------------------------------- musique libre
def musique(sortie, duree, langue="en", titre=None):
    """Kevin MacLeod (incompetech.com), licence CC BY 4.0 : crédit dans la description."""
    try:
        r = requests.get("https://incompetech.com/music/royalty-free/pieces.json", timeout=60)
        r.raise_for_status()
        pieces = r.json()
        if isinstance(pieces, dict):
            pieces = next((v for v in pieces.values() if isinstance(v, list)), [])
        voulus = ["mysterious", "bright", "calming"]
        bons = [p for p in pieces if p.get("filename") and any(v in str(p.get("feel", "")).lower() for v in voulus)
                and not any(g in str(p.get("genre", "")).lower() for g in ("holiday", "horror", "comedy", "rock"))]
        random.seed(len(bons))
        random.shuffle(bons)
        if titre:                              # 17/12 : morceau choisi dans script.json (« musique »)
            bons = [p for p in pieces if p.get("filename") and titre.lower() in str(p.get("title", "")).lower()] + bons
        for p in bons[:6]:
            url = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/" + requests.utils.quote(p["filename"])
            m = requests.get(url, timeout=120)
            if m.ok and len(m.content) > 500000:
                open(sortie, "wb").write(m.content)
                if langue == "fr":
                    return f"Musique : « {p.get('title')} » de Kevin MacLeod (incompetech.com), licence CC BY 4.0"
                return f"Music: \"{p.get('title')}\" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0"
    except Exception as ex:
        print("musique indisponible :", ex)
    return None



def _taille(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", video], capture_output=True, text=True, check=True)
    w, h = r.stdout.strip().split(",")[:2]
    return int(w), int(h)


def _nb_images(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                        "stream=nb_read_packets", "-of", "csv=p=0", video], capture_output=True, text=True, check=True)
    return int(r.stdout.strip().split(",")[0])


def main():
    global FICHIER_POLICE
    a = argparse.ArgumentParser()
    a.add_argument("--projet", required=True)
    a.add_argument("--entree", required=True)
    a.add_argument("--segments", required=True)
    a.add_argument("--sortie", required=True)
    a.add_argument("--police", default="Montserrat-Black.ttf")
    a.add_argument("--logo", default="../app/assets/icone/icone.png")
    x = a.parse_args()
    FICHIER_POLICE = x.police
    os.makedirs(x.sortie, exist_ok=True)
    calage = json.load(open(os.path.join(x.entree, "calage.json")))
    script = json.load(open(f"projets/{x.projet}/script.json", encoding="utf-8"))
    tmp = os.path.join(x.sortie, "tmp")
    os.makedirs(tmp, exist_ok=True)
    ips = calage["ips"]
    marge = calage.get("marge", 0)

    # 1. un clip par plan (ses morceaux bout à bout)
    clips = []
    for p in calage["plans"]:
        segs = sorted(glob.glob(os.path.join(x.segments, "**", f"seg_{p['id']}_*.mp4"), recursive=True),
                      key=lambda s: int(re.search(r"_(\d+)\.mp4$", s).group(1)))
        liste = os.path.join(tmp, f"liste_{p['id']}.txt")
        open(liste, "w").write("".join(f"file '{os.path.abspath(s)}'\n" for s in segs))
        clip = os.path.join(tmp, f"clip_{p['id']}.mp4")
        # ré-encodage avec des horodatages propres (image n → n/30 s) : aucune version de ffmpeg ne peut se tromper
        sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", liste, "-vf", f"setpts=N/{ips}/TB",
           "-r", str(ips), "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", clip)
        n = _nb_images(clip)
        attendu = p.get("rendu", p["images"])
        print(f"{p['id']} : {len(segs)} morceaux, {n} images (attendu {attendu})")
        if n < p["images"]:
            raise SystemExit(f"✘ plan {p['id']} incomplet : {n} images au lieu de {attendu}")
        clips.append(clip)
    lw, lh = _taille(clips[0])

    # 2. carton de fin, à la taille des plans (aucun si « fin: bandeau » : le bandeau est dessiné dans le dernier plan)
    if calage["carton_s"] > 0:
        carton(os.path.join(tmp, "carton.png"), x.logo, x.police)
        sh("ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(ips), "-t", str(calage["carton_s"] + 0.5),
           "-i", os.path.join(tmp, "carton.png"), "-vf", f"scale={lw}:{lh},format=yuv420p",
           "-c:v", "libx264", "-crf", "12", os.path.join(tmp, "carton.mp4"))
        clips_et_carton = clips + [os.path.join(tmp, "carton.mp4")]
    else:
        clips_et_carton = clips

    # 3. enchaînement par fondus (chaque plan a « marge » images de plus : la voix reste calée)
    defs = {p["id"]: p for p in script["plans"]}
    entrees, filtre, prec = [], [f"[0:v]settb=AVTB,setpts=N/{ips}/TB,fps={ips}[e0]"], "e0"
    for c in clips_et_carton:
        entrees += ["-i", c]
    for k in range(1, len(clips_et_carton)):
        if k < len(clips):
            p = calage["plans"][k]
            tr = defs.get(p["id"], {}).get("transition", {"type": "fade", "duree": 0.2})
            coupe = p["debut_image"] / ips
        else:
            tr = {"type": "fade", "duree": 0.3}
            coupe = calage["total_images"] / ips
        duree = min(tr["duree"], max(0.04, (marge - 1) / ips)) if marge else 0.04
        sortie = f"x{k}"
        filtre.append(f"[{k}:v]settb=AVTB,setpts=N/{ips}/TB,fps={ips}[e{k}]")
        filtre.append(f"[{prec}][e{k}]xfade=transition={tr['type']}:duration={duree:.3f}:offset={coupe:.3f}[{sortie}]")
        prec = sortie
    total = calage["total_images"] / ips + calage["carton_s"]
    sh("ffmpeg", "-y", "-v", "error", *entrees, "-filter_complex", ";".join(filtre), "-map", f"[{prec}]",
       "-t", f"{total:.3f}", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", os.path.join(tmp, "image.mp4"))

    n_image = _nb_images(os.path.join(tmp, "image.mp4"))
    print(f"enchaînement : {n_image} images (attendu {round(total * ips)})")
    if n_image < round(total * ips) - 3:
        raise SystemExit("✘ enchaînement des plans trop court : montage arrêté")

    # 4. habillage (sous-titres, légendes, infographies) + bruitages
    ass = os.path.join(tmp, "habillage.ass")
    indices = habillage(calage, script, ass, lire_ancres(x.segments))
    sfx = os.path.join(tmp, "bruitages.wav")
    effets.piste(indices, total, sfx)
    dossier_police = os.path.dirname(os.path.abspath(x.police))

    # 5. son : voix + musique (baisse sous la voix) + bruitages ; image : 1080 × 1920, vignettage léger
    voix = os.path.join(x.entree, "voix.wav")
    mus = os.path.join(tmp, "musique.mp3")
    credit = musique(mus, total, script.get("langue", "en"), script.get("musique"))
    fondu_musique = "" if script.get("fin") == "boucle" else f",afade=t=out:st={total - 1.2:.2f}:d=1.2"
    final = os.path.join(x.sortie, f"{x.projet}.mp4")
    vf = (f"scale={L}:{H}:flags=lanczos,unsharp=5:5:0.5,vignette=PI/6,eq=saturation=1.06,"
          f"subtitles={ass}:fontsdir={dossier_police}")
    if credit:
        filtre = (f"[1:a]aresample=44100,apad,atrim=0:{total:.2f},asplit=2[v1][v2];"
                  f"[3:a]aresample=44100,atrim=0:{total:.2f},volume=0.2{fondu_musique}[m];"
                  f"[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
                  f"[2:a]aresample=44100,volume=0.6[fx];"
                  f"[md][v2][fx]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.0[a]")
        sons = ["-i", voix, "-i", sfx, "-i", mus]
    else:
        filtre = (f"[1:a]aresample=44100,apad,atrim=0:{total:.2f}[v];[2:a]aresample=44100,volume=0.6[fx];"
                  f"[v][fx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.0[a]")
        sons = ["-i", voix, "-i", sfx]
    marque = []
    vfin = f"[0:v]{vf}[vo];"
    if script.get("marque"):          # 18/12 : signature NovaSTEM sur les vidéos 3D (les vidéos 2D la dessinent elles-mêmes)
        png = os.path.join(tmp, "marque.png")
        marque_png(png, x.logo, x.police, script.get("langue", "en"))
        p = {q["id"]: q for q in calage["plans"]}
        q = p.get(script.get("titre_jusqua", "p1"), calage["plans"][0])
        t_on = (q["debut_image"] + q["images"]) / ips
        t_off = total - (script.get("queue", 3.0) if script.get("fin") == "bandeau" else 0.0)
        marque = ["-loop", "1", "-framerate", str(ips), "-t", f"{total:.2f}", "-i", png]
        n_in = 1 + len(sons) // 2
        vfin = (f"[0:v]{vf}[v0];[{n_in}:v]format=rgba,fade=t=in:st={t_on:.2f}:d=0.3:alpha=1,"
                f"fade=t=out:st={max(t_on, t_off - 0.3):.2f}:d=0.3:alpha=1[mq];[v0][mq]overlay=0:0:shortest=1[vo];")
    sh("ffmpeg", "-y", "-v", "error", "-i", os.path.join(tmp, "image.mp4"), *sons, *marque,
       "-filter_complex", vfin + filtre, "-map", "[vo]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow",
       "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
       "-t", f"{total:.2f}", final)
    desc = script.get("description", "") + ("\n\n" + credit if credit else "")
    open(os.path.join(x.sortie, "description.txt"), "w", encoding="utf-8").write(desc + "\n")
    sh("ffmpeg", "-y", "-v", "error", "-i", final, "-vf", f"fps=12/{total:.2f},scale=216:384,tile=6x2",
       "-frames:v", "1", os.path.join(x.sortie, "apercu.png"))
    n_final = _nb_images(final)
    print("✔ vidéo :", final, f"({total:.1f} s, {n_final} images)")
    if n_final < round(total * ips) - 3:
        raise SystemExit("✘ vidéo finale trop courte")


if __name__ == "__main__":
    main()
