"""Le pilote aspiré dehors (1990). Nez de l'avion vers −x, ventre −z, côté du commandant : −y (vers la caméra).
Personnages jouets anonymes ; avion de ligne imaginaire, sans marque."""
from decor import *
from kola import lit_co, ouvrier
from avion import Filantes, base_aerienne
from scipy.interpolate import PchipInterpolator as Pc

# profil du fuselage (x positif vers l'avant ici, retourné à la fin) : haut, bas, demi-largeur
_X = [-7.2, -6.0, -4.4, -3.0, 4.4, 5.25, 5.42, 6.02, 6.4, 6.75, 6.95, 7.02]
_H = [.52, .74, .95, 1.0, 1.0, .985, .955, .50, .32, .10, -.10, -.22]
_B = [.20, -.30, -.84, -1.0, -1.0, -.96, -.94, -.84, -.72, -.55, -.38, -.24]
_W = [.10, .42, .88, 1.0, 1.0, .93, .90, .70, .53, .34, .18, .01]
HT, BA, LA_ = Pc(_X, _H), Pc(_X, _B), Pc(_X, _W)
K = .98                                                                       # taille des personnages
HAN = V(-5.72, -.30, .78)                                                     # bassin du commandant, dans le trou


def surf(x, a, dr=0.0):
    """Point de la peau : x vers l'avant (positif), a : angle en degrés (90 = toit, 180 = côté commandant)."""
    a = np.radians(a)
    t, b, w = HT(x), BA(x), LA_(x)
    c = (t + b) / 2 * np.clip((x - 4.4) / 2.6, 0, 1) if np.ndim(x) else (t + b) / 2 * max(0, min(1, (x - 4.4) / 2.6))
    h = np.where(np.sin(a) >= 0, t - c, c - b)
    return np.stack([-x * np.ones_like(a), (w + dr) * np.cos(a), c + (h + dr) * np.sin(a)], -1)


def peau(x0, x1, a0, a1, mat, nx=80, na=120, dr=0.0, nom="peau", ep=0.0):
    X, A = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(a0, a1, na), indexing="ij")
    o = maillage(nom, surf(X, A, dr).reshape(-1, 3), grille(na, nx), mat)
    if ep:
        s = o.modifiers.new("e", "SOLIDIFY")
        s.thickness, s.offset = ep, 0
    return o


PANS = {"cap": (97, 133), "cot": (139, 166), "cop": (47, 83), "cod": (14, 41)}


def mat_livree():
    """Blanc, ventre gris, bande turquoise et filet orange ; lignes de tôles."""
    m = Mat("livree")
    p = pos(m, 1, True)
    z = m.n("SeparateXYZ", p, sortie=2)
    x = m.n("SeparateXYZ", p, sortie=0)
    b = m.bruit(p, 1.2, 6, .6)
    c = m.melange(m.plage(z, -.42, -.40), (.55, .58, .62), (.93, .94, .95))
    h = m.math("ADD", z, m.math("MULTIPLY", m.plage(x, 2.0, 7.0), -.9))
    c = m.melange(m.math("MULTIPLY", m.plage(h, -.36, -.345), m.plage(h, -.03, -.045)), c, (.0, .30, .38))
    c = m.melange(m.math("MULTIPLY", m.plage(h, -.43, -.42), m.plage(h, -.37, -.38)), c, (1, .33, .03))
    br = m.n("TexBrick", m.n("Mapping", p, Scale=(1, 1, 1)), (1, 1, 1), (.9, .9, .9), (0, 0, 0), 1.0, .006, .2, 0.0, 1.3, .9, sortie=None)
    c = m.melange(m.math("MULTIPLY", br.outputs[1], .30), c, (.2, .22, .25))
    c = m.melange(m.math("MULTIPLY", m.plage(b, .5, .75), .10), c, (.5, .5, .5))
    return m.fin(m.principe(c, .28, .0, Coat_Weight=.5, Coat_Roughness=.1))


class Ligne:
    """L'avion de ligne complet : deux réacteurs à l'arrière, queue en T. ouvert : la vitre du commandant manque."""

    def __init__(self, ouvert=True, roues=False, vitres=True, nom="ligne", coupe=False):
        e = self.e = lier(bpy.data.objects.new(nom, None))
        L = self.L = []
        self.m = m = mat_livree()
        vi = self.vi = uni("vitre_l", (.02, .05, .08), .05, .2, Coat_Weight=1)
        nr = self.nr = uni("trou_l", (.004, .004, .006), .9)
        jo = self.jo = uni("joint_l", (.10, .11, .13), .5)
        if not coupe:
            L += [peau(-7.2, 4.4, -90, 270, m, 90, 97), peau(4.4, 7.02, -90, 270, m, 110, 145)]
            L.append(sphere((7.2, 0, .36), .17, metal("apu", (.4, .4, .42), .3), s=20))
            for i in range(22):                                                # hublots
                x = 3.5 - i * .36
                for a in (174, 6):
                    q = surf(np.array([x]), np.array([float(a)]), .006)[0]
                    o = sphere(tuple(q), .085, vi, s=20)
                    o.scale = (.75, .12, 1.15)
                    L.append(o)
            for s in (-1, 1):
                # aile en flèche
                ys = np.linspace(.7, 7.2, 40)
                av, ar = np.interp(ys, [.7, 7.2], [1.7, -2.6]), np.interp(ys, [.7, 2.6, 7.2], [-1.9, -2.1, -3.5])
                ep = np.interp(ys, [.7, 7.2], [.20, .05])
                q = np.linspace(0, 1, 24)
                qq = np.concatenate([q, q[::-1][1:]])
                sg = np.concatenate([np.ones(24), -np.ones(23) * .5])
                pr = np.sqrt(qq) * (1 - qq) * 2.4
                xs = av[:, None] + (ar - av)[:, None] * qq[None]
                co = np.stack([-xs, s * ys[:, None] * np.ones_like(xs), -.62 + .085 * (ys[:, None] - .7) + sg[None] * pr[None] * ep[:, None]], -1)
                L.append(maillage("aile", co.reshape(-1, 3), grille(47, 40), self.gris()))
                # réacteur arrière
                r = revolution([(.20, 4.95), (.30, 4.7), (.40, 4.2), (.42, 3.4), (.36, 3.02), (.33, 3.02), (.33, 3.5), (.0, 3.5)], m, cotes=56)
                r.rotation_euler, r.location = (0, math.pi / 2, 0), (0, s * 1.42, .42)
                L.append(r)
                L.append(boite((4.0, s * 1.05, .40), (1.2, .5, .10), m, biseau=.03))
                f = revolution([(.0, 3.20), (.07, 3.28), (.10, 3.4), (.32, 3.44), (.32, 3.5)], metal("ailettes", (.25, .26, .29), .3), cotes=40)
                f.rotation_euler, f.location = (0, math.pi / 2, 0), (0, s * 1.42, .42)
                L.append(f)
                # plan horizontal de la queue en T
                ys = np.linspace(0, 2.3, 16)
                X = 6.15 + .42 * ys[:, None] + np.interp(ys, [0, 2.3], [1.15, .6])[:, None] * qq[None]
                co = np.stack([X, s * ys[:, None] * np.ones_like(X), 3.12 + sg[None] * pr[None] * .07 * np.ones_like(X)], -1)
                L.append(maillage("queue", co.reshape(-1, 3), grille(47, 16), m))
            zs = np.linspace(0, 1, 20)
            X = 4.7 + 1.65 * zs[:, None] + np.interp(zs, [0, 1], [2.3, 1.25])[:, None] * qq[None]
            dv = Mat("derive_l")
            dv.fin(dv.principe(dv.melange(dv.plage(dv.n("SeparateXYZ", pos(dv, 1, True), sortie=2), 1.85, 1.9), (.0, .30, .38), (1, .33, .03)), .28, Coat_Weight=.5))
            L.append(maillage("derive", np.stack([X, np.sign(sg)[None] * pr[None] * .10 * np.ones_like(X), (.72 + 2.42 * zs)[:, None] * np.ones_like(X)], -1).reshape(-1, 3), grille(47, 20), dv.m))
        self.pans = {}
        if vitres:
            for k, (a0, a1) in PANS.items():
                x0, x1 = (5.47, 5.97) if k in ("cap", "cop") else (5.30, 5.86)
                L.append(peau(x0 - .05, x1 + .05, a0 - 3, a1 + 3, jo, 16, 30, .006, "cadre"))
                o = peau(x0, x1, a0, a1, nr if (k == "cap" and ouvert) else vi, 16, 30, .014, "pan_" + k)
                self.pans[k] = o
                L.append(o)
        self.roues = []
        if roues:
            pn, mt = uni("pneu_l", (.04, .04, .045), .7), metal("jambe_l", (.72, .74, .76), .25)
            for xr, yr in ((-5.0, 0), (1.0, 1.2), (1.0, -1.2)):
                self.roues.append(tube([(xr, yr, -.8), (xr, yr, -1.75)], .06, mt, cotes=12))
                for i in (-1, 1):
                    w = revolution([(.05, -.07), (.20, -.08), (.25, -.03), (.25, .03), (.20, .08), (.05, .07)], pn, cotes=32)
                    w.rotation_euler, w.location = (math.pi / 2, 0, 0), (xr, yr + i * .12, -1.75)
                    self.roues.append(w)
            L += self.roues
        for o in L:
            o.parent = e

    def gris(self):
        if not hasattr(self, "_g"):
            self._g = uni("aile_l", (.62, .66, .71), .35, Coat_Weight=.3)
        return self._g

    def pose(self, p=(0, 0, 0), R=None, k=1.0):
        M = Matrix.Translation(Vector(p)) @ (R or rot()).to_4x4() @ Matrix.Diagonal((k, k, k, 1))
        self.e.matrix_world = M
        return M


# ------------------------------------------------------------------ personnages
def equipage(nom, cheveux=(.10, .05, .02), peau_=(.80, .47, .30), gilet=None, cravate=(.02, .05, .20), casque=False):
    b = Bonhomme(nom, (.90, .92, .96) if gilet is None else gilet, "aventurier", peau=peau_, cheveux=cheveux)
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    ma = uni(nom + "_pant", (.018, .03, .09), .6)
    for q in ("cuisseg", "cuissed", "tibiag", "tibiad"):
        b.L[q].data.materials[0] = ma
    bl = uni(nom + "_chem", (.92, .93, .96), .6)
    if gilet is not None:
        for q in ("brasg", "brasd", "avantg", "avantd", "poignetg", "poignetd"):
            b.L[q].data.materials[0] = bl
    cr = fuseau([(0, .100, .245), (0, .128, .17), (0, .130, .06)], [.014, .026, .018], [.008, .008, .008], uni(nom + "_cr", cravate, .5), haut=(0, 1, 0))
    cr.parent = b.racine
    b.cravate = cr
    if gilet is None:
        do = uni(nom + "_or", (.95, .62, .10), .35, .6)
        for s in (-1, 1):
            o = boite((s * .095, 0, .262), (.07, .07, .014), uni(nom + "_ep", (.018, .03, .09), .5), biseau=.004)
            o.parent = b.racine
            for i in (-1, 1):
                o = boite((s * .095 + i * .012, 0, .270), (.008, .07, .006), do)
                o.parent = b.racine
    b.casque = []
    if casque:
        no = uni(nom + "_casq", (.03, .03, .035), .35, Coat_Weight=.5)
        an = np.linspace(-.12, np.pi + .12, 24)
        L = [tube(np.stack([.165 * np.cos(an), 0 * an, .15 + .168 * np.sin(an)], 1), .012, no, cotes=8)]
        for s in (-1, 1):
            o = sphere((s * .158, 0, .15), .048, no, s=20)
            o.scale = (.55, 1, 1)
            L.append(o)
        L.append(tube([(.155, .02, .12), (.13, .12, .07), (.05, .165, .065)], .007, no, cotes=6))
        for o in L:
            o.parent = b.tete
        b.casque = L
    return b


