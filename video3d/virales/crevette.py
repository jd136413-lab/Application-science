"""La crevette-pistolet (unités : centimètres). Une crevette tigrée construite en code, son récif, le tir, la bulle, le sous-marin."""
from base import *
from base import image as texture

EAU = (0.010, 0.105, 0.20)
BR = ((0.004, 0.055, 0.115), 26.0, 1.0)


def eau_monde(haut=(0.020, 0.26, 0.40), bas=(0.001, 0.012, 0.035)):
    m = Mat("eau", monde=True)
    z = m.n("SeparateXYZ", m.n("TexCoord", sortie=0), sortie=2)
    m.t.links.new(m.n("Background", m.rampe(m.plage(z, -0.5, 0.9, lisse=False), (0.0, bas), (0.45, tuple(.45 * h + .3 * b for h, b in zip(haut, bas))), (1.0, haut)), 1.0), m.sortie.inputs[0])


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
            P.append(sphere((1.50, s * 0.20, 0.93), 0.125, noir, s=24))
            P.append(sphere((1.47, s * 0.19, 0.92), 0.128, crem, s=24))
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
        f([(-.05, 0, 0), (.55, 0, .03), (1.15, 0, .02), (1.62, 0, -.02)], [.13, .36, .42, .36, .20], [.15, .43, .52, .44, .20], c, raies=13, n=60, cotes=44, parent=g, bosse=bo, ouvert=True)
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
        f([(.36, 0, -.02), (.40, 0, -.17), (.42, 0, -.25)], [.11, .085, .05], [.13, .10, .05], uni('piston', (.30, .06, .03), .4, brume=brume), n=14, cotes=20, parent=self.doigt, haut=(1, 0, 0))                    # le piston
        for o in P:
            o.parent = self.r
        g.parent = self.r

    def pose(self, p=(0, 0, 0), cap=0.0, ouvre=0.0, leve=0.0, tourne=0.0, tangage=0.0):
        self.r.location, self.r.rotation_euler = p, (0, tangage, cap)
        self.pince.rotation_euler = (0, -leve, tourne)
        self.doigt.rotation_euler = (0, -1.55 * ouvre, 0)
        bpy.context.view_layer.update()

    def doigt_pt(self):
        return list(self.doigt.matrix_world @ Vector((.42, 0, -.22)))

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
    c = k.melange(h[2], (0.20, 0.13, 0.075), (0.52, 0.37, 0.22))
    k.fin(k.principe(c, 0.9, emission=(0.65, 0.95, 1.0), force=reflet(k, p, 0.24), normale=k.n("Bump", Strength=0.7, Distance=0.10, Height=k.math("ADD", g[1], k.math("MULTIPLY", h[2], .3)), sortie=0)), BR)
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
        k.fin(k.principe(k.melange(b[2], tuple(.45 * v for v in q), q), .7, emission=q, force=k.math("ADD", .03, reflet(k, p, .14)), normale=k.n("Bump", Strength=.8, Distance=.08, Height=b[2], sortie=0)), BR)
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
    for i in range(34):
        a, R = 1.15 + 2.7 * (i * .618 % 1), 5.8 + 11 * (i / 34) ** 1.1     # jamais entre la caméra et le sujet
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
    pr = r.lognormal(-5.0, .45, n)

    def bouger(tps):
        for d in t:
            d.default_value = tps * .7
        pa.pose(pp + np.stack([.2 * np.sin(tps * .8 + pp[:, 1]), .2 * np.sin(tps * .6 + pp[:, 2]), .15 * np.sin(tps * .7 + pp[:, 0])], 1), pr)
    return bouger


def rayons(n=11, graine=5, force=.32):
    """Rayons de soleil qui descendent dans l'eau (voiles très légers)."""
    m = Mat("rayon")
    uv = m.n("SeparateXYZ", m.n("TexCoord", sortie=3), sortie=None).outputs
    x = m.plage(m.math("ABSOLUTE", uv[0]), 0.0, 1.0, 1.0, 0.0)
    a = m.math("MULTIPLY", m.math("POWER", x, 1.6), m.plage(uv[2], -1.0, 0.9))
    m.fin(m.n("AddShader", m.n("BsdfTransparent"), m.n("Emission", (.35, .85, 1.0), m.math("MULTIPLY", a, m.math("MULTIPLY", m.attr("op"), force)))))
    r, L = np.random.default_rng(graine), []
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-.2, .2)
        R = r.uniform(9, 17)
        o = maillage("rayon", [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)], m.m, attrs=("op",))
        o.location, o.scale = (R * math.cos(a), R * math.sin(a), 7), (r.uniform(.7, 1.9), 1, 9)
        o.rotation_euler = (0, .28, a + math.pi / 2)
        o.visible_shadow = False
        L.append((o, r.uniform(0, 6)))

    def image(t):
        for o, p in L:
            bouge(o, op=np.full(4, .55 + .45 * math.sin(t * .9 + p)))
    return image


