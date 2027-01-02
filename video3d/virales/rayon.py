"""Le gratte-ciel qui a fait fondre une voiture (Londres, 2013). Jouets ; fil rouge : le monsieur au parapluie rouge et le pigeon à lunettes de soleil."""
from decor import *
from arret import famille, fusion, lit_co, mat4, maille_libre, brut, Copies, chapeau, tasse

MENTHE, BRIQUE, OR_, ROUGE, PRUNE = (.03, .62, .52), (.52, .13, .06), (1.0, .62, .13), (.86, .02, .025), (.20, .05, .34)


# ------------------------------------------------------------------ lumière et ciel
def jour(expo=.42, nuages=.28, force=1.15, sol_=4.4, zenith=(.03, .24, .70), horizon=(.50, .80, 1.0), defile=0.0, contre=1.2, diffus=1):
    """Plein soleil : il est derrière la caméra (au sud), la tour est au nord."""
    rendu(expo, diffus=diffus)
    k = ciel(sol=(-.35, -.75, .6), zenith=zenith, horizon=horizon, bas=(.42, .40, .40), nuages=nuages, ech=.8, force=force, defile=defile)
    a = soleil((.42, .62, -.66), sol_, (1, .93, .80), .02)
    b = soleil((-.7, -.35, -.35), contre, (.62, .78, 1), .4)
    return k, a, b


class Sprite:
    """Lueur ronde tournée vers la caméra (k = taille)."""

    def __init__(self, r, coul, force, puiss=2.2, croix=0.0, nom="lueur"):
        n = 56
        a, k = np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, 1, 18)
        m = np.ones(n + 1) if not croix else 1 + croix * (np.abs(np.cos(2 * a)) ** 14 + .45 * np.abs(np.sin(2 * a)) ** 14)
        co = np.stack([r * k[:, None] * np.cos(a) * m, r * k[:, None] * np.sin(a) * m, np.zeros((18, n + 1))], -1)
        self.o = maillage(nom, co.reshape(-1, 3), grille(n + 1, 18), brille(nom + str(round(r, 2)), coul, force, "op"), attrs=("op",))
        self.f = np.repeat((1 - k) ** puiss, n + 1)
        self.o.visible_shadow = self.o.visible_glossy = self.o.visible_diffuse = False

    def pose(self, p, c, op=1.0, k=1.0, tour=0.0, avance=0.0):
        v = Vector(c.o.location) - Vector([float(x) for x in p])
        R = v.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(tour, 3, "Z")
        self.o.matrix_world = mat4(np.array(p, float) + np.array(v.normalized()) * avance, R, max(k, 1e-4))
        bouge(self.o, op=self.f * op)


# ------------------------------------------------------------------ la tour
def grue(h=4.0, fl=5.0):
    """Grue de chantier jaune, pied en z = 0."""
    j = uni("grue", (1.0, .60, .02), .4, Coat_Weight=.4)
    L, e = [], .17
    for x in (-e, e):
        for y in (-e, e):
            L.append(tube([(x, y, 0), (x, y, h)], .035, j, cotes=5))
    n = int(h / .45)
    for i in range(n):
        z, s = i * h / n, 1 if i % 2 else -1
        for y in (-e, e):
            L.append(tube([(-e * s, y, z), (e * s, y, z + h / n)], .022, j, cotes=4))
        for x in (-e, e):
            L.append(tube([(x, -e * s, z), (x, e * s, z + h / n)], .022, j, cotes=4))
    f = [boite((0, 0, h + .18), (.62, .62, .36), j)]
    for y in (-.13, .13):
        f.append(tube([(-1.7, y, h + .42), (fl, y, h + .42)], .035, j, cotes=5))
    f.append(tube([(-1.7, 0, h + .74), (fl * .96, 0, h + .74)], .035, j, cotes=5))
    m = int((fl + 1.7) / .45)
    for i in range(m):
        x = -1.7 + i * (fl + 1.7) / m
        for y in (-.13, .13):
            f.append(tube([(x, y, h + .42), (x + .22, 0, h + .74), (x + .45, y, h + .42)], .018, j, cotes=4))
    f += [tube([(0, 0, h + .4), (0, 0, h + 1.5)], .05, j, cotes=6), tube([(0, 0, h + 1.5), (fl * .8, 0, h + .74)], .016, j, cotes=4), tube([(0, 0, h + 1.5), (-1.6, 0, h + .74)], .016, j, cotes=4),
          boite((-1.45, 0, h + .25), (.6, .36, .42), uni("contrep", (.45, .45, .47), .8)), boite((.15, -.36, h + .22), (.34, .28, .40), uni("cabine_g", (.05, .25, .40), .1, Coat_Weight=1))]
    a, b = fusion(L, "mat_g", lisse=False), fusion(f, "fleche_g", lisse=False)
    return a, b


