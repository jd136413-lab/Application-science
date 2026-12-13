"""Effets de cinéma appliqués à chaque image après le dessin SVG (avant le montage, donc sans toucher aux sous-titres
ni au titre d'accroche, ajoutés plus tard par monter.py).

Une scène les demande en glissant un commentaire dans son SVG :  <!--fx {"bloom": 0.7, "ca": 0.5}-->
Plusieurs commentaires se combinent (on garde la plus grande valeur ; les reflets s'additionnent).
  bloom      0-1.5  halo lumineux autour de ce qui brille
  seuil      120-240 luminosité à partir de laquelle ça brille (190 par défaut)
  vignette   0-1    coins assombris
  ca         0-1    aberration chromatique (bords rouge/bleu), pour les chocs
  zoomflou   0-1    flou de zoom vers le centre (coups de zoom rapides)
  centre     [x, y] centre du flou de zoom (repère 540 × 960)
  reflets    [[x, y, force, couleur?], …] reflets d'objectif (traînée horizontale + fantômes), repère 540 × 960
Tout est fait en 8 bits avec OpenCV, flous larges calculés en petit : quelques centièmes de seconde par image.
"""
import json
import re

import cv2
import numpy as np

_RE = re.compile(r"<!--fx (\{.*?\})-->")
_VIG = {}


def lire_fx(svg):
    fx = {}
    for m in _RE.finditer(svg):
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        for k, v in d.items():
            if k == "reflets":
                fx.setdefault("reflets", []).extend(v)
            elif k == "centre":
                fx["centre"] = v
            elif isinstance(v, (int, float)):
                fx[k] = max(fx.get(k, 0), v) if k != "seuil" else v
    return fx


def balise(**fx):
    """Commentaire à insérer dans un SVG de scène."""
    return "<!--fx " + json.dumps(fx, separators=(",", ":")) + "-->"


def _vignette(h, w, force):
    cle = (h, w, round(force, 2))
    if cle not in _VIG:
        y, x = np.ogrid[:h, :w]
        d = np.sqrt(((x - w / 2) / (w * 0.62)) ** 2 + ((y - h / 2) / (h * 0.62)) ** 2)
        m = 1 - force * np.clip(d - 0.55, 0, None) ** 1.6 * 1.4
        m = np.clip(m, 0, 1)
        _VIG[cle] = cv2.merge([(m * 255).astype(np.uint8)] * 3)
    return _VIG[cle]


def _flou_large(img, sigma_quart):
    h, w = img.shape[:2]
    p = cv2.resize(img, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    p = cv2.GaussianBlur(p, (0, 0), sigma_quart)
    return cv2.resize(p, (w, h), interpolation=cv2.INTER_LINEAR)


def _signature_nette(img, avant, k):
    """Remet la zone de la signature NovaSTEM (en haut à gauche) telle qu'avant un effet de choc, avec un bord fondu."""
    x1, y1, f = int(250 * k), int(150 * k), int(16 * k)
    m = np.ones((y1, x1), np.float32)
    rampe = np.linspace(1, 0, f, dtype=np.float32)
    m[:, -f:] *= rampe[None, :]
    m[-f:, :] *= rampe[:, None]
    m3 = cv2.merge([m] * 3)
    img = img.copy()
    img[:y1, :x1] = (img[:y1, :x1].astype(np.float32) * (1 - m3) + avant[:y1, :x1].astype(np.float32) * m3).astype(np.uint8)
    return img


def appliquer(img, fx):
    """img : BGR uint8 (1080 × 1920). Renvoie l'image traitée."""
    h, w = img.shape[:2]
    k = w / 540.0
    if fx.get("zoomflou", 0) > 0.01:
        avant = img
        cx, cy = fx.get("centre", [270, 480])
        acc = img.astype(np.uint16)
        n = 4
        for i in range(1, n):
            e = 1 + 0.018 * fx["zoomflou"] * i
            M = np.float32([[e, 0, cx * k * (1 - e)], [0, e, cy * k * (1 - e)]])
            acc += cv2.warpAffine(img, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        img = _signature_nette((acc // n).astype(np.uint8), avant, k)
    if fx.get("bloom", 0) > 0.01:
        seuil = int(fx.get("seuil", 190))
        lut = np.clip((np.arange(256) - seuil) * (255.0 / max(1, 255 - seuil)), 0, 255).astype(np.uint8)
        clair = cv2.LUT(img, lut)
        b1 = _flou_large(clair, 3.0)
        b2 = _flou_large(clair, 12.0)
        f = fx["bloom"]
        img = cv2.addWeighted(img, 1.0, b1, 0.55 * f, 0)
        img = cv2.addWeighted(img, 1.0, b2, 0.45 * f, 0)
    if fx.get("reflets"):
        calque = np.zeros((h // 4, w // 4, 3), np.uint8)
        for r in fx["reflets"]:
            x, y, force = r[0] * k / 4, r[1] * k / 4, float(r[2])
            coul = r[3] if len(r) > 3 else "#ffd9a0"
            c = coul.lstrip("#")
            bgr = tuple(int(int(c[i:i + 2], 16) * min(1.0, force)) for i in (4, 2, 0))
            # traînée horizontale fine (style anamorphique), à peine visible
            for lx, ly, a in ((0.42, 1.2, 0.35), (0.22, 2.5, 0.25)):
                col = tuple(int(v * a) for v in bgr)
                cv2.ellipse(calque, (int(x), int(y)), (int(w / 4 * lx * force), max(1, int(ly * force))), 0, 0, 360, col, -1, cv2.LINE_AA)
            # deux fantômes très doux alignés sur le centre de l'image
            vx, vy = w / 8 - x, h / 8 - y
            for t, rr, a in ((1.3, 14, 0.10), (1.8, 6, 0.16)):
                col = tuple(int(v * a) for v in bgr)
                cv2.circle(calque, (int(x + vx * t), int(y + vy * t)), max(1, int(rr * force * k / 2)), col, -1, cv2.LINE_AA)
        calque = cv2.GaussianBlur(calque, (0, 0), 3.0)
        img = cv2.add(img, cv2.resize(calque, (w, h), interpolation=cv2.INTER_LINEAR))
    if fx.get("ca", 0) > 0.01:
        avant = img
        b, g, r = cv2.split(img)
        e = 0.006 * fx["ca"]
        def ech(ch, s):
            M = np.float32([[s, 0, w / 2 * (1 - s)], [0, s, h / 2 * (1 - s)]])
            return cv2.warpAffine(ch, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
        img = _signature_nette(cv2.merge([ech(b, 1 - e), g, ech(r, 1 + e)]), avant, k)
    if fx.get("vignette", 0) > 0.01:
        img = cv2.multiply(img, _vignette(h, w, fx["vignette"]), scale=1 / 255.0)
    return img


def traiter_fichier(chemin, svg):
    fx = lire_fx(svg)
    if not fx:
        return
    img = cv2.imread(chemin, cv2.IMREAD_COLOR)
    img = appliquer(img, fx)
    cv2.imwrite(chemin, img, [cv2.IMWRITE_PNG_COMPRESSION, 1])
