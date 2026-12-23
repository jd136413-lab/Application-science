"""Lituya, côté montagne (unités : mètres, vraies proportions). Le bras de mer a 1 200 m de large ;
l'éboulement part de x < 0, l'eau remonte la pente d'en face (x > 0) jusqu'à 524 m."""
from base import *
from base import image as texture
from lituya_mer import ciel, Vague, Bateau

BR = (0.26, 0.24, 0.29)


def relief(x, y, detail=9):
    """Hauteur du sol. Vallée en U, crêtes au-dessus, fond de vallée sous l'eau."""
    bord = 600 + 90 * (fbm(y / 900 + 5, 0 * y + np.sign(x) * 3, 3, 2) - 0.5) * 2
    d = np.abs(x) - bord
    r = fbm(x / 1500 + 3.1, y / 1500 + 7.7, detail, 21, crete=True)
    m = fbm(x / 420, y / 420, max(3, detail - 2), 5)
    pente = np.where(d > 0, 1.02 * d ** 0.985, 0.35 * d)
    h = pente * (0.72 + 0.55 * r) + 80 * (m - 0.5) * LI(d, 0, 260) + 300 * (r - 0.35) * SS(d, 300, 1300)
    return np.where(d > 0, np.minimum(h, 900 + 0.35 * (h - 900)) if np.isscalar(h) else np.where(h > 1000, 1000 + 0.5 * (h - 1000), h), h)


def mat_sol(foret=True):
    m = Mat("sol")
    p = m.n("NewGeometry", sortie=0)
    nz = m.n("SeparateXYZ", m.n("NewGeometry", sortie=1), sortie=2)
    z = m.n("SeparateXYZ", p, sortie=2)
    A = image("sol", tuile_bruit(1024, 1.3, 4, 11), tuile_bruit(1024, 1.7, 3, 12), tuile_bruit(1024, 1.0, 12, 13))
    q = m.n("VectorMath", p, (1, 1, 1), props={"operation": "MULTIPLY"})
    plan = m.n("CombineXYZ", m.math("ADD", m.n("SeparateXYZ", q, sortie=0), m.math("MULTIPLY", z, 0.6)), m.n("SeparateXYZ", q, sortie=1), 0.0)
    a, b = m.tex(A, plan, 1 / 380), m.tex(A, plan, 1 / 95, 1 / 60, .3, .2)
    roche = m.melange(a[0], (0.055, 0.05, 0.055), (0.22, 0.19, 0.175))
    roche = m.melange(m.math("MULTIPLY", b[2], 0.6), roche, (0.30, 0.27, 0.25))
    vert = m.melange(b[0], (0.012, 0.030, 0.014), (0.035, 0.070, 0.026))
    neige = m.plage(m.math("ADD", z, m.math("MULTIPLY", m.math("SUBTRACT", a[1], 0.5), 420.0)), 780.0, 900.0)
    neige = m.math("MULTIPLY", neige, m.plage(nz, 0.42, 0.62))
    ar = m.plage(m.math("ADD", z, m.math("MULTIPLY", m.math("SUBTRACT", a[1], 0.5), 300.0)), 720.0, 560.0)
    c = m.melange(m.math("MULTIPLY", ar, m.plage(nz, 0.35, 0.55)), roche, vert)
    c = m.melange(m.attr("nu"), c, m.melange(b[0], (0.20, 0.155, 0.12), (0.46, 0.38, 0.31)))
    c = m.melange(m.attr("mouille"), c, (0.05, 0.045, 0.045))
    c = m.melange(neige, c, (0.80, 0.84, 0.92))
    h = m.math("ADD", a[0], m.math("MULTIPLY", b[2], 0.3))
    n = m.n("Bump", Strength=0.8, Distance=26.0, Height=h, sortie=0)
    return m.fin(m.principe(c, m.math("SUBTRACT", 0.85, m.math("MULTIPLY", m.attr("mouille"), 0.6)), normale=n), (BR, 5200.0, 0.92))


class Terrain:
    def __init__(self, x0, x1, y0, y1, nx, ny):
        self.nx, self.ny = nx, ny
        X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
        Z = relief(X, Y)
        self.X, self.Y, self.Z = X, Y, Z.astype(np.float32)
        self.o = maillage("terrain", np.stack([X, Y, Z], -1).reshape(-1, 3), grille(nx, ny), mat_sol(), attrs=("nu", "mouille"))

    def pose(self, Z=None, nu=None, mouille=None):
        k = {}
        if nu is not None:
            k["nu"] = nu
        if mouille is not None:
            k["mouille"] = mouille
        bouge(self.o, None if Z is None else np.stack([self.X, self.Y, Z], -1).reshape(-1, 3), **k)


def sapin():
    vert = Mat("sapin")
    r = vert.n("ObjectInfo", sortie=None).outputs["Random"]
    m = vert.fin(vert.principe(vert.melange(r, (0.010, 0.032, 0.016), (0.040, 0.075, 0.028)), 0.8), (BR, 5200.0, 0.92))
    co, f, k = [], [], 0
    rr = np.random.default_rng(1)
    for z0, z1, r in ((2, 13, 4.6), (8, 20, 3.8), (14, 26, 2.9), (20, 31, 1.8)):
        a = np.linspace(0, 6.283, 9, endpoint=False) + rr.random()
        co += [(r * (1 if i % 2 else .72) * math.cos(q), r * (1 if i % 2 else .72) * math.sin(q), z0 + (0 if i % 2 else 1.2)) for i, q in enumerate(a)] + [(0, 0, z1)]
        f += [(k + i, k + (i + 1) % 9, k + 9) for i in range(9)]
        k += 10
    o = maillage("sapin", co, f, m, lisse=False)
    o.hide_render = True
    o.location = (0, 0, -9999)
    return o