def jour(k=1.0):
    soleil((-0.25, 0.45, -1), 2.1 * k, (0.70, 0.93, 1.0), 0.10)
    lampe((5, -5, 6), 1000 * k, (1.0, 0.80, 0.56), 2.0, "AREA", (1, 0, 1), 2.5)
    lampe((-5, 5, 4), 900 * k, (0.25, 0.70, 1.0), 2.0, "AREA", (0, 0, 1), 3.0)
    return rayons()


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


def monde(**k):
    eau_monde()
    ra, bg = jour(), recif(**k)
    return lambda t: (ra(t), bg(t))


def accroche(duree):
    """0 → 5,1 s : elle vise l'écran et tire tout de suite ; temps négatifs = la fin de la boucle (elle réarme)."""
    bg, C, c, B = monde(), Crevette(), Camera(50), Bulle(BR)
    on = onde_choc(3)
    co, cf = etincelle()
    L = lampe((0, 0, 0), 0, (1.0, .82, .55), .1)
    r = np.random.default_rng(2)
    n = 7000
    jet = Points("jet", n, uni("jet", (.85, .97, 1.0), .2, emission=1.6))
    jv, jk = r.normal(0, 1, (n, 3)), r.random(n)
    TIR = 0.42

    def image(t):
        bg(t)
        d = t - TIR
        arme = SS(t, -1.9, -0.5) if d < -.03 else 1 - LI(d, -.03, .03)
        re = math.exp(-max(0, d) * 6) * (d > 0)
        if t > 1.5:
            arme = SS(t, 2.0, 3.2)                                           # elle réarme pendant « presque aussi chaud que le Soleil »
        k = LI(t, 0, duree)
        C.pose((-.25 * re, 0, .02 * math.sin(t * 2.2)), .10 + .03 * math.sin(t * 1.3), arme, .10 + .10 * re + .03 * math.sin(t * 1.7), .40, .0)
        g = C.bout((2.62, 0, -.02))
        ax = C.bout((3.6, 0, 0.02)) - C.bout((2.6, 0, 0))
        a = max(0, d)
        s = (1 - np.exp(-a * (3.5 + 3 * jk))) * (.8 + 1.9 * jk)
        pj = g + ax * s[:, None] + jv * (.03 + .10 * s[:, None])
        dj = np.linalg.norm(pj - np.array(c.o.location), axis=1)                # taille constante à l'image, rien devant l'objectif
        jet.pose(pj, np.where((a > 0) & (a < 1.1), .00075 * dj * SS(dj, 1.5, 3) * (1 - a / 1.1) * (.3 + 1.2 * jk ** 3), 0))
        rb = .62 * math.sin(math.pi * LI(a, 0, .75)) ** .7 if 0 < a < .75 else 0
        pb = g + ax * (.35 + .75 * (1 - math.exp(-a * 5)))
        B.pose(pb, rb, t, .06, .3 * LI(a, .5, .75))
        e = float(math.exp(-((a - .77) / .06) ** 2) + math.exp(-(max(0, a - .77)) * 7) * (a > .77))
        lu = float(.5 * SS(t, 2.6, 3.6) * (.8 + .2 * math.sin(t * 23)) * (1 - SS(t, 4.9, 5.1)))      # lueur au creux de la pince
        if e > .02:
            co.location, co.scale = pb, (.05 + .16 * e,) * 3
        else:
            co.location, co.scale = C.bout((1.95, 0, .12)), (.035 + .07 * lu,) * 3
        cf.default_value = e + lu
        co.hide_render = bool(e + lu < .02)
        L.location, L.data.energy = co.location, 900 * e + 120 * lu
        on(pb, [6 * LI(a, .77 + .07 * i, 1.5 + .07 * i) for i in range(3)], [2.2 * (1 - LI(a, .77 + .07 * i, 1.4 + .07 * i)) * (a > .77) for i in range(3)])
        u = IOS(LI(t, 1.6, 4.8))
        oe = (MIX(7.3, 6.5, u) - .2 * k, MIX(3.4, 4.6, u), MIX(1.6, 2.2, u))
        c.pose(oe, (MIX(2.05, 1.95, u), MIX(-.35, -.42, u), MIX(1.05, .95, u)), MIX(46, 44, u), tremble=.12 + 2.0 * re, t=t,
               flou=float(np.linalg.norm(np.array(oe) - (2.2, -.4, .9))), ouv=5.6)
        return {"pince": C.bout((1.9, 0, .1)).tolist(), "oeil": (1.5, .2, .93), "bulle": pb.tolist()}
    return image


