"""La crevette-pistolet (unités : centimètres). Une crevette tigrée construite en code, son récif, le tir, la bulle, le sous-marin."""
from base import *
from base import image as texture

EAU = (0.010, 0.105, 0.20)
BR = (EAU, 60.0, 1.0)


def eau_monde(haut=(0.03, 0.34, 0.52), bas=(0.004, 0.040, 0.095)):
    m = Mat("eau", monde=True)
    z = m.n("SeparateXYZ", m.n("TexCoord", sortie=0), sortie=2)
    m.t.links.new(m.n("Background", m.rampe(m.plage(z, -0.5, 0.9, lisse=False), (0.0, bas), (0.45, (0.012, 0.12, 0.22)), (1.0, haut)), 1.0), m.sortie.inputs[0])


def mat_corps(nom="corps", brume=BR):
    """Carapace translucide, zébrée de brun orangé."""
    m = Mat(nom)
    u, v = m.attr("u"), m.attr("v")
    p = m.n("TexCoord", sortie=3)
    n = m.bruit(p, 1.6, 3, 0.55)
    o = m.math("SINE", m.math("ADD", m.math("MULTIPLY", u, m.attr("raies")), m.math("MULTIPLY", m.math("SUBTRACT", n, 0.5), 5.5)))
    raie = m.plage(o, -0.25, 0.35)
    c = m.melange(raie, (0.93, 0.70, 0.40), (0.42, 0.075, 0.020))
    pt = m.plage(m.n("TexVoronoi", Vector=p, Scale=7.0), 0.10, 0.18)
    c = m.melange(pt, (1.0, 0.90, 0.66), c)
    h = m.math("ADD", m.bruit(p, 26, 3), m.math("MULTIPLY", raie, 0.4))
    return m.fin(m.principe(c, 0.30, normale=m.n("Bump", Strength=0.22, Distance=0.02, Height=h, sortie=0), emission=c, force=0.05,
                            Coat_Weight=0.5, Coat_Roughness=0.12, Subsurface_Weight=0.25, Subsurface_Scale=0.12, Subsurface_Radius=(1.0, 0.4, 0.2)), brume)


