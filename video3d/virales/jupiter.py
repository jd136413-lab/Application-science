"""Tomber dans Jupiter : du bouclier au milieu de nulle part. Le personnage tombe vers −z ; on le regarde depuis −y."""
from decor import *
from kola import lit_co

HAB = (1.0, .30, .03)


def toi(nom="toi"):
    b = Bonhomme(nom, HAB, "scaphandre", cheveux=(.10, .04, .015))
    return b


def vif(c, g=1.55):
    return tuple(float(x) ** g for x in c)


class Atmo:
    """Air de Jupiter : dégradé du bas vers le haut, entre deux ambiances (regle(k), 0 → 1)."""

    def __init__(self, a, b=None, amb=(1, .92, .82), force=.8, bruit=.35):
        b = b or a
        a, b = [tuple(vif(c) for c in q) if max(max(c) for c in q) > .3 else q for q in (a, b)]
        m = Mat("atmo", monde=True)
        v = m.n("TexCoord", sortie=0)
        z = m.n("SeparateXYZ", v, sortie=2)
        n = m.bruit(m.n("Mapping", v, Scale=(1, 1, 3.5)), 2.2, 7, .58, .8)
        z = m.math("ADD", m.plage(z, -.75, .75, lisse=False), m.math("MULTIPLY", m.math("SUBTRACT", n, .5), bruit))
        self.v = m.n("Value", sortie=None)
        self.v.outputs[0].default_value = 0
        r = [m.rampe(z, *[(i / (len(q) - 1) if len(q) > 1 else 0, c) for i, c in enumerate(q)]) for q in (a, b)]
        c = m.melange(self.v.outputs[0], r[0], r[1])
        lp = m.n("LightPath", sortie=None)
        cam = m.math("MAXIMUM", lp.outputs[0], lp.outputs[6], borne=True)
        m.t.links.new(m.n("MixShader", cam, m.n("Background", m.melange(.55, c, amb), force), m.n("Background", c, 1.0)), m.sortie.inputs[0])

    def regle(self, k):
        self.v.outputs[0].default_value = float(np.clip(k, 0, 1))


CREME = ((.55, .26, .11), (.88, .55, .28), (1.0, .82, .58), (.96, .70, .42), (.50, .42, .48), (.12, .16, .36))      # bas → haut
OCRE = ((.16, .05, .03), (.48, .18, .06), (.90, .42, .14), (.95, .60, .28), (.72, .40, .22))
BLEUTE = ((.05, .10, .20), (.14, .30, .46), (.42, .66, .78), (.80, .86, .80), (.95, .76, .50))
BRUN = ((.03, .012, .015), (.12, .045, .03), (.34, .14, .06), (.46, .22, .11), (.26, .12, .08))
NUIT = ((.004, .006, .02), (.010, .012, .045), (.018, .018, .07), (.012, .012, .05), (.006, .006, .02))
OCEAN = ((.005, .02, .06), (.01, .07, .16), (.02, .20, .32), (.04, .38, .48), (.10, .52, .56))
LUEUR = ((.60, .12, .03), (.95, .34, .07), (.90, .22, .10), (.42, .07, .16), (.12, .02, .12))


def mat_nuage(nom="nuee", clair=(.98, .93, .86), ombre=(.80, .52, .32), brume=None, em=.10, bord=.55):
    ombre = vif(ombre, 1.5)
    m = Mat(nom)
    p = pos(m, 1, True)
    b = m.bruit(p, 2.6, 8, .62)
    n = m.n("SeparateXYZ", m.n("NewGeometry", sortie=1), sortie=2)
    c = m.melange(m.plage(n, -.7, .7), ombre, clair)
    s = m.principe(c, 1.0, normale=relief_(m, b, .5, .25), emission=c, force=em, spec=0)
    f = m.n("LayerWeight", .5, sortie=1)
    a = m.math("MULTIPLY", m.plage(f, .96, bord), m.attr("op"), borne=True)
    sh = m.n("MixShader", a, m.n("BsdfTransparent"), s)
    if brume:
        coul, dist, plaf = vif(brume[0]), *brume[1:]
        d = m.n("CameraData", sortie=2)
        q = m.math("MULTIPLY", m.math("SUBTRACT", 1.0, m.math("EXPONENT", m.math("DIVIDE", d, -dist))), plaf)
        sh = m.n("MixShader", a, m.n("BsdfTransparent"), m.n("MixShader", m.math("MULTIPLY", q, m.n("LightPath", sortie=0)), s, m.n("Emission", coul, 1.0)))
    return m.fin(sh)


def cumulus(mat, g=1, r=1.0, plat=.62, nl=90):
    """Nuage bourgeonnant : union de boules vue du centre (chou-fleur)."""
    R = np.random.default_rng(g)
    th, ph = np.linspace(1e-3, np.pi - 1e-3, nl), np.linspace(0, 2 * np.pi, nl * 2)
    P, H = np.meshgrid(ph, th)
    D = np.stack([np.sin(H) * np.cos(P), np.sin(H) * np.sin(P), np.cos(H)], -1).reshape(-1, 3)

    def boules(c, q):
        t = D @ c.T
        k = q[None] ** 2 - (c ** 2).sum(1)[None] + t ** 2
        return np.where(k > 0, t + np.sqrt(np.maximum(k, 0)), 0).max(1)
    u = R.normal(0, 1, (26, 3)) * [1.25, 1.0, .55]
    c1 = u / np.linalg.norm(u, axis=1)[:, None] * R.uniform(.30, .62, (26, 1)) * [1.25, 1, .8]
    q1 = R.uniform(.34, .56, 26)
    s = np.maximum(boules(c1, q1), .45)
    u = R.normal(0, 1, (230, 3))
    u /= np.linalg.norm(u, axis=1)[:, None]
    i = np.argmax(u @ D.T, 1)
    c2 = u * (s[i] * .90)[:, None]
    s = np.maximum(s, boules(c2, R.uniform(.13, .25, 230)))
    X = D * s[:, None]
    X[:, 2] = np.where(X[:, 2] < 0, X[:, 2] * plat, X[:, 2])
    o = maillage("cumulus", X * r, grille(nl * 2, nl)[:, ::-1], mat, attrs=("op",))
    bouge(o, op=np.ones(len(X)))
    return o


class Nuees:
    """Nuages qui défilent vers le haut quand on tombe : n copies de quelques modèles."""

    def __init__(self, n, mat, g=1, large=(18, 26), fond=(3.0, 26.0), h=34.0, r=(1.2, 3.6), devant=0):
        k = np.random.default_rng(g)
        self.M = [cumulus(mat, g * 10 + i) for i in range(4)]
        for o in self.M:
            o.location = (0, 0, 500)
        self.h, self.L = h, []
        for i in range(n):
            o = self.M[i % 4] if i < 4 else lier(bpy.data.objects.new("nu", self.M[i % 4].data))
            y = fond[0] + (fond[1] - fond[0]) * (i + .5) / n
            s = k.uniform(*r) * (.7 + .05 * y)
            x = k.uniform(-1, 1) * large[0] * (.35 + .65 * y / fond[1])
            if y < 7 and abs(x) < 2.4:
                x = math.copysign(2.6 + abs(x) * .5, x or 1)
            o.rotation_euler, o.scale = (k.uniform(-.2, .2), k.uniform(-.2, .2), k.uniform(0, 6.28)), (s * 1.25, s * 1.25, s * .9)
            self.L.append((o, x, y, k.uniform(0, 1)))

    def pose(self, chute, c=(0, 0, 0), sx=0.0):
        for o, x, y, u in self.L:
            z = ((u + chute / self.h) % 1 - .5) * self.h
            o.location = (c[0] + x + sx, c[1] + y, c[2] + z)


class Stries:
    """Traits ou poussières qui montent autour de lui (face à la caméra, plan xz)."""

    def __init__(self, n=120, coul=(1, .9, .75), em=1.4, g=1, boite_=(12, 9, 18)):
        self.k, self.b, self.n = np.random.default_rng(g).random((n, 4)), boite_, n
        self.o = maillage("stries", np.zeros((n * 4, 3)), np.arange(n * 4).reshape(n, 4), brille("strie" + str(g), coul, em, "op"), lisse=False, attrs=("op",))

    def pose(self, chute, l=1.5, op=.4, c=(0, 0, 0), e=.012, vide=.9):
        k = self.k
        z = ((k[:, 0] + chute / self.b[2] * (.75 + .5 * k[:, 3])) % 1 - .5) * self.b[2]
        x, y = (k[:, 1] - .5) * self.b[0], (k[:, 2] - .5) * self.b[1]
        h = np.hypot(x, y)
        o = op * (.3 + .7 * k[:, 3]) * np.clip((h - vide) / .6, 0, 1) * np.clip(4 * (1 - 2 * np.abs(z) / self.b[2]), 0, 1)
        L = l * (.5 + k[:, 3])
        P = np.stack([np.stack([x - e, y, z], 1), np.stack([x + e, y, z], 1), np.stack([x + e, y, z + L], 1), np.stack([x - e, y, z + L], 1)], 1) + np.asarray(c, float)
        bouge(self.o, P.reshape(-1, 3), op=np.repeat(o, 4))


class Parachute:
    def __init__(self, r=2.5, c1=(1, .14, .04), c2=(.97, .95, .90), n=12):
        pa = Mat("toile")
        an = pa.n("SeparateXYZ", pa.n("TexCoord", sortie=3), sortie=None).outputs
        k_ = pa.math("FRACT", pa.math("MULTIPLY", pa.math("ARCTAN2", an[1], an[0]), n / 6.2832))
        co = pa.melange(pa.plage(k_, .48, .52), c1, c2)
        pa.fin(pa.principe(co, .7, emission=co, force=.16))
        self.r, self.n = r, n
        a, z = np.meshgrid(np.linspace(0, 2 * np.pi, n * 8 + 1), np.linspace(.05, 1, 26))
        self.a, self.z = a, z
        self.o = maillage("parachute", np.zeros((a.size, 3)), grille(n * 8 + 1, 26), pa.m)
        sf = uni("suspente", (.95, .95, .93), .6)
        self.f = [tube([(0, 0, 0), (0, 0, 1)], .014, sf, cotes=6) for _ in range(n)]

    def pose(self, p, attache, ouvert=1.0, R=None, t=0.0):
        """p : centre du bas de la toile ; attache : là où vont les fils."""
        a, z, r = self.a, self.z, self.r
        th = z * 1.45
        ra = r * np.sin(th) * (1 - .07 * np.abs(np.sin(a * self.n / 2)) * z ** 2) * (.12 + .88 * ouvert)
        co = np.stack([ra * np.cos(a), ra * np.sin(a), (r * np.cos(th) * (.85 + .9 * (1 - ouvert))) + .06 * np.sin(a * 3 + t * 6) * z], -1).reshape(-1, 3)
        bouge(self.o, co)
        R = R or rot()
        self.o.matrix_world = Matrix.Translation(Vector(p)) @ R.to_4x4()
        q = np.asarray(attache, float)
        for i, o in enumerate(self.f):
            w = (i + .0) / self.n * 6.2832
            e = r * math.sin(1.45) * (.12 + .88 * ouvert)
            b = np.asarray(p, float) + np.array(R @ Vector((e * math.cos(w), e * math.sin(w), r * math.cos(1.45) * .85)))
            v = b - q
            o.matrix_world = Matrix.Translation(Vector(q)) @ Vector(v).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, float(np.linalg.norm(v)), 1))


# ------------------------------------------------------------------ la planète
BANDES = ((0, (.36, .33, .34)), (.10, (.50, .42, .36)), (.20, (.72, .58, .43)), (.27, (.44, .25, .14)), (.33, (.86, .74, .57)), (.39, (.90, .80, .66)), (.43, (.52, .24, .10)), (.48, (.62, .31, .14)),
          (.52, (.95, .87, .74)), (.58, (.93, .82, .66)), (.62, (.50, .20, .08)), (.68, (.72, .42, .22)), (.73, (.91, .80, .63)), (.80, (.58, .38, .25)), (.88, (.66, .54, .44)), (1, (.38, .35, .36)))
