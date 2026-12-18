"""Fin commune des vidéos 2D NovaSTEM (11/12/2026) : logo, signature en haut à gauche, bandeau de fin
« Tape NovaSTEM dans Google Play ». Extrait de projets/asteroide/scenes_v2.py, pour être réutilisé.
À exécuter (exec) APRÈS outils_dessin.py et après avoir défini le dictionnaire T (clés : gratuit, installer,
editeur, cherche) et _COMMUN (dossier de ce fichier)."""
import base64
import io
import math
import os

def _logo():
    try:
        from PIL import Image
        im = Image.open(os.path.join(_COMMUN, "..", "..", "..", "app", "assets", "icone", "icone.png")).convert("RGBA")
        im = im.resize((128, 128))
        b = io.BytesIO()
        im.save(b, "PNG")
        return base64.b64encode(b.getvalue()).decode()
    except Exception:
        return None


LOGO = _logo()


QUEUE_BANDEAU = 3.0      # durée du bandeau de fin (même valeur que « queue » dans script.json)


def logo_img(x, y, t):
    return (f'<image x="{x}" y="{y}" width="{t}" height="{t}" href="data:image/png;base64,{LOGO}"/>' if LOGO else
            f'<rect x="{x}" y="{y}" width="{t}" height="{t}" rx="{t * 0.22:.0f}" fill="{BLEU}"/>')


def bandeau(s, t0):
    """Bandeau de fin (11/12) : carte NovaSTEM, puis la recherche « NovaSTEM » tapée dans Google Play, le
    résultat et un doigt qui touche « Installer ». Le chemin vers l'app se voit DANS la vidéo, sans lien à
    cliquer (TikTok ne rend pas les liens cliquables sous 1 000 abonnés). Tout reste hors de la colonne des
    boutons à droite (x > 390 sous y = 420)."""
    k = pop(s, t0, 0.45)
    if k <= 0:
        return ""
    out = ""
    carte = (f'<rect x="-215" y="-52" width="430" height="104" rx="20" fill="#0d1030" stroke="{ORANGE}" stroke-width="3"/>'
             + logo_img(-200, -36, 72) +
             '<text x="-112" y="-6" font-family="Montserrat" font-weight="900" font-size="32" fill="#fff">NovaSTEM</text>'
             f'<text x="-112" y="24" font-family="Montserrat" font-weight="800" font-size="16" fill="{ORANGE}">{T["gratuit"]}</text>')
    out += groupe(carte, 270, 235, k)
    # barre de recherche de Google Play, le mot tapé lettre par lettre
    b = sortie(prog(s, t0 + 0.35, t0 + 0.65))
    if b > 0:
        mot = "NovaSTEM"
        n = int(round(len(mot) * prog(s, t0 + 0.6, t0 + 1.25)))
        curseur = "|" if (n < len(mot) or int(s * 3) % 2 == 0) else ""
        barre = ('<rect x="-230" y="-26" width="460" height="52" rx="26" fill="#fff"/>'
                 # triangle Google Play
                 '<path d="M-208 -13 L-208 13 L-186 0 Z" fill="#01875F"/>'
                 '<circle cx="-160" cy="-3" r="8" fill="none" stroke="#5f6368" stroke-width="3"/>'
                 '<line x1="-154" y1="3" x2="-147" y2="10" stroke="#5f6368" stroke-width="3" stroke-linecap="round"/>'
                 f'<text x="-132" y="8" font-family="Montserrat" font-weight="700" font-size="22" fill="#202124">{mot[:n]}'
                 f'<tspan fill="#01875F">{curseur}</tspan></text>')
        out += groupe(barre, 270, 346, mix(0.9, 1, b), opacite=b)
    # résultat : l'app, avec le bouton vert « Installer »
    r = pop(s, t0 + 1.35, 0.4)
    if r > 0:
        appui = prog(s, t0 + 1.95, t0 + 2.15)                     # le doigt touche le bouton
        enfonce = 1 - 0.08 * math.sin(math.pi * appui)
        res = ('<rect x="-172" y="-40" width="344" height="80" rx="18" fill="#fff"/>'
               + logo_img(-160, -28, 56) +
               '<text x="-92" y="-4" font-family="Montserrat" font-weight="800" font-size="21" fill="#202124">NovaSTEM</text>'
               f'<text x="-92" y="20" font-family="Montserrat" font-weight="600" font-size="13" fill="#5f6368">{T["editeur"]}</text>'
               + groupe('<rect x="-50" y="-19" width="100" height="38" rx="19" fill="#01875F"/>'
                        f'<text x="0" y="6" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="16" fill="#fff">{T["installer"]}</text>',
                        110, 0, enfonce))
        out += groupe(res, 212, 465, r)
        # le doigt (cercle de touche) puis l'onde
        d = sortie(prog(s, t0 + 1.55, t0 + 1.95))
        if d > 0:
            fx, fy = mix(330, 322, d), mix(560, 470, d)
            out += (f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="17" fill="#fff" opacity="{0.85 * d * (1 - 0.6 * prog(s, t0 + 2.3, t0 + 2.6)):.2f}" '
                    f'stroke="{ORANGE}" stroke-width="3"/>')
            o = prog(s, t0 + 2.0, t0 + 2.55)
            if 0 < o < 1:
                out += (f'<circle cx="322" cy="465" r="{20 + 46 * sortie(o):.1f}" fill="none" stroke="#3ddc84" '
                        f'stroke-width="4" opacity="{1 - o:.2f}"/>')
    # consigne écrite, pour ceux qui regardent sans le son
    c = prog(s, t0 + 1.6, t0 + 1.9)
    if c > 0:
        out += groupe(f'<text x="0" y="0" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="17" '
                      f'fill="#fff">{T["cherche"]}</text>', 220, 548, opacite=c)
    return out