def regle():
    """Règle d'écolier de 10 cm en bois clair, chiffres en relief."""
    g = lier(bpy.data.objects.new("regle", None))
    m = Mat("bois")
    p = m.n("Mapping", m.n("TexCoord", sortie=3), Scale=(.35, 5, 5))
    b = m.bruit(p, 3, 5)
    c = m.melange(b, (.78, .50, .18), (.98, .76, .38))
    m.fin(m.principe(c, .35, Coat_Weight=.5, emission=c, force=.05), BR)
    noir = uni("encre", (.03, .02, .02), .5, brume=BR)
    L = [boite((5, 0, 0), (10.6, 1.7, .16), m.m, biseau=.05)]
    for i in range(101):
        h = .62 if i % 10 == 0 else .45 if i % 5 == 0 else .28
        L.append(boite((i / 10, .84 - h / 2, .085), (.035 if i % 10 == 0 else .018, h, .02), noir))
    for i in range(11):
        d = bpy.data.curves.new("n%d" % i, "FONT")
        d.body, d.size, d.align_x, d.align_y, d.extrude = str(i), .55, "CENTER", "CENTER", .012
        o = lier(bpy.data.objects.new("n%d" % i, d))
        o.location = (i, -.35, .09)
        d.materials.append(noir)
        L.append(o)
    for o in L:
        o.parent = g
    return g


def pouce(duree):
    """« plus petite que ton pouce » : posée sur une règle ; puis on fonce sur la pince."""
    bg, C, H, c = monde(), Crevette(), regle(), Camera(45)
    C.r.scale = (.62,) * 3

    def image(t):
        bg(t + 20)
        e = BACK(LI(t, .0, .45))
        H.location, H.rotation_euler = (-2.75, MIX(-7, -2.0, e) - 3.5 * SS(t, 1.5, 1.95), .30), (.30, 0, 0)
        u = IOS(LI(t, 1.60, 2.4))
        C.pose((-1.55, -.1, 0), -.10 * u + .02 * math.sin(t * 2), .30 + .30 * math.sin(t * 2.6) ** 2 * u, .05 + .27 * u, .10, 0)
        g = C.bout((1.3, 0, 0))
        oe = np.array([MIX(-.3, 3.6, u), MIX(-9.8, -6.0, u), MIX(5.4, 2.0, u)]) + (.15 * t, 0, 0)
        cb = (1 - u) * np.array([-.62, -.6, .65]) + u * (g + (.1, .1, .05))
        c.pose(oe, cb, MIX(41, 64, u), tremble=.12, t=t, flou=float(np.linalg.norm(oe - (g * u + (1 - u) * np.array([0, -.5, .8])))), ouv=8)
        return {"tete": (.95, -.5, .6), "queue": (-2.65, -.5, .6), "pince": g.tolist()}
    return image


def arme(duree):
    """Gros plan : la pince s'arme, tremble, claque à 1,05 s."""
    bg, C, c = monde(), Crevette(), Camera(60)
    lampe((3.2, 3.0, 2.6), 160, (.45, .85, 1.0), .5)
    lampe((4.8, -4.0, 2.2), 90, (1.0, .70, .40), .4)
    r = np.random.default_rng(4)
    n = 5000
    P = Points("eclab", n, uni("eclab", (.85, .97, 1.0), .2, emission=2.0))
    v, w = r.normal(0, 1, (n, 3)), r.random(n)

    def image(t):
        bg(t + 40)
        d = t - 1.05
        o = 1.0 * IOS(LI(t, .10, .72)) + .05 * math.sin(t * 70) * SS(t, .6, 1.0) if d < -.03 else 1 - LI(d, -.03, .025)
        re = math.exp(-max(0, d) * 7) * (d > 0)
        C.pose((-.3 * re, 0, 0), 0, o, .06 + .14 * re, .0, 0)
        g, ax = C.bout((2.45, 0, 0)), C.bout((3.45, 0, 0)) - C.bout((2.45, 0, 0))
        a = max(0, d)
        s = (1 - np.exp(-a * (5 + 5 * w))) * (.6 + 3.4 * w)
        P.pose(g + ax * s[:, None] + v * (.05 + .13 * s[:, None]), np.where(a > 0, .0055 * (.4 + w) * max(0, 1 - a / 1.2), 0))
        u = IOS(LI(t, 0, 1.0))
        cible = C.bout((1.62, 0, .16))
        oe = cible + (MIX(3.2, 2.2, u) + .5 * a, MIX(-4.6, -3.5, u) - 1.2 * a, MIX(1.6, .55, u))
        c.pose(oe, cible + (.15 + 1.1 * SS(a, 0, .3), 0, .12), 52, tremble=.15 + 3.0 * re, t=t, flou=float(np.linalg.norm(oe - cible)) - .3, ouv=8, roulis=-.05)
        return {"piston": C.doigt_pt(), "pince": cible.tolist()}
    return image


