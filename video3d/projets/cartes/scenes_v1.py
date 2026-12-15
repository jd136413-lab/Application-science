# Plans de la vidéo « Ce paquet de cartes n'a jamais existé » (15/12/2026), grille qualité v2.
# Exécuté par projets/cartes-<langue>/scenes.py, qui définit LANGUE avant.
# Idée : on mélange un paquet, on compte les choix (52 × 51 × 50…), le nombre géant 52! s'écrit à l'écran,
# puis 8 milliards de personnes qui mélangent depuis le Big Bang ne remplissent qu'un point invisible de la jauge.
# Faits : 52! = 80 658 175 170 943 878 571 660 636 856 403 766 975 289 505 440 883 277 824 000 000 000 000 ≈ 8,07 × 10^67 ;
# 8 × 10^9 personnes × 4,35 × 10^17 s (13,8 milliards d'années) ≈ 3,5 × 10^27 mélanges, soit ≈ 4 × 10^-41 du total.
import math
import os
import random

_ICI = os.path.dirname(os.path.abspath(__file__))
_COMMUN = os.path.join(_ICI, "..", "commun")
exec(open(os.path.join(_ICI, "..", "asteroide", "outils_dessin.py"), encoding="utf-8").read())
exec(open(os.path.join(_COMMUN, "outils_v2.py"), encoding="utf-8").read())

FACT52 = "80658175170943878571660636856403766975289505440883277824000000000000"
VALEURS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
ENSEIGNES = [("♠", "#1a1a2e"), ("♥", "#e0303c"), ("♦", "#e0303c"), ("♣", "#1a1a2e")]

T = {
    "en": {"jamais": "never seen before", "choix": "choices", "total": "≈ 8 × 10<tspan dy='-14' font-size='60%'>67</tspan>",
           "zeros": "67 zeros", "pers": "8 billion people", "sec": "1 shuffle / second", "bigbang": "since the Big Bang",
           "ans": "13.8 billion years", "essaye": "tried", "rien": "not even a speck", "unique": "UNIQUE",
           "gratuit": "free on Google Play · Android", "installer": "Install", "editeur": "Science &amp; tech news",
           "cherche": "Search “NovaSTEM” on Google Play"},
    "fr": {"jamais": "jamais vu", "choix": "choix", "total": "≈ 8 × 10<tspan dy='-14' font-size='60%'>67</tspan>",
           "zeros": "67 zéros", "pers": "8 milliards de personnes", "sec": "1 mélange / seconde", "bigbang": "depuis le Big Bang",
           "ans": "13,8 milliards d'années", "essaye": "essayé", "rien": "même pas un grain", "unique": "UNIQUE",
           "gratuit": "gratuit sur Google Play · Android", "installer": "Installer", "editeur": "Actus sciences et tech",
           "cherche": "Tape « NovaSTEM » dans Google Play"},
}[LANGUE]

exec(open(os.path.join(_COMMUN, "fin_novastem.py"), encoding="utf-8").read())


def carte(x, y, e=1.0, rot=0.0, face=None, op=1.0):
    """Carte à jouer 60 × 86 (dessin simple). face = (valeur, indice d'enseigne) ou None pour le dos."""
    if face is None:
        c = ('<rect x="-30" y="-43" width="60" height="86" rx="6" fill="#fff" stroke="#c9cfdd" stroke-width="1"/>'
             '<rect x="-25" y="-38" width="50" height="76" rx="4" fill="#3D7BFF"/>'
             '<path d="M-25 -38 L 25 38 M25 -38 L -25 38" stroke="#6f9dff" stroke-width="2"/>'
             '<circle cx="0" cy="0" r="10" fill="#FF5A8A"/>')
    else:
        v, k = face
        sym, coul = ENSEIGNES[k]
        c = ('<rect x="-30" y="-43" width="60" height="86" rx="6" fill="#fff" stroke="#c9cfdd" stroke-width="1"/>'
             f'<text x="-24" y="-24" font-family="Montserrat" font-weight="900" font-size="15" fill="{coul}">{v}</text>'
             f'<text x="0" y="12" text-anchor="middle" font-family="DejaVu Sans" font-size="34" fill="{coul}">{sym}</text>')
    return groupe(c, x, y, e, rot, opacite=op)


def tirage(i):
    r = random.Random(1000 + i)
    return (r.choice(VALEURS), r.randrange(4))


