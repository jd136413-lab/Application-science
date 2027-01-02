"""Le couvercle d'acier qu'une bombe a fait décoller (Nevada, 1957). Fil rouge : un flamant rose de jardin (né la même année) planté sur le couvercle.
Jouets, pas à l'échelle ; l'image de la caméra est une reconstitution."""
from decor import *
import terre as T
from arret import lit_co, mat4, famille, brut, maille_libre, fusion, Copies, Tour

ROSE, TURQ = (1.0, .085, .27), (.01, .50, .56)
RP, EP = 1.0, .20


# ------------------------------------------------------------------ outils du film
def valeur(m, v=0.0):
    k = m.n("Value", sortie=None)
    k.outputs[0].default_value = v
    return k.outputs[0]


class Plaque:
    """Le couvercle : disque d'acier, liseré jaune et noir, quatre anneaux de levage. Origine : milieu du dessous. chauffe(0..1) le fait rougir puis blanchir."""

    def __init__(self, r=RP, e=EP):
        self.h = []

        def chaud(m, sh_c, rug, met, **k):
            h = valeur(m)
            self.h.append(h)
            c = m.rampe(h, (0, (.9, .03, .0)), (.45, (1, .15, .006)), (1, (1, .50, .09)))
            return m.fin(m.principe(sh_c, rug, met, emission=c, force=m.math("MULTIPLY", m.math("POWER", h, 1.3), 2.0), **k))
        m = Mat("acier_p")
        p = pos(m, 1, True)
        x = m.n("SeparateXYZ", p, sortie=None).outputs
        ra = m.math("SQRT", m.math("ADD", m.math("MULTIPLY", x[0], x[0]), m.math("MULTIPLY", x[1], x[1])))
        st = m.math("SINE", m.math("MULTIPLY", ra, 150))
        b = m.bruit(p, 3.0, 6, .62)
        c = m.melange(m.plage(b, .35, .7), (.66, .70, .74), (.36, .40, .45))
        acier = chaud(m, c, m.math("ADD", .22, m.math("MULTIPLY", b, .22)), 1.0, normale=relief_(m, st, .05, .01))
        m = Mat("bandes_p")
        x = m.n("SeparateXYZ", pos(m, 1, True), sortie=None).outputs
        an = m.math("ARCTAN2", x[1], x[0])
        f = m.math("FRACT", m.math("ADD", m.math("MULTIPLY", an, 14 / 6.28318), m.math("MULTIPLY", x[2], 2.5)))
        bande = chaud(m, m.melange(m.plage(f, .48, .52), (1.0, .62, .0), (.015, .015, .018)), .35, 0.0, Coat_Weight=.4)
        L = [revolution([(0, 0), (r * .97, 0), (r, .03)], acier, cotes=120), revolution([(r, .03), (r, e - .03)], bande, cotes=120),
             revolution([(r, e - .03), (r * .985, e - .008), (r * .96, e), (r * .80, e), (r * .785, e - .018), (r * .75, e - .018), (r * .735, e), (0, e)], acier, cotes=120)]
        for k in range(12):
            a = k / 12 * 6.2832
            o = revolution([(0, e), (.055, e), (.055, e + .035), (.04, e + .05), (0, e + .05)], acier, cotes=6)
            o.location = (r * .87 * math.cos(a), r * .87 * math.sin(a), 0)
            L.append(o)
        for k in range(4):
            a = k / 4 * 6.2832 + .6
            q = np.linspace(0, np.pi, 14)
            R = r * .58
            d, n = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
            L.append(tube([R * d + n * .11 * math.cos(z) + V(0, 0, e - .01 + .15 * math.sin(z)) for z in q], .026, acier, cotes=10))
        self.e = famille("plaque", L)
        self.r, self.ep = r, e

    def chauffe(self, k):
        for h in self.h:
            h.default_value = float(k)

    def pose(self, M):
        self.e.matrix_world = M


class Flamant:
    """Flamant rose de jardin en plastique, sur deux tiges. Origine : pied des tiges ; 1,75 de haut, regarde vers +x."""

    def __init__(self, suie=0.0):
        m = Mat("rose_f")
        p = pos(m, 1, True)
        b = m.bruit(p, 2.2, 4, .6)
        self.su, self.ch = valeur(m, suie), valeur(m)
        c = m.melange(m.plage(b, .35, .7), ROSE, (.95, .16, .36))
        c = m.melange(m.math("MULTIPLY", self.su, m.plage(m.bruit(p, 5, 5, .6), .40, .55)), c, (.02, .015, .018))
        cr = m.rampe(self.ch, (0, (1, .03, .02)), (.5, (1, .25, .02)), (1, (1, .75, .3)))
        rose = m.fin(m.principe(c, .28, emission=cr, force=m.math("MULTIPLY", self.ch, 2.6), Coat_Weight=.6, Coat_Roughness=.08, Subsurface_Weight=.12, Subsurface_Radius=(.06, .01, .02)))
        fo = uni("rose_fonce", (.80, .02, .16), .35, Coat_Weight=.4)
        bl, no, cu = uni("bec_b", (.96, .90, .82), .3), uni("bec_n", (.012, .010, .012), .25, Coat_Weight=.5), metal("tige_f", (.75, .62, .36), .3, 0, .1)
        L = [fuseau([(-.50, 0, 1.00), (-.34, 0, .96), (-.05, 0, .90), (.20, 0, .95), (.31, 0, 1.02)], [.03, .16, .235, .19, .08], [.02, .13, .225, .19, .09], rose, cotes=32, n=46)]
        for s in (-1, 1):
            a = fuseau([(-.46, s * .15, 1.03), (-.20, s * .215, .96), (.13, s * .19, .95)], [.02, .05, .03], [.04, .135, .06], rose, n=24)
            L.append(a)
            for i in range(3):
                L.append(tube([(-.42 + .05 * i, s * (.19 + .012 * i), 1.03 - .05 * i), (-.22, s * (.262 - .004 * i), .99 - .055 * i), (.02, s * .245, .98 - .05 * i)], .012, fo, cotes=6))
            L.append(tube([(.02, s * .075, .74), (.03, s * .08, .36), (.02, s * .085, 0)], .017, cu, cotes=10))
        self.cou = [(.27, 0, 1.00), (.43, 0, 1.12), (.45, 0, 1.30), (.33, 0, 1.42), (.30, 0, 1.56), (.40, 0, 1.67)]
        L.append(fuseau(self.cou, [.10, .085, .070, .062, .060, .066], [.10, .085, .070, .062, .060, .066], rose, haut=(0, 1, 0), cotes=20, n=40))
        L += [fuseau([(.37, 0, 1.66), (.46, 0, 1.685), (.55, 0, 1.65)], [.07, .092, .055], [.07, .088, .050], rose, cotes=22, n=20), fuseau([(.54, 0, 1.645), (.63, 0, 1.61), (.66, 0, 1.56)], [.052, .045, .036], [.050, .046, .034], bl, haut=(0, 1, 0), cotes=18, n=14),
              fuseau([(.66, 0, 1.57), (.675, 0, 1.52), (.655, 0, 1.465)], [.037, .034, .012], [.036, .034, .012], no, haut=(0, 1, 0), cotes=18, n=12)]
        for s in (-1, 1):
            L += [sphere((.475, s * .078, 1.705), .034, uni("oeil_f", (.98, .98, .92), .1), s=20), sphere((.487, s * .106, 1.708), .017, no, s=16)]
        o = fusion(L, "flamant")
        self.o, self.B = o, lit_co(o)

    def pose(self, M, plie=0.0, ecrase=1.0, mou=0.0, tourne=0.0):
        """plie : courbe vers −x avec la hauteur (vent) ; ecrase : hauteur ; mou : le cou retombe."""
        B = self.B
        x, y, z = B[:, 0], B[:, 1], B[:, 2]
        h = np.clip(z / 1.7, 0, 1.1)
        if mou:                                                         # le cou s'affaisse vers l'avant
            k = SS(z + .6 * np.clip(x, 0, 1), 1.18, 2.0) * mou
            z = z - k * .52
            x = x + k * .12
        a = plie * h ** 1.5
        X = x * np.cos(a) - (z * .0) - .95 * np.sin(a) * h * 1.2
        Z = z * (1 - .22 * np.minimum(1, np.abs(a))) + x * np.sin(a)
        Z = Z * ecrase
        w = 1 + .55 * (1 - ecrase)
        bouge(self.o, np.stack([X * w, y * w, Z], 1))
        self.o.matrix_world = M @ rot(0, 0, tourne).to_4x4()


class Engin:
    """Le couvercle et son flamant, ensemble : P = milieu du couvercle, R = rotation."""

    def __init__(self, casque=False, **k):
        self.p, self.f = Plaque(), Flamant(**k)
        self.b = None
        if casque:
            g = Mat("bulle_f")
            f = g.n("LayerWeight", .35, sortie=1)
            g.fin(g.n("MixShader", g.math("ADD", .07, g.math("MULTIPLY", g.math("POWER", f, 2.0), .75)), g.n("BsdfTransparent"), g.n("BsdfGlossy", (.85, .95, 1.0), .03)))
            self.b = famille("casque_f", [sphere((0, 0, 0), .30, g.m, s=48), rond(.17, .035, uni("col_f", (1.0, .55, .0), .3)), sphere((.0, .29, .06), .05, uni("bouton_f", (.9, .03, .02), .3))])
            self.b.children[1].location = (0, 0, -.25)

    def pose(self, P, R=None, k=1.0, tour=25, df=None, Rf=None, casque=0.0, **f):
        M = mat4(P, R, k)
        self.p.pose(M)
        Mf = M @ mat4((0, 0, EP)) if df is None else mat4(df, Rf, k)
        self.f.pose(Mf, tourne=tour, **f)
        if self.b:
            self.b.matrix_world = Mf @ rot(0, 0, tour).to_4x4() @ mat4((.47, 0, 1.64), None, casque + .0001)
        return np.array(Mf @ Vector((0, 0, 1.3)))


class Colonne:
    """Colonne de feu opaque, façon jouet : le maillage ondule et défile. De z0 à z1, rayon r0 (en bas) à r1 (en haut)."""

    def __init__(self, na=72, nz=90, nom="colonne", force=1.55):
        m = Mat(nom)
        f = m.math("SUBTRACT", 1.0, m.n("LayerWeight", .45, sortie=1))
        k = m.math("ADD", m.math("MULTIPLY", f, .62), m.math("MULTIPLY", m.attr("c"), .62))
        co = m.rampe(k, (.20, (.50, .008, .002)), (.42, (1.0, .050, .002)), (.62, (1.0, .19, .006)), (.82, (1.0, .46, .025)), (1.0, (1.0, .78, .22)))
        m.fin(m.n("Emission", co, force))
        self.na, self.nz = na, nz
        a = np.linspace(0, 2 * np.pi, na + 1)
        self.a, self.u = np.meshgrid(a, np.linspace(0, 1, nz))
        self.o = maillage(nom, np.zeros((nz * (na + 1), 3)), grille(na + 1, nz), m.m, attrs=("c",))
        self.o.visible_shadow = False

    def pose(self, z0, z1, r0, r1, t, c=(0, 0), v=6.0, amp=.34, ech=.9, bulbe=0.0, op=1.0):
        a, u = self.a, self.u
        z = z0 + (z1 - z0) * u
        r = r0 + (r1 - r0) * u ** .7 + bulbe * np.sin(u * np.pi)
        q = z * ech - v * t
        n = fbm(np.cos(a) * 1.5 + 7, np.sin(a) * 1.5 + q, 4, 3)
        n2 = fbm(np.cos(a) * 3.2 + 2, np.sin(a) * 3.2 + q * 1.9, 3, 9)
        k = r * (1 + amp * 2 * (n - .5) + amp * (n2 - .5)) * op
        bouge(self.o, np.stack([c[0] + k * np.cos(a), c[1] + k * np.sin(a), z], -1).reshape(-1, 3), c=(LI(n * .6 + n2 * .5, .25, .80) * (.30 + .72 * u)).ravel())


class Nuage:
    """Couronne ou boules de poussière pleines (modèles cumulus partagés)."""

    def __init__(self, n, clair=(1.0, .80, .58), ombre=(.72, .30, .14), g=1, em=.12):
        from jupiter import mat_nuage, cumulus
        self.m = mat_nuage("pouss" + str(g), clair, ombre, em=em)
        M = [cumulus(self.m, g * 7 + i, nl=64) for i in range(3)]
        self.L = [M[i] if i < 3 else lier(bpy.data.objects.new("po", M[i % 3].data)) for i in range(n)]
        self.k = np.random.default_rng(g).random((n, 5))
        self.n = n

    def couronne(self, c, R, r, t, haut=.35, plat=.8):
        for i, o in enumerate(self.L):
            k = self.k[i]
            a = (i + .5 * k[0]) / self.n * 6.2832
            q = r * (.65 + .7 * k[1])
            d = R * (.75 + .45 * k[2])
            o.location = (c[0] + d * math.cos(a), c[1] + d * math.sin(a), c[2] + q * haut)
            o.rotation_euler = (.3 * k[3], .2 * k[4], k[3] * 6 + t * (.5 - k[4]))
            o.scale = (q, q, q * plat)


class Etincelles:
    def __init__(self, n, coul=(1, .55, .12), em=9.0, g=1, nom="etinc"):
        self.r = np.random.default_rng(g)
        self.k, self.d, self.n = self.r.random((n, 4)), self.r.normal(0, 1, (n, 3)), n
        self.d /= np.linalg.norm(self.d, axis=1)[:, None]
        self.p = Points(nom + str(g), n, brille(nom + str(g), coul, em))

    def jet(self, p, v, t, vie=.6, etal=.5, g=-5.0, r=.02, on=1.0):
        age = (self.k[:, 0] + t / vie) % 1 * vie
        n = np.linalg.norm(v)
        P = np.asarray(p, float) + (np.asarray(v, float) + self.d * etal * n) * (.4 + self.k[:, 1:2]) * age[:, None]
        P[:, 2] += .5 * g * age ** 2
        self.p.pose(P, r * (.4 + self.k[:, 2]) * (1 - age / vie) * on)

    def eclate(self, p, e, v=6.0, vie=1.0, g=-3.0, r=.05, plus=(0, 0, 0)):
        if e < 0:
            return self.p.pose(np.zeros((self.n, 3)) + [0, 0, -500], 0)
        P = np.asarray(p, float) + self.d * v * (.25 + self.k[:, 1:2]) * (1 - math.exp(-2.2 * e)) / 2.2 * 2 + np.asarray(plus, float) * e
        P[:, 2] += .5 * g * e * e
        self.p.pose(P, r * (.3 + self.k[:, 2]) * np.clip(1 - e / vie / (.5 + .5 * self.k[:, 3]), 0, 1))


# ---- le désert
def mat_sable(nom="sable", a=(.95, .47, .20), b=(.74, .27, .10), c=(1.0, .66, .36), brume=((1.0, .62, .42), 120, .75)):
    m = Mat(nom)
    p = pos(m)
    n1, n2, n3 = m.bruit(p, .22, 5, .6), m.bruit(p, 2.4, 6, .65), m.bruit(p, 26, 3, .6)
    v = m.n("TexVoronoi", Vector=m.n("VectorMath", p, m.n("TexNoise", Vector=p, Scale=1.5, Detail=3.0, sortie=1), props={"operation": "ADD"}), Scale=.55, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    fe = m.math("MULTIPLY", m.plage(v, .045, .0), m.plage(n1, .48, .60))
    k = m.melange(m.plage(n1, .35, .65), b, a)
    k = m.melange(m.math("MULTIPLY", m.plage(n2, .50, .72), .55), k, c)
    k = m.melange(m.math("MULTIPLY", fe, .55), k, tuple(x * .45 for x in b))
    h = m.math("ADD", m.math("MULTIPLY", n2, .7), m.math("SUBTRACT", m.math("MULTIPLY", n3, .12), m.math("MULTIPLY", fe, .5)))
    return m.fin(m.principe(k, .95, normale=relief_(m, h, .45, .06), spec=.15), brume)


def mat_mesa(nom="mesa", brume=((1.0, .60, .46), 120, .75), teinte=1.0):
    """Falaises à bandes : rouge, orange, crème."""
    m = Mat(nom)
    p = pos(m)
    b = m.bruit(p, .35, 6, .62)
    z = m.math("ADD", m.n("SeparateXYZ", p, sortie=2), m.math("MULTIPLY", b, 1.6))
    f = m.math("FRACT", m.math("MULTIPLY", z, .155))
    c = m.rampe(f, (0, (.62, .13, .045)), (.22, (.90, .33, .10)), (.34, (1.0, .66, .38)), (.44, (.80, .22, .07)), (.66, (.98, .44, .16)), (.84, (.55, .10, .05)), (1.0, (.62, .13, .045)))
    n = m.n("SeparateXYZ", m.n("NewGeometry", sortie=1), sortie=2)
    c = m.melange(m.plage(n, .55, .85), c, (.98, .58, .27))
    r = m.bruit(m.n("Mapping", p, Scale=(1.0, 1.0, .12)), 1.2, 5, .65)
    c = m.melange(m.math("MULTIPLY", m.plage(r, .35, .62, 1, 0), .45), c, (.34, .06, .05))
    return m.fin(m.principe(c, .9, normale=relief_(m, m.math("ADD", r, m.math("MULTIPLY", m.bruit(p, 2.4, 5, .6), .4)), .7, .35), spec=.1), brume)


def mesa(mat, x, y, r, h, g=1, large=1.5):
    na, prof = 120, np.array([(1.9, 0), (1.55, .10), (1.22, .30), (1.10, .40), (1.04, .42), (1.01, .66), (.99, .70), (.93, .72), (.90, .97), (.82, 1.0), (.4, 1.01), (.001, 1.0)])
    a = np.linspace(0, 2 * np.pi, na + 1)
    b = .74 + .55 * fbm(np.cos(a) * 1.5 + g * 3.1, np.sin(a) * 1.5 + g, 4, g) + .16 * (fbm(np.cos(a) * 6 + g, np.sin(a) * 6, 3, g + 5, crete=True) - .5)
    X = prof[:, :1] * b[None] * r * large * np.cos(a)[None]
    Y = prof[:, :1] * b[None] * r * np.sin(a)[None]
    Z = prof[:, 1:] * np.ones((1, na + 1)) * h - .2
    return maillage("mesa", np.stack([X + x, Y + y, Z], -1).reshape(-1, 3), grille(na + 1, len(prof)), mat)


def pompon(mat, r=.3, g=1, s=18, pic=.55):
    """Boule de piquants."""
    o = sphere((0, 0, 0), r, mat, s=s)
    co = lit_co(o)
    k = np.random.default_rng(g).random(len(co))
    bouge(o, co * (1 - pic / 2 + pic * (k > .5) * (.6 + .8 * k))[:, None])
    o.data.polygons.foreach_set("use_smooth", np.zeros(len(o.data.polygons), bool))
    return o


def josue(g=1):
    """Arbre de Josué (le vrai « cactus » du Nevada) : tronc fourchu, boules de piquants."""
    r = np.random.default_rng(g)
    tr = uni("tronc_j", (.33, .16, .08), .9)
    ve = uni("piquants", (.16, .38, .10), .6)
    L = [tube([(0, 0, -.05), (.03, 0, .55), (0, .02, 1.05)], [.13, .10, .09], tr, cotes=10)]
    for i, (a, l, h) in enumerate(((.2, .55, 1.75), (2.3, .62, 1.55), (4.3, .50, 1.95))):
        q = V(math.cos(a) * l, math.sin(a) * l, 0)
        L.append(tube([(0, .02, .95), q * .75 + V(0, 0, 1.2), q + V(0, 0, h)], [.085, .075, .065], tr, cotes=8))
        o = pompon(ve, .36, g * 5 + i)
        o.location = q + V(0, 0, h + .12)
        L.append(o)
        o = pompon(ve, .24, g * 5 + i + 20)
        o.location = q * .9 + V(.1 * r.normal(), .1 * r.normal(), h - .30)
        L.append(o)
    return fusion(L, "josue", lisse=False)


TEMPS = dict(
    jour=dict(c=dict(sol=(-.5, -.5, .6), zenith=(.005, .22, .56), horizon=(.38, .80, .90), bas=(.75, .42, .25), nuages=.30, ech=.75, force=1.15, teinte_nuage=(1, .97, .92)), s=((.45, .55, -.62), 4.6, (1, .90, .74)), s2=((-.6, .4, -.1), .9, (.50, .80, 1.0)), br=(.72, .80, .82)),
    soir=dict(c=dict(sol=(.45, .8, .16), zenith=(.10, .12, .48), horizon=(1.0, .46, .30), bas=(.55, .24, .22), nuages=.36, ech=.75, force=1.1, teinte_nuage=(1, .66, .60)), s=((-.62, .35, -.42), 4.6, (1, .66, .40)), s2=((.6, .5, -.2), 1.3, (.50, .45, 1.0)), br=(1.0, .46, .36)),
    matin=dict(c=dict(sol=(.7, .5, .3), zenith=(.02, .30, .62), horizon=(1.0, .78, .52), bas=(.70, .40, .28), nuages=.25, ech=.8, force=1.1, teinte_nuage=(1, .90, .80)), s=((-.60, .45, -.50), 4.8, (1, .82, .58)), s2=((.6, .3, -.2), .9, (.45, .75, 1.0)), br=(1.0, .72, .52)),
    nuit=dict(c=dict(sol=(.4, .8, .1), zenith=(.008, .012, .085), horizon=(.10, .09, .36), bas=(.06, .05, .16), nuages=.0, force=1.0, halo=.0, ambiance=.9), s=((-.5, .5, -.6), 1.5, (.55, .66, 1.0)), s2=((.6, .5, -.3), .5, (.8, .5, 1.0)), br=(.12, .10, .34)))


def nevada(temps="jour", expo=.38, g=3, plat=3.0, josues=14, y0=-8.0, devant=None, mesas=None, couper=None, trou=None, pierres=130):
    """Le désert : sol, falaises à bandes, arbres de Josué, buissons, cailloux. trou = (x, y, r) laissé libre ; couper = y minimal du sol."""
    rendu(expo)
    q = TEMPS[temps]
    ciel(**q["c"])
    soleil(*q["s"], .02)
    soleil(*q["s2"], .4)
    br = (q["br"], 130, .80)
    n = 320
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))
    yy = y0 if couper is None else couper
    X, Y = u * (7.0 + 130 * v ** 1.7), yy + 150 * v ** 1.8
    h = lambda x, y: (.14 * (fbm(x * .7, y * .7, 5, g) - .5) * SS(np.hypot(x, y), plat * .6, plat * 1.4) + 1.3 * SS(np.hypot(x, y), 9, 30) * (fbm(x * .09 + 3, y * .09, 4, g + 4) - .38))
    H = h(X, Y)
    if trou:
        H = np.where(np.hypot(X - trou[0], Y - trou[1]) < trou[2], -.6, H)
    maillage("sable", np.stack([X, Y, H], -1).reshape(-1, 3), grille(n, n), mat_sable(brume=br))
    mm = mat_mesa(brume=br)
    for i, (x, y, r, hh) in enumerate(mesas or ((-30, 62, 10, 15), (-7, 84, 7, 19), (16, 70, 6.5, 12), (37, 60, 11, 17), (-60, 80, 15, 14), (66, 88, 15, 20), (4, 120, 16, 15))):
        mesa(mm, x, y, r, hh, g + i)
    r = np.random.default_rng(g)
    P = np.stack([r.uniform(-1, 1, 400), r.uniform(0, 1, 400)], 1)
    y = 3.5 + 40 * P[:, 1] ** 1.5
    x = P[:, 0] * (4 + y * .62)
    ok = (np.hypot(x, y) > plat + 1.2) & (np.abs(x) > 1.5)
    x, y = x[ok][:josues], y[ok][:josues]
    k = len(x)
    if k:
        c = Copies(josue(2), k, "josues")
        c.pose(np.stack([x, y, h(x, y)], 1), np.tile([0, 0, 1.0], (k, 1)), r.uniform(0, 6, k), r.uniform(.8, 1.5, k))
    nb = 46
    x, y = r.uniform(-1, 1, nb * 3), r.uniform(-1.5, 26, nb * 3)
    x = x * (4 + np.maximum(y, 0) * .7)
    ok = np.hypot(x, y) > plat
    x, y = x[ok][:nb], y[ok][:nb]
    bu = pompon(uni("sauge", (.36, .46, .24), .8), .30, 4, 16)
    bu.scale = (1, 1, .72)
    bu = fusion([bu], "buisson", lisse=False)
    c = Copies(bu, len(x), "buissons")
    c.pose(np.stack([x, y, h(x, y) + .10], 1), np.tile([0, 0, 1.0], (len(x), 1)), r.uniform(0, 6, len(x)), r.uniform(.5, 1.25, len(x)))
    ro = roche("caillou_n", ((.62, .24, .10), (.90, .48, .24), (.38, .13, .07)), 2.0)
    cc = Copies(caillou(ro, 3, .2, 12), pierres, "cailloux")
    x, y = r.uniform(-1, 1, pierres), r.uniform(-3, 20, pierres)
    x = x * (4 + np.maximum(y, 0) * .6)
    e = r.uniform(.15, 1.0, pierres) ** 2 * 1.9 * (np.hypot(x, y) > plat * .8)
    cc.pose(np.stack([x, y, h(x, y) + .03 * e], 1), np.tile([.6, 0, .8], (pierres, 1)), r.uniform(0, 6, pierres), e)
    return h


