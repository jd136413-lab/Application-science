"""Rétréci comme une fourmi. Tout se passe sur une nappe de pique-nique géante ; 1 unité = ta hauteur (5 mm). Jouets ; la fourmi à lunettes jaunes suit toute l'histoire."""
from decor import *
import terre as T

_rendu = rendu


def rendu(expo=0.0, **k):
    _rendu(expo + .24, **k)


BLEU, JAUNE = (.012, .20, .95), (1.0, .62, .02)


# ------------------------------------------------------------------ outils du film
def toi(nom="toi", habit=BLEU):
    b = Bonhomme(nom, habit, "aventurier", cheveux=(.10, .04, .015), sombre=(.02, .03, .09))
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    return b


def lit_co(o):
    co = np.zeros(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def mat4(p=(0, 0, 0), R=None, k=1.0):
    k = k if isinstance(k, (tuple, list)) else (k, k, k)
    return Matrix.Translation(Vector([float(x) for x in p])) @ (R or rot()).to_4x4() @ Matrix.Diagonal((*k, 1))


def famille(nom, L):
    e = lier(bpy.data.objects.new(nom, None))
    for o in L:
        o.parent = e
    return e


def jardin(expo=.35, sol_=(.35, -.5, .6), haut=(.01, .24, 1.0), mid=(.50, .84, .07), bas=(.02, .20, .01), force=1.05, amb=(.55, .72, .95), ka=.48, soleil_=5.6, coul=(1, .92, .76), contre=(.55, .75, 1), dir_=(-.45, .55, -.62), ronds=1.0):
    """Jardin d'été très flou derrière la nappe (comme en photo macro) : herbe, lumière, taches rondes."""
    rendu(expo)
    m = Mat("jardin", monde=True)
    d = m.n("TexCoord", sortie=0)
    z = m.n("SeparateXYZ", d, sortie=2)
    a, b = m.bruit(d, 2.6, 2, .5), m.bruit(d, 6.5, 2, .5)
    zz = m.math("ADD", z, m.math("MULTIPLY", m.math("SUBTRACT", a, .5), .55))
    c = m.rampe(m.plage(zz, -.15, .60, lisse=False), (0, bas), (.22, tuple(x * 1.6 for x in bas)), (.46, mid), (.66, tuple(.45 * x + .55 * y for x, y in zip(mid, (.55, .88, 1)))), (1, haut))
    c = m.melange(m.math("MULTIPLY", m.plage(b, .50, .68), m.plage(z, .50, .05)), c, tuple(.8 * x for x in mid))
    for ech, g, k in ((7.0, .0, .75), (11.0, 3.7, .55)):
        v = m.n("TexVoronoi", Vector=m.n("Mapping", d, Location=(g, g, g)), Scale=ech, sortie=None)
        h = m.n("SeparateColor", v.outputs[1], sortie=None).outputs
        f = m.math("MULTIPLY", m.plage(v.outputs[0], .33, .28), m.math("MULTIPLY", m.plage(h[0], .55, .75), m.plage(m.math("ABSOLUTE", m.math("SUBTRACT", z, .16)), .34, .10)))
        c = m.melange(m.math("MULTIPLY", f, k * ronds), c, m.melange(h[1], (1.0, .95, .55), (1.0, .72, .62)), "ADD" if ronds > 1 else "MIX")
    lp = m.n("LightPath", sortie=None)
    cam = m.math("MAXIMUM", lp.outputs[0], m.math("MAXIMUM", lp.outputs[3], lp.outputs[6]), borne=True)
    m.t.links.new(m.n("MixShader", cam, m.n("Background", amb, ka), m.n("Background", c, force)), m.sortie.inputs[0])
    if soleil_:
        soleil(dir_, soleil_, coul, .03)
        soleil((-dir_[0] * .8, -.75, -.25), 1.5, contre, .3)
    return m


def plis(x, y, k=1.0, g=1):
    """Hauteur de la nappe : grands plis doux."""
    return k * (.55 * (fbm(x * .11 + 7, y * .11 - 3, 3, g) - .5) * np.clip((np.hypot(x, y) - 1.2) / 5, .15, 1) * 2)


def mat_vichy(c=(.80, .015, .03), cote=2.6, blanc=(.90, .88, .84), fil=.085, brume=None, ox=0.0, oy=0.0):
    """Nappe à carreaux : on voit les fils tissés."""
    m = Mat("vichy")
    p = m.n("SeparateXYZ", m.attr("uvn", True), sortie=None).outputs
    X, Y = m.math("ADD", p[0], ox + 200 * cote), m.math("ADD", p[1], oy + 200 * cote)
    def bande(x):
        f = m.math("FRACT", m.math("DIVIDE", x, cote))
        return m.math("GREATER_THAN", f, .5)
    def onde(x):
        return m.math("ABSOLUTE", m.math("SINE", m.math("MULTIPLY", x, math.pi / fil)))
    def pair(a, b):
        s = m.math("ADD", m.math("FLOOR", m.math("DIVIDE", a, fil)), m.math("FLOOR", m.math("DIVIDE", b, fil)))
        return m.math("GREATER_THAN", m.math("FRACT", m.math("MULTIPLY", s, .5)), .25)
    dessus = pair(X, Y)                                                     # quel fil passe au-dessus
    rx, ry = bande(X), bande(Y)
    r = m.math("ADD", m.math("MULTIPLY", dessus, rx), m.math("MULTIPLY", m.math("SUBTRACT", 1.0, dessus), ry))
    h = m.math("ADD", m.math("MULTIPLY", dessus, m.math("MULTIPLY", onde(X), m.math("ADD", .5, m.math("MULTIPLY", onde(Y), .5)))), m.math("MULTIPLY", m.math("SUBTRACT", 1.0, dessus), m.math("MULTIPLY", onde(Y), m.math("ADD", .5, m.math("MULTIPLY", onde(X), .5)))))
    b = m.bruit(m.attr("uvn", True), 1.3, 4, .6)
    k = m.math("ADD", .62, m.math("MULTIPLY", h, .48))
    col = m.melange(r, blanc, c)
    col = m.melange(m.math("MULTIPLY", m.plage(b, .35, .7), .22), col, tuple(x * .6 for x in c))
    col = m.melange(1.0, col, m.n("CombineColor", k, k, k), "MULTIPLY")
    return m.fin(m.principe(col, .9, normale=relief_(m, h, .55, fil * .5), spec=.15), brume)


class Nappe:
    """Nappe à carreaux qui peut se creuser sous un choc. h(x, y) = hauteur au repos."""

    def __init__(self, t=46.0, n=220, k=1.0, g=1, **m):
        q = np.linspace(-1, 1, n)
        q = np.sign(q) * (.22 * np.abs(q) + .78 * np.abs(q) ** 2.6) * t           # plus fin au centre
        self.X, self.Y = (v.ravel() for v in np.meshgrid(q, q))
        self.k, self.g = k, g
        self.Z = plis(self.X, self.Y, k, g)
        self.o = maillage("nappe", np.stack([self.X, self.Y, self.Z], 1), grille(n, n), mat_vichy(**m), vects=("uvn",))
        bouge(self.o, uvn=np.stack([self.X, self.Y, 0 * self.X], 1))

    def h(self, x, y):
        return float(plis(np.array([float(x)]), np.array([float(y)]), self.k, self.g)[0])

    def creuse(self, x, y, prof, r=1.0, onde=0.0, rayon=0.0):
        d = np.hypot(self.X - x, self.Y - y)
        z = self.Z - prof * np.exp(-(d / r) ** 2) + onde * np.exp(-((d - rayon) / .5) ** 2) * np.exp(-rayon * .35)
        bouge(self.o, np.stack([self.X, self.Y, z], 1))


# ------------------------------------------------------------------ la fourmi
PATTES = [(-.42, .36, -.30), (.42, .36, -.30), (-.47, .0, -.30), (.47, .0, -.30), (-.42, -.38, -.30), (.42, -.38, -.30)]
HANCHE = [(-.085, .10, -.04), (.085, .10, -.04), (-.10, .0, -.05), (.10, .0, -.05), (-.085, -.10, -.04), (.085, -.10, -.04)]


def mat_cire(nom="cire", c=(.060, .012, .030), reflet=(.60, .05, .24)):
    """Carapace cirée, presque noire, reflets prune."""
    m = Mat(nom)
    f = m.n("LayerWeight", .35, sortie=1)
    b = m.bruit(m.n("TexCoord", sortie=3), 3.0, 3, .5)
    col = m.melange(m.math("MULTIPLY", m.math("POWER", f, 1.6), .75), m.melange(b, c, tuple(x * 1.9 for x in c)), reflet)
    return m.fin(m.principe(col, .26, .1, Coat_Weight=1.0, Coat_Roughness=.05))


class Fourmi:
    """Fourmi jouet, même hauteur que toi : corps le long de +y, thorax à l'origine, sol à z = −,30. Lunettes de soleil jaunes."""
    F1, F2 = .27, .30

    def __init__(self, nom="fourmi", lun=True):
        N = lambda s: f"{nom}_{s}"
        c, c2 = mat_cire(N("cire")), mat_cire(N("cire2"), (.20, .035, .05), (.85, .25, .30))
        bl, no = uni(N("oeil"), (.97, .97, .95), .1, Coat_Weight=1), uni(N("noir"), (.01, .008, .01), .08)
        self.e, self.t, self.l = (lier(bpy.data.objects.new(N(k), None)) for k in ("corps", "tete", "lun"))
        self.t.parent, self.l.parent = self.e, self.t
        y = (0, 0, 1)
        C = [fuseau([(0, -.17, .0), (0, -.05, .02), (0, .08, .025), (0, .17, .04)], [.065, .105, .12, .07], [.065, .10, .115, .07], c, haut=y)]
        C += [sphere((0, -.225, .0), .062, c2, s=24)]
        g = fuseau([(0, -.27, .01), (0, -.37, .045), (0, -.52, .055), (0, -.68, .01), (0, -.80, -.05)], [.06, .185, .235, .17, .02], [.06, .175, .215, .155, .02], c, haut=y, n=60, cotes=40)
        C.append(g)
        for yy, r in ((-.445, .224), (-.575, .228), (-.685, .172)):                 # anneaux
            a = tube([(r * math.cos(q), yy - .03 * math.sin(q), .045 + (-.02 if yy < -.6 else 0) + r * .92 * math.sin(q)) for q in np.linspace(0, 6.2832, 49)], .011, c2, cotes=8)
            C.append(a)
        self.gaster = C[2:]
        for o in C:
            o.parent = self.e
        H = []
        t = sphere((0, .13, .05), .205, c, s=48)
        t.scale = (1.06, .92, .96)
        H += [t]
        self.yeux, self.pup, self.sou = [], [], []
        for s in (-1, 1):
            o = sphere((s * .088, .275, .095), .068, bl, s=32)
            self.yeux.append(o)
            p = sphere((s * .088, .318, .095), .034, no, s=20)
            self.pup.append(p)
            w = fuseau([(-.045, 0, 0), (0, .005, .012), (.045, 0, 0)], [.011, .014, .011], [.011, .014, .011], c2)
            self.sou.append(w)
            m_ = fuseau([(s * .075, .27, -.075), (s * .085, .345, -.10), (s * .035, .395, -.115), (s * .008, .40, -.12)], [.030, .028, .020, .006], [.024, .022, .016, .006], c2, haut=y, n=20, cotes=14)
            H += [o, p, w, m_]
        self.bou = sphere((0, .318, -.018), .040, uni(N("bouche"), (.45, .03, .06), .4), s=24)
        H.append(self.bou)
        self.ant = []
        for s in (-1, 1):
            a = lier(bpy.data.objects.new(N("antenne"), None))
            a.location = (s * .065, .22, .19)
            q = tube([(0, 0, 0), (s * .035, .01, .09), (s * .075, .03, .19), (s * .09, .05, .215), (s * .12, .12, .22), (s * .15, .21, .19)], [.013, .012, .013, .014, .012, .012], c, cotes=10)
            k = sphere((s * .153, .22, .187), .026, c2, s=16)
            for o in (q, k):
                o.parent = a
            self.ant.append(a)
            H.append(a)
        for o in H:
            o.parent = self.t
        ja, ve = uni(N("monture"), JAUNE, .22, Coat_Weight=.8), uni(N("verre"), (.015, .02, .05), .04, .5, Coat_Weight=1)
        G = []
        for s in (-1, 1):
            a = np.linspace(0, 2 * np.pi, 41)
            r = (np.abs(np.cos(a)) ** 3 + np.abs(np.sin(a)) ** 3) ** (-1 / 3)
            q = np.stack([s * .100 + .083 * r * np.cos(a), 0 * a + .03 * (1 - ((.100 + s * .083 * r * np.cos(a)) / .19) ** 2), .066 * r * np.sin(a) - .010 * (np.sin(a) < 0) * 0], 1)
            G.append(tube(q, .0155, ja, cotes=10))
            o = sphere((s * .100, .015, 0), .08, ve, s=28)
            o.scale = (1.02, .20, .82)
            G.append(o)
            G.append(tube([(s * .19, 0, .03), (s * .225, -.10, .03), (s * .215, -.22, .01)], .012, ja, cotes=8))
        G.append(tube([(-.03, .035, .02), (0, .04, .03), (.03, .035, .02)], .015, ja, cotes=8))
        self.G = G
        for o in G:
            o.parent = self.l
            o.hide_render = not lun
        self.P = []
        for _ in range(6):
            L = [fuseau([(0, 0, 0), (0, 0, self.F1 * .5), (0, 0, self.F1)], [.030, .038, .024], [.030, .038, .024], c, haut=(0, 1, 0), n=14, cotes=14),
                 fuseau([(0, 0, 0), (0, 0, self.F2 * .4), (0, 0, self.F2)], [.025, .026, .014], [.025, .026, .014], c, haut=(0, 1, 0), n=14, cotes=14),
                 fuseau([(0, -.02, 0), (0, .05, -.004)], [.022, .018], [.018, .012], c2, n=8, cotes=12)]
            for o in L:
                o.parent = self.e
            self.P.append(L)
        self.tout = C + H + G + sum(self.P, []) 

    def marche(self, t, v=2.2, a=.10, haut=.07):
        """Pas de fourmi : trois pattes à la fois."""
        P = []
        for i, p in enumerate(PATTES):
            w = t * v * 6.283 + (math.pi if i in (0, 3, 4) else 0)
            P.append(V(*p) + V(0, a * math.cos(w), haut * max(0, math.sin(w))))
        return P

    def pose(self, p, R=None, k=1.0, pattes=None, tete=(0, 0, 0), regard=(0, 0), yeux=1.0, bouche=.1, lun=0.0, ant=0.0, t=0.0, genou=.9, gaster=0.0):
        """lun : 0 sur les yeux, −1 baissées (on voit les yeux), 1 relevées sur le front. tete = (penche, côté, tourne)."""
        self.e.matrix_world = mat4(p, R, k)
        for h, q, L in zip(HANCHE, pattes or PATTES, self.P):
            s = 1 if h[0] > 0 else -1
            ge, f = _coude(V(*h), V(*q), self.F1, self.F2, (s * .45, .0, genou))
            for o, a, b in ((L[0], V(*h), ge), (L[1], ge, f)):
                d = Vector(b - a)
                o.matrix_local = Matrix.Translation(Vector(a)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            L[2].matrix_local = Matrix.Translation(Vector(f)) @ rot(0, 0, -s * 25 if q[1] > -.2 else -s * 130).to_4x4()
        self.t.matrix_local = Matrix.Translation((0, .17, .06)) @ rot(-tete[0], tete[1], tete[2]).to_4x4()
        for s, o, q, w in zip((-1, 1), self.yeux, self.pup, self.sou):
            o.scale = (1, .55, 1.08 * yeux)
            q.location = (s * .086 + .024 * regard[0], .309 - .006 * abs(regard[0]), .095 + .026 * regard[1])
            q.scale = (1, .5, min(1, yeux * 1.3))
            w.location, w.rotation_euler = (s * .09, .285, .185 + .03 * max(0, yeux - .8)), (0, s * .2, 0)
        self.bou.scale = (1.3 - .5 * bouche, .4, .22 + 1.1 * bouche)
        z, pe = (np.interp(lun, [-1, 0, 1], q) for q in ([.005, .095, .225], [12, 0, -38]))
        self.l.matrix_local = Matrix.Translation((0, float(np.interp(lun, [-1, 0, 1], [.338, .322, .205])), float(z))) @ rot(float(-pe), 0, 0).to_4x4()
        for i, a in enumerate(self.ant):
            s = 1 if i else -1
            a.rotation_euler = (-.25 + .30 * ant + .16 * math.sin(t * 7 + i * 1.3), 0, s * (-.1 + .12 * math.sin(t * 5.3 + i)))

    def cache(self, oui=True):
        for o in self.tout:
            if o.type == "MESH":
                o.hide_render = oui
        for a in self.ant:
            for o in a.children:
                o.hide_render = oui


from perso import _coude


# ------------------------------------------------------------------ la cape : un bout de la nappe
class Cape:
    """Accrochée au cou de toi. pose(M, t, flot, vent) : flot = direction où elle part (repère du corps), 0 = pendante."""

    def __init__(self, n=26, c=(.86, .012, .03)):
        self.n = n
        m = mat_vichy(c, .24, fil=.017)
        a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))
        self.a, self.b = a, b
        self.o = maillage("cape", np.zeros((n * n, 3)), grille(n, n), m, vects=("uvn",))
        bouge(self.o, uvn=np.stack([a * .42 + .075, b * .85, 0 * a], -1).reshape(-1, 3))
        s = self.o.modifiers.new("ep", "SOLIDIFY")
        s.thickness = .014
        r = uni("noeud", c, .8)
        self.noeud = famille("noeud", [sphere((0, .118, .292), .030, r, s=16), fuseau([(0, .12, .292), (-.07, .135, .30), (-.10, .13, .27)], [.01, .032, .03], .012, r, n=10, cotes=10), fuseau([(0, .12, .292), (.07, .135, .30), (.10, .13, .27)], [.01, .032, .03], .012, r, n=10, cotes=10), tube([(.118 * math.sin(q), -.02 + .115 * math.cos(q) * 1.05, .302 - .012 * math.cos(q)) for q in np.linspace(0, 6.2832, 33)], .020, r, cotes=8)])

    def pose(self, M, t, flot=(0, -.25, -1), vent=.3, long=.78, serre=0.0):
        """serre 0..1 : enroulée autour du corps comme une couverture."""
        a, b = self.a, self.b
        f = np.array(flot, float)
        f /= np.linalg.norm(f)
        la = np.cross(f, [0, 1.0, 0]) + V(.25, 0, 0)                                 # sens de la largeur : la cape reste face à nous même quand elle part de côté
        la /= np.linalg.norm(la)
        kl = np.clip(b * 2.5, 0, 1)[..., None]
        la = V(1, 0, 0) * (1 - kl) + la * kl
        u = np.stack([0 * a, -.105 + .05 * a ** 2 * (1 - b) - .05 * b, .295 - .015 * a ** 2], -1) + la * (a * (.115 + .24 * b))[..., None]
        bas = V(0, -.35, -1) / np.linalg.norm([0, -.35, -1])
        w = np.clip(b * 2.2, 0, 1)[..., None]
        d = bas * (1 - w) + f * w
        L = np.cumsum(d, 0) / self.n * long
        o = vent * b * (.085 * np.sin(8 * b - t * 13 + 2.0 * a) + .045 * np.sin(5 * a + t * 9 + 5 * b))
        nrm = np.cross(np.cross(f, [0, 1.0, 0]) + V(.25, 0, 0), f)
        nrm /= np.linalg.norm(nrm)
        P = u + L + o[..., None] * nrm + np.stack([.03 * vent * np.sin(t * 11 + 6 * b) * b, 0 * b, 0 * b], -1)
        if serre:
            an = a * 2.95
            r = .172 + .055 * b + .012 * np.sin(an * 7 + b * 3) + .01 * np.sin(t * 60 + 9 * b) * b
            Q = np.stack([r * np.sin(an), -r * np.cos(an) * .95, .30 - .52 * b + .02 * np.cos(an)], -1)
            P = P * (1 - serre) + Q * serre
        bouge(self.o, P.reshape(-1, 3))
        self.o.matrix_world = M
        self.noeud.matrix_world = M


