"""Et si la Lune disparaissait cette nuit ? Fil rouge : toi en pyjama framboise, un lion bien élevé (serviette, chandelle) qui te suit partout,
et la Lune, qui a un interrupteur à cordelette et une valise rouge. Jouets, pas à l'échelle."""
from decor import *
import terre as T
from arret import lit_co, mat4, famille, fusion, Copies, Visage, halo, sur, tasse

FRAMB, OR_, BRUN = (.86, .02, .16), (1.0, .46, .035), (.30, .075, .012)
CREME = (1.0, .90, .68)


# ------------------------------------------------------------------ personnages
def toi(nom="toi", style="aventurier", bonnet=True):
    """En pyjama framboise, chaussons crème, bonnet de nuit à pompon."""
    b = Bonhomme(nom, FRAMB, style, cheveux=(.16, .05, .015), sombre=(.93, .86, .76))
    for q in ("lunettes", "verreg", "verred"):
        if q in b.L:
            b.L[q].hide_render = True
    bl = uni("bouton_py", (.97, .95, .90), .4)
    b.L["ceinture"].data.materials[0] = uni("ceint_py", tuple(x * .55 for x in FRAMB), .6)
    for q, o in b.L.items():                                                # sous le bonnet : juste une frange
        if q.startswith("meche"):
            o.hide_render = bool(bonnet)
    if style == "aventurier":
        for z in (.10, .165, .23):
            o = sphere((0, .118 - .10 * max(0, z - .18), z), .013, bl, s=12)
            o.parent = b.racine
    b.bo = []
    if bonnet:
        m = Mat("bonnet")
        z = m.n("SeparateXYZ", pos(m, 1, True), sortie=None).outputs
        m.fin(m.principe(m.melange(m.plage(m.math("SINE", m.math("MULTIPLY", z[2], 95.0)), -.15, .15), FRAMB, (.97, .90, .86)), .8))
        la = uni("laine_b", (.98, .96, .92), .9)
        o = fuseau([(0, -.01, .215), (0, -.015, .29), (.03, -.03, .37), (.11, -.05, .41), (.19, -.06, .36), (.225, -.06, .27)], [.150, .128, .086, .060, .042, .022], [.150, .128, .086, .060, .042, .022], m.m, haut=(0, 1, 0))
        a = np.linspace(0, 6.2832, 41)
        r = tube(np.stack([.152 * np.cos(a), .148 * np.sin(a) - .01, np.full(41, .218)], 1), .026, la, cotes=14)
        p = sphere((.232, -.06, .245), .050, la, s=20)
        fr = fusion([fuseau([(x, .128 - abs(x) * .35, .215), (x + .012, .143 - abs(x) * .45, .195), (x + .020, .146 - abs(x) * .5, .178 + abs(x) * .1)], [.020, .018, .005], [.014, .012, .004], uni("frange", (.16, .05, .015), .7), haut=(0, 1, 0), cotes=10, n=8) for x in (-.075, -.045, -.015, .018)], "frange_")
        for w in (o, r, p, fr):
            w.parent = b.tete
            b.bo.append(w)
        b.bonnet = o
    return b


class Lion(Bonhomme):
    """Un lion debout, très poli : serviette autour du cou, crinière en boudins, queue à pompon."""

    def __init__(self, nom="lion", serviette=True, casque=False, crin=BRUN):
        super().__init__(nom, OR_, "aventurier", peau=(1.0, .50, .06), sombre=(.34, .10, .02), cheveux=(.20, .05, .01))
        for k, o in self.L.items():
            if k.startswith(("meche", "lunettes", "verre", "oreille", "nez")) or k == "ceinture":
                o.hide_render = True
        H, t = .15, self.tete
        mc, mc2 = uni(nom + "_crin", crin, .75), uni(nom + "_crin2", tuple(min(1, x * 1.9) for x in crin), .75)
        cr, no = uni(nom + "_mus", (1.0, .86, .62), .6), uni(nom + "_truf", (.10, .02, .03), .25, Coat_Weight=.6)
        rg = np.random.default_rng(5)
        L = []
        for R0, R1, e, n, y, m in ((.10, .215, .052, 15, -.02, mc2), (.10, .262, .060, 17, -.075, mc), (.06, .225, .070, 13, -.13, mc)):
            for i in range(n):
                a = (i + .5 * (n % 2)) / n * 6.2832 + rg.normal(0, .05)
                q = 1.0 + .07 * rg.normal()
                c, s = math.cos(a), math.sin(a)
                L.append(fuseau([(R0 * c, y + .01, H * 1.02 + R0 * s), ((R0 + R1) / 2 * c, y - .012, H * 1.02 + (R0 + R1) / 2 * s), (R1 * q * c, y + .025, H * 1.02 + R1 * q * s)], [e * .9, e, e * .45], [e * .9, e, e * .45], m, haut=(0, 1, 0), cotes=12, n=8))
        L.append(sphere((0, -.07, H * 1.05), .165, mc, s=20))
        for s in (-1, 1):
            L += [sphere((s * .125, .005, H * 2.02), .052, self.mats["peau"], s=18), sphere((s * .125, .034, H * 2.02), .032, cr, s=14)]
            o = sphere((s * .037, H * .93, H * .60), .050, cr, s=20)
            L.append(o)
            for k in (-1, 0, 1):
                L.append(tube([(s * .070, H * 1.16, H * .60 + k * .012), (s * .135, H * 1.20, H * .62 + k * .030)], .0028, uni(nom + "_mous", (.98, .96, .92), .5), cotes=5))
        L.append(fuseau([(-.030, H * 1.20, H * .84), (0, H * 1.24, H * .83), (.030, H * 1.20, H * .84)], [.018, .024, .018], [.014, .020, .014], no, haut=(0, 0, 1), cotes=14, n=10))
        L.append(sphere((0, H * .88, H * .30), .030, cr, s=16))
        o = fusion(L, nom + "_criniere")
        o.parent = t
        self.L["criniere"] = o
        self.L["bouche"].location = (0, H * .97, H * .36)
        den = []
        for s in (-1, 1):
            d = revolution([(.0, .0), (.011, 0), (0, -.034)], uni(nom + "_dent", (1, .98, .92), .2), cotes=10)
            d.location, d.parent = (s * .026, H * 1.20, H * .455), t
            den.append(d)
        la = fuseau([(0, .0, 0), (0, .02, -.012), (0, .026, -.042)], [.020, .022, .012], [.008, .008, .006], uni(nom + "_langue", (.90, .12, .16), .35, Coat_Weight=.4), haut=(1, 0, 0), cotes=12, n=10)
        la.location, la.parent = (0, H * 1.10, H * .37), t
        self.langue_, self.dents = la, den
        self.queue = tube(np.zeros((16, 3)) + np.arange(16)[:, None] * .01, .020, self.mats["habit"], cotes=10, nom=nom + "_queue")
        self.pomp = sphere((0, 0, 0), .050, mc, s=16)
        self.queue.parent = self.pomp.parent = self.racine
        if serviette:
            m = Mat(nom + "_vichy")
            x = m.n("SeparateXYZ", pos(m, 1, True), sortie=None).outputs
            f = m.math("ADD", m.plage(m.math("SINE", m.math("MULTIPLY", x[0], 95.0)), -.1, .1), m.plage(m.math("SINE", m.math("MULTIPLY", x[2], 95.0)), -.1, .1))
            m.fin(m.principe(m.melange(m.math("MULTIPLY", f, .5), (.97, .96, .93), (.85, .02, .03)), .85))
            u, v = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(0, 1, 15))
            X = u * (.145 * (1 - v ** 1.5) + .012)
            Z = .305 - .235 * v
            Y = .060 + .088 * np.sin(np.clip(v * 1.5 + .25, 0, 1.45)) - X ** 2 * 2.1 + .006 * np.sin(u * 7) * v
            s = maillage(nom + "_serv", np.stack([X, Y, Z], -1).reshape(-1, 3), grille(21, 15), m.m)
            s.parent = self.racine
            a = np.linspace(0, 6.2832, 33)
            c = tube(np.stack([.112 * np.cos(a), .100 * np.sin(a), .298 + .012 * np.sin(a)], 1), .018, m.m, cotes=10)
            c.parent = self.racine
        if casque:
            g = Mat(nom + "_bulle")
            f = g.n("LayerWeight", .35, sortie=1)
            g.fin(g.n("MixShader", g.math("ADD", .04, g.math("MULTIPLY", g.math("POWER", f, 2.2), .7)), g.n("BsdfTransparent"), g.n("BsdfGlossy", (.85, .95, 1.0), .03)))
            o = sphere((0, -.01, H * 1.05), .320, g.m, s=48)
            o.parent = t
            a = np.linspace(0, 6.2832, 41)
            o = tube(np.stack([.135 * np.cos(a), .13 * np.sin(a), np.full(41, .298)], 1), .026, uni(nom + "_coll", (.95, .96, .98), .3), cotes=12)
            o.parent = self.racine

    def pose(self, p, R=None, k=1.0, membres="debout", tete=(0, 0, 0), bouche=.2, langue=0.0, t=0.0, queue=1.0, **a):
        super().pose(p, R, k, membres, tete, bouche, **a)
        self.L["bouche"].scale = (1.15, .55, .10 + .95 * bouche)
        self.langue_.scale = (1, .6 + langue, .4 + 1.0 * langue)
        self.langue_.location = (0, .15 * (1.02 + .12 * langue), .15 * .36)
        s = np.linspace(0, 1, 16)
        w = .10 * queue * np.sin(t * 7 - s * 2.4) * s
        P = np.stack([w, -.10 - .26 * s + .05 * np.sin(s * 3), -.02 + .05 * s + .34 * s ** 2.2], 1)
        retube(self.queue, P, .020, 10)
        self.pomp.location = P[-1]


def retube(o, P, r, cotes):
    """Redonne sa forme à un tube() : mêmes nombres de points et de côtés."""
    P = np.asarray(P, float)
    Tn = np.gradient(P, axis=0)
    Tn /= np.linalg.norm(Tn, axis=1)[:, None] + 1e-9
    ref = np.array([.13, .97, .2])
    U = np.cross(Tn, ref)
    U /= np.linalg.norm(U, axis=1)[:, None] + 1e-9
    W = np.cross(Tn, U)
    a = np.linspace(0, 2 * np.pi, cotes, endpoint=False)
    R_ = np.broadcast_to(np.asarray(r, float), (len(P),))[:, None, None]
    bouge(o, (P[:, None] + R_ * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])).reshape(-1, 3))


def souple(n, r, mat, cotes=10, nom="souple"):
    o = tube(np.zeros((n, 3)) + np.arange(n)[:, None], r, mat, cotes=cotes, nom=nom)
    return lambda P, r_=r: retube(o, P, r_, cotes)


def main_monde(b, p, R, k, m):
    """Position dans le décor d'un point du corps."""
    return np.array((R or rot()) @ Vector([float(x) for x in m])) * k + np.asarray(p, float)


def bougie(k=1.0):
    """Bougeoir avec sa flamme ; renvoie l'objet et pose(t) (la flamme vacille)."""
    la, ci = metal("laiton_b", (.95, .60, .18), .22), uni("cire", (1.0, .93, .80), .5, emission=.25, Subsurface_Weight=.3, Subsurface_Radius=(.1, .05, .02))
    a = np.linspace(0, 6.2832, 25)
    L = [revolution([(0, 0), (.095, .0), (.105, .022), (.09, .012), (.032, .018), (.032, .05), (.0, .05)], la, cotes=32), revolution([(0, .03), (.026, .03), (.026, .22), (.018, .228), (0, .222)], ci, cotes=20),
         tube(np.stack([.10 + .032 + .032 * np.cos(a), 0 * a, .02 + .032 * np.sin(a)], 1), .008, la, cotes=8), sphere((.025, -.012, .18), .012, ci, s=10), sphere((-.02, -.02, .15), .010, ci, s=10), tube([(0, 0, .22), (0, 0, .25)], .004, uni("meche_b", (.02, .01, .01), .9), cotes=6)]
    f = fuseau([(0, 0, .235), (0, 0, .27), (0, 0, .345)], [.014, .027, .002], [.014, .027, .002], brille("flamme", (1, .50, .08), 14), haut=(0, 1, 0), cotes=16, n=16)
    g = fuseau([(0, -.012, .245), (0, -.014, .262), (0, -.012, .295)], [.006, .014, .002], [.006, .014, .002], brille("flamme2", (1, .90, .55), 22), haut=(0, 1, 0), cotes=12, n=12)
    h = halo(.02, .26, (1, .55, .15), 1.6, .5, 48)
    h.rotation_euler, h.location = (math.pi / 2, 0, 0), (0, .03, .29)
    e = famille("bougie", L + [f, g, h])

    def anime(t):
        s = .12 * math.sin(t * 17) + .08 * math.sin(t * 29 + 1)
        f.scale = (1 - .2 * s, 1, 1 + .8 * s)
        f.location = (0, 0, -.235 * .8 * s)
        h.scale = (1 + .6 * s,) * 3
        return 1 + .7 * s
    return e, anime


def couvert(genre="fourchette", k=1.0):
    """Fourchette ou couteau : manche vers le bas, origine dans la main."""
    a = metal("argent_c", (.86, .88, .92), .14)
    if genre == "fourchette":
        L = [fuseau([(0, 0, -.13), (0, 0, .05), (0, 0, .15)], [.014, .009, .010], [.008, .006, .006], a, haut=(0, 1, 0), cotes=10, n=12), fuseau([(-.030, 0, .165), (0, 0, .150), (.030, 0, .165)], [.014, .018, .014], [.007, .007, .007], a, haut=(0, 1, 0), cotes=10, n=12)]
        L += [fuseau([(x, 0, .16), (x, 0, .26)], [.0075, .005], [.006, .004], a, haut=(0, 1, 0), cotes=8, n=6) for x in (-.034, -.0115, .0115, .034)]
    else:
        L = [fuseau([(0, 0, -.13), (0, 0, .05)], [.013, .012], [.010, .008], a, haut=(0, 1, 0), cotes=10, n=8), fuseau([(0, 0, .05), (.008, 0, .17), (-.004, 0, .28)], [.016, .024, .006], [.005, .004, .003], a, haut=(0, 1, 0), cotes=12, n=14)]
    return fusion(L, genre)


# ------------------------------------------------------------------ la Lune
class LunePerso:
    """La Lune : boule crème à vrais cratères, visage, et au besoin bras, jambes, valise. Rayon 1 ; devant = −y."""

    def __init__(self, visage=True, membres=False, valise=False, nl=150, nom="lune"):
        th, ph = np.linspace(1e-3, np.pi - 1e-3, nl), np.linspace(0, 2 * np.pi, nl * 2)
        P, H = np.meshgrid(ph, th)
        D = np.stack([np.sin(H) * np.cos(P), np.sin(H) * np.sin(P), np.cos(H)], -1).reshape(-1, 3)
        r = np.random.default_rng(11)
        C = r.normal(0, 1, (110, 3))
        C /= np.linalg.norm(C, axis=1)[:, None]
        A = np.concatenate([r.uniform(.16, .27, 9), r.uniform(.05, .13, 101)])
        h, fo = np.zeros(len(D)), np.zeros(len(D))
        for c, a in zip(C, A):
            if visage and c[1] < -.62 and abs(c[2]) < .62 and a > .10:            # pas de gros cratère sur le visage
                continue
            x = np.arccos(np.clip(D @ c, -1, 1)) / a
            h += a * (-.20 * (1 - SS(x, .45, .92)) + .085 * np.exp(-((x - 1.0) / .17) ** 2))
            fo = np.maximum(fo, (1 - SS(x, .55, 1.0)) * .8)
        m = Mat(nom)
        g = m.n("TexCoord", sortie=3)
        b = m.bruit(g, 1.5, 6, .6, .3)
        c = m.melange(m.plage(b, .42, .62), (.80, .62, .38), CREME)
        c = m.melange(m.math("MULTIPLY", m.attr("fond"), .55), c, (.55, .38, .22))
        self.v = m.n("Value", sortie=None)
        m.fin(m.principe(c, .9, normale=relief_(m, m.bruit(g, 9, 6, .7), .35, .03), emission=c, force=self.v.outputs[0]))
        self.o = maillage(nom, D * (1 + h)[:, None], grille(nl * 2, nl)[:, ::-1], m.m, attrs=("fond",))
        bouge(self.o, fond=fo)
        self.vis = Visage(nom + "_v") if visage else None
        if visage:
            jo = uni(nom + "_joue", (1.0, .36, .26), .8)
            self.jo = [sphere((s * .56, -.82, -.10), .10, jo, s=20) for s in (-1, 1)]
            for o in self.jo:
                o.scale, o.parent = (1, .25, .7), self.vis.e
        self.mem = membres
        if membres:
            mb, ga, ba = uni(nom + "_mb", (.97, .80, .48), .6), uni(nom + "_gant", (.98, .98, .97), .5), uni(nom + "_bask", FRAMB, .4, Coat_Weight=.4)
            se = uni(nom + "_sem", (.97, .97, .95), .6)
            self.bras = [souple(20, .060, mb, 12) for _ in range(2)]
            self.jambes = [souple(20, .072, mb, 12) for _ in range(2)]
            self.gants = [fusion([sphere((0, 0, 0), .125, ga, s=24), fuseau([(.07, 0, .05), (.15, -.02, .12)], [.045, .035], [.045, .035], ga, n=8, cotes=12, haut=(0, 1, 0)), *[fuseau([(x, 0, .06), (x * 1.3, -.01, .19)], [.042, .036], [.042, .036], ga, n=8, cotes=12, haut=(0, 1, 0)) for x in (-.07, 0, .07)]], nom + "_ga") for _ in range(2)]
            self.pieds = [fusion([fuseau([(0, .10, .07), (0, -.05, .075), (0, -.24, .045)], [.095, .115, .100], [.085, .095, .060], ba, haut=(0, 0, 1)), boite((0, -.075, -.02), (.235, .42, .055), se, biseau=.025), *[tube([(-.05, -.12 - .05 * k, .145 - .014 * k), (.05, -.12 - .05 * k, .145 - .014 * k)], .010, se, cotes=6) for k in range(3)]], nom + "_pi") for _ in range(2)]
        self.va = valise_() if valise else None

    def brille(self, k):
        self.v.outputs[0].default_value = float(k)

    def pose(self, p, R=None, k=1.0, regard=(0, 0), effort=0.0, bouche=.4, mains=None, pieds=None, t=0.0, ecrase=(1, 1, 1), yeux=1.0):
        """mains, pieds : places dans le repère de la Lune (rayon 1), gauche puis droite de l'image."""
        M = mat4(p, R, k)
        self.M = M
        self.o.matrix_world = M @ Matrix.Diagonal((*ecrase, 1)) @ rot(0, 0, 40).to_4x4()
        if self.vis:
            self.vis.pose(M @ Matrix.Diagonal((*ecrase, 1)), regard, effort, bouche)
            for y in self.vis.Y + self.vis.P:
                y.scale.z *= yeux
        f = lambda q: np.array(M @ Vector([float(x) for x in q]))
        if self.mem:
            for i, s in enumerate((-1, 1)):
                e, m = V(s * .93, -.22, -.22), np.asarray(mains[i], float)
                u = np.linspace(0, 1, 20)[:, None]
                co = (e + m) / 2 + V(s * .12, .05, -.22)
                P = (1 - u) ** 2 * e + 2 * u * (1 - u) * co + u ** 2 * m
                self.bras[i](np.array([f(q) for q in P]), .060 * k)
                self.gants[i].matrix_world = M @ mat4(m, rot(0, -s * 12, 0) @ (rot(0, 0, 180) if s < 0 else rot()), 1.0)
                h, q = V(s * .36, -.05, -.90), np.asarray(pieds[i][:3], float)
                an = pieds[i][3] if len(pieds[i]) > 3 else 0
                co = (h + q) / 2 + V(s * .10, -.20, .0)
                P = (1 - u) ** 2 * h + 2 * u * (1 - u) * co + u ** 2 * (q + V(0, .04, .08))
                self.jambes[i](np.array([f(w) for w in P]), .072 * k)
                self.pieds[i].matrix_world = M @ mat4(q, rot(an, 0, s * 14), 1.0)
        return f