# ---- les gens et les objets
def savant(nom="sav", peau=(.85, .55, .38)):
    """Le scientifique : blouse blanche, lunettes rondes, nœud papillon, touffes grises. Anonyme."""
    b = Bonhomme(nom, (.90, .90, .86), "aventurier", peau=peau, cheveux=(.52, .50, .47))
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    for i in range(26):
        o = b.L[f"meche{i}"]
        x, y, z = o.location
        if z > .245 or y > .05:
            o.hide_render = True
        else:
            o.scale = (1.15, 1.1, 1.0)
    pa = uni(nom + "pant", (.05, .09, .20), .7)
    for q in ("cuisseg", "cuissed", "tibiag", "tibiad"):
        b.L[q].data.materials[0] = pa
    b.L["ceinture"].hide_render = True
    mo = uni(nom + "mont", (.02, .02, .025), .2, Coat_Weight=.6)
    for s in (-1, 1):
        a = np.linspace(0, 6.2832, 33)
        o = tube(np.stack([.052 * np.cos(a), 0 * a, .052 * np.sin(a)], 1), .0085, mo, cotes=8)
        o.parent, o.location = b.tete, (s * .058, .148, .168)
        o = tube([(s * .11, .14, .17), (s * .15, .04, .175)], .007, mo, cotes=6)
        o.parent = b.tete
    o = tube([(-.01, .156, .172), (.01, .156, .172)], .008, mo, cotes=6)
    o.parent = b.tete
    ro = uni(nom + "papillon", (.86, .02, .05), .5)
    for s in (-1, 1):
        o = fuseau([(0, 0, 0), (s * .035, .004, 0), (s * .075, 0, 0)], [.012, .03, .042], [.01, .018, .022], ro, haut=(0, 1, 0), n=10, cotes=12)
        o.parent, o.location = b.racine, (0, .088, .285)
    bl = b.L["torse"].data.materials[0]
    o = revolution([(.128, .07), (.145, .0), (.165, -.09), (.175, -.165), (.165, -.165), (.13, .0)], bl, cotes=40)
    o.parent, o.scale = b.racine, (1, .88, 1)
    b.jupe = o
    for z in (.03, .11, .19):
        o = sphere((0, .118 - .05 * max(0, z - .15), z), .011, mo, s=10)
        o.parent = b.racine
    return b


def soudeur(nom="sou", masque=True):
    """Ouvrier : bleu de travail, casque jaune, masque de soudure."""
    b = Bonhomme(nom, (.95, .36, .02), "aventurier", peau=(.45, .24, .13), cheveux=(.03, .02, .015))
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    ja = uni(nom + "casque", (1.0, .66, .0), .25, Coat_Weight=.6)
    o = revolution([(0, .145), (.07, .13), (.125, .085), (.155, .01), (.19, -.005), (.19, -.02), (.15, -.015)], ja, cotes=48)
    o.parent, o.location, o.scale = b.tete, (0, -.005, .215), (1, 1.05, 1)
    b.masque = None
    if masque:
        g, v = uni(nom + "mas", (.05, .06, .075), .35, Coat_Weight=.3), uni(nom + "vit", (.02, .25, .12), .05, .5, emission=.0)
        b.masque = famille(nom + "masque", [_masque(g), boite((0, .212, .19), (.15, .012, .065), v, biseau=.008)])
        b.masque.parent = b.tete
    return b


def _masque(mat):
    a, z = np.meshgrid(np.linspace(-1.35, 1.35, 30), np.linspace(.02, .27, 12))
    r = .19 + .015 * np.sin((z - .02) / .25 * np.pi)
    return maillage("masque", np.stack([r * np.sin(a) * .95, r * np.cos(a) * 1.08, z], -1).reshape(-1, 3), grille(30, 12), mat)


def puits(z=0.0, e=.28):
    """Dalle de béton, tuyau et collerette ; le couvercle se pose à z + e. Renvoie la hauteur de pose."""
    be, ac, ro = beton("dalle_p", (.62, .58, .52)), metal("tuyau_p", (.40, .43, .47), .35, 0, .5), metal("colle_p", (.55, .30, .16), .5, 0, .6)
    boite((0, 0, z + .03), (4.2, 4.2, .22), be, biseau=.05)
    o = revolution([(.84, z - 3), (.84, z + e), (1.06, z + e), (1.10, z + e - .03), (1.10, z + e - .10), (.98, z + e - .13), (.98, z)], ac, cotes=96)
    for k in range(16):
        a = k / 16 * 6.2832
        q = revolution([(0, 0), (.04, 0), (.04, .05), (0, .06)], ro, cotes=6)
        q.location = (1.25 * math.cos(a), 1.25 * math.sin(a), z + .14)
    return z + e


def caravane(coul=TURQ):
    """Caravane de chantier arrondie des années 50 (longueur 4, face vers −y)."""
    m, cr, vi, al = peinture("car_t", coul, .28), peinture("car_c", (.96, .88, .72), .3), uni("car_v", (.02, .08, .12), .05, .2, Coat_Weight=1), metal("car_a", (.8, .8, .8), .2, 0, .1)
    a = np.linspace(0, 2 * np.pi, 65)
    pr = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .5 * 2.0, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6 * .98], 1)
    L = []
    for c0, c1, mt in ((0, 1, m),):
        co, y = [], [-.90, -.86, -.80, .80, .86, .90]
        k = [.93, .98, 1, 1, .98, .93]
        co = np.concatenate([np.stack([pr[:, 0] * q, np.full(65, w), 1.35 + pr[:, 1] * q], 1) for w, q in zip(y, k)] + [np.stack([pr[:, 0] * 0, np.full(65, w), 1.35 + pr[:, 1] * 0], 1) for w in (-.90, .90)])
        f = np.concatenate([grille(65, 6), [(i, i + 1, 6 * 65 + i + 1, 6 * 65 + i) for i in range(64)], [(5 * 65 + i + 1, 5 * 65 + i, 7 * 65 + i, 7 * 65 + i + 1) for i in range(64)]])
        L.append(maillage("caisse_c", co, f, mt))
    L += [boite((0, -.915, 1.12), (3.72, .03, .42), cr, biseau=.01), boite((-.95, -.93, 1.66), (.9, .05, .48), al, biseau=.03), boite((-.95, -.95, 1.66), (.8, .05, .38), vi, biseau=.02), boite((.75, -.93, 1.28), (.68, .05, 1.45), al, biseau=.03), boite((.75, -.95, 1.28), (.60, .05, 1.37), m, biseau=.02), boite((.75, -.975, 1.66), (.34, .03, .36), vi, biseau=.02)]
    for s in (-.5, .1):
        L.append(revolution([(0, -.12), (.20, -.12), (.33, -.10), (.34, .10), (0, .12)], uni("pneu_c", (.02, .02, .022), .8), cotes=32))
        L[-1].rotation_euler, L[-1].location = (math.pi / 2, 0, 0), (-.4 + s, -.80, .34)
    L.append(boite((2.3, 0, .42), (.9, .10, .08), al))
    return famille("caravane", L)


def pickup(coul=(.90, .05, .03)):
    """Camionnette ronde des années 50, avant vers −x, longueur 4,4."""
    from scipy.ndimage import gaussian_filter1d
    m, no, al, vi = peinture("pk", coul, .2), uni("pk_n", (.015, .015, .018), .8), metal("pk_a", (.85, .85, .86), .14, 0, .05), uni("pk_v", (.02, .07, .10), .04, .2, Coat_Weight=1)
    L = []

    def coque(x, zt, zb, w, mat, n=33):
        q = np.linspace(0, np.pi, n)[None]
        y = np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .4 * np.asarray(w)[:, None]
        z = np.asarray(zb)[:, None] + (np.asarray(zt) - np.asarray(zb))[:, None] * np.abs(np.sin(q)) ** .5
        return maillage("coq", np.stack([np.asarray(x)[:, None] + 0 * q, y, z], -1).reshape(-1, 3), grille(n, len(x)), mat)
    x = np.linspace(-2.15, .45, 60)
    zt = gaussian_filter1d(np.interp(x, [-2.15, -2.1, -1.9, -1.0, -.95, -.72, -.5, .2, .38, .45], [.55, .95, 1.10, 1.18, 1.25, 1.72, 1.86, 1.86, 1.72, .6]), 1.3, mode="nearest")
    w = np.interp(x, [-2.15, -1.9, -1.0, .45], [.52, .62, .78, .80])
    L.append(coque(x, zt, np.full(60, .48), w, m))
    L.append(boite((-.82, 0, 1.52), (.05, 1.02, .34), vi, biseau=.02))
    L[-1].rotation_euler = (0, .42, 0)
    for s in (-1, 1):
        L.append(boite((-.18, s * .70, 1.50), (.62, .10, .32), vi, biseau=.04))
        for c in (-1.42, 1.30):                                                 # ailes rondes et roues
            a = np.linspace(-.1, np.pi + .1, 20)
            L.append(tube([(c + .50 * math.cos(z), s * .74, .42 + .46 * math.sin(z)) for z in a], .15, m, cotes=14))
            for q in (revolution([(0, -.13), (.24, -.13), (.36, -.10), (.38, 0), (.36, .10), (.24, .13), (0, .13)], no, cotes=36), revolution([(0, -.145), (.22, -.14), (.22, .14), (0, .145)], al, cotes=30)):
                q.rotation_euler, q.location = (math.pi / 2, 0, 0), (c, s * .76, .38)
                L.append(q)
        L.append(sphere((-2.02, s * .50, .90), .15, uni("pk_ph", (1, .95, .8), .1, emission=1.5), s=24))
        L.append(boite((1.35, s * .66, .92), (1.75, .08, .46), m, biseau=.03))
    L += [boite((1.35, 0, .66), (1.78, 1.36, .10), bois("pk_b", (.62, .36, .15), (.36, .18, .07), 3), biseau=.01), boite((.48, 0, .92), (.07, 1.36, .46), m, biseau=.02), boite((2.22, 0, .92), (.07, 1.36, .46), m, biseau=.02), boite((-2.2, 0, .52), (.10, 1.5, .14), al, biseau=.04), boite((2.32, 0, .52), (.08, 1.4, .12), al, biseau=.03)]
    for i in range(6):
        L.append(boite((-2.12, 0, .66 + .065 * i), (.06, .62 - .03 * abs(i - 2), .03), al, biseau=.01))
    return famille("pickup", L)


# ------------------------------------------------------------------ 1 : il décolle, sur une colonne de feu
def envol(d):
    nevada("jour", .36, plat=3.5, trou=(0, 0, .9), g=3)
    puits()
    en = Engin()
    co = Colonne()
    hal = lampe((0, 0, 2), 900, (1, .42, .10), .9)
    nu, nu2 = Nuage(11, g=2), Nuage(8, (1.0, .72, .42), (.62, .16, .05), g=4, em=.22)
    et, et2 = Etincelles(260, (1, .30, .03), 3, g=3), Etincelles(110, (1, .45, .06), 3.5, g=5)
    sa, so = savant(), soudeur(masque=False)
    ca = caravane()
    ca.matrix_world = mat4((-3.9, 6.5, 0), rot(0, 0, 14), 1.0)
    pk = pickup()
    pk.matrix_world = mat4((4.3, 7.0, 0), rot(0, 0, -24), 1.0)
    E = Eclats(90, uni("eclats_b", (.60, .55, .48), .9), forme="bloc", g=6)
    r = np.random.default_rng(4)
    ev = r.normal(0, 1, (90, 3))
    ev[:, 2] = np.abs(ev[:, 2]) + .4
    ek = r.random((90, 2))
    from jupiter import Stries
    st = Stries(90, (1, 1, 1), 1.5, 3, (13, 8, 20))
    c = Camera(28)

    def image(t):
        z = 2.75 + 2.2 * t + 3.2 * t * t + 42 * max(0, t - 1.9) ** 2
        zc = 2.55 + 2.0 * t + 2.9 * t * t                                     # la caméra suit, puis se fait distancer
        R = rot(5 * math.sin(t * 9) + 3, 7 * math.sin(t * 7 + 1) - 3, 12 * t)
        P = V(.05 * math.sin(t * 31), .04 * math.sin(t * 27), z)
        en.pose(P, R, 1.0, tour=-38, plie=.10 + .14 * math.sin(t * 17), ecrase=.93 + .05 * math.sin(t * 23))
        en.p.chauffe(.10)
        L = min(z + .5, 16)
        co.pose(z - L, z + .02, 1.45 + .03 * L, .98, t, v=9, amp=.36, bulbe=.15)
        hal.location = (0, -2.2, z - 1.0)
        hal.data.energy = 1100 * (1 + .25 * math.sin(t * 41))
        nu.couronne((0, .5, -.25), 1.7 + 2.6 * OUT(LI(t, -.2, 2.2)), .62 + 1.0 * OUT(LI(t, -.1, 2.2)), t, .40)
        nu2.couronne((0, .3, 0), .95 + 1.0 * OUT(LI(t, -.2, 2.0)), .55 + .7 * LI(t, -.2, 2.2), t, .55)
        et.jet((0, 0, z - .1), (0, 0, -7), t, .8, .55, -3, .045)
        et2.jet((0, 0, z + .1), (0, 0, 2.5), t, .7, 1.3, -4, .035)
        e = t + .35
        q = ev * np.array([3.0, 2.2, 5.0]) * e + np.array([0, 0, .5]) - np.array([0, 0, 4.5]) * e * e
        E.pose(q, ek[:, 0] * 16 * t, (.08 + .22 * ek[:, 1] ** 2) * (q[:, 2] > 0))
        st.pose(-zc * 1.3, l=.5 + 1.3 * t, op=.45 * SS(t, .25, 1.1), c=(0, 5.5, zc), vide=1.0)
        a = agite("chute", t, 3.0, .07)
        k = OUT(LI(t, -.25, .7))
        sa.pose((-1.30 - .42 * k, -1.6, .75 + .55 * math.sin(min(1, k * 1.05) * 3.0)), rot(-30 * k, -24 * k, 180 - 35), 1.75, a, bouche=1, yeux=1.4, regard=(.5, .9), sourcil=1, tete=(-20, 0, 0))
        so.pose((1.38 + .40 * k, -1.4, .75 + .65 * math.sin(min(1, k * 1.05) * 3.0)), rot(-28 * k, 26 * k, 180 + 35), 1.75, agite("chute", t + 2, 3.2, .07), bouche=1, yeux=1.4, regard=(-.5, .9), sourcil=1, tete=(-20, 0, 0))
        b = SS(t, 1.75, 2.28)
        c.pose((-1.4 + .6 * t, -7.6 - .2 * t, zc - .50 - .3 * t), (-.02, 0, zc - .10 + 1.5 * b), focale=28, tremble=1.3, t=t, roulis=-.05)
        return dict(plaque=tuple(P), flamant=tuple(P + V(0, 0, 1.8)))
    return image


# ------------------------------------------------------------------ 2 : 900 kilos, le poids d'une petite voiture
def poids(d, tombe=.30):
    """Balance géante dans le désert : le couvercle tombe d'un côté, la voiture remonte à sa hauteur."""
    nevada("soir", .38, plat=4.5, g=6)
    en = Engin()
    from larme import voiture
    v = voiture((.01, .48, .55))
    la, bl, fo = metal("laiton_b", (.95, .60, .18), .18, 0, .1), uni("cadran", (.97, .94, .86), .4), peinture("pied_b", (.62, .02, .10), .25)
    revolution([(0, 0), (1.15, 0), (1.15, .14), (.95, .24), (.40, .34), (.20, .60), (.17, 2.9), (0, 2.9)], fo, cotes=64)
    o = sphere((0, 0, 3.05), .26, la, s=32)
    fl = famille("fleau", [tube([(-1.72, 0, .0), (-1.0, 0, .12), (0, 0, .16), (1.0, 0, .12), (1.72, 0, .0)], [.07, .10, .13, .10, .07], la, cotes=16)] + [sphere((s * 1.72, 0, 0), .12, la, s=20) for s in (-1, 1)])
    ca = famille("cadran", [revolution([(0, 0), (.52, 0), (.52, .10), (0, .10)], bl, cotes=64), rond(.53, .05, la), tube([(0, -.02, .13), (0, .42, .13)], [.035, .01], uni("aig", (.85, .02, .03), .4), cotes=8)])
    ca.matrix_world = mat4((0, -.34, 1.75), rot(90, 0, 0))
    ai = ca.children[2]
    PL = []
    for s in (-1, 1):
        PL.append(famille("plateau", [revolution([(0, 0), (1.15, .0), (1.32, .10), (1.34, .10), (1.18, -.05), (0, -.05)], la, cotes=72)] + [tube([(1.25 * math.cos(a), 1.25 * math.sin(a), .08), (0, 0, 2.1)], .018, la, cotes=6) for a in (.5, 2.6, 4.71)]))
    F = Fumee(60, (1.0, .62, .42), .45, .4, 1.5, g=3)
    c = Camera(32)

    def image(t):
        e = t - tombe
        a = .26 * (1 - OUT(LI(e, 0, .28))) * (e > 0) + .26 * (e <= 0) + (.11 * math.exp(-4.0 * e) * math.sin(e * 15) if e > 0 else 0)
        # a > 0 : la voiture pèse, son plateau (droite) est en bas
        fl.matrix_world = mat4((0, 0, 3.05), rot(0, math.degrees(a), 0))
        ai.rotation_euler = (0, 0, -a * 2.2)
        q = []
        for s, p in zip((-1, 1), PL):
            x, z = s * 1.72 * math.cos(a), 3.05 - s * 1.72 * math.sin(a)
            p.matrix_world = mat4((x, 0, z - 2.1), rot(0, -a * 20, 0))
            q.append(V(x, 0, z - 2.1))
        h = 5.5 * max(0, -e / tombe) ** 1.0 if e < 0 else 0
        ec = 1 - .30 * math.exp(-7 * e) * math.cos(e * 24) if e > 0 else 1.06
        en.pose(q[0] + V(0, 0, .03 + h), rot(0, -a * 20, 0), 1.0, tour=-40, ecrase=ec, plie=.15 * math.exp(-4 * max(e, 0)) * math.sin(max(e, 0) * 20))
        v.matrix_world = mat4(q[1] + V(0, 0, .02 + .10 * max(0, math.sin(LI(e, .0, .30) * np.pi))), rot(0, -a * 20, 90 + 32), .52)
        F.eclate(q[0] + V(0, 0, .1), e, 1.9, .10, .45, .5, .9, .1, .25)
        u = t / d
        c.pose((-1.3 + .8 * u, -10.8 + .9 * u, 2.2), (0, 0, 1.42), focale=32, tremble=1.0 * math.exp(-5 * max(e, 0)) * (e > 0) + .1, t=t, roulis=0)
        return dict(plaque=tuple(q[0] + V(0, 0, .2)), voiture=tuple(q[1] + V(0, 0, 1.0)), cadran=(0, -.4, 1.75))
    return image