def casquette(k=1.0):
    e = lier(bpy.data.objects.new("casquette", None))
    nv, do = uni("cas_n", (.018, .03, .09), .6), uni("cas_o", (.95, .62, .10), .3, .7)
    L = [revolution([(.0, .11), (.10, .115), (.185, .085), (.19, .07), (.155, .03), (.150, .0), (.0, .0)], nv, cotes=48), rond(.152, .012, do, n=48)]
    a, r = np.meshgrid(np.linspace(.25, np.pi - .25, 24), np.linspace(.14, .225, 6))
    L.append(maillage("visiere", np.stack([r * np.cos(a), r * np.sin(a), -.25 * (r - .14)], -1).reshape(-1, 3), grille(24, 6), uni("cas_v", (.01, .01, .012), .1, Coat_Weight=1)))
    o = sphere((0, .155, .055), .025, do, s=16)
    L.append(o)
    for o in L:
        o.parent = e
    return e


def coiffe(c, b, decal=(0, 0, 0)):
    """Pose la casquette sur la tête de b."""
    c.parent = b.tete
    c.matrix_parent_inverse = Matrix.Identity(4)
    c.location = (0 + decal[0], .005 + decal[1], .232 + decal[2])


class SurToit:
    """Le commandant plié en arrière sur le toit, jambes dans le trou, secoué par le vent."""

    def __init__(self, nom="cap"):
        self.b = equipage(nom, (.28, .26, .25))

    def pose(self, t, M=None, vent=1.0, inerte=0.0, sort=1.0, k=K):
        """sort : 0 = encore assis dans le cockpit, 1 = dehors."""
        v = vent
        y_ = .05 * math.sin(t * 21) * v
        el = math.radians(33 + 4 * math.sin(t * 17) * v + 3 * math.sin(t * 29) * v)
        z_b = Vector((math.cos(el), y_, math.sin(el))).normalized()
        y_b = Vector((-math.sin(el), 0, math.cos(el))).normalized()
        x_b = y_b.cross(z_b).normalized()
        y_b = z_b.cross(x_b)
        R = Matrix((x_b, y_b, z_b)).transposed()
        p = Vector(HAN + V(.02 * math.sin(t * 19) * v, 0, .035))
        if M is not None:
            R, p = M.to_3x3().normalized() @ R, M @ p
            k = k * M.to_scale()[0]
        f = lambda a, b: .035 * math.sin(t * (23 + a) + b) * v
        mains = ((-.25 + f(1, 0), -.05 + f(5, 1), .43 + f(3, 2)), (.25 + f(4, 3), -.05 + f(2, 4), .45 + f(6, 5)))
        pieds = ((-.07, -.25, -.20), (.07, -.23, -.215))
        self.b.pose(p, R, k, (*mains, *pieds), bouche=MIX(.75 + .15 * math.sin(t * 13), .12, inerte), yeux=MIX(1.15, .06, inerte), regard=(0, .3), sourcil=MIX(.9, .1, inerte), tete=(-8 + 5 * math.sin(t * 18) * v, 5 * math.sin(t * 15) * v, 8 * math.sin(t * 11) * v))
        self.b.cravate.rotation_euler = (math.radians(-35 * v + 25 * math.sin(t * 31) * v), 0, math.radians(20 * math.sin(t * 27) * v))
        return p


# ------------------------------------------------------------------ ciel et vitesse
def ciel_haut(expo=.35, nuages=.62, froid=False):
    rendu(expo)
    ciel(sol=(-.4, -.5, .6), zenith=(.02, .17, .60) if not froid else (.03, .12, .36), horizon=(.42, .72, 1.0) if not froid else (.50, .66, .84), bas=(.36, .60, .90), nuages=nuages, ech=.9, force=1.2 if not froid else 1.0)
    soleil((.45, .60, -.60), 4.2 if not froid else 3.0, (1, .95, .87), .02)
    soleil((-.5, .5, .5), .8, (.6, .8, 1), .4)


class Mer:
    """Nuages bourgeonnants qui défilent vers l'arrière (+x)."""

    def __init__(self, n=28, g=3, z=(-11, -3), y=(6, 44), r=(1.5, 4.0), L=70, clair=(.99, .98, .96), ombre=(.66, .76, .88)):
        from jupiter import mat_nuage, cumulus
        m = mat_nuage("cu", clair, ombre, brume=((.74, .88, .99), 70, .8), em=.14)
        k = np.random.default_rng(g)
        M = [cumulus(m, g * 7 + i) for i in range(4)]
        self.L, self.T = L, []
        for i in range(n):
            o = M[i] if i < 4 else lier(bpy.data.objects.new("cu", M[i % 4].data))
            s = k.uniform(*r)
            o.scale, o.rotation_euler = (s * 1.3, s * 1.2, s * .9), (0, 0, k.uniform(0, 6.28))
            self.T.append((o, k.uniform(0, 1), k.uniform(*y), k.uniform(*z)))

    def pose(self, t, v=20.0, dz=0.0):
        for o, u, y, z in self.T:
            o.location = (((u + t * v / self.L * (.5 + 6 / (y + 8))) % 1 - .5) * self.L, y, z + dz)


# ------------------------------------------------------------------ 1 : dehors
def dehors(d):
    ciel_haut()
    A = Ligne()
    C = SurToit()
    F = Filantes(110, boite_=(26, 12, 10), em=1.5)
    N = Mer()
    c = Camera(32)

    def image(t):
        M = A.pose((0, 0, .03 * math.sin(t * 7)), rot(0, 1.0 * math.sin(t * 3), 0))
        C.pose(t, M)
        F.pose(t, -52, c=(-4.5, 0, .5), op=.5, l=2.4, vide=1.5)
        N.pose(t, 42)
        pose_cam(c, t, (0, (-7.3, -3.0, 2.0), (-5.35, -.2, .78)), (1.15, (-7.5, -3.9, 2.2), (-5.1, -.1, .70)), (d, (-13.5, -12.5, 4.2), (-.6, 0, .1)), tremble=1.0 - .5 * SS(t, 1.2, d))
        return dict(pilote=(-5.0, -.4, 1.5))
    return image


# ------------------------------------------------------------------ 2 : 81 passagers vers le soleil
def depart(d, coupe_=2.05):
    ciel_haut(.35, .5)
    A = Ligne(False)
    N = Mer(28, 5, (-10, 0), (5, 42))
    F = Filantes(60, boite_=(30, 14, 10))
    # la cabine, loin de là (y = +300) : rangées vues en coupe
    Y = 300.0
    pa = uni("paroi_c", (.86, .88, .90), .6)
    boite((0, Y + 1.0, 2.55), (16, .1, 1.0), pa)
    for i in range(-5, 6):
        trouee(1.501, 2.06, 0, 1.3, .44, 0, pa).location = (i * 1.5, Y + .95, 0)
        h = rond(.44, .05, uni("cadre_h", (.60, .66, .70), .4), n=48)
        h.rotation_euler, h.location = (math.pi / 2, 0, 0), (i * 1.5, Y + .93, 1.3)
    boite((0, Y, -.05), (16, 2.6, .1), uni("moquette", (.05, .20, .32), .95))
    boite((0, Y + 1.0, -1.35), (16, .1, 2.5), uni("soute", (.30, .34, .38), .7))      # la soute et ses valises
    boite((0, Y, -2.55), (16, 2.6, .12), uni("soute_s", (.12, .14, .17), .7))
    rv = np.random.default_rng(6)
    cv_ = [(.90, .20, .08), (.02, .32, .40), (.95, .62, .05), (.35, .12, .40), (.10, .40, .20), (.70, .70, .72)]
    xv = -6.0
    while xv < 6:
        l_, h_ = rv.uniform(.5, .95), rv.uniform(.5, .95)
        for z_ in ((-2.49,) if h_ > .8 else (-2.49, -2.49 + h_ + .01)):
            v_ = boite((xv + l_ / 2, Y - .2 + rv.uniform(-.2, .2), z_ + h_ / 2), (l_, .55, h_), uni(f"val{xv:.1f}{z_:.1f}", cv_[rv.integers(6)], .4, Coat_Weight=.3), biseau=.07)
            tube([(xv + l_ * .35, Y - .5, z_ + h_ * .5), (xv + l_ * .38, Y - .56, z_ + h_ * .5), (xv + l_ * .62, Y - .56, z_ + h_ * .5), (xv + l_ * .65, Y - .5, z_ + h_ * .5)], .022, uni("poig", (.04, .04, .05), .5), cotes=8)
        xv += l_ + .05
    boite((0, Y + .7, 2.65), (16, .9, .5), uni("coffre", (.92, .93, .94), .4, Coat_Weight=.4), biseau=.12)
    panneau((-2, Y - 5, 4.5), (0, Y, 1), 4, 420, (1, .94, .86))
    si = uni("siege_c", (.02, .28, .36), .7)
    gens, acc = [], []
    teintes = [(.95, .25, .12), (1, .70, .05), (.20, .60, .25), (.85, .20, .45)]
    for i in range(4):
        x = -2.6 + 1.75 * i
        boite((x + .32, Y - .05, .95), (.20, .95, 1.15), si, biseau=.09)
        boite((x - .12, Y - .05, .42), (.80, .95, .22), si, biseau=.08)
        boite((x - .05, Y - .05, .18), (.5, .8, .3), uni("pied_c", (.3, .32, .35), .5))
        b = Bonhomme(f"pas{i}", teintes[i], "aventurier", peau=[(.80, .47, .30), (.42, .22, .12), (.86, .56, .40), (.62, .36, .20)][i], cheveux=[(.35, .18, .05), (.02, .015, .01), (.60, .35, .10), (.06, .03, .02)][i])
        for q in ("lunettes", "verreg", "verred"):
            b.L[q].hide_render = True
        gens.append((b, x))
        if i in (0, 2):                                                       # chapeau de paille
            h = revolution([(0, .17), (.10, .165), (.135, .10), (.145, .02), (.27, .0), (.275, .008), (.15, .035)], bois("paille_h", (.92, .72, .34), (.72, .50, .18), 9), cotes=48)
            h.parent, h.location = b.tete, (0, 0, .215)
        nr = uni("lun", (.01, .01, .012), .05, Coat_Weight=1)
        for s in (-1, 1):
            o = sphere((0, 0, 0), .052, nr, s=20)
            o.parent, o.location, o.scale = b.tete, (s * .056, .145, .172), (1.05, .35, .9)
    bo = Mat("bouee")
    an = bo.n("SeparateXYZ", pos(bo, 1, True), sortie=None).outputs
    bo.fin(bo.principe(bo.melange(bo.plage(bo.math("FRACT", bo.math("MULTIPLY", bo.math("ARCTAN2", an[1], an[0]), 6 / 6.2832)), .48, .52), (1, .22, .05), (.97, .96, .94)), .3, Coat_Weight=.6))
    bu = rond(.20, .075, bo.m, n=56, cotes=18)
    c = Camera(34)
    k = 1.55

    def image(t):
        if t < coupe_:
            for i, (b, x) in enumerate(gens):
                f = t * 7 + i * 1.3
                up = .5 + .5 * math.sin(f)
                b.pose((x - .05, Y - .05, .92 + .02 * math.sin(f)), rot(0, 0, 90 + 32), k, mele("assis", ((-.24, .10, .44), (.24, .10, .44), (-.09, .32, -.05), (.09, .32, -.05)), up if i in (1, 3) else .15), bouche=.35 + .25 * up, yeux=1, sourcil=.2, tete=(0, 6 * math.sin(f * .5), 0))
            M = gens[1][0].racine.matrix_world
            bu.matrix_world = Matrix.Translation((gens[1][1] - .05, Y - .05, .98)) @ Matrix.Diagonal((k * 1.0,) * 3 + (1,))
            u = t / coupe_
            N.pose(t, 20)
            c.pose((-1.3 + 1.6 * u, Y - 6.0, 1.45), (-1.0 + 1.6 * u, Y, .85), tremble=.25, t=t)
            for o, _, y, z in N.T:
                o.location.y += Y
        else:
            e = t - coupe_
            A.pose((1.5 - 3.0 * e, 0, -.9 + .7 * e), rot(0, 11, 0), 1)
            F.pose(t, -40, op=.35, vide=2.5)
            N.pose(t, 26, -2.5 * e)
            pose_cam(c, e, (0, (-12.5, -15.5, -1.5), (-.6, 0, .4)), (d - coupe_, (-15.5, -14.5, 1.2), (-2.6, 0, .9)), tremble=.35)
        return dict(avion=(0, 0, 1))
    return image


