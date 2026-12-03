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


# ----------------------------------------------------------------------------- sous-titres et repères
def sous_titres(calage, script, chemin):
    cles = {norm(k) for p in script["plans"] for k in p.get("mots_cles", [])}
    mots = calage["mots"]
    paquets, cur = [], []
    for m in mots:
        cur.append(m)
        long_ = sum(len(x["mot"]) for x in cur)
        fin_phrase = m["mot"].endswith((".", "…", ",", "?", "!"))
        if len(cur) >= 2 or long_ >= 12 or fin_phrase:
            paquets.append(cur)
            cur = []
    if cur:
        paquets.append(cur)
    ev = []
    for i, p in enumerate(paquets):
        debut = p[0]["debut"]
        fin = paquets[i + 1][0]["debut"] if i + 1 < len(paquets) else p[-1]["fin"] + 0.4
        fin = min(fin, p[-1]["fin"] + 0.6)
        txt = []
        for m in p:
            mot = m["mot"].replace("…", "").strip()
            if mot.endswith((".", ",")) and not re.search(r"\d\.\d", mot):
                mot = mot[:-1]
            c = JAUNE if norm(mot) in cles else BLANC
            txt.append(f"{{\\c{c}}}{mot}")
        anim = r"{\fscx82\fscy82\t(0,90,\fscx100\fscy100)}"
        ev.append(f"Dialogue: 0,{t_ass(debut)},{t_ass(fin)},Mots,,0,0,0,,{anim}{' '.join(txt)}")
    # repères (étiquettes) pendant certains plans
    ips = calage["ips"]
    for p in calage["plans"]:
        pl = next(q for q in script["plans"] if q["id"] == p["id"])
        if not pl.get("etiquette"):
            continue
        d = p["debut_image"] / ips + 0.6
        f = (p["debut_image"] + p["images"]) / ips - 0.2
        e = pl["etiquette"]
        fade = r"{\fad(250,250)}"
        if re.match(r"^[\d.]+\s*(mm|µm|nm|cm)$", e):
            # barre d'échelle + valeur, au-dessus de l'animal
            ev.append(f"Dialogue: 1,{t_ass(d)},{t_ass(f)},Repere,,0,0,0,,{fade}{{\\pos(540,560)}}{e}")
            ev.append(f"Dialogue: 1,{t_ass(d)},{t_ass(f)},Barre,,0,0,0,,{fade}{{\\an7\\pos(300,640)\\p1}}m 0 0 l 480 0 l 480 8 l 0 8{{\\p0}}")
        else:
            ev.append(f"Dialogue: 1,{t_ass(d)},{t_ass(f)},Repere,,0,0,0,,{fade}{{\\pos(540,520)}}{e.upper()}")
    entete = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {L}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Mots,{POLICE},112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,7,4,2,60,60,640,1
Style: Repere,{POLICE},64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,2,0,1,5,3,5,40,40,40,1
Style: Barre,{POLICE},20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,3,2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(chemin, "w", encoding="utf-8").write(entete + "\n".join(ev) + "\n")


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
    sous_titres(calage, script, ass)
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