def jet(duree):
    """Ralenti extrême de profil : le jet part, se déchire (≈ 3,0 s), la bulle grandit."""
    eau_monde((.006, .10, .19), (.0006, .006, .02))
    bg, C, c, B = recif(), Crevette(), Camera(50), Bulle(None)
    lampe((3, 6, 5), 900, (.35, .80, 1.0), 1.0, "AREA", (4, 0, 1), 3)
    lampe((6, -6, 4), 420, (1.0, .78, .50), 1.0, "AREA", (4, 0, 1), 2)
    lampe((-2, -4, 4), 300, (1.0, .80, .60), 1.0, "AREA", (0, 0, 1), 2)
    r = np.random.default_rng(6)
    n = 26000
    m = Mat("gouttes")
    q = m.attr("op")
    m.fin(m.n("Emission", m.melange(q, (.05, .35, .8), (.8, .97, 1.0)), m.math("MULTIPLY", q, 2.4)))
    P = Points("jet", n, m.m)
    k, an, ry, w = r.random(n), r.uniform(0, 2 * np.pi, n), np.sqrt(r.random(n)), r.random(n)
    tete = r.random(n) < .40                                                 # l'anneau tourbillon qui ouvre la route
    a2 = r.uniform(0, 2 * np.pi, n)
    n2, tb = 900, r.normal(0, 1, (n, 3))
    petites = Points("petites", n2, B.o.data.materials[0])
    pv, pw = r.normal(0, 1, (n2, 3)), r.random(n2)

    def image(t):
        bg(60 + t * .15)
        C.pose((0, .75, 0), 0, 0, .0, .0, 0)
        g = C.bout((2.5, 0, -.02))
        x1 = .4 + 5.4 * (1 - math.exp(-t * .62)) + .25 * t                   # tête du jet
        x = np.where(tete, x1, k ** .8 * x1)
        R = .09 + .20 * k ** 1.6 * x1 / 3
        nd = .10 * np.sin(x * 9 - t * 14) * k
        y = np.where(tete, (.42 + .20 * w * np.cos(a2)) * np.cos(an), R * ry * np.cos(an) + nd)
        z = np.where(tete, (.42 + .20 * w * np.cos(a2)) * np.sin(an), R * ry * np.sin(an) + .10 * np.cos(x * 8 - t * 13) * k)
        x = x + np.where(tete, .26 * w * np.sin(a2 + t * 5), 0)
        dech = SS(t, 2.75, 3.25)                                             # l'eau se déchire
        cen = g + (x1 * .62, 0, .02)
        rb = 1.02 * OUT(LI(t, 2.95, 4.7)) if t > 2.95 else 0
        pp = g + np.stack([x, y, z], 1)
        v = pp - cen
        L = np.linalg.norm(v, axis=1)[:, None] + 1e-6
        pp = np.where(L < rb * 1.05, cen + v / L * rb * (1.05 + .10 * w[:, None]), pp)
        op = np.clip((.35 + .65 * w) * np.where(tete, .9, .35 + .65 * k) * (1 - .55 * dech), 0, 1) * SS(t, 0, .12)
        pp = pp + tb * (.02 + .10 * k * SS(t, .2, 2.5))[:, None] * (1 - .5 * tete)[:, None]
        P.pose(pp, .0034 + .0062 * w ** 3, op=op)
        B.pose(cen, rb, t, .05)
        ph = SS(t, 2.8, 3.2)
        petites.pose(cen + pv * (.45 + .5 * rb) * (1.6, .7, .7), np.where(rb > 0, .07 * pw ** 3 * ph + .006, 0) if ph > 0 else 0)
        u, z2 = IOS(LI(t, .15, 1.9)), IOS(LI(t, 2.5, 3.6))
        cb = np.array([MIX(g[0] - .7, cen[0], u), g[1], g[2] + .06])
        d = MIX(MIX(5.0, 8.4, u), 5.6, z2)
        oe = cb + (MIX(2.4, .5, u) - 1.0 * z2, -d, MIX(1.4, .7, u))
        c.pose(oe, cb, 44, tremble=.10, t=t, flou=d, ouv=8, roulis=MIX(-.10, .03, u))
        return {"tete": (g + (x1, 0, .02)).tolist(), "bulle": cen.tolist(), "bord": (cen + (0, 0, rb)).tolist(), "pince": g.tolist()}
    return image