# ------------------------------------------------------------------ cockpit
def siege(p, e, mat, k=1.0):
    L = [boite((0, 0, 0), (.46, .44, .13), mat, biseau=.05), boite((.25, 0, .34), (.13, .42, .70), mat, biseau=.05), boite((.27, 0, .78), (.10, .26, .18), mat, biseau=.04), boite((0, 0, -.20), (.22, .26, .30), uni("socle", (.22, .24, .27), .5), biseau=.02)]
    for o in L:
        o.location = Vector(o.location) + Vector(p)
        o.parent = e
    return L


class Cockpit:
    """Coupe du nez : on voit dedans depuis −y. Le trou du commandant reste visible en haut à gauche."""

    def __init__(self, coque=True, lum=1.0):
        e = self.e = lier(bpy.data.objects.new("cockpit", None))
        ex = mat_livree()
        L = []
        gr, no = uni("int_g", (.30, .35, .40), .7), uni("int_n", (.035, .04, .05), .6)
        if coque:
            L += [peau(1.2, 7.02, -90, 97, ex, 120, 90, 0), peau(1.2, 7.02, -90, 97, uni("int_c", (.52, .58, .62), .8), 120, 90, -.05)]
            L += [peau(1.2, 5.44, 97, 137, ex, 90, 20), peau(6.00, 7.02, 97, 137, ex, 40, 20), peau(1.2, 5.44, 97, 137, gr, 90, 20, -.05), peau(6.00, 7.02, 97, 137, gr, 40, 20, -.05)]
            x = np.linspace(1.2, 7.02, 160)                                    # tranche orange
            co = brille("tranche", (1, .36, .04), 1.1)
            L.append(tube(surf(x, np.full(160, 137.0), -.025), .032, co, cotes=8))
            L.append(tube(surf(x, np.full(160, -90.0), -.025), .032, co, cotes=8))
            jo = uni("joint_c", (.95, .40, .05), .5)
            bord = np.concatenate([surf(np.linspace(5.44, 6.0, 12), np.full(12, 97.0)), surf(np.full(12, 6.0), np.linspace(97, 137, 12)), surf(np.linspace(6.0, 5.44, 12), np.full(12, 137.0)), surf(np.full(12, 5.44), np.linspace(137, 97, 12))])
            L.append(tube(bord, .022, jo, cotes=8))
            vi = Mat("vitre_i")
            vi.fin(vi.n("MixShader", .25, vi.n("BsdfTransparent", (.8, .92, 1)), vi.n("BsdfGlossy", (.8, .95, 1), .05)))
            for k in ("cop", "cod"):
                x0, x1 = (5.47, 5.97) if k == "cop" else (5.30, 5.86)
                L.append(peau(x0, x1, *PANS[k], brille("jour", (.55, .80, 1.0), 1.5), 12, 20, -.058))
        pl = uni("plancher", (.13, .15, .18), .7)
        L.append(boite((-3.65, .05, -.77), (5.0, 1.5, .06), pl))
        cl = peinture("cloison", (.44, .52, .56), .5, .05)
        L += [boite((-3.95, .62, .05), (.07, .72, 1.7), cl, biseau=.01), boite((-3.95, 0, .80), (.07, 1.9, .26), cl, biseau=.01)]
        si = uni("siege_p", (.05, .13, .26), .75)
        siege((-4.95, -.30, -.36), e, si)
        siege((-4.95, .36, -.36), e, si)
        # tableau de bord
        tb = boite((-5.98, .05, -.20), (.16, 1.25, .46), no, biseau=.03)
        tb.rotation_euler = (0, math.radians(-18), 0)
        L.append(tb)
        L.append(boite((-6.0, .05, .05), (.36, 1.3, .05), no, biseau=.02))
        r = np.random.default_rng(3)
        for i in range(12):
            y, z = -.46 + .165 * (i % 6) + .1, -.10 - .19 * (i // 6)
            col = [(.25, 1, .55), (.3, .8, 1), (1, .65, .15)][i % 3]
            o = revolution([(0, .012), (.055, .012), (.066, 0)], brille(f"cad{i}", col, 1.3 + r.random()), cotes=28)
            o.rotation_euler, o.location = (0, math.radians(72), 0), (-5.885 - .32 * (z + .2), y, z)
            L.append(o)
        L.append(boite((-5.35, .03, -.55), (.9, .16, .36), no, biseau=.03))    # console centrale
        for i in range(2):
            o = tube([(-5.35 - .12 * i, .03, -.37), (-5.42 - .12 * i, .03, -.20)], .018, metal("manette", (.7, .7, .72), .3), cotes=8)
            L += [o, sphere((-5.42 - .12 * i, .03, -.19), .035, uni("bouton", (.85, .08, .04), .3), s=16)]
        for o in L:
            o.parent = e
        # volants
        self.V = []
        for y in (-.30, .36):
            v = lier(bpy.data.objects.new("volant", None))
            a = np.linspace(-2.6, -.5, 20)
            no2 = uni("volant_n", (.02, .02, .025), .35, Coat_Weight=.5)
            W = [tube([(0, 0, 0), (.06, 0, .48)], .030, metal("colonne", (.55, .57, .6), .3), cotes=10)]
            for s in (-1, 1):
                W.append(tube([(.06, 0, .48), (.07, s * .12, .47), (.07, s * .145, .54), (.06, s * .14, .62)], .022, no2, cotes=10))
            for o in W:
                o.parent = v
            v.parent, v.location, v.scale = e, (-5.76, y, -.74), (1.25, 1.25, 2.0 if y < 0 else 1.15)
            self.V.append(v)
        self.l = [lampe((-4.6, -1.5, .55), 34 * lum, (1, .95, .88), .3), lampe((-2.6, -.6, .5), 24 * lum, (1, .82, .58), .3)]

    def pousse(self, k):
        """Volants poussés vers l'avant (0 à 1)."""
        for v in self.V:
            v.rotation_euler = (0, math.radians(-22 * k), 0)


def copilote_assis(b, t, panique=1.0, radio=0.0, K_=K):
    m = ((-.13 + .01 * math.sin(t * 30) * panique, .32, .12), MIX(V(.13, .32, .12), V(.19, .08, .36), radio), (-.07, .28, -.20), (.07, .28, -.20))
    b.pose((-5.00, .36, -.19), rot(0, 0, 90), K_, tuple(tuple(x) for x in m), bouche=.2 + .6 * panique * (.6 + .4 * math.sin(t * 15)), yeux=1 + .3 * panique, regard=(0, 0), sourcil=.3 + .6 * panique, tete=(0, 3 * math.sin(t * 11) * panique, 0))


class Papiers:
    """Feuilles aspirées vers le trou."""

    def __init__(self, n=26, g=2):
        k = self.k = np.random.default_rng(g).random((n, 6))
        u, v = np.meshgrid(np.linspace(-.5, .5, 7), np.linspace(-.5, .5, 7))
        pa = uni("papier", (.95, .95, .92), .8, emission=.10)
        self.L = []
        for i in range(n):
            s = .09 + .07 * k[i, 0]
            self.L.append(maillage("feuille", np.stack([u * s * 1.4, v * s, .25 * s * np.sin(u * 4 + i)], -1).reshape(-1, 3), grille(7, 7), pa))

    def pose(self, t, vers=None, debut=0.0, v=1.0, x0=-2.0):
        vers = HAN + V(0, 0, .1) if vers is None else np.asarray(vers, float)
        for o, k in zip(self.L, self.k):
            u = ((t - debut) * v * (.8 + .5 * k[1]) + k[2]) % 1.0
            p0 = V(x0 - 2.2 * k[3], -.75 + 1.3 * k[4], -.5 + 1.1 * k[5])
            p = MIX(p0, vers, u ** 1.6) + V(0, .12 * math.sin(u * 9 + k[0] * 9), .15 * math.sin(u * 7 + k[1] * 20))
            if u > .96:
                p = vers + V(3 * (u - .96), 0, 2 * (u - .96))
            o.location, o.rotation_euler = p, (t * 9 * (k[0] - .3), t * 11 * (k[1] - .5), t * 8 + k[2] * 9)
            o.hide_render = bool(t < debut)


# ------------------------------------------------------------------ 3 : le pare-brise s'envole
def parebrise(d, part=None):
    part = part or d - .92
    ciel_haut()
    A = Ligne(True, vitres=True)
    cap, cop = equipage("cap", (.28, .26, .25), casque=False), equipage("cop", (.45, .20, .05), casque=True)
    ck = casquette()
    coiffe(ck, cap)
    # les vitres avant deviennent transparentes : on voit les deux pilotes
    for k in ("cap", "cop"):
        A.pans[k].hide_render = True
    for o in A.L:
        if o.name.startswith("cadre"):
            o.hide_render = True
    ve = Mat("vitre_t")
    f = ve.n("LayerWeight", .35, sortie=1)
    ve.fin(ve.n("MixShader", ve.math("ADD", .10, ve.math("MULTIPLY", f, .5), borne=True), ve.n("BsdfTransparent", (.80, .93, 1)), ve.n("BsdfGlossy", (.9, .97, 1), .04)))
    # on perce le nez aux deux vitres
    nez = A.L[1]
    X, AA = np.meshgrid(np.linspace(4.4, 7.02, 110), np.linspace(-90, 270, 145), indexing="ij")
    trou = ((X > 5.45) & (X < 5.99) & (((AA > 95) & (AA < 135)) | ((AA > 45) & (AA < 85)))).ravel()
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(nez.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v, q in zip(bm.verts, trou) if q], context="VERTS")
    bm.to_mesh(nez.data)
    bm.free()
    it = peau(4.4, 6.9, -90, 270, uni("int_s", (.07, .08, .10), .9), 60, 60, -.06)
    sm = it.data
    X2, A2 = np.meshgrid(np.linspace(4.4, 6.9, 60), np.linspace(-90, 270, 60), indexing="ij")
    tr2 = ((X2 > 5.38) & (X2 < 6.06) & (A2 > 38) & (A2 < 142)).ravel()
    bm = bmesh.new()
    bm.from_mesh(sm)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v, q in zip(bm.verts, tr2) if q], context="VERTS")
    bm.to_mesh(sm)
    bm.free()
    it.parent = A.e
    fx = peau(5.45, 5.99, 46, 84, ve.m, 14, 24, .004)
    fx.parent = A.e
    jo = metal("cadre_m", (.45, .47, .50), .3)

    def bord(a0, a1, x0=5.45, x1=5.99, dr=.006):
        return np.concatenate([surf(np.linspace(x0, x1, 12), np.full(12, a0), dr), surf(np.full(12, x1), np.linspace(a0, a1, 12), dr), surf(np.linspace(x1, x0, 12), np.full(12, a1), dr), surf(np.full(12, x0), np.linspace(a1, a0, 12), dr)])
    for a in ((45., 85.), (95., 135.)):
        o = tube(bord(*a), .020, jo, cotes=8)
        o.parent = A.e
    ce = surf(np.array([5.72]), np.array([115.]))[0]
    pv = lier(bpy.data.objects.new("pare", None))                             # la vitre qui part
    for o in (peau(5.47, 5.97, 97, 133, ve.m, 14, 24, .006), tube(bord(97., 133., 5.47, 5.97, .008), .020, metal("cadre_v", (.60, .62, .66), .25), cotes=8)):
        bouge(o, lit_co(o) - ce)
        o.parent = pv
    ac = metal("vis_a", (.75, .77, .80), .2)
    B = bord(97., 133., 5.455, 5.985, .014)[::3]
    vis = [revolution([(0, .012), (.016, .010), (.019, 0), (.008, 0), (.008, -.05), (0, -.05)], ac, cotes=14) for _ in B]
    n_ = Vector((surf(np.array([5.72]), np.array([115.]), .1)[0] - ce)).normalized()
    F = Filantes(90, boite_=(26, 12, 10), em=1.4)
    N = Mer()
    S = Fumee(90, (.95, .97, 1), .5, .4, g=4)
    P = Papiers(16)
    l = lampe((-5.0, 0, .45), 12, (1, .9, .78), .2)
    c = Camera(32)

    def image(t):
        e = t - part
        vib = SS(t, .6, part)
        M = A.pose((0, 0, .02 * math.sin(t * 9) + .004 * math.sin(t * 90) * vib), rot(0, .8 * math.sin(t * 3), 0))
        so = SS(e, .0, .22)
        for b, y, nm in ((cap, -.30, 0), (cop, .33, 1)):
            b.pose(M @ Vector((-5.02 if nm else -5.46, y, .02 if nm else .10 + .22 * so)), rot(0, 0, 90 + (8 if nm == 0 else -8)), .92, ((-.13, .32, .12), (.13, .32, .12), (-.07, .28, -.20), (.07, .28, -.20)) if (nm or e < 0) else "victoire", bouche=.2 + .7 * (e > 0), yeux=1 + .35 * (e > 0), regard=(.4 * math.sin(t * 2), .1) if e < 0 else (0, .6), sourcil=.2 + .8 * (e > 0))
        if e < 0:
            p, R = ce + np.array(n_) * (.012 * vib * (.5 + .5 * math.sin(t * 70)) + .03 * SS(t, part - .5, part)), rot(0, 0, 0)
        else:
            p = ce + np.array(n_) * 2.2 * e + V(9.5 * e ** 1.5, -3.6 * e, 2.6 * e - 1.5 * e * e)
            R = rot(260 * e, 420 * e, 150 * e)
        pv.matrix_world = M @ Matrix.Translation(Vector(p)) @ R.to_4x4()
        for i, (o, q) in enumerate(zip(vis, B)):  # vis qui sautent
            t0 = .75 + (part - .85) * ((i * 7) % len(B)) / len(B)
            g = t - t0
            w = q + (np.array(n_) * (.05 + 1.3 * g) + V(5.5 * max(0, g) ** 1.4, -.35 * g, .5 * g)) * (g > 0) + np.array(n_) * .05 * SS(t, t0 - .35, t0) * (g <= 0)
            o.matrix_world = M @ Matrix.Translation(Vector(w)) @ n_.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(900 * max(0, g), 500 * max(0, g), 700 * SS(t, t0 - .4, t0)).to_4x4() @ Matrix.Diagonal((1.25,) * 3 + (1,))
        F.pose(t, -48, c=(-4.5, 0, .5), op=.42, l=2.2, vide=1.6)
        N.pose(t, 42)
        S.eclate(ce + np.array(n_) * .2, e, .8, .05, .22, .35, .45, .5)
        P.pose(t, (-5.72, -.3, .75), part, 1.6, -4.6)
        pose_cam(c, t, (0, (-9.2, -3.9, 1.9), (-5.5, -.1, .42)), (part, (-7.45, -2.1, 1.45), (-5.62, -.18, .62)), (d, (-7.9, -2.8, 1.8), (-5.35, -.2, .80)), tremble=.5 + .6 * vib + 2.2 * math.exp(-4 * max(0, e)) * (e > 0))
        return dict(vitre=tuple(ce + V(0, 0, .25)))
    return image