TACHE = (-22, 0)                                                              # latitude, longitude


def mat_jupiter(em=0.0):
    m = Mat("jupiter")
    g, la, sp = m.attr("geo", True), m.attr("la"), m.attr("sp")
    e = m.n("Mapping", g, Scale=(1, 1, 5.5))
    n1 = m.bruit(e, 2.2, 10, .62, 1.3)
    n2 = m.bruit(m.n("Mapping", g, Scale=(1, 1, 2.6)), 9.0, 8, .65, 2.2)
    x = m.math("ADD", la, m.math("ADD", m.math("MULTIPLY", m.math("SUBTRACT", n1, .5), .085), m.math("MULTIPLY", m.math("SUBTRACT", n2, .5), .045)))
    c = m.rampe(x, *[(q, vif(k, 1.6)) for q, k in BANDES])
    c = m.melange(m.math("MULTIPLY", m.plage(n2, .55, .75), .30), c, (.90, .80, .64))
    s2 = m.math("ADD", sp, m.math("MULTIPLY", m.math("SUBTRACT", n2, .5), .30))
    anneau = m.math("FRACT", m.math("MULTIPLY", s2, 2.6))
    rg = m.melange(m.plage(anneau, .2, .8), (.60, .11, .03), (.74, .20, .07))
    c = m.melange(m.plage(s2, 1.45, 1.15), c, (.96, .90, .80))                # collerette claire
    c = m.melange(m.plage(s2, 1.06, .92), c, rg)
    return m.fin(m.principe(c, .75, emission=c, force=.05 + em, normale=relief_(m, n2, .12, .05), spec=.2))


class Jupiter:
    def __init__(self, r=5.0, a0=0.0, a1=360.0, nl=240):
        self.r = r
        la, lo = np.linspace(-89.9, 89.9, nl), np.linspace(a0, a1, int(nl * 2 * (a1 - a0) / 360))
        LO, LA = np.meshgrid(lo, la)
        rl, ro = np.radians(LA), np.radians(LO)
        D = np.stack([np.cos(rl) * np.cos(ro), np.cos(rl) * np.sin(ro), np.sin(rl)], -1).reshape(-1, 3)
        dl = ((LO - TACHE[1] + 180) % 360) - 180
        sp = np.hypot(dl / 13.0, (LA - TACHE[0]) / 7.5)
        lad = LA + (LA - TACHE[0]) * -.45 * np.exp(-(sp / 1.7) ** 2)           # les bandes contournent la tache
        self.e = lier(bpy.data.objects.new("jupiter", None))
        o = maillage("jupiter", D * r * [1, 1, .94], grille(len(lo), nl), mat_jupiter(), vects=("geo",), attrs=("la", "sp"))
        bouge(o, geo=D, la=(np.sin(np.radians(lad)) * .5 + .5).ravel(), sp=np.minimum(sp, 9).ravel())
        o.parent = self.e
        self.o = o
        if a1 - a0 >= 360:
            m = Mat("atm_j")
            f = m.n("LayerWeight", .5, sortie=1)
            a = m.math("MULTIPLY", m.plage(f, .50, .80), m.plage(f, .99, .80))
            m.fin(m.n("MixShader", m.math("MULTIPLY", a, .7), m.n("BsdfTransparent"), m.n("Emission", (1, .62, .30), 1.1)))
            h = maillage("atm_j", D * r * [1.035, 1.035, .975], grille(len(lo), nl), m.m)
            h.visible_shadow, h.parent = False, self.e

    def pose(self, p=(0, 0, 0), R=None, k=1.0):
        self.e.matrix_world = Matrix.Translation(Vector(p)) @ (R or rot()).to_4x4() @ Matrix.Diagonal((k, k, k, 1))


def espace(expo=.45, force=.55):
    rendu(expo)
    Cosmos(haut=(.012, .014, .08), bas=(.05, .05, .20), voile=(.30, .10, .40), force=force, etoiles=1.0)
    soleil((.45, .55, -.60), 4.2, (1, .95, .86), .02)
    soleil((-.7, .5, .35), 1.3, (.55, .62, 1.0), .3)


# ------------------------------------------------------------------ 1 : le saut
def saut(d, mauvaise=1.95):
    espace()
    J = Jupiter(25, nl=420)
    b = toi()
    F = Stries(90, em=1.6)
    c = Camera(34)
    K = 2.6

    def image(t):
        J.pose((3.5, 44, -19 + 1.2 * t), rot(0, 10, 0) @ rot(-33, 0, 0) @ rot(0, 0, -101 + 3.0 * t), 1 + .05 * t)
        w = math.sin(t * 6)
        if t < mauvaise:
            R = rot(-62 + 8 * math.sin(t * 2), 18 * math.sin(t * 1.7), 14)
            b.pose((-.1, 0, .25 + 1.3 * (1 - OUT(LI(t, 0, .5)))), R, K, agite("etoile", t, 2.0, .04), bouche=.5, yeux=1.1, regard=(0, -.5), sourcil=.5)
            F.pose(t * 16, 2.2, .35)
            u = LI(t, 0, mauvaise)
            c.pose((1.6 - .6 * u, -7.0 + .7 * u, 2.2 - .5 * u), (.1, 0, .25), tremble=.35, t=t)
        else:
            e = t - mauvaise
            b.pose((0, 0, -.1 + .05 * w), rot(-8 + 5 * math.sin(t * 3), 6 * math.sin(t * 2.3), 180 - 8), K, agite("chute" if e < .9 else "joues", t, 3.0, .06 if e < .9 else .01), bouche=.35 + .6 * SS(e, .5, .8), yeux=1.05 + .35 * SS(e, .5, .8), regard=(0, -1 + 1 * SS(e, .7, .9)), sourcil=.3 + .7 * SS(e, .5, .8), tete=(18 - 18 * SS(e, .6, .9), 0, 0))
            F.pose(t * 16, 2.2, .35)
            u = LI(t, mauvaise, d)
            c.pose((.3, -5.6 + 1.1 * OUT(u), .9), (.0, 0, .40), tremble=.3, t=t)
        return dict(toi=(0, 0, 1.4))
    return image


# ------------------------------------------------------------------ 2 et 3 : la fournaise et le bouclier
def coque(nom="plasma", r=1.0, force=5.0):
    """Nappe de gaz brûlant devant lui : blanche dessous, orange sur les bords, qui s'étire vers le haut."""
    m = Mat(nom)
    u = m.attr("u")
    f = m.n("LayerWeight", .4, sortie=1)
    b = m.bruit(m.n("Mapping", pos(m, 1, True), Scale=(3, 3, .7)), 1.6, 5, .6)
    v = m.n("Value", sortie=None)
    a = m.math("MULTIPLY", m.math("POWER", m.math("SUBTRACT", 1.0, u), 2.6), m.math("POWER", m.math("SUBTRACT", 1.0, f), 1.3))
    a = m.math("MULTIPLY", a, 1.5)
    a = m.math("MULTIPLY", m.math("MULTIPLY", a, m.math("ADD", .55, b)), v.outputs[0], borne=True)
    m.fin(m.n("MixShader", a, m.n("BsdfTransparent"), m.n("Emission", m.rampe(u, (0, (1, .93, .80)), (.18, (1, .66, .25)), (.5, (1, .22, .04)), (1, (.6, .05, .10))), force)))
    n = 60
    k = np.linspace(0, 1, n)
    th = np.linspace(0, 2 * np.pi, 97)
    R_ = r * np.where(k < .3, np.sin(k / .3 * np.pi / 2), 1 - .55 * ((k - .3) / .7) ** 1.4)
    Z = r * np.where(k < .3, -.55 * np.cos(k / .3 * np.pi / 2), 4.2 * ((k - .3) / .7) ** 1.3)
    co = np.stack([R_[:, None] * np.cos(th), R_[:, None] * np.sin(th), np.repeat(Z[:, None], 97, 1)], -1).reshape(-1, 3)
    o = maillage(nom, co, grille(97, n), m.m, attrs=("u",))
    bouge(o, u=np.repeat(k, 97))
    return o, v.outputs[0], co


def mini_soleil():
    e = lier(bpy.data.objects.new("soleil_j", None))
    m = Mat("soleil_m")
    b = m.bruit(pos(m, 1, True), 3.5, 7, .6, 1)
    f = m.n("LayerWeight", .5, sortie=1)
    m.fin(m.n("Emission", m.melange(f, m.rampe(b, (.3, (1, .42, .03)), (.6, (1, .72, .12)), (.8, (1, .92, .45))), (1, .30, .02)), 1.9))
    L = [sphere((0, 0, 0), 1, m.m, s=64)]
    bl, no = uni("bl_s", (1, 1, 1), .2, emission=.6), uni("no_s", (.01, .01, .01), .1)
    for s in (-1, 1):
        o = sphere((s * .34, -.90, .18), .22, bl)
        o.scale = (1, .5, 1.2)
        q = sphere((s * .30, -1.0, .16), .11, no)
        q.scale = (1, .5, 1.1)
        L += [o, q]
    o = sphere((0, -.97, -.30), .15, uni("bo_s", (.25, .03, .01), .5))
    o.scale = (1, .35, 1.25)
    L.append(o)
    k = brille("rayon", (1, .72, .12), 1.8)
    for i in range(12):
        a = i / 12 * 6.283
        L.append(fuseau([(1.15 * math.cos(a), 0, 1.15 * math.sin(a)), (1.5 * math.cos(a), 0, 1.5 * math.sin(a))], [.13, .02], [.13, .02], k, haut=(0, 1, 0), n=6))
    for o in L:
        o.parent = e
    return e


def fournaise(d, soleil_t=3.0):
    """Il fonce à 170 000 km/h ; devant lui, l'air s'illumine. Le Soleil n'en revient pas."""
    rendu(.35)
    at = Atmo(CREME, OCRE, force=.7)
    soleil((.45, .55, -.60), 3.0, (1, .95, .86), .02)
    Nu = Nuees(16, mat_nuage("nuee", brume=((.95, .66, .42), 30, .85)), 3, r=(1.0, 2.6), fond=(6, 28))
    b = toi()
    P, v, co0 = coque("plasma", 1.25, 4.5)
    F = Stries(130, (1, .70, .32), 1.8)
    S = mini_soleil()
    E = Fumee(160, mat=feu("braise", 1.0, 6), g=4)
    l = lampe((0, -.6, -1.6), 0, (1, .55, .18), .5)
    c = Camera(34)
    K = 2.5

    def image(t):
        ch = SS(t, .5, 2.4)
        at.regle(ch * .8)
        Nu.pose(t * 34 + 3)
        F.pose(t * 60, 5.0, .7)
        b.pose((0, 0, .15 + .05 * math.sin(t * 23)), rot(-14 + 3 * math.sin(t * 9), 4 * math.sin(t * 7), 180 - 14), K, agite("chute", t, 5.5, .07), bouche=.5 + .5 * ch, yeux=1.1 + .3 * ch, regard=(.9 * SS(t, soleil_t + .2, soleil_t + .4), -1 * (1 - SS(t, soleil_t + .2, soleil_t + .4))), sourcil=.5 + .5 * ch, tete=(14 * (1 - SS(t, soleil_t, soleil_t + .3)), 0, 0))
        k = 1 + .05 * math.sin(t * 41)
        P.location, P.scale = (0, 0, -1.05), (k, k, (.5 + .8 * ch) * k)
        v.default_value = 1.25 * ch
        E.jet((0, .55, -1.5), (0, .10, 7.0), t, .55, .15, .45, .55 * ch, .17)
        l.data.energy = 620 * ch * (1 + .15 * math.sin(t * 50))
        s = BACK(LI(t, soleil_t, soleil_t + .35))
        S.location, S.scale = (1.0, .6, 2.55 + .06 * math.sin(t * 5)), (max(1e-3, .50 * s),) * 3
        S.rotation_euler = (0, .1 * math.sin(t * 9), 0)
        u = LI(t, 0, d)
        pose_cam(c, t, (0, (-1.8, -6.6, -1.2), (0, 0, .25)), (1.9, (-.6, -7.2, .6), (0, 0, .2)), (d, (.5, -7.9, 1.0), (.1, 0, .55)), tremble=.8 + .6 * ch)
        return dict(plasma=(0, -1, -1.6), soleil=(1.0, .2, 2.0))
    return image


