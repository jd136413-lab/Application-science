"""L'avion espion qui fuit (SR-71). L'avion : nez vers +x, 11 unités de long, ventre vers −z. Modèle original, simplifié."""
from decor import *
from kola import ouvrier, lit_co

DILATE = 1.0


def mat_avion(nom="peau", coul=(.030, .036, .050), transparent=False):
    """Peinture bleu nuit mate, lignes de plaques ; attribut « bord » : endroits qui chauffent le plus. regle : chaleur 0..1."""
    m = Mat(nom)
    p = m.n("TexCoord", sortie=3)
    b = m.bruit(p, 1.3, 7, .62)
    br = m.n("TexBrick", m.n("Mapping", p, Scale=(1, 1, 1)), (1, 1, 1), (.82, .82, .82), (0, 0, 0), 1.0, .010, .25, 0.0, .95, .55, sortie=None)
    li = br.outputs[1]
    c = m.melange(m.plage(b, .35, .70), coul, tuple(min(1, x * 2.1) for x in coul))
    c = m.melange(m.math("MULTIPLY", li, .75), c, (.006, .007, .010))
    v = m.n("Value", sortie=None)
    v.outputs[0].default_value = 0
    h = m.math("MULTIPLY", v.outputs[0], m.math("ADD", m.attr("bord"), .16), borne=True)
    e = m.rampe(h, (0, (0, 0, 0)), (.25, (.25, .012, .002)), (.6, (1, .11, .006)), (1, (1, .42, .06)))
    s = m.principe(c, m.math("ADD", .34, m.math("MULTIPLY", b, .18)), .35, normale=relief_(m, m.math("MULTIPLY", li, -1.0), .25, .02), emission=e, force=m.math("MULTIPLY", h, 2.6), Coat_Weight=.25, Coat_Roughness=.25)
    w = m.n("Value", sortie=None)                                            # 1 = transparent (on voit dedans)
    w.outputs[0].default_value = 0
    f = m.n("LayerWeight", .35, sortie=1)
    tr = m.n("MixShader", m.math("ADD", .10, m.math("MULTIPLY", f, .7), borne=True), m.n("BsdfTransparent", (.9, .97, 1)), m.n("BsdfGlossy", (.6, .85, 1), .08))
    m.fin(m.n("MixShader", w.outputs[0], s, tr))
    return m.m, v.outputs[0], w.outputs[0]


X_ = np.array([-5.5, -4.6, -3.0, -1.0, .8, 2.4, 3.6, 4.5, 5.15, 5.5])
RAY = np.array([.05, .22, .36, .44, .46, .46, .43, .30, .15, .015])           # rayon du corps
CHI = np.array([.06, .24, .60, .82, .86, .80, .66, .44, .21, .018])           # demi-largeur avec les arêtes


def corps(x, a):
    """Surface du corps : x le long, a de 0 à 2π autour."""
    from scipy.interpolate import PchipInterpolator as Pc
    r, c = Pc(X_, RAY)(x), Pc(X_, CHI)(x)
    y = c * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .80
    q = np.abs(y) / r
    h = np.exp(-(q ** 2.4) * .95) * (1 - np.clip(np.abs(y) / c, 0, 1) ** 5)
    z = np.where(np.sin(a) >= 0, r * h, -.62 * r * h)
    return y, z


class Avion:
    def __init__(self, k=1.0, roues=True, flammes=True, nom="av"):
        e = self.e = lier(bpy.data.objects.new(nom, None))
        self.k = k
        self.m, self.chaud, self.clair = mat_avion(nom + "_peau")
        L = self.L = []

        def pose(o, bord=None):
            if "bord" not in o.data.attributes:
                o.data.attributes.new("bord", "FLOAT", "POINT")
            bouge(o, bord=np.zeros(len(o.data.vertices)) if bord is None else bord)
            L.append(o)
            return o
        x = np.concatenate([np.linspace(-5.5, 4.4, 110), np.linspace(4.45, 5.5, 46)])
        a = np.linspace(0, 2 * np.pi, 97)
        A, XX = np.meshgrid(a, x)
        Y, Z = corps(XX, A)
        co = np.stack([XX, Y, Z], -1).reshape(-1, 3)
        b = np.clip(SS(XX, 3.2, 5.5) + .55 * np.abs(np.cos(A)) ** 9 * SS(XX, -2, 3), 0, 1)
        self.corps = pose(maillage("corps", co, grille(97, len(x)), self.m), b.ravel())
        for s in (-1, 1):                                                    # ailes delta
            ys = np.linspace(.25, 2.85, 40)
            av = np.interp(ys, [.25, 1.0, 2.55, 2.85], [-.2, -1.15, -3.35, -4.05])
            ar = np.interp(ys, [.25, 2.3, 2.85], [-4.75, -4.75, -4.45])
            th = np.linspace(0, 1, 30)
            q = np.concatenate([th, th[::-1][1:]])
            sg = np.concatenate([np.ones(30), -np.ones(29)])
            pr = .10 * np.sqrt(np.clip(q, 0, 1)) * (1 - q) * 2.2
            xs = av[:, None] + (ar - av)[:, None] * q[None]
            zs = (sg * pr)[None] * np.interp(ys, [.25, 2.85], [1.5, .35])[:, None] - .02
            co = np.stack([xs, s * ys[:, None] * np.ones_like(xs), zs], -1)
            pose(maillage("aile", co.reshape(-1, 3), grille(59, 40), self.m), np.repeat(np.clip(1 - q * 9, 0, 1)[None], 40, 0).ravel())
            # moteur
            y0 = 1.62 * s
            pr = [(-5.15, .30), (-4.75, .40), (-4.0, .47), (-2.6, .50), (-1.3, .47), (-.95, .44), (-.93, .41), (-1.3, .38), (-2.2, .30)]
            o = revolution([(r, z) for z, r in pr], self.m, cotes=64)
            o.rotation_euler, o.location = (0, math.pi / 2, 0), (0, y0, 0)
            zz = lit_co(o)[:, 2]
            pose(o, np.clip(SS(zz, -1.5, -.95) + .9 * SS(-zz, 4.2, 5.1), 0, 1))
            c = revolution([(.34, -2.2), (.33, -1.35), (.20, -.75), (.004, -.15)], self.m, cotes=48)
            c.rotation_euler, c.location = (0, math.pi / 2, 0), (0, y0, 0)
            pose(c, np.clip(SS(lit_co(c)[:, 2], -1.6, -.2), 0, 1))
            t = revolution([(.30, -5.15), (.27, -4.6), (.24, -4.0), (.0, -4.0)], metal(nom + "tuyere", (.35, .30, .27), .35, .2, .5), cotes=48)
            t.rotation_euler, t.location = (0, math.pi / 2, 0), (0, y0, 0)
            L.append(t)
            # dérive inclinée
            d = np.array([[-3.1, .35], [-4.15, 1.55], [-4.75, 1.55], [-4.85, .35]])
            n = 14
            u, w = np.meshgrid(np.linspace(0, 1, 24), np.linspace(0, 1, n))
            av_, ar_ = d[0] + (d[1] - d[0]) * w[..., None], d[3] + (d[2] - d[3]) * w[..., None]
            P = av_ + (ar_ - av_) * u[..., None]
            ep = .05 * np.sin(np.pi * np.sqrt(u))
            inc = -s * .26 * P[..., 1]
            for sg_ in (-1, 1):
                pose(maillage("derive", np.stack([P[..., 0], y0 + inc + sg_ * ep, P[..., 1]], -1).reshape(-1, 3), grille(24, n), self.m), np.clip(1 - u.ravel() * 9, 0, 1))
        vi = uni(nom + "_vitre", (.05, .11, .15), .04, .3, Coat_Weight=1)
        for x0, x1, h in ((3.05, 3.95, .20), (2.30, 2.95, .18)):             # verrières
            P, H = np.meshgrid(np.linspace(0, np.pi, 30), np.linspace(0, 1, 24))
            xx = x0 + (x1 - x0) * H
            co = np.stack([xx, .25 * np.cos(P) * np.sin(np.pi * np.clip(H, .02, .98)) ** .45, .30 + .02 * (x0 > 3) * -4 * H + (h + .06) * np.sin(P) * np.sin(np.pi * np.clip(H, .02, .98)) ** .6], -1)
            o = maillage("verriere", co.reshape(-1, 3), grille(30, 24), vi)
            L.append(o)
        rg = uni(nom + "_rouge", (.75, .02, .015), .5)
        bl = uni(nom + "_blanc", (.85, .87, .9), .5)
        for s in (-1, 1):                                                    # lignes rouges de l'aile, chiffre de dérive simplifié
            L.append(tube([(-1.9, s * .95, .135), (-4.3, s * .95, .06)], .010, rg, cotes=6))
        self.roues = []
        if roues:
            pn, mt = uni(nom + "_pneu", (.35, .36, .38), .5, .3), metal(nom + "_jambe", (.72, .74, .76), .25)
            for xr, yr, n in ((3.0, 0, 2), (-2.1, 1.15, 3), (-2.1, -1.15, 3)):
                j = tube([(xr, yr, -.1), (xr, yr, -1.0)], .07, mt, cotes=12)
                self.roues.append(j)
                for i in range(n):
                    w = revolution([(.06, -.06), (.17, -.07), (.20, -.03), (.20, .03), (.17, .07), (.06, .06)], pn, cotes=32)
                    w.rotation_euler, w.location = (math.pi / 2, 0, 0), (xr, yr + (i - (n - 1) / 2) * .17, -1.0)
                    self.roues.append(w)
            L += self.roues
        self.F = []
        if flammes:
            for s in (-1, 1):
                m = Mat(f"{nom}_post{s}")
                u = m.attr("u")
                f = m.math("SUBTRACT", 1.0, m.n("LayerWeight", .35, sortie=1))
                an = m.math("POWER", m.math("ABSOLUTE", m.math("SINE", m.math("MULTIPLY", u, 22.0))), 3.0)
                k_ = m.math("MULTIPLY", m.math("POWER", f, 1.3), m.math("SUBTRACT", 1.0, m.math("POWER", u, 1.4)), borne=True)
                vt = m.n("Value", sortie=None)
                vt.outputs[0].default_value = 0
                co_ = m.melange(m.math("MULTIPLY", an, .8), m.rampe(u, (0, (1, .80, .55)), (.35, (1, .36, .08)), (1, (.55, .10, .35))), (1, .92, .75))
                cv = m.melange(m.math("MULTIPLY", an, .6), m.rampe(u, (0, (.65, 1, .55)), (.4, (.10, 1, .22)), (1, (.02, .55, .25))), (.85, 1, .8))
                m.fin(m.n("MixShader", k_, m.n("BsdfTransparent"), m.n("Emission", m.melange(vt.outputs[0], co_, cv), m.math("ADD", 2.0, m.math("MULTIPLY", an, 3.5)))))
                o = fuseau([(0, 0, 0), (-.5, 0, 0), (-1, 0, 0)], [.27, .25, .03], [.27, .25, .03], m.m, cotes=32, n=50, haut=(0, 0, 1))
                o.location = (-4.95, 1.62 * s, 0)
                self.F.append((o, vt.outputs[0]))
                L.append(o)
        for o in L:
            o.parent = e

    def pose(self, p, R=None, k=None, chaud=0.0, flamme=0.0, vert=0.0, t=0.0, clair=0.0, trains=1.0, allonge=1.0):
        k = k or self.k
        self.e.matrix_world = Matrix.Translation(Vector(p)) @ (R or rot()).to_4x4() @ Matrix.Diagonal((k * allonge, k, k, 1))
        self.chaud.default_value, self.clair.default_value = float(chaud), float(clair)
        for i, (o, v) in enumerate(self.F):
            l = flamme * (1 + .07 * math.sin(t * 90 + i * 2))
            o.scale = (max(l, 1e-4),) + ((.6 + .4 * min(1, flamme / 2)) if flamme > 0 else 1e-4,) * 2
            v.default_value = float(vert)
        for o in self.roues:
            o.hide_render = bool(trains < .05)
        return self.e.matrix_world