def marque(s):
    """Signature permanente en haut à gauche (12/12, version B choisie par Maxime, planche 114) : logo rond cerclé
    de blanc, « NovaSTEM » et « ▶ gratuit sur Google Play », SANS pastille, avec une ombre douce pour rester
    lisible sur tous les fonds. Un reflet traverse le logo toutes les 8 s pour qu'on la remarque sans être gêné.
    Sous la zone de l'interface des réseaux (y 126-162 depuis le 18/12), hors du titre."""
    en = T.get("gratuit", "").startswith("free")
    sous = "free on Google Play" if en else "gratuit sur Google Play"
    t = (s % 8.0) / 0.9                               # reflet : 0,9 s toutes les 8 s, sur le logo
    reflet = ""
    if t < 1:
        x = -10 + 50 * t
        reflet = (f'<g clip-path="url(#cmlogo)"><polygon points="{x:.1f},0 {x + 9:.1f},0 {x - 3:.1f},36 {x - 12:.1f},36" '
                  'fill="#fff" opacity="0.45"/></g>')
    ombre = ('<filter id="cmombre" x="-20%" y="-40%" width="140%" height="180%">'
             '<feGaussianBlur in="SourceAlpha" stdDeviation="1.6"/><feOffset dy="1" result="o"/>'
             '<feComponentTransfer><feFuncA type="linear" slope="0.85"/></feComponentTransfer>'
             '<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    c = ('<defs><clipPath id="cmlogo"><circle cx="18" cy="18" r="15"/></clipPath>' + ombre + '</defs>'
         '<g filter="url(#cmombre)">'
         '<circle cx="18" cy="18" r="15.5" fill="#f2f2f6"/>'
         '<g clip-path="url(#cmlogo)">' + logo_img(0, 0, 36) + '</g>'
         '<circle cx="18" cy="18" r="15.2" fill="none" stroke="#ffffff" stroke-width="1.6"/>'
         '<text x="41" y="17" font-family="Montserrat" font-weight="800" font-size="15" fill="#fff">NovaSTEM</text>'
         '<path d="M42 23.5 L 42 31.5 L 49 27.5 Z" fill="#3FCB6E"/>'
         '<text x="53" y="31.5" font-family="Montserrat" font-weight="700" font-size="10.5" fill="#e6e9f7" '
         f'xml:space="preserve">{sous}</text></g>' + reflet)
    # 18/12 : 126-162 (= 252-324 px en 1080 × 1920) : l'ancienne place (96-132) était cachée par le haut de TikTok
    # (« Pour toi »), remarque de Maxime. Le contenu des plans commence sous y = 166.
    return groupe(c, 14, 126, opacite=0.95)


def _avec_marque(f, dernier):
    def plan(s, D):
        svg = f(s, D)
        if dernier and s > D - QUEUE_BANDEAU:                   # pas de signature sur le bandeau de fin
            return svg
        i = svg.rfind("</svg>")
        return svg[:i] + marque(s) + svg[i:] if i >= 0 else svg
    return plan