# ------------------------------------------------------------------ 4 : l'air se rue dehors
def _ambiance(expo=.45):
    ciel_haut(expo)
    return Mer(30, 9, (-11, -2.5), (5, 44), (1.6, 4.2))


def pression(d, rue=2.0, aspire=3.15):
    N = _ambiance()
    C = Cockpit()
    cap, cop = equipage("cap", (.28, .26, .25)), equipage("cop", (.45, .20, .05), casque=True)
    ck = casquette()
    F = Filantes(70, boite_=(20, 10, 8))
    n = 900
    r = np.random.default_rng(4)
    k = r.random((n, 5))
    m = Mat("air")
    f = m.n("LayerWeight", .4, sortie=1)
    m.fin(m.n("MixShader", m.math("ADD", .35, m.math("MULTIPLY", f, .6), borne=True), m.n("BsdfTransparent"), m.n("Emission", (.18, .66, 1.0), 1.7)))
    A = Points("air", n, m.m)
    x = -6.1 + 4.6 * k[:, 0]
    w = np.clip(LA_(-x), .2, 1) * .88
    P0 = np.stack([x, (k[:, 1] * 2 - 1) * w, -.68 + (HT(-x) * .86 + .68) * k[:, 2]], 1)
    Pp = Papiers(22)
    c = Camera(32)
    hole = V(-5.72, -.32, .80)

    def image(t):
        N.pose(t, 30)
        C.pousse(0)
        # molécules : agitées, puis aspirées par le trou
        ag = .035 * np.stack([np.sin(t * (20 + 20 * k[:, 3]) + k[:, 4] * 40), np.sin(t * (23 + 17 * k[:, 4]) + k[:, 3] * 40), np.sin(t * (19 + 22 * k[:, 3]) + k[:, 0] * 50)], 1)
        di = np.linalg.norm(P0 - hole, axis=1)
        t0 = rue + .05 + di * .22 * (.8 + .4 * k[:, 3])
        e = np.maximum(0, t - t0)
        u = np.clip(e / .32, 0, 1)
        Q = P0 + ag * (1 - u)[:, None]
        Q = Q * (1 - (u ** 1.8)[:, None]) + hole * (u ** 1.8)[:, None]
        g = np.maximum(0, e - .32)
        Q += np.stack([9 * g ** 1.3, (k[:, 3] - .5) * 3 * g, 3.5 * g * (.4 + k[:, 4]) - 2 * g * g], 1)
        A.pose(Q, (.030 + .016 * k[:, 3]) * SS(t, 0, .25) * np.clip(1 - g / .7, 0, 1))
        F.pose(t, -46, c=(-4.5, 1.5, .5), op=.4, l=2.0, vide=1.5)
        # le commandant
        s = OUT(LI(t, aspire, aspire + .42)) if t > aspire else 0
        vib = SS(t, rue, rue + .2)
        p0, p1 = V(-5.0, -.30, -.19), V(HAN[0], HAN[1], HAN[2] + .035)
        R0 = rot(0, 0, 90)
        if s <= 0:
            R = R0 @ rot(-8 * vib, 3 * math.sin(t * 30) * vib, 0)
            po = mele(((-.13, .32, .12), (.13, .32, .12), (-.07, .28, -.20), (.07, .28, -.20)), ((-.20, -.18, .14), (.20, -.18, .14), (-.07, .30, -.16), (.07, .30, -.14)), vib)
            p = p0
        else:
            q0 = R0.to_quaternion()
            z_b, y_b = Vector((math.cos(.58), 0, math.sin(.58))), Vector((-math.sin(.58), 0, math.cos(.58)))
            q1 = Matrix((y_b.cross(z_b), y_b, z_b)).transposed().to_quaternion()
            R = q0.slerp(q1, s).to_matrix()
            p = MIX(p0, p1, s) + V(-.35, 0, .1) * math.sin(s * 3.14) * 1.0
            po = mele("victoire", ((-.24, -.05, .44), (.24, -.05, .44), (-.07, -.25, -.20), (.07, -.23, -.215)), s)
        cap.pose(p, R, K, po, bouche=.15 + .8 * vib, yeux=1 + .35 * vib, regard=(.5 * (1 - vib), .8 * vib), sourcil=.1 + .9 * vib, tete=(0, 0, 0))
        copilote_assis(cop, t, vib)
        g_ = t - rue - .25
        h = np.array(cap.tete.matrix_world @ Vector((0, 0, .232))) if g_ < 0 else None
        if g_ < 0:
            coiffe(ck, cap)
        else:
            ck.parent = None
            q = LI(g_, 0, .35)
            p_ = MIX(V(-4.95, -.30, .62), hole, q ** 1.5) + V(8 * max(0, g_ - .35) ** 1.3, 0, 2.5 * max(0, g_ - .35))
            ck.matrix_world = Matrix.Translation(Vector(p_)) @ rot(500 * g_, 300 * g_, 90).to_4x4() @ Matrix.Diagonal((K, K, K, 1))
        Pp.pose(t, hole, rue, 1.7)
        pose_cam(c, t, (0, (-4.5, -6.4, .75), (-4.35, 0, .10)), (rue, (-4.9, -5.5, .55), (-4.75, 0, .15)), (aspire, (-5.3, -4.9, .60), (-5.05, 0, .25)), (d, (-5.6, -5.0, .95), (-5.05, 0, .55)), tremble=.15 + 1.1 * vib)
        return dict(trou=tuple(hole), cabine=(-3.4, -.3, .1))
    return image


# ------------------------------------------------------------------ 5 : les genoux coincés, puis plié sur le toit
def genoux(d, coupe_=2.45):
    ciel_haut(.42)
    N = Mer()
    C = Cockpit()
    S = SurToit()
    cop = equipage("cop", (.45, .20, .05), casque=True)
    A = Ligne()
    F = Filantes(120, boite_=(24, 12, 10), em=1.6)
    P = Papiers(14)
    c = Camera(32)
    DY = -60.0                                                                # l'avion entier, filmé dehors, est posé ailleurs

    def image(t):
        F.pose(t, -58, c=(-4.5, (0 if t < coupe_ else DY), .9), op=.55, l=2.4, vide=1.2)
        C.pousse(.15 + .05 * math.sin(t * 17))
        copilote_assis(cop, t, 1)
        P.pose(t, None, -3, 1.3)
        C.e.location = (0, 0, 0)
        if t < coupe_:
            N.pose(t, 34)
            A.pose((0, DY * 3, 0))
            S.pose(t, None)
            h = OUT(LI(t, 0, .45))
            C.V[0].rotation_euler = (0, math.radians(-4 + 10 * math.sin(t * 23) * math.exp(-4 * t)), 0)
            pose_cam(c, t, (0, (-5.3, -4.6, .9), (-5.1, 0, .55)), (.5, (-5.9, -2.9, .15), (-5.55, -.2, .12)), (coupe_, (-5.75, -2.5, .05), (-5.55, -.2, .10)), tremble=.7)
        else:
            N.pose(t, 42)
            for o, *_ in N.T:
                o.location.y += DY
            C.e.location = (0, -400, 0)
            M = A.pose((0, DY, .03 * math.sin(t * 8)), rot(0, 1.2 * math.sin(t * 3), 0))
            S.pose(t, M, 1.25)
            e = t - coupe_
            pose_cam(c, e, (0, (-6.6, DY - 3.6, 1.35), (-4.95, DY - .2, .98)), (d - coupe_, (-3.2, DY - 4.1, 2.0), (-4.75, DY - .2, .92)), tremble=1.1)
        return dict(genou=(-5.72, -.35, .25), toit=(-4.9, DY - .4, 1.65))
    return image


# ------------------------------------------------------------------ 6 : le steward
def steward_(nom="ste", ch=(.03, .02, .015), peau_=(.55, .30, .17)):
    return equipage(nom, ch, peau_, gilet=(.01, .32, .36), cravate=(1, .33, .03))