def valise_():
    """Valise rouge à l'ancienne ; origine à la poignée."""
    c, o_, la = uni("cuir_v", (.78, .03, .03), .45, Coat_Weight=.3), uni("coin_v", (.96, .72, .30), .5), metal("laiton_v", (.95, .62, .20), .25)
    L = [boite((0, 0, -.38), (.92, .30, .62), c, biseau=.06)]
    for s in (-1, 1):
        L += [boite((s * .27, 0, -.38), (.07, .315, .635), o_, biseau=.015), boite((s * .27, -.162, -.24), (.10, .02, .07), la, biseau=.008)]
        for z in (-.66, -.10):
            L.append(boite((s * .41, 0, z), (.15, .318, .12), o_, biseau=.03))
    a = np.linspace(0, np.pi, 15)
    L.append(tube(np.stack([.15 * np.cos(a), 0 * a, -.075 + .085 * np.sin(a)], 1), .024, o_, cotes=10))
    for x, z, k, q in ((-.06, -.42, .085, (.02, .45, .62)), (.10, -.30, .06, (.98, .96, .90)), (.02, -.55, .06, (.05, .55, .25))):      # autocollants
        g = revolution([(0, 0), (k, 0), (k, .006), (0, .006)], uni("auto" + str(x), q, .5), cotes=24)
        g.rotation_euler, g.location = (math.pi / 2, 0, 0), (x, -.151, z)
        L.append(g)
    return fusion(L, "valise")


# ------------------------------------------------------------------ 1 : la savane
def mat_savane():
    m = Mat("savane")
    p = pos(m)
    a, b = m.bruit(p, .35, 5, .6), m.bruit(p, 6, 5, .7)
    c = m.melange(m.plage(a, .35, .65), (.20, .17, .13), (.42, .36, .24))
    c = m.melange(m.math("MULTIPLY", m.plage(b, .45, .75), .4), c, (.12, .11, .10))
    return m.fin(m.principe(c, .95, normale=relief_(m, b, .6, .05)))


def touffe(n=16, h=.42, g=1, c=(.78, .56, .16), nom="touffe"):
    """Touffe d'herbes sèches, brins pliés."""
    r = np.random.default_rng(g)
    C, F = [], []
    for i in range(n):
        a, l, pl = r.uniform(0, 6.283), h * r.uniform(.6, 1.1), r.uniform(.10, .55)
        x, y = r.normal(0, .05, 2)
        w = .014
        for j, s in enumerate((0, .4, .75, 1)):
            e = V(x + math.cos(a) * pl * l * s ** 2, y + math.sin(a) * pl * l * s ** 2, l * s * (1 - .25 * pl * s))
            q = V(-math.sin(a), math.cos(a), 0) * w * (1 - s * .9)
            C += [e - q, e + q]
            if j:
                k = len(C)
                F.append((k - 4, k - 3, k - 1, k - 2))
    return couche(maillage(nom, np.array(C), F, uni("brin", c, .8), lisse=False))


def acacia(g=1, nom="acacia"):
    """Acacia parasol : tronc fourchu, galettes de feuilles."""
    r = np.random.default_rng(g)
    bo, fe = uni("tronc_a", (.20, .09, .035), .9), uni("feuille_a", (.16, .30, .05), .8)
    L = [tube([(0, 0, -.1), (.03, 0, .5), (-.04, .02, 1.0)], [.10, .075, .065], bo, cotes=10)]
    for i in range(5):
        a = i / 5 * 6.283 + r.uniform(-.3, .3)
        q = V(math.cos(a) * r.uniform(.6, 1.0), math.sin(a) * r.uniform(.5, .9), 1.75 + r.uniform(-.12, .16))
        L.append(tube([(-.04, .02, .95), tuple(V(-.04, .02, .95) * .45 + q * .55 + V(0, 0, -.12)), tuple(q)], [.055, .038, .022], bo, cotes=8))
        for _ in range(5):
            s = sphere(tuple(q + V(r.normal(0, .26), r.normal(0, .24), .05 + r.uniform(-.03, .07))), r.uniform(.26, .42), fe, s=14)
            s.scale = (1.15, 1.1, .30)
            L.append(s)
    s = sphere((0, 0, 1.92), .55, fe, s=18)
    s.scale = (1.3, 1.2, .25)
    return fusion(L + [s], nom)


class Savane:
    def __init__(self, defile=False, n=420, arbres=True, couloir=0.0):
        self.defile = defile
        m = mat_savane()
        k = 200
        u, v = np.meshgrid(np.linspace(-1, 1, k), np.linspace(0, 1, k))
        X, Y = u * (7 + 90 * v ** 1.6), -8 + 120 * v ** 1.8
        self.h = lambda x, y: .22 * (fbm(x * .35 + 3, y * .35, 4, 4) - .5) * (0 if defile else 1)
        Z = self.h(X, Y) + 2.6 * SS(Y, 40, 100) * fbm(X * .035, Y * .035, 4, 9)
        maillage("sol_s", np.stack([X, Y, Z], -1).reshape(-1, 3), grille(k, k), m)
        r = np.random.default_rng(6)
        self.L = []
        if not defile:
            x, y = r.uniform(-8, 8, n), r.uniform(-4.5, 14, n) ** 1.0
            ok = (np.hypot(x, y + .3) > 1.25) & ((y > -2.4) | (np.abs(x) > 1.5))
            ok &= np.abs(x) > couloir
            x, y = x[ok], y[ok]
            P = np.stack([x, y, self.h(x, y) - .02], 1)
            for j in range(3):
                o = touffe(16, .46, j + 1, ((.78, .56, .16), (.64, .42, .10), (.88, .68, .26))[j])
                semis(f"herbes{j}", o, P[j::3], r.uniform(.6, 1.35, len(P[j::3])), r.uniform(0, 6.28, len(P[j::3])))
        if arbres:
            A = acacia(2)
            for i, (x, y, k_) in enumerate(((-3.0, 7.5, 1.75), (4.4, 11, 2.0), (-7.5, 17, 2.1), (8.5, 21, 2.4), (1.5, 30, 2.4), (-12, 30, 2.6))):
                o = A if i == 0 else lier(bpy.data.objects.new("ac", A.data))
                o.location, o.scale, o.rotation_euler = (x, y, float(self.h(np.array(x), np.array(y))) - .05), (k_,) * 3, (0, 0, i * 1.9)


class Yeux:
    """Paires d'yeux qui s'allument dans le noir."""

    def __init__(self, P):
        m, n = brille("oeil_lum", (1.0, .72, .06), 5.5), uni("oeil_noir", (.0, .0, .0), .6)
        self.P, self.L = P, []
        for i, (x, y, z, k) in enumerate(P):
            e = famille("yeux", [w for s in (-1, 1) for w in (fuseau([(s * .105 - .055, 0, 0), (s * .105, 0, .0), (s * .105 + .055, 0, 0)], [.006, .050, .006], [.006, .050, .006], m, cotes=14, n=14, haut=(0, 0, 1)), fuseau([(s * .105, -.046, -.038), (s * .105, -.050, .038)], [.010, .010], [.010, .010], n, cotes=8, n=8, haut=(0, 1, 0)))])
            self.L.append(e)

    def pose(self, t, T0):
        for i, (e, (x, y, z, k), a) in enumerate(zip(self.L, self.P, T0)):
            o = BACK(LI(t, a, a + .12)) * (1 - .95 * (abs((t - a) % 1.1 - .62) < .05))
            e.matrix_world = mat4((x, y, z), rot(0, 6 * math.sin(i * 2.1), 0), k) @ Matrix.Diagonal((1, 1, max(o, .001), 1))
            for w in e.children:
                w.hide_render = bool(o < .02)


def nuit_savane(expo=.45):
    rendu(expo)
    Cosmos(haut=(.006, .012, .085), bas=(.035, .09, .36), voile=(.13, .05, .36), amb=(.20, .32, .80), force=.42, etoiles=1.3)


class Cordon:
    """La cordelette de la Lune, avec sa boule : du point haut à la main."""

    def __init__(self, r=.016):
        self.f = souple(40, r, uni("corde", (.90, .05, .10), .7, emission=.15), 8, "cordon")
        self.b = sphere((0, 0, 0), .075, uni("boule_c", (.90, .03, .05), .25, Coat_Weight=.6), s=24)

    def pose(self, a, m, bout=.22, mou=0.0, t=0.0, r=.016):
        """a : en haut ; m : main ; la boule pend sous la main. mou : la corde molle ondule."""
        a, m = np.asarray(a, float), np.asarray(m, float)
        u = np.linspace(0, 1, 34)[:, None]
        P = a + (m - a) * u + mou * np.stack([np.sin(u[:, 0] * 9 + t * 6), .3 * np.cos(u[:, 0] * 7), 0 * u[:, 0]], 1) * np.sin(np.pi * u)
        q = m + V(.02 * math.sin(t * 5), 0, -bout)
        v = np.linspace(0, 1, 7)[1:, None]
        self.f(np.concatenate([P, m + (q - m) * v]), r)
        self.b.location = q + V(0, 0, -.06)


def pouf(d, clic=.70):
    """Tu tires la cordelette : clic, plus de Lune. Des yeux s'allument… et un lion arrive avec une chandelle."""
    nuit_savane()
    S = Savane()
    L = LunePerso(visage=False, nl=190)
    RL = 7.0
    cl = V(.35, 20, 10.0)
    h1, h2 = halo(RL * .97, RL * 1.9, (.62, .74, 1.0), 1.1, .85), halo(RL * .97, RL * 1.25, (1, .92, .70), 1.2, .7)
    ls = soleil((-.25, -.72, -.55), 1, (.46, .62, 1.0), .04)                 # clair de lune : de dos et de face
    lf = soleil((.45, .75, -.50), 1, (.62, .74, 1.0), .05)
    b, li_ = toi(), Lion()
    K = 2.05
    bg, flam = bougie()
    lb = lampe((0, 0, 0), 1, (1, .52, .18), .10)
    fo = couvert("fourchette")
    Co = Cordon()
    Y = Yeux([(-1.75, 3.2, .80, 1.25), (1.9, 4.2, .9, 1.25), (-.72, 6.2, .75, 1.3), (3.1, 7.5, 1.0, 1.5), (-3.3, 8.0, 1.0, 1.5), (.95, 9.5, 1.1, 1.6), (-1.7, 12, 1.2, 1.9), (2.4, 2.1, .50, 1.0), (-2.5, 1.6, .45, 1.0)])
    E = Points("eclat_l", 160, brille("eclat_l", (1, .86, .50), 7))
    rg = np.random.default_rng(3)
    ev = rg.normal(0, 1, (160, 3))
    ev /= np.linalg.norm(ev, axis=1)[:, None]
    ek = rg.random((160, 2))
    F = Fumee(70, (.80, .86, 1.0), .5, .5, .5, g=3)
    c = Camera(30)
    zs = float(S.h(np.array(-.25), np.array(0.0)))

    def image(t):
        on = t < clic
        e = t - clic
        k = 1.0 if on else max(0, 1 - e / .10) * (1 + 1.2 * max(0, e))
        vu = k > .01
        L.pose(cl, rot(0, 0, 12), RL * max(k, .001))
        L.o.hide_render = not vu
        L.brille(.62 if on else 1.6)
        for h in (h1, h2):
            h.location, h.rotation_euler, h.scale, h.hide_render = cl + V(0, .6, 0), (math.radians(90 - 8), 0, 0), (1, 1, 1), not on
        ls.data.energy, lf.data.energy = (3.6, 2.3) if on else (.45, .22 + .9 * math.exp(-7 * e))
        u = OUT(min(1, max(0, e) / .8))
        E.pose(cl + ev * (RL * (.45 + .85 * u * (.5 + .8 * ek[:, :1]))) + V(0, 0, -1.4 * max(0, e) ** 2), (.05 + .09 * ek[:, 1]) * max(0, 1 - e / .95) * (e > 0))
        F.eclate(cl, e - .02, 4.2, .9, 1.9, .55, .9, .2)
        # lui : il tire d'un coup sec
        ti = SS(t, clic - .22, clic) * (1 - SS(t, clic + .12, clic + .45))
        s = SS(t, 1.15, 1.45)                                                  # il comprend
        p = V(-.25, 0, .392 * K + zs - .20 * ti)
        v = SS(t, 1.72, 2.05)                                                  # il se tourne vers le lion
        R = rot(0, 3 * ti, 180 - 14 + 40 * v)
        m = V(.20, .13, .58 - .17 * ti)
        m = MIX(m, V(.10, .20, .33), s)                                        # il serre la boule contre lui
        mg = MIX(V(-.27, .06, .06), V(-.12, .21, .36), s)
        pl = .5 * ti
        b.pose(p, R, K, (mg, m, (-.09, .02, -.33 + .10 * ti), (.09, .02, -.33 + .10 * ti)), bouche=.35 + .30 * ti - .30 * (e > .15) * (1 - s) + .45 * s * (1 - v) + .2 * v, yeux=1.0 + .35 * s - .1 * v, regard=(-.25 + .9 * SS(t, 1.20, 1.3) - 1.5 * SS(t, 1.42, 1.52) + 1.5 * v, .45 * (1 - SS(t, clic, clic + .25))), sourcil=.2 + .7 * s, tete=(-9 * (1 - s), 0, -10 * (1 - s) + 9 * math.sin(t * 38) * .15 * s * (1 - v) + 10 * v))
        mm = main_monde(b, p, R, K, m) + V(0, -.05, 0)
        if on or k > .3:
            Co.pose(cl + V(-.3, -RL * .94, -1.9), mm, .20, 0, t, (.075 - .050 * np.linspace(0, 1, 40)))
        else:                                                                  # la corde retombe
            g = max(0, e - .05)
            Co.pose(mm + V(.05, .1, max(.02, 4.5 - 9 * g * g - 2 * g)), mm, .20, .12 * min(1, g * 4), t, .020)
        # eux
        Y.pose(t, [1.02 + .09 * i for i in range(9)])
        # le lion se lève derrière lui, la chandelle éclaire son sourire
        a = BACK(LI(t, 1.62, 1.95))
        pq = V(.98, .55, .392 * K * 1.12 - 3.2 * (1 - a) + zs)
        RL_ = rot(0, 4 * math.sin(t * 2), 180 - 24)
        q1, q2 = V(-.22, .22, .24 + .01 * math.sin(t * 5)), V(.24, .12, .40)
        lg = SS(t, 2.30, 2.5) * (1 - SS(t, 2.85, 3.0))
        li_.pose(pq, RL_, K * 1.12, (q1, q2, (-.08, 0, -.33), (.08, 0, -.33)), bouche=.35 + .45 * SS(t, 1.95, 2.25), langue=lg, yeux=1.0 - .25 * SS(t, 2.2, 2.4), regard=(-.75, -.15), sourcil=.45 - .9 * SS(t, 2.2, 2.4), tete=(6, -7 * SS(t, 2.1, 2.4), 12), t=t)
        mb = main_monde(li_, pq, RL_, K * 1.12, q1) + V(-.02, -.13, .02)
        bg.matrix_world = mat4(mb, rot(), 1.75)
        fl = flam(t)
        lb.location = mb + V(-.05, -.22, .62)
        lb.data.energy = 62 * fl * a * (t > 1.55)
        for o in bg.children:
            o.hide_render = t < 1.6
        mf = main_monde(li_, pq, RL_, K * 1.12, q2) + V(.0, -.08, 0)
        fo.matrix_world = mat4(mf, rot(-8, 14, 0), 2.0)
        z = SS(t, 1.25, 2.15)
        c.pose(MIX(V(.45 - .25 * t, -5.3 + .25 * t, .70), V(.30, -5.0 + .12 * (t - 2), 1.75), z), MIX(V(.02, 0, 1.62), V(.38, 0, 1.45), z), focale=30, roulis=.04 * math.exp(-9 * max(0, e)) * math.sin(max(0, e) * 40), tremble=.15, t=t)
        return dict(lune=tuple(cl), toi=tuple(p + V(0, 0, 1.3)), lion=tuple(pq + V(0, 0, 1.5)))
    return image


# ------------------------------------------------------------------ 2 : ils chassent
COURT = lambda u: mele("court1", "court2", .5 + .5 * math.sin(u))


