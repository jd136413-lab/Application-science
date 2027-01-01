"""Lituya, côté mer : la vague géante et le petit bateau (unités : mètres)."""
from base import *

BRUME = (0.10, 0.155, 0.20)


def ciel():
    m = Mat("ciel", monde=True)
    v = m.n("TexCoord", sortie=0)
    z = m.n("SeparateXYZ", v, sortie=2)
    nu = m.bruit(m.n("Mapping", v, Scale=(1.6, 1.6, 6.0)), 1.7, 7, 0.6, 0.6)
    fond = m.rampe(m.plage(z, -0.05, 0.75, lisse=False), (0.0, (1.25, 0.52, 0.20)), (0.14, (0.80, 0.42, 0.30)),
                   (0.34, (0.20, 0.22, 0.32)), (0.62, (0.05, 0.085, 0.16)), (1.0, (0.015, 0.032, 0.075)))
    nuages = m.melange(m.plage(nu, 0.46, 0.72), fond, m.melange(m.plage(z, 0.0, 0.5), (1.30, 0.50, 0.22), (0.05, 0.06, 0.10)))
    m.t.links.new(m.n("Background", nuages, 1.0), m.sortie.inputs[0])


def mat_eau():
    m = Mat("eau")
    A = image("ecume", tuile_bruit(1024, 1.35, 5, 1), tuile_dentelle(1024, 22, 0.035, 2), tuile_dentelle(1024, 60, 0.02, 3))
    B = image("rides", tuile_bruit(1024, 1.75, 6, 4), tuile_bruit(1024, 1.1, 10, 5), tuile_bruit(1024, 2.0, 2, 6))
    uv = m.attr("prof", True)                        # x, distance le long de la pente : l'écume suit l'eau
    p = m.n("NewGeometry", sortie=0)
    ecu = m.attr("ecume")
    tra = m.math("ADD", m.math("MULTIPLY", m.tex(A, uv, 1 / 26, 1 / 95)[0], 0.65), m.math("MULTIPLY", m.tex(A, uv, 1 / 7.3, 1 / 21, .3, .6)[0], 0.35))
    nap = m.tex(B, uv, 1 / 61, 1 / 80)[2]
    seuil = m.math("SUBTRACT", 1.0, m.math("MULTIPLY", ecu, 0.98))
    f1 = m.plage(tra, seuil, m.math("ADD", seuil, 0.22))
    gr = m.math("SUBTRACT", 1.0, m.plage(m.tex(A, uv, 1 / 44, 1 / 90, .1)[1], 0.0, 0.20))
    pe = m.math("SUBTRACT", 1.0, m.plage(m.tex(A, uv, 1 / 38, 1 / 71, .5, .2)[2], 0.0, 0.34))
    f2 = m.math("MULTIPLY", m.math("MAXIMUM", gr, m.math("MULTIPLY", pe, 0.75)), m.math("MULTIPLY", m.plage(ecu, 0.03, 0.6), m.plage(nap, 0.30, 0.75)))
    f = m.math("MAXIMUM", f1, f2, borne=True)
    h = m.math("ADD", m.tex(B, p, 1 / 11.0)[0], m.math("MULTIPLY", m.tex(B, p, 1 / 2.7, None, .4, .1)[0], 0.22))
    rid = m.n("Bump", Strength=0.6, Distance=0.30, Height=m.math("ADD", h, m.math("MULTIPLY", f, 0.35)), sortie=0)
    lum = m.attr("lueur")
    fonce = m.melange(m.plage(lum, 0.0, 1.0), (0.003, 0.020, 0.030), (0.012, 0.17, 0.17))
    eau = m.principe(fonce, 0.09, 0.0, (0.02, 0.34, 0.33), m.math("MULTIPLY", lum, 0.75), rid, IOR=1.333)
    ru = m.tex(B, uv, 1 / 9.0, None, .2, .3)[1]
    blanc = m.principe(m.melange(ru, (0.62, 0.72, 0.75), (0.97, 0.98, 0.98)), 0.75,
                       normale=m.n("Bump", Strength=1.0, Distance=0.30, Height=ru, sortie=0), emission=m.melange(ru, (0.20, 0.42, 0.50), (0.62, 0.74, 0.80)), force=0.30)
    return m.fin(m.n("MixShader", f, eau, blanc), (BRUME, 420.0, 0.95))