# ------------------------------------------------------------------ décors
def base_aerienne(expo=.35, soir=False, hangar=True):
    rendu(expo)
    if soir:
        ciel(sol=(-.3, .9, .16), zenith=(.04, .13, .45), horizon=(1.0, .55, .25), bas=(.30, .26, .25), nuages=.55, ech=.9, force=1.1, teinte_nuage=(1, .80, .68))
        soleil((.25, -.75, -.30), 2.6, (1, .66, .42), .03)
        soleil((.4, .6, -.6), 1.6, (.75, .82, 1), .3)
    else:
        ciel(sol=(-.5, -.5, .6), zenith=(.03, .22, .68), horizon=(.45, .74, 1.0), bas=(.42, .40, .36), nuages=.45, ech=.9, force=1.25)
        soleil((.45, .55, -.65), 4.2, (1, .94, .84), .02)
    m = Mat("tarmac")
    p = pos(m)
    b, f = m.bruit(p, .4, 7, .6), m.bruit(p, 8, 6, .7)
    br = m.n("TexBrick", p, (1, 1, 1), (.86, .86, .86), (0, 0, 0), 1.0, .012, .1, 0.0, 6.0, 6.0, props={"offset": 0.0}, sortie=None)
    c = m.melange(m.plage(b, .35, .68), (.26, .265, .275), (.38, .38, .375))
    c = m.melange(m.math("MULTIPLY", br.outputs[1], .7), c, (.08, .08, .085))
    sol(m.fin(m.principe(c, m.plage(b, .40, .62, .75, .38), normale=relief_(m, f, .25, .02)), brume=((.62, .76, .92) if not soir else (.95, .62, .42), 160, .85)), 0, 500)
    ja = uni("ligne_j", (.95, .66, .03), .6)
    o = maillage("ligne", [(-200, -.12, .006), (200, -.12, .006), (200, .12, .006), (-200, .12, .006)], [(0, 1, 2, 3)], ja, lisse=False)
    o.location.y = 0
    if hangar:
        mu, to = peinture("mur_h", (.55, .60, .64), .5, .25), metal("toit_h", (.55, .57, .6), .4, .3, .5)
        for x0 in (-17, 6):
            a = np.linspace(0, np.pi, 40)
            X, Yy = np.meshgrid(a, np.linspace(0, 16, 2))
            maillage("toit", np.stack([x0 + 8 * np.cos(X), 21 + Yy, 6.5 * np.sin(X)], -1).reshape(-1, 3), grille(40, 2), to)
            maillage("fond_h", np.concatenate([np.stack([x0 + 8 * np.cos(a), 0 * a + 21.02, 6.5 * np.sin(a)], 1), np.stack([x0 + 8 * np.cos(a), 0 * a + 21.02, 0 * a], 1)]), grille(40, 2), mu, lisse=False)
            for i in range(4):
                boite((x0 - 4.8 + i * 3.2, 20.9, 2.4), (3.0, .12, 4.8), peinture(f"porte{i}", (.16, .30, .42), .45, .2), biseau=.03)
    r = np.random.default_rng(3)
    x = np.linspace(-130, 130, 260)
    h = 9 + 10 * fbm(x * .05, 0 * x, 5, 4, crete=True)
    mo = uni("collines", (.34, .42, .60) if not soir else (.42, .28, .34), 1.0)
    maillage("collines", np.concatenate([np.stack([x, 0 * x + 120, h], 1), np.stack([x, 0 * x + 120, 0 * x - 1], 1)]), grille(260, 2), mo, lisse=False)


def altitude(expo=.45, **k):
    """Très haut : ciel bleu nuit, Terre courbe, mer de nuages."""
    rendu(expo)
    co = Cosmos(**{**dict(haut=(.006, .014, .09), bas=(.06, .28, .78), voile=(.05, .06, .22), etoiles=.7, force=.75), **k})
    soleil((.35, .55, -.55), 4.6, (1, .95, .86), .02)
    soleil((-.4, -.3, .8), .9, (.55, .75, 1.0), .4)
    g = Globe(120)
    return co, g


class Filantes:
    """Traits de vent selon −x, autour de l'avion."""

    def __init__(self, n=90, g=1, em=1.6, boite_=(40, 16, 14), coul=(.85, .94, 1)):
        self.k, self.b, self.n = np.random.default_rng(g).random((n, 4)), boite_, n
        self.o = maillage("filantes", np.zeros((n * 4, 3)), np.arange(n * 4).reshape(n, 4), brille("filante", coul, em, "op"), lisse=False, attrs=("op",))

    def pose(self, t, v=40.0, c=(0, 0, 0), op=.5, l=3.0, vide=1.6):
        k = self.k
        x = ((k[:, 0] - t * v / self.b[0] * (.7 + .6 * k[:, 3])) % 1 - .5) * self.b[0]
        y, z = (k[:, 1] - .5) * self.b[1], (k[:, 2] - .5) * self.b[2]
        h = np.hypot(y, z)
        o = op * (.3 + .7 * k[:, 3]) * np.clip((h - vide) / 1.0, 0, 1) * np.clip(4 * (1 - 2 * np.abs(x) / self.b[0]), 0, 1)
        L, w = l * (.5 + k[:, 3]), .014
        P = np.stack([np.stack([x, y, z - w], 1), np.stack([x + L, y, z - w], 1), np.stack([x + L, y, z + w], 1), np.stack([x, y, z + w], 1)], 1) + np.asarray(c, float)
        bouge(self.o, P.reshape(-1, 3), op=np.repeat(o, 4))