class Crevette:
    """Tête vers +x, posée sur z = 0. ouvre : 0 pince fermée, 1 armée."""

    def __init__(self, brume=BR):
        self.r = lier(bpy.data.objects.new("crevette", None))
        c = mat_corps(brume=brume)
        lila = uni("pattes", (0.36, 0.20, 0.62), 0.35, brume=brume, Coat_Weight=0.4)
        crem = uni("creme", (0.95, 0.62, 0.30), 0.35, brume=brume, Coat_Weight=0.4)
        noir = uni("oeil", (0.005, 0.005, 0.008), 0.06, brume=brume, Coat_Weight=1.0)
        P = []

        def f(*a, raies=0.0, parent=None, **k):
            o = fuseau(*a, **k)
            o.data.attributes.new("raies", "FLOAT", "POINT")
            bouge(o, raies=np.full(len(o.data.vertices), raies))
            if parent is None:
                P.append(o)
            else:
                o.parent = parent
            return o
        # tête et thorax
        f([(-0.15, 0, 0.72), (0.45, 0, 0.80), (1.05, 0, 0.78), (1.62, 0, 0.72)], [0.34, 0.42, 0.40, 0.30, 0.05], [0.36, 0.46, 0.42, 0.28, 0.03], c, raies=15, n=60, cotes=40)
        f([(1.45, 0, 0.86), (1.75, 0, 0.90), (1.98, 0, 0.90)], [0.05, 0.03, 0.005], [0.05, 0.03, 0.005], c)      # rostre
        # abdomen : six anneaux qui se recouvrent, courbés
        a = np.linspace(0, 1, 8)
        X, Z = -0.12 - 1.95 * a, 0.72 + 0.16 * np.sin(a * 2.6) - 0.36 * a ** 2
        for i in range(6):
            p, q = np.array([X[i] + 0.05, 0, Z[i]]), np.array([X[i + 1] - 0.10, 0, Z[i + 1]])
            w = 0.37 - 0.040 * i
            f([p, (p + q) / 2, q], [w * .93, w * 1.03, w * 1.05], [w * 1.02, w * 1.12, w * 1.10], c, raies=5.5, n=20, cotes=36)
            if i < 5:
                for s in (-1, 1):
                    m_ = (p + q) / 2
                    f([m_ + [0, s * .17, -.25], m_ + [-.06, s * .24, -.44], m_ + [-.16, s * .25, -.58]], [.05, .06, .02], [.10, .10, .02], crem, n=12, cotes=10)
        b = np.array([X[6], 0, Z[6]])
        f([b, b + [-.32, 0, -.06], b + [-.62, 0, -.08]], [.13, .13, .02], [.09, .06, .015], c, raies=9)
        for s in (-1, 1):
            for e, l in ((0.18, 0.62), (0.42, 0.56)):
                f([b + [0, s * .06, -.04], b + [-l * .55, s * e * .7, -.08], b + [-l, s * e, -.10]], [.05, .15, .03], [.03, .035, .01], c, raies=9, n=22)
        # yeux, à fleur de tête
        for s in (-1, 1):
            P.append(sphere((1.50, s * 0.155, 0.905), 0.075, noir, s=20))
        # antennes
        self.ant = []
        for s in (-1, 1):
            for (dy, dz, l, r) in ((0.9, 1.1, 3.0, .020), (0.35, 0.55, 1.2, .024), (0.55, 0.15, 0.9, .024)):
                k = np.linspace(0, 1, 26)
                Q = np.stack([1.55 + l * (0.75 * k - 0.35 * k ** 2 * (dz > 1)), s * (0.12 + dy * k ** 1.2), 0.78 + dz * k ** 0.8 * (1 + 0.0 * k) - 0.25 * dz * k ** 3], 1)
                P.append(tube(Q, r * (1 - 0.8 * k), crem, "antenne", 6))
        # pattes marcheuses
        for s in (-1, 1):
            for i, x in enumerate((0.95, 0.66, 0.38, 0.10)):
                av = (0.35, 0.08, -0.18, -0.45)[i]
                P.append(tube([(x, s * .22, .55), (x + av * .4, s * .62, .78), (x + av * .8, s * .86, .42), (x + av, s * 1.0, .0)], [.062, .055, .04, .012], lila, "patte", 10))
        # petite pince (côté gauche, +y)
        f([(1.15, .26, .52), (1.55, .52, .50), (1.95, .55, .46)], [.07, .07, .08], [.07, .07, .08], c, raies=8, n=16)
        f([(1.92, .55, .46), (2.25, .50, .46), (2.62, .42, .44)], [.09, .13, .02], [.09, .11, .02], c, raies=8, n=20)
        # bras et grosse pince (côté droit, -y)
        f([(1.05, -.30, .55), (1.32, -.62, .66), (1.62, -.74, .72)], [.09, .12, .15], [.10, .13, .16], c, raies=8, n=20)
        self.pince = lier(bpy.data.objects.new("pince", None))
        self.pince.location = (1.58, -0.76, 0.74)
        self.pince.rotation_mode = "XYZ"
        g = self.pince
        bo = lambda t, a_: 1 + 0.035 * np.sin(a_ * 3 + t * 9) + 0.02 * np.sin(a_ * 7 + t * 21)
        f([(-.05, 0, 0), (.55, 0, .03), (1.15, 0, .02), (1.62, 0, -.02)], [.13, .36, .42, .36, .20], [.15, .43, .52, .44, .20], c, raies=13, n=60, cotes=44, parent=g, bosse=bo)
        f([(1.35, 0, -.20), (1.85, 0, -.23), (2.25, 0, -.16), (2.48, 0, -.02)], [.24, .19, .12, .015], [.23, .15, .10, .015], c, raies=7, n=40, cotes=28, parent=g)       # doigt fixe
        self.creux = sphere((1.86, 0, -.105), .085, uni("creux", (.10, .03, .03), .4, brume=brume), s=20)
        self.creux.scale = (1.6, 1, .5)
        self.creux.parent = g
        self.doigt = lier(bpy.data.objects.new("doigt", None))
        self.doigt.parent, self.doigt.location, self.doigt.rotation_mode = g, (1.42, 0, .22), "XYZ"
        rouge = Mat("doigt")
        u = rouge.attr("u")
        rc = rouge.melange(rouge.plage(u, .45, .9), (.55, .10, .03), (1.0, .82, .60))
        rouge.fin(rouge.principe(rc, .25, Coat_Weight=.6, emission=rc, force=.05), brume)
        f([(-.12, 0, -.05), (.25, 0, .08), (.65, 0, .02), (1.0, 0, -.18)], [.17, .20, .13, .012], [.17, .19, .12, .012], rouge.m, n=40, cotes=28, parent=self.doigt)
        f([(.36, 0, -.02), (.40, 0, -.17), (.42, 0, -.25)], [.11, .085, .05], [.13, .10, .05], rouge.m, n=14, cotes=20, parent=self.doigt, haut=(1, 0, 0))                    # le piston
        for o in P:
            o.parent = self.r
        g.parent = self.r

    def pose(self, p=(0, 0, 0), cap=0.0, ouvre=0.0, leve=0.0, tourne=0.0, tangage=0.0):
        self.r.location, self.r.rotation_euler = p, (0, tangage, cap)
        self.pince.rotation_euler = (0, -leve, tourne)
        self.doigt.rotation_euler = (0, -1.55 * ouvre, 0)
        bpy.context.view_layer.update()

    def bout(self, d=(2.6, 0, 0)):
        """Un point repéré dans la pince, en coordonnées du décor."""
        return np.array(self.pince.matrix_world @ Vector(d))