class Gratte:
    """Tour plus large en haut, façade sud creuse (vers −y). pose par self.e (objet vide). F(u, v) : point de la façade, u −1..1, v 0..1."""

    def __init__(self, H=16.0, W=3.9, nz=30, nx=15, chantier=True, lames=True, creux=2.9, verre_=(.16, .44, .66), g=3, prof=3.4):
        self.H, self.W, self.nz, self.nx, self.creux, self.prof = H, W, nz, nx, creux, prof
        self.e = lier(bpy.data.objects.new("gratte", None))
        r = np.random.default_rng(g)
        # vitres
        m = Mat("vitres")
        k, ho = m.attr("ton"), m.attr("chaud")
        c = m.melange(k, tuple(x * .62 for x in verre_), tuple(min(1, x * 1.25 + .05) for x in verre_))
        m.fin(m.principe(c, .07, .72, emission=m.melange(ho, (1, .50, .08), (1, .86, .50)), force=m.math("MULTIPLY", ho, 7.0), Coat_Weight=.6))
        q, t_, self.pv = [], [], []
        e = .955
        for j in range(nz):
            for i in range(nx):
                if chantier and j >= nz - 4 and r.random() < (.16, .34, .55, .80)[j - nz + 4]:
                    continue                                                  # vitres pas encore posées
                u0, u1, v0, v1 = (2 * (i + .5 - e / 2) / nx - 1, 2 * (i + .5 + e / 2) / nx - 1, (j + .07) / nz, (j + .93) / nz)
                q.append([self.F(u0, v0), self.F(u1, v0), self.F(u1, v1), self.F(u0, v1)])
                q[-1] = np.array(q[-1]) + np.array([0, 1, 0]) * r.normal(0, .012, (4, 1))
                t_.append(r.random())
                self.pv.append((2 * (i + .5) / nx - 1, (j + .5) / nz))
        self.pv, n = np.array(self.pv), len(q)
        self.v = maillage("vitres", np.array(q).reshape(-1, 3), np.arange(4 * n).reshape(n, 4), m.m, lisse=False, attrs=("ton", "chaud"))
        bouge(self.v, ton=np.repeat(t_, 4), chaud=np.zeros(4 * n))
        # ossature : dalles et montants, un peu en retrait
        bl, be, ob = uni("montant", (.88, .91, .94), .35, .1), uni("dalle_t", (.58, .56, .53), .85), uni("fond_t", (.035, .05, .07), .6)
        L = []
        nu, nv = 24, 40
        U, Vv = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv))
        L.append(maillage("fond_t", np.array([self.F(a, b) + V(0, .45, 0) for a, b in zip(U.ravel(), Vv.ravel())]), grille(nu, nv), ob))
        for j in range(nz + 1):
            u = np.linspace(-1, 1, 14)
            P = np.array([self.F(a, j / nz) for a in u])
            h = .035
            co = np.concatenate([P + [0, -.02, -h], P + [0, -.02, h], P + [0, .5, h], P + [0, .5, -h]])
            L.append(maillage("dalle", co, grille(14, 4), be if j > nz - 5 else bl, lisse=False))
        for i in range(nx + 1):
            P = np.array([self.F(2 * i / nx - 1, b) for b in np.linspace(0, 1, 22)])
            d = .022
            co = np.concatenate([P + [-d, .02, 0], P + [-d, -.10, 0], P + [d, -.10, 0], P + [d, .02, 0]])
            L.append(maillage("montant", co, grille(22, 4), bl, lisse=False))
        # flancs, dos et toit arrondi
        mf = Mat("flanc")
        z = mf.n("SeparateXYZ", pos(mf, 1, True), sortie=2)
        s = mf.math("FRACT", mf.math("MULTIPLY", z, nz / H))
        mf.fin(mf.principe(mf.melange(mf.plage(s, .42, .50), (.10, .24, .34), (.86, .89, .92)), mf.plage(s, .42, .50, .12, .5), .1))
        b = np.linspace(0, 1, 30)
        for sgn in (-1, 1):
            A = np.array([self.F(sgn, x) for x in b])
            B = np.array([self.D(sgn, x) for x in b])
            w = np.linspace(0, 1, 8)[:, None, None]
            C = A[None] * (1 - w) + B[None] * w + np.sin(np.pi * w) * .25 * np.array([sgn, 0, 0])
            L.append(maillage("flanc", C.reshape(-1, 3), grille(30, 8), mf.m))
        u = np.linspace(-1, 1, 20)
        A, B = np.array([self.F(x, 1) for x in u]), np.array([self.D(x, 1) for x in u])
        w = np.linspace(0, 1, 16)[:, None, None]
        C = A[None] * (1 - w) + B[None] * w + np.array([0, 0, 1.0]) * (.15 + 1.25 * np.sin(np.pi * (.12 + .76 * w)) * (1 - .25 * u[None, :, None] ** 2) - .45)
        L.append(maillage("toit_t", C.reshape(-1, 3), grille(20, 16), uni("toit_t", (.80, .84, .88), .35, .2)))
        for i in range(0, 20, 2):                                             # arceaux du toit
            L.append(tube(C[:, i] + [0, 0, .04], .05, bl, cotes=6))
        C = np.stack([np.array([self.D(a, x) for a in u]) for x in (0, .5, 1)])
        L.append(maillage("dos", C.reshape(-1, 3), grille(20, 3), mf.m))
        if chantier:
            fi = uni("filet_o", (1.0, .30, .02), .8)
            for j in range(nz - 3, nz):
                u = np.linspace(-.98, .98, 14)
                P = np.array([self.F(a, (j + .12) / nz) for a in u]) + [0, .30, 0]
                L.append(maillage("garde", np.concatenate([P, P + [0, 0, .20]]), grille(14, 2), fi, lisse=False))
            # monte-charge de chantier sur le côté
            x = self.w(.0) + .8
            for dx in (0, .34):
                L.append(tube([(x + dx, .4, 0), (x + dx + .35, .2, H * .92)], .045, uni("echaf", (.95, .55, .03), .5), cotes=5))
            for j in range(34):
                f = j / 34
                L.append(tube([(x + .35 * f, .4 - .2 * f, H * .92 * f), (x + .34 + .35 * f, .4 - .2 * f, H * .92 * (f + .02))], .025, uni("echaf", (.95, .55, .03), .5), cotes=4))
        self.os = fusion([o for o in L if True], "ossature", lisse=False)
        for o in (self.v, self.os):
            o.parent = self.e
        self.fl = None
        if chantier:
            a, self.fl = grue(3.4, 5.2)
            for o in (a, self.fl):
                o.parent, o.location = self.e, (-1.2, 1.6, H + .3)
        self.la = None
        if lames:
            self._lames()

    def w(self, v):
        return self.W * (.80 + .34 * v ** 1.35)

    def F(self, u, v):
        return V(self.w(v) * u, -self.creux * ((v - .30) ** 2 / .49) - .85 * u * u * (.4 + .6 * v), self.H * v)

    def D(self, u, v):
        return V(self.w(v) * u * .92, self.prof + .6 * v, self.H * v)

    def _lames(self, n=14):
        """Une lame d'ombre en métal par étage."""
        m = metal("lame", (.93, .94, .96), .26, 0, .1)
        B, f = [], []
        u = np.linspace(-1.02, 1.02, n)
        J = np.arange(2, self.nz)
        for q, j in enumerate(J):
            P = np.array([self.F(a, j / self.nz) for a in u])
            B.append(np.concatenate([P + [0, -.02, .02], P + [0, -.50, .10], P + [0, -.50, .16], P + [0, -.02, .08], P + [0, -.02, .02]]))
            f.append(grille(n, 5) + 5 * n * q)
        self.lB, self.lJ = np.array(B), J
        self.la = maillage("lames", self.lB.reshape(-1, 3), np.concatenate(f), m, lisse=False)
        self.la.parent = self.e

    def lames(self, k, depl=(0, -2.5, 0)):
        """k : présence de chaque lame (0..1, scalaire ou tableau par lame, de bas en haut)."""
        k = np.broadcast_to(np.asarray(k, float), (len(self.lJ),))[:, None, None]
        c = self.lB.mean(1, keepdims=True)
        bouge(self.la, (self.lB + (1 - k) * np.array(depl)) if False else (c + (self.lB - c) * np.clip(k * 1.5, 1e-4, 1) + (1 - np.clip(k, 0, 1.3)) * np.array(depl)))
        self.la.hide_render = bool(np.max(k) < .01)

    def chaud(self, k):
        """k(u, v) → 0..1 : éblouissement des vitres."""
        bouge(self.v, chaud=np.repeat(np.clip(k(self.pv[:, 0], self.pv[:, 1]), 0, 1), 4))

    def pose(self, p=(0, 20, 0), R=None, k=1.0):
        self.e.matrix_world = mat4(p, R, k)
        self.M = self.e.matrix_world.copy()

    def monde(self, u, v):
        return np.array(self.M @ Vector(self.F(u, v)))


class Rayon:
    """Le rayon : un voile doré et des traits, de la façade jusqu'au point chaud."""

    def __init__(self, T, n=34, g=2, force=1.0, coul=(1, .66, .16), lampe_=True, u=.80, v=(.20, .95), ech=1.0):
        r = np.random.default_rng(g)
        self.T, self.n = T, n
        self.k = np.stack([r.uniform(-u, u, n), r.uniform(*v, n)], 1)
        m = Mat("voile")
        f = m.math("SUBTRACT", 1.0, m.n("LayerWeight", .5, sortie=1))
        a = m.math("MULTIPLY", m.math("POWER", f, 1.5), m.attr("op"), borne=True)
        m.fin(m.n("MixShader", a, m.n("BsdfTransparent"), m.n("Emission", coul, 1.7 * force)))
        self.nc, self.ns = 48, 26
        self.voile = maillage("voile", np.zeros((self.nc * self.ns, 3)), np.array([(i * self.nc + j, i * self.nc + (j + 1) % self.nc, (i + 1) * self.nc + (j + 1) % self.nc, (i + 1) * self.nc + j) for i in range(self.ns - 1) for j in range(self.nc)]), m.m, attrs=("op",))
        a = np.linspace(0, 2 * np.pi, self.nc, endpoint=False)
        self.a = a
        self.su = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6 * u
        self.sv = (v[0] + v[1]) / 2 + np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6 * (v[1] - v[0]) / 2
        self.tr = maillage("traits", np.zeros((n * 8 * 4, 3)), np.array([(q * 32 + i * 4 + j, q * 32 + i * 4 + (j + 1) % 4, q * 32 + (i + 1) * 4 + (j + 1) % 4, q * 32 + (i + 1) * 4 + j) for q in range(n) for i in range(7) for j in range(4)]), brille("trait", (1, .80, .38), 2.6 * force, "op"), attrs=("op",))
        self.ph = r.random(n)
        self.ech = ech
        self.h = [maillage("tache", *self._disque(1.0), brille("tache", (1, .74, .26), 4.5, "op"), attrs=("op",)), maillage("tache2", *self._disque(1.0), brille("tache2", (1, .46, .06), 2.0, "op"), attrs=("op",))]
        for o in (self.voile, self.tr, *self.h):
            o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        self.l = None
        if lampe_:
            self.l = lampe((0, 10, 10), 1, (1, .66, .26), .5, "SPOT", cible=(0, 0, 0))
            self.l.data.spot_blend = .8

    def _disque(self, r, n=48, k=12):
        a, s = np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, 1, k)
        self.fd = np.repeat(s, n + 1)
        return np.stack([r * s[:, None] * np.cos(a), r * s[:, None] * np.sin(a), 0 * s[:, None] * a], -1).reshape(-1, 3), grille(n + 1, k)

    def pose(self, p, t, op=1.0, r=.75, tache=1.0, force=7.0, sol_=None, z=.05, traits=1.0):
        """p : point chaud ; r : rayon de la tache ; force : éclairement du point chaud."""
        T, p = self.T, np.asarray(p, float)
        A = np.array([T.monde(a, b) for a, b in zip(self.su, self.sv)])
        d = A.mean(0) - p
        d /= np.linalg.norm(d)
        x = np.cross(d, [0, 0, 1.0])
        x /= np.linalg.norm(x)
        y = np.cross(x, d)
        B = p + r * .8 * (np.cos(self.a)[:, None] * -x + np.sin(self.a)[:, None] * y)
        s = np.linspace(0, 1, self.ns)[:, None, None]
        fa = .75 + .25 * np.sin(self.a * 5 + t * 1.5) * np.sin(self.a * 3 - t)
        bouge(self.voile, (A[None] * (1 - s) + B[None] * s).reshape(-1, 3), op=(op * (.07 + .40 * s[:, :, 0] ** 2.0) * fa[None]).ravel())
        C = np.array([T.monde(a, b) for a, b in self.k])
        q = np.linspace(0, 1, 8)[None, :, None]
        e = p + (np.stack([np.cos(self.ph * 40), np.sin(self.ph * 40), 0 * self.ph], 1) * (self.ph[:, None] * r * .6))
        M = C[:, None] * (1 - q) + e[:, None] * q
        w = (.030 * (1 - .45 * q) * self.ech)[..., None]
        k = np.stack([np.array([1, 0, 0]), np.array([0, 0, 1.0]), np.array([-1, 0, 0]), np.array([0, 0, -1.0])])[None, None]
        oq = (.25 + .55 * (.5 + .5 * np.sin(t * 3 + self.ph * 20)))[:, None] * (.25 + .75 * q[0, :, 0])[None]
        bouge(self.tr, (M[:, :, None] + w * k).reshape(-1, 3), op=np.repeat((op * traits * oq).ravel(), 4))
        so = p if sol_ is None else np.asarray(sol_, float)
        vi = 1 + .05 * math.sin(t * 17)
        for o, kk, f in zip(self.h, (1.15, 2.1), ((1 - self.fd ** 2) ** 1.6, .75 * (1 - self.fd) ** 1.6)):
            o.location, o.scale = (so[0], so[1], z), (r * kk * vi * 1.15, r * kk * vi, 1)
            bouge(o, op=f * op * tache * .85)
        if self.l:
            a = T.monde(0, .62)
            D = np.linalg.norm(a - p)
            self.l.location = a
            self.l.rotation_mode = "QUATERNION"
            self.l.rotation_quaternion = Vector(p - a).to_track_quat("-Z", "Y")
            self.l.data.spot_size = 2 * math.atan(r * 2.3 / D)
            self.l.data.energy = force * op * 39.5 * D * D


