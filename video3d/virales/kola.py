"""Le forage de Kola. Sous-sol vu en coupe (plan y = 0, caméra du côté −y) ; le trou est élargi pour qu'on voie dedans."""
from decor import *

ROUILLE = ((.30, .085, .022), (.16, .045, .015), (.50, .19, .05))


def ouvrier(nom="o", habit=(.96, .40, .02), chapeau=(.95, .78, .05), peau=(.80, .47, .30)):
    b = Bonhomme(nom, habit, "aventurier", peau=peau, cheveux=(.10, .04, .015))
    for k, o in b.L.items():
        if k in ("lunettes", "verreg", "verred") or (k.startswith("meche") and o.location.z > .205):
            o.hide_render = True
    m = uni(nom + "_casque", chapeau, .25, Coat_Weight=.7)
    h = revolution([(.205, 0), (.205, .012), (.166, .022), (.163, .06), (.135, .115), (.08, .150), (.001, .162)], m, cotes=48)
    h.parent, h.location, h.rotation_euler = b.tete, (0, -.012, .205), (math.radians(8), 0, 0)
    a = fuseau([(0, -.14, .07), (0, -.06, .145), (0, .05, .145), (0, .13, .075)], .022, .02, m, haut=(1, 0, 0))
    a.parent = h
    return b


