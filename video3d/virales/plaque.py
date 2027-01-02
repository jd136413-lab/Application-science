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
            c = m.rampe(h, (0, (.9, .03, .0)), (.45, (1, .20, .01)), (1, (1, .78, .36)))
            return m.fin(m.principe(sh_c, rug, met, emission=c, force=m.math("MULTIPLY", m.math("POWER", h, 1.3), 3.2), **k))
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
            z = z - k * .75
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

    def __init__(self, na=72, nz=90, nom="colonne", force=2.2):
        m = Mat(nom)
        f = m.math("SUBTRACT", 1.0, m.n("LayerWeight", .45, sortie=1))
        k = m.math("ADD", m.math("MULTIPLY", f, .62), m.math("MULTIPLY", m.attr("c"), .62))
        co = m.rampe(k, (.16, (.55, .012, .003)), (.36, (1.0, .085, .004)), (.58, (1.0, .30, .012)), (.80, (1.0, .66, .07)), (1.0, (1.0, .92, .52)))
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
        bouge(self.o, np.stack([c[0] + k * np.cos(a), c[1] + k * np.sin(a), z], -1).reshape(-1, 3), c=LI(n * .6 + n2 * .5, .25, .80).ravel())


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
    et, et2 = Etincelles(260, g=3, em=5), Etincelles(140, (1, .8, .35), 7, g=5)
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
        z = 2.75 + 2.2 * t + 3.2 * t * t + 30 * max(0, t - 1.85) ** 2 * 2.2
        zc = 2.55 + 2.0 * t + 2.9 * t * t                                     # la caméra suit, puis se fait distancer
        R = rot(5 * math.sin(t * 9) + 3, 7 * math.sin(t * 7 + 1) - 3, 12 * t)
        P = V(.05 * math.sin(t * 31), .04 * math.sin(t * 27), z)
        en.pose(P, R, 1.0, tour=-38, plie=.10 + .14 * math.sin(t * 17), ecrase=.93 + .05 * math.sin(t * 23))
        en.p.chauffe(.10)
        L = min(z + .5, 16)
        co.pose(z - L, z + .02, 1.45 + .03 * L, .98, t, v=9, amp=.36, bulbe=.15)
        hal.location = (0, -2.2, z - 1.0)
        hal.data.energy = 1100 * (1 + .25 * math.sin(t * 41))
        nu.couronne((0, 0, 0), 2.1 + 2.4 * OUT(LI(t, -.4, 2.2)), 1.15 + .9 * OUT(LI(t, -.3, 2.2)), t, .42)
        nu2.couronne((0, 0, .2), 1.15 + 1.0 * OUT(LI(t, -.4, 2.0)), .85 + .6 * LI(t, -.3, 2.2), t, .6)
        et.jet((0, 0, z - .1), (0, 0, -7), t, .8, .55, -3, .045)
        et2.jet((0, 0, z + .1), (0, 0, 2.5), t, .7, 1.3, -4, .035)
        e = t + .35
        q = ev * np.array([3.0, 2.2, 5.0]) * e + np.array([0, 0, .5]) - np.array([0, 0, 4.5]) * e * e
        E.pose(q, ek[:, 0] * 16 * t, (.08 + .22 * ek[:, 1] ** 2) * (q[:, 2] > 0))
        st.pose(-zc * 1.3, l=.5 + 1.3 * t, op=.45 * SS(t, .25, 1.1), c=(0, 2, zc), vide=1.9)
        a = agite("chute", t, 3.0, .07)
        k = OUT(LI(t, -.25, .7))
        sa.pose((-2.15 - 1.0 * k, -.9, .9 + .55 * math.sin(min(1, k * 1.05) * 3.0)), rot(-30 * k, -24 * k, 180 - 35), 1.75, a, bouche=1, yeux=1.4, regard=(.5, .9), sourcil=1, tete=(-20, 0, 0))
        so.pose((2.35 + 1.1 * k, -.4, .9 + .65 * math.sin(min(1, k * 1.05) * 3.0)), rot(-28 * k, 26 * k, 180 + 35), 1.75, agite("chute", t + 2, 3.2, .07), bouche=1, yeux=1.4, regard=(-.5, .9), sourcil=1, tete=(-20, 0, 0))
        b = SS(t, 1.75, 2.28)
        c.pose((-1.9 + .7 * t, -8.6 + .5 * t, zc - .75 - .3 * t), (-.02, 0, zc + .05 + 2.2 * b), focale=28, tremble=1.3, t=t, roulis=-.05)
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
    fl = famille("fleau", [tube([(-2.05, 0, .0), (-1.0, 0, .12), (0, 0, .16), (1.0, 0, .12), (2.05, 0, .0)], [.07, .10, .13, .10, .07], la, cotes=16)] + [sphere((s * 2.05, 0, 0), .12, la, s=20) for s in (-1, 1)])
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
            x, z = s * 2.05 * math.cos(a), 3.05 - s * 2.05 * math.sin(a)
            p.matrix_world = mat4((x, 0, z - 2.1), rot(0, -a * 20, 0))
            q.append(V(x, 0, z - 2.1))
        h = 5.5 * max(0, -e / tombe) ** 1.0 if e < 0 else 0
        ec = 1 - .30 * math.exp(-7 * e) * math.cos(e * 24) if e > 0 else 1.06
        en.pose(q[0] + V(0, 0, .03 + h), rot(0, -a * 20, 0), 1.0, tour=-40, ecrase=ec, plie=.15 * math.exp(-4 * max(e, 0)) * math.sin(max(e, 0) * 20))
        v.matrix_world = mat4(q[1] + V(0, 0, .02 + .10 * max(0, math.sin(LI(e, .0, .30) * np.pi))), rot(0, -a * 20, 90 + 32), .60)
        F.eclate(q[0] + V(0, 0, .1), e, 1.9, .10, .45, .5, .9, .1, .25)
        u = t / d
        c.pose((-1.3 + .8 * u, -9.6 + .9 * u, 2.0), (0, 0, 1.72), focale=32, tremble=1.0 * math.exp(-5 * max(e, 0)) * (e > 0) + .1, t=t, roulis=0)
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
            o.hide_render = g < .02
        F.jet((.7, -.2, .1), (-.4, -.1, .3), t, .9, .05, .3, .4 * m, .6)
        u = t / d
        pose_cam(c, t, (0, (-.9, -8.6, 2.3), (-.02, 0, 1.72)), (vu - .15, (-.5, -7.9, 2.1), (.02, 0, 1.75)), (vu + .35, (.15, -6.3, 2.1), (.18, 0, 1.80)), (d, (.25, -6.0, 2.1), (.20, 0, 1.82)))
        return dict(loupe=tuple(le), affiche=(-1.15, .4, 2.0))
    return image


#SUITE

ORDRE = dict(envol=1, poids=2, cherche=(2, 1.5), nevada_=3, soude=4, calcul=5, camera=6, boum=7, pellicule=(7, 1.05), vitesse=8, marseille=(8, 3.05), quitte=9, air=11, colonne=12, mur=13, brule=14, etoile=15, alien=16)

SCENES = {k: globals().get(k) for k in ORDRE}