def mat_mer(coulee=False):
    m = Mat("fjord")
    p = m.n("NewGeometry", sortie=0)
    B = image("rides2", tuile_bruit(1024, 1.6, 8, 4), tuile_dentelle(1024, 30, 0.03, 2), tuile_bruit(1024, 1.3, 5, 6))
    a = m.tex(B, p, 1 / 260)
    b = m.tex(B, p, 1 / 61, None, .3, .7)
    e = m.attr("ecume")
    if coulee:
        xyz = m.n("SeparateXYZ", p, sortie=None).outputs
        w = m.n("CombineXYZ", xyz[1], xyz[2], 0.0)
        a = m.tex(B, w, 1 / 330, 1 / 1500)
        b = m.tex(B, w, 1 / 90, 1 / 420, .3, .7)
    f = m.plage(m.math("ADD", m.math("MULTIPLY", a[2], 0.6), m.math("MULTIPLY", b[2], 0.4)), m.math("SUBTRACT", 1.0, e), m.math("SUBTRACT", 1.18, e))
    n = m.n("Bump", Strength=0.35, Distance=7.0, Height=m.math("ADD", a[0], m.math("MULTIPLY", b[0], 0.35)), sortie=0)
    eau = m.principe((0.02, 0.17, 0.19) if coulee else (0.006, 0.040, 0.055), 0.16 if coulee else 0.10, normale=n, IOR=1.333,
                     emission=(0.03, 0.30, 0.32), force=0.35 if coulee else 0.0)
    bl = m.principe(m.melange(b[2], (0.45, 0.58, 0.64), (0.96, 0.98, 1.0)), 0.8, emission=(0.5, 0.66, 0.76), force=0.22,
                    normale=m.n("Bump", Strength=1.0, Distance=14.0, Height=b[2], sortie=0))
    return m.fin(m.n("MixShader", f, eau, bl), (BR, 5200.0, 0.92))


def lumieres(cote=1):
    ciel()
    soleil((0.75 * cote, 0.45, -0.40), 6.5, (1.0, 0.56, 0.30), 0.02)
    soleil((-0.4, -0.5, -0.7), 1.0, (0.45, 0.62, 1.0), 0.5)


def pyramide(mat, matf):
    """Khéops : 230 m de côté, 147 m de haut. Arêtes lumineuses et faces translucides."""
    s = 115.0
    c = [(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0), (0, 0, 147)]
    e = lier(bpy.data.objects.new("pyr", None))
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (1, 4), (2, 4), (3, 4)):
        tube([c[a], np.add(c[a], c[b]) / 2, c[b]], 4.0, mat, cotes=6).parent = e
    maillage("faces", c, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], matf, lisse=False).parent = e
    return e


def verre_or(nom, coul, op):
    m = Mat(nom)
    return m.fin(m.n("MixShader", op, m.n("BsdfTransparent"), m.n("Emission", coul, 1.0)))


# pan de montagne qui part : ≈ 900 m de large sur 700 m de pente, au-dessus de l'eau (x < 0)
def dans_pan(x, y):
    return SS(-x, 1010, 1090) * (1 - SS(-x, 1560, 1660)) * SS(y, -500, -420) * (1 - SS(y, 380, 460))


