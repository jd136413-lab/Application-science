"""Le lac Nyos : une maquette de terrain coupée (lac de cratère, volcan dessous, vallée et village). Le gaz est coloré pour être vu ;
en vrai il est invisible (c'est écrit à l'image). Ton sobre : aucune victime n'est montrée, seulement des lampes qui s'éteignent."""
from base import *
from base import image as texture
from perso import *
from terre import revolution, joint, couche, fleche, arbre, sapin
from vide import mat_verre, Gaz

COUPES = dict(accroche=(0, 4.66), volcan=(4.66, 10.0), soda=(10.0, 11.24), fond=(11.24, 16.66), bouteille=(16.66, 19.0), eboule=(19.0, 22.0),
              bulle=(22.0, 24.6), jet=(24.6, 27.2), coule=(27.2, 33.03), vallee=(33.03, 36.15), lampe_=(36.15, 37.75), recharge=(37.75, 41.4),
              tuyau=(41.4, 47.45), fontaine=(47.45, 53.92), kivu=(53.92, 58.3), boucle=(58.3, 60.0))
RL, PR = 5.0, 9.5                                                            # rayon et profondeur du lac (une unité ≈ 22 m)
GAZ = (.62, 1.0, .03)


def ciel_(k):
    """k = 1 : plein jour, 0 : nuit. Renvoie une fonction pour changer k image par image."""
    v_ = bpy.context.scene.view_settings
    v_.look = "AgX - Punchy"
    m = Mat("ciel", monde=True)
    v = m.n("TexCoord", sortie=0)
    z = m.n("SeparateXYZ", v, sortie=2)
    val = m.n("Value", sortie=None).outputs[0]
    j = m.rampe(m.plage(z, -.4, .7, lisse=False), (0, (.55, .78, .92)), (.38, (.40, .72, .95)), (1, (.03, .25, .72)))
    e = m.n("TexVoronoi", Vector=v, Scale=80.0, sortie=0)
    e = m.math("MULTIPLY", m.plage(e, .10, .03), m.plage(m.n("TexNoise", Vector=v, Scale=9.0, sortie=0), .48, .66))
    n = m.melange(e, m.rampe(m.plage(z, -.4, .7, lisse=False), (0, (.05, .10, .26)), (.40, (.035, .08, .25)), (1, (.004, .012, .07))), (1.3, 1.5, 2.0))
    a = m.n("Background", m.melange(val, n, j), 1.0)
    b = m.n("Background", m.melange(val, (.16, .26, .62), (.62, .74, .92)), m.plage(val, 0, 1, .34, .75, lisse=False))
    m.t.links.new(m.n("MixShader", m.n("LightPath", sortie=0), b, a), m.sortie.inputs[0])
    s, l = soleil((.55, .70, -.62), 4.2, (1.0, .93, .80), .06), soleil((-.45, .75, -.60), 1.5, (.45, .62, 1.0), .05)

    def regle(k):
        val.default_value = k
        s.data.energy, l.data.energy = 4.0 * k, 1.9 * (1 - k)
        v_.exposure = MIX(.85, .45, k)
    regle(k)
    return regle


def vy(x):                                                                   # la vallée serpente vers la droite
    return 2.6 + 1.5 * np.sin((x - 6) / 5.5)


def relief(x, y):
    r = np.hypot(x, y * .92)
    n = fbm(x / 5 + 9, y / 5 + 3, 6, 3) - .5
    mt = fbm(x / 9 + 1, y / 9 + 5, 7, 8, crete=True)
    bord = 1.15 + 1.6 * SS(y, 3, 9) + 1.0 * SS(-x, 4, 9)                     # bord du cratère, plus haut derrière et à gauche
    cuve = -PR * np.clip(1 - (r / RL) ** 2.6, 0, 1) ** .62
    ext = bord * SS(r, RL, RL + 1.2) + 1.5 * n * SS(r, RL + .6, RL + 3)
    h = np.where(r < RL, cuve + .25 * n * SS(-cuve, .5, 3), ext)
    # versant droit : la vallée descend
    d = np.abs(y - vy(x))
    val = .75 - .30 * (x - 6.0) - .018 * np.clip(x - 14, 0, 99) ** 1.2 + 3.6 * np.tanh(.22 * np.maximum(d - 1.6, 0) ** 1.35 / 3.6) + 1.0 * n
    h = MIX(h, val, SS(x, 4.4, 8.0) * SS(r, RL + .1, RL + 1.4))
    # montagnes au loin
    return h + SS(y, 7, 24) * (2.0 + 8.5 * mt) + SS(-x, 8, 16) * 4 * mt


def mat_herbe():
    m = Mat("herbe")
    p = m.n("NewGeometry", sortie=0)
    z = m.n("SeparateXYZ", p, sortie=2)
    nz = m.n("SeparateXYZ", m.n("NewGeometry", sortie=1), sortie=2)
    b, b2 = m.bruit(p, .55, 5), m.bruit(p, 3.2, 5, .62)
    v = m.melange(m.plage(b, .35, .65), (.035, .20, .018), (.16, .42, .035))
    v = m.melange(m.plage(b2, .55, .72), v, (.025, .12, .018))
    ro = m.melange(b2, (.10, .060, .035), (.36, .25, .16))
    c = m.melange(m.plage(m.math("ADD", nz, m.math("MULTIPLY", m.math("SUBTRACT", b2, .5), .4)), .52, .70), ro, v)
    pres = m.plage(m.n("VectorMath", p, props={"operation": "LENGTH"}, sortie=1), RL + 3, RL + 1)      # sable : seulement au bord du lac
    c = m.melange(m.math("MULTIPLY", pres, m.plage(m.math("ADD", z, m.math("MULTIPLY", b2, .3)), .30, .10)), c, (.62, .46, .26))
    return m.fin(m.principe(c, .85, normale=m.n("Bump", Strength=.5, Distance=.15, Height=b2, sortie=0)))


def mat_terre_coupe():
    m = Mat("coupe_sol")
    p = m.n("NewGeometry", sortie=0)
    z = m.n("SeparateXYZ", p, sortie=2)
    b = m.bruit(m.n("VectorMath", p, (1, 1, 2.2), props={"operation": "MULTIPLY"}), .45, 5, .6, .6)
    b2 = m.bruit(p, 2.4, 5, .65)
    prof = m.math("ADD", m.attr("prof"), m.math("MULTIPLY", m.math("SUBTRACT", b, .5), 1.6))
    c = m.rampe(m.plage(prof, 0, 16, lisse=False), (0, (.07, .22, .02)), (.030, (.07, .22, .02)), (.040, (.30, .115, .025)), (.12, (.24, .080, .018)), (.15, (.40, .19, .070)), (.30, (.30, .13, .050)), (.35, (.15, .070, .045)), (1, (.075, .035, .035)))
    c = m.melange(m.math("MULTIPLY", m.plage(b2, .52, .66), .5), c, (.05, .03, .028))
    # la chaleur du magma éclaire la roche autour
    d = m.n("VectorMath", m.n("VectorMath", p, (0, 0, -17.5), props={"operation": "SUBTRACT"}), (.62, .5, 1.0), props={"operation": "MULTIPLY"})
    d = m.n("VectorMath", d, props={"operation": "LENGTH"}, sortie=1)
    ch = m.plage(d, 6.2, 2.4)
    return m.fin(m.principe(c, .85, normale=m.n("Bump", Strength=.6, Distance=.2, Height=b2, sortie=0), emission=m.melange(m.plage(b2, .3, .7), (1.0, .07, .0), (1.0, .22, .01)), force=m.math("MULTIPLY", ch, .8)))