def ecrase(duree):
    """Très gros plan : la bulle se froisse, s'écrase (fin à 1,85 s), une seconde de vide avant l'éclair."""
    eau_monde((.003, .045, .095), (.0004, .003, .012))
    c, B = Camera(50), Bulle(None)
    lampe((-3, 4, 4), 700, (.30, .75, 1.0), 1.0, "AREA", (0, 0, 0), 1.6)
    lampe((4, -3, 3), 500, (1.0, .60, .85), 1.0, "AREA", (0, 0, 0), 1.0)
    lampe((0, -2, -4), 260, (.20, 1.0, .85), 1.0, "AREA", (0, 0, 0), 1.0)
    r = np.random.default_rng(8)
    n = 9000
    m = Mat("aspire")
    m.fin(m.n("Emission", (.55, .88, 1.0), m.math("MULTIPLY", m.attr("op"), 2.0)))
    P = Points("aspire", n, m.m)
    d0 = r.normal(0, 1, (n, 3))
    d0 /= np.linalg.norm(d0, axis=1)[:, None]
    R0, w = 1.6 + 5.0 * r.random(n) ** .7, r.random(n)
    co, cf = etincelle("coeur", (.65, .85, 1.0), 30)

    def image(t):
        u = LI(t, .25, 1.85)
        rb = 1.42 * max(0.0, 1 - u ** 2.6) ** .62 + .012
        B.pose((0, 0, 0), rb, t * (1 + 1.4 * u), .035 + .05 * u, .55 * SS(t, .5, 1.5))
        f = (R0 ** 3 - (1.42 ** 3 - rb ** 3) * .92).clip(1e-4) ** (1 / 3)   # l'eau suit le vide qui se referme
        tw = 1.6 * SS(t, .3, 1.9) / (f + .35)
        x, y = d0[:, 0] * np.cos(tw) - d0[:, 1] * np.sin(tw), d0[:, 0] * np.sin(tw) + d0[:, 1] * np.cos(tw)
        d = MIX(6.2, 3.3, IOS(LI(t, .2, 2.1)))
        a = -1.2 + .35 * t
        oe = np.array([d * math.cos(a), d * math.sin(a), .9])
        pp = np.stack([x, y, d0[:, 2]], 1) * np.maximum(f, rb * 1.04)[:, None]
        P.pose(pp, .008 * (.4 + w) * SS(np.linalg.norm(pp - oe, axis=1), 1.2, 2.2), op=(.25 + .75 * w) * (1.3 / (f + .6)).clip(0, 1))
        e = float(SS(t, 1.70, 1.9))
        co.scale, cf.default_value = (.02 + .025 * e,) * 3, e
        co.hide_render = bool(e < .02)
        c.pose(oe, (0, 0, 0), 45, tremble=.15 + 1.2 * SS(t, 1.2, 1.85) * (1 - SS(t, 1.86, 1.95)), t=t, flou=d - rb, ouv=11, roulis=.12 - .1 * t)
        return {"bord": (0, 0, rb)}
    return image


def eclair(duree):
    """Le mini-soleil (0 s), puis l'onde de choc à 2,46 s."""
    eau_monde((.002, .020, .055), (.0003, .002, .010))
    c = Camera(45)
    m = Mat("plasma")
    p = m.n("TexCoord", sortie=3)
    dp = m.n("Value", sortie=None)
    q = m.n("VectorMath", p, m.n("CombineXYZ", 0.0, 0.0, dp.outputs[0]), props={"operation": "ADD"})
    b = m.bruit(q, 2.6, 6, .62, 1.6)
    b2 = m.bruit(q, 7.0, 4, .6, .8)
    h = m.math("ADD", m.math("MULTIPLY", b, .7), m.math("MULTIPLY", b2, .3))
    fr = m.n("LayerWeight", .4, sortie=1)
    m.fin(m.n("Emission", m.rampe(h, (.36, (.60, .03, .002)), (.48, (1.0, .16, .01)), (.58, (1.0, .45, .06)), (.70, (1.0, .90, .55))), m.math("MULTIPLY", m.plage(h, .3, .75, .55, 3.0), m.math("SUBTRACT", 1.15, m.math("MULTIPLY", fr, .6)))))
    S = sphere((0, 0, 0), 1.0, m.m, s=96)
    r = np.random.default_rng(9)
    n = 420
    hal = Points("couronne", n, bouffee("couronne", (1.0, .30, .05), .06, 2.0, 1.2))
    d0 = r.normal(0, 1, (n, 3))
    d0 /= np.linalg.norm(d0, axis=1)[:, None]
    w = r.random(n)
    N = 12000
    mp = Mat("eau_chaude")
    mp.fin(mp.n("Emission", mp.melange(mp.attr("ch"), (.12, .55, 1.0), (1.0, .72, .35)), mp.math("MULTIPLY", mp.attr("op"), 2.2)))
    P = Points("eau", N, mp.m)
    P.pc.attributes.new("ch", "FLOAT", "POINT") if "ch" not in P.pc.attributes else None
    e0 = r.normal(0, 1, (N, 3))
    e0 /= np.linalg.norm(e0, axis=1)[:, None]
    R0, z0 = 1.2 + 8 * r.random(N) ** .7, r.random(N)
    on = onde_choc(4)
    L = lampe((0, 0, 0), 600, (1.0, .6, .3), 1.0)

    def image(t):
        d = t - 2.46
        a = max(0.0, d)
        R = 1.28 * BACK(LI(t, 0, .35)) * (1 + .03 * math.sin(t * 9)) * (1 - .92 * SS(d, -.12, .10)) + .5 * math.exp(-((d - .05) / .05) ** 2)
        R = max(R, .02) * (1 - .5 * SS(d, .5, 1.2))
        S.scale, S.rotation_euler = (R,) * 3, (.3, 0, t * .5)
        dp.outputs[0].default_value = t * .55
        hal.pose(d0 * R * (1.0 + .28 * w[:, None] + .10 * np.sin(t * 5 + w * 40)[:, None]), R * (.26 + .30 * w), op=np.full(n, .9))
        f = R0 * (1 + .55 * np.exp(-t * 3) * 0)
        v = sum(1.1 * np.exp(-((f - 11 * max(0, a - .10 * i)) / .55) ** 2) * (a > .1 * i) for i in range(3))
        f2 = f + (1.7 * OUT(LI(a, 0, 1.2)) * 3 / (f + 1)) * (a > 0) + .35 * v
        D = MIX(5.2, 7.2, OUT(LI(t, 0, 2.4))) + 1.6 * OUT(LI(a, 0, .8))
        g = -.9 + .16 * t
        oe = np.array([D * math.cos(g), D * math.sin(g), .7])
        pp = e0 * np.maximum(f2, R * 1.1)[:, None]
        P.pose(pp, .008 * (.4 + z0) * (1 + .9 * v) * SS(np.linalg.norm(pp - oe, axis=1), 1.5, 3), op=((.2 + .6 * z0) * (.6 + .5 * v)).clip(0, 1), ch=np.exp(-(f2 - R) * .8).clip(0, 1))
        on((0, 0, 0), [11 * max(0, a - .10 * i) for i in range(4)], [1.7 * (1 - LI(a, .1 * i, 1.1 + .1 * i)) * (a > .1 * i) for i in range(4)])
        L.data.energy = 900 * R
        c.pose(oe, (0, 0, -.12), 45, tremble=.25 + 4.0 * math.exp(-a * 3.2) * (d > 0) + 1.5 * math.exp(-t * 5), t=t, roulis=.05 * math.sin(t))
        return {"haut": (0, 0, R), "centre": (0, 0, 0)}
    return image


