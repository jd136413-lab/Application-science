"""La tête dans l'accélérateur : un buste de verre anonyme (aucune ressemblance voulue), la machine, le faisceau, l'œil, les rides."""
from base import *
from base import image as texture

V3 = lambda *a: np.array(a, float)


def su(a, b, k):                                                             # union douce
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def ell(p, c, r):
    q = (p - V3(*c)) / V3(*r)
    n = np.linalg.norm(q, axis=1)
    return (n - 1) * n / (np.linalg.norm(q / V3(*r), axis=1) + 1e-9)


def cap(p, a, b, r0, r1):
    a, b = V3(*a), V3(*b)
    h = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - h[:, None] * (b - a), axis=1) - (r0 + (r1 - r0) * h)


def forme(p):
    """Une tête d'adulte simplifiée, tournée vers +x (distance signée)."""
    q = p * (1, 0, 1) + np.abs(p) * (0, 1, 0)                                # symétrie gauche-droite
    d = ell(p, (-.08, 0, .34), (1.02, .76, .86))
    d = su(d, ell(p, (.32, 0, -.30), (.62, .585, .80)), .24)
    d = su(d, cap(p, (.62, 0, -.98), (.70, 0, -.94), .20, .20), .16)          # menton
    d = su(d, cap(q, (.05, .50, -.45), (.48, .28, -.92), .12, .14), .22)      # mâchoire
    d = su(d, cap(p, (.86, -.05, .24), (.86, .05, .24), .16, .16), .18)
    d = su(d, cap(q, (.86, .10, .27), (.72, .46, .24), .10, .09), .10)        # arcades
    d = su(d, ell(q, (.60, .42, -.16), (.20, .16, .13)), .26)                 # pommettes
    d = -su(-d, np.linalg.norm((q - (1.04, .31, .06)) * (1, .85, 1.15), axis=1) - .20, .13)      # orbites
    d = su(d, np.linalg.norm(q - (.755, .30, .07), axis=1) - .165, .03)       # globes et paupières
    d = su(d, cap(p, (.90, 0, .17), (1.075, 0, -.17), .065, .115), .10)        # nez
    d = su(d, np.linalg.norm(q - (.99, .105, -.215), axis=1) - .080, .07)
    d = su(d, cap(q, (.955, 0, -.475), (.86, .19, -.525), .060, .025), .05)   # lèvres
    d = su(d, cap(q, (.935, 0, -.59), (.86, .16, -.555), .066, .025), .04)
    d = -su(-d, cap(q, (1.03, 0, -.532), (.90, .20, -.535), .022, .012), .02)
    d = -su(-d, cap(q, (1.035, 0, -.30), (1.005, 0, -.42), .022, .030), .04)
    e = q - (-.10, .66, -.04)
    e = np.stack([e[:, 0] * .96 + e[:, 2] * .26, e[:, 1] - .10, e[:, 2] * .96 - e[:, 0] * .26], 1)
    o = ell(e, (0, 0, 0), (.17, .10, .27))
    o = -su(-o, np.linalg.norm((e - (.03, .13, .02)) * (1.25, 1, .85), axis=1) - .11, .03)
    d = su(d, o, .05)                                                          # oreilles
    d = su(d, cap(p, (-.22, 0, -.60), (-.36, 0, -1.70), .47, .50), .18)       # cou
    d = su(d, ell(p, (-.36, 0, -2.15), (.62, 1.05, .52)), .30)
    return d


_tete = {}


def tete_maille(sub=7):
    if sub in _tete:
        return _tete[sub]
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    u = np.array([v.co for v in bm.verts])
    F = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    u = u + V3(0, 0, -.40)                                                   # plus de points vers le cou
    u /= np.linalg.norm(u, axis=1)[:, None]
    c = V3(.02, 0, -.35)
    r = np.full(len(u), .2)
    for _ in range(90):                                                      # on avance jusqu'à la peau
        d = forme(c + u * r[:, None])
        r += np.clip(-d, -.05, .05) * .8
    P = c + u * r[:, None]
    P = P * (1, 1, 1)
    _tete[sub] = P, F
    return P, F


def normales(P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, F[:, k], n)
    return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9)


def triangles(nom, P, F, mat, attrs=()):
    me = bpy.data.meshes.new(nom)
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32))
    me.update()
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    for a in attrs:
        me.attributes.new(a, "FLOAT", "POINT")
    me.materials.append(mat)
    return lier(bpy.data.objects.new(nom, me))


def nuit(haut=(.008, .014, .030), bas=(.001, .0015, .004)):
    m = Mat("nuit", monde=True)
    z = m.n("SeparateXYZ", m.n("TexCoord", sortie=0), sortie=2)
    m.t.links.new(m.n("Background", m.rampe(m.plage(z, -.6, .9, lisse=False), (0, bas), (1, haut)), 1.0), m.sortie.inputs[0])


def valeur(m, v=0.0):
    n = m.n("Value", sortie=None).outputs[0]
    n.default_value = v
    return n


TRAJET = (V3(-1.60, .30, .42), V3(1.60, .13, -.36))                           # de la nuque au nez, un peu à gauche