# ------------------------------------------------------------------ 3 : personne ne l'a jamais retrouvé
def loupe():
    la, ma = metal("loupe_l", (.95, .62, .20), .18, 0, .1), bois("manche", (.42, .12, .05), (.20, .05, .02), 5, axe=2)
    g = Mat("lentille")
    f = g.n("LayerWeight", .3, sortie=1)
    g.fin(g.n("MixShader", g.math("ADD", .10, g.math("MULTIPLY", f, .5)), g.n("BsdfTransparent", (.88, .97, 1)), g.n("BsdfGlossy", (.9, .97, 1.0), .04)))
    o = sphere((0, 0, 0), .29, g.m, s=40)
    o.scale = (1, .16, 1)
    a = np.linspace(0, 6.2832, 49)
    return famille("loupe", [o, tube(np.stack([.30 * np.cos(a), 0 * a, .30 * np.sin(a)], 1), .032, la, cotes=12), tube([(0, 0, -.30), (0, 0, -.40)], .04, la, cotes=14), tube([(0, 0, -.38), (0, 0, -.56), (0, 0, -.80)], [.045, .055, .050], ma, cotes=14)])


def affiche():
    """Avis de recherche sans un mot : le portrait du couvercle et de son flamant, sur un poteau."""
    b = bois("poteau_a", (.48, .27, .12), (.28, .14, .06), 3, axe=2)
    pa = Mat("papier_a")
    p = pos(pa, 1, True)
    pa.fin(pa.principe(pa.melange(pa.plage(pa.bruit(p, 3, 5, .6), .35, .7), (.98, .90, .70), (.86, .70, .44)), .9))
    n = 24
    u, v = np.meshgrid(np.linspace(-.62, .62, n), np.linspace(-.82, .82, n))
    pap = maillage("papier", np.stack([u, -.07 - .05 * np.maximum(0, (u + v) / 1.4) ** 3 - .010 * np.sin(u * 7) * np.sin(v * 5), v], -1).reshape(-1, 3), grille(n, n), pa.m)
    en = Engin()
    en.pose((-.02, -.15, -.50), rot(20, 0, 0) , .40, tour=-20)
    en.p.e.scale = (.40, .16, .40)
    en.f.o.scale = (.52, .16, .52)
    en.f.o.location = (-.05, -.17, -.40)
    cl = metal("clou", (.7, .7, .7), .3)
    L = [tube([(0, .05, -2.3), (0, .05, 1.0)], .085, b, cotes=14), boite((0, 0, 0), (1.40, .10, 1.82), b, biseau=.02), pap, en.p.e, en.f.o] + [sphere((x, -.09, z), .03, cl, s=12) for x in (-.55, .55) for z in (-.74, .74)]
    M = [o.matrix_basis.copy() for o in L]
    f = famille("affiche", L)
    for o, m in zip(L, M):
        o.matrix_basis = m
    return f


def cherche(d, vu=1.25):
    """Trous partout, pelles, avis de recherche ; il inspecte à la loupe, puis te regarde : un œil énorme."""
    h = nevada("jour", .36, g=9, plat=4.0, josues=12)
    K = 2.3
    sa, lo, af = savant(), loupe(), affiche()
    af.matrix_world = mat4((-1.15, .55, 2.02), rot(0, -4, 10), 1.0)
    te, no = uni("terre_t", (.52, .20, .08), .95), uni("trou_t", (.06, .018, .012), 1)
    r = np.random.default_rng(5)
    T_ = [(1.9, 2.6), (-2.6, 3.6), (.3, 5.2), (3.3, 6.2), (-3.9, 7.5), (1.4, 9.0), (-.9, 11.5), (4.8, 11.0), (.6, -1.55), (-4.5, 13), (2.6, 14.5)]
    me, fe = bois("manche_p", (.75, .46, .20), (.5, .28, .1), 3, axe=2), metal("pelle_f", (.45, .5, .56), .3, 0, .3)
    for i, (x, y) in enumerate(T_):
        o = revolution([(.0, .012), (.46, .012), (.52, .10), (.66, .15), (.90, .02)], te, cotes=40)
        z = lit_co(o)
        z[:, 2] += .05 * (bruit2(z[:, 0] * 5 + i, z[:, 1] * 5) - .5) * (np.hypot(z[:, 0], z[:, 1]) > .48)
        bouge(o, z)
        o.location = (x, y, float(h(np.array(x), np.array(y))) + .0)
        q = disque(.47, no, .018, 40)
        q.location = o.location
        m = revolution([(0, .55), (.20, .50), (.36, .28), (.55, 0)], te, cotes=26)
        m.location = (x + .95, y + .35, o.location[2])
        if i % 2 == 0:
            p = famille("pelle", [tube([(0, 0, .25), (0, 0, 1.35)], .03, me, cotes=8), tube([(-.12, 0, 1.38), (.12, 0, 1.38)], .03, me, cotes=8), boite((0, 0, .10), (.26, .03, .36), fe, biseau=.012)])
            p.matrix_world = mat4(V(x + .95, y + .25, o.location[2] + .45), rot(8, 14 - i * 3, 20 * i), 1.0)
    gr = uni("iris", (.16, .42, .30), .15, Coat_Weight=1)
    oe, ir, pu = sphere((0, 0, 0), .245, uni("blanc_g", (.97, .97, .95), .1, Coat_Weight=.6), s=40), sphere((0, 0, 0), .135, gr, s=32), sphere((0, 0, 0), .075, uni("pup_g", (.005, .005, .006), .05, Coat_Weight=1), s=28)
    F = Fumee(40, (.98, .60, .34), .4, .3, 1.5, g=3)
    c = Camera(32)

    def image(t):
        k = SS(t, vu - .10, vu + .16)
        ba = math.sin(t * 5.5) * (1 - k)
        P = V(.78 - .1 * k, -.35, .392 * K - .05 * (1 - k))
        ph = t * 9
        m = 1 - SS(t, vu - .35, vu - .15)
        pi = ((-.085, .10 * math.sin(ph) * m, -.33 + .05 * max(0, math.cos(ph)) * m), (.085, -.10 * math.sin(ph) * m, -.33 + .05 * max(0, -math.cos(ph)) * m))
        R = rot(-16 * (1 - k), 0, 180 + 52 * (1 - k) + 8 * ba)
        tete = (20 * (1 - k) - 2, 7 * k * math.sin(t * 9) * .6, 0)
        md = MIX(V(.26, .34, .06), V(.19, .33, .18), k)
        sa.pose(P, R, K, ((-.24, .10, .05 + .25 * k), md, *pi), bouche=.15 + .45 * k, yeux=1.0 + .25 * k, regard=(.0, -.4 * (1 - k)), sourcil=.2 + .6 * k, tete=tete)
        ma = np.array(R @ Vector(md)) * K + P
        Rl = MIX(0, 1, k)
        # la loupe : devant le sol, puis devant son œil
        le = ma + np.array(R @ Vector(MIX(V(-.02, .10, .28), V(-.125, .02, .37), k))) * K * .8
        Ml = mat4(le, rot(-28 * (1 - k), 10 * (1 - k) + 14 * k, 52 * (1 - k)), 1.0 * (1 + .12 * math.exp(-8 * max(0, t - vu - .1)) * (t > vu + .1)))
        lo.matrix_world = Ml
        g = BACK(LI(t, vu + .02, vu + .20))
        rg = .05 * math.sin(max(0, t - vu - .35) * 7)
        oe.matrix_world = Ml @ mat4((0, -.01, 0), None, 1) @ Matrix.Diagonal((g + .001, .20, g + .001, 1))
        ir.matrix_world = Ml @ mat4((rg, -.055, 0)) @ Matrix.Diagonal((g + .001, .12, g + .001, 1))
        pu.matrix_world = Ml @ mat4((rg * 1.1, -.070, 0)) @ Matrix.Diagonal((g + .001, .10, g + .001, 1))
        for o in (oe, ir, pu):
            o.hide_render = bool(g < .02)
        F.jet((.7, -.2, .1), (-.4, -.1, .3), t, .9, .05, .3, .4 * m, .6)
        u = t / d
        pose_cam(c, t, (0, (-.9, -8.6, 2.3), (-.02, 0, 1.72)), (vu - .15, (-.5, -7.9, 2.1), (.02, 0, 1.75)), (vu + .35, (.15, -6.3, 2.1), (.18, 0, 1.80)), (d, (.25, -6.0, 2.1), (.20, 0, 1.82)))
        return dict(loupe=tuple(le), affiche=(-1.15, .4, 2.0))
    return image


# ------------------------------------------------------------------ 4 : Nevada, 1957 ; une bombe dans un puits
ZF = -12.6                                                                    # milieu de la chambre, tout au fond


def larg_puits(z):
    """Demi-largeur du trou à chaque profondeur : tuyau droit, puis petite chambre ronde."""
    z = np.asarray(z, float)
    return np.where(z > ZF + 1.15, .84, np.sqrt(np.maximum(1.42 ** 2 - (z - ZF) ** 2, 0)))


def demi_rev(P, mat, n=40):
    """Surface de révolution, moitié arrière seulement (y ≥ 0)."""
    P = np.asarray(P, float)
    a = np.linspace(0, np.pi, n)
    return maillage("demi", np.stack([P[:, :1] * np.cos(a), P[:, :1] * np.sin(a), P[:, 1:] * np.ones((1, n))], -1).reshape(-1, 3), grille(n, len(P)), mat)


def coupe_puits(h, bas=-20.0):
    """Le sol coupé au couteau (plan y = 0), le puits et sa chambre, des fossiles dans les couches."""
    m = Mat("couches_s")
    p = pos(m)
    b = m.bruit(p, .5, 6, .6)
    z = m.math("ADD", m.n("SeparateXYZ", p, sortie=2), m.math("MULTIPLY", b, 1.5))
    f = m.plage(z, bas, .6, lisse=False)
    c = m.rampe(f, (0, (.10, .03, .07)), (.18, (.26, .07, .10)), (.30, (.52, .13, .08)), (.42, (.76, .26, .07)), (.54, (.42, .09, .07)), (.66, (.92, .46, .16)), (.78, (.66, .20, .08)), (.90, (1.0, .62, .30)), (1, (.95, .47, .20)))
    g = m.bruit(p, 7, 6, .68)
    v = m.n("TexVoronoi", Vector=p, Scale=2.2, sortie=0)
    c = m.melange(m.math("MULTIPLY", m.plage(v, .22, .16), .55), c, (.95, .68, .46))
    c = m.melange(m.math("MULTIPLY", m.plage(g, .5, .75), .35), c, (.14, .04, .04))
    ma = m.fin(m.principe(c, .9, normale=relief_(m, m.math("ADD", g, b), .5, .06), emission=c, force=.10))
    nz, nx = 220, 60
    Z = np.linspace(0, 1, nz)[:, None]
    u = np.linspace(0, 1, nx)[None] ** 1.6
    for s in (-1, 1):
        zz = .0 + bas * Z
        w = larg_puits(zz)
        X = s * (w + (16 - w) * u)
        top = h(X[:1], np.zeros((1, nx))) if h else np.zeros((1, nx))
        maillage("coupe", np.stack([X, 0 * X, zz + top * (1 - Z) ** 6], -1).reshape(-1, 3), grille(nx, nz)[:, ::s], ma)
    q = np.linspace(-.02, ZF + 1.15, 40)
    demi_rev(np.stack([np.full(40, .84), q], 1), metal("tuyau_i", (.34, .40, .46), .4, 0, .5))
    q = np.linspace(ZF + 1.15, ZF - 1.42, 40)
    demi_rev(np.stack([larg_puits(q), q], 1), beton("chambre", (.50, .47, .44)))
    for s in (-1, 1):
        boite((s * .88, -.02, (ZF + 1.15) / 2), (.09, .10, -ZF - 1.15), metal("tranche_t", (.62, .68, .74), .3, 0, .2))
    os_ = uni("os", (.98, .90, .74), .6)
    for x, z, k in ((-3.0, -4.4, .62), (3.5, -9.0, .8), (-2.4, -14.6, .5), (2.3, -2.6, .36)):   # ammonites
        a = np.linspace(.3, 5.2 * np.pi, 90)
        r = k * .075 * np.exp(.155 * a) * .92
        tube(np.stack([x + r * np.cos(a), -.04 - 0 * a, z + r * np.sin(a)], 1), r * .30 + .008, os_, cotes=10)
    x = np.linspace(0, 1, 26)                                                  # un reptile marin (le fossile emblème du Nevada)
    sq = np.stack([-4.7 + 2.9 * x, -.05 + 0 * x, -9.2 + .42 * np.sin(x * 3.6)], 1)
    for i, q in enumerate(sq):
        sphere(tuple(q), .035 + .06 * math.sin(math.pi * min(1, x[i] * 1.15)), os_, s=12)
        if 5 < i < 20:
            l = .52 * math.sin((i - 4) / 17 * np.pi)
            tube([q, q + V(-.06, -.03, -l * .6), q + V(.05, 0, -l)], .022, os_, cotes=6)
    fuseau([(-1.85, -.05, -9.36), (-1.55, -.05, -9.38), (-1.10, -.05, -9.50)], [.16, .18, .03], [.10, .12, .03], os_, haut=(0, 1, 0), n=16)
    sphere((-1.62, -.22, -9.32), .05, uni("orb", (.05, .02, .02), .6), s=14)
    for i, (a, b_) in enumerate(((7, -.55), (18, -.42))):
        tube([sq[a], sq[a] + V(.12, -.03, b_), sq[a] + V(.34, -.03, b_ - .32)], [.07, .06, .02], os_, cotes=8)


def collerette(z=0.0, e=.28):
    """Dalle et tuyau vus en coupe (moitié arrière)."""
    boite((-1.5, 1.06, z + .03), (1.24, 2.1, .24), beton("dalle_p", (.66, .62, .55)), biseau=.03)
    boite((1.5, 1.06, z + .03), (1.24, 2.1, .24), beton("dalle_p2", (.66, .62, .55)), biseau=.03)
    boite((0, 1.55, z + .03), (1.9, 1.2, .24), beton("dalle_p3", (.66, .62, .55)))
    ac = metal("colle_s", (.50, .54, .60), .3, 0, .3)
    demi_rev([(.84, z), (.84, z + e), (1.10, z + e), (1.10, z + e - .12), (.95, z + e - .14), (.95, z)], ac)