def mat_magma():
    m = Mat("magma")
    b = m.bruit(m.n("VectorMath", m.n("NewGeometry", sortie=0), m.n("CombineXYZ", 0.0, 0.0, m.attr("t_")), props={"operation": "ADD"}), .7, 5, .6, 1.0)
    c = m.rampe(m.plage(b, .3, .7), (0, (.35, .012, .0)), (.45, (1.0, .11, .0)), (1, (1.0, .50, .04)))
    return m.fin(m.n("Emission", c, 1.5))


def mat_lac(surf=True):
    m = Mat("lac")
    p = m.n("NewGeometry", sortie=0)
    if surf:
        b = m.bruit(p, 1.6, 4)
        e = m.attr("ecume")
        f = m.plage(m.math("ADD", m.bruit(p, 3.0, 5, .65), e), .85, 1.05)
        c = m.melange(f, (.005, .16, .34), (.88, .96, 1.0))
        return m.fin(m.principe(c, m.math("ADD", .07, m.math("MULTIPLY", f, .6)), normale=m.n("Bump", Strength=.25, Distance=.1, Height=b, sortie=0), emission=(.01, .20, .45), force=.12))
    z = m.n("SeparateXYZ", p, sortie=2)
    b = m.bruit(p, .5, 4, .6, .8)
    c = m.rampe(m.plage(m.math("ADD", z, m.math("MULTIPLY", m.math("SUBTRACT", b, .5), 1.4)), -PR, 0, lisse=False), (0, (.002, .035, .16)), (.55, (.004, .12, .40)), (1, (.03, .42, .66)))
    g = m.attr("gaz")
    c = m.melange(m.math("MULTIPLY", g, .55), c, (.22, .55, .04))
    return m.fin(m.principe(c, .25, emission=c, force=.38))


def case_():
    mur, toit = uni("mur", (.62, .33, .15), .85), uni("chaume", (.70, .47, .16), .9)
    a = revolution([(0, 0), (.40, 0), (.40, .46), (0, .46)], mur, cotes=24)
    b = revolution([(.0, .40), (.60, .36), (.62, .40), (.30, .78), (0, 1.02)], toit, cotes=24)
    return a, b


