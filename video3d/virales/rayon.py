"""Le gratte-ciel qui a fait fondre une voiture (Londres, 2013). Jouets ; fil rouge : le monsieur au parapluie rouge et le pigeon à lunettes de soleil."""
from decor import *
from arret import famille, fusion, lit_co, mat4, Copies, desert, Visage

MENTHE, BRIQUE, OR_, ROUGE, PRUNE = (.03, .62, .52), (.52, .13, .06), (1.0, .62, .13), (.86, .02, .025), (.20, .05, .34)


# ------------------------------------------------------------------ lumière et ciel
def jour(expo=.42, nuages=.28, force=1.15, sol_=4.4, zenith=(.03, .24, .70), horizon=(.50, .80, 1.0), defile=0.0, contre=1.2, diffus=1):
    """Plein soleil : il est derrière la caméra (au sud), la tour est au nord."""
    rendu(expo + .16, diffus=diffus)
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
        m.fin(m.principe(c, .07, .72, emission=m.melange(ho, (1, .45, .03), (1, .74, .24)), force=m.math("MULTIPLY", ho, 2.4), Coat_Weight=.6))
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
            self._lames(**(lames if isinstance(lames, dict) else {}))

    def w(self, v):
        return self.W * (.80 + .34 * v ** 1.35)

    def F(self, u, v):
        return V(self.w(v) * u, -self.creux * ((v - .30) ** 2 / .49) - .85 * u * u * (.4 + .6 * v), self.H * v)

    def D(self, u, v):
        return V(self.w(v) * u * .92, self.prof + .6 * v, self.H * v)

    def _lames(self, n=14, pasj=1, prof_=.48, ep=.06, coul=(.93, .94, .96)):
        """Une lame d'ombre en métal par étage."""
        m = metal("lame", coul, .26, 0, .1)
        B, f = [], []
        u = np.linspace(-1.02, 1.02, n)
        J = np.arange(2, self.nz, pasj)
        for q, j in enumerate(J):
            P = np.array([self.F(a, j / self.nz) for a in u])
            B.append(np.concatenate([P + [0, -.02, .02], P + [0, -.02 - prof_, .10], P + [0, -.02 - prof_, .10 + ep], P + [0, -.02, .02 + ep], P + [0, -.02, .02]]))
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

    def __init__(self, T, n=34, g=2, force=1.0, coul=(1, .58, .07), lampe_=True, u=.80, v=(.20, .95), ech=1.0):
        r = np.random.default_rng(g)
        self.T, self.n = T, n
        self.k = np.stack([r.uniform(-u, u, n), r.uniform(*v, n)], 1)
        m = Mat("voile")
        f = m.math("SUBTRACT", 1.0, m.n("LayerWeight", .5, sortie=1))
        a = m.math("MULTIPLY", m.math("POWER", f, 1.5), m.attr("op"), borne=True)
        m.fin(m.n("MixShader", a, m.n("BsdfTransparent"), m.n("Emission", coul, 1.25 * force)))
        self.nc, self.ns = 48, 26
        self.voile = maillage("voile", np.zeros((self.nc * self.ns, 3)), np.array([(i * self.nc + j, i * self.nc + (j + 1) % self.nc, (i + 1) * self.nc + (j + 1) % self.nc, (i + 1) * self.nc + j) for i in range(self.ns - 1) for j in range(self.nc)]), m.m, attrs=("op",))
        a = np.linspace(0, 2 * np.pi, self.nc, endpoint=False)
        self.a = a
        self.su = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6 * u
        self.sv = (v[0] + v[1]) / 2 + np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6 * (v[1] - v[0]) / 2
        self.tr = maillage("traits", np.zeros((n * 8 * 4, 3)), np.array([(q * 32 + i * 4 + j, q * 32 + i * 4 + (j + 1) % 4, q * 32 + (i + 1) * 4 + (j + 1) % 4, q * 32 + (i + 1) * 4 + j) for q in range(n) for i in range(7) for j in range(4)]), brille("trait", (1, .66, .12), 1.9 * force, "op"), attrs=("op",))
        self.ph = r.random(n)
        self.ech = ech
        self.h = [maillage("tache", *self._disque(1.0), brille("tache", (1, .66, .14), 2.8, "op"), attrs=("op",)), maillage("tache2", *self._disque(1.0), brille("tache2", (1, .42, .03), 1.6, "op"), attrs=("op",))]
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

    def pose(self, p, t, op=1.0, r=.75, tache=1.0, force=7.0, sol_=None, z=.05, traits=1.0, voile=1.0):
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
        bouge(self.voile, (A[None] * (1 - s) + B[None] * s).reshape(-1, 3), op=(op * voile * (.07 + .40 * s[:, :, 0] ** 2.0) * fa[None]).ravel())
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