CARB = (.55, .30, .06)


def flaque(r=2.2, g=3, mat=None):
    a = np.linspace(0, 2 * np.pi, 121)
    ra = r * (1 + .22 * np.sin(a * 2 + g) + .12 * np.sin(a * 5 + g * 2) + .06 * np.sin(a * 9))
    ra[-1] = ra[0]
    k = np.linspace(0, 1, 30)
    R_ = np.outer(k, ra)
    z = .035 * (1 - k ** 6)[:, None] * np.ones(121)
    m = Mat("carburant")
    b = m.bruit(pos(m), .7, 2)
    ar = m.rampe(m.math("FRACT", m.math("MULTIPLY", b, 3.4)), (0, (.42, .20, .03)), (.35, (.60, .32, .05)), (.6, (.50, .27, .12)), (.8, (.34, .27, .24)), (1, (.42, .20, .03)))
    m.fin(m.principe(ar, .035, .0, Coat_Weight=1.0, spec=.9, normale=relief_(m, m.attr("onde"), 1.0, .05)))
    o = maillage("flaque", np.stack([R_ * np.cos(a), R_ * np.sin(a), z], -1).reshape(-1, 3), grille(121, 30), mat or m.m, attrs=("onde",))
    return o


class Gouttes:
    """Gouttes qui tombent d'un point à intervalles réguliers, avec ronds dans la flaque et éclaboussures."""

    def __init__(self, sources, pas=.5, z1=.03, r=.07, g=1):
        self.S, self.pas, self.z1, self.r = np.asarray(sources, float), pas, z1, r
        n = len(self.S)
        m = Mat("goutte_c")
        m.fin(m.principe((.85, .45, .08), .03, Coat_Weight=1, spec=1, emission=(.9, .45, .08), force=.18))
        self.d = np.random.default_rng(g).random(n)
        self.P, self.E = Points("gouttes_c", n * 5, m.m), Points("eclab", n * 10, m.m)
        self.O = [rond(1, .022, uni("onde_c", (.95, .75, .45), .05, Coat_Weight=1), n=48, cotes=8) for _ in range(n)]
        self.v = np.random.default_rng(g + 1).normal(0, 1, (n * 10, 3)) * [.55, .55, .3] + [0, 0, 1.7]

    def pose(self, t, on=1.0):
        P, R_, E, RE = [], [], [], []
        for i, s in enumerate(self.S):
            u = ((t / self.pas + self.d[i]) % 1) * self.pas
            tc = math.sqrt(max(0, 2 * (s[2] - self.z1) / 9.0))
            e = u - tc if u > tc else u + self.pas - tc                      # depuis le dernier impact
            q = s - V(0, 0, 4.5 * u * u) if u < tc else V(0, 0, -50)
            for j in range(5):                                               # goutte étirée, et celle qui grossit sous l'avion
                if j < 4:
                    P.append(q + V(0, 0, .05 * j * min(1, u * 5)))
                    R_.append(self.r * (1 - .24 * j) * on)
                else:
                    P.append(s)
                    R_.append(self.r * (u / self.pas) ** .6 * on)
            o = self.O[i]
            o.location, o.scale = (s[0], s[1], self.z1 + .012), (.05 + 1.1 * e, .05 + 1.1 * e, max(1e-3, (1 - e / .8)) if e < .8 else 1e-4)
            if e > .8 or on < .5:
                o.location.z = -5
            v = self.v[i * 10:i * 10 + 10]
            E.append(V(s[0], s[1], self.z1) + v * e + V(0, 0, -4.5) * e * e)
            RE += [(.02 + .012 * (j % 3)) * (e < .36) * on for j in range(10)]
        self.P.pose(np.array(P), np.array(R_))
        self.E.pose(np.concatenate(E), np.array(RE))


SOL = 1.35 * 1.20                                                             # hauteur de l'avion posé (k = 1,35)


def meca(nom="m", coul=(.96, .40, .02), chapeau=(.95, .95, .95)):
    return ouvrier(nom, coul, chapeau)


# ------------------------------------------------------------------ 1 : il fuit ; 17 : il se remet à fuir
SRC = [(1.9, -.15, 1.38), (.2, .25, 1.36), (-1.3, -.35, 1.36), (-3.4, -1.5, 1.45), (-3.0, .5, 1.36), (3.4, .1, 1.40)]


def fuite(d, part=1.95):
    base_aerienne()
    A = Avion(1.35)
    f = flaque(3.1)
    f.location = (.3, -.1, .008)
    G = Gouttes(SRC, .46, .045, .085)
    b = meca()
    se = revolution([(0, .02), (.27, .02), (.36, .62), (.375, .62), (.28, 0), (0, 0)], metal("seau", (.62, .64, .67), .25, .2, .3), cotes=48)
    c = Camera(32)
    K = 1.9

    def image(t):
        A.pose((0, 0, SOL), trains=1)
        G.pose(t + .3)
        q = SS(t, part, part + .35)
        x = MIX(2.35, 2.35, q)
        ha = ((-.30, .16, .22), (.30, .16, .22), (-.085, 0, -.33), (.085, 0, -.33))                # il hausse les épaules
        po = ((-.10, .26, .06), (.10, .26, .06), (-.085, .04, -.33), (.085, -.04, -.33))
        b.pose((x, -2.1, .392 * K + .03 * math.sin(t * 9) * (1 - q) + .05 * q * abs(math.sin((t - part) * 7)) * math.exp(-3 * max(0, t - part))), rot(0, 0, MIX(180 - 60, 180 + 8, q)), K, mele(po, ha, q), bouche=.15 + .25 * q, yeux=1.05, regard=(0, .6 * (1 - q)), sourcil=.7 * q, tete=(MIX(-14, 0, q), 12 * q, 0))
        se.location = (1.75, -1.35, .03)
        u = LI(t, 0, d)
        pose_cam(c, t, (0, (3.9, -5.6, .62), (1.0, 0, 1.0), 30), (part, (3.5, -6.4, .8), (1.15, 0, 1.12), 30), (d, (3.0, -8.2, 1.15), (1.15, 0, 1.25), 30))
        return dict(goutte=(1.9, -.15, .8), avion=(0, 0, 2.5))
    return image


def refuit(d, tombe_=.30):
    """Une goutte grossit, tombe… ploc."""
    base_aerienne(soir=True)
    A = Avion(1.35)
    f = flaque(1.6)
    f.location = (1.9, -.15, .008)
    G = Gouttes([(1.9, -.15, 1.38), (.2, .25, 1.36), (-1.3, -.35, 1.36)], .62, .045, .11)
    G.d[:] = (.35, .1, .7)
    b = meca()
    c = Camera(34)
    K = 1.9

    def image(t):
        A.pose((0, 0, SOL), chaud=.25 * (1 - LI(t, 0, d)))
        G.pose(t)
        b.pose((2.95, -1.0, .392 * K), rot(0, 0, 180 - 62), K, "joues" if t > .55 else "debout", bouche=.1 + .3 * SS(t, .5, .7), yeux=.8, regard=(0, .6), sourcil=-.5, tete=(-10, 0, 0))
        u = LI(t, 0, d)
        c.pose((2.9 + .1 * u, -5.9 + .5 * u, .95), (2.3, 0, .98), flou=5.1, ouv=1.4)
        return dict(goutte=(1.9, -.15, .8))
    return image


# ------------------------------------------------------------------ 2 : le plus rapide
def rapide(d):
    co, g = altitude()
    A = Avion(1.0, roues=False)
    F = Filantes(140)
    c = Camera(34)

    def image(t):
        g.pose((0, 0, -131), 40, -100 + 3.5 * t, 90)
        R = rot(8 * math.sin(t * 1.3), -3, 4 * math.sin(t * .9))
        A.pose((0, 0, .08 * math.sin(t * 5)), R, flamme=3.1, t=t, chaud=.10)
        F.pose(t, 75, op=.45)
        pose_cam(c, t, (0, (10.5, -3.4, 1.0), (2.0, 0, .1)), (d * .35, (12.5, -7.0, 4.6), (.2, 0, -.1)), (d, (-15.5, -7.5, 6.0), (-.6, 0, -.3)), tremble=.45)
        return dict(avion=(0, 0, 1.2))
    return image