def tient(b, t, p=(-5.02, -.34, .17), tire_=0.0, k=K, tete=0.0):
    """Debout derrière le siège, il tient la ceinture du commandant par le trou."""
    y = .012 * math.sin(t * 24)
    R = rot(-24 - 6 * tire_, 0, 90)
    p = V(*p) + V(.05 * tire_, 0, y)
    ce = HAN + V(.02, 0, .02)
    L = [np.array(R.transposed() @ Vector(ce + V(0, s * .09, 0) - p)) / k for s in (1, -1)]
    b.pose(p, R, k, (tuple(L[0]), tuple(L[1]), (-.10, -.06, -.31), (.10, .12, -.28)), bouche=.35 + .25 * math.sin(t * 9) ** 2, yeux=1.0 + .1 * math.sin(t * 5), regard=(0, .5), sourcil=.8, tete=(-6 + tete, 4 * math.sin(t * 13), 0))


def plonge(d, attrape=1.0):
    """Le steward arrive en courant, plonge et attrape la ceinture."""
    N = _ambiance()
    C = Cockpit()
    S = SurToit()
    cop, st = equipage("cop", (.45, .20, .05), casque=True), steward_()
    F = Filantes(70, boite_=(20, 10, 8))
    P = Papiers(18)
    c = Camera(32)

    def image(t):
        N.pose(t, 30)
        F.pose(t, -50, c=(-4.5, 1.5, .5), op=.4, l=2.0, vide=1.5)
        C.pousse(.1 + .04 * math.sin(t * 17))
        copilote_assis(cop, t, 1)
        P.pose(t, None, -3, 1.4)
        S.pose(t, None, 1.0)
        e = t - attrape
        if e < 0:
            co, sa = .52, LI(t, .52, attrape)
            if t < co:
                x = MIX(-1.7, -3.9, t / co)
                f = t * 21
                st.pose((x, -.34, -.36 + .05 * abs(math.sin(f))), rot(-16, 0, 90), K, mele("court1", "court2", .5 + .5 * math.sin(f)), bouche=.8, yeux=1.3, sourcil=.9)
            else:
                p = MIX(V(-3.9, -.34, -.32), V(-5.02, -.34, .17), sa) + V(0, 0, .30 * math.sin(sa * 3.14))
                st.pose(p, rot(-20 - 52 * math.sin(sa * 2.6), 0, 90), K, ((-.10, .20, .50), (.10, .20, .50), (-.09, -.16, -.28), (.09, -.10, -.30)), bouche=.9, yeux=1.35, sourcil=.9, tete=(-18, 0, 0))
        else:
            tient(st, t, tire_=math.exp(-3 * e) * abs(math.sin(e * 12)))
        pose_cam(c, t, (0, (-3.6, -5.6, .7), (-3.6, 0, .10)), (attrape, (-5.1, -4.5, .65), (-4.85, 0, .30)), (d, (-5.6, -3.7, .85), (-5.15, -.1, .48)), tremble=.6 + 1.4 * math.exp(-6 * max(0, e)) * (e > 0))
        return dict(ceinture=(-5.55, -.4, .8))
    return image


# ------------------------------------------------------------------ 7 : l'avion pique
def pique(d, coupe_=1.45):
    ciel_haut(.42)
    N = Mer(32, 3, (-18, -4), (4, 44))
    C = Cockpit()
    S = SurToit()
    cop, st = equipage("cop", (.45, .20, .05), casque=True), steward_()
    A = Ligne()
    F = Filantes(110, boite_=(26, 14, 12))
    P = Papiers(16)
    c = Camera(32)
    DY = -60.0
    rouge = lampe((-5.6, -1.2, .3), 0, (1, .06, .03), .2)

    def image(t):
        q = SS(t, .25, .9)
        C.pousse(q)
        copilote_assis(cop, t, 1)
        P.pose(t, None, -3, 1.4)
        rouge.data.energy = 60 * (math.sin(t * 22) > 0) * q
        C.e.location = (0, 0, 0)
        if t < coupe_:
            S.pose(t, None, 1.1)
            S.b.L  # les jambes tendues poussent le volant
            tient(st, t)
            N.pose(t, 30)
            A.pose((0, DY * 3, 0))
            F.pose(t, -50, c=(-4.5, 1.5, .5), op=.4, l=2.0, vide=1.5)
            pose_cam(c, t, (0, (-5.7, -2.7, .12), (-5.55, -.1, .05)), (.5, (-5.6, -2.9, .15), (-5.45, -.1, .10)), (coupe_, (-5.2, -5.2, .7), (-5.0, 0, .25)), roulis=-20 * SS(t, .45, coupe_), tremble=1.0)
        else:
            e = t - coupe_
            di = 27 * SS(e, -.3, .5)
            C.e.location = (0, -400, 0)
            M = A.pose((3.5 - 7.5 * e, DY, 2.6 - 4.2 * e - 1.5 * e * e), rot(0, -di, 0) @ rot(5 * math.sin(t * 3), 0, 0))
            S.pose(t, M, 1.2)
            F.o.matrix_world = Matrix.Translation((0, DY, 0)) @ rot(0, -di, 0).to_4x4()
            F.pose(t, -60, op=.55, l=3.0, vide=2.2)
            N.pose(t, 34, 5.0 * e)
            for o, *_ in N.T:
                o.location.y += DY
            pose_cam(c, e, (0, (-12.5, DY - 9.5, 4.6), (-1.5, DY, 1.6)), (d - coupe_, (-15.5, DY - 9.5, 1.5), (-5.0, DY, -1.8)), tremble=1.1)
        if t < coupe_:
            F.o.matrix_world = Matrix.Identity(4)
        return dict(volant=(-5.75, -.35, .0))
    return image


# ------------------------------------------------------------------ 8 : le copilote seul
def copilote(d, tour_=1.25):
    """De face : cheveux au vent, papiers qui volent, et une radio incompréhensible."""
    ciel_haut(.45)
    N = Mer(10, 9, (-9, 2), (40, 60))
    C = Cockpit(False, 1.6)
    for o in C.e.children:                                                    # on retire le tableau : il cacherait tout
        if o.type == "MESH" and max((o.matrix_local @ v.co).x for v in o.data.vertices) < -5.55:
            o.hide_render = True
        if o.type == "MESH" and abs((o.matrix_local @ Vector(o.bound_box[0])).x + 3.95) < .08:
            o.hide_render = True
    fo = peau(1.0, 4.6, -90, 270, uni("tunnel", (.50, .57, .62), .8), 30, 90, -.02)
    boite((1.6, 0, 0), (.1, 2, 2), uni("fond_t", (.08, .10, .13), .9))
    for i in range(5):
        boite((-3.4 + i * 1.0, 0, .93), (.5, .30, .05), brille("plaf", (1, .88, .68), 2.0))
        for s in (-1, 1):
            boite((-3.0 + i * 1.0, s * .55, -.28), (.42, .5, .8), uni("rang", (.02, .28, .36), .7), biseau=.08)
    cop, st = equipage("cop", (.45, .20, .05), casque=True), steward_()
    jb = equipage("cap", (.28, .26, .25))
    C.V[0].scale = (1.25, 1.25, 1.15)
    P = Papiers(30, 5)
    panneau((-9, -2, 2.2), (-5, .3, .2), 2.5, 150, (.85, .93, 1))
    F = Filantes(70, boite_=(8, 3.4, 3.0), em=1.2)
    bu = [rond(1, .03, brille("onde_r", (1, .30, .10), 2.2), n=60, cotes=8) for _ in range(3)]
    ra = lier(bpy.data.objects.new("radio", None))
    ma = tube([(0, 0, 0), (-.10, .05, .04), (-.06, .02, .10), (-.20, 0, .12)], .01, brille("zig", (1, .35, .1), 3), cotes=6)
    c = Camera(32)

    def image(t):
        N.pose(t, 0)
        C.pousse(.35 + .05 * math.sin(t * 13))
        q = SS(t, tour_, tour_ + .25)
        copilote_assis(cop, t, 1, q)
        cop.tete.rotation_euler = cop.tete.rotation_euler
        jb.pose((-5.45, -.36, .80), rot(0, 0, 90), K, ((-.3, 0, .4), (.3, 0, .4), (-.07, .06 + .02 * math.sin(t * 21), -.32), (.07, .12 + .02 * math.sin(t * 17), -.30)))
        p = V(-4.92, -.36, -.02)
        R = rot(-16, 0, 90)
        y = .01 * math.sin(t * 23)
        st.pose(p + V(0, 0, y), R, K, ((-.09, .30, .40), (.09, .30, .40), (-.10, -.06, -.31), (.10, .12, -.28)), bouche=.5, yeux=1.15, regard=(0, .6), sourcil=.9, tete=(-10, 3 * math.sin(t * 9), 0))
        P.pose(t, (-5.9, -.4, .95), -3, 1.5, -2.6)
        F.pose(t, 22, c=(-5.2, .1, .2), op=.35, l=.8, vide=.45)
        for i, o in enumerate(bu):
            u = (t * 1.6 + i / 3) % 1
            o.location, o.rotation_euler = (-5.05, .36 - .17, .33), (0, math.pi / 2, 0)
            o.scale = (max(1e-3, .05 + .30 * u),) * 2 + (max(1e-3, 1 - u),)
            o.hide_render = bool(q < .5)
        ma.hide_render = True
        pose_cam(c, t, (0, (-9.2, -.5, .35), (-5, .02, .22)), (tour_, (-8.3, .1, .32), (-5, .16, .22)), (d, (-7.5, .55, .30), (-5, .30, .22)), tremble=.9)
        return dict(copilote=(-5.0, .36, .62), radio=(-5.0, .1, .55))
    return image


# ------------------------------------------------------------------ 9 : il ne bouge plus
def inerte(d):
    ciel_haut(.30, .7, True)
    A = Ligne()
    S = SurToit()
    F = Filantes(90, boite_=(22, 10, 8), em=1.1)
    N = Mer(28, 7, clair=(.88, .93, .98), ombre=(.50, .62, .78))
    gi = Points("givre", 130, uni("givre_p", (.90, .96, 1), .3, emission=.25))
    k = np.random.default_rng(3)
    u = k.normal(0, 1, (130, 3))
    u /= np.linalg.norm(u, axis=1)[:, None]
    u = u[np.argsort(-u[:, 2])]
    bl = S.b.mats["peau"]
    next(n for n in bl.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.56, .52, .60, 1)
    c = Camera(32)

    def image(t):
        M = A.pose((0, 0, .02 * math.sin(t * 6)), rot(0, .8 * math.sin(t * 2.4), 0))
        S.pose(t, M, .45, 1.0)
        H = S.b.tete.matrix_world
        gi.pose(np.array([list(H @ Vector((.148 * a[0], .145 * a[1], .15 + .153 * abs(a[2]) ** .8))) for a in u]), .010 + .010 * k.random(130) * 0 + .004)
        F.pose(t, -44, c=(-4.5, 0, .8), op=.45, l=2.2, vide=1.3)
        N.pose(t, 34)
        pose_cam(c, t, (0, (-6.2, -4.6, 2.3), (-5.0, -.2, .92)), (d, (-5.35, -2.5, 1.85), (-4.95, -.28, 1.02)), tremble=.5)
        return dict(pilote=(-4.9, -.4, 1.5))
    return image