# ------------------------------------------------------------------ les rues de Londres
def mat_brique(nom, c1, c2=None, ech=5.5):
    m = Mat(nom)
    p = m.n("SeparateXYZ", pos(m, 1, True), sortie=None).outputs
    u = m.n("CombineXYZ", m.math("ADD", p[0], p[1]), p[2], 0.0)
    b = m.n("TexBrick", Vector=u, Color1=(*c1, 1), Color2=(*(c2 or tuple(x * .72 for x in c1)), 1), Mortar=(*tuple(min(1, x * .55 + .24) for x in c1), 1), Scale=ech, sortie=None)
    b.inputs["Mortar Size"].default_value = .014
    b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value = .62, .24
    g = m.bruit(pos(m), .9, 4)
    return m.fin(m.principe(m.melange(m.plage(g, .3, .75, 0, .45), b.outputs[0], tuple(x * .55 for x in c1), "MIX"), .85, normale=relief_(m, b.outputs[1], -.25, .02)))


def maison_l(w=3.3, et=3, br=BRIQUE, porte=(.02, .16, .42), nom="maison_l", g=1):
    """Maison de ville anglaise (façade vers −y, pied en z = 0, x centré)."""
    h1, h = 1.55, 1.30
    H = h1 + et * h
    mb, bl, vi = mat_brique("brique" + nom, br), uni("blanc_m", (.90, .88, .82), .55), uni("carreau_m", (.04, .11, .17), .05, .45, Coat_Weight=1)
    no, ar = uni("grille_m", (.012, .014, .02), .35, .3), peinture("ardoise", (.14, .15, .20), .5)
    rd = uni("stuc", (.86, .82, .74), .7)
    L = [boite((0, 1.5, H / 2 + .1), (w, 3.0, H - .2), mb), boite((0, 1.46, h1 / 2), (w + .01, 3.0, h1), rd), boite((0, -.10, h1), (w, .24, .12), bl), boite((0, -.12, H), (w, .34, .18), bl), boite((0, -.05, H + .25), (w, .14, .36), bl)]
    for e in range(et):
        z = h1 + e * h + h * .54
        for x in (-w * .28, w * .28) if w < 3.6 else (-w * .33, 0, w * .33):
            a, b = .36, (.48, .42, .36)[min(e, 2)]
            L += [boite((x, -.02, z), (2 * a + .16, .10, 2 * b + .16), bl), boite((x, -.075, z), (2 * a, .03, 2 * b), vi), boite((x, -.10, z), (2 * a, .035, .05), bl), boite((x, -.10, z), (.035, .035, 2 * b), bl), boite((x, -.12, z - b - .10), (2 * a + .30, .22, .07), bl)]
            if e == 0:
                L.append(boite((x, -.14, z + b + .16), (2 * a + .26, .26, .07), bl))
            if (e * 7 + g + int(x * 3)) % 3 == 0:                              # jardinière fleurie
                L.append(boite((x, -.24, z - b - .02), (2 * a, .16, .12), uni("jard", (.10, .05, .03), .8)))
                for q in range(7):
                    L.append(sphere((x - a * .85 + q * a * .28, -.27, z - b + .08 + .03 * (q % 2)), .075, uni(("fleur_r", "fleur_j", "feuille_m")[q % 3], ((.95, .05, .20), (1, .65, .03), (.06, .34, .06))[q % 3], .7), s=8))
    s = 1 if g % 2 else -1
    L += [boite((s * w * .27, -.10, .72), (.86, .16, 1.34), bl), boite((s * w * .27, -.17, .66), (.64, .06, 1.20), uni("porte" + nom, porte, .2, Coat_Weight=.8), biseau=.01), boite((s * w * .27, -.34, .06), (1.0, .5, .12), rd), sphere((s * w * .27 + .22, -.23, .66), .035, uni("poignee_m", (.95, .65, .2), .2, 1), s=10),
          boite((-s * w * .22, -.04, .86), (1.15, .10, .92), bl), boite((-s * w * .22, -.09, .86), (1.0, .04, .78), vi), boite((-s * w * .22, -.11, .86), (.04, .04, .78), bl)]
    for i in range(int(w / .17)):
        x = -w / 2 + .08 + i * .17
        if abs(x - s * w * .27) > .55:
            L.append(tube([(x, -.72, 0), (x, -.72, .62)], .016, no, cotes=5))
    for a, b in ((-w / 2, s * w * .27 - .55), (s * w * .27 + .55, w / 2)):
        if b - a > .1:
            L.append(boite(((a + b) / 2, -.72, .56), (b - a, .04, .04), no))
    L.append(maillage("toit_m", [(-w / 2, -.02, H + .1), (w / 2, -.02, H + .1), (w / 2, 1.5, H + 1.0), (-w / 2, 1.5, H + 1.0), (-w / 2, 3, H + .1), (w / 2, 3, H + .1)], [(0, 1, 2, 3), (3, 2, 5, 4)], ar, lisse=False))
    L.append(boite((-s * w * .42, 1.5, H + 1.0), (.42, .95, 1.1), mb))
    L.append(boite((-s * w * .42, 1.5, H + 1.56), (.52, 1.05, .10), rd))
    for q in (-.3, 0, .3):
        o = revolution([(.06, 0), (.09, 0), (.07, .34), (.05, .34)], uni("pot_m", (.80, .32, .14), .7), cotes=10)
        o.location = (-s * w * .42, 1.5 + q, H + 1.6)
        L.append(o)
    return fusion(L, nom, lisse=False), H


_MA = [dict(w=3.3, et=3, br=(.50, .12, .055), porte=(.02, .14, .40), g=1), dict(w=3.3, et=2, br=(.66, .36, .16), porte=(.70, .02, .03), g=2), dict(w=3.3, et=3, br=(.40, .16, .11), porte=(.90, .55, .03), g=3), dict(w=3.3, et=4, br=(.60, .20, .10), porte=(.02, .30, .16), g=4)]


class Maisons:
    def __init__(self, P):
        """P : liste (n° de modèle, x, y, lacet en degrés)."""
        self.m, self.L = {}, []
        for i, x, y, a in P:
            if i not in self.m:
                self.m[i] = maison_l(nom=f"ml{i}", **_MA[i])
                o = self.m[i][0]
            else:
                o = lier(bpy.data.objects.new("ml", self.m[i][0].data))
            o.matrix_world = mat4((x, y, 0), rot(0, 0, a))
            self.L.append(o)