def poisson():
    """Petit gobie rayé, tête vers +x."""
    k = Mat("poisson")
    u, v = k.attr("u"), k.attr("v")
    n = k.bruit(k.n("TexCoord", sortie=3), 3, 3)
    b = k.plage(k.math("SINE", k.math("ADD", k.math("MULTIPLY", u, 34), k.math("MULTIPLY", n, 3))), .1, .5)
    c = k.melange(b, (1.0, .74, .12), (.10, .30, .85))
    c = k.melange(k.plage(k.math("SINE", k.math("MULTIPLY", v, 6.283)), -.95, -.35), (.98, .92, .80), c)
    k.fin(k.principe(c, .3, Coat_Weight=.6, emission=c, force=.06), BR)
    na = Mat("nageoire")
    r = na.plage(na.math("SINE", na.math("MULTIPLY", na.attr("v"), 90)), -.4, .6, .5, 1.0)
    nc = na.melange(na.attr("u"), (1.0, .62, .10), (.25, .65, 1.0))
    na.fin(na.principe(nc, .4, emission=nc, force=.12, Alpha=na.math("MULTIPLY", r, .9)), BR)
    noir, blanc = uni("pupille", (.004, .004, .006), .05, brume=BR, Coat_Weight=1.0), uni("blanc", (.95, .93, .85), .25, brume=BR)
    o = lier(bpy.data.objects.new("poisson", None))
    L = [fuseau([(-1.7, 0, .02), (-.7, 0, .02), (.4, 0, 0), (1.35, 0, -.03)], [.07, .20, .36, .40, .34, .10], [.13, .36, .52, .56, .42, .12], k.m, n=60, cotes=40)]
    for (a, b_, h, e) in (((-1.62, 0, 0), (-2.65, 0, .05), .75, .02), ((.2, 0, .50), (-.75, 0, .95), .32, .02), ((-.4, 0, -.38), (-1.1, 0, -.75), .22, .02)):
        L.append(fuseau([a, tuple((np.array(a) + b_) / 2), b_], [e, e, .006], [.10, h * .8, h], na.m, n=20, cotes=24))
    for s in (-1, 1):
        L.append(fuseau([(.55, s * .34, -.12), (.10, s * .75, -.25), (-.30, s * 1.0, -.30)], [.05, .20, .32], [.015, .015, .006], na.m, n=16, cotes=20))
        L.append(sphere((1.00, s * .27, .20), .17, blanc, s=24))
        L.append(sphere((1.05, s * .345, .225), .115, noir, s=24))
    for x in L:
        x.parent = o
    return o


