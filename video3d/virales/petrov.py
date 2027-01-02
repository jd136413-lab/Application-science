"""26 septembre 1983 : un officier (jouet anonyme) décide de ne pas croire l'ordinateur. Jouets, pas à l'échelle.
Fil rouge : le cahier de bord rouge, dans tous les plans, que personne ne remplit ; et l'ordinateur, têtu, qui a une tête (deux bobines, un écran)."""
from decor import *
import terre as T
from arret import fusion, Copies, famille, lit_co, mat4

ORDRE = dict(alarme=1, bunker=2, sirene=3, cinq=(3, 1.95), horloge=4, chefs=5, riposte=(5, 1.45), detail=6, centaines=7, observateurs=8, insiste=9, bascule=10,
             appel=11, attente=12, calme=(12, 1.62), quoi=13, nuages=(14, 1.25), heros=15, cahier=16, mains=17)

CREME, TURQ, PETROLE, KAKI, ROUGE = (.90, .80, .60), (.03, .42, .42), (.022, .115, .17), (.25, .40, .09), (.80, .018, .02)
VERT_E, ROUGE_E = (.10, 1.0, .42), (1.0, .045, .02)


# ------------------------------------------------------------------ petits outils
def lueur(nom, coul, force=1.0):
    """Matière qui brille, avec un réglage de force (renvoie la matière et la fonction de réglage)."""
    m = Mat(nom)
    v = m.n("Value", sortie=None).outputs[0]
    v.default_value = force
    m.fin(m.n("Emission", coul, v))

    def f(k):
        v.default_value = float(k)
    return m.m, f


def voyant(nom, coul, force=1.0):
    """Ampoule de plastique coloré, allumée ou éteinte."""
    m = Mat(nom)
    v = m.n("Value", sortie=None).outputs[0]
    v.default_value = force
    m.fin(m.principe(tuple(.5 * x + .02 for x in coul), .2, emission=coul, force=v, Coat_Weight=.6))

    def f(k):
        v.default_value = float(k)
    return m.m, f


def vers(d, tour=0.0):
    """Rotation qui met l'axe z de l'objet dans la direction d."""
    return Vector([float(x) for x in d]).to_track_quat("Z", "Y").to_matrix() @ rot(0, 0, tour)


def tube_co(P, r, cotes=8):
    P = np.asarray(P, float)
    Tn = np.gradient(P, axis=0)
    Tn /= np.linalg.norm(Tn, axis=1)[:, None] + 1e-9
    ref = np.array([.31, .2, .93])
    U = np.cross(Tn, ref)
    U /= np.linalg.norm(U, axis=1)[:, None] + 1e-9
    W = np.cross(Tn, U)
    a = np.linspace(0, 2 * np.pi, cotes, endpoint=False)
    R = np.broadcast_to(np.asarray(r, float), (len(P),))
    return (P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])).reshape(-1, 3)


class Fil:
    """Tuyau dont on change la ligne à chaque image."""

    def __init__(self, n, r, mat, cotes=8, nom="fil"):
        self.n, self.r, self.c = n, r, cotes
        self.o = tube(np.stack([np.linspace(0, 1, n), np.zeros(n), np.zeros(n)], 1), r, mat, nom, cotes)

    def pose(self, P, r=None):
        bouge(self.o, tube_co(P, self.r if r is None else r, self.c))


class Cordon(Fil):
    """Fil de téléphone en tire-bouchon, entre deux points, qui pend."""

    def __init__(self, mat, n=260, tours=24, r=.008, R=.028):
        super().__init__(n, r, mat, 6, "cordon")
        self.tr, self.R = tours, R

    def pose(self, a, b, pend=.3):
        a, b = np.asarray(a, float), np.asarray(b, float)
        u = np.linspace(0, 1, self.n)
        P = a + (b - a) * u[:, None]
        P[:, 2] -= pend * 4 * u * (1 - u)
        Tn = np.gradient(P, axis=0)
        Tn /= np.linalg.norm(Tn, axis=1)[:, None] + 1e-9
        U = np.cross(Tn, V(.3, .9, .2))
        U /= np.linalg.norm(U, axis=1)[:, None] + 1e-9
        W = np.cross(Tn, U)
        q = u * self.tr * 2 * np.pi
        e = self.R * np.clip(np.minimum(u, 1 - u) * 14, 0, 1)
        super().pose(P + (e * np.cos(q))[:, None] * U + (e * np.sin(q))[:, None] * W)


def arr(c, d, mat, b=.03):
    return boite(c, d, mat, biseau=b)


# ------------------------------------------------------------------ l'officier et ses chefs
def kepi(nom="kepi", coul=(.13, .24, .05), bande=ROUGE):
    """Grande casquette plate, bandeau rouge, sans insigne réel."""
    ca, ba, no, do = uni(nom + "_c", coul, .75), uni(nom + "_b", bande, .6), uni(nom + "_v", (.012, .012, .014), .12, Coat_Weight=1), uni(nom + "_o", (1.0, .62, .12), .25, .8)
    L = [revolution([(0, .135), (.12, .137), (.205, .118), (.222, .098), (.205, .078), (.160, .052)], ca, cotes=48), revolution([(.160, .054), (.158, .052), (.156, .0), (.150, -.004)], ba, cotes=48), rond(.221, .007, ba, n=48, cotes=8)]
    L[-1].location = (0, 0, .100)
    a, r = np.meshgrid(np.linspace(.22, np.pi - .22, 24), np.linspace(.145, .238, 6))
    L.append(maillage("visiere_k", np.stack([r * np.cos(a), r * np.sin(a), -.36 * (r - .145)], -1).reshape(-1, 3), grille(24, 6), no))
    o = sphere((0, .160, .030), .024, do, s=16)
    L += [o, tube([(.155 * math.cos(q), .155 * math.sin(q) + .010, .008) for q in np.linspace(.35, np.pi - .35, 20)], .006, do, cotes=6)]
    return famille(nom, L)


def officier(nom="off", habit=KAKI, cap=True, cheveux=(.09, .04, .018), peau=(.80, .47, .30), galons=1):
    b = Bonhomme(nom, habit, "aventurier", peau=peau, cheveux=cheveux, sombre=(.045, .030, .022))
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    do, ro, so = uni(nom + "_do", (1.0, .62, .12), .25, .8), uni(nom + "_ro", ROUGE, .6), uni(nom + "_pl", tuple(x * .72 for x in habit), .6)
    L = []
    for s in (-1, 1):
        e = arr((s * .098, 0, .262), (.085, .085, .016), ro, .005)
        e.rotation_euler = (0, s * .28, 0)
        L.append(e)
        for i in range(galons):
            o = sphere((s * .098, .018 - .036 * i, .275), .011, do, s=12)
            L.append(o)
        q = arr((s * .040, .083, .268), (.050, .016, .026), ro, .004)
        q.rotation_euler = (.3, 0, s * -.35)
        L += [q, arr((s * .062, .112, .175), (.052, .014, .050), so, .006)]
    for z in (.075, .125, .175, .222):
        L.append(sphere((0, .1215 - .10 * max(0, z - .15) - .0, z), .0105, do, s=12))
    for o in L:
        o.parent = b.racine
    b.cap = None
    if cap:
        for k, o in b.L.items():                                                  # les mèches du dessus disparaissent sous la casquette
            if k.startswith("meche") and o.location.z > .245:
                o.hide_render = True
        b.cap = kepi(nom + "_k")
        b.cap.parent = b.tete
        b.cap.location = (0, -.012, .226)
        b.cap.rotation_euler = (.13, 0, 0)
    return b


def main(b, c="d"):
    """Place d'une main dans le décor (après pose)."""
    M = b.racine.matrix_world
    return np.array(M @ b.L["main" + c].location)


def oreille(b, c="d"):
    return np.array(b.racine.matrix_world @ b.tete.matrix_local @ Vector(((.155 if c == "d" else -.155), .0, .15)))


DEB = POSES["debout"]
ASS = ((-.16, .20, .03), (.16, .20, .03), (-.085, .25, -.22), (.085, .25, -.22))
TABLE = ((-.15, .25, .07), (.15, .25, .07), (-.085, .22, -.24), (.085, .22, -.24))
TETE = ((-.17, .10, .50), (.17, .10, .50), (-.08, 0, -.33), (.08, 0, -.33))
OREILLE = (.205, .075, .405)


# ------------------------------------------------------------------ les objets
class Cahier:
    """Le cahier de bord rouge. Origine : milieu du dos du livre, à plat ; largeur L, hauteur H. ouvre : 0 fermé (plat à droite du dos), 1 grand ouvert."""

    def __init__(self, k=1.0, crayon=True, tache=False, nom="cahier"):
        r, b = Mat(nom + "_r"), None
        p = pos(r, 1, True)
        r = r.fin(r.principe(r.melange(r.plage(r.bruit(p, 30, 3), .35, .7), ROUGE, tuple(x * .9 for x in ROUGE)), .45, normale=relief_(r, r.bruit(p, 60, 2), .05, .002), Coat_Weight=.25))
        pg = Mat(nom + "_p")
        q = pg.n("SeparateXYZ", pg.n("TexCoord", sortie=3), sortie=None).outputs
        li = pg.math("LESS_THAN", pg.math("FRACT", pg.math("MULTIPLY", q[1], 15.0)), .09)
        li = pg.math("MULTIPLY", li, pg.math("LESS_THAN", pg.math("ABSOLUTE", q[1]), .36))
        mg = pg.math("LESS_THAN", pg.math("ABSOLUTE", pg.math("SUBTRACT", pg.math("ABSOLUTE", q[0]), .11)), .004)
        pg = pg.fin(pg.principe(pg.melange(mg, pg.melange(li, (.93, .89, .78), (.35, .52, .72)), (.85, .18, .15)), .8))
        tr, no = uni(nom + "_t", (.90, .84, .70), .9), uni(nom + "_n", (.03, .02, .02), .5)
        do = uni(nom + "_do", (1.0, .66, .18), .3, .7)
        W, H = .62, .86
        self.k, self.W, self.H = k, W, H
        bas = [arr((W / 2, 0, .012), (W, H, .024), r, .010), arr((W / 2 - .015, 0, .048), (W - .05, H - .05, .05), tr, .006)]
        pag = maillage("page", [(.01, -H / 2 + .03, .0745), (W - .045, -H / 2 + .03, .0745), (W - .045, H / 2 - .03, .0745), (.01, H / 2 - .03, .0745)], [(0, 1, 2, 3)], pg, lisse=False)
        dos = revolution([(0, -H / 2), (.046, -H / 2), (.046, H / 2), (0, H / 2)], r, cotes=20)
        dos.rotation_euler, dos.location, dos.scale = (math.radians(90), 0, 0), (0, 0, .042), (.5, 1, 1)
        self.e = famille(nom, bas + [pag, dos])
        # couverture : tourne autour du dos
        cv = [arr((W / 2, 0, .012), (W, H, .024), r, .010), arr((W / 2, .17, .026), (.34, .20, .008), uni(nom + "_et", (.92, .84, .64), .7), .003), arr((W - .09, 0, .028), (.035, H + .006, .012), no, .004)]
        for s in (-1, 1):
            cv.append(arr((W - .05, s * (H / 2 - .05), .022), (.11, .11, .016), do, .004))
        self.c = famille(nom + "_c", cv)
        self.c.parent = self.e
        g = maillage("page_g", [(.02, -H / 2 + .03, -.004), (W - .045, -H / 2 + .03, -.004), (W - .045, H / 2 - .03, -.004), (.02, H / 2 - .03, -.004)], [(3, 2, 1, 0)], pg, lisse=False)
        g.parent = self.c
        if tache:                                                             # rond de thé : seul « texte » de la page
            br = Mat("the_tache")
            f = br.n("SeparateXYZ", br.n("TexCoord", sortie=3), sortie=None).outputs
            h = br.math("SQRT", br.math("ADD", br.math("MULTIPLY", f[0], f[0]), br.math("MULTIPLY", f[1], f[1])))
            an = br.math("SUBTRACT", 1.0, br.math("MULTIPLY", br.math("ABSOLUTE", br.math("SUBTRACT", h, .105)), 55.0), borne=True)
            an = br.math("MULTIPLY", an, br.plage(br.bruit(br.n("TexCoord", sortie=3), 14, 3), .3, .6, .25, .9))
            br = br.fin(br.n("MixShader", br.math("ADD", an, br.math("MULTIPLY", br.math("LESS_THAN", h, .105), .13)), br.n("BsdfTransparent"), br.n("BsdfDiffuse", (.38, .17, .05))))
            self.ta = maillage("tache", [(-.15, -.15, 0), (.15, -.15, 0), (.15, .15, 0), (-.15, .15, 0)], [(0, 1, 2, 3)], br, lisse=False)
            self.ta.parent, self.ta.location = self.e, (.36, .16, .077)
        self.cr = None
        if crayon:
            self.cr = crayon_()
            self.cr.parent = self.e

    def pose(self, M, ouvre=0.0, crayon=None):
        """M : matrice ; crayon : matrice locale du crayon (sinon posé sur le cahier)."""
        self.e.matrix_world = M @ Matrix.Diagonal((self.k, self.k, self.k, 1))
        z = .078 * (1 - ouvre) + .014 * ouvre
        self.c.matrix_local = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(-math.pi * ouvre, 4, "Y") @ Matrix.Translation((0, 0, 0))
        if self.cr:
            self.cr.matrix_local = crayon if crayon is not None else mat4((.40, -.12, .125), rot(0, 0, 25) @ rot(90, 0, 0))