def dalles(nom="dalles", coul=(.60, .57, .52), t=.95):
    m = Mat(nom)
    p = m.n("SeparateXYZ", pos(m), sortie=None).outputs
    b = m.n("TexBrick", Vector=m.n("CombineXYZ", p[0], p[1], 0.0), Color1=(*coul, 1), Color2=(*tuple(x * .84 for x in coul), 1), Mortar=(*tuple(x * .45 for x in coul), 1), Scale=1.0, sortie=None)
    b.inputs["Mortar Size"].default_value, b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value = .012, t, t * .7
    g = m.bruit(pos(m), 1.3, 6, .65)
    mo = m.attr("mouille")
    c = m.melange(m.math("MULTIPLY", m.plage(g, .45, .8), .35), b.outputs[0], tuple(x * .5 for x in coul))
    return m.fin(m.principe(m.melange(mo, c, tuple(x * .32 for x in coul)), m.math("SUBTRACT", .8, m.math("MULTIPLY", mo, m.plage(g, .30, .62, .74, .45))), normale=relief_(m, m.math("ADD", b.outputs[1], m.math("MULTIPLY", g, -.3)), -.3, .02)))


def bitume(nom="bitume"):
    m = Mat(nom)
    g, f = m.bruit(pos(m), .6, 6, .62), m.bruit(pos(m), 28, 3, .7)
    mo = m.attr("mouille")
    c = m.melange(m.plage(g, .3, .75), (.085, .09, .11), (.16, .165, .185))
    return m.fin(m.principe(m.melange(mo, c, (.03, .035, .05)), m.math("SUBTRACT", .85, m.math("MULTIPLY", mo, m.plage(g, .30, .60, .82, .50))), normale=relief_(m, f, m.math("SUBTRACT", .25, m.math("MULTIPLY", mo, .22)), .02)))


def plat(x0, x1, y0, y1, z, mat):
    o = maillage("plat", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat, lisse=False, attrs=("mouille",))
    return o


def reverbere():
    f = uni("fonte_l", (.015, .02, .025), .35, .4)
    return fusion([revolution([(0, 0), (.16, 0), (.16, .10), (.09, .20), (.07, .55), (.045, .65), (.04, 2.9), (.09, 2.95), (.05, 3.05), (0, 3.05)], f, cotes=14), revolution([(.08, 3.05), (.17, 3.40), (.15, 3.42), (0, 3.06)], uni("verre_l", (1, .92, .72), .15, emission=.5), cotes=6), revolution([(.19, 3.40), (.06, 3.56), (.03, 3.70), (0, 3.72)], f, cotes=6), tube([(-.28, 0, 2.78), (.28, 0, 2.78)], .022, f, cotes=6)], "reverbere")


def cabine():
    """Cabine téléphonique rouge (sans inscription)."""
    r, v, b = uni("rouge_c", ROUGE, .25, Coat_Weight=.7), uni("vitre_c", (.18, .30, .36), .04, .3, Coat_Weight=1), uni("blanc_c", (.95, .93, .86), .4, emission=.3)
    L = [boite((0, 0, .09), (1.0, 1.0, .18), r, biseau=.02), boite((0, 0, 1.2), (.80, .80, 2.2), v), boite((0, 0, 2.38), (1.0, 1.0, .34), r, biseau=.03)]
    for x in (-.43, .43):
        for y in (-.43, .43):
            L.append(boite((x, y, 1.2), (.14, .14, 2.3), r, biseau=.02))
    for a in range(4):
        R = rot(0, 0, 90 * a)
        for z in [.42 + .235 * i for i in range(8)]:
            o = boite((0, 0, 0), (.74, .03, .035), r)
            o.matrix_world = mat4(np.array(R @ Vector((0, -.415, z))), R)
            L.append(o)
        for x in (-.20, .20):
            o = boite((0, 0, 0), (.035, .03, 2.0), r)
            o.matrix_world = mat4(np.array(R @ Vector((x, -.415, 1.25))), R)
            L.append(o)
        o = boite((0, 0, 0), (.62, .02, .15), b)
        o.matrix_world = mat4(np.array(R @ Vector((0, -.502, 2.38))), R)
        L.append(o)
        o = boite((0, 0, 0), (.80, .04, .24), r)
        o.matrix_world = mat4(np.array(R @ Vector((0, -.42, .30))), R)
        L.append(o)
    L.append(revolution([(.62, 2.54), (.56, 2.64), (.38, 2.72), (0, 2.76)], r, cotes=4))
    L[-1].rotation_euler = (0, 0, math.pi / 4)
    return fusion(L, "cabine", lisse=False)


def boite_lettres():
    r = uni("rouge_c", ROUGE, .25, Coat_Weight=.7)
    return fusion([revolution([(0, 0), (.30, 0), (.30, .12), (.26, .14), (.26, 1.25), (.32, 1.28), (.32, 1.36), (.18, 1.48), (0, 1.52)], r, cotes=28), boite((0, -.25, 1.08), (.30, .05, .06), uni("fente", (.01, .01, .01), .5)), revolution([(0, 0), (.31, 0), (.31, .10), (0, .10)], uni("noir_bl", (.01, .01, .012), .4), cotes=28)], "boite_lettres")


def bus():
    """Autobus rouge à deux étages (avant vers −x, sans inscription)."""
    r, v, cr = uni("rouge_b", (.86, .018, .02), .2, Coat_Weight=1), uni("vitre_b", (.03, .07, .10), .04, .2, Coat_Weight=1), uni("creme_b", (.95, .90, .76), .4)
    L = [boite((0, 0, 1.95), (6.6, 1.9, 3.3), r, biseau=.22), boite((0, 0, 3.64), (6.0, 1.6, .08), cr, biseau=.03), boite((0, 0, 2.02), (6.62, 1.915, .12), cr)]
    for z, h in ((1.45, .72), (2.72, .74)):
        for i in range(6):
            for s in (-1, 1):
                L.append(boite((-2.55 + i * 1.02, s * .945, z), (.86, .05, h), v, biseau=.02))
        L.append(boite((-3.29, 0, z + .03), (.06, 1.55, h + .12), v, biseau=.02))
    for s in (-1, 1):
        L.append(sphere((-3.30, s * .66, .72), .14, uni("phare_b", (1, .95, .8), .1, emission=2.0), s=16))
        for x in (-2.1, 2.0):
            o = revolution([(0, -.12), (.30, -.12), (.46, -.10), (.46, .10), (0, .12)], uni("pneu_b", (.012, .012, .014), .8), cotes=28)
            o.matrix_world = mat4((x, s * .86, .46), rot(90, 0, 0))
            L.append(o)
            o = revolution([(0, -.15), (.24, -.13), (.24, .13), (0, .15)], uni("jante_b", (.85, .85, .85), .3), cotes=20)
            o.matrix_world = mat4((x, s * .86, .46), rot(90, 0, 0))
            L.append(o)
    L.append(boite((-3.3, 0, .46), (.10, 1.7, .16), uni("noir_bl", (.01, .01, .012), .4), biseau=.02))
    return fusion(L, "bus", lisse=False)


def horloge(H=15):
    """Grande tour d'horloge au loin."""
    p, o_, n = uni("pierre_h", (.74, .56, .32), .8), uni("or_h", (1, .66, .18), .3, .8), uni("toit_h", (.10, .16, .20), .5)
    b = H * .11
    L = [boite((0, 0, H * .34), (2 * b, 2 * b, H * .68), p), boite((0, 0, H * .745), (2.3 * b, 2.3 * b, H * .15), p), boite((0, 0, H * .83), (2.1 * b, 2.1 * b, H * .03), o_), revolution([(1.42 * b, H * .845), (.75 * b, H * .93), (.72 * b, H * .95), (.16 * b, H * 1.10), (0, H * 1.18)], n, cotes=4)]
    L[-1].rotation_euler = (0, 0, math.pi / 4)
    for i in range(-3, 4):
        L.append(boite((i * b * .29, -b, H * .34), (.07 * b, .12 * b, H * .66), uni("pierre_h2", (.56, .41, .22), .8)))
    for z in np.linspace(.1, .62, 7):
        L.append(boite((0, -b, H * z), (2 * b, .18 * b, .05 * b), p))
    c = [revolution([(0, 0), (.86 * b, 0), (.86 * b, .05 * b), (0, .05 * b)], uni("cadran_h", (.96, .94, .86), .4, emission=.35), cotes=40), rond(.88 * b, .05 * b, o_, 40, 8)]
    for q in range(12):
        a = q / 6 * np.pi
        c.append(tube([(.66 * b * math.cos(a), .66 * b * math.sin(a), .07 * b), (.78 * b * math.cos(a), .78 * b * math.sin(a), .07 * b)], .03 * b, n, cotes=5))
    c.append(tube([(0, 0, .09 * b), (.25 * b, .40 * b, .09 * b)], .045 * b, n, cotes=5))
    c.append(tube([(0, 0, .09 * b), (-.05 * b, .68 * b, .09 * b)], .03 * b, n, cotes=5))
    M = mat4((0, -1.15 * b, H * .745), rot(90, 0, 0))
    for x in c:
        x.matrix_world = M
    return fusion(L + c, "horloge", lisse=False)