# ----------------------------------------------------------------------------- plans
def p1(s, D):
    """« Quand tu mélanges bien un jeu de cartes, tu crées sans doute un ordre que personne n'a jamais vu. »"""
    cut = D * 0.5
    c = ""
    if s < cut:
        # mélange « en queue d'aronde » : deux demi-paquets qui s'entrelacent, déjà en mouvement
        u = (s * 1.3) % 1.0
        for i in range(16):
            cote = -1 if i % 2 == 0 else 1
            t = prog(u, i / 20, i / 20 + 0.25)
            x = mix(270 + cote * 90, 270, doux(t))
            y = mix(470 - i * 1.5, 470 - (15 - i) * 2, doux(t)) - 30 * math.sin(math.pi * t)
            c += carte(x, y, 1.5, cote * 12 * (1 - t))
        c = camera(c, mix(1.15, 1.0, sortie(prog(s, 0, cut))) * zoom_coup(s, 0, 0.05), 270, 470)
        return ouvrir("#0f3a2a", "#082418", 0, 1, s) + c + fin()
    u = s - cut
    # éventail : chaque carte se retourne
    n = 13
    for i in range(n):
        a = -60 + 120 * i / (n - 1)
        k = sortie(prog(u, i * 0.04, i * 0.04 + 0.4))
        ax = math.radians(a * k)
        x, y = 270 + 180 * math.sin(ax), 600 - 180 * math.cos(ax)
        retourne = prog(u, 0.5 + i * 0.05, 0.7 + i * 0.05)
        e = 1.3 * abs(math.cos(math.pi * retourne)) if retourne < 1 else 1.3
        c += groupe(carte(0, 0, 1, 0, tirage(i) if retourne > 0.5 else None), x, y, 1.0, a * k).replace(
            'scale(1.0000)', '') if False else groupe(f'<g transform="scale({max(0.05, e / 1.3) * 1.3:.3f},1.3)">' + carte(0, 0, 1, 0, tirage(i) if retourne > 0.5 else None) + '</g>', x, y, 1.0, a * k)
    c += groupe(gros(0, 0, T["jamais"], 36, JAUNE), 270, 300, pop(u, (D - cut) * 0.6, 0.35))
    c += eclat(s, cut + (D - cut) * 0.6, 270, 290, 120, JAUNE)
    return ouvrir("#0f3a2a", "#082418", 0, 1, s) + c + fin()


def p2(s, D):
    """« 52 cartes : 52 choix pour la première, 51 pour la deuxième, 50 pour la troisième… »"""
    c = ""
    etapes = [("52", 0.12), ("51", 0.42), ("50", 0.68)]
    for k, (n, f) in enumerate(etapes):
        x = 110 + k * 160
        t0 = D * f
        # emplacement vide puis la carte qui tombe dedans
        c += f'<rect x="{x - 42}" y="{410 - 60}" width="84" height="120" rx="10" fill="none" stroke="#ffffff55" stroke-width="3" stroke-dasharray="8 6"/>'
        a = sortie(prog(s, t0 + 0.2, t0 + 0.6))
        if a > 0:
            c += carte(x, mix(250, 410, a), 1.3, mix(-25, 0, a), tirage(20 + k))
        c += groupe(gros(0, 0, n, 50, ORANGE) + gros(0, 26, T["choix"], 16, "#fff"), x, 540, pop(s, t0, 0.3))
        if k < 2:
            c += groupe(gros(0, 0, "×", 40, "#fff"), x + 80, 545, pop(s, D * etapes[k + 1][1], 0.3))
    c += groupe(gros(0, 0, "…", 50, "#fff"), 500, 540, pop(s, D * 0.85, 0.3))
    return ouvrir("#0f3a2a", "#082418", 0, 2, s) + c + fin()


def p3(s, D):
    """« Au total : 8 suivi de 67 zéros façons de les ranger. »"""
    c = ""
    n = int(len(FACT52) * sortie(prog(s, 0.1, D * 0.6)))
    chiffres = FACT52[:n]
    # le nombre géant s'écrit, 17 chiffres par ligne
    for k in range(0, len(chiffres), 17):
        ligne = chiffres[k:k + 17]
        c += (f'<text x="270" y="{330 + (k // 17) * 50}" text-anchor="middle" font-family="Montserrat" font-weight="900" '
              f'font-size="38" fill="#fff" letter-spacing="1">{ligne}</text>')
    c += groupe(f'<rect x="-150" y="-40" width="300" height="72" rx="18" fill="{ORANGE}"/>'
                f'<text x="0" y="12" text-anchor="middle" font-family="Montserrat" font-weight="900" font-size="38" fill="#0b0e26">{T["total"]}</text>',
                270, 560, pop(s, D * 0.65, 0.35) * zoom_coup(s, D * 0.65, 0.08))
    c += eclat(s, D * 0.65, 270, 555, 140, ORANGE)
    return ouvrir("#0f3a2a", "#082418", 0, 3, s) + camera(c, mix(1.0, 1.05, prog(s, 0, D)), 270, 450) + fin()