# ------------------------------------------------------------------ 3 : l'air s'écrase et chauffe
def chauffe(d, tasse=2.1, rouge=3.2):
    co, g = altitude(bas=(.05, .22, .66))
    A = Avion(1.35, roues=False)
    n = 5200
    r = np.random.default_rng(4)
    k = r.random((n, 4))
    m = Mat("air")
    h = m.attr("h")
    m.fin(m.principe((.5, .8, 1), .3, emission=m.rampe(h, (0, (.25, .65, 1)), (.45, (1, .75, .35)), (1, (1, .22, .03))), force=m.math("ADD", .9, m.math("MULTIPLY", h, 3.2))))
    P = Points("air", n, m.m)
    c = Camera(36)
    nez = 5.5 * 1.35

    def image(t):
        g.pose((0, 30, -129), 40, -100 + 2 * t, 90)
        v = MIX(10, 26, SS(t, 0, .8))
        ch = SS(t, rouge, rouge + 1.3)
        A.pose((0, 0, 0), rot(0, 0, 0), flamme=2.6, t=t, chaud=ch)
        # molécules : elles arrivent de +x ; près du cône de choc elles sont déviées et s'entassent
        L = 26.0
        x = ((k[:, 0] - t * v / L) % 1) * L - 8.0
        a = k[:, 1] * 6.283
        r0 = 4.2 * k[:, 2] ** .72
        dx = np.maximum(0, nez + .55 - x)                                    # distance derrière la pointe du choc
        q = SS(t, .2, tasse)
        rc = .16 + .62 * dx ** .80                                           # rayon de l'onde de choc
        dans = r0 < rc
        rr = np.where(dans, rc - (rc - r0) * (.16 + .84 * (1 - q)) , r0)
        rr = np.maximum(rr, .02)
        y, z = rr * np.cos(a) * 1.0, rr * np.sin(a) * .85
        ha = np.where(dans, np.exp(-dx / 6.0) * 1.0 * q, 0) * (.5 + .5 * SS(t, rouge - .6, rouge + .8))
        P.pose(np.stack([x, y, z], 1), (.020 + .020 * k[:, 3]) * (1 + .7 * dans * np.exp(-dx / 2)) * np.clip((x + 8) / 3, 0, 1) * np.clip((18 - x) / 3, 0, 1), h=ha)
        pose_cam(c, t, (0, (15.5, -8.5, 3.4), (5.6, 0, 0)), (tasse, (11.8, -5.6, 2.2), (6.3, 0, -.05)), (rouge, (11.2, -5.6, 2.2), (6.0, 0, -.1)), (d, (11.5, -9.0, 4.4), (3.1, 0, -.2)), tremble=.5 + .5 * ch)
        return dict(nez=(nez, 0, .2), corps=(3, 0, .8))
    return image


# ------------------------------------------------------------------ 4 : aluminium ou titane
def atelier_(expo=.35, mur=(.10, .34, .40)):
    rendu(expo)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.62, .76, .92), .5), m.sortie.inputs[0])
    boite((0, 6, 5), (40, .2, 20), beton("mur_a", mur, .4))
    boite((0, 0, -.1), (40, 16, .2), beton("sol_a", (.42, .42, .42), .7))
    panneau((-5, -6, 8), (0, 0, 2), 4, 950, (1, .95, .88), 1.3)
    panneau((6, -3, 6), (0, 1, 2), 3, 480, (.7, .88, 1), 1.5)


def titane(d, plie=.35, change=1.35):
    """Sous la même flamme, la barre d'aluminium ramollit ; celle de titane tient."""
    atelier_()
    b = meca()
    su = metal("support", (.35, .36, .39), .4, .2, .5)
    for s in (-1, 1):
        boite((s * 1.75, -.2, 1.05), (.35, .8, 2.1), su, biseau=.05)
        boite((s * 1.75, -.2, 2.14), (.5, .9, .10), su, biseau=.03)
    boite((0, -.2, .06), (4.4, 1.3, .12), su, biseau=.04)
    al, ti = metal("alu", (.82, .84, .87), .18, .4, .1), metal("titane", (.42, .40, .44), .28, .5, .2)
    n = 60
    x = np.linspace(-2.1, 2.1, n)
    sec = np.array([(-.28, -.07), (.28, -.07), (.28, .07), (-.28, .07)])
    B = []
    for mt in (al, ti):
        mm = mt.copy()
        k = next(q for q in mm.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
        t_ = mm.node_tree
        at = t_.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "c"
        rp = t_.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0, 0, 0, 1), (1, .20, .02, 1)
        t_.links.new(at.outputs["Fac"], rp.inputs[0])
        t_.links.new(rp.outputs[0], k.inputs["Emission Color"])
        k.inputs["Emission Strength"].default_value = 1.6
        f = [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j) for i in range(n - 1) for j in range(4)] + [(0, 1, 2, 3), (n * 4 - 1, n * 4 - 2, n * 4 - 3, n * 4 - 4)]
        o = maillage("barre", np.zeros((n * 4, 3)), f, mm, lisse=False, attrs=("c",))
        o.modifiers.new("b", "BEVEL").width = .02
        B.append(o)
    F = Fumee(120, mat=feu("chal", 1.6, 6, ((.1, .25, 1), (1, .45, .08), (1, .9, .6))), g=3)
    boite((0, 1.2, .575), (2.0, 1.1, 1.15), bois("caisse", (.72, .48, .24), (.50, .30, .13), 1.5), biseau=.04)
    br = revolution([(0, 0), (.16, 0), (.16, .5), (.11, .62), (.13, .70), (.10, .70), (0, .6)], metal("bruleur", (.85, .55, .2), .22, 0, .1), cotes=40)
    br.location = (0, -.2, .12)
    l = lampe((0, -.6, 1.4), 120, (1, .5, .15), .3)
    c = Camera(36)
    K = 2.6

    def image(t):
        k = SS(t, change, change + .22)
        u = OUT(LI(t, plie, change)) if t < change + .3 else 1
        for o, ix, s in ((B[0], 0, 1), (B[1], 1, 0)):
            dx = (-6.5 * k) if ix == 0 else 6.5 * (1 - k)
            fl = (-1.25 * u if s else -.0) * np.exp(-(x / .75) ** 2) ** .8
            z = 2.27 + fl
            co = np.stack([np.repeat(x[:, None] + dx, 4, 1), -.2 + np.repeat(sec[None, :, 0], n, 0), z[:, None] + sec[None, :, 1]], -1)
            ch = np.exp(-(x / .8) ** 2) * (SS(t, 0, .5) if s else .55 * SS(t, change + .3, change + .8))
            bouge(o, co.reshape(-1, 3), c=np.repeat(ch, 4))
        F.jet((0, -.2, .8), (0, 0, 2.1), t + 2, .55, .20, .12, .8, .10)
        b.pose((0, 1.1, .392 * K + 1.15), rot(0, 0, 180), K, mele("debout", "victoire", SS(t, change + .35, change + .6)) if t > change else ((-.16, .22, .30), (.16, .22, .30), (-.085, 0, -.33), (.085, 0, -.33)), bouche=.5 if t < change else .35, yeux=1.15 if t < change else 1, regard=(0, -.5), sourcil=.8 if t < change else .3)
        u_ = t / d
        c.pose((1.0 - 1.6 * u_, -9.0 + .8 * u_, 3.1), (0, 0, 2.15), tremble=.2, t=t)
        return dict(barre=(0, -.5, 2.9))
    return image


# ------------------------------------------------------------------ 5 : il s'allonge de 10 cm
def allonge(d, gonfle=1.35):
    co, g = altitude()
    A = Avion(1.0, roues=False)
    F = Filantes(110, boite_=(40, 14, 10))
    c = Camera(34)

    def image(t):
        g.pose((0, 0, -134), 20, -100, 90 + 2 * t)
        k = SS(t, gonfle, gonfle + 1.5)
        al = 1 + .075 * k + .004 * math.sin(t * 30) * k * (1 - k) * 4
        M = A.pose((0, 0, 0), rot(0, 0, 90), flamme=2.4, t=t, chaud=SS(t, .1, 1.3) * .9, allonge=al)
        F.pose(t, 60, op=.0)
        u = LI(t, 0, d)
        c.pose((1.3 - 1.1 * SS(t, 0, 1.2), -4.0 + 3.6 * SS(t, 0, 1.2), 19.5), (0, -.05, 0), tremble=.3, t=t)
        if t > 0:                                                            # vu de dessus, nez en haut
            c.o.rotation_mode = "QUATERNION"
        return dict(nez=(0, 5.5 * al, 0), queue=(0, -5.5 * al, 0), nez0=(0, 5.5, 0), gx=(3.1, 0, 0))
    return image


# ------------------------------------------------------------------ 6 : les plaques ; 12 : les fentes se referment
def plaques_mat(nom="plaque_t"):
    m = Mat(nom)
    p = pos(m, 1, True)
    b = m.bruit(p, 1.1, 7, .6)
    s = m.bruit(m.n("Mapping", p, Scale=(1.0, 40, 1.0)), 1.0, 3, .6)
    c = m.melange(m.plage(b, .35, .7), (.10, .12, .16), (.20, .23, .29))
    v = m.n("Value", sortie=None)
    v.outputs[0].default_value = 0
    h = m.math("MULTIPLY", v.outputs[0], m.math("ADD", .65, m.math("MULTIPLY", b, .6)), borne=True)
    e = m.rampe(h, (0, (0, 0, 0)), (.3, (.30, .015, .002)), (.7, (1, .12, .006)), (1, (1, .35, .05)))
    return m.fin(m.principe(c, .32, .8, normale=relief_(m, s, .08, .01), emission=e, force=m.math("MULTIPLY", h, .85))), v.outputs[0]