def dalles(nom="dalles", coul=(.68, .59, .48), t=.95):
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
            L.append(tube([(-2.10, -.50 + .04 * abs(i - 2), .58 + i * .07), (-2.20, 0, .58 + i * .07), (-2.10, .50 - .04 * abs(i - 2), .58 + i * .07)], .020, ch, cotes=6))
        for s in (-1, 1):
            L += [boite((-.05, s * .955, .98), (.20, .05, .045), ch, biseau=.012), tube([(-1.02, s * .1, 1.17), (-.66, s * .1 + .36, 1.50)], .012, no, cotes=5)]
        L.append(boite((-1.86, 0, .60), (.62, 1.36, .46), no, biseau=.08))
        L.append(boite((-2.235, 0, .30), (.04, .62, .15), uni("plaque_a", (.95, .95, .92), .5), biseau=.015))
        self.badge = revolution([(0, .03), (.05, .035), (.075, .02), (.08, 0)], ch, cotes=24)
        L.append(self.badge)
        for w in L:
            w.parent = self.e
        self.re = {}
        if retro:
            g, rt = uni("glace_r", (.75, .88, .96), .03, 1.0), uni("retro_c", (1.0, .50, .03), .22, Coat_Weight=.8)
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
                h = maillage("retro", 1.28 * co.reshape(-1, 3), f, rt)
                v_ = np.linspace(0, .9, 8)
                co2 = np.stack([np.full((8, 40), .085), .30 * sc * np.cos(a) * v_[:, None], .21 * sc * np.sin(a) * v_[:, None]], -1)
                gl = maillage("glace", 1.28 * co2.reshape(-1, 3), np.array([(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(7) for j in range(40)]), g)
                br = tube([(0, 0, -.9)] * 12, .05, ch, cotes=10)
                for w in (h, gl, br):
                    w.parent = self.e
                self.re[s] = (h, lit_co(h), gl, lit_co(gl), br, V(-.62, s * 1.34, 1.25))
            n = 9
            self.co = Coulures(n, rt, "coulures_r")
            self.cp = Coulures(13, self.pe, "coulures_p")
            self.cg = Coulures(3, g, "coulures_g")
            self.go = Points("gouttes_a", 24, rt)
            self.fl = maillage("flaque_a", np.zeros((40 * 12, 3)), np.array([(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(11) for j in range(40)]), rt)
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
                ou = (b[:, 1] * q + .384) / .768                                  # 0 côté caisse, 1 dehors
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
                yb = np.linspace(-.31, .31, self.co.n)
                ou = (yb * q + .384) / .768
                zb = -.20 * (1 + .35 * r) - r * .30 * ou ** 1.7
                R0 = np.random.default_rng(5).random((self.co.n, 3))
                Lg = r ** 1.3 * (.12 + .70 * R0[:, 0] ** 1.3) * (1 + .12 * np.sin(t * 2.2 + R0[:, 1] * 9))
                D = c + np.stack([.02 + .10 * (R0[:, 2] - .5), yb * (1 - .1 * r), zb], 1)
                av = tombe <= 0
                self.co.pose(D, Lg * av, (.038 + .030 * R0[:, 1]) * (r > .02) * av + 1e-5)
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


# ------------------------------------------------------------------ petits outils de mise en scène
def dans(p, R, K, m):
    """Point m du repère d'un bonhomme → décor."""
    return np.asarray(p, float) + np.array(R @ Vector([float(x) for x in m])) * K


DEB = ((-.21, .02, .02), (.21, .02, .02), (-.075, 0, -.33), (.075, 0, -.33))


def pas(ph, am=1.0):
    """Pieds qui marchent (gauche, droite)."""
    f = lambda q: (q * .075, .17 * math.sin(ph + (0 if q < 0 else math.pi)) * am, -.33 + .09 * max(0, math.cos(ph + (0 if q < 0 else math.pi))) * am)
    return f(-1), f(1)


def chantier(y=7.6, x=4.4):
    """Palissade du chantier au pied de la tour, arbres et petites maisons plus loin."""
    b, w, o = uni("palissade", (.02, .20, .58), .5, Coat_Weight=.3), uni("pal_b", (.94, .94, .92), .5), uni("pal_o", (1, .42, .02), .4)
    L = []
    for i in range(int(2 * x / .92)):
        L.append(boite((-x + .46 + i * .92, y, .80), (.90, .07, 1.5), b if i % 3 else w, biseau=.01))
    L += [boite((0, y - .05, 1.52), (2 * x, .10, .10), o), boite((0, y - .05, .28), (2 * x, .10, .10), o)]
    for cx in (-2.9, -1.4, 2.4):
        L += [revolution([(0, 0), (.20, 0), (.20, .05), (.14, .05), (.03, .52), (0, .52)], o, cotes=16), revolution([(.117, .18), (.085, .32)], w, cotes=16)]
        for q in L[-2:]:
            q.location = (cx, y - 1.3, .12)
    fusion(L, "palissade", lisse=False)
    import terre as T
    ar = Copies(T.arbre(), 14, "arbres", True)
    r = np.random.default_rng(3)
    ar.pose(np.stack([np.linspace(-9, 9, 14) + r.uniform(-.4, .4, 14), r.uniform(10.5, 13, 14), 0 * np.arange(14) + .1], 1), ech=r.uniform(3.0, 4.6, 14))


def eblouit(T, S, S2, c, t, k=1.0, u=.05, v=.66, taille=1.0):
    """Les vitres qui renvoient le soleil : plaque éblouissante et étoile."""
    g = .5 + .5 * math.sin(t * 9)
    T.chaud(lambda a, b: k * np.exp(-((a - u) / .50) ** 2 - ((b - v) / .17) ** 2) * (.9 + .1 * g))
    f = T.monde(u, v)
    S.pose(f, c, .50 * k, (1 + .04 * g) * taille, avance=3)
    S2.pose(f, c, .85 * k, (1 + .10 * g) * taille, .25 + t * .12, avance=3.2)


def lueurs():
    return Sprite(4.2, (1, .52, .06), 1.0, 2.4, nom="lueur_a"), Sprite(1.9, (1, .78, .30), 2.4, 2.0, croix=1.5, nom="etoile_a")


# ------------------------------------------------------------------ 1 : le rayon fait couler la voiture
def fond(d):
    jour(.34, .26)
    rue()
    chantier()
    T = Gratte()
    T.pose((1.3, 20, 0))
    T.lames(0)
    ra = Rayon(T)
    A = Auto()
    pi = Pigeon()
    S, S2 = lueurs()
    F = Fumee(60, (.96, .94, .92), .42, .45, 2.0, g=3)
    cb = cabine()
    cb.location = (4.1, 3.5, .12)
    c = Camera(30)
    R = rot(0, 0, 27)

    def image(t):
        k = MIX(.72, 1.06, SS(t, -.2, 1.7))
        M = mat4((1.05, .55, 0), R)
        b = A.pose(M, t, k, cote=-1)
        ra.pose(M @ Vector((-.7, -.9, 1.1)), t, 1.0, .95, sol_=(.2, -.9, 0), force=5.0, tache=.8)
        pi.pose(M @ Vector((.25, .10, 1.78)), R @ rot(0, 0, 160 + 14 * math.sin(t * 3)), 1.15, tete=(14, 0, 10 * math.sin(t * 2)), avance=max(0, math.sin(t * 8)))
        F.jet(b + V(0, 0, .30), (.05, .1, 1.0), t, 1.3, .05, .30, .6, .25)
        u = t / d
        pose_cam(c, t, (0, (-.45, -5.5, 1.50), (.80, 1.0, 1.95), 29), (d, (-.05, -4.5, 1.40), (.62, .6, 1.55), 29), tremble=.15)
        eblouit(T, S, S2, c, t, 1.0)
        return dict(tour=tuple(T.monde(0, .9)), retro=tuple(b))
    return image


# ------------------------------------------------------------------ 2 : juste avec sa forme
def quartier(n=26, g=4, ech=1.0, sauf=6.5):
    """Maisons tout autour de la tour (vues de loin)."""
    r = np.random.default_rng(g)
    P = []
    for i, x in enumerate(np.linspace(-24, 24, n // 2)):
        P.append((int(r.integers(0, 4)), x, 13 + r.uniform(-2, 2), 0))
        if abs(x) > sauf:
            P.append((int(r.integers(0, 4)), x, 4 + r.uniform(-2, 2), 0))
    return Maisons(P)


def forme(d, mot=.75):
    jour(.34, .30, zenith=(.95, .42, .10), horizon=(1.0, .80, .45), contre=.9)
    sol(dalles(coul=(.66, .56, .46)), 0, 200)
    quartier()
    T = Gratte()
    T.lames(0)
    T.pose((0, 0, 0))
    lu = brille("courbe", (1, .12, .02), 1.5, "op")
    v = np.linspace(0, 1, 60)
    L = []
    for s in (-1, 1):
        o = tube([T.F(s * 1.0, x) + V(s * .06, -.22, 0) for x in v], .17, lu, cotes=10)
        o.data.attributes.new("op", "FLOAT", "POINT")
        o.visible_shadow = False
        L.append(o)
    S, S2 = lueurs()
    pi = Pigeon()
    c = Camera(32)

    def image(t):
        k = SS(t, .08, .62)
        for o in L:
            bouge(o, op=np.repeat((v <= k + .01) * 1.0, 10))
        a = math.radians(MIX(-63, -28, t / d))
        p = V(26 * math.sin(a), -26 * math.cos(a), 7.0)
        c.pose(p, (0, -.5, 8.6), 31)
        f = T.F(-1, max(.02, k)) + V(-.06, -.25, 0)
        S.pose(f, c, .8 * (k < .995) + .8 * (1 - SS(t, .62, .9)), .30, avance=2)
        S2.pose(f, c, 1.0 * (1 - SS(t, .62, .9)), .75, avance=2.2)
        T.chaud(lambda a_, b: .55 * np.exp(-((b - (t - .45) * 2.2) / .16) ** 2))
        pi.pose((-5.5 + 5 * t, -9, 10.2 + .8 * math.sin(t * 3)), rot(0, 0, -80), 2.3, aile=.05 + math.sin(t * 26))
        return dict(courbe=tuple(T.F(-1, .5)), haut=tuple(T.F(0, 1)))
    return image


# ------------------------------------------------------------------ 3 : il se gare
def gare(d, stop=1.15):
    jour(.36, .34, zenith=(.03, .28, .72))
    rue(trou=(-.01, .01), ho=None)
    h = horloge(12.5)
    h.location = (-3.3, 12.5, 0)
    A = Auto()
    b, pa, pi = monsieur(), Parapluie(), Pigeon()
    bu = bus()
    cb, bl = cabine(), boite_lettres()
    cb.location, bl.location = (2.75, 3.5, .12), (-3.4, 3.4, .12)
    F = Fumee(40, (.9, .9, .92), .30, .5, 2, g=3)
    c = Camera(30)
    K = 2.05

    def image(t):
        u = LI(t, 0, stop)
        x = .35 + 5.2 * (1 - u) ** 2.2
        fr = math.exp(-5 * max(0, t - stop)) * math.sin(max(0, t - stop) * 16) * 2.6 - 2.5 * SS(t, .5, stop) * (t < stop)
        A.pose(mat4((x, -.55, 0), rot(0, 0, 0) @ rot(0, fr, 0)), t, 0, paupiere=.1)
        bu.location = (7.5 - 4.6 * t, 1.55, 0)
        F.jet((x + 1.6, -.9, .15), (1.2, 0, .4), t, .7, .05, .30, .7, .3, debut=.3, fin=stop + .1)
        # il surgit devant la voiture, salue du chapeau, repart
        s = BACK(LI(t, 1.35, 1.65))
        m = SS(t, 2.35, 2.5)
        ph = (t - 2.35) * 12
        px = -1.0 - 1.7 * max(0, t - 2.4)
        p = V(px, -2.15, .12 + .392 * K - 1.2 * (1 - s) * (t < 1.7) + .03 * abs(math.sin(ph)) * m)
        R = rot(0, 0, 180 - 80 * m)
        sal = SS(t, 1.65, 1.85) * (1 - SS(t, 2.2, 2.4))
        pi1, pi2 = pas(ph, m)
        g = (-.25, .10, .03)
        bra = MIX(V(.22, .08, .04), V(.20, .12, .47), sal)
        b.pose(p, R, K, (g, bra, pi1 if m else DEB[2], pi2 if m else DEB[3]), bouche=.35 + .3 * sal, yeux=1.05, sourcil=.1, regard=(0, .1), tete=(6 * sal, -7 * sal, 0))
        for o in (*b.chapeau, *b.L.values()):
            if t < 1.33:
                o.hide_render = True
            elif not o.name.startswith(("mr_lun",)):
                o.hide_render = False
        sans_lunettes(b), b.met_casque(False), sans_lunettes(b)
        b.racine.hide_render = t < 1.33
        for o in b.racine.children_recursive:
            if t < 1.33:
                o.hide_render = True
        for o in b.chapeau:
            o.location = (.02 * sal, -.012, .245 + .10 * sal)
        pa.pose(mat4(dans(p, R, K, g) + V(0, -.04, 0), rot(180 - 6, 0, 0), .78 * K), 0)
        for o in pa.e.children:
            o.hide_render = bool(t < 1.33)
        q = SS(t, 1.75, 2.45)
        pi.pose(V(.85, -.55, 1.78) + (1 - q) * V(3.0, -1, 2.6), rot(0, 0, 130 + 40 * (q > .98)), 1.15, aile=(.05 + math.sin(t * 28)) if q < .98 else 0, tete=(0, 0, 15 * math.sin(t * 5)))
        pose_cam(c, t, (0, (.3, -8.9, 2.0), (.3, 0, 2.95)), (1.3, (-.2, -8.0, 1.7), (.0, 0, 2.35)), (d, (-.55, -7.2, 1.6), (-.25, 0, 2.0)), tremble=.1)
        return dict(horloge=(-3.3, 11, 9.5), mr=tuple(p + V(0, 0, 1.4)), auto=(.35, -1, 1.6))
    return image


# ------------------------------------------------------------------ 4 : le rétroviseur a fondu
def retour(d, tombe=1.93):
    jour(.34, .30, sol_=4.0)
    rue(trou=(-.01, .01), ho=None)
    A = Auto()
    b, pa, pi = monsieur(), Parapluie(), Pigeon()
    cb = cabine()
    cb.location = (2.3, 3.5, .12)
    F = Fumee(50, (.95, .93, .90), .4, .45, 2.2, g=3)
    E = Eclats(40, A.pe, g=5)
    ek = np.random.default_rng(3).normal(0, 1, (40, 3))
    ch = lampe((-2.2, -3.4, 3.2), 260, (1, .55, .16), .6)
    c = Camera(30)
    K = 2.05
    R = rot(0, 0, 14)
    M = mat4((.55, .2, 0), R)

    def image(t):
        f = MIX(.80, 1.0, SS(t, 0, 1.7))
        bt = A.pose(M, t, .85, retro=f, cote=-1, tombe=max(0, t - tombe), flaque=.9)
        ar = SS(t, .0, .40)
        p = V(-2.6 + 1.25 * ar, -1.75, .392 * K + .04 * abs(math.sin(t * 12)) * (1 - ar))
        Rb = rot(0, 0, -90 - 36)
        ch_ = SS(t, tombe + .05, tombe + .2)
        to = SS(t, .75, 1.05) * (1 - SS(t, tombe - .05, tombe + .1))
        pv = bt + V(-.12, -.12, .12)
        l = np.array(Rb.transposed() @ Vector(pv - p)) / K
        l = l / max(1, np.linalg.norm(l - V(.135, 0, .245)) / .27)
        md = MIX(MIX(V(.20, .10, .06), V(.23, .22, .20 + .02 * math.sin(t * 9)), to), V(.14, .17, .38), ch_)
        mg = MIX(V(-.22, .06, .02), V(-.14, .17, .38), ch_)
        b.pose(p + V(0, 0, .22 * math.sin(np.clip((t - tombe - .08) / .35, 0, 1) * math.pi)), Rb, K, (mg, md, *(pas(t * 12, 1 - ar) if ar < .98 else DEB[2:])), bouche=.15 + .25 * to + .8 * ch_, yeux=1.05 + .15 * to + .30 * ch_, regard=(-.2, -.3 * (1 - ch_)), sourcil=.3 + .7 * ch_, tete=(10 * (1 - ch_), 0, -14 + 14 * ch_))
        pa.pose(mat4((-3.05, -1.2, .0), rot(0, 8, 0), 1.5) if ch_ < .01 else mat4((-3.05 - .3 * ch_, -1.2, .1 * (1 - ch_)), rot(0, 8 - 80 * ch_, 0), 1.5), 0)
        pa.e.matrix_world = mat4((-2.05, -2.1, 1.62 * 1), rot(180, 0, 0), 1.5) if ch_ < .01 else mat4((-2.05 - .5 * ch_, -2.1, 1.62 - 1.55 * ch_ ** 2), rot(180, -80 * ch_, 0), 1.5)
        po = M @ Vector((-.25, -.25, 1.80))
        pi.pose(po, R @ rot(0, 0, 155), 1.2, tete=(30 - 10 * ch_, 0, 10 * math.sin(t * 2)), lun=SS(t, tombe + .1, tombe + .25), yeux=1 + .3 * ch_, regard=(-.2, -.6), aile=.35 * ch_ * (1 + .5 * math.sin(t * 30)) if ch_ > .02 else 0)
        F.jet(bt + V(.1, .25, .55), (.05, .25, 1.0), t, 1.3, .04, .22, .5, .2)
        e = t - tombe - .44
        zs = np.array(M @ Vector((-.62, -1.27, .05)))
        E.pose(zs + np.stack([ek[:, 0] * .9, ek[:, 1] * .6, np.abs(ek[:, 2]) * 2.2], 1) * max(0, e) - V(0, 0, 1) * 4.9 * max(0, e) ** 2, ek[:, 0] * 9 * max(0, e), .06 * (e > 0) * (e < .7))
        pose_cam(c, t, (0, (-.9, -7.2, 1.9), (-.20, 0, 1.45)), (tombe - .15, (-.35, -5.6, 1.75), (-.22, 0, 1.28)), (d, (-.45, -6.0, 1.75), (-.25, 0, 1.15)), tremble=.1 + .6 * math.exp(-6 * abs(e)) * (e > 0))
        return dict(retro=tuple(bt), mr=tuple(p + V(0, 0, 1.3)))
    return image


# ------------------------------------------------------------------ 5 : une tour pas finie, creuse comme une cuillère
def tour(d, leve=.55):
    jour(.34, .40, zenith=(.02, .22, .66), horizon=(.42, .78, 1.0))
    rue()
    chantier()
    T = Gratte()
    T.pose((0, 19, 0))
    T.lames(0)
    b, pa, pi = monsieur(), Parapluie(), Pigeon()
    S, S2 = lueurs()
    ca = fusion([boite((0, 0, 0), (1.3, .5, .28), uni("beton_c", (.66, .64, .60), .8)), tube([(-.5, 0, .1), (0, 0, 1.0), (.5, 0, .1)], .02, uni("noir_bl", (.01, .01, .012), .4))], "charge")
    fi = tube([(0, 0, 0), (0, 0, 6)], .03, uni("cable_g", (.05, .05, .06), .5))
    c = Camera(28)
    K = 2.05

    def image(t):
        p, R = V(.55, -2.4, .12 + .392 * K), rot(0, 0, 8)
        l = BACK(LI(t, .15, .5))
        md = MIX(V(.22, .05, .05), V(.36, .10, .40), l)
        b.pose(p, R, K, (V(-.22, .02, .03) + V(-.02, 0, .01) * math.sin(t * 4), md, DEB[2], DEB[3]), tete=(-26 * SS(t, .1, .6), 0, -6), yeux=1.2)
        pa.pose(mat4(dans(p, R, K, md), R @ rot(-28, 22, 0), .8 * K), 0)
        bpy.context.view_layer.update()
        h = np.array(b.tete.matrix_world @ Vector((0, -.02, .44)))
        pi.pose(h, R @ rot(0, 0, 30 * math.sin(t * 2)), 1.0, tete=(-30, 0, 0), avance=max(0, math.sin(t * 9)))
        a = math.radians(-160 + 46 * t)
        T.fl.rotation_euler = (0, 0, a)
        q = np.array(T.M @ (Vector(T.fl.location) + Matrix.Rotation(a, 3, "Z") @ Vector((4.3, 0, 3.4))))
        ca.location, fi.location = q - V(0, 0, 4.0 - .6 * t), q - V(0, 0, 3.2 - .6 * t) + V(0, 0, 0)
        fi.scale = (1, 1, (3.5 - .6 * t) / 6)
        pose_cam(c, t, (0, (-.5, -7.2, 1.0), (.25, 0, 2.6), 27), (d, (-.7, -7.6, .75), (-.05, 0, 3.45), 26))
        eblouit(T, S, S2, c, t, .55, .1, .62, .7)
        return dict(haut=tuple(T.monde(-.3, .97)), mr=tuple(p))
    return image


def cuillere(d, pose_=.34):
    jour(.34, .30, zenith=(.01, .26, .34), horizon=(.30, .80, .74), contre=1.0)
    sol(dalles(coul=(.66, .60, .50)), 0, 200)
    quartier()
    T = Gratte()
    T.lames(0)
    T.pose((-4.4, 0, 0), rot(0, 0, 0))
    me = metal("or_cu", (1.0, .60, .14), .14, 0, .05, objet=True)
    # cuillère : cuilleron creux vers −y, manche vers le bas
    n, m = 40, 48
    k, a = np.linspace(.001, 1, n)[:, None], np.linspace(0, 2 * np.pi, m + 1)[None]
    eg = 1 - .16 * np.sin(a)
    X, Z = 3.5 * k * np.cos(a) * eg, 4.6 * k * np.sin(a)
    Yc = -1.75 * k ** 2.2 + 0 * a
    av = np.stack([X, Yc, Z + 0 * a], -1)
    ar = np.stack([X * 1.03, Yc + .26 * (1 - k ** 6) + .02, Z * 1.03 + 0 * a], -1)
    L = [maillage("cuil", av.reshape(-1, 3), grille(m + 1, n), me), maillage("cuil2", ar.reshape(-1, 3), grille(m + 1, n), me)]
    L.append(fuseau([(0, -1.60, -4.4), (0, -1.0, -5.6), (0, -.5, -8.0), (0, -.45, -11.6)], [.95, .60, .62, 1.10], [.16, .20, .17, .14], me, haut=(0, 1, 0)))
    L.append(tube(np.stack([3.52 * np.cos(a[0]) * eg[0], np.full(m + 1, -1.76), 4.62 * np.sin(a[0])], 1), .09, me, cotes=10))
    cu = famille("cuillere", L)
    Fo = Fumee(50, (1, .90, .84), .5, .4, .5, g=3)
    S, S2 = lueurs()
    pi = Pigeon()
    c = Camera(32)

    def image(t):
        e = t - pose_
        h = 9 * (1 - min(1, t / pose_)) ** 1.0 * (t < pose_) + .7 * abs(math.sin(max(0, e) * 13)) * math.exp(-7 * max(0, e))
        cu.matrix_world = mat4((5.0, 0, 11.4 + h), rot(0, 2.5 * math.sin(max(0, e) * 14) * math.exp(-5 * max(0, e)), 0) @ rot(0, 0, 0), .98)
        Fo.eclate((5.0, -.6, .3), e, 3.2, .3, 1.1, .8, 1.0, .3, .25)
        an = math.radians(MIX(-34, -16, t / d))
        c.pose((31 * math.sin(an), -31 * math.cos(an), 6.5), (.2, 0, 7.6), 30, tremble=1.0 * math.exp(-7 * max(0, e)) * (e > 0), t=t)
        g = SS(t, .55, .85) * (1 - SS(t, 1.1, 1.3))
        v = .25 + .6 * SS(t, .5, 1.2)
        T.chaud(lambda a_, b: .8 * g * np.exp(-((b - v) / .10) ** 2))
        S.pose((5.0, -1.6, 11.4 - 3.5 + 7 * (v - .25) / .6), c, g * .6, .5, avance=1.5)
        S2.pose((5.0, -1.6, 11.4 - 3.5 + 7 * (v - .25) / .6), c, g * .9, .9, avance=1.7)
        pi.pose((5.0, -.9, 16.05 + .98 * 0 + h), rot(0, 0, 170), 2.6, aile=(.3 + math.sin(t * 28)) * (e < .25) if e < .25 else 0, tete=(25, 0, 0))
        return dict(tour=tuple(T.monde(0, 1)), cuil=(5.0, 0, 15.5))
    return image


# ------------------------------------------------------------------ 6 : tout le soleil au même endroit
class Traits:
    """Traits de lumière A → B qui avancent : pose(A, B, s0, s1) montre le morceau s0..s1 de chaque trait."""

    def __init__(self, n, coul=(1, .62, .10), force=1.9, r=.05, nom="traits_l"):
        self.n, self.r = n, r
        f = np.array([(q * 8 + j, q * 8 + (j + 1) % 4, q * 8 + 4 + (j + 1) % 4, q * 8 + 4 + j) for q in range(n) for j in range(4)])
        self.o = maillage(nom, np.zeros((n * 8, 3)), f, brille(nom, coul, force, "op"), attrs=("op",))
        self.o.visible_shadow = self.o.visible_diffuse = False

    def pose(self, A, B, s0, s1, op=1.0, op1=None):
        A, B = np.asarray(A, float), np.asarray(B, float)
        s0, s1 = (np.broadcast_to(np.asarray(s, float), (self.n,))[:, None] for s in (s0, s1))
        d = B - A
        u = d / (np.linalg.norm(d, axis=1)[:, None] + 1e-9)
        x = np.cross(u, [.13, .02, 1.0])
        x /= np.linalg.norm(x, axis=1)[:, None]
        y = np.cross(u, x)
        P = np.stack([A + d * s for s in (s0, np.maximum(s0, s1))], 1)
        K = np.stack([x, y, -x, -y], 1)[:, None] * self.r
        bouge(self.o, (P[:, :, None] + K).reshape(-1, 3), op=np.tile(np.repeat([op, op if op1 is None else op1], 4), self.n))


def coupe_ville():
    """Maquette vue de l'est : la tour à droite (nord), la rue, les maisons, le soleil au sud (à gauche)."""
    g = Mat('pelouse')
    q = g.bruit(pos(g), .35, 5)
    sol(g.fin(g.principe(g.melange(g.plage(q, .3, .7), (.10, .30, .05), (.22, .46, .09)), .9)), -.01, 200)
    plat(-60, 60, -19.6, -12.2, .01, dalles())
    bi = bitume()
    plat(-60, 60, -18.6, -13.4, .02, bi)
    bb = uni("bande_r", (.88, .88, .84), .7)
    fusion([boite((i * 2.2, -16, .03), (1.1, .12, .01), bb) for i in range(-9, 10)], "bandes", lisse=False)
    P = []
    for i, x in enumerate(np.arange(-16.5, 17, 3.3)):
        if x < 3:
            P += [(i % 4, x, -22.0, 180), ((i + 2) % 4, x, -25.5, 180)]
        if x < -6:
            P.append(((i + 1) % 4, x, -9.0, 0))
    Maisons(P)
    Maisons([(i % 4, -9.0 - 3.3 * (i % 2), -4.5 + 3.3 * (i // 2), 90) for i in range(6)])
    import terre as Te
    ar2 = Copies(Te.arbre(), 9, 'arbres2', True)
    ar2.pose([(x, y, 0) for x, y in ((5.5, -9.5), (6.5, -6.5), (7.5, -3), (9, -8), (5.8, -20.5), (8, -21.5), (11, -10.5), (-4.5, -10.0), (-6, -7.5))], ech=np.linspace(2.4, 3.6, 9)[[3, 5, 1, 7, 2, 8, 4, 0, 6]])
    ar = Copies(Te.arbre(), 16, "arbres", True)
    r = np.random.default_rng(5)
    ar.pose(np.stack([np.linspace(-14, -4, 16), r.uniform(-7.5, -4.5, 16), 0 * np.arange(16)], 1), ech=r.uniform(2.6, 4.2, 16))


SOL = V(.0, -.80, .62) / np.linalg.norm([.0, -.80, .62])                          # direction du soleil


def rayons(d):
    jour(.36, .18, zenith=(.02, .16, .50), horizon=(.16, .52, .80), sol_=3.6)
    coupe_ville()
    T = Gratte()
    T.lames(0)
    T.pose((0, -3, 0))
    A = Auto(retro=False)
    A.pose(mat4((-1.0, -14.6, .02), rot(0, 0, 0)))
    r = np.random.default_rng(4)
    G = np.array([(u, v) for v in np.linspace(.16, .94, 8) for u in (-.75, -.25, .25, .75)])
    C = np.array([T.monde(u, v) for u, v in G]) + V(0, -.12, 0)
    Pf = np.array([-.6, -15.0, .3])
    n = len(G)
    a, b_ = Traits(n, (1, .70, .14), 1.7, .075, "arrive"), Traits(n, (1, .34, .01), 1.7, .085, "repart")
    ra = Rayon(T, n=4)
    so, h1 = sphere((0, 0, 0), 2.2, brille("soleil_r", (1, .66, .08), 1.7), s=48), Sprite(6.5, (1, .55, .08), 1.1, 2.0, nom="halo_s")
    S, S2 = lueurs()
    F = Fumee(40, (.96, .94, .92), .42, .45, 1.2, g=3)
    dl = .30 * r.random(n)
    c = Camera(30)

    def image(t):
        s1 = np.clip((t - .10 - dl) / .55, 0, 1)
        s2 = np.clip((t - .72 - dl * 1.6) / .62, 0, 1)
        a.pose(C + SOLH * 16.5, C, 0, s1, .10, .85)
        b_.pose(C, np.tile(Pf, (n, 1)), 0, s2, .35, 1.0)
        k = SS(t, 1.30, 2.1)
        ra.pose(Pf, t, k, .5 + 1.1 * k, sol_=(Pf[0], Pf[1], 0), force=7 * k, traits=0, z=.07)
        u = t / d
        pose_cam(c, t, (0, (36, -12, 11.5), (0, -9.0, 10.6), 30), (.8, (35, -15, 11.5), (0, -9.0, 9.9), 30), (d, (27, -22, 10.5), (0, -10.6, 7.2), 30))
        pz = C.mean(0) + SOLH * 17.5
        so.location = pz
        h1.pose(pz, c, .9, 1 + .03 * math.sin(t * 6))
        T.chaud(lambda x, v: .55 * SS(t, .5, .9) * (.75 + .25 * np.sin(x * 9 + v * 20 + t * 9)))
        S.pose(Pf + V(0, 0, .6), c, k * 1.0, .9, avance=1.5)
        S2.pose(Pf + V(0, 0, .6), c, k * 1.0, 1.25 + .1 * math.sin(t * 20), t, avance=1.7)
        F.jet(Pf + V(0, 0, 1.2), (.1, .1, 2.2), t, 1.2, .2, .9, .7, .25, debut=1.7)
        return dict(point=tuple(Pf), soleil=tuple(pz), tour=tuple(T.monde(0, .5)))
    return image


# ------------------------------------------------------------------ 7 : l'œuf
def journaliste(nom="jo"):
    b = Bonhomme(nom, (1.0, .62, .03), "aventurier", peau=(.55, .30, .17), cheveux=(.03, .018, .012))
    sans_lunettes(b)
    m, r = uni("feutre", (.42, .22, .09), .75), uni("ruban_f", (.03, .03, .04), .6)
    o = revolution([(0, .165), (.05, .175), (.105, .17), (.128, .12), (.142, .03), (.15, .012), (.20, .0), (.255, .012), (.252, -.002), (.20, -.014), (.13, -.014), (0, -.01)], m, cotes=48)
    q = tube(np.stack([.146 * np.cos(np.linspace(0, 6.2832, 41)), .146 * np.sin(np.linspace(0, 6.2832, 41)), np.full(41, .040)], 1), .017, r, cotes=8)
    w = boite((.13, .05, .085), (.06, .012, .09), uni("carte_p", (.96, .95, .90), .5), biseau=.004)
    w.rotation_euler = (-.2, .15, -.5)
    for x in (o, q, w):
        x.parent, x.location, x.rotation_euler = b.tete, (0, -.012, .245), (-.05, -.10, 0)
    w.location = (.115, .09, .335)
    ec = uni("echarpe_j", (.02, .35, .62), .8)
    t_ = tube(np.stack([.115 * np.cos(np.linspace(0, 6.2832, 33)), .102 * np.sin(np.linspace(0, 6.2832, 33)), np.full(33, .300)], 1), .030, ec, cotes=12)
    p = boite((-.05, .122, .20), (.07, .03, .18), ec, biseau=.012)
    for x in (t_, p):
        x.parent = b.racine
    return b


def oeuf(d, tombe=.55, cuit=1.15):
    jour(.34, .26)
    rue()
    chantier()
    T = Gratte()
    T.pose((-.3, 20, 0))
    T.lames(0)
    ra = Rayon(T, n=26)
    S, S2 = lueurs()
    b, pi = journaliste(), Pigeon()
    fo = uni("fonte_p", (.020, .022, .028), .28, .5, Coat_Weight=.5)
    po = famille("poele", [revolution([(0, .02), (.52, .02), (.60, .05), (.70, .19), (.735, .195), (.73, .175), (.63, .02), (.54, -.02), (0, -.02)], fo, cotes=56), fuseau([(.62, 0, .14), (.90, 0, .20), (1.45, 0, .25)], [.05, .055, .065], [.03, .03, .035], bois("manche_o", (.55, .26, .09), (.34, .14, .04), 3), haut=(0, 0, 1))])
    M = mat4((-.15, -2.95, .16), rot(0, 0, 24))
    po.matrix_world = M
    an, kk = np.linspace(0, 2 * np.pi, 72, endpoint=False), np.linspace(0, 1, 22)[:, None]
    bm = Mat("blanc_o")
    q = bm.attr("cuit")
    bm.fin(bm.principe(bm.melange(q, (.95, .80, .42), (.97, .97, .94)), .22, Coat_Weight=.6, Subsurface_Weight=.1))
    bo = maillage("blanc_o", np.zeros((72 * 22, 3)), np.array([(i * 72 + j, i * 72 + (j + 1) % 72, (i + 1) * 72 + (j + 1) % 72, (i + 1) * 72 + j) for i in range(21) for j in range(72)]), bm.m, attrs=("cuit",))
    ja = sphere((0, 0, 0), .17, uni("jaune_o", (1, .46, .01), .12, Coat_Weight=1, Subsurface_Weight=.2), s=32)
    cm = uni("coquille", (.93, .66, .46), .5)
    cq = []
    for s in (-1, 1):
        o = sphere((0, 0, 0), .15, cm, s=28)
        co = lit_co(o)
        zz = .02 * np.sin(np.arctan2(co[:, 1], co[:, 0]) * 9)
        co[:, 2] = np.where(co[:, 2] * s < zz * s, zz, co[:, 2] * 1.25)
        bouge(o, co)
        cq.append(o)
    G = Points("huile", 60, uni("huile", (1, .80, .30), .1, emission=.5, Coat_Weight=1))
    gk = np.random.default_rng(4).random((60, 5))
    F = Fumee(70, (1, .98, .95), .42, .5, 2.0, g=3)
    c = Camera(30)
    K = 2.05
    ce = np.array(M @ Vector((0, 0, .06)))

    def image(t):
        ra.pose(ce + V(0, 0, .1), t, 1.0, .85, sol_=(ce[0], ce[1], 0), force=3.2, z=.14, tache=.5, traits=.35, voile=.35)
        # il est accroupi derrière la poêle
        p, R = V(.80, -1.75, .12 + .30 * K), rot(0, 0, 180 - 26)
        re = BACK(LI(t, .85, 1.1))
        ou = SS(t, .22, .40)
        w = ce + V(0, .05, 1.05)
        l = np.array(R.transposed() @ Vector(w + V(.16 + .12 * ou, .12, .05) - p)) / K
        mg = np.array(R.transposed() @ Vector(np.array(M @ Vector((1.40, 0, .28))) - p)) / K
        md = MIX(l, V(.25, .17, .40), re)
        b.pose(p + V(0, 0, .03 * abs(math.sin(t * 9)) * re), R, K, (md * [1, 1, 1] if False else V(-.20, .17, .05) if False else mg, md, (-.13, .16, -.27), (.13, .10, -.27)), bouche=.25 + .6 * re, yeux=1.05 + .15 * re, regard=(.15 * (1 - re), -.7 * (1 - re)), sourcil=.3 + .3 * re, tete=(16 * (1 - re), 6 * re, 10 * (1 - re)))
        for s, o in zip((-1, 1), cq):
            f = max(0, t - .55)
            pp = w + V(s * (.03 + .16 * ou), 0, 0) + V(s * 1.3 * f, -.2 * f, 1.0 * f - 4.9 * f * f)
            o.matrix_world = mat4((pp[0], pp[1], max(.2, pp[2])), rot(0, s * (90 * 0 + 55 * ou + 300 * f), 0), 1.0)
        y = w + V(0, -.02, -.05)
        z0 = ce[2] + .10
        fa = LI(t, .30, tombe)
        zj = MIX(y[2], z0, fa ** 2)
        e = max(0, t - tombe)
        sq = 1 - .35 * math.exp(-9 * e) * (e > 0) * math.cos(e * 26)
        ja.location, ja.scale = (ce[0] + .03, ce[1], zj + .01), (1 + .25 * (1 - sq) + .12, 1 + .25 * (1 - sq) + .12, .62 * sq if e else 1)
        ja.hide_render = bool(t < .25)
        k = OUT(min(1, e / .28)) * (1 - .05 * SS(t, cuit, cuit + .3))
        cu = SS(t, tombe + .05, cuit + .15)
        rr = (.47 + .05 * np.sin(an * 3 + 1) + .035 * np.sin(an * 7) * (1 + cu) + .012 * np.sin(an * 15 + t * 30) * cu) * max(k, .001)
        H = .03 + .022 * np.sqrt(np.clip(1 - kk ** 4, 0, 1)) + cu * .022 * np.sin(kk * 15 + an * 4 + t * 22) * kk
        bouge(bo, np.stack([ce[0] + kk * rr * np.cos(an), ce[1] + kk * rr * np.sin(an), ce[2] - .03 + H], -1).reshape(-1, 3), cuit=np.full(72 * 22, cu))
        bo.hide_render = bool(e <= 0)
        ag = (gk[:, 0] + t * 2.1) % 1
        G.pose(ce + np.stack([(.40 + .25 * ag) * np.cos(gk[:, 1] * 6.28), (.40 + .25 * ag) * np.sin(gk[:, 1] * 6.28), .05 + (1.1 + gk[:, 2]) * ag * .5 - 1.1 * ag ** 2], 1), (.010 + .018 * gk[:, 3]) * (t > tombe + .1))
        F.jet(ce + V(0, 0, .15), (.05, .05, 1.0), t, 1.2, .05, .24, .42 * SS(t, tombe, tombe + .3), .28)
        # le pigeon découvre que c'est un œuf
        ho = SS(t, tombe + .35, tombe + .55)
        pi.pose((-1.30, -2.35, .12 + .25 * math.sin(np.clip((t - tombe - .35) / .3, 0, 1) * math.pi)), rot(0, 0, -128 - 30 * ho), 1.45, tete=(22 * (1 - ho), 0, -8 + 20 * ho * math.sin(t * 22) * .4), lun=ho, yeux=1 + .35 * ho, regard=(.0, -.5 * (1 - ho)), aile=.40 * ho + .1 * math.sin(t * 30) * ho if ho > .02 else 0)
        pose_cam(c, t, (0, (-.55, -7.0, 2.15), (-.05, 0, 1.55), 30), (tombe + .1, (-.40, -6.1, 2.15), (-.05, 0, 1.25), 30), (d, (-.30, -5.9, 2.25), (-.05, 0, 1.15), 30), tremble=.12)
        eblouit(T, S, S2, c, t, 1.0, taille=.9)
        return dict(oeuf=tuple(ce), jo=tuple(p + V(0, 0, 1.3)), pig=(-1.3, -2.3, 1.3))
    return image


# ------------------------------------------------------------------ 8 : attends…
def attends(d):
    jour(.34, .30)
    rue(trou=(-.01, .01), ho=None, meuble=False)
    b, j, pi, pa = monsieur(), journaliste(), Pigeon(), Parapluie()
    cb = cabine()
    cb.location = (-2.5, 3.4, .12)
    bl = boite_lettres()
    bl.location = (2.2, 3.3, .12)
    c = Camera(34)
    K = 2.25
    pl = lampe((-2.5, -5.5, 3.5), 240, (1, .86, .66), 1.0)

    def image(t):
        a = BACK(LI(t, .04, .22))                                              # les têtes se tournent vers toi
        h = BACK(LI(t, .50, .72))
        for q, x, s, rg in ((b, -.62, 1, 1), (j, .72, -1, -1)):
            p = V(x, -2.6 - .1 * (q is j), .12 + .392 * K + .03 * h)
            R = rot(0, 0, 180 - s * 16 * (1 - a) * 2)
            mains = ((-.21 - .12 * h, .06 + .10 * h, .03 + .22 * h), (.21 + .12 * h, .06 + .10 * h, .03 + .22 * h), DEB[2], DEB[3])
            if q is b:
                mains = (mains[0], (.24, .10, .06), *DEB[2:])
            q.pose(p, R, K, mains, bouche=.2 + .5 * abs(math.sin(t * 13)) * (t > .1) * (t < 1.25) * (1 if q is b else .25), yeux=1.05 + .30 * a, regard=(s * .7 * (1 - a), 0), sourcil=.3 + .7 * a, tete=(2 + 5 * a, s * 9 * h, s * 42 * (1 - a)))
            if q is b:
                pa.pose(mat4(dans(p, R, K, mains[1]) + V(0, -.05, 0), rot(174, 0, 0), .78 * K), 0)
        lu = BACK(LI(t, .95, 1.12))
        pi.pose((.06, -3.35, .12), rot(0, 0, 180 + 60 * (1 - a)), 1.55, tete=(-6, 14 * lu, 0), lun=lu, yeux=1.05, avance=.5 * h, regard=(0, 0))
        u = t / d
        c.pose((.05, -7.9 + .9 * u, 1.85), (.05, 0, 1.60), 35)
        return dict(mr=(-.6, -2.6, 2.4), pig=(.06, -3.3, 1.1))
    return image


# ------------------------------------------------------------------ 9 : des lames pour faire de l'ombre
def architecte(nom="ar"):
    b = Bonhomme(nom, (1.0, .25, .02), "aventurier", peau=(.84, .52, .36), cheveux=(.50, .48, .46))
    sans_lunettes(b)
    j, g = uni("casque_j", (1, .68, .02), .25, Coat_Weight=.8), uni("crayon", (.02, .40, .80), .4)
    L = [revolution([(0, .175), (.07, .165), (.125, .125), (.155, .06), (.163, .0), (.170, -.012), (.150, -.012), (0, -.005)], j, cotes=48), fuseau([(0, .10, -.005), (0, .20, -.012), (0, .245, -.02)], [.13, .11, .05], [.010, .010, .006], j, n=12, cotes=18), fuseau([(0, -.13, .05), (0, 0, .182), (0, .13, .06)], .022, .022, j, haut=(1, 0, 0), n=20, cotes=10)]
    for o in L:
        o.parent, o.location, o.rotation_euler = b.tete, (0, -.016, .238), (.06, 0, 0)
    o = tube([(.152, -.08, .20), (.158, .14, .165)], .011, g, cotes=6)
    o.parent = b.tete
    b.chapeau = L
    return b


def atelier(mur=(.02, .30, .34), table=.80, plans_=(.02, .12, .42)):
    """Bureau : mur coloré, plans bleus épinglés, étagère, grande table en bois."""
    rendu(.38)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.62, .66, .85), .42), m.sortie.inputs[0])
    boite((0, 2.9, 2.5), (14, .2, 9), uni("mur_a", mur, .8))
    boite((0, 2.76, .45), (14, .10, .9), uni("soubass", tuple(min(1, x * 1.9 + .03) for x in mur), .6), biseau=.02)
    boite((0, -2, -.05), (14, 12, .1), bois("parquet", (.50, .26, .11), (.32, .15, .05), .5, axe=1))
    pb, li, pu = uni("plan_b", plans_, .7), uni("plan_l", (.80, .90, 1), .6, emission=.25), uni("punaise", ROUGE, .3)
    L = []
    for x, z, w, h in ((-2.05, 3.15, 1.5, 2.0), (-.15, 3.7, 1.3, 1.2), (1.75, 3.25, 1.5, 1.9)):
        L += [boite((x, 2.78, z), (w, .02, h), pb), sphere((x, 2.75, z + h * .46), .045, pu, s=10)]
        for s in (-1, 1):
            v = np.linspace(0, 1, 10)
            L.append(tube(np.stack([x + s * w * .25 * (.8 + .34 * v ** 1.35), 0 * v + 2.76, z - h * .36 + h * .66 * v], 1), .012, li, cotes=4))
        for v in np.linspace(0, 1, 9):
            k = w * .25 * (.8 + .34 * v ** 1.35)
            L.append(tube([(x - k, 2.76, z - h * .36 + h * .66 * v), (x + k, 2.76, z - h * .36 + h * .66 * v)], .007, li, cotes=4))
    fusion(L, "plans", lisse=False)
    bo = bois("table", (.72, .42, .18), (.48, .24, .08), .8)
    boite((0, 0, table - .07), (4.6, 1.9, .14), bo, biseau=.03)
    for x in (-2.1, 2.1):
        for y in (-.8, .8):
            boite((x, y, (table - .14) / 2), (.16, .16, table - .14), bo, biseau=.02)
    # lampe suspendue, règle, crayons, papiers
    ro = uni("lampe_s", (.95, .62, .03), .3, Coat_Weight=.6)
    L = [revolution([(.05, 0), (.12, -.02), (.42, -.30), (.40, -.31), (.08, -.05)], ro, cotes=36), tube([(0, 0, 0), (0, 0, 3)], .012, ro, cotes=5)]
    for o in L:
        o.location = (2.35, 1.2, 4.0)
    pa = uni("papier", (.95, .94, .90), .8)
    for x, y, a in ((1.75, -.55, 12), (1.55, -.35, -9), (-2.0, .5, 20)):
        o = boite((x, y, table + .008), (.62, .44, .012), pa)
        o.rotation_euler = (0, 0, math.radians(a))
    for i, k in enumerate(((.95, .05, .05), (.02, .5, .3), (1, .6, .03))):
        tube([(1.35 + .1 * i, -.72 + .05 * i, table + .035), (1.85 + .1 * i, -.62 - .04 * i, table + .035)], .022, uni(f"cr{i}", k, .4), cotes=6)
    lampe((-2.8, -2.8, 4.6), 420, (1, .86, .66), .7)
    lampe((3.2, -.6, 4.2), 190, (.55, .75, 1), .6)
    lampe((.3, 2.0, 4.6), 120, (1, .7, .4), .5)
    return table


def petit_soleil(p):
    """Une boule-soleil sur pied, pour la maquette."""
    o = sphere(p, .26, brille("soleil_m", (1, .66, .10), 1.9), s=32)
    L = [tube([(p[0], p[1], .8), (p[0], p[1], p[2] - .25)], .022, metal("pied_s", (.8, .8, .82), .2), cotes=8), revolution([(0, 0), (.20, 0), (.18, .04), (0, .05)], metal("pied_s", (.8, .8, .82), .2), cotes=28)]
    L[1].location = (p[0], p[1], .8)
    return o


def maquette(T, P0, k=.135, rot_=0.0):
    T.pose(P0, rot(0, 0, rot_), k)


def lames(d, mot=1.55):
    z = atelier()
    T = Gratte(lames=dict(pasj=3, prof_=1.5, ep=.22, coul=(1.0, .80, .48)))
    maquette(T, (-.35, .25, z), .135, 12)
    ps = V(-1.30, -1.0, 2.95)
    petit_soleil(ps)
    hs = Sprite(.8, (1, .60, .10), 1.0, 2.0, nom="halo_m")
    b, pi = architecte(), Pigeon()
    n = 12
    g = np.array([(u, v) for v in np.linspace(.3, .9, 4) for u in (-.6, 0, .6)])
    C = np.array([T.monde(u, v) for u, v in g])
    a = Traits(n, (1, .66, .14), 1.7, .010, "arrive")
    ra = Rayon(T, n=18, ech=.16)
    au = Auto(retro=False)
    au.pose(mat4((-.55, -.72, z), rot(0, 0, 20), .115))
    c = Camera(32)
    K = 2.15
    nl = len(T.lJ)
    sc = uni("socle", (.94, .94, .92), .4)
    boite((-.35, .25, z + .02), (1.6, 1.3, .05), sc, biseau=.015)

    def image(t):
        ti = mot + .62 * np.arange(nl) / nl
        k = np.array([BACK(LI(t, x, x + .18)) for x in ti])
        T.lames(k, (0, -6, 2))
        om = SS(t, mot + .1, mot + .7)
        a.pose(np.tile(ps, (n, 1)), C + V(0, -.01, 0), .12, 1, .15, .8)
        ra.pose((-.55, -.72, z + .12), t, 1 - om, .20, z=z + .03, force=3.5, tache=.8)
        T.chaud(lambda u, v: .55 * (1 - om) * np.exp(-((v - .65) / .2) ** 2))
        hs.pose(ps, c, .8, 1 + .04 * math.sin(t * 7))
        # l'architecte : surgit, présente, puis très fier
        s = BACK(LI(t, .02, .30))
        fi = SS(t, 2.25, 2.45)
        p, R = V(1.12, .55, .392 * K - .9 * (1 - s)), rot(0, 0, 180 - 20)
        po = SS(t, mot - .35, mot) * (1 - fi)
        mg = MIX(MIX(V(-.20, .12, .06), V(-.30, .12, .30 + .02 * math.sin(t * 12)), po), V(-.19, .08, .10), fi)
        md = MIX(MIX(V(.22, .14, .40), V(.20, .12, .10), SS(t, .55, .8)), V(.19, .08, .10), fi)
        b.pose(p, R, K, (mg, md, *DEB[2:]), bouche=.25 + .35 * abs(math.sin(t * 10)) * (t < 2.3), yeux=1.05 - .25 * fi, regard=(-.6 * po, .1), sourcil=.15 - .2 * fi, tete=(-2 - 8 * fi, 0, 16 * po))
        pi.pose((-1.45, -.35, z), rot(0, 0, 180 + 50), .95, tete=(4, 0, -10), avance=max(0, math.sin(t * 8)), lun=SS(t, 2.3, 2.5))
        pose_cam(c, t, (0, (.15, -5.9, 2.2), (.16, 0, 1.62)), (mot, (-.05, -5.0, 2.15), (.10, 0, 1.60)), (d, (-.25, -4.6, 2.1), (.08, 0, 1.62)))
        return dict(lames=tuple(T.monde(.9, .75)), tour=tuple(T.monde(0, 1)), ar=tuple(p))
    return image


class Cochon:
    """Tirelire cochon rose, avant vers −x, posée sur z = 0, environ ,8 de haut."""

    def __init__(self):
        m, n = uni("cochon", (1.0, .30, .42), .18, Coat_Weight=1), uni("cochon_n", (.02, .01, .012), .2)
        g = uni("cochon_g", (.95, .16, .30), .25, Coat_Weight=.6)
        o = sphere((0, 0, .44), .40, m, s=48)
        o.scale = (1.15, .92, .90)
        L = [o, fuseau([(-.38, 0, .44), (-.50, 0, .43), (-.56, 0, .43)], [.15, .14, .135], [.13, .12, .115], g, n=10), boite((.02, 0, .795), (.26, .05, .03), n, biseau=.01)]
        for s in (-1, 1):
            L += [sphere((-.585, s * .05, .44), .026, n, s=12), sphere((-.33, s * .20, .58), .062, uni("cochon_b", (.97, .97, .95), .1), s=20), sphere((-.375, s * .215, .585), .034, n, s=14), fuseau([(-.22, s * .20, .74), (-.26, s * .26, .88), (-.32, s * .27, .93)], [.085, .06, .01], [.03, .025, .01], g, n=12, haut=(1, 0, 0))]
            for x in (-.22, .24):
                L.append(revolution([(0, 0), (.085, 0), (.10, .18), (0, .18)], m, cotes=18))
                L[-1].location = (x, s * .20, 0)
        a = np.linspace(0, 11, 40)
        L.append(tube(np.stack([.42 + .012 * a, .05 * np.cos(a), .50 + .05 * np.sin(a)], 1), .016, g, cotes=7))
        self.e = famille("cochon", L)


def supprime(d, t0=.10):
    z = atelier(mur=(.34, .07, .10), plans_=(.05, .10, .30))
    T = Gratte(lames=dict(pasj=3, prof_=1.5, ep=.22, coul=(1.0, .80, .48)))
    maquette(T, (.15, .35, z), .135, 16)
    boite((.15, .35, z + .02), (1.6, 1.3, .05), uni("socle", (.94, .94, .92), .4), biseau=.015)
    b, co, pi = architecte(), Cochon(), Pigeon()
    n = len(T.lJ)
    og = metal("or_p", (1.0, .62, .10), .18, 0, .1)
    pc = Copies(fusion([revolution([(0, -.02), (.105, -.02), (.115, 0), (.105, .02), (0, .02)], og, cotes=28), revolution([(.06, .024), (.085, .024)], og, cotes=28)], "piece"), n, "pieces", True)
    ra = Rayon(T, n=18, ech=.16)
    r = np.random.default_rng(3)
    ti = t0 + .80 * r.permutation(n) / n
    c = Camera(32)
    K = 2.15
    Pp = V(-.85, -.95, z)
    S2 = Sprite(.22, (1, .85, .45), 4.0, 2.0, croix=1.6, nom="eclat_p")

    def image(t):
        a = np.clip((t - ti) / .20, 0, 1)
        T.lames(1 - a, (0, -4, 4))
        u = np.clip((t - ti - .10) / .42, 0, 1)
        A = np.array([T.monde(0, j / T.nz) for j in T.lJ]) + V(0, -.3, .1)
        B = Pp + V(.02, 0, .82)
        P = A + (B - A) * u[:, None] + V(0, -.25, 1.15) * (4 * u * (1 - u))[:, None]
        pc.pose(P, np.tile([.3, 1.0, .2], (n, 1)), t * 16 + np.arange(n), np.where((u > 0) & (u < 1), 1.0, 1e-4))
        der = [t - (x + .52) for x in ti if t >= x + .52]
        h = math.exp(-14 * min(der)) if der else 0
        gr = 1 + .22 * SS(t, .5, 1.3)
        co.e.matrix_world = mat4(Pp, rot(0, 0, 32), 1.05) @ Matrix.Diagonal((gr * (1 + .06 * h), gr * (1 + .06 * h), gr * (1 - .10 * h), 1))
        S2.pose(Pp + V(0, 0, .86 * gr), c, h * .9, 1.0, t * 3, avance=.5)
        on = SS(t, .95, 1.3)
        ra.pose((.0, -.75, z + .05), t, on, .22, z=z + .03, force=3.5)
        T.chaud(lambda q, v: .55 * on * np.exp(-((v - .65) / .2) ** 2))
        p, R = V(1.35, .45, .392 * K), rot(0, 0, 180 - 24)
        s = SS(t, .15, .35)
        b.pose(p + V(0, 0, .03 * abs(math.sin(t * 16)) * s), R, K, (MIX(V(-.19, .08, .10), V(-.14, .17, .38), s), MIX(V(.19, .08, .10), V(.14, .17, .38), s), *DEB[2:]), bouche=.2 + .75 * s, yeux=.9 + .5 * s, regard=(-.5 * s, .1), sourcil=s, tete=(0, 0, 14 * s))
        pi.pose((1.0, -.72, z), rot(0, 0, 180 - 50), .95, tete=(-8, 0, 12 * math.sin(t * 9)), lun=1, yeux=1.2)
        pose_cam(c, t, (0, (-.1, -5.3, 2.2), (.12, 0, 1.62)), (d, (-.35, -4.8, 2.1), (.02, 0, 1.52)))
        return dict(cochon=tuple(Pp + V(0, 0, 1.3)), lames=tuple(T.monde(.5, .9)))
    return image


# ------------------------------------------------------------------ 10 : le thermomètre
def degres(d, monte=2.45, pan=3.62):
    jour(.34, .26)
    rue()
    chantier()
    T = Gratte()
    T.pose((1.4, 20, 0))
    T.lames(0)
    ra = Rayon(T, n=26)
    S, S2 = lueurs()
    b, pi = architecte(), Pigeon()
    bl, no, ro = uni("planche_t", (.97, .95, .88), .45, Coat_Weight=.5), uni("trait_t", (.03, .03, .05), .5), uni("liquide", (.95, .01, .02), .15, emission=.35, Coat_Weight=1)
    X0, Y0, Z0, HT = -.72, -2.3, .12, 3.15
    boite((X0, Y0 + .10, Z0 + 1.85), (.92, .10, 3.7), bl, biseau=.10)
    boite((X0, Y0 + .16, Z0 + 1.85), (1.04, .08, 3.82), uni("cadre_t", ROUGE, .3, Coat_Weight=.7), biseau=.12)
    L = []
    for i in range(21):
        g = i % 5 == 0
        L.append(boite((X0 + .24 + (.0 if g else -.03), Y0 + .04, Z0 + .72 + i * .135), (.20 if g else .12, .02, .028 if g else .016), no))
    fusion(L, "graduations", lisse=False)
    vr = Mat("verre_t")
    f = vr.n("LayerWeight", .4, sortie=1)
    vr.fin(vr.n("MixShader", vr.math("ADD", .10, vr.math("MULTIPLY", f, .6), borne=True), vr.n("BsdfTransparent", (.95, 1, 1)), vr.n("BsdfGlossy", (1, 1, 1), .05)))
    tube([(X0, Y0 - .03, z) for z in np.linspace(Z0 + .5, Z0 + .55 + HT, 24)], .115, vr.m, cotes=24)
    bu = sphere((X0, Y0 - .06, Z0 + .42), .27, ro, s=40)
    sphere((X0, Y0 - .06, Z0 + .42), .31, vr.m, s=40)
    li = revolution([(0, 0), (.078, 0), (.078, 1), (0, 1.0)], ro, cotes=20)
    li.location = (X0, Y0 - .03, Z0 + .5)
    bo = sphere((0, 0, 0), .125, uni("cadre_t", ROUGE, .3, Coat_Weight=.7), s=20)
    G = Points("geyser", 260, ro)
    gk = np.random.default_rng(6).random((260, 4))
    ev = famille("eventail", [revolution([(0, 0), (.20, 0), (.20, .012), (0, .012)], uni("eventail", (.02, .55, .70), .5), cotes=28), tube([(0, -.18, .006), (0, -.42, .006)], .014, uni("bois_e", (.6, .32, .12), .5), cotes=6)])
    su = Points("sueur", 26, uni("sueur", (.55, .85, 1), .05, emission=.25, Coat_Weight=1))
    sk = np.random.default_rng(2).random((26, 3))
    F = Fumee(50, (1, .98, .95), .42, .5, 2.0, g=3)
    c = Camera(30)
    K = 2.15

    def image(t):
        n36, n72 = .36, .80
        k = .12 + (n36 - .12) * BACK(LI(t, .45, 1.25)) + .006 * math.sin(t * 9)
        k += (n72 - n36) * SS(t, monte, pan - .12) + (1 - n72) * SS(t, pan - .12, pan)
        li.scale = (1, 1, HT * min(k, .99))
        ch = SS(t, monte - .1, pan)
        bu.scale = (1 + .10 * ch * abs(math.sin(t * 16)),) * 3
        e = max(0, t - pan)
        bo.location = (X0 + .9 * e, Y0 - .03, Z0 + .60 + HT + 7 * e - 4.9 * e * e)
        ag = np.maximum(0, e - .25 * gk[:, 0])
        q = np.stack([X0 + (gk[:, 1] - .5) * 2.6 * ag, Y0 - .05 - 1.0 * gk[:, 2] * ag, Z0 + .6 + HT + (3.0 + 2.2 * gk[:, 3]) * ag - 4.9 * ag ** 2], 1)
        G.pose(q, (.03 + .035 * gk[:, 2]) * (ag > 0))
        # l'architecte
        p, R = V(.78, -2.35, .12 + .392 * K), rot(0, 0, 180 + 12)
        cool = 1 - SS(t, monte - .05, monte + .2)
        w = math.sin(t * 15)
        md = MIX(V(.14, .17, .38), V(.30, .17, .20 + .012 * w), cool)
        mg = MIX(V(-.14, .17, .38), V(-.19, .07, .10), cool)
        b.pose(p + V(0, 0, .03 * abs(math.sin(t * 15)) * (1 - cool)), R, K, (mg, md, *DEB[2:]), bouche=.12 * cool + .95 * (1 - cool), yeux=.72 * cool + 1.4 * (1 - cool), regard=(-.6 * (1 - cool) - .3 * SS(t, .4, .7) * cool, .5 * (1 - cool)), sourcil=-.1 * cool + (1 - cool), tete=(-4 - 8 * (1 - cool), 5 * math.sin(t * 2) * cool, 10 + 14 * (1 - cool)))
        b.couleur(tuple(MIX(V(.84, .52, .36), V(.95, .06, .03), SS(t, monte + .1, pan))), quoi="peau")
        ev.matrix_world = mat4(dans(p, R, K, V(.29, .20, .36)) if cool > .5 else V(1.5, -2.6, max(.14, 1.2 - 4 * max(0, t - monte))), rot(70, 0, 25 * w * cool - 20), 1.35)
        a = (sk[:, 0] + t * 1.7) % 1
        su.pose(dans(p, R, K, (0, 0, .62)) + np.stack([(sk[:, 1] - .5) * 2.4 * a, -.3 * sk[:, 2] - .15, .5 * a - 1.3 * a * a], 1), .035 * (.5 + sk[:, 2]) * (1 - cool))
        F.jet(dans(p, R, K, (0, 0, .78)), (0, .1, 1.0), t, 1.0, .06, .32, .8, .28, debut=monte + .35)
        on = SS(t, monte - .2, monte + .35)
        ra.pose((-.1, -2.3, .5), t, on + 1e-4, 1.25, sol_=(-.1, -2.3, 0), z=.14, force=4.0 * on, tache=.8, traits=.6)
        pi.pose((-1.62, -2.75, .12) if t < monte else (-1.62 - 1.2 * (t - monte), -2.75, .12 + .9 * (t - monte)), rot(0, 0, 180 - 30), 1.35, tete=(0, 0, 14 * math.sin(t * 3)), lun=0, aile=0 if t < monte else .05 + math.sin(t * 28))
        pose_cam(c, t, (0, (-.1, -7.8, 1.9), (.0, 0, 1.75), 30), (1.3, (-.05, -7.0, 1.9), (.03, 0, 1.75), 30), (monte, (.0, -7.0, 1.9), (.03, 0, 1.75), 30), (d, (.0, -7.9, 1.8), (.0, 0, 2.25), 30), tremble=.1 + .9 * SS(t, monte, pan))
        if on > .02:
            eblouit(T, S, S2, c, t, on, taille=.8)
        else:
            T.chaud(lambda u, v: 0 * u), S.pose((0, 0, -5), c, 0, .001), S2.pose((0, 0, -5), c, 0, .001)
        return dict(niv=(X0, Y0 - .1, Z0 + .5 + HT * min(k, .98)), n36=(X0, Y0, Z0 + .5 + HT * n36), ar=tuple(p))
    return image


# ------------------------------------------------------------------ 11, 12 : Las Vegas
class Hotel:
    """Hôtel en arc de cercle, creux vers −y. monde(u, v) comme Gratte."""

    def __init__(self, r=8.5, H=12.0, a=62, nx=30, nz=22, verre_=(.55, .26, .08)):
        self.r, self.H, self.a = r, H, math.radians(a)
        self.e = lier(bpy.data.objects.new("hotel", None))
        m = Mat("vitres_h")
        k, ho = m.attr("ton"), m.attr("chaud")
        c = m.melange(k, tuple(x * .55 for x in verre_), tuple(min(1, x * 1.3 + .06) for x in verre_))
        m.fin(m.principe(c, .10, .70, emission=m.melange(ho, (1, .45, .04), (1, .72, .25)), force=m.math("MULTIPLY", ho, 2.2), Coat_Weight=.6))
        rg = np.random.default_rng(5)
        q, self.pv = [], []
        for j in range(nz):
            for i in range(nx):
                u0, u1, v0, v1 = 2 * (i + .03) / nx - 1, 2 * (i + .97) / nx - 1, (j + .16) / nz, (j + .90) / nz
                q.append([self.F(u0, v0), self.F(u1, v0), self.F(u1, v1), self.F(u0, v1)])
                self.pv.append((2 * (i + .5) / nx - 1, (j + .5) / nz))
        n, self.pv = len(q), np.array(self.pv)
        self.v = maillage("vitres_h", np.array(q).reshape(-1, 3), np.arange(4 * n).reshape(n, 4), m.m, lisse=False, attrs=("ton", "chaud"))
        bouge(self.v, ton=np.repeat(rg.random(n), 4), chaud=np.zeros(4 * n))
        cr = uni("creme_h", (.95, .84, .68), .6)
        L, w = [], np.linspace(-1.02, 1.02, 48)
        for j in range(nz + 1):
            P = np.array([self.F(x, j / nz) for x in w])
            I, E = P * [.985, .985, 1], P * [1.25, 1.25, 1]
            I[:, 1], E[:, 1] = P[:, 1] - .12 * np.cos(w * self.a), P[:, 1] + 2.2 * np.cos(w * self.a)
            h = .075 if j < nz else .35
            L.append(maillage("dalle_h", np.concatenate([I + [0, 0, -h], I + [0, 0, h], E + [0, 0, h], E + [0, 0, -h], I + [0, 0, -h]]), grille(48, 5), cr, lisse=False))
        P = np.array([[self.F(x, z) * [1.10, 1, 1] + [0, .30, 0] for x in w] for z in (0, 1)])
        L.append(maillage("fond_h", P.reshape(-1, 3), grille(48, 2), uni("fond_h", (.10, .04, .02), .7)))
        self.os = fusion(L, "os_h", lisse=False)
        for o in (self.v, self.os):
            o.parent = self.e

    def F(self, u, v):
        return V(self.r * math.sin(u * self.a), self.r * math.cos(u * self.a), self.H * v)

    chaud = Gratte.chaud
    pose = Gratte.pose
    monde = Gratte.monde


def palmier(g=1, h=3.2):
    r = np.random.default_rng(g)
    t, f = uni("tronc_p", (.42, .24, .11), .85), uni("palme", (.04, .42, .10), .5)
    s = np.linspace(0, 1, 16)
    be = r.uniform(-.5, .5)
    P = np.stack([be * s ** 2, .2 * r.uniform(-1, 1) * s ** 2, h * s], 1)
    L = [tube(P, .13 - .05 * s + .016 * (np.arange(16) % 2), t, cotes=10)]
    for i in range(11):
        a, k = i / 11 * 6.283 + r.uniform(-.2, .2), np.linspace(0, 1, 10)
        lo, mo = r.uniform(1.0, 1.35), r.uniform(.25, .6)
        d = V(math.cos(a), math.sin(a), 0)
        C = P[-1] + d * (lo * k)[:, None] + V(0, 0, 1) * (mo * k - 1.35 * k ** 2)[:, None]
        la = np.cross(d, [0, 0, 1.0]) * 1.0
        w = .20 * np.sin(np.pi * np.clip(k * .93 + .07, 0, 1)) ** .7 + .012
        co = np.concatenate([C + la * w[:, None] - [0, 0, .07], C + [0, 0, .03], C - la * w[:, None] - [0, 0, .07]])
        L.append(maillage("palme", co, grille(10, 3), f))
    for i in range(4):
        L.append(sphere(P[-1] + V(.12 * math.cos(i * 1.6), .12 * math.sin(i * 1.6), -.10), .085, t, s=10))
    return fusion(L, f"palmier{g}")


def transat(coul=(.95, .10, .35)):
    a, b = uni("toile_t", coul, .7), uni("cadre_tr", (.95, .94, .90), .4)
    L = [boite((0, -.25, .34), (.62, 1.1, .07), a, biseau=.03)]
    o = boite((0, .50, .56), (.62, .72, .07), a, biseau=.03)
    o.rotation_euler = (.75, 0, 0)
    L.append(o)
    for x in (-.28, .28):
        for y in (-.7, .25):
            L.append(boite((x, y, .16), (.05, .05, .32), b))
    return fusion(L, "transat", lisse=False)


def parasol(c1=(1, .62, .02), c2=(.97, .95, .90)):
    a = np.linspace(0, 2 * np.pi, 49)
    k = np.linspace(.01, 1, 8)[:, None]
    co = np.stack([1.05 * k * np.cos(a), 1.05 * k * np.sin(a), 2.15 - .42 * k ** 2 * np.ones(49)], -1)
    o = maillage("toile_pa", co.reshape(-1, 3), grille(49, 8), uni("para1", c1, .6))
    o.data.materials.append(uni("para2", c2, .6))
    o.data.polygons.foreach_set("material_index", np.tile((np.arange(48) // 6) % 2, 7).astype(np.int32))
    return fusion([o, tube([(0, 0, 0), (0, 0, 2.2)], .03, uni("mat_pa", (.9, .9, .88), .4), cotes=8)], "parasol")


def soleil_vegas(expo=.36):
    rendu(expo + .14, diffus=1)
    ciel(sol=(-.35, -.75, .6), zenith=(.02, .30, .72), horizon=(1.0, .58, .34), bas=(.80, .50, .30), nuages=.20, ech=.7, force=1.1, teinte_nuage=(1, .86, .78))
    soleil((.42, .62, -.62), 4.4, (1, .88, .70), .02)
    soleil((-.7, -.35, -.35), 1.1, (.95, .62, .80), .4)


def enseigne():
    """Grande enseigne au néon, flèche et étoile (sans inscription)."""
    ro, ja, tu = uni("ens_r", (.90, .02, .18), .3, Coat_Weight=.8), uni("ens_j", (1, .70, .04), .3, emission=.5), uni("ens_t", (.02, .62, .66), .3, Coat_Weight=.8)
    am = uni("ampoule", (1, .88, .50), .2, emission=2.2)
    a = np.linspace(0, 2 * np.pi, 11)[:-1] + np.pi / 2
    rr = np.where(np.arange(10) % 2, .42, 1.0)
    et = np.stack([rr * np.cos(a), 0 * a, rr * np.sin(a)], 1)
    co = np.concatenate([et + [0, -.10, 0], et + [0, .10, 0], [[0, -.24, 0]]])
    f = [(20, i, (i + 1) % 10, (i + 1) % 10) for i in range(10)] + [(i, i + 10, (i + 1) % 10 + 10, (i + 1) % 10) for i in range(10)]
    L = []
    for i in range(10):
        j = (i + 1) % 10
        L.append(maillage("branche", np.stack([co[20], co[i], co[j], (co[i] + co[j]) / 2 + [0, .0, 0]]), [(0, 1, 3, 2)], ja, lisse=False))
    o = fusion(L, "etoile_e", lisse=False)
    o.location = (0, -.05, 5.4)
    G = [o, boite((0, 0, 3.55), (2.3, .30, 1.35), ro, biseau=.12), boite((0, -.10, 3.55), (1.9, .18, .95), uni("ens_b", (.97, .95, .88), .4, emission=.3), biseau=.10), boite((0, 0, 2.35), (1.6, .28, .70), tu, biseau=.10)]
    for x in (-.7, .7):
        G.append(boite((x, .08, 2.0), (.14, .14, 4.2), uni("ens_p", (.92, .92, .90), .4)))
    for i in range(15):
        for z in (4.16, 2.94):
            G.append(sphere((-1.05 + i * .15, -.17, z), .045, am, s=8))
    for i in range(8):
        for x in (-1.09, 1.09):
            G.append(sphere((x, -.17, 3.0 + i * .157), .045, am, s=8))
    return fusion(G, "enseigne", lisse=False)


def eau_piscine(nom="eau_p"):
    m = Mat(nom)
    p = pos(m)
    w = m.n("TexVoronoi", Vector=m.n("VectorMath", p, m.n("TexNoise", Vector=p, Scale=1.3, Detail=2.0, sortie=1), props={"operation": "ADD"}), Scale=2.1, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    c = m.melange(m.plage(w, .0, .11), (.48, .96, .98), (.01, .48, .66))
    return m.fin(m.principe(c, .06, normale=relief_(m, m.bruit(p, 2.6, 3), .35, .08), emission=(.01, .42, .52), force=.18))


def rect_rond(x0, x1, y0, y1, r, z, mat, n=10):
    a = np.linspace(0, np.pi / 2, n)
    P = []
    for cx, cy, o in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 1), (x0 + r, y0 + r, 2), (x1 - r, y0 + r, 3)):
        P.append(np.stack([cx + r * np.cos(a + o * np.pi / 2), cy + r * np.sin(a + o * np.pi / 2), np.full(n, z)], 1))
    P = np.concatenate(P)
    c = P.mean(0)
    k = len(P)
    return maillage("rond", np.concatenate([P, [c]]), [(k, i, (i + 1) % k, (i + 1) % k) for i in range(k)], mat, lisse=False), P


def vegas(d, defaut=2.55):
    soleil_vegas()
    desert("plaine_v", mont=9.0, g=7, br=((1.0, .62, .44), 70, .80))
    Ho = Hotel()
    Ho.pose((.6, 12, .1))
    plat(-16, 16, -14, 13, .14, dalles("dalles_v", (.86, .66, .46), 1.3))
    rect_rond(-4.5, 5.5, 3.6, 9.4, 1.6, .17, eau_piscine())
    o, P = rect_rond(-4.7, 5.7, 3.4, 9.6, 1.8, .15, uni("margelle_v", (.97, .93, .84), .6))
    for i, (x, y) in enumerate(((-4.2, 2.3), (-5.8, 7), (6.2, 3.4), (5.2, 10.3), (-4.6, 11.0), (8.0, 8))):
        q = palmier(i + 1, 3.4 + .5 * (i % 3))
        q.matrix_world = mat4((x, y, .12), rot(0, 0, 50 * i), 1.15)
    tr, pa = transat(), parasol()
    for i, x in enumerate((-2.9, -1.6, 2.9, 4.2)):
        a, b_ = (tr, pa) if i == 0 else (lier(bpy.data.objects.new("tr", tr.data)), lier(bpy.data.objects.new("pa", pa.data)))
        a.location, b_.location = (x, 2.6, .14), (x + .62, 3.0, .14)
    en = enseigne()
    en.matrix_world = mat4((-3.1, 1.2, .1), rot(0, 0, 10), .92)
    ra = Rayon(Ho, n=24, u=.85, v=(.25, .95))
    S, S2 = lueurs()
    b, pi = architecte(), Pigeon()
    F = Fumee(40, (.96, .94, .92), .42, .45, 2, g=3)
    c = Camera(30)
    K = 2.1

    def image(t):
        s = BACK(LI(t, .0, .25))
        g = SS(t, defaut - .05, defaut + .12)
        fier = SS(t, .55, .8) * (1 - g)
        p, R = V(1.0, -1.2, .14 + .392 * K - .8 * (1 - s)), rot(0, 0, 180 + 8)
        mg, md = MIX(V(-.20, .08, .04), V(-.36, .08, .36), fier), MIX(V(.20, .08, .04), V(.36, .08, .36), fier)
        mg, md = MIX(mg, V(-.05, .20, .47), g), MIX(md, V(.19, .07, .05), g)
        b.pose(p, R, K, (mg, md, *DEB[2:]), bouche=.3 + .4 * fier * abs(math.sin(t * 11)) - .15 * g, yeux=1.0 + .1 * fier - .75 * g, regard=(0, 0), sourcil=.1 + .5 * g, tete=(-4 + 16 * g, 0, 0))
        k = SS(t, defaut - .45, defaut)
        ra.pose((-.9, 1.4, .3), t, k + 1e-4, .9, sol_=(-.9, 1.4, 0), z=.2, force=6 * k)
        Ho.chaud(lambda u, v: .9 * k * np.exp(-(u / .6) ** 2 - ((v - .6) / .2) ** 2))
        f = Ho.monde(.0, .6)
        c_ = ((0, (4.4, -12.5, 6.2), (.5, 2, 4.4), 30), (.9, (1.2, -8.2, 2.3), (.35, 0, 2.85), 30), (d, (.5, -7.6, 1.9), (.25, 0, 2.65), 30))
        pose_cam(c, t, *c_, tremble=.1 + .3 * k)
        S.pose(f, c, .6 * k, .8, avance=3), S2.pose(f, c, .9 * k, 1.0 + .1 * math.sin(t * 9), .2, avance=3.2)
        F.jet((-.9, 1.4, .3), (0, .1, 1.2), t, 1.0, .1, .5, .7, .3, debut=defaut - .2)
        pi.pose((-.95 + .3 * min(t, 1.2), -1.5, .14), rot(0, 0, 180 + 24), 1.35, tete=(0, 0, 12 * math.sin(t * 4)), avance=max(0, math.sin(t * 9)))
        return dict(hotel=tuple(Ho.monde(0, 1)), ar=tuple(p), creux=tuple(Ho.monde(0, .5)))
    return image


def flamant():
    r = uni("flamant", (1.0, .16, .36), .2, Coat_Weight=1)
    L = [rond(.62, .23, r, 48, 18), fuseau([(0, .62, .05), (0, .92, .42), (0, .80, .85), (0, .88, 1.20), (0, 1.06, 1.28)], [.15, .10, .085, .10, .11], [.15, .10, .085, .10, .11], r, haut=(1, 0, 0), n=36, cotes=18)]
    L += [fuseau([(0, 1.10, 1.28), (0, 1.26, 1.22), (0, 1.33, 1.08)], [.07, .05, .01], [.07, .05, .01], uni("bec_f", (.02, .02, .025), .3), haut=(1, 0, 0), n=12, cotes=12)]
    for s in (-1, 1):
        L += [sphere((s * .085, 1.10, 1.33), .032, uni("oeil_f", (.01, .01, .01), .1), s=12), fuseau([(s * .62, .10, .18), (s * .76, -.25, .34), (s * .62, -.62, .46)], [.05, .10, .02], [.14, .16, .03], uni("aile_f", (1, .42, .55), .3, Coat_Weight=.6), n=14, cotes=14)]
    return famille("flamant", L)


def piscine(d, fume=1.75, pouf=2.28):
    soleil_vegas(.34)
    Ho = Hotel()
    Ho.pose((0, 10.5, .2))
    plat(-16, 16, 3.6, 14, .28, dalles("dalles_v", (.86, .66, .46), 1.3))
    boite((0, 3.5, .05), (32, .45, .56), uni("margelle_v", (.97, .93, .84), .6), biseau=.08)
    n = 90
    x, y = np.meshgrid(np.linspace(-10, 10, n), np.linspace(-9, 3.4, n))
    ea = maillage("eau", np.stack([x, y, 0 * x], -1).reshape(-1, 3), grille(n, n), eau_piscine())
    for i, (px, py) in enumerate(((-3.3, 4.8), (3.5, 4.7), (-6, 6.5), (6.2, 6.0))):
        q = palmier(i + 1, 3.6 + .4 * (i % 2))
        q.matrix_world = mat4((px, py, .28), rot(0, 0, 70 * i), 1.15)
    tr, pa = transat(), parasol()
    for i, px in enumerate((-1.7, 1.9)):
        a, b_ = (tr, pa) if i == 0 else (lier(bpy.data.objects.new("tr", tr.data)), lier(bpy.data.objects.new("pa", pa.data)))
        a.location, b_.location = (px, 4.5, .28), (px + .65, 4.9, .28)
    ra = Rayon(Ho, n=26, u=.85, v=(.25, .95))
    b = Bonhomme("cl", (.80, .47, .30), "aventurier", cheveux=(.50, .20, .03))
    sans_lunettes(b)
    sh = uni("short", (.02, .30, .80), .6)
    for q in ("cuisseg", "cuissed", "ceinture"):
        b.L[q].data.materials[0] = sh
    for q in ("botteg", "botted", "poignetg", "poignetd"):
        b.L[q].data.materials[0] = b.mats["peau"]
    M0 = [(b.L[f"meche{i}"], tuple(b.L[f"meche{i}"].location)) for i in range(26)]
    mq = b.L["meche0"].data.materials[0]
    fl, pi = flamant(), Pigeon()
    an = rond(.34, .13, uni("bouee_p", (1, .72, .03), .25, Coat_Weight=1), 40, 14)
    F = Fumee(80, (.55, .52, .50), .55, .35, 2.0, g=3)
    Fl = Points("flammeches", 30, brille("flam", (1, .40, .03), 3.0))
    fk = np.random.default_rng(5).random((30, 4))
    c = Camera(30)
    K = 2.15
    H0 = np.array([math.sin(i * 12.9) * .5 + .5 for i in range(26)])

    def image(t):
        z = .035 * np.sin(x * 2.1 + t * 3) * np.cos(y * 1.7 - t * 2.2) + .02 * np.sin(x * 4.3 - y * 3.1 + t * 4)
        bouge(ea, np.stack([x, y, z], -1).reshape(-1, 3))
        bo = .05 * math.sin(t * 2.6)
        u = SS(t, .15, fume - .1)
        ps = V(3.4 * (1 - u) - .05, .2 - 1.7 * u, .0)
        ra.pose(ps + V(0, 0, 1.0 + .9 * u), t, 1.0, .85, sol_=(ps[0], ps[1], 0), z=.08, force=4.5, tache=.8)
        Ho.chaud(lambda a, v: .8 * np.exp(-(a / .6) ** 2 - ((v - .6) / .2) ** 2))
        R = rot(0, 4 * math.sin(t * 2), 180 - 10)
        p = V(0, -1.6, .34 * K + .05 + bo)
        sa = SS(t, fume + .05, fume + .25)
        fl.matrix_world = mat4((0, -1.55, .16 + bo), R @ rot(0, 0, -62), 1.18)
        res = (1 - sa)
        m = MIX(V(-.30, .05, .06), V(-.14, .14, .46), sa), MIX(V(.30, .05, .06), V(.14, .14, .46), sa)
        ba = .03 * math.sin(t * 9) * sa
        b.pose(p + V(0, 0, .10 * sa * abs(math.sin(t * 15))), R, K, (m[0] + [0, 0, ba], m[1] - [0, 0, ba], (-.10, .32, -.14), (.10, .32, -.14)), bouche=.25 + .7 * sa, yeux=.40 * res + 1.4 * sa + .5 * SS(t, 1.3, 1.6) * res, regard=(.0, .8 * sa), sourcil=-.1 + 1.1 * sa, tete=(-10 * res, 0, 0))
        # cheveux roussis : ils se dressent et noircissent
        k = BACK(LI(t, pouf, pouf + .16))
        for i, (o, q) in enumerate(M0):
            v = np.array(q) - [0, 0, .15]
            o.location = V(0, 0, .15) + v * (1 + (.18 + .55 * H0[i]) * k)
            o.scale = (1 - .30 * k, 1 - .30 * k, .8 + .55 * k * H0[i])
        kk = next(w for w in mq.node_tree.nodes if w.type == "BSDF_PRINCIPLED").inputs
        kk["Base Color"].default_value = (*MIX(V(.50, .20, .03), V(.025, .018, .015), SS(t, fume, pouf + .1)), 1)
        te = dans(p, R, K, (0, 0, .70))
        F.jet(te, (.05, .05, 1.2), t, 1.0, .07, .36, .95, .25, debut=fume - .05)
        a = (fk[:, 0] + t * 2.2) % 1
        Fl.pose(te + np.stack([(fk[:, 1] - .5) * (.5 + .5 * a), (fk[:, 2] - .5) * .4, .1 + .9 * a], 1), .022 * (1 - a) * (t > fume + .05) * (t < pouf + .3))
        an.location = (-1.35, -2.5, .06 + .04 * math.sin(t * 2.9 + 1))
        pi.pose((-1.35, -2.5, .06 + .04 * math.sin(t * 2.9 + 1)), rot(0, 0, 180 + 42 - 20 * sa), 1.35, tete=(-8 * sa, 0, -20 * sa), lun=SS(t, fume + .1, fume + .3), yeux=1 + .3 * sa, avance=.5 * sa)
        pose_cam(c, t, (0, (.35, -8.9, 2.4), (.25, 0, 1.95), 31), (fume, (.0, -7.4, 1.9), (.0, 0, 1.75), 31), (d, (.0, -6.3, 1.75), (.0, 0, 1.72), 31), tremble=.1)
        return dict(client=tuple(p), tete=tuple(te), rayon=tuple(ps + V(0, 0, 2)))
    return image


# ------------------------------------------------------------------ 13 : on ajoute les lames
def ajoute(d, t0=.75):
    jour(.34, .34, zenith=(.02, .30, .55), horizon=(.55, .88, .86))
    rue()
    chantier()
    T = Gratte(chantier=False)
    T.pose((0, 17, 0))
    ra = Rayon(T, n=26)
    S, S2 = lueurs()
    b, pi = monsieur(), Pigeon()
    pa = Parapluie()
    n = len(T.lJ)
    ti = t0 + .68 * np.arange(n)[::-1] / n
    F = Fumee(60, (.95, .95, .97), .4, .5, 1.0, g=3)
    c = Camera(29)
    K = 2.05
    N = []
    for s in (-1, 1):                                                         # deux nacelles qui descendent
        o = famille("nacelle", [boite((0, 0, 0), (2.6, .7, .12), uni("nac", (1, .55, .02), .4)), boite((0, -.33, .55), (2.6, .05, .06), uni("nac", (1, .55, .02), .4)), *[boite((x, -.33, .28), (.05, .05, .6), uni("nac", (1, .55, .02), .4)) for x in (-1.25, -.4, .4, 1.25)], *[tube([(x, 0, 0), (x, 0, 16)], .025, uni("cable_g", (.05, .05, .06), .5), cotes=5) for x in (-1.2, 1.2)]])
        w = architecte(f"ou{s}") if False else Bonhomme(f"ou{s}", (.02, .30, .62), "aventurier", peau=(.55, .30, .17) if s > 0 else (.80, .47, .30))
        sans_lunettes(w)
        h = revolution([(0, .175), (.07, .165), (.125, .125), (.155, .06), (.163, .0), (.215, -.012), (.150, -.012), (0, -.005)], uni("casque_j", (1, .68, .02), .25, Coat_Weight=.8), cotes=32)
        h.parent, h.location = w.tete, (0, -.008, .215)
        N.append((s, o, w))

    def image(t):
        k = np.array([BACK(LI(t, x, x + .22)) for x in ti])
        T.lames(k, (0, -7, 1.5))
        f = SS(t, t0 + .05, t0 + .75)
        T.chaud(lambda u, v: .9 * (1 - f) * np.exp(-((u - .05) / .5) ** 2 - ((v - .6) / .17) ** 2))
        ra.pose((-.9, -.9, .2), t, 1 - f + 1e-4, 1.0, sol_=(-.9, -.9, 0), force=5 * (1 - f))
        g = T.monde(.05, .6)
        pos_ = 1 - LI(t, t0, t0 + .75)
        for s, o, w in N:
            v = .12 + .86 * pos_
            q = T.monde(.45 * s, v) + V(0, -1.5, 0)
            o.location = q
            w.pose(q + V(0, .05, .06 + .392 * 1.9), rot(0, 0, 180 * (t > 1.5) if False else -20 * s), 1.9, ((-.16, .22, .30 + .05 * math.sin(t * 20)), (.16, .22, .30 - .05 * math.sin(t * 20)), *DEB[2:]))
        p, R = V(.95, -2.6, .12 + .392 * K), rot(0, 0, 14)
        sa = SS(t, t0 + .6, t0 + .8)
        md = (.26, .04, .50 + .03 * math.sin(t * 16))
        b.pose(p + V(0, 0, .20 * abs(math.sin((t - 1.35) * 9)) * sa), R, K, (MIX(V(-.21, .03, .02), V(-.28, .04, .50), sa), MIX(V(.21, .03, .02), V(*md), sa), *DEB[2:]), tete=(-18, 0, -4), yeux=1.1)
        h = dans(p, R, K, (0, 0, 0))
        pi.pose((-.75, -2.9, .12 + .15 * abs(math.sin(t * 11)) * sa), rot(0, 0, -14), 1.35, tete=(-22, 0, 10 * math.sin(t * 3)), aile=.3 * math.sin(t * 25) * sa if sa > .05 else 0)
        pa.pose(mat4(dans(p, R, K, MIX(V(-.21, .03, .02), V(-.28, .04, .50), sa)), rot(180 - 160 * sa, 0, 0), .78 * K), 0)
        u = t / d
        pose_cam(c, t, (0, (-.3, -8.2, 1.3), (.1, 0, 2.55), 28), (d, (.0, -7.4, 1.5), (.05, 0, 2.75), 28), tremble=.1)
        S.pose(g, c, .5 * (1 - f), 1, avance=3), S2.pose(g, c, .85 * (1 - f) + .0, 1, .25, avance=3.2)
        F.jet((-.9, -.9, .4), (0, .1, 1.0), t, 1.0, .1, .5, .6, .3, fin=t0 + .4)
        return dict(tour=tuple(T.monde(0, 1)), lame=tuple(T.monde(.8, .6)))
    return image


# ------------------------------------------------------------------ 14 : les chercheurs, puis les toits
def calcul(d):
    z = atelier(mur=(.16, .06, .34), plans_=(.02, .22, .16))
    T = Gratte(chantier=False, lames=False)
    T.pose((-.35, .55, z), rot(0, 0, 10), .125)
    boite((0, 0, z + .015), (3.7, 1.75, .03), uni("socle_v", (.30, .46, .20), .8), biseau=.01)
    boite((0, -.42, z + .034), (3.7, .34, .01), uni("rue_m", (.12, .12, .14), .8))
    L = []
    for i, x in enumerate((-1.54, -1.26, -.98, -.70, -.42, -.14, .14, .42, .70, .98, 1.26, 1.54)):
        if i not in _MQ:
            _MQ[i] = None
        o, H = maison_l(nom=f"mq{i}", **{**_MA[i % 4], "g": i + 1})
        o.matrix_world = mat4((x, -.78, z + .03), rot(0, 0, 0), .085)
        L.append((x, H * .085))
        if abs(x + .2) > .9:
            o = lier(bpy.data.objects.new("mq", o.data))
            o.matrix_world = mat4((x, .05, z + .03), rot(0, 0, 0), .085)
    ps = V(-1.25, -1.25, 2.95)
    petit_soleil(ps)
    hs = Sprite(.8, (1, .60, .10), 1.0, 2.0, nom="halo_m")
    n = 12
    g = np.array([(u, v) for v in np.linspace(.3, .9, 4) for u in (-.6, 0, .6)])
    C = np.array([T.monde(u, v) for u, v in g])
    a, r2 = Traits(n, (1, .66, .14), 1.7, .009, "arrive"), Traits(n, (1, .36, .02), 1.9, .012, "repart")
    W = []
    for s, pe, ch in ((-1, (.80, .47, .30), (.75, .30, .05)), (1, (.55, .30, .17), (.03, .02, .015))):
        w = Bonhomme(f"sc{s}", (.94, .95, .97), "aventurier", peau=pe, cheveux=ch)
        sans_lunettes(w)
        gl = uni("lunette_v", (.02, .02, .03), .3)
        for q in (-1, 1):
            e = rond(.052, .009, gl, 30, 8)
            e.parent, e.rotation_euler, e.location = w.tete, (math.pi / 2, 0, 0), (q * .057, .158, .170)
        e = tube([(-.008, .162, .174), (.008, .162, .174)], .008, gl, cotes=6)
        e.parent = w.tete
        cr = fuseau([(0, .10, .285), (0, .128, .19), (0, .118, .07)], [.018, .030, .020], [.02, .02, .02], uni("cravate" + str(s), ((.9, .05, .1), (.02, .5, .45))[s > 0], .6), haut=(0, 1, 0), n=12, cotes=10)
        cr.parent = w.racine
        W.append((s, w))
    ca = famille("calculette", [boite((0, 0, 0), (.30, .06, .44), uni("calc", (.10, .11, .15), .4), biseau=.03), boite((0, -.035, .13), (.23, .02, .10), uni("calc_e", (.35, .95, .55), .3, emission=.7), biseau=.01)] + [boite((-.08 + .08 * i, -.035, -.15 + .07 * j), (.05, .03, .045), uni(("touche", "touche_o")[i == 2], ((.85, .86, .9), (1, .45, .05))[i == 2], .4), biseau=.01) for i in range(3) for j in range(3)])
    S2 = Sprite(.30, (1, .80, .40), 3.0, 2.0, croix=1.5, nom="eclat_c")
    pi = Pigeon()
    c = Camera(32)
    K = 2.15
    toit = V(-.14, -.66, z + .03 + .56)

    def image(t):
        s1 = LI(t, .30, .65)
        a.pose(np.tile(ps, (n, 1)), C + V(0, -.01, 0), .1, max(.1, s1), .15, .9)
        s2 = LI(t, .62, 1.0)
        r2.pose(C, np.tile(toit, (n, 1)) + np.random.default_rng(1).normal(0, .03, (n, 3)) * [1.5, 1, .3], 0, s2, .35, 1.0)
        T.chaud(lambda u, v: .5 * s1 * np.exp(-((v - .6) / .25) ** 2))
        S2.pose(toit, c, SS(t, .95, 1.05), 1 + .12 * math.sin(t * 18), t, avance=.25)
        hs.pose(ps, c, .8)
        e = BACK(LI(t, .92, 1.1))
        for s, w in W:
            p, R = V(s * 1.12, 1.12, .392 * K + .22 + .04 * e), rot(0, 0, 180 + s * 14)
            if s < 0:
                m = (V(-.16, .20, .16), V(.09 + .02 * math.sin(t * 30) * (1 - e), .24, .20 + .02 * math.sin(t * 37) * (1 - e)))
            else:
                m = (MIX(V(-.14, .19, .30), V(-.30, .14, .14), e), MIX(V(.20, .06, .04), V(.24, .10, .56), e))
            w.pose(p, R, K, (*m, *DEB[2:]), bouche=.12 + .6 * e, yeux=.95 + .35 * e, regard=(s * -.5, -.4 * (1 - e)), sourcil=-.1 + .8 * e, tete=(10 * (1 - e) - 2, 0, s * -12))
            if s < 0:
                ca.matrix_world = mat4(dans(p, R, K, (-.03, .26, .16)), rot(-32, 0, 180 + s * 14 - 180), .95)
        pi.pose((1.62, -.98, z), rot(0, 0, 180 - 40), .95, tete=(0, 0, 10 * math.sin(t * 5)), avance=max(0, math.sin(t * 8)))
        u = t / d
        pose_cam(c, t, (0, (.25, -6.0, 2.7), (.0, 0, 1.70)), (d, (.0, -4.9, 2.6), (-.03, 0, 1.55)))
        return dict(toit=tuple(toit), rue=(.9, -.42, z))
    return image


_MQ = {}


def toits(d, arrive=.50):
    jour(.34, .30, zenith=(.03, .20, .62), horizon=(.60, .80, 1.0))
    sol(dalles(coul=(.62, .56, .50)), 0, 200)
    P = [(i % 4, x, 5.6, 0) for i, x in zip((1, 3, 0, 2, 0, 3, 1), np.arange(-3, 4) * 3.3)] + [((i + 1) % 4, x + 1, 15, 0) for i, x in enumerate(np.arange(-4, 5) * 3.3) if abs(x) > 5] + [((i * 3) % 4, x * 1.02, y, 0) for y in (29, 36, 44) for i, x in enumerate(np.arange(-7, 8) * 3.3)]
    Maisons(P)
    T = Gratte()
    T.lames(0)
    T.pose((1.2, 24, 0))
    ra = Rayon(T, n=30)
    S, S2 = lueurs()
    pi = Pigeon()
    # antenne râteau et linge : vie sur les toits
    me = metal("antenne", (.75, .76, .80), .3)
    an = [tube([(1.9, 6.5, 5.6), (1.9, 6.5, 8.2)], .03, me, cotes=6), tube([(1.3, 6.5, 8.1), (2.6, 6.5, 8.1)], .022, me, cotes=5)] + [tube([(1.4 + .17 * i, 6.5 - .32 + .02 * i, 8.1), (1.4 + .17 * i, 6.5 + .32 - .02 * i, 8.1)], .014, me, cotes=5) for i in range(7)]
    F = Fumee(80, (.60, .58, .57), .5, .4, 2.0, g=3)
    Fl = Points("flammeches", 30, brille("flam", (1, .40, .03), 3.0))
    fk = np.random.default_rng(5).random((30, 4))
    c = Camera(30)
    x0, zc = 0.0, 0.0
    # cheminée du modèle 2 (centre) : même calcul que maison_l
    m = _MA[2]
    H = 1.55 + m["et"] * 1.30
    s = 1 if m["g"] % 2 else -1
    Pp = V(-s * 3.3 * .42, 5.6 + 1.5, H + 1.62)

    def image(t):
        u = SS(t, -.15, arrive)
        q = MIX(Pp + V(-4.5, -.3, -.8), Pp + V(0, 0, .55), u)
        ra.pose(q, t, 1.0, .85, sol_=(0, 0, 0), z=-3, force=6.5, tache=0)
        ch = SS(t, arrive + .05, arrive + .55)
        sa = SS(t, arrive + .62, arrive + .75)
        pi.pose(Pp + V(0, -.02, .36 + .7 * sa * max(0, t - arrive - .6)), rot(0, 0, 180 + 14 + 6 * math.sin(t * 40) * ch), 2.0, tete=(-4, 0, 10 * math.sin(t * 3) * (1 - ch) + 5 * math.sin(t * 50) * ch), yeux=1 + .35 * ch, lun=SS(t, arrive + .30, arrive + .45), braise=.16 * ch, avance=.4 * ch, aile=.05 + .9 * math.sin(t * 30) if sa > .05 else .35 * ch + .001)
        F.jet(Pp + V(0, 0, 1.3), (.1, .1, 1.5), t, 1.0, .08, .45, .95, .25, debut=arrive + .1)
        a = (fk[:, 0] + t * 2.2) % 1
        Fl.pose(Pp + np.stack([(fk[:, 1] - .5) * 1.0, (fk[:, 2] - .5) * .5, .4 + 1.5 * a], 1), .03 * (1 - a) * (t > arrive + .15))
        pose_cam(c, t, (0, (Pp[0] - 1.2, -1.2, 8.2), (Pp[0] + .2, 7, 8.0), 30), (d, (Pp[0] - .7, .9, 8.3), (Pp[0] + .1, 7, 8.05), 30), tremble=.15 + .5 * ch)
        eblouit(T, S, S2, c, t, 1.0, taille=1.1)
        return dict(pig=tuple(Pp + V(0, 0, 1.6)), toit=tuple(Pp + V(1.5, -1.0, -1.0)))
    return image


# ------------------------------------------------------------------ 15 : les nuages, et les passants
def nuages(d, couvre=1.05):
    from jupiter import mat_nuage, cumulus
    jour(.36, .15, zenith=(.03, .20, .60), horizon=(.30, .62, .90), sol_=3.6)
    coupe_ville()
    T = Gratte()
    T.lames(0)
    T.pose((0, -3, 0))
    r = np.random.default_rng(4)
    G = np.array([(u, v) for v in np.linspace(.16, .94, 8) for u in (-.75, -.25, .25, .75)])
    C = np.array([T.monde(u, v) for u, v in G]) + V(0, -.12, 0)
    Pf = np.array([-.6, -15.0, .3])
    n = len(G)
    a, b_ = Traits(n, (1, .70, .14), 1.7, .075, "arrive"), Traits(n, (1, .34, .01), 1.7, .085, "repart")
    ra = Rayon(T, n=4)
    so, h1 = sphere((0, 0, 0), 2.2, brille("soleil_r", (1, .66, .08), 1.7), s=48), Sprite(6.5, (1, .55, .08), 1.1, 2.0, nom="halo_s")
    mn = mat_nuage("nuee", (.97, .97, 1.0), (.50, .58, .78), em=.16)
    N = [cumulus(mn, 41 + i) for i in range(3)]
    vi = Visage("vn")
    S2 = Sprite(1.9, (1, .80, .35), 2.4, 2.0, croix=1.5, nom="etoile_a")
    c = Camera(30)

    def image(t):
        k = SS(t, .25, couvre)
        reste = 1 - .88 * SS(t, couvre - .40, couvre + .25)
        pz = C.mean(0) + SOLH * 17.5
        so.location = pz
        nu = C.mean(0) + SOLH * 9.3
        for i, (o, dec, e) in enumerate(zip(N, (V(1.5, 0, 0), V(-1.5, -3.4, -1.0), V(-1.7, 3.2, .8)), (4.3, 3.0, 3.1))):
            dep = V(0, -14 - 3 * i, 5)
            o.location = nu + dec + dep * (1 - OUT(k)) + V(0, .12 * math.sin(t * 2 + i), .12 * math.sin(t * 3 + 2 * i))
            o.scale = (e, e * 1.15, e * .95)
        M = mat4(np.array(N[0].location) + V(4.25, .1, -.4), rot(0, 0, 78), 2.1)
        fi = SS(t, couvre, couvre + .25)
        vi.pose(M, regard=(.5 * (1 - fi), -.2), effort=.15 * (1 - fi), bouche=.15 + .45 * fi)
        st = .48
        a.pose(C + SOLH * 16.5, C, 0, MIX(.42, 1, (reste - .12) / .88), .15, .80)
        a.o.hide_render = False
        b_.pose(C, np.tile(Pf, (n, 1)), 0, 1, .35 * reste, 1.0 * reste)
        ra.pose(Pf, t, reste, .6 + .9 * reste, sol_=(Pf[0], Pf[1], 0), force=6 * reste, traits=0, z=.07)
        T.chaud(lambda x, v: .5 * reste * (.75 + .25 * np.sin(x * 9 + v * 20 + t * 9)))
        pose_cam(c, t, (0, (35, -18, 11.5), (0, -9.0, 10.0), 30), (d, (33, -15, 12.0), (0, -9.3, 9.6), 30))
        h1.pose(pz, c, .9 - .35 * k, 1 + .03 * math.sin(t * 6))
        S2.pose(Pf + V(0, 0, .6), c, reste ** 2, .85 + .1 * math.sin(t * 20), t, avance=1.7)
        return dict(nuage=tuple(N[0].location), point=tuple(Pf))
    return image


SOLH = V(.0, -.55, .80) / np.linalg.norm([.0, -.55, .80])


def passants(d, touche=.72):
    jour(.34, .30, zenith=(.70, .22, .05), horizon=(1.0, .62, .25), sol_=4.0, contre=.8)
    rue(trou=(-4.2, 4.2))
    chantier()
    T = Gratte()
    T.pose((.6, 20, 0))
    T.lames(0)
    ra = Rayon(T, n=28)
    S, S2 = lueurs()
    Q = []
    for i, (h, pe, ch) in enumerate((((.95, .10, .35), (.90, .60, .45), (.85, .55, .12)), ((.02, .45, .62), (.55, .30, .17), (.03, .02, .015)), ((.10, .50, .12), (.80, .47, .30), (.45, .10, .02)))):
        b = Bonhomme(f"pa{i}", h, "aventurier", peau=pe, cheveux=ch)
        sans_lunettes(b)
        Q.append(b)
    mr, pa = monsieur(), Parapluie()
    chg = [sphere((s * .15, -.06, .17), .075, uni("chig", (.85, .55, .12), .75), s=18) for s in (-1, 1)]      # couettes de la première
    for o in chg:
        o.parent = Q[0].tete
    jo = boite((0, 0, 0), (.62, .03, .44), uni("journal", (.92, .90, .84), .8), biseau=.01)
    jl = [boite((-.02, -.02, .13 - .06 * i), (.50, .01, .02), uni("encre", (.15, .15, .17), .8)) for i in range(5)]
    for o in jl:
        o.parent = jo
    F = Fumee(80, (.72, .68, .64), .5, .4, 1.8, g=3)
    c = Camera(30)
    K = 2.05
    X = [-1.45, -.30, 1.55]

    def image(t):
        u = SS(t, -.1, touche)
        ps = V(2.6 - 2.35 * u, -3.1 + .5 * (1 - u), 0)
        ra.pose(ps + V(0, 0, .5), t, 1.0, 1.05, sol_=ps, z=.15, force=5.0, tache=.9)
        r = SS(t, touche - .12, touche + .10)
        for i, b in enumerate(Q):
            s = (-1, -1, 1)[i]
            x = X[i] + s * (.42, .55, .35)[i] * r - s * 0 + (1 - r) * .55 * (t - touche) * (1 if i < 2 else -1)
            ph = t * 11 + i
            sau = .28 * math.sin(np.clip((t - touche + .08) / .38, 0, 1) * math.pi)
            p = V(x, (-2.2, -1.85, -2.5)[i], .12 + .392 * K + sau)
            f = -90 if i < 2 else 90
            R = rot(0, 9 * s * r, 180 + (90 if i < 2 else -90) * (1 - r) * .75 + s * 12 * r)
            m = mele(((-.20, .10, .04), (.20, -.06, .04), *pas(ph, 1)), ((-.30, .16, .40), (.30, .16, .40), (-.12, .02, -.31), (.12, .02, -.31)), r)
            b.pose(p, R, K, m, bouche=.12 + .85 * r, yeux=1 + .4 * r, regard=(-s * .6 * r, -.4 * r), sourcil=.1 + .9 * r, tete=(4 * r, 0, 0))
        p, R = V(.55, -3.9, .12 + .392 * K), rot(0, 0, 180)
        o = BACK(LI(t, touche - .05, touche + .18))
        # le monsieur s'abrite sous son parapluie
        md = MIX(V(.20, .12, .06), V(.10, .18, .30), SS(t, touche - .25, touche))
        xm = .95 + .9 * (1 - u) * 0
        mr.pose(V(xm, -3.3, .12 + .30 * K + .06 * (1 - r)), rot(0, 0, 180 + 18), K, (MIX(V(-.20, .06, .04), V(-.14, .17, .36), r), md, (-.11, .14, -.27), (.11, .10, -.27)), bouche=.15 + .5 * r, yeux=1.05 + .3 * r, sourcil=.3 + .7 * r, tete=(6 * r, 0, 0), regard=(-.4, .6 * r))
        h = dans(V(xm, -3.3, .12 + .30 * K), rot(0, 0, 198), K, md)
        pa.pose(mat4(h - V(0, 0, .25), rot(-14, -6, 0) if o > .01 else rot(170, 0, 0), .95 * K), max(0, o))
        jo.matrix_world = mat4(MIX(V(-.3, -2.1, 1.2), V(-1.6, -2.6, 2.6), OUT(LI(t, touche, touche + .6))), rot(-20 + 300 * max(0, t - touche), 40 * r, 10), 1.1)
        F.jet(ps + V(0, 0, .25), (0, .1, 1.3), t, .9, .12, .55, .9, .35)
        pose_cam(c, t, (0, (.1, -9.2, 2.1), (.05, 0, 2.0), 30), (d, (.05, -7.9, 1.9), (.05, 0, 1.75), 30), tremble=.15 + .6 * r)
        eblouit(T, S, S2, c, t, 1.0)
        return dict(point=tuple(ps))
    return image


# ------------------------------------------------------------------ 16 : la météo pourrie
def pluie(d, ouvre=.50):
    rendu(.80, diffus=1)
    ciel(sol=(-.35, -.75, .6), zenith=(.13, .20, .36), horizon=(.42, .52, .68), bas=(.20, .22, .28), nuages=.85, ech=.9, force=.95, halo=0, ambiance=1.15, teinte_nuage=(.62, .68, .80))
    soleil((.42, .62, -.66), 1.3, (.75, .85, 1), .5)
    soleil((-.6, -.55, -.30), 1.6, (1, .78, .55), .2)
    ru = rue()
    mouille(ru, 1)
    chantier()
    T = Gratte(chantier=False)
    T.pose((-.6, 20, 0))
    T.lames(1)
    A = Auto()
    MA_ = mat4((.9, .75, 0), rot(0, 0, 20))
    A.pose(MA_, 0, .8, cote=-1, gouttes=0)
    b, pa, pi = monsieur(), Parapluie(), Pigeon()
    lampe((-3.2, 1.2, 3.4), 160, (1, .70, .36), .5)
    lampe((-1.6, -6.4, 1.7), 190, (1, .84, .66), .8)
    n = 420
    k = np.random.default_rng(3).random((n, 4))
    f = np.array([(q * 8 + j, q * 8 + (j + 1) % 4, q * 8 + 4 + (j + 1) % 4, q * 8 + 4 + j) for q in range(n) for j in range(4)])
    gt = maillage("pluie", np.zeros((n * 8, 3)), f, brille("pluie", (.72, .84, 1.0), 1.0, "op"), attrs=("op",))
    gt.visible_shadow = gt.visible_diffuse = False
    E = Points("rebonds", 260, uni("goutte_r", (.80, .90, 1), .1, emission=.35))
    ek = np.random.default_rng(4).random((260, 4))
    fl = plat(-4, 4, -5.2, -2.9, .0, uni("x", (0, 0, 0)))
    fl.hide_render = True
    me = Mat("flaque_e")
    me.fin(me.principe((.10, .14, .20), .03, normale=relief_(me, me.bruit(pos(me), 5, 2), .12, .03), Coat_Weight=1))
    fa = []
    for x, y, r, e in ((-.9, -3.6, .95, 1), (1.5, -4.6, .7, 2), (.9, -1.2, 1.2, 3)):
        a = np.linspace(0, 2 * np.pi, 60, endpoint=False)
        q = r * (1 + .18 * np.sin(a * 3 + e) + .10 * np.sin(a * 5 + 2 * e))
        z = .126 if y < -2.7 else .012
        o = maillage("flaque_e", np.concatenate([np.stack([x + 1.3 * q * np.cos(a), y + .6 * q * np.sin(a), np.full(60, z)], 1), [[x, y, z]]]), [(60, i, (i + 1) % 60, (i + 1) % 60) for i in range(60)], me.m, lisse=False)
    Ri = [rond(1, .012, uni("ride_e", (.75, .85, .95), .1), 36, 6) for _ in range(9)]
    c = Camera(31)
    K = 2.2
    cw = np.array([(-.01, -.01), (.01, -.01), (.01, .01), (-.01, .01)]) * .55

    def image(t):
        u = (k[:, 2] + t * 1.5 * (.85 + .3 * k[:, 3])) % 1
        X, Y, Z = (k[:, 0] - .5) * 11, -4.4 + 8.5 * k[:, 1], 9.0 * (1 - u)
        # rien sous le parapluie
        sec = (np.hypot(X + .05, Y + 2.7) < 1.35) & (Z < 3.1)
        P = np.zeros((n, 8, 3))
        L = .30 + .25 * k[:, 3]
        for j in range(4):
            P[:, j] = np.stack([X + cw[j, 0], Y + cw[j, 1], Z], 1)
            P[:, j + 4] = np.stack([X + cw[j, 0] + .05 * L, Y + cw[j, 1], Z + L], 1)
        bouge(gt, P.reshape(-1, 3), op=np.repeat(.50 * ~sec, 8))
        a = (ek[:, 0] + t * 3.1) % 1
        cy = np.floor(ek[:, 0] + t * 3.1)
        ex, ey = ((ek[:, 1] + cy * .37) % 1 - .5) * 8, -5.6 + 7 * ((ek[:, 2] + cy * .61) % 1)
        ou = np.hypot(ex + .05, ey + 2.7) > 1.1
        E.pose(np.stack([ex + (ek[:, 3] - .5) * .3 * a, ey, .13 + .9 * a - 1.0 * a * a], 1), .016 * (1 - a) * ou)
        for i, o in enumerate(Ri):
            q = (t * 1.3 + i * .37) % 1
            x, y = ((-.9, -3.6), (1.5, -4.6), (.9, -1.2))[i % 3]
            o.location = (x + .5 * math.sin(i * 5), y + .2 * math.cos(i * 7), .130 if y < -2.7 else .018)
            o.scale = (.05 + .30 * q, (.05 + .30 * q) * .7, max(.01, 1 - q))
        # il danse
        o = BACK(LI(t, ouvre - .38, ouvre - .12))
        ph = t * 6.2
        da = SS(t, ouvre, ouvre + .2)
        sw = math.sin(ph) * da
        p = V(-.05 + .16 * sw, -2.7, .12 + .392 * K + .10 * abs(math.cos(ph)) * da)
        R = rot(0, 9 * sw, 180 + 16 * math.sin(ph * .5) * da)
        md = MIX(V(.20, .12, .10), V(.13, .13, .44), SS(t, .0, ouvre - .2))
        mg = MIX(V(-.22, .06, .04), V(-.40, .03, .22 + .10 * sw), da)
        pg = V(-.10, .02, -.33) + V(-.16, .05, .12) * max(0, sw)
        pd = V(.10, .02, -.33) + V(.16, .05, .12) * max(0, -sw)
        b.pose(p, R, K, (mg, md, pg, pd), bouche=.45 + .35 * da, yeux=1.05 - .25 * da * (math.sin(t * 2.1) > .2), regard=(0, .2), sourcil=.35, tete=(-6, -9 * sw, 0))
        h = dans(p, R, K, md)
        pa.pose(mat4(h - V(0, 0, .10), rot(0, 7 * sw, 0) @ rot(6, 0, 0), .92 * K), max(0, o))
        pi.pose((-.98 + .0 * sw, -3.15, .12 + .10 * abs(math.sin(ph)) * da), rot(0, 0, 180 + 20 - 10 * sw), 1.55, tete=(-4, 12 * sw, 0), lun=SS(t, .25, .45), yeux=1, avance=max(0, sw), aile=.18 * abs(sw) * da + .001)
        pose_cam(c, t, (0, (.25, -8.0, 1.75), (.05, 0, 2.15)), (d, (-.05, -7.2, 1.65), (.0, 0, 2.05)))
        return dict(mr=tuple(p), par=tuple(h + V(0, 0, 1.9)), tour=tuple(T.monde(0, 1)))
    return image


ORDRE = dict(fond=1, forme=2, gare=3, retour=4, tour=5, cuillere=(5, 1.72), rayons=6, oeuf=7, attends=8, lames=9, supprime=(9, 2.85), degres=10, vegas=11, piscine=12, ajoute=13, calcul=14, toits=(14, 1.78), nuages=15, passants=(15, 2.32), pluie=16)

SCENES = {k: globals().get(k) for k in ORDRE}