class Bateau:
    """Chalutier de 12 m (celui de l'histoire faisait à peu près cette taille). Avant vers +y."""

    def __init__(self):
        self.r = lier(bpy.data.objects.new("bateau", None))
        self.r.rotation_mode = "XYZ"
        blanc = uni("coque", (0.80, 0.80, 0.76), 0.35, coat_weight=0.0) if False else uni("coque", (0.80, 0.80, 0.76), 0.35)
        rouge, bois = uni("carene", (0.42, 0.035, 0.02), 0.45), uni("pont", (0.30, 0.15, 0.06), 0.5)
        vert, noir = uni("liseré", (0.02, 0.16, 0.13), 0.35), uni("noir", (0.03, 0.03, 0.035), 0.4)
        verre = uni("vitre", (1.0, 0.50, 0.16), 0.3, emission=5.0)
        metal = uni("mat", (0.55, 0.50, 0.42), 0.4, 0.3)
        o = []
        # coque : sections de l'arrière à la proue
        s = np.linspace(0, 1, 30)
        w = np.linspace(0, 1, 13)
        larg = 1.95 * np.minimum(1, 0.80 + 0.9 * s) * (1 - np.clip((s - 0.45) / 0.55, 0, 1) ** 2.1)
        haut = 1.15 + 0.35 * (1 - s) ** 2 + 1.35 * s ** 2.6
        quille = -0.95 + 0.9 * np.clip((s - 0.72) / 0.28, 0, 1) ** 2
        y = -5.6 + 11.2 * s
        co = []
        for c in (-1, 1):
            for i in range(30):
                pr = w ** 0.42 if s[i] < 0.6 else w ** (0.42 + 1.1 * (s[i] - 0.6))
                co.append(np.stack([c * larg[i] * pr, y[i] + 0.55 * w * s[i] ** 3, quille[i] + (haut[i] - quille[i]) * w], 1))
        co = np.array(co).reshape(2, 30, 13, 3)
        g = grille(13, 30)
        for c in (0, 1):
            k = maillage("coque", co[c].reshape(-1, 3), g, blanc)
            k.data.materials.append(rouge)
            k.data.materials.append(vert)
            z = co[c].reshape(-1, 3)[g].mean(1)
            ro = np.where(z[:, 2] < 0.18, 1, 0)
            ro = np.where((np.tile(np.arange(12), 29) == 11), 2, ro)
            k.data.polygons.foreach_set("material_index", ro.astype(np.int32))
            e = k.modifiers.new("e", "SOLIDIFY")
            e.thickness = 0.07
            o.append(k)
        pont = np.concatenate([np.stack([-larg * 0.97, y, haut - 0.42], 1), np.stack([larg * 0.97, y, haut - 0.42], 1)])
        o.append(maillage("pont", pont, [(i, i + 1, i + 31, i + 30) for i in range(29)], bois))
        o.append(maillage("tableau", np.concatenate([co[0][0], co[1][0]]), [(i, i + 1, i + 14, i + 13) for i in range(12)], blanc))
        bpy.ops.object.text_add(location=(0, y[0] - 0.05, 0.62), rotation=(math.pi / 2, 0, 0))
        k = bpy.context.object                                           # le vrai nom du bateau, sur l'arrière
        k.data.body, k.data.size, k.data.align_x, k.data.extrude, k.data.space_character = "EDRIE", 0.52, "CENTER", 0.01, 1.15
        k.data.materials.append(vert)
        o.append(k)
        # cabine
        o.append(boite((0, 0.7, 1.95), (2.35, 2.9, 2.1), blanc, biseau=0.10))
        o.append(boite((0, 0.75, 3.08), (2.75, 3.4, 0.16), vert, biseau=0.06))
        for x in (-0.72, 0.0, 0.72):
            o.append(boite((x, 2.16, 2.36), (0.56, 0.05, 0.62), verre, biseau=0.02))
        for c in (-1, 1):
            for yy in (-0.15, 0.75, 1.6):
                o.append(boite((c * 1.185, yy, 2.36), (0.05, 0.62, 0.62), verre, biseau=0.02))
        o.append(boite((0, -0.77, 2.0), (0.7, 0.05, 1.5), bois, biseau=0.02))
        for x in (-0.85, 0.85):
            o.append(boite((x, -0.77, 2.4), (0.42, 0.05, 0.5), verre, biseau=0.02))
        o.append(boite((0, -4.0, 1.0), (1.5, 1.2, 0.35), bois, biseau=0.05))
        # mât, tangons de pêche, haubans
        T = lambda a, b, r, m=metal: o.append(tube([a, np.add(a, b) / 2, b], r, m))
        T((0, -1.1, 1), (0, -1.25, 8.6), 0.085)
        T((0, -1.2, 5.2), (0, -5.2, 4.2), 0.06)
        for c in (-1, 1):
            T((c * 1.5, -0.9, 1.4), (c * 4.3, -1.6, 9.2), 0.05)
            T((0, -1.25, 8.3), (c * 4.0, -1.5, 8.4), 0.014, noir)
            T((0, -1.25, 8.3), (c * 1.8, -4.6, 1.3), 0.014, noir)
        T((0, -1.25, 8.4), (0, 5.6, 2.7), 0.014, noir)
        T((0, 5.2, 2.3), (0, 5.2, 3.1), 0.05)
        # père et fils, à l'arrière de la cabine : de simples silhouettes en ciré
        jaune, rouge2, botte = uni("cire", (0.95, 0.48, 0.02), 0.35), uni("gilet", (0.95, 0.07, 0.02), 0.4), uni("botte", (0.03, 0.04, 0.05), 0.35)
        for x, yy, h, mm in ((-0.36, -1.75, 1.78, jaune), (0.30, -1.80, 1.20, rouge2)):
            z0, e = 0.92, h / 1.75
            for c in (-1, 1):
                o.append(tube([(x + c * .10 * e, yy, z0), (x + c * .10 * e, yy, z0 + .42 * e), (x + c * .09 * e, yy, z0 + .80 * e)], np.array([.085, .075, .09]) * e, botte, cotes=12))
            o.append(tube([(x, yy, z0 + v * e) for v in (.50, .52, .80, 1.08, 1.32, 1.44, 1.50)], np.array([.20, .265, .235, .215, .225, .15, .07]) * e, mm, cotes=20))
            o.append(sphere((x, yy - .02 * e, z0 + 1.62 * e), .165 * e, mm, s=24))          # capuche, vue de dos
            o.append(tube([(x, yy, z0 + 1.43 * e), (x, yy, z0 + 1.52 * e)], .15 * e, mm, cotes=16))
            ep = z0 + 1.36 * e
            main = ((x + .24 * e, yy, ep), (x + .40 * e, yy - .06, ep - .22), (.34, yy - .17, z0 + 1.02)) if h > 1.5 else ((x + .22 * e, yy, ep), (x + .30 * e, yy + .05, ep - .3 * e), (x + .24 * e, yy + .22, ep - .5 * e))
            o.append(tube(main, np.array([.085, .078, .07]) * e, mm, cotes=12))
            o.append(tube([(x - .22 * e, yy, ep), (x - .30 * e, yy + .02, ep - .30 * e), (x - .27 * e, yy + .10, ep - .56 * e)], np.array([.085, .078, .065]) * e, mm, cotes=12))
        # feux
        self.feu = sphere((0, -1.25, 8.75), 0.12, uni("feu", (1.0, 0.86, 0.6), emission=60.0), s=12)
        o.append(self.feu)
        o.append(lampe((0, -1.25, 8.95), 900, (1.0, 0.80, 0.52), 0.2))
        o.append(lampe((0, 3.4, 2.6), 260, (1.0, 0.62, 0.28), 0.3))
        o.append(lampe((0, -2.0, 3.1), 200, (1.0, 0.66, 0.34), 0.2))
        for k in o:
            k.parent = self.r

    def pose(self, p, cap=0.0, tangage=0.0, roulis=0.0):
        self.r.location = p
        self.r.rotation_euler = (tangage, roulis, cap)