# ------------------------------------------------------------------ matières du sous-sol
def mat_sol(ech=1.0, haut=0.0, teintes=None):
    """Couches colorées ; attributs c (chaleur 0..1) et creux (0..1, plus sombre au fond du trou)."""
    T = teintes or ((.10, .065, .06), (.42, .19, .09), (.62, .33, .16), (.30, .16, .17), (.52, .27, .20), (.20, .15, .19), (.46, .30, .22))
    m = Mat("sous_sol")
    p = pos(m, ech)
    x = m.n("SeparateXYZ", p, sortie=None).outputs
    a = m.bruit(p, .35, 7, .6, .4)
    f = m.bruit(p, 5, 8, .7)
    z = m.math("ADD", x[2], m.math("ADD", m.math("MULTIPLY", a, 2.2), m.math("MULTIPLY", m.n("TexNoise", Vector=m.n("CombineXYZ", m.math("MULTIPLY", x[0], .22), 0.0, 0.0), Scale=1.0, sortie=0), 1.6)))
    k = m.math("FRACT", m.math("MULTIPLY", z, .155))
    n = len(T)
    r = m.rampe(k, *[((i + .0) / n, T[i]) for i in range(n)], (1, T[0]))
    fin = m.bruit(m.n("CombineXYZ", m.math("MULTIPLY", x[0], .15), 0.0, m.math("MULTIPLY", z, 2.4)), 2.0, 5, .7)
    c = m.melange(m.math("MULTIPLY", m.plage(fin, .42, .62), .55), r, m.melange(.5, r, (.12, .07, .06)))
    v = m.n("TexVoronoi", Vector=m.n("VectorMath", p, m.n("TexNoise", Vector=p, Scale=1.3, sortie=1), props={"operation": "ADD"}), Scale=.9, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    c = m.melange(m.plage(v, .03, .0, 0, .7), c, (.05, .03, .028))
    gr = m.n("TexVoronoi", Vector=p, Scale=9.0, sortie=None)
    c = m.melange(m.math("MULTIPLY", m.plage(gr.outputs[0], .20, .10), .16), c, (.80, .66, .55))
    ch = m.attr("c")
    c = m.melange(m.attr("creux"), c, m.melange(.62, c, (.012, .008, .010)))
    em = m.rampe(ch, (0, (0, 0, 0)), (.35, (.28, .018, .004)), (.7, (1, .10, .008)), (1, (1, .32, .03)))
    h = m.math("ADD", m.math("MULTIPLY", f, .5), m.math("ADD", m.math("MULTIPLY", fin, .6), m.math("MULTIPLY", m.plage(v, 0, .06), .5)))
    return m.fin(m.principe(c, .85, normale=relief_(m, h, .75, .10), emission=em, force=m.math("MULTIPLY", ch, m.math("ADD", .55, m.math("MULTIPLY", f, 1.1)))))


class Sol:
    """Coupe du terrain entre z0 (bas) et z1 (haut). trou(z) → (centre x, demi-largeur)."""

    def __init__(self, z0, z1, X=9.0, nz=360, mat=None, n=46, prof=1.0):
        self.z, self.X, self.n, self.pr = np.linspace(z0, z1, nz), X, n, prof
        nx = 2 * n + 41
        self.o = maillage("coupe_sol", np.zeros((nx * nz, 3)), grille(nx, nz), mat or mat_sol(), attrs=("c", "creux"))
        self.th = np.linspace(-np.pi / 2, np.pi / 2, 41)
        self.ex = np.linspace(0, 1, n) ** 1.6

    def pose(self, trou, chaud=None):
        z = self.z
        cx, w = trou(z)
        cx, w = np.broadcast_to(cx, z.shape)[:, None], np.maximum(np.broadcast_to(w, z.shape), 1e-3)[:, None]
        L = cx - w - (self.X + cx - w) * self.ex[None, ::-1]
        D = cx + w + (self.X - cx - w) * self.ex[None]
        Xm = cx + w * np.sin(self.th)[None]
        Ym = w * np.cos(self.th)[None] * self.pr
        x = np.concatenate([L, Xm, D], 1)
        y = np.concatenate([0 * L, Ym, 0 * D], 1)
        cr = np.concatenate([0 * L, np.clip(np.cos(self.th)[None] * 1.4, 0, 1) * np.minimum(1, w * 4), 0 * D], 1)
        zz = z[:, None] * np.ones(x.shape[1])
        c = np.zeros(x.shape) if chaud is None else np.clip(chaud(x, zz, np.abs(x - cx) - w), 0, 1)
        bouge(self.o, np.stack([x, y, zz], -1).reshape(-1, 3), c=c.ravel(), creux=cr.ravel())


def neige_sol(z=0.0, t=200, y0=0.0, avant=0, coul=(.86, .91, .97)):
    """Toundra enneigée, derrière la coupe."""
    x, y = np.meshgrid(np.linspace(-60, 60, 200), np.concatenate([[y0 - avant], y0 + np.geomspace(.1, t, 130)]))
    h = (.9 * fbm(x * .10, y * .10, 5, 3) + .15 * fbm(x * .9, y * .9, 3, 4)) * SS(y - y0, .5, 9)
    m = Mat("neige")
    b = m.bruit(pos(m), .5, 6, .6)
    c = m.melange(m.plage(b, .52, .66), coul, (.34, .27, .17))
    return maillage("neige", np.stack([x, y, z + h], -1).reshape(-1, 3), grille(200, 131), m.fin(m.principe(c, .8, normale=relief_(m, m.bruit(pos(m), 4, 6, .7), .4, .1)), brume=((.72, .80, .92), 70, .85)))


def ciel_nord(expo=.35, nuages=.55, **k):
    rendu(expo)
    ciel(**{**dict(sol=(-.6, .9, .22), zenith=(.05, .20, .58), horizon=(.98, .72, .50), bas=(.70, .76, .86), nuages=nuages, ech=1.0, force=1.15, teinte_nuage=(1, .90, .84)), **k})
    soleil((.55, .55, -.42), 3.6, (1, .80, .60), .03)
    soleil((-.3, .8, -.5), 1.1, (.6, .78, 1), .3)


class Capot:
    """Le couvercle de Kola : plaque ronde rouillée, 12 boulons, sur un col en béton."""

    def __init__(self, r=1.0):
        ro = Mat("rouille")
        p = pos(ro, 1.6, True)
        a, b = ro.bruit(p, 1.6, 8, .65), ro.bruit(p, 9, 8, .72)
        c = ro.rampe(ro.math("ADD", ro.math("MULTIPLY", a, .6), ro.math("MULTIPLY", b, .4)), (.30, ROUILLE[1]), (.48, ROUILLE[0]), (.62, ROUILLE[2]), (.72, (.62, .30, .10)))
        ro.fin(ro.principe(c, .8, .25, normale=relief_(ro, ro.math("ADD", b, a), .7, .03)))
        e = self.e = lier(bpy.data.objects.new("capot", None))
        L = [revolution([(0, .10), (.30, .10), (.33, .14), (.78 * r, .14), (.82 * r, .10), (1.18 * r, .10), (1.22 * r, .07), (1.22 * r, -.02), (0, -.02)], ro.m, cotes=96),
             revolution([(0, .30), (.16, .30), (.19, .27), (.19, .10), (0, .10)], ro.m, cotes=40)]
        for i in range(12):
            q = i / 12 * 2 * np.pi
            h = revolution([(0, .22), (.085, .22), (.10, .20), (.10, .10), (0, .10)], ro.m, cotes=6)
            h.data.polygons.foreach_set("use_smooth", np.zeros(len(h.data.polygons), bool))
            h.location, h.rotation_euler = (1.0 * r * math.cos(q), 1.0 * r * math.sin(q), 0), (0, 0, q * 3.1)
            L.append(h)
        for o in L:
            o.parent = e
        self.col = revolution([(1.0 * r, -.02), (1.45 * r, -.02), (1.5 * r, -.08), (1.55 * r, -.60), (1.0 * r, -.60)], beton("col", (.50, .48, .45), 1.3), cotes=80)


def ruines(z=-.55, n=110, devant=True):
    """Gravats, dalles et ferraille autour du couvercle."""
    r = np.random.default_rng(7)
    ca = caillou(beton("gravat", (.48, .46, .43), 2, objet=True), 3, 1.0, 20)
    a, d = r.uniform(0, 6.283, n), 2.0 + 9 * r.random(n) ** 1.3
    P = np.stack([d * np.cos(a), d * np.sin(a), np.full(n, z + .03)], 1)
    k = ((P[:, 1] > -3.6) | (np.abs(P[:, 0]) > 1.5)) if devant else P[:, 1] > .5
    semis("gravats", ca, P[k], (.06 + .36 * r.random(n) ** 3)[k], a[k])
    fe = uni("fer", (.16, .055, .02), .75, .4)
    for i in range(9):
        x, y = r.uniform(-5, 5), r.uniform(1.8, 7)
        t = np.linspace(0, 1, 14)
        tube(np.stack([x + t * r.uniform(-.8, .8) + .2 * np.sin(t * 6 + i), y + .15 * np.cos(t * 5), z + t * r.uniform(.8, 2.0) - .3 * t ** 3], 1), .03, fe)
    be = beton("dalle", (.44, .43, .41), .8)
    for x, y, l, h, w, g in ((-4.4, 6.5, 3.2, 3.4, .4, 8), (3.6, 8, 4.6, 2.2, .4, -6), (.2, 11, 5.5, 4.6, .4, 3)):
        o = boite((x, y, z + h / 2 - .2), (l, w, h), be, biseau=.06)
        o.rotation_euler = (math.radians(g), 0, math.radians(g * 2))
    return fe


# ------------------------------------------------------------------ 1 : le couvercle, et le trou dessous
def capot(d, plonge=1.35):
    ciel_nord()
    neige_sol(-.55)
    Capot()
    ruines(devant=False)
    S = Sol(-70, -.55, X=12, nz=900)
    S.pose(lambda z: (0 * z, .62))
    so = boite((0, 4, -.62), (24, 8, .1), uni("dessous", (.3, .25, .2), .9))
    so.hide_render = True
    g = Points("lueurs", 40, brille("lueurs", (1, .45, .1), 3))
    k = np.random.default_rng(3).random((40, 4))
    g.pose(np.stack([(k[:, 0] - .5) * .9, .1 + .3 * k[:, 1], -5 - 60 * k[:, 2]], 1), .02 + .03 * k[:, 3])
    lu = lampe((0, -2.5, -10), 0, (1, .80, .6), 1.0)
    c = Camera(32)

    def image(t):
        u = LI(t, 0, plonge)
        e = LI(t, plonge, d)
        if t < plonge:
            c.pose(MIX(V(1.5, -3.9, 2.9), V(.5, -6.2, 1.5), u ** 1.5), MIX(V(.0, .25, .05), V(0, 0, -.5), u ** 1.5), focale=32)
        else:
            z = -.5 - 62 * e ** 1.7
            c.pose((.5 * (1 - e), -6.2 - 1.2 * SS(e, 0, .4), z + 2.0 - 1.6 * SS(e, 0, .25)), (0, 0, z), focale=32, tremble=.5 * e, t=t)
            lu.location, lu.data.energy = (1.2, -4.5, z + 1), 420 * SS(e, 0, .2)
        return dict(capot=(0, 0, .2))
    return image


# ------------------------------------------------------------------ 2 : une assiette ; l'Everest y rentre
def everest(h=8.85, w=1.5, nz=90, na=80, g=4):
    """Montagne pointue, base en z = 0."""
    a, z = np.meshgrid(np.linspace(0, 2 * np.pi, na + 1), np.linspace(0, 1, nz))
    r = w * (1 - z) ** .80 * (1 + .30 * (1 - z * .4) * fbm(np.cos(a) * 1.8 + 5, np.sin(a) * 1.8 + z * 5.0, 5, g, crete=True) - .18)
    r[-1] = .01
    co = np.stack([r * np.cos(a), r * np.sin(a), z * h * (1 + 0 * a)], -1)
    co[:, -1] = co[:, 0]
    m = Mat("montagne")
    p = pos(m, 1.0, True)
    zz = m.n("SeparateXYZ", p, sortie=2)
    b = m.bruit(p, 2.2, 8, .65)
    n = m.plage(m.math("ADD", zz, m.math("MULTIPLY", m.math("SUBTRACT", b, .5), 5.0)), h * .30, h * .42)
    c = m.melange(m.plage(b, .35, .65), (.10, .095, .11), (.34, .30, .29))
    c = m.melange(n, c, (.90, .94, 1.0))
    return maillage("everest", co.reshape(-1, 3), grille(na + 1, nz), m.fin(m.principe(c, .8, normale=relief_(m, b, .9, .18))))


def assiette(d, mont=1.75):
    """Le trou de face, l'assiette se pose pile dessus ; puis la coupe, avec l'Everest qui y descend."""
    ciel_nord()
    neige_sol(0, y0=0)
    P = 12.26
    S = Sol(-32, 0, X=16, nz=700)
    W = 2.5
    S.pose(lambda z: (0 * z, np.where(z > -P, W, .001)))
    E = everest(8.85, 2.35)
    b = ouvrier()
    # premier temps, loin à droite : le trou vu de dessus
    O = V(260, 0, 0)
    col = revolution([(.62, 0), (1.5, .0), (1.55, -.05), (1.55, -.2)], metal("bride", (.42, .40, .38), .4, .2, .7), cotes=80)
    bo = [revolution([(0, .14), (.09, .14), (.10, 0)], metal("boulon", (.5, .48, .46), .35, 0, .6), cotes=6) for _ in range(8)]
    for i, q in enumerate(bo):
        q.location = O + V(1.18 * math.cos(i * .785 + .4), 1.18 * math.sin(i * .785 + .4), .02)
    pu = revolution([(.62, 0), (.60, -5), (0, -5)], uni("noir_p", (.008, .006, .006), .9), cotes=60)
    so = disque(9, beton("sol_a", (.50, .47, .44), 1.0), -.06)
    for o in (col, pu, so):
        o.location = O + V(0, 0, o.location.z)
    so.data.transform(Matrix.Translation((0, 0, 0)))
    po = uni("porcelaine", (.96, .96, .94), .12, Coat_Weight=1)
    a = revolution([(0, .03), (.40, .03), (.46, .06), (.70, .14), (.72, .155), (.70, .165), (.45, .09), (.39, .06), (0, .06)], po, cotes=80)
    fi = rond(.60, .008, uni("filet_a", (.05, .22, .65), .2, Coat_Weight=1), n=90)
    fi.parent, fi.location, fi.scale = a, (0, 0, .132), (1, 1, .6)
    panneau(tuple(O + V(-3, -4, 6)), tuple(O), 3, 700, (1, .9, .8))
    c = Camera(34)

    def image(t):
        e = t - .62
        z = 3.6 * (1 - LI(t, 0, .62) ** 2)
        wob = math.exp(-6 * e) * math.sin(e * 34) * 5 if e > 0 else 20 * (1 - t / .62)
        a.matrix_world = Matrix.Translation(Vector(O + V(0, 0, .02 + z))) @ rot(wob, wob * .6, 0).to_4x4()
        u = LI(t, mont, d)
        ze = MIX(3.0, -P + 0, SS(u, .05, .80)) + .12 * math.exp(-9 * max(0, u - .8)) * (u > .8) * abs(math.sin((u - .8) * 40))
        E.location = (0, .05, ze)
        b.pose((-3.9, .9, .392 * 1.9), rot(0, 0, 180 - 40), 1.9, "pousse" if u < .1 else "debout", bouche=.5, yeux=1.15, regard=(.5, -.8), tete=(14, 0, 0))
        if t < mont:
            c.pose(O + V(.6, -3.6 + .5 * t, 4.6 - .3 * t), O + V(0, 0, .1), focale=34)
        else:
            pose_cam(c, t, (mont, (1.5, -19, 1.5), (0, 0, 1.0)), (MIX(mont, d, .75), (1.0, -26.5, -5.4), (0, 0, -6.2)), (d, (.6, -25.5, -6.0), (0, 0, -6.6)))
        return dict(ass=tuple(O + V(0, 0, .2)), haut=(W + .4, 0, 0), som=(W + .4, 0, -P + 8.85), fond=(W + .4, 0, -P), a1=tuple(O + V(-.62, 0, .1)), a2=tuple(O + V(.62, 0, .1)))
    return image


# ------------------------------------------------------------------ 3 : la tour de forage
def tour(h=11.0, coul=(.80, .06, .03)):
    e = lier(bpy.data.objects.new("tour", None))
    m, g = peinture("tour_p", coul, .35, .35), metal("tour_g", (.45, .46, .48), .4, 0, .5)
    L = []
    f = lambda z: 1.75 - 1.15 * z / h
    C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for x, y in C:
        L.append(tube([(x * f(0), y * f(0), 0), (x * f(h), y * f(h), h)], .11, m, cotes=10))
    N = 7
    Z = [h * (1 - (1 - i / N) ** 1.25) for i in range(N + 1)]
    for i in range(N + 1):
        for (x, y), (u, v) in zip(C, C[1:] + C[:1]):
            L.append(tube([(x * f(Z[i]), y * f(Z[i]), Z[i]), (u * f(Z[i]), v * f(Z[i]), Z[i])], .055, m, cotes=8))
            if i < N:
                L.append(tube([(x * f(Z[i]), y * f(Z[i]), Z[i]), (u * f(Z[i + 1]), v * f(Z[i + 1]), Z[i + 1])], .04, g, cotes=6))
                L.append(tube([(u * f(Z[i]), v * f(Z[i]), Z[i]), (x * f(Z[i + 1]), y * f(Z[i + 1]), Z[i + 1])], .04, g, cotes=6))
    L += [boite((0, 0, h + .12), (1.5, 1.5, .24), m, biseau=.04), boite((0, 0, h + .45), (.5, .9, .5), g, biseau=.05)]
    for o in L:
        o.parent = e
    return e


def flocons(n=260, g=1, boite_=(16, 14, 14)):
    r = np.random.default_rng(g)
    k = r.random((n, 4))
    P = Points("flocons", n, uni("flocon", (1, 1, 1), .6, emission=.5))

    def pose(t, c=(0, 0, 0)):
        q = (k[:, :3] + np.array([.05, 0, -.16]) * t * (.6 + .8 * k[:, 3:])) % 1 - .5
        P.pose(q * np.array(boite_) + np.asarray(c, float), .018 + .025 * k[:, 3])
    return pose


def urss(d):
    """1970 : la tour se dresse, le trépan descend et entre dans le sol gelé."""
    ciel_nord(expo=.35)
    neige_sol(0, y0=0)
    S = Sol(-9, 0, X=14, nz=260)
    T = tour()
    T.location = (0, 2.0, 0)
    tu, tete_ = tige(6.6)
    F = flocons()
    be = uni("bardage", (.16, .34, .46), .5)
    for x, y, l, h, p in ((-6.0, 7.5, 5.0, 2.6, 3), (5.6, 9.5, 4.5, 3.2, 3)):
        boite((x, y, h / 2), (l, p, h), be, biseau=.05)
        boite((x, y, h + .12), (l + .3, p + .3, .24), uni("toit_n", (.92, .95, 1), .8), biseau=.1)
        for i in range(3):
            boite((x - l / 3 + i * l / 3, y - p / 2 - .02, h * .55), (.7, .06, .7), brille("fenetre", (1, .72, .30), 2.2))
    dr = Mat("drapeau")
    dr.fin(dr.principe((.85, .012, .01), .6, Sheen_Weight=.4))
    X, Z = np.meshgrid(np.linspace(0, 2.2, 40), np.linspace(0, 1.3, 14))
    fl = maillage("drapeau", np.stack([X, 0 * X, Z], -1).reshape(-1, 3), grille(40, 14), dr.m)
    fl.location = (.0, 2.0, 12.9)
    tube([(0, 2, 11.5), (0, 2, 14.3)], .05, metal("mat", (.7, .7, .7), .3))
    O = [ouvrier("o1"), ouvrier("o2", (.05, .32, .70), (.95, .95, .95), (.86, .60, .44))]
    Fu = Fumee(50, (.9, .93, .97), .5, .35, g=6)
    E = Eclats(90, roche("eclat_r", ((.20, .13, .10), (.34, .24, .18), (.08, .05, .045)), 3), forme="bloc", g=2)
    r = np.random.default_rng(8)
    v = r.normal(0, 1, (90, 3)) * [1.4, 1.0, .6] + [0, -.5, 3.2]
    a = r.random(90)
    c = Camera(32)
    touche = d * .50

    def image(t):
        z = MIX(5.0, .2, SS(t, .2, touche)) if t < touche else .2 - 5.2 * LI(t, touche, d) ** 1.1
        S.pose(lambda q: (0 * q, np.where(q > z - .15, .48, .001)))
        tu.location, tete_.e.location = (0, .05, z), (0, .05, z)
        tete_.tourne(t * 420)
        F(t)
        bouge(fl, np.stack([X, .22 * np.sin(X * 3.2 - t * 9) * X / 2.2, Z + .10 * np.sin(X * 2.4 - t * 7) * X / 2.2], -1).reshape(-1, 3))
        q = max(0, t - touche)
        ph = (a + q / .8) % 1 * .8
        E.pose(np.maximum(V(0, -.1, 0) + v * ph[:, None] + V(0, 0, -5) * ph[:, None] ** 2, [-99, -99, .03]), a * 9 + ph * 12, (.05 + .12 * a) * (q > ph))
        Fu.jet((0, -.1, .1), (0, -.4, 1.6), t, .9, .15, .8, .6, .5, debut=touche)
        for i, (b, x) in enumerate(zip(O, (-2.7, 2.7))):
            b.pose((x, .4, .392 * 1.9), rot(0, 0, 180 + (35 if x < 0 else -35)), 1.9, mele("debout", "victoire", SS(t, touche + .2 + .2 * i, touche + .5 + .2 * i)), bouche=.3 + .5 * SS(t, touche, touche + .4), regard=(0, .4), tete=(-8, 0, 0))
        pose_cam(c, t, (0, (-3.5, -17, 9.0), (0, 2, 8.2)), (touche, (-1.5, -14, 2.2), (0, 0, 2.6)), (d, (.6, -14.5, .2), (0, 0, -1.2)))
        return dict(tour=(0, 2, 11))
    return image


# ------------------------------------------------------------------ l'outil de forage
class Trepan:
    """Trépan à trois cônes dentés, pointe vers le bas à z = 0, collerette en z = 1,5."""

    def __init__(self, k=.44):
        self.e = lier(bpy.data.objects.new("trepan", None))
        self.r = lier(bpy.data.objects.new("trepan_r", None))
        self.r.parent = self.e
        ac, ja = metal("trepan_a", (.46, .48, .52), .28, 0, .5), peinture("trepan_j", (.90, .50, .03), .35, .25)
        L = [revolution([(.40, 1.75), (.62, 1.70), (.66, 1.5), (.95, 1.20), (.98, .85), (.55, .70), (0, .70)], ja, cotes=48)]
        self.C = []
        for i in range(3):
            a = i * 2 * np.pi / 3
            j = fuseau([(.62 * math.cos(a), .62 * math.sin(a), 1.1), (.82 * math.cos(a), .82 * math.sin(a), .75), (.80 * math.cos(a), .80 * math.sin(a), .42)], [.34, .32, .24], [.26, .24, .20], ja, haut=(0, 0, 1), n=12)
            L.append(j)
            g = lier(bpy.data.objects.new("cone", None))
            g.parent = self.r
            co = revolution([(0, 0), (.16, .04), (.36, .22), (.50, .46), (.50, .60), (.30, .70), (0, .72)], ac, cotes=40)
            co.parent = g
            P, R_ = [], []
            for r_, z_, n in ((.17, .03, 5), (.34, .18, 9), (.49, .42, 12), (.52, .58, 12)):
                for q in range(n):
                    b = q / n * 2 * np.pi + z_ * 5
                    p = V(r_ * math.cos(b), r_ * math.sin(b), z_)
                    t = fuseau([p * .9, p + V(math.cos(b), math.sin(b), -.55) * .13], [.07, .02], [.07, .035], ac, n=4, cotes=8, haut=(0, 0, 1))
                    t.parent = g
            d_ = Vector((math.cos(a) * .86, math.sin(a) * .86, .62))
            self.M = None
            self.C.append((g, Matrix.Translation((.02 * math.cos(a), .02 * math.sin(a), .10)) @ d_.to_track_quat("Z", "Y").to_matrix().to_4x4()))
        for o in L:
            o.parent = self.r
        self.e.scale = (k, k, k)

    def tourne(self, deg):
        self.r.rotation_euler = (0, 0, math.radians(-deg))
        for g, M in self.C:
            g.matrix_local = M @ rot(0, 0, deg * 1.7).to_4x4()


def tige(L=20, r=.17, k=.44, pas=3.0, verre_=False):
    """Train de tiges au-dessus du trépan (bas en z = 0). Renvoie (tiges, trépan)."""
    ac = metal("tige", (.55, .57, .60), .3, .2, .45)
    e = lier(bpy.data.objects.new("tiges", None))
    o = [tube([(0, 0, 1.7 * k), (0, 0, L)], r, ac, cotes=24)]
    for z in np.arange(1.7 * k + 1.2, L, pas):
        o.append(revolution([(r, -.28), (r * 1.35, -.22), (r * 1.35, .22), (r, .28)], ac, cotes=24))
        o[-1].location = (0, 0, z)
    for q in o:
        q.parent = e
    return e, Trepan(k)


# ------------------------------------------------------------------ 4 et 8 : le tuyau se tord et casse
class TuyauMou:
    """Tuyau marqué d'une bande rouge en hélice : on voit la torsion."""

    def __init__(self, z0, z1, r=.30, n=360, c=40):
        self.z, self.r, self.c = np.linspace(z0, z1, n), r, c
        m = Mat("tuyau")
        p = pos(m, 1, True)
        b = m.bruit(p, 3, 6, .6)
        k = m.plage(m.attr("bande"), .45, .55)
        co = m.melange(k, m.melange(m.plage(b, .4, .7), (.58, .60, .63), (.34, .35, .38)), (.85, .03, .015))
        ch = m.attr("c")
        m.fin(m.principe(co, .28, m.math("SUBTRACT", 1.0, m.math("MULTIPLY", k, .8)), emission=(1, .12, .01), force=m.math("MULTIPLY", ch, 1.6)))
        self.o = maillage("tuyau", np.zeros((n * c, 3)), np.array([(i * c + j, i * c + (j + 1) % c, (i + 1) * c + (j + 1) % c, (i + 1) * c + j) for i in range(n - 1) for j in range(c)]), m.m, attrs=("bande", "c"))
        a = np.linspace(0, 2 * np.pi, c, endpoint=False)
        self.a = a
        bouge(self.o, bande=np.tile((np.abs(a - np.pi) < .42) * 1.0, n))

    def pose(self, tord, axe=None, pince=None, chaud=None, dz=0.0):
        """tord(z) : angle en radians ; axe(z) → (x, y) ; pince(z) : facteur de rayon."""
        z = self.z
        A = self.a[None] + tord(z)[:, None]
        r = self.r * (pince(z) if pince else np.ones_like(z))[:, None]
        x, y = axe(z) if axe else (0 * z, 0 * z)
        bouge(self.o, np.stack([x[:, None] + r * np.cos(A), y[:, None] + r * np.sin(A), (z + dz)[:, None] * np.ones_like(A)], -1).reshape(-1, 3), c=np.repeat(chaud(z) if chaud else 0 * z, self.c))


def coupe_lum(expo=.35, fond=(.05, .03, .04)):
    """Éclairage d'une coupe sous terre : chaud d'un côté, froid de l'autre."""
    rendu(expo)
    m = Mat("nuit", monde=True)
    m.t.links.new(m.n("Background", (.75, .62, .55), .42), m.sortie.inputs[0])
    return [panneau((-5, -7, 5), (0, 0, 0), 4, 1000, (1, .84, .66), 1.6), panneau((5.5, -6, -2), (0, 0, 0), 3, 480, (.50, .74, 1), 1.6)]


def suit(P, z):
    for p, h in zip(P, (5, -2)):
        p.location.z = z + h


def casse(d, rompt=1.55):
    P = coupe_lum()
    S = Sol(-9, 9, X=8, nz=300)
    S.pose(lambda z: (0 * z, .85))
    H, B = TuyauMou(0, 9), TuyauMou(-9, 0)
    et = Points("et", 150, brille("et", (1, .65, .2), 12))
    k = np.random.default_rng(3)
    v, q = k.normal(0, 1, (150, 3)), k.random(150)
    l = lampe((0, -1.5, 0), 0, (1, .4, .1), .4)
    c = Camera(36)

    def image(t):
        u = LI(t, 0, rompt)
        e = t - rompt
        ten = u ** 1.4
        w = lambda z: np.exp(-(z / 1.1) ** 2)
        tot = 16 * ten
        ts = lambda s: (lambda z: t * 6 * (s > 0) * (1 if e < 0 else 1) + (tot * (.5 + .5 * np.tanh(z * 1.1)) if e < 0 else tot * (.5 + .5 * np.tanh(z * 1.1)) * math.exp(-3 * e) + (9 * e if s > 0 else -4 * e)))
        flam = (lambda z: (.30 * ten * w(z) * np.sin(z * 2.3 + t * 7), .12 * ten * w(z) * np.cos(z * 2.3 + t * 7)))
        pi = lambda z: 1 - .55 * ten * w(z * 1.5)
        g = max(0, e)
        ax2 = lambda z: (np.sin(z * 1.2 + 1) * .25 * min(1, g * 3) * np.exp(-np.abs(z) / 2), 0 * z - .2 * min(1, g * 3) * np.exp(-np.abs(z)))
        H.pose(ts(1), flam if e < 0 else ax2, pi, lambda z: ten * w(z) * math.exp(-2.5 * g), dz=.9 * OUT(min(1, g * 3)))
        B.pose(ts(-1), flam if e < 0 else ax2, pi, lambda z: ten * w(z) * math.exp(-2.5 * g), dz=-.2 * min(1, g * 8) - 9 * g * g)
        et.pose(v * (1 - math.exp(-5 * g)) * 1.1 + V(0, -.3, -3) * g * g, .03 * q * max(0, 1 - g / .5) * (e > 0))
        l.data.energy = 260 * ten if e < 0 else 1400 * math.exp(-7 * e)
        c.pose((1.4 - .8 * u, -9.5 + 2.6 * u, .8), (0, 0, 0), tremble=.5 * ten + (3 * math.exp(-5 * e) if e > 0 else 0), t=t)
        return dict(c=(.5, 0, 0))
    return image


# ------------------------------------------------------------------ 5 : seule la pointe tourne
def pointe(d):
    P = coupe_lum()
    S = Sol(-5, 7, X=7, nz=260)
    K = 1.0
    te = Trepan(K)
    co = Mat("tuyau_v")                                                       # tuyau fendu : on voit la boue descendre dedans
    L = 8.0
    a = np.linspace(math.radians(-28), math.radians(208), 40)
    z = np.linspace(1.7, L, 2)
    A, Z = np.meshgrid(a, z)
    ac = metal("tige_o", (.55, .57, .60), .3, .2, .4)
    o = maillage("demi_tige", np.stack([.50 * np.cos(A), .50 * np.sin(A), Z], -1).reshape(-1, 3), grille(40, 2), ac)
    o.modifiers.new("e", "SOLIDIFY").thickness = .09
    tu = lier(bpy.data.objects.new("turbine", None))                         # la turbine : aubes qui tournent avec la pointe
    lai = metal("laiton", (.95, .55, .15), .2, 0, .1)
    for j in range(4):
        for i in range(8):
            q = i / 8 * 2 * np.pi
            p = fuseau([(0, 0, 0), (.20 * math.cos(q), .20 * math.sin(q), .03), (.38 * math.cos(q), .38 * math.sin(q), .10)], [.10, .10, .09], [.02, .02, .015], lai, n=8, cotes=10)
            p.parent, p.location = tu, (0, 0, 2.3 + j * .55)
    ax = tube([(0, 0, 1.6), (0, 0, 4.4)], .09, lai, cotes=16)
    lampe((.4, -2.6, 2.0), 260, (1, .85, .65), .5)
    bo = Points("boue", 900, uni("boue", (.45, .22, .07), .35, Coat_Weight=.5))
    b2 = Points("boue2", 900, uni("boue2", (.22, .12, .06), .5))
    k = np.random.default_rng(4).random((900, 4))
    E = Eclats(70, mat_sol(2.0), forme="bloc", g=5)
    c = Camera(36)

    def image(t):
        zt = -.3 - .9 * t / d
        S.pose(lambda q: (0 * q, np.where(q > zt + .15, 1.12, np.where(q > zt - .15, 1.12 * np.sqrt(np.clip((q - zt + .15) / .3, 0, 1)), .001))))
        te.e.location = (0, .1, zt)
        te.tourne(t * 620)
        o.location = (0, .1, zt)
        tu.location, tu.rotation_euler = (0, .1, zt), (0, 0, -math.radians(t * 620))
        ax.location = (0, .1, zt)
        q = (k[:, 0] + t * .95) % 1
        r, an = .30 * np.sqrt(k[:, 1]) + .10, k[:, 2] * 6.283 - t * 5 * (1 - q)
        bo.pose(np.stack([r * np.cos(an), .1 + r * np.sin(an), zt + L - q * (L - 1.0)], 1), (.035 + .035 * k[:, 3]) * (k[:, 3] < .45))
        q = (k[:, 0] + t * .55) % 1
        r, an = .60 + .42 * np.sqrt(k[:, 1]), k[:, 2] * 6.283 + t
        bo2 = np.stack([r * np.cos(an), .1 + np.maximum(r * np.sin(an), -.25 * r), zt + .1 + q * 8], 1)
        b2.pose(bo2, .03 + .05 * k[:, 3])
        E.pose(bo2[:70] + V(0, -.1, 0), q[:70] * 12, .05 + .12 * k[:70, 3])
        u = t / d
        c.pose((2.6 - 1.6 * u, -9.6 + 1.2 * u, 2.8 - 1.2 * u), (0, 0, 1.9 - .7 * u), tremble=.35, t=t, flou=8.8, ouv=2.0)
        return dict(pointe=(.9, -.3, zt + .6), boue=(.45, -.1, zt + 4.6), fixe=(.55, 0, zt + 5.4))
    return image


# ------------------------------------------------------------------ 6 : les fossiles ; 7 : l'eau
def grotte(expo=.4):
    rendu(expo, verre=6)
    m = Mat("grotte", monde=True)
    m.t.links.new(m.n("Background", (.45, .55, .75), .40), m.sortie.inputs[0])
    panneau((-4, -5, 5), (0, 1, 1), 3, 700, (1, .84, .62), 1.4)
    panneau((5, -4, 2), (0, 1, 1), 2, 260, (.45, .70, 1), 1.6)
    X, Z = np.meshgrid(np.linspace(-9, 9, 170), np.linspace(-4, 9, 130))
    Y = 1.6 + .9 * fbm(X * .35 + 3, Z * .35, 6, 5, crete=True) + .5 * ((X / 7) ** 2)
    ro = mat_sol(.8, teintes=((.14, .10, .13), (.30, .20, .22), (.46, .30, .24), (.24, .17, .24), (.56, .36, .26), (.18, .14, .20)))
    o = maillage("paroi", np.stack([X, Y - 1.6 + 1.2, Z], -1).reshape(-1, 3), grille(170, 130), ro, attrs=("c", "creux"))
    x, y = np.meshgrid(np.linspace(-9, 9, 120), np.linspace(-9, 3.5, 90))
    maillage("sol_g", np.stack([x, y, .25 * fbm(x * .5, y * .5, 5, 8)], -1).reshape(-1, 3), grille(120, 90), ro, attrs=("c", "creux"))
    return o


def fossiles(d, loupe=1.6):
    """Une pierre s'ouvre ; à la loupe, de minuscules fossiles dorés."""
    grotte()
    b = ouvrier()
    K = 2.6
    ge = caillou(mat_sol(1.4, teintes=((.20, .15, .18), (.36, .26, .26), (.28, .20, .24), (.44, .30, .26))), 5, 1.0, 64)
    try:
        bpy.context.scene.collection.objects.link(ge)
    except RuntimeError:
        pass
    ge.hide_render = False
    # la face polie où dorment les fossiles
    fa = revolution([(0, 0), (.62, 0), (.66, -.03)], roche("face_p", ((.16, .11, .14), (.30, .21, .22), (.07, .05, .07)), 3, bump=.2, rug=.25), cotes=60)
    r = np.random.default_rng(12)
    do = metal("fossile", (1.0, .66, .22), .25, 0, .15)
    dm = uni("fossile2", (1, .82, .45), .35, .4, emission=.25)
    FF = lier(bpy.data.objects.new("fossiles", None))
    fa.parent = FF
    n = 0
    for _ in range(400):
        if n >= 17:
            break
        x, y = r.uniform(-.52, .52, 2)
        if math.hypot(x, y) > .52 or any(math.hypot(x - q[0], y - q[1]) < .17 for q in (F_ for F_ in getattr(fossiles, "_p", []))):
            continue
        fossiles._p = getattr(fossiles, "_p", []) + [(x, y)]
        s, a = r.uniform(.05, .085), r.uniform(0, 6.28)
        if n % 3 == 0:                                                       # spirale
            q = np.linspace(0, 5.2 * np.pi, 70)
            ra = s * (q / q[-1]) ** 1.1
            o = tube(np.stack([x + ra * np.cos(q + a), y + ra * np.sin(q + a), np.full(70, .012)], 1), .004 + .016 * (q / q[-1]), do, cotes=8)
        elif n % 3 == 1:                                                     # boule piquante
            o = sphere((x, y, .01), s * .62, dm, s=24)
            for i in range(14):
                w = i / 14 * 6.283
                z = fuseau([(x + s * .5 * math.cos(w), y + s * .5 * math.sin(w), .015), (x + s * 1.15 * math.cos(w), y + s * 1.15 * math.sin(w), .015)], [.008, .002], [.008, .002], do, n=4, cotes=6)
                z.parent = FF
        else:                                                                # petit bâton segmenté
            o = lier(bpy.data.objects.new("seg", None))
            for i in range(7):
                z = sphere((x + (i - 3) * s * .33 * math.cos(a), y + (i - 3) * s * .33 * math.sin(a), .012), s * (.30 - .02 * abs(i - 3)), (do, dm)[i % 2], s=16)
                z.parent = FF
        o.parent = FF
        n += 1
    fossiles._p = []
    lo = lier(bpy.data.objects.new("loupe", None))
    cad = rond(.62, .055, metal("laiton", (.95, .58, .18), .18, 0, .15), n=80, cotes=16)
    ma = fuseau([(.66, 0, 0), (1.0, 0, 0), (1.9, 0, 0)], [.05, .085, .10], [.05, .085, .10], bois("manche_l", (.40, .14, .05), (.22, .07, .02), 2, axe=0), haut=(0, 0, 1))
    g = Mat("lentille")
    f = g.n("LayerWeight", .3, sortie=1)
    g.fin(g.n("MixShader", g.math("ADD", .03, g.math("MULTIPLY", f, .5)), g.n("BsdfTransparent", (.94, .99, 1)), g.n("BsdfGlossy", (1, 1, 1), .02)))
    le = sphere((0, 0, 0), .60, g.m, s=48)
    le.scale = (1, 1, .12)
    for o in (cad, ma, le):
        o.parent = lo
    P = Points("poussiere", 80, brille("pouss", (1, .85, .6), .8, .5))
    k = r.random((80, 4))
    fr = lampe((0, 0, 0), 60, (1, .9, .7), .15)
    c = Camera(36)
    R = rot(0, 0, 180 - 24)
    Z0 = .392 * K + .05

    def image(t):
        q = SS(t, .45, .8)                                                   # « surprise »
        u = SS(t, loupe - .4, loupe + .5)
        b.pose((-.35, .35, Z0), R, K, ((-.13, .28, .20), (.13, .28, .20), (-.085, 0, -.33), (.085, 0, -.33)), bouche=.15 + .7 * q * (1 - .5 * u), yeux=1 + .35 * q, regard=(0, -.75), sourcil=.3 + .6 * q, tete=(20 - 6 * q, 0, 0))
        pg = np.array(R @ Vector((0, .36, .17))) * K + V(-.35, .35, Z0)
        ge.matrix_world = Matrix.Translation(Vector(pg)) @ rot(20, 0, 30).to_4x4() @ Matrix.Diagonal((.50, .50, .46, 1))
        nf = Vector((.10, -.90, .42)).normalized()                           # la face regarde la caméra
        MF = Matrix.Translation(Vector(pg) + nf * .50) @ nf.to_track_quat("Z", "Y").to_matrix().to_4x4()
        FF.matrix_world = MF @ rot(0, 0, 10 * t).to_4x4() @ Matrix.Diagonal((.76, .76, .76, 1))
        pl = Vector(pg) + nf * MIX(1.5, 1.25, u) + Vector((1.6, 0, .6)) * (1 - u)
        lo.matrix_world = Matrix.Translation(pl) @ nf.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(0, 0, -38).to_4x4() @ Matrix.Diagonal((.85 - .25 * u,) * 3 + (1,))
        fr.location = Vector(pg) + nf * 1.0 + Vector((-.5, 0, .5))
        P.pose(np.stack([(k[:, 0] - .5) * 5 + .1 * np.sin(t + k[:, 3] * 9), -3 + 3 * k[:, 1], 4.5 * ((k[:, 2] + .02 * t) % 1)], 1), .008 + .012 * k[:, 3])
        tg = Vector(pg) + nf * .5
        pose_cam(c, t, (0, (.9, -6.6, 2.2), (-.1, 0, 1.75)), (loupe - .3, (.6, -5.8, 2.1), (-.1, 0, 1.7)), (loupe + .7, tuple(tg + nf * 2.7), tuple(tg)), (d, tuple(tg + nf * 2.05), tuple(tg)))
        return dict(f=tuple(tg))
    return image


def source(d):
    """L'eau jaillit de la roche et l'arrose."""
    grotte()
    b = ouvrier()
    K = 2.6
    W = Points("jet", 2600, uni("eau_j", (.22, .62, 1.0), .06, emission=.35, Coat_Weight=1))
    Br = Fumee(90, (.85, .94, 1), .35, .45, g=3)
    r = np.random.default_rng(3)
    k = r.random((2600, 4))
    n_ = r.normal(0, 1, (2600, 3))
    fi = tube(np.stack([1.25 + .10 * np.sin(np.linspace(0, 9, 30)), np.full(30, .62), np.linspace(1.9, 4.2, 30)], 1), .05 + .05 * np.sin(np.linspace(0, np.pi, 30)), uni("fissure", (.008, .006, .01), .9))
    fl = revolution([(0, .09), (7, .09)], eau("flaque", dens=0, vagues=.5, ech=3), cotes=64)
    c = Camera(36)
    Z0 = .392 * K + .05

    def image(t):
        s = V(1.2, .35, 2.9)
        vie = .70
        ag = (k[:, 0] + t / vie) % 1 * vie
        v = V(-4.0, -1.6, 1.5) + n_ * [.40, .35, .40]
        P = s + n_ * [.06, .02, .45] + v * ag[:, None] + V(0, 0, -5.0) * ag[:, None] ** 2
        cb = V(-1.15, -.15, 1.9)                                             # rebond sur lui
        D_ = np.linalg.norm((P - cb) * [1, 1, .8], axis=1)
        h = D_ < .62
        P[h] = cb + (P[h] - cb) / D_[h][:, None] * .66 + n_[h] * .10
        P[:, 2] = np.maximum(P[:, 2], .1 + .12 * k[:, 3])
        W.pose(P, (.020 + .055 * k[:, 3] ** 2) * (ag < t + .25))
        Br.jet(cb + V(.3, -.2, .1), (.6, -1.4, .9), t + 1, .7, .1, .55, .6, .5)
        b.pose((-1.15, -.1 + .03 * math.sin(t * 30), Z0), rot(-10, 0, 180 + 42), K, agite(((-.16, .28, .42), (.16, .28, .42), (-.12, .03, -.31), (.12, -.10, -.31)), t, 3, .04), bouche=.9, yeux=.35 + .2 * math.sin(t * 9), tete=(-8, 12 * math.sin(t * 8), 0), sourcil=.8)
        u = t / d
        c.pose((.8 - .4 * u, -8.4 + .9 * u, 2.3), (-.1, 0, 1.95), tremble=.4, t=t)
        return dict(eau=(1.2, 0, 3.6))
    return image


# ------------------------------------------------------------------ 8 : 1984
def coince(d, rompt=2.05):
    """Vue en coupe de tout le puits : le tuyau se tord, casse, et 5 km de ferraille tombent au fond."""
    P = coupe_lum(.35)
    S = Sol(-20, 9, X=12, nz=620)
    F_ = -14.0                                                                # fond du trou
    W = .95
    S.pose(lambda z: (0 * z, np.where(z > F_, W, .001)), lambda x, z, e: .55 * SS(-z, 9, 19))
    H, B = TuyauMou(0, 10, .34), TuyauMou(-13.4, 0, .34, n=520)
    et = Points("et", 180, brille("et", (1, .65, .2), 12))
    k = np.random.default_rng(3)
    v, q = k.normal(0, 1, (180, 3)), k.random(180)
    l = lampe((0, -1.5, 0), 0, (1, .4, .1), .4)
    Fu = Fumee(90, (.55, .42, .34), .7, .25, g=4)
    c = Camera(36)
    chute = .62

    def image(t):
        u = LI(t, .1, rompt)
        e = t - rompt
        g = max(0, e)
        ten = u ** 1.5
        w = lambda z: np.exp(-(z / 1.3) ** 2)
        flam = lambda z: (.38 * ten * w(z) * np.sin(z * 2.1 + t * 6), .1 * w(z) * ten)
        H.pose(lambda z: t * 5 + 15 * ten * (.5 + .5 * np.tanh(z)), flam if e < 0 else (lambda z: (.2 * np.exp(-z), 0 * z)), lambda z: 1 - .5 * ten * w(z * 1.5), lambda z: ten * w(z) * math.exp(-2 * g), dz=1.2 * OUT(min(1, g * 3)))
        f = LI(g, 0, chute) ** 2                                              # la chute, puis le tuyau se tasse en zigzag au fond
        ecr = OUT(LI(g, chute, chute + .35))
        zz = lambda z: (.52 * ecr * np.sin(z * 2.3 + 1) * np.clip((z + 13.4) / 2, 0, 1), .25 * ecr * np.cos(z * 1.7))
        B.pose(lambda z: 15 * ten * (.5 + .5 * np.tanh(z)) * math.exp(-2 * g), flam if e < 0 else zz, lambda z: 1 - .5 * ten * w(z * 1.5), lambda z: ten * w(z) * math.exp(-2 * g))
        co = lit_co(B.o)
        if e > 0:
            b_ = -13.4
            co[:, 2] = b_ + (co[:, 2] - b_) * (1 - .24 * ecr) - .55 * f
            bouge(B.o, co)
        et.pose(v * (1 - math.exp(-5 * g)) * 1.2 + V(0, -.3, -3) * g * g, .04 * q * max(0, 1 - g / .5) * (e > 0))
        l.data.energy = 300 * ten if e < 0 else 1600 * math.exp(-7 * e)
        Fu.eclate((0, -.3, -12.5), g - chute, 2.4, .2, .9, .8, 1.6, .8, 2.2)
        pose_cam(c, t, (0, (1.6, -11.5, 1.2), (0, 0, .4)), (rompt, (.8, -8.8, .5), (0, 0, 0)), (rompt + .75, (.8, -15.5, -6.0), (0, 0, -7.0)), (d, (.4, -14.0, -7.6), (0, 0, -8.2)), tremble=.4 * ten + (3 * math.exp(-5 * e) if e > 0 else 0) + (2.5 * math.exp(-5 * (g - chute)) if g > chute else 0))
        suit(P, MIX(0, -7, SS(t, rompt, rompt + .8)))
        return dict(haut=(W + .25, 0, -3.5), bas=(W + .25, 0, -14.0))
    return image


def lit_co(o):
    co = np.zeros(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


# ------------------------------------------------------------------ 9 : le détour et le record
def detour(d, fin_=None):
    """On repart de plus haut, à côté de la ferraille ; 12 262 m."""
    fin_ = fin_ or d - .75
    P = coupe_lum(.35)
    m = mat_sol()
    S = Sol(-26, 9, X=12, nz=760, mat=m)
    za, zf = -3.0, -19.5
    W = .62
    vieux = TuyauMou(-13.2, -6.6, .30, n=260)
    vieux.pose(lambda z: z * .6, lambda z: (-1.9 + .26 * np.sin(z * 2.3), 0 * z + .2))
    cx = lambda z: 2.0 * SS(-z, 2.6, 9.5)
    # l'ancien puits, à gauche, rebouché par la ferraille
    an = maillage("ancien", np.zeros((41 * 200, 3)), grille(41, 200), uni("ancien", (.05, .03, .028), .9))
    th = np.linspace(-np.pi / 2, np.pi / 2, 41)
    z = np.linspace(-13.8, -2.6, 200)
    xx = -1.9 * SS(-z, 2.4, 6.0)[:, None] + .60 * np.sin(th)[None]
    bouge(an, np.stack([xx, -.02 - .0 * xx, z[:, None] * np.ones(41)], -1).reshape(-1, 3))
    vieux.o.location = (0, -.35, 0)
    te = Trepan(.50)
    tu = tube(np.zeros((160, 3)) + np.linspace(0, 1, 160)[:, None], .19, metal("tige", (.55, .57, .60), .3, .2, .45), cotes=18)
    A = np.linspace(0, 2 * np.pi, 18, endpoint=False)
    E = Eclats(110, mat_sol(2), forme="bloc", g=5)
    r = np.random.default_rng(2)
    v, a = r.normal(0, 1, (110, 3)) * [1.2, .6, 1] + [0, -1.2, 1.6], r.random(110)
    ac_ = r.random(150)
    l = lampe((0, -1.8, 0), 300, (1, .75, .45), .5)
    Co = Eclats(150, uni("confetti", (1, .80, .05), .3, .6), forme="bloc", g=8)
    vc = r.normal(0, 1, (150, 3)) * [2.2, .8, 1.5] + [0, -2, 5]
    c = Camera(36)

    def image(t):
        u = LI(t, .25, fin_)
        zt = MIX(za, zf, u ** .9)
        S.pose(lambda q: (np.where(q > zt - .6, cx(q), cx(zt)), np.where(q > zt, W, .001)), lambda x, q, e: .75 * SS(-q, 11, 24))
        x = float(cx(np.array(zt)))
        te.e.location = (x, .05, zt)
        te.tourne(t * 700 if t < fin_ else fin_ * 700 + 60 * OUT(t - fin_))
        q = np.linspace(zt + .8, 9, 160)
        bouge(tu, (np.stack([cx(q), 0 * q + .05, q], 1)[:, None] + .19 * np.stack([np.cos(A), np.sin(A), 0 * A], 1)[None]).reshape(-1, 3))
        ph = (a + t / .7) % 1 * .7
        E.pose(V(x, -.2, zt + .2) + v * ph[:, None] + V(0, 0, -5) * ph[:, None] ** 2, ph * 14, (.05 + .10 * a) * (.25 < t < fin_))
        e = max(0, t - fin_)
        Co.pose(V(x, -.6, zt + .8) + vc * (1 - math.exp(-2.6 * e)) * .55 + V(0, 0, -2.5) * e * e, ac_ * 9 + e * 9, .10 * (e > 0))
        l.location = (x + .6, -2.2, zt + 1.2)
        zc = MIX(-3.5, zt + 1.6, SS(t, .5, 1.5))
        D = MIX(13.5, 12.0, SS(t, .5, 1.5)) - 3.8 * SS(t, fin_ - .3, fin_ + .5)
        c.pose((MIX(0, x, .8) + .8, -D, zc + .8), (MIX(0, x, .8 if t > 1 else .5), 0, zc), tremble=.5 * (.25 < t < fin_), t=t)
        suit(P, zc)
        return dict(vieux=(-1.9, 0, -7.0), fond=(x, 0, zt))
    return image


# ------------------------------------------------------------------ 10 et 11 : la chaleur, la roche molle
def thermo(d, monte=1.35):
    """Un gros thermomètre descend dans le puits : 100, puis 180."""
    P = coupe_lum(.3)
    P[1].data.energy = 200
    S = Sol(-8, 9, X=8, nz=300)
    W = 1.35
    v = revolution([(0, -2.7), (.42, -2.62), (.66, -2.3), (.70, -2.0), (.60, -1.66), (.36, -1.40), (.34, 3.4), (.20, 3.62), (0, 3.66)], verre("tube_v", (.97, 1, 1)), cotes=48)
    bpy.context.scene.cycles.max_bounces, bpy.context.scene.cycles.transmission_bounces = 8, 8
    me = Mat("mercure")
    me.fin(me.principe((1, .03, .01), .15, emission=(1, .05, .01), force=1.3, Coat_Weight=1))
    bu = sphere((0, 0, -2.05), .54, me.m, s=40)
    co = revolution([(0, 0), (.17, 0), (.17, 1), (0, 1)], me.m, cotes=32)
    gr = uni("gradu", (.95, .95, .95), .4, emission=.3)
    T = lier(bpy.data.objects.new("thermo", None))
    L = [v, bu, co]
    for i in range(23):
        q = boite((.48, -.1, -1.1 + i * .2), (.30 if i % 5 == 0 else .16, .04, .045), gr)
        L.append(q)
    for o in L:
        o.parent = T
    F = Fumee(60, mat=feu("chaleur", 1.0, 1.6, ((.9, .05, .005), (1, .16, .01), (1, .35, .05))), g=3)
    l = lampe((0, -2, -6), 300, (1, .25, .04), 1.5)
    c = Camera(36)

    def image(t):
        h = MIX(1.0, 2.35, OUT(LI(t, 0, .7))) + 2.0 * BACK(LI(t, monte, monte + .5))
        S.pose(lambda z: (0 * z, W), lambda x, z, e: .12 + .70 * SS(-z, -2 - 3 * LI(t, 0, d), 8) + .35 * SS(-e, -.9, 0) * SS(t, monte, d))
        T.location, T.rotation_euler = (0, -.55, .3), (0, math.radians(3 * math.sin(t * 5)), 0)
        co.location, co.scale = (0, 0, -1.9), (1, 1, h)
        F.jet((0, .1, -6.5), (0, 0, 5.5), t + 2, 1.3, .4, 1.1, .35, .28)
        l.data.energy = 300 + 900 * SS(t, monte, monte + .4)
        u = t / d
        c.pose((1.6 - 1.2 * u, -11.0 + 1.4 * u, .8), (0, 0, .55), tremble=.8 * SS(t, monte, monte + .2), t=t)
        return dict(cent=(.8, -.6, .3 - 1.9 + 2.35), q180=(.8, -.6, .3 - 1.9 + 4.35))
    return image


def molle(d, sort=2.15):
    """La roche coule comme du plastique : on retire l'outil, le trou se referme."""
    P = coupe_lum(.3)
    P[1].data.energy = 260
    T = ((.34, .07, .05), (.62, .16, .05), (.80, .28, .08), (.48, .10, .08), (.70, .22, .10), (.40, .08, .09))
    S = Sol(-14, 9, X=9, nz=520, mat=mat_sol(1.0, teintes=T))
    tu, te = tige(18, r=.30, k=.92)
    G = [sphere((0, 0, 0), 1, mat_sol(1.0, teintes=T), s=8)]
    G[0].hide_render = True
    F = Fumee(60, (1, .55, .30), .35, .6, g=3)
    l = lampe((0, -2.2, -2), 260, (1, .35, .08), 1.2)
    c = Camera(36)
    W = 1.02

    def image(t):
        zt = -3.6 + 11.5 * SS(t, sort, sort + 1.25) ** 1.2
        te.e.location = (0, .05, zt)
        tu.location = (0, .05, zt)
        te.tourne(t * 480 if t < sort else sort * 480)
        vg = lambda z: .13 * np.sin(z * 2.1 + t * 3.2) * SS(t, .1, .8)        # elle ondule

        def trou(z):
            fer = np.clip((zt - .25 - z) / 2.6, 0, 1)                         # sous l'outil, ça se referme
            w = (W + vg(z) * .8) * (1 - SS(fer, 0, 1))
            w = np.where(z < -3.8, .001, w)
            return .25 * np.sin(z * 1.3 + 1) * np.clip((zt - z) / 4, 0, 1), w
        S.pose(trou, lambda x, z, e: .10 + .30 * SS(-z, -5, 8) + .32 * SS(-e, -1.0, 0) + .06 * np.sin(z * 3 + t * 4))
        F.jet((0, -.2, -3.5), (0, 0, 3.4), t + 2, 1.5, .2, .8, .6, .3)
        pose_cam(c, t, (0, (2.0, -11.5, .6), (0, 0, -.4)), (sort, (1.0, -9.6, -.8), (0, 0, -1.3)), (d, (.2, -9.0, .4), (0, 0, .2)), tremble=.25)
        return dict(ro=(W + .6, 0, -1.5))
    return image


# ------------------------------------------------------------------ 12 : on ferme ; 17 : on n'a jamais rouvert
def ferme(d, clac=.42):
    ciel_nord()
    neige_sol(-.55, avant=14)
    C = Capot()
    ruines()
    disque(1.02, uni("noir_t", (.006, .005, .006), .95), -.10)
    F = Fumee(70, (.62, .54, .46), .6, .3, g=3)
    b = ouvrier()
    c = Camera(32)

    def image(t):
        e = t - clac
        z = 3.2 * (1 - LI(t, 0, clac) ** 2) + (.16 * abs(math.sin(e * 16)) * math.exp(-7 * e) if e > 0 else 0)
        C.e.matrix_world = Matrix.Translation((0, 0, z)) @ rot(12 * (1 - LI(t, 0, clac)), 9 * (1 - LI(t, 0, clac)), 0).to_4x4()
        F.eclate((0, 0, -.25), e, 3.4, .12, .5, .5, .8, .1, .12)
        b.pose((1.7, 1.9, -.5 + .392 * 2.3), rot(0, 0, 180 - 20), 2.3, "debout" if e < 0 else mele("debout", "mou", SS(e, 0, .3)), bouche=.05, yeux=.8, regard=(-.4, -.6), sourcil=-.3, tete=(18, 0, 0))
        c.pose((1.0, -5.9, 2.9), (.25, 0, .55), tremble=2.4 * math.exp(-5 * e) if e > 0 else 0, t=t)
        return dict(capot=(0, 0, .2))
    return image


def verifier(d):
    """Le couvercle tremble, une lueur rouge passe dessous… et ça recommence."""
    ciel_nord(nuages=.7, zenith=(.03, .06, .28), horizon=(.95, .42, .22), force=.95)
    neige_sol(-.55, avant=14)
    C = Capot()
    ruines()
    dd = disque(1.02, brille("enfer", (1, .10, .01), 7), -.12)
    l = lampe((0, 0, .02), 0, (1, .12, .02), .8)
    F = Fumee(70, (1, .35, .18), .5, .7, g=3)
    b = ouvrier()
    yeux = [sphere((s * .13, -1.02, .07), .055, brille(f"oeil{s}", (1, .85, .15), 6), s=20) for s in (-1, 1)]
    c = Camera(32)
    T = (.95, 1.25, 1.50, 1.70)

    def image(t):
        h = sum(.20 * math.sin(math.pi * LI(t, x, x + .20)) for x in T)
        C.e.matrix_world = Matrix.Translation((0, 0, h)) @ rot(-9 * h / .2, 4 * math.sin(t * 40) * h, 0).to_4x4()
        l.data.energy = 900 * h / .2
        for s, y in zip((-1, 1), yeux):
            y.scale = (1, .6, 1 if h > .09 else 1e-3)
            y.location.z = .02 + h * .55
        F.jet((0, -.6, .1), (0, -.7, .7), t, .9, .1, .5, .7, .9, debut=T[0])
        q = SS(t, T[0], T[0] + .25)
        b.pose((1.55 + .5 * q, 1.5 + .5 * q, -.5 + .392 * 2.3), rot(10 * q, 0, 180 - 24), 2.3, mele("debout", "joues", q), bouche=.1 + .8 * q, yeux=1 + .4 * q, regard=(-.5, -.6), sourcil=.9 * q, tete=(16, 0, 0))
        u = t / d
        c.pose((1.0 + .4 * u, -5.9 + 1.2 * u, 2.9), (.15, 0, .55 - .15 * u), tremble=3.0 * h, t=t)
        return dict(capot=(0, 0, .2))
    return image


# ------------------------------------------------------------------ 13 : le centre de la Terre ; 14 : la pomme
def centre(d):
    import terre as T
    rendu(.45)
    Cosmos()
    T.lumieres(150, 4.2)
    G = T.Terre(66, 30, 0, puits=False)
    tr = tube([(0, -.06, 9.99), (0, -.06, 9.975)], .018, brille("trou_k", (1, .1, .05), 4), cotes=8)
    dr = tour(11.0)
    dr.location, dr.scale = (0, 0, 10.0), (.10, .10, .10)
    m = brille("pointille", (1, .95, .8), 1.5)
    L = [tube([(0, -.14, z), (0, -.14, z - .22)], .035, m, cotes=8) for z in np.arange(9.6, .5, -.45)]
    bo = sphere((0, -.2, 0), .22, brille("coeur", (1, 1, .9), 5), s=24)
    c = Camera(32)

    def image(t):
        u = LI(t, .35, d * .8)
        for i, o in enumerate(L):
            o.hide_render = bool(u * len(L) < i + .5)
        bo.scale = (1 + .3 * math.sin(t * 8),) * 3
        pose_cam(c, t, (0, (1.0, -4.6, 11.4), (0, 0, 10.45)), (.5, (1.0, -7.5, 10.8), (0, 0, 9.3)), (d * .85, (2.5, -28, 5.5), (0, 0, 4.6)), (d, (2.2, -27, 5.2), (0, 0, 4.6)))
        return dict(haut=(0, -.1, 10), centre=(0, -.2, 0))
    return image


def pomme(d):
    """La Terre en pomme : la petite tour posée dessus n'a pas percé la peau."""
    rendu(.35, verre=4)
    studio(haut=(.05, .22, .10), bas=(.02, .08, .04), lueur=(.35, .60, .12), large=1.6, force=.7)
    panneau((-5, -5, 6), (0, 0, 1), 3, 900, (1, .96, .9), 2)
    panneau((6, -2, 4), (0, 0, 1), 2.4, 600, (1, .9, .75), 2)
    revolution([(0, -2.33), (8, -2.33)], bois("table_p", (.50, .26, .10), (.30, .14, .05), .4), cotes=64)
    n, k = 150, 220
    th, ph = np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, k + 1)
    P, H = np.meshgrid(ph, th)
    r = 2.6 * (1 - .07 * np.cos(2 * H)) * (1 + .035 * np.cos(5 * P) * np.sin(H) ** 2 * (1 - np.cos(H)) / 2)
    z = r * np.cos(H) * .94 - .95 * np.exp(-(np.sin(H) / .24) ** 2) * (np.cos(H) > 0) + .35 * np.exp(-(np.sin(H) / .2) ** 2) * (np.cos(H) < 0)
    co = np.stack([r * np.sin(H) * np.cos(P), r * np.sin(H) * np.sin(P), z], -1)
    m = Mat("peau_p")
    p = pos(m, 1, True)
    x = m.n("SeparateXYZ", p, sortie=None).outputs
    an = m.math("ARCTAN2", x[1], x[0])
    st = m.bruit(m.n("CombineXYZ", m.math("MULTIPLY", an, 7.0), m.math("MULTIPLY", x[2], .35), 0.0), 2.0, 5, .65)
    c_ = m.melange(m.plage(st, .35, .65), (.62, .012, .012), (.88, .07, .02))
    c_ = m.melange(m.plage(m.math("ADD", x[2], m.math("MULTIPLY", st, 1.6)), 2.35, 3.2), c_, (.86, .62, .08))
    c_ = m.melange(m.math("MULTIPLY", m.plage(m.n("TexVoronoi", Vector=p, Scale=7.0, sortie=0), .12, .06), .7), c_, (.95, .72, .35))
    m.fin(m.principe(c_, .18, Coat_Weight=1.0, Coat_Roughness=.05, Subsurface_Weight=.05))
    maillage("pomme", co.reshape(-1, 3), grille(k + 1, n)[:, ::-1], m.m)
    fuseau([(0, 0, 1.45), (.04, 0, 2.3), (.28, 0, 3.1)], [.06, .07, .11], [.06, .07, .11], bois("queue_p", (.22, .11, .04), (.10, .05, .02), 2, axe=2), haut=(0, 1, 0))
    fe = Mat("feuille_p")
    fe.fin(fe.principe((.10, .42, .04), .35, Coat_Weight=.6))
    fuseau([(.12, 0, 2.6), (.9, -.1, 3.15), (1.9, -.2, 3.0)], [.02, .48, .01], [.02, .05, .01], fe.m, haut=(0, .3, 1))
    Pt = V(-1.15, -1.25, 1.96)
    nn = Vector((-.42, -.50, .76)).normalized()
    To = tour(11.0)
    b = ouvrier()
    c = Camera(36)

    def image(t):
        u = SS(t, .1, d * .8)
        M = Matrix.Translation(Vector(Pt)) @ nn.to_track_quat("Z", "Y").to_matrix().to_4x4()
        To.matrix_world = M @ rot(0, 0, 20).to_4x4() @ Matrix.Diagonal((.16,) * 3 + (1,))
        vb = .02 * math.sin(t * 40)
        b.pose(np.array(M @ Vector((.80, -.05, .392 * .85 + vb))), M.to_3x3() @ rot(0, 0, 150), .85, agite("pousse", t, 3, .03), bouche=.4, tete=(12, 0, 0))
        pose_cam(c, t, (0, (-1.0, -15, 3.6), (0, 0, .7)), (d * .8, (-3.3, -6.6, 4.2), (-.95, -1.0, 2.2)), (d, (-3.2, -6.0, 4.1), (-.95, -1.0, 2.3)))
        return dict(tour=tuple(Pt + np.array(nn) * 1.3))
    return image


# ------------------------------------------------------------------ 15 : le micro ; 16 : le film d'horreur
def micro():
    e = lier(bpy.data.objects.new("micro", None))
    g = Mat("grille")
    p = pos(g, 1, True)
    v = g.n("TexVoronoi", Vector=p, Scale=26.0, sortie=0)
    g.fin(g.principe((.75, .76, .78), .25, 1.0, normale=relief_(g, v, 1.0, .03)))
    L = [sphere((0, 0, -.55), .46, g.m, s=48), revolution([(.30, .02), (.50, -.22), (.51, -.36), (.48, -.42)], metal("bague", (.95, .60, .18), .2), cotes=48), fuseau([(0, 0, -.15), (0, 0, 1.1)], [.34, .20], [.34, .20], uni("corps_m", (.02, .022, .03), .35, Coat_Weight=.5), haut=(0, 1, 0))]
    L[0].scale = (1, 1, 1.1)
    for o in L:
        o.parent = e
    return e


def legende(d):
    """Un micro descend dans une gorge de feu ; des yeux s'ouvrent dans le noir."""
    rendu(.35)
    m = Mat("enfer", monde=True)
    m.t.links.new(m.n("Background", (.9, .25, .12), .22), m.sortie.inputs[0])
    z, a = np.meshgrid(np.linspace(-14, 8, 220), np.linspace(-.5, np.pi + .5, 150), indexing="ij")
    r = 3.3 + 1.0 * fbm(np.cos(a) * 2 + 4, z * .5 + np.sin(a) * 2, 6, 3, crete=True)
    o = maillage("gorge", np.stack([r * np.cos(a), r * np.sin(a) * 1.0, z], -1).reshape(-1, 3), grille(150, 220), mat_sol(.9, teintes=((.10, .03, .03), (.20, .05, .04), (.28, .08, .05), (.14, .04, .05))), attrs=("c", "creux"))
    bouge(o, c=(.95 * SS(-z, 1, 12) + .55 * SS(fbm(np.cos(a) * 3, z * .9, 5, 8), .15, .45) * SS(-z, -6, 4)).ravel())
    M = micro()
    fi = tube([(0, 0, 0), (0, 0, 30)], .05, uni("fil", (.02, .02, .025), .5))
    Fl = [Fumee(120, mat=feu(f"flamme{i}", .8, 3.6), g=3 + i) for i in range(3)]
    l = [lampe((x, 1.0, -9), 2200, (1, .28, .04), 1.0) for x in (-1.5, 1.5)]
    panneau((-4, -7, 5), (0, 0, 0), 2, 320, (1, .75, .55), 1.5)
    rg = np.random.default_rng(5)
    Y = []
    for i in range(9):
        s = (-1, 1)[i % 2]
        y = lier(bpy.data.objects.new("yeux", None))
        for q in (-1, 1):
            w = sphere((q * .17, 0, 0), .12, brille(f"oe{i}", (1, .78, .10), 5), s=24)
            p = sphere((q * .15, -.09, 0), .05, uni("noir_y", (0, 0, 0), .5), s=16)
            p.scale = (.45, .6, 1.5)
            w.parent = p.parent = y
            w.scale, w.rotation_euler = (1, .5, .72), (0, q * -.45, 0)
        y.location = (s * rg.uniform(1.5, 2.3), rg.uniform(.9, 1.8), 2.8 - i * .85)
        Y.append((y, .5 + i * .17, rg.uniform(.7, 1.3)))
    c = Camera(36)

    def image(t):
        zt = MIX(4.2, -.6, OUT(LI(t, 0, 1.3)))
        sw = .25 * math.sin(t * 3.2)
        M.matrix_world = Matrix.Translation((sw, -.4, zt)) @ rot(0, -6 * math.sin(t * 3.2), 0).to_4x4() @ Matrix.Diagonal((1.15,) * 3 + (1,))
        fi.location = (sw, -.4, zt + 1.1)
        for i, F in enumerate(Fl):
            F.jet(((i - 1) * 1.7, .6 - abs(i - 1) * .2, -8.0), (0, 0, 5.8 - abs(i - 1)), t + i, 1.1, 1.1, .25, .9, .18)
        for i, q in enumerate(l):
            q.data.energy = 2200 * (1 + .3 * math.sin(t * 17 + i * 2))
        for i, (y, t0, k) in enumerate(Y):
            e = t - t0
            cl = 1 if (e % 1.3) > .10 else .08
            y.scale = (k * 1.2, k, max(1e-3, k * 1.2 * BACK(LI(e, 0, .15)) * cl))
        u = t / d
        c.pose((.5 - .8 * u, -10.5 + 1.8 * u, -.8), (0, 0, -.9), tremble=.5, t=t)
        return dict(micro=(sw, -.4, zt + .3))
    return image


def cinema(d, clap=.55):
    """C'est faux : un plateau de tournage. Le monstre, c'est un comédien."""
    rendu(.35)
    studio(haut=(.05, .02, .10), bas=(.02, .01, .05), lueur=(.28, .06, .30), large=1.5, force=.6)
    sol(beton("plateau", (.20, .18, .24), .6), 0, 40)
    panneau((-5, -6, 7), (0, 0, 2), 3, 1000, (1, .93, .85), 1.3)
    panneau((5, 3, 6), (0, 0, 2), 2.5, 900, (1, .25, .15), 1.3)
    b = Bonhomme("monstre", (.55, .02, .03), "aventurier", peau=(.75, .05, .035), cheveux=(.04, .01, .01))
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    co = uni("corne", (.92, .84, .66), .35, Coat_Weight=.4)
    for s in (-1, 1):
        h = fuseau([(s * .08, 0, .27), (s * .15, .01, .35), (s * .13, .02, .46)], [.035, .026, .004], [.035, .026, .004], co, haut=(0, 1, 0), n=16)
        h.parent = b.tete
    qe = fuseau([(0, -.10, -.02), (.10, -.28, -.20), (.28, -.30, -.05), (.34, -.28, .12)], [.03, .022, .018, .015], [.03, .022, .018, .015], uni("queue_m", (.55, .03, .03), .5))
    qe.parent = b.racine
    fl = fuseau([(.34, -.28, .10), (.345, -.28, .16), (.35, -.28, .24)], [.005, .055, .004], [.005, .02, .004], uni("fl_m", (.55, .03, .03), .5), n=10)
    fl.parent = b.racine
    M = micro()
    pe = tube([(0, 0, 0), (4.2, -1.0, 1.6)], .05, uni("perche", (.02, .02, .03), .4), cotes=12)
    # clap
    cl = lier(bpy.data.objects.new("clap", None))
    bla, noi = uni("cl_b", (.93, .93, .93), .4), uni("cl_n", (.02, .02, .025), .4)
    a = boite((0, 0, 0), (2.5, .10, 1.7), noi, biseau=.03)
    a.parent = cl
    for z in (-.15, -.5):
        q = boite((0, -.06, z), (2.3, .01, .025), bla)
        q.parent = cl
    br = [lier(bpy.data.objects.new("bras_c", None)) for _ in range(2)]
    for j, e in enumerate(br):
        e.parent, e.location = cl, (-1.25, 0, .98 if j == 0 else 1.0)
        p = boite((1.25, 0, 0 if j == 0 else .17), (2.5, .12, .30), noi, biseau=.01)
        p.parent = e
        for i in range(5):
            x0 = .15 + i * .5
            s = .15 if j == 0 else -.15
            z0 = 0 if j == 0 else .17
            q = maillage("bande", [(x0, -.065, z0 - .145), (x0 + .25, -.065, z0 - .145), (x0 + .25 + s, -.065, z0 + .145), (x0 + s, -.065, z0 + .145)], [(0, 1, 2, 3)], bla, lisse=False)
            q.parent = e
    K = 2.7
    c = Camera(36)

    def image(t):
        an = 32 * (1 - LI(t, clap - .12, clap) ** 2) if t < clap else 3 * math.exp(-8 * (t - clap)) * abs(math.sin((t - clap) * 30))
        br[1].rotation_euler = (0, -math.radians(an), 0)
        e = t - clap
        k = SS(e, .12, .5)
        cl.matrix_world = Matrix.Translation(Vector(MIX(V(.1, -3.4, 2.15), V(3.6, -3.6, .2), k))) @ rot(0, 6 + 30 * k, -6).to_4x4() @ Matrix.Diagonal((.85, .85, .85, 1))
        q = SS(e, .30, .55)
        cri = agite(((-.30, .14, .46), (.30, .14, .46), (-.12, .03, -.31), (.12, -.03, -.31)), t, 3, .03)
        b.pose((0, 0, .392 * K), rot(0, 0, 180), K, mele(cri, ((-.21, .05, .02), (.30, .10, .44 + .05 * math.sin(t * 18)), (-.075, 0, -.33), (.075, 0, -.33)), q), bouche=.95 - .55 * q, yeux=1.35 - .3 * q, sourcil=-.9 + 1.3 * q, tete=(-6 + 4 * q, 6 * q, 0))
        M.matrix_world = Matrix.Translation((.9, -.6, 4.1)) @ rot(0, 40, 0).to_4x4() @ Matrix.Diagonal((.55,) * 3 + (1,))
        pe.location = (1.25, -.55, 4.5)
        u = t / d
        c.pose((.5, -9.8 + 1.2 * u, 2.5), (.1, 0, 2.25), tremble=1.5 * math.exp(-7 * e) if e > 0 else 0, t=t)
        return dict(monstre=(0, 0, 3.2))
    return image


ORDRE = dict(capot=1, assiette=2, urss=3, casse=4, pointe=5, fossiles=6, source=7, coince=8, detour=9, thermo=10, molle=11, ferme=12, centre=13, pomme=14, legende=15, cinema=16, verifier=17)
SCENES = {k: globals()[k] for k in ORDRE}