def crayon_():
    L = [revolution([(0, -.24), (.020, -.24), (.020, .20)], uni("cray_j", (1.0, .55, .03), .35, Coat_Weight=.4), cotes=6), revolution([(.020, .20), (.006, .262)], uni("cray_b", (.85, .62, .36), .7), cotes=12), revolution([(.006, .262), (0, .28)], uni("cray_m", (.02, .02, .03), .4), cotes=12),
         revolution([(0, -.30), (.021, -.295), (.021, -.255)], uni("cray_g", (.90, .30, .32), .7), cotes=12), revolution([(.0225, -.256), (.0225, -.222)], uni("cray_v", (.75, .76, .78), .25, 1.0), cotes=12)]
    return famille("crayon", L)


def a_plat(p, z=0.0, k=1.0):
    return mat4(p, rot(0, 0, z), k)


def verre_the(k=1.0):
    me = uni("porte_v", (.86, .62, .30), .22, .95)
    L = [revolution([(0, 0), (.085, 0), (.09, .015), (.075, .03), (.082, .05), (.088, .15), (.094, .16), (.094, .135), (.086, .03), (0, .02)], me, cotes=32), revolution([(0, .03), (.078, .04), (.080, .215), (0, .215)], uni("the", (.42, .11, .015), .05, Coat_Weight=1, emission=.12), cotes=32),
         tube([(.09, 0, .14), (.14, 0, .135), (.155, 0, .09), (.13, 0, .05), (.088, 0, .05)], .010, me, cotes=8), rond(.082, .006, uni("bord_v", (.85, .93, .95), .05, Coat_Weight=1), n=32, cotes=8)]
    L[-1].location = (0, 0, .25)
    g = Mat("verre_t")
    f = g.n("LayerWeight", .3, sortie=1)
    g.fin(g.n("MixShader", g.math("ADD", .08, g.math("MULTIPLY", f, .5)), g.n("BsdfTransparent"), g.n("BsdfGlossy", (.9, .97, 1), .05)))
    L.append(revolution([(.082, .15), (.082, .25)], g.m, cotes=32))
    return famille("the", L)


def mat_fusee(coul=(.90, .88, .82)):
    return dict(c=uni("fus_c", coul, .28, Coat_Weight=.5), r=uni("fus_r", ROUGE, .28, Coat_Weight=.5), n=uni("fus_n", (.025, .028, .035), .4), g=uni("fus_g", (.42, .45, .50), .3, .9))


def corps_fusee(coul=(.90, .88, .82), cotes=32, simple=False):
    """Missile jouet, 1 de haut, axe z, nez en haut."""
    m = mat_fusee(coul)
    nez = [(.096, .70)] + [(.096 * math.cos(a) ** .8, .70 + .30 * math.sin(a)) for a in np.linspace(.12, 1.5, 9)] + [(0, 1.0)]
    L = [revolution([(0, .07), (.086, .07), (.096, .12), (.098, .40), (.096, .70)], m["c"], cotes=cotes), revolution(nez, m["r"], cotes=cotes), revolution([(.099, .56), (.101, .565), (.101, .615), (.098, .62)], m["n"], cotes=cotes)]
    if not simple:
        L += [revolution([(.099, .26), (.1005, .262), (.1005, .285), (.099, .287)], m["r"], cotes=cotes), revolution([(.045, .075), (.075, .0), (.062, .0), (.03, .07)], m["g"], cotes=cotes)]
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        co = [(.085, 0, .07), (.20, 0, .0), (.20, 0, .12), (.090, 0, .30)]
        q = np.array([(x * math.cos(a) - e * math.sin(a), x * math.sin(a) + e * math.cos(a), z) for e in (-.010, .010) for x, _, z in co])
        L.append(maillage("aileron", q, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], m["r"], lisse=False))
    return fusion(L, "fusee", lisse=False if simple else True)


def mat_flamme(force=7.0):
    m = Mat("flamme")
    z = m.n("SeparateXYZ", m.n("TexCoord", sortie=3), sortie=2)
    f = m.n("LayerWeight", .5, sortie=1)
    k = m.plage(z, -.75, -.02)
    a = m.math("MULTIPLY", m.math("POWER", m.math("SUBTRACT", 1.0, f), .8), m.plage(z, -.78, -.35), borne=True)
    return m.fin(m.n("MixShader", a, m.n("BsdfTransparent"), m.n("Emission", m.rampe(k, (0, (1, .10, .01)), (.5, (1, .42, .05)), (1, (1, .88, .50))), force)))


class Fusees:
    """Plusieurs missiles avec leur flamme."""

    def __init__(self, n, coul=(.90, .88, .82), force=7.0, flammes=True):
        a = corps_fusee(coul)
        fl = revolution([(.055, 0), (.075, -.10), (.062, -.30), (.030, -.58), (.002, -.78)], mat_flamme(force), cotes=20) if flammes else None
        self.L = []
        for i in range(n):
            o = a if i == 0 else lier(bpy.data.objects.new("fusee", a.data))
            f = None
            if fl:
                f = fl if i == 0 else lier(bpy.data.objects.new("flamme", fl.data))
                f.visible_shadow = False
            self.L.append((o, f))

    def pose(self, i, p, d, k=1.0, t=0.0, feu=1.0, tour=0.0):
        """p : base du missile, d : direction du nez."""
        o, f = self.L[i]
        M = mat4(p, vers(d, tour), max(k, 1e-4))
        o.matrix_world = M
        if f:
            q = max(1e-4, feu) * (.85 + .15 * math.sin(t * 47 + i * 2) + .10 * math.sin(t * 71 + i))
            f.matrix_world = M @ Matrix.Diagonal((.6 + .4 * min(1, q), .6 + .4 * min(1, q), q, 1))
            f.hide_render = feu <= .01


class Telephone:
    """Téléphone à cadran crème ; origine au milieu du dessous, cadran vers −y. Le combiné est à part."""

    def __init__(self, coul=(.88, .80, .62), nom="tel"):
        c, n, g = uni(nom + "_c", coul, .22, Coat_Weight=.6), uni(nom + "_n", (.03, .03, .035), .35), uni(nom + "_g", (.75, .76, .78), .2, 1.0)
        co = np.array([(-.30, -.26, 0), (.30, -.26, 0), (.30, .24, 0), (-.30, .24, 0), (-.21, .02, .30), (.21, .02, .30), (.21, .20, .30), (-.21, .20, .30)], float)
        o = maillage(nom + "_b", co, [(3, 2, 1, 0), (0, 1, 5, 4), (4, 5, 6, 7), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)], c, lisse=False)
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = .035, 4
        L = [o]
        an = math.atan2(.30, .28)
        P = V(0, -.125, .152)
        D = lier(bpy.data.objects.new(nom + "_d", None))
        q = [revolution([(0, .0), (.155, 0), (.155, .012), (0, .012)], n, cotes=48), revolution([(0, .030), (.060, .030), (.064, .014)], g, cotes=32), rond(.158, .009, g, n=48, cotes=8)]
        for i in range(10):
            a = math.radians(60 + i * 30)
            q.append(revolution([(0, .0135), (.024, .0135), (.024, .010)], uni(nom + "_t", (.94, .90, .80), .5), cotes=16))
            q[-1].location = (.112 * math.cos(a), .112 * math.sin(a), .004)
        for x in q:
            x.parent = D
        D.location, D.rotation_euler = P, (an, 0, 0)
        L.append(D)
        for s in (-1, 1):
            L.append(arr((s * .155, .125, .335), (.055, .09, .08), c, .02))
        self.e = famille(nom, L)
        self.cb = self.combine(c, n, nom)
        self.fil = Cordon(n)
        self.k = 1.0

    @staticmethod
    def combine(c, n, nom="tel"):
        """Combiné : selon x, l'écouteur côté −x, creux vers −z."""
        L = [fuseau([(-.25, 0, -.02), (-.14, 0, .045), (0, 0, .06), (.14, 0, .045), (.25, 0, -.02)], [.040, .038, .036, .038, .040], [.030, .028, .027, .028, .030], c, nom + "_m", haut=(0, 1, 0))]
        for s in (-1, 1):
            o = revolution([(0, -.055), (.058, -.055), (.072, -.035), (.070, .02), (.045, .045), (0, .05)], c, cotes=28)
            o.location, o.rotation_euler = (s * .262, 0, -.035), (0, s * -.18, 0)
            i = revolution([(0, -.058), (.046, -.058), (.046, -.05)], n, cotes=24)
            i.location, i.rotation_euler = o.location, o.rotation_euler
            L += [o, i]
        return famille(nom + "_cb", L)

    def pose(self, M, k=1.0, combine=None, pend=.25, tremble=0.0, t=0.0):
        """combine : matrice du combiné (sinon raccroché)."""
        S_ = Matrix.Diagonal((k, k, k, 1))
        self.e.matrix_world = M @ S_
        if combine is None:
            combine = M @ S_ @ mat4((0, .125 + .01 * tremble * math.sin(t * 70), .40 + .012 * tremble * abs(math.sin(t * 55))), rot(0, 2.5 * tremble * math.sin(t * 60), 0))
        self.cb.matrix_world = combine
        b = combine @ Vector((.27, 0, -.08))
        self.fil.pose(M @ Vector((-.24 * k, .20 * k, .06 * k)), b, pend)


def combine_oreille(b, c="d", k=None, dec=(0, 0, 0)):
    """Matrice du combiné collé à l'oreille de b."""
    s = 1 if c == "d" else -1
    k = k or b.racine.matrix_world.to_scale()[0]
    # écouteur à l'oreille, micro vers la bouche
    e, m = Vector((s * .172, .005, .165)), Vector((s * .075, .185, .045))
    x = (m - e).normalized()
    n = Vector((0, .15, .07)) - (e + m) / 2                                   # le creux regarde la joue
    z = -(n - x * n.dot(x)).normalized()
    y = z.cross(x)
    R = Matrix((x, y, z)).transposed().to_4x4()
    M = b.racine.matrix_world @ b.tete.matrix_local @ Matrix.Translation((e + m) / 2 - Vector((0, 0, 0)) + z * .03 + Vector(dec)) @ R
    q = .46
    return M @ Matrix.Diagonal((q, q, q, 1))


# ------------------------------------------------------------------ l'ordinateur : une armoire qui a une tête
def img_carte(n=420, la=70, lo=-95, points=True):
    """La Terre vue d'au-dessus du pôle, en petits points verts : l'Amérique en bas, la Russie en haut."""
    a = (np.arange(n) + .5) / n * 2.3 - 1.15
    X, Y = np.meshgrid(a, a)
    p = 2.3 / 54
    Xc, Yc = (np.floor(X / p) + .5) * p, (np.floor(Y / p) + .5) * p

    def lat(x, y):
        h2 = x * x + y * y
        z = np.sqrt(np.clip(1 - h2, 0, 1))
        D = np.stack([x, y, z], -1) @ T.repere(la, lo, 0).T
        return D, h2
    D, h2 = lat(Xc, Yc)
    s = T.lit(D)
    te = (s[..., 0] > .5) & (h2 < .97)
    d = np.hypot(X - Xc, Y - Yc) / p
    pt = np.where(te, 1.0, .10) * np.exp(-(d / .33) ** 4) * (h2 < .99)
    h = np.hypot(X, Y)
    bord = np.exp(-((h - 1.03) / .014) ** 2) + .35 * np.exp(-np.maximum(h - 1.03, 0) / .05) * (h > 1.0)
    G, hh = lat(X, Y)
    la_, lo_ = np.degrees(np.arcsin(np.clip(G[..., 2], -1, 1))), np.degrees(np.arctan2(G[..., 1], G[..., 0]))
    gr = np.maximum(np.exp(-((la_ / 20 + 50) % 1 - .5) ** 2 / .0006), np.exp(-((lo_ / 30 + 50) % 1 - .5) ** 2 / (.0004 / np.maximum(np.cos(np.radians(la_)) ** 2, .01)))) * (hh < 1)
    return np.clip(pt + .8 * bord + .16 * gr, 0, 1).astype(np.float32)