def bouclier(d, poids=2.55):
    """Le bouclier encaisse la chaleur, mais le freinage l'écrase : 228 fois son poids."""
    rendu(.35)
    Atmo(OCRE, OCRE, force=.75)
    soleil((.45, .55, -.60), 3.0, (1, .93, .82), .02)
    Nu = Nuees(14, mat_nuage("nuee", (1, .86, .68), (.72, .36, .18), brume=((.90, .48, .22), 30, .85)), 5, r=(1.0, 2.6), fond=(7, 28))
    b = toi()
    m = Mat("carbone")
    p = pos(m, 1, True)
    bu = m.bruit(p, 5, 8, .65)
    h = m.attr("h")
    e = m.rampe(m.math("MULTIPLY", h, m.math("ADD", .6, m.math("MULTIPLY", bu, .8))), (0, (0, 0, 0)), (.3, (.5, .03, .004)), (.7, (1, .25, .02)), (1, (1, .65, .2)))
    m.fin(m.principe(m.melange(m.plage(bu, .35, .7), (.05, .045, .045), (.14, .11, .095)), .75, normale=relief_(m, bu, .5, .05), emission=e, force=m.math("MULTIPLY", h, 2.4)))
    bo = revolution([(.02, -.62), (.14, -.58), (1.20, .06), (1.27, .16), (1.22, .22), (1.0, .16), (.02, .10)], m.m, cotes=96)
    bo.data.attributes.new("h", "FLOAT", "POINT")
    bouge(bo, h=np.clip(1 - (lit_co(bo)[:, 2] + .62) / .85, 0, 1))
    an = rond(1.25, .07, metal("cercle", (.80, .55, .25), .25), n=96)
    P, v, _ = coque("plasma", 1.55, 4.0)
    F = Stries(130, (1, .70, .32), 1.8)
    E = Fumee(200, mat=feu("braise", 1.0, 6), g=4)
    l = lampe((0, -.9, -1.8), 500, (1, .55, .18), .6)
    fo = metal("fonte_p", (.16, .17, .19), .42, .1, .4)
    po = revolution([(.0, 0), (.62, 0), (.66, .06), (.52, .80), (.46, .86), (0, .86)], fo, cotes=64)
    a = np.linspace(-.35, np.pi + .35, 24)
    an2 = tube(np.stack([.20 * np.cos(a), 0 * a, .98 + .20 * np.sin(a)], 1), .055, fo, cotes=12)
    an2.parent = po
    c = Camera(34)
    K = 2.3

    def image(t):
        Nu.pose(t * 30 * (1 - .6 * SS(t, 1.5, d)) + 3)
        F.pose(t * 55, 4.5, .6)
        g = OUT(LI(t, .0, .38))
        zb = -1.05 - 3.5 * (1 - g) + .03 * math.sin(t * 47)
        bo.location = an.location = (0, 0, zb)
        an.location.z += .17
        P.location = (0, 0, zb - .1)
        v.default_value = 1.1
        P.scale = (1, 1, 1 + .06 * math.sin(t * 37))
        E.jet((0, 1.0, zb - .5), (0, .25, 6.5), t, .6, .18, .55, .60, .22)
        im = poids + .28
        q = BACK(LI(t, im, im + .22)) if t > im else 0
        sq = 1 - .42 * q
        zs = zb + .14
        wob = .04 * math.sin(t * 30) * math.exp(-4 * max(0, t - im)) * (t > im)
        st = SS(t, .25, .55)
        b.pose((0, 0, zs + (.392 * K) * (sq + wob) + .6 * (1 - st)), rot(0, 0, 180 - 10), K, mele(agite("chute", t, 5, .05), mele("debout", "victoire", SS(t, .6, .85) * (1 - SS(t, 1.6, 1.9))), st), bouche=.3 + .6 * q, yeux=1 + .5 * q, regard=(0, .9 * SS(t, poids - .25, poids) - .9 * q), sourcil=.3 + .7 * q)
        b.racine.matrix_world = b.racine.matrix_world @ Matrix.Diagonal((1 + .42 * q, 1 + .42 * q, sq + wob, 1))
        zt = zs + 1.06 * K * (sq + wob)
        po.location = (0, 0, MIX(5.4, zs + 1.06 * K, LI(t, poids - .1, im) ** 2) if t < im else zt)
        po.scale = (1.25,) * 3
        pose_cam(c, t, (0, (-1.5, -7.6, -.6), (0, 0, -.3)), (1.6, (.3, -7.4, .4), (0, 0, .1)), (d, (.5, -7.9, .8), (0, 0, .35)), tremble=.8 + 2.0 * math.exp(-5 * max(0, t - im)) * (t > im))
        return dict(bouclier=(0, -1.2, zb), poids=(0, -.5, zt + .5))
    return image


# ------------------------------------------------------------------ 4, 5, 6, 7 : sous le parachute
def harnais(b):
    return b


def ouvre(d, tire_=1.05):
    rendu(.35)
    Atmo(CREME, force=.9)
    soleil((.45, .55, -.60), 3.6, (1, .95, .86), .02)
    Nu = Nuees(22, mat_nuage("nuee", brume=((.96, .72, .48), 32, .85)), 7, fond=(5, 28))
    b = toi()
    Pa = Parachute(2.3)
    F = Stries(110, em=1.3)
    S = Fumee(60, (.25, .22, .22), .5, .1, g=3)
    c = Camera(34)
    K = 2.3

    def image(t):
        e = t - tire_
        o = BACK(LI(t, tire_ + .05, tire_ + .5)) if e > 0 else 0
        frein = OUT(LI(t, tire_ + .1, tire_ + .6))
        ch = 24 * min(t, tire_ + .1) + 24 * .25 * frein + 5 * max(0, e)
        Nu.pose(ch)
        F.pose(ch * 1.6, 2.5 * (1 - .8 * frein), .4)
        z = -.35 + .85 * math.exp(-3.5 * max(0, e - .1)) * math.sin(min(1, max(0, e - .1) * 5) * 3.14) * (e > .1)
        b.pose((0, 0, z), rot(-6 * (1 - o), 6 * math.sin(t * 2), 180 - 12), K, mele(agite("chute", t, 4, .05), ((-.15, .06, .46), (.15, .06, .46), (-.09, .05, -.32), (.09, .02, -.33)), SS(t, tire_ - .2, tire_)), bouche=.2 + .6 * (e > 0) * math.exp(-1.5 * max(0, e)), yeux=1 + .3 * (e > 0), regard=(0, .9 * SS(t, tire_ - .3, tire_)), sourcil=.3)
        Pa.pose((.1 * math.sin(t * 2), .1, MIX(z + 1.6, z + 2.9, OUT(LI(t, tire_ - .15, tire_ + .25)))), (0, .12, z + .75), max(0, o) if e > -.15 else .0, t=t)
        for q in [Pa.o] + Pa.f:
            q.hide_render = bool(t < tire_ - .15)
        S.jet((0, .1, z - .6), (.2, 0, 3.2), t, .8, .12, .4, .5 * (1 - frein), .15)
        pose_cam(c, t, (0, (.8, -5.6, .2), (0, 0, .25)), (tire_, (.6, -6.0, .3), (0, 0, .35)), (tire_ + .5, (.3, -11.6, .9), (0, 0, 1.6)), (d, (.1, -11.9, 1.1), (0, 0, 1.6)), tremble=.7 * (1 - frein))
        return dict(toi=(0, 0, 1))
    return image


def chat(coul=(.90, .42, .10)):
    """Chat assis, face à −y. Renvoie (parent, queue)."""
    e = lier(bpy.data.objects.new("chat", None))
    m = Mat("poil")
    p = pos(m, 1, True)
    r_ = m.plage(m.math("SINE", m.math("ADD", m.math("MULTIPLY", m.n("SeparateXYZ", p, sortie=2), 26.0), m.math("MULTIPLY", m.bruit(p, 3, 3), 5.0))), .2, .7)
    m.fin(m.principe(m.melange(r_, coul, tuple(x * .55 for x in coul)), .8, normale=relief_(m, m.bruit(p, 30, 3), .25, .02)))
    bl, no, ro = uni("bl_c", (.97, .95, .92), .6), uni("no_c", (.01, .01, .01), .1), uni("ro_c", (.95, .45, .42), .5)
    v_ = uni("v_c", (.45, .85, .20), .1, emission=.25)
    L = [fuseau([(0, .10, 0), (0, .08, .25), (0, 0, .60), (0, -.02, .78)], [.30, .36, .24, .15], [.30, .36, .22, .15], m.m, haut=(0, 1, 0)), sphere((0, -.06, .98), .29, m.m, s=40), sphere((0, -.18, .45), .20, bl, s=28)]
    L[1].scale = (1.12, .95, .95)
    L[2].scale = (.8, .6, 1.3)
    for s in (-1, 1):
        L.append(fuseau([(s * .17, -.05, 1.15), (s * .24, -.03, 1.42)], [.12, .01], [.07, .01], m.m, haut=(0, 1, 0), n=8))
        L.append(fuseau([(s * .17, -.09, 1.16), (s * .23, -.07, 1.36)], [.07, .01], [.04, .01], ro, haut=(0, 1, 0), n=8))
        o = sphere((s * .12, -.30, 1.02), .068, v_, s=24)
        o.scale = (1, .5, 1.1)
        q = sphere((s * .12, -.335, 1.02), .035, no, s=18)
        q.scale = (.55, .4, 1.5)
        L += [o, q, sphere((s * .055, -.33, .88), .072, bl, s=20), fuseau([(s * .13, -.16, .42), (s * .13, -.26, .04)], [.075, .07], [.075, .07], m.m, haut=(0, 1, 0), n=8)]
        o = sphere((s * .13, -.31, .05), .085, bl, s=20)
        o.scale = (1, 1.3, .7)
        L.append(o)
        for k in (-1, 0, 1):
            L.append(tube([(s * .09, -.38, .88), (s * .38, -.36, .88 + .05 * k)], .004, bl, cotes=5))
    o = sphere((0, -.385, .93), .028, ro, s=16)
    o.scale = (1.3, .8, .9)
    L.append(o)
    q = fuseau([(0, .2, .08), (.35, .3, .08), (.55, .15, .25), (.50, .05, .55)], [.07, .07, .065, .05], [.07, .07, .065, .05], m.m, haut=(0, 0, 1))
    L.append(q)
    for o in L:
        o.parent = e
    return e, q