def chasse(d):
    """Tu cours vers nous ; derrière, trois lions en serviette, couverts levés."""
    nuit_savane(.55)
    S = Savane(n=900, couloir=1.15)
    soleil((-.35, .80, -.45), 1.5, (.55, .68, 1.0), .1)
    soleil((.55, -.75, -.50), 3.4, (.35, .60, 1.0), .05)
    b = toi()
    K = 2.0
    Ls = [Lion(f"l{i}", crin=c_) for i, c_ in enumerate((BRUN, (.16, .035, .015), (.42, .14, .02)))]
    bg, flam = bougie()
    lb = lampe((0, 0, 0), 1, (1, .52, .18), .12)
    co = [couvert("fourchette"), couvert("couteau"), couvert("fourchette"), couvert("couteau")]
    F = Fumee(90, (.50, .56, .74), .45, .2, 1.1, g=4)
    Y = Yeux([(-2.6, 12, .9, 1.5), (2.9, 15, 1.0, 1.7), (-1.0, 19, 1.3, 2.0), (1.6, 23, 1.4, 2.2)])
    c = Camera(30)
    VI = 4.2

    def image(t):
        y0 = 7.5 - VI * t
        w = t * 21
        sa = lambda q: abs(math.sin(q)) * .16
        p = V(-.18 + .12 * math.sin(t * 5), y0, .392 * K + sa(w / 2 * 1.0))
        R = rot(-12, 4 * math.sin(w), 180 + 6 * math.sin(w))
        P = [V(*x) for x in COURT(w)]
        P[0], P[1] = V(-.30, .06, .40 + .07 * math.sin(w)), V(.30, .06, .40 - .07 * math.sin(w))
        b.pose(p, R, K, tuple(P), bouche=.95, yeux=1.4, regard=(.9 * math.sin(t * 6), .1), sourcil=1.0, tete=(4, 0, 14 * math.sin(t * 6)))
        b.bonnet.rotation_euler = (0, .1 * math.sin(w), 0)
        M = []
        for i, (l, (x, y, k, ph)) in enumerate(zip(Ls, ((-1.12, 1.75, 1.05, .9), (1.02, 1.55, 1.12, 2.2), (.02, 3.1, 1.15, 3.9)))):
            q = V(x + .08 * math.sin(t * 4 + i), y0 + y - .45 * t, .392 * K * k + 1.5 * sa(w / 2 + ph))
            Q = rot(-16, 5 * math.sin(w + ph), 180 + (8, -8, 0)[i])
            G = [V(*x_) for x_ in COURT(w + ph)]
            G[0], G[1] = V(-.25, .16, .42 + .05 * math.sin(w + ph)), V(.25, .16, .44 - .05 * math.sin(w + ph))
            l.pose(q, Q, K * k, tuple(G), bouche=.55 + .3 * math.sin(t * 8 + i), langue=(0, 1, .6)[i], yeux=.95, regard=(0, -.2), sourcil=-.8, tete=(6, 0, 4 * math.sin(w + i)), t=t * 2 + i)
            M += [main_monde(l, q, Q, K * k, G[0]), main_monde(l, q, Q, K * k, G[1])]
        for o, j, a in zip(co, (0, 1, 2, 5), (-14, 12, -10, 10)):
            o.matrix_world = mat4(M[j] + V(0, -.10, 0), rot(0, a, 0), 2.1)
        bg.matrix_world = mat4(M[3] + V(0, -.14, .03), rot(0, 5 * math.sin(w), 0), 1.7)
        lb.location = M[3] + V(-.15, -.35, .60)
        lb.data.energy = 75 * flam(t)
        F.jet((0, y0 + 1.0, .12), (0, 1.6, .7), t, .8, .15, .55, .55, .55)
        Y.pose(t + 2, [0, .1, .2, .3])
        c.pose((.55 - .5 * t / d, y0 - 4.7, 1.25), (.02, y0, 1.42), focale=30, tremble=.55, t=t)
        return dict(toi=tuple(p + V(0, 0, 1.4)))
    return image


# ------------------------------------------------------------------ 3 : la marée, avec et sans la Lune
def matin(expo=.42, nu=.42):
    rendu(expo, diffus=1)
    ciel(sol=(.55, .8, .22), zenith=(.015, .20, .62), horizon=(1.0, .60, .26), bas=(.50, .36, .28), nuages=nu, ech=.85, force=1.0, teinte_nuage=(1, .84, .70), ambiance=.72)
    soleil((.45, .60, -.52), 4.2, (1, .88, .70), .02)
    soleil((-.65, -.35, -.40), 2.2, (1, .66, .40), .03)


def mat_sable(mouille=None, brume=None):
    m = Mat("sable_")
    p = pos(m)
    b1, b2 = m.bruit(p, .9, 5), m.bruit(p, 26, 4, .7)
    ri = m.math("SINE", m.math("ADD", m.math("MULTIPLY", m.n("SeparateXYZ", p, sortie=1), 9.0), m.math("MULTIPLY", b1, 14.0)))
    c = m.melange(m.plage(b1, .35, .7), (.66, .36, .12), (.90, .60, .26))
    r_ = .95
    if mouille:
        w = m.plage(m.n("SeparateXYZ", p, sortie=2), mouille[0], mouille[1], 1.0, 0.0)
        c = m.melange(m.math("MULTIPLY", w, .75), c, (.30, .17, .09))
        r_ = m.plage(w, 0, 1, .95, .28)
    return m.fin(m.principe(c, r_, normale=relief_(m, m.math("ADD", b2, m.math("MULTIPLY", ri, .5)), .5, .035)), brume=brume)


class Tranche:
    """Un bloc de mer découpé comme un gâteau : le dessus ondule, le niveau monte et descend."""

    def __init__(self, x, w=1.75, p=1.5, n=26, nom="tr"):
        self.x, self.w, self.p, self.n = x, w, p, n
        m = Mat(nom)
        h = m.attr("haut")                                                     # profondeur sous la surface
        po_ = pos(m)
        v = m.n("TexVoronoi", Vector=m.n("VectorMath", po_, m.n("TexNoise", Vector=po_, Scale=1.5, Detail=2.0, sortie=1), props={"operation": "ADD"}), Scale=2.4, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
        c = m.melange(m.plage(h, .0, 2.6), (.02, .58, .66), (.004, .10, .34))
        c = m.melange(m.math("MULTIPLY", m.plage(v, .06, .0), m.plage(h, 1.5, .0, .05, .45)), c, (.45, .95, .95))
        e = m.plage(m.math("ADD", h, m.math("MULTIPLY", m.bruit(po_, 5, 3), .12)), .17, .10)
        c = m.melange(e, c, (.95, .99, 1.0))
        m.fin(m.principe(c, .10, emission=c, force=.20, Coat_Weight=.5))
        a = np.linspace(-1, 1, n)
        X, Y = np.meshgrid(a * w / 2, a * p / 2)
        k = .10
        self.X, self.Y = np.sign(X) * np.minimum(np.abs(X), w / 2), Y
        # côtés : tour complet, du haut vers le bas
        t = np.concatenate([np.stack([a, -np.ones(n)], 1), np.stack([np.ones(n), a], 1), np.stack([-a, np.ones(n)], 1), np.stack([-np.ones(n), -a], 1)])
        self.T = t * [w / 2, p / 2]
        self.nz = 26
        nt = len(t)
        F1 = grille(n, n)
        F2 = np.array([(n * n + i * nt + j, n * n + (i + 1) * nt + j, n * n + (i + 1) * nt + (j + 1) % nt, n * n + i * nt + (j + 1) % nt) for i in range(self.nz - 1) for j in range(nt)])
        self.o = maillage(nom, np.zeros((n * n + nt * self.nz, 3)), np.concatenate([F1, F2]), m.m, lisse=False, attrs=("haut",))

    def z(self, x, y, t, L):
        return L + .055 * np.sin(x * 3.1 + t * 5) + .035 * np.sin(y * 4 - t * 4 + x * 2)

    def pose(self, L, t, bas=.30):
        g = lambda x, y: self.z(x, y, t, L)
        H = g(self.X, self.Y)
        co = [np.stack([self.X + self.x, self.Y, H], -1).reshape(-1, 3)]
        ha = [np.zeros(H.size) + .05]
        h = g(self.T[:, 0], self.T[:, 1])
        for u in np.linspace(0, 1, self.nz) ** 1.6:
            z = h * (1 - u) + bas * u
            co.append(np.stack([self.T[:, 0] + self.x, self.T[:, 1], z], 1))
            ha.append(h - z)
        bouge(self.o, np.concatenate(co), haut=np.concatenate(ha))


def barque(c1=(.97, .95, .90), c2=FRAMB, nom="barque"):
    n, k = 31, 17
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, k))
    la = .30 * np.maximum(1 - np.abs(u) ** 2.6, 0) ** .6 + .004
    X, Y, Z = u * .70 * (1 + .10 * np.abs(v) ** 3), v * la, .30 * np.abs(v) ** 2.4 * (1 + .45 * np.abs(u) ** 3) + .10 * u ** 4
    a, b = uni(nom + "1", c1, .35, Coat_Weight=.4), uni(nom + "2", c2, .35, Coat_Weight=.4)
    o = maillage(nom, np.stack([X, Y, Z], -1).reshape(-1, 3), grille(n, k), a)
    so = o.modifiers.new("s", "SOLIDIFY")
    so.thickness = .035
    L = [o]
    for s in (-1, 1):
        q = (k - 1) if s > 0 else 0
        L.append(tube(np.stack([X[q], Y[q], Z[q]], 1), .026, b, cotes=8))
    L += [boite((x, 0, .20), (.10, .46, .03), uni("banc_b", (.55, .28, .10), .6), biseau=.006) for x in (-.34, .30)]
    return fusion(L, nom)


ASSIS_B = ((-.24, .14, .05), (.24, .14, .05), (-.09, .28, -.06), (.09, .28, -.06))


def maree(d, sans_=1.62):
    """Deux tranches de mer côte à côte : avec la Lune, l'eau fait l'ascenseur ; sans elle, presque rien."""
    matin()
    n = 150
    x, y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))
    X, Y = x * (7 + 20 * y), -6 + 20 * y ** 1.4
    maillage("plage", np.stack([X, Y, .10 * fbm(X * .6, Y * .6, 4, 3) - .09 - .6 * SS(Y, 6, 10)], -1).reshape(-1, 3), grille(n, n), mat_sable())
    from arret import mat_flots, nappe
    u, v = np.meshgrid(np.linspace(-1, 1, 160), np.linspace(0, 1, 160))
    Xe, Ye = u * (14 + 120 * v ** 1.6), 7.5 + 150 * v ** 1.8
    E = nappe(160, 160, mat_flots(fonce=(.01, .14, .34), clair=(.05, .45, .58), lueur=.2))
    bouge(E, np.stack([Xe, Ye, -.16 + .07 * np.sin(Xe * 1.1) * np.sin(Ye * .9)], -1).reshape(-1, 3), ecume=(.5 * np.exp(-(Ye - 7.5) / .5)).ravel(), clair=.35 + 0 * Xe.ravel(), prof=np.stack([Xe, Ye, 0 * Xe], -1).reshape(-1, 3))
    G, D_ = -1.13, 1.13
    A, B = Tranche(G), Tranche(D_, nom="tr2")
    so = roche("socle", ((.52, .32, .17), (.74, .50, .28), (.30, .17, .09)), 1.4, strates=.7)
    for q in (G, D_):
        boite((q, 0, .14), (1.95, 1.7, .34), so, biseau=.05)
    # l'échelle de marée, rouge et blanche
    ec1, ec2 = uni("ech_r", (.88, .03, .03), .4), uni("ech_b", (.96, .95, .92), .4)
    for i in range(15):
        boite((0, -.72, .15 + i * .30), (.13, .10, .30), (ec1, ec2)[i % 2])
    boite((0, -.72, 4.67), (.20, .16, .07), ec1, biseau=.02)
    b, l = toi(), Lion()
    ba, bb = barque(), barque((.98, .62, .10), (.10, .30, .55), "barque2")
    L = LunePerso(nl=110)
    L.brille(.45)
    ps = []                                                                    # poissons collés à la vitre
    for i, (q, yy, c_) in enumerate(((G, 1.0, (1, .45, .05)), (G, 1.9, (1, .75, .10)), (D_, .9, (1, .30, .20)), (D_, 1.5, (1, .60, .08)))):
        m = uni(f"poi{i}", c_, .4, emission=.15)
        f = fusion([fuseau([(-.13, 0, 0), (0, 0, .01), (.15, 0, 0)], [.02, .035, .02], [.035, .075, .03], m, haut=(0, 0, 1)), maillage("qu", [(-.13, 0, 0), (-.24, 0, .08), (-.21, 0, 0), (-.24, 0, -.08)], [(0, 1, 2, 3)], m), sphere((.09, -.03, .02), .016, uni("op", (.01, .01, .01), .2), s=10)], "poisson")
        ps.append((f, q, yy, i))
    ga, gb = brille("rep_a", (1, .80, .12), 2.0), brille("rep_b", (1, .25, .15), 2.0)
    re = [boite((G if i < 2 else D_, -.80, 0), (1.86, .03, .035), ga if i < 2 else gb) for i in range(4)]
    Gt = Points("gouttes", 90, uni("goutte_m", (.90, .98, 1), .2, emission=.3))
    gk = np.random.default_rng(2).random((90, 3))
    c = Camera(30)
    HA = lambda t: 2.35 - 1.55 * math.cos(6.2832 * (t + .10) / 1.62)
    HB = lambda t: 2.35 - .52 * math.cos(6.2832 * (t + .10) / 1.62)

    def image(t):
        za, zb = HA(t), HB(t)
        A.pose(za, t), B.pose(zb, t + 2)
        va = (HA(t + .03) - HA(t - .03)) / .06
        ba.matrix_world = mat4((G, -.10, za - .05), rot(0, 5 * math.sin(t * 5), 0), 1.05)
        bb.matrix_world = mat4((D_, -.10, zb - .05), rot(0, 2 * math.sin(t * 4), 0), 1.05)
        u = max(-1, min(1, va / 6))
        p = V(G, -.06, za + .28 + .10 * max(0, -u))
        b.pose(p, rot(0, 5 * math.sin(t * 5), 180), 1.30, mele(ASSIS_B, ((-.38, .05, .46), (.38, .05, .46), (-.09, .28, -.06), (.09, .28, -.06)), .5 + .5 * abs(u)), bouche=.45 + .5 * abs(u), yeux=1.15 + .3 * abs(u), regard=(.3, .8 * u), sourcil=.8, tete=(-10 * u, 0, 0))
        pl = V(D_, -.06, zb + .28)
        g = SS(t, sans_, sans_ + .25)
        l.pose(pl, rot(0, 2 * math.sin(t * 4), 180), 1.36, mele(ASSIS_B, ((-.14, .16, .12), (.14, .16, .12), (-.09, .28, -.06), (.09, .28, -.06)), 1.0), bouche=.05 + .1 * g, yeux=.95 - .45 * g, regard=(-.8 * (1 - g) + .1 * g, .3), sourcil=.1 - .2 * g, tete=(4 * g, 8 * g, 14 * (1 - g)), t=t, queue=.5)
        for f, q, yy, i in ps:
            a = math.sin(t * 1.7 + i * 1.6)
            f.matrix_world = mat4((q + .5 * a, -.80, min(yy, (za if i < 2 else zb) - .35) + .05 * math.sin(t * 4 + i)), rot(0, 0, 0 if math.cos(t * 1.7 + i * 1.6) > 0 else 180) , .95)
        for o, z in zip(re, (.80, 3.90, 1.83, 2.87)):
            o.location.z = z
        ag = (gk[:, 0] + t * 1.4) % 1
        Gt.pose(np.stack([G + (gk[:, 1] - .5) * 1.9, -.80 - .2 * ag, za + .15 * ag + .5 * ag * max(0, u) - 1.6 * ag ** 2], 1), (.014 + .022 * gk[:, 2]) * (1 - ag) * min(1, abs(u) * 1.5))
        L.pose((-1.35, 3.2, 7.25 + .10 * math.sin(t * 3)), rot(-8, 0, 14), .72, regard=(.5, -.9), bouche=.5, effort=0)
        q = t / d
        c.pose((.5 - 1.0 * q, -10.4 + .5 * q, 3.3), (0, 0, 2.15), focale=30)
        return dict(avec=(G, -.8, 4.3), sans=(D_, -.8, 4.3))
    return image