def rue(large=22, trot=True, trou=(-4.2, 4.2), y=5.6, devant=False, bus_=None, meuble=True, ho=(-7.2, 34)):
    """La rue : route en y −2,6..2,4, trottoirs, maisons au nord (y = 5,6) avec un trou pour voir la tour."""
    bi, da = bitume(), dalles()
    o = dict(route=plat(-60, 60, -2.6, 2.4, 0, bi), tn=plat(-60, 60, 2.55, 60, .12, da), ts=plat(-60, 60, -60, -2.75, .12, da))
    bo = uni("bordure", (.66, .64, .60), .8)
    fusion([boite((i * 1.3, s, .06), (1.27, .16, .15), bo) for i in range(-9, 10) for s in (2.47, -2.67)], "bordures", lisse=False)
    ja = uni("jaune_r", (.95, .62, .03), .7)
    for a in (2.10, 2.26, -2.34, -2.50):
        boite((0, a, .006), (60, .07, .01), ja)
    bb = uni("bande_r", (.88, .88, .84), .7)
    fusion([boite((i * 2.2, -.1, .006), (1.1, .09, .01), bb) for i in range(-9, 10)], "bandes", lisse=False)
    P, i = [], 0
    for x in np.arange(trou[1] + 1.65, large, 3.3):
        P.append((i % 4, x, y, 0))
        i += 1
    for x in np.arange(trou[0] - 1.65, -large, -3.3):
        P.append((i % 4, x, y, 0))
        i += 1
    o["maisons"] = Maisons(P)
    if meuble:
        re = reverbere()
        for k, x in enumerate((-5.4, 5.2, 11.5, -11.5)):
            q = re if k == 0 else lier(bpy.data.objects.new("rv", re.data))
            q.location = (x, 3.1, .12)
    if ho:
        h = horloge(13)
        h.location = (ho[0], ho[1], 0)
    return o


def mouille(R, k):
    for q in ("route", "tn", "ts"):
        bouge(R[q], mouille=np.full(4, float(k)))


# ------------------------------------------------------------------ la voiture qui fond
class Coulures:
    """n gouttes épaisses qui s'étirent vers le bas. Une ligne : point de départ, longueur, rayon."""

    def __init__(self, n, mat, nom="coulures", cotes=12, ns=14):
        self.n, self.c, self.ns = n, cotes, ns
        f = np.array([(i * cotes + j, i * cotes + (j + 1) % cotes, (i + 1) * cotes + (j + 1) % cotes, (i + 1) * cotes + j) for i in range(ns - 1) for j in range(cotes)])
        self.o = maillage(nom, np.zeros((n * cotes * ns, 3)), (f[None] + ns * cotes * np.arange(n)[:, None, None]).reshape(-1, 4), mat)
        a, s = np.linspace(0, 2 * np.pi, cotes, endpoint=False), np.linspace(0, 1, ns)
        self.d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        self.s = s

    def pose(self, P, L, r):
        s, L, r = self.s[None], np.asarray(L, float)[:, None], np.broadcast_to(np.asarray(r, float), (self.n,))[:, None]
        L = np.maximum(L, 1e-4)
        # fin au milieu, goutte ronde au bout
        q = np.clip((s * L - (L - 1.1 * r)) / (1.1 * r), 0, 1)                 # 0..1 dans la goutte du bas
        w = r * (.42 + .58 * np.exp(-s * L / (1.3 * r)) + .38 * np.exp(-((s * L - (L - .75 * r)) / (.7 * r)) ** 2)) * np.sqrt(np.clip(1 - q ** 3, 0, 1))
        w = w * np.clip(L / r, 0, 1)
        C = np.asarray(P, float)[:, None] - np.array([0, 0, 1.0]) * (s * L)[..., None]
        bouge(self.o, (C[:, :, None] + w[..., None, None] * self.d[None, None]).reshape(-1, 3))