def ammoniac(d, sent=3.05):
    """Nuages d'ammoniac, moins 140 degrés… et un chat qui fait semblant de rien."""
    rendu(.42)
    Atmo(BLEUTE, force=1.0, amb=(.85, .95, 1))
    soleil((.45, .55, -.60), 4.0, (1, .96, .90), .02)
    mn = mat_nuage("nuee", (.99, .97, .93), (.62, .70, .80), brume=((.72, .84, .88), 34, .85))
    Nu = Nuees(20, mn, 9, fond=(6, 28))
    b = toi()
    Pa = Parachute(2.3)
    Gl = Points("givre", 260, uni("givre", (.92, .97, 1), .15, emission=.5))
    k = np.random.default_rng(3).random((260, 4))
    siege = cumulus(mn, 77, 1.0, .5)
    siege.scale = (1.15, .9, .75)
    ch, qu = chat()
    hal = Fumee(50, (.95, .98, 1), .5, .5, g=6)
    Pi = Fumee(70, (.80, .92, .15), .7, .55, g=8)
    fr = uni("gel", (.85, .95, 1), .25, emission=.25)
    gl = [fuseau([(0, 0, 0), (0, 0, -.06 - .03 * (i % 3))], [.022, .003], [.022, .003], fr, haut=(0, 1, 0), n=5) for i in range(7)]
    c = Camera(34)
    K = 2.5

    def image(t):
        fd = 2.2 * t
        Nu.pose(fd * 1.3 + 5)
        x = (k[:, 0] - .5) * 12 + .3 * np.sin(t * 2 + k[:, 3] * 9)
        z = ((k[:, 1] + t * .11 * (1 + k[:, 3])) % 1 - .5) * 14
        Gl.pose(np.stack([x, -2.5 + 9 * k[:, 2], z], 1), .012 + .022 * k[:, 3])
        fri = 1 - SS(t, sent, sent + .2)
        gr = .03 * math.sin(t * 62) * fri
        q = SS(t, sent + .05, sent + .3)
        xb = MIX(0, -.75, SS(t, sent - .5, sent + .1))
        pz = -.3 + .06 * math.sin(t * 1.6)
        froid = ((-.10 + gr, .17, .12), (.10 + gr, .17, .16), (-.06, .03, -.33), (.06, .03, -.33))
        nez = ((-.03, .24, .375), (.24, .10, .10), (-.09, 0, -.33), (.09, 0, -.33))
        b.pose((xb + gr * .6, 0, pz), rot(0, 3 * math.sin(t * 1.6), 180 - 14 * q - 4), K, mele(froid, nez, q), bouche=.45 * fri + .12, yeux=1.0 - .25 * q, regard=(-.9 * q * 1 if 0 else .9 * q, -.1), sourcil=.8 * fri - .5 * q, tete=(0, 0, 0))
        for i, o in enumerate(gl):
            a = (i - 3) * .17
            o.parent = b.tete
            o.location = (.17 * math.sin(a * 2.2), .17 * math.cos(a * 2.2), -.01)
            o.scale = (1, 1, max(.01, SS(t, .4 + .15 * i, 1.2 + .15 * i)))
        Pa.pose((xb + .1 * math.sin(t * 1.6), .1, pz + 2.95), (xb, .12, pz + .8), 1, rot(0, 3 * math.sin(t * 1.6), 0), t)
        hal.jet((xb + .05, -.75, pz + .78), (.25, -.35, .15), t, .9, .05, .28, .7 * fri, .35)
        cz = -1.75 + 2.6 * fri ** 1 * 0 - 3.2 * (1 - OUT(LI(t, sent - .6, sent + .15)))
        ch.location, ch.scale = (1.0, .05, cz + .42), (1.25,) * 3
        ch.rotation_euler = (0, 0, math.radians(-10 + 8 * math.sin(t * 1.5)))
        qu.rotation_euler = (0, 0, .25 * math.sin(t * 5))
        siege.location = (1.0, .25, cz + .05)
        Pi.jet((1.05, .1, cz + .55), (-.75, -.1, .55), t, 1.6, .08, .40, .55 * SS(t, sent - .3, sent), .25)
        pose_cam(c, t, (0, (.9, -8.9, .9), (0, 0, .95)), (sent - .6, (.3, -6.6, .5), (0, 0, .45)), (sent + .2, (.1, -6.9, .2), (.05, 0, .0)), (d, (-.1, -6.5, .1), (.05, 0, .0)), tremble=.2)
        return dict(chat=(1.0, 0, cz + 2.3), toi=(xb, 0, pz + 1.6))
    return image


def descend(d):
    """La chute continue, le ciel passe du clair à l'ocre."""
    rendu(.38)
    at = Atmo(BLEUTE, OCRE, force=.95)
    soleil((.45, .55, -.60), 3.4, (1, .93, .82), .02)
    Nu = Nuees(30, mat_nuage("nuee", (1, .88, .72), (.78, .42, .24), brume=((.94, .60, .34), 30, .85)), 11, fond=(3.5, 26), h=30, r=(1.0, 3.2))
    b = toi()
    Pa = Parachute(2.3)
    F = Stries(80, em=1.2)
    c = Camera(34)
    K = 2.2

    def image(t):
        at.regle(SS(t, 0, d * .8))
        Nu.pose(15 * t + 4)
        F.pose(t * 26, 1.3, .35)
        s = 5 * math.sin(t * 2.4)
        b.pose((.02 * s, 0, -1.2), rot(0, s, 180 + 20 - 25 * t), K, agite(((-.15, .06, .46), (.15, .06, .46), (-.09, .06, -.32), (.09, .02, -.33)), t, 1.5, .03), bouche=.3, yeux=1.15, regard=(0, -.9), sourcil=.5, tete=(14, 0, 0))
        Pa.pose((-.05 * s, .1, 1.75), (.02 * s, .12, -.45), 1, rot(0, s * .6, 20 * t), t)
        pose_cam(c, t, (0, (2.6, -10.5, 5.6), (0, 0, .6)), (d, (-1.2, -10.8, -1.4), (0, 0, .75)), tremble=.35)
        return dict(toi=(0, 0, 0))
    return image


def vingt(d):
    """20 degrés pile : transat, parasol, boisson fraîche."""
    rendu(.42)
    Atmo(((.50, .24, .10), (.92, .52, .24), (1, .78, .48), (.70, .80, .82), (.25, .50, .72)), force=1.0)
    soleil((.45, .55, -.60), 4.0, (1, .92, .78), .02)
    mn = mat_nuage("nuee", (1, .95, .86), (.90, .62, .42), brume=((.98, .78, .52), 34, .85))
    Nu = Nuees(18, mn, 13, fond=(7, 28))
    lit = cumulus(mn, 31, 1.0, .5)
    lit.scale = (2.3, 1.7, 1.0)
    b = toi()
    bs = bois("bois_t", (.80, .52, .26), (.55, .32, .14), 2)
    to = Mat("rayures")
    y = to.n("SeparateXYZ", pos(to, 1, True), sortie=0)
    to.fin(to.principe(to.melange(to.plage(to.math("SINE", to.math("MULTIPLY", y, 26.0)), -.1, .1), (.02, .45, .62), (.97, .96, .92)), .8))
    tr = lier(bpy.data.objects.new("transat", None))
    L = []
    for s in (-1, 1):
        L += [tube([(s * .5, .95, .05), (s * .5, -.95, 1.35)], .045, bs), tube([(s * .5, .95, .45), (s * .5, -.55, .05)], .045, bs), tube([(s * .5, .30, .62), (s * .5, -.50, .66)], .045, bs)]
    L += [tube([(-.5, -.95, 1.35), (.5, -.95, 1.35)], .045, bs), tube([(-.5, .95, .45), (.5, .95, .45)], .045, bs)]
    q = np.linspace(0, 1, 24)
    yy, zz = MIX(-.95, .95, q), MIX(1.35, .47, q) - .42 * np.sin(np.pi * q ** .8)
    X, _ = np.meshgrid(np.linspace(-.46, .46, 20), q)
    L.append(maillage("toile_t", np.stack([X, np.repeat(yy[:, None], 20, 1), np.repeat(zz[:, None], 20, 1)], -1).reshape(-1, 3), grille(20, 24), to.m))
    for o in L:
        o.parent = tr
    ve = Mat("verre_c")
    f = ve.n("LayerWeight", .4, sortie=1)
    ve = ve.fin(ve.n("MixShader", ve.math("ADD", .10, ve.math("MULTIPLY", f, .7), borne=True), ve.n("BsdfTransparent", (.95, 1, 1)), ve.n("BsdfGlossy", (1, 1, 1), .05)))
    co = lier(bpy.data.objects.new("cocktail", None))
    for o in (revolution([(.10, 0), (.12, .02), (.02, .05), (.02, .18), (.15, .30), (.19, .55), (.18, .55), (.14, .31), (.0, .21)], ve, cotes=40), revolution([(0, .22), (.135, .31), (.168, .48), (0, .48)], uni("jus", (1, .25, .08), .1, emission=.5), cotes=40), tube([(.02, 0, .25), (.10, 0, .72), (.18, 0, .76)], .014, uni("paille", (.95, .95, .95), .4), cotes=8), sphere((-.17, 0, .55), .07, uni("citron", (1, .80, .05), .4), s=20)):
        o.parent = co
    pa = Parachute(1.25, (1, .78, .05), (.97, .96, .92), 10)
    ma = tube([(1.05, .25, -.1), (1.0, .25, 3.0)], .045, bs)
    nr = uni("solaire_l", (.01, .01, .012), .05, Coat_Weight=1)
    for s in (-1, 1):
        o = sphere((0, 0, 0), .05, nr, s=24)
        o.parent, o.location, o.scale = b.tete, (s * .056, .148, .172), (1.05, .35, .85)
    o = tube([(-.06, .155, .178), (.06, .155, .178)], .008, nr, cotes=8)
    o.parent = b.tete
    c = Camera(34)
    K = 2.1

    def image(t):
        Nu.pose(1.2 * t + 7)
        z = .06 * math.sin(t * 1.8)
        lit.location = (0, .1, -1.0 + z)
        a = BACK(LI(t, .0, .3)) if t < .3 else 1
        tr.location = (0, 0, -.55 + z)
        R0 = rot(0, 0, 180 - 32)
        tr.rotation_euler = (0, 0, math.radians(180 - 32))
        p = np.array(R0 @ Vector((0, -.08, 0))) + V(0, 0, .18 + z)
        mn_ = (.27, .22, .24 + .02 * math.sin(t * 2.5))
        b.pose(p, R0 @ rot(36, 0, 0), K, ((-.17, -.16, .40), mn_, (-.07, .30, -.12 + .0), (.09, .31, -.06 + .03 * math.sin(t * 6))), bouche=.28, yeux=.8, sourcil=0, tete=(12, 0, 6 * math.sin(t * 1.5)))
        m = np.array(R0 @ rot(36, 0, 0) @ Vector(mn_)) * K + p
        co.location, co.rotation_euler, co.scale = m + V(0, -.05, -.12), (0, .1, 0), (.95,) * 3
        pa.pose((1.0, .25, 2.55 + z), (1.0, .25, 3.0 + z), 1, rot(0, -10, 8 * t), t)
        for q_ in pa.f:
            q_.hide_render = True
        ma.location.z = z
        u = LI(t, 0, d)
        pose_cam(c, t, (0, (-1.2, -6.2, 1.5), (0, 0, .75)), (.5, (-.9, -7.4, 1.6), (.1, 0, .85)), (d, (.9, -7.0, 1.2), (.1, 0, .85)))
        return dict(toi=(0, 0, 1.5))
    return image


# ------------------------------------------------------------------ 8 : l'orage plus grand que la France
FRANCE = [(2.5, 51.1), (4.2, 49.95), (6.0, 49.5), (8.2, 48.95), (7.6, 47.6), (6.9, 47.3), (6.1, 46.4), (6.85, 46.2), (7.0, 45.5), (6.7, 44.9), (7.0, 44.2), (7.5, 43.8), (6.2, 43.0), (4.7, 43.4), (3.9, 43.5), (3.0, 42.9), (3.1, 42.4), (1.7, 42.5), (.7, 42.8), (-.6, 42.8), (-1.75, 43.35), (-1.25, 44.6), (-1.1, 45.6), (-1.2, 46.2), (-2.1, 46.9), (-2.7, 47.5), (-4.3, 47.85), (-4.7, 48.4), (-3.5, 48.8), (-1.6, 48.65), (-1.55, 49.2), (-1.9, 49.7), (-1.3, 49.65), (-1.1, 49.35), (.1, 49.35), (.2, 49.7), (1.5, 50.15), (1.6, 50.85)]
CORSE = [(9.4, 43.0), (9.55, 42.1), (9.2, 41.4), (8.7, 41.8), (8.6, 42.4), (9.2, 42.7)]