# ------------------------------------------------------------------ 4, 5 : le Mont-Saint-Michel
def mont_modele():
    """Le Mont : rocher, remparts, maisons serrées, abbaye et flèche dorée. Rayon 1,6 ; 3,6 de haut."""
    r = np.random.default_rng(8)
    pi_, pc = beton("granit", (.66, .56, .44), 3.0), beton("granit_c", (.80, .71, .58), 3.0)
    to = uni("ardoise", (.13, .19, .30), .5)
    L = []
    n = 90
    a, k = np.meshgrid(np.linspace(0, 2 * np.pi, n), np.linspace(0, 1, 34))
    R = 1.55 * (1 - k ** 1.15 * .72)
    R = R * (1 + .16 * (fbm(np.cos(a) * 2 + 5, np.sin(a) * 2 + k * 3, 4, 4) - .5))
    Z = 1.35 * k ** 1.05 + .10 * (fbm(np.cos(a) * 4, np.sin(a) * 4 + k * 5, 4, 7) - .5)
    L.append(maillage("rocher", np.stack([R * np.cos(a), R * np.sin(a), Z - .06], -1).reshape(-1, 3), grille(n, 34), roche("granit_r", ((.40, .33, .26), (.60, .51, .40), (.20, .17, .15)), 2.2)))
    L.append(revolution([(0, 1.28), (.46, 1.28)], pi_, cotes=40))
    # remparts et tours
    q = np.linspace(-math.pi * 1.12, math.pi * .12, 60)
    w = lambda z: np.stack([1.60 * np.cos(q), 1.52 * np.sin(q), 0 * q + z], 1)
    co = np.concatenate([w(-.1), w(.34), w(.34) * [.95, .95, 1], w(-.1) * [.95, .95, 1]])
    L.append(maillage("rempart", co, grille(60, 4), pc, lisse=False))
    for i, v in enumerate(np.linspace(-math.pi * 1.10, math.pi * .10, 7)):
        x, y = 1.58 * math.cos(v), 1.50 * math.sin(v)
        t = revolution([(0, -.1), (.155, -.1), (.145, .44), (.165, .45), (.165, .52), (0, .52)], pc, cotes=20)
        t.location = (x, y, 0)
        L.append(t)
        if i % 2 == 0:
            t = revolution([(.185, .50), (.0, .80)], to, cotes=20)
            t.location = (x, y, 0)
            L.append(t)
    for v in np.linspace(-math.pi * 1.1, math.pi * .1, 62):                    # créneaux
        L.append(boite((1.56 * math.cos(v), 1.48 * math.sin(v), .375), (.055, .055, .07), pc))
    # maisons en gradins
    mu = [uni(f"mur{i}", c_, .8) for i, c_ in enumerate(((.92, .80, .62), (.80, .62, .45), (.96, .88, .74)))]
    fe = uni("fen_m", (.06, .09, .16), .15)
    for e, (ra, z, m_) in enumerate(((1.30, .26, 17), (1.10, .50, 15), (.90, .74, 11))):
        for v in np.linspace(-math.pi * 1.02, .05, m_):
            v += r.normal(0, .03)
            h, l_ = r.uniform(.20, .30), r.uniform(.15, .20)
            R_ = Matrix.Translation((ra * math.cos(v), ra * math.sin(v), z)) @ Matrix.Rotation(v + math.pi / 2, 4, "Z")
            c_ = [boite((0, 0, h / 2), (l_, .17, h), mu[r.integers(3)]), maillage("t", [(-l_ * .55, -.105, h), (l_ * .55, -.105, h), (l_ * .55, .105, h), (-l_ * .55, .105, h), (-l_ * .55, 0, h + .13), (l_ * .55, 0, h + .13)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4, 4), (1, 2, 5, 5)], to, lisse=False), boite((.03, -.088, h * .55), (.035, .01, .05), fe), boite((-.04, -.088, h * .55), (.035, .01, .05), fe), boite((l_ * .3, .02, h + .12), (.03, .03, .09), mu[1])]
            for o in c_:
                o.matrix_world = R_ @ o.matrix_world
                L.append(o)
    for v, ra, z in ((.35, 1.15, .45), (.6, 1.0, .6), (.9, 1.15, .4), (-3.35, 1.1, .5), (-3.6, .95, .7), (.15, .78, .95), (-3.25, .76, 1.0), (-1.0, .74, .98), (-2.0, .75, .98)):
        for j in range(3):
            o = sphere((ra * math.cos(v) + r.normal(0, .07), ra * math.sin(v) + r.normal(0, .07), z + r.uniform(0, .1)), r.uniform(.09, .15), uni("arbre_m", (.10, .30, .06), .8), s=12)
            L.append(o)
    # l'abbaye
    L += [boite((0, 0, 1.45), (.92, .66, .50), pi_, biseau=.01), boite((0, 0, 1.80), (.80, .30, .42), pc, biseau=.01), boite((-.05, 0, 1.80), (.26, .62, .40), pc, biseau=.01)]
    for x0, x1, yy, z, h in ((-.42, .42, .18, 2.0, .20),):
        L.append(maillage("nef", [(x0, -yy, z), (x1, -yy, z), (x1, yy, z), (x0, yy, z), (x0, 0, z + h), (x1, 0, z + h)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4, 4), (1, 2, 5, 5)], to, lisse=False))
    for i in range(8):                                                        # contreforts et fenêtres hautes
        x = -.42 + i * .12
        L += [boite((x, -.345, 1.42), (.035, .07, .52), pc, biseau=.006), revolution([(.022, 0), (0, .12)], pc, cotes=8)]
        L[-1].location = (x, -.35, 1.67)
        if i < 7:
            L += [boite((x + .06, -.332, 1.50), (.045, .012, .24), fe), boite((x + .06, -.152, 1.84), (.035, .012, .20), fe)]
    L += [boite((-.05, 0, 2.20), (.27, .27, .52), pc, biseau=.008), boite((-.05, 0, 2.47), (.31, .31, .04), pi_)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            o = revolution([(.028, 0), (.028, .08), (0, .24)], pc, cotes=8)
            o.location = (-.05 + sx * .135, sy * .135, 2.48)
            L.append(o)
        L.append(boite((-.05 + sx * .055, -.137, 2.24), (.045, .012, .26), uni("ouie", (.05, .05, .08), .8)))
    L += [maillage("fleche_m", [(-.17, -.12, 2.49), (.07, -.12, 2.49), (.07, .12, 2.49), (-.17, .12, 2.49), (-.05, 0, 3.55)], [(0, 1, 4, 4), (1, 2, 4, 4), (2, 3, 4, 4), (3, 0, 4, 4)], to, lisse=False)]
    L[-1].data.polygons.foreach_set("use_smooth", np.zeros(4, bool))
    o = metal("or_s", (1, .68, .12), .18)
    L += [fuseau([(-.05, 0, 3.52), (-.05, 0, 3.62), (-.05, 0, 3.70)], [.022, .030, .016], [.018, .022, .016], o, haut=(0, 1, 0), cotes=10, n=8), sphere((-.05, 0, 3.73), .020, o, s=10)]
    return fusion(L, "mont", lisse=False)


class Greve:
    """La baie : sable ridé, chenaux, eau dont le niveau descend, et le Mont."""

    def __init__(self, yk=9.0, km=2.55, n=300):
        from arret import mat_flots, nappe
        matin(.44, .5)
        u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))
        X, Y = u * (5.5 + 85 * v ** 1.6), -8 + 110 * v ** 1.7
        ch = np.abs(np.sin(Y * .42 + 1.9 * fbm(X * .18, Y * .18, 3, 5) * 2 + X * .10))
        H = .10 * (fbm(X * .7, Y * .7, 4, 3) - .5) - .17 * (1 - SS(ch, .02, .30)) * SS(Y, .8, 2.5)
        maillage("greve", np.stack([X, Y, H], -1).reshape(-1, 3), grille(n, n), mat_sable((-.16, .06), ((1.0, .70, .42), 110, .6)))
        self.X, self.Y, self.H, self.n = X, Y, H, n
        self.E = nappe(n, n, mat_flots("flots_g", (.006, .20, .36), (.05, .58, .62), lueur=.28, op="op"))
        self.M = mont_modele()
        self.M.matrix_world = mat4((.25, yk, -.05), rot(0, 0, 14), km)
        self.yk, self.km = yk, km
        from jupiter import mat_nuage, cumulus
        mn = mat_nuage("nuee_g", (1, .90, .80), (.86, .52, .46), em=.2)
        M = [cumulus(mn, 50 + i) for i in range(3)]
        r = np.random.default_rng(4)
        for i in range(9):
            o = M[i] if i < 3 else lier(bpy.data.objects.new("nu", M[i % 3].data))
            k = r.uniform(2.5, 4.5)
            o.scale, o.location = (k * 1.6, k, k * .9), (-40 + 10 * i + r.uniform(-3, 3), 60 + r.uniform(0, 14), r.uniform(10, 30))

    def eau(self, L, t, pied=None):
        X, Y, H = self.X, self.Y, self.H
        z = L + .028 * np.sin(X * 1.9 + t * 3.5) * np.sin(Y * 1.6 - t * 3)
        if pied is not None:
            z = np.where(Y < 6, np.maximum(z, L + pied(X, Y)), z)
        de = z - H
        q = np.hypot(X - .25, Y - self.yk) / self.km
        bo = np.exp(-np.maximum(de, 0) / .035) + .9 * np.exp(-((q - 1.72) / .07) ** 2)
        bouge(self.E, np.stack([X, Y, z], -1).reshape(-1, 3), ecume=(.55 * np.clip(bo, 0, 1)).ravel(), clair=np.clip(1 - de * .9, 0, 1).ravel(), op=np.clip(.35 + .6 * LI(de, 0, .35), 0, 1).ravel(), prof=np.stack([X, Y - t * 1.2, 0 * X], -1).reshape(-1, 3))


def bouee(c1=FRAMB, c2=(.97, .95, .92), nom="bouee"):
    """Bouée ronde rayée."""
    m = Mat(nom)
    q = m.n("SeparateXYZ", pos(m, 1, True), sortie=None).outputs
    m.fin(m.principe(m.melange(m.plage(m.math("SINE", m.math("MULTIPLY", m.math("ARCTAN2", q[1], q[0]), 6.0)), -.06, .06), c1, c2), .25, Coat_Weight=.6))
    return rond(.215, .075, m.m, 60, 18)


def mont(d):
    """Le Mont est une île… l'eau se retire, et ne reviendra plus."""
    G = Greve()
    b, l = toi(), Lion()
    bo, bl = bouee(), bouee((.02, .42, .60), (1, .80, .20), "bouee2")
    K = 1.5
    ba = barque()
    c = Camera(30)

    def image(t):
        k = SS(t, .35, 1.45)
        L = MIX(.44, -.105, k)
        G.eau(L, t)
        z = max(0, L - .0)
        f = min(1, z / .15)                                                   # il flotte, puis touche le sable
        p = V(-.95, .2, .392 * K + .05 * math.sin(t * 5) * f)
        v = SS(t, 1.0, 1.35)
        h = BACK(LI(t, 1.35, 1.6))
        R = rot(0, 0, 180 + 158 * (1 - v) + 14)
        b.pose(p, R, K, mele(((-.30, .10, .22), (.30, .10, .22), (-.08, 0, -.33), (.08, 0, -.33)), ((-.34, .14, .18), (.34, .14, .18), (-.08, 0, -.33), (.08, 0, -.33)), h), bouche=.12 + .1 * h, yeux=1.0, regard=(0, -.5 * v), sourcil=.7 * v, tete=(-3, 9 * h, 0))
        bo.matrix_world = mat4(p + V(0, 0, MIX(.20, .02, k)), rot(4 * math.sin(t * 4) * f, 5 * math.sin(t * 5) * f, 0), K * .98)
        q = V(1.0, .5, .392 * K * 1.1)
        l.pose(q, rot(0, 0, 180 - 158 * (1 - v) - 14), K * 1.1, mele("debout", ((-.20, .17, .20), (.20, .17, .20), (-.08, 0, -.33), (.08, 0, -.33)), 1.0), bouche=.15, yeux=.95, regard=(-.6, 0), sourcil=.4 * v, tete=(0, -8 * v, 0), t=t)
        bl.matrix_world = mat4(q + V(0, 0, MIX(.20, .02, k)), rot(0, 5 * math.sin(t * 5 + 1) * f, 0), K * 1.1)
        ba.matrix_world = mat4((-2.5, 4.6, max(L, .02) - .03), rot(0, 0, 30) @ rot(20 * SS(t, 1.15, 1.5), 3 * math.sin(t * 4) * f, 0), 1.3)
        u = t / d
        c.pose((-.5 + .9 * u, -7.9 + .5 * u, 2.5 - .3 * u), (.05, 0, 2.05), focale=30)
        return dict(mont=(.25, 8, 6))
    return image


def question(d):
    """Une petite vague vient quand même lui chatouiller les pieds."""
    G = Greve(13, 2.0)
    b, l = toi(), Lion()
    bo, bl = bouee(), bouee((.02, .42, .60), (1, .80, .20), "bouee2")
    K = 2.15
    Gt = Points("gouttes", 120, uni("goutte_m", (.90, .98, 1), .2, emission=.3))
    gk = np.random.default_rng(2).random((120, 4))
    c = Camera(30)

    def image(t):
        a = SS(t, 0, .42)
        yf = MIX(3.4, -2.0, a) + .25 * math.sin(t * 5)                         # la lame d'eau arrive de derrière
        H = lambda X, Y: np.where(Y > yf, .105 + .11 * np.exp(-((Y - yf - .25) / .22) ** 2) * (1 - .6 * a), -9) + .02 * np.sin(X * 4 + t * 7)
        G.eau(-.10, t, H)
        s = SS(t, .18, .34)
        v = SS(t, .55, .78)
        sa = .22 * math.sin(3.1416 * LI(t, .22, .50))
        p = V(-.42, 0, .392 * K + sa)
        b.pose(p, rot(0, 0, 180 + 8), K, mele(((-.24, .12, .16), (.24, .12, .16), (-.08, 0, -.33), (.08, 0, -.33)), ((-.38, .06, .34), (.38, .06, .34), (-.16, .10, -.24 if sa > .05 else -.33), (.14, .0, -.26 if sa > .05 else -.33)), s * (1 - .55 * v)), bouche=.15 + .55 * s - .25 * v, yeux=1.0 + .35 * s, regard=(.1, -1.0 * s * (1 - v) + .05), sourcil=.1 + .8 * s, tete=(22 * s * (1 - v), 10 * v, 0))
        bo.matrix_world = mat4(p + V(0, 0, .06 + .4 * sa), rot(0, 6 * math.sin(t * 9) * s, 0), K * .98)
        q = V(1.02, 1.1, .392 * K)
        l.pose(q, rot(0, 0, 180 - 18), K, ((-.20, .17, .20), (.20, .17, .20), (-.08, 0, -.33), (.08, 0, -.33)), bouche=.25, yeux=1.15, regard=(-.5, -.8 * (1 - v) + .2), sourcil=.5, tete=(14 * s * (1 - v), 0, 8), t=t)
        bl.matrix_world = mat4(q + V(0, 0, .06), rot(), K)
        ag = LI(t, .25, .25 + .6) * (.6 + .4 * gk[:, 0])
        w = gk[:, 1] * 6.28
        Gt.pose(np.stack([-.42 + np.cos(w) * (.25 + 1.3 * ag * gk[:, 2]), np.sin(w) * (.2 + .9 * ag * gk[:, 2]) - .2, .15 + 3.4 * ag * gk[:, 3] - 4.0 * ag ** 2], 1), (.016 + .03 * gk[:, 2]) * (t > .25) * (1 - LI(t, .6, .9)))
        u = t / d
        c.pose((.25 - .2 * u, -5.6 + .35 * u, 1.55), (.14, 0, 1.33), focale=30)
        return dict(toi=tuple(p + V(0, 0, 1.45)))
    return image


# ------------------------------------------------------------------ 11 : clic, elle est revenue
def retour(d, clic=.52):
    """Encerclé, couverts levés… tu rallumes : les lions font semblant de rien."""
    nuit_savane(.48)
    S = Savane()
    L = LunePerso(visage=False, nl=190)
    RL = 7.0
    cl = V(.2, 20, 11.6)
    h1 = halo(RL * .97, RL * 1.9, (.62, .74, 1.0), 1.1, .85)
    h1.rotation_euler, h1.location = (math.radians(82), 0, 0), cl + V(0, .6, 0)
    ls, lf = soleil((-.25, -.72, -.55), 1, (.46, .62, 1.0), .04), soleil((.45, .75, -.50), 1, (.62, .74, 1.0), .05)
    b = toi()
    K = 1.85
    Ls = [Lion(f"l{i}", crin=c_) for i, c_ in enumerate((BRUN, (.16, .035, .015), (.42, .14, .02)))]
    co = [couvert("fourchette"), couvert("couteau"), couvert("fourchette"), couvert("fourchette"), couvert("couteau")]
    bg, flam = bougie()
    lb = lampe((0, 0, 0), 1, (1, .52, .18), .12)
    Co = Cordon()
    nz = [sphere((0, 0, 0), .05, brille("note_s", (1, .85, .30), 2.5), s=14) for _ in range(3)]
    nq = [boite((0, 0, 0), (.016, .016, .22), nz[0].data.materials[0]) for _ in range(3)]
    c = Camera(30)
    PL = ((-1.15, .55, 1.06, 24), (1.18, .40, 1.12, -24), (.25, 1.75, 1.2, 0))

    def image(t):
        on = t >= clic
        e = t - clic
        k = BACK(LI(e, 0, .22)) if on else 0
        L.pose(cl, rot(0, 0, 12), RL * max(k, .001))
        L.brille(.62 + 1.2 * math.exp(-9 * max(0, e)))
        L.o.hide_render = h1.hide_render = not on
        h1.scale = (max(k, .001),) * 3
        ls.data.energy, lf.data.energy = (3.6 * min(1, k), 2.5) if on else (.5, .35)
        ti = SS(t, clic - .20, clic) * (1 - SS(t, clic + .1, clic + .4))
        v = SS(t, clic + .15, clic + .5)
        p = V(0, -.35, .392 * K - .15 * ti)
        R = rot(0, 2 * math.sin(t * 40) * (not on), 180 - 6)
        m = V(.19, .14, .60 - .17 * ti)
        b.pose(p, R, K, (MIX(V(-.16, .20, .33), V(-.24, .05, .05), v), m, (-.08, .02, -.33 + .07 * ti), (.08, .02, -.33 + .07 * ti)), bouche=.75 * (1 - v) + .30 * v, yeux=1.35 - .7 * v * (t > clic + .35), regard=(.9 * math.sin(t * 16) * (not on), .3 * (not on)), sourcil=1.0 - 1.2 * v, tete=(-6 * ti, 0, 0))
        mm = main_monde(b, p, R, K, m) + V(0, -.05, 0)
        Co.pose(cl + V(-.3, -RL * .94, -1.9), mm, .20, 0, t, (.075 - .050 * np.linspace(0, 1, 40)))
        g = BACK(LI(t, clic + .10, clic + .42))                                 # ils cachent tout dans leur dos
        M = []
        for i, (l, (x, y, kk, a)) in enumerate(zip(Ls, PL)):
            av = -.10 * SS(t, 0, clic) * (1 - g)
            q = V(x * (1 + .10 * g), y + av, .392 * K * kk)
            Q = rot(-9 * (1 - g), 0, 180 + a * (1 - 1.6 * g))
            G1, G2 = MIX(V(-.27, .14, .46 + .02 * math.sin(t * 9 + i)), V(-.15, -.20, .05), g), MIX(V(.27, .14, .46 - .02 * math.sin(t * 9 + i)), V(.15, -.20, .05), g)
            si = i == 1
            l.pose(q, Q, K * kk, (G1, G2, (-.08, 0, -.33), (.08, 0, -.33)), bouche=.85 * (1 - g) + (.28 if si else .02) * g, langue=(1 - g) * (.9 if i != 1 else .3), yeux=1.0 + .1 * g, regard=(MIX(-.6 * np.sign(x), (.9, .9, -.9)[i], g), .85 * g), sourcil=-.8 + 1.6 * g, tete=(5 - 13 * g, 0, (18, -20, 14)[i] * g), t=t)
            M += [main_monde(l, q, Q, K * kk, G1), main_monde(l, q, Q, K * kk, G2)]
        for o, j, a in zip(co, (0, 1, 2, 4, 5), (-14, 12, -12, -12, 10)):
            o.matrix_world = mat4(M[j] + V(0, -.10 + .25 * g, 0), rot(0, a, 0), 2.0)
        bg.matrix_world = mat4(M[3] + V(0, -.14 + .3 * g, .03), rot(), 1.6)
        lb.location = M[3] + V(-.1, -.3, .55)
        lb.data.energy = 60 * flam(t) * (1 - g)
        for i, (o, w) in enumerate(zip(nz, nq)):                              # il sifflote
            f = (t - clic - .45 - .28 * i) / .8
            s_ = float(np.clip(f * 6, 0, 1) * (f < 1)) + .001
            z = V(1.05 + .22 * math.sin(f * 7 + i), -.55, 2.05 + .9 * f)
            o.matrix_world = mat4(z, rot(0, 20, 0), s_) @ Matrix.Diagonal((1.25, .5, .9, 1))
            w.matrix_world = mat4(z + V(.055, 0, .11) * s_, rot(), s_)
        z = SS(t, 0, d)
        c.pose((.35 - .3 * z, -6.1 - .25 * z, 1.15), (.04, 0, 1.78), focale=30, roulis=.03 * math.exp(-9 * max(0, e)) * math.sin(max(0, e) * 40))
        return dict(lune=tuple(cl), siffle=(1.1, -.5, 2.7))
    return image