def mat_ecran(im, nom="ecr", bande=34.0):
    """Écran cathodique : image en vert, réglage vers le rouge (k) et force."""
    m = Mat(nom)
    u = m.n("TexCoord", sortie=3)
    q = m.n("SeparateXYZ", u, sortie=None).outputs
    k, f = m.n("Value", sortie=None).outputs[0], m.n("Value", sortie=None).outputs[0]
    k.default_value, f.default_value = 0, 1
    v = m.math("MULTIPLY", m.plage(m.math("FRACT", m.math("MULTIPLY", q[2], bande)), 0, .5, .72, 1.0), 1.0)
    c = m.melange(k, (.006, .075, .050), (.42, .012, .008))
    c2 = m.melange(k, VERT_E, (1.0, .50, .28))
    if im is not None:
        t = m.tex(im, m.n("CombineXYZ", q[0], q[2], 0.0))[0]
        c = m.melange(t, c, c2)
    bo = m.math("MULTIPLY", m.plage(m.math("ABSOLUTE", q[0]), .55, .35, .45, 1.0), m.plage(m.math("ABSOLUTE", q[2]), .55, .35, .45, 1.0))
    e = m.n("Emission", c, m.math("MULTIPLY", m.math("MULTIPLY", v, bo), f))
    m.fin(m.n("AddShader", e, m.n("BsdfGlossy", (.06, .07, .08), .08)))

    def regle(rouge=0.0, force=1.0):
        k.default_value, f.default_value = float(rouge), float(force)
    return m.m, regle


def dalle(w, h, mat, bombe=.07, n=24):
    """Écran bombé, face vers −y ; les coordonnées d'objet vont de −,5 à ,5 (l'objet est étiré)."""
    a = np.linspace(-.5, .5, n)
    X, Z = np.meshgrid(a, a)
    co = np.stack([X, -bombe * (1 - 4 * X ** 2) * (1 - 4 * Z ** 2), Z], -1).reshape(-1, 3)
    o = maillage("dalle", co, grille(n, n), mat)
    o.scale = (w, 1, h)
    return o


class Ordi:
    """Armoire de calcul, 3,2 de haut et 2,6 de large, face vers −y, origine au sol. Bobines = yeux, écran = bouche."""
    BZ, BX, BR = 2.50, .60, .50
    EZ, EW, EH = 1.28, 1.72, .92

    def __init__(self, image_=None, vapeur=False):
        cr, tq, no, me = peinture("ord_c", CREME, .35, 0, .6), peinture("ord_t", TURQ, .3, 0, .6), uni("ord_n", (.018, .020, .026), .35), uni("ord_m", (.72, .74, .77), .22, 1.0)
        L = [arr((0, 0, 1.68), (2.6, 1.0, 2.96), cr, .10), arr((0, -.03, .18), (2.66, 1.04, .30), tq, .05), arr((0, -.03, 3.10), (2.68, 1.06, .16), tq, .05)]
        for s in (-1, 1):
            L.append(arr((s * 1.27, -.02, 1.64), (.10, 1.04, 2.8), tq, .03))
            for y in (-.35, .35):
                L.append(revolution([(0, 0), (.10, 0), (.07, .06), (0, .06)], no, cotes=16))
                L[-1].location = (s * 1.05, y, -.02)
        L += [arr((0, -.51, self.BZ), (2.30, .06, 1.16), no, .04), arr((0, -.515, self.EZ), (2.02, .10, 1.20), tq, .10), arr((0, -.545, self.EZ), (1.84, .08, 1.03), no, .07)]
        L.append(arr((0, -.56, .50), (2.20, .16, .34), no, .03))
        for i in range(7):
            L.append(arr((-.9 + i * .3, -.505, 1.93 - .0), (.2, .02, .018), no, .0))
        for s in (-1, 1):
            for i in range(5):
                o = arr((s * 1.325, .0, 2.0 + i * .13), (.02, .6, .05), no, .0)
                L.append(o)
        self.L = L
        # bobines
        self.b, self.sc = [], []
        bl, br, ro = uni("bob_b", (.94, .93, .88), .25, Coat_Weight=.5), uni("bob_r", (.16, .06, .025), .3, Coat_Weight=.5), uni("bob_c", ROUGE, .3, Coat_Weight=.5)
        for s in (-1, 1):
            e = lier(bpy.data.objects.new("bob", None))
            q = [revolution([(0, 0), (self.BR, 0), (self.BR, .03), (self.BR - .03, .045), (0, .045)], bl, cotes=64), rond(self.BR - .01, .022, me, n=64, cotes=8), revolution([(0, .05), (.21, .05), (.22, .02)], no, cotes=40), revolution([(0, .10), (.055, .10), (.075, .06)], me, cotes=24)]
            for i in range(3):
                a = np.linspace(-.40, .40, 12) + i * 2 * np.pi / 3 + .52
                P = np.concatenate([np.stack([.28 * np.cos(a), .28 * np.sin(a)], 1), np.stack([.42 * np.cos(a), .42 * np.sin(a)], 1)])
                q.append(maillage("trou", np.concatenate([P, np.full((24, 1), .047)], 1), grille(12, 2), br, lisse=False))
            for o in q:
                o.parent = e
            self.b.append(e)
            # sourcil : gros volet turquoise au-dessus de l'œil
            o = arr((0, 0, 0), (.98, .15, .15), tq, .05)
            self.sc.append(o)
        # bouche
        self.mat, self.regle = mat_ecran(image_)
        self.d = dalle(self.EW, self.EH, self.mat)
        self.d.location = (0, -.575, self.EZ)
        self.mb, self.fb = lueur("bouche_o", VERT_E, 2.5)
        self.mr = None
        self.bo = Fil(40, .035, self.mb, 8, "bouche_o")
        # voyants, boutons, cadran
        self.v = []
        r = np.random.default_rng(3)
        for i in range(9):
            m, f = voyant(f"voy{i}", [(1, .10, .03), (1, .62, .05), (.15, 1, .35)][i % 3], .5)
            o = sphere((-.95 + i * .145, -.645, .56), .040, m, s=16)
            L.append(o)
            self.v.append((f, r.random()))
        for i in range(8):
            L.append(arr((-.94 + i * .165, -.645, .43), (.10, .05, .06), uni(f"tch{i % 3}", [(.92, .86, .72), (.95, .45, .08), (.05, .50, .50)][i % 3], .4), .014))
        ca = revolution([(0, 0), (.17, 0), (.17, .03), (.155, .04), (.150, .02), (0, .02)], bl, cotes=40)
        ca.rotation_euler, ca.location = (math.radians(90), 0, 0), (.80, -.635, .50)
        L.append(ca)
        a = np.linspace(.15, .75, 14)
        z = maillage("zone", np.concatenate([np.stack([R_ * np.cos(a), 0 * a - .0215, R_ * np.sin(a)], 1) for R_ in (.10, .14)]), grille(14, 2), uni("zone_r", ROUGE, .5), lisse=False)
        z.location = (.80, -.635, .46)
        self.ai = arr((0, 0, .06), (.014, .012, .13), no, .0)
        self.e = famille("ordi", L + self.b + self.sc + [self.d, self.bo.o, z, self.ai])
        # gyrophare sur la tête
        self.gm, self.gf = voyant("gyro_o", (1, .05, .02), .4)
        o = revolution([(0, 3.18), (.16, 3.18), (.16, 3.26), (.13, 3.27), (.13, 3.42), (.09, 3.50), (0, 3.53)], self.gm, cotes=32)
        o.parent = self.e
        L.append(o)

    def pose(self, M, t, humeur=0.0, rouge=0.0, tours=.35, sourire=.3, bouche=1.0, force=1.0, blink=1.0, niveau=.3, gyro=None, gene=0.0):
        """humeur : 1 = sourcils sévères, −1 = penauds ; sourire −1..1 ; niveau 0..1 : aiguille ; gene : grésille."""
        self.e.matrix_world = M
        for i, (e, s) in enumerate(zip(self.b, (-1, 1))):
            e.matrix_local = mat4((s * self.BX, -.545, self.BZ), rot(90, 0, 0)) @ Matrix.Rotation(-s * 0 - t * tours * 6.283 + i, 4, "Z")
            self.sc[i].matrix_local = mat4((s * self.BX, -.66, self.BZ + .36 - .10 * max(0, humeur) + .07 * max(0, -humeur)), rot(0, s * 20 * humeur * -1, 0))
        self.regle(rouge, force * (1 - .5 * gene * (math.sin(t * 90) > .2)))
        x = np.linspace(-.52, .52, 40)
        z = -.20 * sourire * (1 - (x / .52) ** 2) * 1.0 + .10 * sourire
        if gene:
            z = z + gene * .06 * np.sign(np.sin(x * 22 + t * 9))
        y = -.575 - .07 * (1 - 4 * (x / self.EW) ** 2) - .035
        self.bo.pose(np.stack([x, y, self.EZ + z * 1.15], 1), .036 * bouche + 1e-4)
        self.fb(2.6 * bouche * force)
        for f, k in self.v:
            f((.25 + 3.2 * (math.sin(t * (4 + 9 * k) * 2 + k * 40) > .1)) * blink)
        self.ai.matrix_local = mat4((.80, -.668, .46), rot(0, MIX(-62, 62, niveau), 0))
        g = gyro if gyro is not None else rouge * (.5 + .5 * math.sin(t * 13))
        self.gf(.25 + 6 * g)

    def bouche_monde(self, M):
        return np.array(M @ Vector((0, -.62, self.EZ)))


# ------------------------------------------------------------------ la salle souterraine
def mat_damier(c1=(.56, .25, .13), c2=(.82, .72, .52), ech=1.0):
    m = Mat("damier")
    p = pos(m)
    c = m.n("TexChecker", p, c1, c2, ech)
    b = m.bruit(p, 1.3, 6, .6)
    c = m.melange(m.math("MULTIPLY", m.plage(b, .4, .75), .4), c, (.14, .08, .06))
    return m.fin(m.principe(c, m.plage(b, .3, .7, .16, .42), normale=relief_(m, b, .05, .02), Coat_Weight=.3, Coat_Roughness=.15))


class Salle:
    """Salle de contrôle : sol damier, mur pétrole, bas de mur orange verni, tuyaux, lampes suspendues. y du mur = Y, x de −X à X."""

    def __init__(self, X=3.4, Y=2.6, H=4.3, lampes=(-1.3, 1.5), ly=-.2, avant=-9, plafond=True, lum=1.0, plancher=True):
        rendu(1.05, diffus=2)
        m = Mat("noir_m", monde=True)
        m.t.links.new(m.n("Background", (.16, .30, .42), .30), m.sortie.inputs[0])
        self.fond = next(n for n in m.t.nodes if n.type == "BACKGROUND")
        mu, bo, cr = peinture("mur_p", (.030, .17, .24), .55, 0, .5, objet=False), bois("lambris", (.62, .25, .07), (.40, .13, .03), 1.2, axe=2, rug=.3), peinture("cimaise", CREME, .4)
        me, tu = metal("tuyau_m", (.60, .62, .64), .3, 0, .3), peinture("tuyau_r", (.72, .30, .06), .35, .12)
        if plancher:
            sol(mat_damier(), 0, 30)
        else:
            boite((0, (Y + avant) / 2, -.1), (2 * X + .4, Y - avant, .2), mat_damier())
        boite((0, Y + .1, H / 2), (2 * X + .4, .2, H), mu)
        boite((0, Y - .03, .62), (2 * X, .08, 1.24), bo)
        n = int(2 * X / .42)
        for i in range(n + 1):
            arr((-X + i * 2 * X / n, Y - .08, .62), (.035, .03, 1.22), bo, .008)
        arr((0, Y - .07, 1.27), (2 * X, .12, .07), cr, .015)
        arr((0, Y - .07, .07), (2 * X, .10, .14), cr, .015)
        for s in (-1, 1):
            boite((s * (X + .1), (Y + avant) / 2, H / 2), (.2, Y - avant, H), mu)
            boite((s * (X - .03), (Y + avant) / 2, .62), (.08, Y - avant, 1.24), bo)
            arr((s * (X - .07), (Y + avant) / 2, 1.27), (.12, Y - avant, .07), cr, .015)
        if plafond:
            boite((0, (Y + avant) / 2, H + .1), (2 * X + .4, Y - avant, .2), peinture("plafond", (.05, .17, .21), .6))
            for z, r, y, q in ((H - .28, .11, Y - .25, tu), (H - .55, .07, Y - .22, me), (H - .72, .05, Y - .18, me)):
                tube([(-X, y, z), (X, y, z)], r, q, cotes=14)
                for x in np.arange(-X + .6, X, 1.5):
                    revolution([(r + .001, -.05), (r + .03, -.05), (r + .03, .05), (r + .001, .05)], me, cotes=16).matrix_world = mat4((x, y, z), rot(0, 90, 0))
        # lampes suspendues
        self.la, self.me = [], None
        self.me, self.fe = lueur("ampoule", (1, .80, .50), 9)
        em = uni("abat", (.03, .32, .30), .25, Coat_Weight=.6)
        self.em = []
        for x in lampes:
            o = revolution([(.03, .30), (.06, .29), (.10, .18), (.40, .0), (.41, -.02), (.39, -.02), (.09, .15), (.02, .22)], em, cotes=40)
            o.location = (x, ly, H - 1.0)
            tube([(x, ly, H - .72), (x, ly, H)], .012, me, cotes=6)
            sphere((x, ly, H - .96), .10, self.me, s=18)
            self.la.append(lampe((x, ly, H - 1.14), 130 * lum, (1, .78, .50), .28))
        # grande lumière douce de face, contre-jour
        self.cle = panneau((-3.0, -6.5, 5.2), (0, 0, 1.3), 3.2, 330 * lum, (1, .90, .78))
        self.dos = panneau((1.9, Y - .5, 4.4), (1.6, Y - 3.0, 4.05), 2.0, 120 * lum, (.45, .85, 1.0))
        self.ro = lampe((0, -1.5, 3.2), 0, (1, .03, .015), .5)
        self.p0 = 1.0
        self.lum = lum

    def alerte(self, a, t=0.0, reste=.35):
        """a : 0 = nuit tranquille, 1 = tout rouge (lumière qui bat)."""
        b = .62 + .38 * math.sin(t * 13)
        for l in self.la:
            l.data.energy = self.lum * 130 * (1 - .8 * a)
        self.cle.data.energy = self.lum * 330 * (1 - (1 - reste) * a)
        self.cle.data.color = tuple(MIX(V(1, .90, .78), V(1, .60, .48), a))
        self.dos.data.energy = self.lum * 120 * (1 + .6 * a)
        self.dos.data.color = tuple(MIX(V(.45, .85, 1.0), V(1, .10, .06), a * b))
        self.ro.data.energy = self.lum * 260 * a * b
        self.fe(MIX(9, 1.2, a))
        self.fond.inputs[0].default_value = (*MIX(V(.16, .30, .42), V(.42, .10, .10), a), 1)


