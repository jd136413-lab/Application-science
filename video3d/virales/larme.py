"""La larme de verre (goutte du Prince Rupert)."""
from decor import *

TETE = 1.0                                                              # rayon de la tête


def ligne_larme(q=1.0, long=1.0):
    """Axe de la larme, tête à l'origine, queue qui monte en se courbant."""
    s = np.linspace(0, 1, 60)
    z = -.95 + 9.2 * s * long
    return np.stack([.9 * q * np.sin(np.maximum(s - .15, 0) * 4.3) * s * 1.6, .25 * q * np.sin(s * 7) * s, z], 1)


def rayon_larme(s):
    z = s * 9.2
    r = np.where(z < 1, np.sqrt(np.clip(1 - (z - 1) ** 2, 0, 1)), 0)
    k = np.clip((z - 1) / 2.6, 0, 1)
    c = (1 - k) ** 2 * (1 + 2 * k) * .90 + .10 * (1 - .78 * s)
    return np.where(z < 1, r, c)


def larme(mat, q=1.0, n=150, cotes=56, fin=1.0, nom="larme", gros=1.0):
    from scipy.interpolate import CubicSpline
    s = np.concatenate([[1e-4, .002, .006], np.linspace(.012, fin, n)])
    L = ligne_larme(q)
    C = CubicSpline(np.linspace(0, 1, len(L)), L)(s)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    U = np.cross(T, (0, 1, 0))
    U /= np.linalg.norm(U, axis=1)[:, None]
    W_ = np.cross(U, T)
    R = rayon_larme(s) * gros
    R[0] = .004
    a = np.linspace(0, 2 * np.pi, cotes, endpoint=False)
    co = C[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W_[:, None])
    N = len(s)
    f = [(i * cotes + j, i * cotes + (j + 1) % cotes, (i + 1) * cotes + (j + 1) % cotes, (i + 1) * cotes + j) for i in range(N - 1) for j in range(cotes)]
    o = maillage(nom, co.reshape(-1, 3), f, mat, attrs=("u", "vis", "bord"))
    bouge(o, u=np.repeat(s, cotes), vis=np.ones(N * cotes), bord=np.zeros(N * cotes))
    return o



def axe_larme(s, q=1.0):
    L = ligne_larme(q)
    k = np.linspace(0, 1, len(L))
    return np.stack([np.interp(s, k, L[:, i]) for i in range(3)], -1)


def lit_u(l):
    u = np.zeros(len(l.data.vertices), np.float32)
    l.data.attributes["u"].data.foreach_get("value", u)
    return u