def france(ech=.24, ep=.16):
    e = lier(bpy.data.objects.new("france", None))
    m = Mat("drapeau")
    x = m.n("SeparateXYZ", pos(m, 1, True), sortie=0)
    c = m.melange(m.plage(x, -1.5 * ech, -1.4 * ech), (.01, .07, .48), (.96, .96, .96))
    c = m.melange(m.plage(x, 1.4 * ech, 1.5 * ech), c, (.80, .02, .03))
    m.fin(m.principe(c, .35, emission=c, force=.30, Coat_Weight=.5))
    for P in (FRANCE, CORSE):
        q = np.array([((lo - 2.2) * math.cos(math.radians(46.5)) * ech, (la - 46.7) * ech) for lo, la in P])[::-1]
        n = len(q)
        co = np.concatenate([np.c_[q, np.full(n, ep)], np.c_[q, np.zeros(n)]])
        for o in (maillage("pays", co[:n], [tuple(range(n))], m.m, lisse=False), maillage("cote", co, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], m.m, lisse=False)):
            o.parent = e
    return e


def eclair_(p0, p1, g=1, n=7, a=.5):
    """Éclair ramifié : points brisés de p0 à p1."""
    r = np.random.default_rng(g)
    P = [np.asarray(p0, float), np.asarray(p1, float)]
    for k in range(5):
        Q = [P[0]]
        for u, v in zip(P[:-1], P[1:]):
            Q += [(u + v) / 2 + r.normal(0, 1, 3) * np.linalg.norm(v - u) * .13 * a * 2, v]
        P = Q
    return np.array(P)


def orage(d, pose_=.62):
    """Vu de haut : un tourbillon géant, des éclairs, et la France posée à côté pour comparer."""
    rendu(.42)
    Atmo(((.20, .08, .05), (.50, .22, .10), (.80, .48, .28), (.35, .22, .28), (.05, .06, .18)), force=.55)
    soleil((.55, .50, -.55), 3.8, (1, .90, .76), .03)
    soleil((-.5, -.6, -.3), .7, (.55, .65, 1), .3)
    nr, na = 380, 720
    rr = np.linspace(.02, 1, nr) ** 1.25 * 30
    a = np.linspace(0, 2 * np.pi, na + 1)
    A, R_ = np.meshgrid(a, rr)
    sp = A + 2.6 * np.log(R_ + .6)                                            # spirale
    bras = .5 + .5 * np.cos(sp * 3)
    x1, y1 = np.cos(sp) * (2 + R_ * .5), np.sin(sp) * (2 + R_ * .5)           # coordonnées enroulées, sans couture
    X0, Y0 = R_ * np.cos(A), R_ * np.sin(A)
    b1 = fbm(x1 * 1.0 + 7, y1 * 1.0, 6, 3)
    b2 = 1 - np.abs(fbm(R_ * np.cos(A) * 1.5, R_ * np.sin(A) * 1.5, 5, 8)) * 1.6
    mur = np.exp(-((R_ - 1.5) / .8) ** 2)
    oeil = SS(R_, .35, 1.25)
    H = (.50 * bras * np.clip(1.25 - R_ / 16, .25, 1) + .45 * b1 + .16 * b2 * (.3 + bras) + .9 * mur) * oeil - .9 * (1 - oeil)
    b3 = np.clip(fbm(x1 * .55 + 3, y1 * .55, 5, 12) * 1.9 - .10, 0, 1) * np.clip(fbm(X0 * 1.1, Y0 * 1.1, 5, 21) * 1.2 + .75, 0, 1.4) * oeil
    H = H + .45 * b3
    m = Mat("tourbillon")
    h = m.attr("h")
    bu = m.bruit(pos(m, 1, True), 3.5, 8, .65)
    q = m.math("ADD", h, m.math("MULTIPLY", m.math("SUBTRACT", bu, .5), .35))
    c_ = m.rampe(q, (0, (.10, .025, .015)), (.25, (.36, .10, .04)), (.42, (.70, .28, .10)), (.60, (.90, .60, .34)), (.78, (.97, .88, .74)), (1, (1, .98, .95)))
    fl = m.attr("fl")
    m.fin(m.principe(c_, .95, normale=relief_(m, bu, .16, .2), Subsurface_Weight=.25, Subsurface_Radius=(.5, .3, .18), emission=m.melange(.5, c_, (.60, .75, 1)), force=m.math("ADD", .03, m.math("MULTIPLY", fl, 4.0)), spec=.1))
    X, Y = R_ * np.cos(A), R_ * np.sin(A)
    o = maillage("tourbillon", np.stack([X, Y, H], -1).reshape(-1, 3), grille(na + 1, nr), m.m, attrs=("h", "fl"))
    bouge(o, h=np.clip((H + .9) / 2.6 + .20 * b3 - .16, 0, 1).ravel())
    fr = france(.30)
    coup = [(.12, -1.9, -2.2), (.5, 2.4, 2.9), (1.05, -2.4, 2.1), (1.5, 1.7, -3.6), (1.95, -1.2, 3.6), (2.4, 2.9, -.4)]
    ec = [tube(eclair_((x, y, 3.0), (x + .5, y - .3, .3), 5 + i), .035, brille("eclair", (.75, .86, 1), 9), cotes=6) for i, (t0, x, y) in enumerate(coup)]
    P_ = Fumee(70, (.98, .86, .70), .5, .4, g=3)
    c = Camera(34)

    def image(t):
        w = -.28 * t
        o.rotation_euler.z = w
        f = np.zeros(X.size)
        for (t0, x, y), q_ in zip(coup, ec):
            e = t - t0
            k = (math.exp(-9 * e) * (.6 + .4 * math.cos(e * 70))) if e >= 0 else 0
            q_.hide_render = bool(k < .18)
            if k > .02:
                xr, yr = x * math.cos(-w) - y * math.sin(-w), x * math.sin(-w) + y * math.cos(-w)
                f += k * np.exp(-((X - xr) ** 2 + (Y - yr) ** 2) / 1.6).ravel()
        bouge(o, fl=f)
        e = t - pose_
        z = MIX(7.5, 1.35, LI(t, .15, pose_) ** 2) if e < 0 else 1.35 + .20 * math.exp(-6 * e) * abs(math.sin(e * 13))
        fr.location, fr.rotation_euler = (.15, -3.3, z), (math.radians(16), math.radians(5 * math.sin(t * 2)), math.radians(4 * math.sin(t * 1.4)))
        P_.eclate((.15, -3.3, 1.0), e, 2.6, .2, .7, .8, 1.0, 0, .3)
        u = LI(t, 0, d)
        pose_cam(c, t, (0, (1.5, -7.5, 9.5), (0, -1.2, 0)), (d, (-1.2, -9.5, 15.5), (0, -.6, 0)), tremble=.35)
        return dict(france=(.15, -3.3, 1.8), orage=(0, 3.5, .6))
    return image


# ------------------------------------------------------------------ 9, 10, 11 : chaud, sombre, noir
def bidon():
    """Fût en métal : co de base, pour l'écraser."""
    pr = [(.0, 0), (.40, 0), (.44, .03)] + [(.42 + .035 * (abs((z * 3) % 1 - .5) < .10), z) for z in np.linspace(.06, 1.14, 44)] + [(.44, 1.17), (.40, 1.20), (0, 1.20)]
    return revolution(pr, peinture("fut", (.02, .36, .62), .30, .25, 2.0), cotes=96)


def ecrase(d, serre=2.9):
    """150 degrés, et l'air serre de partout : le fût vide s'écrase d'un coup."""
    rendu(.50)
    Atmo(BRUN, force=1.5, amb=(1, .75, .55))
    soleil((.45, .55, -.60), 2.6, (1, .78, .52), .03)
    panneau((-4, -6, 3), (0, 0, 0), 3, 420, (1, .82, .62))
    Nu = Nuees(18, mat_nuage("nuee", (.62, .36, .22), (.26, .11, .07), brume=((.34, .15, .08), 24, .9), em=.10), 15, fond=(5, 26))
    b = toi()
    Pa = Parachute(2.3)
    fu = bidon()
    C0 = lit_co(fu).copy()
    C0[:, 2] -= .6
    an = np.arctan2(C0[:, 1], C0[:, 0])
    pli = .62 - .30 * np.abs(np.sin(an * 2 + 1.3 * np.sin(C0[:, 2] * 4))) ** .7 - .14 * np.sin(an * 5 + C0[:, 2] * 11)
    C1 = C0 * np.c_[pli, pli * .8, np.full(len(C0), .72)] + np.c_[.10 * np.sin(C0[:, 2] * 4), 0 * an, .05 * np.sin(an * 3)]
    Su = Points("sueur", 24, uni("sueur", (.75, .92, 1), .05, emission=.3, Coat_Weight=1))
    k = np.random.default_rng(4).random((24, 4))
    F = Stries(70, (1, .7, .45), 1.0)
    On = [rond(1, .018, brille("onde_p", (1, .80, .55), 1.5), n=80, cotes=6) for _ in range(2)]
    c = Camera(34)
    K = 2.4

    def image(t):
        Nu.pose(3.2 * t + 4)
        F.pose(t * 9, .8, .3)
        s = 4 * math.sin(t * 1.9)
        e = t - serre
        q = OUT(LI(t, serre, serre + .12)) if e > 0 else 0
        pr = .03 * SS(t, serre - .9, serre) * math.sin(t * 60)
        sur = SS(e, .02, .15)
        b.pose((-.62, 0, -.55), rot(0, s, 180 + 16), K, mele(((-.05, .20, .40 + .03 * math.sin(t * 9)), (.24, .10, .20), (-.09, .04, -.33), (.09, .0, -.33)), "joues", sur), bouche=.35 + .55 * sur, yeux=.85 + .5 * sur, regard=(.9 * SS(t, serre - .7, serre - .4), -.1), sourcil=.6 + .4 * sur, tete=(0, 0, 0))
        Pa.pose((-.5 - .03 * s, .1, 2.35), (-.62, .12, .2), 1 - .08 * SS(t, 0, d), rot(0, s * .6, 10 * t), t)
        a = (k[:, 0] + t / .9) % 1
        Su.pose(np.stack([-.62 + .42 * np.sin(k[:, 1] * 6.28) * (1 + .6 * a), -.45 + .2 * k[:, 2], .25 + .55 * k[:, 3] + .5 * a - 1.5 * a * a], 1), (.018 + .016 * k[:, 2]) * np.sin(np.pi * a) * SS(t, .3, 1))
        x = (pr + .02 * math.sin(t * 90) * math.exp(-6 * max(e, 0)) * (e > 0))
        bouge(fu, MIX(C0 * (1 - .05 * SS(t, serre - 1, serre)), C1, q))
        fu.location, fu.scale = (.92 + x, -.25, -.35 + .1 * math.sin(t * 1.7)), (1.05,) * 3
        fu.rotation_euler = (.15, .12 * math.sin(t * 1.3) + .25 * q, .5 * t + .8 * q)
        for i, o in enumerate(On):
            w = LI(t, serre - .28 + .1 * i, serre + .05 + .05 * i)
            o.location, o.rotation_euler = (.92, -.3, -.35), (math.pi / 2, 0, 0)
            o.scale = (max(.01, 1.9 * (1 - w) + .5),) * 2 + (1,) if 0 < w < 1 else (1e-3,) * 3
        pose_cam(c, t, (0, (.8, -8.8, .9), (0, 0, .75)), (serre - .9, (.5, -7.0, .3), (.1, 0, .15)), (d, (.2, -6.2, .1), (.12, 0, .0)), tremble=.3 + 2.2 * math.exp(-6 * max(0, e)) * (e > 0))
        return dict(fut=(.92, -.3, .45), toi=(-.6, 0, .8))
    return image