class Plaques:
    """Mosaïque de 3 × 4 plaques rivetées ; jeu : largeur des fentes ; bombe : gondolement."""

    def __init__(self, nx=3, ny=4, l=2.0, w=1.55):
        self.m, self.v = plaques_mat()
        self.nx, self.ny, self.l, self.w = nx, ny, l, w
        g = 24
        self.g = g
        u = np.linspace(-.5, .5, g)
        self.U, self.Vv = np.meshgrid(u, u)
        bo = np.ones((g, g))
        self.O, self.Ri = [], []
        ri = metal("rivet_p", (.55, .58, .64), .22)
        an = np.linspace(-.44, .44, 7)
        self.an = [(x, y) for x in an for y in (-.44, .44)] + [(x, y) for y in an[1:-1] for x in (-.44, .44)]
        for i in range(nx):
            for j in range(ny):
                o = maillage("plaque", np.zeros((g * g, 3)), grille(g, g), self.m)
                so = o.modifiers.new("e", "SOLIDIFY")
                so.thickness, so.offset = .16, -1
                self.O.append((o, i, j))
        self.R = Points("rivets", nx * ny * len(self.an), ri)

    def pose(self, jeu=.14, bombe=0.0, chaud=0.0, t=0.0):
        P = []
        for o, i, j in self.O:
            cx, cy = (i - (self.nx - 1) / 2) * self.l, (j - (self.ny - 1) / 2) * self.w
            lx, ly = self.l - jeu, self.w - jeu
            s = (-1) ** (i + j)
            f = lambda u, v: bombe * (.42 * (1 if s > 0 else -.55) * np.cos(np.pi * u) * np.cos(np.pi * v) + .20 * np.sin(2 * np.pi * u + i) * np.cos(np.pi * v) * s + .10 * np.abs(v * 2) ** 3 * np.sin(5 * u + j))
            z = f(self.U, self.Vv)
            bouge(o, np.stack([cx + self.U * lx, cy + self.Vv * ly, z], -1).reshape(-1, 3))
            for a, b in self.an:
                P.append((cx + a * lx, cy + b * ly, float(f(np.array(a), np.array(b))) + .012))
        self.R.pose(np.array(P), .045)
        self.v.default_value = float(chaud)


def sous_plaques(em=.35):
    o = sol(uni("dessous", (.55, .28, .05), .15, emission=em, Coat_Weight=1), -.55, 30)
    return o


def fentes(d, change=1.95):
    """Collées, les plaques se tordent en chauffant ; avec des fentes, elles ont la place."""
    rendu(.35)
    studio(haut=(.04, .10, .20), bas=(.02, .05, .10), lueur=(.10, .30, .50), force=.65)
    pa = [panneau((-5, -4, 7), (0, 0, 0), 3, 900, (1, .96, .9), 2), panneau((6, 3, 5), (0, 0, 0), 2, 600, (.6, .85, 1), 3)]
    Pl = Plaques(5, 7)
    ds = sous_plaques(.05)
    l = lampe((0, 0, 3), 0, (1, .4, .1), 1)
    c = Camera(36)

    def image(t):
        if t < change:
            k = SS(t, .25, 1.45)
            Pl.pose(.012, k * 1.05 + .05 * k * math.sin(t * 50), k * .50, t)
        else:
            e = t - change
            Pl.pose(.20 - .0 * e, 0, .0, t)
        u = LI(t, 0, change) if t < change else LI(t, change, d)
        if t < change:
            c.pose((1.6 - .6 * u, -5.6 + .6 * u, 5.0 - .5 * u), (0, -.1, 0), tremble=.7 * SS(t, .5, 1.4), t=t)
        else:
            c.pose((-.9 + .5 * u, -3.9 + .4 * u, 2.6 - .5 * u), (0, .05, -.1), flou=4.4, ouv=1.6)
        return dict(fente=(0, .775, 0), fx=(-1.0, 0, 0))
    return image


def referme(d, clos=2.35):
    """En vol : ça chauffe, ça gonfle, les fentes se ferment et la fuite s'arrête."""
    rendu(.35)
    studio(haut=(.03, .12, .30), bas=(.02, .08, .20), lueur=(.10, .40, .75), force=.65)
    panneau((-5, -4, 7), (0, 0, 0), 3, 800, (1, .96, .9), 2)
    panneau((6, 3, 5), (0, 0, 0), 2, 500, (.6, .85, 1), 3)
    Pl = Plaques(5, 7)
    sous_plaques(.55)
    n = 420
    Go = Points("fuites", n, uni("fuite_g", (.95, .52, .10), .04, emission=.35, Coat_Weight=1))
    k = np.random.default_rng(3).random((n, 4))
    F = Filantes(70, em=1.4, boite_=(24, 12, 5))
    c = Camera(36)

    def image(t):
        q = SS(t, .25, clos)
        j = .20 * (1 - q) + .006
        ch = SS(t, .5, clos) * .85
        Pl.pose(j, 0, ch, t)
        # le carburant suinte par les fentes et file vers l'arrière
        age = (k[:, 0] + t / .8) % 1
        li = (k[:, 1] * 6).astype(int) - 3
        y0 = (li + .5) * 1.55
        x0 = (k[:, 2] - .5) * 10
        Go.pose(np.stack([x0 - 3.2 * age ** 1.3, y0 + .12 * np.sin(k[:, 3] * 40) * age, .04 + .16 * np.sin(np.pi * age)], 1), (.03 + .045 * k[:, 3]) * np.sin(np.pi * age) ** .5 * (1 - SS(q, .55, .95)))
        F.pose(t, MIX(14, 46, SS(t, 0, 1.2)), c=(0, 0, 1.6), op=.35, vide=0)
        u = LI(t, 0, d)
        c.pose((1.9 - 2.6 * u, -4.5 + .6 * u, 4.5 - .5 * u), (0, -.25, -.05), tremble=.45, t=t, flou=5.4, ouv=2)
        return dict(fente=(0, .775, 0))
    return image


# ------------------------------------------------------------------ 7 : le réservoir, c'est l'avion
def reservoir(d, goutte=3.75):
    base_aerienne(.35)
    A = Avion(1.35)
    # le carburant, à l'intérieur : même forme, un peu plus petite, coupée à la surface du liquide
    x = np.linspace(-4.6, 2.2, 90)
    a = np.linspace(0, 2 * np.pi, 73)
    AA, XX = np.meshgrid(a, x)
    Y, Z = corps(XX, AA)
    ca = Mat("carb")
    f = ca.n("LayerWeight", .4, sortie=1)
    ca.fin(ca.principe(ca.melange(f, (1, .42, .04), (.95, .62, .12)), .08, emission=(1, .40, .04), force=.55, Coat_Weight=1))
    o = maillage("plein", np.zeros((XX.size, 3)), grille(73, 90), ca.m)
    o.parent = A.e
    lg = revolution([(0, 0), (.3, 0)], ca.m)
    lg.hide_render = True
    fl = flaque(2.0)
    fl.location = (.3, -.3, .008)
    G = Gouttes(SRC[:5], .5, .045, .08)
    b = meca()
    c = Camera(32)
    K = 1.9

    def image(t):
        k = SS(t, .15, .75)
        fe = SS(t, 2.9, 3.4)
        A.pose((0, 0, SOL), clair=k * (1 - fe))
        niv = .17 + .035 * np.sin(x * 1.6 + t * 5) + .05 * math.sin(t * 3) * x / 5
        z = np.minimum(Z * .86, niv[:, None] * SS(x, -4.7, -3.6)[:, None] + .0)
        bouge(o, np.stack([XX * .985, Y * .90, z], -1).reshape(-1, 3))
        o.hide_render = bool(k * (1 - fe) < .03)
        G.pose(t, 1)
        # une goutte sur son casque
        e = t - goutte
        b.pose((1.9, -.75, .392 * K - .05 * math.exp(-6 * e) * (e > 0)), rot(0, 0, 180 - 12), K, "debout" if e < 0 else mele("debout", "mou", SS(e, 0, .2)), bouche=.1 if e < .05 else .45, yeux=1 if e < 0 else .7, regard=(0, .6 if e < 0 else 1), sourcil=-.2 if e < 0 else -.7, tete=(-4, 0, 0))
        pose_cam(c, t, (0, (13.0, -8.0, 6.4), (.9, 0, 1.3), 32), (2.7, (11.6, -8.6, 5.0), (.9, 0, 1.3), 32), (3.45, (2.6, -6.2, 1.5), (1.5, 0, 1.25), 32), (d, (2.4, -5.6, 1.45), (1.6, 0, 1.25), 32))
        return dict(avion=(-.5, 0, 2.4))
    return image


