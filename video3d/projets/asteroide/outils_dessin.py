"""Vidéo « quasi-lune » (Kamoʻoalewa, Tianwen-2), version 2 du 10/12/2026, en anglais et en français.
Le projet de chaque langue (projets/asteroide-en, projets/asteroide-fr) fixe LANGUE puis exécute ce fichier.

Repère de dessin : 540 × 960 (rendu en 1080 × 1920). Zones sûres (étude du 07/12) :
  - en haut, rien d'important au-dessus de y = 120 (onglets des applis) ;
  - titre d'accroche (plans 1-2) dessiné au montage vers y = 135-270 ;
  - sous-titres vers y = 595-690 : rien d'important dessous ;
  - colonne des boutons à droite : rien d'important à x > 390 sous y = 420.
Chaque fonction de plan reçoit s (secondes depuis le début du plan) et D (durée du plan calée sur la voix)."""
import math
import random

from anim import *
from dessin import ORANGE, W, H, etiquette, nova, point_interro, cercle_rep, fleche, compteur

ROSE = "#FF5A8A"
BLEU = "#3D7BFF"


# ----------------------------------------------------------------------------- décor
def fond(s, dx=0.0, dy=0.0, graine=1, n=110):
    r = random.Random(graine)
    e = ""
    for i in range(n):
        x, y, t = r.uniform(-40, W + 40), r.uniform(-40, H + 40), r.uniform(0.6, 2.0)
        prof = r.uniform(0.2, 1.0)
        sc = 0.55 + 0.45 * math.sin(s * r.uniform(1.5, 3.5) + i)
        e += (f'<circle cx="{x + dx * prof:.1f}" cy="{y + dy * prof:.1f}" r="{t:.1f}" fill="#fff" '
              f'opacity="{0.25 + 0.6 * sc * prof:.2f}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>'
            '<radialGradient id="g" cx="0.5" cy="0.35" r="0.85"><stop offset="0" stop-color="#1b2152"/>'
            '<stop offset="1" stop-color="#070918"/></radialGradient>'
            '<filter id="lueur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="12"/></filter>'
            '<filter id="flou" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>'
            '<filter id="ombre"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000" flood-opacity="0.7"/></filter>'
            f'</defs><rect width="{W}" height="{H}" fill="url(#g)"/>{e}')


def fin():
    return "</svg>"


def terre(cx, cy, r, rot=0.0):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.07}" fill="#4aa3ff" opacity="0.28" filter="url(#lueur)"/>'
            f'<clipPath id="ct{int(cx)}{int(cy)}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#2f6fd6"/>'
            f'<g clip-path="url(#ct{int(cx)}{int(cy)})"><g transform="translate({rot % (2 * r) - r:.1f},0)">'
            + "".join(f'<path d="M{cx - r * 0.6 + k * 2 * r} {cy - r * 0.3} q {r * 0.3} {-r * 0.4} {r * 0.6} {-r * 0.1} '
                      f'q {r * 0.2} {r * 0.3} {-r * 0.1} {r * 0.5} q {-r * 0.4} {r * 0.1} {-r * 0.5} {-r * 0.4} Z" fill="#3fb26b"/>'
                      f'<path d="M{cx + r * 0.2 + k * 2 * r} {cy + r * 0.2} q {r * 0.4} {-r * 0.1} {r * 0.5} {r * 0.3} '
                      f'q {-r * 0.2} {r * 0.4} {-r * 0.5} {r * 0.2} Z" fill="#3fb26b"/>' for k in (-1, 0, 1))
            + f'<path d="M{cx - r * 0.25} {cy - r * 0.92} q {r * 0.25} {-r * 0.05} {r * 0.45} {r * 0.12} q {-r * 0.1} {r * 0.2} '
              f'{-r * 0.35} {r * 0.15} q {-r * 0.15} {-r * 0.1} {-r * 0.1} {-r * 0.27} Z" fill="#3fb26b"/>'
              f'<ellipse cx="{cx + r * 0.3}" cy="{cy - r * 0.8}" rx="{r * 0.22}" ry="{r * 0.04}" fill="#fff" opacity="0.7"/>'
              f'<ellipse cx="{cx - r * 0.55}" cy="{cy - r * 0.55}" rx="{r * 0.18}" ry="{r * 0.035}" fill="#fff" opacity="0.6"/>'
            + f'</g><circle cx="{cx - r * 0.35}" cy="{cy - r * 0.35}" r="{r}" fill="#fff" opacity="0.06"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#9fd0ff" stroke-width="3" opacity="0.6"/>')