def bureau(w=1.7, p=.8, h=.92, n=1):
    """Bureau en bois verni avec tiroirs (face vers −y)."""
    b, t, l = bois("bur", (.66, .29, .09), (.42, .15, .04), 1.5, 0, .28), uni("cuir", (.03, .20, .15), .5, Coat_Weight=.2), uni("laiton", (.95, .66, .25), .25, .95)
    L = [arr((0, 0, h - .04), (w, p, .08), b, .02), arr((0, 0, h + .002), (w - .16, p - .14, .008), t, .002)]
    for s in (-1, 1):
        L.append(arr((s * (w / 2 - .22), 0, (h - .08) / 2), (.38, p - .08, h - .08), b, .015))
        for i in range(3):
            z = .16 + i * (h - .16) / 3
            L += [arr((s * (w / 2 - .22), -p / 2 + .03, z), (.32, .03, (h - .2) / 3 - .02), b, .012), sphere((s * (w / 2 - .22), -p / 2 - .0, z), .022, l, s=12)]
    return famille("bureau", L)


def chaise():
    b, c = bois("ch_b", (.50, .20, .06), (.3, .1, .03), 3), uni("ch_c", (.72, .26, .05), .6)
    L = [arr((0, 0, -.06), (.40, .38, .07), c, .025), arr((0, -.19, .24), (.38, .05, .34), c, .022)]
    for x in (-.16, .16):
        L.append(tube([(x, -.18, -.08), (x, -.20, .12)], .018, b, cotes=8))
        for y in (-.15, .15):
            L.append(tube([(x, y, -.09), (x * 1.12, y * 1.15, -.37)], .018, b, cotes=8))
    return famille("chaise", L)


class MurEcran:
    """Le grand écran du mur : la Terre en points verts, cadre crème arrondi ; missiles posés par-dessus."""

    def __init__(self, c=(0, 2.4, 2.6), w=2.7, h=2.5, n=420):
        self.c, self.w, self.h = V(*c), w, h
        arr((c[0], c[1] + .05, c[2]), (w + .36, .16, h + .36), peinture("cadre_e", CREME, .35), .07)
        arr((c[0], c[1] - .03, c[2]), (w + .10, .08, h + .10), uni("cadre_n", (.015, .018, .022), .4), .03)
        im = img_carte(n)
        self.mat, self.regle = mat_ecran(image("carte_e", im), "mur_e", 60)
        # l'image se répète de −,5 à ,5 : on la décale d'une demi-page
        for k in self.mat.node_tree.nodes:
            if k.type == "MAPPING":
                k.inputs["Location"].default_value = (.5, .5, 0)
        self.d = dalle(w, h, self.mat, .05)
        self.d.location = (c[0], c[1] - .09, c[2])

    def pt(self, x, y, av=.14):
        """Point de l'écran (−1..1) → décor ; av : distance devant."""
        return self.c + V(x * self.w / 2, -.09 - av, y * self.h / 2)


def place(b, x, y, z=0.0, k=1.6, lacet=180.0, R=None, **kw):
    """Officier debout, pieds au sol à z."""
    b.pose((x, y, z + .375 * k), (R or rot()) @ rot(0, 0, lacet), k, **kw)


def portrait(p, k=1.0, **q):
    """Un chef dans son cadre doré : il bouge les yeux."""
    c = bois("cadre_p", (.95, .58, .14), (.55, .28, .05), 3, rug=.25)
    x, y, z = p
    boite((x, y + .04, z), (.92 * k, .03, 1.12 * k), uni("fond_p", (.36, .05, .05), .7))
    for s in (-1, 1):
        arr((x + s * .48 * k, y, z), (.11 * k, .16, 1.28 * k), c, .025)
        arr((x, y, z + s * .59 * k), (1.07 * k, .16, .11 * k), c, .025)
    b = officier("chef%.1f" % x, habit=q.pop("habit", (.20, .26, .12)), cheveux=q.pop("cheveux", (.55, .53, .50)), galons=3, **q)
    for n in ("cuisseg", "cuissed", "tibiag", "tibiad", "botteg", "botted"):
        b.L[n].hide_render = True
    b.place0 = V(x, y - .06, z - .46 * k), 1.02 * k
    return b


# ------------------------------------------------------------------ 1 : cinq missiles sortent de l'ordinateur
def alarme(d):
    S_ = Salle(3.2, 2.0, 11.0, lampes=(), plafond=False)
    O = Ordi()
    KO, zo = 1.25, .75
    arr((0, .55, zo / 2), (4.2, 2.0, zo), peinture("socle", (.05, .20, .22), .35), .06)
    for i in range(9):
        arr((-1.9 + i * .475, -.47, zo / 2), (.20, .04, .12), voyant(f"soc{i}", (1, .5, .05), 2.0)[0], .02)
    for s in (-1, 1):
        for i in range(3):
            tube([(s * (2.15 + .14 * i), .8, 0), (s * (2.15 + .14 * i), .8, 4.2 - .5 * i), (s * 1.5, .8, 4.6 - .5 * i)], .045, peinture(f"ca{i}", [(.85, .50, .05), ROUGE, TURQ][i], .4), cotes=10)
    b = officier()
    F = Fusees(5, force=8)
    fu = Fumee(150, (1.0, .80, .70), .55, .35, 1.4, g=3)
    ca = Cahier(1.05)
    bu = bureau(1.0, .7, .80)
    bu.location = (.98, -1.55, 0)
    an = [rond(.30 + .24 * i, .014, lueur(f"ond{i}", (1, .55, .30), 3)[0], n=48, cotes=6) for i in range(3)]
    c = Camera(30)
    M = mat4((0, .5, zo), None, KO)
    g = V(0, -.34, zo + 1.28 * KO)
    fin_ = [V(0, -3.1, 2.55), V(-.80, -3.0, 2.15), V(.80, -3.0, 2.15), V(-.46, -2.6, 3.20), V(.46, -2.6, 3.20)]
    ret = [0, .05, .09, .16, .20]

    def image(t):
        S_.alerte(1, t, .55)
        O.pose(M, t, humeur=1, rouge=1, tours=1.1, sourire=-.6, bouche=0, force=1.5, niveau=1, gyro=.5 + .5 * math.sin(t * 13))
        for i, a in enumerate(an):
            u = (t * 1.3 + i / 3) % 1
            a.matrix_world = mat4((0, -.33, g[2]), rot(90, 0, 0), .3 + .9 * u) @ Matrix.Diagonal((1.35, .72, 1, 1))
        P = []
        for i in range(5):
            D = (fin_[i] - g) / np.linalg.norm(fin_[i] - g)
            s = 1.48 + .45 * OUT(LI(t - ret[i], 0, 1.3)) - .10 + .10 * math.sin(t * 5 + i) * .4 + 6 * max(0, t - 2.45 - ret[i]) ** 1.7
            q = g + D * (s - 1.15)
            F.pose(i, q, D + V(.03 * math.sin(t * 9 + i), 0, .03 * math.cos(t * 8 + i)), 1.18, t, 1.0, 40 * i + 25 * t)
            P.append(q)
        r = np.random.default_rng(3)
        k = r.random((150, 4))
        ag = (k[:, 0] + t * 1.1) % 1
        i = np.arange(150) % 5
        q = np.array(P)[i]
        D = (q - g)
        pf = g + D * (1 - ag)[:, None] + (k[:, 1:4] - .5) * (.10 + .30 * ag)[:, None]
        fu.p.pose(pf, .07 + .15 * ag, op=.8 * (1 - ag) * np.clip(ag * 8, 0, 1))
        pe = SS(t, 2.2, 2.75)
        saut_ = .10 * abs(math.sin(t * 9)) * (1 - pe)
        place(b, -.10 + .03 * math.sin(t * 31), -1.95, .12 + saut_ - .16 * pe, 1.55, 180 + 14 * math.sin(t * 2.2), rot(6 * math.sin(t * 9), 0, 0), membres=agite(mele("joues", TETE, pe), t, 3.1, .03), bouche=.75 + .25 * math.sin(t * 17), yeux=1.35, regard=(.5 * math.sin(t * 5), .55), sourcil=1, tete=(-6 - 10 * pe, 5 * math.sin(t * 8), 10 * math.sin(t * 4)))
        ca.pose(mat4((.78, -1.62, 1.24 + .10 * abs(math.sin(t * 11))), rot(62, 0, 8 + 5 * math.sin(t * 7))), 0)
        c.pose((.12 - .2 * t / d, -5.65 + .45 * t / d, 1.25), (0, 0, 2.16), focale=30, tremble=.55 + .6 * SS(t, 2.2, 2.7), t=t)
        return dict(ecran=tuple(g), nez=(0, -1.9, 3.3))
    return image


# ------------------------------------------------------------------ 2 : la colline coupée, puis la salle
def colline(x, y):
    return 5.0 + 1.3 * np.exp(-(x / 8) ** 2) + .9 * (fbm(x * .16 + 4, y * .16, 4, 3) - .5) * 2 + .05 * y


def poste(S_, xe=-.55):
    """Le poste de garde : grand écran, ordinateur, bureau, téléphone, thé sur le cahier rouge."""
    E_ = MurEcran((xe, S_, 2.35), 2.35, 2.1)
    O = Ordi()
    bu = bureau(1.9, .8, .80)
    return E_, O, bu