def seisme(duree):
    """5,45 → 11,5 s. Les pyramides apparaissent sur le pan à partir de t = 3,6 s ; il lâche à t = 5,15 s."""
    lumieres(-1)
    T, c = Terrain(-3200, 700, -2300, 2300, 700, 820), Camera(24)
    M = maillage("eau", np.zeros((300 * 400, 3)), grille(300, 400), mat_mer(), attrs=("ecume",))
    MX, MY = np.meshgrid(np.linspace(-800, 900, 300), np.linspace(-2600, 2600, 400))
    pan = dans_pan(T.X, T.Y)
    r = np.random.default_rng(4)
    s = sapin()
    n = 60000
    x, y = r.uniform(-1500, -560, n), r.uniform(-2000, 2000, n)
    z = relief(x, y)
    ok = (z > 6) & (z < 640) & (fbm(x / 260, y / 260, 3, 8) > 0.36)
    x, y, z = x[ok], y[ok], z[ok]
    F = semis("foret", s, np.stack([x, y, z - 2], 1), r.uniform(0.7, 1.5, len(x)), r.uniform(0, 6.28, len(x)))
    # blocs
    rm = mat_sol()
    nb = 5200
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    bl = bpy.context.object
    co = np.array([v.co for v in bl.data.vertices])
    bouge(bl, co * (0.72 + 0.6 * fbm(co[:, 0] * 1.4 + 5, co[:, 1] * 1.4 + co[:, 2] * 2, 3, 3))[:, None])
    bl.data.materials.append(uni("bloc", (0.24, 0.20, 0.18), 0.85, brume=(BR, 5200.0, 0.92)))
    bl.hide_render, bl.location = True, (0, 0, -9999)
    bx, by = r.uniform(-1600, -1060, nb), r.uniform(-440, 400, nb)
    be = r.lognormal(2.3, 0.65, nb)
    B = semis("blocs", bl, np.zeros((nb, 3)), be, r.uniform(0, 6.28, nb))
    np_ = 900
    D = Points("poussiere", np_, bouffee("poussiere", (0.50, 0.40, 0.34), 0.15, 0.05, 0.016))
    dx, dy, dk = r.uniform(-1600, -650, np_), r.uniform(-560, 520, np_), r.random(np_)
    G = Points("eclabous", 120000, uni("goutte", (0.9, 0.95, 1.0), 0.5, emission=0.25, brume=(BR, 5200.0, 0.92)))
    gx, gk, gv = r.uniform(-420, 420, 120000), r.random(120000), r.normal(0, 1, (120000, 3))
    W = Points("brume", 260, bouffee("brume", (0.60, 0.68, 0.76), 0.26, 1.8, 0.015))
    wx, wk, wv = r.normal(0, 230, 260), r.random(260), r.normal(0, 1, (260, 3))
    P = [pyramide(uni("or", (1.0, 0.62, 0.12), emission=5.0), verre_or("orv", (1.0, 0.55, 0.10), 0.16)) for _ in range(12)]
    PX = [(-1130 - 235 * (i // 4) * 0.92, -340 + 240 * (i % 4)) for i in range(12)]
    a0 = lambda t: max(0, t - 5.15)

    def image(t):
        dt = a0(t)
        g = 0.5 * 330 * dt * dt + 60 * dt                                 # distance glissée le long de la pente (accélérée pour l'image)
        creux = pan * LI(dt, 0, 0.25) * (75 + 25 * fbm(T.X / 130, T.Y / 130, 4, 31))
        T.pose(T.Z - creux, nu=pan * LI(dt, 0, 0.2), mouille=0 * pan)
        ex = MX + 600
        a = SS(t, 5.55, 6.3)
        ond = 120 * a * np.exp(-((MX + 520 - 260 * a) / 130) ** 2) * np.exp(-(MY / 430) ** 2)
        MZ = ond + 3 * (fbm(MX / 60, MY / 60 + t, 3, 3) - .5) * 2
        bouge(M, np.stack([MX, MY, MZ], -1).reshape(-1, 3), ecume=np.clip(ond / 45, 0, 1.2))
        # blocs : ils suivent le relief en descendant
        k = 0.55 + 0.75 * r_b
        X = bx + g * k * 0.72
        Z = relief(X, by + g * 0.06 * np.sin(by), 5) + be * 0.4 + 26 * np.abs(np.sin(X / 45 + by)) * LI(dt, 0, .5)
        Z = np.where(X > -590, -40, Z)
        Q = np.stack([X, by, Z if dt > 0 else Z - 400], 1)
        me = B.data
        bouge(B, Q)
        me.attributes["penche"].data.foreach_set("vector", (np.stack([X / 30, X / 22 + by, by], 1)).astype(np.float32).ravel())
        X = dx + g * (0.45 + 0.5 * dk) * 0.6
        o = LI(dt, 0.02, 0.5) * (X < -430)
        D.pose(np.stack([X, dy, np.maximum(relief(X, dy, 4), 0) + 30 + 130 * dk * LI(dt, 0, 1)], 1), (26 + 62 * LI(dt, 0, 1.0)) * (0.5 + dk), op=o * (0.5 + dk))
        e = max(0, t - 5.62)
        vz = 250 * (0.35 + 0.65 * gk) * np.exp(-(gx / 330) ** 2)
        G.pose(np.stack([-560 + 40 * gv[:, 0] + (90 + 70 * gk) * e * 1.3, gx + 18 * gv[:, 1] * (1 + e), vz * e * 2.1 - 110 * e * e + 12 * gv[:, 2]], 1), np.where(e > 0, 1.25 * (0.35 + gk), 0))
        W.pose(np.stack([-560 + 120 * e * (0.4 + wk) + 30 * wv[:, 0], wx, 20 + 250 * wk * LI(e, 0, .5) * np.exp(-(wx / 330) ** 2)], 1), (18 + 70 * LI(e, 0, .5)) * (0.5 + 0.6 * np.abs(wv[:, 1])), op=LI(e, 0.02, 0.2) * np.ones(260))
        for i, (px, py) in enumerate(PX):
            p = LI(t, 3.62 + 0.088 * i, 3.62 + 0.088 * i + 0.22)
            q = 1 + 2.7 * (p - 1) ** 3 + 1.7 * (p - 1) ** 2 if p > 0 else 0.0001
            X = px + g * 0.62
            zz = float(relief(np.array([X]), np.array([float(py)]), 4)[0])
            P[i].location = (X, py, zz - 6)
            P[i].rotation_euler = (dt * 0.5 * math.sin(i * 2.0), dt * 0.9, 0.05 * i + dt * 0.4 * math.cos(i))
            P[i].scale = (q * 0.98,) * 3
        u = 1 - (1 - LI(t, -0.6, 5.2)) ** 2.2
        sec = (1.3 * SS(t, 2.1, 2.6) * (1 - 0.6 * SS(t, 3.2, 3.8)) + 2.2 * LI(dt, 0, 0.1))
        c.pose((MIX(470, 60, u), MIX(-1750, -560, u), MIX(120, 330, u)), (MIX(-900, -1080, u), MIX(150, -10, u) + 0, MIX(430, 455, u) - 150 * LI(dt, 0.1, 1.2)), MIX(25, 22, u), tremble=sec * 0.45, t=t)
        return {"pan": (-1300, 0, 800), "eau": (-560, 0, 0)}
    r_b = r.random(nb)
    return image


def tour_eiffel(mat):
    """330 m, en fil de lumière."""
    e = lier(bpy.data.objects.new("tour", None))
    L = lambda z: 62 * math.exp(-z / 92) + 1.5                             # demi-largeur
    zz = [0, 28, 57, 86, 115, 150, 190, 230, 276, 300]
    seg = lambda a, b, r: setattr(tube([a, np.add(a, b) / 2, b], r, mat, cotes=5), "parent", e)
    co = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for a, b in zip(zz[:-1], zz[1:]):
        for i in range(4):
            c, d = co[i], co[(i + 1) % 4]
            p = lambda q, z: (q[0] * L(z), q[1] * L(z), z)
            seg(p(c, a), p(c, b), 2.2)
            if a >= 57:
                seg(p(c, a), p(d, b), 1.1)
                seg(p(d, a), p(c, b), 1.1)
            else:
                for q, w in ((c, d), (d, c)):
                    q2 = (q[0] * .55 + w[0] * .45, q[1] * .55 + w[1] * .45)
                    seg(p(q2, b), p(q, a), 1.2)
            if b in (57, 115, 276):
                seg(p(c, b), p(d, b), 3.0)
    seg((0, 0, 300), (0, 0, 330), 1.8)
    return e


MONTEE = ([0, 0.55, 2.18, 3.13, 4.55, 5.4, 6.4], [0, 8, 100, 300, 524, 516, 470])


def gifle(duree):
    """11,5 → 17,6 s. L'eau grimpe : 100 m à t = 2,2 ; 300 m à t = 3,15 ; 524 m à t = 4,5 s."""
    from scipy.interpolate import PchipInterpolator
    mont = PchipInterpolator(*MONTEE)
    lumieres()
    soleil((0.75, 0.25, -0.35), 3.5, (1.0, 0.60, 0.36), 0.05)
    T, c = Terrain(350, 2600, -1500, 1500, 640, 850), Camera(24)
    r = np.random.default_rng(4)
    n = 95000
    x, y = r.uniform(560, 1500, n), r.uniform(-1300, 1300, n)
    z = relief(x, y)
    ok = (z > 5) & (z < 690) & (fbm(x / 240, y / 240, 3, 8) > 0.30)
    x, y, z = x[ok], y[ok], z[ok]
    ech, rot = r.uniform(0.7, 1.4, len(x)), r.uniform(0, 6.28, len(x))
    F = semis("foret", sapin(), np.stack([x, y, z - 2], 1), ech, rot)
    nap = maillage("nappe", np.zeros((640 * 850, 3)), grille(640, 850), mat_mer(True), attrs=("ecume",))
    M = maillage("eau", np.zeros((300 * 400, 3)), grille(300, 400), mat_mer(), attrs=("ecume",))
    MX, MY = np.meshgrid(np.linspace(-900, 900, 300), np.linspace(-1700, 1700, 400))
    dent = lambda yy, zz=0: 60 * (fbm(yy / 170, 0 * yy + 2, 4, 14) - .5) * 2 + 22 * (fbm(yy / 38, 0 * yy + 5, 3, 15) - .5) * 2
    lim = lambda yy, R: R * np.exp(-(np.abs(yy + 0) / 620) ** 2.6) + dent(yy) * LI(R, 0, 150) * np.exp(-(yy / 560) ** 2) * (np.abs(yy) > 14)
    nbp = 200000
    G = Points("embruns", nbp, uni("goutte", (0.9, 0.95, 1.0), 0.5, emission=0.35, brume=(BR, 5200.0, 0.92)))
    gy, gk, gv = r.normal(0, 330, nbp), r.random(nbp), r.normal(0, 1, (nbp, 3))
    B = Points("brume", 500, bouffee("brume", (0.52, 0.62, 0.72), 0.30, 1.85, 0.02))
    by, bk, bv = r.normal(0, 330, 500), r.random(500), r.normal(0, 1, (500, 3))
    ZT, YT = np.linspace(560, 1700, 260), np.linspace(-1300, 1300, 260)
    H = np.array([relief(ZT, np.full(260, q), 5) for q in YT])               # table : hauteur → x, pour poser le front de l'eau

    def front(yy, zz):
        j = np.clip(((yy + 1300) / 2600 * 259).astype(int), 0, 259)
        L = H[j]
        i = np.argmax(L >= np.maximum(zz, 1)[:, None], 1)
        return ZT[i]
    tour = tour_eiffel(uni("or", (1.0, 0.60, 0.14), emission=4.5))
    tour.location = (505, -330, 2)
    hmax = [0]

    def image(t):
        R = float(mont(t))
        Rm = max(float(mont(q)) for q in np.linspace(0, t, 24))
        l, lm = lim(T.Y, R), lim(T.Y, Rm)
        dedans = l - T.Z
        ep = np.clip(dedans / 60, 0, 1) ** 0.6 * (16 + 20 * fbm(T.X / 55 + t * 3.0, T.Y / 55, 4, 6)) - 5 * (dedans < 0)
        ec = 0.52 + 0.62 * np.exp(-np.maximum(dedans, 0) / 70) - 0.18 * LI(dedans, 150, 420)
        bouge(nap, np.stack([T.X - ep * 0.5, T.Y, T.Z + ep], -1).reshape(-1, 3), ecume=ec)
        T.pose(None, nu=SS(lm - T.Z, -4, 10), mouille=SS(lm - T.Z, -4, 10) * 0.55)
        a = LI(t, 0, 0.9)
        ond = 95 * SS(MX, MIX(-900, 250, a), MIX(-500, 640, a)) * np.exp(-(MY / 560) ** 2) * (1 - 0.55 * LI(t, 1, 4)) * SS(MX, 20, 240)
        bouge(M, np.stack([MX, MY, ond + 5 * (fbm(MX / 60 - t, MY / 60, 3, 3) - .5) * 2], -1).reshape(-1, 3), ecume=np.clip(ond / 60, 0.10, 0.95))
        # les sapins couchés par l'eau disparaissent
        v = lim(y, Rm) + 4
        e = np.where(z < v, 0.0, ech)
        F.data.attributes["ech"].data.foreach_set("value", e.astype(np.float32))
        pr = LI(v + 26 - z, 0, 26)
        F.data.attributes["penche"].data.foreach_set("vector", np.stack([0 * pr, pr * 0.9, 0 * rot], 1).astype(np.float32).ravel())
        F.data.update()
        w = LI(float(mont(t + .05)) - R, 0, 8) * 0.8 + 0.25
        age = (t * 0.9 + gk) % 1
        zf = lim(gy, np.maximum(1.0, R - 16 * w * age))
        xf = front(gy, zf)
        G.pose(np.stack([xf - 10 - 60 * age * (0.4 + np.abs(gv[:, 0])) * w, gy + 26 * gv[:, 1] * age, zf + 8 + (100 * age * (0.3 + 0.5 * np.abs(gv[:, 2])) - 60 * age ** 2) * (0.5 + w)], 1),
               1.5 * (0.35 + 0.8 * gk) * (1 - age * 0.6) * (R > 12))
        age = (t * 0.55 + bk) % 1
        zf = lim(by, np.full(500, max(1.0, R)))
        B.pose(np.stack([front(by, zf) - 30 - 50 * age, by, zf + 5 + 55 * age], 1), (26 + 50 * age) * (0.7 + 0.5 * np.abs(bv[:, 0])), op=np.sin(3.1416 * age) * LI(R, 5, 90))
        h = SS(t, 1.2, 4.4)
        c.pose((MIX(-190, -430, h), MIX(-330, -150, h), MIX(45, 330, h)), (900, MIX(-190, -70, h), MIX(175, 300, h)), MIX(23, 20, h), tremble=0.25 + 0.5 * LI(t, .5, 1) * (1 - LI(t, 4.4, 5)), t=t)
        X = float(front(np.array([0.0]), np.array([max(R, 1.0)]))[0])
        xr = 560
        d = {"eau": (X, 0, R), "tour0": (505, -330, 0), "tour": (505, -330, 330)}
        d.update({f"m{q}": (float(front(np.array([330.0]), np.array([max(1.0, q)]))[0]) - 25, 330, q) for q in (0, 100, 200, 300, 400, 524)})
        return d
    return image


def course(duree):
    """17,6 → 20,8 s : l'onde remplit le bras de mer et fonce vers le large ; la caméra vole juste devant."""
    lumieres()
    T, c = Terrain(-1900, 1900, -900, 3000, 640, 760), Camera(20)
    r = np.random.default_rng(4)
    n = 90000
    x, y = r.choice([-1, 1], n) * r.uniform(560, 1100, n), r.uniform(-900, 1900, n)
    z = relief(x, y)
    ok = (z > 5) & (z < 560) & (fbm(x / 240, y / 240, 3, 8) > 0.30)
    x, y, z = x[ok], y[ok], z[ok]
    ech, rot = r.uniform(0.7, 1.4, len(x)), r.uniform(0, 6.28, len(x))
    F = semis("foret", sapin(), np.stack([x, y, z - 2], 1), ech, rot)
    v = Vague(large=2.1)
    PX, PY = np.meshgrid(np.linspace(-900, 900, 260), np.linspace(-1200, 3000, 500))
    maillage("eau", np.stack([PX, PY, 1.2 * (fbm(PX / 40, PY / 40, 3, 3) - .5) - 1.0], -1).reshape(-1, 3), grille(260, 500), mat_mer(), attrs=("ecume",))
    b = Bateau()

    def image(t):
        yc = 760 - 28 * t
        v.pose(t * 1.4, 0, 46, 0.42, 20, 90, avant=420)
        for o in (v.o, v.pts.o, v.br.o):
            o.location.y = yc
        l = 60 * np.exp(-np.maximum(yc - y, 0) / 12)
        e = np.where((z < 62) & (y > yc - 6), 0, ech)
        F.data.attributes["ech"].data.foreach_set("value", e.astype(np.float32))
        F.data.update()
        nu = SS(T.Y, yc - 20, yc + 10) * SS(62 - T.Z, -5, 12)
        T.pose(None, nu=nu, mouille=nu * 0.5)
        k = t / duree
        b.pose((6, 612, 0.4 + 5 * SS(612 - yc, -62, -36)), 0.35, 0.03 * math.sin(t * 3), 0.05 * math.sin(t * 2.4))
        c.pose((MIX(19, 9, k), yc - MIX(172, 128, k), MIX(9, 6, k)), (MIX(-4, 0, k), yc, MIX(31, 35, k)), MIX(23, 21, k), tremble=0.5, t=t)
        return {"crete": (0, yc - 18, 48), "bateau": (6, 612, 8)}
    return image


def espace(duree):
    """31 → 36,8 s : la baie en T vue de l'espace, et la bande claire où la forêt a été arrachée (1 unité = 1 km)."""
    m = Mat("noir", monde=True)
    m.t.links.new(m.n("Background", (0.002, 0.003, 0.008), 1.0), m.sortie.inputs[0])
    soleil((0.62, -0.35, -0.62), 4.6, (1.0, 0.93, 0.84), 0.01)
    soleil((-0.5, 0.5, -0.6), 0.35, (0.5, 0.7, 1.0), 0.5)
    n = 1150
    u = np.linspace(-1, 1, n)
    g = 60 * np.sign(u) * np.abs(u) ** 1.9                                 # détaillé au centre
    X, Y = np.meshgrid(g, g)
    w = lambda a, b, s: a + s * (fbm(X / 1.9 + b, Y / 1.9 - b, 5, int(b)) - .5) * 2
    seg = lambda ax, ay, bx, by: np.hypot(X - ax - (bx - ax) * (k := np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)), Y - ay - (by - ay) * k)
    # la baie : 11 km de long, 3 km de large, le haut du T fait 1,2 km de large (Gilbert à gauche, Crillon à droite)
    larg = 1.55 * np.clip(1.15 - np.abs((Y + 1.2) / 7.2) ** 2.6, 0.30, 1)
    baie = np.minimum(seg(0, -6.4, 0, 4.2) - larg, np.minimum(seg(-0.2, 4.6, -3.6, 6.2), seg(0.2, 4.6, 3.8, 5.6)) - 0.62)
    baie = np.where((np.abs(X) > 0.32) & (Y < -6.1) & (Y > -6.9), np.maximum(baie, 0.25 - np.abs(Y + 6.5)), baie)
    ile = np.hypot((X - 0.1) / 0.75, (Y - 0.1) / 0.45) - 1
    baie = np.maximum(baie, -ile * 0.5)
    cote = -(Y + 6.9 + 0.10 * X + 2.2 * (fbm(X / 9, 0 * X + 3, 6, 9) - .5) * 2)      # > 0 : l'océan
    mer = np.minimum(baie, -cote) + 0.34 * (fbm(X / 1.3, Y / 1.3, 6, 3) - .5) * 2
    terre = np.maximum(mer, 0)
    r = fbm(X / 5.5 + 2, Y / 5.5 + 8, 9, 21, crete=True)
    haut = np.clip((Y + 6) / 18, 0, 1)
    H = np.minimum(terre * 0.62, 1.0) * (0.25 + 1.0 * r) * (0.35 + 1.3 * haut) + 2.3 * SS(terre, 0.8, 9) * r ** 1.3 * haut
    H = np.where(mer > 0, H + 0.004, 0)
    R0 = 900.0                                                             # courbure accentuée de la Terre
    S = maillage("carte", np.stack([X, Y, H - (X ** 2 + Y ** 2) / 2 / R0], -1).reshape(-1, 3), grille(n, n), None, attrs=("terre", "alt", "cic"))
    trou = SS(seg(0, 5.6, 0, 5.7), 0, 1)
    lim = 0.10 + 0.10 * SS(Y, -5, 4) + 0.40 * np.exp(-((X + 1.0) ** 2 + (Y - 4.6) ** 2) / 0.35)  # 524 m sur l'éperon, 30 à 200 m ailleurs
    large = (0.16 + 0.42 * fbm(X / 1.1, Y / 1.1, 4, 77) ** 1.5 + 0.55 * np.exp(-((X + 1.0) ** 2 + (Y - 4.6) ** 2) / 0.6)) * (1 - 0.5 * SS(-Y, 3, 6.5))
    cic = SS(mer, 0.0, 0.02) * (1 - SS(baie + 0.10 * (fbm(X / .35, Y / .35, 4, 78) - .5) * 2, large * 0.8, large * 1.1)) * (Y > -7.2)
    bouge(S, terre=SS(mer, -0.02, 0.02), alt=H, cic=cic)
    m = Mat("carte")
    p = m.n("NewGeometry", sortie=0)
    A = texture("carte", tuile_bruit(1024, 1.2, 4, 41), tuile_bruit(1024, 1.7, 3, 42), tuile_bruit(1024, 0.8, 10, 43))
    a, b = m.tex(A, p, 1 / 7.0), m.tex(A, p, 1 / 1.7, None, .3, .6)
    al = m.math("ADD", m.attr("alt"), m.math("MULTIPLY", m.math("SUBTRACT", a[1], 0.5), 0.55))
    vert = m.melange(b[2], (0.010, 0.040, 0.018), (0.045, 0.095, 0.034))
    ro = m.melange(b[0], (0.10, 0.085, 0.075), (0.25, 0.21, 0.18))
    c = m.melange(m.plage(al, 0.55, 0.85), vert, ro)
    c = m.melange(m.plage(al, 1.0, 1.35), c, (0.86, 0.90, 0.96))
    c = m.melange(m.attr("cic"), c, m.melange(b[2], (0.42, 0.50, 0.20), (0.74, 0.70, 0.40)))
    lu = m.n("Value", sortie=None)
    lu.name = lu.label = "lueur"
    mer_c = m.melange(a[1], (0.004, 0.030, 0.070), (0.010, 0.070, 0.115))
    c = m.melange(m.attr("terre"), mer_c, c)
    em = m.math("MULTIPLY", m.attr("cic"), lu.outputs[0])
    n_ = m.n("Bump", Strength=0.5, Distance=0.05, Height=m.math("MULTIPLY", b[0], m.attr("terre")), sortie=0)
    ru = m.math("ADD", 0.22, m.math("MULTIPLY", m.attr("terre"), 0.65))
    air = m.plage(m.n("SeparateXYZ", p, sortie=2), -0.3, -4.0)
    sh = m.principe(c, ru, emission=(1.0, 0.46, 0.05), force=em, normale=n_)
    m.fin(m.n("MixShader", m.math("MULTIPLY", air, 0.85), sh, m.n("Emission", (0.10, 0.30, 0.62), 0.9)))
    S.data.materials.append(m.m)
    # nuages : nappe translucide au-dessus, trouée au-dessus de la baie
    k = Mat("nuages")
    q = k.tex(A, k.n("NewGeometry", sortie=0), 1 / 34, None, .15, .4)
    q2 = k.tex(A, k.n("NewGeometry", sortie=0), 1 / 9)
    d = k.math("ADD", k.math("MULTIPLY", q[1], 0.62), k.math("MULTIPLY", q2[1], 0.38))
    op = k.math("MULTIPLY", k.plage(d, 0.60, 0.84), k.attr("bord"))
    k.fin(k.n("MixShader", op, k.n("BsdfTransparent"), k.n("AddShader", k.n("BsdfDiffuse", (0.95, 0.96, 1.0)), k.n("Emission", (0.5, 0.6, 0.75), 0.18))))
    gg = np.linspace(-60, 60, 160)
    NX, NY = np.meshgrid(gg, gg)
    N = maillage("nuages", np.stack([NX, NY, 3.4 - (NX ** 2 + NY ** 2) / 2 / R0], -1).reshape(-1, 3), grille(160, 160), k.m, attrs=("bord",))
    bouge(N, bord=SS(np.hypot(NX, NY + 0), 7, 17))
    c_ = Camera(30, pres=0.02)
    v = lu.outputs[0]

    def image(t):
        q = t / duree
        z = 9.5 * (46 / 9.5) ** IOS(min(1, q * 1.02))                        # recul de plus en plus haut
        v.default_value = 1.5 * SS(t, 0.15, 0.6) * (0.62 + 0.38 * math.cos((t - 0.6) * 5.2)) * (1 - 0.75 * SS(t, 2.6, 3.4))
        N.location = (0.35 * t, 0, 0)
        c_.pose((MIX(2.2, 0.4, q), MIX(-9.0, -11, q), z), (0, MIX(1.8, 1.2, q), 0), 27, roulis=MIX(0.35, 0.0, IOS(q)))
        return {"cicatrice": (-1.0, 4.6, 0.5), "baie": (0, -1.5, 0), "bouche": (0, -6.6, 0)}
    return image


BRE = (0.012, 0.115, 0.145)


def ancre(duree):
    """Sous l'eau : on descend le long de la chaîne jusqu'à l'ancre, coincée entre deux rochers (mètres)."""
    from lituya_mer import Chaine
    m = Mat("fond", monde=True)
    m.t.links.new(m.n("Background", (0.010, 0.10, 0.13), 1.0), m.sortie.inputs[0])
    fo = (BRE, 15.0, 1.0)
    soleil((0.25, 0.3, -1), 3.2, (0.45, 0.95, 1.0), 0.05)
    lampe((-3.5, -5.0, -10.0), 1500, (0.45, 0.9, 1.0), 1.5)
    lampe((3.5, -3.0, -13.0), 700, (1.0, 0.62, 0.30), 0.8)
    # surface vue du dessous
    s = Mat("dessous")
    A = texture("caust", tuile_dentelle(1024, 16, 0.05, 2), tuile_bruit(1024, 1.7, 3, 5), tuile_dentelle(1024, 34, 0.04, 7))
    P = s.n("NewGeometry", sortie=0)
    dep = s.n("Value", sortie=None)
    mv = s.n("VectorMath", P, s.n("CombineXYZ", dep.outputs[0], s.math("MULTIPLY", dep.outputs[0], 0.6), 0.0), props={"operation": "ADD"})
    a, b = s.tex(A, mv, 1 / 14.0), s.tex(A, P, 1 / 19.0, None, .4, .2)
    lum = s.math("MULTIPLY", s.math("SUBTRACT", 1.0, s.plage(a[0], 0.0, 0.35)), s.math("SUBTRACT", 1.0, s.plage(b[2], 0.0, 0.5)))
    s.fin(s.n("Emission", s.melange(lum, (0.05, 0.36, 0.42), (0.85, 1.0, 0.95)), s.math("ADD", 0.7, s.math("MULTIPLY", lum, 2.6))), (BRE, 22.0, 1.0))
    maillage("surface", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], s.m)
    # fond et rochers
    k = Mat("roche")
    c1 = k.tex(A, k.n("NewGeometry", sortie=0), 1 / 5.0)
    ca = k.tex(A, k.n("NewGeometry", sortie=0), 1 / 4.0, None, .2, .1)
    cz = k.math("SUBTRACT", 1.0, k.plage(ca[0], 0.0, 0.22))
    nz = k.n("SeparateXYZ", k.n("NewGeometry", sortie=1), sortie=2)
    k.fin(k.principe(k.melange(c1[1], (0.05, 0.06, 0.055), (0.30, 0.29, 0.23)), 0.9, emission=(0.35, 0.9, 0.95), force=k.math("MULTIPLY", k.math("MULTIPLY", cz, k.plage(nz, 0.2, 0.9)), 0.32),
          normale=k.n("Bump", Strength=0.9, Distance=0.25, Height=c1[1], sortie=0)), fo)
    gx, gy = np.meshgrid(np.linspace(-30, 30, 260), np.linspace(-14, 46, 260))
    fz = -15.4 + 1.5 * (fbm(gx / 6, gy / 6, 6, 4) - .5) * 2
    maillage("sol", np.stack([gx, gy, fz], -1).reshape(-1, 3), grille(260, 260), k.m)
    r = np.random.default_rng(6)

    def rocher(p, e, g):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1)
        o = bpy.context.object
        co = np.array([v.co for v in o.data.vertices])
        f = 0.62 + 0.75 * fbm(co[:, 0] * 1.5 + g, co[:, 1] * 1.5 + co[:, 2] * 1.9, 5, g)
        bouge(o, co * f[:, None] * e)
        o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        o.data.materials.append(k.m)
        o.location = p
    rocher((-1.95, 0.4, -14.9), np.array([1.9, 1.8, 1.7]), 3)
    rocher((1.75, 0.2, -15.0), np.array([1.7, 1.7, 1.55]), 7)
    rocher((0.2, 2.9, -15.0), np.array([2.6, 1.5, 1.9]), 9)
    for i in range(16):
        rocher((r.uniform(-14, 14), r.uniform(4, 26), -15.4), r.uniform(0.8, 3.4) * np.array([1, 1, .8]), 20 + i)
    # ancre
    ac = uni("ancre", (0.30, 0.16, 0.10), 0.55, 0.6, brume=fo)
    e = lier(bpy.data.objects.new("ancre", None))
    L = [tube([(0, 0, 0), (0, 0, 1.2), (0, 0, 2.3)], [.13, .11, .10], ac, cotes=14), tube([(-0.75, 0, 2.0), (0, 0, 2.0), (0.75, 0, 2.0)], .06, ac, cotes=12)]
    an = np.linspace(-1.15, 1.15, 25)
    L.append(tube(np.stack([1.15 * np.sin(an), 0 * an, 1.15 - 1.25 * np.cos(an)], 1), 0.13 - 0.03 * np.abs(an), ac, cotes=14))
    for cc in (-1, 1):
        x, z = cc * 1.05, 0.66
        L.append(maillage("patte", [(x - cc * .28, -.26, z - .10), (x - cc * .28, .26, z - .10), (x + cc * .10, 0, z + .42), (x + cc * .06, 0, z - .16)], [(0, 1, 2), (0, 3, 2), (1, 3, 2), (0, 1, 3)], ac, lisse=False))
    an = np.linspace(0, 6.6, 24)
    L.append(tube(np.stack([.16 * np.cos(an), 0 * an, 2.42 + .16 * np.sin(an)], 1), .035, ac, cotes=10))
    for o in L:
        o.parent = e
    ch = Chaine(56, 0.34, uni("acier", (0.40, 0.33, 0.27), 0.42, 0.7, brume=fo))
    # coque vue du dessous
    b = Bateau()
    for o in b.r.children:
        if o.type == "LIGHT":
            o.hide_render = True
    # rayons de lumière et particules
    ry = Mat("rayon")
    z = ry.n("SeparateXYZ", ry.n("NewGeometry", sortie=0), sortie=2)
    f = ry.math("MULTIPLY", ry.plage(z, -15.0, -0.5), ry.math("POWER", ry.math("SUBTRACT", 1.0, ry.n("LayerWeight", 0.4, sortie=1)), 1.6))
    ry.fin(ry.n("AddShader", ry.n("BsdfTransparent"), ry.n("Emission", (0.25, 0.80, 0.85), ry.math("MULTIPLY", f, 0.16))))
    R = [tube([(x, y, 0.5), (x - 1.5, y - 1.0, -8), (x - 3.0, y - 2.0, -17)], [w, w * 1.6, w * 2.3], ry.m, cotes=24) for x, y, w in ((-3, 5, .5), (2.5, 7, .7), (6, 4, .4), (-7, 9, .9), (0.5, 11, .6))]
    pa = Points("particules", 2600, uni("part", (0.6, 0.95, 0.95), 0.5, emission=0.7))
    pp = np.stack([r.uniform(-9, 9, 2600), r.uniform(-9, 14, 2600), r.uniform(-16, 0, 2600)], 1)
    pr = r.lognormal(-5.0, 0.5, 2600)
    va = Points("vase", 260, bouffee("vase", (0.22, 0.42, 0.40), 0.13, 1.5, 0.9))
    vv, vk = r.normal(0, 1, (260, 3)), r.random(260)
    c = Camera(26)

    def image(t):
        k_ = t / duree
        choc = lambda q: np.exp(-max(0, t - q) * 5) * (t >= q)
        ti = sum(choc(q) for q in (0.95, 1.38))                               # deux à-coups : ça ne vient pas
        dep.outputs[0].default_value = t * 0.8
        e.location = (0.02 * ti * math.sin(t * 60), 0, -15.35 + 0.05 * ti)
        e.rotation_euler = (0.18, 0.10 + 0.03 * ti * math.sin(t * 45), 0.15)
        bpy.context.view_layer.update()
        a = np.array(e.matrix_world @ Vector((0, 0, 2.58)))
        h = np.array([1.2, 5.2, -0.4])
        mou = 1.1 * (1 - SS(t, 0.75, 0.95))                                    # la chaîne se tend d'un coup
        D = np.linalg.norm(h - a)
        ch.pose(lambda s: a + (h - a) * s / D + np.array([0.6 * mou, -0.5 * mou, -mou]) * math.sin(np.pi * np.clip(s / D, 0, 1)) + 0.03 * ti * np.array([math.sin(t * 90 + s), 0, 0]))
        b.pose((1.2, 0.0, 0.35), 0.0, 0.04 * math.sin(t * 2), 0.04)
        pa.pose(pp + np.stack([0.15 * np.sin(t + pp[:, 1]), 0 * pr, 0.1 * np.sin(t * .7 + pp[:, 0])], 1), pr)
        d = max(0, t - 0.95)
        va.pose(np.array([0, -0.3, -14.9]) + vv * [0.9, 0.5, 0.25] * (0.6 + 1.6 * d), 0.25 + 0.55 * d * (0.5 + vk), op=(d > 0) * np.exp(-d * 0.7) * 0.8 * np.ones(260))
        u = IOS(LI(t, 0, 1.0))
        c.pose((MIX(3.4, 1.7, u), MIX(-3.2, -5.4, u), MIX(-3.0, -13.0, u)), (MIX(0.7, 0.05, u), MIX(3.0, 0, u), MIX(-4.2, -14.0, u)), MIX(20, 27, u), tremble=0.15 + 0.8 * ti, t=t)
        return {"ancre": (0, 0, -14.6)}
    return image


SCENES = {"seisme": seisme, "gifle": gifle, "course": course, "espace": espace, "ancre": ancre}