class Vague:
    """Un mur d'eau qui avance vers -y. H : hauteur ; K : à quel point la crête se penche en avant."""

    def __init__(self, nx=620, ny=900, embruns=260000, large=1.0):
        self.nx, self.ny = nx, ny
        u = np.linspace(-1, 1, nx)
        self.x = 26 * np.sinh(u * 3.6) / np.sinh(3.6) * 14 * large       # serré au milieu, large sur les bords
        self.houle = Houle(48, 1.0, 46, 0.050)
        self.clap = Houle(30, 0.8, 9, 0.075, (0.1, -1), 1.4, 5)
        self.o = maillage("mer", np.zeros((nx * ny, 3)), grille(nx, ny), mat_eau(), attrs=("ecume", "lueur"), vects=("prof",))
        r = np.random.default_rng(3)
        self.n = embruns
        gou = Mat("gouttes")
        self.gm = gou.fin(gou.principe((0.86, 0.92, 0.95), 0.4, emission=(0.6, 0.75, 0.82), force=0.10), (BRUME, 420.0, 0.95))
        self.pts = Points("embruns", embruns, self.gm)
        self.sem = dict(x=r.normal(0, 1, embruns), ph=r.random(embruns), v=r.normal(0, 1, (embruns, 3)), r=r.lognormal(0, 0.5, embruns), k=r.random(embruns))
        self.nb = 420
        self.br = Points("brume", self.nb, bouffee("brume", (0.42, 0.55, 0.66), 0.20, 1.75, 0.35))
        self.sb = dict(x=r.uniform(-1, 1, self.nb), ph=r.random(self.nb), v=r.normal(0, 1, (self.nb, 3)), r=r.uniform(.6, 1.5, self.nb))

    def hauteur(self, x, y, t, yc, H, Lf, Lb):
        """Forme sans le penché : (z, part de la vague 0..1)."""
        bord = 1 + 0.10 * np.sin(x * 0.021 + 1.0) + 0.06 * np.sin(x * 0.057 + t * 0.35)
        d = y - yc - 6 * np.sin(x * 0.012 + 0.6) - 2.4 * np.sin(x * 0.05 + t * 0.2)
        h = np.where(d < 0, 1 / (1 + (np.abs(d) / Lf) ** 2.3), np.exp(-(np.abs(d) / Lb) ** 2))
        return h * bord, d

    def pose(self, t, yc, H, K=0.55, Lf=9.0, Lb=34.0, avant=95, ecume=1.0, brume=1.0):
        a = np.linspace(-1, 1, self.ny)
        # lignes serrées près de la crête et autour du bateau
        w = np.concatenate([np.linspace(-avant, yc - 34, 330, endpoint=False), np.linspace(yc - 34, yc + 14, 400, endpoint=False),
                            yc + 14 + 700 * np.linspace(0, 1, 170) ** 2.2])
        X, Y = np.meshgrid(self.x, w)
        h, d = self.hauteur(X, Y, t, yc, H, Lf, Lb)
        fin = (np.abs(X) < 120)
        z = self.houle.z(X, Y, t) * (1 - 0.45 * h) + self.clap.z(X, Y, t) * np.where(fin, 1, 0.2)
        # gros plis de la face : colonnes d'eau ; la crête se déchire en doigts
        pli = fbm(X * 0.10, d * 0.02 - t * 0.35, 4, 3) - 0.5
        doigt = fbm(X * 0.30, d * 0.10 + t * 0.5, 3, 11, gain=0.42) - 0.5
        haut = np.clip((h - 0.80) / 0.2, 0, 1.3)
        Z = H * h * (1 + 0.10 * pli + 0.05 * doigt * haut) + z
        av = K * H * np.clip(h, 0, 1.1) ** 3.6 * (1 + 0.45 * pli + 0.30 * doigt * haut)
        Yp = Y - av + 1.6 * pli * h
        Z -= 0.30 * H * K * haut ** 2 * np.exp(-np.maximum(d, 0) / 5.0)
        crete = np.clip((h - 0.90 + 0.10 * doigt) / 0.08, 0, 1) * (d < 9)
        ec = crete + 0.40 * np.clip(h * 1.3, 0, 1) * (d < 0) * (h < 0.9) + 0.62 * np.exp(-((d + 2.1 * Lf) / (0.55 * Lf)) ** 2) * (h > .10)
        ec = np.where(d > 2, np.maximum(ec, 0.95 * np.exp(-(d - 2) / 30)), ec)
        lu = np.clip((h - 0.38) / 0.5, 0, 1) * (d < 0.8) * (0.65 + 0.9 * (pli + .5))
        arc = np.cumsum(np.hypot(np.diff(Yp, axis=0, prepend=Yp[:1]), np.diff(Z, axis=0, prepend=Z[:1])), 0)
        ref = arc[np.argmin(np.abs(w - yc))][None]
        prof = np.stack([X, arc - ref + 5.0 * t, 0 * X], -1)
        bouge(self.o, np.stack([X, Yp, Z], -1).reshape(-1, 3), ecume=ec * ecume, lueur=lu, prof=prof.reshape(-1, 3))
        # embruns arrachés à la crête
        s, g = self.sem, 9.81
        T = 0.7 + 1.5 * s["k"] ** 1.6
        age = ((t + 40) / T + s["ph"]) % 1 * T
        x = s["x"] * 48 + 3 * np.sin(s["ph"] * 40)
        hc, _ = self.hauteur(x, np.full_like(x, yc), t, yc, H, Lf, Lb)
        base_y = yc + 6 * np.sin(x * 0.012 + 0.6) + 2.4 * np.sin(x * 0.05 + t * 0.2) - K * H * 1.02
        paq = 0.35 + 1.5 * np.clip(fbm(x * 0.16, np.floor((t + 40) / T + s["ph"]) * 3.7 + 0 * x, 3, 9) - 0.36, 0, 1) * 2.2
        v = np.stack([1.4 * s["v"][:, 0], -3.0 - 2.6 * np.abs(s["v"][:, 1]) * paq, 0.8 + 2.7 * np.abs(s["v"][:, 2]) * paq], 1) * math.sqrt(H / 22)
        P = np.stack([x, base_y + 1.5 * s["k"], H * hc * 0.985 + 0 * x], 1) + v * age[:, None] + np.stack([0 * x, 0 * x, -g / 2 * age ** 2 * 0.8], 1)
        r = 0.017 * s["r"] * (H / 22) ** 0.5 * (1 - 0.55 * age / T) * np.clip(ecume, 0, 1)
        self.pts.pose(P, r)
        s = self.sb
        T = 2.6
        age = ((t + 40) / T + s["ph"]) % 1
        x = s["x"] * 75
        hc, _ = self.hauteur(x, np.full_like(x, yc), t, yc, H, Lf, Lb)
        by = yc + 6 * np.sin(x * 0.012 + 0.6) + 2.4 * np.sin(x * 0.05) - K * H * 0.95
        P = np.stack([x + 3 * s["v"][:, 0], by - 3 + 9 * age + 2 * s["v"][:, 1], H * hc + 1 + 5 * age + 1.2 * s["v"][:, 2]], 1)
        self.br.pose(P, (1.8 + 4.2 * age) * s["r"] * (H / 22) ** .6, op=np.sin(np.pi * age) * np.clip(ecume, 0, 1) * brume)
        self.et = (t, yc, H, K, Lf, Lb)

    def surface(self, x, y):
        """Hauteur et pente de l'eau à la position du bateau (la pente douce, avant la crête)."""
        t, yc, H, K, Lf, Lb = self.et
        f = lambda yy: float(self.hauteur(np.array([x]), np.array([yy]), t, yc, H, Lf, Lb)[0][0]) * H + float(self.houle.z(np.array([x]), np.array([yy]), t, 9.0)[0])
        return (f(y + 3) + f(y - 3) + f(y)) / 3, math.atan2(f(y + 4) - f(y - 4), 8)