def lit_co(o):
    co = np.zeros(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def verre_coupe(nom="verre"):
    """Verre dont on efface une partie (attribut vis) : la fissure mange la larme."""
    m = Mat(nom)
    g = m.n("BsdfGlass", (.97, 1, .99), 0.0, 1.5)
    tr = m.n("BsdfTransparent", (.97, 1, .99))
    s = m.n("MixShader", m.math("MULTIPLY", m.n("LightPath", sortie=1), .80), g, tr)
    return m.fin(m.n("MixShader", m.plage(m.attr("vis"), .45, .55), m.n("BsdfTransparent"), s))


ARC = ((0, (.95, .10, .42)), (.18, (1, .50, .03)), (.34, (1, .92, .12)), (.52, (.10, .85, .30)), (.70, (.02, .55, 1)), (.86, (.35, .12, .95)), (1, (.95, .10, .42)))


def arc_en_ciel(nom="polar", franges=3.0, em=.55):
    """La larme vue entre deux filtres polarisants : les tensions du verre deviennent des bandes de couleur."""
    m = Mat(nom)
    f = m.n("LayerWeight", .5, sortie=1)
    k = m.math("FRACT", m.math("ADD", m.math("MULTIPLY", m.math("POWER", f, 1.5), franges), m.math("ADD", m.attr("bord"), m.math("MULTIPLY", m.attr("u"), 2.2))))
    c = m.rampe(k, *ARC)
    return m.fin(m.principe(c, .05, emission=c, force=em, Coat_Weight=1.0))


def atelier(coul=(.10, .20, .24), lueur=(.10, .55, .70), haut=(.02, .16, .24), bloc=True, verre_=8, expo=.25):
    rendu(expo, verre=verre_)
    studio(haut=haut, lueur=lueur)
    s = disque(40, beton("sol", coul, .5), -3.0 if bloc else 0.0)
    if bloc:
        revolution([(0, 0), (2.9, 0), (3.0, -.12), (3.0, -2.9), (0, -3)], bois("billot", (.44, .23, .10), (.27, .125, .05), .6), cotes=80)
    panneau((-6, -3, 6), (0, 0, 2), 3, 900, (1, .96, .9), 2.5)
    panneau((6, 2, 5), (0, 0, 2), 2, 700, (.6, .85, 1), 3)
    panneau((0, -5, 9), (0, 0, 0), 4, 500)


class Marteau:
    """Manche en frêne, tête d'acier. La main tourne autour du bout du manche."""

    def __init__(self, k=1.0):
        self.e, self.k = lier(bpy.data.objects.new("marteau", None)), k
        ac = metal("acier", (.50, .52, .55), .24, .4, .35)
        ma = bois("manche", (.62, .36, .15), (.30, .14, .05), .5, axe=0)
        a = fuseau([(0, 0, 0), (2.5, 0, .05), (5.0, 0, 0), (6.0, 0, 0)], [.34, .26, .24, .26], [.42, .30, .28, .30], ma, n=40)
        pr = [(0, 0), (.62, 0), (.74, .10), (.74, .55), (.55, .72), (.52, 1.9), (.60, 2.1), (.50, 2.6), (.16, 3.3), (0, 3.34)]
        b = revolution([(r, z - 1.25) for r, z in pr], ac, cotes=56)
        b.location = (6.0, 0, 0)
        g = fuseau([(-.05, 0, 0), (1.9, 0, .04)], [.40, .33], [.47, .37], uni("gomme", (.75, .02, .015), .55))
        for o in (a, b, g):
            o.parent = self.e

    def pose(self, pivot, angle, lacet=0.0):
        """angle en degrés : 0 = manche à plat, positif = tête levée."""
        self.e.matrix_world = Matrix.Translation(Vector(pivot)) @ rot(0, 0, lacet).to_4x4() @ rot(0, -angle, 0).to_4x4() @ Matrix.Diagonal((self.k,) * 3 + (1,))


class Pince:
    """Pince à manches rouges, pointe à l'origine, manches vers +x."""

    def __init__(self, k=1.0):
        self.e, self.k = lier(bpy.data.objects.new("pince", None)), k
        ac, ro = metal("acier_p", (.42, .44, .48), .25, .3, .3), uni("rouge_p", (.80, .02, .012), .35, Coat_Weight=.4)
        self.b = []
        for s in (-1, 1):
            h = lier(bpy.data.objects.new("branche", None))
            h.parent = self.e
            h.location = (1.9, 0, 0)
            a = fuseau([(-1.9, 0, .02 * s), (-1.0, 0, .17 * s), (-.1, 0, .22 * s), (.55, 0, -.12 * s), (1.0, 0, -.28 * s)], [.10, .22, .34, .30, .24], [.04, .15, .28, .22, .18], ac, n=40, haut=(0, 1, 0))
            m = fuseau([(.8, 0, -.24 * s), (2.0, 0, -.62 * s), (3.6, 0, -.80 * s), (5.2, 0, -.66 * s)], [.25, .27, .27, .22], [.20, .24, .25, .20], ro, n=40, haut=(0, 1, 0))
            a.parent = m.parent = h
            self.b.append((h, s))
        r = revolution([(0, -.40), (.26, -.40), (.26, .40), (0, .40)], metal("rivet", (.6, .6, .62), .2), cotes=40)
        r.rotation_euler, r.location, r.parent = (math.pi / 2, 0, 0), (1.9, 0, 0), self.e

    def pose(self, p, ouvre, R=None):
        self.e.matrix_world = Matrix.Translation(Vector(p)) @ (R or rot()).to_4x4() @ Matrix.Diagonal((self.k,) * 3 + (1,))
        for h, s in self.b:
            h.rotation_euler = (0, s * math.radians(ouvre), 0)


class Boom:
    """La larme se pulvérise, de la queue vers la tête. M : matrice de l'objet (mêmes axes que la larme)."""

    def __init__(self, n=7000, g=1, q=1.0, vite=1.0):
        r = np.random.default_rng(g)
        self.n = n
        s = np.where(r.random(n) < .72, r.beta(1.6, 3.2, n) * .22, r.random(n))                 # surtout la tête
        R = rayon_larme(s)
        a, k = r.uniform(0, 6.283, n), np.sqrt(r.random(n))
        self.s = s
        d = np.stack([np.cos(a) * k, np.sin(a) * k, r.normal(0, .35, n)], 1)
        self.p0 = axe_larme(s, q) + d * R[:, None] * [1, 1, .3]
        self.v = (d + r.normal(0, .25, (n, 3))) * (1.4 + 6.5 * R[:, None] * r.random((n, 1)) ** 1.5) * vite
        self.r = (.008 + .030 * r.random(n) ** 3) * (.5 + R)
        self.k = r.random(n)
        m = Mat("poudre")
        m.fin(m.principe((.93, .97, 1.0), .12, emission=(.75, .92, 1.0), force=.25, Coat_Weight=1.0))
        self.P = Points("poudre", n, m.m)
        ng = 260
        self.ig = np.argsort(-R * (.3 + self.k))[:ng]
        self.E = Eclats(ng, verre("eclats_v"), g=g)
        self.F = Fumee(110, (.90, .96, 1.0), .30, .45, 1.2, g=g + 7)
        self.fr = r.integers(0, n, 110)

    def pose(self, t, M=None, T=.10, frein=3.2, g=(0, 0, -2.0), ech=1.0, sol_=None, dust=1.0):
        """t : temps depuis la casse ; T : durée de la course de la fissure (au ralenti)."""
        a = t - T * (1 - self.s)
        u = np.maximum(a, 0)
        dep = (1 - np.exp(-frein * u)) / frein
        vu = a > 0
        M = np.array(M) if M is not None else np.eye(4)
        P = (self.p0 + self.v * dep[:, None]) @ M[:3, :3].T + M[:3, 3] + .5 * np.asarray(g, float) * (u ** 2)[:, None]
        if sol_ is not None:
            P[:, 2] = np.maximum(P[:, 2], sol_ + self.r + .18 * self.k * np.exp(-.3 * np.hypot(P[:, 0], P[:, 1]) ** 2))
        k = np.linalg.norm(M[:3, 0]) * ech
        self.P.pose(P, self.r * k * vu)
        i = self.ig
        self.E.pose(P[i], u[i] * (4 + 9 * self.k[i]), (.06 + .26 * self.k[i] ** 2) * k * vu[i])
        f = self.fr
        uf = u[f]
        self.F.p.pose(P[f] + np.array([0, 0, .25]) * uf[:, None], (.10 + .55 * (1 - np.exp(-3 * uf))) * k * vu[f], op=dust * np.exp(-1.1 * uf) * vu[f])


def mat4(p=(0, 0, 0), R=None, k=1.0):
    return Matrix.Translation(Vector(p)) @ (R or rot()).to_4x4() @ Matrix.Diagonal((k, k, k, 1))


COUCHEE = mat4((0, 0, .98), rot(0, 62, 0))                                  # tête posée, queue vers la droite


def choc(t, T, a=55.0, lever=.30):
    """Angle du marteau autour des coups T : il monte, frappe d'un coup sec et rebondit."""
    r = a
    for x in T:
        e = t - x
        if -lever < e <= 0:
            r = min(r, a * (1 - (1 + e / lever) ** 2.2))
        elif e > 0:
            r = a * OUT(min(1, e / .34))
    return r


def marteau(d, T=(.22, 1.02, 1.80)):
    atelier()
    revolution([(0, .02), (1.75, .02), (1.85, -.05)], metal("plaque", (.34, .36, .40), .3, .4, .5), cotes=80)
    l = larme(verre())
    l.matrix_world = COUCHEE
    M = Marteau()
    F, E = Fumee(50, (.95, .97, 1), .35, .4, g=4), Points("etinc", 120, brille("etinc", (1, .62, .18), 14))
    r = np.random.default_rng(5)
    v = r.normal(0, 1, (120, 3)) * [1, 1, .5] + [0, 0, .8]
    c = Camera(46)

    def image(t):
        h = choc(t, T, 40)
        M.pose((-5.72, -.15, 3.24), h * .9, 0)
        av = [x for x in T if t >= x]
        e = t - av[-1] if av else 9
        E.pose(V(0, 0, 1.95) + v * (1 - math.exp(-5 * e)) * .9 + V(0, 0, -3) * e * e, .018 * (1 - e / .35) if e < .35 else 0)
        F.eclate((0, 0, 1.9), e if e < 1 else -1, .9, .05, .28, .5, .6)
        s = math.exp(-9 * e) * math.sin(e * 70) * .10 if e < .8 else 0
        u = t / max(d, 2)
        c.pose((1.6 + 1.2 * u, -13.6 + 1.0 * u, 4.9 - .5 * u), (.1, 0, 2.75 + s), flou=13.6, ouv=.5)
        return dict(tete=(0, -.9, 1.1))
    return image


def pince(d, casse=1.02):
    """La pince casse la queue : tout explose, au ralenti."""
    atelier(lueur=(.75, .28, .06), haut=(.16, .05, .06), coul=(.20, .12, .11))
    l = larme(verre_coupe())
    l.matrix_world = mat4((0, 0, .96))
    u_ = lit_u(l)
    B, P = Boom(10000), Pince(.72)
    b = axe_larme(.60) + V(0, 0, .96)
    c = Camera(46)
    fl = lampe((0, -2, 3), 0, (1, .85, .6), 1.0)

    def image(t):
        e = t - casse
        bouge(l, vis=(u_ < (1 - e / .16 if e > 0 else 2)) * 1.0)
        B.pose(e * .55, mat4((0, 0, .96)), T=.16 * .55, g=(0, 0, -.9), dust=.9)
        k = SS(t, 0, casse - .15)
        P.pose(MIX(b + V(2.2, -.2, .2), b, k) + V(.5, 0, .1) * SS(e, 0, .5), 13 * (1 - SS(t, casse - .15, casse)), rot(0, -28, 0))
        fl.data.energy = 5000 * math.exp(-9 * e) if e > 0 else 0
        u = t / d
        c.pose((1.2 - 1.6 * u, -14.5 + 1.5 * u, 4.4), (.2, 0, 3.3 - .9 * SS(t, casse, casse + .8)), tremble=2.5 * math.exp(-3 * e) if e > 0 else 0, t=t, flou=14, ouv=.6)
        return dict(queue=tuple(b), tete=(0, -.9, 1))
    return image


# ------------------------------------------------------------------ la fabrication
def mat_fondu(nom="fondu", force=2.0):
    m = Mat(nom)
    f = m.n("LayerWeight", .45, sortie=1)
    c = m.rampe(f, (0, (1, .36, .03)), (.55, (1, .15, .006)), (1, (.70, .03, .002)))
    return m.fin(m.principe((1, .3, .03), .08, emission=c, force=force, Coat_Weight=1))


def bassine(r=3.3, h=8.0, niveau=.86):
    p = Mat("paroi")
    k = p.n("LayerWeight", .28, sortie=1)
    p.fin(p.n("MixShader", p.math("ADD", .05, p.math("MULTIPLY", k, .55), borne=True), p.n("BsdfTransparent", (.93, .98, 1)), p.n("BsdfGlossy", (.9, .97, 1), .02)))
    v = revolution([(0, -.15), (r + .12, -.15), (r + .12, h), (r, h), (r, 0), (0, 0)], p.m, cotes=96)
    m = Mat("eau_b")
    z = m.n("SeparateXYZ", m.n("NewGeometry", sortie=0), sortie=2)
    f = m.n("LayerWeight", .25, sortie=1)
    c = m.melange(m.plage(z, 0, h), (.005, .16, .42), (.05, .55, .85))
    e = m.n("AddShader", m.n("BsdfGlossy", (.8, .95, 1), .03), m.n("Emission", c, .55))
    m.fin(m.n("MixShader", m.math("ADD", .22, m.math("MULTIPLY", f, .5), borne=True), m.n("BsdfTransparent", (.70, .93, 1)), e))
    o = revolution([(0, .02), (r - .03, .02), (r - .03, h * niveau), (0, h * niveau)], m.m, cotes=96)
    return v, o, h * niveau


def bulles(n, g=1):
    m = Mat(f"bulles{g}")
    f = m.math("POWER", m.n("LayerWeight", .4, sortie=1), 1.4)
    m.fin(m.n("MixShader", m.math("ADD", .10, m.math("MULTIPLY", f, .85), borne=True), m.n("BsdfTransparent"), m.n("Emission", (.85, .97, 1), 1.3)))
    return Points("bulles", n, m.m)


def fonte(d, lache=.9):
    """Une goutte de verre fondu s'étire, tombe et plonge dans l'eau."""
    atelier(bloc=False, lueur=(.05, .30, .50), haut=(.015, .07, .16), coul=(.08, .13, .18), verre_=10)
    _, _, N = bassine()
    mf = mat_fondu()
    l = larme(mf, n=110)
    c0 = lit_co(l)
    c0[:, 2] += .95

    def etire(lam):                                                       # longueur de la queue : 0 = boule, 1 = larme
        q = c0.copy()
        h = np.maximum(c0[:, 2] - 1.25, 0)
        q[:, 2] = np.minimum(c0[:, 2], 1.25) + h * lam
        q[:, 0] = c0[:, 0] * lam + (1 - lam) * np.where(h > 0, c0[:, 0] - np.interp(c0[:, 2], axe_larme(np.linspace(0, 1, 60))[:, 2] + .95, axe_larme(np.linspace(0, 1, 60))[:, 0]), c0[:, 0])
        q[:, 2] -= .95
        bouge(l, q)
    can = fuseau([(0, 0, 0), (0, 0, 7)], .42, .42, verre("canne", (1, .98, .95)), haut=(0, 1, 0))
    bout_ = sphere((0, 0, 0), .62, mf)
    lum = lampe((0, -1, 0), 900, (1, .42, .08), .8)
    F = Fumee(90, mat=feu("torche", 1.6, 7, ((.05, .2, 1), (.25, .55, 1), (1, .8, .5))), g=3)
    Vap, B = Fumee(90, (.95, .97, 1), .5, .35, g=8), bulles(260)
    k = np.random.default_rng(2).random((260, 4))
    fuseau([(-5.6, 0, 14.2), (-2.1, 0, 14.6)], [.34, .22], [.34, .22], metal("torche", (.75, .48, .20), .25, .2), ouvert=True)
    c = Camera(40)

    def image(t):
        H = 14.6
        can.location = (0, 0, H + .3)
        bout_.location = (0, 0, H)
        bout_.scale = (1, 1, 1 + .25 * SS(t, 0, lache))
        e = t - lache
        te = math.sqrt((H - 2.4 - N) / 16)                                      # entrée dans l'eau
        if e < 0:
            z, lam, kk = H - .5 - 1.9 * SS(t, 0, lache) ** 2, .30, .58 + .24 * SS(t, 0, lache)
        else:
            z, lam, kk = H - 2.4 - 16 * e * e, .30 + .32 * SS(e, 0, .5), .82
        if e > te:
            z = N - 4.9 * OUT(min(1, (e - te) / .9))
            lam = .62
        etire(lam)
        l.matrix_world = Matrix.Translation((0, 0, z)) @ Matrix.Diagonal((kk, kk, kk, 1))
        lum.location = (0, -2.0, z)
        F.jet((-2.0, 0, 14.6), (4.2, 0, 0), t, .5, .18, .55, .9, .10)
        x = e - te
        Vap.eclate((0, 0, N + .2), x if x > 0 else -1, 2.6, .3, 1.1, .8, 2.2, 1.0, .5)
        q = (k[:, 0] + t * 1.1) % 1
        on = (x > 0) * (k[:, 3] < SS(x, 0, .3))
        a = k[:, 1] * 6.283
        rr = (.35 + 1.0 * k[:, 2]) * (1 - .3 * q)
        B.pose(np.stack([rr * np.cos(a), rr * np.sin(a), np.minimum(N - .05, z - .6 + (N - z + .6) * q)], 1), (.04 + .11 * k[:, 3] * q) * on)
        y = MIX(13.3, 5.2, SS(t, lache - .1, lache + te + .25))
        c.pose((1.5, -17 + 2.5 * SS(t, lache, d), y + 1.2), (0, 0, y), flou=17, ouv=.8)
        return dict(goutte=(0, 0, z + 1), eau=(2.2, -2.2, 4))
    return image


def coupe_larme(mat, n=130, m=41, fin=.55):
    """Face coupée de la larme (plan y = 0). Attributs : p = distance au bord (0 à 1) ; u = position le long de l'axe."""
    s = np.concatenate([[1e-4, .003], np.linspace(.008, fin, n)])
    C, R = axe_larme(s, 0.0), rayon_larme(s)
    k = np.linspace(-1, 1, m)
    co = np.stack([C[:, :1] + R[:, None] * k, np.zeros((len(s), m)), C[:, 2:] * np.ones((1, m))], -1)
    z = (C[:, 2] + .95)[:, None]
    p = np.where(z < 1.0, 1 - np.sqrt(np.clip((R[:, None] * k) ** 2 + (z - 1) ** 2, 0, 1)), R[:, None] * (1 - np.abs(k)))
    o = maillage("coupe", co.reshape(-1, 3), grille(m, len(s)), mat, lisse=False, attrs=("p", "u", "c", "e"))
    bouge(o, p=p.ravel(), u=np.repeat(s, m), c=np.zeros(p.size), e=np.zeros(p.size))
    return o, p.ravel(), np.repeat(s, m)


def mat_coupe_chaud():
    """c : chaleur 0..1 (orange fondu au cœur, bleu verre froid au bord) ; e : tension, montrée en bandes de couleur."""
    m = Mat("coupe")
    k = m.attr("c")
    froid = m.melange(m.bruit(pos(m), 3, 3), (.04, .48, .80), (.10, .70, .95))
    chaud = m.rampe(k, (0, (.55, .012, .002)), (.5, (1, .13, .005)), (1, (1, .38, .04)))
    f = m.plage(k, .30, .42)
    ar = m.rampe(m.math("FRACT", m.math("MULTIPLY", m.attr("p"), 3.1)), *ARC)
    c = m.melange(m.attr("e"), m.melange(f, froid, chaud), ar)
    fo = m.math("ADD", m.math("MULTIPLY", f, 1.1), m.math("ADD", .30, m.math("MULTIPLY", m.attr("e"), .45)))
    return m.fin(m.principe(c, .25, emission=c, force=fo, Coat_Weight=.5))


def demi(l):
    """Ne garde que la moitié arrière du verre."""
    co = lit_co(l)
    co[:, 1] = np.maximum(co[:, 1], .012)
    bouge(l, co)
    return l


def scene_coupe():
    rendu(.2, verre=6)
    studio(haut=(.006, .05, .17), bas=(.002, .012, .05), lueur=(.02, .17, .42), large=2.0, force=.6)
    panneau((-6, -5, 6), (0, 0, 1), 3, 700, (.9, .97, 1), 2.5)
    panneau((6, -3, 4), (0, 0, 1), 2, 500, (.7, .9, 1), 3)
    o, p, s = coupe_larme(mat_coupe_chaud())
    l = demi(larme(verre("coque", (.8, .95, 1.0)), q=0.0, n=120, fin=.55))
    B = bulles(160, g=6)
    k = np.random.default_rng(4).random((160, 4))

    def bul(t):
        q = (k[:, 0] + t * (.10 + .12 * k[:, 3])) % 1
        x = (k[:, 1] - .5) * 9
        B.pose(np.stack([x + .15 * np.sin(q * 20 + k[:, 2] * 6), 1.5 + 5 * k[:, 2], -4 + 12 * q], 1), .02 + .07 * k[:, 3] ** 2)
    return o, p, s, l, bul


def chaleur(p, x):
    """x = 0 : tout est fondu ; 1 : tout est froid. Le froid entre par le bord."""
    return np.clip((p - .95 * x + .30) / .55, 0, 1) * (1 - .35 * x)


def durcit(d):
    o, p, s, l, bul = scene_coupe()
    c = Camera(44)

    def image(t):
        bouge(o, c=chaleur(p, .04 + .46 * SS(t, .1, d * .75)))
        bul(t)
        u = t / d
        c.pose((1.6 - 1.2 * u, -11.5 + 2.2 * u, 1.8), (0, 0, 1.15 - .25 * u), flou=10.5, ouv=1.2)
        return dict(bord=(-.93, 0, .25), coeur=(.05, -.05, .05), haut=(0, 0, 2.4))
    return image


def fleches(n, mat):
    L = [fleche(mat) for _ in range(n)]
    return L


def vise(o, p, d, k):
    """Flèche dont la pointe touche p, dirigée selon d, longueur k."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    o.matrix_world = Matrix.Translation(Vector(np.asarray(p, float) - d * 1.35 * k)) @ Vector(d).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((max(k, 1e-4),) * 3 + (1,))


def tire(d):
    """Le cœur refroidit, rétrécit et tire la surface vers l'intérieur."""
    o, p, s, l, bul = scene_coupe()
    F = fleches(10, uni("fl", (1, .10, .03), .3, emission=.9, Coat_Weight=.6))
    c = Camera(44)

    def image(t):
        bouge(o, c=chaleur(p, .50 + .45 * SS(t, .1, d * .7)))
        bul(t)
        pu = .06 * math.sin(t * 9)
        for i, f in enumerate(F):
            a = math.radians(-205 + i * 25.5)
            dr = V(math.cos(a), 0, math.sin(a))
            vise(f, dr * (.30 + pu) + V(0, -.10, .05), -dr, .44 * BACK(LI(t, .55 + .05 * i, .95 + .05 * i)))
        e = 1 - .030 * SS(t, .6, d) * (1 + .3 * math.sin(t * 9))
        for q in (o, l):
            q.scale = (e, e, e)
        u = t / d
        c.pose((.4 - .6 * u, -9.3 + 1.2 * u, 1.3), (0, 0, .75 - .2 * u), flou=8.8, ouv=1.2)
        return dict(coeur=(0, 0, 0))
    return image


def ecrase(d):
    """Lumière polarisée : la surface écrasée apparaît en bandes de couleur, des flèches l'écrasent de partout."""
    rendu(.15, verre=4)
    studio(haut=(.03, .02, .12), bas=(.008, .005, .035), lueur=(.20, .10, .55), large=2.2, force=.4)
    panneau((-6, -5, 6), (0, 0, 1), 3, 500, (1, .97, 1), 2.5)
    panneau((6, -3, 4), (0, 0, 1), 2, 420, (.7, .8, 1), 3)
    l = larme(arc_en_ciel(), q=.8)
    F = fleches(12, uni("fl", (1, .78, .05), .3, emission=.7, Coat_Weight=.6))
    c = Camera(44)
    n = len(l.data.vertices)

    def image(t):
        bouge(l, bord=np.full(n, .55 * t))
        pu = .10 * abs(math.sin(t * 5))
        for i, f in enumerate(F):
            a = math.radians(-215 + i * 250 / 11)
            dr = V(math.cos(a), -.25, math.sin(a))
            k = BACK(LI(t, .10 + .03 * i, .45 + .03 * i))
            vise(f, dr * (1.12 + pu + .8 * (1 - k)), -dr, .62 * k)
        l.scale = (1 - .09 * pu,) * 3
        u = t / d
        c.pose((-1.8 + 3.2 * u, -12.2 + 1.4 * u, 2.0), (0, 0, .95), flou=12, ouv=1.2)
        return dict(haut=(0, 0, 3.0))
    return image


def fissure(d):
    """Gros plan de la surface : une fissure essaie de s'ouvrir, deux bonshommes la referment en poussant."""
    rendu(.35, verre=6)
    ciel(sol=(.4, -.6, .6), nuages=.5, ech=.8, zenith=(.01, .20, .75), horizon=(.22, .60, 1.0), force=1.5)
    soleil((-.4, .6, -.7), 3.2, (1, .95, .88))
    x = np.linspace(-9, 9, 181)
    z = np.array([0, -.15, -.45, -.9, -1.5, -2.3, -3.2, -6.0])
    m = Mat("bloc")
    k = m.math("FRACT", m.math("ADD", m.math("MULTIPLY", m.n("SeparateXYZ", m.n("NewGeometry", sortie=0), sortie=2), .30), m.attr("g")))
    ar = m.rampe(k, (0, (.03, .55, .85)), (.3, (.10, .80, .75)), (.5, (.30, .88, .45)), (.72, (.98, .80, .15)), (.9, (1, .40, .10)), (1, (.03, .55, .85)))
    m.fin(m.principe(ar, .06, emission=ar, force=.25, Coat_Weight=1.0))
    X, Z = np.meshgrid(x, z)
    face = maillage("face", np.zeros((X.size, 3)), grille(len(x), len(z)), m.m, attrs=("g",))
    dessus = maillage("dessus", np.zeros((2 * len(x), 3)), grille(len(x), 2), m.m, attrs=("g",))
    creux = maillage("creux", np.zeros((48, 3)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(23)], brille("creux", (.55, .01, .01), .9), lisse=False)
    bo = [Bonhomme("a", (.95, .16, .03), "aventurier"), Bonhomme("b2", (.05, .45, .95), "aventurier", cheveux=(.35, .16, .04))]
    c = Camera(36)

    def image(t):
        o = max(.004, .55 * SS(t, .0, .30) * (1 - SS(t, .45, .95)) + .03 * math.sin(t * 22) * SS(t, .9, 1.1))
        prof = 3.0 * (.30 + .70 * min(1, o / .4))
        w = o * np.clip(1 + Z / prof, 0, 1) ** .8
        zig = .16 * np.sin(Z * 5.0) + .07 * np.sin(Z * 13)
        PX = X + (np.where(X >= 0, 1, -1) * w + zig * np.clip(-Z * 2, 0, 1)) * np.exp(-np.abs(X) / 1.6)
        bouge(face, np.stack([PX, 0 * X, Z], -1).reshape(-1, 3), g=(.10 * np.exp(-np.abs(X) / 2.0)).ravel())
        d0 = PX[0]
        bouge(dessus, np.concatenate([np.stack([d0, 0 * d0, 0 * d0], 1), np.stack([d0, 0 * d0 + 90, 0 * d0], 1)]), g=np.zeros(2 * len(x)))
        zz = np.linspace(0, -prof, 24)
        P = np.stack([(.16 * np.sin(zz * 5) + .07 * np.sin(zz * 13)) * np.clip(-zz * 2, 0, 1), 0 * zz - .03, zz], 1)
        ww = np.maximum(.030, o * np.clip(1 + zz / prof, 0, 1) ** .8)[:, None] * [[1, 0, 0]]
        bouge(creux, np.stack([P - ww, P + ww], 1).reshape(-1, 3))
        pas = SS(t, .30, .75)
        for i, (b, sg) in enumerate(zip(bo, (-1, 1))):
            xb = sg * (2.35 - .80 * pas + .05 * math.sin(t * 24 + i) * pas)
            e = .5 + .5 * math.sin(t * 9 + i * 2)
            b.pose((xb, .75, .392 * 3.1), rot(-16 * pas, 0, 90 * sg), 3.1, ((-.10, .30, .24), (.10, .30, .24), (-.09, -.20 - .05 * e, -.27), (.09, .10, -.31)), tete=(12, 0, 0), bouche=.35 + .5 * pas, yeux=1.1, sourcil=-.6 * pas)
        u = t / d
        c.pose((.6 - 1.0 * u, -9.6 + 1.2 * u, 2.1), (0, 0, .55), tremble=.5 * pas, t=t)
        return dict(fis=(0, 0, -1.2))
    return image


# ------------------------------------------------------------------ la voiture
def voiture(coul=(.85, .03, .02)):
    """Petite citadine ronde, longueur 4,4, posée sur z = 0, avant vers −x."""
    from scipy.ndimage import gaussian_filter1d
    e = lier(bpy.data.objects.new("voiture", None))
    pe = uni("carrosserie", coul, .22, .25, Coat_Weight=1.0, Coat_Roughness=.03)
    vi, no = uni("vitre_a", (.01, .02, .03), .03, 0, Coat_Weight=1), uni("pneu", (.012, .012, .014), .8)
    ja, ph, fr = metal("jante", (.75, .76, .78), .2, 0, .1), uni("phare", (1, .96, .85), .1, emission=4), uni("feu_ar", (.9, .01, .01), .2, emission=1.5)
    x = np.linspace(-2.2, 2.2, 89)
    toit = np.interp(x, [-2.2, -2.12, -1.9, -1.1, -.95, -.25, .1, .9, 1.5, 2.0, 2.15, 2.2], [.55, .78, .90, 1.03, 1.08, 1.60, 1.68, 1.66, 1.50, 1.08, .95, .60])
    toit = gaussian_filter1d(toit, 1.6, mode="nearest")
    bas = np.interp(x, [-2.2, -2.0, 2.0, 2.2], [.42, .28, .28, .42])
    larg = .90 * (1 - np.abs(x / 2.35) ** 5) ** .5
    q = np.linspace(0, np.pi, 41)[None]
    y = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .32 * larg[:, None]
    z = bas[:, None] + (toit - bas)[:, None] * np.abs(np.sin(q)) ** .42
    P = np.stack([x[:, None] + 0 * q, y * (1 - .22 * np.clip((z - 1.02) / .7, 0, 1)), z], -1).reshape(-1, 3)
    F = grille(41, len(x))
    o = maillage("caisse", P, F, pe)
    o.data.materials.append(vi)
    cx, cy, cz = P[F].mean(1).T
    top = np.interp(cx, x, toit)
    cote = (np.abs(cy) > .55) & (cz > 1.10) & (cz < top - .10) & (cx > -.78) & (cx < 1.55) & (np.abs(cx - .32) > .05)
    pb = (np.abs(cy) < .62) & (cz > 1.10) & (((cx > -.98) & (cx < -.34)) | ((cx > 1.30) & (cx < 1.92)))
    o.data.polygons.foreach_set("material_index", (cote | pb).astype(np.int32))
    L = [o]
    for sx in (-1.38, 1.38):
        for sy in (-.80, .80):
            r = revolution([(0, -.13), (.26, -.13), (.36, -.11), (.38, 0), (.36, .11), (.26, .13), (0, .13)], no, cotes=40)
            j = revolution([(0, -.145), (.07, -.145), (.20, -.12), (.25, -.135), (.25, .135), (.20, .12), (.07, .145), (0, .145)], ja, cotes=40)
            for w in (r, j):
                w.rotation_euler, w.location = (math.pi / 2, 0, 0), (sx, sy, .38)
            L += [r, j]
    for sy in (-.55, .55):
        L += [sphere((-2.10, sy, .74), .15, ph, s=20), sphere((2.10, sy, .84), .13, fr, s=20)]
    L.append(boite((-2.18, 0, .46), (.10, 1.3, .14), no, biseau=.03))
    for w in L:
        w.parent = e
    return e


def auto(d, pose_=.75):
    """Une voiture descend sur la larme : elle tient."""
    atelier(lueur=(.10, .45, .25), haut=(.02, .12, .10), coul=(.12, .17, .15))
    ac = metal("plaque", (.36, .38, .42), .3, .4, .5)
    l = larme(verre())
    l.matrix_world = mat4((0, 0, .98), rot(0, 80, 38))
    pl = boite((0, 0, 0), (4.0, 2.1, .16), ac, biseau=.03)
    v = voiture()
    ch = [tube([(a, b, 0), (0, 0, 7)], .035, ac) for a in (-1.9, 1.9) for b in (-.95, .95)]
    F = Fumee(50, (.9, .9, .88), .3, .3, g=4)
    c = Camera(38)

    def image(t):
        z = 2.06 + 3.0 * (1 - LI(t, 0, pose_)) ** 2
        e = t - pose_
        r = .07 * math.exp(-5 * e) * math.sin(e * 26) if e > 0 else 0
        pl.location, pl.rotation_euler = (0, 0, z), (0, r * .35, 0)
        v.location, v.rotation_euler = (0, 0, z + .08 + abs(r)), (0, r * .5, 0)
        for q in ch:
            q.location = (0, 0, z + 9 * SS(t, pose_ + .1, pose_ + .9))
        F.eclate((0, 0, .2), e, 2.2, .1, .4, .4, .9, .1, .2)
        k = t / d
        c.pose((3.2 - 1.0 * k, -12.5 + .8 * k, 3.6), (0, 0, 2.1), tremble=1.4 * math.exp(-6 * e) if e > 0 else 0, t=t, flou=12.5, ouv=.8)
        return dict(auto=(0, -.9, z + 1.9), tete=(0, -.9, 1))
    return image


def queue(d):
    """La queue, à côté d'une mine de crayon."""
    atelier(lueur=(.75, .50, .10), haut=(.20, .11, .03), coul=(.24, .18, .10), bloc=False)
    for o in bpy.data.objects:
        if o.name.startswith("rev"):
            o.location.z = -12
    l = larme(verre(), q=0.0)
    l.location = (-.62, 0, -3.2)
    e = lier(bpy.data.objects.new("crayon", None))
    a = np.arange(6) / 6 * 6.2832
    co = [(.78 * math.cos(q), .78 * math.sin(q), z) for z in (-9, -.2) for q in a]
    o1 = maillage("prisme", co, [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], uni("laque", (.98, .55, .02), .25, Coat_Weight=1), lisse=False)
    o2 = revolution([(.70, -.2), (.74, -.05), (.20, 1.75)], bois("bois_c", (.78, .52, .30), (.55, .32, .16), 2.0, axe=2), cotes=48)
    o3 = revolution([(.20, 1.75), (.17, 1.95), (.03, 2.85), (0, 2.88)], uni("mine", (.03, .03, .035), .35, .5), cotes=32)
    for o in (o1, o2, o3):
        o.parent = e
    c = Camera(50)

    def image(t):
        k = OUT(LI(t, .0, .9))
        e.location = (.95, .1, -6.0 + 7.6 * k)
        z = MIX(-1.5, 3.1, SS(t, 0, 1.0))
        c.pose((.6 - .8 * SS(t, 0, d), -12.5 + 4.5 * SS(t, .1, 1.2), z + .5), (.1, 0, z), flou=9.5, ouv=.5)
        return dict(q=(-.62, 0, 3.6), mine=(.95, .1, 4.3 - 7.6 * (1 - k)))
    return image


def tendu(d, casse=.75, coeur=2.95):
    """On casse la queue : la fissure entre ; au cœur, tout est tendu comme des élastiques."""
    rendu(.2, verre=5)
    studio(haut=(.16, .03, .05), bas=(.03, .006, .015), lueur=(.65, .16, .05), large=2.2, force=.45)
    panneau((-6, -5, 6), (0, 0, 1), 3, 600, (1, .95, .9), 2.5)
    panneau((6, -3, 4), (0, 0, 1), 2, 450, (1, .8, .7), 3)
    o, p, s = coupe_larme(mat_coupe_chaud(), fin=.62)
    demi(larme(verre("coque", (1, .93, .90)), q=0.0, n=130, fin=.62))
    el = uni("elastique", (1, .62, .03), .35, emission=.9)
    N = 15
    E = [tube(np.linspace(0, 1, 30)[:, None] * [1, 0, 0], .030, el, cotes=8) for _ in range(N)]
    P = Pince(.55)
    fi = tube(np.linspace(0, 1, 40)[:, None] * [0, 0, 1], .035, brille("fente", (1, .95, .85), 9))
    zc = axe_larme(.60, 0)[2]
    c = Camera(44)
    A = np.linspace(0, 2 * np.pi, 8, endpoint=False)

    def corde(ob, a, b, amp, r, ph):
        q = np.linspace(0, 1, 30)[:, None]
        n = np.cross(b - a, (0, 1, 0))
        n /= np.linalg.norm(n) + 1e-9
        C = a + (b - a) * q + n * amp * np.sin(q * np.pi) * math.sin(ph)
        t_ = (b - a) / (np.linalg.norm(b - a) + 1e-9)
        bouge(ob, (C[:, None] + r * (np.cos(A)[None, :, None] * n + np.sin(A)[None, :, None] * np.cross(t_, n))).reshape(-1, 3))

    def image(t):
        on = BACK(LI(t, coeur - .5, coeur))
        for i, ob in enumerate(E):
            an = math.radians(-200 + 220 * i / (N - 1))
            dr = V(math.cos(an), 0, math.sin(an))
            corde(ob, V(0, -.06, 0), dr * (.96 + .02 * math.sin(t * 20 + i)) * max(on, .01) + V(0, -.06, 0), .045, .026 * min(1, on * 1.2) + 1e-4, t * 55 + i)
        k = SS(t, 0, casse - .1)
        P.pose(MIX(V(2.0, -.05, zc + .3), V(.02, -.05, zc - .1), k) + V(.8, 0, .3) * SS(t, casse, casse + .5), 13 * (1 - SS(t, casse - .12, casse)), rot(0, -6, 0))
        zb = MIX(zc - .1, 1.35, SS(t, casse, d) ** 1.3)
        z = np.linspace(zc - .1, zb, 40)
        Cc = np.stack([.05 * np.sin(z * 9) + .02 * np.sin(z * 23), 0 * z - .05, z], 1)
        bouge(fi, (Cc[:, None] + (.030 if t > casse else 0) * np.linspace(1, .25, 40)[:, None, None] * np.stack([np.cos(A), np.sin(A), 0 * A], 1)[None]).reshape(-1, 3))
        bouge(o, c=np.clip(.62 * p * SS(t, coeur - .6, coeur), 0, 1))
        pose_cam(c, t, (0, (1.0, -9.6, 4.9), (.2, 0, 4.3)), (casse + .15, (.8, -9.2, 4.6), (.1, 0, 4.0)), (coeur, (-.3, -7.2, 1.3), (0, 0, .70)), (d, (-.6, -6.2, .9), (0, 0, .45)))
        return dict(coeur=(0, 0, 0), fente=(0, 0, zb))
    return image


def balle():
    return revolution([(0, -1.0), (.27, -1.0), (.30, -.9), (.30, .2), (.27, .55), (.18, .95), (.06, 1.22), (0, 1.26)], metal("laiton", (.85, .50, .18), .2, .1, .2), cotes=40)


class Traits:
    """Traits de vitesse verticaux, autour du sujet, immobiles dans le décor."""

    def __init__(self, n=110, coul=(.55, .75, 1), g=1, em=.9, z0=-20, z1=60):
        r = np.random.default_rng(g)
        k = r.random((n, 4))
        o = maillage("traits", np.zeros((n * 4, 3)), np.arange(n * 4).reshape(n, 4), brille("trait", coul, em, "op"), lisse=False, attrs=("op",))
        a, R = k[:, 0] * 6.283, 2.6 + 6 * k[:, 1]
        x, p, z = R * np.cos(a), 1.5 + np.abs(R * np.sin(a)), z0 + (z1 - z0) * k[:, 2]
        L, w = .8 + 2.6 * k[:, 3], .012 + .014 * k[:, 3]
        P = np.stack([np.stack([x - w, p, z], 1), np.stack([x + w, p, z], 1), np.stack([x + w, p, z + L], 1), np.stack([x - w, p, z + L], 1)], 1)
        bouge(o, P.reshape(-1, 3), op=np.repeat(.15 + .4 * k[:, 3], 4))


def course(d):
    """Course : la fissure dévore la queue et double une balle de fusil."""
    rendu(.3, verre=5)
    studio(haut=(.03, .05, .22), bas=(.01, .012, .06), lueur=(.12, .30, .95), large=1.6, force=.5)
    L = 46.0                                                                     # queue géante, verticale
    z = np.linspace(-6, L, 460)
    T = tube(np.stack([.12 * np.sin(z * .6), 0 * z, z], 1), .30, verre_coupe(), cotes=24)
    T.data.attributes.new("vis", "FLOAT", "POINT")
    zz = np.repeat(z, 24)
    b = balle()
    n = 1900
    k = np.random.default_rng(3).random((n, 4))
    m = Mat("poudre2")
    m.fin(m.principe((.93, .97, 1), .12, emission=(.7, .9, 1), force=.35, Coat_Weight=1))
    Po, E = Points("poudre2", n, m.m), Eclats(190, verre("ecl2"), g=2)
    fr = lampe((0, -1, 0), 700, (1, .9, .7), .3)
    pa = [panneau((-6, -5, 6), (0, 0, 1), 3, 700, (1, .97, .95), 3), panneau((6, -3, 4), (0, 0, 1), 3, 600, (.6, .8, 1), 3)]
    hl = sphere((0, 0, 0), .34, brille("front", (1, .95, .8), 16), s=24)
    F = Fumee(80, (.85, .93, 1), .28, .4, g=5)
    Traits()
    c = Camera(36)

    def image(t):
        y = 38 - 34 * LI(t, 0, d) ** 1.05
        bouge(T, vis=(zz < y) * 1.0)
        hl.location, hl.scale = (.12 * math.sin(y * .6), 0, y), (1, 1, .5 + .1 * math.sin(t * 60))
        fr.location = (0, -1.2, y)
        pa[0].location.z, pa[1].location.z = y + 3, y + 2
        a, zg = k[:, 1] * 6.283, k[:, 0] * 48                                      # chaque grain reste à sa hauteur, le front descend
        e = np.maximum(zg - y, 0) / 34 * d
        ray = .28 * np.sqrt(k[:, 2]) + 2.2 * (1 - np.exp(-2.6 * e)) * (.25 + k[:, 3])
        P = np.stack([ray * np.cos(a), ray * np.sin(a), zg], 1)
        Po.pose(P, (.02 + .07 * k[:, 3] ** 2) * (zg > y))
        E.pose(P[:190], e[:190] * 9, (.15 + .35 * k[:190, 3]) * (zg[:190] > y))
        F.p.pose(np.stack([.5 * np.cos(a[:80]), .5 * np.sin(a[:80]), zg[:80]], 1), (.25 + .8 * (1 - np.exp(-3 * e[:80]))) * (zg[:80] > y), op=np.exp(-1.6 * e[:80]))
        yb = 34.5 - 17 * LI(t, 0, d)                                             # la balle : deux fois moins vite
        b.matrix_world = mat4((1.35, -.3, yb), rot(180, 0, t * 900), 1.25)
        cy = y + .6
        c.pose((2.6 - 1.4 * SS(t, 0, d), -12.5, cy + 2.2), (.35, 0, cy), tremble=.7, t=t)
        return dict(balle=(1.35, -.3, yb), front=(0, 0, y))
    return image


def poudre(d):
    """La tête part en poudre et retombe."""
    atelier(lueur=(.75, .28, .06), haut=(.16, .05, .06), coul=(.20, .12, .11))
    l = larme(verre_coupe())
    l.matrix_world = mat4((0, 0, .96))
    B = Boom(16000, g=4, vite=1.15)
    u_ = lit_u(l)
    fl = lampe((0, -2, 3), 0, (1, .85, .6), 1.0)
    c = Camera(46)

    def image(t):
        bouge(l, vis=(u_ < .5 - t / .10) * 1.0)
        B.pose(.28 * max(0, t - .02) + .9 * max(0, t - .5), mat4((0, 0, .96)), T=.012, g=(0, 0, -5.5), sol_=0.0, dust=1.1)
        fl.data.energy = 6000 * math.exp(-10 * max(0, t - .08)) * (t > .05)
        u = t / d
        c.pose((-.6 + 1.0 * u, -11.0 + .8 * u, 3.4), (0, 0, 1.7 - .5 * u), tremble=2.2 * math.exp(-4 * t), t=t, flou=11, ouv=.6)
        return dict(tas=(0, 0, .5))
    return image


# ------------------------------------------------------------------ le roi
def couronne(b):
    o = metal("or", (1.0, .62, .12), .18, 0, .1)
    a = np.linspace(0, 2 * np.pi, 61)
    h = .07 + .055 * np.abs(((a / (2 * np.pi) * 6) % 1) - .5) * 2
    R = .125
    co = np.concatenate([np.stack([R * np.cos(a), R * np.sin(a), 0 * a], 1), np.stack([1.12 * R * np.cos(a), 1.12 * R * np.sin(a), h], 1)])
    k = maillage("couronne", co, grille(61, 2), o, lisse=False)
    k.modifiers.new("e", "SOLIDIFY").thickness = .012
    for i in range(6):
        q = i / 6 * 2 * np.pi
        p = sphere((1.13 * R * math.cos(q), 1.13 * R * math.sin(q), .132), .016, uni("perle", ((.9, .02, .03), (.02, .25, .9))[i % 2], .1, Coat_Weight=1), s=14)
        p.parent = k
    k.parent, k.location = b.tete, (0, -.01, .262)
    return k


def sans_lunettes(b):
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    return b


def roi(d, casse=2.25):
    """Le roi joue avec la larme… qui lui explose dans les mains."""
    rendu(.35, verre=6)
    studio(haut=(.16, .02, .03), bas=(.05, .01, .01), lueur=(.5, .12, .05), large=1.2, force=.55)
    X, Z = np.meshgrid(np.linspace(-9, 9, 240), np.linspace(-.5, 11, 12))
    m = Mat("velours")
    m.fin(m.principe((.42, .008, .015), .75, Sheen_Weight=.6, Sheen_Tint=(1, .3, .3, 1)))
    maillage("rideau", np.stack([X, 3.6 + .28 * np.sin(X * 5.2) + .10 * np.sin(X * 11 + Z * .3), Z], -1).reshape(-1, 3), grille(240, 12), m.m)
    dam = Mat("damier")
    ck = dam.n("TexChecker", dam.n("NewGeometry", sortie=0), (.75, .72, .66), (.06, .05, .055), .8)
    sol(dam.fin(dam.principe(ck, .12, Coat_Weight=.5)), 0, 30)
    o_ = metal("dorure", (.95, .58, .14), .25, 0, .25)
    for s in (-1, 1):
        revolution([(0, 0), (.62, 0), (.62, .35), (.46, .5), (.40, .8), (.38, 7), (.55, 7.3), (.7, 7.8), (0, 7.8)], o_, cotes=48).location = (s * 3.1, 2.6, 0)
    panneau((-5, -6, 7), (0, 0, 2), 3.5, 900, (1, .93, .82), 1.5)
    panneau((6, -4, 4), (0, 0, 2), 3, 450, (.9, .85, 1), 1.5)
    K = 2.7
    b = sans_lunettes(Bonhomme("roi", (.10, .05, .42), "aventurier", cheveux=(.05, .025, .015)))
    couronne(b)
    co = tube([(.14 * math.cos(a), .125 * math.sin(a), .285 + .01 * math.sin(a * 9)) for a in np.linspace(0, 6.2832, 40)], .042, uni("hermine", (.93, .91, .87), .8))
    co.parent = b.racine
    cape = fuseau([(0, -.10, .28), (0, -.15, .05), (0, -.19, -.36)], [.16, .22, .30], [.06, .07, .07], uni("cape", (.55, .01, .02), .6, Sheen_Weight=.5), haut=(0, 1, 0))
    cape.parent = b.racine
    for s in (-1, 1):
        q = fuseau([(.008 * s, .150, .440), (.045 * s, .150, .445), (.085 * s, .125, .475)], [.014, .014, .004], [.014, .014, .004], uni("moustache", (.05, .025, .015), .6))
        q.parent, q.location = b.tete, (0, 0, -.325)
    l = larme(verre_coupe(), n=90)
    u_ = lit_u(l)
    B = Boom(7000, g=6, vite=1.3)
    Z0 = .392 * K
    c = Camera(40)
    AP = ((-.30, .16, .22), (.30, .16, .22), (-.085, 0, -.33), (.085, 0, -.33))

    def image(t):
        e = t - casse
        ap = e > 0
        md = MIX(V(.38, .14, .34), V(.34, .20, .50), SS(t, casse - .7, casse - .05))
        po = ((-.15, .25, .16), tuple(md), (-.085, 0, -.33), (.085, 0, -.33))
        if ap:
            po = tuple(MIX(V(*a_), V(*b_), BACK(LI(e, 0, .25))) for a_, b_ in zip(po, AP))
        b.pose((0, .1 * SS(e, 0, .2), Z0), rot(6 * SS(e, 0, .15) * (1 - SS(e, .3, .7)), 0, 180), K, po, tete=(10 * (1 - SS(e, -.1, .1)), 3 * math.sin(t * 3), 0),
               bouche=(.25 + .1 * math.sin(t * 8)) if not ap else .05 + .9 * math.exp(-2.2 * e), yeux=1.0 if not ap else 1.35 - .25 * SS(e, .6, 1.2), regard=(.35, -.5) if not ap else (0, 0), sourcil=.3 if not ap else .9)
        M = mat4((.24 * K, -.22 * K - .16, Z0 + .10 * K + .14), rot(0, 8, 0), .27)
        l.matrix_world = M
        bouge(l, vis=(u_ < (2 if not ap else .6 - e / .08)) * 1.0)
        B.pose(.5 * e, M, T=.03, frein=2.4, g=(0, 0, -1.2), ech=1.5, dust=1.0)
        pose_cam(c, t, (0, (1.2, -7.2, 1.5), (.2, 0, 2.0)), (casse, (.5, -5.9, 1.5), (.2, 0, 2.1)), (d, (-.3, -5.3, 1.6), (.05, 0, 2.0)), tremble=2.0 * math.exp(-4 * e) if ap else 0)
        return dict(roi=(0, 0, 3.0))
    return image


# ------------------------------------------------------------------ le téléphone
def telephone():
    """Téléphone debout, 2 × 4, face vers −y, centré à l'origine. Renvoie (parent, vitre)."""
    e = lier(bpy.data.objects.new("tel", None))
    ch = boite((0, .0, 0), (2.1, .20, 4.3), metal("chassis", (.30, .33, .40), .22, .2, .05), biseau=.09)
    m = Mat("image_ecran")
    p = m.n("TexCoord", sortie=3)
    z = m.n("SeparateXYZ", p, sortie=2)
    cc = m.rampe(m.math("ADD", m.math("MULTIPLY", z, .20), m.bruit(p, .9, 3, .5, 1.5)), (.15, (.05, .03, .30)), (.45, (.10, .25, .95)), (.65, (.85, .12, .55)), (.9, (1, .55, .15)))
    m.fin(m.n("Emission", cc, 1.15))
    d_ = boite((0, -.105, 0), (1.94, .02, 4.12), m.m, biseau=.008)
    v = boite((0, -.135, 0), (2.02, .05, 4.22), verre("vitre", (.97, 1, 1)), biseau=.02)
    L = [ch, d_, v]
    for k, (x, zz) in enumerate(((-.62, 1.65), (-.62, 1.05), (-.05, 1.35))):                 # trois objectifs au dos
        q = revolution([(0, 0), (.26, 0), (.26, .08), (.20, .08), (.19, .03), (0, .03)], uni(f"objectif{k}", (.01, .01, .015), .06, Coat_Weight=1), cotes=32)
        q.rotation_euler, q.location = (-math.pi / 2, 0, 0), (x, .10, zz)
        L.append(q)
    for o in L:
        o.parent = e
    return e, v


def tel(d):
    """Le téléphone s'ouvre : sa vitre aussi est écrasée en surface."""
    rendu(.25, verre=7)
    studio(haut=(.02, .10, .22), bas=(.004, .02, .06), lueur=(.06, .42, .80), large=2.0, force=.5)
    panneau((-6, -4, 5), (0, 0, 0), 3, 800, (1, .97, .94), 2.5)
    panneau((6, -3, 3), (0, 0, 0), 2, 600, (.6, .85, 1), 3)
    panneau((0, 2, 8), (0, 0, 0), 3, 500)
    e, v = telephone()
    F = fleches(8, uni("fl", (1, .78, .05), .3, emission=.7, Coat_Weight=.6))
    m = Mat("vitre_pol")
    s = m.n("SeparateXYZ", m.n("TexCoord", sortie=3), sortie=None)
    ex = m.math("MAXIMUM", m.math("DIVIDE", m.math("ABSOLUTE", s.outputs[0]), 1.01), m.math("DIVIDE", m.math("ABSOLUTE", s.outputs[2]), 2.11))
    c_ = m.rampe(m.math("FRACT", m.math("MULTIPLY", m.math("POWER", ex, 6), 2.2)), *ARC)
    m.fin(m.n("MixShader", m.math("ADD", .10, m.math("MULTIPLY", m.math("POWER", ex, 5), .75), borne=True), m.n("BsdfTransparent", (.9, .97, 1)), m.principe(c_, .04, emission=c_, force=.8, Coat_Weight=1)))
    v.data.materials[0] = m.m
    c = Camera(44)

    def image(t):
        o = SS(t, .25, 1.0)
        v.location = (0, -.135 - 1.9 * o, 0)
        e.rotation_euler = (0, 0, math.radians(-38 * SS(t, 0, 1.1)))
        R = e.rotation_euler.to_matrix()
        for i, f in enumerate(F):
            s_, z_ = (-1, 1)[i % 2], (-1.5, -.5, .5, 1.5)[i // 2]
            q = BACK(LI(t, 1.0 + .05 * i, 1.35 + .05 * i))
            vise(f, R @ Vector((s_ * (1.10 + .08 * abs(math.sin(t * 6)) + .6 * (1 - q)), -2.05, z_)), R @ Vector((-s_, 0, 0)), .50 * q)
        u = t / d
        c.pose((.6, -10.6 + 1.0 * u, 1.5), (-.50 * o, 0, .05), flou=9.5, ouv=.8)
        return dict(vitre=tuple(R @ Vector((0, -2.0, 2.2))))
    return image


def salon(expo=.35):
    """Chambre claire : mur coloré, fenêtre, plante, parquet."""
    rendu(expo, verre=5)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.75, .82, .95), .55), m.sortie.inputs[0])
    boite((0, 5, 4), (30, .2, 16), beton("mur", (.98, .58, .20), .25))
    boite((0, 0, -.15), (30, 12, .3), bois("parquet", (.55, .30, .13), (.28, .13, .05), .35, axe=1))
    panneau((-6, -5, 8), (0, 0, 2), 4, 1100, (1, .93, .84), 1.3)
    panneau((7, -2, 5), (0, 2, 2), 3, 500, (.75, .88, 1), 1.5)
    fe = boite((2.7, 4.8, 5.6), (2.6, .12, 3.2), uni("cadre", (.95, .95, .95), .4), biseau=.05)
    boite((2.7, 4.70, 5.6), (2.25, .1, 2.85), brille("jour", (.55, .82, 1), 1.9))
    boite((2.7, 4.62, 5.6), (.09, .1, 2.85), fe.data.materials[0])
    po = revolution([(0, 0), (.55, 0), (.72, 1.1), (.66, 1.1), (.60, .95), (0, .95)], uni("pot", (.92, .94, .95), .3, Coat_Weight=.5), cotes=40)
    po.location = (-2.7, 3.4, 0)
    f = uni("feuille", (.03, .30, .06), .35, Coat_Weight=.3)
    r = np.random.default_rng(8)
    for i in range(13):
        a, h = i * 2.4, r.uniform(1.6, 3.2)
        t_ = V(math.cos(a), math.sin(a) * .7, 0)
        fuseau([V(-2.7, 3.4, .9), V(-2.7, 3.4, .9 + h * .7) + t_ * .35, V(-2.7, 3.4, .9 + h) + t_ * 1.2], [.04, .30, .02], [.02, .03, .01], f, n=16, cotes=10)