# ------------------------------------------------------------------ l'espace
def espace_(expo=.5, haut=(.012, .03, .20), bas=(.05, .15, .50), voile=(.24, .08, .46), cote=1, etoiles=1.15):
    rendu(expo)
    Cosmos(haut=haut, bas=bas, voile=voile, force=.5, etoiles=etoiles)
    soleil((-.50 * cote, .62, -.55), 4.2, (1, .94, .84), .02)
    soleil((.8 * cote, .35, .15), 1.2, (.45, .62, 1.0), .3)


def gant_(mat, nom="gant"):
    """Main de dessin animé : paume à l'origine, doigts vers +z, pouce vers +x."""
    return fusion([sphere((0, 0, 0), .125, mat, s=28), fuseau([(.07, 0, .03), (.17, -.02, .09)], [.050, .040], [.050, .040], mat, n=10, cotes=14, haut=(0, 1, 0)), *[fuseau([(x, 0, .05), (x * 1.35, -.01, .22)], [.046, .040], [.046, .040], mat, n=10, cotes=14, haut=(0, 1, 0)) for x in (-.075, 0, .075)]], nom)


class SoleilPerso:
    """Le Soleil : boule en fusion, rayons en cônes, visage, lunettes noires."""

    def __init__(self, nom="sol", lunettes_=True):
        m = Mat(nom)
        p = pos(m, 1, True)
        b = m.bruit(p, 2.2, 6, .62, .6)
        f = m.n("LayerWeight", .4, sortie=1)
        c = m.rampe(b, (.28, (.95, .22, .01)), (.5, (1, .48, .03)), (.72, (1, .78, .20)))
        m.fin(m.n("Emission", m.melange(m.math("MULTIPLY", f, .7), c, (1, .30, .01)), 1.15))
        self.e = famille(nom, [sphere((0, 0, 0), 1, m.m, s=72)])
        ra = brille(nom + "_ray", (1, .55, .05), 1.15)
        L = []
        for i in range(16):
            a = i / 16 * 6.2832
            o = fuseau([(1.10 * math.cos(a), .15, 1.10 * math.sin(a)), ((1.48 if i % 2 else 1.34) * math.cos(a), .15, (1.48 if i % 2 else 1.34) * math.sin(a))], [.115, .018], [.07, .018], ra, haut=(0, 1, 0), cotes=14, n=10)
            L.append(o)
        self.r = famille(nom + "_r", L)
        self.h = halo(.98, 2.6, (1, .50, .10), 1.3, .55)
        self.v = Visage(nom + "_v")
        self.lu = None
        if lunettes_:
            n = uni("sol_lun", (.012, .012, .02), .05, Coat_Weight=1)
            self.lu = fusion([fuseau([(s_ * .10, -1.10, .20), (s_ * .34, -1.13, .17), (s_ * .60, -1.02, .20)], [.03, .05, .04], [.13, .21, .15], n, haut=(0, 0, 1), cotes=20, n=16) for s_ in (-1, 1)] + [tube([(-.62, -1.0, .30), (-.3, -1.16, .34), (0, -1.16, .30), (.3, -1.16, .34), (.62, -1.0, .30)], .035, n)], "lun_s")

    def pose(self, p, k, t, R=None, regard=(0, 0), bouche=.6, leve=0.0):
        M = mat4(p, R, k)
        self.e.matrix_world = M
        self.r.matrix_world = M @ rot(0, 14 * t * 3, 0).to_4x4()
        self.h.matrix_world = M @ mat4((0, .3, 0), rot(90, 0, 0), 1 + .03 * math.sin(t * 9))
        self.v.pose(M, regard, 0, bouche)
        if self.lu:
            self.lu.matrix_world = M @ mat4((0, 0, .34 * leve), rot(-10 * leve, 0, 0))


class Bosse:
    """L'océan qui se bombe vers un astre (et à l'opposé) : axe z du repère vers l'astre."""

    def __init__(self, r, nl=130):
        from arret import Coque
        self.c = Coque(r, nl)
        self.r = r

    def pose(self, p, dir_, A, t, op=1.0, B=None, ecume=.35):
        c = self.c
        co = np.cos(c.H)
        ra = self.r * (1.008 + np.where(co > 0, A, A * .8 if B is None else B) * np.abs(co) ** 3.2) * (1 + .008 * np.sin(c.P * 7 + t * 5) * np.sin(c.H) ** 2)
        bouge(c.o, (c.D * ra[..., None]).reshape(-1, 3), op=np.full(c.P.size, float(op)), ecume=(ecume * np.abs(co) ** 2).ravel(), prof=np.stack([np.cos(c.P), np.sin(c.P), np.abs(co) * 3 - t], -1).reshape(-1, 3))
        q = Vector([float(x) for x in dir_]).to_track_quat("Z", "Y").to_matrix().to_4x4()
        c.o.matrix_world = Matrix.Translation(Vector([float(x) for x in p])) @ q


# ------------------------------------------------------------------ 6 : le Soleil tire un peu l'océan
def soleil_(d):
    espace_(.5, haut=(.02, .05, .26), bas=(.30, .07, .22), voile=(.50, .16, .10), cote=-1)
    r = 1.38
    g = Globe(r, nl=170)
    B = Bosse(r)
    So = SoleilPerso()
    mb, ga = brille("bras_s", (1, .45, .03), 1.1), uni("gant_s", (.98, .98, .97), .5)
    bras = [souple(24, .085, mb, 12) for _ in range(2)]
    gs = [gant_(ga, f"gs{i}") for i in range(2)]
    ba = barque()
    lampe((2.2, .5, 3.2), 420, (1, .62, .25), 1.0)
    c = Camera(30)
    pT, pS = V(-.62, 0, -.10), V(.95, 1.0, 3.62)

    def image(t):
        di = pS - pT
        di[1] *= .3
        di /= np.linalg.norm(di)
        k = BACK(LI(t, .28, .62))
        A = .30 * k + .03 * math.sin(t * 11) * k
        g.pose(pT, 25, -20 + 40 * t, 0)
        B.pose(pT, di, A, t, op=SS(t, .05, .3))
        tip = pT + di * r * (1.01 + A)
        pq = pS + V(0, 0, .05 * math.sin(t * 8))
        So.pose(pq, 1.18, t, rot(0, 6 * math.sin(t * 5), -14), regard=(-.5, -.8), bouche=.55 + .3 * k, leve=0)
        m1 = MIX(tip + di * .9 + V(.3, -.3, 0), tip + di * .10 + V(.02, -.30, .0), SS(t, .05, .28))          # il pince la bosse et tire
        m2 = pq + V(-1.75, -.5, .35 + .22 * math.sin(t * 15))
        u = np.linspace(0, 1, 24)[:, None]
        for i, (e, m, c_) in enumerate(((pq + V(-.35, -.75, -.95), m1, V(.45, -.3, .1)), (pq + V(-1.05, -.4, -.25), m2, V(-.35, -.2, -.45)))):
            co = (e + m) / 2 + c_
            bras[i]((1 - u) ** 2 * e + 2 * u * (1 - u) * co + u ** 2 * m)
        q = Vector([float(x) for x in -di]).to_track_quat("Z", "Y").to_matrix()
        gs[0].matrix_world = mat4(m1, q, 1.75)
        gs[1].matrix_world = mat4(m2, rot(0, -12 + 22 * math.sin(t * 15), 180), 1.75)
        la = Vector([float(x) for x in di]).cross(Vector((0, -1, 0)))
        db = Vector([float(x) for x in di]) * .80 - la.normalized() * .55 + Vector((0, -.25, 0))
        db.normalize()
        ba.matrix_world = Matrix.Translation(Vector([float(x) for x in pT]) + db * r * (1.02 + A * .45)) @ db.to_track_quat("Z", "Y").to_matrix().to_4x4() @ rot(0, 8 * math.sin(t * 9), 90).to_4x4() @ Matrix.Diagonal((.42, .42, .42, 1))
        z = t / d
        c.pose((.3 - .4 * z, -10.6 + .5 * z, 1.9), (.0, 0, 1.55), focale=30)
        return dict(bosse=tuple(tip), soleil=tuple(pS))
    return image


# ------------------------------------------------------------------ 7 : un dîner qui penche
def table_ronde(r=.42, h=.44):
    m = Mat("nappe_v")
    x = m.n("SeparateXYZ", pos(m, 1, True), sortie=None).outputs
    f = m.math("ADD", m.plage(m.math("SINE", m.math("MULTIPLY", x[0], 42.0)), -.1, .1), m.plage(m.math("SINE", m.math("MULTIPLY", x[1], 42.0)), -.1, .1))
    m.fin(m.principe(m.melange(m.math("MULTIPLY", f, .5), (.97, .96, .93), (.85, .02, .03)), .85))
    a, k = np.meshgrid(np.linspace(0, 2 * np.pi, 97), np.linspace(0, 1, 10))
    R = r * (1 + .02 + .10 * k * np.sin(a * 9) * k)
    jupe = maillage("jupe", np.stack([R * np.cos(a), R * np.sin(a), h - .26 * k], -1).reshape(-1, 3), grille(97, 10), m.m)
    fa = uni("assiette_", (.97, .97, .96), .2, Coat_Weight=.5)
    L = [revolution([(0, h + .002), (r * 1.02, h + .002), (r * 1.02, h - .02)], m.m, cotes=64), jupe, tube([(0, 0, 0), (0, 0, h)], .035, uni("pied_t", (.35, .16, .06), .5)), revolution([(0, 0), (.2, 0), (.03, .05), (0, .05)], uni("pied_t", (.35, .16, .06), .5), cotes=24)]
    for s in (-1, 1):
        o = revolution([(0, h + .010), (.08, h + .010), (.125, h + .030), (.12, h + .034), (.075, h + .018), (0, h + .018)], fa, cotes=36)
        o.location = (s * .22, -.14, 0)
        L.append(o)
    return fusion(L, "table_r")


def tabouret():
    b, c = bois("bois_ta", (.50, .26, .10), (.30, .12, .04), 5), uni("coussin_ta", (.02, .48, .58), .8)
    return fusion([revolution([(0, .20), (.15, .20), (.155, .235), (.13, .25), (0, .25)], c, cotes=32)] + [tube([(.09 * math.cos(a), .09 * math.sin(a), .20), (.15 * math.cos(a), .15 * math.sin(a), 0)], .016, b, cotes=8) for a in (.7, 2.3, 3.9, 5.5)], "tabouret")


def danger(d):
    """Tu surveilles le lion… mais c'est toute la planète qui penche."""
    espace_(.5, haut=(.03, .012, .16), bas=(.12, .07, .44), voile=(.40, .10, .34), cote=-1)
    r = 3.0
    g = Globe(r, nl=220)
    b, l = toi(), Lion()
    K = 1.25
    ta, tb = table_ronde(), [tabouret() for _ in range(2)]
    tb[1].data = tb[0].data
    bg, flam = bougie()
    lb = lampe((0, 0, 0), 1, (1, .55, .2), .1)
    f1, f2 = couvert("fourchette"), couvert("couteau")
    r_ = np.random.default_rng(7)
    n = 34
    an, yy = r_.uniform(-1.4, 1.4, n), r_.uniform(-1.6, 1.8, n)
    ok = (np.abs(an) > .36) | (yy > .9)
    an, yy = an[ok], yy[ok]
    ar = Copies(T.arbre(), len(an), "arbres", True)
    am, ym = np.array([-.55, .50, .80, -.95, .15]), np.array([.5, .9, -.2, -.3, 1.6])
    ma = Copies(T.maison(), 5, "maisons", False)
    c = Camera(30)
    C0 = V(0, 0, -r)

    def image(t):
        w = -30 * SS(t, .30, 1.35) + 5 * math.sin(max(0, t - 1.2) * 5) * SS(t, 1.2, 1.5)
        Q = rot(0, w, 0)
        M = Matrix.Translation(Vector(C0)) @ Q.to_4x4() @ Matrix.Translation(Vector(-C0))
        g.pose(C0, 46, 4, 0, R=Q)
        f = lambda p: np.array(M @ Vector([float(x) for x in p]))
        ta.matrix_world = M @ mat4((0, 0, -.01), rot(), K)
        for i, s_ in enumerate((-1, 1)):
            tb[i].matrix_world = M @ mat4((s_ * .80, .12, -.10), rot(0, s_ * 8, 0), K)
        bg.matrix_world = M @ mat4((0, .02, .45 * K), rot(), 1.15)
        lb.location = f((0, -.12, .45 * K + .42))
        lb.data.energy = 26 * flam(t)
        v = SS(t, 1.45, 1.7)
        asb = lambda a, e: (a, e, (-.09, .24, -.20), (.09, .24, -.20))
        p = (-.80, .12, .36 * K - .02)
        b.pose(f(p), Q @ rot(0, 0, 180 + 50), K, asb((-.15, .20, .12), (.15, .20, .12)), bouche=.10 + .06 * math.sin(t * 20), yeux=1.2, regard=(.95, -.05), sourcil=.9, tete=(0, 0, 14 + 1.5 * math.sin(t * 40)))
        q = (.80, .12, .36 * K)
        G1, G2 = V(-.20, .20, .28 + .03 * math.sin(t * 8)), V(.20, .22, .26 - .03 * math.sin(t * 8))
        RL_ = Q @ rot(0, 0, 180 - 50)
        l.pose(f(q), RL_, K * 1.06, asb(G1, G2), bouche=.5, langue=.9 * SS(t, .1, .3) * (1 - SS(t, .8, 1.0)), yeux=.8, regard=(-.95, 0), sourcil=-.4, tete=(0, 0, -12), t=t)
        for o, G, a in ((f1, G1, -10), (f2, G2, 10)):
            o.matrix_world = mat4(main_monde(l, f(q), RL_, K * 1.06, G) + V(0, -.05, 0), Q @ rot(0, a, 0), 1.2)
        W = math.radians(w)
        ar.pose(np.array([f(sur(a, r, y)[0]) for a, y in zip(an, yy)]), np.tile([0, 1.0, 0], (len(an), 1)), an + W, .75)
        ma.pose(np.array([f(sur(a, r, y)[0]) for a, y in zip(am, ym)]), np.tile([0, 1.0, 0], (5, 1)), am + W, 1.25)
        z = SS(t, .25, 1.25)
        c.pose(MIX(V(.15, -4.6, 1.15), V(0, -11.4, .1), z), MIX(V(0, 0, .62), V(-.45, 0, -1.25), z), focale=30)
        return dict(toi=tuple(f(p) + V(0, 0, .9)), terre=(0, 0, -r))
    return image


# ------------------------------------------------------------------ 8, 9 : la toupie
class TerreToupie:
    def __init__(self, r=1.3, pointe=True, haut_=.95):
        self.r = r
        self.g = Globe(r, nl=190)
        o = metal("or_axe", (1.0, .66, .16), .18)
        L = [tube([(0, 0, r * .9), (0, 0, r + haut_)], .055, o, cotes=18), sphere((0, 0, r + haut_ + .07), .125, uni("pommeau", FRAMB, .25, Coat_Weight=.6), s=28), revolution([(0, r * .985), (.20, r * .985), (.16, r * 1.05), (.06, r * 1.09), (0, r * 1.09)], o, cotes=32)]
        if pointe:
            L.append(revolution([(0, -r - .52), (.03, -r - .48), (.10, -r - .22), (.26, -r * .975), (0, -r * .97)], o, cotes=36))
        else:
            L += [tube([(0, 0, -r * .9), (0, 0, -r - .55)], .055, o, cotes=18), sphere((0, 0, -r - .6), .10, o, s=20)]
        self.a = fusion(L, "axe_t")
        self.h = r + haut_ + .07

    def pose(self, p, A, tour):
        """p : centre ; A : rotation d'inclinaison ; tour : degrés."""
        self.g.pose(p, 90, 0, 0, R=A @ rot(0, 0, tour))
        self.a.matrix_world = mat4(p, A)
        return lambda z, x=0, y=0: np.array(p) + np.array(A @ Vector((x, y, z)))