# ------------------------------------------------------------------ 10 : pourquoi ne pas le lâcher
def lacher(d, glisse=.45):
    """Gros plan : les mains glissent sur la ceinture… et se resserrent."""
    N = _ambiance()
    C = Cockpit()
    S = SurToit()
    st, cop = steward_(), equipage("cop", (.45, .20, .05), casque=True)
    F = Filantes(60, boite_=(20, 10, 8))
    c = Camera(32)
    l = lampe((-5.6, -1.6, .6), 22, (1, .95, .9), .3)

    def image(t):
        N.pose(t, 30)
        F.pose(t, -50, c=(-4.5, 1.5, .5), op=.4, l=2.0, vide=1.5)
        g = SS(t, glisse, glisse + .2) * (1 - SS(t, glisse + .35, glisse + .48))
        p = V(.16, 0, .07) * g
        S.pose(t, Matrix.Translation(Vector(p)), 1.1)
        C.pousse(.2)
        copilote_assis(cop, t, 1)
        tient(st, t, tete=8)
        st.L["bouche"].scale = (1, .35, .5 + .6 * g)
        u = LI(t, 0, d)
        pose_cam(c, t, (0, (-6.5, -2.4, .85), (-5.28, -.25, .58)), (d, (-6.25, -2.05, .80), (-5.28, -.25, .62)), tremble=.8)
        return dict(main=(-5.55, -.4, .85))
    return image


# ------------------------------------------------------------------ 11 : le réacteur, puis ils se relaient
def reacteur(d, avale=.95, coupe_=2.0):
    ciel_haut(.42)
    A = Ligne()
    N = Mer()
    F = Filantes(90, boite_=(26, 12, 10))
    DY = -60.0
    p0 = V(3.02, -1.42, .42)
    fa = lier(bpy.data.objects.new("soufflante", None))
    me = metal("pale", (.62, .65, .70), .22, .3, .2)
    for i in range(18):
        a = i / 18 * 6.283
        q = np.linspace(.07, .315, 8)
        co = np.concatenate([np.stack([np.full(8, -.04), q * math.cos(a) , q * math.sin(a)], 1), np.stack([np.full(8, .05), q * math.cos(a + .28), q * math.sin(a + .28)], 1)])
        o = maillage("pale", co, grille(8, 2), me)
        o.parent = fa
    o = sphere((-.06, 0, 0), .09, uni("cone_r", (.92, .93, .95), .3), s=24)
    o.scale = (1.3, 1, 1)
    o.parent = fa
    sp = tube([(-.17, .0, .0), (-.16, .035, .02), (-.13, .05, -.03), (-.10, -.01, -.075), (-.07, -.07, -.02)], .009, uni("spir", (.02, .02, .03), .4), cotes=6)
    sp.parent = fa
    ck = casquette()
    Co = Eclats(90, uni("conf", (.03, .05, .14), .6), "eclat", 3)
    Cn = np.random.default_rng(4).normal(0, 1, (90, 3))
    S_ = Fumee(70, (.30, .31, .34), .6, .15, g=3)
    Fe = Fumee(50, mat=feu("fe", 1.5, 7), g=5)
    C = Cockpit()
    T = SurToit()
    cop = equipage("cop", (.45, .20, .05), casque=True)
    s1, s2 = steward_("s1"), steward_("s2", (.55, .28, .06), (.84, .54, .38))
    P = Papiers(12)
    c = Camera(32)

    def image(t):
        fa.rotation_euler = (t * 26, 0, 0)
        if t < coupe_:
            N.pose(t, 42)
            A.pose((0, 0, 0))
            for o, *_ in N.T:
                o.location.z -= 0
            fa.location = p0 + V(.18, 0, 0)
            e = t - avale
            q = LI(t, 0, avale)
            p = MIX(V(-3.0, -2.5, 1.9), p0 + V(-.05, 0, .02), q ** 1.25) + V(0, 0, .25 * math.sin(q * 5))
            ck.matrix_world = Matrix.Translation(Vector(p)) @ rot(520 * t, 300 * t, 90).to_4x4() @ Matrix.Diagonal((1.15 * (1 - .5 * SS(q, .9, 1)),) * 3 + (1,)) if e < 0 else Matrix.Translation((0, 0, -90))
            g = max(0, e)
            Co.pose(p0 + V(2.1, 0, 0) + np.c_[7 * g + .5 * Cn[:, 0] * g * 4, .55 * Cn[:, 1] * (g * 2) ** .6, .55 * Cn[:, 2] * (g * 2) ** .6], Cn[:, 0] * (3 * t), np.full(90, .035 if 0 < e < .9 else 0))
            Fe.eclate(p0 + V(1.9, 0, 0), e, .8, .08, .35, .9, .4, 0)
            S_.jet(p0 + V(2.0, 0, 0), (6, 0, .2), t, .8, .15, .6, .6 * SS(e, .05, .2), .12, debut=avale)
            F.pose(t, -52, c=(1.5, -1, .5), op=.45, l=2.2, vide=1.7)
            pose_cam(c, t, (0, (-3.4, -5.6, 1.7), (.8, -1.5, .9)), (avale - .15, (.2, -4.5, 1.1), (3.0, -1.5, .5)), (coupe_, (.5, -4.3, .95), (3.3, -1.5, .5)), tremble=.7 + 1.5 * math.exp(-5 * g) * (e > 0))
            C.e.location = (0, -400, 0)
            for l in C.l:
                l.data.energy = 0
        else:
            e = t - coupe_
            C.e.location = (0, 0, 0)
            A.pose((0, -400, 0))
            fa.location = (0, -400, 0)
            ck.location = (0, 0, -90)
            C.l[0].data.energy, C.l[1].data.energy = 34, 24
            for o in (Co, ):
                o.pose(np.full((90, 3), -90.0), Cn[:, 0], np.zeros(90))
            S_.jet((0, 0, -90), (1, 0, 0), t, op=0)
            Fe.eclate((0, 0, -90), -1)
            N.pose(t, 30)
            F.pose(t, -50, c=(-4.5, 1.5, .5), op=.4, l=2.0, vide=1.5)
            T.pose(t, None, .7, 1.0)
            C.pousse(.1)
            copilote_assis(cop, t, .6)
            P.pose(t, None, -3, 1.0)
            # relais : l'un tient, l'autre arrive et le remplace
            w = SS(e, .75, 1.25)
            arr = V(-4.25, -.50, -.34)
            tient(s1 if w < .5 else s2, t)
            o_ = s2 if w < .5 else s1
            x = MIX(V(-3.2, -.42, -.34), arr, SS(e, 0, .7)) if w < .5 else MIX(arr, V(-3.75, -.55, -.34), SS(e, 1.0, 1.6))
            fat = w >= .5
            o_.pose(x + V(0, 0, .02 * math.sin(t * 15)), rot(-12 if fat else -6, 0, 90 if not fat else 130), K, mele("mou", ((-.10, .24, -.02), (.10, .24, -.02), (-.085, 0, -.33), (.085, 0, -.33)), .5) if fat else ((-.16, .26, .24), (.16, .26, .24), (-.09, .08, -.31), (.09, -.08, -.31)), bouche=.45 + .3 * math.sin(t * 12), yeux=.75 if fat else 1.1, regard=(0, -.3 if fat else .4), sourcil=.7)
            pose_cam(c, e, (0, (-4.5, -4.6, .9), (-4.65, 0, .10)), (d - coupe_, (-4.9, -4.0, .8), (-4.78, 0, .16)), tremble=.55)
        return dict(reacteur=(3.0, -1.6, 1.0), equipe=(-4.6, -.5, 1.1))
    return image


# ------------------------------------------------------------------ 12 : il se pose
def pose_(d, touche=.42):
    base_aerienne(.35, True, False)
    A = Ligne(roues=True)
    S = SurToit()
    m = uni("piste", (.060, .062, .068), .85)
    boite((0, 0, -.004), (420, 13, .02), m)
    bl = uni("marque", (.90, .90, .88), .7)
    for i in range(-20, 21):
        boite((i * 7, 0, .012), (3.4, .28, .01), bl)
    for s in (-1, 1):
        boite((0, s * 6.0, .012), (400, .18, .01), bl)
        for i in range(-14, 15):
            sphere((i * 6, s * 6.6, .16), .10, brille("feu_p", (1, .75, .3), 5), s=12)
    F = [Fumee(80, (.88, .87, .86), .6, .3, g=3 + i) for i in range(2)]
    gy = []
    for i, x in enumerate((-15.5, -18.5)):                                    # camions de secours
        e = lier(bpy.data.objects.new("camion", None))
        ro, n = peinture("rouge_p", (.80, .03, .02), .25), uni("noir_pn", (.03, .03, .035), .7)
        L = [boite((0, 0, .95), (3.0, 1.3, 1.1), ro, biseau=.08), boite((-1.95, 0, .85), (.95, 1.3, 1.3), ro, biseau=.12), boite((-2.15, 0, 1.15), (.60, 1.32, .45), uni("vit_c", (.03, .07, .10), .05), biseau=.04), boite((0, 0, .62), (3.02, 1.33, .14), bl)]
        for xx in (-1.9, .2, 1.1):
            for s in (-1, 1):
                w = revolution([(0, -.12), (.33, -.12), (.33, .12), (0, .12)], n, cotes=28)
                w.rotation_euler, w.location = (math.pi / 2, 0, 0), (xx, s * .62, .33)
                L.append(w)
        g = sphere((-1.9, 0, 1.62), .16, brille(f"gyro{i}", (.1, .3, 1), 9), s=16)
        L.append(g)
        for o in L:
            o.parent = e
        gy.append((e, g, x))
    c = Camera(32)
    h0 = 2.0

    def image(t):
        x = 16 * (1 - OUT(LI(t, 0, d + .6))) + 1.0
        z = h0 + 2.1 * (1 - SS(t, 0, touche)) + .12 * math.exp(-5 * max(0, t - touche)) * abs(math.sin((t - touche) * 11)) * (t > touche)
        M = A.pose((x, 0, z), rot(0, 5 * (1 - SS(t, touche, touche + .5)), 0))
        S.pose(t, M, .6 * (1 - .6 * LI(t, 0, d)), 1)
        for i, f in enumerate(F):
            f.eclate((16 * (1 - OUT(touche / (d + .6))) + 2.0, (-1.2, 1.2)[i], .25), t - touche, 1.9, .15, .9, .9, 1.1, .5, .6)
        for i, (e, g, xx) in enumerate(gy):
            e.location = (xx + 7.5 * (1 - SS(t, .5, d + .4)) - 3, -3.5 + 7.0 * i, 0)
            g.hide_render = bool(math.sin(t * 20 + i * 2) < 0)
        pose_cam(c, t, (0, (-4.5, -11.5, 1.5), (x - 4.0, 0, 2.6)), (touche, (-4.0, -12.0, 1.5), (x - 4, 0, 1.9)), (d, (-11.5, -11.0, 2.4), (x - 4.2, 0, 1.9)), tremble=.5 + 1.2 * math.exp(-5 * max(0, t - touche)) * (t > touche))
        return dict(avion=(x - 4, 0, 4))
    return image