def moi():
    return sans_lunettes(Bonhomme("b", (.05, .48, .95), "aventurier", cheveux=(.10, .04, .015)))


def peur(d):
    """« Attends, donc mon téléphone peut exploser ? »"""
    salon()
    K = 2.9
    b = moi()
    e, v = telephone()
    lu = lampe((0, 0, 0), 60, (.55, .55, 1), .5)
    Z0 = .392 * K
    c = Camera(40)
    R = rot(0, 0, 180 + 52)

    def image(t):
        r = SS(t, .55, .85)                                                    # il l'éloigne d'un coup
        tr = .012 * math.sin(t * 46) * r
        y, h = MIX(.24, .31, r), MIX(.36, .30, r)
        b.pose((0, 0, Z0), rot(5 * r, 0, 180 + 52), K, ((-.10 + tr, y, h), (.10 + tr, y, h), (-.085, 0, -.33), (.085, -.03, -.33)), tete=(14 - 22 * r, 0, 0), bouche=.15 + .65 * r, yeux=1.0 + .35 * r, regard=(0, -.5), sourcil=.2 + .7 * r)
        p = R @ Vector((tr * K, (y + .12) * K, (h + .05) * K)) + Vector((0, 0, Z0))
        e.matrix_world = Matrix.Translation(p) @ R.to_4x4() @ rot(-12, 0, 0).to_4x4() @ Matrix.Diagonal((.34, .34, .34, 1))
        lu.location = p + R @ Vector((0, -.5, 0))
        u = t / d
        c.pose((-.6 + .5 * u, -7.2 + 1.2 * u, 2.5), (.45, 0, 1.95), flou=6.8, ouv=1.0)
        return dict(tel=tuple(p + Vector((0, 0, .8))))
    return image