def decor():
    ciel()
    soleil((-0.42, -0.80, -0.30), 5.0, (1.0, 0.50, 0.24), 0.05)       # le couchant, derrière la vague
    soleil((0.30, 0.8, -0.55), 1.1, (0.42, 0.62, 1.0), 0.4)


def accroche(duree):
    """0 → 5,45 s : le bateau minuscule, le mur d'eau derrière. Les temps négatifs servent à la fin (boucle parfaite)."""
    decor()
    v, b, c = Vague(), Bateau(), Camera(24)

    def image(t):
        k = t / duree
        v.pose(t * 0.9, 36 - 10.5 * k, 28 + 6.0 * k, 0.55, 9.5, 36)
        z, p = v.surface(0, -2)
        b.pose((0, -2, z + 0.15), 0.32, p * 0.7 + 0.05 * math.sin(t * 1.9), 0.07 * math.sin(t * 1.5 + 1))
        # d'abord le mur entier, puis la caméra fonce derrière le père et son fils (« un enfant de 7 ans »)
        q, z_ = k, IOS(LI(t, 2.45, 4.9))
        A, V = np.array([10.5 - 4 * q, -31 + 4.0 * q, 3.4 - 0.6 * q]), np.array([0.4, 5, 9.2 + 1.2 * q])
        c.pose(MIX(A, np.array([2.6, -10.6 + 0.5 * q, z + 3.5]), z_), MIX(V, np.array([0.1, 2.0, z + 6.6]), z_), MIX(25 - 2 * q, 19.5, z_), tremble=0.22, t=t)
        bpy.context.view_layer.update()
        return {"crete": (0, 20, 27), "fils": tuple(b.r.matrix_world @ Vector((0.30, -1.8, 1.75)))}
    return image