class Bombe:
    """L'engin d'essai : une grosse boule à boulons, des fils, un voyant rouge (rien de réaliste)."""

    def __init__(self, r=.60):
        v, j, n = peinture("bo_v", (.10, .30, .18), .3), uni("bo_j", (1.0, .60, .0), .35), uni("bo_n", (.02, .02, .025), .4)
        self.vo = uni("voyant", (1.0, .02, .01), .2, emission=3.0)
        L = [sphere((0, 0, 0), r, v, s=56), revolution([(r * 1.0, -.10), (r * 1.04, -.08), (r * 1.04, .08), (r * 1.0, .10)], j, cotes=64), revolution([(0, r * .9), (.20, r * .9), (.20, r + .10), (0, r + .10)], n, cotes=28)]
        for i in range(8):
            a = i / 8 * 6.2832
            L.append(sphere((r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), 0), .045, n, s=12))
        for a, c in ((-1.0, (.9, .05, .03)), (-1.9, (.05, .35, .85)), (-2.3, (.95, .75, .05))):
            d = V(math.cos(a), math.sin(a), 0)
            L.append(tube([V(0, 0, r + .08) + d * .1, d * r * .62 + V(0, 0, r * .95), d * r * 1.06 + V(0, 0, r * .45), d * r * 1.02 + V(0, 0, .06)], .028, uni("fil_b", c, .4), cotes=8))
        L += [sphere((-.02, -r * .90, r * .44), .085, self.vo, s=20), rond(.09, .018, n)]
        L[-1].location, L[-1].rotation_euler = (-.02, -r * .89, r * .43), (1.1, 0, 0)
        L += [tube([(.0, 0, r + .1), (0, 0, r + .22)], .05, n, cotes=10)]
        self.e, self.r = famille("bombe", L), r

    def voyant(self, k):
        next(n for n in self.vo.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = float(k)


def derrick(h=5.6, coul=(.95, .40, .02)):
    """Tour de levage à quatre pieds, poulie au sommet."""
    m, al = peinture("der", coul, .3), metal("pou", (.8, .8, .82), .25)
    L, B = [], [(-1.7, .35), (1.7, .35), (1.7, 3.0), (-1.7, 3.0)]
    q = lambda i, z: V(B[i % 4][0] * (1 - .86 * z / h), B[i % 4][1] * (1 - .86 * z / h) + .0 * z, z)
    for i in range(4):
        L.append(tube([q(i, 0), q(i, h)], .075, m, cotes=8))
        for a, b in ((0, 1.9), (1.9, 3.5), (3.5, 4.8)):
            L += [tube([q(i, a), q(i + 1, b)], .032, m, cotes=6), tube([q(i + 1, a), q(i, b)], .032, m, cotes=6), tube([q(i, b), q(i + 1, b)], .042, m, cotes=6)]
    L += [boite((0, .2, h + .05), (.62, .9, .12), m, biseau=.02)]
    o = revolution([(0, -.06), (.24, -.06), (.17, 0), (.24, .06), (0, .06)], al, cotes=36)
    o.rotation_euler, o.location = (math.pi / 2, 0, 0), (-.24, 0, h - .05)
    return famille("derrick", L + [o])


def nevada_(d, sous=1.40, pose_=3.35):
    """Plan-grue : le chantier dans le désert, puis on plonge sous terre avec la bombe."""
    h = nevada("matin", .36, g=12, couper=0.0, plat=4.2, josues=12, trou=(0, 0, .95))
    coupe_puits(h)
    collerette()
    derrick()
    bo = Bombe()
    ca, pk = caravane(), pickup()
    ca.matrix_world = mat4((-4.1, 8.0, 0), rot(0, 0, 10), 1.1)
    cable = tube([(0, 0, 0), (0, 0, 1)], .028, uni("cable_d", (.05, .05, .06), .5), cotes=8)
    fl = Flamant()
    sa, so = savant(), soudeur(masque=False)
    F = Nuage(7, g=8)
    lu = lampe((0, -1.4, -5), 60, (1, .80, .52), .5)
    la2 = lampe((-3, -6, ZF + 2), 420, (1, .72, .45), 1.5)
    la3 = lampe((3.5, -5, -5), 300, (.60, .72, 1.0), 1.5)
    c = Camera(30)
    K = 1.55

    def image(t):
        # la camionnette rouge arrive, le flamant debout dans la benne
        u = OUT(LI(t, -.45, 1.30))
        x = MIX(9.0, 3.1, u)
        y = 4.2
        pk.matrix_world = mat4((x, y, .02 + .035 * abs(math.sin(t * 17)) * (1 - u)), rot(0, 1.6 * (1 - u) * math.sin(t * 15), 12), 1.0)
        fl.pose(pk.matrix_world @ mat4((1.35, 0, .70), None, .95), plie=.28 * (1 - u) * 1.2 * -1 + .25 * math.exp(-4 * max(0, t - 1.0)) * math.sin(max(0, t - 1.0) * 14), tourne=180)
        F.couronne((x + 3.0, y, 0), .7, .42 * (1 - u) + .02, t * 3, .5)
        # la bombe descend
        z0 = 2.35 + .05 * math.sin(t * 4)
        k = LI(t, 1.25, pose_)
        zb = MIX(z0, ZF - .78, k * k * (3 - 2 * k) * .35 + .65 * k) if t < pose_ else ZF - .78 + .16 * abs(math.sin((t - pose_) * 14)) * math.exp(-9 * (t - pose_))
        xb = .10 * math.sin(t * 5.2) * (1 - .55 * k)
        bo.e.matrix_world = mat4((xb, 0, zb), rot(0, 9 * math.sin(t * 5.2 + .6) * (1 - .6 * k), 22 * math.sin(t * 1.3)), 1.0)
        bo.voyant(8 if math.sin(t * 15) > 0 else .6)
        a = V(xb, 0, zb + bo.r + .2)
        q = np.array([a, [0, 0, 5.5]])
        n = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        bouge(cable, (q[:, None] + .028 * np.stack([np.cos(n), np.sin(n), 0 * n], 1)[None]).reshape(-1, 3))
        lu.location = (.0, -1.6, zb + .5)
        sa.pose((-2.35, 1.5, .392 * K + .12), rot(4, 0, 180 + 70 - 20 * SS(t, .3, .9)), K, ((-.15, .22, .18), (.30, .20 + .05 * math.sin(t * 8), .36), (-.08, 0, -.33), (.08, 0, -.33)), bouche=.3 + .2 * abs(math.sin(t * 9)), tete=(18 * SS(t, 1.3, 2), 0, 0), yeux=1.1)
        so.pose((2.35, 2.2, .392 * K + .02), rot(0, 0, 180 - 60), K, ((-.16, .22, .30 + .06 * math.sin(t * 9)), (.18, .22, .12 - .06 * math.sin(t * 9)), (-.09, .04, -.33), (.09, -.05, -.33)), bouche=.1, yeux=.9)
        w = SS(t, sous - .05, pose_ - .05)
        zc = MIX(2.35, ZF + 1.0, w)
        c.pose((-1.3 + 1.3 * LI(t, 0, 2.2), -13.2 + 2.4 * SS(t, 0, 1.5) + 1.6 * w, zc + .55 * (1 - w)), (.0 + .15 * (1 - w), 0, zc), focale=30, tremble=.10 + 1.4 * math.exp(-7 * max(0, t - pose_)) * (t > pose_), t=t)
        return dict(bombe=(xb, 0, zb), derrick=(0, 0, 5.6), camion=(x, y, 2))
    return image


# ------------------------------------------------------------------ 5 : on soude le couvercle (et le flamant tombe dessus)
def soude(d, plante=1.42):
    nevada("soir", .30, g=15, plat=4.5, trou=(0, 0, .9), josues=12)
    H_ = puits()
    en = Engin()
    so, sa = soudeur(), savant()
    K = 1.95
    me = metal("torche", (.75, .55, .25), .3)
    to = famille("torche", [tube([(0, 0, 0), (.0, .10, .05), (0, .42, .16)], [.016, .024, .034], me, cotes=10), tube([(0, .42, .16), (0, .60, .10), (.10, 1.1, -.5), (.4, 1.6, -1.0)], .022, uni("tuyau_g", (.85, .04, .03), .5), cotes=8)])
    et, hal = Etincelles(330, (1, .62, .22), 11, g=7), lampe((0, 0, 0), 300, (.60, .78, 1.0), .05)
    arc = sphere((0, 0, 0), .050, brille("arc", (.80, .92, 1.0), 26), s=16)
    na = 90
    m = Mat("cordon")
    k = m.attr("c")
    m.fin(m.principe((.30, .31, .34), .4, .8, emission=m.rampe(k, (0, (.6, .01, .0)), (.5, (1, .22, .02)), (1, (1, .75, .35))), force=m.math("MULTIPLY", k, 6.0)))
    co = maillage("cordon", np.zeros((na * 8, 3)), np.array([(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(na - 1) for j in range(8)]), m.m, attrs=("c",))
    pk = pickup()
    pk.matrix_world = mat4((4.6, 7.2, 0), rot(0, 0, 16))
    ca = caravane()
    ca.matrix_world = mat4((-3.7, 7.0, 0), rot(0, 0, -8))
    F = Fumee(50, (1, .80, .66), .35, .5, 2, g=3)
    F2 = Fumee(46, (.98, .60, .38), .5, .4, 2, g=5)
    c = Camera(32)

    def image(t):
        a0 = -2.55
        a = a0 + 1.55 * t / d                                                  # la torche suit le bord du couvercle
        an = np.linspace(-np.pi * 1.25, a, na)
        j = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        r = .030 + .008 * np.sin(an * 90)
        R_ = 1.03 + r[:, None] * np.cos(j)
        bouge(co, np.stack([R_ * np.cos(an)[:, None], R_ * np.sin(an)[:, None], H_ + .02 + r[:, None] * np.sin(j)], -1).reshape(-1, 3), c=np.repeat(np.exp(-(a - an) / .30), 8))
        p = V(1.06 * math.cos(a), 1.06 * math.sin(a), H_ + .05)
        fl = .6 + .4 * math.sin(t * 97) * math.sin(t * 61)
        arc.location, arc.scale = p, (.7 + .6 * fl,) * 3
        hal.location, hal.data.energy = p + V(.1 * math.cos(a), -.30, .28), 190 * fl
        et.jet(p, V(.6 * math.cos(a) + .25, .6 * math.sin(a) - 1.2, 2.3), t, .62, .55, -7, .030)
        F.jet(p + V(0, 0, .1), (.1, .05, .9), t, 1.2, .05, .30, .55, .25)
        e = t - plante
        en.pose((0, 0, H_), None, 1, tour=212, df=(0, 0, H_ + EP + (.52 - .10 * SS(t, .7, plante - .2)) * (1 - LI(t, plante - .14, plante) ** 2)), ecrase=1 - .26 * math.exp(-6 * e) * math.cos(e * 24) if e > 0 else 1, plie=.10 * math.sin(t * 9) * (e < 0) + (.16 * math.exp(-4 * e) * math.sin(e * 22) if e > 0 else 0))
        F2.eclate((0, 0, H_ + EP), e, .9, .05, .22, .5, .6, .1, .2)
        # soudeur, accroupi à gauche
        B = V(-1.95, -1.05, .30 * K + .03)
        R = rot(-22, 0, -62 + 10 * t / d)
        Ri = np.array(R).T
        mn = lambda q: tuple(Ri @ (np.asarray(q, float) - B) / K)
        ma = p + V(-.42, -.14, .17)
        so.pose(B, R, K, (mn(ma + V(-.22, .10, .10)), mn(ma), (-.10, .20, -.20), (.10, -.06, -.26)), tete=(12, 0, 0), bouche=0)
        di = Vector(ma - p)
        to.matrix_world = Matrix.Translation(Vector(p + V(0, 0, .01))) @ di.to_track_quat("Y", "Z").to_matrix().to_4x4()
        # le scientifique, derrière, tient le flamant puis le plante et le tapote
        w = SS(t, plante + .12, plante + .32)
        Bs = V(.62, .44, .392 * K + H_ + EP - .10 * LI(t, plante - .14, plante) * (1 - w))
        Rs = rot(-9 * LI(t, plante - .2, plante) * (1 - w), 0, 180 - 42)
        Rt = np.array(Rs).T
        ms = lambda q: tuple(Rt @ (np.asarray(q, float) - Bs) / K)
        zf = H_ + EP + .92 + (.52 - .10 * SS(t, .7, plante - .2)) * (1 - LI(t, plante - .14, plante) ** 2)
        hg, hd = V(.02, .28, zf), V(.30, .02, zf)
        t1 = hd + V(.0, .06, .20 + .12 * abs(math.sin((t - plante) * 11)))
        sa.pose(Bs, Rs, K, (ms(hg + V(.10, .2, -.1) * w), ms(MIX(hd, t1, w)), (-.08, .02, -.33), (.08, 0, -.33)), bouche=.15 + .5 * w, yeux=1.05, regard=(-.25, .2), sourcil=.1 + .4 * w, tete=(6, 5 * w, 0))
        u = t / d
        pose_cam(c, t, (0, (-1.3, -6.5, 2.1), (-.42, 0, 1.15)), (d, (-.1, -6.3, 2.25), (-.25, 0, 1.25)))
        return dict(soudure=tuple(p), flamant=(0, 0, H_ + 1.6), couvercle=(0, -1, H_))
    return image


# ------------------------------------------------------------------ 6 : le calcul
def calcul(d, saute=1.36):
    """Au tableau : le petit dessin à la craie s'envole tout seul ; il se retourne, la craie casse."""
    rendu(.25)
    studio((.02, .10, .12), (.01, .04, .05), (.75, .82, .85), .55, (.05, .20, .22))
    mur = Mat("lattes")
    p = pos(mur)
    x = mur.n("SeparateXYZ", p, sortie=None).outputs[0]
    f = mur.math("FRACT", mur.math("MULTIPLY", x, 2.2))
    mur.fin(mur.principe(mur.melange(mur.plage(mur.bruit(p, 1.2, 5), .35, .7), (.95, .56, .16), (.80, .40, .09)), .6, normale=relief_(mur, mur.plage(f, .0, .06), .6, .05)))
    maillage("mur", [(-7, 1.2, -1), (7, 1.2, -1), (7, 1.2, 9), (-7, 1.2, 9)], [(0, 1, 2, 3)], mur.m, lisse=False)
    so_ = bois("parquet", (.40, .19, .08), (.22, .09, .035), .8, axe=0)
    boite((0, -2, -.1), (14, 7, .2), so_)
    boite((0, 1.14, .12), (14, .10, .24), uni("plinthe", (.96, .90, .78), .4), biseau=.02)
    tb = Mat("ardoise")
    p = pos(tb)
    b = tb.plage(tb.bruit(tb.n("Mapping", p, Scale=(1, 1, 2.4)), 1.6, 7, .65), .42, .75)
    tb.fin(tb.principe(tb.melange(tb.math("MULTIPLY", b, .30), (.010, .105, .075), (.42, .55, .50)), .8))
    CX, CZ, LX, LZ = -.18, 2.55, 3.5, 3.5
    boite((CX, 1.10, CZ), (LX, .08, LZ), tb.m)
    bo = bois("cadre_t", (.55, .28, .10), (.32, .14, .05), 2, axe=2)
    for s in (-1, 1):
        boite((CX + s * (LX / 2 + .07), 1.07, CZ), (.15, .18, LZ + .29), bo, biseau=.02)
        boite((CX, 1.07, CZ + s * (LZ / 2 + .07)), (LX + .29, .18, .15), bo, biseau=.02)
    boite((CX, .95, CZ - LZ / 2 - .03), (LX, .24, .05), bo, biseau=.01)
    yb = 1.045
    cr = {}
    for n, k in (("blanc", (.95, .96, .92)), ("rose", (1.0, .22, .42)), ("jaune", (1.0, .78, .16)), ("bleu", (.35, .78, 1.0))):
        m = Mat("craie_" + n)
        q = m.plage(m.bruit(pos(m), 34, 3, .7), .30, .50, .25, 1)
        cr[n] = m.fin(m.n("MixShader", q, m.n("BsdfTransparent"), m.principe(k, .95, emission=k, force=.35)))

    def trait(P, k="blanc", r=.022, n=None):
        P = np.asarray(P, float)
        t_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        s = np.linspace(0, t_[-1], n or max(6, int(t_[-1] / .03)))
        X, Z = np.interp(s, t_, P[:, 0]), np.interp(s, t_, P[:, 1])
        w = .010 * (bruit2(s * 7, 0 * s + P[0, 0] * 9) - .5)
        o = tube(np.stack([X + w, yb + 0 * X, Z + w], 1), r, cr[k], cotes=6)
        o.scale = (1, 1, 1)
        return o
    cer = lambda x, z, r, a0=0, a1=6.5, n=40, e=1.0: np.stack([x + r * np.cos(np.linspace(a0, a1, n)), z + e * r * np.sin(np.linspace(a0, a1, n))], 1)
    X0, Z0 = -1.05, 2.30
    trait([(X0 - .75, Z0), (X0 - .26, Z0), (X0 - .26, 1.30), (X0 - .38, 1.14), (X0 - .30, .95), (X0, .88), (X0 + .30, .95), (X0 + .38, 1.14), (X0 + .26, 1.30), (X0 + .26, Z0), (X0 + .78, Z0)])
    trait(cer(X0, 1.13, .15), "jaune")
    ray = [trait([(X0 + .19 * math.cos(a), 1.13 + .19 * math.sin(a)), (X0 + .30 * math.cos(a), 1.13 + .30 * math.sin(a))], "jaune", .016) for a in (.4, 1.2, 1.95, 2.75)]
    fe = [trait([(X0 + x, 1.42), (X0 + x, 2.14)], "jaune", .018) for x in (-.13, .0, .13)] + [trait([(X0 + x - .07, 2.04), (X0 + x, 2.16), (X0 + x + .07, 2.04)], "jaune", .018) for x in (-.13, 0, .13)]
    # une courbe qui grimpe, et des formules illisibles (gribouillis)
    trait([(.20, 3.95), (.20, 2.72), (1.42, 2.72)], "blanc", .018)
    q = np.linspace(0, 1, 30)
    trait(np.stack([.22 + 1.10 * q, 2.76 + 1.12 * q ** 3.2], 1), "bleu", .026)
    r = np.random.default_rng(8)
    for j, z in enumerate((2.36, 2.10)):
        x = .15
        while x < 1.35:
            w = r.uniform(.07, .15)
            k = r.integers(0, 4)
            if k == 0:
                trait(cer(x + w / 2, z, w * .45, 0, 6.3, 18), r=.013)
            elif k == 1:
                trait([(x, z - .05), (x + w * .5, z + .08), (x + w, z - .05)], r=.013)
            elif k == 2:
                trait([(x, z - .02), (x + w, z - .02)], r=.013)
                trait([(x, z + .03), (x + w, z + .03)], r=.013)
            else:
                trait([(x, z + .08), (x + w * .5, z), (x + w, z + .08)], r=.013)
                trait([(x + w * .5, z), (x + w * .5, z - .09)], r=.013)
            x += w + .07
    # le dessin qui s'anime : couvercle et flamant
    e = X0
    G = [trait([(e - .42, Z0 + .03), (e + .42, Z0 + .03), (e + .42, Z0 + .15), (e - .42, Z0 + .15), (e - .42, Z0 + .03)], "blanc", .024)]
    zf = Z0 + .16
    G += [trait([(e - .05, zf), (e - .05, zf + .30)], "rose", .016), trait([(e + .04, zf), (e + .04, zf + .30)], "rose", .016),
          trait(cer(e, zf + .42, .20, 0, 6.4, 40, .62), "rose"), trait([(e + .16, zf + .47), (e + .28, zf + .58), (e + .25, zf + .72), (e + .17, zf + .84), (e + .24, zf + .95), (e + .33, zf + .92), (e + .36, zf + .82)], "rose")]
    g = famille("dessin", G)
    fl = [trait([(X0 + x, Z0 - .05), (X0 + x * 1.25, Z0 - .05 - l)], "jaune", .026) for x, l in ((-.32, .34), (-.16, .50), (0, .62), (.16, .50), (.32, .34))]
    gf = famille("trainee", fl)
    sa = savant()
    K = 2.35
    ca = uni("baton", (.97, .97, .94), .9)
    ba, mo = tube([(0, 0, 0), (0, 0, .22)], .035, ca, cotes=10), tube([(0, 0, -.06), (0, 0, .08)], .035, ca, cotes=10)
    F = Fumee(40, (.95, .97, .95), .4, .5, 2.5, g=3)
    su = [fuseau([(0, 0, 0), (0, 0, .05), (0, 0, .13)], [.035, .032, .006], [.035, .032, .006], uni("sueur", (.45, .85, 1.0), .05, Coat_Weight=1), n=12, cotes=14) for _ in range(5)]
    # lampe et table au premier plan
    panneau((-3.2, -3.6, 5.2), (0, 1, 2.2), 2.6, 330, (1, .86, .66))
    panneau((3.6, -2.4, 3.2), (0, .5, 1.8), 1.6, 120, (.55, .78, 1))
    lampe((.4, .2, 5.0), 90, (1, .80, .5), .3)
    ab = revolution([(.05, .42), (.10, .40), (.46, .02), (.44, .0), (.08, .36)], peinture("abat", (.80, .04, .05), .25), cotes=48)
    ab.location = (1.25, .35, 4.02)
    sphere((1.25, .35, 4.05), .12, brille("ampoule", (1, .82, .5), 5), s=20)
    tube([(1.25, .35, 4.4), (1.25, .35, 9)], .02, uni("fil_l", (.02, .02, .02), .5), cotes=6)
    c = Camera(32)

    def image(t):
        e = t - saute
        k = SS(t, saute - .30, saute - .06)
        y = -.02 * abs(math.sin(t * 20)) * LI(t, .4, saute) if e < 0 else 0
        z = (.02 * math.sin(t * 60) * LI(t, .6, saute)) if e < 0 else 1.05 * OUT(LI(e, 0, .35)) + .18 * e + 1.2 * max(0, e - .62) ** 2
        g.matrix_world = mat4((X0, 0, Z0 + z), rot(0, 5 * math.sin(t * 16) * (e > 0), 0)) @ mat4((-X0, 0, -Z0))
        gf.matrix_world = mat4((X0, 0, Z0 + z * .96 - .02), None, 1) @ Matrix.Diagonal((1, 1, LI(e, 0, .15) * (1 + .2 * math.sin(t * 50)) + .001, 1)) @ mat4((-X0, 0, -Z0))
        for i, o in enumerate(fe + ray):
            o.location = (0, 0, .03 * math.sin(t * 18 + i * 2))
        P = V(.72 - .10 * k, .12 - .30 * k, .392 * K)
        R = rot(0, 0, 8 - 4 * math.sin(t * 9) * (1 - k) + (165 + 6) * k)
        Ri = np.array(R).T
        mn = lambda q: tuple(Ri @ (np.asarray(q, float) - P) / K)
        ec = V(.02 + .22 * LI(t, 0, saute - .3) + .05 * math.sin(t * 24), .88, 2.12 + .09 * math.sin(t * 31))
        md = MIX(V(*mn(ec)), V(-.30, .12, .42), k) if False else None
        g1, d1 = V(*mn(ec)), V(.20, .05, .05)                                   # de dos : il écrit de la main gauche de l'image
        g2, d2 = V(.19, .17, .37), V(-.19, .17, .37)                            # de face : les mains sur les joues
        q = 1 - k
        sa.pose(P, R, K, (tuple(MIX(V(*g1), V(-.155, .155, .39), k)), tuple(MIX(d1, V(.155, .155, .39), k)), (-.08, 0, -.33), (.08, .03, -.33)), bouche=.1 + .9 * k, yeux=1 + .45 * k, regard=(0, 0), sourcil=k, tete=(-4 * k, 5 * math.sin(t * 30) * k * math.exp(-3 * max(0, e)), 0))
        ba.hide_render = t > saute - .28
        ba.matrix_world = mat4(ec + V(0, .05, -.05), rot(-50, 20, 0), 1)
        u = max(0, t - saute + .28)
        mo.matrix_world = mat4(V(.25, .70, 2.10) + V(-.5 * u, -1.0 * u, 1.3 * u - 4.9 * u * u), rot(500 * u, 200 * u, 0), 1 if 0 < u < .65 else .001)
        F.eclate((X0, .95, Z0 + .02), e, .55, .05, .17, .7, .7, .1)
        for i, o in enumerate(su):
            v = (e - .12 * i) % .62 if e - .12 * i > 0 else -1
            s = (-1, 1)[i % 2]
            o.matrix_world = mat4(P + V(s * (.42 + .55 * v), -.25, .58 * K + .55 * v * (1.9 - 3.2 * v) + .1 * i), rot(0, s * 40, 0), 1.5 if v >= 0 and v < .55 else .001)
        u = t / d
        pose_cam(c, t, (0, (-.55, -7.3, 2.35), (-.20, 1, 2.22)), (saute - .1, (-.25, -6.9, 2.35), (-.20, 1, 2.20)), (saute + .30, (.0, -5.9, 2.35), (-.12, 1, 2.24)), (d, (.1, -5.6, 2.35), (-.10, 1, 2.26)), tremble=.1 + .6 * (e > 0) * math.exp(-5 * max(e, 0)))
        return dict(dessin=(X0, 1, Z0 + .4), courbe=(.9, 1, 3.5))
    return image


# ------------------------------------------------------------------ 7 : la caméra ultra rapide
def camera_film(vert=(.06, .22, .17)):
    """Caméra de cinéma des années 50 : boîtier, deux grosses bobines, objectif vers −y. Origine : sous le boîtier."""
    m, al, no, ro = peinture("cf", vert, .3), metal("cf_a", (.86, .86, .88), .15, 0, .05), uni("cf_n", (.015, .015, .02), .3, Coat_Weight=.5), uni("cf_r", (.90, .04, .03), .3, Coat_Weight=.4)
    L = [boite((0, .05, .52), (.72, 1.25, .92), m, biseau=.07), boite((.375, .05, .52), (.03, 1.0, .68), al, biseau=.02), boite((-.375, .05, .52), (.03, 1.0, .68), al, biseau=.02)]
    for r0, r1, y0, y1, mt in ((.27, .27, -.57, -.72, al), (.235, .235, -.70, -1.00, no), (.30, .30, -.98, -1.20, no), (.315, .315, -1.06, -1.12, ro)):
        o = revolution([(0, 0), (r0, 0), (r1, y0 - y1), (r1 * .86, y0 - y1), (r1 * .80, y0 - y1 - .05), (0, y0 - y1 - .05)], mt, cotes=56)
        o.rotation_euler, o.location = (math.pi / 2, 0, 0), (0, y0, .55)
        L.append(o)
    le = Mat("lentille_c")
    f = le.n("LayerWeight", .4, sortie=1)
    le.fin(le.principe(le.rampe(f, (0, (.01, .01, .04)), (.35, (.05, .03, .30)), (.7, (.10, .45, .60)), (1, (.9, .5, .8))), .03, 0, emission=(.10, .12, .45), force=.25, Coat_Weight=1))
    o = sphere((0, -1.14, .55), .245, le.m, s=40)
    o.scale = (1, .30, 1)
    L.append(o)
    corps = famille("camera_f", L)
    B = []
    for y, z, r in ((-.32, 1.42, .47), (.52, 1.30, .47)):
        q = [revolution([(0, -.10), (r, -.10), (r, -.075), (.10, -.07), (.10, .07), (r, .075), (r, .10), (0, .10)], al, cotes=64), revolution([(.1, -.065), (r * .82, -.065), (r * .82, .065), (.1, .065)], no, cotes=48)]
        for i in range(3):
            a = i / 3 * 6.2832
            for s in (-1, 1):
                h = revolution([(0, 0), (.115, 0), (.115, .012), (0, .012)], no, cotes=24)
                h.location = (.26 * math.cos(a), .26 * math.sin(a), s * .101 - .006)
                q.append(h)
        b = famille("bobine", q)
        b.parent = corps
        B.append((b, mat4((0, y, z), rot(0, 90, 0))))
    for s in (-.32, .52):
        o = boite((0, s, 1.08), (.14, .16, .40), m, biseau=.02)
        o.parent = corps
    return corps, B


def camera(d, tourne=2.18):
    """On la braque sur le couvercle ; puis les bobines s'affolent et la pellicule déborde."""
    nevada("jour", .34, g=21, plat=5.0, trou=(0, 0, .9), josues=12)
    H_ = puits()
    en = Engin()
    en.pose((0, 0, H_), None, 1, tour=68)
    Y = 4.4
    cf, B = camera_film()
    K = 2.0
    b = metal("pied_cf", (.60, .36, .16), .4, 0, .2)
    for a in (.5, 2.64, 4.71):
        tube([(0, Y, 1.42), (1.0 * math.cos(a), Y + .9 * math.sin(a), .0)], [.06, .045], b, cotes=10)
    revolution([(0, 1.30), (.20, 1.30), (.22, 1.50), (0, 1.50)], b, cotes=30).location = (0, Y, 0)
    sa = savant()
    boite((-1.0, Y + .95, .30), (1.2, .8, .62), bois("caisse_b", (.72, .46, .20), (.50, .28, .10), 2), biseau=.02)
    pel = Mat("pellicule")
    v, u_ = pel.attr("v"), pel.attr("u")
    bord = pel.math("MAXIMUM", pel.plage(v, .20, .18), pel.plage(v, .80, .82))
    tr = pel.math("MULTIPLY", bord, pel.math("MULTIPLY", pel.math("GREATER_THAN", pel.math("FRACT", pel.math("MULTIPLY", u_, 4.0)), .5), pel.math("MULTIPLY", pel.plage(v, .05, .06), pel.plage(v, .95, .94))))
    im_ = pel.math("MULTIPLY", pel.math("SUBTRACT", 1.0, bord), pel.math("GREATER_THAN", pel.math("FRACT", u_), .14))
    k = pel.melange(im_, (.02, .012, .015), pel.melange(pel.math("FRACT", pel.math("MULTIPLY", u_, .5)), (.95, .46, .14), (.15, .55, .62)))
    k = pel.melange(tr, k, (.95, .90, .80))
    pel.fin(pel.principe(k, .18, emission=k, force=.15, Coat_Weight=.8))
    n = 420
    ru = maillage("ruban", np.zeros((n * 2, 3)), grille(2, n), pel.m, attrs=("u", "v"))
    c = Camera(34)
    F = Filantes_ = None
    et = Etincelles(70, (1, .8, .35), 6, g=4)

    def image(t):
        a = BACK(LI(t, .10, .62))
        lac, tan = MIX(75, 0, a), MIX(16, -6, a)
        e = max(0, t - tourne)
        vi = 2.2 * math.sin(t * 50) * (e > 0) * .25
        M = mat4((.012 * math.sin(t * 77) * (e > 0), Y, 1.50), rot(tan * -1 + vi, 0, lac))
        cf.matrix_world = M
        ang = t * 120 + 2600 * (e - .16 * (1 - math.exp(-e / .16)))
        for o, m in B:
            o.matrix_local = m @ rot(0, 0, ang).to_4x4()
        # la pellicule jaillit de l'arrière et retombe en boucles devant
        s = np.linspace(0, 1, n)
        L = 15.0 * OUT(LI(e, 0, .95)) + .01
        l = s * L
        p0 = np.array(M @ Vector((.42, -.15, 1.55)))
        R = .55 + .25 * np.sin(l * .9)
        X = p0[0] + .55 * np.minimum(l, 1.6) + .55 * np.sin(l * 1.9) * SS(l, .8, 2.2) - .06 * l
        Yy = p0[1] - .17 * l + .45 * np.cos(l * 1.7) * SS(l, .8, 2.5)
        Z = np.maximum(p0[2] + .95 * np.sin(np.minimum(l, 3.14) * 1.0) - .62 * np.maximum(0, l - 1.0) + .32 * np.sin(l * 2.6 + t * 9) * SS(l, .5, 2), .10 + .16 * (1 + np.sin(l * 3.3 + 1)))
        C = np.stack([X, Yy, Z], 1)
        Tn = np.gradient(C, axis=0)
        Tn /= np.linalg.norm(Tn, axis=1)[:, None] + 1e-9
        W = np.cross(Tn, np.stack([np.cos(l * .6), 0 * l + .3, np.sin(l * .6) + 1.2], 1))
        W /= np.linalg.norm(W, axis=1)[:, None] + 1e-9
        bouge(ru, np.stack([C - .14 * W, C + .14 * W], 1).reshape(-1, 3), u=np.repeat(l / .30 - e * 30, 2), v=np.tile([0.0, 1.0], n))
        ru.hide_render = bool(e <= 0)
        en.pose((0, 0, H_), None, 1, tour=68, plie=.05 * math.sin(t * 3))
        P = V(-1.02, Y + .85, .62 + .392 * K)
        R_ = rot(-8 * (1 - 0), 0, 180 + 34)
        Ri = np.array(R_).T
        mn = lambda q: tuple(Ri @ (np.asarray(q, float) - P) / K)
        w = t * 9 + e * 22
        ma = V(-.44, Y + .1 + .16 * math.cos(w), 1.95 + .16 * math.sin(w))
        sa.pose(P + V(0, 0, .03 * abs(math.sin(t * 20)) * (e > 0)), R_, K, (mn(V(-.30, Y + .55, 2.5)), mn(ma), (-.08, 0, -.33), (.08, .02, -.33)), bouche=.15 + .75 * SS(t, tourne, tourne + .2), yeux=1.05 + .35 * SS(t, tourne, tourne + .2), regard=(-.3, .0), sourcil=.1 + .8 * (e > 0), tete=(4, -6, 10))
        pose_cam(c, t, (0, (-1.9, -5.2, 2.5), (-.15, 2.5, 1.95)), (1.15, (-1.35, -2.0, 2.4), (-.10, Y, 2.05)), (tourne, (-.75, -.2, 2.25), (.0, Y, 2.0)), (d, (-.65, -.7, 2.2), (.10, Y, 1.9)), tremble=.1 + .7 * (e > 0))
        return dict(objectif=tuple(np.array(M @ Vector((0, -1.15, .55)))), bobine=tuple(np.array(M @ Vector((0, .1, 1.9)))))
    return image


# ------------------------------------------------------------------ 8 : boum
def boum(d, tir=.10):
    """En coupe : l'éclair en bas, le feu remonte le puits comme un canon, le couvercle saute."""
    h = nevada("soir", .30, g=12, couper=0.0, plat=4.2, josues=10, trou=(0, 0, .95))
    coupe_puits(h)
    collerette()
    en, co, co2 = Engin(), Colonne(nz=130), Colonne(nom="haute")
    bo = Bombe()
    bo.e.matrix_world = mat4((0, 0, ZF - .78))
    bl = sphere((0, 0, ZF), 1.0, brille("eclair_b", (1, .88, .55), 5), s=48)
    l1, l2 = lampe((0, -1.6, ZF), 0, (1, .50, .15), .7), lampe((0, -2.0, -6), 0, (1, .42, .12), .7)
    la2 = lampe((-3, -7, ZF + 2), 260, (.70, .60, 1.0), 1.5)
    la3 = lampe((3.5, -6, -5), 240, (.55, .65, 1.0), 1.5)
    nu = Nuage(9, g=5)
    et = Etincelles(160, (1, .7, .25), 7, g=6)
    E = Eclats(70, uni("bouts_r", (.60, .22, .10), .9), g=5)
    r = np.random.default_rng(3)
    ev, ek = r.normal(0, 1, (70, 3)), r.random((70, 2))
    c = Camera(30)

    def image(t):
        e = t - tir
        k = LI(e, .0, .40)
        zt = MIX(ZF - .8, .28, k ** 1.4)                                       # le front de feu
        on = e > 0
        bo.e.hide_render = e > .05
        bl.location = (0, 0, ZF)
        g = 1.40 * OUT(LI(e, 0, .12))
        bl.scale = (g + .001,) * 3
        co.pose(ZF - .2, max(zt, ZF), .78 * on, .74 * on, t, v=16, amp=.14, ech=.8)
        l1.data.energy = 2600 * on * (1 + .2 * math.sin(t * 60))
        l2.data.energy, l2.location = 1900 * on, (0, -1.9, max(ZF, zt - 1.0))
        s = e - .40
        z = .28 if s < 0 else .28 + 3.0 * s + 16 * s * s
        tr = .03 * math.sin(t * 90) * LI(e, .05, .4) * (s < 0)
        en.pose((tr, 0, z + abs(tr)), rot(5 * math.sin(t * 13) * (s > 0), 6 * math.sin(t * 11) * (s > 0), 0), 1, tour=-38, ecrase=.80 if 0 < s < .1 else 1 - .1 * (s > 0), plie=.2 * math.sin(t * 40) * LI(e, .05, .3))
        co2.pose(.1, max(z, .12), 1.0 * (s > 0), .97 * (s > 0), t, v=14, amp=.30)
        nu.couronne((0, .9, .1), .8 + 2.6 * OUT(LI(s, 0, .6)), 1.1 * OUT(LI(s, 0, .5)) + .001, t, .4)
        et.eclate((0, 0, .4), s, 7, .8, -5, .05)
        q = np.stack([ev[:, 0] * 2.5, -np.abs(ev[:, 1]) * 1.5, np.abs(ev[:, 2]) * 5 + 2], 1) * max(s, 0) + [0, 0, .3] - np.array([0, 0, 4.5]) * max(s, 0) ** 2
        E.pose(q, ek[:, 0] * 14 * t, (.08 + .2 * ek[:, 1]) * (s > 0))
        w = SS(t, tir + .06, tir + .50)
        zc = MIX(ZF + 2.6, 1.2, w) + 2.5 * max(0, s)
        c.pose((-1.2 + .6 * w, -11.8 + 1.2 * w, zc + .6), (0, 0, zc), focale=30, tremble=.3 + 2.6 * LI(e, 0, .1), t=t, roulis=.03 * math.sin(t * 45) * on)
        return dict(plaque=(0, 0, z))
    return image


# ------------------------------------------------------------------ 9 : une seule image
def pellicule(d, choix=.34, apres=1.34):
    """La pellicule géante avance image par image (chaque case est une maquette en relief) : couvercle posé, EN L'AIR, plus rien."""
    rendu(.32)
    studio((.10, .02, .16), (.03, .008, .07), (.70, .60, .85), .42, (.42, .08, .30))
    W, H_, IW, IH = 3.5, 2.35, 2.62, 1.95                                       # bande, pas, case
    n = 5
    m = Mat("bande_f")
    p = pos(m, 1, True)
    m.fin(m.principe((.022, .012, .020), .22, emission=(.20, .05, .10), force=.05, Coat_Weight=.9))
    bande = lier(bpy.data.objects.new("bande", None))
    L = []
    for i in range(-2, n + 3):                                                 # cadre plein autour de chaque case, perforations sur les bords
        z = -i * H_
        for s in (-1, 1):
            L += [boite((s * (IW / 2 + .03), 0, z), (.06, .10, H_), m.m), boite((s * (W / 2 - .015), 0, z), (.03, .10, H_), m.m)]
            for j in range(5):
                L.append(boite((s * (IW / 2 + .06 + (W - IW) / 4 - .02), 0, z + (j - 2) * H_ / 5 + H_ / 10), ((W - IW) / 2 - .05, .10, H_ / 5 - .26), m.m))
        L.append(boite((0, 0, z + H_ / 2), (IW, .10, H_ - IH), m.m))
    o = fusion(L, "cadre_f", lisse=False)
    o.parent = bande
    lu_ = brille("fond_perf", (1.0, .62, .30), 1.5)
    o = boite((0, .35, -n * H_ / 2), (W - .05, .02, (n + 6) * H_), lu_)
    o.parent = bande
    # maquettes
    ci = Mat("ciel_m")
    z = ci.n("SeparateXYZ", ci.n("TexCoord", sortie=0), sortie=2)
    k = ci.melange(z, (1.0, .74, .42), (.10, .55, .62))
    ci.fin(ci.n("Emission", k, .95))
    sa = uni("sable_m", (.95, .46, .17), .9, emission=.25)
    ms = uni("mesa_m", (.80, .24, .09), .9, emission=.18)
    be, fm = uni("dalle_m", (.75, .70, .62), .8, emission=.2), uni("fumee_m", (1.0, .86, .70), .9, emission=.30)
    for i in range(-1, n + 1):
        z = -i * H_
        P = [boite((0, .30, z), (IW, .02, IH), ci.m), boite((0, .19, z - IH / 2 + .17), (IW, .22, .34), sa), boite((-.85, .25, z - .40), (.62, .06, .62), ms, biseau=.03), boite((.95, .26, z - .46), (.50, .06, .50), ms, biseau=.03), boite((.42, .27, z - .52), (.36, .04, .34), ms, biseau=.03), boite((0, .14, z - IH / 2 + .36), (.86, .16, .08), be, biseau=.01)]
        for q in P:
            q.parent = bande
    en = []
    for i in (0, 1):
        a = Engin()
        en.append(a)
    co = [Colonne(40, 60, "feu_m%d" % i, 1.9) for i in range(2)]
    nu = []
    r = np.random.default_rng(6)
    from jupiter import cumulus, mat_nuage
    mn = mat_nuage("fum_m", (1.0, .84, .66), (.66, .30, .16), em=.3)
    M = [cumulus(mn, 60 + i, nl=40) for i in range(3)]
    B = []
    for i in range(30):
        o = M[i] if i < 3 else lier(bpy.data.objects.new("fm", M[i % 3].data))
        B.append(o)
    hal = Mat("liseré")
    hal.fin(hal.n("Emission", (1.0, .62, .02), 2.4))
    ca = tube([(x, -.10, zz) for x, zz in ((-IW / 2, -IH / 2), (-IW / 2, IH / 2), (IW / 2, IH / 2), (IW / 2, -IH / 2), (-IW / 2, -IH / 2), (-IW / 2, -IH / 2 + .1))], .05, hal.m, cotes=8)
    lampe((-2.5, -4, 3), 130, (1, .82, .62), .8)
    lampe((3.0, -3, -2), 60, (.9, .4, 1), .8)
    sv = savant()
    K = 1.5
    pou = Points("pouss_p", 130, brille("pouss_pm", (1, .75, .55), 1.0))
    pp = r.uniform(-1, 1, (130, 3)) * [3.2, 1.6, 4.6]
    c = Camera(32)

    def image(t):
        g = lambda a, b: BACK(LI(t, a, b)) if LI(t, a, b) > .6 else IOS(LI(t, a, b))
        i = g(choix - .14, choix + .04) + g(apres - .12, apres + .04) + g(apres + .36, apres + .50) + .0
        Z = i * H_ + .012 * math.sin(t * 70) * math.exp(-10 * max(0, t - choix))
        zc = 1.05
        bande.matrix_world = mat4((0, 0, zc + Z))
        base_ = lambda j: V(0, .10, zc + Z - j * H_)
        # 0 : posé ; 1 : en l'air ; 2 : du feu seulement ; 3 : plus rien
        for j, a, dz, ou in ((0, en[0], -IH / 2 + .40, 0), (1, en[1], -.02, 1)):
            M_ = mat4(base_(j) + V(0, 0, dz), rot(14, 0 + 7 * ou, 0)) @ Matrix.Diagonal((.40, .13, .40, 1))
            a.p.e.matrix_world = M_
            a.f.pose(M_ @ mat4((0, 0, EP), None, .92), tourne=-12)
        for j, o in ((1, 0), (2, 1)):
            b = base_(j) + V(0, 0, -IH / 2 + .38)
            co[o].pose(0, (.58, 1.32)[o], .40, (.36, .24)[o], .3 + o, v=1.0, amp=.35, ech=3.0)
            co[o].o.matrix_world = mat4(b) @ Matrix.Diagonal((1, .28, 1, 1))
        for q, o in enumerate(B):
            j = 1 + q % 3
            k = np.random.default_rng(q).random(4)
            s = (.0, .20, .30, .0)[j] * (.7 + .6 * k[0])
            x = (k[1] - .5) * (1.1, 1.3, 1.9, 1.6)[j]
            zz = -IH / 2 + .40 + (k[2] * (.05, .12, .62, .22)[j])
            o.location = base_(j) + V(x, -.02 + .05 * k[3], zz)
            o.scale = (s, s * .22, s)
        u = LI(t, choix, choix + .12) * (1 - LI(t, apres - .12, apres - .04))
        ca.location = (0, 0, zc)
        ca.scale = (1.03 + .22 * (1 - u), 1, 1.03 + .22 * (1 - u))
        ca.hide_render = bool(u < .05)
        f = SS(t, apres, apres + .3)
        sv.pose((.98, -1.15, -.95 + .02 * math.sin(t * 9)), rot(0, 0, 38 - 10 * f), K, ((-.20 - .10 * (1 - f), .10 + .18 * (1 - f), .05 + .42 * (1 - f)), (.17 + .05 * f, .16, .36 + .12 * f), (-.08, 0, -.33), (.08, 0, -.33)), bouche=.5, yeux=1.2, tete=(-14, 8 * math.sin(t * 6) * f, 20))
        pou.pose(pp + np.stack([.2 * np.sin(t + pp[:, 1] * 9), 0 * pp[:, 0], .15 * np.cos(t * .8 + pp[:, 0] * 7)], 1) + [0, -1.8, .5], .010)
        z = SS(t, choix, choix + .25) - SS(t, apres - .1, apres + .2)
        v = t / d
        c.pose((-1.25 + .9 * v, -7.5 + .9 * z - .3 * v, .95 + .2 * z), (.0, 0, .55 + .22 * z), focale=32, roulis=-.035 + .04 * v, tremble=.15, t=t)
        return dict(image=(0, 0, zc), haut=(0, 0, zc + IH / 2))
    return image


# ------------------------------------------------------------------ 10 : plus de 200 000 km/h
def jouet_fusee():
    """Fusée jouet rouge et blanche, pointe vers +z, 3,2 de haut."""
    b, r, n = peinture("fu_b", (.95, .94, .90), .2), peinture("fu_r", (.90, .03, .03), .2), metal("fu_n", (.35, .37, .40), .3)
    L = [revolution([(.30, 0), (.42, .30), (.46, .9), (.44, 1.7), (.36, 2.2)], b, cotes=56), revolution([(.36, 2.2), (.27, 2.6), (.13, 2.95), (0, 3.15)], r, cotes=56), revolution([(.465, .55), (.475, .60), (.475, .80), (.465, .85)], r, cotes=56), revolution([(.20, -.22), (.28, .0), (.30, .02), (0, .02)], n, cotes=40)]
    o = rond(.19, .045, r)
    o.rotation_euler, o.location = (math.pi / 2, 0, 0), (0, -.425, 1.55)
    v = sphere((0, -.40, 1.55), .17, uni("fu_v", (.03, .30, .48), .05, .2, Coat_Weight=1), s=28)
    v.scale = (1, .35, 1)
    L += [o, v]
    for k in range(3):
        a = k / 3 * 6.2832 + .5
        o = fuseau([(.38, 0, .75), (.66, 0, .25), (.78, 0, -.28)], [.05, .05, .03], [.28, .24, .10], r, haut=(0, 1, 0), n=16, cotes=16)
        o.data.transform(Matrix.Rotation(a, 4, "Z"))
        L.append(o)
    return fusion(L, "fusee")


def vitesse(d):
    """Il perce les nuages droit vers le haut et laisse une fusée sur place."""
    from jupiter import Nuees, Stries, mat_nuage
    rendu(.34)
    ciel(sol=(.5, .6, .5), zenith=(.01, .13, .55), horizon=(.28, .70, .95), bas=(.45, .78, .95), nuages=0, force=1.1)
    soleil((-.5, .45, -.60), 4.6, (1, .92, .78), .02)
    soleil((.7, .3, .4), 1.2, (1, .48, .22), .4)
    n1 = Nuees(18, mat_nuage("nv", (1, .97, .94), (.42, .62, .90), em=.16), g=4, large=(15, 20), fond=(4.5, 30.0), h=40, r=(1.1, 2.6))
    st, st2 = Stries(170, (1, 1, 1), 1.6, 3, (11, 8, 18)), Stries(36, (1, .55, .22), 2.2, 9, (4, 2, 14))
    en, co = Engin(), Colonne()
    fu, cf = jouet_fusee(), Colonne(36, 40, "flamme_f", 1.7)
    et = Etincelles(160, (1, .40, .05), 3.5, g=3)
    hal = lampe((0, -1.6, -1.2), 260, (1, .40, .10), .6)
    c = Camera(30)

    def image(t):
        v = MIX(20, 62, SS(t, 0, 2.2))
        s = 20 * t + 42 * (t ** 2) / 4.4
        n1.pose(-s, (0, 0, 0))
        st.pose(-s * 2.2, l=MIX(1.2, 5.0, LI(t, .1, 1.9)), op=.62, c=(0, 4.8, 0), vide=.8, e=.016)
        st2.pose(-s * 2.9, l=2.4, op=.5 * LI(t, .8, 2), c=(0, .6, -3), vide=.6, e=.02)
        R = rot(4 * math.sin(t * 15), 5 * math.sin(t * 13 + 1), 22 * t)
        P = V(.05 * math.sin(t * 47), 0, .25 + .07 * math.sin(t * 39))
        en.pose(P, R, 1.0, tour=-35 - 22 * t, plie=.05 + .30 * LI(t, .2, 2) * (.7 + .3 * math.sin(t * 34)) * -1, ecrase=1 - .20 * LI(t, .2, 1.8) - .03 * math.sin(t * 41))
        en.p.chauffe(.10 + .14 * LI(t, 1.2, 3))
        co.pose(-4.6 - .8 * LI(t, 0, 2), P[2] + .02, .03, .96, t, v=17, amp=.46, ech=.9, bulbe=.22)
        et.jet((0, 0, P[2] - .2), (0, 0, -9), t, .7, .30, 0, .045)
        # la fusée est rattrapée puis distancée
        x = MIX(6.5, -11.0, LI(t, .35, 1.75) ** 1.15)
        fu.matrix_world = mat4((1.55 + .03 * math.sin(t * 50), 1.3, x), rot(0, -4, -20 + 10 * t), .95)
        cf.pose(-1.9, -.1, .05, .24, t, v=8, amp=.4, ech=2)
        cf.o.matrix_world = fu.matrix_world
        u = t / d
        c.pose((-1.9 + 2.4 * u, -8.2 + .9 * u, -.9 - .5 * u), (.10, 0, .05), focale=30, tremble=1.0 + .8 * u, t=t, roulis=-.10 + .14 * u)
        return dict(plaque=tuple(P), fusee=(1.55, 1.3, x))
    return image


# ------------------------------------------------------------------ 11 : Marseille-Paris en 12 secondes
def marseille(d, part=.16, arrive=1.42):
    from jupiter import FRANCE, CORSE
    from PIL import Image as Im, ImageDraw
    from scipy.ndimage import distance_transform_edt as edt
    rendu(.34, diffus=1)
    ciel(sol=(-.5, .5, .6), zenith=(.02, .24, .62), horizon=(.50, .80, .95), bas=(.02, .30, .46), nuages=.3, force=1.05)
    soleil((.62, .30, -.52), 4.6, (1, .90, .74), .02)
    soleil((-.5, .5, -.2), .8, (.55, .72, 1), .4)
    n, ec = 420, .60
    lo, la = np.meshgrid(np.linspace(-7.5, 12.5, n), np.linspace(39.5, 53.0, n))
    cs = math.cos(math.radians(46.5))
    X, Y = (lo - 2.2) * cs * ec, (la - 46.7) * ec
    im = Im.new("L", (n, n), 0)
    for P in (FRANCE, CORSE):
        ImageDraw.Draw(im).polygon([((a + 7.5) / 20 * (n - 1), (b_ - 39.5) / 13.5 * (n - 1)) for a, b_ in P], fill=1)
    ma = np.array(im) > 0
    di = (edt(ma) - edt(~ma)) * 20 / n * cs * ec
    gb = lambda a, b_, s, sx=1.0: np.exp(-(((lo - a) * cs / sx) ** 2 + (la - b_) ** 2) / s ** 2)
    cr = fbm(X * 1.9, Y * 1.9, 6, 4, crete=True)
    H = .20 + .08 * fbm(X * 1.1, Y * 1.1, 5, 7) + cr * (.95 * np.maximum(gb(6.7, 45.2, .75), gb(6.9, 44.2, .6)) + .75 * gb(.4, 42.75, .42, 2.6) + .30 * gb(2.9, 45.2, .9) + .4 * gb(9.05, 42.1, .45))
    H = np.where(di > 0, H * SS(di, 0, .08) + .05, .02) - .5 * SS(-di, 0, .05)
    m = Mat("carte_f")
    p = pos(m)
    z = m.n("SeparateXYZ", p, sortie=2)
    b1, b2 = m.bruit(p, 2.0, 6, .6), m.bruit(p, 9, 6, .68)
    zz = m.math("ADD", z, m.math("MULTIPLY", m.math("SUBTRACT", b2, .5), .18))
    ve = m.melange(m.plage(b1, .35, .65), (.10, .36, .03), (.34, .60, .05))
    ve = m.melange(m.plage(b2, .52, .72), ve, (.80, .62, .12))
    c_ = m.melange(m.plage(zz, .42, .56), ve, (.46, .33, .26))
    c_ = m.melange(m.plage(zz, .66, .76), c_, (.95, .97, 1.0))
    c_ = m.melange(m.plage(z, .14, .07), c_, (.95, .78, .46))
    m.fin(m.principe(c_, .8, normale=relief_(m, m.math("ADD", b2, b1), .5, .05)))
    maillage("france_p", np.stack([X, Y, H], -1).reshape(-1, 3), grille(n, n), m.m)
    me = Mat("mer_f")
    p = pos(me)
    w = me.bruit(me.n("Mapping", p, Scale=(1, 1.7, 1)), 3.2, 4, .6)
    me.fin(me.principe(me.melange(me.plage(w, .35, .7), (.005, .20, .36), (.02, .46, .56)), .12, normale=relief_(me, w, .35, .05), Coat_Weight=.3))
    sol(me.m, 0, 400)
    hx = lambda a, b_: V((a - 2.2) * cs * ec, (b_ - 46.7) * ec, 0)
    zt = lambda q: float(H[np.argmin(np.abs(Y[:, 0] - q[1])), np.argmin(np.abs(X[0] - q[0]))])
    mar, par = hx(5.37, 43.42), hx(2.35, 48.85)
    par[2], mar[2] = zt(par), .15
    tr = Tour((.62, .34, .14))
    r = np.random.default_rng(3)
    Pm = [q + V(r.normal(0, .22), r.normal(0, .17), 0) for q in [par] * 16 + [mar + V(.0, .10, 0)] * 12]
    for q in Pm:
        q[2] = zt(q) - .01
    Copies(T.maison(), 28, "maisons_p").pose(np.array(Pm), np.tile([0, 0, 1.0], (28, 1)), r.uniform(0, 6, 28), .55)
    na = 130
    Pa = np.stack([r.uniform(-4, 6, 900), r.uniform(-3, 2.6, 900)], 1)
    Pa = [V(x, y, zt((x, y))) for x, y in Pa]
    Pa = np.array([q for q in Pa if .20 < q[2] < .40 and min(np.hypot(*(q - par)[:2]), np.hypot(*(q - mar)[:2])) > .45][:na])
    Copies(T.arbre(), len(Pa), "arbres_p", True).pose(Pa, np.tile([0, 0, 1.0], (len(Pa), 1)), r.uniform(0, 6, len(Pa)), r.uniform(.22, .40, len(Pa)))
    # phare, bateau à voile devant Marseille
    bl, ro = uni("ph_b", (.95, .94, .90), .4), uni("ph_r", (.88, .04, .03), .4)
    for i in range(5):
        revolution([(.085 - .008 * i, .13 * i), (.077 - .008 * i, .13 * i + .13)], (ro, bl)[i % 2], cotes=24).location = mar + V(.48, -.12, 0)
    sphere(mar + V(.48, -.12, .68), .06, ro, s=16)
    ba = famille("voilier", [fuseau([(-.20, 0, .03), (0, 0, .02), (.24, 0, .06)], [.03, .07, .01], [.04, .05, .03], ro, n=14), maillage("voile", [(-.14, 0, .10), (.03, 0, .10), (.03, .02, .55), (.03, .02, .55), (.05, 0, .10), (.20, 0, .10), (.05, .02, .48), (.05, .02, .48)], [(0, 1, 2, 3), (4, 5, 6, 7)], bl, lisse=False)])
    en = Engin()
    na_, nt = 10, 110
    tm = Mat("trace")
    f = tm.math("SUBTRACT", 1.0, tm.n("LayerWeight", .5, sortie=1))
    k = tm.attr("c")
    tm.fin(tm.n("MixShader", tm.math("MULTIPLY", k, tm.math("POWER", f, .8), borne=True), tm.n("BsdfTransparent"), tm.n("Emission", tm.rampe(k, (0, (1, .04, .01)), (.6, (1, .16, .005)), (1, (1, .50, .05))), 1.3)))
    tb = tube(np.zeros((nt, 3)) + np.arange(nt)[:, None], .05, tm.m, cotes=na_)
    tb.data.attributes.new("c", "FLOAT", "POINT")
    tb.visible_shadow = False
    F = Fumee(60, (1, .88, .70), .6, .5, 3, g=4)
    lu = lampe((0, 0, 1), 20, (1, .45, .12), .2)
    c = Camera(34)
    arc_ = lambda u: MIX(mar + V(0, 0, .10), par + V(0, 0, 1.18), u) + V(.35 * math.sin(u * math.pi), 0, .62 * math.sin(u * math.pi * .92))

    def image(t):
        u = LI(t, part, arrive)
        u = u * u * .25 + .75 * u
        p = arc_(u)
        q = arc_(min(1, u + .02)) - arc_(max(0, u - .02))
        q /= np.linalg.norm(q)
        e = t - arrive
        ta = math.degrees(math.atan2(q[0], q[2])) * .4
        en.pose(p + V(0, 0, .02), rot(-24, ta, 0) @ rot(0, 0, t * 120), .44, tour=-40 - t * 120, plie=.25 * math.sin(t * 40) * (e < 0) + (.5 * math.exp(-4 * e) * math.sin(e * 26) if e > 0 else 0))
        s = np.linspace(0, 1, nt) * u
        C = np.array([arc_(x) for x in s]) - np.linspace(0, 1, nt)[:, None] * V(0, 0, .04)
        Tn = np.gradient(C, axis=0) + 1e-6
        Tn /= np.linalg.norm(Tn, axis=1)[:, None]
        U = np.cross(Tn, [0, 1.0, .2])
        U /= np.linalg.norm(U, axis=1)[:, None]
        W = np.cross(Tn, U)
        a = np.linspace(0, 2 * np.pi, na_, endpoint=False)
        rr = (.045 + .10 * np.linspace(0, 1, nt) ** 2) * (u > .005)
        bouge(tb, (C[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])).reshape(-1, 3), c=np.repeat(.55 + .45 * np.linspace(0, 1, nt) ** 2, na_))
        pl = .32 * math.exp(-4 * e) * math.sin(e * 20) if e > 0 else 0
        tr.pose(mat4(par, rot(0, 0, 25), .95), pl)
        F.eclate(mar + V(0, 0, .1), t - part, .8, .05, .22, .8, 1.1, .2, .4)
        lu.location = p + V(0, -.3, -.1)
        ba.matrix_world = mat4(mar + V(-.75, -.62, .0), rot(5 * math.sin(t * 4), 8 * math.sin(t * 5), 20), 1.35)
        w = SS(t, .1, d)
        c.pose(MIX(V(.9, -7.6, 4.0), V(-.2, -6.6, 4.3), w), MIX(V(.62, -.75, .35), V(.45, -.15, .95), w), focale=34, tremble=.15, t=t, roulis=-.03)
        return dict(marseille=tuple(mar + V(.1, -.1, 0)), paris=tuple(par + V(0, 0, 1.1)), plaque=tuple(p))
    return image


# ------------------------------------------------------------------ 12 : assez pour quitter la Terre ; alors, dans l'espace ?
def quitte(d, calme=1.78):
    from arret import espace_bleu
    from jupiter import Stries
    espace_bleu(.46, haut=(.030, .012, .15), bas=(.09, .05, .36), voile=(.40, .05, .36))
    r = 6.0
    g = Globe(r, nl=230)
    lu_ = Lune(1.0)
    en = Engin(casque=True)
    co = Colonne(60, 90, "traine", 1.6)
    st = Stries(110, (.85, .92, 1), 1.5, 5, (13, 9, 22))
    et = Etincelles(120, (1, .45, .08), 3.5, g=4)
    lampe((-3.2, -4.5, 2.5), 330, (1, .86, .70), 1.2)
    an = metal("anneau_s", (.95, .72, .40), .5, 0, .1)
    sa = sphere((0, 0, 0), 1.0, uni("saturne", (.95, .62, .28), .6), s=48)
    d1 = revolution([(1.35, 0), (2.1, 0), (2.1, .02), (1.35, .02)], uni("anneaux", (.98, .80, .55), .6), cotes=80)
    c = Camera(30)

    def image(t):
        k = SS(t, calme - .25, calme + .35)                                     # 0 : il fonce ; 1 : il flotte
        s = 26 * min(t, calme) + 6 * max(0, t - calme)
        w = LI(t, 0, calme + .5)
        w = 1 - (1 - w) ** 1.6
        g.pose(MIX(V(.7, 3.0, -7.0), V(-1.3, 35.0, -10.6), w) + V(0, 1.2, -.35) * max(0, t - calme - .5), 38, -112, 10 + 3 * t)
        P = V(.03 * math.sin(t * 50) * (1 - k), 0, .0 + .12 * math.sin(t * 1.9) * k)
        R = rot(3 * math.sin(t * 14) * (1 - k) - 10 * k, 4 * math.sin(t * 12) * (1 - k) + 14 * math.sin((t - calme) * 1.3) * k, 60 * t - 30 * k * (t - calme))
        b = BACK(LI(t, calme + .30, calme + .50))
        en.pose(P, R, 1.0, tour=-35 - 60 * t + 30 * k * (t - calme), plie=-.22 * (1 - k) * (.7 + .3 * math.sin(t * 33)), ecrase=1 - .14 * (1 - k) + .08 * math.exp(-6 * max(0, t - calme - .3)) * math.sin(max(0, t - calme - .3) * 20), casque=max(0, b))
        en.b.hide_render = bool(b <= 0)
        for o in en.b.children:
            o.hide_render = bool(b <= 0)
        co.pose(-4.4 * (1 - k) - .02, P[2] + .01, .03 * (1 - k), .96 * (1 - k) + .001, t, v=17, amp=.46, bulbe=.2 * (1 - k))
        st.pose(-s * 1.7, l=3.2 * (1 - k) + .05, op=.50 * (1 - k), c=(0, 5, 0), vide=.8)
        et.jet((0, 0, -.2), (0, 0, -7), t, .7, .35, 0, .05, 1 - k)
        q = V(-3.4 + .5 * k, 9.0, 7.0 - 1.9 * SS(t, .2, 2.4) - .1 * t)
        lu_.o.location, lu_.o.scale, lu_.o.rotation_euler = q, (1.05,) * 3, (0, 0, t * .1)
        M = mat4((3.6, 12, 3.2 - 1.2 * SS(t, .2, 2.4)), rot(24, 18, t * 10), .80)
        sa.matrix_world = d1.matrix_world = M
        c.pose((-1.9 + .5 * t, -7.4 - .3 * k, 1.35 - .35 * (1 - k)), (0, .0, .46 + .1 * k), focale=30, tremble=1.0 * (1 - k) + .05, t=t, roulis=.06 - .03 * t)
        return dict(plaque=tuple(P), flamant=tuple(P + V(0, 0, 1.6)), lune=tuple(q))
    return image


# ------------------------------------------------------------------ 13 : pas si vite, il y a l'air
def air(d, tombe=.42, souffle_=1.70):
    """Le bel espace n'était qu'un rideau peint : il tombe, et derrière il y a le ciel, les nuages… et le vent."""
    rendu(.34)
    from jupiter import mat_nuage, cumulus
    ciel(sol=(-.5, .5, .6), zenith=(.01, .26, .62), horizon=(.42, .84, .95), bas=(.60, .80, .84), nuages=.35, ech=.8, force=1.15)
    soleil((.45, .50, -.62), 4.4, (1, .92, .78), .02)
    soleil((-.6, .4, -.1), .9, (.55, .78, 1), .4)
    boite((0, 0, -.15), (9, 6, .3), bois("scene_b", (.62, .34, .14), (.42, .21, .08), .8, axe=0), biseau=.03)
    boite((0, -3.02, -.55), (9.2, .1, 1.2), peinture("jupe_s", (.72, .02, .08), .5))
    # le rideau peint
    m = Mat("toile")
    u, v = m.attr("u"), m.attr("v")
    p = m.n("CombineXYZ", u, v, 0.0)
    b = m.bruit(p, 1.1, 6, .6, .6)
    k = m.melange(m.plage(v, 0, 5), (.055, .07, .34), (.030, .012, .15))
    k = m.melange(m.math("MULTIPLY", m.plage(b, .45, .75), .8), k, (.40, .06, .36), "ADD")
    e = m.n("TexVoronoi", Vector=p, Scale=3.6, sortie=None)
    gg = m.n("SeparateColor", e.outputs[1], sortie=None).outputs
    k = m.melange(m.plage(e.outputs[0], m.math("ADD", .035, m.math("MULTIPLY", gg[0], .08)), .03), k, (1.0, .92, .72))
    m.fin(m.principe(k, .85, emission=k, force=.45, normale=relief_(m, m.bruit(p, 60, 2), .1, .01)))
    nu_, nv = 90, 70
    uu, vv = np.meshgrid(np.linspace(-3.2, 3.2, nu_), np.linspace(0, 8.3, nv))
    to = maillage("toile", np.zeros((nu_ * nv, 3)), grille(nu_, nv), m.m, attrs=("u", "v"))
    lp, sp = uni("lune_p", (.95, .92, .80), .8, emission=.3), uni("sat_p", (.98, .60, .24), .8, emission=.3)
    bo = bois("portique", (.80, .48, .18), (.55, .30, .10), 2, axe=2)
    for s in (-1, 1):
        boite((s * 3.4, .95, 4.3), (.22, .22, 8.6), bo, biseau=.02)
        o = boite((s * 3.4, 1.55, .9), (.10, 1.6, .12), bo)
        o.rotation_euler = (.9, 0, 0)
    boite((0, .95, 8.65), (7.3, .24, .24), bo, biseau=.02)
    en = Engin(casque=True)
    fi = [tube([(0, 0, 0), (0, 0, 1)], .012, uni("ficelle", (.92, .90, .84), .6), cotes=6) for _ in range(3)]
    sa = savant()
    K = 2.15
    # ventilateur
    al, ro = metal("vent_a", (.85, .86, .88), .2, 0, .05), peinture("vent_r", (.95, .40, .02), .25)
    ve = famille("vent_", [rond(.62, .035, al), rond(.40, .02, al), rond(.2, .02, al)] + [tube([(0, 0, 0), (.62 * math.cos(a), .62 * math.sin(a), 0)], .012, al, cotes=6) for a in np.linspace(0, 6.2832, 13)[:-1]] + [sphere((0, 0, .2), .20, ro, s=28)])
    pal = famille("pales", [fuseau([(0, 0, 0), (.25 * math.cos(a), .25 * math.sin(a), 0), (.52 * math.cos(a), .52 * math.sin(a), 0)], [.05, .17, .10], [.02, .025, .01], ro, n=14) for a in (0, 2.094, 4.189)])
    revolution([(0, 0), (.42, 0), (.40, .07), (.07, .13), (.05, 1.5), (0, 1.5)], ro, cotes=40).location = (-2.15, -.9, 0)
    mn = mat_nuage("na", (1, .98, .96), (.48, .68, .92), em=.14)
    M = [cumulus(mn, 30 + i) for i in range(3)]
    N = [(M[i] if i < 3 else lier(bpy.data.objects.new("na", M[i % 3].data)), *q) for i, q in enumerate(((-4.2, 9, 3.2, 1.9), (4.0, 10, 6.5, 2.0), (1.0, 15, 9.5, 2.6), (-7.5, 16, 7.5, 2.6), (7, 14, 2.0, 2.2), (-1.5, 20, 1.5, 2.8)))]
    pa = Copies(maillage("feuille", [(-.14, -.19, 0), (.14, -.19, .02), (.14, .19, -.01), (-.14, .19, .03)], [(0, 1, 2, 3)], uni("feuille", (.98, .97, .92), .7), lisse=False), 26, "feuilles")
    r = np.random.default_rng(5)
    k0, ax = r.random((26, 5)), r.normal(0, 1, (26, 3))
    ax /= np.linalg.norm(ax, axis=1)[:, None]
    Fi = __import__("avion").Filantes(70, boite_=(12, 5, 6), em=1.6)
    c = Camera(32)
    lampe((-2.6, -5.0, 4.5), 190, (1, .88, .72), 1.2)

    def image(t):
        e = t - tombe
        ch = 0 if e < 0 else 4.6 * e * e + .6 * e
        ch = ch * 1.35
        z = np.maximum(vv + .25 - ch * (.9 + .1 * np.cos(uu * 2)), .04 + .10 * (1 + np.sin(uu * 5 + vv * 4)) * .5)
        on = SS(e, 0, .2)
        y = .90 + .05 * np.sin(uu * 3.1) + on * (.28 * np.sin(uu * 4 + vv * 2.3 + e * 9) - .5 * np.maximum(0, .6 - z)) * np.minimum(1, (ch - vv + 6) / 6)
        bouge(to, np.stack([uu, y, z], -1).reshape(-1, 3), u=uu.ravel(), v=vv.ravel())
        w = max(0, t - souffle_)
        ba = 10 * math.sin(t * 2.2) * (1 - LI(w, 0, .2)) + LI(w, 0, .2) * (13 + 7 * math.sin(w * 11))
        A = V(0, -.55, 7.6)
        Rb = rot(0, -ba * .8, 0)
        P = A + np.array(Rb @ Vector((0, 0, -5.15)))
        R = Rb @ rot(-8, 0, 30 * t)
        en.pose(P, R, .92, tour=-35 - 30 * t, casque=1.0, plie=-.25 * LI(w, 0, .2) * (.7 + .3 * math.sin(w * 25)))
        for o, a in zip(fi, (.3, 2.4, 4.5)):
            p0 = P + np.array(R @ Vector((.9 * math.cos(a), .9 * math.sin(a), .22))) * .92
            p1 = A + V(.9 * math.cos(a) * .3, 0, 0)
            n = np.linspace(0, 2 * np.pi, 6, endpoint=False)
            ce = .012 * np.stack([np.cos(n), np.sin(n), 0 * n], 1)
            bouge(o, np.concatenate([p0 + ce, p1 + ce]))
        v_ = SS(t, tombe + .25, tombe + .5)
        sa.pose((-.95, 1.75, .392 * K), rot(0, 0, 180 - 12), K, tuple(MIX(V(*a), V(*b), v_) for a, b in zip(((-.16, .2, .4), (.16, .2, .4), (-.08, 0, -.33), (.08, 0, -.33)), ((-.155, .155, .39), (.155, .155, .39), (-.08, 0, -.33), (.08, 0, -.33)))), bouche=.55 + .35 * v_, yeux=1.35, sourcil=.9, regard=(.5, .25), tete=(-6, 4 * math.sin(t * 20) * v_, 0))
        ve.matrix_world = mat4((-2.15, -.9, 1.85), rot(0, 0, 0) @ rot(0, 74, 0) @ rot(0, 0, 0))
        pal.matrix_world = ve.matrix_world @ mat4((0, 0, .06), rot(0, 0, 200 * t + 1700 * w))
        Fi.pose(t, -26, c=(0, -.3, 2.6), op=.65 * LI(w, 0, .15), l=1.6, vide=.1)
        a = np.maximum(0, w - .25 * k0[:, 3])
        pa.pose(np.stack([-1.6 + 7.5 * a * (.5 + .8 * k0[:, 0]), -.9 + 1.8 * (k0[:, 1] - .6) * a - .6 * k0[:, 3], 1.0 + 1.9 * k0[:, 2] + 1.2 * np.sin(a * 5 + k0[:, 3] * 6)], 1), ax, a * 14 * (.5 + k0[:, 4]), (1.1 * (a > 0))[:, None] * np.ones(3))
        for o, x, y_, z_, s in N:
            o.location, o.scale = (x + .15 * t + 1.6 * w, y_, z_), (s * 1.3, s, s * .9)
        pose_cam(c, t, (0, (-.35, -5.2, 3.35), (0, 0, 3.30)), (tombe, (-.35, -5.7, 3.30), (0, 0, 3.22)), (tombe + .7, (-.2, -9.2, 2.9), (-.05, 0, 2.62)), (d, (.2, -8.7, 2.8), (-.05, 0, 2.58)), tremble=.15 + .5 * LI(w, 0, .2))
        return dict(plaque=tuple(P), ventil=(-2.15, -.9, 1.85), savant=(-.95, 1.75, 2.3))
    return image


# ------------------------------------------------------------------ 14 : l'air au-dessus de toi pèse comme 10 mètres d'eau
def poisson(coul, g=0):
    m, b, n = uni("poi%d" % g, coul, .3, Coat_Weight=.5), uni("poi_b", (.97, .97, .95), .2), uni("poi_n", (.01, .01, .01), .2)
    L = [fuseau([(-.24, 0, 0), (-.08, 0, 0), (.14, 0, 0), (.27, 0, 0)], [.02, .07, .09, .04], [.03, .15, .16, .05], m, n=20, cotes=20), fuseau([(-.20, 0, 0), (-.34, 0, .02), (-.44, 0, .03)], [.02, .015, .01], [.03, .11, .17], m, n=12, cotes=12), fuseau([(-.10, 0, .13), (.0, 0, .21), (.08, 0, .15)], [.015, .015, .01], [.05, .06, .02], m, n=10, cotes=10)]
    for s in (-1, 1):
        L += [sphere((.15, s * .078, .035), .038, b, s=14), sphere((.16, s * .108, .035), .019, n, s=12)]
    return fusion(L, "poisson%d" % g)


def colonne(d, eau_=1.42):
    nevada("matin", .34, g=27, plat=3.2, josues=10, mesas=((-22, 60, 9, 11), (20, 66, 9, 13), (0, 100, 12, 9)))
    from jupiter import mat_nuage, cumulus
    HT, L_ = 10.0, .92                                                        # dix mètres d'eau sur sa tête
    K = 1.8
    Z0 = 1.60
    b = Bonhomme("toi", (.05, .62, .30), "aventurier", cheveux=(.16, .05, .015))
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    bo = famille("bouee", [tube(np.stack([.30 * np.cos(a), .27 * np.sin(a), 0 * a], 1), .095, uni("bo%d" % i, ((1, .72, .02), (.98, .96, .92))[i % 2], .35, Coat_Weight=.4), cotes=18) for i, a in enumerate([np.linspace(k, k + .79, 10) for k in np.arange(0, 6.28, .7854)])])
    ve = Mat("paroi")
    f = ve.n("LayerWeight", .3, sortie=1)
    ve.fin(ve.n("MixShader", ve.math("ADD", .05, ve.math("MULTIPLY", f, .30)), ve.n("BsdfTransparent", (.96, 1, 1)), ve.n("BsdfGlossy", (.85, .97, 1.0), .05)))
    la = metal("laiton_c", (.95, .62, .22), .2, 0, .1)
    pa = boite((0, 0, HT / 2), (2 * L_, 2 * L_, HT), ve.m)
    cadre = [boite((sx * L_, sy * L_, HT / 2), (.09, .09, HT + .1), la) for sx in (-1, 1) for sy in (-1, 1)]
    for z in (0, HT / 2, HT):
        for s in (-1, 1):
            cadre += [boite((0, s * L_, z), (2 * L_ + .09, .09, .09), la), boite((s * L_, 0, z), (.09, 2 * L_ + .09, .09), la)]
    for i in range(1, 10):
        cadre.append(boite((-L_ + .16, -L_ - .03, i), (.34, .04, .05), la))
    fo = boite((0, 0, -.06), (2 * L_ + .12, 2 * L_ + .12, .12), la, biseau=.02)
    ea = Mat("eau_c")
    p = pos(ea)
    z = ea.n("SeparateXYZ", pos(ea, 1, True), sortie=2)
    ca = ea.plage(ea.n("TexVoronoi", Vector=ea.n("VectorMath", p, ea.n("TexNoise", Vector=p, Scale=1.5, sortie=1), props={"operation": "ADD"}), Scale=1.5, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0), .10, .0)
    k = ea.melange(ea.math("MULTIPLY", ca, .35), (.01, .36, .62), (.30, .90, .95))
    ea.fin(ea.n("MixShader", .30, ea.n("BsdfTransparent", (.62, .93, 1.0)), ea.principe(k, .06, emission=k, force=.35)))
    w = boite((0, 0, 0), (2 * L_ - .1, 2 * L_ - .1, 1.0), ea.m)
    w.visible_shadow = False
    cub = famille("cuve", [pa, fo, *cadre])
    mn = mat_nuage("nc", (1, .99, .97), (.55, .74, .95), em=.25)
    M = [cumulus(mn, 20 + i, nl=60) for i in range(3)]
    N = [(M[i] if i < 3 else lier(bpy.data.objects.new("nc", M[i % 3].data)), r_) for i, r_ in enumerate(np.random.default_rng(3).random((8, 4)))]
    po = [poisson(q, i) for i, q in enumerate(((1, .30, .01), (1, .72, .02), (.95, .08, .25)))]
    po += [lier(bpy.data.objects.new("po", po[i % 3].data)) for i in range(5)]
    kp = np.random.default_rng(9).random((8, 5))
    bu = Points("bulles", 90, uni("bulle_c", (.85, .97, 1), .1, emission=.5))
    kb = np.random.default_rng(2).random((90, 4))
    sp = Etincelles(120, (.6, .9, 1.0), 1.0, g=8)
    F = Fumee(50, (1, .70, .45), .5, .4, 2, g=4)
    c = Camera(30)

    def image(t):
        e = t - eau_
        v = IOS(LI(t, eau_ - .16, eau_ + .34))                                  # l'eau remplit la colonne d'air
        s = OUT(LI(e, .10, .40))
        ec = s * (.22 + .05 * math.exp(-4 * max(0, e - .1)) * math.cos(max(0, e - .1) * 24)) + .010 * math.sin(t * 50) * s
        zc = Z0 * (1 - .5 * ec) + .36
        cub.matrix_world = mat4((0, 0, zc), rot(1.2 * math.sin(t * 5) * (1 - s) + .8 * math.sin(t * 31) * s, 1.5 * math.sin(t * 4.2) * (1 - s) + .9 * math.sin(t * 27) * s, 0))
        w.matrix_world = cub.matrix_world @ mat4((0, 0, HT * .985 * v / 2 + .01)) @ Matrix.Diagonal((1, 1, max(.001, HT * .985 * v), 1))
        w.hide_render = bool(v <= 0)
        for i, (o, q) in enumerate(N):
            a = v < (q[0] * .0 + (i + .5) / 8)
            o.hide_render = bool(not a)
            o.matrix_world = cub.matrix_world @ mat4((.35 * math.sin(t * .9 + i * 2), .2 * math.cos(t + i), .8 + (i + .25) * 1.17), rot(0, 0, i * 50), .34 + .1 * q[1])
        for i, o in enumerate(po):
            q = kp[i]
            z_ = .7 + (i + .3) * 1.15
            a = t * (1.2 + q[0]) + q[1] * 6
            k_ = BACK(LI(v, z_ / HT, z_ / HT + .12)) + .001
            o.hide_render = bool(k_ < .02)
            o.matrix_world = cub.matrix_world @ mat4((.28 * math.sin(a), -.30 + .2 * math.cos(a), z_ + .1 * math.sin(t * 3 + i)), rot(0, 0, 0 if math.cos(a) > 0 else 180), k_ * (1.3 + .4 * q[2]))
        zb = (kb[:, 0] + t * (.35 + .3 * kb[:, 3])) % 1 * HT
        on = zb < HT * v
        bu.pose(np.stack([(kb[:, 1] - .5) * 1.5, (kb[:, 2] - .5) * 1.5, zc + zb], 1), (.02 + .035 * kb[:, 3]) * on)
        h = .392 * K * (1 - .45 * ec * 1.6)
        g = ((-.20, .03, .43), (.20, .03, .43), (-.10 - .25 * ec, .03, -.33 + .36 * ec), (.10 + .25 * ec, .03, -.33 + .36 * ec))
        b.pose((0, 0, h + .012 * math.sin(t * 44) * s), rot(2 * s, 2 * math.sin(t * 30) * s, 180), K, g, ecrase=(1 + .16 * s, 1 + .16 * s, 1 - .15 * s), bouche=.25 + .65 * s, yeux=1.0 + .4 * s, regard=(.4 * math.sin(t * 2), .8 * (1 - s) - .5 * s), sourcil=.1 + .85 * s, tete=(2, 3 * math.sin(t * 24) * s, 0))
        bo.matrix_world = mat4((0, 0, h + .12), rot(3, 3, 0), K * .62)
        sp.eclate((0, -.6, zc + .2), e - .12, 3.0, .7, -6, .05)
        F.eclate((0, 0, .1), e - .12, 1.9, .1, .4, .6, .9, .05, .2)
        pose_cam(c, t, (0, (-1.0, -5.6, 1.7), (.0, 0, 2.05), 30), (.45, (-.9, -6.1, 1.8), (.0, 0, 2.25), 30), (eau_ - .05, (-.9, -17.0, 3.6), (.25, 0, 4.0), 33), (d, (.9, -16.6, 3.5), (.25, 0, 3.95), 33), tremble=.1 + .9 * math.exp(-5 * max(0, e)) * (e > 0))
        return dict(haut=tuple(np.array(cub.matrix_world @ Vector((L_ + .25, -L_, HT)))), bas=tuple(np.array(cub.matrix_world @ Vector((L_ + .25, -L_, 0)))), toi=(0, 0, 1.6))
    return image


# ------------------------------------------------------------------ 15 : c'est un mur
def mur(d, choc=.86):
    """L'air qui n'a pas le temps de s'écarter : un vrai plafond de briques bleues."""
    from jupiter import Stries, Nuees, mat_nuage
    rendu(.34)
    ciel(sol=(.5, .6, .5), zenith=(.005, .07, .42), horizon=(.10, .46, .86), bas=(.38, .72, .95), nuages=0, force=1.1)
    soleil((-.5, .50, -.55), 4.4, (1, .92, .80), .02)
    soleil((.7, .2, .45), 1.6, (1, .45, .18), .4)
    nn = Nuees(10, mat_nuage("nm", (1, .97, .95), (.40, .62, .92), em=.16), g=6, large=(12, 18), fond=(8, 28), h=36, r=(1.2, 2.6))
    st = Stries(150, (1, 1, 1), 1.6, 3, (11, 8, 18))
    en, co = Engin(), Colonne()
    br = Mat("brique_a")
    p = pos(br, 1, False)
    f = br.n("LayerWeight", .35, sortie=1)
    b = br.bruit(p, 1.3, 4)
    k = br.melange(br.plage(b, .3, .7), (.03, .34, .78), (.16, .66, .98))
    k = br.melange(br.math("MULTIPLY", f, .6), k, (.85, .97, 1.0))
    br.fin(br.principe(k, .12, emission=k, force=.22, Coat_Weight=.8))
    m_ = boite((0, 0, 0), (1.06, .50, .46), br.m, biseau=.06)
    P = []
    for z in range(3):
        for y in range(9):
            for x in range(9):
                P.append(((x - 4) * 1.12 + .56 * ((y + z) % 2), (y - 3.6) * .56, 3.05 + z * .52))
    P = np.array(P)
    n = len(P)
    bs = Copies(fusion([m_], "bri"), n, "briques", True)
    r = np.random.default_rng(4)
    ax, kk = r.normal(0, 1, (n, 3)), r.random((n, 3))
    ax /= np.linalg.norm(ax, axis=1)[:, None]
    E = Eclats(170, br.m, g=3)
    ee, ek = r.normal(0, 1, (170, 3)), r.random((170, 2))
    et = Etincelles(200, (1, .45, .08), 4, g=7)
    on_ = rond(1.0, .05, brille("onde_m", (1, .92, .75), 2.2), n=90)
    c = Camera(30)

    def image(t):
        e = t - choc
        z = -3.7 + 4.75 * LI(t, -.25, choc) ** 1.7 if e < 0 else 1.05 + .55 * OUT(LI(e, 0, .5))
        s = 26 * min(t, choc) + 7 * max(0, e)
        nn.pose(-s * .8)
        st.pose(-s * 2, l=3.5 if e < 0 else .6, op=.55 if e < 0 else .2, c=(0, 4.8, 0), vide=.8)
        x = math.exp(-6 * e) * math.cos(e * 30) if e > 0 else 0
        en.pose((0, 0, z), rot(6 * math.sin(t * 14), 5 * math.sin(t * 11), 0), 1, tour=-35, ecrase=(.46 + .18 * (1 - math.exp(-3 * e)) - .10 * x) if e > 0 else .94, plie=-.10 if e < 0 else .25 * math.sin(e * 30) * math.exp(-3 * e))
        en.p.chauffe(.12 if e < 0 else .12 + .42 * LI(e, 0, .5))
        co.pose(z - 5, z + .02, .03, .96, t, v=17, amp=.46, bulbe=.3 + .4 * math.exp(-4 * max(e, 0)) * (e > 0))
        dd = P - V(0, 0, 2.0)
        D = np.linalg.norm(P - V(0, 0, 2.9), axis=1)
        a = np.maximum(0, e - .045 * D) if e > 0 else np.zeros(n)
        f_ = np.exp(-D / 3.0)
        q = P + dd / np.linalg.norm(dd, axis=1)[:, None] * ((11 * f_ + 1.4) * (1 - np.exp(-2.6 * a)) / 2.6 * 1.6)[:, None] - np.stack([0 * a, 1.4 * a * f_ * 2, 1.2 * a * a], 1)
        bs.pose(q, ax, a * (1 + 9 * kk[:, 0]) * (.3 + f_), 1.0)
        h = max(e, 0)
        E.pose(np.array([0, -.2, 2.9]) + np.stack([ee[:, 0] * 3.0, -np.abs(ee[:, 1]) * 2.4, ee[:, 2] * 1.6 - .4], 1) * (1 - math.exp(-3 * h)) * 1.3 - np.array([0, 0, 2.0]) * h * h, ek[:, 0] * 15 * h, (.10 + .30 * ek[:, 1] ** 2) * (e > 0))
        et.eclate((0, 0, 2.6), e, 7, .7, -2, .06)
        w = OUT(LI(e, 0, .45))
        on_.matrix_world = mat4((0, 0, 2.75), rot(0, 0, 0), .6 + 5.5 * w)
        on_.hide_render = bool(e <= 0 or w > .97)
        c.pose((-1.7 + .6 * t, -8.6 + .5 * t, -.15), (0, 0, 1.30), focale=30, tremble=.5 + 3.2 * math.exp(-6 * max(0, e)) * (e > 0), t=t, roulis=-.05)
        return dict(mur=(0, -1, 3.6), plaque=(0, 0, z))
    return image


# ------------------------------------------------------------------ 16 : sans doute brûlé, en moins d'une seconde
def brule(d, flash=2.72):
    from arret import espace_bleu
    from jupiter import Stries, Nuees, mat_nuage
    espace_bleu(.36, haut=(.006, .015, .11), bas=(.03, .22, .55), voile=(.10, .05, .34))
    st = Stries(150, (1, .75, .45), 1.8, 3, (11, 8, 18))
    en = Engin()
    co, co2 = Colonne(80, 100, "flamme1", 1.5), Colonne(60, 80, "flamme2", 1.9)
    # coiffe d'air brûlant devant lui
    m = Mat("choc_p")
    f = m.n("LayerWeight", .5, sortie=1)
    b = m.bruit(pos(m), 2.2, 4, .6)
    k_ = m.attr("k")
    a = m.math("MULTIPLY", m.math("MULTIPLY", m.plage(f, .15, .95), m.plage(b, .2, .7, .55, 1.0)), k_, borne=True)
    m.fin(m.n("MixShader", a, m.n("BsdfTransparent"), m.n("Emission", m.rampe(f, (0, (1, .10, .01)), (.5, (1, .36, .03)), (1, (1, .80, .40))), 2.2)))
    na, nv = 72, 34
    A, U = np.meshgrid(np.linspace(0, 2 * np.pi, na + 1), np.linspace(0, 1, nv))
    cap = maillage("coiffe", np.zeros((na * nv + nv, 3)), grille(na + 1, nv), m.m, attrs=("k",))
    cap.visible_shadow = False
    et, et2, et3 = Etincelles(330, (1, .30, .03), 2.2, g=3), Etincelles(420, (1, .24, .015), 1.9, g=9), Etincelles(160, (1, .55, .10), 2.4, g=12)
    go = Etincelles(70, (1, .24, .02), 3.0, g=15)
    hal = lampe((0, -1.5, 1.6), 300, (1, .45, .14), .7)
    F = Fumee(70, (.35, .22, .26), .55, .25, 1.6, g=5)
    bl = Nuage(13, (1.0, .40, .02), (.90, .04, .002), g=9, em=1.5)
    bd = np.random.default_rng(8).normal(0, 1, (13, 3))
    bd /= np.linalg.norm(bd, axis=1)[:, None]
    c = Camera(32)

    def image(t):
        h = .30 + .70 * SS(t, .1, 2.3)
        e = t - flash
        vif = e < .03
        st.pose(-t * 62, l=3.8, op=.5 * (1 - LI(e, 0, .15)), c=(0, 4.8, 0), vide=.8)
        s = 1 - .42 * SS(t, 1.5, flash)                                        # il s'use, il rapetisse
        P = V(.05 * math.sin(t * 51), 0, .07 * math.sin(t * 43))
        en.pose(P, rot(5 * math.sin(t * 12), 6 * math.sin(t * 10), 10 * t), s, tour=-35, mou=SS(t, .9, 2.0), ecrase=.86 - .34 * SS(t, 1.3, 2.5), plie=-.15 - .1 * math.sin(t * 36))
        en.p.chauffe(h)
        en.f.su.default_value = float(.9 * SS(t, .7, 1.7))
        en.f.ch.default_value = float(max(0, h - .35) * 1.2 * (.5 + .5 * SS(t, 1.4, 2.4)))
        for o in [*en.p.e.children, en.f.o]:
            o.hide_render = bool(not vif)
        pu = 1 + .05 * math.sin(t * 57)
        on = s * (1 if vif else 0)
        L = 6.2
        co.pose(P[2] - L, P[2] + .03, .04 * on, .97 * on, t, v=18, amp=.48, ech=.9, bulbe=.32 * on)
        co2.pose(P[2] - .75 * L, P[2] + .05, .15 * on, .30 * on, t + 3, v=26, amp=.3, ech=1.1, bulbe=.0)
        r = np.sin(U * np.pi * .5) ** .8
        q = fbm(np.cos(A) * 2 + 4, np.sin(A) * 2 + U * 4 + t * 20, 3, 5) - .5
        zz = 2.15 * s * (1 - U ** 2.3) * pu - .30 * U ** 3 - .15
        Rr = r * 1.42 * s * pu * (1 + .12 * q * U)
        bouge(cap, np.stack([P[0] + Rr * np.cos(A), Rr * np.sin(A), P[2] + zz + .12 * q], -1).reshape(-1, 3), k=(np.clip(U * 3.0, .25, 1) * (.35 + .5 * h) * (1 if vif else 0)).ravel())
        et.jet(P + V(0, 0, .2), (0, 0, -8), t, .8, .34, 0, .06, .4 + .6 * h if vif else 0)
        go.jet(P, (0, 0, -5), t, .9, .45, -3, .13, SS(t, 1.2, 2.2) if vif else 0)
        hal.data.energy = 420 * h * (1 + .2 * math.sin(t * 43)) * (1 if vif else 0) + 2400 * math.exp(-7 * max(e, 0)) * (not vif)
        F.jet((0, .8, -3.0), (0, 0, -5), t, 1.2, .4, 1.3, .5 * (1 - LI(e, 0, .6)), .2)
        et2.eclate(P, e, 6.5, 1.0, -1.2, .11, (0, 0, .6))
        et3.eclate(P, e, 9.0, .7, 0, .04)
        g = BACK(LI(e, -.04, .14)) * (1 - LI(e, .22, .68)) ** .7              # boule de feu en chou-fleur, qui se défait
        for i, o in enumerate(bl.L):
            o.location = P + bd[i] * (.55 + 1.5 * OUT(LI(e, 0, .6))) * (i > 0)
            o.scale = ((.80 + .55 * bl.k[i][0]) * g * (1.3 if i == 0 else 1) + .001,) * 3
            o.rotation_euler = (i, i * 2 + e, e * 2)
            o.hide_render = bool(g < .02)
        u = t / d
        c.pose((-1.7 + 2.2 * u, -7.4 + 1.0 * SS(t, 0, 2.5) - 1.3 * SS(e, 0, .5), -.35 - .2 * u), (0, 0, .35 - .15 * SS(t, 1, 2.5)), focale=32, tremble=1.3 + .9 * h + (2 * math.exp(-5 * e) if e > 0 else 0), t=t, roulis=-.06 + .10 * u)
        return dict(plaque=tuple(P), flamant=tuple(P + V(0, 0, 1.2)))
    return image


# ------------------------------------------------------------------ 17 : une étoile filante à l'envers
def transat(c1=(.95, .10, .22), c2=(.97, .95, .90)):
    b = bois("trans_b", (.80, .50, .22), (.55, .30, .11), 3)
    L = []
    for s in (-1, 1):
        L += [tube([(s * .36, .62, .0), (s * .36, -.62, 1.02)], .028, b, cotes=8), tube([(s * .33, -.55, .0), (s * .33, .55, .46)], .028, b, cotes=8)]
    L += [tube([(-.38, .55, .46), (.38, .55, .46)], .026, b, cotes=8), tube([(-.38, -.62, 1.02), (.38, -.62, 1.02)], .026, b, cotes=8)]
    k = np.linspace(0, 1, 16)
    y, z = MIX(.55, -.62, k), MIX(.46, 1.02, k) - .28 * np.sin(k * np.pi) * (1 - .3 * k)
    for i in range(6):
        x0, x1 = -.32 + i * .64 / 6, -.32 + (i + 1) * .64 / 6
        L.append(maillage("toile_t", np.stack([np.stack([np.full(16, x0), y, z], 1), np.stack([np.full(16, x1), y, z], 1)], 1).reshape(-1, 3), grille(2, 16), uni("trans%d" % (i % 2), (c1, c2)[i % 2], .8)))
    return famille("transat", L)


def etoile(d):
    """La nuit, sur leurs transats : le trait de feu part de l'horizon et monte."""
    nevada("nuit", .62, g=30, plat=3.0, josues=10, mesas=((-24, 66, 10, 13), (17, 78, 9, 15), (-52, 80, 14, 13), (48, 74, 12, 15)))
    m = bpy.context.scene.world
    Ps = np.random.default_rng(3).random((420, 4))
    az, el = (Ps[:, 0] - .5) * 1.5, .02 + Ps[:, 1] ** 1.1 * 1.15
    pt = Points("etoiles_n", 420, brille("etoile_n", (.86, .90, 1.0), 2.4))
    D = np.stack([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)], 1) * 400
    fe = lampe((-2.1, .4, .6), 90, (1, .50, .18), .3)
    sa, so = savant(), soudeur(masque=False)
    K = 1.7
    TR = [transat(), transat((.02, .50, .56))]
    fl = Flamant()
    # petit feu de camp
    br = bois("buche", (.30, .14, .06), (.14, .06, .03), 3)
    for a in range(5):
        tube([(-2.0 + .30 * math.cos(a * 1.26), .6 + .30 * math.sin(a * 1.26), .08), (-2.0 - .05 * math.cos(a * 1.26), .6, .34)], .055, br, cotes=10)
    fx = Colonne(30, 30, "feu_camp", 1.7)
    ro = roche("pierre_f", ((.34, .26, .25), (.50, .40, .36), (.2, .15, .15)), 3)
    for a in range(9):
        o = caillou(ro, a, .13, 14)
        o.location = (-2.0 + .46 * math.cos(a * .7), .6 + .46 * math.sin(a * .7), .06)
    nt, nc = 90, 10
    tm = Mat("queue")
    k = tm.attr("c")
    f = tm.math("SUBTRACT", 1.0, tm.n("LayerWeight", .5, sortie=1))
    tm.fin(tm.n("MixShader", tm.math("MULTIPLY", k, tm.math("POWER", f, 1.1), borne=True), tm.n("BsdfTransparent"), tm.n("Emission", tm.rampe(k, (0, (.55, .05, .42)), (.35, (1, .10, .05)), (.7, (1, .38, .03)), (1, (1, .86, .48))), 3.2)))
    q_ = tube(np.zeros((nt, 3)) + np.arange(nt)[:, None], .05, tm.m, cotes=nc)
    q_.data.attributes.new("c", "FLOAT", "POINT")
    te = sphere((0, 0, 0), .62, brille("tete_e", (1, .90, .62), 7), s=24)
    ha = Mat("halo_e")
    f = ha.math("SUBTRACT", 1.0, ha.n("LayerWeight", .5, sortie=1))
    ha.fin(ha.n("MixShader", ha.math("MULTIPLY", ha.math("POWER", f, 3.0), .75), ha.n("BsdfTransparent"), ha.n("Emission", (1, .50, .14), 1.6)))
    h1 = sphere((0, 0, 0), 2.6, ha.m, s=40)
    et = Etincelles(160, (1, .60, .20), 4, g=3)
    lu = lampe((0, 40, 10), 26000, (1, .55, .25), 2.0)
    c = Camera(28)
    tr = lambda u: V(6.5 - 9.5 * u - 2.5 * u * u, 60, 3.5 + 44 * u ** 1.15)

    def image(t):
        u = LI(t, -.16, d * 1.02) ** 1.12
        p = tr(u)
        te.location = h1.location = lu.location = p
        te.scale = (1 + .2 * math.sin(t * 50),) * 3
        s = np.linspace(max(0, u - .62), u, nt)
        C = np.array([tr(x) for x in s])
        Tn = np.gradient(C, axis=0) + 1e-6
        Tn /= np.linalg.norm(Tn, axis=1)[:, None]
        U = np.cross(Tn, [0, 1.0, 0])
        U /= np.linalg.norm(U, axis=1)[:, None]
        W = np.cross(Tn, U)
        a = np.linspace(0, 2 * np.pi, nc, endpoint=False)
        v = np.linspace(0, 1, nt)
        rr = .06 + .62 * v ** 1.5
        bouge(q_, (C[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])).reshape(-1, 3), c=np.repeat(v ** 1.3, nc))
        et.jet(p, (tr(u) - tr(u + .05)) * 3.0, t, .7, .22, -4, .20)
        fx.pose(.06, .95 + .1 * math.sin(t * 20), .26, .02, t, c=(-2.0, .6), v=3, amp=.5, ech=2.4)
        fe.data.energy = 90 * (1 + .25 * math.sin(t * 31) * math.sin(t * 17))
        fe.location = (-2.0, .4, .75)
        cam = V(.15 - .1 * t, -6.3, 1.75)
        pt.pose(D + cam, 1.0 * (.35 + .9 * Ps[:, 2] ** 3) * (1 + .3 * np.sin(t * 6 + Ps[:, 3] * 40)))
        for (x, b, o, s_) in ((-.62, sa, TR[0], 1), (1.12, so, TR[1], -1)):
            o.matrix_world = mat4((x, .55, 0), rot(0, 0, 6 * s_), 1.3)
            br_ = ((-.34, .22, .50 + .03 * math.sin(t * 11)) if s_ > 0 else (-.20, .16, .05), (.20, .16, .05) if s_ > 0 else (.30, .16, .58 + .03 * math.sin(t * 10)), (-.09, .30, -.10), (.09, .30, -.10))
            b.pose((x, .42, .72), rot(-28, 0, 6 * s_), K, br_, bouche=.7, yeux=1.3, tete=(-22, 0, 12 - 16 * u))
        fl.pose(mat4((.24, 1.0, 0), None, .9), tourne=100, plie=.03 * math.sin(t * 3))
        c.pose(cam, (-.05, 0, 2.62 + .25 * t), focale=28, tremble=.05, t=t, roulis=.03 * t)
        return dict(etoile=tuple(p))
    return image