def bunker(d):
    X, Y, H = 2.9, 2.6, 3.9
    S_ = Salle(X, Y, H, lampes=(-1.1, 1.3), ly=.4, avant=-.7, plancher=False)
    Cosmos(haut=(.012, .035, .17), bas=(.10, .16, .42), voile=(.10, .06, .25), amb=(.35, .50, .90), force=.40, etoiles=1.1)
    soleil((.5, .55, -.5), 1.5, (.55, .70, 1.0), .05)
    S_.cle.location = (-2, -5.2, 3.4)
    E_, O, bu = poste(Y - .05)
    bu.location = (-.55, .30, 0)
    b, te, tl, ca = officier(), verre_the(), Telephone(), Cahier(.62)
    ch = chaise()
    sa = satellite_()
    co = cone_lueur((.35, 1, .6))
    # la colline : face coupée autour de la salle, puis l'herbe
    ro = roche("terre_c", ((.42, .19, .08), (.66, .36, .15), (.20, .09, .045)), 1.0, .8, .8)
    he = uni("herbe_n", (.06, .20, .07), .9)
    x = np.linspace(-26, 26, 261)
    h = colline(x, np.full_like(x, -.75))

    def bande(x, a, b_, n=18, y=-.75):
        k = np.linspace(0, 1, n)[:, None]
        z = a + (b_ - a) * k
        xx = np.broadcast_to(x, z.shape)
        yy = y - .16 * fbm(xx * .9, z * .9, 4, 8) * np.clip(np.minimum(k, 1 - k) * 8, 0, 1)
        maillage("coupe", np.stack([xx, yy, z], -1).reshape(-1, 3), grille(len(x), n), ro)
    for lo_, hi_ in ((-26, -X - .2), (X + .2, 26)):
        xs = np.linspace(lo_, hi_, 120)
        bande(xs, np.full(120, -16.0), colline(xs, 0 * xs - .75) - .25, 50)
    xs = np.linspace(-X - .2, X + .2, 40)
    bande(xs, np.full(40, H + .2), colline(xs, 0 * xs - .75) - .25, 16)
    bande(xs, np.full(40, -16.0), np.full(40, -.2), 30)
    gx, gy = np.meshgrid(x, np.linspace(-.82, 34, 90))
    maillage("dessus", np.stack([gx, gy, colline(gx, np.maximum(gy, -.75))], -1).reshape(-1, 3), grille(261, 90), he)
    maillage("lisiere", np.concatenate([np.stack([x, 0 * x - .84, h], 1), np.stack([x, 0 * x - .80, h - .32 - .10 * np.sin(x * 5) * np.sin(x * 2.3)], 1)]), grille(261, 2), he)
    r = np.random.default_rng(5)
    for q, mo in enumerate((T.sapin(), T.arbre())):
        n = 90 if not q else 26
        ax, ay = r.uniform(-20, 20, n), r.uniform(.6, 26, n)
        k = (np.abs(ax + 3.6) > 1.6) | (ay > 7)
        ax, ay = ax[k], ay[k]
        semis(f"bois{q}", mo, np.stack([ax, ay, colline(ax, ay) - .03], 1), r.uniform(1.8, 3.4, len(ax)), r.uniform(0, 6, len(ax)))
        mo.location = (0, 0, -500)
    for i in range(9):
        o = caillou(uni("pierre_c", (.36, .32, .30), .9), i + 2, r.uniform(.25, .7))
        s = -1 if i % 2 else 1
        o.location = (s * r.uniform(3.8, 7.5), -.85, r.uniform(-6, 4.2))
    # antenne, puits d'accès, lune
    bl = uni("ant_b", (.90, .90, .86), .35, Coat_Weight=.4)
    za = float(colline(np.array(-3.6), np.array(1.4)))
    tube([(-3.6, 1.4, za - .2), (-3.6, 1.4, za + 1.5)], [.20, .12], uni("ant_p", (.75, .30, .06), .5), cotes=14)
    an = revolution([(0, 0), (.6, .10), (1.15, .42), (1.5, .85), (1.54, .85), (1.2, .38), (.6, .02), (0, -.06)], bl, cotes=56)
    tige = tube([(0, 0, 0), (0, 0, 1.15)], .035, bl, cotes=8)
    bt, fb = voyant("ant_v", (1, .1, .03), 5)
    vo = sphere((0, 0, 1.2), .11, bt, s=16)
    an = famille("antenne", [an, tige, vo])
    sphere((6.0, 46, 21), 2.0, brille('lune_c', (1, .93, .74), 1.5), s=40)
    me = metal("puits", (.55, .58, .60), .35)
    for s in (-.28, .28):
        tube([(3.9 + s, -.9, .3), (3.9 + s, -.9, 5.9)], .035, me, cotes=8)
    for i in range(16):
        tube([(3.62, -.9, .5 + i * .35), (4.18, -.9, .5 + i * .35)], .025, me, cotes=6)
    c = Camera(30)
    KB = 1.35

    def image(t):
        S_.alerte(0, t)
        S_.cle.data.energy = 150 * SS(t, 1.6, 2.7)
        fb(1 + 6 * (math.sin(t * 9) > 0))
        an.matrix_world = mat4((-3.6, 1.35, za + 1.55), rot(0, 22, 0) @ rot(34, 0, 0) @ rot(0, 0, 0))
        E_.regle(0, 1.15)
        O.pose(mat4((1.90, 1.72, 0), rot(0, 0, -16), .86), t, humeur=0, rouge=0, tours=.30, sourire=.5, niveau=.2, gyro=0)
        ch.matrix_world = mat4((-.55, .98, .56), rot(0, 0, 180), KB)
        g = SS(t, 2.9, 3.35) * (1 - SS(t, 3.9, 4.3))
        m = MIX(V(.15, .25, .16), V(.05, .20, .34), g)
        b.pose((-.55, .98, .62), rot(0, 0, 180 - 10), KB, (V(-.17, .24, .17), m, V(-.085, .25, -.22), V(.085, .25, -.22)), bouche=.08, yeux=1 - .35 * g, regard=(.5 * math.sin(t * 1.7), .2), sourcil=.1, tete=(0, 0, 12 * math.sin(t * 1.3)))
        ca.pose(mat4((-1.18, .18, .815), rot(0, 0, 8)), 0, mat4((.45, 0, .125), rot(0, 0, 10) @ rot(90, 0, 0)))
        te.matrix_world = mat4(main(b, "d") + V(.02, -.09, -.13), rot(-22 * g, 0, 40), 1.1)
        tl.pose(mat4((.02, .22, .81), rot(0, 0, -8)), .62)
        q = t * .9 - .4
        ps = E_.pt(.62 * math.sin(q), .62 * math.cos(q) * .55 + .25, .25)
        am = E_.pt(-.04, -.40, .02)
        sa.matrix_world = mat4(ps, rot(0, 20, 30 * t), .085)
        co.pose(ps, am, .34, .55 * SS(t, 2.3, 2.8))
        pose_cam(c, t, (0, (1.3, -19, 5.4), (.1, 0, 3.6)), (.95, (.9, -17, 4.8), (.05, 0, 3.2)), (2.65, (-.35, -4.9, 2.0), (-.38, 0, 1.66)), (d + .4, (-.45, -4.1, 1.9), (-.45, 0, 1.66)))
        return dict(colline=(-3.2, 0, 8.6), sat=tuple(ps), ecran=tuple(E_.pt(0, 0)))
    return image


def satellite_():
    from ascenseur import satellite
    return satellite()


class cone_lueur:
    """Faisceau : cône transparent qui s'efface vers le bout."""

    def __init__(self, coul=(1, .1, .05), force=1.6, n=40, nom="cone"):
        m = Mat(nom)
        f = m.n("LayerWeight", .5, sortie=1)
        a = m.math("MULTIPLY", m.attr("op"), m.math("POWER", m.math("SUBTRACT", 1.0, f), 1.4), borne=True)
        m.fin(m.n("MixShader", a, m.n("BsdfTransparent"), m.n("Emission", coul, force)))
        self.n = n
        self.o = maillage(nom, np.zeros((n * 10, 3)), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(9) for j in range(n)], m.m, attrs=("op",))
        self.o.visible_shadow = False

    def pose(self, p, q, r=.4, op=.6, r0=.03, fin=.0):
        p, q = np.asarray(p, float), np.asarray(q, float)
        D = q - p
        u = D / (np.linalg.norm(D) + 1e-9)
        a = np.cross(u, V(.1, .2, .97))
        a /= np.linalg.norm(a)
        b = np.cross(u, a)
        k = np.linspace(0, 1, 10)
        an = np.linspace(0, 2 * np.pi, self.n, endpoint=False)
        R = r0 + (r - r0) * k
        P = p + k[:, None, None] * D + R[:, None, None] * (np.cos(an)[None, :, None] * a + np.sin(an)[None, :, None] * b)
        bouge(self.o, P.reshape(-1, 3), op=np.repeat(op * (fin + (1 - fin) * (1 - k ** 1.5)), self.n))


# ------------------------------------------------------------------ 3 : la sirène, il saute au plafond
def sirene(d, on=.70):
    S_ = Salle(3.0, 1.6, 11, lampes=(-1.6,), ly=-.3, plafond=False)
    b, te, ca, tl = officier(), verre_the(), Cahier(.85), Telephone()
    bu = bureau(2.1, .85, .80)
    bu.location = (0, -.55, 0)
    ch = chaise()
    # sirène : pavillon double et gyrophare géant
    cr, tq, me = peinture("sir_c", (.95, .62, .05), .3), uni("sir_n", (.02, .02, .025), .4), metal("sir_m", (.65, .67, .70), .25)
    L = [arr((0, 0, 0), (1.5, .35, .36), cr, .06)]
    for s in (-1, 1):
        o = revolution([(0, .0), (.10, 0), (.13, .25), (.24, .50), (.42, .62), (.44, .62), (.26, .46), (.16, .25), (.12, -.02)], peinture("pav", ROUGE, .28), cotes=48)
        i = revolution([(0, .30), (.17, .33), (.40, .60)], tq, cotes=40)
        for q in (o, i):
            q.matrix_basis = mat4((s * .50, -.10, 0), rot(0, s * 16, 0) @ rot(90, 0, 0), .92)
            L.append(q)
    L += [revolution([(0, .18), (.34, .18), (.34, .28), (.30, .30), (0, .30)], me, cotes=48)]
    sir = famille("sirene", L)
    gm = Mat("dome")
    f = gm.n("LayerWeight", .4, sortie=1)
    gv = gm.n("Value", sortie=None).outputs[0]
    gm.fin(gm.n("MixShader", gm.math("ADD", .42, gm.math("MULTIPLY", f, .5)), gm.n("BsdfTransparent", (1, .25, .2)), gm.principe((.85, .02, .02), .08, emission=(1, .04, .02), force=gv, Coat_Weight=1)))
    do = revolution([(.29, .30), (.30, .52), (.25, .72), (.13, .85), (0, .88)], gm.m, cotes=48)
    do.parent = sir
    am, af = lueur("amp_g", (1, .55, .35), 1)
    ap = sphere((0, 0, .52), .11, am, s=20)
    ap.parent = sir
    C = [cone_lueur((1, .10, .05), 2.2, nom=f"faisceau{i}") for i in range(2)]
    gouttes = Points("gt", 40, uni("the_g", (.42, .11, .015), .08, emission=.1))
    rg = np.random.default_rng(6).random((40, 3))
    c = Camera(30)
    KB, ps = 1.5, V(0, 1.15, 3.35)

    def image(t):
        e = t - on
        a = SS(e, 0, .08)
        S_.alerte(a, t, .5)
        gv.default_value = .15 + 2.6 * a
        af(.4 + 14 * a)
        sh = a * .02
        sir.matrix_world = mat4(ps + sh * V(math.sin(t * 83), 0, math.sin(t * 97)), rot(0, 2.5 * a * math.sin(t * 60), 0), 1.25 + .05 * a * math.sin(t * 40))
        an = e * 9.0
        for i, k in enumerate(C):
            w = an + i * math.pi
            D = V(math.cos(w), -.55 - .25 * math.sin(w), -.10)
            k.pose(ps + V(0, 0, .65), ps + V(0, 0, .65) + D * 4.2, 1.0, .75 * a, .08)
        u = OUT(LI(e, .02, .30))
        ht = u * .62 - 1.9 * max(0, e - .30) ** 2 * 1.2
        ht = max(ht, .22 * u)
        ch.matrix_world = mat4((0, .15 + .35 * u, .60 * (1 - u) + .40 * u), rot(-75 * u, 0, 180), KB)
        b.pose((0, .15, .62 + ht), rot(0, 0, 180 + 6 * math.sin(t * 11) * a), KB, agite(mele(((-.15, .26, .13), (.10, .22, .18), ASS[2], ASS[3]), "etoile", u), t, 4, .05 * a), bouche=.06 + .9 * u, yeux=.45 + .95 * u, regard=(0, .9 * u), sourcil=u, tete=(2 - 12 * u, 0, 6 * math.sin(t * 15) * a), ecrase=(1 - .06 * u, 1, 1 + .08 * u * (1 - LI(e, .3, .6))))
        b.cap.location = (0, -.004, .222 + .42 * u - .9 * max(0, e - .4) ** 2)
        b.cap.rotation_euler = (.5 * u, .25 * u, 0)
        ca.pose(mat4((-.95, -.62, .815 + .22 * math.sin(3.14 * LI(e, .03, .33))), rot(0, 20 * math.sin(3.14 * LI(e, .03, .33)), 6)), 0)
        tb = SS(e, .10, .42)
        te.matrix_world = mat4((-.50 - .10 * tb, -.66, .89 + .10 * tb), rot(0, -88 * tb, 30), 1.0)
        pg = np.stack([-.62 - (.25 + .7 * rg[:, 0]) * max(0, e - .15), -.70 + (rg[:, 1] - .6) * max(0, e - .15) * .9, 1.0 + (1.6 * rg[:, 2] + .5) * max(0, e - .15) - 3.2 * max(0, e - .15) ** 2], 1)
        gouttes.pose(np.maximum(pg, [-9, -9, .82]), (.018 + .03 * rg[:, 1]) * (e > .15))
        tl.pose(mat4((.60, -.55, .81), rot(0, 0, -12)), .72, tremble=a, t=t)
        pose_cam(c, t, (0, (.15, -5.3, 1.9), (0, 0, 1.90)), (on, (.10, -5.0, 1.9), (0, 0, 1.95)), (on + .3, (0, -4.8, 1.7), (0, 0, 2.15)), (d + .2, (-.1, -4.5, 1.65), (0, 0, 2.15)), tremble=1.3 * a)
        return dict(sir=tuple(ps))
    return image


# ------------------------------------------------------------------ 4 : un missile, puis quatre
def versecran(la, lo):
    q = T.dir_(la, lo) @ T.repere(70, -95, 0)
    return q[0] / 1.15, q[1] / 1.15