def sansqueue(d):
    """Il retourne le téléphone : pas de queue. Ouf."""
    salon()
    K = 2.9
    b = moi()
    e, v = telephone()
    l = larme(verre("queue_v"), q=1.0, n=90)
    Z0 = .392 * K
    c = Camera(40)
    R = rot(0, 0, 180 + 52)

    def image(t):
        k = SS(t, .0, .25) * (1 - SS(t, d * .48, d * .48 + .14))                # la queue imaginée, puis « pop »
        h, y = .34, .27
        b.pose((0, 0, Z0), R, K, ((-.10, y, h - .05), (.10, y, h - .05), (-.085, 0, -.33), (.085, -.03, -.33)), tete=(6 + 4 * math.sin(t * 5), 0, 0), bouche=.35 if t < d * .5 else .55, yeux=1.25 - .3 * SS(t, d * .5, d * .7), regard=(.3, .6 * k), sourcil=.5)
        p = R @ Vector((0, (y + .07) * K, (h + .03) * K)) + Vector((0, 0, Z0))
        e.matrix_world = Matrix.Translation(p) @ R.to_4x4() @ rot(0, 0, 180 + 360 * SS(t, .1, .8)).to_4x4() @ Matrix.Diagonal((.34, .34, .34, 1))
        l.matrix_world = Matrix.Translation(p + Vector((0, 0, .95))) @ Matrix.Diagonal((.26 * max(k, 1e-3),) * 3 + (1,))
        u = t / d
        c.pose((-.4 + .4 * u, -7.2 + .5 * u, 2.6), (.45, 0, 2.15), flou=6.8, ouv=1.0)
        return dict(queue=tuple(p + Vector((0, 0, 1.7))))
    return image


ORDRE = dict(marteau=1, pince=2, fonte=3, durcit=4, tire=5, ecrase=6, fissure=7, auto=8, queue=9, tendu=10, course=11, poudre=12, roi=13, tel=14, peur=15, sansqueue=16)
SCENES = {k: globals()[k] for k in ORDRE}