# ------------------------------------------------------------------ 13 : vivant !
def vivant(d, sursaut=1.05):
    rendu(.40)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.70, .86, .95), .55), m.sortie.inputs[0])
    boite((0, 2.6, 2.5), (14, .2, 7), uni("mur_ho", (.42, .74, .76), .85))
    boite((0, 2.48, .55), (14, .1, 1.1), uni("soub", (.88, .92, .92), .6), biseau=.02)
    sl = Mat("lino")
    ck_ = sl.n("TexChecker", pos(sl), (.80, .86, .86), (.58, .74, .76), 1.0)
    sl.fin(sl.principe(ck_, .25, Coat_Weight=.4))
    boite((0, 0, -.1), (14, 12, .2), sl.m)
    fe = brille("fenetre", (.75, .92, 1), 2.2)
    boite((1.35, 2.47, 3.1), (1.3, .08, 1.5), fe)
    for a in ((1.35, 3.1, 1.4, .07), (1.35, 3.1, .07, 1.6)):
        boite((a[0], 2.42, a[1]), (a[2], .08, a[3]), uni("croisee", (.95, .95, .95), .4))
    panneau((-4, -5, 6), (0, 0, 1), 3, 620, (1, .95, .88))
    panneau((5, -2, 5), (0, 0, 1), 2.5, 240, (.75, .9, 1))
    al, dr = metal("lit_m", (.78, .80, .83), .2), uni("drap", (.95, .96, .97), .8)
    boite((0, 0, .62), (1.5, 2.5, .28), uni("matelas", (.90, .93, .95), .8), biseau=.10)
    boite((0, 0, .42), (1.6, 2.6, .10), al, biseau=.02)
    for x in (-.72, .72):
        for y in (-1.2, 1.2):
            tube([(x, y, 0), (x, y, .45 if y < 0 else 1.55)], .045, al, cotes=12)
    for z in (1.0, 1.25, 1.5):
        tube([(-.72, 1.2, z), (.72, 1.2, z)], .035, al, cotes=10)
    boite((0, .95, .90), (1.05, .5, .26), dr, biseau=.11)
    b = equipage("cap", (.28, .26, .25))
    for o in b.racine.children:
        if o.name.startswith("cube") or "ep" in o.name:
            pass
    pl = uni("platre", (.96, .96, .94), .85)
    for q in ("avantd", "brasd", "maind", "poignetd"):
        b.L[q].data.materials[0] = pl
    b.L["maind"].scale = (1.25,) * 3
    bd = rond(.151, .020, pl, n=48)                                           # bandeau
    bd.parent, bd.location, bd.scale = b.tete, (0, 0, .236), (.90, .88, 1.6)
    gl = uni("gele", (.25, .50, .95), .4)
    b.L["maing"].data.materials[0] = gl
    st, cop = steward_(), equipage("cop", (.45, .20, .05))
    u, v = np.meshgrid(np.linspace(-1, 1, 50), np.linspace(0, 1, 50))
    cv = maillage("couverture", np.zeros((2500, 3)), grille(50, 50), uni("couv", (.05, .45, .62), .9))
    cv.modifiers.new("e", "SOLIDIFY").thickness = .04
    Ba = []
    for i, (x, co) in enumerate(((-1.25, (1, .20, .10)), (1.30, (1, .72, .05)))):
        s = sphere((0, 0, 0), .30, uni(f"ballon{i}", co, .12, Coat_Weight=1), s=40)
        s.scale = (1, 1, 1.18)
        f = tube([(0, 0, 0), (.04, 0, .5), (0, 0, 1.0)], .008, uni("ficelle", (.9, .9, .9), .6), cotes=5)
        Ba.append((s, f, x))
    Cf = [Eclats(50, uni(f"cf{i}", k_, .5, emission=.15), "eclat", 5 + i) for i, k_ in enumerate(((1, .25, .08), (.05, .75, .85), (1, .80, .08)))]
    nn = np.random.default_rng(4).normal(0, 1, (3, 50, 3))
    c = Camera(34)
    k = 1.75

    def image(t):
        e = t - sursaut
        q = BACK(LI(t, sursaut, sursaut + .28)) if e > 0 else 0
        # assis dans le lit, face à nous
        p = V(0, .62, MIX(.66, .98, min(q, 1)))
        R = rot(MIX(58, 8, min(1.0, q)), 0, 180)
        ok = SS(e, .55, .8)
        b.pose(p, R, k, mele(((-.16, .10, .0), (.16, .10, .0), (-.08, .30, -.14), (.08, .30, -.14)), ((-.28, .12, .42 + .02 * math.sin(t * 9)), (.20, .20, .10), (-.08, .30, -.14), (.08, .30, -.14)), SS(e, .05, .3)), bouche=.10 if e < 0 else .45, yeux=.06 if e < 0 else 1.15, regard=(0, 0), sourcil=.2, tete=(MIX(-20, 0, min(1, q)), 5 * math.sin(t * 4) * (e > 0), 0))
        # couverture : bosse des jambes, remonte jusqu'au ventre
        yb = MIX(.78, .30, min(1, q))
        y = -1.28 + (yb + 1.28) * v
        z = .80 + .22 * np.exp(-((np.abs(u) - .22) / .17) ** 2) * SS(v, .05, .6) + .10 * v
        ed = np.abs(u) > .80
        z = np.where(np.abs(u) > .8, .80 - (np.abs(u) - .8) * 2.2 + .015 * np.sin(y * 14), z) + .012 * np.sin(u * 17 + y * 9)
        bouge(cv, np.stack([u * .84, y, z], -1).reshape(-1, 3))
        j = SS(e, .05, .3)
        for o, x, s in ((st, -1.15, 1), (cop, 1.15, -1)):
            h = .22 * abs(math.sin(e * 7 + (s > 0))) * j * (1 - .6 * SS(e, 1.4, 2.2))
            o.pose((x, .15, .392 * k + h), rot(0, 0, 180 - s * 42), k, mele(((-.10, .22, .20), (.10, .22, .20), (-.085, 0, -.33), (.085, 0, -.33)), "victoire", j), bouche=.12 + .4 * j, yeux=1.05, regard=(0, -.4 * (1 - j)), sourcil=.9 * (1 - j) + .1, tete=(14 * (1 - j), 0, 0))
        for i, (s, f, x) in enumerate(Ba):
            zz = 3.05 + .05 * math.sin(t * 2 + i * 2)
            s.location, f.location = (x, 1.3, zz), (x, 1.3, zz - 1.32)
        for i, o in enumerate(Cf):
            g = max(0, e - .02)
            o.pose(V(0, .6, 1.6) + nn[i] * [1.3, .5, .9] * (1 - math.exp(-3 * g)) + V(0, 0, 1.6) * (1 - math.exp(-3 * g)) + V(0, 0, -1.0) * g * g * .8, nn[i][:, 0] * 3 * t, np.full(50, .045 if e > 0 else 0))
        pose_cam(c, t, (0, (.9, -7.2, 2.6), (0, .3, 1.35)), (sursaut, (.3, -6.0, 2.4), (0, .3, 1.30)), (sursaut + .4, (0, -6.9, 2.3), (0, .2, 1.55)), (d, (-.5, -6.3, 2.2), (0, .2, 1.50)), tremble=.8 * math.exp(-6 * max(0, e)) * (e > 0))
        return dict(bras=(-.55, 0, 2.0), doigts=(.6, 0, 2.5), cap=(0, 0, 2.7))
    return image