# ------------------------------------------------------------------ 18 : si un extraterrestre a reçu un couvercle…
def extraterrestre():
    """Bonhomme vert à trois yeux, deux antennes."""
    b = Bonhomme("et", (.62, .12, .78), "technicien", peau=(.22, .78, .12), cheveux=(.06, .32, .04))
    b.L["charlotte"].hide_render = True
    for q in ("oreilleg", "oreilled", "nez"):
        b.L[q].hide_render = True
    v = b.mats["peau"]
    jo = uni("pompon_e", (1.0, .62, .02), .3, emission=.6)
    b.an = []
    for s in (-1, 1):
        o = tube([(s * .05, 0, .27), (s * .09, 0, .37), (s * .13, .01, .45)], .012, v, cotes=8)
        o.parent = b.tete
        p = sphere((s * .13, .01, .47), .034, jo, s=18)
        p.parent = b.tete
        b.an.append(p)
    bl, no = uni("o3", (.97, .97, .95), .12, Coat_Weight=.5), uni("o3n", (.01, .01, .01), .1)
    o = sphere((0, .112, .245), .040, bl, s=24)
    o.scale = (1, .55, 1.1)
    b.p3 = sphere((0, .136, .245), .020, no, s=18)
    b.p3.scale = (1, .45, 1)
    o.parent = b.p3.parent = b.tete
    for c in "gd":
        b.L["sourcil" + c].hide_render = True
    return b


