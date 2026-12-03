"""Étape 3 : montage final (1080 × 1920) — plans 3D + sous-titres mot par mot + repères + musique + carton.

python monter.py --projet tardigrade --entree sorties --segments segments --sortie sorties/final
"""
import argparse
import glob
import json
import os
import random
import re
import subprocess

import requests
from PIL import Image, ImageDraw, ImageFont

L, H, IPS = 1080, 1920, 30
JAUNE = "&H0000D4FF&"          # couleurs ASS : &HBBGGRR&
BLANC = "&H00FFFFFF&"
POLICE = "Montserrat Black"


def sh(*c):
    subprocess.run(list(c), check=True)


def t_ass(s):
    s = max(0.0, s)
    h = int(s // 3600)
    m = int(s % 3600 // 60)
    return f"{h}:{m:02d}:{s % 60:05.2f}"


def norm(m):
    return re.sub(r"[^a-z0-9]", "", m.lower())


# ----------------------------------------------------------------------------- sous-titres, titre et infographies
def _cercle(cx, cy, r):
    k = 0.55 * r
    return (f"m {cx + r:.0f} {cy:.0f} b {cx + r:.0f} {cy + k:.0f} {cx + k:.0f} {cy + r:.0f} {cx:.0f} {cy + r:.0f} "
            f"b {cx - k:.0f} {cy + r:.0f} {cx - r:.0f} {cy + k:.0f} {cx - r:.0f} {cy:.0f} "
            f"b {cx - r:.0f} {cy - k:.0f} {cx - k:.0f} {cy - r:.0f} {cx:.0f} {cy - r:.0f} "
            f"b {cx + k:.0f} {cy - r:.0f} {cx + r:.0f} {cy - k:.0f} {cx + r:.0f} {cy:.0f}")


def _trait(x1, y1, x2, y2, e=3):
    dx, dy = x2 - x1, y2 - y1
    lg = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    px, py = -dy / lg * e, dx / lg * e
    return (f"m {x1 + px:.0f} {y1 + py:.0f} l {x2 + px:.0f} {y2 + py:.0f} l {x2 - px:.0f} {y2 - py:.0f} "
            f"l {x1 - px:.0f} {y1 - py:.0f}")


def _paquets(mots):
    """Groupes de 3 à 6 mots, coupés aux fins de phrase : on a le temps de lire."""
    paquets, cur = [], []
    for i, m in enumerate(mots):
        cur.append(m)
        lettres = sum(len(x["mot"]) + 1 for x in cur)
        fin_phrase = m["mot"].endswith((".", "…", "?", "!"))
        virgule = m["mot"].endswith(",") and len(cur) >= 3
        if len(cur) >= 6 or lettres >= 30 or fin_phrase or virgule:
            paquets.append(cur)
            cur = []
    if cur:
        if paquets and len(cur) <= 2 and len(paquets[-1]) + len(cur) <= 7:
            paquets[-1] += cur
        else:
            paquets.append(cur)
    return paquets


def _ligne(p, cles):
    txt = []
    for m in p:
        mot = m["mot"].replace("…", "").strip()
        if mot.endswith((".", ",")) and not re.search(r"\d\.\d", mot):
            mot = mot[:-1]
        c = JAUNE if norm(mot) in cles else BLANC
        txt.append((mot, f"{{\\c{c}}}{mot}"))
    # deux lignes équilibrées si c'est long
    total = sum(len(m) for m, _ in txt) + len(txt) - 1
    if total <= 16 or len(txt) < 3:
        return " ".join(t for _, t in txt)
    meilleur, cumul = 1, 0
    for i, (m, _) in enumerate(txt[:-1]):
        cumul += len(m) + 1
        if abs(cumul - total / 2) < abs(sum(len(x) + 1 for x, _ in txt[:meilleur]) - total / 2):
            meilleur = i + 1
    return " ".join(t for _, t in txt[:meilleur]) + "\\N" + " ".join(t for _, t in txt[meilleur:])


def lire_ancres(dossier):
    """Positions à l'écran des étiquettes, calculées au rendu : {plan: {image: {nom: [x, y, visible]}}}."""
    res = {}
    for f in glob.glob(os.path.join(dossier, "**", "ancres_*.json"), recursive=True):
        d = json.load(open(f))
        res.setdefault(d["plan"], {}).update({int(k): v for k, v in d["ancres"].items()})
    return res


def sous_titres(calage, script, chemin, ancres=None):
    ancres = ancres or {}
    cles = {norm(k) for p in script["plans"] for k in p.get("mots_cles", [])}
    ev = []
    paquets = _paquets(calage["mots"])
    for i, p in enumerate(paquets):
        debut = p[0]["debut"]
        fin = paquets[i + 1][0]["debut"] if i + 1 < len(paquets) else p[-1]["fin"] + 0.5
        fin = min(fin, p[-1]["fin"] + 0.7)
        anim = r"{\fscx85\fscy85\t(0,100,\fscx100\fscy100)}"
        ev.append(f"Dialogue: 0,{t_ass(debut)},{t_ass(fin)},Mots,,0,0,0,,{anim}{_ligne(p, cles)}")

    ips = calage["ips"]
    plans = {p["id"]: p for p in calage["plans"]}
    defs = {p["id"]: p for p in script["plans"]}

    def bornes(pid):
        p = plans[pid]
        return p["debut_image"] / ips, (p["debut_image"] + p["images"]) / ips

    # titre d'accroche en haut de l'écran (plans 1 et 2)
    if script.get("titre_ecran"):
        d = 0.05
        f = bornes("p2")[1] - 0.1 if "p2" in plans else bornes("p1")[1]
        for k, l in enumerate(script["titre_ecran"]):
            c = JAUNE if k == len(script["titre_ecran"]) - 1 else BLANC
            ev.append(f"Dialogue: 2,{t_ass(d + 0.12 * k)},{t_ass(f)},Titre,,0,0,0,,"
                      f"{{\\fad(120,250)\\pos(540,{230 + 140 * k})\\c{c}\\fscx70\\fscy70\\t(0,140,\\fscx100\\fscy100)}}{l}")

    for pid, pl in defs.items():
        hud = pl.get("hud")
        if not hud or pid not in plans:
            continue
        d, f = bornes(pid)
        n = plans[pid]["images"]
        a = ancres.get(pid, {})
        if hud == "eau":                       # jauge d'eau qui se vide
            x0, x1, y0, y1 = 905, 975, 470, 1070
            vide = d + (f - d) * 0.8
            ev.append(f"Dialogue: 1,{t_ass(d)},{t_ass(f)},Cadre,,0,0,0,,{{\\fad(200,200)\\an7\\pos(0,0)\\p1}}"
                      f"m {x0} {y0} l {x1} {y0} l {x1} {y1} l {x0} {y1} l {x0} {y0} "
                      f"m {x0 + 6} {y0 + 6} l {x0 + 6} {y1 - 6} l {x1 - 6} {y1 - 6} l {x1 - 6} {y0 + 6}{{\\p0}}")
            haut_fin = y1 - 6 - int((y1 - y0 - 12) * 0.04)
            ms = int((vide - d) * 1000)
            ev.append(f"Dialogue: 1,{t_ass(d)},{t_ass(f)},Eau,,0,0,0,,{{\\fad(200,200)\\an7\\pos(0,0)"
                      f"\\clip({x0},{y0 + 6},{x1},{y1})\\t(0,{ms},\\clip({x0},{haut_fin},{x1},{y1}))\\p1}}"
                      f"m {x0 + 10} {y0 + 10} l {x1 - 10} {y0 + 10} l {x1 - 10} {y1 - 10} l {x0 + 10} {y1 - 10}{{\\p0}}")
            ev.append(f"Dialogue: 1,{t_ass(d)},{t_ass(f)},Info,,0,0,0,,{{\\fad(200,200)\\pos({(x0 + x1) // 2},{y0 - 55})}}WATER")
            pas = 0.1
            t = d
            while t < f - 0.01:
                v = max(0.0, min(1.0, (t - d) / max(0.1, vide - d)))
                pct = round(95 - 92 * (v * v * (3 - 2 * v)))
                c = "&H0050A0FF&" if pct < 20 else BLANC
                ev.append(f"Dialogue: 1,{t_ass(t)},{t_ass(min(f, t + pas))},Info,,0,0,0,,{{\\pos({(x0 + x1) // 2},{y1 + 55})\\c{c}}}{pct}%")
                t += pas
        elif hud == "annees":                  # compteur d'années qui accélère
            t, pas = d + 0.3, 0.08
            while t < f - 0.01:
                v = (t - d - 0.3) / max(0.1, (f - d) * 0.8)
                an = max(1, min(30, int(1 + 29 * min(1, v) ** 2.2)))
                ev.append(f"Dialogue: 1,{t_ass(t)},{t_ass(min(f, t + pas))},Compteur,,0,0,0,,"
                          f"{{\\pos(540,300)}}{an} {{\\c{JAUNE}}}YEAR{'S' if an > 1 else ''}")
                t += pas
        elif hud == "cellules":                # grossissement façon « zoom »
            t, pas = d + 0.2, 0.08
            while t < f - 0.01:
                v = min(1.0, (t - d - 0.2) / max(0.1, (f - d) * 0.85))
                z = 10 ** (1 + 3.3 * v)
                txt = f"{z:,.0f}".replace(",", " ")
                ev.append(f"Dialogue: 1,{t_ass(t)},{t_ass(min(f, t + pas))},Compteur,,0,0,0,,"
                          f"{{\\pos(540,300)}}ZOOM {{\\c{JAUNE}}}×{txt}")
                t += pas
        # échelle : une barre entre la queue et le museau de l'animal
        if hud == "echelle" and a:
            for img in sorted(a):
                v = a[img]
                if "_queue" not in v or not v["_queue"][2]:
                    continue
                t0 = d + (img - 1) / ips
                xq, yq = v["_queue"][0] * L, v["_queue"][1] * H
                xt, yt = v["_tete"][0] * L, v["_tete"][1] * H
                xa, xb = max(40, min(xq, xt)), min(L - 40, max(xq, xt))
                y = min(yq, yt) - 250
                al = _alpha(img, n, a, "_queue")
                ev.append(f"Dialogue: 1,{t_ass(t0)},{t_ass(t0 + 1 / ips)},Barre,,0,0,0,,{{\\an7\\pos(0,0){al}\\p1}}"
                          f"m {xa:.0f} {y - 4:.0f} l {xb:.0f} {y - 4:.0f} l {xb:.0f} {y + 4:.0f} l {xa:.0f} {y + 4:.0f} "
                          f"m {xa:.0f} {y - 22:.0f} l {xa + 7:.0f} {y - 22:.0f} l {xa + 7:.0f} {y + 22:.0f} l {xa:.0f} {y + 22:.0f} "
                          f"m {xb - 7:.0f} {y - 22:.0f} l {xb:.0f} {y - 22:.0f} l {xb:.0f} {y + 22:.0f} l {xb - 7:.0f} {y + 22:.0f}{{\\p0}}")
                ev.append(f"Dialogue: 1,{t_ass(t0)},{t_ass(t0 + 1 / ips)},Info,,0,0,0,,{{\\pos({(xa + xb) / 2:.0f},{y - 60:.0f}){al}\\c{JAUNE}\\fscx125\\fscy125}}0.5 mm")
        # étiquettes qui suivent un objet (point + trait + nom)
        if a:
            noms = {k for v in a.values() for k in v if not k.startswith("_")}
            for nom in noms:
                for img in sorted(a):
                    v = a[img].get(nom)
                    if not v or not v[2]:
                        continue
                    t0 = d + (img - 1) / ips
                    ax, ay = v[0] * L, v[1] * H
                    if not (20 < ax < L - 20 and 120 < ay < H - 120):
                        continue
                    lx = min(L - 230, max(230, ax + (150 if ax < L / 2 else -150)))
                    ly = max(170, ay - 200)
                    al = _alpha(img, n, a, nom)
                    ev.append(f"Dialogue: 1,{t_ass(t0)},{t_ass(t0 + 1 / ips)},Barre,,0,0,0,,{{\\an7\\pos(0,0){al}\\p1}}"
                              f"{_cercle(ax, ay, 11)} {_trait(ax, ay, lx, ly + 34)}{{\\p0}}")
                    ev.append(f"Dialogue: 1,{t_ass(t0)},{t_ass(t0 + 1 / ips)},Etiquette,,0,0,0,,{{\\pos({lx:.0f},{ly:.0f}){al}}}{nom}")
    entete = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {L}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Mots,{POLICE},90,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,6,3,2,70,70,430,1
Style: Titre,{POLICE},128,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,1,0,1,8,4,5,40,40,40,1
Style: Info,{POLICE},66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,1,0,1,5,2,5,20,20,20,1
Style: Compteur,{POLICE},104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,1,0,1,7,3,5,20,20,20,1
Style: Etiquette,{POLICE},64,&H00FFFFFF,&H00FFFFFF,&H40180F0A,&H64000000,-1,0,0,0,100,100,2,0,3,14,0,5,20,20,20,1
Style: Barre,{POLICE},20,&H0000D4FF,&H0000D4FF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,3,0,7,0,0,0,1
Style: Cadre,{POLICE},20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,3,0,7,0,0,0,1
Style: Eau,{POLICE},20,&H00FFA040,&H00FFA040,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(chemin, "w", encoding="utf-8").write(entete + "\n".join(ev) + "\n")


def _alpha(img, n, a, nom):
    """Apparition et disparition en douceur (8 images) des infographies qui suivent un objet."""
    vis = [i for i in a if nom in a[i] and a[i][nom][2]]
    if not vis:
        return ""
    k = min(img - min(vis), max(vis) - img)
    if k >= 8:
        return ""
    return f"\\alpha&H{int(255 * (1 - k / 8)):02X}&"


# ----------------------------------------------------------------------------- carton de fin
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
def musique(sortie, duree):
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
        for p in bons[:6]:
            url = "https://incompetech.com/music/royalty-free/mp3-royaltyfree/" + requests.utils.quote(p["filename"])
            m = requests.get(url, timeout=120)
            if m.ok and len(m.content) > 500000:
                open(sortie, "wb").write(m.content)
                return f"Music: \"{p.get('title')}\" by Kevin MacLeod (incompetech.com), licensed under CC BY 4.0"
    except Exception as ex:
        print("musique indisponible :", ex)
    return None


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--projet", required=True)
    a.add_argument("--entree", required=True)
    a.add_argument("--segments", required=True)
    a.add_argument("--sortie", required=True)
    a.add_argument("--police", default="Montserrat-Black.ttf")
    a.add_argument("--logo", default="../app/assets/icone/icone.png")
    x = a.parse_args()
    os.makedirs(x.sortie, exist_ok=True)
    calage = json.load(open(os.path.join(x.entree, "calage.json")))
    script = json.load(open(f"projets/{x.projet}/script.json", encoding="utf-8"))
    tmp = os.path.join(x.sortie, "tmp")
    os.makedirs(tmp, exist_ok=True)

    # 1. plans 3D bout à bout, dans l'ordre
    ordre = {p["id"]: i for i, p in enumerate(calage["plans"])}
    segs = sorted(glob.glob(os.path.join(x.segments, "**", "seg_*.mp4"), recursive=True),
                  key=lambda f: (ordre[re.search(r"seg_(p\d+)_", f).group(1)], int(re.search(r"_(\d+)\.mp4$", f).group(1))))
    liste = os.path.join(tmp, "liste.txt")
    open(liste, "w").write("".join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", os.path.join(tmp, "plans.mp4"))

    # 2. carton de fin (1,6 s)
    carton(os.path.join(tmp, "carton.png"), x.logo, x.police)
    sh("ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(IPS), "-t", str(calage["carton_s"]),
       "-i", os.path.join(tmp, "carton.png"), "-vf", f"scale=540:960,fade=in:0:8,format=yuv420p",
       "-c:v", "libx264", "-crf", "12", os.path.join(tmp, "carton.mp4"))
    open(liste, "w").write(f"file '{os.path.abspath(os.path.join(tmp, 'plans.mp4'))}'\nfile '{os.path.abspath(os.path.join(tmp, 'carton.mp4'))}'\n")
    sh("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", liste, "-c:v", "libx264", "-crf", "12",
       "-pix_fmt", "yuv420p", os.path.join(tmp, "image.mp4"))

    # 3. sous-titres + agrandissement 1080 × 1920
    ass = os.path.join(tmp, "mots.ass")
    sous_titres(calage, script, ass, lire_ancres(x.segments))
    dossier_police = os.path.dirname(os.path.abspath(x.police))
    total = calage["total_images"] / IPS + calage["carton_s"]

    # 4. son : voix + musique discrète, qui baisse sous la voix
    voix = os.path.join(x.entree, "voix.wav")
    mus = os.path.join(tmp, "musique.mp3")
    credit = musique(mus, total)
    final = os.path.join(x.sortie, f"{x.projet}.mp4")
    vf = (f"scale={L}:{H}:flags=lanczos,unsharp=5:5:0.6,"
          f"subtitles={ass}:fontsdir={dossier_police}")
    if credit:
        filtre = (f"[1:a]apad,atrim=0:{total:.2f},asplit=2[v1][v2];"
                  f"[2:a]atrim=0:{total:.2f},volume=0.22,afade=t=out:st={total - 1.2:.2f}:d=1.2[m];"
                  f"[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
                  f"[md][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.0[a]")
        sh("ffmpeg", "-y", "-v", "error", "-i", os.path.join(tmp, "image.mp4"), "-i", voix, "-i", mus,
           "-filter_complex", f"[0:v]{vf}[vo];" + filtre, "-map", "[vo]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow",
           "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
           "-t", f"{total:.2f}", final)
    else:
        sh("ffmpeg", "-y", "-v", "error", "-i", os.path.join(tmp, "image.mp4"), "-i", voix, "-vf", vf,
           "-af", f"apad,atrim=0:{total:.2f},loudnorm=I=-14:TP=-1.0", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.2f}", final)
    # description + miniatures de contrôle
    desc = script.get("description", "") + ("\n\n" + credit if credit else "")
    open(os.path.join(x.sortie, "description.txt"), "w", encoding="utf-8").write(desc + "\n")
    sh("ffmpeg", "-y", "-v", "error", "-i", final, "-vf", f"fps=12/{total:.2f},scale=216:384,tile=6x2",
       "-frames:v", "1", os.path.join(x.sortie, "apercu.png"))
    print("✔ vidéo :", final, f"({total:.1f} s)")


if __name__ == "__main__":
    main()