def boucle(duree):
    im = accroche(5.45)
    return lambda t: im(t - duree)


def pont(duree):
    """Le père et son fils sur le pont, la ligne blanche qui grandit au loin."""
    decor()
    v, b, c = Vague(large=2.2), Bateau(), Camera(40)

    def image(t):
        k = t / duree
        v.pose(t, 210 - 45 * k, 26, 0.35, 12, 40)
        z, p = v.surface(0, 0)
        b.pose((0, 0, z + 0.12), 0.0, p * 0.6 + 0.045 * math.sin(t * 2.1), 0.06 * math.sin(t * 1.7 + 1))
        c.pose((MIX(-1.5, -0.7, k), MIX(-6.4, -5.6, k), z + 2.75), (0.15, 0.5, z + 2.35 + 0.30 * k), 24, tremble=0.10, t=t)
        return {"fils": (0.22, -1.62, z + 2.3), "vague": (8, 200, 26)}
    return image


class Chaine:
    """Chaîne d'ancre : maillons d'acier le long d'une courbe ; elle peut casser."""

    def __init__(self, n=90, pas=0.30, mat=None):
        a = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        L = np.stack([0.085 * np.cos(a), 0 * a, 0.15 * np.sin(a) + 0.055 * np.sign(np.sin(a))], 1)
        L = np.concatenate([L, L[:2]])
        self.m = tube(L, 0.030, mat or uni("acier", (0.34, 0.30, 0.27), 0.38, 0.85), "maillon", 8)
        self.m.hide_render = True
        self.n, self.pas = n, pas
        self.o = [lier(bpy.data.objects.new("maillon", self.m.data)) for _ in range(n)]
        for k in self.o:
            k.rotation_mode = "QUATERNION"

    def pose(self, f, coupe=None, dt=0.0):
        """f(d) = position à la distance d ; coupe = rang du maillon cassé, dt = temps depuis la rupture."""
        from mathutils import Quaternion
        r = np.random.default_rng(2)
        for i, o in enumerate(self.o):
            p, q = np.array(f(i * self.pas)), np.array(f(i * self.pas + 0.12))
            d = q - p
            rot = Vector(d).to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), (i % 2) * 1.5708)
            if coupe is not None and dt > 0:
                e = np.exp(-abs(i - coupe) / 7.0)
                v = np.array([r.normal(0, 3), r.normal(0, 2), r.uniform(2, 7)]) * e
                s = (1 if i < coupe else -1)
                p = p + v * dt + np.array([0, 0, -4.9 * dt * dt * e]) - d / 0.12 * s * -1.6 * dt * e
                rot = Quaternion((r.normal(), r.normal(), r.normal()), 9 * dt * e) @ rot
            o.location, o.rotation_quaternion = p, rot