# ------------------------------------------------------------------ 14 : il pilote à nouveau
def retour(d, mois=.95):
    """Vu à travers le pare-brise neuf : il met sa casquette, le calendrier défile."""
    ciel_haut(.42, .5)
    N = Mer(10, 9, (-9, 2), (40, 60))
    C = Cockpit(False, 1.8)
    for o in C.e.children:
        if o.type == "MESH" and max((o.matrix_local @ v.co).x for v in o.data.vertices) < -5.55:
            o.hide_render = True
        if o.type == "MESH" and abs((o.matrix_local @ Vector(o.bound_box[0])).x + 3.95) < .08:
            o.hide_render = True
    peau(1.0, 4.6, -90, 270, uni("tunnel", (.62, .68, .72), .8), 30, 90, -.02)
    boite((1.6, 0, 0), (.1, 2, 2), uni("fond_t", (.10, .14, .18), .9))
    for i in range(5):
        boite((-3.4 + i * 1.0, 0, .93), (.5, .30, .05), brille("plaf", (1, .88, .68), 2.0))
        for s in (-1, 1):
            boite((-3.0 + i * 1.0, s * .55, -.28), (.42, .5, .8), uni("rang", (.02, .28, .36), .7), biseau=.08)
    C.V[0].scale = (1.25, 1.25, 1.15)
    cap, cop = equipage("cap", (.28, .26, .25)), equipage("cop", (.45, .20, .05), casque=True)
    ck = casquette()
    panneau((-9, -2, 2.2), (-5, 0, .2), 2.5, 170, (1, .95, .86))
    # feuilles de calendrier qui s'envolent (elles passent devant)
    pa, ro = uni("page", (.97, .97, .95), .8, emission=.12), uni("page_r", (.88, .06, .04), .6, emission=.10)
    Pg = []
    for i in range(5):
        e = lier(bpy.data.objects.new("page", None))
        for o in (boite((0, 0, 0), (.02, .62, .62), pa, biseau=.008), boite((-.012, 0, .24), (.02, .62, .14), ro, biseau=.006), *[boite((-.014, -.21 + .14 * (j % 4), .07 - .13 * (j // 4)), (.012, .075, .06), uni("case", (.72, .76, .80), .8)) for j in range(12)]):
            o.parent = e
        Pg.append(e)
    c = Camera(32)

    def image(t):
        N.pose(t, 0)
        C.pousse(.05 * math.sin(t * 2))
        for i, e in enumerate(Pg):
            g = t - .16 * i
            q = max(0, g)
            e.location = (-6.35 - .03 * i - 1.2 * q, -.28 + 1.6 * q * (1 if i % 2 else -1), .22 + 1.0 * q - .3 * q * q)
            e.rotation_euler = (1.6 * q * (1 if i % 2 else -1), 1.8 * q, 1.2 * q)
            e.hide_render = bool(g > .8)
        m = SS(t, mois, mois + .3)
        sa = SS(t, mois + .55, mois + .75)
        a = mele(((-.13, .30, .12), (.13, .30, .12), (-.07, .28, -.20), (.07, .28, -.20)), ((-.13, .30, .12), (.16, .10, .52), (-.07, .28, -.20), (.07, .28, -.20)), SS(t, mois - .35, mois - .05) * (1 - SS(t, mois + .3, mois + .5)))
        a = mele(a, ((-.13, .30, .12), (.165, .13, .405), (-.07, .28, -.20), (.07, .28, -.20)), sa)
        cap.pose((-5.0, -.30, -.19), rot(0, 0, 90), K, a, bouche=.35, yeux=1.05 if not (mois + .95 < t < mois + 1.07) else .1, regard=(0, 0), sourcil=.1, tete=(0, 4 * math.sin(t * 3), 0))
        coiffe(ck, cap, (0, 0, .5 * (1 - m)))
        copilote_assis(cop, t, 0)
        pose_cam(c, t, (0, (-8.9, -.35, .30), (-5, -.28, .20)), (mois, (-7.9, -.45, .28), (-5, -.26, .20)), (d, (-7.3, -.1, .28), (-5, -.20, .20)), tremble=.15)
        return dict(cap=(-5.0, -.3, .85))
    return image


# ------------------------------------------------------------------ 15 : la veille, dans le hangar
def veille(d):
    rendu(.55)
    m = Mat("nuit", monde=True)
    m.t.links.new(m.n("Background", (.10, .16, .36), .55), m.sortie.inputs[0])
    A = Ligne(False, roues=True)
    A.pose((0, 0, 2.0))
    A.pans["cap"].hide_render = True
    tr = peau(5.47, 5.97, 97, 133, A.nr, 14, 24, .010)
    tr.parent = A.e
    sol(Mat_sol_hangar(), 0, 60)
    mu = metal("bardage", (.26, .34, .46), .5, 0, .4)
    for i in range(-8, 9):
        boite((-4 + i * 1.5, 7.5, 5), (1.42, .2, 10), mu, biseau=.05)
    for i in range(3):
        boite((-9 + 5 * i, 3.5, 7.2), (2.6, .5, .15), brille("neon", (.85, .93, 1), 4))
    panneau((-9, -5, 7), (-5.5, 0, 2.5), 2.2, 620, (1, .86, .62))
    panneau((-1, -5, 6), (-5, 0, 2), 2.5, 190, (.45, .65, 1))
    # escabeau
    al, ja = metal("echelle_a", (.80, .82, .85), .25), peinture("jaune_e", (.95, .62, .02), .35, .2)
    px, py, pz = -6.45, -1.35, 1.72
    boite((px, py, pz), (1.15, .95, .08), ja, biseau=.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube([(px + sx * .5, py + sy * .4, pz), (px + sx * .62, py + sy * .5, 0)], .04, al, cotes=10)
        for i in range(5):
            tube([(px + sx * .6, py - .48, .25 + .3 * i), (px + sx * .6, py + .48, .25 + .3 * i)], .025, al, cotes=8)
    b = ouvrier("mec", (.05, .22, .50), (.05, .22, .50))
    # la vitre neuve et la visseuse
    ve = Mat("vitre_n")
    f = ve.n("LayerWeight", .35, sortie=1)
    ve.fin(ve.n("MixShader", ve.math("ADD", .22, ve.math("MULTIPLY", f, .5), borne=True), ve.n("BsdfTransparent", (.75, .92, 1)), ve.n("BsdfGlossy", (.8, .95, 1), .04)))
    ce = surf(np.array([5.72]), np.array([115.]))[0]
    pv = lier(bpy.data.objects.new("vitre_n", None))
    B = np.concatenate([surf(np.linspace(5.47, 5.97, 12), np.full(12, 97.), .01), surf(np.full(12, 5.97), np.linspace(97, 133, 12), .01), surf(np.linspace(5.97, 5.47, 12), np.full(12, 133.), .01), surf(np.full(12, 5.47), np.linspace(133, 97, 12), .01)])
    for o in (peau(5.47, 5.97, 97, 133, ve.m, 14, 24, .012), tube(B, .020, metal("cadre_v", (.60, .62, .66), .25), cotes=8)):
        bouge(o, lit_co(o) - ce)
        o.parent = pv
    n_ = Vector((surf(np.array([5.72]), np.array([115.]), .1)[0] - ce)).normalized()
    vs = lier(bpy.data.objects.new("visseuse", None))
    for o in (boite((0, 0, 0), (.13, .30, .14), uni("vs_j", (1, .55, .02), .4), biseau=.03), boite((0, .08, -.16), (.10, .10, .22), uni("vs_n", (.04, .04, .05), .5), biseau=.02), boite((0, .08, -.28), (.12, .18, .07), uni("vs_n2", (.04, .04, .05), .5), biseau=.02), tube([(0, -.14, 0), (0, -.34, 0)], .022, al, cotes=10)):
        o.parent = vs
    l = lampe((0, 0, 0), 9, (1, .9, .7), .05)
    c = Camera(32)
    k = 1.25

    def image(t):
        q = OUT(LI(t, .55, 1.15))
        C0 = ce + V(0, 0, 2.0)
        p = MIX(C0 + np.array(n_) * 1.0 + V(-.2, -.2, .3), C0, q)
        pv.matrix_world = Matrix.Translation(Vector(p)) @ rot(0, 25 * (1 - q), 20 * (1 - q)).to_4x4()
        vis = SS(t, 1.25, 1.5)
        pb = V(px + .05, py - .05, pz + .04 + .392 * k)
        R = rot(0, 0, -38)
        tg = C0 + V(-.16, -.26, .02) + V(.26 * math.floor(max(0, t - 1.5) * 2.2) * .5, 0, .06 * math.floor(max(0, t - 1.5) * 2.2) * .5)
        md = MIX(p + V(-.15, -.34, -.12), tg + V(-.10, -.38, -.03) + V(0, .012 * math.sin(t * 80), 0), vis)
        mg = p + V(.20, -.36, -.16)
        L = [np.array(R.transposed() @ Vector(x - pb)) / k for x in (mg, md)]
        b.pose(pb, R, k, (tuple(L[1]), tuple(L[0]), (-.085, 0, -.33), (.085, 0, -.33)), bouche=.15, yeux=.85, regard=(0, .1), sourcil=.0, tete=(-4, 0, 0))
        dv = Vector(tg - md).normalized()
        vs.matrix_world = Matrix.Translation(Vector(md)) @ (-dv).to_track_quat("Y", "Z").to_matrix().to_4x4() @ Matrix.Diagonal((.9, .9, .9, 1)) if vis > .1 else Matrix.Translation((0, 0, -50))
        l.location, l.data.energy = tg + V(-.05, -.25, .1), 9 * vis
        pose_cam(c, t, (0, (-10.5, -6.5, 3.2), (-5.5, -.4, 2.45)), (1.2, (-9.3, -4.6, 3.3), (-5.95, -.6, 2.60)), (d, (-8.9, -3.6, 3.2), (-5.95, -.65, 2.65)))
        return dict(vitre=tuple(C0 + V(0, 0, .5)))
    return image


def Mat_sol_hangar():
    m = Mat("sol_h")
    p = pos(m)
    b = m.bruit(p, .6, 7, .6)
    c = m.melange(m.plage(b, .35, .7), (.16, .18, .22), (.26, .28, .32))
    return m.fin(m.principe(c, m.plage(b, .4, .6, .45, .12), Coat_Weight=.3))


# ------------------------------------------------------------------ 16 : les vis
def vis_(r=.20, L=1.5, mat=None, tete_=.46, nom="vis"):
    """Vis à tête plate cruciforme, filetage hélicoïdal. Tête en z = 0, pointe vers −z."""
    nz, na = 220, 72
    z, a = np.meshgrid(np.linspace(-.16, -L, nz), np.linspace(0, 2 * np.pi, na), indexing="ij")
    pas = .115
    ph = (z / pas + a / (2 * np.pi)) % 1
    ra = r * (1 - .20 * np.abs(ph * 2 - 1)) * np.clip((L + z) / .12 + .45, 0, 1)
    fi = maillage(nom, np.stack([ra * np.cos(a), ra * np.sin(a), z], -1).reshape(-1, 3), grille(na, nz), mat)
    t = revolution([(0, .03), (.30 * tete_ / .46, .03), (tete_ - .03, .02), (tete_, -.01), (r, -.20), (0, -.20)], mat, cotes=64)
    n = uni("creux", (.03, .03, .035), .6)
    x = [boite((0, 0, .025), (.34, .075, .03), n), boite((0, 0, .025), (.075, .34, .03), n)]
    e = lier(bpy.data.objects.new(nom, None))
    for o in [fi, t] + x:
        o.parent = e
    return e


def vis(d, zoom=2.75):
    """90 vis alignées : 84 passent au rouge. Puis une trop fine, qui flotte dans son trou."""
    rendu(.35)
    studio(haut=(.03, .07, .17), bas=(.015, .03, .08), lueur=(.10, .30, .60), force=.6)
    panneau((-5, -5, 7), (0, 0, 0), 3, 900, (1, .95, .88), 2)
    panneau((6, -2, 6), (0, 0, 0), 2.5, 420, (.55, .80, 1), 2)
    sol(uni("table_v", (.035, .05, .09), .28, Coat_Weight=.5), -1.62, 80)
    ac = metal("acier_v", (.74, .76, .80), .20, .0, .2)
    nx, ny = 9, 10
    me = {}
    for nm, cl in (("r", (1, .07, .03)), ("v", (.10, 1, .30))):
        me[nm] = metal("vis_" + nm, cl, .25, 0, .1)
    bon = {(1, 1), (7, 2), (4, 4), (2, 7), (6, 8), (8, 5)}
    V_ = []
    mod = {k: vis_(.15, 1.1, m, .36, "mod" + k) for k, m in (("g", ac), ("r", me["r"]), ("v", me["v"]))}
    for e in mod.values():
        e.location = (0, 0, -60)
    for i in range(nx):
        for j in range(ny):
            if (i, j) in bon:
                t0 = 2.05
            else:
                t0 = .55 + .05 * i + .09 * j
            pa = lier(bpy.data.objects.new("v", None))
            co = {}
            for k, e in mod.items():
                if k == ("r" if (i, j) in bon else "v"):
                    continue
                g = lier(bpy.data.objects.new("vk", None))
                g.parent = pa
                for o in e.children:
                    q = lier(bpy.data.objects.new("vo", o.data))
                    q.parent, q.location = g, o.location
                    co.setdefault(k, []).append(q)
            pa.location = ((i - (nx - 1) / 2) * .62, (j - (ny - 1) / 2) * .78 + .6, -.52)
            V_.append((pa, co, t0, (i, j) in bon))
    # second plateau : la tôle percée en coupe, avec la vis trop fine
    Y = 120.0
    to = metal("tole_v", (.50, .56, .64), .30, .5, .3)
    LX, EP, RT = 2.6, 1.0, .30
    for s in (-1, 1):
        for z0, z1, mt in ((0, -.42, peinture("cadre_f", (.0, .30, .38), .3, .1)), (-.42, -1.25, to)):
            boite((s * (RT + LX / 2), Y + .55, (z0 + z1) / 2), (LX, 1.1, abs(z1 - z0) - .012), mt, biseau=.01)
        # filets du trou
        for i in range(11):
            f = fuseau([(s * RT, Y, -.10 - .105 * i), (s * (RT - .055), Y, -.10 - .105 * i)], [.05, .004], [.05, .004], to, haut=(0, 1, 0), n=4, cotes=12)
    fd = boite((0, Y + 1.15, -.62), (2 * RT + .2, .1, 1.3), uni("fond_tr", (.02, .03, .05), .8))
    gd, fi = vis_(.285, 1.35, me["v"], .50, "bonne"), vis_(.215, 1.35, me["r"], .50, "fine")
    panneau((-3, Y - 5, 4), (0, Y, -.4), 2.5, 520, (1, .95, .88), 1.5)
    panneau((4, Y - 3, 3), (0, Y, -.4), 2, 260, (.6, .85, 1), 1.5)
    boite((0, Y + 8, 0), (40, .2, 30), uni("fond_v", (.03, .07, .15), .9, emission=.5))
    c = Camera(34)

    def image(t):
        if t < zoom:
            gd.location = fi.location = (0, 0, -90)
            for pa, co, t0, ok in V_:
                e = t - t0
                on = e > 0
                for k, L in co.items():
                    for q in L:
                        q.hide_render = bool((k == "g") == on)
                pa.location.z = -.52 + .22 * math.exp(-5 * max(0, e)) * math.sin(min(3.14, max(0, e) * 12)) * on + (.55 * BACK(LI(t, 2.05, 2.35)) if ok else 0)
                pa.rotation_euler.z = 3 * math.exp(-4 * max(0, e)) * on
            u = LI(t, 0, zoom)
            pose_cam(c, t, (0, (1.5, -6.5, 3.4), (0, -.9, -.6)), (.7, (.5, -6.6, 7.0), (0, .25, -.6)), (zoom, (-.4, -5.6, 8.4), (0, .45, -.6)))
        else:
            e = t - zoom
            # la bonne vis d'abord (tient), remplacée par la fine (flotte et s'échappe)
            ch = .85
            k = SS(e, ch, ch + .2)
            gd.location, gd.rotation_euler = (-4.5 * k, Y, .02), (0, 0, 1.2 * e)
            en = OUT(LI(e, ch + .15, ch + .55))
            w = e - ch - .55
            a = .10 * math.sin(w * 15) * (w > 0)
            so = max(0, w - .75)
            cyc = so % 2.6
            mo = SS(cyc, 0, .55) * (1 - SS(cyc, 1.9, 2.3)) * 1.35
            fi.location = (.055 * math.sin(w * 15 + .7) * (w > 0), Y, 2.6 * (1 - en) + .03 + mo + .04 * abs(math.sin(w * 15)) * (w > 0))
            fi.rotation_euler = (0, a * (1 - .5 * SS(mo, .3, 1.2)), 4 * mo)
            pose_cam(c, e, (0, (.7, Y - 5.2, .9), (0, Y, -.38)), (ch + .6, (.2, Y - 4.6, .55), (0, Y, -.25)), (d - zoom, (-.3, Y - 5.3, .75), (0, Y, .05)))
        return dict(jeu=(.29, Y - .1, -.3), fine=(0, Y, .7))
    return image


ORDRE = dict(dehors=1, depart=2, parebrise=3, pression=4, genoux=5, plonge=6, pique=7, copilote=8, inerte=9, lacher=10, reacteur=11, pose_=12, vivant=13, retour=14, veille=15, vis=16)
SCENES = {k: globals()[k] for k in ORDRE}