class Tete:
    """Buste de verre + cerveau ; chauffe : lumière le long du trajet du faisceau."""

    def __init__(self, sub=7):
        P, F = tete_maille(sub)
        self.P, self.F, self.N = P, F, normales(P, F)
        a, b = TRAJET
        t = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        dist = np.linalg.norm(P - a - t[:, None] * (b - a), axis=1)
        m = Mat("verre")
        f = m.n("LayerWeight", .42, sortie=1)
        z = m.n("SeparateXYZ", m.n("TexCoord", sortie=3), sortie=2)
        li = m.plage(m.math("SINE", m.math("MULTIPLY", z, 150)), -.3, .6, .72, 1.0)
        self.al = valeur(m, 1)
        ch = valeur(m)
        self.ch = ch
        im = m.math("MULTIPLY", m.math("EXPONENT", m.math("MULTIPLY", m.attr("dist"), -7.0)), ch)
        e = m.n("Emission", m.melange(f, (.03, .22, .55), (.35, .85, 1.0)), m.math("MULTIPLY", m.math("MULTIPLY", m.math("ADD", .035, m.math("POWER", f, 2.6)), li), m.math("MULTIPLY", self.al, 1.25)))
        e2 = m.n("Emission", (1.0, .38, .10), m.math("MULTIPLY", im, 3.0))
        gl = m.n("BsdfGlossy", (.75, .92, 1.0), .10)
        sh = m.n("MixShader", m.math("ADD", .035, m.math("MULTIPLY", m.math("POWER", f, 3.0), .30)), m.n("BsdfTransparent", (.80, .92, .97)), gl)
        m.fin(m.n("AddShader", sh, m.n("AddShader", e, e2)))
        self.o = triangles("buste", P, F, m.m, ("dist",))
        bouge(self.o, dist=dist)
        # cerveau : deux moitiés plissées
        u = P * 0
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1)
        u = np.array([v.co for v in bm.verts])
        Fb = np.array([[v.index for v in q.verts] for q in bm.faces])
        bm.free()
        w = u * 5.2 + 1.5 * np.stack([fbm(u[:, 1] * 2 + 3, u[:, 2] * 2, 3, 1), fbm(u[:, 2] * 2, u[:, 0] * 2 + 5, 3, 2), fbm(u[:, 0] * 2 + 1, u[:, 1] * 2, 3, 3)], 1) * 2.2
        pl = np.abs(np.sin(w[:, 0] * 2.4) + np.sin(w[:, 1] * 2.4) + np.sin(w[:, 2] * 2.4)) / 1.5
        r = 1 - .13 * np.exp(-(pl / .28) ** 2) - .22 * np.exp(-(u[:, 1] / .055) ** 2) * (u[:, 2] > -.4)
        B = u * r[:, None] * (.80, .60, .60) * np.where(u[:, 2:] < 0, (1, 1, .72), (1, 1, 1)) + (-.08, 0, .42)
        k = Mat("cerveau")
        cr = k.attr("creux")
        cb = k.melange(cr, (.95, .42, .40), (.28, .04, .09))
        self.pouls = valeur(k)
        kd = k.math("MULTIPLY", k.math("EXPONENT", k.math("MULTIPLY", k.attr("dist"), -9.0)), valeur(k))
        self.bc = kd.node.inputs[1].links[0].from_socket
        k.fin(k.n("AddShader", k.principe(cb, .35, Coat_Weight=.5, emission=cb, force=k.math("ADD", .10, k.math("MULTIPLY", self.pouls, .8)), Subsurface_Weight=.2, Subsurface_Scale=.06), k.n("Emission", (1.0, .45, .12), k.math("MULTIPLY", kd, 9.0))))
        self.b = triangles("cerveau", B, Fb, k.m, ("creux", "dist"))
        t = np.clip(((B - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        bouge(self.b, creux=np.exp(-(pl / .30) ** 2), dist=np.linalg.norm(B - a - t[:, None] * (b - a), axis=1))
        self.r = lier(bpy.data.objects.new("tete", None))
        self.o.parent = self.b.parent = self.r

    def etat(self, p=(0, 0, 0), rot=(0, 0, 0), chauffe=0.0, pouls=0.0, eclat=1.0):
        self.r.location, self.r.rotation_euler = p, rot
        self.ch.default_value, self.bc.default_value, self.pouls.default_value, self.al.default_value = float(chauffe), float(chauffe), float(pouls), float(eclat)
        bpy.context.view_layer.update()

    def vers(self, q):
        return np.array(self.r.matrix_world @ Vector(tuple(q)))


MAG = ((.90, .24, .05), (.05, .22, .55))


class Machine:
    """L'accélérateur : un tube, des aimants rouges et bleus à perte de vue, le tunnel. Une ouverture en x = 0."""

    def __init__(self, x0=-60, x1=60, trou=2.6, brume=((.004, .008, .016), 30.0, 1.0)):
        B = brume
        A = texture("beton", tuile_bruit(1024, 1.5, 2, 5), tuile_bruit(1024, 1.0, 12, 2))
        k = Mat("tunnel")
        a = k.tex(A, k.n("NewGeometry", sortie=0), .11, boite=True)
        k.fin(k.principe(k.melange(a[0], (.030, .034, .040), (.12, .125, .13)), .7, normale=k.n("Bump", Strength=.4, Distance=.05, Height=a[1], sortie=0)), B)
        t = np.linspace(-.55, np.pi + .55, 60)
        X = np.linspace(x0, x1, 120)
        P = np.array([(x, 9.0 * math.cos(q), 5.2 * math.sin(q) - .8) for x in X for q in t])
        maillage("voute", P, grille(60, 120), k.m)
        m = Mat("dalle")
        a = m.tex(A, m.n("NewGeometry", sortie=0), .16)
        m.fin(m.principe(m.melange(a[0], (.020, .022, .026), (.075, .078, .082)), m.plage(a[0], .35, .7, .08, .45), normale=m.n("Bump", Strength=.12, Distance=.03, Height=a[1], sortie=0)), B)
        maillage("sol", [(x0, -10, -2.35), (x1, -10, -2.35), (x1, 10, -2.35), (x0, 10, -2.35)], [(0, 1, 2, 3)], m.m)
        acier = uni("acier", (.62, .65, .70), .22, .95, brume=B)
        noir = uni("noir", (.02, .022, .026), .4, .5, brume=B)
        cuivre = uni("cuivre", (.95, .42, .14), .25, .9, brume=B)
        c = [uni("aimant%d" % i, q, .32, .15, brume=B, Coat_Weight=.7) for i, q in enumerate(MAG)]
        self.O = []

        def bl(*q, **w):
            o = boite(*q, **w)
            self.O.append(o)
            return o
        for s in (-1, 1):
            L = np.arange(trou / 2 + .9, max(-x0, x1), 2.55)
            for i, x in enumerate(L):
                x *= s
                if not x0 < x < x1:
                    continue
                q = c[i % 2]
                for z in (-1, 1):
                    bl((x, 0, .58 * z), (1.75, 1.35, .62), q, biseau=.05)
                    bl((x, 0, .30 * z), (1.95, .80, .16), cuivre, biseau=.05)
                bl((x, .60, 0), (1.75, .30, .60), q, biseau=.03)
                bl((x, 0, -1.65), (1.2, .9, 1.45), noir, biseau=.04)
                for e in (-.95, .95):
                    P = tube([(x + e * .98, .0, 0), (x + e * 1.10, 0, 0)], .24, acier, "bride", 20)
            a, b = (trou / 2, max(-x0, x1) - 1)
            tube([(s * a, 0, 0), (s * (a + b) / 2, 0, 0), (s * b, 0, 0)], .135, acier, "tube", 20)
            tube([(s * a, 0, 0), (s * (a + .10), 0, 0)], .26, acier, "bride", 24)
            sphere((s * (a - .002), 0, 0), .11, noir, s=16).scale = (.05, 1, 1)
        self.nm = Mat("neon")
        self.nv = valeur(self.nm, 1)
        self.nc = valeur(self.nm, 0)
        self.nm.fin(self.nm.n("Emission", self.nm.melange(self.nc, (.80, .92, 1.0), (1.0, .06, .03)), self.nm.math("MULTIPLY", self.nv, 7.0)))
        self.L = []
        for x in np.arange(-24, 25, 4.0):
            boite((x, 1.2, 3.25), (1.7, .16, .07), self.nm.m)
            if abs(x) < 20:
                self.L.append(lampe((x, 0.2, 3.1), 260, (.75, .88, 1.0), .5, "AREA", (x, 0, 0), 1.2))
        # le faisceau
        fm = Mat("faisceau")
        self.fv = valeur(fm)
        fm.fin(fm.n("Emission", (.75, .92, 1.0), fm.math("MULTIPLY", self.fv, 14.0)))
        self.fm = fm.m

    def lumiere(self, f=1.0, rouge=0.0):
        self.nv.default_value, self.nc.default_value = float(f), float(rouge)
        for l in self.L:
            l.data.energy, l.data.color = float(260 * f), (MIX(.75, 1.0, rouge), MIX(.88, .10, rouge), MIX(1.0, .05, rouge))


class Faisceau:
    """Le trait de protons entre deux points, sa gaine de lumière et ses étincelles."""

    def __init__(self, a, b, r=.018, n=2600, graine=5):
        self.a, self.b = V3(*a), V3(*b)
        m = Mat("trait")
        self.v = valeur(m)
        self.c = valeur(m)
        m.fin(m.n("Emission", m.melange(self.c, (.70, .90, 1.0), (1.0, .05, .02)), m.math("MULTIPLY", self.v, m.math("SUBTRACT", 12.0, m.math("MULTIPLY", self.c, 8.5)))))
        self.o = tube([self.a, (self.a + self.b) / 2, self.b], r, m.m, "trait", 12)
        g = Mat("gaine")
        self.gc = valeur(g)
        f = g.n("LayerWeight", .5, sortie=1)
        g.fin(g.n("AddShader", g.n("BsdfTransparent"), g.n("Emission", g.melange(self.gc, (.12, .45, 1.0), (1.0, .04, .015)), g.math("MULTIPLY", g.math("POWER", g.math("SUBTRACT", 1.0, f), 3.0), g.attr("op")))))
        self.g = tube(np.linspace(self.a, self.b, 24), r * 5.5, g.m, "gaine", 20)
        self.g.data.attributes.new("op", "FLOAT", "POINT")
        e = Mat("etincelle")
        e.fin(e.n("Emission", e.melange(e.attr("op"), (1.0, .28, .05), (1.0, .85, .55)), e.math("MULTIPLY", e.attr("op"), 7.0)))
        R = np.random.default_rng(graine)
        self.P = Points("etincelles", n, e.m)
        self.k, self.d, self.w, self.p = R.random(n), R.normal(0, 1, (n, 3)), R.random(n), R.random(n)
        self.r = r
        self.l0 = np.array([v.co for v in self.o.data.vertices])
        self.g0 = np.array([v.co for v in self.g.data.vertices])

    def pose(self, t, tete=1.0, force=1.0, rouge=0.0, gerbe=1.0, porte=.5):
        """tete : jusqu'où le trait est arrivé (0..1)."""
        ax = self.b - self.a
        L2 = ax @ ax
        for o, q in ((self.o, self.l0), (self.g, self.g0)):
            s = ((q - self.a) @ ax) / L2
            bouge(o, q + (np.minimum(s, tete) - s)[:, None] * ax)
            o.hide_render = bool(force < .01 or tete < .004)
        bouge(self.g, op=np.full(len(self.g0), 1.5 * force * (1 + .15 * math.sin(t * 60))))
        self.v.default_value, self.c.default_value, self.gc.default_value = float(force), float(rouge), float(rouge)
        a = (self.p + t * (1.1 + self.w)) % 1
        q = self.a + ax * (self.k * tete)[:, None] + self.d * (porte * a ** .6 * (.3 + .7 * self.w))[:, None]
        self.P.pose(q, .0065 * (.4 + self.w) * (1 - a) * (gerbe > .01), op=(1 - a) * min(1, gerbe) * (.3 + .7 * self.w))


GAP = 1.38


def accroche(duree):
    """0 → 5 s : la tête est dans la machine ; à 0,38 s le faisceau part et la traverse. Temps négatifs : elle s'avance."""
    nuit()
    M, T, c = Machine(trou=2 * GAP + .2), Tete(), Camera(45)
    F = Faisceau((-GAP, 0, 0), (GAP, 0, 0))
    F2 = Faisceau((-GAP, 0, 0), (GAP, 0, 0), .010, 2400, 8)
    lampe((3.2, -4.2, 2.6), 260, (1.0, .78, .56), .5, "AREA", (0, 0, 0), 1.2)
    lampe((-2.5, 3.2, 2.2), 260, (.25, .60, 1.0), .5, "AREA", (0, 0, 0), 1.5)
    lf = lampe((0, -.8, .3), 0, (.55, .80, 1.0), .4)
    # le trajet vu depuis la tête doit tomber sur l'axe de la machine
    a, b = TRAJET
    v = (b - a) / np.linalg.norm(b - a)
    lac, tan = -math.atan2(v[1], v[0]), math.atan2(v[2], v[0])

    def image(t):
        d = t - .38
        av = SS(t, -1.9, -.55) if t < 0 else 1.0
        ha = float(math.exp(-max(0, d) * 2.2) * (d > 0))
        dose = float(SS(d, 0, .05)) * (1 - .55 * SS(t, 1.6, 3.2))
        T.etat((0, 0, 0), (0, 0, 0), 0, 0)
        R = (0, tan, lac)
        T.r.rotation_euler = R
        bpy.context.view_layer.update()
        m = T.vers((a + b) / 2)
        off = V3(-.02, 0, 0) - m
        off = off + V3(0, -1.9 * (1 - av), -.25 * (1 - av)) + V3(0, 0, .018 * math.sin(t * 1.7)) * (t < 0 or t > 2)
        su_ = SS(t, 3.45, 4.0)                                               # « il a survécu » : le cerveau bat
        T.etat(off, R, dose * (1 + .8 * ha), .35 * su_ * (.5 + .5 * math.sin((t - 3.5) * 9)) ** 4 + .5 * ha)
        on = float(d > 0) * (1 - SS(t, 2.6, 3.3))
        F.pose(t, LI(d, 0, .07) if d > 0 else 0, on * (1 + 1.2 * ha), 0, on * 1.0, .34)
        F2.pose(t + 9, 1.0 if d > .05 else 0, 0, 0, ha, .95)
        lf.data.energy = 170 * on * (.5 + ha)
        ro = .5 + .5 * math.sin(t * 7)
        M.lumiere(MIX(1.0, .45, on), .9 * on * ro if d > 0 else .25 * SS(t, -1.2, 0) * ro)
        g = -1.52 + .045 * t + .12 * SS(t, 3.0, 4.6)
        D = 6.9 - .60 * IOS(LI(t, .4, 3.0)) - .15 * t / 5
        c.pose((D * math.cos(g), D * math.sin(g), .55), (.02, 0, -.13), 45, tremble=.10 + 3.0 * ha * (d < 1.2), t=t, flou=D - .4, ouv=4)
        return {"entree": (-1.0, 0, 0), "sortie": (1.0, 0, 0), "cerveau": T.vers((-.08, 0, .55)).tolist()}
    return image


def tunnel(duree):
    """On file le long de la machine ; à 4,5 s elle s'allume : elle tourne encore."""
    nuit()
    M, c = Machine(-70, 70, trou=2 * GAP + .2), Camera(30)
    B = Faisceau((-60, 0, 0), (60, 0, 0), .05, 10)
    n = 3400
    m = Mat("paquets")
    m.fin(m.n("Emission", (.45, .80, 1.0), m.math("MULTIPLY", m.attr("op"), 9.0)))
    P = Points("paquets", n, m.m)
    r = np.random.default_rng(3)
    k, w, d3 = r.integers(0, 26, n), r.random(n), r.normal(0, 1, (n, 3))
    lp = [lampe((0, 0, .1), 0, (.35, .70, 1.0), .3) for _ in range(6)]
    T = Tete(6)

    def image(t):
        on = SS(t, 4.45, 4.62)
        cl = 1.0 if t < .9 else .55 + .45 * (math.sin(t * 31) * math.sin(t * 17) > -.3)
        M.lumiere(MIX(.75 * cl, .40, on), on * (.5 + .5 * math.sin(t * 9)))
        x = (-56 + 4.6 * k + 26 * t) % 119.6 - 60
        P.pose(np.stack([x - 1.6 * w ** 2 + .3 * d3[:, 0] * w, -.12 - .25 * 0 + .20 * d3[:, 1] * (.5 + w), .20 * d3[:, 2] * (.5 + w)], 1), .012 * (1.2 - w) * (on > .01), op=(1 - .8 * w) * on)
        for i, l in enumerate(lp):
            l.location, l.data.energy = ((-56 + 4.6 * (i + 9) + 26 * t) % 27.6 - 14, -.9, .2), float(45 * on)
        B.pose(t, 1, 0, 0, 0)
        B.o.hide_render = B.g.hide_render = True
        T.etat((0, .02, -.02), (0, 0, 0), 0, 0)
        u = IOS(LI(t, 0, duree))
        X = MIX(21, 4.6, 1 - (1 - LI(t, 0, duree)) ** 1.7)
        c.pose((X, MIX(-2.5, -2.9, u), MIX(1.4, .8, u)), (X - 6, MIX(.3, .1, u), MIX(-.3, -.1, u)) if t < 0 else tuple(MIX(V3(X - 6, .2, -.3), V3(0, 0, -.1), IOS(LI(t, 2.2, 5.6)))), MIX(27, 34, u), tremble=.12 + .5 * on, t=t, roulis=.04 * math.sin(t))
        return {"tete": (0, 0, .5)}
    return image


def course(duree):
    """Dans le tube : on suit les protons, presque à la vitesse de la lumière."""
    nuit((.002, .004, .012), (.001, .002, .008))
    c = Camera(20)
    m = Mat("paroi")
    x = m.n("SeparateXYZ", m.n("NewGeometry", sortie=0), sortie=None).outputs
    dx = valeur(m)
    f = m.math("FRACT", m.math("MULTIPLY", m.math("ADD", x[0], dx), .25))
    an = m.math("MULTIPLY", m.plage(f, .0, .03), m.plage(f, .10, .16, 1, 0))
    m.fin(m.n("AddShader", m.principe((.10, .13, .20), .16, .9), m.n("Emission", m.melange(m.plage(m.math("FRACT", m.math("MULTIPLY", m.math("ADD", x[0], dx), .125)), .49, .51), (.05, .35, 1.0), (1.0, .22, .04)), m.math("MULTIPLY", an, 3.2))), ((.10, .30, .75), 46.0, .9))
    tube(np.stack([np.linspace(-6, 130, 200), np.zeros(200), np.zeros(200)], 1), 1.6, m.m, "paroi", 64)
    r = np.random.default_rng(6)
    n = 900
    pr = Points("protons", n, uni("proton", (1.0, .20, .06), .2, emission=.9, Coat_Weight=.8))
    d, w = r.normal(0, 1, (n, 3)), r.random(n)
    nt = 9000
    e = Mat("filet")
    e.fin(e.n("Emission", e.melange(e.attr("op"), (.10, .40, 1.0), (.85, .97, 1.0)), e.math("MULTIPLY", e.attr("op"), 5.0)))
    F = Points("filets", nt, e.m)
    fa, fr, fx, fw = r.uniform(0, 6.28, nt // 30), r.uniform(.5, 1.5, nt // 30), r.uniform(0, 90, nt // 30), r.random(nt // 30)
    lp = lampe((9, 0, 0), 260, (1.0, .55, .30), .5)
    lampe((-1, 0, 1.2), 60, (.6, .8, 1.0), .5)

    def image(t):
        s = 34 * t + 9 * t * t
        dx.default_value = float(s)
        X = 11 + 5.0 * d[:, 0] * .55 + .4 * np.sin(t * 3 + w * 6)
        a = t * 2.2 + w * .8
        y, z = .34 * d[:, 1], .34 * d[:, 2]
        pr.pose(np.stack([X, y * np.cos(a) - z * np.sin(a), y * np.sin(a) + z * np.cos(a)], 1) + .012 * np.sin(t * 60 + d * 9), .052 + .02 * w)
        q = ((fx - s * (1.2 + .8 * fw)) % 90)[:, None] + np.arange(30)[None] * .075
        F.pose(np.stack([q.ravel(), np.repeat(fr * np.cos(fa), 30), np.repeat(fr * np.sin(fa), 30)], 1), .009, op=(np.broadcast_to(np.linspace(1, .1, 30), q.shape)).ravel() * np.repeat(.3 + .7 * fw, 30))
        lp.location = (10, 0, 0)
        u = IOS(LI(t, 0, duree))
        c.pose((MIX(-1.5, 3.2, u), .55 * math.sin(t * 1.4 + .5), .40 * math.cos(t * 1.4)), (13, 0, 0), MIX(17, 26, u), tremble=.35 + .5 * u, t=t, roulis=.5 * t - .5)
        return {"paquet": (11, 0, 0)}
    return image


def studio(rouge=.0):
    nuit((.010, .018, .040), (.001, .0015, .005))
    lampe((3.6, -4.0, 3.0), 330, (1.0, .78, .56), .6, "AREA", (0, 0, 0), 1.4)
    lampe((-3.2, 3.6, 2.6), 420, (.25, .55, 1.0), .6, "AREA", (0, 0, 0), 1.6)
    r = np.random.default_rng(31)
    n = 900
    P = Points("poudre", n, uni("poudre", (.35, .65, 1.0), .5, emission=1.4))
    p, w = np.stack([r.uniform(-6, 6, n), r.uniform(-6, 6, n), r.uniform(-4, 4, n)], 1), r.lognormal(-5.1, .5, n)
    return lambda t: P.pose(p + .12 * np.sin(t * .6 + p[:, ::-1] * 2), w)


def traverse(duree):
    """Ralenti : le faisceau entre par la nuque (0,35 s) et ressort près du nez (2,5 s)."""
    fo, T, c = studio(), Tete(), Camera(50)
    a, b = TRAJET
    a, b = a + (a - b) * .9, b + (b - a) * .9
    F = Faisceau(a, b, .020, 6000)
    lf = lampe((0, 0, 0), 0, (.7, .85, 1.0), .12)

    def image(t):
        fo(t)
        u = MIX(0, .335, LI(t, 0, .35)) + .33 * IOS(LI(t, .35, 2.45)) + .335 * LI(t, 2.45, 2.7) ** 1.5
        T.etat(chauffe=1.15 * SS(t, .35, 2.4), pouls=.25 * SS(t, .4, 1.0))
        F.pose(t, u, 1.0, 0, 1.0 * (t > .3), .24)
        p = a + (b - a) * u
        lf.location, lf.data.energy = p, 60
        g = MIX(-2.25, -.72, IOS(LI(t, .2, 2.7)))
        D = MIX(6.0, 5.3, LI(t, 0, 2.6))
        c.pose((D * math.cos(g), D * math.sin(g), .45), (.0, .0, -.05), 46, tremble=.12 + .8 * SS(t, 2.3, 2.5), t=t)
        return {"pointe": p.tolist(), "nuque": (TRAJET[0] * .70 + TRAJET[1] * .30 * 0 + V3(.08, .05, .05)).tolist(), "nez": (1.05, .16, -.22)}
    return image


def oeil(duree):
    """Un œil immense ; la pupille se ferme d'un coup, mille soleils s'y reflètent ; puis le calme (2,7 s)."""
    nuit((.010, .014, .024), (.002, .003, .006))
    c = Camera(60)
    # blanc de l'œil et iris (creusé), cornée brillante
    r = np.random.default_rng(12)
    N, R = 420, 150
    an, ra = np.meshgrid(np.linspace(0, 2 * np.pi, N + 1), np.linspace(0, 1, R))
    fib = .55 * fbm(np.cos(an) * 26 + 40, np.sin(an) * 26 + ra * 2.2 + 40, 5, 3) + .45 * fbm(np.cos(an) * 70 + 90, np.sin(an) * 70 + ra * 3 + 90, 3, 8)
    m = Mat("iris")
    u, f = m.attr("u"), m.attr("f")
    c0 = m.rampe(u, (0, (.30, .13, .03)), (.18, (.55, .28, .05)), (.42, (.05, .30, .42)), (.80, (.03, .16, .34)), (1, (.004, .010, .025)))
    c1 = m.melange(m.plage(f, .30, .72), m.melange(.75, c0, (.0, .01, .02)), m.melange(.35, c0, (.45, .85, 1.0)))
    ec = valeur(m)
    m.fin(m.principe(c1, .45, emission=c1, force=m.math("ADD", .25, ec), normale=m.n("Bump", Strength=.8, Distance=.05, Height=f, sortie=0)))
    ir = maillage("iris", np.zeros((an.size, 3)), grille(N + 1, R), m.m, attrs=("u", "f"))
    bouge(ir, u=ra.ravel(), f=fib.ravel())
    noir = uni("pupille", (.0, .0, .002), .3)
    maillage("fond_pupille", [(-1.1, .16, -1.1), (1.1, .16, -1.1), (1.1, .16, 1.1), (-1.1, .16, 1.1)], [(0, 1, 2, 3)], noir)
    s = Mat("blanc")
    p = s.n("TexCoord", sortie=3)
    ve = s.plage(s.n("TexVoronoi", Vector=s.n("VectorMath", p, s.n("TexNoise", Vector=p, Scale=3.0, sortie=1), props={"operation": "ADD"}), Scale=2.2, props={"feature": "DISTANCE_TO_EDGE"}), 0, .022, 1, 0)
    d = s.n("SeparateXYZ", p, sortie=None).outputs
    s.fin(s.principe(s.melange(s.math("MULTIPLY", ve, .45), (.80, .78, .76), (.62, .10, .07)), .22, Coat_Weight=1.0, Subsurface_Weight=.2, Subsurface_Scale=.1))
    # sphère percée devant l'iris
    A, B = np.meshgrid(np.linspace(0, 2 * np.pi, 161), np.linspace(math.asin(1.0 / 2.15), 2.6, 90))
    maillage("blanc", np.stack([2.15 * np.sin(B) * np.cos(A), 1.80 - 2.15 * np.cos(B) - .0, 2.15 * np.sin(B) * np.sin(A)], -1).reshape(-1, 3), grille(161, 90), s.m)
    k = Mat("cornee")
    fr = k.n("LayerWeight", .25, sortie=1)
    k.fin(k.n("MixShader", k.math("ADD", .06, k.math("MULTIPLY", fr, .5)), k.n("BsdfTransparent"), k.n("BsdfGlossy", (1, 1, 1), .02)))
    A, B = np.meshgrid(np.linspace(0, 2 * np.pi, 97), np.linspace(0, .86, 40))
    maillage("cornee", np.stack([1.34 * np.sin(B) * np.cos(A), .78 - 1.34 * np.cos(B), 1.34 * np.sin(B) * np.sin(A)], -1).reshape(-1, 3), grille(97, 40), k.m)
    # paupières : deux coques de peau
    pe = Mat("peau")
    h = pe.math("ADD", pe.bruit(pe.n("TexCoord", sortie=3), 9, 5), pe.math("MULTIPLY", pe.n("TexVoronoi", Vector=pe.n("TexCoord", sortie=3), Scale=26.0), .5))
    pe.fin(pe.principe(pe.melange(pe.bruit(pe.n("TexCoord", sortie=3), 2.2, 4), (.36, .17, .12), (.56, .34, .26)), .40, normale=pe.n("Bump", Strength=.55, Distance=.05, Height=h, sortie=0), Subsurface_Weight=.25, Subsurface_Scale=.12))
    pau = []
    for sg in (1, -1):
        A, B = np.meshgrid(np.linspace(-1.75, 1.75, 90), np.linspace(0, 1, 46))
        rr = 2.24 + .16 * np.sin(np.pi * np.clip(B * 3, 0, 1)) + .9 * SS(B, .25, 1)
        pau.append((maillage("paupiere", np.zeros((A.size, 3)), grille(90, 46), pe.m), A, B, rr, sg))
    cils = uni("cils", (.010, .007, .005), .4)
    ci = [(tube([(0, 0, 0), (0, 0, .1), (0, 0, .2), (0, 0, .3)], .02, cils, "cil", 6), sg, x) for sg in (1, -1) for x in np.linspace(-1.05, 1.05, 34 if sg > 0 else 24)]
    lampe((-3.5, -5, 4), 420, (1.0, .84, .70), .6, "AREA", (0, 0, 0), 1.6)
    lampe((4, -4, -1), 170, (.35, .60, 1.0), .6, "AREA", (0, 0, 0), 1.6)
    # mille soleils : des points de lumière sur un dôme, qui se reflètent dans la cornée
    n = 1000
    sm = Mat("soleils")
    sm.fin(sm.n("Emission", sm.melange(sm.attr("op"), (1.0, .55, .15), (1.0, .95, .80)), sm.math("MULTIPLY", sm.attr("op"), 26.0)))
    S = Points("soleils", n, sm.m)
    q = r.normal(0, 1, (n, 3))
    q /= np.linalg.norm(q, axis=1)[:, None]
    q[:, 1] = -np.abs(q[:, 1])
    ph = r.random(n)
    le = lampe((0, -4.5, 0), 0, (1.0, .92, .78), 1.0)
    # rayons de lumière au centre
    rn = 150
    rm = Mat("rayons")
    rm.fin(rm.n("Emission", rm.melange(rm.attr("op"), (1.0, .50, .12), (1.0, .96, .85)), rm.math("MULTIPLY", rm.attr("op"), 5.0)))
    Q = Points("rayons", rn * 24, rm.m)
    ra_, rl, rp = r.uniform(0, 6.283, rn), r.uniform(.5, 1, rn), r.random(rn)

    def paup(x, sg, ouv):
        return (ouv * (.98 if sg > 0 else .74) * np.clip(1 - (x / 1.62) ** 2, 0, 1) ** .62) * sg

    def image(t):
        fl = float(math.exp(-max(0, t - .55) * 1.25) * (t > .55)) * (1 - SS(t, 2.3, 2.75))
        pu = MIX(.60, .15, SS(t, .55, .74)) + .28 * SS(t, 2.5, 3.6) + .008 * math.sin(t * 9)
        rr = pu + (1.02 - pu) * ra
        ec.default_value = float(1.6 * fl)
        bouge(ir, np.stack([rr * np.cos(an), .10 * (1 - ra) + .02 * fib - .02, rr * np.sin(an)], -1).reshape(-1, 3))
        cli = max(0, 1 - abs(t - 2.62) / .13)                                # un battement de paupière
        ouv = MIX(.90, 1.08, SS(t, .5, .7)) * (1 - .97 * IOS(min(1, cli)))
        for o, A, B, rd, sg in pau:
            z0 = paup(A, sg, ouv)
            z = z0 + sg * B * 2.6
            y = 1.80 - np.sqrt(np.clip(rd ** 2 - np.clip(A, -1.9, 1.9) ** 2 * .9 - np.clip(z, -2.0, 2.0) ** 2 * .55, .02, None))
            bouge(o, np.stack([A * (1 + .8 * B), y, z], -1).reshape(-1, 3))
        for o, sg, x in ci:
            z = float(paup(np.array(x), sg, ouv))
            y = 1.80 - math.sqrt(2.27 ** 2 - x * x * .9 - z * z * .55)
            L = (.62 if sg > 0 else .34) * (1 - .25 * abs(x))
            v = [V3(x, y, z) + V3(x * .22, -.35, sg * .55 * s_) * (L * s_) for s_ in (0, .34, .67, 1)]
            P4 = []
            for i_, v_ in enumerate(v):
                e = .020 * (1 - .28 * i_)
                P4 += [v_ + V3(e * math.cos(j * math.pi / 3), 0, e * math.sin(j * math.pi / 3)) for j in range(6)]
            if len(o.data.vertices) == 24:
                bouge(o, np.array(P4))
        g = np.clip(fl * 1.6 * (.4 + .6 * np.sin(t * 7 + ph * 6.28) ** 2), 0, 1) * (t > .55)
        S.pose(q * (7.5, 7.5, 7.5), .10 + .22 * ph ** 3, op=g)
        le.data.energy = float(240 * fl)
        j = np.linspace(0, 1, 24)
        w = (rp + t * .8) % 1
        L = (rl * 2.6 * SS(t, .55, .8) * fl)[:, None] * (.25 + j[None])
        Q.pose(np.stack([L * np.cos(ra_ + t * .15)[:, None], np.full(L.shape, -.75), L * np.sin(ra_ + t * .15)[:, None]], -1).reshape(-1, 3), .012 * (1 - .6 * np.tile(j, rn)) * (fl > .05), op=(np.tile(1 - j, rn) * np.repeat(.3 + .7 * rl, 24) * fl).clip(0, 1))
        D = MIX(7.0, 5.9, IOS(LI(t, 0, 1.2))) + .5 * SS(t, 2.6, 3.8)
        c.pose((.5 * math.sin(t * .4), -D, .10), (0, 0, 0), 60, tremble=.10 + 2.4 * fl * math.exp(-max(0, t - .55) * 2), t=t)
        return {"pupille": (0, 0, 0)}
    return image


def dose(duree):
    """La tête tourne ; seul le trait reste, rouge."""
    fo, T, c = studio(), Tete(), Camera(50)
    a, b = TRAJET
    d = b - a
    F = Faisceau(a + d * .17, a + d * .845, .030, 3000)

    def image(t):
        fo(t + 5)
        k = MIX(.55, 1.3, SS(t, .8, 2.4))
        T.etat(chauffe=k, pouls=.05)
        F.pose(t, 1.0, .75 + .25 * math.sin(t * 8), 1.0, .8, .13)
        g = -.35 - .62 * t
        c.pose((5.9 * math.cos(g), 5.9 * math.sin(g), .55), (.0, 0, -.02), 46, tremble=.12, t=t)
        return {"trait": (a + d * .5).tolist()}
    return image


class Visage:
    """Buste plein, façon porcelaine : la peau peut gonfler (moitié gauche) ou vieillir (moitié droite)."""

    def __init__(self):
        P, F = tete_maille()
        self.P, self.F, self.N = P, F, normales(P, F)
        x, y, z = P.T
        self.face = SS(x, .15, .55) * SS(z, -1.25, -.95)
        self.g = SS(y, -.02, .12)                                             # côté touché
        # rides : front, pattes d'oie, sillon du nez à la bouche, joue, cou
        s = y * -1
        v = np.zeros(len(P))
        for k, h in enumerate((.40, .50, .60, .70)):
            v += np.exp(-((z - h - .05 * np.sin(s * 5 + k) - .02 * np.sin(s * 17)) / .016) ** 2) * SS(x, .30, .55) * .9
        for q in (-.42, -.16, .10, .36):
            L = np.hypot(s - .50, z - .06)
            v += np.exp(-((np.arctan2(z - .06, s - .50) - q) / .055) ** 2) * SS(L, .05, .10) * (1 - SS(L, .24, .34)) * (s > .48)
        v += 1.6 * np.exp(-((s - (.17 + .24 * np.clip((-.18 - z) / .36, 0, 1.3))) / .026) ** 2) * SS(z, -.64, -.56) * (1 - SS(z, -.24, -.16)) * (x > .4)
        for q in (0, .07, .14):
            L = np.hypot(s - .31, z - .10)
            v += .9 * np.exp(-((L - .24 - q) / .016) ** 2) * (z < .02) * (np.abs(s - .31) < .26) * (x > .4)
        for h in (-.62, -.70, -.79):
            v += .8 * np.exp(-((z - h + .35 * (s - .25)) / .014) ** 2) * SS(s, .24, .32) * (1 - SS(s, .55, .62)) * (x > .1)
        for h in (-1.22, -1.36, -1.52):
            v += .8 * np.exp(-((z - h - .04 * np.sin(s * 7)) / .018) ** 2)
        self.v = v * SS(s, .0, .05)
        self.lac = .5 * SS(s, .02, .2) * np.exp(-(((x - .72) / .4) ** 2 + ((s - .40) / .20) ** 2 + ((z + .62) / .22) ** 2)) + .35 * SS(s, .02, .1) * np.exp(-(((s - .31) / .16) ** 2 + ((z + .14) / .09) ** 2)) * (x > .4)
        m = Mat("porcelaine")
        n = m.bruit(m.n("TexCoord", sortie=3), 60, 3)
        co = m.melange(m.attr("rouge"), m.melange(m.attr("age"), (.72, .50, .40), (.50, .36, .29)), (.80, .13, .08))
        co = m.melange(m.attr("creux"), co, (.16, .07, .05))
        m.fin(m.principe(co, .38, normale=m.n("Bump", Strength=.10, Distance=.01, Height=n, sortie=0), Subsurface_Weight=.25, Subsurface_Scale=.10, Subsurface_Radius=(1, .35, .2), Coat_Weight=.35, Coat_Roughness=.25))
        self.o = triangles("visage", P, F, m.m, ("rouge", "age", "creux"))

    def etat(self, gonfle=0.0, age=0.0):
        P, N, (x, y, z) = self.P, self.N, self.P.T
        b = gonfle * self.face * self.g * (.19 * np.exp(-(((z + .28) / .40) ** 2 + ((y - .42) / .34) ** 2)) + .055 * np.exp(-(((z - .07) / .24) ** 2 + ((y - .32) / .26) ** 2)) + .02 * np.exp(-(((z + .53) / .10) ** 2 + ((y - .12) / .14) ** 2)))
        a = -.030 * age * self.v
        Q = P + N * (b + a)[:, None]
        Q[:, 2] -= .16 * age * self.lac
        bouge(self.o, Q, rouge=(b * 3.0).clip(0, .55), age=age * SS(-y, -.01, .03), creux=(age * self.v * .55).clip(0, .8))


def gonfle(duree):
    """Il n'en parle à personne ; puis la moitié gauche gonfle (1,6 → 2,8 s)."""
    fo, S, c = studio(), Visage(), Camera(50)
    lampe((4.5, 3.4, 1.6), 170, (.85, .90, 1.0), .6, "AREA", (0, 0, -.1), 1.6)

    def image(t):
        fo(t + 9)
        g = SS(t, 1.55, 2.7) * (1 + .05 * math.sin(t * 8.5))
        S.etat(g, 0)
        u = IOS(LI(t, .9, 2.4))
        a = MIX(-.62, .34, u)
        D = MIX(5.4, 4.5, u)
        c.pose((D * math.cos(a), D * math.sin(a), MIX(.30, .05, u)), (.15, .03, -.12), 48, tremble=.12 + .4 * SS(t, 1.5, 1.8) * (1 - SS(t, 2.4, 2.8)), t=t)
        return {"joue": (.78, .62, -.25), "bouche": (1.02, 0, -.53)}
    return image


def medecins(duree):
    """Un cœur de lumière bat derrière la tête de verre ; la thèse tombe sur la table (2,35 s)."""
    fo, T, c = studio(), Tete(), Camera(50)
    m = Mat("trace")
    m.fin(m.n("Emission", m.melange(m.attr("op"), (.05, .8, .35), (.7, 1.0, .85)), m.math("MULTIPLY", m.attr("op"), 6.0)))
    n = 2600
    P = Points("trace", n, m.m)
    x = np.linspace(-3.2, 3.2, n)

    def onde(q):
        q = q % 1
        g = lambda c_, l, h: h * np.exp(-((q - c_) / l) ** 2)
        return g(.30, .030, .12) + g(.385, .010, -.16) + g(.41, .011, 1.0) + g(.44, .012, -.30) + g(.62, .045, .20)
    # la thèse : une pile de feuilles reliée
    pa, cu = uni("papier", (.86, .82, .74), .7), uni("cuir", (.30, .035, .030), .35, Coat_Weight=.5)
    orr = uni("or", (1.0, .62, .14), .25, .6, emission=.55)
    L = lier(bpy.data.objects.new("these", None))
    O = [boite((0, 0, 0), (1.62, 2.16, .34), pa), boite((0, 0, .20), (1.74, 2.28, .055), cu, biseau=.02), boite((0, 0, -.20), (1.74, 2.28, .055), cu, biseau=.02), boite((-.86, 0, 0), (.06, 2.28, .44), cu, biseau=.02)]
    for i, (yy, w) in enumerate(((.55, 1.15), (.35, .8), (-.80, .55))):
        O.append(boite((0, yy, .235), (w, .055, .012), orr))
    et = [boite((.0, -.22, .235), (.42, .05, .012), orr) for _ in range(4)]
    for i, o in enumerate(et):
        o.rotation_euler = (0, 0, i * math.pi / 4)
    for o in O + et:
        o.parent = L
    L.rotation_mode, L.scale = "ZYX", (.60,) * 3
    r = np.random.default_rng(2)
    cn = 700
    Co = Points("confettis", cn, orr)
    cv, cw = r.normal(0, 1, (cn, 3)), r.random(cn)

    def image(t):
        fo(t + 14)
        T.etat((0, 0, 0), (0, 0, 0), .12, .55 * float(onde(np.array([(t * 1.35 + .0) % 1 + .02]))[0]))
        s = x * .5 + 3.0
        av = (t * 2.35) % 1e9
        ph = (x - 3.2) * .43 + t * 1.35
        y = 1.15 * onde(ph)
        lg = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
        q = np.interp(np.linspace(0, lg[-1], n), lg, x)                      # points régulièrement espacés, même dans les pics
        y = 1.15 * onde((q - 3.2) * .43 + t * 1.35)
        P.pose(np.stack([np.full(n, -1.75), q, .34 + y], 1), .020, op=np.interp(q, (-3.2, -1.0, 3.0, 3.2), (0, .5, 1, 1)))
        d = t - 2.40
        z = -1.30 + (4.2 * (1 - LI(t, 2.02, 2.40) ** 2) if d < 0 else .10 * math.exp(-d * 9) * abs(math.sin(d * 26)))
        to = 1.1 * (1 - LI(t, 2.02, 2.40)) if d < 0 else 0
        L.location, L.rotation_euler = (1.55, -.02, z), (0, .98 + to, math.pi / 2 + .06 + .5 * to)
        a = max(0., d)
        Co.pose(V3(1.7, 0, -1.2) + cv * (.4, 1.0, .5) * (1 - math.exp(-a * 4)) + np.stack([0 * cw, 0 * cw, 2.4 * cw * (1 - np.exp(-a * 4)) - 1.6 * a * a], 1), np.where(a > 0, .008 + .016 * cw ** 3, 0))
        g = .32 - .16 * t
        D = 5.6 - .15 * t
        c.pose((D * math.cos(g), D * math.sin(g), .45), (.1, 0, -.35 - .10 * SS(t, 2.0, 2.4)), 46, tremble=.10 + 1.8 * math.exp(-a * 7) * (d > 0), t=t)
        return {"these": (1.8, 0, -1.2), "coeur": (-1.75, 1.2, 1.4)}
    return image


def rides(duree):
    """Les années passent : une moitié vieillit, l'autre pas. Reste en décor derrière l'appli."""
    fo, S, c = studio(), Visage(), Camera(50)
    lampe((4.5, 3.4, 1.6), 170, (.85, .90, 1.0), .6, "AREA", (0, 0, -.1), 1.6)

    def image(t):
        fo(t + 20)
        S.etat(0, IOS(LI(t, .55, 2.5)))
        g = MIX(-.42, .30, IOS(LI(t, 0, 2.9))) + .05 * math.sin(t)
        D = MIX(5.2, 4.3, IOS(LI(t, 0, 2.6)))
        c.pose((D * math.cos(g), D * math.sin(g), .12), (.15, 0, -.12), 48, tremble=.08, t=t)
        return {"jeune": (.85, .45, -.25), "vieux": (.85, -.45, -.25), "haut": (.95, 0, .75), "bas": (.90, 0, -1.02)}
    return image


def boucle(duree):
    f = accroche(5.0)
    return lambda t: f(t - duree)


SCENES = {f.__name__: f for f in (accroche, tunnel, course, traverse, oeil, dose, gonfle, medecins, rides, boucle)}