def telephone():
    """Vieux téléphone rouge à cadran ; renvoie le socle et le combiné (à part)."""
    ro, no, bl = uni("tel_r", (.90, .02, .03), .15, Coat_Weight=1), uni("tel_n", (.02, .02, .02), .3), uni("tel_b", (.96, .95, .90), .3)
    b = maillage("socle_t", [(-.24, -.24, 0), (.24, -.24, 0), (.24, .20, 0), (-.24, .20, 0), (-.13, -.05, .24), (.13, -.05, .24), (.13, .13, .24), (-.13, .13, .24)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ro, lisse=False)
    k = b.modifiers.new("b", "BEVEL")
    k.width, k.segments = .035, 4
    L = [b]
    o = revolution([(0, 0), (.125, 0), (.125, .02), (0, .03)], bl, cotes=40)
    o.rotation_euler, o.location = (.90, 0, 0), (0, -.155, .135)
    L.append(o)
    for i in range(9):
        a = i / 9 * 5.2 + .6
        o = revolution([(0, 0), (.022, 0), (0, .006)], no, cotes=14)
        o.rotation_euler, o.location = (.90, 0, 0), (.085 * math.cos(a), -.155 + .085 * math.sin(a) * math.cos(.9) - .022, .135 + .085 * math.sin(a) * math.sin(.9) + .018)
        L.append(o)
    s = famille("socle_tel", L)
    c = famille("combine", [fuseau([(-.17, 0, .0), (-.08, 0, .07), (.08, 0, .07), (.17, 0, .0)], [.035, .034, .034, .035], [.035, .032, .032, .035], ro, haut=(0, 1, 0), n=26)] + [revolution([(0, -.055), (.062, -.055), (.068, -.02), (.045, .03), (0, .04)], ro, cotes=28) for _ in range(2)])
    for o, x in zip(c.children[1:], (-.185, .185)):
        o.location = (x, 0, -.01)
    return s, c


def alien(d, choc=.55, lit=1.5, prend=3.25):
    """Petite planète violette : le couvercle se plante dans la soucoupe, le flamant est noir de suie ; il sort le téléphone."""
    from arret import espace_bleu
    espace_bleu(.48, haut=(.010, .05, .12), bas=(.02, .22, .24), voile=(.02, .34, .30))
    R0 = 5.2
    th, ph = np.linspace(1e-3, np.pi, 220), np.linspace(0, 2 * np.pi, 440)
    Pq, Hq = np.meshgrid(ph, th)
    D = np.stack([np.sin(Hq) * np.cos(Pq), np.sin(Hq) * np.sin(Pq), np.cos(Hq)], -1).reshape(-1, 3)
    r = np.random.default_rng(11)
    h = .05 * (fbm(D[:, 0] * 4 + 9, D[:, 1] * 4 + D[:, 2] * 3, 5, 3) - .5)
    for i in range(70):                                                       # cratères
        q = r.normal(0, 1, 3)
        q /= np.linalg.norm(q)
        w = r.uniform(.06, .20)
        if q[2] > .90 and abs(q[0]) < .36:
            continue
        x = np.linalg.norm(D - q, axis=1) / w
        h += w * (-.30 * np.clip(1 - x ** 2, 0, 1) + .16 * np.exp(-((x - 1.05) / .18) ** 2))
    m = Mat("violette")
    p = pos(m, 1, True)
    b = m.bruit(p, 1.3, 6, .62)
    k = m.melange(m.plage(b, .35, .7), (.34, .06, .60), (.78, .20, .66))
    k = m.melange(m.math("MULTIPLY", m.plage(m.bruit(p, 7, 5, .7), .52, .75), .5), k, (1.0, .50, .62))
    m.fin(m.principe(k, .85, normale=relief_(m, m.bruit(p, 9, 6, .65), .45, .05)))
    o = maillage("petite_p", D * (R0 * (1 + h * .5))[:, None], grille(440, 220)[:, ::-1], m.m)
    o.location = (0, 0, -R0)
    # champignons et cristaux
    pi, ch = uni("pied_ch", (.95, .88, .74), .6), uni("chap_ch", (.02, .72, .66), .3, emission=.25, Coat_Weight=.5)
    mo = fusion([revolution([(.05, 0), (.035, .2), (.05, .34)], pi, cotes=16), revolution([(0, .30), (.20, .30), (.21, .34), (.15, .46), (.06, .52), (0, .53)], ch, cotes=28)], "champi")
    a = np.array([-1.05, -.52, .62, .98, .30, -.28, -.75, 1.2, .75, -.12])
    y = np.array([.6, 1.6, 1.3, .2, 2.5, 2.7, -.8, 1.4, -1.0, 3.4])
    n = len(a)
    co = Copies(mo, n, "champis", True)
    zz = np.sqrt(R0 ** 2 - y ** 2)
    co.pose(np.stack([zz * np.sin(a), y, zz * np.cos(a) - R0], 1), np.tile([0, 1.0, 0], (n, 1)), a, r.uniform(1.0, 2.2, n))
    pl2 = sphere((-4.6, 16, 8.2), 1.5, uni("lune_o", (1.0, .55, .10), .7), s=48)
    revolution([(1.9, 0), (2.7, 0), (2.7, .03), (1.9, .03)], uni("ann_o", (1.0, .82, .45), .7), cotes=90).matrix_world = mat4((-4.6, 16, 8.2), rot(20, -24, 0))
    # la soucoupe
    ac, li, ve = metal("souc_a", (.80, .84, .90), .16, 0, .05), uni("souc_l", (1, .70, .05), .2, emission=2.0), Mat("dome")
    f = ve.n("LayerWeight", .35, sortie=1)
    ve.fin(ve.n("MixShader", ve.math("ADD", .16, ve.math("MULTIPLY", f, .6)), ve.n("BsdfTransparent", (.55, 1, .9)), ve.n("BsdfGlossy", (.5, 1, .9), .03)))
    L = [revolution([(0, .25), (.55, .27), (1.15, .46), (1.62, .62), (1.68, .68), (1.62, .74), (1.2, .88), (.78, 1.0), (.74, 1.02), (0, 1.02)], ac, cotes=96), rond(1.66, .05, uni("souc_r", (.95, .06, .30), .3)), revolution([(.72, 1.02), (.70, 1.2), (.58, 1.42), (.34, 1.58), (0, 1.63)], ve.m, cotes=64)]
    L[1].location = (0, 0, .68)
    for i in range(12):
        t_ = i / 12 * 6.2832
        L.append(sphere((1.42 * math.cos(t_), 1.42 * math.sin(t_), .815), .075, li, s=16))
    for i in range(3):
        t_ = i / 3 * 6.2832 + .5
        L += [tube([(.8 * math.cos(t_), .8 * math.sin(t_), .36), (1.25 * math.cos(t_), 1.25 * math.sin(t_), -.12)], .05, ac, cotes=10), sphere((1.25 * math.cos(t_), 1.25 * math.sin(t_), -.12), .12, ac, s=18)]
    so = famille("soucoupe", L)
    en = Engin(suie=.85)
    en.p.chauffe(.0)
    e_ = extraterrestre()
    K = 2.1
    TR = transat((.02, .62, .58), (1.0, .80, .20))
    s_, cb = telephone()
    cai = boite((0, 0, 0), (.62, .55, .46), peinture("caisse_e", (1.0, .55, .02), .3), biseau=.05)
    fil = tube(np.zeros((40, 3)) + np.arange(40)[:, None], .014, uni("fil_t", (.90, .02, .03), .3), cotes=6)
    F, F2 = Fumee(46, (.30, .27, .32), .6, .3, 2.2, g=3), Fumee(70, (1.0, .72, .90), .55, .4, 1.6, g=6)
    et = Etincelles(130, (1, .70, .25), 5, g=4)
    E = Eclats(46, uni("bouts_s", (.60, .95, .92), .1, Coat_Weight=1), g=5)
    ev = r.normal(0, 1, (46, 3))
    lampe((-3.4, -5.2, 4.2), 420, (1, .88, .76), 1.2)
    lampe((3.5, 2.5, 4.0), 260, (.30, 1.0, .85), 1.0)
    c = Camera(32)

    def image(t):
        e = t - choc
        # le couvercle arrive, se plante de biais dans la soucoupe
        S0 = V(1.02, 1.55, -.18)
        ro_ = rot(0, 9 + (10 * math.exp(-4 * e) * math.sin(e * 16) if e > 0 else 0), 0)
        so.matrix_world = mat4(S0 + V(0, 0, (-.10 * math.exp(-5 * e) * math.cos(e * 20) if e > 0 else 0)), ro_, .98)
        fin_ = V(.72, 1.18, 1.32)
        u = LI(t, -.25, choc)
        q = fin_ + V(-5.5, -1.0, 8.5) * (1 - u) ** 1.0
        Rf = rot(-12, 24, 0)
        vib = 9 * math.exp(-4 * e) * math.sin(e * 34) if e > 0 else 0
        en.pose(q, (Rf @ rot(0, vib, 0)) if e > 0 else rot(260 * (1 - u), 24 + 420 * (1 - u), 0), .74, tour=-50, plie=(.5 * math.exp(-3 * e) * math.sin(e * 24) if e > 0 else 0) + .05, ecrase=1 - (.3 * math.exp(-6 * e) * math.cos(e * 26) if e > 0 else 0))
        en.p.chauffe(.20 * (1 - LI(t, .4, 2.0)))
        F.jet(fin_ + V(.0, -.1, .9), (.10, 0, 1.0), t, 1.5, .05, .32, .75 * LI(e, .1, .5), .22)
        F2.eclate(fin_ + V(0, -.3, .0), e, 1.5, .1, .35, .7, .9, .2)
        et.eclate(fin_ + V(0, -.3, .1), e, 5, .8, -4, .05)
        E.pose(fin_ + np.stack([ev[:, 0], -np.abs(ev[:, 1]), np.abs(ev[:, 2]) * 1.6], 1) * 2.2 * max(e, 0) - np.array([0, 0, 3.0]) * max(e, 0) ** 2, max(e, 0) * 9, .16 * (e > 0) * (1 - LI(e, .5, .9)))
        # lui : tranquille, puis il sursaute, regarde, et décroche
        su = .22 * math.sin(np.pi * LI(e, .02, .34)) if e > 0 else 0
        k1, k2, k3 = SS(t, choc, choc + .12), SS(t, lit - .05, lit + .25), SS(t, prend - .35, prend)
        X = V(-.86, -.35, .66)
        TR.matrix_world = mat4((-.86, -.30, -.06), rot(0, 0, 180 + 18), 1.5)
        Re = rot(-16 * (1 - k1) - 4, 0, 180 + 18 - 42 * k1 * (1 - k3) + 4 * k3)
        Ri = np.array(Re).T
        B = X + V(0, 0, su)
        mn = lambda w: tuple(Ri @ (np.asarray(w, float) - B) / K)
        tel = V(-.02, -1.05, .44)
        repos = tel + V(0, .04, .29)
        do = V(.20, .05, .36)                                                 # le combiné contre la joue (repère du corps)
        main = MIX(V(*mn(repos + V(0, 0, .05))), do, SS(t, prend, prend + .28))
        bd = MIX(V(.20, .16, .04), main, SS(t, prend - .30, prend - .02))
        pan = V(.30, .16, .44)
        bg = MIX(MIX(V(-.20, .16, .04), V(-.30, .14, .46), k1), V(-.24, .22, .22), k2)
        par_ = abs(math.sin(t * 13)) * SS(t, prend + .28, prend + .35)
        e_.pose(B, Re, K, (bg, MIX(bd, pan, k1 * (1 - k2)), (-.09, .30, -.10 - .12 * k3), (.09, .30, -.10 - .12 * k3)), bouche=.10 + .80 * k1 * (1 - k2) + .35 * k2 * (1 - k3) + .6 * par_, yeux=1.0 + .45 * k1 * (1 - k3), regard=(.75 * k1 * (1 - k3), .35 * k1 * (1 - k3)), tete=(-4, 10 * math.sin(t * 3) * k2, 0))
        e_.p3.location = (.014 * k1 * (1 - k3), .136, .245 + .01 * k1)
        tr = .02 * math.sin(t * 90) * SS(t, 2.5, 2.6) * (1 - LI(t, prend - .05, prend))
        cai.location = (-.02, -1.02, .20)
        s_.matrix_world = mat4(tel + V(tr, 0, abs(tr)), rot(0, 0, 8), 1.12)
        g = SS(t, prend, prend + .28)
        bpy.context.view_layer.update()
        mm = np.array(Re @ Vector(bd)) * K + B
        Rc = rot(0, 0, 8) if g <= 0 else (Re @ rot(0, 0, 0) @ rot(0, 62 * g, 0) @ rot(0, 0, 78 * g))
        pc = repos + V(tr, 0, abs(tr)) if t < prend else mm + V(.0, -.05, .05)
        cb.matrix_world = mat4(pc, Rc, 1.12)
        s = np.linspace(0, 1, 40)
        C = MIX((tel + V(.2, .0, .08))[None], (pc + V(0, -.02, -.10))[None], s[:, None]) - V(0, 0, 1) * (.22 * np.sin(s * np.pi))[:, None] + .035 * np.stack([np.cos(s * 95), 0 * s, np.sin(s * 95)], 1)
        n_ = np.linspace(0, 2 * np.pi, 6, endpoint=False)
        bouge(fil, (C[:, None] + .014 * np.stack([np.cos(n_), .5 * np.sin(n_), np.sin(n_)], 1)[None]).reshape(-1, 3))
        pose_cam(c, t, (0, (-.7, -8.2, 2.5), (.10, 0, 1.55)), (choc + .1, (-.5, -7.8, 2.4), (.12, 0, 1.50)), (2.3, (-.1, -7.2, 2.2), (.08, 0, 1.42)), (prend, (-.2, -6.2, 1.9), (-.18, 0, 1.28)), (d, (-.35, -5.5, 1.8), (-.22, 0, 1.30)), tremble=.06 + 1.8 * math.exp(-6 * max(e, 0)) * (e > 0))
        return dict(plaque=tuple(fin_), alien=tuple(B + V(0, 0, 1.2)), tel=tuple(tel))
    return image



ORDRE = dict(envol=1, poids=2, cherche=(2, 1.5), nevada_=3, soude=4, calcul=5, camera=6, boum=7, pellicule=(7, 1.05), vitesse=8, marseille=(8, 3.05), quitte=9, air=11, colonne=12, mur=13, brule=14, etoile=15, alien=16)

SCENES = {k: globals().get(k) for k in ORDRE}