class Auto:
    """Petite auto ronde, longueur 4,4, avant vers −x, posée sur z = 0. Le côté s = −1 (vers −y) et le capot peuvent fondre."""

    def __init__(self, coul=MENTHE, toit=(.95, .93, .86), nx=150, na=97, retro=True):
        from scipy.ndimage import gaussian_filter1d
        self.e = lier(bpy.data.objects.new("auto", None))
        self.pe = uni("carrosserie", coul, .20, .10, Coat_Weight=1.0, Coat_Roughness=.04)
        bt, vi, no = uni("toit_a", toit, .25, Coat_Weight=.8), uni("vitre_a", (.03, .07, .10), .03, .1, Coat_Weight=1), uni("pneu", (.014, .014, .017), .75)
        ch, ph, fr = metal("chrome_a", (.86, .87, .89), .12, 0, .05), uni("phare_a", (1, .97, .88), .08, emission=1.6, Coat_Weight=1), uni("feu_a", (.95, .02, .01), .2, emission=1.0)
        cl = uni("cligno", (1, .38, .02), .2, emission=.8)
        x = np.linspace(-2.2, 2.2, nx)
        toi_ = np.interp(x, [-2.2, -2.14, -1.95, -1.2, -1.02, -.42, -.05, .9, 1.45, 2.02, 2.15, 2.2], [.62, .86, 1.00, 1.10, 1.14, 1.66, 1.78, 1.76, 1.58, 1.12, .98, .62])
        toi_ = gaussian_filter1d(toi_, nx / 55, mode="nearest")
        bas = np.interp(x, [-2.2, -2.0, 2.0, 2.2], [.44, .30, .30, .44])
        larg = .93 * (1 - np.abs(x / 2.33) ** 5) ** .5
        q = np.linspace(0, np.pi, na)[None]
        y = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .30 * larg[:, None]
        z = bas[:, None] + (toi_ - bas)[:, None] * np.abs(np.sin(q)) ** .44
        y = y * (1 - .24 * np.clip((z - 1.06) / .7, 0, 1)) * (1 + .05 * np.exp(-((z - .80) / .18) ** 2))
        P = np.stack([x[:, None] + 0 * q, y, z], -1).reshape(-1, 3)
        F = grille(na, nx)
        o = maillage("caisse", P, F, self.pe)
        o.data.materials.append(vi), o.data.materials.append(bt), o.data.materials.append(ch), o.data.materials.append(no)
        cx, cy, cz = P[F].mean(1).T
        top = np.interp(cx, x, toi_)
        cote = (np.abs(cy) > .55) & (cz > 1.16) & (cz < top - .12) & (cx > -.72) & (cx < 1.56) & (np.abs(cx - .38) > .045)
        pb = (np.abs(cy) < .64) & (cz > 1.16) & (((cx > -.98) & (cx < -.36)) | ((cx > 1.28) & (cx < 1.92)))
        mi = np.zeros(len(F), np.int32)
        mi[(cz > 1.50) & (cx > -.6)] = 2
        mi[cote | pb] = 1
        mi[(np.abs(cy) > .80) & (np.abs(cz - 1.10) < .020) & (np.abs(cx) < 1.95)] = 3           # baguette chromée
        for p_ in (-.74, .40):                                                  # joints de portière
            mi[(np.abs(cy) > .78) & (cz < 1.14) & (cz > .44) & (np.abs(cx - p_) < .016)] = 4
        o.data.polygons.foreach_set("material_index", mi)
        self.o, self.P = o, P
        L = [o]
        for sx in (-1.36, 1.36):
            for sy in (-.84, .84):
                r = revolution([(0, -.13), (.24, -.13), (.35, -.12), (.385, -.05), (.385, .05), (.35, .12), (.24, .13), (0, .13)], no, cotes=40)
                j = revolution([(0, -.155), (.06, -.155), (.08, -.14), (.19, -.125), (.245, -.145), (.245, .145), (.19, .125), (.08, .14), (.06, .155), (0, .155)], ch, cotes=32)
                a = tube(np.stack([.47 * np.cos(np.linspace(-.25, np.pi + .25, 30)), 0 * np.linspace(0, 1, 30), .47 * np.sin(np.linspace(-.25, np.pi + .25, 30))], 1), .045, self.pe, cotes=8)
                d = revolution([(0, 0), (.45, 0)], no, cotes=36)
                for w in (r, j):
                    w.rotation_euler, w.location = (math.pi / 2, 0, 0), (sx, sy, .385)
                a.location = (sx, sy + math.copysign(.085, sy), .385)
                d.rotation_euler, d.location = (math.pi / 2, 0, 0), (sx, sy + math.copysign(.095, sy), .40)
                L += [r, j, a, d]
        self.pau = []
        for sy in (-.58, .58):
            f = sphere((-2.03, sy, .84), .185, ph, s=28)
            f.scale = (.62, 1, 1)
            b = rond(.19, .032, ch, 36, 10)
            b.rotation_euler, b.location = (0, math.pi / 2, 0), (-2.05, sy, .84)
            p = sphere((0, 0, 0), .205, self.pe, s=28)                          # paupière : une demi-coque
            co = lit_co(p)
            co[:, 2] = np.maximum(co[:, 2], 0)
            bouge(p, co)
            p.location, p.scale = (-2.03, sy, .84), (.66, 1.02, 1.02)
            self.pau.append(p)
            L += [f, b, p, sphere((-2.13, sy * 1.18, .56), .062, cl, s=14), sphere((2.10, sy * 1.15, .84), .13, fr, s=20)]
        L += [tube([(-2.02, -.95, .46), (-2.20, -.80, .44), (-2.27, 0, .44), (-2.20, .80, .44), (-2.02, .95, .46)], .065, ch, cotes=12), tube([(2.02, -.95, .46), (2.20, -.80, .44), (2.27, 0, .44), (2.20, .80, .44), (2.02, .95, .46)], .065, ch, cotes=12)]
        for i in range(5):
            L.append(tube([(-2.185, -.34 + .03 * abs(i - 2), .62 + i * .065), (-2.215, 0, .62 + i * .065), (-2.185, .34 - .03 * abs(i - 2), .62 + i * .065)], .016, ch, cotes=6))
        for s in (-1, 1):
            L += [boite((-.05, s * .955, .98), (.20, .05, .045), ch, biseau=.012), tube([(-1.02, s * .1, 1.17), (-.66, s * .1 + .36, 1.50)], .012, no, cotes=5)]
        L.append(boite((-2.235, 0, .30), (.04, .62, .15), uni("plaque_a", (.95, .95, .92), .5), biseau=.015))
        self.badge = revolution([(0, .03), (.05, .035), (.075, .02), (.08, 0)], ch, cotes=24)
        L.append(self.badge)
        for w in L:
            w.parent = self.e
        self.re = {}
        if retro:
            g = uni("glace_r", (.75, .88, .96), .03, 1.0)
            for s in (-1, 1):
                a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
                k = np.linspace(0, 1, 16)
                sc = (np.abs(np.cos(a)) ** 2.6 + np.abs(np.sin(a)) ** 2.6) ** (-1 / 2.6)
                # coque : du bord de la glace (x = +.10) vers l'avant arrondi (x = −.20)
                th = k * np.pi / 2
                R_ = np.cos(th)
                X = .10 - .32 * np.sin(th)
                co = np.stack([np.repeat(X[:, None], 40, 1), .30 * sc * np.cos(a) * np.maximum(R_[:, None], .002), .21 * sc * np.sin(a) * np.maximum(R_[:, None], .002)], -1)
                f = np.array([(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(15) for j in range(40)])
                h = maillage("retro", co.reshape(-1, 3), f, self.pe)
                v_ = np.linspace(0, .9, 8)
                co2 = np.stack([np.full((8, 40), .085), .30 * sc * np.cos(a) * v_[:, None], .21 * sc * np.sin(a) * v_[:, None]], -1)
                gl = maillage("glace", co2.reshape(-1, 3), np.array([(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(7) for j in range(40)]), g)
                br = tube([(0, 0, -.9)] * 12, .05, ch, cotes=10)
                for w in (h, gl, br):
                    w.parent = self.e
                self.re[s] = (h, lit_co(h), gl, lit_co(gl), br, V(-.62, s * 1.27, 1.22))
            n = 9
            self.co = Coulures(n, self.pe, "coulures_r")
            self.cp = Coulures(13, self.pe, "coulures_p")
            self.cg = Coulures(3, g, "coulures_g")
            self.go = Points("gouttes_a", 24, self.pe)
            self.fl = maillage("flaque_a", np.zeros((40 * 12, 3)), np.array([(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(11) for j in range(40)]), self.pe)
            for w in (self.co.o, self.cp.o, self.cg.o, self.go.o, self.fl):
                w.parent = self.e

    def pose(self, M, t=0.0, fond=0.0, retro=None, cote=-1, flaque=None, tombe=0.0, paupiere=None, gouttes=1.0, roule=0.0):
        """fond 0..1 : la tôle du côté `cote` se gondole et coule ; retro 0..1 : le rétroviseur de ce côté s'affaisse ;
        tombe : s depuis que le rétroviseur s'est détaché."""
        self.e.matrix_world = M
        k, s = float(fond), cote
        retro = k if retro is None else float(retro)
        P = self.P
        x, y, z = P.T
        a = k * np.exp(-((x + .55) / 1.05) ** 2) * SS(s * y, .35, .80) * SS(z, .30, .50) * (1 - SS(z, 1.22, 1.45))
        n1 = np.sin(x * 9 + .8) * .5 + np.sin(x * 4.1) * .5
        h = k * np.exp(-((x + 1.45) / .55) ** 2) * SS(z, .85, 1.05) * np.exp(-((y - s * .25) / .6) ** 2)      # le capot s'affaisse
        zz = z - a * (.10 + .13 * (.5 + .5 * n1)) * SS(z, .30, .75) - h * (.10 + .06 * np.sin(y * 9 + x * 7))
        yy = y + s * a * (.055 * np.sin(x * 10.5 + z * 3) + .05 + .06 * np.exp(-((z - .55) / .18) ** 2))
        bouge(self.o, np.stack([x, yy, zz], 1))
        self.badge.matrix_basis = mat4((-2.10 + .0 * k, .0, 1.02 - .10 * k), rot(0, -62, 0) @ rot(0, 0, 0), 1.25)
        pa = (.15 + .55 * k) if paupiere is None else paupiere
        for q, o in zip((-1, 1), self.pau):
            o.rotation_euler = (q * .42 * k, math.radians(28 - 52 * pa) * 1.0, 0)
        if not self.re:
            return None
        bout = None
        for q, (ho, h0, go, g0, br, c0) in self.re.items():
            r = retro if q == s else 0.0
            c = c0 + V(0, q * -.02 * r, -.42 * r)
            for o, B in ((ho, h0), (go, g0)):
                b = B.copy()
                ou = (b[:, 1] * q + .30) / .60                                  # 0 côté caisse, 1 dehors
                b[:, 2] = b[:, 2] * (1 + .35 * r * (b[:, 2] < 0)) - r * (.30 * ou ** 1.7) - r * .05 * np.sin(b[:, 1] * 17) * (b[:, 2] < 0)
                b[:, 1] *= 1 - .10 * r
                b[:, 0] += .05 * r * np.sin(b[:, 1] * 14) * (1 if o is ho else .3)
                if q == s and tombe > 0:                                        # tombé : il s'étale au sol
                    zf = max(-c[2] + .10, -4.9 * tombe ** 2)
                    e = SS(tombe, .42, .55)
                    b = b * [1 + .5 * e, 1 + .5 * e, 1 - .68 * e] + [0, 0, zf + .0]
                bouge(o, b + c)
            u = np.linspace(0, 1, 12)[:, None]
            A = V(-.66, q * .80, 1.12)
            B = c + V(0, -q * .27, .02 - .02 * r) if not (q == s and tombe > 0) else A + V(0, q * .16, -.10)
            Q = A + (B - A) * u + V(0, 0, 1) * (.02 + .10 * r) * np.sin(u * np.pi) * (1 if tombe <= 0 else .3)
            an = np.linspace(0, 2 * np.pi, 10, endpoint=False)
            w = (.055 - .025 * r * np.sin(u * np.pi))[:, None]
            bouge(br, (Q[:, None] + w * np.stack([np.cos(an), 0 * an, np.sin(an)], 1)[None]).reshape(-1, 3))
            if q == s:
                yb = np.linspace(-.24, .24, self.co.n)
                ou = (yb * q + .30) / .60
                zb = -.15 * (1 + .35 * r) - r * .30 * ou ** 1.7
                R0 = np.random.default_rng(5).random((self.co.n, 3))
                Lg = r ** 1.3 * (.10 + .62 * R0[:, 0] ** 1.3) * (1 + .12 * np.sin(t * 2.2 + R0[:, 1] * 9))
                D = c + np.stack([.02 + .10 * (R0[:, 2] - .5), yb * (1 - .1 * r), zb], 1)
                av = tombe <= 0
                self.co.pose(D, Lg * av, (.030 + .026 * R0[:, 1]) * (r > .02) * av + 1e-5)
                self.cg.pose(c + V(.09, 0, -.14) + np.array([(0, -.13, -.02), (0, .02, -.03), (0, .14, -.05)]), r * np.array([.22, .36, .15]) * av, .030 * (r > .02) * av + 1e-5)
                bout = c + V(0, q * .1, -.15 - .3 * r)
                # gouttes qui tombent
                g = np.random.default_rng(8).random((24, 4))
                ag = (g[:, 0] + t * 1.15) % 1
                i = np.arange(24) % self.co.n
                zs = D[i, 2] - Lg[i]
                ch = ag * .9
                zg = zs - 4.9 * ch ** 2
                self.go.pose(np.stack([D[i, 0], D[i, 1], np.maximum(zg, .03)], 1), (.030 + .022 * g[:, 1]) * (zg > .03) * (r > .25) * gouttes * av)
        # coulures le long de la portière
        R1 = np.random.default_rng(12).random((13, 3))
        xp = np.linspace(-1.45, .35, 13) + .05 * (R1[:, 0] - .5)
        am = np.exp(-((xp + .55) / .8) ** 2)
        self.cp.pose(np.stack([xp, np.full(13, s * (.945 + .05 * k)) + s * .02 * am, .62 - .10 * am * k + .22 * R1[:, 1]], 1), k ** 1.2 * am * (.10 + .48 * R1[:, 2]), (.030 + .030 * R1[:, 0]) * (k > .02) + 1e-5)
        # flaque
        f = k if flaque is None else flaque
        an, kk = np.linspace(0, 2 * np.pi, 40, endpoint=False), np.linspace(0, 1, 12)[:, None]
        ra = f * (.50 + .16 * np.sin(an * 3 + 1) + .10 * np.sin(an * 5) + .05 * np.sin(an * 9 + 2))
        bouge(self.fl, np.stack([-.62 + kk * ra * np.cos(an) * 1.15, s * 1.30 + kk * ra * np.sin(an), .008 + .045 * np.sqrt(np.clip(1 - kk ** 4, 0, 1)) * (f > .02) * np.ones(40)], -1).reshape(-1, 3))
        self.fl.hide_render = bool(f < .02)
        bpy.context.view_layer.update()
        return np.array(M @ Vector(bout))


# ------------------------------------------------------------------ personnages
def melon(b, coul=(.018, .018, .024)):
    m, r = uni("melon", coul, .6, Coat_Weight=.15), uni("ruban_m", ROUGE, .5)
    o = revolution([(0, .215), (.06, .210), (.11, .175), (.135, .11), (.140, .03), (.145, .015), (.20, .012), (.228, .035), (.232, .028), (.205, -.008), (.14, -.012), (0, -.01)], m, cotes=56)
    q = tube(np.stack([.143 * np.cos(np.linspace(0, 6.2832, 41)), .143 * np.sin(np.linspace(0, 6.2832, 41)), np.full(41, .038)], 1), .016, r, cotes=8)
    for w in (o, q):
        w.parent, w.location, w.rotation_euler = b.tete, (0, -.012, .245), (-.06, .04, 0)
    b.chapeau = (o, q)
    return o


def moustache(b, coul=(.16, .07, .025)):
    m = uni("moustache", coul, .7)
    for s in (-1, 1):
        o = fuseau([(0, .152, .108), (s * .035, .150, .100), (s * .070, .134, .103), (s * .092, .118, .122)], [.014, .020, .014, .004], [.014, .018, .012, .004], m, haut=(0, 1, 0), n=16, cotes=12)
        o.parent = b.tete


def sans_lunettes(b):
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True


def monsieur(nom="mr"):
    """Le propriétaire : costume prune, chapeau melon, nœud papillon."""
    b = Bonhomme(nom, PRUNE, "aventurier", cheveux=(.16, .07, .025))
    sans_lunettes(b)
    melon(b)
    moustache(b)
    w = uni("plastron", (.95, .94, .90), .6)
    o = fuseau([(0, .088, .10), (0, .104, .20), (0, .078, .290)], [.020, .050, .045], [.03, .03, .03], w, haut=(0, 1, 0), n=14, cotes=14)
    o.parent = b.racine
    r = uni("noeud", ROUGE, .5)
    for s in (-1, 1):
        o = fuseau([(0, .125, .272), (s * .055, .120, .274)], [.010, .030], [.010, .022], r, haut=(0, 0, 1), n=8, cotes=12)
        o.parent = b.racine
    return b


class Parapluie:
    """Parapluie rouge : manche le long de +z, poignée en z = 0. pose(M, ouv) : ouv 0 fermé, 1 ouvert."""

    def __init__(self, coul=ROUGE, nom="parapluie"):
        self.e = lier(bpy.data.objects.new(nom, None))
        m = Mat(nom)
        b = m.bruit(pos(m, 1, True), 9, 3)
        m.fin(m.principe(m.melange(m.plage(b, .3, .7), tuple(x * .8 for x in coul), coul), .45, Coat_Weight=.3, Subsurface_Weight=.1))
        bo = bois("manche_p", (.50, .22, .07), (.28, .10, .03), 3)
        a = np.linspace(0, np.pi, 14)
        ma = [tube(np.concatenate([np.stack([-.05 + .05 * np.cos(a[::-1]) * 1.0, 0 * a, -.02 - .05 * np.sin(a[::-1])], 1)[:], [(0, 0, .06)]]), .014, bo, cotes=10), tube([(0, 0, .05), (0, 0, 1.02)], .009, metal("tige_p", (.8, .8, .82), .2), cotes=8), tube([(0, 0, .98), (0, 0, 1.09)], .007, metal("tige_p", (.8, .8, .82), .2), cotes=8)]
        self.n, self.k = 65, 16
        self.t = maillage("toile", np.zeros((self.n * self.k, 3)), grille(self.n, self.k), m.m)
        self.b = [tube(np.zeros((8, 3)) + np.arange(8)[:, None], .006, uni("baleine", (.75, .76, .78), .3, .8), cotes=6) for _ in range(8)]
        for o in [*ma, self.t, *self.b]:
            o.parent = self.e

    def pose(self, M, ouv=0.0, t=0.0):
        self.e.matrix_world = M
        a, s = np.linspace(0, 2 * np.pi, self.n)[None], np.linspace(0, 1, self.k)[:, None]
        o = float(ouv)
        fe = np.abs(np.cos(a * 4))                                             # 1 sur une baleine
        R = (.022 + .030 * np.sin(np.pi * s ** .7)) * (1 - o) * (1 + .35 * np.sin(a * 8)) + o * .58 * np.sin(s * 1.45) / math.sin(1.45) * (1 - .10 * (1 - fe) * s)
        Z = .99 - (1 - o) * .70 * s - o * (.27 * (1 - np.cos(s * 1.45)) / (1 - math.cos(1.45)) - .05 * (1 - fe) * s * s)
        tw = a + (1 - o) * 1.6 * s
        bouge(self.t, np.stack([R * np.cos(tw), R * np.sin(tw), Z + 0 * a], -1).reshape(-1, 3))
        an = np.linspace(0, 2 * np.pi, 6, endpoint=False)
        for i, b in enumerate(self.b):
            q = i * np.pi / 4
            P0, P1 = V(0, 0, .62 + .0 * o), V(.33 * math.cos(q), .33 * math.sin(q), .90)
            P = P0 + (P1 - P0) * np.linspace(0, 1, 8)[:, None] * max(o, .01)
            bouge(b, (P[:, None] + .006 * np.stack([np.cos(an), np.sin(an), 0 * an], 1)[None]).reshape(-1, 3))
            b.hide_render = o < .2


class Pigeon:
    """Pigeon de Londres, devant = +y, pattes en z = 0, environ ,62 de haut. Lunettes de soleil sur le bec (lun 0) ou remontées (1)."""

    def __init__(self, nom="pigeon", lunettes_=True):
        self.e, self.t = lier(bpy.data.objects.new(nom, None)), lier(bpy.data.objects.new(nom + "_tete", None))
        self.t.parent = self.e
        m = Mat(nom)
        p = m.n("TexCoord", sortie=3)
        y = m.n("SeparateXYZ", p, sortie=None).outputs
        f = m.n("LayerWeight", .5, sortie=1)
        irise = m.melange(f, (.02, .42, .26), (.38, .06, .46))
        c = m.melange(m.plage(m.bruit(p, 9, 4), .3, .7), (.30, .36, .46), (.42, .49, .60))
        c = m.melange(m.math("MULTIPLY", m.plage(y[2], .30, .36), m.plage(y[2], .55, .47)), c, irise)
        m.fin(m.principe(c, .42, .05, Coat_Weight=.25, emission=(1, .30, .03), force=m.attr("braise")))
        self.m = m.m
        co = fuseau([(0, -.27, .20), (0, -.12, .215), (0, .05, .25), (0, .125, .36), (0, .125, .47), (0, .125, .52)], [.055, .125, .150, .095, .070, .060], [.040, .110, .140, .095, .070, .060], m.m, haut=(0, 1, .6), cotes=28, n=40)
        fo, cl = uni(nom + "_f", (.13, .15, .21), .6), uni(nom + "_c", (.55, .61, .70), .55)
        qu = fuseau([(0, -.22, .20), (0, -.36, .175), (0, -.47, .155)], [.05, .085, .095], [.030, .018, .010], fo, haut=(0, 0, 1), n=14, cotes=16)
        L = [co, qu]
        self.a = []
        for s in (-1, 1):
            o = fuseau([(0, .10, .02), (0, -.06, .0), (0, -.24, -.03), (0, -.36, -.05)], [.03, .045, .035, .008], [.07, .105, .070, .012], cl, haut=(0, 0, 1), n=22, cotes=18)
            b = [fuseau([(s * .028, -.10 - .05 * i, .055), (s * .043, -.11 - .05 * i, -.06)], [.010, .010], [.018, .018], fo, haut=(0, 1, 0), n=6, cotes=8) for i in (0, 1.6)]
            a = famille(nom + "_aile", [o, *b])
            a.parent = self.e
            self.a.append(a)
        pa = uni(nom + "_p", (.95, .22, .12), .5)
        for s in (-1, 1):
            L.append(tube([(s * .055, -.01, .16), (s * .055, .0, .02)], .014, pa, cotes=8))
            for d in (-.5, 0, .5):
                L.append(tube([(s * .055, 0, .014), (s * .055 + .06 * math.sin(d), .07 * math.cos(d), .010)], .010, pa, cotes=6))
            L.append(tube([(s * .055, 0, .014), (s * .055, -.04, .010)], .010, pa, cotes=6))
        for o in L:
            o.parent = self.e
        te = sphere((0, 0, .03), .088, uni(nom + "_t", (.34, .41, .53), .45), s=32)
        T_ = [te, sphere((0, .088, .032), .028, uni(nom + "_b", (.92, .92, .88), .6), s=14), fuseau([(0, .07, .022), (0, .115, .014), (0, .155, -.006)], [.022, .016, .004], [.018, .014, .004], uni(nom + "_bec", (.16, .15, .17), .4), n=10, cotes=12)]
        self.y = []
        bl, no = uni(nom + "_o", (1, .55, .10), .15, Coat_Weight=1), uni(nom + "_n", (.005, .005, .006), .08, Coat_Weight=1)
        for s in (-1, 1):
            a = sphere((0, 0, 0), .040, uni(nom + "_bl", (.97, .97, .95), .15, Coat_Weight=1), s=22)
            b = sphere((0, 0, 0), .024, no, s=16)
            self.y.append((s, a, b))
            T_ += [a, b]
        self.lu = lier(bpy.data.objects.new(nom + "_lun", None))
        self.lu.parent = self.t
        nr = uni(nom + "_lu", (.008, .008, .012), .04, Coat_Weight=1)
        ro = uni(nom + "_mo", (1.0, .10, .35), .25, Coat_Weight=1)
        for s in (-1, 1):
            a = sphere((s * .052, .082, .050), .046, nr, s=24)
            a.scale = (1, .30, .84)
            c = rond(.046, .009, ro, 30, 8)
            c.rotation_euler, c.location, c.scale = (math.pi / 2, 0, 0), (s * .052, .088, .050), (1, .84, 1)
            d = tube([(s * .096, .078, .056), (s * .100, .0, .062), (s * .080, -.055, .060)], .007, ro, cotes=6)
            for o in (a, c, d):
                o.parent = self.lu
        o = tube([(-.012, .094, .056), (.012, .094, .056)], .008, ro, cotes=6)
        o.parent = self.lu
        if not lunettes_:
            for o in self.lu.children:
                o.hide_render = True
        for o in T_:
            o.parent = self.t
        co.data.attributes.new("braise", "FLOAT", "POINT")
        self.co = co

    def pose(self, p, R=None, k=1.0, tete=(0, 0, 0), aile=0.0, yeux=1.0, regard=(0, 0), lun=0.0, braise=0.0, avance=0.0, ecrase=1.0):
        """tete = (penche, côté, tourne) en degrés ; aile : 0 repliée, sinon angle de battement (−1..1, + .01) ; avance : hochement."""
        self.e.matrix_world = mat4(p, R, k) @ Matrix.Diagonal((1 + .25 * (1 - ecrase), 1 + .25 * (1 - ecrase), ecrase, 1))
        self.t.matrix_local = Matrix.Translation((0, .135 + .045 * avance, .525)) @ rot(-tete[0], tete[1], tete[2]).to_4x4()
        for s, a in zip((-1, 1), self.a):
            if aile:
                a.matrix_local = Matrix.Translation((s * .10, .02, .29)) @ rot(0, s * -75 * aile, 0).to_4x4() @ rot(0, -s * 90, 0).to_4x4() @ Matrix.Diagonal((1, 1.15, 2.3, 1)) @ Matrix.Translation((0, 0, .09))
            else:
                a.matrix_local = Matrix.Translation((s * .135, .02, .25)) @ rot(0, s * 10, s * 7).to_4x4()
        for s, a, b in self.y:
            a.location, a.scale = (s * .052, .060, .052), (1, .7, yeux)
            b.location, b.scale = (s * .053 + .012 * regard[0], .084, .052 + .012 * regard[1]), (1, .5, min(1, yeux))
        self.lu.matrix_local = Matrix.Translation((0, -.055 * lun, .060 * lun)) @ rot(38 * lun, 0, 0).to_4x4()
        bouge(self.co, braise=np.full(len(self.co.data.vertices), float(braise)))


def main_de(b, R, p, K, i):
    """Position dans le monde de la main i (0 gauche, 1 droite) après pose."""
    bpy.context.view_layer.update()
    return np.array(b.L["main" + "gd"[i]].matrix_world.translation)


# ------------------------------------------------------------------ 1 : le rayon fait couler la voiture
def fond(d):
    jour(.36, .22)
    rue(bus_=None)
    T = Gratte()
    T.pose((1.1, 20, 0))
    ra = Rayon(T)
    A = Auto()
    pi = Pigeon()
    S, S2 = Sprite(5.5, (1, .80, .40), 2.4, 2.4), Sprite(3.2, (1, .93, .74), 5, 2.0, croix=1.6)
    F = Fumee(60, (.96, .94, .92), .42, .45, 2.0, g=3)
    cb = cabine()
    cb.location = (3.6, 3.4, .12)
    c = Camera(30)
    R = rot(0, 0, 52)

    def image(t):
        k = MIX(.45, 1.0, SS(t, -.3, 1.9))
        T.lames(0)
        M = mat4((.55, .15, 0), R)
        b = A.pose(M, t, k, cote=-1)
        g = .5 + .5 * math.sin(t * 9)
        T.chaud(lambda u, v: np.exp(-((u - .05) / .42) ** 2 - ((v - .66) / .17) ** 2) * (1.0 + .1 * g))
        ra.pose((.1, -.2, 1.1), t, 1.0, .95, sol_=(-.1, -.5, 0), force=5.0)
        pi.pose(M @ Vector((.55, .15, 1.77)), R @ rot(0, 0, 100), 1.15, tete=(8, 0, 20 * math.sin(t * 3)), avance=max(0, math.sin(t * 8)), yeux=1)
        F.jet(b + V(0, 0, .25), (.05, .1, 1.0), t, 1.3, .05, .35, .75, .25)
        u = t / d
        pose_cam(c, t, (0, (-1.9, -5.9, 1.35), (.0, 1.0, 2.35), 29), (d, (-2.1, -4.9, 1.35), (-.25, .6, 2.05), 29), tremble=.15)
        f = T.monde(.05, .66)
        S.pose(f, c, .75, 1 + .04 * g, avance=3)
        S2.pose(f, c, .95, 1 + .08 * g, .2 + t * .15, avance=3.2)
        return dict(tour=tuple(T.monde(0, .9)), retro=tuple(b))
    return image


ORDRE = dict(fond=1, forme=2, gare=3, retour=4, tour=5, cuillere=(5, 1.72), rayons=6, oeuf=7, attends=8, lames=9, supprime=(9, 2.85), degres=10, vegas=11, piscine=12, ajoute=13, calcul=14, toits=(14, 1.78), nuages=15, passants=(15, 2.32), pluie=16)

SCENES = {k: globals().get(k) for k in ORDRE}