def recif(caust=True, graine=3, fond=True):
    """Sable à rides, reflets de lumière qui dansent, coraux flous."""
    A = texture("caust", tuile_dentelle(1024, 16, 0.05, 2), tuile_bruit(1024, 1.7, 3, 5), tuile_bruit(1024, 0.9, 20, 7))
    t = []

    def reflet(k, p, force):
        d = k.n("Value", sortie=None)
        t.append(d.outputs[0])
        mv = k.n("VectorMath", p, k.n("CombineXYZ", d.outputs[0], k.math("MULTIPLY", d.outputs[0], -.7), 0.0), props={"operation": "ADD"})
        a, b = k.tex(A, mv, 1 / 9.0), k.tex(A, p, 1 / 7.0, None, .3, .6)
        b2 = k.tex(A, k.n("VectorMath", p, k.n("CombineXYZ", k.math("MULTIPLY", d.outputs[0], -.8), d.outputs[0], 0.0), props={"operation": "ADD"}), 1 / 8.0, None, .4)
        return k.math("MULTIPLY", k.math("MULTIPLY", k.math("SUBTRACT", 1.0, k.plage(a[0], 0, .30)), k.math("SUBTRACT", 1.0, k.plage(b2[0], 0, .45))), force)
    k = Mat("sable")
    p = k.n("NewGeometry", sortie=0)
    g, h = k.tex(A, p, 1 / 6.0), k.tex(A, p, 1 / 1.7)
    c = k.melange(h[2], (0.30, 0.22, 0.14), (0.72, 0.58, 0.40))
    k.fin(k.principe(c, 0.9, emission=(0.65, 0.95, 1.0), force=reflet(k, p, 0.55), normale=k.n("Bump", Strength=0.7, Distance=0.10, Height=k.math("ADD", g[1], k.math("MULTIPLY", h[2], .3)), sortie=0)), BR)
    X, Y = np.meshgrid(np.linspace(-40, 60, 420), np.linspace(-50, 60, 420))
    Z = 0.35 * (fbm(X / 5, Y / 5, 4, 2) - .5) + 0.05 * np.sin(X * 2.4 + 3 * fbm(X / 6, Y / 6, 3, 8)) - 0.02
    Z += 5.0 * SS(np.hypot(X, Y), 12, 40) * fbm(X / 11, Y / 11, 5, 4)
    if fond:
        maillage("sable", np.stack([X, Y, Z * np.where(np.hypot(X - .5, Y) < 4, .25, 1)], -1).reshape(-1, 3), grille(420, 420), k.m)
    r = np.random.default_rng(graine)
    coul = [(0.95, 0.20, 0.16), (1.0, 0.45, 0.06), (0.62, 0.12, 0.55), (0.95, 0.72, 0.12), (0.16, 0.55, 0.60), (0.90, 0.25, 0.45)]
    M = []
    for i, q in enumerate(coul):
        k = Mat("corail%d" % i)
        p = k.n("NewGeometry", sortie=0)
        b = k.tex(A, p, 1 / 2.0)
        k.fin(k.principe(k.melange(b[2], tuple(.45 * v for v in q), q), .7, emission=q, force=k.math("ADD", .03, reflet(k, p, .25)), normale=k.n("Bump", Strength=.8, Distance=.08, Height=b[2], sortie=0)), BR)
        M.append(k.m)

    bouts = {k.name: [] for k in M}

    def branche(p, d, l, e, n, mat):
        q = p + d * l
        tube([p, (p + q) / 2 + r.normal(0, .05 * l, 3), q], [e, e * .85, e * .7 if n else e * .55], mat, "corail", 9)
        if not n:
            bouts[mat.name].append((q, e * .62))
        for _ in range(n and r.integers(2, 4)):
            v = d + r.normal(0, .55, 3)
            v[2] = abs(v[2]) + .15
            branche(q, v / np.linalg.norm(v), l * r.uniform(.6, .85), e * .72, n - 1, mat)
    for i in range(17):
        a, R = r.uniform(0.25, 2.9) if i < 13 else r.uniform(3.2, 6.1), r.uniform(6.5, 17)
        c0 = np.array([R * math.cos(a), R * math.sin(a), -.1])
        if i % 3 == 0:                                                      # boule de corail
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1)
            o = bpy.context.object
            co = np.array([v.co for v in o.data.vertices])
            f = 1 + .16 * np.sin(co[:, 0] * 14 + 4 * fbm(co[:, 1] * 3, co[:, 2] * 3, 3, i)) * .5
            bouge(o, co * f[:, None] * r.uniform(1.2, 2.8) * np.array([1.2, 1.1, .8]))
            o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
            o.location = c0
            o.data.materials.append(M[i % 6])
        else:
            for _ in range(3):
                v = np.array([r.normal(0, .4), r.normal(0, .4), 1])
                branche(c0, v / np.linalg.norm(v), r.uniform(.9, 1.8), r.uniform(.14, .30), 3, M[i % 6])
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 11), np.linspace(0.02, np.pi - .02, 7))
    bo = np.stack([np.cos(a) * np.sin(b), np.sin(a) * np.sin(b), np.cos(b)], -1).reshape(-1, 3)
    for k in M:                                                            # tous les bouts arrondis d'une couleur en un seul maillage
        L = bouts[k.name]
        if L:
            maillage("bouts", np.concatenate([q + e * bo for q, e in L]), np.concatenate([grille(11, 7) + i * len(bo) for i in range(len(L))]), k)
    n = 1500
    pa = Points("particules", n, uni("part", (.7, .95, 1.0), .5, emission=.8))
    pp = np.stack([r.uniform(-12, 16, n), r.uniform(-14, 18, n), r.uniform(0, 14, n)], 1)
    pr = r.lognormal(-4.3, .5, n)

    def bouger(tps):
        for d in t:
            d.default_value = tps * .7
        pa.pose(pp + np.stack([.2 * np.sin(tps * .8 + pp[:, 1]), .2 * np.sin(tps * .6 + pp[:, 2]), .15 * np.sin(tps * .7 + pp[:, 0])], 1), pr)
    return bouger


