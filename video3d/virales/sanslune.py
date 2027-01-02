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
    def __init__(self, defile=False, n=420, arbres=True):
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
        self.f = souple(40, r, uni("corde", (.98, .90, .72), .7, emission=.25), 8, "cordon")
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
    RL = 6.6
    cl = V(.9, 20, 9.9)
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
        E.pose(cl + ev * (RL * (.55 + 1.05 * u * (.5 + .8 * ek[:, :1]))) + V(0, 0, -1.4 * max(0, e) ** 2), (.05 + .09 * ek[:, 1]) * max(0, 1 - e / .95) * (e > 0))
        F.eclate(cl, e - .02, 4.2, .9, 1.9, .55, .9, .2)
        # lui : il tire d'un coup sec
        ti = SS(t, clic - .22, clic) * (1 - SS(t, clic + .12, clic + .45))
        s = SS(t, 1.15, 1.45)                                                  # il comprend
        p = V(-.25, 0, .392 * K + zs - .20 * ti)
        v = SS(t, 1.72, 2.05)                                                  # il se tourne vers le lion
        R = rot(0, 3 * ti, 180 - 14 - 16 * v)
        m = V(.20, .13, .58 - .17 * ti)
        m = MIX(m, V(.10, .20, .33), s)                                        # il serre la boule contre lui
        mg = MIX(V(-.27, .06, .06), V(-.12, .21, .36), s)
        pl = .5 * ti
        b.pose(p, R, K, (mg, m, (-.09, .02, -.33 + .10 * ti), (.09, .02, -.33 + .10 * ti)), bouche=.35 + .30 * ti - .30 * (e > .15) * (1 - s) + .45 * s * (1 - v) + .2 * v, yeux=1.0 + .35 * s - .1 * v, regard=(-.25 + .9 * SS(t, 1.20, 1.3) - 1.5 * SS(t, 1.42, 1.52) + 1.5 * v, .45 * (1 - SS(t, clic, clic + .25))), sourcil=.2 + .7 * s, tete=(-9 * (1 - s), 0, -10 * (1 - s) + 9 * math.sin(t * 38) * .15 * s * (1 - v) + 10 * v))
        mm = main_monde(b, p, R, K, m) + V(0, -.05, 0)
        if on or k > .3:
            Co.pose(cl + V(-.5, -4.6, -RL * .66), mm, .20, 0, t, (.045 - .029 * np.linspace(0, 1, 40)))
        else:                                                                  # la corde retombe
            g = max(0, e - .05)
            Co.pose(mm + V(.05, .1, max(.02, 4.5 - 9 * g * g - 2 * g)), mm, .20, .12 * min(1, g * 4), t, .020)
        # eux
        Y.pose(t, [1.02 + .09 * i for i in range(9)])
        # le lion se lève derrière lui, la chandelle éclaire son sourire
        a = BACK(LI(t, 1.62, 1.95))
        pq = V(.98, .55, .392 * K * 1.12 - 3.2 * (1 - a) + zs)
        RL_ = rot(0, 4 * math.sin(t * 2), 180 + 22)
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
        c.pose(MIX(V(.55 - .25 * t, -5.9 + .25 * t, .80), V(.30, -5.0 + .12 * (t - 2), 1.75), z), MIX(V(.10, 0, 1.72), V(.38, 0, 1.45), z), focale=30, roulis=.04 * math.exp(-9 * max(0, e)) * math.sin(max(0, e) * 40), tremble=.15, t=t)
        return dict(lune=tuple(cl), toi=tuple(p + V(0, 0, 1.3)), lion=tuple(pq + V(0, 0, 1.5)))
    return image


ORDRE = dict(pouf=1, chasse=2, maree=3, mont=4, question=5, soleil_=6, danger=7, toupie=8, bascule=9, grille_=10, glace=(10, 2.05), retour=11, valise=12, ongles=(13, 1.95), pousse=14, recul=15, pas=16)

SCENES = {k: globals().get(k) for k in ORDRE}