def sonde(d, meurt=1.35):
    """La sonde Galileo : elle transmet, grésille, s'éteint."""
    rendu(.50)
    Atmo(BRUN, NUIT, force=1.35, amb=(1, .75, .55)).regle(.25)
    soleil((.45, .55, -.60), 2.2, (1, .78, .55), .03)
    panneau((-4, -6, 3), (0, 0, 0), 3, 420, (1, .85, .68))
    Nu = Nuees(18, mat_nuage("nuee", (.52, .30, .20), (.20, .09, .07), brume=((.26, .11, .07), 22, .9), em=.10), 17, fond=(5, 26))
    e = lier(bpy.data.objects.new("galileo", None))
    al, or_ = metal("alu_s", (.72, .73, .76), .28, .3, .3), metal("dore_s", (.95, .62, .20), .28, 0, .2)
    L = [revolution([(0, -.34), (.50, -.30), (.62, -.05), (.62, .05), (.50, .28), (0, .34)], or_, cotes=72), rond(.63, .06, al, n=80), revolution([(.0, .34), (.30, .34), (.30, .48), (0, .48)], al, cotes=48)]
    nv = uni("noir_s", (.03, .03, .035), .4)
    for i in range(8):
        a = i / 8 * 6.283
        L.append(boite((.60 * math.cos(a), .60 * math.sin(a), -.16), (.14, .14, .16), nv if i % 2 else al, biseau=.02))
        L.append(sphere((.66 * math.cos(a), .66 * math.sin(a), .0), .035, al, s=14))
    vo = Mat("voyant")
    vv = vo.n("Value", sortie=None)
    vo.fin(vo.n("Emission", (.15, 1, .35), vv.outputs[0]))
    L.append(sphere((0, -.56, .18), .07, vo.m, s=24))
    L.append(tube([(0, 0, .48), (0, 0, .85)], .025, al))
    for o in L:
        o.parent = e
    Pa = Parachute(1.7, (.95, .93, .88), (.80, .78, .74), 10)
    An = [rond(1, .009, brille("signal", (.25, 1, .50), 1.6), n=80, cotes=6) for _ in range(3)]
    Ec = [tube(eclair_((.35, -.55, .1), (.75 * math.cos(i), -.7, .5 * math.sin(i * 2)), i + 3, a=.8), .010, brille("arc_e", (.6, .8, 1), 9), cotes=5) for i in range(6)]
    for o in Ec:
        o.parent = e
    Fu = Fumee(100, (.16, .14, .14), .7, .08, g=3)
    Et = Points("etinc", 50, brille("etinc", (1, .7, .25), 8))
    k = np.random.default_rng(5).normal(0, 1, (50, 3))
    l = lampe((0, -1.0, .3), 0, (.3, 1, .5), .2)
    c = Camera(34)

    def image(t):
        g = t - meurt
        m_ = SS(g, .25, .5)
        z = -.1 - 3.4 * max(0, g - .75) ** 2
        Nu.pose(3.0 * t + 4)
        R = rot(7 * math.sin(t * 1.7) + 30 * m_ * SS(g, .5, 1.6), 8 * math.sin(t * 1.3) + 20 * SS(g, .6, 1.8), 30 * t)
        e.matrix_world = Matrix.Translation((0, 0, z)) @ R.to_4x4() @ Matrix.Diagonal((1.35,) * 3 + (1,))
        bip = (math.sin(t * 14) > 0) * 1.0
        vv.outputs[0].default_value = .8 + 9 * bip * (1 - m_) * (1 if g < 0 else (math.sin(t * 77) > -.2))
        l.data.energy = 90 * bip * (1 - m_)
        Pa.pose((.1 * math.sin(t * 1.5), .1, z + 3.1), (0, 0, z + 1.15), 1 - .55 * SS(g, .6, 1.5), rot(0, 4 * math.sin(t * 1.5) + 12 * SS(g, .6, 1.5), 12 * t), t)
        for i, o in enumerate(An):
            u = (t / .9 + i / 3) % 1
            on = t - u * .9 < meurt
            o.location = (0, 0, z + 1.1 + .0)
            o.rotation_euler = (math.radians(70), 0, 0)
            o.scale = (max(1e-3, (.3 + 2.6 * u) * on),) * 2 + (max(1e-3, 1 - u),)
        for i, o in enumerate(Ec):
            o.hide_render = not (0 < g < .55 and int(t * 30) % 6 in (i, (i + 3) % 6))
        Fu.jet((.2, -.5, z + .25), (.15, 0, 1.5), t, 1.3, .06, .5, .85 * SS(g, .1, .3), .2, debut=meurt + .05)
        q = max(0, g)
        Et.pose(V(.35, -.75, z) + k * [.9, .6, .8] * q + V(0, 0, -2.2) * q * q, (.022 if 0 < g < .6 else 0))
        pose_cam(c, t, (0, (1.2, -7.2, 1.2), (0, 0, .95)), (meurt, (.5, -5.9, .6), (0, 0, .55)), (d, (.2, -6.8, 1.0), (0, 0, .45)), tremble=.3 + 1.2 * math.exp(-4 * q) * (g > 0))
        return dict(sonde=(0, 0, z + .8))
    return image


def noir(d):
    """Le noir complet : il ne reste que sa lampe."""
    rendu(.55)
    Atmo(NUIT, force=2.4, amb=(.35, .40, 1.0))
    b = toi()
    Pa = Parachute(2.3)
    m = Mat("faisceau")
    f = m.math("POWER", m.math("SUBTRACT", 1.0, m.n("LayerWeight", .5, sortie=1)), 1.6)
    m.fin(m.n("MixShader", m.math("MULTIPLY", m.math("MULTIPLY", f, .30), m.math("SUBTRACT", 1.0, m.math("POWER", m.attr("u"), .7)), borne=True), m.n("BsdfTransparent"), m.n("Emission", (1, .93, .75), 1.6)))
    fa = revolution([(.06, 0), (1.9, -6.0)], m.m, cotes=64)
    fa.data.attributes.new("u", "FLOAT", "POINT")
    bouge(fa, u=-lit_co(fa)[:, 2] / 6)
    sp = bpy.data.lights.new("spot", "SPOT")
    sp.energy, sp.spot_size, sp.color, sp.shadow_soft_size = 1400, math.radians(40), (1, .93, .78), .05
    so = lier(bpy.data.objects.new("spot", sp))
    to = lier(bpy.data.objects.new("torche", None))
    for o in (revolution([(0, .42), (.06, .42), (.06, .12), (.10, .0), (.085, .0), (0, .05)], uni("tor", (.9, .72, .03), .35, Coat_Weight=.5), cotes=40), sphere((0, 0, .03), .07, brille("amp", (1, .95, .8), 9), s=20)):
        o.parent = to
    lampe((-2.0, -3.0, 2.0), 95, (.45, .60, 1.0), .6)
    lampe((1.8, 1.8, 1.5), 120, (.55, .40, 1.0), .5)
    lampe((.0, -1.2, 1.1), 14, (1, .9, .75), .2)
    Po = Points("pouss", 500, uni("pouss", (1, .9, .75), .8, emission=.06))
    k = np.random.default_rng(4).random((500, 4))
    Nu = Nuees(10, mat_nuage("nuee", (.30, .24, .42), (.10, .07, .20), brume=((.02, .02, .07), 16, .95), em=.03), 19, fond=(5, 18))
    c = Camera(34)
    K = 2.4

    def image(t):
        Nu.pose(2.6 * t + 4)
        z = ((k[:, 1] + t * .22 * (.7 + .6 * k[:, 3])) % 1 - .5) * 12
        Po.pose(np.stack([(k[:, 0] - .5) * 9, (k[:, 2] - .5) * 6 + 1, z], 1), .006 + .012 * k[:, 3])
        a = 34 * math.sin(t * 1.9 + .6)
        R = rot(0, 2 * math.sin(t * 1.5), 180 - 10)
        p = V(0, 0, .55)
        mn_ = (.16 - .10 * math.sin(math.radians(a)), .24, .06)
        b.pose(p, R, K, ((-.20, .14, .12), mn_, (-.09, .06, -.32), (.09, .0, -.33)), bouche=.35, yeux=1.35, regard=(-.8 * math.sin(math.radians(a)) * 1.5, -.8), sourcil=.9, tete=(14, 0, 0))
        m0 = np.array(R @ Vector(mn_)) * K + p
        D = Vector((math.sin(math.radians(a)), -.25, -1)).normalized()
        Q = (-D).to_track_quat("Z", "Y").to_matrix().to_4x4()
        to.matrix_world = Matrix.Translation(Vector(m0) + D * .25) @ Q @ Matrix.Diagonal((1.1, 1.1, 1.1, 1))
        fa.matrix_world = Matrix.Translation(Vector(m0) + D * .28) @ Q
        so.matrix_world = Matrix.Translation(Vector(m0) + D * .3) @ Q
        Pa.pose((.05, .1, 3.45), (0, .12, 1.3), 1, rot(0, 2 * math.sin(t * 1.5), 8 * t), t)
        u = LI(t, 0, d)
        pose_cam(c, t, (0, (.3, -5.2, 1.5), (0, 0, 1.0)), (d, (-.3, -10.2, 1.3), (0, 0, .55)), tremble=.2)
        return dict(toi=(0, 0, 2))
    return image


# ------------------------------------------------------------------ 12 et suivantes : l'océan, les profondeurs
def ocean(d, liquide=2.6):
    """Le gaz s'épaissit, sans surface : il tombait, maintenant il nage."""
    rendu(.50)
    at = Atmo(NUIT, OCEAN, force=2.2, amb=(.45, .75, 1.0), bruit=.25)
    b = toi()
    lampe((-2.2, -3.2, 2.4), 420, (.85, .93, 1.0), .6)
    l2 = lampe((1.8, 1.6, 2.0), 260, (.25, .75, 1.0), .6)
    lampe((.5, -3, -1), 50, (1, .75, .6), .6)
    F = Stries(150, (.55, .85, 1), 1.6)
    n = 420
    m = Mat("perle")
    f = m.n("LayerWeight", .35, sortie=1)
    m.fin(m.n("MixShader", m.math("ADD", .10, m.math("MULTIPLY", f, .8), borne=True), m.n("BsdfTransparent"), m.n("Emission", (.50, .95, 1), 1.2)))
    Pe = Points("perles", n, m.m)
    k = np.random.default_rng(6).random((n, 4))
    Pa = Parachute(2.3)
    ra = Mat("rai")
    u_ = ra.attr("u")
    op = ra.n("Value", sortie=None)
    ra.fin(ra.n("MixShader", ra.math("MULTIPLY", ra.math("MULTIPLY", ra.math("MULTIPLY", ra.math("SUBTRACT", 1.0, u_), ra.math("SMOOTH_MIN", ra.attr("w"), 1.0, .3)), .30), op.outputs[0]), ra.n("BsdfTransparent"), ra.n("Emission", (.35, .95, 1), 1.2)))
    R_ = []
    for i in range(7):
        x = -4.2 + 1.4 * i
        U, W = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 9))
        o = maillage("rai", np.stack([x + (-.35 - .7 * W) + (.8 + 1.9 * W) * U, 0 * U + 3.5 + .35 * i, 7 - 14 * W], -1).reshape(-1, 3), grille(13, 9), ra.m, lisse=False, attrs=("u", "w"))
        bouge(o, u=W.ravel(), w=np.sin(np.pi * U).ravel() ** 1.5)
        R_.append(o)
    c = Camera(34)
    K = 2.5

    def image(t):
        q = SS(t, liquide - 1.5, liquide + .5)
        at.regle(q)
        op.outputs[0].default_value = q * .9
        for i, o in enumerate(R_):
            o.location.x = .5 * math.sin(t * .8 + i * 1.7)
        v = MIX(1, .12, q)
        ch = 14 * (min(t, 1.1) + max(0, t - 1.1) * .0) + 14 * (np.trapezoid([MIX(1, .12, SS(x, liquide - 1.5, liquide + .5)) for x in np.linspace(0, t, 40)], np.linspace(0, t, 40)) - min(t, 1.1))
        F.pose(ch, 1.6 * v + .05, .55 * (1 - q) + .0)
        z = ((k[:, 1] + ch / 16 * (.7 + .6 * k[:, 3])) % 1 - .5) * 13
        x = (k[:, 0] - .5) * 8 + .25 * q * np.sin(t * 2 + k[:, 3] * 20)
        y = (k[:, 2] - .35) * 6
        gr = np.where(np.hypot(x, y) < .9, 0, 1)
        Pe.pose(np.stack([x, y, z], 1), (.015 + .060 * k[:, 3] ** 2) * q * gr)
        s = t * 4.2
        nage = ((-.34 + .10 * math.sin(s), .18 + .14 * math.cos(s), .24), (.34 - .10 * math.sin(s), .18 + .14 * math.cos(s), .24), (-.10 - .05 * math.sin(s), -.05, -.31), (.10 + .05 * math.sin(s), -.05, -.31))
        sur = SS(t, 3.3, 3.5) * (1 - SS(t, 4.3, 4.5))
        b.pose((0, 0, .0 + .10 * q * math.sin(t * 2.1)), rot(MIX(-8, -18, q), 5 * math.sin(t * 2), 180 - 12 + 20 * q), K, mele(agite("chute", t, 4, .05), nage, q), bouche=.45 - .25 * q + .35 * sur, yeux=1.1 + .3 * sur, regard=(.8 * math.sin(t * 3) * sur, -.7 * (1 - q)), sourcil=.5 + .4 * sur, tete=(8, 0, 10 * math.sin(t * 3) * sur))
        h = SS(t, liquide - .4, liquide + 1.6)
        Pa.pose((.4 * h, .6 * h + .1, 2.95 + 3.6 * h), (.3 * h, .12 + .5 * h, .8 + 3.4 * h), 1 - .55 * h, rot(18 * h, 14 * h, 20 * t), t)
        pose_cam(c, t, (0, (.6, -7.8, 1.0), (0, 0, .8)), (liquide, (.2, -6.2, .5), (0, 0, .4)), (d, (-.8, -6.6, .6), (0, 0, .4)), tremble=.35 * (1 - q))
        return dict(toi=(0, 0, 1.6))
    return image