def toupie(d, prend=2.42):
    """La Terre, une toupie penchée sur une table ; elle vacille, la Lune attrape l'axe."""
    espace_(.5, haut=(.02, .02, .20), bas=(.10, .09, .48), voile=(.34, .10, .42), cote=-1)
    o = revolution([(0, 0), (3.1, 0), (3.2, -.05), (3.2, -.22), (3.1, -.28), (0, -.28)], bois("table_b", (.62, .32, .11), (.38, .16, .05), .7), cotes=90)
    TT = TerreToupie(1.28)
    h0 = TT.r + .52
    L = LunePerso(membres=True, nl=120)
    L.brille(.30)
    b, l = toi(), Lion()
    K = 1.05
    re = tube([(0, 0, .02), (0, 0, 4.3)], .016, brille("ref_v", (1, 1, 1), 1.6, "op"), cotes=8)
    re.data.attributes.new("op", "FLOAT", "POINT")
    Fi = [rond(1.62 + .12 * i, .012, brille("filet", (.75, .92, 1), 1.3, "op"), 90, 6) for i in range(3)]
    for f in Fi:
        f.data.attributes.new("op", "FLOAT", "POINT")
    c = Camera(30)

    def image(t):
        va = SS(t, 1.30, 2.1) * (1 - SS(t, prend, prend + .25))
        ph = 30 + 95 * t if t < prend else 30 + 95 * prend + 10 * (t - prend)
        i_ = 23 + 15 * va * (.6 + .4 * math.sin(t * 13))
        A = rot(0, 0, ph) @ rot(0, 0, 0)
        # inclinaison vers la droite, avec une petite ronde
        px, py = i_ + 7 * va * math.sin(t * 11), (5 + 16 * va) * math.sin(t * 6.5)
        A = rot(py, px, 0)
        pc = np.array(A @ Vector((0, 0, h0)))
        W = TT.pose(pc, A, 900 * t)
        bouge(re, op=np.full(len(re.data.vertices), .85 * SS(t, .65, .85) * (1 - SS(t, 1.5, 1.7))))
        for i, f in enumerate(Fi):
            f.matrix_world = mat4(pc + np.array(A @ Vector((0, 0, -.5 + .5 * i))), A, 1 + .02 * math.sin(t * 20 + i))
            bouge(f, op=np.full(len(f.data.vertices), .35))
        pom = W(TT.h)
        # la Lune arrive par la droite, main tendue
        a = BACK(LI(t, prend - .62, prend - .05))
        cible = pom + V(.45, .25, .95)
        pl = MIX(V(4.6, .5, 6.0), cible, a)
        R = rot(0, 6 * math.sin(t * 6), 14)
        kl = .62
        loc = lambda q: np.array((mat4(pl, R, kl)).inverted() @ Vector([float(x) for x in q]))
        mg = MIX(V(-1.35, -.35, -.9), loc(pom + V(0, -.10, .10)), SS(t, prend - .22, prend))
        L.pose(pl, R, kl, regard=(-.7, -.8), effort=.75 * SS(t, prend - .2, prend), bouche=.35, mains=(mg, V(1.45, -.3, .2 + .2 * math.sin(t * 9))), pieds=(V(-.45, -.1, -1.62 + .1 * math.sin(t * 9), 10 * math.sin(t * 9)), V(.45, .15, -1.60 - .1 * math.sin(t * 9), -10 * math.sin(t * 9))))
        p = V(-1.62, -1.05, .392 * K)
        peur = va
        b.pose(p + V(0, 0, .10 * abs(math.sin(t * 9)) * (1 - peur) * (t < 1.4)), rot(0, 0, 180 + 24), K, mele(mele("victoire", "debout", .5 - .5 * math.sin(t * 9)) if t < 1.4 else "victoire", "joues", peur), bouche=.6 + .3 * peur, yeux=1.1 + .3 * peur, regard=(.6, .8), sourcil=.3 + .6 * peur, tete=(-16, 0, 16))
        l.pose(V(1.60, -1.15, .392 * K * 1.08), rot(0, 0, 180 - 24), K * 1.08, mele("debout", "joues", max(.0, peur)), bouche=.3 + .5 * peur, yeux=1.05 + .2 * peur, regard=(-.6, .8), sourcil=.3 + .5 * peur, tete=(-16, 0, -16), t=t)
        u = t / d
        c.pose((.35 - .5 * u, -10.8 + .4 * u, 3.1), (.10, 0, 2.15), focale=30, tremble=.25 * va, t=t)
        return dict(axe=tuple(pom), haut=(0, 0, 4.3), terre=tuple(pc))
    return image


def bascule(d, lache=.52):
    """La Lune disparaît ; l'axe se couche, page de calendrier après page de calendrier."""
    espace_(.5, haut=(.10, .015, .16), bas=(.34, .05, .30), voile=(.46, .16, .12), cote=-1)
    TT = TerreToupie(1.38, pointe=False, haut_=1.75)
    L = LunePerso(membres=True, nl=110)
    L.brille(.30)
    b, l = toi(), Lion()
    K = .98
    F = Fumee(60, (1, .95, .82), .6, .6, .9, g=3)
    ro, bl = uni("page_r", (.85, .03, .04), .6), uni("page_b", (.97, .96, .93), .7, emission=.12)
    no = uni("page_n", (.10, .10, .14), .7)
    pg = fusion([boite((0, 0, 0), (.30, .012, .36), bl), boite((0, 0, .145), (.302, .018, .075), ro)] + [boite((-.09 + .06 * i, -.008, .055 - .06 * j), (.032, .004, .032), no) for i in range(4) for j in range(4)], "page")
    n = 54
    Pg = Copies(pg, n, "pages")
    rg = np.random.default_rng(5)
    k4, ax = rg.random((n, 5)), rg.normal(0, 1, (n, 3))
    ax /= np.linalg.norm(ax, axis=1)[:, None]
    c = Camera(30)
    pc = V(-.55, 0, 1.3)

    def image(t):
        e = t - lache
        u = SS(t, .85, 2.95)
        an = 23 + 62 * u + 3.0 * math.sin(t * 7) * SS(t, .6, 1.0) * (1 - .6 * SS(t, 2.9, 3.3)) + 4 * math.exp(-5 * max(0, t - 2.95)) * math.sin(max(0, t - 2.95) * 22) * (t > 2.95)
        A = rot(0, an, 0)
        W = TT.pose(pc, A, 620 * t)
        pom = W(TT.h)
        vu = e < .08
        kl = .58 * max(.001, 1 - max(0, e) / .08)
        pl = pom + V(.55, .25, .90)
        R = rot(0, 5 * math.sin(t * 6), 12)
        loc = np.array(mat4(pl, R, .58).inverted() @ Vector([float(x) for x in pom + V(0, -.1, .08)]))
        if vu:
            L.pose(pl, R, kl, regard=(-.6, -.6), bouche=.2, mains=(loc, V(1.3, -.3, .3)), pieds=(V(-.45, -.1, -1.6), V(.45, .1, -1.6)))
        for o in [L.o, *L.gants, *L.pieds, *L.vis.Y, *L.vis.P, *L.vis.S, L.vis.B, *L.jo]:
            o.hide_render = not vu
        for m_ in ("souple",):
            for o in bpy.data.objects:
                if o.name.startswith(m_):
                    o.hide_render = not vu
        F.eclate(pom0, e, 1.2, .15, .55, .9, .8, .2)
        # eux : accrochés à l'axe, les pieds qui pendent
        q = SS(t, .95, 2.3)
        for i, (x, z0, kk) in enumerate(((b, .55, K), (l, 1.28, K * 1.06))):
            h = W(TT.r + z0)
            ba = math.sin(t * 6 + i * 1.3) * (6 + 10 * q)
            Rb = rot(0, ba + (1 - q) * 14, 180 + (8, -8)[i])
            dz = np.array(Rb @ Vector((0, 0, .56))) * kk
            p = h - dz + V(0, -.05, 0)
            pi_ = ((-.10 + .05 * math.sin(t * 13), .05 + .12 * math.sin(t * 12 + i), -.32), (.10, .05 - .12 * math.sin(t * 12 + i), -.32))
            a = dict(bouche=.85, yeux=1.35, regard=(.4 * math.sin(t * 5 + i), -.5), sourcil=1.0, tete=(0, 0, 10 * math.sin(t * 5 + i)))
            if i:
                a["t"] = t
            x.pose(p, Rb, kk, ((-.07, .07, .56), (.07, .07, .56), *pi_), **a)
        # les pages s'envolent
        g = (k4[:, 0] + t * .75) % 1
        vis = SS(t, .55, .9)
        P = np.stack([3.6 - 8.0 * g + .3 * np.sin(g * 9 + k4[:, 1] * 6), 1.2 + 3.2 * k4[:, 2], -1.6 + 7.4 * k4[:, 3] + .9 * np.sin(g * 5 + k4[:, 4] * 6)], 1)
        Pg.pose(P, ax, k4[:, 1] * 6 + t * (3 + 5 * k4[:, 2]), (.75 + .6 * k4[:, 4]) * vis)
        w = t / d
        c.pose((.3 - .4 * w, -10.4 + .3 * w, 1.7), (.28, 0, MIX(1.95, 1.45, SS(t, .8, 2.6))), focale=30)
        return dict(axe=tuple(pom), terre=tuple(pc))
    A0 = rot(0, 23, 0)
    pom0 = pc + np.array(A0 @ Vector((0, 0, TT.h))) + V(.55, .1, .90)
    return image