def lune(cx, cy, r, cratere=0.0):
    s = (f'<circle cx="{cx}" cy="{cy}" r="{r * 1.18}" fill="#fff3c4" opacity="0.35" filter="url(#lueur)"/>'
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#efe4bf"/>')
    for (dx, dy, k) in ((-0.3, -0.2, 0.22), (0.25, 0.1, 0.16), (-0.05, 0.35, 0.12), (0.35, -0.35, 0.1)):
        s += f'<circle cx="{cx + dx * r}" cy="{cy + dy * r}" r="{k * r}" fill="#d8cba0"/>'
    if cratere > 0:
        s += (f'<circle cx="{cx + 0.55 * r}" cy="{cy - 0.45 * r}" r="{0.16 * r * cratere}" fill="#bfae80"/>'
              f'<circle cx="{cx + 0.55 * r}" cy="{cy - 0.45 * r}" r="{0.1 * r * cratere}" fill="#a8976a"/>')
    return s


def caillou(cx, cy, r, rot=0.0, graine=3):
    rr = random.Random(graine)
    pts = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        k = rr.uniform(0.82, 1.04) * (1.45 if abs(math.cos(a)) > 0.6 else 1.0)
        pts.append((r * k * math.cos(a), r * 0.62 * k * math.sin(a)))
    s = f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f})">'
    s += f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="#8a7a6a" stroke="#5f5246" stroke-width="{max(1, r / 25):.1f}"/>'
    s += f'<polygon points="{" ".join(f"{x * 0.85 - r * 0.12:.1f},{y * 0.7 - r * 0.12:.1f}" for x, y in pts)}" fill="#9d8d7c"/>'
    for _ in range(6):
        s += f'<circle cx="{rr.uniform(-0.8, 0.8) * r:.1f}" cy="{rr.uniform(-0.3, 0.3) * r:.1f}" r="{rr.uniform(0.06, 0.14) * r:.1f}" fill="#6e6155"/>'
    return s + "</g>"


def sonde(cx, cy, e=1.0, bras=0.0, rot=0.0):
    s = f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.1f}) scale({e:.3f})">'
    for sx in (-1, 1):
        x0 = -90 if sx < 0 else 28
        s += f'<rect x="{x0}" y="-14" width="62" height="28" fill="#2b4a9c" stroke="#9fb6ff" stroke-width="2"/>'
        s += "".join(f'<line x1="{x0 + k}" y1="-14" x2="{x0 + k}" y2="14" stroke="#9fb6ff" stroke-width="1"/>' for k in (20, 41))
    s += '<rect x="-26" y="-26" width="52" height="52" rx="4" fill="#d9a441" stroke="#8c6420" stroke-width="2"/>'
    s += '<rect x="-26" y="-26" width="52" height="16" rx="4" fill="#e8bd62"/>'
    s += '<path d="M-14 -26 Q 0 -54 14 -26 Z" fill="#ddd"/>'
    if bras > 0:
        L = 60 * bras
        s += f'<line x1="0" y1="26" x2="0" y2="{26 + L:.1f}" stroke="#ccc" stroke-width="6"/><circle cx="0" cy="{30 + L:.1f}" r="8" fill="#ccc"/>'
    return s + "</g>"


def stade(cx, cy, l=330):
    return (f'<ellipse cx="{cx}" cy="{cy + 8}" rx="{l / 2}" ry="{l / 5}" fill="#00000055"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{l / 2}" ry="{l / 5}" fill="#c9cfd8" stroke="#8a92a0" stroke-width="3"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{l / 2.6}" ry="{l / 7.5}" fill="#3e9a4a"/>'
            f'<line x1="{cx}" y1="{cy - l / 7.5}" x2="{cx}" y2="{cy + l / 7.5}" stroke="#fff" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{l / 22}" fill="none" stroke="#fff" stroke-width="2"/>')


def anneau(x, y, s, t0, r=34):
    """Cercle orange qui apparaît puis pulse doucement."""
    k = pop(s, t0, 0.3)
    if k <= 0:
        return ""
    puls = 1 + 0.08 * math.sin((s - t0) * 6)
    return f'<circle cx="{x}" cy="{y}" r="{r * k * puls:.1f}" fill="none" stroke="{ORANGE}" stroke-width="4"/>'


def etiq(x, y, texte, s, t0, couleur="#fff", taille=18, t1=None):
    a = fondu(s, t0, 0.2, t1)
    k = pop(s, t0, 0.3)
    return groupe(etiquette(0, 0, texte, couleur, taille), x, y, max(0.01, k), opacite=a)


def mascotte(x, y, e, s, regard=(1, -1), humeur="surpris", bras=None):
    bob = 2.5 * math.sin(s * 3.2)
    cligne = (s % 3.1) < 0.12
    return nova(x, y + bob, e, regard=(0, 0.3) if cligne else regard, humeur=humeur, bras=bras)



def fusee(x, y, s, poussee=1.0):
    fl = 1 + 0.15 * math.sin(s * 40)
    return (f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<path d="M-14 0 Q 0 {90 * fl * poussee:.1f} 14 0 Z" fill="{ORANGE}"/>'
            f'<path d="M-8 0 Q 0 {52 * fl * poussee:.1f} 8 0 Z" fill="#fff6c0"/>'
            '<rect x="-16" y="-170" width="32" height="170" rx="6" fill="#eee"/>'
            '<rect x="-16" y="-120" width="32" height="10" fill="#c33"/>'
            '<path d="M-16 -170 Q 0 -215 16 -170 Z" fill="#d33"/>'
            '<path d="M-16 -40 L -32 0 L -16 0 Z" fill="#bbb"/><path d="M16 -40 L 32 0 L 16 0 Z" fill="#bbb"/></g>')