# ------------------------------------------------------------------ objets du pique-nique
def capsule(c=(.02, .62, .58)):
    """Capsule de bouteille retournée : un fauteuil pour fourmi. Rayon 1, hauteur ,42."""
    n = 168
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    w = np.cos(a * 21)
    prof = [(0, .03, 0), (.55, .03, 0), (.80, .04, 0), (.90, .09, .1), (.955, .22, .5), (1.01, .40, 1), (1.035, .425, 1), (1.005, .44, 1), (.965, .40, 1), (.90, .22, .5), (.85, .11, .1), (.75, .075, 0), (.4, .07, 0), (0, .07, 0)]
    co = np.concatenate([np.stack([(r + .035 * k * w) * np.cos(a), (r + .035 * k * w) * np.sin(a), z + 0 * a], 1) for r, z, k in prof])
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
    o = maillage("capsule", co, f, peinture("capsule", c, .25, 0, 1.5))
    o.data.materials.append(uni("joint_c", (.86, .84, .78), .6))
    o.data.polygons.foreach_set("material_index", (np.arange(len(f)) // n >= 10).astype(np.int32))
    return o


def mat_riz():
    m = Mat("riz")
    p = m.n("TexCoord", sortie=3)
    b = m.bruit(m.n("Mapping", p, Scale=(5, 1.2, 5)), 2, 4, .6)
    f = m.n("LayerWeight", .4, sortie=1)
    c = m.melange(m.plage(b, .3, .7), (.93, .88, .76), (.80, .72, .56))
    return m.fin(m.principe(c, .38, normale=relief_(m, b, .18, .03), emission=m.melange(f, (1, .93, .78), (1, .98, .9)), force=.10, Coat_Weight=.3, Coat_Roughness=.2))


def grain(mat, L=1.35, r=.20):
    """Grain de riz le long de x, avec la petite encoche du germe."""
    o = fuseau([(-L / 2, 0, -.02), (-L * .2, 0, .02), (L * .2, 0, .02), (L / 2, 0, -.03)], [r * .42, r * .95, r, r * .45], [r * .40, r * .9, r * .95, r * .42], mat, "riz", 28, 44)
    co = lit_co(o)
    d = np.linalg.norm((co - V(L * .52, 0, r * .55)) * V(1, .8, 1), axis=1)
    bouge(o, co - V(.55, 0, .8) * (.11 * np.exp(-(d / .14) ** 2))[:, None])
    return o


def mat_fraise(g=(.90, .012, .02)):
    m = Mat("fraise")
    p = m.n("TexCoord", sortie=3)
    b = m.bruit(p, 1.2, 4, .55)
    z = m.n("SeparateXYZ", p, sortie=2)
    c = m.melange(m.plage(b, .35, .7), g, (.62, .006, .012))
    c = m.melange(m.plage(z, .62, 1.05), c, (.95, .62, .35))
    c = m.melange(m.attr("croc"), c, m.melange(m.bruit(p, 7, 4, .6), (1.0, .30, .24), (1.0, .62, .50)))
    return m.fin(m.principe(c, .24, normale=relief_(m, m.bruit(p, 9, 3), .10, .02), Coat_Weight=.8, Coat_Roughness=.08, Subsurface_Weight=.12, Subsurface_Radius=(.2, .05, .03)))


class Fraise:
    """Fraise géante, rayon 1 (à agrandir), pointe en bas, graines enfoncées, qu'on peut croquer."""

    def __init__(self, n=130, graines=True):
        th, ph = np.linspace(.0005, np.pi - .0005, n), np.linspace(0, 2 * np.pi, int(n * 1.6))
        P, H = np.meshgrid(ph, th)
        z = np.cos(H)
        r = np.sin(H) ** .82 * (1.0 + .20 * z - .10 * z ** 2) * .98
        Z = z * 1.12 - .10 * np.exp(-(r / .25) ** 2) * (z > 0)
        bo = 1 + .025 * np.sin(3 * P + 1) + .02 * np.sin(5 * P + 2 * Z)
        self.co = np.stack([r * bo * np.cos(P), r * bo * np.sin(P), Z], -1).reshape(-1, 3)
        S = []
        rows = 15
        for i in range(1, rows):
            h = np.pi * (.10 + .84 * i / rows)
            m = max(3, int(17 * math.sin(h) ** .9))
            for j in range(m):
                S.append((h, 2 * np.pi * (j + .5 * (i % 2)) / m))
        S = np.array(S)
        z = np.cos(S[:, 0])
        r = np.sin(S[:, 0]) ** .82 * (1.0 + .20 * z - .10 * z ** 2) * .98
        bo = 1 + .025 * np.sin(3 * S[:, 1] + 1) + .02 * np.sin(5 * S[:, 1] + 2 * z * 1.12)
        self.S = np.stack([r * bo * np.cos(S[:, 1]), r * bo * np.sin(S[:, 1]), z * 1.12], 1)
        from scipy.spatial import cKDTree
        d, _ = cKDTree(self.S).query(self.co)
        nr = self.co / (np.linalg.norm(self.co, axis=1)[:, None] + 1e-9)
        self.co = self.co - nr * (.050 * np.exp(-(d / .060) ** 2))[:, None] + nr * (.012 * np.exp(-((d - .11) / .04) ** 2))[:, None]
        self.o = maillage("fraise", self.co, grille(len(ph), n)[:, ::-1], mat_fraise(), attrs=("croc",))
        self.e = famille("fraise_e", [self.o])
        if graines:
            g = fuseau([(0, 0, -.045), (0, 0, 0), (0, 0, .045)], [.008, .022, .012], [.006, .016, .009], uni("graine", (.95, .66, .16), .35, Coat_Weight=.5), n=8, cotes=8, haut=(0, 1, 0))
            B = lit_co(g)
            self.gr = g
            f = np.array([p.vertices[:] for p in g.data.polygons])
            n_ = self.S / np.linalg.norm(self.S, axis=1)[:, None]
            up = np.tile([0, 0, 1.0], (len(n_), 1))
            u = np.cross(up, n_)
            u /= np.linalg.norm(u, axis=1)[:, None]
            w = np.cross(n_, u)
            self.gco = (self.S - n_ * .030)[:, None] + B[None, :, :1] * u[:, None] + B[None, :, 1:2] * n_[:, None] + B[None, :, 2:] * w[:, None]
            self.go = maillage("graines", self.gco.reshape(-1, 3), (f[None] + len(B) * np.arange(len(n_))[:, None, None]).reshape(-1, 4), g.data.materials[0])
            bpy.data.objects.remove(g)
            self.go.parent = self.e
        v = Mat("sepale")
        b = v.bruit(v.n("TexCoord", sortie=3), 6, 4)
        v = v.fin(v.principe(v.melange(b, (.06, .36, .03), (.22, .62, .06)), .5, normale=relief_(v, b, .3, .03)))
        for i in range(8):
            a = i / 8 * 6.283 + .2
            q = [(0, 0, 1.03), (.25, 0, 1.13), (.55, 0, 1.12), (.82, 0, .98 + .10 * (i % 3))]
            q = [(x * math.cos(a), x * math.sin(a), z) for x, _, z in q]
            o = fuseau(q, [.05, .17, .14, .01], [.02, .03, .025, .008], v, haut=(0, 0, 1), n=18, cotes=12)
            o.parent = self.e
        o = fuseau([(0, 0, 1.0), (.03, .02, 1.25), (.12, .05, 1.48)], [.06, .05, .055], [.06, .05, .055], v, n=14, cotes=12, haut=(0, 1, 0))
        o.parent = self.e

    def croque(self, B):
        """B = [(centre, rayon)…] : morceaux mangés (repère de la fraise, rayon 1)."""
        co, k = self.co.copy(), np.zeros(len(self.co), np.float32)
        gz = np.ones(len(self.S))
        for c, r in B:
            if r < .005:
                continue
            v = co - np.array(c, float)
            d = np.linalg.norm(v, axis=1)
            m = d < r
            # la surface est repoussée au fond de la boule croquée, vers l'intérieur
            n_ = -np.array(c, float) / (np.linalg.norm(c) + 1e-9)
            w = v[m] - (v[m] @ n_)[:, None] * n_
            pr = np.sqrt(np.maximum(r * r - (w ** 2).sum(1), 0))
            co[m] = np.array(c, float) + w + n_ * pr[:, None] * .98
            k[m] = np.maximum(k[m], np.clip((r - d[m]) / (.06 * r) + .5, 0, 1))
            gz *= np.linalg.norm(self.S - np.array(c, float), axis=1) > r * 1.04
        bouge(self.o, co, croc=k)
        if hasattr(self, "go"):
            bouge(self.go, (self.S[:, None] + (self.gco - self.S[:, None]) * gz[:, None, None] * 1.0).reshape(-1, 3))


def coccinelle():
    """Coccinelle jouet qui vole, rayon ≈ ,5, tête vers +y. Renvoie (groupe, ailes)."""
    ro, no, bl = uni("elytre", (.95, .03, .015), .18, Coat_Weight=1), uni("coc_n", (.012, .01, .012), .2, Coat_Weight=.6), uni("coc_b", (.96, .96, .94), .15)
    L = [fuseau([(0, -.40, 0), (0, -.1, 0), (0, .30, 0)], [.16, .30, .16], [.10, .17, .12], no, haut=(0, 0, 1)), sphere((0, .40, .04), .20, no, s=32)]
    for s in (-1, 1):
        L += [sphere((s * .09, .55, .12), .085, bl, s=24), sphere((s * .085, .615, .13), .042, no, s=18), tube([(s * .07, .50, .20), (s * .13, .58, .34), (s * .18, .68, .38)], .014, no, cotes=8), sphere((s * .18, .68, .38), .03, no, s=12)]
        for y in (-.2, .0, .2):
            L.append(tube([(s * .2, y, -.05), (s * .38, y + .02, -.14), (s * .42, y - .03, -.28)], .020, no, cotes=8))
    e = famille("coccinelle", L)
    A = []
    for s in (-1, 1):
        o = sphere((0, 0, 0), .46, ro, s=48)
        co = lit_co(o)
        co[:, 2] = np.maximum(co[:, 2], 0) * .92
        co[:, 0] = np.where(co[:, 0] * s < 0, 0, co[:, 0]) + s * .004
        bouge(o, co)
        P = [o]
        for x, y, r in ((.20, .20, .085), (.30, -.10, .09), (.13, -.16, .075), (.16, -.34, .06)):
            z = .92 * math.sqrt(max(0, .46 ** 2 - x * x - y * y))
            q = sphere((s * x, y, z), r, no, s=20)
            q.scale = (1, 1, .35)
            q.rotation_mode = "QUATERNION"
            q.rotation_quaternion = Vector((s * x, y, z * 1.2)).to_track_quat("Z", "Y")
            P.append(q)
        a = famille("elytre", P)
        a.parent = e
        A.append(a)
    g = Mat("aile")
    f = g.bruit(g.n("TexCoord", sortie=3), 8, 2)
    g = g.fin(g.n("MixShader", g.plage(f, .3, .7, .25, .55), g.n("BsdfTransparent"), g.principe((.85, .93, 1), .1, emission=(.8, .9, 1), force=.35)))
    for s in (-1, 1):
        o = fuseau([(0, 0, 0), (s * .35, -.08, .02), (s * .95, -.30, .04)], [.05, .17, .08], [.006, .008, .004], g, haut=(0, 0, 1), n=20, cotes=14)
        o.parent = e
        A.append(o)
    return e, A


def vole(A, t):
    for i, s in enumerate((-1, 1)):
        A[i].location = (s * .05, .18, .10)
        A[i].rotation_euler = (0, -s * 1.05, s * .55)
        A[i + 2].location = (s * .10, .08, .12)
        A[i + 2].rotation_euler = (0, -s * (.25 + .75 * math.sin(t * 92 + 1)), 0)


def traits(n=70, g=1, coul=(1, 1, 1), em=1.4, nom="traits"):
    return Traits(n, g, coul, em, nom)


class Traits:
    """Traits de vitesse verticaux (rubans fins face à −y ou à la caméra du haut)."""

    def __init__(self, n, g, coul, em, nom):
        self.k, self.n = np.random.default_rng(g).random((n, 5)), n
        self.o = maillage(nom, np.zeros((n * 4, 3)), np.arange(n * 4).reshape(n, 4), brille(nom, coul, em, "op"), lisse=False, attrs=("op",))
        self.o.visible_shadow = False

    def pose(self, t, v=18.0, c=(0, 0, 0), b=(6, 6, 12), l=1.6, w=.012, op=.6, vide=1.0, vers=(0, -1, 0)):
        k = self.k
        x, y = (k[:, 0] - .5) * b[0], (k[:, 1] - .5) * b[1]
        z = ((k[:, 2] + t * v / b[2] * (.7 + .6 * k[:, 3])) % 1 - .5) * b[2]
        o = op * (.3 + .7 * k[:, 4]) * np.clip((np.hypot(x, y) - vide) / .6, 0, 1) * np.clip(4 * (1 - 2 * np.abs(z) / b[2]), 0, 1)
        h = np.cross(np.stack([x, y, 0 * x], 1) * (0 if vers else 1) + np.array(vers or (0, 0, 0), float), [0, 0, 1.0])
        h = h / (np.linalg.norm(h, axis=1)[:, None] + 1e-9) * w
        p = np.stack([x, y, z], 1) + np.asarray(c, float)
        q = p + np.stack([0 * x, 0 * x, l * (.5 + k[:, 3])], 1)
        bouge(self.o, np.stack([p - h, p + h, q + h, q - h], 1).reshape(-1, 3), op=np.repeat(o, 4))


# ------------------------------------------------------------------ 1 : tu tombes d'un immeuble
def facade(h=120.0, l=34.0, n=10, m=3, mur=(.93, .42, .22)):
    """Façade vue de tout près : fenêtres, volets, jardinières, balcons. Plan x = 0 tourné vers +x, du sol (z = 0) au toit."""
    br = Mat("crepi")
    p = pos(br)
    b = br.bruit(p, .35, 5, .6)
    br = br.fin(br.principe(br.melange(b, tuple(x * .78 for x in mur), mur), .9, normale=relief_(br, br.bruit(p, 3, 4), .25, .1)))
    vo, vi, bl, te, ve = peinture("volet_f", (.02, .42, .46), .45, 0, .4), uni("vitre_f", (.03, .12, .22), .05, .2, Coat_Weight=1), uni("cadre_f", (.95, .93, .88), .5), uni("terre_c", (.70, .24, .08), .8), uni("vert_f", (.05, .34, .04), .7)
    boite((-3, 0, h / 2), (6, l * 3, h), br)
    L = [boite((.0, 0, 0), (.3, 4.4, 6.6), bl), boite((.10, 0, 0), (.3, 3.7, 5.9), vi), boite((.2, 0, 0), (.25, .22, 5.9), bl), boite((.2, 0, .8), (.25, 3.7, .2), bl), boite((.5, 0, -3.5), (1.5, 5.4, .45), bl)]
    for s in (-1, 1):
        L.append(boite((.25, s * 3.35, 0), (.35, 2.1, 6.4), vo))
        for i in range(9):
            o = boite((.44, s * 3.35, -2.7 + i * .67), (.14, 1.7, .30), vo)
            L.append(o)
    L.append(boite((.85, 0, -2.75), (1.1, 4.2, 1.1), te, biseau=.1))
    r = np.random.default_rng(4)
    for i in range(16):
        L.append(sphere((.85 + r.normal(0, .3), r.uniform(-2, 2), -1.9 + r.uniform(-.2, .7)), r.uniform(.30, .52), ve, s=10))
        if i % 2:
            L.append(sphere((1.1 + r.normal(0, .35), r.uniform(-2, 2), -1.4 + r.uniform(-.2, .7)), r.uniform(.22, .34), uni("fleur_f", ((.98, .10, .32), (1, .75, .05))[i % 4 // 2], .6), s=10))
    from arret import fusion, Copies
    f = fusion(L, "fenetre", lisse=False)
    P = np.array([(0, (j - (m - 1) / 2) * 12.5, 7 + i * 12) for i in range(n) for j in range(m)], float)
    c = Copies(f, len(P), "fenetres")
    c.pose(P)
    for i in range(1, n):
        boite((.15, 0, 12 * i), (.7, l * 3, .6), bl)


def chute(d):
    """Vue plongeante : toi, énorme, qui tombes le long de l'immeuble, à côté d'une coccinelle de ta taille ; la nappe tout en bas."""
    rendu(.42)
    ciel(sol=(.5, -.4, .7), zenith=(.05, .30, .9), horizon=(.55, .8, 1), nuages=0, ambiance=.95)
    soleil((-.50, .28, -.62), 4.4, (1, .93, .80), .02)
    soleil((.3, -.9, .25), 1.0, (.55, .75, 1), .4)
    facade()
    g = Mat("pelouse")
    p = pos(g)
    b = g.bruit(p, .10, 6, .62)
    sol(g.fin(g.principe(g.melange(b, (.05, .30, .03), (.30, .66, .09)), .9, normale=relief_(g, g.bruit(p, 2.5, 5), .6, .3))), 0, 200)
    N = maillage("nappe_b", [(-9, -9, .3), (9, -9, .3), (9, 9, .3), (-9, 9, .3)], [(0, 1, 2, 3)], mat_vichy(cote=3.6, fil=.25), lisse=False, vects=("uvn",))
    bouge(N, uvn=[(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)])
    N.location, N.rotation_euler = (15, 2, 0), (0, 0, .35)
    pan = [boite((21, 9, 2), (6, 4, 4), bois("osier", (.75, .45, .16), (.45, .22, .06), 3), biseau=.4), revolution([(0, .5), (2.0, .5), (2.1, .52), (2.3, .7), (3.1, 1.0), (3.2, 1.0), (3.15, .9), (2.2, .4), (0, .4)], uni("assiette_b", (.10, .55, .80), .3), cotes=48), sphere((12, 6, 1.4), 1.4, uni("pasteque", (.03, .30, .05), .3), s=24)]
    pan[1].location = (15, 0, .1)
    ar = T.arbre()
    from arret import Copies
    A = Copies(ar, 9, "arbres_b", True)
    r = np.random.default_rng(3)
    A.pose(np.array([(30, -18, 0), (34, 8, 0), (8, 30, 0), (24, 26, 0), (10, -26, 0), (40, -4, 0), (26, -34, 0), (40, 22, 0), (16, 42, 0)], float), ech=17.0)
    b = toi()
    co, ai = coccinelle()
    F = Traits(90, 3, (1, 1, 1), 1.5, "vent")
    c = Camera(26, pres=.02)

    def image(t):
        u = t / d
        z = 96 - 34 * t - 7 * t * t
        q = V(6.0, 0, z)
        dz = .10 * math.sin(t * 9)
        R = rot(0, 0, 200) @ rot(62, 0, 0) @ rot(0, 14 * math.sin(t * 6.5), 0)
        b.pose(q + V(0, 0, dz), R, 1.0, agite("etoile", t + .1, 3.0, .10), tete=(18, 8 * math.sin(t * 8), 0), bouche=.95, yeux=1.45, sourcil=1, regard=(.9 if t > .55 else .15, .2))
        co.matrix_world = mat4(q + V(.86 + .05 * math.sin(t * 7), .40 - .15 * u, .05 + .08 * math.cos(t * 8)), rot(0, 0, 148) @ rot(48, 12 * math.sin(t * 6), 0), .78)
        vole(ai, t)
        F.pose(t, 34, c=q + V(0, 0, -2), b=(7, 7, 11), l=1.5, w=.011, op=.55, vide=.9, vers=(0, -1, .0))
        c.pose(q + V(.95 - .30 * u, -.85 - .1 * u, 2.25 - .15 * u), q + V(.42, .12, -.10), focale=25, roulis=.10 - .16 * u, tremble=.5, t=t)
        return dict(toi=q, coc=q + V(1, .6, .1))
    return image


# ------------------------------------------------------------------ 2 : et tu te relèves
def fond_pique(pos_=((-9, 14), (8, 17), (1, 24)), k=1.0):
    """Gros objets flous au loin : fraise, verre de limonade, tranche de pastèque."""
    f = Fraise(60, False)
    f.e.matrix_world = mat4((*pos_[0], 2.6 * k), rot(70, 0, 20), 3.0 * k)
    ro, ve, bl = uni("past_r", (.95, .07, .06), .5), uni("past_v", (.04, .36, .06), .4), uni("past_b", (.85, .95, .65), .5)
    a = np.linspace(0, np.pi, 40)
    R = 6.0 * k
    L = []
    for r0, r1, m in ((0.01, .86, ro), (.86, .92, bl), (.92, 1, ve)):
        P = np.concatenate([np.stack([R * r * np.cos(a), 0 * a + y, R * r * np.sin(a)], 1) for r, y in ((r0, -.8 * k), (r1, -.8 * k), (r1, .8 * k), (r0, .8 * k))])
        L.append(maillage("past", P, [(i * 40 + j, i * 40 + j + 1, (i + 1) * 40 + j + 1, (i + 1) * 40 + j) for i in range(3) for j in range(39)], m, lisse=False))
    for i in range(11):
        q, s = .35 + i * .24, (.45, .68)[i % 2]
        o = sphere((R * s * math.cos(q), -.82 * k, R * s * math.sin(q)), .22 * k, uni("pepin", (.02, .012, .01), .3), s=12)
        o.scale = (.7, .4, 1.1)
        L.append(o)
    e = famille("pasteque", L)
    e.matrix_world = mat4((*pos_[1], .1), rot(-12, 0, -18))
    return f, e


def releve(d, choc=.28):
    """Choc sur la nappe, rebond, et debout. La fourmi, dans sa capsule, regarde en baissant ses lunettes."""
    jardin(.40)
    N = Nappe(k=1)
    fond_pique()
    b, f = toi(), Fourmi()
    ca = capsule()
    FC = V(1.15, 1.35, 0)
    zc = N.h(*FC[:2])
    ca.matrix_world = mat4(FC + V(0, 0, zc), rot(0, 0, 0), .86)
    P = Fumee(60, (1, .93, .84), .30, .35, 1.6, g=4)
    r = np.random.default_rng(8)
    nb = 40
    bk, ba = r.random((nb, 4)), r.uniform(0, 6.283, nb)
    M = Points("miettes", nb, uni("mie", (.95, .70, .32), .8))
    c = Camera(32)

    def image(t):
        z0 = N.h(0, 0)
        if t < choc:
            z, e, ro = z0 + .5 + 17 * (choc - t), (.92, .92, 1.12), 0
        else:
            f_ = t - choc
            z = z0 + .5
        f_ = t - choc
        cr = 0 if f_ < 0 else .34 * math.exp(-7 * f_) * math.cos(f_ * 17)
        N.creuse(0, 0, cr, .9, .10 * (f_ > 0), 7 * max(0, f_))
        sol_ = z0 - max(0, cr) * .9
        if f_ < 0:                                                            # à plat ventre, bras écartés
            R, p, mb, ec = rot(-78, 0, 170), V(0, 0, z0 + .17 + 15 * -f_), agite("etoile", t, 3, .08), (1, 1, 1)
            bo, ye, so = 1, 1.5, 1
        elif f_ < .42:
            s = math.exp(-9 * f_)
            h = .62 * max(0, math.sin(min(1, f_ / .34) * math.pi)) * (f_ < .34)
            R, p, mb, ec = rot(-88 + 10 * (1 - s), 14 * math.sin(f_ * 14), 170), V(0, 0, sol_ + .13 + h), "etoile", (1 + .35 * s, 1 + .25 * s, 1 - .25 * s)
            bo, ye, so = .9, .25 + 1.1 * (f_ > .1), .8
        else:
            k = BACK(LI(f_, .42, .70))
            a = MIX(-80, 0, k)
            R, mb, ec = rot(a, 0, 170), mele("etoile", ((-.20, .03, .00), (.24, .03, .52), (-.10, 0, -.33), (.10, 0, -.33)), k), (1, 1, 1 + .10 * math.sin(k * 3.14))
            p = V(0, 0, sol_ + MIX(.13, .375, k))
            bo, ye, so = .45, 1.15, .2
        b.pose(p, R, 1.0, mb, tete=(-6 * (f_ > .5), 5 * math.sin(t * 5), 0), bouche=bo, yeux=ye, sourcil=so, ecrase=ec)
        l = -SS(f_, .15, .32)                                                  # la fourmi baisse ses lunettes
        f.pose(FC + V(0, .22, zc + .42), rot(58, 0, 155), .92, [(-.30, .30, .18), (.30, .32, .20), (-.40, .0, -.12), (.40, .0, -.12), (-.34, -.34, .06), (.34, -.34, .06)], tete=(40, 0, 10), lun=l, regard=(-.5, -.3), yeux=1.15, bouche=.1 + .5 * SS(f_, .2, .35), ant=SS(f_, 0, .1), t=t, genou=.3)
        P.eclate((0, 0, sol_ + .1), f_, 1.7, .08, .24, .60, .62, .15, .22)
        g = max(0, f_)
        v = 1.4 + 2.2 * bk[:, 0]
        zz = np.maximum(.03, (2.0 + 2.8 * bk[:, 1]) * g - 7 * g * g + .03)
        rr = .2 + 1.2 * bk[:, 2] + v * (1 - np.exp(-3 * g)) * .35
        M.pose(np.stack([rr * np.cos(ba), rr * np.sin(ba), z0 + zz], 1), .018 + .035 * bk[:, 3] ** 2)
        c.pose((.15 + .25 * t / d, -3.2 + .35 * SS(t, choc, d), 1.0 + .1 * t), (.32, 0, .50 + .9 * (1 - SS(t, 0, choc))), focale=32, tremble=1.6 * math.exp(-6 * max(0, f_)) * (f_ > 0) + .1, t=t, flou=4.0, ouv=1.4)
        return dict(toi=(0, 0, 1.3), fourmi=FC + V(0, 0, 1.2))
    return image


# ------------------------------------------------------------------ 3 : la taille d'une fourmi
def regle(L=60, mat=None):
    """Règle d'écolier : 1 unité = 5 mm, un trait tous les millimètres."""
    w = bois("regle_b", (.95, .70, .28), (.80, .50, .16), .6, 0, .4)
    n = uni("trait_r", (.05, .03, .02), .6)
    o = [boite((0, 0, 0), (L, .30, 5.2), w, biseau=.06)]
    for i in range(int(L * 5)):
        h = 1.25 if i % 10 == 0 else .95 if i % 5 == 0 else .6
        o.append(boite((-L / 2 + i * .2, -.155, 2.55 - h / 2), (.045, .01, h), n))
    from arret import fusion
    return fusion(o, "regle", lisse=False)


def fourchette():
    m = metal("inox", (.78, .80, .84), .16, .2, .15, .3)
    L = []
    for i in range(4):
        x = (i - 1.5) * 1.15
        L.append(fuseau([(x, 0, .5), (x, 4.0, .15), (x * .98, 7.2, .8), (x * .8, 9.0, 1.6)], [.22, .34, .38, .40], [.16, .26, .30, .32], m, n=30, cotes=14))
    L.append(fuseau([(0, 8.4, 1.35), (0, 10.5, 2.2), (0, 13, 2.5), (0, 17, 1.6), (0, 24, 1.0), (0, 40, 2.0)], [2.0, 2.3, 1.5, .55, .5, 1.3], [.30, .32, .34, .30, .30, .34], m, n=60, cotes=24))
    return famille("fourchette", L)


def taille(d):
    """Dos à dos avec la fourmi, puis la caméra recule d'un coup : vous êtes deux miettes au milieu du pique-nique."""
    jardin(.42, ronds=1.0)
    N = Nappe(t=70, n=240, k=.8)
    b, f = toi(), Fourmi()
    re = regle(60)
    re.matrix_world = mat4((3, -3.45, .25), rot(-90, 0, 0))
    fo = fourchette()
    fo.matrix_world = mat4((-6.3, -1.0, .0), rot(0, 0, 10))
    fr = Fraise(110)
    fr.e.matrix_world = mat4((6.9, 9.0, 3.6), rot(64, 0, -28), 3.9)
    fr2 = Fraise(90)
    fr2.e.matrix_world = mat4((-4.5, 13.0, 3.9), rot(100, 0, 35), 4.1)
    r = np.random.default_rng(2)
    mi = caillou(uni("pain", (.93, .62, .26), .9), 3, 1, 16)
    P = np.stack([r.uniform(-6, 7, 26), r.uniform(-5, 4, 26), 0 * np.zeros(26)], 1)
    P = P[np.hypot(P[:, 0], P[:, 1]) > 1.6]
    P[:, 2] = [N.h(x, y) + .04 for x, y, _ in P]
    semis("miettes", mi, P, r.uniform(.05, .22, len(P)), r.uniform(0, 6, len(P)))
    c = Camera(30)

    def image(t):
        z = N.h(0, 0)
        w = SS(t, .30, .55)
        b.pose((-.42, 0, z + .375), rot(0, 0, 180 - 30 * w), 1, mele("debout", ((-.30, .10, .30), (.30, .12, .30), (-.08, 0, -.33), (.08, 0, -.33)), SS(t, .95, 1.2)), tete=(0, 0, -45 * w * (1 - .6 * SS(t, .9, 1.2))), yeux=1 + .45 * w, bouche=.15 + .6 * SS(t, .45, .6), sourcil=w, regard=(-.6 * w, -.1))
        h = .08 * abs(math.sin(t * 9)) * (t < .9)
        f.pose((.50, .0, z + .30), rot(0, 0, 180 + 24 * SS(t, .5, .75)), 1, tete=(0, 8 * math.sin(t * 6), 22 * SS(t, .5, .75)), lun=0, bouche=.5 * SS(t, .7, .9), t=t, ant=math.sin(t * 9))
        u = SS(t, .55, d - .10)
        u = u ** 1.15
        c.pose(MIX(V(.1, -2.5, .95), V(1.0, -8.6, 6.0), u), MIX(V(.03, 0, .46), V(.4, 2.2, .7), u), focale=MIX(32, 28, u), flou=float(MIX(2.5, 10.5, u)), ouv=float(MIX(2.0, .8, u)))
        return dict(toi=(0, 0, z + 1.1), pied=(.05, 0, z + .3))
    return image


# ------------------------------------------------------------------ 4 : l'air te freine
def pissenlit():
    """Une graine de pissenlit : tige et plumeau."""
    bl, br = uni("aigrette", (.98, .98, .96), .6, emission=.35), uni("akene", (.45, .22, .07), .7)
    L = [fuseau([(0, 0, -.62), (0, 0, -.50), (0, 0, -.38)], [.015, .05, .02], [.015, .05, .02], br, haut=(0, 1, 0), n=10, cotes=10), tube([(0, 0, -.4), (0, 0, .25)], .010, bl, cotes=6)]
    for i in range(26):
        a, e = i * 2.4, .55 + .35 * (i % 3) / 2
        v = V(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
        q = [V(0, 0, .25) + v * .55 * x + V(0, 0, -.06 * x * x) for x in (0, .5, 1)]
        L.append(tube(q, [.008, .006, .004], bl, cotes=4))
        for s in (-1, 1):
            L.append(tube([q[1], q[1] + v * .16 + V(-v[1], v[0], .1) * .10 * s], .003, bl, cotes=3))
    from arret import fusion
    return fusion(L, "pissenlit")


def air(d, para=.98):
    """Tu flottes, tranquille, parmi les graines de pissenlit ; l'air remonte autour de toi et finit en parachute de vent."""
    rendu(.45)
    ciel(sol=(.4, .6, .5), zenith=(.02, .42, .80), horizon=(.50, .92, .95), bas=(.45, .85, .80), nuages=.55, ech=.9, force=1.05, ambiance=1.0)
    soleil((-.4, .6, -.6), 4.2, (1, .92, .78), .03)
    soleil((.5, -.8, .1), 1.3, (.6, .85, 1), .4)
    b = toi()
    g = pissenlit()
    r = np.random.default_rng(5)
    n = 15
    P = np.array([(-1.7, .9, 1.0), (1.45, .4, -.55), (-1.25, 1.6, -1.0), (1.9, 2.2, 1.9), (-2.6, 3.5, 2.7), (2.8, 4.0, .5), (-.8, 5, 3.2), (.9, 6, -1.8), (-3.5, 6, .1), (3.8, 7, 3.6), (-5, 9, 2), (5, 10, -1), (0, 11, 5), (-2, 12, -2.6), (3, 13, 1.4)], float)
    from arret import Copies
    G = Copies(g, n, "graines_p", True)
    gk = r.random((n, 4))
    # filets d'air : rubans qui contournent le corps
    nf, ns = 26, 40
    fk = np.random.default_rng(7).random((nf, 4))
    fa = np.arange(nf) / nf * 2 * np.pi
    mv = brille("filet", (.90, 1, 1), 1.6, "op")
    fi = maillage("filets", np.zeros((nf * ns * 2, 3)), np.concatenate([(np.stack([np.arange(ns - 1), np.arange(1, ns), ns + np.arange(1, ns), ns + np.arange(ns - 1)], 1) + k * 2 * ns) for k in range(nf)]), mv, lisse=False, attrs=("op",))
    fi.visible_shadow = False
    # parachute de vent : fuseaux presque transparents
    m = Mat("toile")
    e = m.n("LayerWeight", .5, sortie=1)
    m = m.fin(m.n("MixShader", m.math("MULTIPLY", m.attr("op"), m.math("ADD", .16, m.math("MULTIPLY", m.math("POWER", e, 2.0), .75))), m.n("BsdfTransparent"), m.n("Emission", (.88, 1, 1), 1.15)))
    na, nr = 97, 22
    A, Q = np.meshgrid(np.linspace(0, 2 * np.pi, na), np.linspace(0, 1, nr))
    toile = maillage("toile", np.zeros((na * nr, 3)), grille(na, nr), m, attrs=("op",))
    toile.visible_shadow = False
    cor = [tube([(0, 0, 0), (0, 0, 1)], 1, mv, cotes=5) for _ in range(8)]
    for o in cor:
        o.data.attributes.new("op", "FLOAT", "POINT")
        o.visible_shadow = False
    c = Camera(32)

    def image(t):
        bal = math.sin(t * 2.6)
        p = V(.16 * bal, 0, .05 * math.sin(t * 4))
        k = BACK(LI(t, para, para + .28))
        R = rot(0, 0, 196) @ rot(52, 9 * bal, 0)
        R2 = rot(0, 8 * bal, 196)
        q = SS(t, para - .05, para + .25)
        Rm = Quaternion_mix(R, R2, q)
        b.pose(p, Rm, 1.0, mele(((-.20, -.10, .46), (.20, -.10, .46), (-.09, .14, -.30), (.14, .22, -.24)), ((-.20, .05, .56), (.20, .05, .56), (-.08, .03, -.33), (.09, .10, -.31)), q), tete=(8 - 20 * q, 6 * bal, 0), bouche=.15 + .6 * q, yeux=.72 + .6 * q, regard=(0, .8 * q), sourcil=.1)
        G.pose(P + np.stack([.25 * np.sin(t * 1.5 + gk[:, 0] * 6), 0 * gk[:, 0], .5 * (gk[:, 1] - .3) * t + .1 * np.sin(t * 2 + gk[:, 2] * 6)], 1), np.stack([gk[:, 0] - .5, gk[:, 1] - .5, .15 + 0 * gk[:, 1]], 1), .35 * np.sin(t * 2 + gk[:, 3] * 6) + .2, .95)
        # filets
        s = np.linspace(0, 1, ns)
        C, O = [], []
        for i in range(nf):
            z = -2.0 + 4.6 * s
            r0 = .12 + .30 * fk[i, 0]
            rr = np.sqrt(r0 ** 2 + .46 * np.exp(-((z - .05) / .75) ** 2)) + .05 * np.sin(z * 5 + i)
            w = .014 + .01 * fk[i, 1]
            x, y = rr * np.cos(fa[i]), rr * np.sin(fa[i])
            tx, ty = np.full(ns, w), 0 * s
            C += [np.stack([x - tx, y, z], 1), np.stack([x + tx, y, z], 1)]
            o = np.clip(1 - np.abs(((s - t * 1.5 - fk[i, 2]) % 1) - .5) / .28, 0, 1) * np.clip(6 * s * (1 - s), 0, 1) * (.95 if y[0] < .1 or True else 1)
            O += [o * .85, o * .85]
        bouge(fi, np.concatenate(C) + p, op=np.concatenate(O))
        # toile
        ko = max(k, .001)
        fe = 1 - .10 * np.abs(np.sin(A * 4)) * Q
        rr = 1.18 * np.sin(Q * 1.45) * fe * ko
        h = 1.52 + (.72 * np.cos(Q * 1.45) + .05 * np.sin(t * 9 + A * 3) * Q) * ko
        X = np.stack([rr * np.cos(A), rr * np.sin(A), h], -1).reshape(-1, 3)
        bouge(toile, X + p, op=np.full(na * nr, min(1, k * 1.2)))
        for i, o in enumerate(cor):
            a = (i + .5) / 8 * 2 * np.pi
            o.hide_render = bool(k < .05)
            s_ = -1 if i in (2, 3, 4, 5) else 1
            m0 = np.array(mat4(p, Rm) @ Vector((-s_ * .2, .05, .58)))
            m1 = p + V(1.17 * math.cos(a) * ko, 1.17 * math.sin(a) * ko, 1.60)
            dv = m1 - m0
            u_ = np.cross(dv, [0, 1, 0])
            u_ /= np.linalg.norm(u_) + 1e-9
            v_ = np.cross(dv, u_)
            v_ /= np.linalg.norm(v_) + 1e-9
            an = np.linspace(0, 2 * np.pi, 5, endpoint=False)
            an = np.stack([np.cos(an), np.sin(an)], 1)
            bouge(o, np.concatenate([x + .008 * (an[:, :1] * u_ + an[:, 1:] * v_) for x in (m0, m1)]), op=np.full(10, .9))
        u = t / d
        pose_cam(c, t, (0, (-.6, -2.9, -.10), (0, 0, .05), 32), (para - .1, (-.2, -3.0, -.2), (0, 0, .10), 32), (para + .4, (.15, -5.6, -.1), (0, 0, .72), 32), (d, (.45, -5.5, -.1), (0, 0, .75), 32))
        return dict(toi=p + V(0, 0, .7), toile=p + V(0, 0, 2.3))
    return image


def Quaternion_mix(a, b, k):
    return a.to_quaternion().slerp(b.to_quaternion(), float(np.clip(k, 0, 1))).to_matrix()


# ------------------------------------------------------------------ 5 : le grain de riz
def riz(d, leve_=1.72):
    """Un grain plus long que toi. Tu pousses, tu t'inquiètes… et tu le souleve_s d'une main."""
    jardin(.40, mid=(1.0, .72, .05), bas=(.10, .28, .01), haut=(.02, .42, 1.0))
    N = Nappe(k=.7)
    fond_pique(((-7.5, 12), (9, 15), (1, 22)))
    m = mat_riz()
    G0 = grain(m, 1.55, .21)
    G = [grain(m, 1.45, .20) for _ in range(3)]
    Pg = [((-2.1, 1.6, .18), 30, 0), ((2.3, 3.2, .18), -35, 0), ((-.6, 3.4, .18), 75, 0)]
    for o, (p, a, _) in zip(G, Pg):
        o.matrix_world = mat4(p, rot(0, 0, a))
    G2 = grain(m, 1.30, .18)
    b, f = toi(), Fourmi()
    P = Fumee(40, (1, .96, .9), .35, .5, 1.6, g=6)
    c = Camera(32)
    FC = V(1.05, 1.25, 0)

    def image(t):
        z = N.h(0, 0)
        k = SS(t, leve_ - .16, leve_)                                            # il se baisse
        l = BACK(LI(t, leve_, leve_ + .30))
        zf = N.h(*FC[:2])
        # avant : il regarde le grain debout contre lui, le pousse
        pou = SS(t, .25, .5) * (1 - SS(t, leve_ - .25, leve_ - .1))
        tr = .012 * math.sin(t * 70) * pou
        K = 1.0
        ba = .16 * k * (1 - l)
        main = MIX(V(.30, .26, .06), V(.16, .04, .66), l)
        mb = mele("debout", ((-.14, .30, .28), (.22, .30, .26), (-.10, -.16, -.31), (.10, .10, -.33)), pou)
        mb = mele(mb, (V(-.24, .10, -.02), main, V(-.13, -.02, -.33 + ba), V(.13, .04, -.33 + ba)), max(k, l))
        R = rot(-16 * pou, 0, 180 + 62 * (1 - SS(t, leve_ - .2, leve_ + .1)))
        p = V(-.38 + .10 * l, 0, z + .375 - ba + .05 * math.sin(l * 3.14))
        b.pose(p + V(tr, 0, 0), R, K, mb, tete=(10 * pou - 14 * l, 0, 0), bouche=.15 + .25 * pou + .55 * l, yeux=.75 + .25 * (1 - pou) + .6 * l, sourcil=.9 * pou * 0 + .9 * l, regard=(0, .7 * l + .3 * (1 - pou)), ecrase=(1, 1, 1 + .07 * math.sin(min(1, l) * 3.14)))
        # le grain : couché devant lui, puis au bout du bras
        g0 = V(.72, .0, z + .20)
        h = np.array(mat4(p, R) @ Vector(main)) + V(0, 0, .25)
        os_ = 5 * math.sin((t - leve_) * 13) * math.exp(-3.5 * max(0, t - leve_)) * (t > leve_)
        q = MIX(g0, h, l) + V(0, -.10 * math.sin(l * 3.14), 0)
        G0.matrix_world = mat4(q + V(tr, 0, 0), rot(0, 62 * (1 - l) * 0 + os_ + 5 * l, MIX(78, 8, l)))
        # la fourmi fait pareil, sans effort
        l2 = BACK(LI(t, leve_ + .30, leve_ + .55))
        f.pose(FC + V(0, 0, zf + .30), rot(0, 0, 180 + 20), .95, tete=(-16 * l2, 7 * math.sin(t * 5) * (1 - l2), 0), lun=-SS(t, .6, .8) * (1 - SS(t, leve_, leve_ + .2)), regard=(.6, 0), bouche=.55 * l2, t=t)
        hf = np.array(mat4(FC + V(0, 0, zf + .30), rot(0, 0, 200), .95) @ Vector((0, .42, .36)))
        G2.matrix_world = mat4(MIX(FC + V(.62, -.25, zf + .17), hf + V(0, 0, .10), l2), rot(0, 6 * math.sin(t * 9) * l2, MIX(60, 12, l2)))
        P.eclate((.1, 0, z + .05), t - leve_, 1.0, .06, .18, .5, .5, .1, .15)
        pose_cam(c, t, (0, (-.55, -3.5, .85), (.28, 0, .45), 32), (leve_ - .1, (.15, -2.9, .80), (.22, 0, .48), 32), (leve_ + .35, (.45, -3.75, .55), (.34, 0, .86), 32), (d, (.55, -3.6, .55), (.36, 0, .88), 32))
        c.d.dof.use_dof, c.d.dof.focus_distance, c.d.dof.aperture_fstop = True, 3.3, 1.5
        return dict(riz=q + V(0, 0, .25), toi=p + V(0, 0, .8))
    return image


# ------------------------------------------------------------------ 6 : le poids fond, pas la force
def muscle():
    """Un bras jouet qui montre son biceps : la force."""
    p = uni("peau_m", (.88, .42, .22), .42, Coat_Weight=.35, Subsurface_Weight=.15, Subsurface_Radius=(.04, .015, .008))
    h = uni("manche_m", BLEU, .5, Coat_Weight=.2)
    L = [fuseau([(-.62, 0, .18), (-.35, 0, .17), (-.02, 0, .17), (.34, 0, .20)], [.20, .21, .20, .17], [.20, .21, .20, .17], p, haut=(0, 1, 0)),
         sphere((-.06, 0, .36), .245, p, s=40), fuseau([(.34, 0, .18), (.36, 0, .45), (.27, 0, .80), (.22, 0, .98)], [.17, .18, .13, .11], [.17, .17, .13, .11], p, haut=(0, 1, 0)),
         fuseau([(-.92, 0, .18), (-.72, 0, .18), (-.52, 0, .18)], [.25, .27, .25], [.25, .27, .25], h, haut=(0, 1, 0)), sphere((.16, 0, 1.13), .19, p, s=32)]
    for i in range(4):
        L.append(fuseau([(.10 - .0 * i, -.16 + .10 * i, 1.24), (-.04, -.16 + .10 * i, 1.22), (-.08, -.16 + .10 * i, 1.10), (.0, -.15 + .10 * i, 1.03)], [.056, .062, .06, .05], [.056, .062, .06, .05], p, haut=(0, 1, 0), n=16, cotes=14))
    L.append(fuseau([(.20, -.17, 1.06), (.08, -.24, 1.10), (-.03, -.22, 1.14)], [.055, .055, .045], [.055, .055, .045], p, haut=(0, 0, 1), n=14, cotes=14))
    return famille("muscle", L)


def fond(d, fonte=.42):
    """La balance à bascule : à gauche ton poids (en chocolat), à droite ta force. Tu rétrécis : le poids fond, le bras presque pas."""
    rendu(.45)
    studio(haut=(.20, .02, .42), bas=(.30, .01, .22), amb=(.85, .75, 1), force=.45, lueur=(.75, .10, .45), centre=(0, 1, .12), large=1.6)
    soleil((-.45, .65, -.6), 4.0, (1, .94, .86), .05)
    soleil((.7, -.5, -.1), 1.6, (1, .6, .8), .3)
    lampe((0, -3, 4.5), 160, (1, .9, .85), type_="AREA", cible=(0, 0, .8), taille=3)
    sl = uni("sol_r", (.42, .03, .30), .30, Coat_Weight=.3)
    sol(sl, 0, 60)
    for i in range(3):
        disque(2.6 - .25 * i, uni(f"socle{i}", ((1, .62, .05), (.98, .18, .30), (1, .80, .45))[i], .4), z=.03 + .05 * i).location = (0, 0, 0)
    bo = bois("planche", (.98, .72, .30), (.80, .45, .14), 1.3)
    jn = peinture("pivot", JAUNE, .3)
    pv = fuseau([(0, -.42, 0), (0, .42, 0)], .30, .30, jn, haut=(0, 0, 1))
    pv.location = (0, 0, .42)
    pl = boite((0, 0, 0), (3.3, .62, .10), bo, biseau=.03)
    # le poids : une fonte en chocolat qui fond
    ch = Mat("choco")
    bb = ch.bruit(pos(ch, 1, True), 2, 3)
    ch = ch.fin(ch.principe(ch.melange(bb, (.055, .06, .10), (.10, .11, .17)), .16, .35, Coat_Weight=1, Coat_Roughness=.05))
    kn, kc = 70, 64
    th = np.linspace(0, np.pi, kn)
    kb = np.stack([np.maximum(np.sin(th), 1e-3) ** .8 * .50, .44 - .44 * np.cos(th)], 1)       # profil de la boule
    an = np.linspace(0, 2 * np.pi, kc, endpoint=False)
    bou = maillage("boule_p", np.zeros((kn * kc, 3)), [(i * kc + j, i * kc + (j + 1) % kc, (i + 1) * kc + (j + 1) % kc, (i + 1) * kc + j) for i in range(kn - 1) for j in range(kc)], ch)
    an2 = np.linspace(-.35, np.pi + .35, 30)
    anse = tube(np.stack([.25 * np.cos(an2), 0 * an2, .90 + .27 * np.sin(an2)], 1), .075, ch, cotes=16)
    fl = maillage("flaque_p", np.zeros((20 * kc, 3)), [(i * kc + j, i * kc + (j + 1) % kc, (i + 1) * kc + (j + 1) % kc, (i + 1) * kc + j) for i in range(19) for j in range(kc)], ch)
    go = Points("gouttes_p", 26, ch)
    r = np.random.default_rng(3)
    gk = r.random((26, 4))
    mu = muscle()
    b = toi()
    c = Camera(32)

    def image(t):
        u = SS(t, fonte, fonte + .95)                                          # il rétrécit
        m_ = 1 - .90 * u                                                       # ce qui reste du poids
        an_ = 13 * (1 - SS(t, 0, .18)) * 0 + 17 * BACK(LI(t, fonte + .55, fonte + .95)) + 1.5 * math.sin(t * 7) * math.exp(-1.5 * t) 
        Rb = rot(0, an_, 0)
        ce = V(0, 0, .78)
        pl.matrix_world = mat4(ce, Rb)
        B = mat4(ce, Rb)
        # boule qui s'affaisse
        h = m_ ** .55
        w = (.35 + .65 * m_ ** .30)
        co = []
        fl_ = np.clip(1 - kb[:, 1] / .88, 0, 1)
        for i in range(kn):
            dr = 1 + .10 * u * np.sin(an * 5 + 2) * (1 - fl_[i]) + .22 * u * (1 - m_) * fl_[i] ** 2 * np.maximum(0, np.sin(an * 7 + 1))
            co.append(np.stack([kb[i, 0] * w * dr * np.cos(an), kb[i, 0] * w * dr * np.sin(an), np.full(kc, kb[i, 1] * h + .05)], 1))
        co = np.concatenate(co)
        bouge(bou, co)
        M = B @ Matrix.Translation((-1.18, 0, 0))
        bou.matrix_world = M
        anse.matrix_world = M @ Matrix.Translation((0, 0, -.9 * (1 - h) * 1.0 - .25 * u)) @ Matrix.Diagonal((1 - .55 * u, 1 - .55 * u, max(.05, 1 - .95 * u), 1))
        rf = .28 + .36 * u
        q = np.linspace(0, 1, 20)
        co = []
        for s in q:
            rr = rf * s * (1 + .16 * np.sin(an * 4 + 1) + .09 * np.sin(an * 7 + 3)) * (.4 + .6 * min(1, u * 2))
            co.append(np.stack([np.clip(rr * np.cos(an), -.52, .6), np.clip(rr * np.sin(an), -.33, .33), np.full(kc, .05 + .045 * math.sqrt(max(0, 1 - s * s)) * min(1, u * 3))], 1))
        bouge(fl, np.concatenate(co))
        fl.matrix_world = M
        ag = (t * 1.5 + gk[:, 0]) % 1
        x0 = np.stack([-1.18 + (gk[:, 1] - .5) * .9, np.where(gk[:, 2] > .3, -.33, .33), 0 * ag], 1)
        W = np.array([np.array(B @ Vector(x)) for x in x0])
        W[:, 2] = np.maximum(W[:, 2] - 2.2 * ag ** 2, .05)
        go.pose(W, (.022 + .035 * gk[:, 3]) * (u > .12) * (W[:, 2] > .09) * (1 - .6 * SS(t, 1.6, 2.1)))
        km = 1 - .30 * u
        pu = 1 + .10 * max(0, math.sin((t - fonte) * 9)) * u
        mu.matrix_world = B @ mat4((1.05, 0, .05), rot(0, 0, 0), (km * pu, km * pu, km * (1 + .5 * (pu - 1))))
        kt = 1.25 - .80 * u
        b.pose(ce + V(0, -.02, .05 + .385 * kt), rot(0, .35 * an_, 180), kt, mele("debout", ((-.34, .05, .22), (.34, .05, .22), (-.11, 0, -.33), (.11, 0, -.33)), .4 + .6 * abs(math.sin(t * 5))), tete=(0, 6 * math.sin(t * 6), 28 * math.sin(t * 3.4 + .5)), yeux=1.1 + .3 * u, bouche=.2 + .5 * u, regard=(-.7 + 1.4 * SS(t, 1.1, 1.4), -.2), sourcil=.6 * u)
        pose_cam(c, t, (0, (-.45, -5.5, 1.75), (0, 0, 1.02), 32), (d, (.35, -4.9, 1.55), (0, 0, .98), 32))
        return dict(poids=B @ Vector((-1.18, 0, .25 + 1.1 * h)), force=B @ Vector((1.15, 0, 1.45 * km)))
    return image


# ------------------------------------------------------------------ 7 : super-héros, mais soif
def feuille(L=9.0, l=5.0, g=1, n=90):
    """Grande feuille nervurée le long de +x. Renvoie l'objet et h(x, y)."""
    X, Y = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, 61))
    w = l / 2 * np.sin(np.pi * X ** .80) ** .75
    x, y = L * X, Y * w
    f = lambda x, y: .10 * np.abs(y) ** 1.25 + .035 * np.sin(3.2 * (x - 1.0 * np.abs(y))) * np.minimum(1, np.abs(y)) - .055 * (x - L * .35) ** 2 / L * 2.2
    m = Mat("feuille")
    q = m.n("SeparateXYZ", m.attr("uvn", True), sortie=None).outputs
    ay = m.math("ABSOLUTE", q[1])
    v = m.math("FRACT", m.math("MULTIPLY", m.math("SUBTRACT", q[0], m.math("MULTIPLY", ay, .8)), 1.05))
    ne = m.math("MAXIMUM", m.plage(m.math("ABSOLUTE", m.math("SUBTRACT", v, .5)), .045, .0), m.plage(ay, .09, .03))
    p = m.attr("uvn", True)
    b = m.bruit(p, 1.1, 5, .6)
    vo = m.n("TexVoronoi", Vector=p, Scale=5.5, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    c = m.melange(b, (.03, .28, .03), (.16, .60, .05))
    c = m.melange(m.math("MULTIPLY", ne, .75), c, (.55, .88, .22))
    h = m.math("ADD", m.math("MULTIPLY", ne, .8), m.math("MULTIPLY", m.plage(vo, 0, .12), .35))
    m = m.fin(m.principe(c, .32, normale=relief_(m, h, .45, .05), Coat_Weight=.55, Coat_Roughness=.12, Subsurface_Weight=.08, Subsurface_Radius=(.1, .3, .05)))
    o = maillage("feuille", np.stack([x, y, f(x, y)], -1).reshape(-1, 3), grille(n, 61), m, vects=("uvn",))
    bouge(o, uvn=np.stack([x, y, 0 * x], -1).reshape(-1, 3))
    s = o.modifiers.new("ep", "SOLIDIFY")
    s.thickness, s.offset = .05, -1
    return o, lambda x, y: float(f(np.array(float(x)), np.array(float(y))))


def eau_goutte(nom="goutte", teinte=(.55, .90, 1.0), dens=.12):
    m = Mat(nom)
    g = m.n("BsdfGlass", (.97, 1, 1), 0.0, 1.33)
    f = m.n("LayerWeight", .5, sortie=1)
    e = m.n("AddShader", g, m.n("Emission", (.10, .62, 1.0), m.math("ADD", .05, m.math("MULTIPLY", m.math("POWER", f, 3.0), .85))))
    m.fin(m.n("MixShader", m.math("MULTIPLY", m.n("LightPath", sortie=1), .92), e, m.n("BsdfTransparent", (.93, .99, 1))))
    if dens:
        m.t.links.new(m.n("VolumeAbsorption", teinte, dens), m.sortie.inputs[1])
    return m.m


class Goutte:
    """Goutte posée, qui tremble ; on peut la tirer vers un point (colle) ou l'étaler."""

    def __init__(self, mat, n=84):
        th, ph = np.linspace(1e-3, np.pi - 1e-3, n), np.linspace(0, 2 * np.pi, n * 2, endpoint=False)
        P, H = np.meshgrid(ph, th)
        self.D = np.stack([np.sin(H) * np.cos(P), np.sin(H) * np.sin(P), np.cos(H)], -1).reshape(-1, 3)
        k = n * 2
        self.o = maillage("goutte", self.D, [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n - 1) for j in range(k)], mat)

    def pose(self, p, r=1.0, t=0.0, plat=.88, tremble=.03, tire=(), appui=.72):
        """tire = [(point monde, force 0..1, largeur)…]"""
        D = self.D
        a = tremble * (np.sin(t * 15) * D[:, 2] * (1.5 * D[:, 2] ** 2 - .9) + .6 * np.sin(t * 19 + 1) * D[:, 0] * D[:, 1] * 2)
        Q = D * (r * (1 + a))[:, None] * np.array([1, 1, plat])
        Q[:, 2] = np.where(Q[:, 2] < -appui * r * plat, -appui * r * plat + .12 * (Q[:, 2] + appui * r * plat), Q[:, 2])
        for q, f, w in tire:
            v = np.asarray(q, float) - np.asarray(p, float)
            L = np.linalg.norm(v)
            e = v / L
            k = np.clip(D @ e, 0, 1)
            g = np.exp(-((1 - k) / w) ** 1.0) * (D @ e > 0)
            Q = Q + (v - Q) * (g * f)[:, None]
        bouge(self.o, Q + np.asarray(p, float))


def heros(d, soif=1.0):
    """Debout sur une fraise, cape au vent, grain de riz au poing. Puis la langue pend : au-dessus, une goutte énorme brille."""
    rendu(.42)
    ciel(sol=(-.35, .8, .42), zenith=(.03, .22, .80), horizon=(1.0, .72, .30), bas=(.9, .5, .25), nuages=.50, ech=.8, force=1.05, halo=1.6, teinte_nuage=(1, .93, .82), ambiance=.8)
    soleil((.35, -.15, -.50), 2.8, (1, .90, .76), .04)
    soleil((.25, .85, -.45), 4.5, (1, .78, .45), .03)
    m = Mat("rayons")
    e = m.math("MULTIPLY", m.attr("op"), .16)
    m = m.fin(m.n("MixShader", e, m.n("BsdfTransparent"), m.n("Emission", (1, .88, .45), 1.6)))
    nr = 14
    ry = maillage("rayons", np.zeros((nr * 4, 3)), np.arange(nr * 4).reshape(nr, 4), m, lisse=False, attrs=("op",))
    ry.visible_shadow = False
    fr = Fraise(150)
    fr.e.matrix_world = mat4((0, .4, -3.13), rot(180, 0, 30), 3.0)
    f2 = Fraise(90)
    f2.e.matrix_world = mat4((-4.6, 4.5, -4.4), rot(120, 20, 40), 2.9)
    f3 = Fraise(90)
    f3.e.matrix_world = mat4((4.9, 6, -4.2), rot(150, -30, 10), 2.9)
    b, cp = toi(), Cape()
    g = grain(mat_riz(), 1.45, .20)
    w, hh = feuille(6.0, 3.0)
    gm = Goutte(eau_goutte())
    c = Camera(30)
    f = Fourmi()

    def image(t):
        s = SS(t, soif - .12, soif + .18)
        k = BACK(LI(t, .02, .30))
        z0 = .06
        vi = 1 - .75 * s
        p = V(0, .1, z0 + .375 - .05 * s)
        a = 24 * math.sin(.4) 
        R = rot(0, 0, 196 - 26 * s)
        mb = mele("debout", ((-.20, -.01, .05), (.22, .05, .55), (-.13, .04, -.33), (.13, -.04, -.33)), k)
        mb = mele(mb, ((-.07, .16, .24), (.24, .08, -.02), (-.09, .0, -.30), (.10, .04, -.30)), s)
        ha = .03 * math.sin(t * 22) * s
        b.pose(p + V(0, 0, ha * .3), R, 1, mb, tete=(-10 * k * (1 - s) - 26 * s, 0, 10 * s), bouche=.30 + .65 * s, yeux=.95 + .45 * s, sourcil=-.5 * (1 - s) + 1 * s, regard=(.2 * s, 1.0 * s))
        cp.pose(mat4(p, R), t, flot=(1.25 * vi, -.65 * vi - .1, .22 * vi - (1 - vi)), vent=.15 + 1.0 * vi, long=MIX(.5, 1.25, k))
        # le grain tombe quand il a soif
        h = np.array(mat4(p, R) @ Vector((.22, .05, .62)))
        f_ = max(0, t - soif + .05)
        g.matrix_world = mat4(h + V(.9 * f_, -.5 * f_, .18 + .4 * f_ - 5.5 * f_ * f_), rot(0, 8 + 260 * f_, 10))
        # rayons de soleil derrière
        an = np.arange(nr) / nr * 2 * np.pi + t * .25
        o_, L_ = V(0, 7, 1.0), 9.0
        C = np.stack([np.stack([.5 * np.cos(an - .02), 0 * an, .5 * np.sin(an - .02)], 1), np.stack([.5 * np.cos(an + .02), 0 * an, .5 * np.sin(an + .02)], 1), np.stack([L_ * np.cos(an + .12), 0 * an, L_ * np.sin(an + .12)], 1), np.stack([L_ * np.cos(an - .12), 0 * an, L_ * np.sin(an - .12)], 1)], 1) + o_
        bouge(ry, C.reshape(-1, 3), op=np.tile([1, 1, 0, 0], nr) * (1 - .7 * s))
        # la feuille et la goutte arrivent par le haut
        e = BACK(LI(t, soif + .05, soif + .50))
        q = V(.95, .55, 5.2 - 3.15 * e + .03 * math.sin(t * 6))
        Rw = rot(0, 0, 203) @ rot(0, 24, 0)
        w.matrix_world = mat4(q + V(.28, .12, .98) - np.array(Rw @ Vector((5.9, 0, hh(5.9, 0)))), Rw)
        gm.pose(q + V(-.05, 0, 0), .50, t, 1.12, .05, tire=[(q + V(.28, .12, .98), .96, .22)], appui=2)
        u = t / d
        pose_cam(c, t, (0, (.55, -2.9, -.25), (0, 0, .62), 30), (soif - .1, (.25, -2.5, -.15), (0, 0, .66), 30), (soif + .45, (-.15, -3.3, .25), (.22, .1, .98), 30), (d, (-.20, -3.2, .25), (.22, .1, 1.0), 30))
        f.pose((-.95, .75, -.30), rot(-10, -18, 190), .8, lun=0, t=t, tete=(-12 * s, 0, -15))
        return dict(goutte=q + V(0, 0, .7), toi=p + V(0, 0, .8))
    return image


# ------------------------------------------------------------------ 8 : tu touches une goutte
def goutte(d, touche=.58, sort=1.35):
    """Sur une feuille : tu touches la goutte, ta main ressort avec une boule d'eau grosse comme ta tête, collée."""
    jardin(.42, haut=(.10, .30, 1.0), mid=(1.0, .28, .42), bas=(.42, .03, .16), amb=(.7, .8, .95))
    rendu(.42, verre=5)
    w, h = feuille(13, 9)
    w.matrix_world = mat4((-5.2, 0, 0))
    w2, _ = feuille(12, 7)
    w2.matrix_world = mat4((-1, 8, -2.5), rot(0, -15, 50))
    H = lambda x, y: h(x + 5.2, y)
    me = eau_goutte()
    G, Gm = Goutte(me, 90), Goutte(me, 56)
    r = np.random.default_rng(5)
    Pp = [(-1.9, 1.5, .22), (1.9, -1.15, .16), (2.3, 1.9, .30), (-.9, 2.3, .15), (-2.3, -.6, .12), (.9, 2.4, .12), (-1.5, -1.25, .09)]
    for x, y, q in Pp:
        o = sphere((x, y, H(x, y) + q * .55), q, me, s=28)
        o.scale = (1, 1, .8)
    b, cp, f = toi(), Cape(), Fourmi()
    c = Camera(32)
    C0 = V(.95, .15, H(.95, .15) + .70)

    def image(t):
        z = H(-.62, 0)
        a = SS(t, touche - .35, touche)                                          # il tend la main
        ti = SS(t, sort - .45, sort) * (t < sort + 9)                                # il tire
        so = SS(t, sort, sort + .10)
        le = BACK(LI(t, sort + .05, sort + .40))                                     # il leve_ la main
        x = -.66 - .30 * ti - .10 * so
        p = V(x + .22 * a * (1 - ti), 0, z + .375)
        R = rot(-12 * a * (1 - so) + 20 * ti * (1 - so), 0, -76 + 250 * 0 - 78 * SS(t, sort + .1, sort + .5))
        M0 = mat4(p, R)
        bor = C0 + V(-1.02, -.03, -.05)                                         # bord de la goutte
        main = MIX(V(.24, .10, .02), np.array(M0.inverted() @ Vector(bor + V(.14, 0, 0))), a)
        main = MIX(main, np.array(M0.inverted() @ Vector(MIX(bor, V(-.93, -.28, z + .78), ti))), ti)
        fin_ = V(.37, .12, .36)
        main = MIX(main, fin_, le)
        br = mele("debout", ((-.20, .06, .10), main, (-.10, .05, -.33), (.10, -.05, -.33)), 1)
        br = mele(br, ((-.26, .12, .30), main, (-.12, .03, -.33), (.12, -.03, -.33)), le)
        sec = .02 * math.sin(t * 30) * SS(t, sort + .9, sort + 1.1) * (1 - SS(t, d - .35, d - .2))
        b.pose(p + V(sec, 0, 0), R, 1, br, tete=(4 * (1 - le), 0, -10 * (1 - le) + 38 * le), yeux=1.05 + .45 * so, bouche=.25 + .65 * so, sourcil=so, regard=(.7 * le, -.1))
        m = np.array(mat4(p + V(sec, 0, 0), R) @ Vector(main))
        cp.pose(mat4(p, R), t, flot=(0, -.35, -1), vent=.3, long=.74)
        T_ = []
        if t < sort and a > .9:
            T_ = [(m, min(1, .25 + ti), .10 + .05 * (1 - ti))]
        rec = math.exp(-5 * max(0, t - sort)) * (t >= sort)
        G.pose(C0, 1.06, t, .92, .018 + .07 * rec + .03 * (touche < t < sort), T_)
        rb = .20 * SS(t, sort - .25, sort + .12)
        if rb < .01:
            Gm.o.hide_render = True
        else:
            Gm.o.hide_render = False
            Gm.pose(m + V(.02, -.01, .09 * le), rb, t, 1.0, .05 + .16 * rec + .04 * (abs(sec) > .001), appui=3)
        f.pose((1.15, 2.05, H(1.15, 2.05) + .30), rot(0, 0, 195), .95, tete=(0, 6 * math.sin(t * 4), 20), lun=-SS(t, sort + .2, sort + .4), regard=(-.6, -.2), t=t, bouche=.5 * SS(t, sort + .3, sort + .5))
        pose_cam(c, t, (0, (.05, -3.9, 1.55), (.18, 0, .62), 32), (touche, (-.1, -3.3, 1.25), (.0, 0, .62), 32), (sort, (-.35, -3.0, 1.05), (-.35, 0, .62), 32), (sort + .6, (-.70, -2.6, 1.0), (-.84, 0, .70), 32), (d, (-.85, -2.25, .98), (-.92, 0, .74), 32))
        c.d.dof.use_dof, c.d.dof.focus_distance, c.d.dof.aperture_fstop = True, 2.9, 1.8
        return dict(boule=m + V(0, 0, .25), goutte=C0 + V(0, 0, 1), tete=p + V(0, 0, .8))
    return image


# ------------------------------------------------------------------ 9 : l'eau colle, elle t'avale
class Bulles:
    def __init__(self, n=40, g=3):
        self.k = np.random.default_rng(g).random((n, 5))
        self.p = Points("bulles", n, uni("bulle", (.85, .97, 1), .1, emission=.5))

    def pose(self, c, t, r=.6, op=1.0):
        k = self.k
        q = (k[:, 0] + t * (.5 + .6 * k[:, 4])) % 1
        a = k[:, 1] * 6.283 + .6 * np.sin(t * 5 + k[:, 3] * 9)
        z = -.4 + 1.2 * q
        rr = r * k[:, 2] ** .5 * np.sqrt(np.clip(1 - (z / .85) ** 2, 0, 1))
        self.p.pose(np.asarray(c) + np.stack([rr * np.cos(a), rr * np.sin(a), z], 1), (.008 + .022 * k[:, 3] ** 2) * op * (z < .74))


def colle(d, avale=1.02):
    """Il secoue la main : rien à faire, l'eau colle. La grosse goutte bascule et l'avale ; il pousse de l'intérieur, la peau de l'eau se referme."""
    jardin(.34, haut=(.01, .12, .55), mid=(.02, .46, .62), bas=(.0, .10, .20), amb=(.45, .75, 1), ka=.5, ronds=.9, coul=(1, .95, .85))
    rendu(.40, verre=6)
    w, h = feuille(13, 9)
    w.matrix_world = mat4((-5.2, 0, 0))
    H = lambda x, y: h(x + 5.2, y)
    me = eau_goutte(teinte=(.35, .80, 1.0), dens=.16)
    G, Gm = Goutte(me, 100), Goutte(me, 50)
    for x, y, q in [(-1.7, 1.9, .24), (1.9, -1.0, .15), (2.0, 2.3, .30), (-2.0, -.5, .12), (.5, 2.9, .16), (-1.2, -1.15, .08)]:
        o = sphere((x, y, H(x, y) + q * .55), q, me, s=28)
        o.scale = (1, 1, .8)
    lampe((-2.4, -1.6, 3.6), 120, (.8, .95, 1), type_="AREA", cible=(-.2, 0, .6), taille=1.0)
    b, cp, B, f = toi(), Cape(), Bulles(), Fourmi()
    Cd = V(1.45, .35, 0)
    c = Camera(32)

    def image(t):
        z = H(-.3, 0)
        a = SS(t, avale - .12, avale + .28)                                      # avalé
        p0 = V(-.34, 0, z + .375)
        sec = (1 - a) * SS(t, .05, .2)
        pos_ = V(.10 * math.sin(t * 21) * sec, 0, .03 * abs(math.sin(t * 21)) * sec)
        pi_ = V(-.10 + .05 * math.sin(t * 6), .0, z + .62 + .05 * math.sin(t * 4.5))
        p = MIX(p0 + pos_, pi_, a)
        pu = a * max(0, math.sin((t - 1.62) * 7.2)) * (t > 1.62)                     # il pousse la paroi
        R = rot(-8 * a + 10 * math.sin(t * 5) * a, 8 * math.sin(t * 21) * sec + 8 * math.sin(t * 3.3) * a, 196 - 14 * a + 8 * math.sin(t * 4) * a)
        m1 = V(.34 + .04 * math.sin(t * 21), .16, .26 + .22 * math.sin(t * 21))
        mb = mele(((-.24, .10, .30), m1, (-.11, .05, -.33), (.11, -.05, -.33)), agite(((-.20 - .10 * pu, .30, .32 + .06 * pu), (.20 + .10 * pu, .30, .34), (-.13, .05, -.29), (.13, -.06, -.28)), t, 2.2, .06 * a), a)
        b.pose(p, R, .96, mb, tete=(6 * sec, 10 * math.sin(t * 21 + 1) * sec + 7 * math.sin(t * 5) * a, 20 * (1 - a)), yeux=1.3 + .2 * a, bouche=.8 * (1 - a) + .12 + .3 * pu, sourcil=1, regard=(.7 * (1 - a), -.1))
        M = mat4(p, R, .96)
        cp.pose(M, t * (1 - .6 * a), flot=(.5 * math.sin(t * 3) * a, -.35 - .2 * a, -1 + 1.3 * a), vent=.25 + .2 * a, long=.66)
        m = np.array(M @ Vector(m1))
        Gm.o.hide_render = bool(a > .5)
        st = V(.16 * math.sin(t * 21 - .7), -.02, .10 * math.cos(t * 21 - .7)) * sec
        Gm.pose(m + st * .6 + V(.02, 0, .03), .20, t, 1, .10, tire=[(m - st, .5 * sec, .3)], appui=3)
        # la grosse goutte : au bord, puis elle roule sur lui
        q = MIX(Cd + V(0, 0, H(*Cd[:2]) + .78), V(-.10, .0, z + .70), a)
        ant_ = SS(t, avale - .55, avale - .1) * (1 - a)
        r = 1.02 + .06 * a
        ti = [(MIX(q, p0 + V(0, 0, .25), .80), .75 * ant_, .30)] if ant_ > .01 else []
        if pu > .01:
            for s in (-1, 1):
                e = V(s * .55, -.80, .24)
                ti.append((q + e / np.linalg.norm(e) * r * (1 + .30 * pu), pu, .055))
        G.pose(q, r, t, .96, .02 + .07 * math.exp(-4 * max(0, t - avale - .2)) * (t > avale), ti, appui=.74)
        B.pose(q, t, .66, a)
        f.pose((1.9 - .5 * a, 2.5, H(1.5, 2.5) + .30), rot(0, 0, 165), .95, lun=-1, yeux=1.3, bouche=.8 * a, t=t, tete=(-5, 0, 10), regard=(.4, 0), ant=a)
        pose_cam(c, t, (0, (-.30, -2.7, 1.05), (-.14, 0, .72), 32), (avale - .15, (.05, -3.5, 1.15), (.15, 0, .74), 32), (avale + .4, (-.1, -3.35, 1.0), (-.08, 0, .72), 32), (d, (-.15, -2.75, .92), (-.10, 0, .74), 32))
        return dict(goutte=q + V(0, 0, 1.1), toi=p + V(0, 0, .8))
    return image


# ------------------------------------------------------------------ 10 : tu t'échappes, et tu grelottes en plein été
def parasol(c1=(.98, .10, .38), c2=(1, .78, .10)):
    """Petit parasol en papier, de ceux qu'on met dans les verres."""
    n, m = 96, 14
    a, r = np.linspace(0, 2 * np.pi, n + 1), np.linspace(0.02, 1, m)
    A, R = np.meshgrid(a, r)
    k = np.abs(((A / (2 * np.pi) * 12) % 1) - .5) * 2
    Z = -.42 * R ** 1.15 - .05 * (1 - k) * R
    ma = [uni("papier1", c1, .7, emission=.18), uni("papier2", c2, .7, emission=.18)]
    o = maillage("parasol", np.stack([R * np.cos(A), R * np.sin(A), Z], -1).reshape(-1, 3), grille(n + 1, m), ma[0], lisse=False)
    o.data.materials.append(ma[1])
    o.data.polygons.foreach_set("material_index", ((np.arange(n * (m - 1)) % n) // 8 % 2).astype(np.int32))
    b = bois("pique", (.92, .70, .36), (.75, .5, .2), 3)
    return famille("parasol_e", [o, tube([(0, 0, .14), (0, 0, -2.1)], .035, b, cotes=10), sphere((0, 0, .05), .07, uni("perle", (.03, .6, .7), .3), s=16)])


def glace():
    """Cornet de glace renversé qui fond."""
    g = Mat("glace")
    p = pos(g, 1, True)
    b = g.bruit(p, 2.2, 6, .65)
    g = g.fin(g.principe(g.melange(b, (1.0, .32, .48), (1.0, .55, .66)), .22, normale=relief_(g, b, .5, .12), Coat_Weight=.9, Coat_Roughness=.05))
    s = sphere((0, 0, 0), 1.0, g, s=72)
    co = lit_co(s)
    d = co / np.linalg.norm(co, axis=1)[:, None]
    bouge(s, co * (1 + .10 * (fbm(d[:, 0] * 2.5 + 3, d[:, 1] * 2.5 + d[:, 2] * 2, 4, 2) - .5) + .07 * np.exp(-((d[:, 2] + .35) / .12) ** 2))[:, None])
    w = Mat("gaufre")
    q = w.n("SeparateXYZ", w.attr("uvn", True), sortie=None).outputs
    l = [w.math("ABSOLUTE", w.math("SINE", w.math("MULTIPLY", w.math("ADD", q[0], w.math("MULTIPLY", q[1], k)), math.pi))) for k in (1, -1)]
    h = w.math("MINIMUM", w.plage(l[0], .0, .35), w.plage(l[1], .0, .35))
    w = w.fin(w.principe(w.melange(h, (.98, .62, .22), (.62, .27, .06)), .6, normale=relief_(w, h, -.9, .06)))
    n, m = 73, 40
    A, Z = np.meshgrid(np.linspace(0, 2 * np.pi, n), np.linspace(0, 1, m))
    r = .92 * (1 - Z) ** .96 + .02
    co_ = maillage("cornet", np.stack([r * np.cos(A), r * np.sin(A), -.15 - 2.5 * Z], -1).reshape(-1, 3), grille(n, m), w, vects=("uvn",))
    bouge(co_, uvn=np.stack([A / (2 * np.pi) * 9, Z * 9, 0 * A], -1).reshape(-1, 3))
    return famille("glace_e", [s, co_]), g


def flaque_(r, mat, g=1, ep=.05, n=90):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    k = 1 + .16 * np.sin(3 * a + g) + .10 * np.sin(5 * a + 2 * g) + .05 * np.sin(9 * a)
    return maillage("flaque", np.concatenate([np.stack([r * s * k * np.cos(a), r * s * k * np.sin(a), np.full(n, ep * math.sqrt(max(0, 1 - s ** 4)))], 1) for s in np.linspace(0.01, 1, 14)]),
                    [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(13) for j in range(n)], mat)


def echappe(d, sort=.20, froid=.95):
    """Il jaillit de la goutte, atterrit trempé… et grelotte dans sa cape, alors que la fourmi bronze à côté d'une glace qui fond."""
    jardin(.44, haut=(.02, .38, 1.0), mid=(1.0, .66, .03), bas=(.12, .28, .0), coul=(1, .84, .58), soleil_=6.2, dir_=(-.5, .5, -.6))
    rendu(.42, verre=4)
    N = Nappe(k=.6)
    G = Goutte(eau_goutte(), 84)
    b, cp, f = toi(), Cape(), Fourmi()
    ca = capsule((.02, .50, .62))
    pa = parasol()
    gl, mg = glace()
    gl.matrix_world = mat4((-2.7, 5.2, 1.5), rot(28, 62, -20), 1.75)
    fl = flaque_(2.3, mg, 2, .09)
    FC = V(1.25, 2.0, 0)
    zf = N.h(*FC[:2])
    ca.matrix_world = mat4(FC + V(0, 0, zf), None, .95)
    pa.matrix_world = mat4(FC + V(.62, .75, zf + 2.15), rot(-8, -14, 0), 1.25)
    n = 170
    r = np.random.default_rng(6)
    k, a_ = r.random((n, 4)), r.uniform(0, 6.283, n)
    me = Mat("gouttelette")
    fr = me.n("LayerWeight", .4, sortie=1)
    me = me.fin(me.n("MixShader", me.math("ADD", .25, me.math("MULTIPLY", fr, .7), borne=True), me.n("BsdfTransparent", (.8, .95, 1)), me.principe((.45, .85, 1), .02, emission=(.5, .9, 1), force=.25, Coat_Weight=1)))
    E = Points("gouttelettes", n, me)
    V_ = Fumee(36, (.92, .97, 1), .5, .6, 2.0, g=8)
    fl2 = flaque_(.62, eau_goutte("flaque_e", dens=0), 5, .035)
    c = Camera(32)
    bp, pb = V(.80, .47, .30), V(.34, .50, .86)

    def image(t):
        z = N.h(0, 0)
        q = V(-1.55, .25, z + .72)
        rec = math.exp(-5 * max(0, t - sort))
        a = np.clip((t - sort) / .42, 0, 1)
        fr_ = SS(t, froid - .25, froid)
        av = t < sort
        # trajectoire : de la goutte au sol
        x = MIX(-1.25, 0, a)
        y_ = z + .40 + (.62 * math.sin(a * math.pi) + .30 * (1 - a))
        if av:
            x, y_ = -1.45 + .2 * SS(t, 0, sort), z + .70
        sh = (.010 * math.sin(t * 95) + .006 * math.sin(t * 71)) * fr_
        p = V(x + sh, 0, y_ - .03 * math.exp(-8 * max(0, t - sort - .42)) * (a >= 1) - .035 * fr_)
        R = rot(-30 * (1 - a) + 8 * fr_, -40 * math.sin(a * math.pi), 180 - 70 * (1 - a) + 8 * fr_)
        ser = ((-.06, .17, .20), (.06, .17, .17), (-.045, .02, -.31), (.045, .02, -.31))
        mb = mele("etoile", "debout", SS(t, sort + .35, sort + .55))
        mb = mele(mb, ser, fr_)
        gen = [V(0, 0, 0), V(0, 0, 0), V(.012 * math.sin(t * 88), 0, 0), V(-.012 * math.sin(t * 88), 0, 0)]
        mb = tuple(V(*u) + w * fr_ for u, w in zip(mb, gen))
        b.pose(p, R, 1, mb, tete=(12 * fr_, 3.0 * math.sin(t * 90) * fr_, 0), yeux=1.35 - .15 * fr_, bouche=(.9 * (1 - fr_)) + fr_ * (.16 + .12 * math.sin(t * 84)), sourcil=1, regard=(-.2, .1))
        b.couleur(tuple(MIX(bp, pb, .85 * fr_)), quoi="peau")
        cp.pose(mat4(p, R), t, flot=(0, -1 + .6 * a, -.3 - .6 * a), vent=.8 * (1 - a) + .1, long=.74, serre=fr_)
        G.o.hide_render = False
        co = [(V(*p) + V(.25, 0, .15), .75 * SS(t, 0, sort), .28)] if av else []
        G.pose(q + V(-.25 * SS(t, sort, sort + .5), 0, 0), .98, t, .94, .03 + .16 * rec * (t > sort), co, appui=.76)
        g = max(0, t - sort)
        v = np.stack([(1.0 + 2.6 * k[:, 0]), 1.9 * np.cos(a_) * (.3 + k[:, 1]), 2.4 * k[:, 2] + 1.3 * np.sin(a_)], 1)
        P = q + V(.85, 0, .1) + .25 * np.stack([0 * a_, np.cos(a_), np.sin(a_)], 1) + v * g - V(0, 0, 1) * (4.4 * g * g)
        E.pose(P, (.010 + .045 * k[:, 3] ** 2) * (t > sort - .02) * (P[:, 2] > z + .02))
        fl2.matrix_world = mat4((0, 0, z + .01), None, (.05 + .95 * SS(t, sort + .4, froid + .6),) * 2 + (1,))
        m = np.array(mat4(p, R) @ Vector((0, .24, .40)))
        V_.jet(m, (-.95, -.25, -.05), t, .6, .015, .085, .5 * fr_, .18, debut=froid)
        f.pose(FC + V(-.05, .10, zf + .44), rot(62, 0, 168), .95, [(-.28, -.10, .30), (.16, -.02, .36), (-.38, .06, .02), (.38, .06, .02), (-.22, -.44, .14), (.30, -.42, .16)], tete=(48, 5 * math.sin(t * 3), 4), lun=-SS(t, froid + .55, froid + .75) * .9, regard=(-.7, -.5), t=t, bouche=.25, genou=.35)
        pf = .02 * t
        fl.matrix_world = mat4((-2.3, 4.0, N.h(-2.3, 4.0) + .02), None, (.85 + pf * 3, .7 + pf * 3, 1))
        pose_cam(c, t, (0, (-.75, -3.0, 1.0), (-.85, 0, .72), 32), (sort + .45, (-.1, -2.9, .95), (-.02, 0, .62), 32), (froid, (.05, -2.15, .85), (.05, 0, .55), 32), (froid + .5, (.15, -2.25, .9), (.08, 0, .58), 32), (d, (.28, -3.6, 1.25), (.30, 0, .80), 32))
        fo = float(np.interp(t, [0, froid, froid + .5, d], [3.0, 2.15, 2.25, 5.0]))
        c.d.dof.use_dof, c.d.dof.focus_distance, c.d.dof.aperture_fstop = True, fo, 1.5 if t < froid + .6 else 2.4
        return dict(toi=p + V(0, 0, .8), fourmi=FC + V(0, 0, 1.5), glace=(-2.5, 4.5, 3.5))
    return image


# ------------------------------------------------------------------ 11 : ta chaleur fuit de partout (caméra thermique)
def thermique(nom, chaud=1.0):
    """Couleur de caméra thermique : centre chaud, bords plus froids. Renvoie (matière, nœud Value de température)."""
    m = Mat(nom)
    v = m.n("Value", sortie=None)
    v.outputs[0].default_value = chaud
    f = m.math("SUBTRACT", 1.0, m.n("LayerWeight", .5, sortie=1))
    b = m.bruit(m.n("TexCoord", sortie=3), 5, 3)
    k = m.math("ADD", m.math("MULTIPLY", f, .42), m.math("ADD", m.math("MULTIPLY", m.math("SUBTRACT", b, .5), .22), m.math("SUBTRACT", v.outputs[0], .34)))
    c = m.rampe(k, (0, (.012, .010, .16)), (.16, (.05, .03, .62)), (.34, (.42, .01, .62)), (.52, (.95, .05, .22)), (.70, (1, .33, .01)), (.86, (1, .80, .05)), (1, (1, 1, .75)))
    return m.fin(m.n("Emission", c, 1.15)), v.outputs[0]


def chaleur(d):
    """Vu en caméra thermique : toi, minuscule, tu passes du jaune au bleu ; derrière, un humain normal reste bien chaud."""
    rendu(.25)
    m = Mat("fond_th", monde=True)
    z = m.n("SeparateXYZ", m.n("TexCoord", sortie=0), sortie=2)
    b = m.bruit(m.n("TexCoord", sortie=0), 2.2, 3)
    m.t.links.new(m.n("Background", m.melange(m.plage(m.math("ADD", z, m.math("MULTIPLY", b, .25)), -.1, .75), (.10, .015, .42), (.012, .012, .13)), 1.0), m.sortie.inputs[0])
    s = Mat("sol_th")
    p = s.n("SeparateXYZ", pos(s), sortie=None).outputs
    q = s.math("ADD", s.math("GREATER_THAN", s.math("FRACT", s.math("DIVIDE", s.math("ADD", p[0], 101.3), 2.6)), .5), s.math("GREATER_THAN", s.math("FRACT", s.math("DIVIDE", s.math("ADD", p[1], 101.3), 2.6)), .5))
    dist = s.n("VectorMath", pos(s), props={"operation": "LENGTH"}, sortie=1)
    vt = s.n("Value", sortie=None)
    c = s.melange(s.math("DIVIDE", q, 2.0), (.030, .020, .20), (.11, .03, .40))
    c = s.melange(s.math("MULTIPLY", s.plage(dist, 1.9, .2), vt.outputs[0]), c, (.80, .05, .35))
    sol(s.fin(s.n("Emission", c, 1.0)), 0, 120)
    b_, G = toi(), toi("grand")
    mt, v1 = thermique("th1")
    mg, v2 = thermique("th2")
    for q_, ma in ((b_, mt), (G, mg)):
        for o in q_.L.values():
            if o.data and hasattr(o.data, "materials"):
                o.data.materials.clear()
                o.data.materials.append(ma)
        nn = uni("oeil_th", (.01, .005, .05), .5)
        for k in ("pupilleg", "pupilled", "bouche"):
            q_.L[k].data.materials[0] = nn
    n = 150
    k = np.random.default_rng(4).random((n, 5))
    mh = Mat("chaud_pts")
    a = mh.attr("age")
    ch = mh.n("MixShader", mh.attr("op"), mh.n("BsdfTransparent"), mh.n("Emission", mh.rampe(a, (0, (1, .85, .2)), (.35, (1, .30, .02)), (.7, (.85, .03, .35)), (1, (.25, .02, .6))), 1.6))
    P = Points("chaleur", n, mh.fin(ch))
    # flèches ondulées qui partent du corps
    nf = 15
    an = np.linspace(-25, 205, nf) * np.pi / 180
    mf = Mat("fleche_th")
    mf = mf.fin(mf.n("MixShader", mf.attr("op"), mf.n("BsdfTransparent"), mf.n("Emission", mf.rampe(mf.attr("age"), (0, (1, .9, .3)), (.5, (1, .35, .02)), (1, (1, .06, .25))), 1.9)))
    ns = 16
    F = []
    for i in range(nf):
        o = maillage("fl_th", np.zeros((ns * 2 + 3, 3)), [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(ns - 1)] + [(ns * 2, ns * 2 + 1, ns * 2 + 2, ns * 2 + 2)], mf, lisse=False, attrs=("op", "age"))
        F.append(o)
    c = Camera(32)
    f = Fourmi()
    f.cache()

    def image(t):
        u = t / d
        ch_ = 1.02 - .80 * SS(t, .25, d - .15)
        v1.default_value, v2.default_value, vt.outputs[0].default_value = ch_, .96 + .02 * math.sin(t * 4), 1 - .8 * u
        sh = .010 * math.sin(t * 90)
        p0 = V(sh, 0, .36)
        b_.pose(p0, rot(6, 0, 186), 1, ((-.12, .17, .16 + .01 * math.sin(t * 80)), (.12, .17, .14), (-.06, .02, -.32), (.06, .02, -.32)), tete=(10 * u, 3 * math.sin(t * 85), 0), yeux=1.2, bouche=.2 + .1 * math.sin(t * 80), sourcil=1)
        G.pose((1.95, 6.2, 2.45), rot(0, 0, 170), 6.6, mele("debout", "mou", .3 + .2 * math.sin(t * 3)), tete=(14, 0, -12), yeux=1, bouche=.1, regard=(-.5, -.5))
        ag = (k[:, 0] + t * (.9 + .5 * k[:, 3])) % 1
        th, ph = np.arccos(1 - 1.7 * k[:, 1]), k[:, 2] * 6.283
        e = np.stack([np.sin(th) * np.cos(ph), .5 * np.sin(th) * np.sin(ph), np.cos(th)], 1)
        src = V(0, 0, .40) + e * np.array([.20, .15, .42])
        q_ = src + e * (ag * 1.15)[:, None] + np.stack([.06 * np.sin(ag * 9 + k[:, 4] * 9), 0 * ag, .25 * ag ** 2], 1)
        q_[:, 2] = np.maximum(q_[:, 2], .03)
        P.pose(q_, (.014 + .034 * k[:, 3]) * (1 - .5 * ag), op=np.clip(ag * 8, 0, 1) * (1 - ag) * .9 * (1 - .55 * u), age=ag)
        for i, o in enumerate(F):
            e_ = V(math.cos(an[i]), 0, math.sin(an[i]))
            w_ = np.cross(e_, [0, 1, 0])
            g = (t * 1.35 + i * .382) % 1
            s0 = .30 + .18 * abs(e_[2]) + .62 * g
            s_ = np.linspace(0, 1, ns)
            L = .34
            x = s0 + L * s_
            o_ = .030 * np.sin(s_ * 9 - t * 14 + i)
            C_ = V(0, -.25, .42) + e_ * x[:, None] + w_ * o_[:, None]
            la = .022 * (.35 + .65 * s_)
            A = np.stack([C_ - w_ * la[:, None], C_ + w_ * la[:, None]], 1).reshape(-1, 3)
            t_ = C_[-1]
            A = np.concatenate([A, [t_ - w_ * .065, t_ + w_ * .065, t_ + e_ * .13]])
            A[:, 2] = np.maximum(A[:, 2], .02)
            op = float(np.clip(g * 6, 0, 1) * np.clip((1 - g) * 3, 0, 1)) * (1 - .45 * u)
            bouge(o, A, op=np.full(len(A), op), age=np.full(len(A), g))
        pose_cam(c, t, (0, (-.25, -3.3, .95), (.06, 0, .62), 32), (d, (.20, -2.85, .9), (.05, 0, .62), 32))
        return dict(toi=(0, 0, 1.1), grand=(1.9, 6.2, 5.0))
    return image


# ------------------------------------------------------------------ 12 : manger sans arrêt
def manger(d):
    """Il creuse un tunnel dans une fraise géante, comme un pivert ; son ventre gonfle, les morceaux volent."""
    jardin(.40, haut=(.0, .45, .85), mid=(.10, .78, .62), bas=(.0, .26, .22))
    N = Nappe(k=.6, c=(.95, .55, .01))
    fr = Fraise(230)
    M = mat4((2.15, 1.35, 1.92), rot(-16, 24, 0) @ rot(0, 0, 40), 2.25)
    fr.e.matrix_world = M
    Mi = M.inverted()
    b, cp, f = toi(), Cape(), Fourmi()
    f2 = Fraise(90)
    f2.e.matrix_world = mat4((-4.8, 8.5, 2.2), rot(75, 0, 30), 2.5)
    z = N.h(-.3, 0)
    # bouchées : de la surface vers le cœur
    P0, dir_ = V(.50, .32, z + .78), V(.78, .55, .02)
    T_ = [.04, .24, .42, .62, .80, .98, 1.16, 1.34, 1.52, 1.70]
    r = np.random.default_rng(3)
    B = []
    for i, t0 in enumerate(T_):
        a = i * 2.4
        q = P0 + dir_ * (.06 + .085 * i) + V(-math.sin(a) * .12, math.cos(a) * .10, .30 * math.sin(a * 1.0) * (.5 + .05 * i)) * min(1, i / 2)
        B.append((t0, np.array(Mi @ Vector(q)), (.34 + .05 * (i % 3) + .012 * i) / 2.25))
    n = 120
    k = r.random((n, 5))
    vc = uni("chair", (1.0, .30, .22), .35, Coat_Weight=.6)
    E = Eclats(n, vc, "bloc", g=5)
    J = Points("jus", 90, uni("jus", (.95, .04, .05), .1, Coat_Weight=1))
    jk = r.random((90, 5))
    c = Camera(32)

    def image(t):
        fr.croque([(ce, ra * SS(t, t0 - .03, t0 + .05)) for t0, ce, ra in B])
        av = .10 * LI(t, 0, d)
        ph = ((t + .02) / .185) % 1
        ho = math.cos(ph * 6.283)                                              # coup de tête
        go = .48 * SS(t, .2, d)
        p = V(-.02 + av, -.10 + av * .6, z + .375)
        R = rot(-9 - 9 * ho, 0, -58)
        b.pose(p, R, 1, ((-.12, .30, .34 + .05 * ho), (.14, .30, .30 - .05 * ho), (-.10, -.12, -.33), (.11, .08, -.33)), tete=(6 + 15 * ho, 6 * math.sin(t * 17), 0), bouche=.35 + .65 * max(0, -ho), yeux=.9 + .2 * ho, sourcil=-.7, gonfle=go)
        cp.pose(mat4(p, R), t, flot=(.2, -.5, -.8), vent=.4, long=.66)
        C0 = P0 + dir_ * .2
        ag = (k[:, 0] + t / .55) % 1
        v = np.stack([-1.6 * (.3 + k[:, 1]), -1.5 * (k[:, 2] - .15), 2.6 * k[:, 3] + .3], 1)
        q = C0 + V(-.25, -.25, 0) + v * (ag * .75)[:, None] - V(0, 0, 1) * (3.6 * (ag * .75) ** 2)[:, None]
        E.pose(q, ag * 9 + k[:, 4] * 9, (.025 + .07 * k[:, 4] ** 2) * (q[:, 2] > z) * np.clip(ag * 12, 0, 1))
        ag = (jk[:, 0] + t / .5) % 1
        v = np.stack([-1.9 * (.2 + jk[:, 1]), -1.8 * (jk[:, 2] - .2), 2.8 * jk[:, 3]], 1)
        q = C0 + V(-.2, -.2, 0) + v * (ag * .6)[:, None] - V(0, 0, 1) * (3.6 * (ag * .6) ** 2)[:, None]
        J.pose(q, (.008 + .022 * jk[:, 4] ** 2) * (q[:, 2] > z))
        zf = N.h(-1.0, 1.5)
        f.pose((-.98, 1.15, zf + .30), rot(0, 0, -150), .9, lun=-.9, regard=(.6, .1), yeux=1.2, t=t, tete=(0, 0, 25), bouche=.2)
        pose_cam(c, t, (0, (-.45, -3.1, 1.15), (.18, 0, .74), 32), (d, (-.85, -2.65, 1.0), (.14, 0, .68), 32))
        c.d.dof.use_dof, c.d.dof.focus_distance, c.d.dof.aperture_fstop = True, 2.9, 1.8
        return dict(toi=p + V(0, 0, .8), fraise=(1.6, 0, 2.6))
    return image


# ------------------------------------------------------------------ 13 : la musaraigne
def poils(o, n, L, mat, g=1, large=.018, sens=(0, -1, 0), couche_=.75, sauf=None):
    """Fourrure : des lames courbes plantées sur un objet (dans son repère). Attribut « c » : teinte 0..1."""
    me = o.data
    co = lit_co(o)
    F = np.array([p.vertices[:] for p in me.polygons if len(p.vertices) == 4])
    a, b_, c_, d_ = (co[F[:, i]] for i in range(4))
    nr = np.cross(c_ - a, d_ - b_)
    ar = np.linalg.norm(nr, axis=1)
    nr /= ar[:, None] + 1e-12
    r = np.random.default_rng(g)
    i = r.choice(len(F), n, p=ar / ar.sum())
    u, v = r.random((2, n, 1))
    P = (a[i] * (1 - u) + b_[i] * u) * (1 - v) + (d_[i] * (1 - u) + c_[i] * u) * v
    N_ = nr[i]
    if np.mean((P - co.mean(0)) * N_) < 0:
        N_ = -N_
    if sauf is not None:
        m = ~sauf(P)
        P, N_ = P[m], N_[m]
    n = len(P)
    s = np.asarray(sens, float)
    s = s - N_ * (N_ @ s)[:, None]
    s /= np.linalg.norm(s, axis=1)[:, None] + 1e-6
    s = s + r.normal(0, .22, (n, 3))
    l = L * r.uniform(.6, 1.25, (n, 1))
    lat = np.cross(s, N_)
    lat /= np.linalg.norm(lat, axis=1)[:, None] + 1e-9
    w = large * r.uniform(.6, 1.2, (n, 1))
    Q = []
    for q, e in ((0, 1), (.4, .8), (.75, .5), (1, .06)):
        m = P + N_ * l * (1 - couche_) * q * 1.3 + s * l * couche_ * q ** 1.4
        Q += [m - lat * w * e, m + lat * w * e]
    co2 = np.stack(Q, 1).reshape(-1, 3)
    f = np.array([(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)])
    h = maillage("poils", co2, (f[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 4), mat, attrs=("c", "h"))
    bouge(h, c=np.repeat(r.random(n), 8), h=np.tile([0, 0, .4, .4, .75, .75, 1, 1], n))
    h.parent = o.parent
    return h


class Musaraigne:
    """Musaraigne étrusque jouet : museau pointu, grandes oreilles rondes, toute en poils. Corps le long de +y, 4 de long, sol à z = 0."""

    def __init__(self, n=26000):
        mp = Mat("pelage")
        z = mp.n("SeparateXYZ", mp.n("TexCoord", sortie=3), sortie=2)
        c = mp.melange(mp.attr("c"), (.20, .095, .045), (.42, .22, .10))
        c = mp.melange(mp.math("MULTIPLY", mp.attr("h"), .6), c, (.72, .46, .26))
        c = mp.melange(mp.plage(z, .62, .25), c, (.80, .68, .55))
        mp = mp.fin(mp.principe(c, .6, spec=.25, Sheen_Weight=.3))
        pe = uni("dessous", (.26, .13, .07), .9)
        ro, no, bl = uni("rose_m", (.95, .42, .40), .4, Coat_Weight=.3, Subsurface_Weight=.2, Subsurface_Radius=(.05, .02, .01)), uni("oeil_m", (.008, .005, .006), .04, Coat_Weight=1), uni("blanc_m", (.97, .97, .95), .12)
        self.e, self.c, self.t = (lier(bpy.data.objects.new(k, None)) for k in ("mus", "mus_c", "mus_t"))
        self.c.parent, self.t.parent = self.e, self.c
        co = fuseau([(0, -1.55, .55), (0, -1.0, .78), (0, -.1, .86), (0, .75, .80), (0, 1.25, .80)], [.42, .74, .80, .62, .44], [.40, .66, .72, .58, .42], pe, haut=(0, 0, 1), n=70, cotes=48)
        co.parent = self.c
        te = fuseau([(0, -.25, .0), (0, .15, .04), (0, .55, .0), (0, .98, -.10), (0, 1.30, -.13)], [.40, .50, .42, .20, .10], [.38, .47, .38, .18, .09], pe, haut=(0, 0, 1), n=60, cotes=40)
        te.parent = self.t
        poils(co, n, .30, mp, 1, .020).parent = self.c
        poils(te, n // 2, .19, mp, 2, .014, sauf=lambda P: (P[:, 1] > 1.18) | ((np.abs(np.abs(P[:, 0]) - .30) < .13) & (np.abs(P[:, 1] - .58) < .14) & (P[:, 2] > .02))).parent = self.t
        L = [sphere((0, 1.38, -.13), .125, ro, s=28)]
        for s in (-1, 1):
            o = sphere((s * .305, .60, .17), .150, bl, s=32)
            p = sphere((s * .345, .705, .19), .085, no, s=24)
            q = sphere((s * .36, .775, .235), .022, bl, s=12)
            L += [o, p, q]
            e = sphere((0, 0, 0), .34, ro, s=40)
            e.scale = (1, .16, 1)
            e.location, e.rotation_euler = (s * .40, .04, .48), (.25, s * .35, -s * .35)
            e2 = sphere((0, 0, 0), .385, pe, s=40)
            e2.scale = (1, .14, 1)
            e2.location, e2.rotation_euler = (s * .40, -.005, .48), (.25, s * .35, -s * .35)
            L += [e, e2]
            for i in range(5):
                L.append(tube([(s * .10, 1.18, -.14), (s * (.35 + .03 * i), 1.20 - .05 * i, -.02 - .07 * i + .05), (s * (.70 + .03 * i), 1.08 - .10 * i, .04 - .13 * i)], [.007, .006, .002], uni("moust", (.10, .06, .04), .5), cotes=5))
        self.yo = [o for o in L if o.data.materials[0] in (bl, no) and o.name.startswith("sphere")]
        self.bou = sphere((0, 1.08, -.30), .085, uni("bouche_m", (.35, .03, .05), .5), s=24)
        L.append(self.bou)
        for o in L:
            o.parent = self.t
        self.pau = []
        for s in (-1, 1):                                                      # paupières
            o = sphere((s * .305, .60, .17), .162, pe, s=32)
            o.parent = self.t
            self.pau.append(o)
        self.P = []
        for s, y in ((-1, .85), (1, .85), (-1, -1.05), (1, -1.05)):
            g = lier(bpy.data.objects.new("patte_m", None))
            G = [fuseau([(0, 0, .42), (0, .02, .20), (0, .04, .07)], [.13, .09, .07], [.13, .09, .07], ro, haut=(0, 1, 0), n=16, cotes=16)]
            for i in range(4):
                G.append(fuseau([(0, .03, .06), ((i - 1.5) * .075, .17, .05), ((i - 1.5) * .11, .29, .025)], [.05, .042, .02], [.045, .038, .018], ro, haut=(0, 0, 1), n=12, cotes=12))
            for o in G:
                o.parent = g
            g.parent, g.location = self.e, (s * (.46 if y > 0 else .55), y, 0)
            self.P.append(g)
        self.q = tube([(0, 0, 0)] * 2 + [(0, 1, 0)] * 22, .1, ro, cotes=12)
        self.q.parent = self.c
        poils(co, 1, .1, mp).hide_render = True

    def pose(self, M, t, faible=0.0, tete=(0, 0, 0), renifle=1.0, yeux=1.0, bouche=.3):
        """faible 0..1 : le corps s'affaisse jusqu'au sol, la tête aussi."""
        self.e.matrix_world = M
        bx = .035 * math.sin(t * 24) * renifle * (1 - faible)
        r_ = .025 * math.sin(t * 9)
        self.c.matrix_local = mat4((0, 0, -.40 * faible + bx * .5), rot(0, 3 * math.sin(t * 7) * (1 - faible), 0), (1 + .10 * faible + r_ * .4, 1, 1 - .14 * faible + r_))
        self.t.matrix_local = mat4((0, 1.20, .88 - .18 * faible), rot(-tete[0], tete[1], tete[2]) @ rot(3.5 * math.sin(t * 31) * renifle, 0, 2.5 * math.sin(t * 23) * renifle))
        for s, o in zip((-1, 1), self.pau):
            f = 1 - yeux
            o.scale = (1.0, 1.02, 1.0) if f > .02 else (.001,) * 3
            o.location = (s * .303, .600 - .05 * (1 - f) * 1.6, .17 + .30 * (1 - f) * (1 if f > .02 else 0))
        self.bou.scale = (1, .8, .3 + .9 * bouche)
        for s, g in zip((-1, 1, -1, 1), self.P):
            g.rotation_euler = (0, 0, -s * 40 * faible * math.pi / 180)
            g.scale = (1, 1, 1 - .55 * faible)
        u = np.linspace(0, 1, 24)
        C = np.stack([.45 * np.sin(u * 3 + t * 2.4 * (1 - faible)) * u, -1.60 - 1.9 * u, .52 - .30 * np.sin(u * 1.6) + .10 * np.sin(u * 5 + t * 3) * u * (1 - faible) + .15 * faible], 1)
        T_ = np.gradient(C, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        U = np.cross(T_, [0, 0, 1.0])
        U /= np.linalg.norm(U, axis=1)[:, None]
        W = np.cross(T_, U)
        an = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        ra = (.085 * (1 - .75 * u))[:, None, None]
        bouge(self.q, (C[:, None] + ra * (np.cos(an)[None, :, None] * U[:, None] + np.sin(an)[None, :, None] * W[:, None])).reshape(-1, 3))


def montre():
    """Montre à gousset : cadran face à −y, rayon 1. Renvoie (groupe, grande aiguille, petite aiguille)."""
    or_, cr, no = metal("or_m", (1.0, .66, .20), .18, 0, .1), uni("cadran", (.97, .94, .84), .35, emission=.12), uni("aig", (.02, .03, .12), .3)
    L = []
    o = revolution([(0, -.14), (.90, -.14), (1.04, -.06), (1.06, .0), (1.04, .08), (.96, .12), (.92, .08), (.90, .04), (0, .04)], or_, cotes=80)
    L.append(o)
    o = revolution([(0, .045), (.90, .045)], cr, cotes=80)
    L.append(o)
    for i in range(60):
        a = i / 60 * 2 * np.pi
        l, w = (.16, .030) if i % 15 == 0 else (.11, .022) if i % 5 == 0 else (.045, .008)
        b = boite(((.84 - l / 2) * math.sin(a), (.84 - l / 2) * math.cos(a), .052), (w, l, .01), no)
        b.rotation_euler = (0, 0, -a)
        L.append(b)
    L += [revolution([(0, 0), (.10, 0), (.10, .14), (0, .14)], or_, cotes=24), rond(.17, .035, or_)]
    L[-2].matrix_world = mat4((0, 1.05, 0), rot(-90, 0, 0))
    L[-1].location = (0, 1.34, 0)
    G, P = [], []
    for l, w, zz in ((.74, .030, .075), (.50, .050, .065)):
        h = lier(bpy.data.objects.new("aiguille", None))
        k = fuseau([(0, -.12, zz), (0, .1, zz), (0, l * .75, zz), (0, l, zz)], [w * .7, w, w * .9, .004], .010, no, haut=(0, 0, 1), n=12, cotes=10)
        k.parent = h
        G.append(h)
    L.append(sphere((0, 0, .08), .05, or_, s=20))
    for h in G:
        L.append(h)
    e0 = famille("montre0", L)
    e0.rotation_euler = (math.pi / 2, 0, 0)
    e = famille("montre", [e0])
    return e, G


def musaraigne(d, meurt=1.05):
    """Une boule de poils affamée devant une capsule vide ; la montre tourne de quatre heures ; elle s'écroule de fatigue."""
    jardin(.40, haut=(.02, .20, .95), mid=(.95, .34, .03), bas=(.20, .22, .0), coul=(1, .86, .62))
    N = Nappe(k=.5, c=(.03, .22, .72))
    m = Musaraigne()
    mo, (ga, pa_) = montre()
    mo.matrix_world = mat4((2.5, 5.4, 3.05), rot(-6, 0, -14), 2.75)
    b, cp = toi(), Cape()
    ca = capsule((.95, .55, .02))
    ca.matrix_world = mat4((1.0, -.55, N.h(1, -.55)), None, .80)
    r = np.random.default_rng(3)
    mi = caillou(uni("pain", (.93, .62, .26), .9), 3, 1, 16)
    semis("miettes", mi, [(1.15, -.45, .12), (.8, -.75, .11), (1.9, -1.0, .03), (.1, -1.5, .03)], [.05, .035, .06, .05], [1, 2, 3, 4])
    f = Fourmi()
    c = Camera(30)

    def image(t):
        fa = SS(t, meurt + .10, meurt + .55) * .45 + SS(t, 2.15, 2.42) * .55
        h = 9.0 + 4.0 * SS(t, meurt + .15, 2.25) + .02 * t
        ga.rotation_euler, pa_.rotation_euler = (0, 0, -h % 1 * 2 * math.pi), (0, 0, -h / 12 * 2 * math.pi)
        ga.rotation_euler = (0, 0, -(h % 1) * 2 * math.pi)
        lo = 1 - fa
        cho = .06 * math.exp(-9 * max(0, t - 2.40)) * math.sin((t - 2.40) * 40) * (t > 2.40)
        m.pose(mat4((-.35, 2.45, .02 + cho), rot(0, 0, 180 + 26), 1.18), t, faible=fa, tete=(8 * math.sin(t * 5) * lo + 10 * lo - 6 * fa, 9 * fa, -18 * lo * math.cos(t * 2.2)), renifle=lo, yeux=1 if t < meurt + .3 else float(np.interp(t, [meurt + .3, meurt + .7, 2.1, 2.3], [1, .52, .48, .0])), bouche=.2 + .5 * fa)
        z = N.h(1.55, .2)
        s = SS(t, 2.35, 2.5)
        p = V(1.42, .15, z + .375 + .05 * abs(math.sin(t * 6)) * (t < .6) + .06 * math.sin(s * 3.14))
        R = rot(0, 0, 180 - 52 + 40 * SS(t, 2.3, 2.6))
        b.pose(p, R, 1, mele(((-.26, .12, .30), (.24, .14, .36), (-.09, 0, -.33), (.09, 0, -.33)), "joues", SS(t, 2.2, 2.45)), tete=(-14 * (1 - s), 0, 20 * (1 - s)), yeux=1.3, bouche=.3 + .5 * SS(t, 2.2, 2.45), sourcil=1, regard=(.2, .5 * (1 - s)))
        cp.pose(mat4(p, R), t, flot=(0, -.35, -1), vent=.25, long=.72)
        f.pose((-1.55, -.55, N.h(-1.55, -.55) + .30), rot(0, 0, 155), .9, lun=-SS(t, 2.3, 2.5), yeux=1.2, t=t, tete=(-10, 0, -25), ant=.2, regard=(-.2, .5))
        pose_cam(c, t, (0, (.45, -4.6, 1.55), (.25, 1, 1.25), 30), (meurt, (.35, -5.0, 1.70), (.35, 1, 1.55), 30), (d, (.0, -5.4, 1.75), (.35, 1, 1.45), 30))
        c.d.dof.use_dof, c.d.dof.focus_distance, c.d.dof.aperture_fstop = True, 6.2, 2.0
        return dict(mus=(-.6, 2, 2.6), montre=(2.4, 5.2, 5.0))
    return image


# ------------------------------------------------------------------ 14 : mille fois plus léger
def moule(b):
    """Le personnage posé, en un seul maillage léger (pour en semer mille)."""
    from arret import fusion
    bpy.context.view_layer.update()
    L = []
    for o in b.L.values():
        if o.type != "MESH" or o.hide_render:
            continue
        M = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = M
        if len(o.data.polygons) > 60:
            k = o.modifiers.new("dec", "DECIMATE")
            k.ratio = .22
        L.append(o)
    bpy.context.view_layer.update()
    return couche(fusion(L, "mini"))


def balance():
    """Balance à plateaux en laiton. Renvoie (fléau, [plateau gauche, droit]) ; pose par matrices."""
    la = metal("laiton_b", (1.0, .62, .18), .2, 0, .15)
    ro = peinture("socle_b", (.85, .03, .10), .3)
    revolution([(0, 0), (1.25, 0), (1.25, .10), (1.05, .18), (.55, .26), (.20, .38), (.11, .7), (.09, 2.0), (.13, 3.0), (.10, 3.9), (.17, 4.05), (.10, 4.2), (0, 4.25)], la, cotes=56)
    revolution([(0, -.01), (1.45, -.01), (1.45, .07), (0, .07)], ro, cotes=56)
    fl = famille("fleau", [fuseau([(-2.0, 0, .06), (-1.0, 0, .0), (0, 0, .10), (1.0, 0, .0), (2.0, 0, .06)], [.05, .09, .12, .09, .05], [.05, .10, .16, .10, .05], la, n=50, cotes=18), sphere((0, -.14, .08), .13, ro, s=24), sphere((-2, 0, .06), .085, la, s=20), sphere((2, 0, .06), .085, la, s=20), fuseau([(0, -.05, .1), (0, -.05, .7), (0, -.05, 1.0)], [.03, .025, .005], .02, ro, haut=(0, 1, 0), n=12, cotes=10)])
    PL = []
    for _ in range(2):
        L = [revolution([(0, -.20), (.5, -.19), (.95, -.10), (1.16, .04), (1.20, .05), (1.16, .01), (.95, -.14), (.5, -.235), (0, -.245)], la, cotes=64)]
        for i in range(3):
            a = i / 3 * 6.283 + .52
            L.append(tube([(1.16 * math.cos(a), 1.16 * math.sin(a), .04), (0, 0, 2.25)], .016, la, cotes=6))
        PL.append(famille("plateau", L))
    return fl, PL


def mille(d, pluie=.42, egal=1.22):
    """D'un côté la musaraigne, de l'autre toi : tu ne pèses rien. Il pleut des toi… il en faut mille pour l'équilibre."""
    rendu(.40)
    studio(haut=(.01, .22, .30), bas=(.00, .12, .20), amb=(.8, .95, 1), force=.5, lueur=(.55, .62, .18), centre=(0, 1, .25), large=1.5)
    soleil((-.45, .65, -.6), 4.2, (1, .94, .84), .05)
    soleil((.7, -.3, -.1), 1.8, (.35, .85, 1), .3)
    lampe((0, -4, 5.5), 220, (1, .95, .9), type_="AREA", cible=(0, 0, 2), taille=3)
    sol(uni("sol_t", (.01, .26, .32), .22, Coat_Weight=.4), 0, 80)
    fl, PL = balance()
    m = Musaraigne(9000)
    v = toi("v")
    v.pose((0, 0, .36), rot(), 1, "debout", bouche=.6, yeux=1.3)
    md = moule(v)
    b, cp = toi(), Cape()
    f = Fourmi()
    n = 1000
    r = np.random.default_rng(9)
    # un tas en dôme : rangs serrés
    a, q = r.uniform(0, 6.283, n), r.random(n) ** .5
    R_ = .98
    hz_ = .62 * (1 - (q * .97) ** 2.2)
    fr = r.random(n)
    P = np.stack([R_ * q * np.cos(a), R_ * q * np.sin(a), -.16 + .12 * q ** 2 + hz_ * fr], 1)
    ordre = np.argsort(np.argsort(P[:, 2] + .15 * r.random(n))) / n
    Ro = np.stack([r.normal(0, .9, n), r.normal(0, .9, n), r.uniform(0, 6.283, n)], 1).astype(np.float32)
    s = semis("mille", md, P, np.full(n, .19), a)
    pe = s.data.attributes["penche"]
    c = Camera(32)

    def image(t):
        k = SS(t, pluie + .05, egal) 
        inc = MIX(-17, 0, k) + 3.0 * math.exp(-4 * max(0, t - egal)) * math.sin((t - egal) * 13) * (t > egal) + .8 * math.sin(t * 5) * (t < pluie)
        Rf = rot(0, inc, 0)
        ce = V(0, 0, 4.1)
        fl.matrix_world = mat4(ce, Rf)
        C = []
        for s_, o in zip((-1, 1), PL):
            at = np.array(mat4(ce, Rf) @ Vector((s_ * 2.0, 0, .0)))
            ba = .04 * math.sin(t * 4 + s_)
            o.matrix_world = mat4(at + V(ba, 0, -2.25), rot(0, -ba * 20, 0))
            C.append(at + V(ba, 0, -2.25))
        m.pose(mat4(C[0] + V(.05, 0, -.20), rot(0, 0, 180 - 48), .46), t, tete=(0, 0, -20 + 25 * SS(t, .5, .9)), yeux=1, renifle=1)
        ta = pluie + ordre * (egal - pluie) * .96
        g = np.clip((t - ta + .34) / .34, 0, 1)
        W = C[1] + P
        W[:, 2] += 4.2 * (1 - g ** 1.8)
        vis = (t > ta - .34).astype(np.float32)
        s.data.vertices.foreach_set("co", W.astype(np.float32).ravel())
        s.data.attributes["ech"].data.foreach_set("value", (.19 * vis).astype(np.float32))
        pe.data.foreach_set("vector", (Ro + (1 - g[:, None]) * np.array([5, 3, 0])).astype(np.float32).ravel())
        s.data.update()
        h = .70 * SS(t, pluie, egal)
        kb = .42
        p = C[1] + V(0, -.15, -.19 + .36 * kb + h * 1.0)
        b.pose(p, rot(0, 6 * math.sin(t * 7), 180), kb, mele("debout", "victoire", SS(t, .15, .35) * (.6 + .4 * math.sin(t * 9))), yeux=1.2, bouche=.5 + .3 * SS(t, pluie, pluie + .2), regard=(.3, .6 * SS(t, pluie, pluie + .2)), tete=(-14 * SS(t, pluie - .1, pluie + .1) * (1 - SS(t, egal - .2, egal)), 0, 0))
        cp.pose(mat4(p, rot(0, 6 * math.sin(t * 7), 180), kb), t, flot=(.3, -.4, -1), vent=.3, long=.7)
        f.pose(ce + V(0, -.05, .48), rot(0, 0, 185), .85, lun=0, t=t, tete=(8, 0, 20 * math.sin(t * 3)), pattes=[(-.30, .30, -.26), (.30, .30, -.26), (-.34, .0, -.26), (.34, .0, -.26), (-.3, -.3, -.26), (.3, -.3, -.26)])
        pose_cam(c, t, (0, (.35, -8.4, 2.9), (0, 0, 2.35), 32), (pluie, (.30, -8.3, 2.9), (0, 0, 2.35), 32), (d, (-.25, -7.6, 2.75), (.02, 0, 2.25), 32))
        return dict(tas=C[1] + V(0, 0, .9), mus=C[0] + V(0, 0, 1))
    return image


ORDRE = dict(chute=1, releve=(2, -.30), taille=3, air=4, riz=5, fond=7, heros=8, goutte=10, colle=11, echappe=13, chaleur=15, manger=16, musaraigne=17, mille=18, alors=19, cire=21, podium=22, grandit=23, effondre=24)

SCENES = {k: globals().get(k) for k in ORDRE}