def proie(duree):
    """L'onde passe (0,12 s), le poisson bascule ; la crevette s'approche."""
    bg, C, F, c = monde(), Crevette(), poisson(), Camera(42)
    on = onde_choc(3)
    r = np.random.default_rng(12)
    n = 700
    P = Points("bulles", n, uni("bulles", (.8, .95, 1), .05, emission=.5))
    v, w = r.normal(0, 1, (n, 3)), r.random(n)
    F.rotation_mode, F.scale = "YXZ", (.85,) * 3

    def image(t):
        bg(t + 80)
        a = max(0.0, t - .14)
        ch = OUT(LI(a, 0, .5))
        roule = math.pi * .94 * IOS(LI(a, .10, .95))
        p = np.array([1.9 + .35 * ch, -.15 * ch, 2.25 + .35 * ch - 1.25 * IOS(LI(a, .55, 2.6)) + .05 * math.sin(t * 5)])
        F.location, F.rotation_euler = p, (roule, .30 * math.sin(a * 6) * math.exp(-a * 1.2) - .12, math.pi - .55 + .5 * ch)
        on((-.8, -.6, 1.1), [9 * max(0, t - .07 * i) for i in range(3)], [2.4 * (1 - LI(t, .1 * i, .75 + .1 * i)) for i in range(3)])
        P.pose(p + v * (.4 + 1.3 * ch) * (1, .7, .7) + np.stack([0 * w, 0 * w, 1.6 * a * (.3 + w)], 1), np.where(a > 0, .05 * w ** 3 * max(0, 1 - a / 2.4), 0))
        x = MIX(-3.2, -2.35, IOS(LI(t, 1.1, 2.8)))
        C.pose((x, -.2 + .03 * math.sin(t * 11) * SS(t, 1.1, 1.4), .03 * abs(math.sin(t * 9)) * SS(t, 1.1, 1.4)), .05, .55 * SS(t, 1.2, 2.2), .10, .1, 0)
        u = IOS(LI(t, 0, 2.7))
        oe = (MIX(3.2, 2.2, u), MIX(-9.8, -11.2, u), MIX(2.4, 3.0, u))
        c.pose(oe, (MIX(1.9, .55, u), 0, MIX(1.95, 1.30, u)), 41, tremble=.15 + 2.6 * math.exp(-a * 4) * (t > .14), t=t, flou=float(np.linalg.norm(np.array(oe) - p)), ouv=5.6)
        return {"poisson": p.tolist(), "oeil": C.r.location[:]}
    return image