def jour():
    soleil((-0.25, 0.45, -1), 4.2, (0.85, 0.97, 1.0), 0.10)
    lampe((5, -7, 6), 900, (1.0, 0.86, 0.66), 2.0, "AREA", (1, 0, 1), 3.0)
    lampe((-4, 6, 5), 700, (0.35, 0.80, 1.0), 2.0, "AREA", (0, 0, 1), 3.0)


class Bulle:
    """Bulle de cavitation : peau de verre irisée."""

    def __init__(self, brume=None):
        m = Mat("bulle")
        f = m.n("LayerWeight", 0.35, sortie=1)
        ir = m.rampe(m.math("FRACT", m.math("ADD", m.math("MULTIPLY", f, 1.7), m.math("MULTIPLY", m.bruit(m.n("TexCoord", sortie=3), 1.4, 3), .5))),
                     (0, (.35, .75, 1.0)), (.35, (.75, .45, 1.0)), (.65, (1.0, .75, .45)), (1, (.35, .95, .9)))
        gl = m.n("BsdfGlossy", (1, 1, 1), 0.03)
        a = m.math("POWER", f, 2.4)
        sh = m.n("MixShader", m.math("ADD", .10, m.math("MULTIPLY", a, .55), borne=True), m.n("BsdfTransparent"), m.n("AddShader", gl, m.n("Emission", ir, m.math("MULTIPLY", a, 1.5))))
        m.fin(sh, brume)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1)
        self.o = bpy.context.object
        self.o.data.polygons.foreach_set("use_smooth", np.ones(len(self.o.data.polygons), bool))
        self.o.data.materials.append(m.m)
        self.co = np.array([v.co for v in self.o.data.vertices])

    def pose(self, p, r, t, ondule=0.05, plis=0.0):
        c = self.co
        d = ondule * (np.sin(3 * c[:, 0] + t * 7) * np.sin(4 * c[:, 1] - t * 5) + .6 * np.sin(5 * c[:, 2] + t * 9))
        if plis:
            d = d - plis * (fbm(c[:, 0] * 3 + 5, c[:, 1] * 3 + c[:, 2] * 2, 4, 6) - .35)
        bouge(self.o, c * (max(r, 1e-4) * (1 + d))[:, None] + np.asarray(p))