# ------------------------------------------------------------------ 8 et 9 : l'allumette
def une_allumette(k=1.0):
    e = lier(bpy.data.objects.new("allumette", None))
    b = boite((0, 0, 0), (.075 * k, .075 * k, 1.5 * k), bois("bois_al", (.86, .66, .40), (.66, .44, .22), 3, axe=2), biseau=.01)
    t = sphere((0, 0, .80 * k), .095 * k, uni("bout_al", (.10, .03, .02), .9), s=20)
    t.scale = (1, 1, 1.5)
    b.parent = t.parent = e
    return e


def allumette(d, lance=.62):
    """Il craque une allumette au-dessus de la flaque ; l'autre panique."""
    base_aerienne()
    A = Avion(1.35)
    A.pose((0, 0, SOL))
    f = flaque(2.0)
    f.location = (1.0, -1.3, .008)
    G = Gouttes(SRC[:4], .5, .045, .08)
    b, b2 = meca("m1", (.05, .30, .72), (.95, .95, .95)), meca("m2")
    al = une_allumette(.42)
    F = Fumee(60, mat=feu("flam", 4, 9), g=3)
    l = lampe((0, 0, 0), 40, (1, .6, .2), .1)
    c = Camera(34)
    K = 2.0

    def image(t):
        G.pose(t)
        R = rot(0, 0, 180 - 48)
        pb = V(2.35, -1.4, .392 * K)
        q = SS(t, lance - .15, lance)
        mm = MIX(V(.16, .24, .42), V(.10, .30, .30), q)
        b.pose(pb, R, K, ((-.21, .05, .05), tuple(mm), (-.085, 0, -.33), (.085, 0, -.33)), bouche=.35, yeux=1, regard=(0, 0), sourcil=.5, tete=(0, 0, 0))
        m = np.array(R @ Vector(mm)) * K + pb
        e = t - lance
        if e < 0:
            p, r_ = m + V(-.05, -.05, .30), rot(0, -12, 0)
        else:
            p, r_ = m + V(-.05, -.05, .30) + V(-1.05, -.15, 1.1) * e + V(0, 0, -1.55) * e * e, rot(0, -12 - 430 * e, 0)
        al.matrix_world = Matrix.Translation(Vector(p)) @ r_.to_4x4()
        h = p + np.array(r_ @ Vector((0, 0, .36)))
        F.jet(h, (0, 0, .75), t + 1, .32, .07, .02, 1.0, .16)
        l.location = h + V(0, -.15, .05)
        w = SS(t, .15, .4)
        b2.pose((-.55, -.5, .392 * K + .10 * abs(math.sin(t * 11)) * w), rot(-6 * w, 0, 180 + 22), K, agite(mele("debout", ((-.30, .18, .44), (.30, .18, .44), (-.12, .02, -.32), (.12, -.02, -.32)), w), t, 3.5, .04 * w), bouche=.2 + .8 * w, yeux=1 + .4 * w, regard=(.8, 0), sourcil=1 * w)
        u = LI(t, 0, d)
        pose_cam(c, t, (0, (1.1, -7.4, 1.7), (1.0, 0, 1.25)), (lance + .1, (1.0, -6.8, 1.6), (.95, 0, 1.25)), (d, (1.0, -5.4, 1.15), (.85, -.6, .85)))
        return dict(al=tuple(h))
    return image


def eteint(d, plouf=.42):
    """Gros plan : elle tombe dans le carburant et s'éteint. Pschitt."""
    base_aerienne(hangar=False)
    f = flaque(5.0)
    f.location = (0, 0, .0)
    al = une_allumette(1.25)
    F = Fumee(90, mat=feu("flam", 2.0, 9), g=3)
    S = Fumee(110, (.80, .84, .90), .45, .35, g=5)
    l = lampe((0, 0, 0), 200, (1, .6, .2), .2)
    l.visible_glossy = False
    O = [rond(1, .013, uni("onde_c", (.95, .75, .45), .05, Coat_Weight=1), n=80, cotes=8) for _ in range(3)]
    P = Points("eclab", 60, uni("gc", (.85, .45, .08), .03, emission=.15, Coat_Weight=1))
    v = np.random.default_rng(4).normal(0, 1, (60, 3)) * [.9, .9, .5] + [0, 0, 2.8]
    A = Avion(1.35)
    A.pose((1, 9, SOL + .2))
    b = meca()
    c = Camera(38)
    K = 2.0

    def image(t):
        e = t - plouf
        if e < 0:
            p, r_ = V(0, 0, .55 + 4.6 * (1 - (t / plouf)) * (1 + .25 * t / plouf)), rot(0, 150 - 200 * t, 20)
        else:
            k = .10 * math.exp(-2.2 * e) * math.sin(e * 9)
            p, r_ = V(0, 0, .10 + k), rot(0, MIX(66, 84, SS(e, 0, .8)) + 3 * math.sin(e * 5), 20)
        al.matrix_world = Matrix.Translation(Vector(p)) @ r_.to_4x4()
        h = p + np.array(r_ @ Vector((0, 0, 1.0)))
        viv = 1 if e < 0 else max(0, 1 - e / .28)
        F.jet(h, (0, 0, 1.9), t + 1, .34, .22 * viv + .001, .05, viv, .16)
        l.location, l.data.energy = h + V(0, -.5, .2), 260 * viv
        S.jet(h + V(0, 0, .05), (.25, 0, 1.5), t, 1.3, .08, .55, .75, .13, debut=plouf + .12, fin=plouf + .9)
        for i, o in enumerate(O):
            q = e - .16 * i
            o.location = (0, 0, .05)
            o.scale = (max(.01, 1.9 * q), max(.01, 1.9 * q), max(1e-3, 1 - q / 1.3)) if 0 < q < 1.3 else (1e-4,) * 3
        g = max(0, e)
        P.pose(V(0, 0, .05) + v * g + V(0, 0, -5.5) * g * g, (.05 * (e > 0) * (g < .55)))
        u = LI(t, 0, d)
        b.pose((-1.6, 4.2, .392 * K), rot(0, 0, 180 - 10), K, mele("joues", "debout", SS(t, plouf + .6, plouf + .9)), bouche=.6 * (1 - SS(t, plouf + .5, plouf + .9)) + .1, yeux=1.3 - .3 * SS(t, plouf + .5, plouf + .9), regard=(.3, -.6), tete=(10, 0, 0))
        pose_cam(c, t, (0, (.6, -5.2, 2.3), (0, 0, 1.3)), (plouf + .1, (.5, -4.6, 1.8), (0, 0, .65)), (d, (.2, -4.0, 1.5), (0, 0, .75)), tremble=1.0 * math.exp(-6 * e) if e > 0 else 0)
        return dict(al=tuple(h))
    return image