# ------------------------------------------------------------------ 10 : pôle Nord, été puis hiver
class Banquise:
    def __init__(self, chaud):
        from arret import mat_flots, nappe
        n = 220
        x, y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))
        m = Mat("glace_b")
        p = pos(m)
        a = m.bruit(p, 1.3, 6, .6)
        v = m.n("TexVoronoi", Vector=p, Scale=1.1, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
        c_ = m.melange(m.plage(a, .3, .7), (.66, .84, .95), (.93, .97, 1.0))
        c_ = m.melange(m.math("MULTIPLY", m.plage(v, .05, .0), .6), c_, (.20, .58, .80))
        c_ = m.melange(m.plage(m.n("SeparateXYZ", p, sortie=2), -.02, -.35), c_, (.10, .58, .75))
        m.fin(m.principe(c_, .25 if chaud else .6, normale=relief_(m, a, .5, .08), Coat_Weight=.4 if chaud else 0, Subsurface_Weight=.1, Subsurface_Radius=(.1, .2, .3)))
        r = np.random.default_rng(3)
        R0 = [(0, .2, 2.75)] + ([(r.uniform(-14, 14), r.uniform(5, 30), r.uniform(.8, 2.4)) for _ in range(20)] if chaud else [])
        for i, (cx, cy, R) in enumerate(R0):
            a = np.linspace(0, 2 * np.pi, 72)
            k = np.array([0, .3, .6, .85, .97, 1.0, .99, .9])
            z = np.array([.02, .03, .02, .03, 0, -.07, -.3, -.5])
            f = 1 + .16 * (fbm(np.cos(a) * 1.5 + i, np.sin(a) * 1.5 + i, 3, i) - .5) * 2
            co = np.stack([cx + R * k[:, None] * f * np.cos(a), cy + R * k[:, None] * f * np.sin(a) * .8, z[:, None] + 0 * a], -1)
            maillage("floe", co.reshape(-1, 3), grille(72, 8), m.m)
        self.chaud = chaud
        u, v = np.meshgrid(np.linspace(-1, 1, 240), np.linspace(0, 1, 240))
        self.X, self.Y = u * (6 + 110 * v ** 1.7), -7 + 150 * v ** 1.8
        if chaud:
            self.E = nappe(240, 240, mat_flots("flots_p", (.01, .22, .36), (.06, .62, .62), lueur=.25))
        else:
            H = .22 * (fbm(self.X * .3, self.Y * .5, 5, 4) - .5) * SS(np.hypot(self.X, self.Y), 1.5, 5) + .9 * SS(self.Y, 10, 40) * fbm(self.X * .12, self.Y * .12, 5, 6, crete=True)
            nm = Mat("neige_n")
            p = pos(nm)
            b = nm.bruit(nm.n("Mapping", p, Scale=(.35, 1.2, 1)), 1.6, 5, .55, .5)
            nm.fin(nm.principe(nm.melange(nm.plage(b, .3, .7), (.52, .68, .92), (.86, .93, 1.0)), .7, normale=relief_(nm, b, .7, .12)))
            maillage("neige", np.stack([self.X, self.Y, H + .02], -1).reshape(-1, 3), grille(240, 240), nm.m)
        # le poteau du pôle
        ra = Mat("berlingot")
        q = ra.n("SeparateXYZ", pos(ra, 1, True), sortie=None).outputs
        w = ra.math("SINE", ra.math("ADD", ra.math("MULTIPLY", q[2], 11.0), ra.math("ARCTAN2", q[1], q[0])))
        ra.fin(ra.principe(ra.melange(ra.plage(w, -.06, .06), (.88, .02, .02), (.95, .95, .95)), .25, Coat_Weight=.6))
        po_ = [tube([(0, 0, -.2), (0, 0, 1.0), (0, 0, 1.75)], .10, ra.m, cotes=28), sphere((0, 0, 1.98), .25, uni("miroir", (.92, .94, .97), .03, 1.0), s=48)]
        self.po = famille("poteau", po_)
        self.po.location = (-1.28, .95, 0)

    def pose(self, t):
        if self.chaud:
            z = -.22 + .05 * np.sin(self.X * 1.3 + t * 3) * np.sin(self.Y * 1.1 - t * 2)
            bouge(self.E, np.stack([self.X, self.Y, z], -1).reshape(-1, 3), ecume=(.35 * np.exp(-np.abs(np.hypot(self.X, (self.Y - .2) / .8) - 2.95) / .12)).ravel(), clair=np.clip(1.2 - np.hypot(self.X, self.Y) * .09, .1, 1).ravel(), prof=np.stack([self.X, self.Y - t, 0 * self.X], -1).reshape(-1, 3))


def saliere():
    m = Mat("sal_v")
    f = m.n("LayerWeight", .4, sortie=1)
    m.fin(m.n("MixShader", m.math("ADD", .18, m.math("MULTIPLY", f, .6), borne=True), m.n("BsdfTransparent", (.9, .97, 1)), m.n("BsdfGlossy", (1, 1, 1), .08)))
    return fusion([revolution([(0, -.16), (.085, -.16), (.075, .08), (0, .08)], m.m, cotes=28), revolution([(0, -.145), (.068, -.145), (.062, .0), (0, .0)], uni("sel", (.98, .98, .97), .9, emission=.15), cotes=24), revolution([(.080, .07), (.082, .11), (.06, .155), (0, .17)], metal("inox_s", (.8, .82, .86), .2), cotes=28)] + [sphere((.032 * math.cos(a), .032 * math.sin(a), .163), .008, uni("trou_s", (.02, .02, .02), .8), s=8) for a in (0, 2.1, 4.2)], "saliere")


def noires(b, nom="ln"):
    """Lunettes de soleil posées sur le nez."""
    n = uni(nom, (.012, .012, .02), .04, Coat_Weight=1)
    o = fusion([fuseau([(s * .018, .158, .170), (s * .058, .162, .168), (s * .108, .128, .172)], [.012, .016, .014], [.026, .040, .030], n, haut=(0, 0, 1), cotes=16, n=14) for s in (-1, 1)] + [tube([(-.15, .02, .182), (-.108, .13, .19), (0, .165, .186), (.108, .13, .19), (.15, .02, .182)], .009, n, cotes=8)], nom)
    o.parent = b.tete
    return o


def grille_(d):
    """Plein été au pôle couché : le Soleil pile au-dessus, tu rougis ; le lion sale."""
    rendu(.42, diffus=1)
    ciel(sol=(0, .9, .9), zenith=(1.0, .42, .03), horizon=(1.0, .70, .22), bas=(.7, .42, .2), nuages=0, force=.95, halo=1.2, ambiance=.75)
    soleil((.18, .35, -.92), 4.6, (1, .86, .62), .02)
    soleil((-.4, .75, -.15), 1.6, (1, .78, .55), .2)
    B = Banquise(True)
    So = SoleilPerso(lunettes_=False)
    b, l = toi(), Lion()
    b.L["bouche"].location = (0, .129, .075)
    noires(l)
    K = 1.95
    sa = saliere()
    V1, V2 = Fumee(70, (1, .97, .92), .5, .6, 1.4, g=2), Fumee(50, (1, .97, .92), .35, .6, 1.4, g=7)
    Se = Points("sel_g", 130, uni("sel", (.98, .98, .97), .9, emission=.35))
    gk = np.random.default_rng(3).random((130, 4))
    Su = Points("sueur", 40, uni("sueur", (.55, .85, 1), .05, emission=.1))
    sk = np.random.default_rng(8).random((40, 4))
    se = uni("serviette_p", (.02, .52, .62), .9)
    o = boite((-.15, -.35, .035), (1.3, 1.5, .03), se, biseau=.01)
    for i in range(4):
        boite((-.15, -.95 + .4 * i, .053), (1.3, .12, .006), uni("serv_b", (.97, .95, .90), .9))
    oc, ot = T.ours()
    c = Camera(30)
    P0, P1 = V(.80, .47, .30), V(.95, .055, .02)

    def image(t):
        B.pose(t)
        So.pose((.35, 9, 9.3 + .06 * math.sin(t * 6)), 2.15, t, rot(30, 0, 0), regard=(-.1, -1), bouche=.9)
        k = SS(t, .25, 1.45)
        b.couleur(tuple(MIX(P0, P1, k)), quoi="peau", emission=((1, .10, .02), .25 * k))
        v = SS(t, 1.05, 1.4)
        p = V(-.18, -.35, .392 * K + .05)
        b.pose(p, rot(0, 2.0 * math.sin(t * 42) * v, 180 - 4), K, mele(((-.30, .04, .02), (.30, .04, .02), (-.09, 0, -.33), (.09, 0, -.33)), ((-.33, .10, .36), (.33, .10, .36), (-.09, 0, -.33), (.09, 0, -.33)), v), bouche=.15 + .75 * v, yeux=.55 + .85 * v, regard=(0, .9 * (1 - v) + .2), sourcil=.2 + .8 * v, tete=(-10 * (1 - v), 0, 0))
        q = V(1.02, .35, .392 * K * 1.1)
        R = rot(0, 0, 180 - 30)
        G = V(-.22, .22, .60 + .025 * math.sin(t * 26))
        l.pose(q, R, K * 1.1, (G, V(.22, .02, .06), (-.08, 0, -.33), (.08, 0, -.33)), bouche=.45, langue=.5, sourcil=-.2, tete=(0, -5, -8), t=t)
        m = main_monde(l, q, R, K * 1.1, G) + V(-.05, -.10, .03)
        sa.matrix_world = mat4(m, rot(0, -140 + 14 * math.sin(t * 26), 0), 1.35)
        ag = (gk[:, 0] + t * 1.9) % 1
        Se.pose(np.stack([m[0] - .22 - .50 * ag * gk[:, 1] - .05 * gk[:, 2], m[1] + .2 * (gk[:, 3] - .5) - .25 * ag, m[2] - .12 - 1.15 * ag ** 1.6], 1), (.008 + .012 * gk[:, 2]) * (t > .1) * (1 - SS(ag, .85, 1)))
        V1.jet(p + V(0, .05, .62 * K), (.05, 0, 1.1), t, 1.0, .06, .30, .9 * k, .35)
        V2.jet((.1, .5, .05), (0, 0, .5), t, 1.3, .2, .6, .5, 1.6)
        a2 = (sk[:, 0] + t * 1.6) % 1
        w = sk[:, 1] * 6.28
        Su.pose(np.stack([p[0] + np.cos(w) * (.25 + .45 * a2), p[1] - .25 + np.sin(w) * .2, p[2] + .44 * K + .5 * a2 - 1.3 * a2 ** 2], 1), (.014 + .014 * sk[:, 2]) * k * (1 - a2))
        oc.matrix_world = mat4((-3.3, 10.5, .05 + .03 * math.sin(t * 3)), rot(0, 4 * math.sin(t * 7), 180 + 20), 1.35)
        u = t / d
        c.pose((.35 - .35 * u, -6.9 + .6 * u, 1.35), (.12, 0, 1.78), focale=30)
        return dict(toi=tuple(p + V(0, 0, 1.6)), sol=(.35, 9, 9.3))
    return image


def glacon(p, w, h, mat, g=1):
    o = boite((0, 0, h / 2), (w, w * .9, h), mat, biseau=.10)
    o.location = (*p[:2], h / 2 + .02)
    o.rotation_euler = (0, 0, g)
    return o


def glace(d):
    """Six mois plus tard : même endroit, nuit noire, deux glaçons."""
    rendu(.55)
    Cosmos(haut=(.006, .014, .10), bas=(.03, .11, .34), voile=(.05, .16, .30), amb=(.28, .45, .90), force=.5, etoiles=1.4)
    soleil((.5, .62, -.55), 2.6, (.55, .74, 1.0), .05)
    soleil((-.55, -.6, -.35), 2.4, (.30, 1.0, .72), .2)
    B = Banquise(False)
    b, l = toi(), Lion()
    b.L["bouche"].location = (0, .129, .075)
    noires(l)
    K = 1.95
    sa = saliere()
    m = Mat("glacon_")
    f = m.n("LayerWeight", .35, sortie=1)
    q_ = m.bruit(pos(m), 3, 4, .6)
    h_ = m.math("ADD", .10, m.math("MULTIPLY", m.math("POWER", f, 1.4), .65), borne=True)
    h_ = m.math("MAXIMUM", h_, m.math("MULTIPLY", m.plage(q_, .58, .75), .35))
    m.fin(m.n("MixShader", h_, m.n("BsdfTransparent", (.72, .90, 1.0)), m.n("AddShader", m.n("BsdfGlossy", (.8, .95, 1), .08, normale=None) if False else m.n("BsdfGlossy", (.8, .95, 1), .08), m.n("Emission", (.35, .72, 1), .14))))
    glacon((-.18, -.35), 1.25, 2.15, m.m, .10)
    glacon((1.10, .35), 1.22, 2.30, m.m, -.22)
    ne = uni("neige_t", (.92, .96, 1), .7)
    for x, y, z, r_ in ((-.18, -.35, 2.19, .58), (1.10, .35, 2.34, .56)):
        o = sphere((x, y, z), r_, ne, s=28)
        o.scale = (1, .9, .20)
    # aurore : trois rideaux
    am = Mat("aurore")
    hh = am.attr("h")
    st = am.bruit(am.n("Mapping", am.attr("uv_", True), Scale=(9, .5, 1)), 1.0, 3, .6)
    a_ = am.math("MULTIPLY", am.math("MULTIPLY", am.plage(hh, .0, .12), am.plage(hh, 1.0, .15)), am.plage(st, .25, .75, .25, 1.0))
    am.fin(am.n("MixShader", am.math("MULTIPLY", a_, .75), am.n("BsdfTransparent"), am.n("Emission", am.rampe(hh, (0, (.05, 1.0, .40)), (.45, (.05, .75, .75)), (1, (.55, .10, .90))), 1.5)))
    Au = [maillage("aurore", np.zeros((120 * 20, 3)), grille(120, 20), am.m, attrs=("h",), vects=("uv_",)) for _ in range(3)]
    from arret import flocons_
    fl = flocons_(150)
    c = Camera(30)

    def image(t):
        fl(t * 6)
        B.pose(t)
        p = V(-.18, -.35, .392 * K + .05)
        b.pose(p, rot(0, 1.2 * math.sin(t * 50), 180 - 4), K, ((-.33, .10, .36), (.33, .10, .36), (-.09, 0, -.33), (.09, 0, -.33)), bouche=.45, yeux=1.3, regard=(.7 * math.sin(t * 5), 0), sourcil=.9)
        b.couleur((.42, .55, .85), quoi="peau")
        q = V(1.10, .35, .392 * K * 1.05)
        G = V(-.16, .22, .50)
        l.pose(q, rot(0, 0, 180 - 18), K * 1.05, (G, V(.18, .02, .06), (-.08, 0, -.33), (.08, 0, -.33)), bouche=.3, sourcil=.5, t=0)
        sa.matrix_world = mat4(main_monde(l, q, rot(0, 0, 162), K * 1.05, G) + V(0, -.08, .02), rot(0, -140, 0), 1.2)
        u, v = np.meshgrid(np.linspace(-1, 1, 120), np.linspace(0, 1, 20))
        for i, o in enumerate(Au):
            x = u * 26 + (-4, 3, 0)[i]
            y = 34 + 7 * i + 2.6 * np.sin(u * 5 + i * 2 + t * .9) + 1.2 * np.sin(u * 13 + t * 1.3)
            bouge(o, np.stack([x, y, 5.5 + 2.5 * i + 1.5 * np.sin(u * 3 + i) + (13 + 3 * i) * v], -1).reshape(-1, 3), h=v.ravel(), uv_=np.stack([u * 3 + i, v, 0 * u], -1).reshape(-1, 3))
        w = t / d
        c.pose((.20 - .2 * w, -6.5 + .45 * w, 1.35), (.24, 0, 1.78), focale=30)
        return dict(toi=tuple(p + V(0, 0, 1.6)))
    return image


# ------------------------------------------------------------------ 12 : elle s'en va
def marche_lune(t, f=2.2, a=.30, h=.16):
    """Pieds (gauche, droite) d'une marche sur la pointe, dans le repère de la Lune."""
    L = []
    for i, s in enumerate((-1, 1)):
        w = t * f * 6.283 + i * math.pi
        L.append(V(s * .36 + a * math.sin(w) * .8, -.10, -1.66 + h * max(0, math.cos(w)) * 1.4))
    return [(*q, 14 * math.sin(t * f * 6.283 + i * math.pi)) for i, q in enumerate(L)]


def valise(d):
    """Valise à la main, la Lune s'éloigne sur la pointe des pieds."""
    espace_(.5, cote=1)
    r = 3.2
    g = Globe(r, nl=220)
    L = LunePerso(membres=True, valise=True, nl=150)
    L.brille(.34)
    h1 = halo(.98, 1.7, (.70, .80, 1.0), 1.0, .5)
    b, l = toi(), Lion()
    K = .95
    mo = maillage("mouchoir", np.zeros((8 * 6, 3)), grille(8, 6), uni("mouch", (.98, .98, .97), .8, emission=.1))
    c = Camera(30)
    C0 = V(-.9, .8, -r - .15)
    ft = uni("chapeau_l", (.10, .16, .34), .7)
    ch = famille("chap", [revolution([(0, .42), (.34, .42), (.40, .36), (.42, .06), (.72, .0), (.70, -.04), (0, -.03)], ft, cotes=48), rond(.425, .035, uni("ruban_l", FRAMB, .5), 60, 10)])
    ch.children[1].location = (0, 0, .07)

    def image(t):
        u = t / d
        rg_ = SS(t, .95, 1.25) * (1 - SS(t, 2.1, 2.4))                          # elle se retourne, gênée
        pas_ = t * 1.0
        pl = V(.15 + .42 * u, 0, 2.95 + .55 * u + .06 * abs(math.sin(t * 2.2 * 6.283)))
        k = .98 - .10 * u
        R = rot(0, 5 * math.sin(t * 2.2 * 6.283), 34 - 52 * rg_)
        f = L.pose(pl, R, k, regard=(.55 - 1.2 * rg_, -.1 - .5 * rg_), bouche=.18 + .25 * rg_, mains=(V(-1.20, -.55, -.05 + .75 * rg_ + .18 * rg_ * math.sin(t * 16)), V(1.22, -.45, -.50)), pieds=marche_lune(t))
        L.va.matrix_world = L.M @ mat4((1.24, -.50, -.62), rot(0, 9 * math.sin(t * 2.2 * 6.283), 0) @ rot(0, 0, 18), .95)
        ch.matrix_world = L.M @ mat4((.12, -.05, .93), rot(-4, 9, 0), .95)
        h1.location, h1.rotation_euler, h1.scale = pl + V(0, .5, 0), (math.pi / 2, 0, 0), (k,) * 3
        g.pose(C0, 40, 10 - 8 * t, 0)
        for i, (x, a, kk) in enumerate(((b, -.14, K), (l, .17, K * 1.08))):
            p, Q = sur(a, r, -.5)
            p = p + C0 + V(0, 0, r)
            Rb = Q @ rot(0, 0, 180 + (-150, -165)[i])
            p = p + np.array(Q @ Vector((0, 0, .392 * kk)))
            m = V(.24 + .05 * math.sin(t * 13), .02, .55) if i == 0 else V(.06, .17, .36)
            a_ = dict(t=t) if i else {}
            x.pose(p, Rb, kk, (V(-.2, .05, .02), m, (-.08, 0, -.33), (.08, 0, -.33)), bouche=.3, yeux=1.1, regard=(.3, .8), sourcil=.9, tete=(-22, 0, 0), **a_)
            if i == 0:
                mm = main_monde(b, p, Rb, kk, m)
        w, v = np.meshgrid(np.linspace(0, 1, 8), np.linspace(0, 1, 6))
        s_ = math.sin(t * 13)
        bouge(mo, np.stack([mm[0] + .30 * w * (1 if s_ > 0 else 1) + .05 * s_ * w, mm[1] - .06 + .05 * np.sin(w * 7 - t * 18), mm[2] + .10 - .26 * v + .07 * np.sin(w * 6 - t * 15) * w + .05 * w], -1).reshape(-1, 3))
        c.pose((.2, -10.2 - .3 * u, 2.1), (.10, 0, 1.75), focale=30)
        return dict(lune=tuple(pl), valise=tuple(pl + V(1.2, 0, -1)))
    return image


# ------------------------------------------------------------------ 13 : aussi vite que tes ongles
def ongles(d):
    """Ta main en gros plan : les ongles s'allongent à vue d'œil ; le lion se fait les griffes."""
    rendu(.42)
    studio(haut=(.01, .30, .34), bas=(.0, .10, .16), amb=(.55, .80, .85), force=.55, lueur=(.10, .50, .45), centre=(.1, 1, .1), large=2.0)
    panneau((-3.5, -4.5, 5), (0, 0, 1.5), 3.0, 420, (1, .95, .88))
    panneau((4.0, -1.0, 3.5), (0, .5, 1.5), 2.2, 300, (.75, .92, 1))
    panneau((0, 4.5, 4.5), (0, 0, 1.6), 3.0, 330, (1, .80, .70))
    peau_ = uni("peau_m", (.86, .50, .33), .45, Subsurface_Weight=.2, Subsurface_Radius=(.06, .025, .012))
    man = uni("manche", FRAMB, .6)
    L = [fuseau([(0, 0, -.35), (0, 0, .0), (0, 0, .50), (0, 0, .78)], [.24, .36, .44, .40], [.17, .19, .18, .14], peau_, haut=(0, 1, 0), cotes=32)]
    DO = [(-.36, .62, .60, .105, -13), (-.13, .74, .74, .112, -4), (.11, .73, .70, .110, 4), (.34, .60, .56, .100, 13)]
    N = []
    for x, z, h, e, a in DO:
        q = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a)))
        b0, b1 = V(x * .95, 0, z), V(x, 0, z) + q * h
        L.append(fuseau([b0, (b0 + b1) / 2 + V(0, .02, 0), b1], [e * 1.06, e * 1.03, e * .88], [e, e, e * .82], peau_, haut=(0, 1, 0), cotes=22))
        N.append((b1 - q * .06, a, e))
    b0, b1 = V(.30, -.02, .22), V(.74, -.06, .62)
    L.append(fuseau([b0, (b0 + b1) / 2 + V(.06, 0, -.03), b1], [.15, .135, .115], [.13, .12, .10], peau_, haut=(0, 1, 0), cotes=22))
    N.append((b1 - V(.05, 0, .05), 47, .125))
    L += [fuseau([(0, 0, -1.6), (0, 0, -.30)], [.40, .36], [.30, .27], man, haut=(0, 1, 0), cotes=32), fuseau([(0, 0, -.36), (0, 0, -.24)], [.39, .38], [.29, .28], uni("poignet_m", (.97, .93, .88), .6), haut=(0, 1, 0), cotes=32, n=6)]
    main = fusion(L, "main_g")
    on = Mat("ongle")
    lo = on.attr("lo")
    on.fin(on.principe(on.melange(on.plage(lo, .17, .21), (1.0, .55, .48), (1.0, .95, .86)), .18, Coat_Weight=.8))
    no, nv = 30, 13
    O = [maillage("ongle", np.zeros((no * nv, 3)), grille(nv, no), on.m, attrs=("lo",)) for _ in N]
    for o in O:
        so = o.modifiers.new("s", "SOLIDIFY")
        so.thickness = .016
    b, l = toi(), Lion()
    li_ = fusion([boite((0, 0, 0), (.055, .010, .46), uni("lime", (.95, .62, .70), .8), biseau=.004)], "lime")
    c = Camera(32)

    def image(t):
        R0 = rot(0, 5 * math.sin(t * 3.4) - 4, 0)
        pm = V(-.48, -1.3, .74 + .02 * math.sin(t * 5))
        M = mat4(pm, R0, 1.12)
        main.matrix_world = M
        k = .03 + .97 * SS(t, .12, 1.35) ** 1.15
        for i, (o, (p, a, e)) in enumerate(zip(O, N)):
            lg = .19 + (.82, 1.05, .95, .72, .62)[i] * k
            s, v = np.meshgrid(np.linspace(0, 1, no), np.linspace(-1, 1, nv), indexing="ij")
            z = s * lg
            fl = np.clip((z - .2) / .9, 0, 2)
            w = e * .80 * np.where(z < .06, np.sqrt(np.clip(1 - ((.06 - z) / .062) ** 2, 0, 1)), 1) * (1 - .30 * s ** 6) * np.sqrt(np.clip(1 - np.maximum(0, (s - .93) / .07) ** 2 * .6, 0, 1))
            cu = .42 * fl ** 1.7 * (1, .8, 1.1, .9, .8)[i]
            co = np.stack([v * w + (-1, -.4, .5, 1, 1)[i] * .22 * fl ** 2 * .5, -e * .78 - .020 + e * .55 * v ** 2 - cu, z - .10 - .25 * fl ** 2 * .6], -1).reshape(-1, 3)
            Q = np.array(rot(0, a, 0))
            bouge(o, co @ Q.T + p, lo=z.ravel())
            o.matrix_world = M
        K = 2.5
        v = SS(t, .55, .85)
        p = V(.20, 1.1, .392 * K - .15)
        b.pose(p, rot(0, 0, 180 + 4), K, ((-.33, .30, .22), (.19, .14, .34 + .1 * v), (-.08, 0, -.33), (.08, 0, -.33)), bouche=.15 + .7 * v, yeux=1.0 + .45 * v, regard=(-.65, -.25 + .5 * v), sourcil=.1 + .9 * v, tete=(0, 0, 8))
        q = V(1.25, .05, .392 * 1.75)
        f = .05 * math.sin(t * 30)
        R = rot(0, 0, 180 - 20)
        l.pose(q, R, 1.75, ((-.14 + .2 * f, .24, .22 + f), (.12, .25, .26), (-.08, 0, -.33), (.08, 0, -.33)), bouche=.12, yeux=.62, regard=(.1, -.7), sourcil=.1, tete=(12, -6, 0), t=t)
        li_.matrix_world = mat4(main_monde(l, q, R, 1.75, (-.10 + .2 * f, .27, .26 + f)) + V(.05, -.06, .05), rot(0, 38, 0), 1.25)
        u = t / d
        c.pose((.10 - .15 * u, -6.5 + .25 * u, 1.85), (.05, 0, 1.55), focale=32)
        return dict(ongle=tuple(np.array(M @ Vector((-.1, 0, 2.2)))))
    return image