def mur(duree, t0=0.0):
    """Vue de côté : le bateau grimpe le mur de 20 m, puis passe par-dessus la crête."""
    decor()
    soleil((-0.9, 0.25, -0.25), 1.6, (1.0, 0.55, 0.30), 0.1)
    v, b, c = Vague(), Bateau(), Camera(24)
    r = np.random.default_rng(8)
    eau = Points("gerbe", 60000, v.gm)
    ev, ek = r.normal(0, 1, (60000, 3)), r.random(60000)

    def image(t):
        t = t + t0
        yc = 27 - 11.5 * t + 1.5 * max(0, t - 2.2) ** 2
        v.pose(t * 1.2, yc, 21, 0.10, 11.0, 26, ecume=0.9, brume=0.35 * (1 - SS(t, 1.6, 2.3)))
        z, p = v.surface(0, 0)
        saut = np.clip((t - 2.15) / 1.3, 0, 1)
        b.pose((0, 0, z + 0.25 + 2.6 * math.sin(saut * 3.14)), 0.0, p * 0.92 + 0.10 * math.sin(saut * 3.14), 0.05 * math.sin(t * 2))
        bpy.context.view_layer.update()
        nez = np.array(b.r.matrix_world @ Vector((0, 4.6, 0.2)))
        age = ((t * 1.3 + ek) % 1)
        f = 1 + 1.3 * SS(t, 1.8, 2.5)
        P = nez + ev * [0.8, 0.5, 0.3] + np.stack([ev[:, 0] * 2.6 * f, 1.5 * ev[:, 1] - 2, (2.6 + 1.5 * ev[:, 2]) * f], 1) * age[:, None] * 0.9 + np.stack([0 * age, 0 * age, -5.0 * age ** 2], 1)
        eau.pose(P, 0.015 * (1 - 0.6 * age))
        q, h = t / 3.9, SS(t, 1.4, 3.0)
        c.pose((MIX(27, 23, q), MIX(-15, -17, q), MIX(z * 0.8 + 4.0, 27.5, h)), (0, MIX(5.0, 1.0, q), MIX(z * 0.86 + 5.0, z + 2.6, h)), MIX(20, 24, q), tremble=0.3, t=t)
        return {"bas": (4, yc - 27, 0.5), "haut": (4, yc - 2, 21), "bateau": (0, 0, z + 3)}
    return image