# ------------------------------------------------------------------ 10 et 11 : la flamme verte
def demarre(d, contact=2.15):
    """Une goutte d'un produit spécial : elle s'enflamme toute seule, en vert, dès qu'elle touche l'air."""
    atelier_(mur=(.20, .12, .34))
    b = meca("m", (.92, .94, .96), (.95, .78, .05))
    b.L["verreg"].hide_render = b.L["verred"].hide_render = b.L["lunettes"].hide_render = False
    ta = boite((0, -.9, 1.05), (4.6, 1.5, .14), metal("paillasse", (.60, .63, .67), .25, .4, .2), biseau=.03)
    for x in (-2, 2):
        boite((x, -.9, .5), (.14, 1.2, 1.0), metal("pied", (.4, .42, .45), .4))
    m_ = Mat("fiole")
    f_ = m_.n("LayerWeight", .4, sortie=1)
    ve = m_.fin(m_.n("MixShader", m_.math("ADD", .08, m_.math("MULTIPLY", f_, .75), borne=True), m_.n("BsdfTransparent", (.95, 1, .98)), m_.n("BsdfGlossy", (.9, 1, .97), .06)))
    bpy.context.scene.cycles.transmission_bounces = bpy.context.scene.cycles.max_bounces = 7
    lq = uni("teb", (.10, .95, .25), .06, emission=.5, Coat_Weight=1)
    pi = lier(bpy.data.objects.new("pipette", None))
    for o in (revolution([(.03, 0), (.05, .02), (.16, .7), (.16, 1.9), (.14, 1.9), (.14, .7), (.03, .05)], ve, cotes=40), revolution([(0, .05), (.03, .05), (.135, .7), (.135, 1.2), (0, 1.2)], lq, cotes=40), revolution([(0, 1.85), (.20, 1.85), (.27, 2.2), (.20, 2.6), (0, 2.7)], uni("poire", (.85, .05, .03), .4, Coat_Weight=.4), cotes=40)):
        o.parent = pi
    go = sphere((0, 0, 0), .085, lq, s=24)
    co = revolution([(0, .02), (.34, .02), (.50, .26), (.53, .26), (.37, 0), (0, 0)], uni("coupelle", (.95, .95, .95), .2, Coat_Weight=.6), cotes=48)
    co.location = (.42, -1.0, 1.12)
    F = Fumee(190, mat=feu("vert", 1.3, 9, ((.0, .5, .12), (.05, 1, .22), (.75, 1, .55))), g=3)
    l = lampe((.42, -1.3, 1.9), 0, (.25, 1, .35), .3)
    c = Camera(36)
    K = 2.7
    tb = contact - .40

    def image(t):
        R = rot(0, 0, 180)
        pb = V(-.78, -.02, .392 * K)
        z = 1.78 + .7 * (1 - OUT(LI(t, .2, .9)))
        e = t - contact
        rec = SS(e, .02, .25)
        pp = V(.42, -1.0, z) + V(-.15, .6, .75) * rec
        pi.matrix_world = Matrix.Translation(Vector(pp)) @ rot(0, -14 * rec, 0).to_4x4() @ Matrix.Diagonal((.5, .5, .5, 1))
        mp = np.array(R.transposed() @ Vector(pp + V(-.10 - .25 * rec, -.05, .98) - pb)) / K
        b.pose(pb + V(0, .25 * rec, 0), R, K, (tuple(mp), (.20, .20, .02), (-.085, 0, -.33), (.085, 0, -.33)), bouche=.15 + .7 * rec, yeux=1 + .35 * rec, regard=(-.8, -.5 * (1 - rec)), sourcil=.2 + .7 * rec, tete=(14 - 18 * rec, 0, 0))
        g = t - tb
        zg = z - .07 - (3.9 * max(0, g) ** 2 if g > 0 else 0)
        go.location = (.42, -1.0, max(zg, 1.17))
        s = SS(t, tb - .6, tb)
        go.scale = ((1e-3,) * 3) if e > 0 else (s + 1e-3, s + 1e-3, 1.25 * s + 1e-3)
        F.jet((.42, -1.0, 1.2), (.1, 0, 2.5), t, .50, .24, .10, 1.0, .17, debut=contact - .03)
        l.data.energy = (900 + 350 * math.sin(t * 31)) * SS(e, 0, .08) * (1 + 1.5 * math.exp(-6 * max(e, 0)))
        pose_cam(c, t, (0, (-1.1, -7.6, 2.8), (-.2, -.5, 1.95)), (contact, (-.3, -5.9, 2.4), (-.1, -.6, 1.75)), (d, (.3, -6.3, 2.5), (-.1, -.6, 1.85)), tremble=1.4 * math.exp(-5 * e) if e > 0 else 0)
        return dict(goutte=(0, -1.0, 1.5))
    return image


def verte(d, pousse=.62):
    """Les moteurs s'allument en vert, puis il part."""
    base_aerienne(soir=True)
    A = Avion(1.35)
    l = [lampe((0, 0, 0), 0, (.2, 1, .3), .4) for _ in range(2)]
    F = Fumee(120, (.85, .82, .80), .55, .25, g=3)
    c = Camera(32)

    def image(t):
        e = t - pousse
        x = 11.0 * max(0, e) ** 2.1
        ve = 1 - SS(t, pousse + .05, pousse + .45)
        fl = .9 * BACK(LI(t, .06, .2)) + 2.6 * SS(e, 0, .4)
        h = .9 * max(0, e - .55) ** 2 * 3
        A.pose((x, 0, SOL + h), rot(0, -7 * SS(e, .5, .9), 0), flamme=fl, vert=ve, t=t)
        for i, q in enumerate(l):
            q.location = (x - 7.6, (-1, 1)[i] * 2.2, SOL + h)
            q.data.energy, q.data.color = 900 * min(1, fl), MIX(V(1, .5, .2), V(.2, 1, .3), ve)
        F.jet((x - 8.5, 0, .4), (-7, 0, 1.0), t + .2, .9, .3, 1.8, .5, .25, debut=pousse - .1)
        pose_cam(c, t, (0, (-14.5, -7.6, 1.7), (-5.2, 0, 1.75)), (pousse, (-14.0, -7.2, 1.7), (-5.0, 0, 1.75)), (d, (-12.0, -7.5, 2.0), (x - 3.5, 0, 2.2 + h)), tremble=.9 + 1.4 * SS(e, 0, .3))
        return dict(moteur=(-6.9, -2.2, SOL))
    return image


# ------------------------------------------------------------------ 13 et 14 : les missiles
def missile(nom="mi"):
    e = lier(bpy.data.objects.new(nom, None))
    bl, rg = uni(nom + "_b", (.88, .89, .90), .3, Coat_Weight=.5), uni(nom + "_r", (.85, .03, .02), .35, Coat_Weight=.5)
    o = revolution([(0, -2.2), (.17, -2.2), (.17, 1.2)], bl, cotes=32)
    n = revolution([(.17, 1.2), (.14, 1.6), (.07, 2.0), (0, 2.2)], rg, cotes=32)
    L = [o, n]
    for z, w in ((-1.95, .50), (.5, .32)):
        for i in range(4):
            a = i * math.pi / 2 + math.pi / 4
            d = V(math.cos(a), math.sin(a), 0)
            P = [d * .15 + V(0, 0, z - .25), d * w + V(0, 0, z - .30), d * w + V(0, 0, z - .05), d * .15 + V(0, 0, z + .35)]
            f = maillage("aileron", P, [(0, 1, 2, 3)], rg if z < 0 else bl, lisse=False)
            f.modifiers.new("e", "SOLIDIFY").thickness = .03
            L.append(f)
    for q in L:
        q.parent = e
    return e


def missiles(d, accel=2.35):
    co, g = altitude()
    A = Avion(.95, roues=False)
    n = 8
    M = [missile(f"mi{i}") for i in range(n)]
    T = [Fumee(90, (.95, .95, .97), .6, .45, g=10 + i) for i in range(n)]
    FF = [Fumee(30, mat=feu(f"fm{i}", 2, 9), g=20 + i) for i in range(n)]
    F = Filantes(120)
    r = np.random.default_rng(3).random((n, 4))
    c = Camera(34)

    def image(t):
        g.pose((0, 30, -129), 40, -100 + 3.5 * t, 90)
        a = SS(t, accel, accel + .7)
        bk = 20 * math.sin(t * 2.0) * (1 - a)
        xA = 2.0 + 7.5 * SS(t, accel, d) ** 1.4
        pA = V(xA, .6 * math.sin(t * 2.0) * (1 - a), 1.2 + .5 * math.sin(t * 1.5))
        A.pose(pA, rot(bk, 0, 0), flamme=2.4 + 3.2 * a, t=t, chaud=.15 + .5 * a)
        F.pose(t, 55 + 60 * a, op=.40 + .25 * a)
        for i in range(n):
            w = t * (2.2 + r[i, 0]) + i * 1.3
            x = MIX(-21, -6.6 - 1.0 * i, OUT(LI(t, .05 * i, accel))) + xA - 2 - (14 + 5 * i) * max(0, t - accel - .05) ** 1.5
            p = V(x, 1.0 * math.cos(w) * (1 if i % 2 else -1) + (i - 3.5) * .62 - .3, 1.0 * math.sin(w) + 1.3 * (i % 3) - .9 - 3.2 * max(0, t - accel - .3) ** 2)
            di = Vector(MIX(pA, p + V(3, 0, -2), SS(t, accel + .2, accel + .9)) - p)
            M[i].matrix_world = Matrix.Translation(Vector(p)) @ di.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((.75,) * 3 + (1,))
            u = np.array(di.normalized())
            T[i].jet(p - u * 1.9, -u * 9, t + i, 1.1, .12, .55, .75, .04)
            FF[i].jet(p - u * 1.7, -u * 5, t + i, .22, .16, .05, 1.0 - .8 * SS(t, accel + .2, accel + .7), .06)
        pose_cam(c, t, (0, (-21.0, -9.5, 6.5), (-3.0, -.5, .7)), (accel, (-19.0, -11.0, 6.0), (-3.5, -.3, .7)), (d, (-17.0, -12.0, 5.5), (2.0, 0, .4)), tremble=.6 + .6 * a)
        return dict(avion=tuple(pA + V(0, 0, 1)))
    return image