def coupe_j():
    """Jupiter ouverte d'un quart : gaz, hydrogène liquide, hydrogène métallique, cœur flou."""
    m = Mat("dedans")
    r = m.attr("r")
    p = pos(m, 1, True)
    b = m.bruit(p, 1.3, 8, .62, 1.0)
    x = m.math("ADD", r, m.math("MULTIPLY", m.math("SUBTRACT", b, .5), .05))
    c = m.rampe(x, (0, (1, .90, .62)), (.16, (1, .74, .34)), (.34, (1, .42, .08)), (.60, (.78, .17, .05)), (.78, (.42, .06, .10)), (.82, (.05, .26, .50)), (.92, (.08, .48, .70)), (.975, (.55, .62, .62)), (1, (.95, .72, .48)))
    m.fin(m.principe(c, .55, emission=c, force=m.rampe(r, (0, (1.5,) * 3), (.5, (.75,) * 3), (.8, (.32,) * 3), (1, (.15,) * 3)), normale=relief_(m, b, .25, .1)))
    return m.m


def coule(d):
    """Vue en coupe : le petit point s'enfonce. 1 000, 5 000, 10 000 kilomètres."""
    espace(.45)
    R0 = 5.0
    J = Jupiter(R0, -45, 225, nl=300)                                         # ouvert vers −y
    mi = coupe_j()
    th, k = np.meshgrid(np.linspace(-np.pi / 2, np.pi / 2, 160), np.linspace(0, 1, 120))
    for a in (-45, 225):
        ro = math.radians(a)
        co = np.stack([R0 * k * np.cos(th) * math.cos(ro), R0 * k * np.cos(th) * math.sin(ro), R0 * .94 * k * np.sin(th)], -1).reshape(-1, 3)
        o = maillage("face", co, grille(160, 120), mi, attrs=("r",))
        bouge(o, r=k.ravel())
        o.parent = J.e
    b = toi()
    la = 22
    u0 = V(math.cos(math.radians(la)) * math.cos(math.radians(-45)), math.cos(math.radians(la)) * math.sin(math.radians(-45)), .94 * math.sin(math.radians(la)))
    nor = V(-math.sin(math.radians(45)), -math.cos(math.radians(45)), 0)
    ligne = tube([u0 * R0 * 1.02 + nor * .05, u0 * R0 * .5 + nor * .05], .03, brille("trace", (1, .95, .55), 3.0, "op"), cotes=8)
    ligne.data.attributes.new("op", "FLOAT", "POINT")
    lc = np.linalg.norm(lit_co(ligne), axis=1) / (R0 * np.linalg.norm(u0))
    mh = Mat("halo_p")
    f = mh.math("POWER", mh.math("SUBTRACT", 1.0, mh.n("LayerWeight", .5, sortie=1)), 2.0)
    hal = sphere((0, 0, 0), .42, mh.fin(mh.n("MixShader", mh.math("MULTIPLY", f, .30), mh.n("BsdfTransparent"), mh.n("Emission", (1, .9, .5), 2.2))), s=32)
    ga = [tube([u0 * R0 * q + nor * .04 + V(0, 0, -.22), u0 * R0 * q + nor * .04 + V(0, 0, .22)], .02, brille("grad", (1, 1, 1), 2.0), cotes=6) for q in (1 - 1000 / 69911, 1 - 5000 / 69911, 1 - 10000 / 69911)]
    c = Camera(34)
    P = [(.0, 1.02), (.55, 1.02), (1.05, 1 - 1000 / 69911), (1.45, 1 - 1000 / 69911), (1.85, 1 - 5000 / 69911), (2.15, 1 - 5000 / 69911), (2.65, 1 - 10000 / 69911), (d, .84)]

    def image(t):
        J.pose()
        q = float(np.interp(t, [x for x, _ in P], [y for _, y in P]))
        p = u0 * R0 * q + nor * .28
        b.pose(p + V(0, 0, -.06), rot(0, 0, 180 - 25), .62, agite("chute", t, 4, .07), bouche=.6, yeux=1.3, sourcil=.8)
        hal.location = p - nor * .10
        bouge(ligne, op=(lc > q) * 1.0)
        for o, y in zip(ga, (1 - 1000 / 69911, 1 - 5000 / 69911, 1 - 10000 / 69911)):
            o.hide_render = bool(q > y + .003)
        pose_cam(c, t, (0, (1.0, -19.5, 3.5), (0, 0, .1)), (.55, (3.2, -12.5, 3.2), (1.7, -1.5, .9)), (d, (2.9, -9.2, 2.8), (2.5, -2.3, 1.45)))
        g = lambda y: tuple(u0 * R0 * y + nor * .3 + V(0, 0, .5))
        return dict(a=g(.986), b=g(.928), c=g(.857), p=tuple(p))
    return image


def profondeur(expo=.45, force=1.5):
    rendu(expo)
    Atmo(LUEUR, force=force, amb=(1, .62, .38), bruit=.6)
    soleil((0, .4, .9), 2.2, (1, .50, .16), .5)                               # lumière d'en bas
    soleil((.4, .6, -.5), 1.5, (1, .72, .62), .3)


class Volutes:
    """Nappes lumineuses lentes, tout autour."""

    def __init__(self, n=9, g=2, coul=((1, .52, .12), (1, .26, .08), (.85, .12, .22)), op=.34):
        r = np.random.default_rng(g)
        self.L = []
        for i in range(n):
            m = Mat(f"volute{i}")
            u, v = m.attr("u"), m.attr("v")
            b = m.bruit(m.n("CombineXYZ", m.math("MULTIPLY", u, 3.0), m.math("MULTIPLY", v, .8), float(i)), 2.0, 6, .6, 1.2)
            a = m.math("MULTIPLY", m.math("MULTIPLY", m.math("SINE", m.math("MULTIPLY", v, 3.1416)), m.math("SINE", m.math("MULTIPLY", u, 3.1416))), m.plage(b, .35, .7))
            m.fin(m.n("MixShader", m.math("MULTIPLY", a, op), m.n("BsdfTransparent"), m.n("Emission", coul[i % 3], 1.5)))
            o = maillage("volute", np.zeros((60 * 14, 3)), grille(60, 14), m.m, attrs=("u", "v"))
            U, W = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 1, 14))
            bouge(o, u=U.ravel(), v=W.ravel())
            o.visible_shadow = False
            self.L.append((o, U, W, r.uniform(-7, 7), 4 + 2.2 * i, r.uniform(0, 6.28), r.uniform(1.4, 3.2)))

    def pose(self, t, c=(0, 0, 0)):
        for o, U, W, z, y, f, h in self.L:
            X = (U - .5) * (16 + y)
            Z = z + .9 * np.sin(U * 6 + f + t * .7) + .4 * np.sin(U * 13 - t + f) + (W - .5) * h * (1 + .5 * np.sin(U * 5 + f))
            bouge(o, np.stack([X + c[0], y + .8 * np.sin(U * 7 + f) + c[1], Z + c[2]], -1).reshape(-1, 3))


def arret(d, stop=.95):
    """Il coulait… et il s'arrête net, sans rien toucher."""
    profondeur()
    Vo = Volutes()
    b = toi()
    F = Stries(110, (1, .8, .5), 1.6)
    lampe((-2, -3.5, 1.5), 260, (1, .88, .76), .6)
    On = [rond(1, .011, brille("onde_a", (1, .85, .5), 2.0, None), n=90, cotes=8) for _ in range(3)]
    c = Camera(34)
    K = 2.6

    def image(t):
        e = t - stop
        ch = 9 * min(t, stop)
        Vo.pose(t, (0, 0, (ch % 30) * .25 - 1.5))
        F.pose(ch * 1.5 + .05 * max(0, e), 1.5 * (1 - SS(t, stop, stop + .15)) + .02, .5 * (1 - SS(t, stop - .05, stop + .25)))
        z = -.35 * math.exp(-3 * e) * math.sin(e * 9) if e > 0 else 0
        sur = SS(e, .25, .45)
        b.pose((0, 0, z - .1), rot(-10 * (1 - sur), 5 * math.sin(t * 2), 180 - 8), K, mele(agite("chute", t, 4, .07), ((-.30, .16, .20), (.30, .16, .20), (-.10, .0, -.33), (.10, .0, -.33)), sur), bouche=.5 - .3 * sur, yeux=1.2 + .1 * sur, regard=(.9 * math.sin((e - .3) * 9) * sur, -.9 * SS(e, .1, .2)), sourcil=.7, tete=(14 * sur, 0, 0))
        for i, o in enumerate(On):
            q = LI(t, stop + .07 * i, stop + .6 + .07 * i)
            o.location = (0, 0, -1.25)
            o.scale = (max(1e-3, .5 + 2.2 * OUT(q)),) * 2 + (max(1e-3, 1 - q),) if 0 < q < 1 else (1e-3,) * 3
        pose_cam(c, t, (0, (.6, -6.0, 1.6), (0, 0, .5)), (stop, (.3, -5.8, .4), (0, 0, .35)), (d, (0, -5.2, .3), (0, 0, .35)), tremble=.5 * (1 - SS(t, stop, stop + .1)))
        return dict(toi=(0, 0, 1.6))
    return image