def saute(duree):
    return mur(duree, 2.35)


def casse(duree, coup=0.42):
    """Gros plan : la chaîne tendue vibre, puis un maillon éclate."""
    decor()
    soleil((-0.7, 0.6, -0.35), 3.0, (1.0, 0.62, 0.35), 0.08)
    v, c = Vague(), Camera(50)
    ch = Chaine(34, 0.34)
    r = np.random.default_rng(8)
    n = 900
    G = Points("eclats", n, uni("etincelle", (1.0, 0.55, 0.18), 0.4, emission=14.0))
    gv, gk = r.normal(0, 1, (n, 3)), r.random(n)
    eau = Points("gerbe", 30000, v.gm)
    ev, ek = r.normal(0, 1, (30000, 3)), r.random(30000)

    def image(t):
        v.pose(3 + t * 0.6, 24 - 2.0 * t, 24, 0.35, 10.0, 26)
        dt = 0.42 * max(0, t - coup)                 # ralenti
        a, z = np.array([-2.9, 0.4, 6.9]), np.array([2.9, -0.4, 1.4])
        d = (z - a) / np.linalg.norm(z - a)
        o = np.array([0, 0, 1.0]) - d * d[2]
        vib = 0.03 * math.sin(t * 150) * LI(t, 0, coup) * (dt == 0)
        L = np.linalg.norm(z - a)
        ch.pose(lambda s: a - d * 1.5 + d * s + o * vib * math.sin(np.pi * np.clip(s / L, 0, 1)), 17, dt)
        pc = a - d * 1.5 + d * 17 * 0.34
        G.pose(pc + gv * [3.4, 2.2, 3.4] * dt * 2.4 + [0, 0, -4.9 * dt * dt], np.where(dt > 0, 0.016 * (1 - np.clip(dt / (0.12 + 0.35 * gk), 0, 1)), 0))
        s = ek * (L + 3)
        e = np.exp(-np.abs(s - 17 * .34) / 1.5)[:, None]
        P = a - d * 1.5 + s[:, None] * d + ev * 0.05 + ev * [1.6, 1.0, 1.6] * dt * (0.5 + 2.5 * e) + [0, 0, -4.9 * dt * dt]
        eau.pose(P, 0.0085 * (0.35 if dt == 0 else 1.0))
        k = t / duree
        c.pose((0.5 + 0.3 * k, -7.2 + 1.1 * k, 3.6), (0, 0, 4.0), 42, tremble=0.12 + 2.6 * math.exp(-max(0, t - coup) * 5) * (t >= coup), t=t, flou=6.6, ouv=1.6)
        return {"maillon": pc.tolist()}
    return image