# ------------------------------------------------------------------ 14 : la main de la mer
def pousse(d, revele=1.0):
    """Une main pousse la Lune… on recule : c'est l'océan, bombé par la marée."""
    espace_(.5, haut=(.01, .05, .22), bas=(.02, .26, .46), voile=(.10, .20, .46), cote=-1)
    r = 1.75
    g = Globe(r, nl=190)
    B = Bosse(r)
    me = B.c.o.data.materials[0]
    from arret import mat_flots
    mw = mat_flots("main_eau", (.01, .26, .56), (.05, .66, .82), lueur=.35, echm=2.0)
    ma = gant_(mw, "main_mer")
    for a_, v_ in (("ecume", .05), ("clair", .6)):
        ma.data.attributes.new(a_, "FLOAT", "POINT").data.foreach_set("value", np.full(len(ma.data.vertices), v_, np.float32))
    co = lit_co(ma)
    ma.data.attributes.new("prof", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", (co * 6).astype(np.float32).ravel())
    n, k_ = 40, 26
    br = tube(np.zeros((n, 3)) + np.arange(n)[:, None], .3, mw, cotes=k_, nom="bras_mer")
    for a_, v_ in (("ecume", .05), ("clair", .5)):
        br.data.attributes.new(a_, "FLOAT", "POINT").data.foreach_set("value", np.full(len(br.data.vertices), v_, np.float32))
    br.data.attributes.new("prof", "FLOAT_VECTOR", "POINT")
    L = LunePerso(membres=True, valise=True, nl=140)
    L.brille(.32)
    Gt = Points("gouttes", 160, uni("goutte_m", (.80, .96, 1), .2, emission=.35))
    gk = np.random.default_rng(2).random((160, 4))
    b, l = toi(), Lion()
    c = Camera(30)
    pT = V(-1.15, .6, -1.15)
    di = V(.62, -.10, .80)
    di /= np.linalg.norm(di)

    def image(t):
        x = [BACK(LI(t, a, a + .20)) * (1 - SS(t, a + .22, a + .50)) for a in (.08, .62, 1.16)]
        av = sum(OUT(LI(t, a + .06, a + .42)) for a in (.08, .62, 1.16))
        co_ = .30 * sum(x)
        pl = pT + di * (r + 2.55 + .30 * av) + V(.05, 0, 0)
        sec = sum(math.exp(-7 * max(0, t - a - .12)) * math.sin(max(0, t - a - .12) * 30) * (t > a + .12) for a in (.08, .62, 1.16))
        g.pose(pT, 20, -30 + 24 * t, 0)
        B.pose(pT, di, .20, t, op=1)
        R = rot(0, 12 + 10 * sec, 10)
        f = L.pose(pl, R, .92, regard=(-.9, -.7), bouche=.35 + .5 * min(1, sum(x)), effort=0, mains=(V(-1.15, -.55, .55 + .2 * sec), V(1.25, -.4, .05)), pieds=marche_lune(t * 1.3, 2.4, .2, .2), yeux=1.05)
        L.va.matrix_world = L.M @ mat4((1.28, -.45, -.08), rot(0, 24 * sec, 0), .85)
        m = pT + di * (r + .98 + .30 * av - .36 + co_ * .9) + V(0, -.25, 0)
        q = Vector([float(z) for z in di]).to_track_quat("Z", "Y").to_matrix() @ rot(0, 0, 180)
        ma.matrix_world = mat4(m, q, 3.0)
        s = np.linspace(0, 1, n)
        P = pT + di * r * .90 + (m - pT - di * r * .90) * s[:, None] + V(-.05, 0, .05) * np.sin(s * np.pi)[:, None]
        ra = .34 + .75 * (1 - s) ** 3.0 + .03 * np.sin(s * 22 - t * 14)
        retube(br, P, ra, k_)
        an = np.linspace(0, 6.2832, k_, endpoint=False)
        br.data.attributes["prof"].data.foreach_set("vector", np.stack([np.repeat(np.cos(an)[None], n, 0) * .8, np.repeat((s * 2.4 - t * 2)[:, None], k_, 1), np.repeat(np.sin(an)[None], n, 0) * .8], -1).astype(np.float32).ravel())
        ag = (gk[:, 0] + t * 1.3) % 1
        w = gk[:, 1] * 6.28
        ux = np.cross(di, [0, 1.0, 0])
        ux /= np.linalg.norm(ux)
        uy = np.cross(di, ux)
        ce = MIX(pT + di * r * 1.15, m, gk[:, 2:3])
        Gt.pose(ce + (np.cos(w)[:, None] * ux + np.sin(w)[:, None] * uy) * (.40 + .7 * ag[:, None]) + di * (.4 * ag[:, None]), (.014 + .03 * gk[:, 3] ** 2) * (1 - ag))
        z = SS(t, revele - .28, revele + .18)
        for i, (x_, a, kk) in enumerate(((b, -.30, .62), (l, -.02, .68))):
            p, Q = sur(a, r * 1.03, -.9)
            p = p + pT + V(0, 0, r * 1.03)
            p = p + np.array(Q @ Vector((0, 0, .392 * kk)))
            a_ = dict(t=t) if i else {}
            x_.pose(p, Q @ rot(0, 0, 180), kk, mele("victoire", "joues", i * .5 + .5), bouche=.7, yeux=1.3, regard=(.8, .8), sourcil=.9, tete=(-12, 0, -18), **a_)
        c.pose(MIX(pl + V(-.9, -6.3, .35), V(.1, -12.2, 1.35), z), MIX(pl + V(-.62, 0, -.72), V(.12, 0, .72), z), focale=30, tremble=.15, t=t)
        return dict(main=tuple(m), lune=tuple(pl), terre=tuple(pT))
    return image


# ------------------------------------------------------------------ 15 : deux mètres de recul
def cosmonaute(nom="cosmo"):
    b = Bonhomme(nom, FRAMB, "scaphandre", cheveux=(.16, .05, .015), sombre=(.93, .90, .86))
    return b


def sol_lunaire(x0=0.0, prof=5.0, long_=9.0, ep=1.3, n=240, cadre=None):
    """Un morceau de sol de la Lune, bord net à gauche (x = 0) : dessus cratérisé, tranche rocheuse."""
    x, y = np.meshgrid(np.linspace(0, long_, n), np.linspace(-1.15, prof, n))
    r = np.random.default_rng(12)
    H = .07 * (fbm(x * 1.4, y * 1.4, 5, 3) - .5)
    for _ in range(30):
        cx, cy, a = r.uniform(.2, long_), r.uniform(-1.0, prof), r.uniform(.10, .46)
        if cy < .55 and cx < 2.3:
            a *= .35
        q = np.hypot(x - cx, y - cy) / a
        H += a * (-.22 * (1 - SS(q, .4, .95)) + .10 * np.exp(-((q - 1.05) / .2) ** 2))
    H += 1.6 * SS(y, 3.2, 5) * fbm(x * .5, y * .5, 4, 8)
    m = Mat("regolithe")
    p = pos(m, 1, True)
    a, b = m.bruit(p, 1.1, 6, .6), m.bruit(p, 14, 5, .7)
    c = m.melange(m.plage(a, .35, .65), (.60, .47, .33), (.92, .80, .60))
    c = m.melange(m.math("MULTIPLY", m.plage(b, .5, .75), .35), c, (.35, .27, .20))
    m.fin(m.principe(c, .95, normale=relief_(m, b, .5, .03)))
    o1 = maillage("regol", np.stack([x, y, H], -1).reshape(-1, 3), grille(n, n), m.m)
    ro = roche("roche_l", ((.42, .32, .24), (.62, .50, .36), (.20, .15, .13)), 1.5, strates=.6, objet=True)
    k = 24
    z = np.linspace(0, 1, k)
    bd = np.concatenate([np.stack([np.full(n, 0.0), y[::-1, 0], H[::-1, 0]], 1), np.stack([x[0], np.full(n, -1.15), H[0]], 1)])
    nn = np.concatenate([np.tile([-1.0, 0], (n, 1)), np.tile([0, -1.0], (n, 1))])
    de = .22 * (fbm(np.arange(2 * n)[None] * .05, z[:, None] * 5, 4, 6) - .45)
    co = np.stack([bd[None, :, 0] + nn[None, :, 0] * de * np.minimum(1, z[:, None] * 6), bd[None, :, 1] + nn[None, :, 1] * de * np.minimum(1, z[:, None] * 6), bd[None, :, 2] * (1 - z[:, None]) - ep * z[:, None] * (1 + .5 * (fbm(np.arange(2 * n)[None] * .03, 0 * z[:, None], 3, 2) - .5))], -1)
    o2 = maillage("tranche_l", co.reshape(-1, 3), grille(2 * n, k)[:, ::-1], ro)
    return [o1, o2], (x, y, H)


def recul(d, part=1.35):
    """Tu marches sur la Lune ; le sol recule sous tes pieds : ton corps tient dans le vide laissé."""
    espace_(.5, haut=(.008, .014, .10), bas=(.03, .09, .36), voile=(.14, .07, .42), cote=1)
    S, (X, Y, H) = sol_lunaire()
    Gs = famille("lune_s", S)
    g = Globe(1.55, nl=150)
    b, l = cosmonaute(), Lion(casque=True)
    K = 1.75
    li_ = brille("ligne_r", (1, .70, .06), 2.6)
    fi = famille("repere", [tube([(0, 0, -1.25), (0, 0, 2.5)], .022, li_, cotes=8)] + [boite((0, -1.25, z), (.05, .02, .12), li_) for z in ()])
    hp = tube([(0, 0, 0), (0, 0, 1.75)], .025, uni("hampe", (.9, .9, .92), .3, .7))
    nu, nv = 26, 16
    dr = maillage("drap", np.zeros((nu * nv, 3)), grille(nu, nv), uni("drap", FRAMB, .7))
    em = []                                                                    # empreintes de pas
    me = uni("empreinte", (.30, .23, .17), .95)
    for i in range(7):
        q = fusion([fuseau([(-.10, 0, 0), (.02, 0, 0), (.11, 0, 0)], [.055, .050, .062], [.008, .008, .008], me, haut=(0, 0, 1), cotes=16, n=14)] + [boite((-.10 + .045 * j, 0, .008), (.014, .085, .008), uni("emp2", (.48, .38, .28), .95)) for j in range(5)], "emp")
        em.append(q)
        q.parent = Gs
    F = Fumee(40, (.80, .70, .54), .5, .2, 1.6, g=5)
    E = Eclats(60, uni("caillou_l", (.60, .48, .36), .9), g=3)
    ek, ev = np.random.default_rng(4).random((60, 3)), np.random.default_rng(5).normal(0, 1, (60, 3))
    c = Camera(30)
    X0 = -1.15
    marche_ = [1.95 - .30 * i for i in range(7)]

    def image(t):
        re = 2.18 * SS(t, part, 2.45)
        Gs.location = (X0 + re, 0, 0)
        fi.location = (X0 - .02, -1.20, 0)
        for o in fi.children:
            o.hide_render = bool(t < .0)
        g.pose((-1.55, 9, 4.6), 20, 10 + 12 * t, 0)
        # marche : de droite à gauche, jusqu'au bord
        u = LI(t, 0, 1.15)
        w = u * 3.5 * 6.283
        x = X0 + MIX(2.05, .22, u)
        for i, q in enumerate(em):
            xe = MIX(2.05, .22, (i + .6) / 7)
            q.location, q.scale = (xe, -.55 + (.10 if i % 2 else -.10), .03), (1, 1, 1) if u >= (i + .75) / 7 else (.001,) * 3
        h = SS(t, part, 2.35)                                                 # il flotte à l'horizontale dans le trou
        P0 = mele(COURT(w), "debout", LI(t, 1.0, 1.15))
        p0 = V(x, -.55, .392 * K + .03 + .16 * abs(math.sin(w / 2)) * (t < 1.15))
        p1 = V(X0 + 1.04, -.60, .55 + .05 * math.sin(t * 4))
        p = MIX(p0, p1, h)
        R = rot(0, 86 * h, 180 - 62 * (1 - h) * (1 if t < 1.5 else 1))
        ar_ = ((-.13, .03, .60), (.13, .03, .60), (-.07, .0, -.34), (.07, 0, -.34))
        b.pose(p, R, K, mele(P0, ar_, h), bouche=.35 + .55 * SS(t, part, part + .3), yeux=1.0 + .4 * SS(t, part, part + .2), regard=(.0, -.3), sourcil=.2 + .8 * SS(t, part, part + .2), tete=(0, 0, 40 * (1 - h)))
        # le lion, sur la Lune, avec le drapeau
        q = V(X0 + re + 1.55, .95, .392 * K)
        v = SS(t, part + .1, part + .4)
        m = V(-.24, .12, .20)
        RL_ = rot(0, 0, 180 - 16)
        l.pose(q, RL_, K, (m, mele("debout", "victoire", v)[1] + V(.04 * math.sin(t * 15) * v, 0, 0), (-.08, 0, -.33), (.08, 0, -.33)), bouche=.3 + .4 * v, yeux=1.05 + .2 * v, regard=(-.8, 0), sourcil=.3 + .6 * v, tete=(0, 0, 14), t=t)
        mm = main_monde(l, q, RL_, K, m) + V(0, -.06, 0)
        hp.location = (mm[0], mm[1], 0.0)
        a, z = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
        bouge(dr, np.stack([mm[0] - .02 - .72 * a, mm[1] + .05 * np.sin(a * 9 - t * 7) * a, 1.72 - .46 * z + .03 * np.sin(a * 7 - t * 6) * a], -1).reshape(-1, 3))
        F.jet((X0 + re + .05, -.5, -.3), (-.25, 0, .1), t, .7, .1, .35, .55 * SS(t, part, part + .2) * (1 - SS(t, 2.4, 2.6)), .8)
        e = np.maximum(0, t - part - .8 * ek[:, 0])
        E.pose(np.stack([X0 + 2.18 * SS(part + .8 * ek[:, 0], part, 2.45) - .1 * e, -1.1 + 1.6 * ek[:, 1], -.15 - .9 * ek[:, 2] - .25 * e], 1) + ev * .22 * e[:, None], ek[:, 0] * 9 + 3 * e, (.03 + .07 * ek[:, 2]) * (e > 0))
        z = SS(t, .9, 2.0)
        c.pose(MIX(V(.3, -7.3, 1.25), V(.1, -7.9, 1.1), z), MIX(V(.12, 0, 1.25), V(.28, 0, 1.0), z), focale=30)
        return dict(a=(X0, -1.2, 1.35), b=(X0 + re + .0, -1.2, 1.35), ligne=(X0, -1.2, 2.5))
    return image


# ------------------------------------------------------------------ 16 : deux grands pas en arrière
def pas(d, p1=1.38, p2=2.02):
    """Tu fais un petit pas vers elle ; elle en fait deux grands en arrière… et la cordelette t'emporte."""
    espace_(.5, haut=(.03, .012, .18), bas=(.14, .08, .50), voile=(.42, .12, .36), cote=1)
    r = 5.2
    g = Globe(r, nl=230)
    L = LunePerso(membres=True, valise=True, nl=160)
    L.brille(.36)
    hl = halo(.98, 1.75, (.75, .82, 1.0), 1.0, .5)
    b, l = toi(), Lion()
    K = 1.75
    Co = Cordon(.022)
    rg = np.random.default_rng(7)
    n = 30
    an, yy = rg.uniform(-.9, .9, n), rg.uniform(.2, 2.6, n)
    ok = np.abs(an) > .30
    an, yy = an[ok], yy[ok]
    ar = Copies(T.arbre(), len(an), "arbres", True)
    ar.pose(np.array([sur(a, r, y)[0] for a, y in zip(an, yy)]), np.tile([0, 1.0, 0], (len(an), 1)), an, 1.05)
    ma = Copies(T.maison(), 4, "maisons", False)
    am, ym = np.array([-.50, .52, .72, -.72]), np.array([.7, .5, 1.4, 1.6])
    ma.pose(np.array([sur(a, r, y)[0] for a, y in zip(am, ym)]), np.tile([0, 1.0, 0], (4, 1)), am, 1.7)
    E = Points("poudre", 120, brille("poudre_e", (1, .88, .55), 5))
    ek, ev = rg.random((120, 3)), rg.normal(0, 1, (120, 3))
    c = Camera(30)

    def image(t):
        g.pose((0, 0, -r), 40, 5, 0)
        s1, s2 = SS(t, p1, p1 + .36), SS(t, p2, p2 + .40)
        y = 2.6 + 5.0 * s1 + 8.5 * s2
        k = 1.28
        sa = .55 * math.sin(3.1416 * LI(t, p1, p1 + .36)) + .9 * math.sin(3.1416 * LI(t, p2, p2 + .40))
        ec = .16 * math.exp(-8 * max(0, t - p1 - .36)) * (t > p1 + .36) + .16 * math.exp(-8 * max(0, t - p2 - .40)) * (t > p2 + .40)
        zl = 3.25 + .45 * s1 + 1.3 * s2 + sa
        pl = V(.42 + .25 * s1 + .5 * s2, y, zl)
        ou = lambda a, b_: math.sin(3.1416 * LI(t, a, b_))
        o1, o2 = ou(p1, p1 + .36), ou(p2, p2 + .40)
        R = rot(8 * (o1 + o2), 0, -4)
        no = SS(t, .35, .7)
        L.pose(pl, R, k, regard=(-.35, -.75 + .3 * s2), bouche=.25 + .5 * (o1 + o2), effort=0, mains=(V(-1.25, -.55, .30 + .55 * SS(t, .5, .8) + .14 * math.sin(t * 15)), V(1.25, -.45, -.35)), pieds=((-.38, -.12 - .55 * o1 + .3 * o2, -1.62 + .42 * o1, -34 * o1), (.38, -.12 - .55 * o2 + .3 * o1, -1.62 + .42 * o2, -34 * o2)), ecrase=(1 + ec, 1, 1 - ec), t=t)
        L.va.matrix_world = L.M @ mat4((1.27, -.50, -.47), rot(0, 20 * math.sin(t * 9) * (o1 + o2) + 4 * math.sin(t * 5), 0), .90)
        hl.location, hl.rotation_euler, hl.scale = pl + V(0, .6, 0), (math.radians(90), 0, 0), (k,) * 3
        for q0, tt in ((0, p1 + .36), (1, p2 + .40)):
            pass
        t0 = p2 + .40 if t > p2 + .40 else p1 + .36
        e = t - t0
        pi_ = V(.42 + .25 + (.5 if t0 > 2.1 else 0), 2.6 + 5.0 + (8.5 if t0 > 2.1 else 0), 3.25 + .45 + (1.3 if t0 > 2.1 else 0) - 2.15)
        E.pose(pi_ + ev * np.array([1.1, .6, .25]) * OUT(min(1, max(0, e) / .6)) * k, (.03 + .05 * ek[:, 1]) * k * max(0, 1 - e / .65) * (e > 0))
        # le petit pas
        u = SS(t, .15, .62)
        le = math.sin(3.1416 * LI(t, .15, .62))
        tr_ = BACK(LI(t, p2 + .36, p2 + .66))                                    # la corde se tend : il décolle
        pb = V(-.62 + .22 * u, -1.0 + .30 * u, .392 * K - .10 + .03 * le)
        pb = pb + V(.42, .55, 1.0 + .06 * math.sin(t * 9)) * tr_
        R1 = rot(0, 0, 180 - 145)
        R2 = rot(-50, 12, 180 - 150)
        Rb = R1.to_quaternion().slerp(R2.to_quaternion(), float(min(1, max(0, tr_)))).to_matrix()
        m = MIX(V(.20, .22, .50), V(.03, .16, .64), tr_)
        mg = MIX(MIX(V(-.24, .05, .05), V(-.20, .24, .42), u), V(-.05, .14, .66), tr_)
        b.pose(pb, Rb, K, (mg, m, MIX(V(-.08, .0, -.33), V(-.10, -.10, -.33), tr_), MIX(V(.08, .22 * le, -.33 + .12 * le), V(.10, -.16, -.32), tr_)), bouche=.5, yeux=1.3, regard=(.2, .7), sourcil=.9, tete=(-16 * (1 - tr_), 0, -22))
        mm = main_monde(b, pb, Rb, K, m)
        at = np.array(L.M @ Vector((-.30, -.80, -.62)))
        te = SS(t, p2 + .2, p2 + .42)
        Co.pose(at, mm, .20, .10 * (1 - te), t, .022 + .05 * np.linspace(1, 0, 40) * (s1 + s2) / 2)
        # le lion le retient par le pied
        pq = V(-1.18, -1.15, .392 * K * 1.02 - .22)
        gr = SS(t, p2 + .42, p2 + .60)
        RL_ = rot(0, 0, 180 - 130 + 10 * gr)
        pi2 = main_monde(b, pb, Rb, K, (-.10, -.10, -.36))
        loc = np.array(mat4(pq, RL_, K * 1.02).inverted() @ Vector([float(x) for x in pi2]))
        l.pose(pq, RL_, K * 1.02, (MIX(V(-.20, .05, .05), loc, gr), MIX(V(.18, .16, .36), loc + V(.05, 0, -.03), gr), (-.10, .05 * gr, -.33), (.10, -.08 * gr, -.33)), bouche=.3 + .5 * gr, yeux=1.2, regard=(.4, .6), sourcil=.8, tete=(-14, 0, -20), t=t)
        z = t / d
        c.pose((.35 - .25 * z, -8.3 - .3 * z, 2.35), (.05, 0, 2.05), focale=30, tremble=1.2 * ec, t=t)
        return dict(lune=tuple(pl), toi=tuple(pb + V(0, 0, 1.2)))
    return image


ORDRE = dict(pouf=1, chasse=2, maree=3, mont=4, question=5, soleil_=6, danger=7, toupie=8, bascule=9, grille_=10, glace=(10, 2.05), retour=11, valise=12, ongles=(13, 1.95), pousse=14, recul=15, pas=16)

SCENES = {k: globals().get(k) for k in ORDRE}