def balance(d, egal=1.75):
    """Balance : l'hydrogène écrasé devient aussi lourd que lui."""
    rendu(.35)
    studio(haut=(.16, .05, .16), bas=(.10, .025, .05), lueur=(.95, .30, .10), force=.6, amb=(1, .75, .6))
    panneau((-5, -6, 7), (0, 0, 2), 4, 900, (1, .94, .86), 1.3)
    panneau((6, -3, 5), (0, 0, 2), 3, 420, (1, .62, .42), 1.5)
    sol(uni("sol_s", (.20, .06, .08), .35, Coat_Weight=.4), 0, 60)
    la_ = metal("laiton", (.95, .62, .22), .20, 0, .15)
    revolution([(0, 0), (.9, 0), (.9, .10), (.55, .20), (.12, .32), (.09, .6), (.09, 3.0), (.15, 3.1), (0, 3.2)], la_, cotes=64)
    fl = fuseau([(-1.55, 0, 0), (0, 0, .10), (1.55, 0, 0)], [.06, .11, .06], [.06, .09, .06], la_, haut=(0, 1, 0))
    pl = []
    for s in (-1, 1):
        e = lier(bpy.data.objects.new("plateau", None))
        q = revolution([(0, 0), (.50, .02), (.78, .14), (.80, .14), (.52, -.02), (0, -.04)], la_, cotes=72)
        q.parent = e
        for i in range(3):
            a = i / 3 * 6.283 + .5
            f = tube([(.78 * math.cos(a), .78 * math.sin(a), .14), (0, 0, 2.35)], .014, la_, cotes=6)
            f.parent = e
        pl.append(e)
    b = toi()
    mh = Mat("hydro")
    v = mh.n("Value", sortie=None)
    f = mh.n("LayerWeight", .5, sortie=1)
    bu = mh.bruit(pos(mh, 1, True), 2.5, 6, .6, 1)
    co_ = mh.melange(v.outputs[0], (.45, .80, 1.0), (1, .45, .06))
    s1 = mh.principe(mh.melange(mh.plage(bu, .35, .7), co_, (1, .95, .85)), .18, mh.math("MULTIPLY", v.outputs[0], .55), emission=co_, force=mh.math("ADD", .55, mh.math("MULTIPLY", v.outputs[0], 1.1)), Coat_Weight=.6)
    al = mh.math("ADD", mh.math("MULTIPLY", v.outputs[0], .9), mh.math("MULTIPLY", mh.plage(bu, .3, .8), .45), borne=True)
    mh.fin(mh.n("MixShader", al, mh.n("BsdfTransparent"), s1))
    cu = boite((0, 0, 0), (1, 1, 1), mh.m, biseau=.10)
    pr = [boite((0, 0, 0), (.10, 1.25, 1.25), metal("presse", (.55, .57, .62), .22, .3, .2), biseau=.03) for _ in range(2)]
    l = lampe((1.5, -.9, 1.8), 0, (1, .5, .15), .3)
    l.visible_glossy = False
    c = Camera(36)
    K = 1.55

    def image(t):
        k = SS(t, .25, 1.15)                                                 # on l'écrase
        a = 15 * (1 - SS(t, 1.05, egal)) + (4 * math.exp(-3 * (t - egal)) * math.sin((t - egal) * 9) if t > egal else 0)
        fl.location, fl.rotation_euler = (0, 0, 3.12), (0, math.radians(-a), 0)
        z = [3.12 - 1.55 * math.sin(math.radians(a)) - 2.35, 3.12 + 1.55 * math.sin(math.radians(a)) - 2.35]
        x = 1.55 * math.cos(math.radians(a))
        pl[0].location, pl[1].location = (-x, 0, z[0]), (x, 0, z[1])
        sur = SS(t, egal, egal + .25)
        b.pose((-x, 0, z[0] + .03 + .392 * K), rot(0, 0, 180 + 24), K, mele("debout", ((-.14, .17, .38), (.26, .20, .24), (-.085, 0, -.33), (.085, 0, -.33)), sur), bouche=.15 + .4 * sur, yeux=1.05 + .25 * sur, regard=(.9, .2), sourcil=.4 + .4 * sur)
        s = MIX(1.30, .62, k)
        cu.scale, cu.location = (s, s, s), (x, 0, z[1] + .03 + s / 2)
        cu.rotation_euler = (0, 0, .16)
        v.outputs[0].default_value = k
        q = 1 - SS(t, 1.15, 1.4)
        for i, o in enumerate(pr):
            sg = (-1, 1)[i]
            w = s / 2 * 1.05 + .06 + 1.6 * (1 - q) + .5 * (1 - SS(t, 0, .25))
            o.location, o.rotation_euler = (x + sg * w * math.cos(cu.rotation_euler.z), sg * w * math.sin(cu.rotation_euler.z), z[1] + .03 + s / 2), (0, 0, cu.rotation_euler.z)
            o.hide_render = bool(q < .02)
        l.data.energy, l.location = 130 * k, (x, -.95, z[1] + .9)
        pose_cam(c, t, (0, (.9, -9.9, 2.6), (0, 0, 1.95)), (d, (-.5, -9.0, 2.3), (0, 0, 1.9)))
        return dict(hydro=(x, -.3, z[1] + 1.1), toi=(-x, 0, z[0] + 1.75))
    return image


def flotte(d):
    """La caméra recule : il est tout petit, au milieu de nulle part."""
    profondeur(.45, 1.6)
    Vo = Volutes(12, 5)
    b = toi()
    lampe((-1.5, -2.5, 1.8), 200, (1, .88, .76), .5)
    Po = Points("braises", 420, brille("braise_f", (1, .72, .35), 3.0))
    k = np.random.default_rng(6).random((420, 4))
    c = Camera(34)
    K = 2.3

    def image(t):
        Vo.pose(t * .7)
        Po.pose(np.stack([(k[:, 0] - .5) * 26 + .3 * np.sin(t + k[:, 3] * 9), (k[:, 1] - .5) * 30 + 4, (k[:, 2] - .5) * 30 + .25 * t], 1), .012 + .03 * k[:, 3] ** 2)
        b.pose((0, 0, .1 * math.sin(t * 1.6)), rot(62, 10 + 9 * t, 215 + 10 * t), K, agite(((-.34, -.04, .22), (.34, -.04, .22), (-.13, .05, -.30), (.13, .0, -.31)), t, .5, .02), bouche=.10, yeux=.9 if (t % 1.3) > .12 else .1, regard=(0, .2), sourcil=.35)
        u = SS(t, .1, d)
        r = MIX(4.6, 27, u ** 1.5)
        a = math.radians(-90 + 16 * u)
        c.pose((r * math.cos(a), r * math.sin(a), MIX(2.3, 7.5, u)), (0, 0, .05), tremble=.1, t=t)
        return dict(toi=(0, 0, .9))
    return image


# ------------------------------------------------------------------ 17 : Mars
def mars(d, tape=1.75):
    """Il tombe sur Mars, se relève, tape du pied : un sol !"""
    rendu(.40)
    ciel(sol=(.2, .9, .22), zenith=(.52, .20, .09), horizon=(1.0, .55, .28), bas=(.45, .17, .08), nuages=.30, ech=.8, force=1.0, teinte_nuage=(1, .82, .66), halo=.8)
    soleil((-.45, .55, -.55), 4.2, (1, .88, .74), .02)
    br = ((.92, .46, .24), 110, .90)
    m = Mat("mars")
    p = pos(m)
    b1, b2 = m.bruit(p, .7, 8, .6), m.bruit(p, 6, 8, .7)
    c_ = m.melange(m.plage(b1, .35, .7), (.44, .13, .045), (.72, .30, .12))
    c_ = m.melange(m.math("MULTIPLY", m.plage(b2, .55, .75), .5), c_, (.28, .09, .045))
    m.fin(m.principe(c_, .95, normale=relief_(m, b2, .45, .06)), brume=br)
    n = 260
    x, y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))
    X, Y = x * (6 + 120 * y ** 1.6), -7 + 190 * y ** 1.8
    H = .12 * fbm(X * .5, Y * .5, 5, 2) + .05 * fbm(X * 2.2, Y * 2.2, 4, 6) + 9 * SS(Y, 45, 150) * np.clip(fbm(X * .03, Y * .03, 6, 9, crete=True), 0, 1) ** 1.3
    H *= 1 - .9 * np.exp(-(X ** 2 + Y ** 2) / 5)
    maillage("sol_m", np.stack([X, Y, H], -1).reshape(-1, 3), grille(n, n), m.m)
    r = np.random.default_rng(5)
    mc = roche("roc_m", ((.42, .13, .05), (.60, .25, .11), (.24, .08, .04)), 1.5, objet=True)
    for i in range(46):
        yy = r.uniform(-1, 26)
        xx = r.uniform(-1, 1) * (2.5 + yy * .6)
        if math.hypot(xx, yy) < 1.7:
            continue
        o = lier(bpy.data.objects.new("roc", caillou(mc, i, r.uniform(.10, .42) * (1 + yy * .06), 18).data))
        o.location = (xx, yy, .10)
    for rr_, pp in ((.55, (-7.5, 80, 30)), (.32, (9.5, 80, 38))):
        sphere(pp, rr_, uni("lune_m", (.92, .80, .70), .9, emission=.5))
    b = toi()
    F = Fumee(130, (.86, .50, .30), .6, .25, g=3)
    F2 = Fumee(60, (.86, .50, .30), .6, .25, g=8)
    c = Camera(34)
    K = 2.4
    im = .32

    def image(t):
        e = t - im
        lv = SS(t, .75, 1.15)
        z = .392 * K
        if e < 0:
            zz, sq = z + 7.5 * (1 - (t / im) ** 1.3), 1
        else:
            zz, sq = z * 1, 1 - .30 * math.exp(-7 * e) * math.cos(e * 16)
        pied = 0
        for t0 in (tape, tape + .38, tape + .76):
            w = (t - t0) / .28
            if -1 < w < 0:
                pied = max(pied, math.sin((w + 1) * 3.1416))
        po = ((-.24, .10, .04), (.24, .10, .04), (-.085, 0, -.33), (.085, .10 * pied, -.33 + .16 * pied))
        jo = ((-.24, .03, .52), (.24, .03, .52), (-.10, .0, -.33), (.10, .0, -.33))
        fi = SS(t, tape + 1.0, tape + 1.25)
        ho = .30 * abs(math.sin((t - tape - 1.0) * 5.2)) * fi * (1 - SS(t, tape + 2.2, tape + 2.3))
        b.pose((0, 0, zz + ho), rot(0, 0, 180 - 14), K, "chute" if e < 0 else mele(mele("joues", po, lv), jo, fi), bouche=.6 if e < .1 else .15 + .35 * fi + .25 * lv, yeux=1.35 if e < .4 else 1.05, regard=(0, -1 * (1 - fi)), sourcil=.6 * (1 - lv) + .1, tete=(20 * lv * (1 - fi), 0, 0))
        b.racine.matrix_world = b.racine.matrix_world @ Matrix.Translation((0, 0, -.392 * (1 - sq))) @ Matrix.Diagonal((1 + .5 * (1 - sq), 1 + .5 * (1 - sq), sq, 1))
        F.eclate((0, 0, .15), e, 2.4, .15, .7, .8, 1.5, .15, .25)
        q = max((t - t0 for t0 in (tape, tape + .38, tape + .76) if t >= t0), default=-1)
        F2.eclate((-.2, -.15, .08), q, .8, .06, .28, .7, .6, .1, .4)
        pose_cam(c, t, (0, (1.2, -6.2, .55), (0, 0, 1.5)), (im, (1.1, -6.0, .55), (0, 0, 1.25)), (tape, (.5, -5.9, .75), (0, 0, 1.2)), (tape + 1.1, (-.3, -6.6, 1.1), (0, 0, 1.35)), (d, (-.5, -7.2, 1.3), (0, 0, 1.45)), tremble=.15 + 1.6 * math.exp(-6 * max(0, e)) * (e > 0) + .6 * math.exp(-12 * max(0, q)) * (q >= 0))
        return dict(sol=(0, -.6, .05), toi=(0, 0, 2.5))
    return image


ORDRE = dict(saut=1, fournaise=2, bouclier=3, ouvre=4, ammoniac=5, descend=6, vingt=7, orage=8, ecrase=9, sonde=10, noir=11, ocean=12, coule=13, arret=14, balance=15, flotte=16, mars=17)
SCENES = {k: globals()[k] for k in ORDRE}