def sonar(duree):
    """Un sous-marin passe au-dessus d'un fond qui crépite (unités : mètres) ; reste en décor derrière l'appli."""
    eau_monde((.006, .075, .135), (.0005, .004, .013))
    B = ((.002, .024, .055), 85.0, 1.0)
    X, Y = np.meshgrid(np.linspace(-150, 150, 520), np.linspace(-60, 260, 520))
    Z = -24 + 13 * fbm(X / 34, Y / 34, 6, 3, crete=True) + 3 * fbm(X / 7, Y / 7, 4, 9)
    k = Mat("fond")
    A = texture("fond", tuile_bruit(1024, 1.6, 3, 4), tuile_bruit(1024, 1.0, 12, 5))
    g = k.tex(A, k.n("NewGeometry", sortie=0), 1 / 28.0)
    k.fin(k.principe(k.melange(g[0], (.010, .030, .045), (.055, .11, .12)), .9, normale=k.n("Bump", Strength=.9, Distance=1.2, Height=g[1], sortie=0)), B)
    maillage("fond", np.stack([X, Y, Z], -1).reshape(-1, 3), grille(520, 520), k.m)
    # le sous-marin
    t0 = Mat("coque")
    pz = t0.n("SeparateXYZ", t0.n("TexCoord", sortie=3), sortie=None).outputs
    ta = t0.bruit(t0.n("TexCoord", sortie=3), .35, 5)
    joints = t0.plage(t0.math("FRACT", t0.math("MULTIPLY", pz[0], .33)), .0, .03)
    cl = t0.melange(ta, (.045, .060, .070), (.13, .16, .17))
    cl = t0.melange(t0.plage(pz[2], -1.2, -1.0), (.20, .035, .025), cl)
    t0.fin(t0.principe(cl, .42, .5, normale=t0.n("Bump", Strength=.4, Distance=.06, Height=joints, sortie=0)), B)
    s = lier(bpy.data.objects.new("sousmarin", None))
    gris = uni("gris", (.10, .12, .13), .4, .6, brume=B)
    O = [fuseau([(-33, 0, .5), (-18, 0, .1), (0, 0, 0), (20, 0, 0), (33, 0, .3)], [.25, 1.9, 3.0, 3.1, 3.0, 1.9, .25], [.35, 2.0, 3.1, 3.2, 3.1, 2.3, .4], t0.m, n=120, cotes=48),
         fuseau([(2.5, 0, 2.3), (3.0, 0, 5.2), (3.2, 0, 6.6)], [1.0, .95, .85], [3.4, 2.9, 2.6], t0.m, n=20, cotes=36, haut=(1, 0, 0)),
         boite((1, 0, 3.12), (46, 2.4, .35), gris, biseau=.1), boite((12, 0, 4.3), (.5, .5, 1.9), gris), tube([(12, 0, 4.9), (16.5, 0, 5.2)], .16, gris),
         tube([(3.4, .1, 6.4), (3.4, .1, 11)], .13, gris), tube([(2.3, -.2, 6.4), (2.3, -.2, 9.3)], .10, gris),
         tube([(4, 0, 7), (18, 0, 5), (31, 0, 3.0)], .035, gris), tube([(1, 0, 7), (-14, 0, 5), (-30, 0, 2.2)], .035, gris),
         boite((-30, 0, .5), (3.2, 8.5, .22), gris), boite((-31.5, 0, .5), (2.4, .22, 6.6), gris), boite((25, 0, .3), (2.4, 9.6, .20), gris)]
    for i in range(9):
        for e in (-1, 1):
            O.append(sphere((-14 + 4.2 * i, e * 2.75, 1.35), .20, uni("hublot%d%d" % (i, e), (1.0, .80, .42), .3, emission=7.0), s=12))
    he = lier(bpy.data.objects.new("helice", None))
    he.location = (-33.6, 0, .5)
    for i in range(4):
        h = boite((0, 0, 0), (.12, .7, 3.0), uni("bronze", (.75, .45, .15), .3, .9, brume=B))
        a = i * math.pi / 2
        h.location, h.rotation_euler, h.parent = (0, -1.4 * math.sin(a), 1.4 * math.cos(a)), (a, .5, 0), he
    for o in O + [he]:
        o.parent = s
    soleil((-.2, .5, -1), 1.3, (.45, .82, 1.0), .2)
    lampe((-20, -35, 22), 60000, (.35, .75, 1.0), 8, "AREA", (0, 0, 0), 18)
    lampe((60, -20, 6), 42000, (1.0, .62, .32), 6, "AREA", (10, 0, 0), 10)
    r = np.random.default_rng(14)
    N = 3600
    ix, iy = r.integers(90, 430, N), r.integers(20, 330, N)
    base = np.stack([X[iy, ix], Y[iy, ix], Z[iy, ix] + .5], 1)
    m = Mat("crepite")
    m.fin(m.n("Emission", m.melange(m.attr("op"), (1.0, .35, .06), (1.0, .85, .5)), m.math("MULTIPLY", m.attr("op"), 42.0)))
    P = Points("crepite", N, m.m)
    hl = Points("lueurs", N, bouffee("lueurs", (1.0, .55, .18), .22, 3.0, .15))
    per, ph = r.uniform(.5, 1.7, N), r.random(N)
    n3 = 1600
    ne = Points("neige", n3, uni("neige", (.6, .9, 1.0), .5, emission=.9))
    np0, nr = np.stack([r.uniform(-70, 70, n3), r.uniform(-45, 60, n3), r.uniform(-14, 26, n3)], 1), r.lognormal(-3.2, .5, n3)
    on = onde_choc(3)

    def image(t):
        s.location, s.rotation_euler = (-10 + 3.6 * t, 0, 6 + .25 * math.sin(t * .8)), (.02 * math.sin(t * .7), -.02, 0)
        he.rotation_euler = (t * 7, 0, 0)
        q = np.exp(-((t / per + ph) % 1) * per * 9) * (.35 + .65 * r_v)
        P.pose(base, .16 + .16 * q, op=q)
        hl.pose(base, 1.0 + 1.1 * q, op=q * .9)
        ne.pose(np0 + (0, 0, 0), nr)
        on((22 + 3.6 * t, 0, 4), [34 * ((t / 1.5 + i / 3) % 1) for i in range(3)], [.55 * (1 - (t / 1.5 + i / 3) % 1) ** 1.5 for i in range(3)])
        u = IOS(LI(t, 0, duree))
        a = MIX(-.34, -.72, u)
        D = MIX(50, 62, u)
        ci = np.array([4 + 3.0 * t, 0, 1.5])
        c.pose(ci + (D * math.cos(a), D * math.sin(a), MIX(9, 17, u)), ci + (0, 0, MIX(9.0, 6.0, u)), 34, tremble=.08, t=t)
        return {"nez": (s.location.x + 31, 0, 6.3), "tour": (s.location.x + 3, 0, 14)}
    r_v = r.random(N)
    c = Camera(33, loin=2000)
    return image


def boucle(duree):
    f = accroche(5.1)
    return lambda t: f(t - duree)


SCENES = {f.__name__: f for f in (accroche, pouce, arme, jet, ecrase, eclair, proie, sonar, boucle)}