def village(P, lampes=True):
    """Cases rondes ; chacune a sa fenêtre allumée, que l'on peut éteindre."""
    a, b = case_()
    m0 = joint([a, b], "case")
    L = []
    for i, (x, y, e) in enumerate(P):
        z = float(relief(np.array(x), np.array(y)))
        o = lier(bpy.data.objects.new("case", m0.data))
        o.location, o.scale = (x, y, z - .04), (e,) * 3
        mf = uni(f"fen{i}", (1.0, .52, .10), emission=1.0)
        f = boite((x - .06 * e, y - .385 * e, z + .24 * e), (.17 * e, .10 * e, .20 * e), mf, biseau=.01)
        n = next(q for q in mf.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
        L.append((n, x, y, z))
    return L


VIL = [(17.2, 1.1, 1.0), (18.4, .7, 1.1), (19.6, 1.3, .95), (20.7, .6, 1.15), (21.9, 1.4, 1.0), (23.0, .8, 1.1), (18.0, 2.4, .95), (19.3, 2.9, 1.0), (20.6, 2.6, .95), (22.0, 2.9, 1.05), (23.4, 2.3, .95), (24.6, 1.4, 1.1), (16.4, 2.6, .9), (24.9, 3.0, 1.0)]


class Monde:
    def __init__(self, k=1.0, vil=True, arbres=True, nx=520, ny=230, x0=-15, x1=38, y1=30):
        self.regle = ciel_(k)
        x = np.linspace(x0, x1, nx)
        y = np.linspace(0, 1, ny) ** 1.6 * y1
        X, Y = np.meshgrid(x, y)
        Z = relief(X, Y)
        maillage("terrain", np.stack([X, Y, Z], -1).reshape(-1, 3), grille(nx, ny), mat_herbe())
        zs = np.linspace(0, 1, 120)
        X2, S = np.meshgrid(x, zs)
        Zt = relief(X2, 0 * X2)
        Z2 = Zt - (Zt + 27) * S
        o = maillage("coupe", np.stack([X2, 0 * X2, Z2], -1).reshape(-1, 3), grille(nx, 120), mat_terre_coupe(), attrs=("prof",))
        bouge(o, prof=(Zt - Z2).ravel())
        # chambre de magma et cheminée, en relief dans la coupe
        a = np.linspace(0, 2 * np.pi, 90)
        q = np.linspace(0, 1, 30)
        A, Q = np.meshgrid(a, q)
        R_ = (1 + .10 * np.sin(A * 3 + 1) + .07 * np.sin(A * 5)) * Q
        self.mg = maillage("magma", np.stack([4.6 * R_ * np.cos(A), -.05 - .7 * np.sqrt(np.clip(1 - Q ** 2, 0, 1)), -17.6 + 2.5 * R_ * np.sin(A)], -1).reshape(-1, 3), grille(90, 30), mat_magma(), attrs=("t_",))
        self.ch = [tube(np.stack([np.array(xs), np.full(len(xs), -.02), np.array(zs_)], 1), r, mat_magma(), cotes=12) for xs, zs_, r in
                   (((.2, .6, -.2, .3, .0), (-15.6, -14.4, -13.2, -12.0, -10.9), [.55, .36, .26, .18, .07]), ((-2.0, -2.6, -2.1, -2.7), (-15.8, -14.6, -13.4, -12.4), [.34, .22, .13, .04]), ((2.4, 2.9, 2.5), (-15.9, -14.8, -13.8), [.30, .18, .04]))]
        lampe((0, -2.5, -17), 160, (1.0, .30, .05), 1.5)
        # le lac
        n1, n2 = 150, 80
        U, V_ = np.meshgrid(np.linspace(-1, 1, n1), np.linspace(0, 1, n2))
        self.LX, self.LY = U * (RL + .25), V_ * (RL + .45)
        self.lac = maillage("lac", np.stack([self.LX, self.LY, 0 * U], -1).reshape(-1, 3), grille(n1, n2), mat_lac(), attrs=("ecume",))
        self.k_ = fbm(self.LX * .9, self.LY * .9, 3, 2)
        fx = np.linspace(-RL, RL, 200)
        FX, FS = np.meshgrid(fx, np.linspace(0, 1, 60))
        fl = np.minimum(relief(FX, 0 * FX), -.001)
        self.FX, self.FS, self.FZ = FX, FS, fl
        self.face = maillage("eau_coupe", np.stack([FX, 0 * FX - .03, fl * FS], -1).reshape(-1, 3), grille(200, 60), mat_lac(False), attrs=("gaz",))
        if arbres:
            r = np.random.default_rng(3)
            n = 5200
            x, y = r.uniform(x0, x1, n), r.uniform(.15, 1, n) ** 1.6 * 24
            z = relief(x, y)
            ok = (np.hypot(x, y * .92) > RL + .9) & (z > -9) & (np.abs(y - vy(x)) > (1.7 * (x > 5))) & (fbm(x / 3, y / 3, 3, 9) > .44)
            x, y, z = x[ok], y[ok], z[ok]
            e = r.uniform(.75, 1.5, len(x))
            i = r.random(len(x)) < .7
            for nom, mo, s in (("arbres", arbre(), i), ("sapins", sapin(), ~i)):
                semis(nom, mo, np.stack([x, y, z - .03], 1)[s], e[s], r.uniform(0, 6.28, s.sum()))
        self.vil = village(VIL) if vil else []
        for n, *_ in self.vil:
            n.default_value = 0

    def eau(self, t, haut=0.0, ecume=0.0, dome=0.0, gaz=0.0, niveau=0.0):
        r = np.hypot(self.LX, self.LY)
        z = niveau + .035 * np.sin(self.LX * 3 + t * 2.4) * np.cos(self.LY * 2.6 - t * 1.9) * (1 + 6 * haut) + dome * np.exp(-(r / 1.5) ** 2) + haut * .25 * (fbm(self.LX * 1.4 + t * 2, self.LY * 1.4, 3, 4) - .5)
        bouge(self.lac, np.stack([self.LX, self.LY, z], -1).reshape(-1, 3), ecume=(ecume * np.exp(-(r / 3.2) ** 2) + .2 * ecume + 0 * r).ravel())
        h = z[0]
        top = np.interp(self.FX[0], self.LX[0], h)
        Z = top + (self.FZ - top) * self.FS
        bouge(self.face, np.stack([self.FX, 0 * self.FX - .03, Z], -1).reshape(-1, 3), gaz=(np.clip(gaz, 0, 1) * SS(-Z, PR * (1 - .62 * np.clip(gaz, 0, 1)), PR * 1.0)).ravel())
        bouge(self.mg, t_=np.full(len(self.mg.data.vertices), t * .25))

    def lumieres(self, f):
        """f(x) → 1 allumé, 0 éteint."""
        for n, x, y, z in self.vil:
            n.default_value = 5.0 * f(x)


def mat_bulle_gaz(force=1.0):
    return uni("bulle_gaz", GAZ, .2, emission=.9 * force, Coat_Weight=.5)


class BullesLac:
    """Le gaz dissous : grains verts au fond du lac."""

    def __init__(self, n=520, g=1):
        r = np.random.default_rng(g)
        self.n, self.k = n, r.random((n, 5))
        self.p = Points("gaz_dissous", n, mat_bulle_gaz())

    def pose(self, t, plein, vie=1.0, monte=None):
        """plein : part du fond occupée ; monte : (n,) avancée 0..1 des bulles qui remontent."""
        k = self.k
        h = -PR + .35 + PR * .60 * plein * k[:, 0] ** 1.4
        w = RL * np.clip(1 - np.clip(-h / PR, 0, 1) ** 1.61, .03, 1) ** (1 / 2.6) - .35
        x = (k[:, 1] * 2 - 1) * np.maximum(w, .1) + .06 * np.sin(t * 1.4 + k[:, 2] * 40) * vie
        z = h + .06 * np.sin(t * 1.1 + k[:, 3] * 40) * vie
        r = (.045 + .05 * k[:, 4]) * (k[:, 2] < plein * 1.2 + .02)
        if monte is not None:
            z = MIX(z, .1, monte)
            x = x * (1 - .5 * np.sin(np.pi * monte) * .6) + .15 * np.sin(monte * 14 + k[:, 3] * 9)
            r = r * (1 + 3.2 * monte) * (monte < .985)
        self.p.pose(np.stack([x, -.14 - .12 * k[:, 3], z], 1), r)


class Coulee:
    """Le gaz qui coule : bouffées posées sur le sol, du lac vers la vallée."""

    def __init__(self, n=420, g=1, dens=.42):
        r = np.random.default_rng(g)
        self.n, self.k, self.v = n, r.random((n, 5)), r.normal(0, 1, (n, 2))
        self.p = Points("coulee", n, bouffee("coulee", (.42, .78, .05), dens, .55, .55))

    def pose(self, t, tete, ep=1.0, op=1.0, queue=-3.0, taille=1.0):
        k = self.k
        s = queue + (tete - queue) * k[:, 0] ** .85                             # abscisse
        x = s + .25 * np.sin(t * 1.3 + k[:, 1] * 20)
        larg = np.where(x < 5.5, 3.2, 1.9 + .06 * np.maximum(x - 8, 0))
        yc = np.where(x < 5.5, MIX(2.4, vy(6.0), SS(x, 1, 5.5)), vy(x))
        y = np.maximum(yc + np.clip(self.v[:, 0], -1.7, 1.7) * .55 * larg, .05)
        sol = np.maximum(relief(x, y), 0 * x - 99)
        sol = np.where(np.hypot(x, y) < RL, .05, sol)
        fr = np.clip((tete - x) / 2.5, .15, 1)
        z = sol + ep * fr * (.10 + .95 * k[:, 2]) + .08 * np.sin(t * 2 + k[:, 3] * 30)
        self.p.pose(np.stack([x, y, z], 1), (.50 + .45 * k[:, 4]) * (.6 + .4 * fr) * ep ** .4 * taille, op=op * (.6 + .5 * k[:, 3]))


class Jet:
    """Colonne d'eau et de gaz qui jaillit du lac."""

    def __init__(self, n=2600, g=2, nb=170):
        r = np.random.default_rng(g)
        self.n, self.nb, self.k, self.v, self.kb, self.vb = n, nb, r.random((n, 4)), r.normal(0, 1, (n, 3)), r.random((nb, 4)), r.normal(0, 1, (nb, 3))
        self.G = Points("gouttes", n, uni("goutte", (.75, .92, 1.0), .2, emission=.30))
        self.B = Points("brume", nb, bouffee("brume", (.85, .94, 1.0), .55, .5, .7))

    def pose(self, t, u, H=4.6, p=(0, .9, 0), large=1.0, T=1.5):
        """u = temps depuis le départ ; H = hauteur ; jet balistique continu."""
        if u <= 0:
            self.G.pose(np.zeros((self.n, 3)) - 90, 0), self.B.pose(np.zeros((self.nb, 3)) - 90, 0)
            return
        k, v = self.k, self.v
        a = (u / T + k[:, 0]) % 1
        ne = u - a * T > 0                                                     # goutte déjà née
        h = H * (.35 + .65 * k[:, 1] ** .6)
        z = 4 * h * a * (1 - a)
        l = large * (.16 + .75 * a ** 1.3)
        P = np.stack([v[:, 0] * l, v[:, 1] * l * .8, z], 1) + V(*p)
        self.G.pose(np.where(ne[:, None], P, -90), (.022 + .036 * k[:, 2]) * (.6 + .4 * large))
        k, v = self.kb, self.vb
        a = (u / (T * 1.25) + k[:, 0]) % 1
        ne = u - a * T * 1.25 > 0
        z = 3.7 * H * (.4 + .6 * k[:, 1]) * a * (1 - .92 * a)
        l = large * (.18 + .85 * a)
        self.B.pose(np.where(ne[:, None], np.stack([v[:, 0] * l, v[:, 1] * l * .8 + .1, z], 1) + V(*p), -90), (.30 + .75 * a) * large ** .5, op=ne * np.sin(np.pi * np.clip(a * .9 + .08, 0, 1)))


def reste_noir(M, k):
    pass


# ------------------------------------------------------------------ scènes
def cam_debut(c, u, t=0, tr=0.0):
    c.pose((-2.2 + 1.2 * u, -12.4 + .4 * u, 3.6 + .3 * u), (.5 + 1.2 * u, 1.0, 1.1 - .3 * u), 30, tremble=tr, t=t)


def accroche(d):
    """0 → 4,66 s : la nuit, le lac explose ; le gaz coule vers le village et les lampes s'éteignent."""
    M, J, C, c = Monde(0.0), Jet(3600, 2, 230), Coulee(), Camera(30)

    def image(t):
        fin_ = SS(t, 2.4, 3.6)
        M.eau(t, haut=1.0 - .7 * fin_, ecume=.75 * (1 - .8 * fin_), dome=.9 * (1 - fin_), gaz=.6 * (1 - .8 * SS(t, 0, 2)))
        J.pose(t, t + 1.05, H=6.4 * (1 - .75 * fin_), large=1.9)
        te = 2.0 + 7.2 * max(0, t - .1) ** 1.02
        C.pose(t, te, 1.05, 1.0)
        M.lumieres(lambda x: float(1 - SS(te, x + .2, x + 1.0)))
        if t < 1.05:
            cam_debut(c, t / 1.05, t, 1.0 * math.exp(-t * 1.5))
        a, b = V(-1.0, -12.0, 3.9), V(1.7, 1.0, .8)
        u = SS(t, .95, 2.9)
        if t >= 1.05:
            c.pose(MIX(a, V(19.6, -7.2, 1.2), u) + V(0, -1.6 * math.sin(math.pi * u), 2.2 * math.sin(math.pi * u)) + V(.4, .2, .1) * max(0, t - 2.9), MIX(b, V(20.6, 2.6, -2.7), u), roulis=-.06 * math.sin(math.pi * u))
        return dict(lac=(0, 0, .3), village=(20.5, 1.5, -3.2))
    return image


def gaz_magma(M, n=170, g=4):
    r = np.random.default_rng(g)
    k = r.random((n, 4))
    p = Points("gaz_volcan", n, mat_bulle_gaz())

    def pose(t, debut=0.0, fin_=1.0):
        q = (k[:, 0] + t * (.30 + .12 * k[:, 1])) % 1
        ch = (k[:, 2] * 3).astype(int)
        X = np.array([[.2, .6, -.2, .3, .0], [-2.0, -2.6, -2.1, -1.4, -.8], [2.4, 2.9, 2.0, 1.2, .5]])
        Z = np.array([[-15.6, -14.0, -12.4, -10.9, -9.6]] * 3)
        w = np.linspace(0, 1, 5)
        x = np.array([np.interp(a, w, X[c]) for a, c in zip(q, ch)]) + .16 * np.sin(q * 18 + k[:, 3] * 9)
        z = np.interp(q, w, Z[0])
        p.pose(np.stack([x, -.22 - .1 * k[:, 3], z], 1), (.055 + .06 * k[:, 1]) * np.clip(q * 9, 0, 1) * (k[:, 3] <= fin_) * (t > debut))
    return pose


def volcan(d):
    """4,66 → 10,0 s : le jour, un lac paisible ; la caméra plonge dans la coupe jusqu'au magma."""
    M, c = Monde(1.0), Camera(30)
    gz, B = gaz_magma(M), BullesLac(300)

    def image(t):
        M.eau(t, gaz=.25 * SS(t, 3.8, 5.3))
        gz(t)
        B.pose(t, .30 * SS(t, 3.6, 5.4))
        u, w = SS(t, 1.9, 3.7), SS(t, 3.9, 5.4)
        p = MIX(V(5.5 - .9 * t, -17.0 + .5 * t, 8.2 - .3 * t), V(1.2, -15.5, -13.0), u)
        q = MIX(V(1.0, 1.0, .2), V(0, 0, -14.6), u)
        c.pose(p + V(-.8, 1.0, 2.0) * w, q + V(0, 0, 2.6) * w, roulis=.05 * math.sin(math.pi * u))
        return dict(lac=(0, 0, .2), magma=(0, 0, -17.5), gaz=(0, 0, -12.5))
    return image


# ------------------------------------------------------------------ la bouteille de soda
class Bouteille:
    def __init__(self, n=360):
        self.e = lier(bpy.data.objects.new("bouteille", None))
        prof = [(0, 0), (1.0, 0), (1.12, .15), (1.12, 1.4), (1.02, 1.9), (1.12, 2.5), (1.12, 4.0), (.95, 4.9), (.50, 5.9), (.42, 6.3), (.42, 6.9)]
        from scipy.interpolate import PchipInterpolator
        s = np.linspace(0, 1, len(prof))
        q = np.linspace(0, 1, 70)
        P = np.stack([PchipInterpolator(s, [a[i] for a in prof])(q) for i in (0, 1)], 1)
        self.P = P
        v = revolution(P, mat_verre((1, 1, 1), .16), cotes=72)
        m = Mat("soda")
        z = m.n("SeparateXYZ", m.n("TexCoord", sortie=3), sortie=2)
        c = m.rampe(m.plage(z, 0, 5.6, lisse=False), (0, (.10, .012, .002)), (1, (.32, .055, .008)))
        m.fin(m.principe(c, .10, emission=c, force=.35))
        i = P[:, 1] <= 5.35
        Q = np.concatenate([P[i] * (.955, 1) + (0, .03), [[.01, P[i][-1, 1] + .03]]])
        self.so = revolution(Q, m.m, cotes=72)
        ro = uni("rouge", (.90, .02, .01), .35, Coat_Weight=.4)
        self.bo = lier(bpy.data.objects.new("bouchon", None))
        L = [revolution([(0, 0), (.50, 0), (.54, .05), (.54, .42), (.48, .50), (0, .50)], ro, cotes=48)]
        L += [boite((.55 * math.cos(a), .55 * math.sin(a), .24), (.05, .05, .36), ro, biseau=.01) for a in np.linspace(0, 6.283, 24, endpoint=False)]
        for a, o in enumerate(L):
            if a:
                o.rotation_euler = (0, 0, (a - 1) / 24 * 6.283)
            o.parent = self.bo
        et = revolution([(1.13, 2.05), (1.145, 2.06), (1.145, 3.55), (1.13, 3.56)], uni("etiquette", (.95, .90, .82), .6), cotes=72)
        b2 = revolution([(1.148, 2.45), (1.155, 2.46), (1.155, 3.15), (1.148, 3.16)], uni("bande", (.02, .42, .25), .6), cotes=72)
        for o in (v, self.so, self.bo, et, b2):
            o.parent = self.e
        r = np.random.default_rng(1)
        self.k = r.random((n, 4))
        self.B = Points("bulles", n, uni("bs", (1.0, .92, .75), .2, emission=.9))
        self.B.o.parent = self.e
        self.n = n

    def pose(self, p, t, bulles, R=(0, 0, 0), bouchon=0.0, ech=1.0):
        self.e.location, self.e.rotation_euler, self.e.scale = p, R, (ech,) * 3
        self.bo.location = (0, 0, 6.62 + bouchon)
        k = self.k
        q = (k[:, 0] + t * (.35 + .5 * k[:, 1])) % 1
        z = .2 + 5.1 * q
        w = np.interp(z, self.P[:, 1], self.P[:, 0]) * .965
        a = np.pi + k[:, 2] * np.pi
        self.B.pose(np.stack([w * np.cos(a), w * np.sin(a), z], 1), (.022 + .045 * k[:, 3]) * (k[:, 1] < bulles))


def studio(c1=(1.0, .42, .03), c2=(.95, .25, .01)):
    v_ = bpy.context.scene.view_settings
    v_.look, v_.exposure = "AgX - Punchy", .45
    m = Mat("studio", monde=True)
    z = m.n("SeparateXYZ", m.n("TexCoord", sortie=0), sortie=2)
    a = m.n("Background", m.rampe(m.plage(z, -.6, .7, lisse=False), (0, c2), (1, c1)), 1.0)
    m.t.links.new(m.n("MixShader", m.n("LightPath", sortie=0), m.n("Background", (.95, .85, .75), .7), a), m.sortie.inputs[0])
    soleil((.5, .8, -.8), 3.4, (1, .96, .9), .12)
    boite((0, 4, -.5), (60, 40, 1), uni("sol", c2, .4))


def soda(d):
    studio()
    B, c = Bouteille(), Camera(30)

    def image(t):
        B.pose((0, 0, 0), t, .75)
        c.pose((-1.6 + 1.2 * t, -10.5 + 2.2 * OUT(LI(t, 0, .5)) + .4 * t, 4.4), (0, 0, 3.4), roulis=.10 * (1 - OUT(LI(t, 0, .6))))
        return dict(b=(0, 0, 3))
    return image


def bouteille(d):
    """16,66 → 19,0 s : la bouteille géante, secouée, jamais ouverte."""
    studio()
    B, c = Bouteille(520), Camera(30)

    def image(t):
        s = SS(t, .55, .9)
        w = t * 21
        p = V(.30 * math.sin(w), 0, .25 + .30 * abs(math.cos(w * .9))) * s
        B.pose(p, t * (1 + 1.4 * s), .25 + .75 * s, (0, .16 * math.sin(w + .6) * s, 0), .025 * math.sin(t * 70) * SS(t, 1.3, 1.9))
        c.pose((1.2 - .6 * t, -11.0 + .9 * t, 4.2 + .3 * t), (0, 0, 3.6 + .5 * SS(t, 1.4, 2.3)), tremble=.4 * s, t=t)
        return dict(b=(0, 0, 3))
    return image


def fond(d):
    """11,24 → 16,66 s : le poids de l'eau garde le gaz au fond ; les années passent."""
    M, c = Monde(1.0), Camera(30)
    gz, B = gaz_magma(M), BullesLac(900)
    FL = [fleche(uni("fl", (1.0, .42, .01), .3, emission=.7)) for _ in range(5)]

    def image(t):
        p = .30 + .10 * SS(t, 0, 3) + .60 * SS(t, 3.4, 5.4)
        M.eau(t, gaz=p)
        gz(t * (1 + 1.5 * SS(t, 3.4, 3.8)))
        B.pose(t, p)
        # jours et nuits qui défilent
        M.regle(1.0 if t < 3.55 else .55 + .45 * math.cos((t - 3.55) * 13))
        for i, o in enumerate(FL):
            k = BACK(LI(t, .55 + .07 * i, .85 + .07 * i)) * (1 - SS(t, 3.2, 3.5))
            x = (i - 2) * 1.7
            o.location = (x, -.7, -1.0 - .25 * abs(i - 2) * 0 + .18 * math.sin(t * 7 + i))
            o.rotation_euler = (math.pi, 0, 0)
            o.scale = (1.35 * k + .0001, 1.35 * k + .0001, 1.6 * k + .0001)
        u = SS(t, 3.3, 5.2)
        c.pose((1.8 - .7 * t, -13.0 - 1.2 * u + .35 * min(t, 3.3), -3.6 + .6 * u), (0, 0, -5.0 + .8 * u), roulis=.03 * math.sin(t))
        return dict(gaz=(0, 0, -7.8), eau=(0, 0, -2.2))
    return image


def rochers(n=70, g=3):
    import bmesh
    r = np.random.default_rng(g)
    m = uni("roche", (.26, .17, .11), .85)
    L = []
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
    o = bpy.context.object
    co = np.array([v.co for v in o.data.vertices])
    bouge(o, co * (.70 + .65 * fbm(co[:, 0] * 1.4 + 5, co[:, 1] * 1.4 + co[:, 2] * 2, 3, 3))[:, None])
    o.data.materials.append(m)
    couche(o)
    s = semis("rochers", o, np.zeros((n, 3)), r.lognormal(-1.35, .5, n), r.uniform(0, 6, n))
    return s, r.random((n, 5)), n


def eboule(d):
    """19,0 → 22,0 s : la nuit du 21 août, des rochers tombent dans le lac."""
    M, c = Monde(0.0), Camera(30)
    S, k, n = rochers(90)
    B, J = BullesLac(900), Jet(1500, 5, 60)
    Pp = Points("poussiere", 90, bouffee("pous", (.45, .33, .24), .4, .1, .9))

    def image(t):
        M.eau(t, haut=.8 * SS(t, 1.9, 2.3), ecume=.4 * SS(t, 1.9, 2.4), gaz=1.0)
        M.lumieres(lambda x: 1.0)
        B.pose(t, 1.0, vie=1 + 3 * SS(t, 2.0, 2.6))
        d0 = .95 + .55 * k[:, 0]
        e = np.maximum(t - d0, 0)
        x = -9.6 + 1.2 * k[:, 1] + (1.4 * e + 2.7 * e * e) * (.8 + .4 * k[:, 2])
        y = .7 + 3.4 * k[:, 3] - .2 * e
        zs = relief(x, y) + .12
        ent = x > -4.6                                                         # dans l'eau : ils coulent
        te = np.maximum((x + 4.6) / 5.5, 0)
        x2 = np.where(ent, -4.6 + 1.5 * (1 - np.exp(-te * 2)), x)
        z = np.where(ent, .1 - 3.2 * te, zs + .5 * np.abs(np.sin(e * 9 + k[:, 4] * 6)) * (e > 0))
        y = np.where(ent, np.minimum(y, .05) - .15, y)
        bouge(S, np.stack([x2, y, z], 1))
        S.data.attributes["penche"].data.foreach_set("vector", np.stack([e * 7 + k[:, 1] * 6, e * 9, k[:, 2] * 6], 1).astype(np.float32).ravel())
        kk = k
        i = np.arange(90)
        Pp.pose(np.stack([x + .3 * np.sin(i), y + .2, relief(x, y) + .4], 1), .35 + .5 * k[:, 2], op=.8 * LI(e, .05, .4) * (~ent))
        J.pose(t, t - 1.85, H=1.7 * (1 - SS(t, 2.5, 3.0)), p=(-3.6, .9, 0), large=1.2, T=1.0)
        u = SS(t, .3, 2.2)
        c.pose((MIX(-1.0, 1.0, u), -MIX(17.5, 14.5, u), MIX(6.0, 2.4, u)), (MIX(-3.2, -1.2, u), 1.0, MIX(2.6, -1.0, u)), tremble=.7 * SS(t, 1.0, 1.4), t=t)
        return dict(lac=(0, 0, 0), falaise=(-8, 1, 4))
    return image


def bulle(d):
    """22,0 → 24,6 s : une bulle remonte, entraîne l'eau, qui fait d'autres bulles : réaction en chaîne."""
    M, c = Monde(0.0, vil=False), Camera(30)
    B = BullesLac(1100, 2)
    m = Mat("grosse")
    f = m.math("POWER", m.n("LayerWeight", .4, sortie=1), 1.3)
    m.fin(m.n("MixShader", m.math("ADD", .30, m.math("MULTIPLY", f, .7), borne=True), m.n("BsdfTransparent"), m.n("Emission", (.70, 1.0, .25), 1.6)))
    b0 = sphere((0, 0, 0), 1, m.m, s=40)
    r = np.random.default_rng(1)
    de = .95 + 1.45 * (.55 * np.abs(B.k[:, 1] * 2 - 1) + .45 * r.random(B.n)) ** .8      # départ : le milieu d'abord

    def image(t):
        z0 = -8.6 + 8.6 * LI(t, .05, 1.75) ** 1.5
        mo = LI(t, de, de + 1.05) ** 1.4
        M.eau(t, haut=SS(t, 1.4, 2.4), ecume=.5 * SS(t, 1.5, 2.5), dome=1.5 * SS(t, 1.7, 2.6), gaz=1 - .4 * SS(t, 1.2, 2.6))
        B.pose(t, 1.0, monte=mo)
        b0.location = (.25 * math.sin(t * 5), -.5, z0)
        g = .16 + .55 * LI(t, 0, 1.75) ** 1.3
        b0.scale = (g * (1 + .06 * math.sin(t * 17)), g, g * (1 - .06 * math.sin(t * 17)))
        b0.hide_render = bool(t > 1.75)
        u = SS(t, .2, 2.4)
        c.pose((.8 - .6 * t, -MIX(8.0, 14.0, u), MIX(-7.6, -2.6, u)), (0, 0, MIX(-7.6, -3.2, u)), roulis=.05 * math.sin(t * 2), tremble=.9 * SS(t, 1.6, 2.5), t=t)
        return dict(b=(0, 0, z0))
    return image


def jet(d):
    """24,6 → 27,2 s : le lac explose, 100 mètres de haut."""
    M, J, C, c = Monde(0.0), Jet(3600, 3, 260), Coulee(260), Camera(27)

    def image(t):
        u = t - .28                                                            # « explose » à 25,24 (0,64 s) : la montée commence juste avant
        a = SS(t, .1, .5)
        M.eau(t, haut=1.3 * a, ecume=.9 * a, dome=1.6 * SS(t, 0, .35) * (1 - .4 * SS(t, .6, 1)), gaz=.6 * (1 - SS(t, .3, 2)))
        J.pose(t, max(0, u), H=6.6, large=2.1, T=1.7)
        C.pose(t, 1 + 3.8 * SS(t, .6, 2.6), .9, .8 * SS(t, .5, 1.2))
        M.lumieres(lambda x: 1.0)
        w = OUT(LI(t, .2, 1.5))
        c.pose((3.4 - .7 * t, -MIX(9.0, 13.5, w), MIX(.6, 1.5, w)), (0, .8, MIX(.8, 2.6, w)), roulis=.05, tremble=2.2 * SS(t, .25, .45) * math.exp(-max(0, t - .4) * .9), t=t)
        return dict(haut=(0, .9, 4.55), bas=(0, .9, 0), hg=(3.0, .9, 4.55), bg=(3.0, .9, 0))
    return image


def coule(d):
    """27,2 → 33,03 s : tout redevient calme… mais le gaz coule dans la vallée."""
    M, C, c = Monde(0.0), Coulee(460), Camera(30)

    def image(t):
        v = SS(t, 1.0, 1.7)                                                    # on le rend visible à « Ce gaz »
        M.eau(t, haut=.25 * (1 - SS(t, 0, 1.5)), ecume=.45 * (1 - SS(t, 0, 2)), gaz=.05)
        te = 5.4 + .7 * t + 9.0 * SS(t, 3.0, 6.2)
        C.pose(t, te, .95 + .25 * math.sin(t) * 0, v)
        M.lumieres(lambda x: 1.0)
        u, w = SS(t, 1.4, 3.2), SS(t, 3.4, 5.8)
        p = MIX(MIX(V(-1.5, -14.0, 4.6), V(5.5, -11.0, 5.2), u), V(12.5, -9.4, 3.2), w)
        q = MIX(MIX(V(.6, 1.0, .5), V(6.2, 2.2, -.2), u), V(13.8, 2.6, -2.4), w)
        c.pose(p + V(.25, 0, 0) * t, q, roulis=.03 * math.sin(t))
        return dict(gaz=(4.5, 2, 1.0), tete=(te, float(vy(te)), float(relief(np.array(te), vy(np.array(te)))) + 1))
    return image


def vallee(d):
    """33,03 → 36,15 s : 50 m d'épaisseur, jusqu'à 25 km."""
    M, C, c = Monde(0.0), Coulee(520), Camera(30)

    def image(t):
        te = 13.0 + 4.6 * t
        M.eau(t)
        C.pose(t, te, 1.45, 1.0, queue=2.0, taille=1.1)
        M.lumieres(lambda x: float(1 - SS(te, x + .5, x + 1.3)))
        u = SS(t, 0, 3.1)
        c.pose((MIX(13.5, 22.5, u), -MIX(9.5, 10.6, u), MIX(1.4, 1.8, u)), (MIX(14.5, 21.5, u), 2.2, MIX(-1.0, -2.4, u)), roulis=.02)
        x = 15.2
        z = float(relief(np.array(x), np.array(1.0)))
        return dict(hg=(x, .6, z + 2.2), bg=(x, .6, z), tete=(te, 1.5, -3))
    return image


def lampe_(d):
    """36,15 → 37,75 s : une lampe à pétrole sur une table ; le gaz monte, la flamme s'éteint."""
    v_ = bpy.context.scene.view_settings
    v_.look, v_.exposure = "AgX - Punchy", .9
    m = Mat("nuit", monde=True)
    m.t.links.new(m.n("Background", (.012, .022, .07), 1.0), m.sortie.inputs[0])
    soleil((-.4, .8, -.5), .55, (.40, .58, 1.0), .1)
    c = Camera(34)
    boite((0, .6, -.12), (9, 4, .24), uni("table", (.34, .16, .06), .6), biseau=.03)
    boite((0, 3.2, 2), (14, .3, 9), uni("mur", (.42, .22, .11), .9))
    lt, ro = uni("laiton", (.85, .50, .12), .25, 1.0), uni("rouge", (.65, .04, .02), .35)
    revolution([(0, 0), (.62, 0), (.66, .08), (.62, .16), (.55, .42), (.30, .56), (.24, .70), (0, .70)], ro, cotes=56)
    revolution([(.24, .68), (.34, .72), (.34, .84), (.22, .90), (0, .90)], lt, cotes=48)
    g = revolution([(.32, .84), (.46, 1.1), (.46, 1.45), (.28, 1.95), (.24, 2.4)], mat_verre((1, .95, .85), .10), cotes=56)
    revolution([(.20, 2.38), (.32, 2.42), (.32, 2.54), (.18, 2.62), (0, 2.66)], lt, cotes=40)
    a = np.linspace(0, np.pi, 30)
    tube(np.stack([.72 * np.cos(a), 0 * a, 1.3 + 1.75 * np.sin(a)], 1), .022, lt, cotes=8)
    mf = Mat("flamme")
    z = mf.n("SeparateXYZ", mf.n("TexCoord", sortie=3), sortie=2)
    mf.fin(mf.n("Emission", mf.rampe(mf.plage(z, 0, .52, lisse=False), (0, (.25, .30, 1.0)), (.22, (1.0, .50, .08)), (1, (1.0, .80, .30))), 5.0))
    f = revolution([(0, 0), (.055, .03), (.10, .14), (.085, .27), (.035, .43), (0, .52)], mf.m, cotes=28)
    L = lampe((0, 0, 1.35), 100, (1.0, .55, .18), .1)
    n = 170
    r = np.random.default_rng(1)
    k = r.random((n, 4))
    G = Points("gaz", n, bouffee("gaz", (.42, .78, .05), .40, .55, 1.0))
    fu = Points("fumee", 40, bouffee("fumee", (.7, .7, .72), .5, .3, 3.0))
    kf = r.random((40, 3))

    def image(t):
        h = -.4 + 2.6 * LI(t, -.2, 1.15)
        G.pose(np.stack([(k[:, 0] - .5) * 7 + .2 * np.sin(t * 2 + k[:, 3] * 9), (k[:, 1] - .35) * 3.4, h * k[:, 2] - .1], 1), .30 + .25 * k[:, 3], op=.75)
        v = 1 - LI(t, .55, 1.0)
        vac = v * (.82 + .18 * math.sin(t * 31) * math.sin(t * 17)) if v > 0 else 0
        f.location = (0, 0, .92)
        f.scale = (max(.001, vac ** .6), max(.001, vac ** .6), max(.001, vac))
        f.hide_render = bool(v <= 0)
        L.data.energy = 105 * vac + .001
        q = LI(t, 1.0, 1.0 + .01) * ((kf[:, 0] + (t - 1.0) * 1.1) % 1) * (t > 1)
        fu.pose(np.stack([.06 * np.sin(q * 11 + kf[:, 1]), 0 * q, .95 + 1.5 * q], 1), .03 + .08 * q, op=(t > 1.0) * (q < (t - 1.0) * 1.2) * (1 - q))
        c.pose((-.7 + .3 * t, -5.4 + .35 * t, 1.75), (0, 0, 1.25))
        return dict(f=(0, 0, 1.2))
    return image


def recharge(d):
    """37,75 → 41,4 s : au matin, le lac est redevenu calme… mais il se recharge."""
    M, c = Monde(1.0), Camera(30)
    gz, B = gaz_magma(M), BullesLac(900)

    def image(t):
        M.regle(SS(t, -.3, .9))
        p = .04 + .72 * SS(t, 2.0, 3.65)
        M.eau(t, gaz=p)
        gz(t * (1 + SS(t, 2.0, 2.4)))
        B.pose(t, p)
        u = SS(t, 1.2, 2.5)
        c.pose((MIX(-4.0, .6, u) + .4 * t, -MIX(15.0, 14.6, u), MIX(6.2, -4.2, u)), (0, MIX(1, 0, u), MIX(.2, -6.0, u)), roulis=.05 * math.sin(math.pi * u))
        return dict(lac=(0, 0, .2), gaz=(0, 0, -7))
    return image


class Radeau:
    def __init__(self, hommes=True):
        self.e = lier(bpy.data.objects.new("radeau", None))
        bo, fl = uni("bois", (.60, .34, .13), .7), uni("flotteur", (1.0, .30, .01), .4)
        L = [boite((0, -.62 + .25 * i, .24), (2.7, .22, .08), bo, biseau=.02) for i in range(6)]
        for s in (-1, 1):
            o = fuseau([(s * 1.0, -.75, .06), (s * 1.0, .75, .06)], .17, .17, fl, haut=(0, 0, 1))
            L.append(o)
        L.append(revolution([(.17, .25), (.24, .25), (.24, .75), (.17, .78)], uni("col", (.55, .58, .62), .3, .9), cotes=28))
        for o in L:
            o.parent = self.e
        self.e.location = (0, .30, .05)
        self.H = [Bonhomme(f"h{i}", co, "technicien", peau=((.30, .15, .08), (.50, .28, .16))[i]) for i, co in enumerate(((1.0, .55, .01), (.90, .92, .95)))] if hommes else []
        self.tu = None

    def pose(self, t, gestes=("pousse", "debout"), saute=0.0, zt=0.0):
        self.e.location.z = .05 + .03 * math.sin(t * 2)
        for i, h in enumerate(self.H):
            s = (-1, 1)[i]
            h.pose((s * .92, .30, .33 + .392 * 1.0 + saute * .25 * abs(math.sin(t * 8 + i))), rot(0, 0, 180 - s * 38), 1.0, agite(gestes[i], t, 2, .02), bouche=.3 + .5 * saute, yeux=1.05)


def mat_tuyau_verre():
    m = Mat("tv")
    f = m.math("POWER", m.n("LayerWeight", .35, sortie=1), 1.2)
    return m.fin(m.n("MixShader", m.math("ADD", .10, m.math("MULTIPLY", f, .8), borne=True), m.n("BsdfTransparent"), m.principe((.95, .97, 1.0), .1, emission=(.8, .9, 1.0), force=.5)))


class Tube200:
    """Le tuyau de 200 m, transparent pour voir ce qui se passe dedans."""

    def __init__(self, n=260):
        self.o = maillage("t200", np.zeros((40 * 24, 3)), [(i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j) for i in range(39) for j in range(24)], mat_tuyau_verre())
        self.a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        self.c = [tube(np.stack([.20 * np.cos(np.linspace(0, 6.2832, 25)), .20 * np.sin(np.linspace(0, 6.2832, 25)), 0 * np.linspace(0, 1, 25)], 1), .028, uni("cercle", (.95, .75, .05), .3), cotes=8) for _ in range(9)]
        self.co = maillage("eau_tuyau", np.zeros((30 * 16, 3)), [(i * 16 + j, i * 16 + (j + 1) % 16, (i + 1) * 16 + (j + 1) % 16, (i + 1) * 16 + j) for i in range(29) for j in range(16)], uni("et", (.05, .55, .95), .2, emission=.6))
        r = np.random.default_rng(3)
        self.k, self.n = r.random((n, 4)), n
        self.B = Points("bt", n, mat_bulle_gaz(1.2))

    def pose(self, bas, eau=-99, t=0, vit=0.0, y=-.45, haut=.55):
        z = np.linspace(haut, bas, 40)
        P = np.stack([.175 * np.cos(self.a) * np.ones((40, 1)), y + .175 * np.sin(self.a) * np.ones((40, 1)), z[:, None] * np.ones((1, 24))], -1)
        bouge(self.o, P.reshape(-1, 3))
        for i, o in enumerate(self.c):
            zc = haut - .55 - 1.05 * i
            o.location, o.hide_render = (0, y, zc), bool(zc < bas)
        zz = np.linspace(bas, max(bas + .001, min(eau, haut)), 30)
        a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        w = .115 if eau > bas else .0001
        bouge(self.co, np.stack([w * np.cos(a) * np.ones((30, 1)), y + w * np.sin(a) * np.ones((30, 1)), zz[:, None] * np.ones((1, 16))], -1).reshape(-1, 3))
        k = self.k
        q = (k[:, 0] + t * vit) % 1
        zb = bas + (haut - bas) * q
        self.B.pose(np.stack([.10 * (k[:, 1] * 2 - 1), y - .12 - .05 * k[:, 2], zb], 1), (.018 + .055 * q) * (.6 + .8 * k[:, 3]) * (zb < eau) * (vit > 0))


def tuyau(d):
    """41,4 → 47,45 s : le tuyau descend ; on pompe un peu ; on coupe la pompe."""
    M, c = Monde(1.0), Camera(30)
    B, R_, T = BullesLac(900), Radeau(), Tube200()
    po = [boite((1.55, .1, .62), (.62, .6, .62), uni("pompe", (.95, .05, .02), .35), biseau=.06), boite((1.55, -.22, .70), (.26, .04, .26), uni("cadran", (.95, .95, .92), .4), biseau=.01)]
    vo = uni("voyant", (.05, 1.0, .10), emission=4.0)
    po.append(sphere((1.72, -.24, .88), .055, vo, s=14))
    po.append(tube([(1.3, 0, .62), (.9, -.2, .80), (.4, -.40, .82), (.05, -.45, .60)], .07, uni("durite", (.06, .06, .07), .5), cotes=12))
    nv = next(q for q in vo.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs
    J = Jet(500, 6, 26)

    def image(t):
        M.eau(t, gaz=.76)
        B.pose(t, .76)
        bas = .2 - 8.7 * SS(t, 2.05, 3.55)
        mar = SS(t, 4.0, 4.3) * (1 - SS(t, 5.55, 5.7))                         # pompe en marche
        eau = -8.5 + 9.1 * SS(t, 4.05, 5.35) if t > 4.0 else -99
        T.pose(bas, eau, t, .5 * SS(t, 4.3, 5.2) if t > 4.3 else 0)
        arr = SS(t, 5.45, 5.6)
        R_.pose(t, ("pousse", "debout") if t < 4.6 else ("joues", "pousse"))
        tr = .018 * math.sin(t * 70) * mar
        po[0].location.x = 1.55 + tr
        nv["Base Color"].default_value = nv["Emission Color"].default_value = (*MIX(V(.05, 1.0, .10), V(1.0, .03, .01), arr), 1)
        J.pose(t, t - 5.25, H=.5 * (1 - .4 * arr), p=(0, -.45, .55), large=.22, T=.6)
        u, w, y = SS(t, 1.9, 3.3), SS(t, 3.75, 4.7), SS(t, 0, 1.5)
        p = MIX(MIX(V(-2.0 + 1.2 * y, -7.6, 3.2), V(1.0, -13.2, -3.4), u), V(1.2, -6.6, 1.7), w)
        q = MIX(MIX(V(.1, 0, .6), V(0, 0, -4.0), u), V(.35, 0, .45), w)
        c.pose(p, q, roulis=.03 * math.sin(t))
        return dict(ht=(.9, -.45, 0), bt=(.9, -.45, -8.5), pompe=(1.55, -.2, 1.1), bas=(0, -.45, bas))
    return image


def fontaine(d):
    """47,45 → 53,92 s : ça continue tout seul ; 36 mètres de haut."""
    M, c = Monde(1.0), Camera(30)
    B, R_, T, J = BullesLac(900), Radeau(), Tube200(420), Jet(2600, 7, 110)
    # le petit pêcheur et sa pirogue, à la fin
    pi_ = fuseau([(-1.0, 0, .16), (-.5, 0, .02), (.5, 0, .02), (1.0, 0, .16)], [.05, .22, .22, .05], [.05, .13, .13, .05], uni("pirogue", (.42, .19, .06), .6), haut=(0, 0, 1))
    pe = Bonhomme("pe", (.02, .45, .75), "aventurier", peau=(.30, .15, .08))
    pe.L["lunettes"].hide_render = True
    for q in ("verreg", "verred"):
        pe.L[q].hide_render = True

    def image(t):
        g = .76 - .60 * SS(t, 3.6, 6.4)
        M.eau(t, gaz=g, ecume=.10)
        B.pose(t, g)
        T.pose(-8.5, 9, t, .95)
        s = OUT(LI(t, .02, 1.1))
        J.pose(t, t + .35, H=.5 + 1.75 * s, p=(0, -.45, .55), large=.40 + .22 * s, T=1.05)
        R_.pose(t, ("victoire", "victoire"), saute=SS(t, .5, .9) * (1 - SS(t, 3.6, 4.4)))
        x = -4.4 + .22 * t
        pi_.location = (x + .0, 1.9, .06 + .02 * math.sin(t * 2))
        pe.pose((x, 1.9, .36), rot(0, 0, 180 - 40), .9, agite("assis", t, 1, .02), bouche=.3)
        u, w = SS(t, .9, 2.4), SS(t, 4.2, 5.6)
        p = MIX(MIX(V(1.0, -6.2, -.4), V(-1.8, -9.8, 2.2), u), V(2.6, -17.5, 6.2), w)
        q = MIX(MIX(V(.1, 0, 1.0), V(0, 0, 1.0), u), V(1.2, 1.0, -.9), w)
        c.pose(p + V(.12, 0, 0) * t, q, roulis=.02 * math.sin(t))
        return dict(haut=(1.0, -.45, 2.2), bas=(1.0, -.45, .55), lac=(0, 0, 1))
    return image


# ------------------------------------------------------------------ le lac Kivu : immense, et habité tout autour
def kivu(d):
    regle = ciel_(.55)
    c = Camera(30)
    nx, ny = 520, 520
    X, Y = np.meshgrid(np.linspace(-46, 46, nx), np.linspace(-26, 74, ny))

    def bord(x, y):                                                            # distance signée approchée au rivage (positive dans l'eau)
        r = np.hypot(x / (13 + 1.5 * np.sin(y / 9)), (y - 16) / 27)
        return (1 - r) * 13 + 7.0 * (fbm(x / 9 + 5, y / 9, 5, 12) - .5)

    def rel(x, y):
        b = bord(x, y)
        mt = fbm(x / 13 + 2, y / 13 + 4, 7, 6, crete=True)
        h = np.where(b > 0, -b * .5, .10 + SS(-b, .3, 2.5) * .35 + SS(-b, 3, 14) * 7.5 * mt)
        rv = np.hypot(x - 11, y - 60)
        v = 15.5 - .98 * rv + .8 * (mt - .5) * SS(rv, 2, 8)
        v = np.where(rv < 1.9, 13.0, v)
        return np.maximum(h, v)
    Z = rel(X, Y)
    maillage("terrain", np.stack([X, Y, Z], -1).reshape(-1, 3), grille(nx, ny), mat_herbe())
    o = maillage("eau", np.array([(-50, -30, 0), (50, -30, 0), (50, 78, 0), (-50, 78, 0)], float), [(0, 1, 2, 3)], mat_lac(), attrs=("ecume",))
    lampe((11, 60, 15.2), 9000, (1.0, .20, .03), 1.5)
    fu = Points("fumee", 90, bouffee("fumee", (.75, .55, .50), .45, .35, .18))
    r = np.random.default_rng(2)
    k = r.random((90, 4))
    # maisons tout autour
    n = 30000
    x, y = r.uniform(-34, 34, n), r.uniform(-18, 52, n)
    b = bord(x, y)
    ok = (b < -.35) & (b > -5.0) & (r.random(n) < np.exp((b + .35) / 2.2)) & (rel(x, y) < 3)
    x, y = x[ok], y[ok]
    z = rel(x, y)
    N = len(x)
    print("maisons", N)
    mu, to = uni("murk", (.90, .72, .50), .8), uni("toitk", (.75, .10, .04), .6)
    a = boite((0, 0, .11), (.34, .28, .24), mu)
    t_ = maillage("toit", [(-.21, -.18, .22), (.21, -.18, .22), (.21, .18, .22), (-.21, .18, .22), (-.21, 0, .40), (.21, 0, .40)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4, 4), (1, 2, 5, 5)], to, lisse=False)
    mf = uni("fenk", (1.0, .55, .12), emission=1.0)
    f = boite((0, -.145, .11), (.14, .02, .12), mf)
    mo = joint([a, t_, f])
    semis("maisons", mo, np.stack([x, y, z - .02], 1), r.uniform(.8, 1.5, N), r.uniform(-.5, .5, N))
    fe = next(q for q in mf.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    n = 9000
    x, y = r.uniform(-44, 44, n), r.uniform(-24, 70, n)
    b = bord(x, y)
    ok = (b < -1.2) & (rel(x, y) < 6.5) & (fbm(x / 4, y / 4, 3, 4) > .46)
    x, y = x[ok], y[ok]
    semis("arbres", arbre(), np.stack([x, y, rel(x, y) - .03], 1), r.uniform(.8, 1.7, len(x)), r.uniform(0, 6, len(x)))
    # quelques pirogues
    pm = fuseau([(-.5, 0, .10), (-.2, 0, .02), (.2, 0, .02), (.5, 0, .10)], [.03, .11, .11, .03], [.03, .07, .07, .03], uni("pir", (.30, .12, .04), .6))
    couche(pm)
    semis("pirogues", pm, np.array([(-2, -3, .05), (1.5, -1, .05), (4, 3, .05), (-4, 5, .05), (0, 9, .05), (-1, -8, .05), (3, -9, .05)], float), 1.3, r.uniform(0, 6, 7))

    def image(t):
        j = 1 - SS(t, .8, 4.2)
        regle(.75 * j + .02)
        fe.default_value = .2 + 7 * (1 - j)
        q = (k[:, 0] + t * .10) % 1
        fu.pose(np.stack([11 + 2.2 * (k[:, 1] - .5) * (1 + 3 * q) + 3.5 * q, 60 + 2 * (k[:, 2] - .5) * (1 + 3 * q), 14 + 12 * q], 1), 1.0 + 2.6 * q, op=.8 * (1 - q))
        u = SS(t, 0, 3.4)
        c.pose((MIX(-3.0, 1.0, u), MIX(-19.0, -34.0, u), MIX(3.0, 22.0, u)), (MIX(0, 1.0, u), MIX(4, 15, u), MIX(1.4, 0, u)), roulis=.05 * (1 - u))
        return dict(lac=(0, 14, 0))
    return image


def boucle(d):
    """58,3 → 60 s : retour au lac, la nuit… une bulle éclate à la surface, et la vidéo recommence."""
    M, J, C, c = Monde(0.0), Jet(3600, 2, 230), Coulee(), Camera(30)
    B = BullesLac(900)

    def image(t):
        u = SS(t, .7, d)
        M.eau(t - d, haut=u, ecume=.75 * u, dome=.9 * u, gaz=MIX(1.0, .6, u))
        B.pose(t, 1.0, monte=LI(t, .2 + abs(B.k[:, 1] - .5) * .9, 1.1 + abs(B.k[:, 1] - .5) * .9) ** 1.4)
        J.pose(t, t - d + 1.05, H=6.4, large=1.9)
        C.pose(t, 2.0 * SS(t, 1.2, d) + .01, 1.05, SS(t, 1.3, d))
        M.lumieres(lambda x: 1.0)
        c.pose((-2.2 - .8 * (1 - u), -12.4 - 1.0 * (1 - u), 3.6 + .5 * (1 - u)), (.5, 1.0, 1.1 - 1.2 * (1 - u)), tremble=1.0 * SS(t, 1.3, d), t=t - d)
        return dict(lac=(0, 0, .3))
    return image


SCENES = {k: globals()[k] for k in COUPES}