def p4(s, D):
    """« Si 8 milliards de personnes mélangeaient un paquet chaque seconde depuis le Big Bang… »"""
    cut = D * 0.5
    c = terre3d(270, 450, 120, s, tourne=20, villes=1.0)
    # petites cartes qui s'envolent tout autour de la Terre (les mélanges)
    r = random.Random(5)
    for i in range(26):
        a0 = r.uniform(0, 2 * math.pi)
        t = (s * 0.6 + i / 26) % 1
        d = 130 + 90 * t
        c += carte(270 + d * math.cos(a0 + s * 0.3), 450 + d * math.sin(a0 + s * 0.3), 0.32, s * 200 + i * 40, None, 1 - t)
    c += groupe(gros(0, 0, T["pers"], 30 if LANGUE == "fr" else 34, JAUNE), 270, 290, pop(s, 0.1, 0.35))
    c += groupe(gros(0, 0, T["sec"], 24, "#fff"), 270, 330, pop(s, D * 0.25, 0.35))
    if s > cut:
        u = s - cut
        c += f'<rect width="{W}" height="{H}" fill="#fff" opacity="{0.9 * (1 - prog(u, 0, 0.5)):.2f}"/>' if u < 0.5 else ""
        c += groupe('<rect x="-170" y="-36" width="340" height="80" rx="18" fill="#0b0e26" opacity="0.88"/>'
                    + gros(0, 0, T["bigbang"], 26, ORANGE) + gros(0, 30, T["ans"], 18, "#fff"), 270, 600 - 20, pop(u, 0.2, 0.35))
        fx_ajoute(ca=0.8 * (1 - prog(u, 0, 0.4)))
    return ouvrir("#05071a", "#0e1440", 80, 4, s) + c + fin()


def p5(s, D):
    """« … elles n'auraient même pas essayé une infime partie de tous les ordres possibles. »"""
    c = ""
    # une jauge géante, et la loupe qui cherche la partie déjà essayée
    c += '<rect x="40" y="420" width="460" height="46" rx="23" fill="#ffffff22" stroke="#ffffff55" stroke-width="2"/>'
    k = prog(s, D * 0.25, D * 0.6)
    lx, ly = mix(400, 60, doux(k)), 443
    c += f'<circle cx="{lx:.1f}" cy="{ly}" r="44" fill="#ffffff11" stroke="#fff" stroke-width="6"/>'
    c += f'<line x1="{lx + 31:.1f}" y1="{ly + 31}" x2="{lx + 62:.1f}" y2="{ly + 62}" stroke="#fff" stroke-width="10" stroke-linecap="round"/>'
    if k >= 1:
        c += f'<circle cx="44" cy="443" r="{1.5 + 0.8 * math.sin(s * 8):.1f}" fill="{ORANGE}"/>'
    c += groupe(gros(0, 0, "0,000…0004 %" if LANGUE == "fr" else "0.000…0004%", 40, ORANGE), 270, 330, pop(s, D * 0.55, 0.35))
    c += etiq(270, 375, T["rien"], s, D * 0.65, "#fff", 22)
    return ouvrir("#0f3a2a", "#082418", 0, 5, s) + c + fin()


def p6(s, D):
    """« Ton paquet bien mélangé est sans doute unique dans toute l'histoire de l'Univers. » puis bandeau."""
    Dv = max(1.0, D - QUEUE_BANDEAU)
    c = f'<circle cx="270" cy="460" r="170" fill="{JAUNE}" opacity="0.18" filter="url(#lueur)"/>'
    for i in range(7):
        c += carte(270 + (i - 3) * 6, 470 - i * 3, 1.9, (i - 3) * 2, None if i < 6 else tirage(99))
    r = random.Random(9)
    for i in range(14):
        a = r.uniform(0, 2 * math.pi)
        d = 140 + 20 * math.sin(s * 3 + i)
        c += f'<circle cx="{270 + d * math.cos(a + s * 0.5):.1f}" cy="{470 + d * math.sin(a + s * 0.5):.1f}" r="2.5" fill="#fff" opacity="0.8"/>'
    c += groupe(gros(0, 0, T["unique"], 64, JAUNE), 270, 300, pop(s, Dv * 0.55, 0.4))
    c += eclat(s, Dv * 0.55, 270, 280, 150, JAUNE)
    c = fondu_fin(camera(c, mix(1.0, 1.08, prog(s, 0, Dv)), 270, 460), s, Dv)
    c, _ = avec_bandeau(c, s, D)
    return ouvrir("#0f3a2a", "#082418", 0, 6, s) + c + fin()


PLANS = {f"p{i}": _avec_marque(globals()[f"p{i}"], i == 6) for i in range(1, 7)}