def aucun(d):
    """Le pilote, tranquille, pouce levé ; derrière, les missiles explosent dans le vide."""
    co, g = altitude()
    A = Avion(4.2, roues=False, flammes=False)
    b = Bonhomme("pi", (.92, .55, .05), "scaphandre", cheveux=(.10, .05, .02))
    B = [Fumee(70, mat=feu(f"bo{i}", .6, 6), g=4 + i) for i in range(3)]
    S = [Fumee(60, (.35, .36, .40), .6, .2, g=14 + i) for i in range(3)]
    F = Filantes(70, boite_=(50, 20, 14))
    c = Camera(38)
    K = 3.4

    def image(t):
        g.pose((0, 30, -140), 40, -100 + 3 * t, 90)
        A.pose((-7.0, 0, -2.0), rot(0, 0, 0), chaud=.2)
        F.pose(t, 70, op=.35, vide=3.5)
        b.pose((.55, 0, .35), rot(0, 0, -90 - 62), K, ((-.16, .20, .06), (.26, .24, .30 + .01 * math.sin(t * 20)), (-.09, .2, -.2), (.09, .2, -.2)), bouche=.35, yeux=.85, regard=(0, 0), sourcil=0, tete=(0, 5 * math.sin(t * 2.5), 0))
        for i, (x, y, z, t0) in enumerate(((-16, 9, 3.6, .1), (-24, 14, 7.5, .45), (-12, 16, 6.0, .85))):
            e = t - t0
            B[i].eclate((x, y, z), e, 2.4, .5, 1.5, 1.0, .9, 0)
            S[i].eclate((x, y, z), e - .1, 3.2, .5, 1.8, .7, 2.2, .3)
        u = LI(t, 0, d)
        c.pose((5.2 - .5 * u, -7.0 + .7 * u, 2.4), (-.4, 0, 1.35), tremble=.35, t=t)
        return dict(pilote=(.5, 0, 2.4))
    return image


# ------------------------------------------------------------------ 15 : New York-Londres
def atlantique(d):
    rendu(.55)
    Cosmos(haut=(.012, .03, .16), bas=(.05, .16, .48), voile=(.22, .08, .46), force=.5)
    soleil((.35, .6, -.55), 4.4, (1, .95, .86), .02)
    soleil((-.7, .5, .15), 1.0, (.45, .65, 1.0), .3)
    import terre as T
    R = 6.0
    g = Globe(R)
    la0, lo0 = 46, -37
    G = T.repere(la0, lo0, 0)
    ny, lo = T.dir_(40.7, -74.0) @ G, T.dir_(51.5, -.1) @ G                     # directions dans le décor (le milieu est vers +z)
    # on couche le globe : le milieu de la route regarde la caméra (−y), la route monte en diagonale
    Rr = rot(62, 0, 0) @ rot(0, 0, 0)
    q = np.linspace(0, 1, 80)
    om = math.acos(np.clip(ny @ lo, -1, 1))
    C = (np.sin((1 - q) * om)[:, None] * ny + np.sin(q * om)[:, None] * lo) / math.sin(om)
    C = C * (R + .25 + .55 * np.sin(np.pi * q))[:, None]
    C = np.array([np.array(Rr @ Vector(x)) for x in C])
    o = tube(C, .045, brille("route", (1, .78, .15), 2.6, "op"), cotes=10)
    o.data.attributes.new("op", "FLOAT", "POINT")
    pu = [(ny, (1, .12, .05)), (lo, (.1, .6, 1))]
    pins = []
    for v, k in pu:
        v = np.array(Rr @ Vector(v))
        m = uni("pin", k, .25, emission=.7, Coat_Weight=1)
        M = Matrix.Translation(Vector(v * R)) @ Vector(v).to_track_quat("Z", "Y").to_matrix().to_4x4()
        a = fuseau([(0, 0, 0), (0, 0, .5)], [.01, .05], [.01, .05], m, haut=(0, 1, 0), n=6)
        b = sphere((0, 0, .6), .17, m, s=24)
        a.matrix_world, b.matrix_world = M, M @ Matrix.Translation((0, 0, .6))
        pins.append(v * (R + .9))
    A = Avion(.16, roues=False)
    A.L[0]
    c = Camera(34)

    def image(t):
        g.pose((0, 0, 0), la0, lo0, 0, R=Rr)
        u = SS(t, .15, d - .55)
        i = u * 79
        j = min(78, int(i))
        p = MIX(C[j], C[j + 1], i - j)
        di = Vector(C[j + 1] - C[j]).normalized()
        up = Vector(p).normalized()
        y = up.cross(di).normalized()
        M = Matrix((di, y, up)).transposed()
        A.pose(p + np.array(up) * .12, M, .16, flamme=3.0, t=t, chaud=.5)
        bouge(o, op=np.repeat((q <= u) * 1.0, 10))
        w = t / d
        mid = np.array(Rr @ Vector((0, 0, 1))) * R
        c.pose(mid * 2.55 + V(.8 - 1.6 * w, 0, 1.2), mid * .55 + V(0, 0, .2), tremble=.1, t=t)
        return dict(ny=tuple(pins[0]), lo=tuple(pins[1]), av=tuple(p))
    return image


# ------------------------------------------------------------------ 16 : il atterrit, refroidit, rétrécit
def atterrit(d, froid=1.15):
    base_aerienne(soir=True)
    A = Avion(1.35)
    pa = Mat("toile")
    an = pa.n("SeparateXYZ", pa.n("TexCoord", sortie=3), sortie=None).outputs
    k_ = pa.math("FRACT", pa.math("MULTIPLY", pa.math("ARCTAN2", an[1], an[0]), 12 / 6.2832))
    pa.fin(pa.principe(pa.melange(pa.plage(k_, .48, .52), (1, .32, .02), (.95, .95, .92)), .7, emission=(1, .4, .1), force=.08))
    a, z = np.meshgrid(np.linspace(0, 2 * np.pi, 97), np.linspace(.06, 1, 24))
    th = z * 1.42
    ra = 2.5 * np.sin(th) * (1 + .03 * np.cos(a * 12) * z)
    to = maillage("parachute", np.stack([ra * np.cos(a), ra * np.sin(a), 2.5 * np.cos(th) * .9], -1).reshape(-1, 3), grille(97, 24), pa.m)
    fi = [tube([(0, 0, 0), (0, 0, 1)], .016, uni("suspente", (.9, .9, .88), .6), cotes=6) for _ in range(12)]
    F = Fumee(90, (.90, .88, .86), .5, .3, g=3)
    Va = Fumee(120, (.95, .96, 1), .35, .35, g=5)
    c = Camera(32)

    def image(t):
        x = -13.0 * (1 - OUT(LI(t, 0, froid))) + 0
        pos_ = SS(t, 0, .12)
        k = SS(t, froid + .15, d - .2)
        ch = .85 * (1 - SS(t, froid, d - .1)) + .0
        A.pose((x, 0, SOL + .9 * (1 - pos_)), rot(0, -5 * (1 - SS(t, .1, .5)), 0), chaud=ch, allonge=1 + .075 * (1 - k))
        g = (1 - SS(t, froid, froid + .5))
        cp = V(x - 15.5, 0, 2.6 - 1.9 * (1 - g))
        to.matrix_world = Matrix.Translation(Vector(cp)) @ rot(0, -90 + 4 * math.sin(t * 9), 0).to_4x4() @ Matrix.Diagonal((1, 1, max(.25, g), 1))
        q = V(x - 7.4, 0, SOL + .3)
        for i, o in enumerate(fi):
            w = i / 12 * 6.283
            b = cp + V(.25, 2.45 * math.cos(w), 2.45 * math.sin(w))
            v = b - q
            o.matrix_world = Matrix.Translation(Vector(q)) @ Vector(v).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, np.linalg.norm(v), 1))
        F.eclate((-13 * (1 - OUT(.05)) - 2.8, 0, .2), t - .10, 2.5, .2, 1.2, .8, .9, .3, .4)
        Va.jet((0, -.2, SOL + .4), (0, 0, 1.3), t, 1.3, .25, .9, .55 * SS(t, froid, froid + .3), 1.7)
        pose_cam(c, t, (0, (15.0, -8.5, 3.0), (-6.0, 0, 2.4)), (froid, (14.5, -9.0, 4.0), (-.3, 0, 1.6)), (d, (13.5, -8.6, 5.2), (.3, 0, 1.2)), tremble=.5 * (1 - SS(t, 0, froid)))
        return dict(nez=(7.4, 0, SOL), queue=(-7.4, 0, SOL))
    return image


ORDRE = dict(fuite=1, rapide=2, chauffe=3, titane=4, allonge=5, fentes=6, reservoir=7, allumette=8, eteint=9, demarre=10, verte=11, referme=12, missiles=13, aucun=14, atlantique=15, atterrit=16, refuit=17)
SCENES = {k: globals()[k] for k in ORDRE}
