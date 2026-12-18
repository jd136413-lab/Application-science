# Plans de la vidéo « Les 3 portes » (problème de Monty Hall), 17/12/2026, format « Devine ! ».
# Exécuté par projets/portes-<langue>/scenes.py, qui définit LANGUE avant.
# Les 1 000 parties sont VRAIMENT jouées (tirage au hasard, graine fixe) : les compteurs affichent le vrai résultat.
# Plateau de jeu télé, couleurs vives (pas de fond bleu nuit), Nova joue le candidat.
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

T = {
    "en": {"choix": "YOUR PICK", "garder": "STAY", "changer": "SWITCH", "parties": "games", "gagne": "wins",
           "deux_tiers": "2 out of 3", "cent": "100 doors", "ici": "the car is almost surely here", "toi": "you",
           "lettres": "Almost 1,000 PhDs: \u201cWRONG!\u201d", "et_toi": "WHAT ABOUT YOU?",
           "cas": "the 3 possible cases", "voiture_en": "car behind", "gagne_g": "STAY wins", "gagne_c": "SWITCH wins",
           "un_sur_3": "1 in 3", "deux_sur_3": "2 in 3", "sait": "the host knows", "pct": "{p} %",
           "toi_pct": "you: 1 %", "elle_pct": "this one: 99 %",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"choix": "TON CHOIX", "garder": "GARDER", "changer": "CHANGER", "parties": "parties", "gagne": "gagne",
           "deux_tiers": "2 fois sur 3", "cent": "100 portes", "ici": "la voiture est presque sûrement là", "toi": "toi",
           "lettres": "Près de 1 000 docteurs : « FAUX ! »", "et_toi": "ET TOI ?",
           "cas": "les 3 cas possibles", "voiture_en": "voiture derrière", "gagne_g": "GARDER gagne",
           "gagne_c": "CHANGER gagne", "un_sur_3": "1 sur 3", "deux_sur_3": "2 sur 3", "sait": "l'animateur sait",
           "pct": "{p} %", "toi_pct": "toi : 1 %", "elle_pct": "celle-ci : 99 %",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())

CALAGE, T0 = None, 0.0

# ----------------------------------------------------------------------------- les 1 000 parties, jouées pour de vrai
def _jouer(n=1000, graine=2026):
    r = random.Random(graine)
    garder, changer, hist = 0, 0, []
    for _ in range(n):
        voiture, choix = r.randrange(3), r.randrange(3)
        # le présentateur ouvre une porte vide parmi celles qui restent
        ouvrables = [p for p in range(3) if p != choix and p != voiture]
        ouverte = r.choice(ouvrables)
        autre = next(p for p in range(3) if p not in (choix, ouverte))
        garder += choix == voiture
        changer += autre == voiture
        hist.append((garder, changer))
    return hist


PARTIES = _jouer()

# ----------------------------------------------------------------------------- dessin
PORTES_X = (110, 270, 430)
Y_PORTE, L_PORTE, H_PORTE = 375, 120, 220
COUL_PORTE = ("#ff5a8a", "#3d7bff", "#3fcb6e")


def plateau(s):
    """Plateau de jeu télé : dégradé violet-rose, projecteurs, sol brillant."""
    c = ouvrir("#6a2bd6", "#ff5aa8", 0, 1, s)
    for k, x in enumerate((60, 270, 480)):
        a = 0.10 + 0.05 * math.sin(s * 1.5 + k)
        c += f'<polygon points="{x - 20},0 {x + 20},0 {x + 150 * (k - 1) + 120},700 {x + 150 * (k - 1) - 120},700" fill="#fff" opacity="{a:.2f}"/>'
    c += '<rect x="0" y="560" width="540" height="400" fill="#2a0f5c" opacity="0.55"/>'
    c += '<ellipse cx="270" cy="565" rx="300" ry="26" fill="#ffd84a" opacity="0.25"/>'
    return c


def chevre(x, y, e=1.0):
    return (f'<g transform="translate({x},{y}) scale({e})">'
            '<ellipse cx="0" cy="0" rx="30" ry="18" fill="#f4f1ea" stroke="#5b4a3a" stroke-width="2.5"/>'
            '<rect x="-22" y="12" width="6" height="22" fill="#5b4a3a"/><rect x="-8" y="12" width="6" height="22" fill="#5b4a3a"/>'
            '<rect x="10" y="12" width="6" height="22" fill="#5b4a3a"/><rect x="20" y="10" width="6" height="22" fill="#5b4a3a"/>'
            '<ellipse cx="34" cy="-16" rx="14" ry="11" fill="#f4f1ea" stroke="#5b4a3a" stroke-width="2.5"/>'
            '<path d="M30 -26 Q 26 -40 18 -42" stroke="#5b4a3a" stroke-width="3" fill="none"/>'
            '<path d="M38 -26 Q 40 -40 48 -42" stroke="#5b4a3a" stroke-width="3" fill="none"/>'
            '<circle cx="38" cy="-18" r="2.2" fill="#222"/><path d="M42 -6 L 44 4 L 38 2 Z" fill="#d8c8a8"/>'
            '<path d="M-30 -4 L -40 -12" stroke="#5b4a3a" stroke-width="3"/></g>')


def auto(x, y, e=1.0):
    return (f'<g transform="translate({x},{y}) scale({e})">'
            '<path d="M-46 8 L -42 -8 Q -30 -12 -20 -24 L 18 -24 Q 30 -12 44 -8 L 48 8 Z" fill="#ff3b3b" stroke="#7a1010" stroke-width="2.5"/>'
            '<path d="M-16 -20 L 14 -20 L 24 -9 L -26 -9 Z" fill="#bfe6ff"/>'
            '<circle cx="-26" cy="10" r="9" fill="#222"/><circle cx="28" cy="10" r="9" fill="#222"/>'
            '<circle cx="-26" cy="10" r="3.5" fill="#bbb"/><circle cx="28" cy="10" r="3.5" fill="#bbb"/>'
            '<circle cx="44" cy="-2" r="3" fill="#ffd84a"/></g>')


def porte(i, ouverture=0.0, contenu="", e=1.0, cx=None, cy=None, numero=True):
    """Porte i (0, 1, 2) : ouverture 0 → 1 (le battant pivote, on voit derrière)."""
    x = PORTES_X[i] if cx is None else cx
    y = Y_PORTE if cy is None else cy
    w, h = L_PORTE * e, H_PORTE * e
    c = (f'<rect x="{x - w / 2 - 8 * e:.1f}" y="{y - h / 2 - 8 * e:.1f}" width="{w + 16 * e:.1f}" height="{h + 8 * e:.1f}" '
         f'rx="{10 * e:.1f}" fill="#ffd84a"/>'
         f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#2a1450"/>')
    if ouverture > 0 and contenu:
        c += contenu
    lb = w * (1 - 0.85 * ouverture)                   # battant vu en perspective
    if lb > 1:
        col = COUL_PORTE[i % 3]
        c += (f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{lb:.1f}" height="{h:.1f}" fill="{col}" '
              f'stroke="#1b0b38" stroke-width="{3 * e:.1f}"/>'
              f'<circle cx="{x - w / 2 + lb * 0.85:.1f}" cy="{y:.1f}" r="{5 * e:.1f}" fill="#ffd84a"/>')
        if numero and ouverture < 0.3:
            c += gros(x - w / 2 + lb / 2, y - h * 0.12 + 18 * e, str(i + 1), 64 * e, "#fff")
    return c


def nova_candidat(s, x=270, y=640, bras=None, humeur="surpris"):
    return mascotte(x, y, 0.36, s, regard=(1, -1), humeur=humeur, bras=bras)


def puce(x, y, texte, coul, k=1.0, taille=24):
    if k <= 0:
        return ""
    w = len(texte) * taille * 0.72 + 34
    return groupe(f'<rect x="{-w / 2:.1f}" y="-24" width="{w:.1f}" height="48" rx="24" fill="{coul}" stroke="#fff" stroke-width="3"/>'
                  + gros(0, 9, texte, taille, "#fff"), x, y, k)


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """« Une voiture, deux chèvres. Tu choisis la porte un. »"""
    c = plateau(s)
    # coup d'œil derrière les portes pendant la première seconde (on montre l'enjeu), puis elles se ferment
    ouv = 1 - lisse(prog(s, D * 0.40, D * 0.50))      # 17/12 : ouvertes jusqu'à « deux chèvres »
    derriere = (chevre(PORTES_X[0], Y_PORTE + 60, 0.9), auto(PORTES_X[1], Y_PORTE + 70, 0.95), chevre(PORTES_X[2], Y_PORTE + 60, 0.9))
    for i in range(3):
        c += porte(i, ouv, derriere[i])
    k = pop(s, D * 0.55, 0.35)
    c += puce(PORTES_X[0], Y_PORTE + H_PORTE / 2 + 30, T["choix"], "#ff8a00", k, 18)
    c += nova_candidat(s, 72, 905)
    return c + fin()


def proba(x, y, texte, coul, k=1.0, taille=26):
    """Étiquette de probabilité (« 1 sur 3 ») au-dessus d'une porte."""
    if k <= 0:
        return ""
    w = len(texte) * taille * 0.66 + 30
    return groupe(f'<rect x="{-w / 2:.1f}" y="-22" width="{w:.1f}" height="44" rx="12" fill="#0b0e26" opacity="0.85" '
                  f'stroke="{coul}" stroke-width="3"/>' + gros(0, 9, texte, taille, coul), x, y, k)


def accolade(x0, x1, y, coul, k=1.0):
    """Accolade horizontale au-dessus des portes x0 → x1 (pointe vers le haut)."""
    if k <= 0:
        return ""
    xm = (x0 + x1) / 2
    d = (f"M{x0} {y + 14} Q {x0} {y} {x0 + 16} {y} L {xm - 14} {y} Q {xm} {y} {xm} {y - 14} "
         f"Q {xm} {y} {xm + 14} {y} L {x1 - 16} {y} Q {x1} {y} {x1} {y + 14}")
    return groupe(f'<path d="{d}" fill="none" stroke="{coul}" stroke-width="5" stroke-linecap="round"/>', opacite=k)


def p2(s, D):
    """« L'animateur, qui sait où est la voiture, ouvre une autre porte : une chèvre. Tu gardes ou tu changes ? »
    18/12 : les chances s'affichent. Ta porte : 1 sur 3. Les deux autres ensemble : 2 sur 3. Quand la porte 3 s'ouvre
    (chèvre), ses chances passent à la porte 2 : l'accolade « 2 sur 3 » se resserre sur elle."""
    c = plateau(s)
    t_ouv = D * 0.38
    o = sortie(prog(s, t_ouv, t_ouv + 0.6))
    c += porte(0) + porte(1) + porte(2, o, chevre(PORTES_X[2], Y_PORTE + 60, 0.9))
    c += eclat(s, t_ouv + 0.6, PORTES_X[2], Y_PORTE, 90, "#fff")
    yp = Y_PORTE - H_PORTE / 2 - 34
    c += proba(PORTES_X[0], yp - 20, T["un_sur_3"], "#ff8a00", pop(s, 0.1, 0.35))
    # accolade sur les portes 2 et 3, qui se resserre sur la porte 2 après l'ouverture
    r = lisse(prog(s, t_ouv + 0.7, t_ouv + 1.4))
    x0 = PORTES_X[1] - L_PORTE / 2
    x1 = mix(PORTES_X[2] + L_PORTE / 2, PORTES_X[1] + L_PORTE / 2, r)
    k2 = pop(s, 0.5, 0.35)
    c += accolade(x0, x1, yp, "#ff5a8a", k2)
    c += proba((x0 + x1) / 2, yp - 40, T["deux_sur_3"], "#ff5a8a", k2)
    c += etiq(PORTES_X[2], Y_PORTE + H_PORTE / 2 + 30, T["sait"], s, t_ouv, "#fff", 15)
    k1, k3 = pop(s, D * 0.62, 0.35), pop(s, D * 0.74, 0.35)
    c += puce(PORTES_X[0], Y_PORTE + H_PORTE / 2 + 30, T["garder"], "#3d7bff", k1, 20)
    c += puce(PORTES_X[1], Y_PORTE + H_PORTE / 2 + 30, T["changer"], "#ff5a8a", k3, 20)
    c += nova_candidat(s, 72, 905, humeur="surpris")
    return c + fin()


def coche(x, y, ok, k=1.0):
    if k <= 0:
        return ""
    if ok:
        dessin = '<circle r="17" fill="#3fcb6e" stroke="#fff" stroke-width="3"/><path d="M-8 0 L -2 7 L 9 -7" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    else:
        dessin = '<circle r="17" fill="#ff4646" stroke="#fff" stroke-width="3"/><path d="M-7 -7 L 7 7 M7 -7 L -7 7" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
    return groupe(dessin, x, y, k)


def p3(s, D):
    """« Les trois cas possibles : si la voiture est derrière ta porte, garder gagne. Si elle est derrière la deux ou
    la trois, l'animateur ouvre l'autre, et changer gagne ! » — tableau des 3 cas, ligne par ligne."""
    c = plateau(s)
    c += '<rect x="18" y="172" width="504" height="410" rx="20" fill="#0b0e26" opacity="0.6"/>'
    c += gros(270, 206, T["cas"], 26, "#fff")
    c += gros(360, 244, T["garder"], 17, "#7fb0ff") + gros(462, 244, T["changer"], 17, "#ff8ab0")
    for r in range(3):
        k = pop(s, 0.3 + r * D * 0.22, 0.35)
        if k <= 0:
            continue
        y = 300 + r * 95
        lig = ""
        for i in range(3):
            x = 60 + i * 72
            ouverte = (r == 0 and i == 2) or (r != 0 and i not in (0, r))      # porte vide ouverte par l'animateur
            cont = auto(x, y + 14, 0.34) if i == r else chevre(x, y + 14, 0.3)
            lig += porte(i, 0.9 if (i == r or ouverte) else 0.0, cont, 0.36, x, y, numero=(i != r and not ouverte))
            if i == 0:
                lig += f'<circle cx="{x}" cy="{y + 50}" r="6" fill="#ff8a00"/>'
        c += groupe(lig, opacite=min(1.0, k))
        c += coche(360, y, r == 0, k) + coche(462, y, r != 0, k)
    kt = pop(s, D * 0.82, 0.4)
    c += proba(352, 550, T["un_sur_3"], "#7fb0ff", kt, 17) + proba(470, 550, T["deux_sur_3"], "#ff8ab0", kt, 17)
    return c + fin()


def compteurs(s, avance, entete=True):
    """Deux barres qui montent avec le vrai résultat des parties jouées."""
    n = max(1, int(round(avance * len(PARTIES))))
    g, ch = PARTIES[n - 1]
    c = gros(285, 196, f"{n} {T['parties']}", 34, "#fff") if entete else ""
    base, hmax = 530, 255         # 18/12 : barres un peu plus basses (place du badge « 2 fois sur 3 » sous la signature)
    for x, val, coul, nom in ((165, g, "#3d7bff", T["garder"]), (375, ch, "#ff5a8a", T["changer"])):
        h = hmax * val / 700
        c += (f'<rect x="{x - 55}" y="{base - hmax}" width="110" height="{hmax}" rx="14" fill="#fff" opacity="0.12"/>'
              f'<rect x="{x - 55}" y="{base - h:.1f}" width="110" height="{h:.1f}" rx="14" fill="{coul}" stroke="#fff" stroke-width="3"/>')
        c += gros(x, base - h - 14, str(val), 36, "#fff")
        c += gros(x, base + 38, nom, 24, coul)
    return c


def p4(s, D):
    """« Changer gagne donc deux fois sur trois. On a joué 1 000 parties pour vérifier. » (vrais tirages au hasard)"""
    c = plateau(s)
    k = pop(s, D * 0.72, 0.4)
    c += compteurs(s, sortie(prog(s, 0.2, D * 0.7)), entete=(k < 0.05))
    n = max(1, int(round(sortie(prog(s, 0.2, D * 0.7)) * len(PARTIES))))
    g, ch = PARTIES[n - 1]
    for x, val in ((165, g), (375, ch)):                   # pourcentage dans la barre
        h = 255 * val / 700
        if h > 50:
            c += gros(x, 530 - h + 34, T["pct"].format(p=round(100 * val / n)), 22, "#fff")
    c += groupe(f'<rect x="-130" y="-29" width="260" height="58" rx="18" fill="#ff5a8a" stroke="#fff" stroke-width="4"/>'
                + gros(0, 11, T["deux_tiers"], 30, "#fff"), 270, 200, k * zoom_coup(s, D * 0.72, 0.1))
    c += eclat(s, D * 0.72, 270, 200, 160, "#ffd84a")
    return c + fin()


def p5(s, D):
    """« Avec cent portes, j'en ouvrirais quatre-vingt-dix-huit vides. Là, tu changerais, non ? »"""
    c = plateau(s)
    c += gros(290, 192, T["cent"], 36, "#fff")
    ouv = prog(s, D * 0.2, D * 0.75)
    choisie, reste = 0, 73
    for k in range(100):
        r, q = divmod(k, 10)
        x, y = 75 + q * 43, 225 + r * 40
        ordre = (k * 37) % 100 / 100                      # ordre d'ouverture mélangé
        o = 1.0 if (k not in (choisie, reste) and ordre < ouv) else 0.0
        c += porte(k % 3, o * 0.9, chevre(x, y + 6, 0.22) if o else "", 0.16, x, y, numero=False)
    if s > D * 0.75:
        k = pop(s, D * 0.75, 0.35)
        x, y = 75 + (reste % 10) * 43, 225 + (reste // 10) * 40
        c += f'<circle cx="{x}" cy="{y}" r="{26 * k:.1f}" fill="none" stroke="#ffd84a" stroke-width="5"/>'
        c += etiq(270, 650, T["ici"], s, D * 0.75, "#ffd84a", 18)
        c += etiq(x, y + 34, T["elle_pct"], s, D * 0.8, "#ffd84a", 15)
    c += f'<circle cx="75" cy="225" r="24" fill="none" stroke="#ff8a00" stroke-width="4"/>'
    c += etiq(75, 192, T["toi"], s, 0.1, "#ff8a00", 15, t1=D * 0.5)
    c += etiq(110, 192, T["toi_pct"], s, D * 0.5, "#ff8a00", 15)
    return c + fin()


def p6(s, D):
    """« En 1990, près de mille docteurs ont écrit que c'était faux. Et toi ? » puis le bandeau."""
    c = plateau(s)
    Dv0 = max(1.0, D - QUEUE_BANDEAU)
    eff = 1 - prog(s, Dv0 - 0.1, Dv0 + 0.25)             # 17/12 : tout s'efface avant le bandeau
    r = random.Random(7)
    for k in range(70):                                   # pluie de lettres
        x0, v, t0 = r.uniform(-20, 560), r.uniform(160, 300), r.uniform(-0.5, 2.0)
        y = (s - t0) * v - 40
        if -40 < y < 980 and eff > 0:
            rot = r.uniform(-30, 30) + 40 * math.sin(s * 2 + k)
            c += (f'<g transform="translate({x0:.1f},{y:.1f}) rotate({rot:.1f})"><rect x="-16" y="-11" width="32" height="22" '
                  'fill="#fff" stroke="#c8c8d8" stroke-width="1.5"/><path d="M-16 -11 L 0 2 L 16 -11" fill="none" '
                  'stroke="#c8c8d8" stroke-width="1.5"/></g>')
    c += groupe(f'<rect x="-210" y="-40" width="420" height="80" rx="20" fill="#0b0e26" opacity="0.85"/>'
                + gros(0, 12, T["lettres"], 24, "#fff"), 270, 300, pop(s, 0.2, 0.4), opacite=eff)
    c += groupe(gros(0, 0, T["et_toi"], 52 if len(T["et_toi"]) <= 10 else 38, JAUNE), 270, 430, pop(s, D * 0.45, 0.4), opacite=eff)
    c += nova_candidat(s, 72, 905, humeur="content")
    c, Dv = avec_bandeau(c, s, D)
    return c + fin()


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