def onde_choc(n=3):
    """Anneaux de choc translucides."""
    m = Mat("onde")
    f = m.n("LayerWeight", 0.5, sortie=1)
    m.fin(m.n("AddShader", m.n("BsdfTransparent"), m.n("Emission", (.55, .85, 1.0), m.math("MULTIPLY", m.math("POWER", f, 5.0), m.attr("op")))))
    R = []
    for _ in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1)
        o = bpy.context.object
        o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        o.data.materials.append(m.m)
        o.data.attributes.new("op", "FLOAT", "POINT")
        R.append(o)

    def pose(p, rr, op):
        for o, a, b in zip(R, rr, op):
            o.location, o.scale = p, (max(a, 1e-3),) * 3
            o.hide_render = bool(b < .01 or a < .01)
            bouge(o, op=np.full(len(o.data.vertices), b))
    return pose


def etincelle(nom="coeur", coul=(1.0, .80, .45), force=60.0):
    m = Mat(nom)
    v = m.n("Value", sortie=None)
    m.fin(m.n("Emission", coul, m.math("MULTIPLY", v.outputs[0], force)))
    return sphere((0, 0, 0), 1.0, m.m, s=24), v.outputs[0]


def accroche(duree):
    """0 → 5,1 s : elle vise l'écran et tire tout de suite ; temps négatifs = la fin de la boucle (elle réarme)."""
    eau_monde()
    jour()
    bg, C, c, B = recif(), Crevette(), Camera(50), Bulle(BR)
    on = onde_choc(3)
    co, cf = etincelle()
    L = lampe((0, 0, 0), 0, (1.0, .82, .55), .1)
    r = np.random.default_rng(2)
    n = 2600
    jet = Points("jet", n, uni("jet", (.85, .97, 1.0), .2, emission=1.6))
    jv, jk = r.normal(0, 1, (n, 3)), r.random(n)
    TIR = 0.42

    def image(t):
        bg(t)
        d = t - TIR
        arme = SS(t, -1.9, -0.5) if t < TIR - .03 else 1 - LI(d, -.03, .03)
        re = math.exp(-max(0, d) * 6) * (d > 0)
        rearme = SS(t, 2.0, 3.2) * (1 - 0)                                   # elle réarme pendant « presque aussi chaud que le Soleil »
        arme = max(arme, rearme) if t > 1.5 else arme
        k = LI(t, 0, duree)
        C.pose((-.25 * re, 0, .02 * math.sin(t * 2.2)), -0.10 + .03 * math.sin(t * 1.3), arme, .16 + .10 * re + .03 * math.sin(t * 1.7), .06)
        g = C.bout((2.62, 0, -.02))
        ax = C.bout((3.6, 0, 0.02)) - C.bout((2.6, 0, 0))
        # jet et bulle vers la caméra
        a = max(0, d)
        s = (1 - np.exp(-a * (3.5 + 3 * jk))) * (1.6 + 2.6 * jk)
        jet.pose(g + ax * s[:, None] + jv * (.03 + .10 * s[:, None]), np.where((a > 0) & (a < 1.1), .012 * (1 - a / 1.1) * (.4 + jk), 0))
        rb = .62 * math.sin(math.pi * LI(a, 0, .75)) ** .7 if 0 < a < .75 else 0
        pb = g + ax * (.5 + 1.0 * (1 - math.exp(-a * 5)))
        B.pose(pb, rb, t, .06, .3 * LI(a, .5, .75))
        e = math.exp(-((a - .77) / .06) ** 2) + math.exp(-(max(0, a - .77)) * 7) * (a > .77)
        # petite lueur au creux de la pince quand elle réarme : « presque aussi chaud que le Soleil »
        lu = .5 * SS(t, 2.6, 3.6) * (.8 + .2 * math.sin(t * 23)) * (1 - SS(t, 4.9, 5.1))
        if e > .02:
            co.location, co.scale = pb, (.05 + .16 * e,) * 3
        else:
            co.location, co.scale = C.bout((1.95, 0, .12)), (.035 + .07 * lu,) * 3
        cf.default_value = e + lu
        co.hide_render = bool(e + lu < .02)
        L.location, L.data.energy = co.location, 900 * e + 120 * lu
        on(pb, [6 * LI(a, .77 + .07 * i, 1.5 + .07 * i) for i in range(3)], [2.2 * (1 - LI(a, .77 + .07 * i, 1.4 + .07 * i)) * (a > .77) for i in range(3)])
        u = IOS(LI(t, 1.6, 4.8))
        c.pose((MIX(7.6, 6.3, u) - .25 * k, MIX(-3.2, -4.4, u), MIX(1.35, 2.1, u)), (MIX(1.2, 2.0, u), MIX(-.55, -.72, u), MIX(1.05, .95, u)), MIX(44, 50, u) , tremble=.12 + 2.0 * re, t=t,
               flou=float(np.linalg.norm(np.array([7.6, -3.2, 1.35]) - g)) * MIX(1, .82, u), ouv=5.6)
        return {"pince": C.bout((1.9, 0, .1)).tolist(), "oeil": (1.5, -.15, .9)}
    return image


SCENES = {"accroche": accroche}