def calme(duree):
    """La baie est redevenue calme : le petit bateau, des troncs qui flottent."""
    ciel()
    soleil((-0.30, -0.85, -0.16), 4.2, (1.0, 0.50, 0.24), 0.03)
    soleil((0.30, 0.8, -0.55), 0.7, (0.42, 0.62, 1.0), 0.4)
    v, b, c = Vague(large=3.0, embruns=10), Bateau(), Camera(30)
    v.br.o.hide_render = True
    v.houle = Houle(48, 1.0, 30, 0.018)
    v.clap = Houle(20, 0.8, 6, 0.02, (0.1, -1), 1.4, 5)
    r = np.random.default_rng(5)
    bo = uni("tronc", (0.16, 0.09, 0.05), 0.7)
    T = []
    for i in range(46):
        x, y, a, L = r.uniform(-46, 46), r.uniform(-14, 90), r.uniform(0, 6.28), r.uniform(5, 13)
        if abs(x) < 6 and abs(y) < 9:
            continue
        o = tube([(0, 0, 0), (L / 2, 0, .05), (L, 0, 0)], [0.32, 0.27, 0.16], bo, "tronc")
        o.location, o.rotation_euler = (x, y, 0), (0, 0, a)
        T.append((o, x, y))

    def image(t):
        k = t / duree
        v.pose(t, 900, 0.01, 0, 10, 30, ecume=0.0)
        z, p = v.surface(0, 0)
        for o, x, y in T:
            o.location.z = float(v.houle.z(np.array([x]), np.array([y]), t)[0]) + 0.03
        b.pose((0, 0, z + 0.1), 2.5, 0.02 * math.sin(t * 1.6), 0.035 * math.sin(t * 1.3))
        c.pose((MIX(13, 9.5, k), MIX(-19, -17.5, k), 3.0 + 0.5 * k), (0, 4, 4.6), 27)
        return {"bateau": (0, 0, 3)}
    return image


SCENES = {"accroche": accroche, "boucle": boucle, "pont": pont, "mur": mur, "saute": saute, "casse": casse, "calme": calme}