def cinq(d):
    S_ = Salle(3.2, 2.6, 11, lampes=(), plafond=False)
    E_ = MurEcran((0, 2.55, 3.05), 3.0, 2.9, 560)
    F = Fusees(5, force=6)
    rm = brille("trace", (1, .09, .03), 3.2)
    tr = [Fil(40, .018, rm, 6) for _ in range(5)]
    b, ca = officier(), Cahier(.62, crayon=False)
    cons = arr((0, .9, .52), (4.6, .7, 1.04), bois("cons", (.62, .25, .07), (.40, .13, .03), 1.2, 0, .3), .05)
    r = np.random.default_rng(4)
    V_ = []
    for i in range(44):
        k = [(1, .10, .03), (1, .62, .05), (.15, 1, .35), (.95, .9, .8)][int(r.integers(4))]
        m, f = voyant(f"co{i}", k, 1)
        sphere((-2.1 + (i % 22) * .2, .72 + .2 * (i // 22), 1.06), .05, m, s=12)
        V_.append((f, r.random()))
    c = Camera(30)
    A, B = versecran(47, -101), versecran(55.7, 37.6)
    T0 = [.03, .92, 1.02, 1.12, 1.22]
    dec = [0, -.20, .20, -.38, .38]
    halo_ = [rond(.10, .012, rm, n=32, cotes=6) for _ in range(5)]

    def image(t):
        S_.alerte(.75, t, .5)
        E_.regle(.25 * (.5 + .5 * math.sin(t * 13)), 1.25)
        for f, k in V_:
            f(3.5 * (math.sin(t * (5 + 8 * k) + k * 50) > 0))
        for i in range(5):
            u = .62 * OUT(LI(t, T0[i], T0[i] + 1.9)) + .10 * LI(t, T0[i], d)
            vi = t > T0[i]
            s = np.linspace(0, max(u, 1e-3), 40)

            def pt(s):
                x = A[0] + (B[0] - A[0]) * s + dec[i] * np.sin(np.pi * s) + .09 * (i - 2) * (1 - s)
                y = A[1] + (B[1] - A[1]) * s
                return np.stack([x * E_.w / 2, E_.c[1] - .14 - 1.25 * np.sin(np.pi * s) ** .8 - E_.c[1], y * E_.h / 2], -1) + E_.c
            P = pt(s)
            tr[i].pose(P, .017 if vi else 1e-4)
            D = pt(np.array([u + .02]))[0] - pt(np.array([u]))[0]
            k = .62 * BACK(LI(t, T0[i], T0[i] + .28))
            F.pose(i, P[-1], D, max(k, 1e-3), t, .9 if vi else 0, 60 * t)
            h = LI(t, T0[i], T0[i] + .45)
            p0 = pt(np.array([0.0]))[0]
            halo_[i].matrix_world = mat4(p0 + V(0, -.05, 0), rot(90, 0, 0), (.5 + 2.2 * h) if 0 < h < 1 else 1e-4)
        v = .5 * sum(math.exp(-7 * max(0, t - x)) for x in T0 if t > x)
        place(b, -.02, -.35 + .1 * v, .12, 1.55, 8 * math.sin(t * 2), membres=mele("debout", ((-.30, .10, .36), (.17, .14, .10), DEB[2], DEB[3]), min(1, .5 + v)), tete=(16 + 6 * v, 0, 8 * math.sin(t * 3)))
        ca.pose(mat4(main(b, "d") + V(-.10, .02, -.28), rot(90, 0, 80)), 0)
        c.pose((-.25 + .25 * t / d, -4.9 + .7 * t / d, 2.0), (0, 0, 2.50), focale=30, tremble=.25 + 1.0 * v, t=t)
        am = E_.pt(A[0], A[1], .1)
        return dict(amerique=tuple(am), nez=tuple(P[-1]), urss=tuple(E_.pt(B[0], B[1], .1)))
    return image


# ------------------------------------------------------------------ 5 : une demi-heure
class Horloge:
    """Grande pendule ; face vers −y. Aiguille des minutes = un missile si fusee."""

    def __init__(self, r=1.3, fusee=True):
        cr, no, bo = uni("hor_b", (.95, .90, .76), .35, Coat_Weight=.5), uni("hor_n", (.02, .03, .045), .35), bois("hor_c", (.66, .27, .07), (.40, .13, .03), 3, rug=.25)
        la = uni("hor_l", (.95, .66, .25), .2, .95)
        L = [revolution([(0, .0), (r, 0), (r, -.25), (0, -.25)], cr, cotes=96), rond(r + .05, .12, bo, n=96, cotes=16), rond(r - .07, .022, la, n=96, cotes=8)]
        for i in range(60):
            a = i * math.pi / 30
            g = i % 5 == 0
            o = boite((0, 0, 0), ((.06 if g else .016) * r, (.17 if g else .06) * r, .02), no)
            ra = r * (.80 if g else .855)
            o.matrix_basis = mat4((ra * math.sin(a), ra * math.cos(a), .012), rot(0, 0, -math.degrees(a)))
            L.append(o)
        self.r, self.e = r, famille("horloge", L)
        self.sm = brille("secteur", (1, .045, .02), 1.15)
        self.s = maillage("secteur", np.zeros((74, 3)), grille(37, 2), self.sm, lisse=False)
        self.s.parent = self.e
        self.h = arr((0, .25 * r, .05), (.085 * r, .58 * r, .03), no, .01)
        self.ax = revolution([(0, .14), (.07 * r, .13), (.08 * r, .03)], la, cotes=32)
        self.ax.parent = self.h.parent = self.e
        self.F = Fusees(1, force=6) if fusee else None
        if not fusee:
            self.m = arr((0, .36 * r, .08), (.06 * r, .86 * r, .03), uni("aig_r", ROUGE, .3), .01)
            self.m.parent = self.e

    def pose(self, M, minute, t=0.0, fin_=30.0, heure=0.7, secteur=1.0):
        self.e.matrix_world = M
        a = np.linspace(math.radians(6 * minute), math.radians(6 * fin_), 37)
        R = self.r * .70 * secteur
        bouge(self.s, np.concatenate([np.stack([q * np.sin(a), q * np.cos(a), 0 * a + .006], 1) for q in (.001, R)]))
        self.h.matrix_local = Matrix.Rotation(-math.radians(30 * heure), 4, "Z")
        w = math.radians(6 * minute)
        if self.F:
            p = M @ Vector((-.16 * self.r * math.sin(w), -.16 * self.r * math.cos(w), .16))
            d_ = M.to_3x3() @ Vector((math.sin(w), math.cos(w), 0))
            self.F.pose(0, p, d_, 1.02 * self.r, t, .55, 30)
        else:
            self.m.matrix_local = Matrix.Rotation(-w, 4, "Z")
        return np.array(M @ Vector((.9 * self.r * math.sin(w), .9 * self.r * math.cos(w), .1)))


def izba(k=1.0):
    """Maison de bois russe, colorée, fenêtres allumées."""
    b, w, r, v = bois("izb", (.62, .30, .10), (.38, .15, .04), 2.5, 0, .5), uni("izb_w", (.93, .92, .86), .5), uni("izb_r", (.05, .33, .38), .5), lueur("izb_v", (1, .70, .28), 2.2)[0]
    L = []
    for i in range(6):
        for y in (-.33, .33):
            L.append(tube([(-.48, y, .05 + i * .1), (.48, y, .05 + i * .1)], .053, b, cotes=10))
        for x in (-.40, .40):
            L.append(tube([(x, -.42, .05 + i * .1), (x, .42, .05 + i * .1)], .053, b, cotes=10))
    L += [boite((0, 0, .30), (.78, .64, .58), b), maillage("toit_i", [(-.58, -.50, .56), (.58, -.50, .56), (.58, .50, .56), (-.58, .50, .56), (-.58, 0, 1.02), (.58, 0, 1.02)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4, 4), (1, 2, 5, 5), (3, 2, 1, 0)], r, lisse=False)]
    for x in (-.20, .20):
        L += [boite((x, -.395, .33), (.17, .02, .20), v), arr((x, -.40, .45), (.24, .04, .04), w, .01), arr((x, -.40, .21), (.24, .05, .03), w, .01), boite((x, -.41, .33), (.015, .02, .2), w), boite((x - .125, -.40, .33), (.05, .03, .22), w), boite((x + .125, -.40, .33), (.05, .03, .22), w)]
    L.append(arr((.28, .12, .98), (.14, .14, .34), uni("izb_c", (.70, .28, .16), .8), .01))
    return famille("izba", L)


def horloge(d):
    S_ = Salle(3.2, 1.8, 11, lampes=(), plafond=False)
    Ho = Horloge(1.38)
    iz = izba()
    arr((0, 1.35, .98 + .35), (1.9, .75, .12), bois("etag", (.66, .29, .09), (.42, .15, .04), 1.5, 0, .28), .02)
    b, ca = officier(), Cahier(.80)
    for s in (-1, 1):
        o = T.sapin()
        o.matrix_basis = mat4((s * .72, 1.25, 1.39), None, .85)
    c = Camera(30)

    def image(t):
        S_.alerte(.55, t, .7)
        mn = 2.5 + 1.5 * sum(OUT(LI(t, .12 + .18 * i, .20 + .18 * i)) for i in range(9))
        tac = sum(math.exp(-30 * abs(t - .16 - .18 * i)) for i in range(9))
        M = mat4((0, 1.45, 3.75), rot(90, 0, 0) @ rot(0, 0, 1.2 * tac))
        n = Ho.pose(M, mn, t, 27.2, .35)
        iz.matrix_world = mat4((0, 1.20, 1.39 + .02 * tac), None, .88)
        place(b, .0, -1.15, .0, 1.5, 180 + 6 * math.sin(t * 3), membres=mele("joues", TETE, .3 + .3 * math.sin(t * 9)), bouche=.35 + .25 * tac, yeux=1.3, regard=(.45 * math.sin(t * 7), .95), sourcil=1, tete=(-20, 6 * math.sin(t * 6), 10 * math.sin(t * 2.5)))
        ca.pose(mat4((1.10, -.9, .36), rot(74, 0, 16)), 0)
        c.pose((.3 - .35 * t / d, -6.0 + .7 * t / d, 2.15), (0, 0, 2.52), focale=30, tremble=.25, t=t)
        return dict(pendule=(0, 1.3, 3.75), izba=(0, 1, 1.9), nez=tuple(n))
    return image


# ------------------------------------------------------------------ 6 : le téléphone et les trois chefs
def chefs(d):
    S_ = Salle(3.0, 2.0, 11, lampes=(), plafond=False)
    C = [portrait((x, 1.86, z), 1.06, habit=h, cheveux=ch, peau=p) for x, z, h, ch, p in ((-1.10, 2.95, (.16, .22, .28), (.55, .53, .50), (.86, .55, .40)), (0, 3.20, (.20, .26, .12), (.75, .74, .72), (.78, .46, .30)), (1.10, 2.95, (.30, .24, .12), (.10, .05, .03), (.70, .42, .27)))]
    bu = bureau(2.6, 1.0, .86)
    bu.location = (0, -1.0, 0)
    tl, ca, b = Telephone(), Cahier(1.05, crayon=False), officier()
    pc = lampe((0, -1.2, 3.5), 60, (1, .85, .62), .4)
    su = Points("sueur", 5, uni("sueur", (.55, .85, 1.0), .05, Coat_Weight=1))
    c = Camera(30)

    def image(t):
        S_.alerte(.55, t, .7)
        for i, q in enumerate(C):
            p, k = q.place0
            q.pose(p, rot(0, 0, 180 + (8, 0, -8)[i]), k, ((-.16, .10, .0), (.16, .10, .0), DEB[2], DEB[3]), bouche=.05, yeux=.80, regard=((.5, 0, -.5)[i] + .3 * math.sin(t * 5 + i), -.85), sourcil=-.0 + .1, tete=(8, 0, 0))
            for s, e in (("g", -1), ("d", 1)):
                q.L["sourcil" + s].rotation_euler = (0, e * -.45, 0)
        ca.pose(mat4((.12, -1.22, .87), rot(0, 0, -7)), 0)
        v = .9 * (.4 + .6 * abs(math.sin(t * 8)))
        tl.pose(mat4((.42, -1.20, .985), rot(0, 0, -6)), 1.05, tremble=v, t=t)
        u = SS(t, .0, .55)
        rec = .06 * math.sin(t * 27)
        m = V(-.16 - .0, .46, .17 + .05 * (1 - u)) + V(.02 * math.sin(t * 41), rec * .4, .02 * math.sin(t * 37))
        K = 1.6
        b.pose((-.42, -.42, .80), rot(-8, 0, 180 + 12), K, (V(-.33, .30, .26 + .03 * math.sin(t * 30)), V(.15, .28, .05), DEB[2], DEB[3]), bouche=.30, yeux=1.2, regard=(-.75, -.75 + 1.5 * SS(t, .75, .95) * (1 - SS(t, 1.2, 1.35))), sourcil=.9, tete=(6, 0, -12))
        h = np.array(b.tete.matrix_world @ Vector((0, 0, .15))) if False else np.array(b.racine.matrix_world @ b.tete.matrix_local @ Vector((0, .1, .2)))
        q = (t * 1.1 + np.arange(5) * .37) % 1
        su.pose(h + np.stack([(-1) ** np.arange(5) * (.28 + .10 * q), 0 * q - .02, .12 - .35 * q ** 2], 1), .030 * np.sin(np.pi * q) + .004)
        c.pose((.12 - .15 * t / d, -5.0 + .6 * t / d, 2.15), (0, 0, 1.92), focale=30, tremble=.15, t=t)
        return dict(tel=(.42, -1.2, 1.5), chefs=(0, 1.8, 3.2))
    return image



# ------------------------------------------------------------------ 7 : eux pourraient riposter, pour de vrai
def riposte(d, feu_=.72):
    rendu(.75, diffus=1)
    Cosmos(haut=(.02, .03, .16), bas=(.55, .16, .12), voile=(.30, .05, .14), amb=(.45, .40, .65), force=.50, etoiles=.9)
    soleil((.5, .6, -.5), 1.4, (.55, .65, 1.0), .05)
    m = Mat("mousse")
    p = pos(m)
    b_ = m.bruit(p, .5, 6)
    sol(m.fin(m.principe(m.melange(m.plage(b_, .35, .65), (.02, .11, .05), (.07, .22, .06)), .9, normale=relief_(m, m.bruit(p, 7, 5), .5, .08))), 0, 200)
    r = np.random.default_rng(8)
    Q = [(0, 0), (-2.3, 3.4), (2.5, 3.9), (-4.9, 8.5), (5.1, 9.0), (.5, 9.5)]
    for q, mo in enumerate((T.sapin(), T.arbre())):
        n = 150 if not q else 20
        x, y = r.uniform(-22, 22, n), r.uniform(-3, 34, n)
        k = np.all([np.hypot(x - a, y - b) > 1.9 for a, b in Q], 0) & ((np.abs(x) > 2.4) | (y > 3))
        semis(f"for{q}", mo, np.stack([x, y, 0 * x], 1)[k], r.uniform(3.0, 5.2, n)[k], r.uniform(0, 6, n)[k])
        mo.location = (0, 0, -500)
    be, me, ja = beton("sil_b", (.60, .58, .52), 1.0, objet=True), metal("sil_m", (.40, .46, .44), .35), uni("sil_j", (1, .62, .03), .4)
    cv = []
    for x, y in Q:
        o = revolution([(.62, -3), (.62, .16), (1.05, .16), (1.15, .0)], be, cotes=56)
        o.location = (x, y, 0)
        o = rond(.66, .05, ja, n=56, cotes=8)
        o.location = (x, y, .17)
        o = famille("couvercle", [revolution([(0, .10), (.58, .10), (.72, .02), (.72, -.04), (0, -.04)], metal("couv", (.22, .36, .20), .35, 0, .4), cotes=56), arr((0, 0, .12), (.9, .12, .06), ja, .02), arr((0, 0, .12), (.12, .9, .06), ja, .02)])
        cv.append(o)
    F = Fusees(6, (.15, .30, .10), 9)
    fu = [Fumee(70, (1, .78, .58), .6, .5, 1.1, g=10 + i) for i in range(3)]
    ls = [lampe((x, y - .4, 1), 0, (1, .48, .14), .4) for x, y in Q[:3]]
    ret = [0, .16, .28, .42, .5, .6]
    ca = Cahier(1.3)
    c = Camera(30)

    def alt(t, i):
        e = max(0, t - feu_ - ret[i])
        return -2.5 + 1.3 * SS(t, .05 + ret[i] * .6, .6 + ret[i]) + .25 * e + 3.3 * e ** 2

    def image(t):
        for i, (x, y) in enumerate(Q):
            u = BACK(LI(t, -.35 + ret[i] * .5, .35 + ret[i] * .8))
            cv[i].matrix_world = mat4((x + .74, y, .22)) @ Matrix.Rotation(math.radians(118 * u), 4, "Y") @ Matrix.Translation((-.74, 0, 0))
            h = alt(t, i)
            on = t > feu_ + ret[i]
            F.pose(i, (x + .01 * math.sin(t * 60) * on, y, h), (0, 0, 1), 3.1, t, 1.15 if on else 0)
            if i < 3:
                e = t - feu_ - ret[i]
                fu[i].eclate((x, y - .1, .35), e, 2.6, .35, 1.0, .95, 2.6, .25, .45)
                ls[i].location = (x, y - 1.0, max(.5, h - .6))
                ls[i].data.energy = 900 * SS(e, 0, .1) * (.8 + .2 * math.sin(t * 50 + i))
        ca.pose(mat4((-1.15, -2.3, .10), rot(14, 0, 16)), 0)
        pose_cam(c, t, (0, (1.3, -7.6, 2.5), (0, 0, 1.3)), (feu_, (1.0, -7.3, 2.0), (0, 0, 1.6)), (d + .1, (.5, -7.6, 1.2), (0, 0, 5.2)), tremble=.15 + 1.0 * SS(t, feu_, feu_ + .1))
        return dict(silo=(0, 0, 1.0), nez=(0, 0, alt(t, 0) + 3.2))
    return image


# ------------------------------------------------------------------ 8 : pourquoi seulement cinq ?
def detail(d):
    S_ = Salle(3.0, 2.6, 9, lampes=(0,), ly=-.3, plafond=False)
    for o in bpy.data.objects:
        pass
    O, b, ca = Ordi(), officier(), Cahier(1.25, crayon=False)
    bu = bureau(2.7, 1.0, .80)
    bu.location = (0, -1.0, 0)
    F = Fusees(5, flammes=False)
    te = verre_the()
    la = lampe((-.9, -2.4, 2.9), 60, (1, .82, .55), .3)
    c = Camera(30)
    T0 = [.42, .66, .90, 1.14, 1.38]
    x0 = [-.50, -.25, 0, .25, .50]

    def image(t):
        S_.alerte(.28, t, .9)
        O.pose(mat4((.62, 1.75, 0), rot(0, 0, -8)), t, humeur=.7, rouge=1, tours=.5, sourire=.55, niveau=.9, gyro=0)
        ca.pose(mat4((.52, -1.30, .815), rot(0, 0, 90)), 0)
        for i in range(5):
            u = LI(t, T0[i], T0[i] + .24)
            v = LI(t, 1.94, 2.20)
            h = .20 * math.sin(math.pi * u) + .16 * math.sin(math.pi * v)
            F.pose(i, (x0[i], -1.02, .93 + h), (.06 * math.sin(2 * math.pi * u), 0, 1), .50 * (1 + .12 * math.sin(math.pi * u)), t, 0, 45)
        te.matrix_world = mat4((-1.02, -1.15, .81), rot(0, 0, 20), 1.1)
        k = sum(SS(t, a - .05, a + .08) for a in T0)
        q = SS(t, 1.75, 1.95)
        mg = V(-.22 + .085 * min(k, 4.5) * .62, .43, .30 - .06 * sum(math.exp(-((t - a) / .05) ** 2) for a in T0))
        mg = MIX(mg, V(-.36, .22, .36), q)
        b.pose((0, -.20, .72), rot(-4 * (1 - q), 0, 180), 1.62, (mg, MIX(V(.10, .20, .315), V(.36, .22, .36), q), ASS[2], ASS[3]), bouche=.10 + .25 * q, yeux=1.0 + .25 * q, regard=(MIX(.55 - .27 * k, 0, q), -.75 + .75 * q), sourcil=.5 + .4 * q, tete=(8 - 8 * q, 9 * (1 - q) - 9 * q, 0))
        b.L["sourcilg"].location.z += .016
        c.pose((-.30 + .35 * t / d, -5.0 + .7 * t / d, 2.0), (0, 0, 1.68), focale=30, t=t)
        return dict(m3=(0, -1.0, 1.5), tete=(0, -.2, 2.2))
    return image


# ------------------------------------------------------------------ 9 : des centaines
def centaines(d):
    rendu(.55, diffus=1)
    ciel(sol=(.5, .8, .20), zenith=(.20, .08, .42), horizon=(1.0, .36, .16), bas=(.35, .14, .16), nuages=.35, ech=.8, force=1.0, halo=1.0, teinte_nuage=(1, .66, .52))
    soleil((-.5, .65, -.45), 4.2, (1, .66, .42), .03)
    soleil((.7, .3, -.3), 1.6, (.55, .55, 1.0), .3)
    sol(uni("pre", (.10, .16, .05), .9), 0, 300)
    r = np.random.default_rng(5)
    mo = T.sapin()
    x, y = r.uniform(-60, 60, 150), r.uniform(16, 70, 150)
    semis("foret", mo, np.stack([x, y, 0 * x], 1), r.uniform(4, 8, 150), r.uniform(0, 6, 150))
    mo.location = (0, 0, -500)
    n = 300
    D = V(-.30, -.86, -.34)
    D /= np.linalg.norm(D)
    ax = np.cross(V(0, 0, 1), D)
    ax /= np.linalg.norm(ax)
    an = math.acos(D[2])
    C = Copies(corps_fusee(cotes=12, simple=True), n, "nuee_f", True)
    fl = Copies(revolution([(.05, .05), (.075, -.10), (.055, -.32), (.02, -.60), (.002, -.80)], brille("fl_s", (1, .50, .12), 5), cotes=8), n, "nuee_fl", True)
    k = r.random((n, 4))
    b, ca = officier(), Cahier(1.25, crayon=False)
    bu = bureau(1.5, .8, .62)
    bu.location = (0, -.9, 0)
    c = Camera(30)
    X = np.tile(ax, (n, 1))

    def image(t):
        u = (k[:, 0] + t * .16) % 1
        P = np.stack([(k[:, 1] - .5) * (9 + 34 * (1 - u)) + 6 * (1 - u), 42 - 44 * u, 5.0 + 20 * (1 - u) * (.45 + .9 * k[:, 2]) + 2.6 * k[:, 2]], 1)
        e = (1.5 + .6 * k[:, 3]) * np.clip(u * 9, 0, 1)
        e[np.hypot(P[:, 0], P[:, 1] + 6.5) < 2.2] = 0
        C.pose(P, X, an, e)
        fl.pose(P, X, an, e * (1 + .15 * math.sin(t * 50)))
        tr = .012 * math.sin(t * 60)
        b.pose((tr, -.30, .82), rot(4, 0, 180), 1.6, ((-.15, .10, .68 + tr), (.15, .10, .68 - tr), ASS[2], ASS[3]), bouche=.8, yeux=1.4, regard=(.5 * math.sin(t * 6), .9), sourcil=1, tete=(-10, 0, 8 * math.sin(t * 5)))
        ca.pose(mat4((-.40, -.42, 1.99 + tr), rot(-6, 4 * math.sin(t * 31), 0)), 0)
        c.pose((.25 - .3 * t / d, -6.1 + .5 * t / d, 1.5), (0, 0, 2.55), focale=27, tremble=.35, t=t)
        return dict(ciel=(0, 10, 9))
    return image


# ------------------------------------------------------------------ 10 : les observateurs ne voient rien
def lunette():
    la, no = uni("lun_l", (.98, .66, .22), .2, .95), uni("lun_n", (.03, .30, .32), .3, Coat_Weight=.5)
    L = [revolution([(0, 0), (.06, 0), (.07, .05), (.05, .08), (.05, .30), (0, .30)], la, cotes=32), revolution([(.0, .28), (.11, .28), (.11, 1.0), (.13, 1.0), (.13, 1.06), (.0, 1.06)], no, cotes=40), revolution([(0, 1.0), (.155, 1.0), (.17, 1.75), (.20, 1.78), (.20, 1.92), (.165, 1.92), (.16, 1.80), (0, 1.80)], no, cotes=40)]
    for z in (.28, 1.03, 1.78):
        L.append(revolution([(.17 if z > 1 else .115, z), (.185 if z > 1 else .13, z + .01), (.185 if z > 1 else .13, z + .05), (.17 if z > 1 else .115, z + .06)], la, cotes=40))
    return famille("lunette", L)


def observateurs(d, non=.82):
    from pilote import equipage
    S_ = Salle(3.2, 2.2, 11, lampes=(), plafond=False)
    E_ = MurEcran((0, 2.12, 3.15), 2.7, 2.3)
    a = equipage("ob1", (.50, .20, .05), (.86, .56, .42), gilet=(.95, .50, .04), cravate=(.20, .05, .02))
    b = equipage("ob2", (.03, .02, .015), (.60, .34, .20), gilet=(.05, .36, .62), cravate=(.02, .05, .15), casque=True)
    lu, ca = lunette(), Cahier(.95, crayon=False)
    me = metal("pied_l", (.6, .62, .65), .3)
    G = V(-1.02, .35, 1.72)
    for i in range(3):
        q = i * 2.094 + .5
        tube([tuple(G + V(0, 0, -.1)), (G[0] + .5 * math.cos(q), G[1] + .5 * math.sin(q), 0)], .030, me, cotes=8)
    cons = arr((.78, -.72, .42), (1.5, .62, .84), peinture("cons_o", TURQ, .3), .06)
    V_ = []
    for i in range(16):
        m, f = voyant(f"vo{i}", [(1, .62, .05), (.15, 1, .35)][i % 2], 1)
        sphere((.18 + .17 * (i % 8), -1.04, .66 - .17 * (i // 8)), .045, m, s=12)
        V_.append(f)
    c = Camera(30)

    def image(t):
        S_.alerte(.15, t, 1)
        E_.regle(0, 1.3)
        for i, f in enumerate(V_):
            f(3 * (math.sin(t * (4 + i % 5) + i * 2) > 0))
        D = V(-.35, .55, .62)
        D /= np.linalg.norm(D)
        lu.matrix_world = mat4(G - D * .62, vers(D), 1.0)
        s = SS(t, non - .22, non + .06)
        w = s * math.sin((t - non) * 11.5)
        # celui à la lunette, debout sur le cahier
        K = 1.5
        ca.pose(mat4((-.98, -.62, .01), rot(0, 0, 12)), 0)
        pe = MIX(0, 1, s)
        b0 = MIX(V(-.66, -.50, .0), V(-.68, -.60, .0), s)
        place(a, b0[0], b0[1], .085, K, MIX(34, 184, s), membres=mele(((-.16, .28, .40), (.10, .30, .40), DEB[2], DEB[3]), ((-.34, .14, .22), (.34, .14, .22), DEB[2], DEB[3]), s), bouche=.12 + .2 * s, yeux=MIX(.9, 1.1, s), sourcil=.6 * s, regard=(0, .1), tete=(MIX(12, 0, s), 0, 26 * w))
        b.pose((.80, -.20, .90), rot(0, 0, 180), K, mele(TABLE, ((-.36, .16, .26), (.36, .16, .26), ASS[2], ASS[3]), SS(t, non + .1, non + .4)), bouche=.12 + .15 * abs(w), yeux=1.05, sourcil=.5 * s, regard=(.3 * math.sin(t * 3) * (1 - s), .2), tete=(0, 0, -24 * s * math.sin((t - non) * 11.5 + .7)))
        c.pose((.25 - .35 * t / d, -5.5 + .55 * t / d, 1.9), (0, 0, 1.95), focale=30, t=t)
        return dict(ecran=(0, 2.0, 3.3), a=tuple(b0 + V(0, 0, 2)))
    return image


# ------------------------------------------------------------------ 11 : l'ordinateur insiste
def insiste(d, ins=.95, maxi=2.30):
    S_ = Salle(3.4, 2.6, 11, lampes=(), plafond=False)
    O, b, ca = Ordi(), officier(), Cahier(.95, crayon=False)
    KO = 1.18
    arr((1.72, .35, 1.9), (.50, .30, 3.5), uni("bar_n", (.02, .025, .03), .35), .06)
    arr((1.72, .42, 1.9), (.66, .30, 3.66), peinture("bar_c", CREME, .35), .08)
    B = []
    for i in range(9):
        k = [(.10, 1, .35), (1, .75, .06), (1, .10, .03)][min(2, (8 - i) // 3)] if False else MIX(V(1, .62, .04), V(.08, 1, .30), i / 8)
        m, f = voyant(f"bar{i}", tuple(k), .1)
        arr((1.72, .17, .42 + i * .365), (.34, .08, .27), m, .03)
        B.append(f)
    fu = [Fumee(70, (.97, .95, .92), .6, .45, 1.3, g=20 + i) for i in range(2)]
    c = Camera(30)
    P0 = V(-.22, .35, 0)

    def image(t):
        S_.alerte(.55, t, .85)
        bo = sum(math.sin(math.pi * LI(t, x, x + .22)) * a for x, a in ((ins, 1), (ins + .30, .7), (maxi, 1.3), (maxi + .3, .6)))
        pe = 4 + 7 * SS(t, ins - .1, ins + .15) + 3 * SS(t, maxi - .1, maxi + .05)
        M = mat4(P0 + V(0, -.05 * bo, .14 * bo), rot(pe, 2.2 * math.sin(t * 23) * min(1, bo), 6), KO * (1 + .03 * bo))
        nv = .30 + .22 * SS(t, ins, ins + .3) + .55 * SS(t, 1.75, maxi + .03)
        O.pose(M, t, humeur=1, rouge=1, tours=.5 + .9 * (t > ins) * .6, sourire=.9, bouche=1.0 + .5 * min(1, bo), force=1.3, niveau=min(1, nv + .03 * math.sin(t * 50) * (nv > .9)), gyro=.5 + .5 * math.sin(t * 13))
        n = 2 + 2.5 * SS(t, ins, ins + .2) + 4.6 * LI(t, 1.72, maxi)
        for i, f in enumerate(B):
            f(.12 + 4.0 * np.clip(n - i, 0, 1) * (1 if t < maxi else .65 + .35 * math.sin(t * 30)))
        for i, s in enumerate((-1, 1)):
            q = np.array(M @ Vector((s * 1.34, 0, 2.3)))
            fu[i].jet(q, (s * 1.5, -.5, 1.2), t, .8, .05, .40, 1.0, .22, maxi - .05)
        rec = OUT(LI(t, maxi, maxi + .3))
        place(b, -.62 - .08 * rec, -1.95 - .15 * rec, .05 * math.sin(math.pi * LI(t, maxi, maxi + .25)), 1.28, MIX(14, 150, SS(t, 1.50, 1.85)), rot(10 * rec * 0, 0, 0), membres=mele(mele(((-.18, .30, .34), (.20, .02, .02), DEB[2], DEB[3]), ((-.24, .02, .06), (.24, .02, .06), DEB[2], DEB[3]), SS(t, 1.3, 1.6)), ((-.32, .12, .30), (.32, .12, .30), DEB[2], DEB[3]), rec), bouche=.15 + .3 * rec, yeux=1.05 + .2 * rec, sourcil=.6, regard=(0, .6), tete=(12 * (t < 1.5), 0, 10 * math.sin(t * 4)))
        ca.pose(mat4((.42, -1.35, .03), rot(0, 0, -24)), 0)
        c.pose((-.45 + .5 * t / d, -6.4 + .7 * t / d, 1.55), (.18, 0, 2.02), focale=30, tremble=.15 + .7 * min(1, bo), t=t)
        return dict(barre=(1.5, .1, 4.1), ordi=tuple(M @ Vector((0, -.5, 2.5))))
    return image


# ------------------------------------------------------------------ 12 : 50-50
def bascule(d, egal=1.55):
    S_ = Salle(3.4, 2.4, 11, lampes=(), plafond=False)
    boite((-1.75, 2.30, 4.0), (3.5, .05, 9), peinture("mi_r", (.62, .05, .035), .5))
    boite((1.75, 2.30, 4.0), (3.5, .05, 9), peinture("mi_t", (.03, .40, .42), .5))
    O, b = Ordi(), officier()
    c1, c2 = Cahier(1.25, crayon=False), Cahier(1.25, crayon=False)
    bo = bois("planche", (.80, .46, .14), (.52, .24, .06), 1.3, 0, .28)
    pl = famille("bascule", [arr((0, 0, 0), (3.5, .85, .11), bo, .03), arr((-1.60, 0, .08), (.10, .85, .08), uni("bu_r", ROUGE, .4), .02), arr((1.60, 0, .08), (.10, .85, .08), uni("bu_r", ROUGE, .4), .02)])
    c = Camera(30)
    Z = .95

    def image(t):
        S_.alerte(0, t)
        u = LI(t, 0, egal)
        an = 13 * math.cos(t * 7.2) * (1 - u) ** 1.1 + .6 * math.sin(t * 9) * u
        M = mat4((0, -.3, Z), rot(0, -an, 0))
        pl.matrix_world = M
        pl.matrix_world = M
        sm = .06 * abs(math.sin(t * 7.2)) * (1 - u)
        O.pose(M @ mat4((-.98, .05, .055 + sm), rot(0, 0, 14), .50), t, humeur=.9, rouge=1, tours=.5, sourire=.8, force=1.2, niveau=1, gyro=.5)
        b.pose(M @ Vector((.98, 0, .055 + .375 * 1.5 + sm)), M.to_3x3() @ rot(0, 0, 180 - 14), 1.5, mele(((-.36, .05, .24 + .010 * an), (.36, .05, .24 - .010 * an), DEB[2], DEB[3]), ((-.17, .10, .50), (.22, .02, .04), DEB[2], DEB[3]), SS(t, egal, egal + .3)), bouche=.15 + .3 * (1 - u), yeux=1.15, sourcil=.8, regard=(.9 * (1 if math.sin(t * 5) > -.2 else -.3), .1), tete=(0, 6 * math.sin(t * 3), 22 * (1 if math.sin(t * 5) > -.2 else .2)))
        for q, s in ((c1, -1), (c2, 1)):                                          # le pivot : deux moitiés du cahier rouge, en tente
            q.pose(mat4((s * .40, -.3, .02), rot(0, 0, 0)) @ Matrix.Rotation(math.radians(-s * 66 - (180 if s < 0 else 180) * 0), 4, "Y") @ mat4((0, 0, 0), rot(0, 0, 0 if s < 0 else 180)), 0)
        c.pose((.35 - .6 * t / d, -6.6 + .6 * t / d, 1.9), (0, 0, 1.62), focale=30, t=t)
        return dict(ordi=(-1, 0, 2.9), lui=(1, 0, 2.9), centre=(0, 0, 3.2))
    return image


# ------------------------------------------------------------------ 13 : il décroche, et annonce une panne
def appel(d, decroche=.50, panne=2.32):
    S_ = Salle(3.0, 2.6, 11, lampes=(), plafond=False)
    O, b, tl, ca = Ordi(), officier(), Telephone(), Cahier(1.0)
    bu = bureau(2.7, 1.0, .80)
    bu.location = (0, -1.05, 0)
    et = Points("etincelles", 60, brille("etc", (1, .75, .25), 9))
    k = np.random.default_rng(3).random((60, 4))
    fu = Fumee(60, (.35, .36, .40), .55, .15, 1.3, g=7)
    c = Camera(30)
    K = 1.66
    Tl = mat4((.62, -1.20, .81), rot(0, 0, -10))

    def image(t):
        p = SS(t, panne, panne + .12)
        S_.alerte(.75 * (1 - SS(t, panne + .05, panne + .35)), t, .8)
        ge = SS(t, panne - .25, panne) * (1 - .6 * LI(t, panne + .2, d))
        Mo = mat4((-.55, 1.70, .0), rot(0, 3 * p * math.sin(t * 28) * math.exp(-4 * max(0, t - panne)), 8), 1.12)
        O.pose(Mo, t, humeur=MIX(1, -1, p), rouge=1 - p, tours=.6 * (1 - p), sourire=MIX(.7, -1, p), gene=ge, force=1.25 - .45 * p, niveau=1 - .9 * p, gyro=(1 - p) * (.5 + .5 * math.sin(t * 13)), blink=1 - .8 * p)
        e = max(0, t - panne)
        q = np.array(Mo @ Vector((.9, -.6, 1.6)))
        D = np.stack([k[:, 0] - .3, -.5 - k[:, 1], k[:, 2] * 1.6], 1) * 2.4
        et.pose(q + D * e + np.array([0, 0, -4.5]) * e * e, .020 * (e > 0) * np.clip(1 - e / (.3 + .5 * k[:, 3]), 0, 1))
        fu.jet(np.array(Mo @ Vector((.3, 0, 3.3))), (.1, 0, .9), t, 1.0, .08, .40, .9, .25, panne)
        ca.pose(mat4((-1.08, -1.18, .815), rot(0, 0, 12)), 0)
        # la main va au téléphone, puis à l'oreille
        h = V(.37, .46, .255)
        a, v = SS(t, .02, decroche - .08), OUT(LI(t, decroche, decroche + .38))
        au = V(.205, .085, .385)
        m = MIX(MIX(V(.20, .22, .20), h, a), au, v) + V(0, .04, .10) * math.sin(math.pi * v)
        po = SS(t, 1.62, 1.85)
        mg = MIX(V(-.16, .26, .10), V(-.30, .06, .46 + .025 * math.sin(t * 22) * po), po)
        par = (t > 1.0) * (.25 + .30 * abs(math.sin(t * 12)))
        b.pose((0, -.28, .84), rot(-5 * (1 - v), 0, 180), K, (mg, m, ASS[2], ASS[3]), bouche=.10 + par, yeux=1.05 + .15 * (1 - v), regard=(.8 * (1 - v) - .5 * po * (t < panne), -.7 * (1 - v) + .1), sourcil=.75 - .5 * p, tete=(5 * (1 - v), -4 * v, -8 * (1 - v) + 6 * po))
        w = OUT(LI(t, decroche + .10, decroche + .38))
        A = tl_raccroche(Tl, 1.0)
        B_ = combine_oreille(b, "d") @ Matrix.Diagonal((1, 1, 1, 1))
        cb = None
        if t > decroche:
            qa, qb = A.to_quaternion(), B_.to_quaternion()
            u = OUT(LI(t, decroche, decroche + .38))
            pa, pb = V(*A.translation), V(*B_.translation)
            cb = Matrix.Translation(Vector(MIX(pa, pb, u) + V(0, -.15, .12) * math.sin(math.pi * u))) @ qa.slerp(qb, u).to_matrix().to_4x4() @ Matrix.Diagonal((*[MIX(1.0, B_.to_scale()[0], u)] * 3, 1))
        tl.pose(Tl, 1.0, cb, .12)
        c.pose((.35 - .45 * t / d, -5.1 + .7 * t / d, 2.05), (-.02, 0, 1.78), focale=30, tremble=.12 + .8 * p * math.exp(-5 * e), t=t)
        return dict(ordi=tuple(Mo @ Vector((0, -.5, 2.5))))
    return image


def tl_raccroche(M, k=1.0):
    return M @ Matrix.Diagonal((k, k, k, 1)) @ mat4((0, .125, .40))


SCENES = dict(alarme=alarme, bunker=bunker, sirene=sirene, cinq=cinq, horloge=horloge, chefs=chefs, riposte=riposte, detail=detail, centaines=centaines, observateurs=observateurs, insiste=insiste, bascule=bascule, appel=appel)
