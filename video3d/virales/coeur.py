"""Le « cœur du démon » (1945-1946) : l'accident et la leçon. Jouets anonymes ; rien n'est à l'échelle et aucun montage réel n'est représenté.
Fil rouge : une lampe de bureau orange, seul témoin, et les blouses blanches qui restent à la patère."""
from decor import *
from arret import lit_co, mat4, famille, fusion, Copies, desert, halo, ville_ciel

ORANGE, SARCELLE, BLEU = (1.0, .22, .012), (.012, .17, .18), (.05, .30, 1.0)


# ------------------------------------------------------------------ outils du film
def entre(o, a, b):
    """Pose un objet fabriqué le long de z (base à l'origine) entre a et b (longueur gardée)."""
    a, b = Vector([float(x) for x in a]), Vector([float(x) for x in b])
    o.matrix_world = Matrix.Translation(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()


class Boule:
    """La boule : métal gris un peu terni, jamais lumineuse par elle-même ; l'air autour, si. pose(p, bleu)."""

    def __init__(self, r=.30, aura=3.4, s=96, chaud=False):
        m = Mat("coeur")
        p = m.n("TexCoord", sortie=3)
        a, b = m.bruit(p, 1.5 / r * .5, 7, .62, .5), m.bruit(p, 9 / r * .5, 5, .7)
        ray = m.bruit(m.n("Mapping", p, Scale=(3 / r, 40 / r, 3 / r)), 1.0, 2, .6)
        c = m.melange(m.plage(a, .36, .68), (.50, .47, .43), (.22, .215, .225))
        c = m.melange(m.math("MULTIPLY", m.plage(b, .55, .75), .5), c, (.62, .50, .34))
        rg = m.math("ADD", m.plage(a, .3, .7, .24, .42), m.math("MULTIPLY", m.plage(b, .5, .8), .15))
        self.v = m.n("Value", sortie=None)
        self.v.outputs[0].default_value = 0
        em = m.melange(m.plage(a, .3, .7), (1, .16, .01), (1, .55, .10))
        self.m = m.fin(m.principe(c, rg, .92, normale=relief_(m, m.math("ADD", ray, b), .05, .01), emission=em, force=self.v.outputs[0]))
        self.o = sphere((0, 0, 0), r, self.m, s=s)
        self.r = r
        g = Mat("aura")
        f = g.math("SUBTRACT", 1.0, g.n("LayerWeight", .5, sortie=1))
        self.g = g.n("Value", sortie=None)
        k = g.math("ADD", g.math("MULTIPLY", g.math("POWER", f, 5.5), .42), g.math("MULTIPLY", g.math("POWER", f, 16.0), .8))
        g.fin(g.n("AddShader", g.n("BsdfTransparent"), g.n("Emission", (.008, .13, 1.0), g.math("MULTIPLY", k, self.g.outputs[0]))))
        self.a = sphere((0, 0, 0), r * aura, g.m, s=48)
        self.a.visible_shadow = False
        self.l = lampe((0, 0, 0), 0, (.03, .22, 1.0), r * 1.1)
        self.o.visible_shadow = True

    def pose(self, p, bleu=0.0, tour=0.0, feu=0.0, k=1.0, puiss=60.0, dl=(0, -1.6, .8)):
        self.o.location = self.a.location = p
        self.o.scale = (k, k, k)
        self.o.rotation_euler = (.3, tour, .4)
        self.g.outputs[0].default_value = float(bleu)
        self.a.hide_render = bool(bleu < .01)
        self.l.location = V(*p) + V(*dl) * self.r
        self.l.data.energy = float(puiss * bleu)
        self.l.hide_render = bool(bleu < .01)
        self.v.outputs[0].default_value = float(feu)


class Lueur:
    """L'air qui bleuit, sans la boule."""

    def __init__(self, r):
        b = Boule(r / 3.4, 3.4, 16)
        bpy.data.objects.remove(b.o), bpy.data.objects.remove(b.l)
        self.a, self.g = b.a, b.g

    def pose(self, p, force):
        self.a.location, self.a.hide_render = p, bool(force < .01)
        self.g.outputs[0].default_value = float(force)


class Lampe:
    """Lampe de bureau articulée orange, le témoin : elle regarde. pose(pied, tête, cible, allumee)."""

    def __init__(self, k=1.0, coul=ORANGE, force=260, cone=True):
        self.k, self.force = k, force
        m, no, cr = peinture("lampe_o", coul, .25), uni("lampe_n", (.02, .022, .026), .4), metal("lampe_c", (.85, .84, .80), .18)
        q = lambda P: [(a * k, b * k) for a, b in P]
        self.pied = famille("pied_l", [revolution(q([(0, 0), (.34, 0), (.36, .03), (.33, .075), (.10, .11), (.06, .17), (0, .17)]), m, cotes=56), sphere((0, 0, .18 * k), .07 * k, cr, s=20)])
        self.l1, self.l2 = .95 * k, .95 * k
        bras = lambda l: famille("bras_l", [tube([(s * .035 * k, 0, 0), (s * .035 * k, 0, l)], .018 * k, m, cotes=10) for s in (-1, 1)] + [tube([(.05 * k * math.cos(a), .05 * k * math.sin(a), l * (.14 + .24 * a / 50)) for a in np.linspace(0, 50, 160)], .009 * k, cr, cotes=5), tube([(0, 0, 0), (0, 0, l)], .008 * k, cr, cotes=6)])
        self.b1, self.b2 = bras(self.l1), bras(self.l2)
        self.co = sphere((0, 0, 0), .065 * k, cr, s=20)
        ex, inn = m, uni("abat_i", (1, .88, .62), .35, emission=.0)
        self.am = Mat("ampoule")
        self.av = self.am.n("Value", sortie=None)
        self.am.fin(self.am.n("Emission", (1, .78, .42), self.av.outputs[0]))
        L = [revolution(q([(.0, .12), (.075, .12), (.09, .05), (.13, .0), (.20, -.10), (.34, -.34), (.355, -.36)]), ex, cotes=56), revolution(q([(.345, -.355), (.33, -.335), (.19, -.10), (.11, -.02), (0, -.01)]), inn, cotes=56), sphere((0, 0, -.19 * k), .115 * k, self.am.m, s=28), rond(.35 * k, .012 * k, cr, n=56)]
        L[-1].location = (0, 0, -.357 * k)
        self.tete = famille("tete_l", L)                                       # regarde vers −z
        d = bpy.data.lights.new("spot_l", "SPOT")
        d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = (1, .80, .52), math.radians(84), .6, .09 * k
        self.s = lier(bpy.data.objects.new("spot_l", d))
        self.cone = None
        if cone:
            g = Mat("faisceau")
            z = g.n("SeparateXYZ", g.n("TexCoord", sortie=3), sortie=2)
            f = g.math("POWER", g.math("SUBTRACT", 1.0, g.n("LayerWeight", .5, sortie=1)), 2.0)
            self.cv = g.n("Value", sortie=None)
            g.fin(g.n("AddShader", g.n("BsdfTransparent"), g.n("Emission", (1, .62, .28), g.math("MULTIPLY", g.math("MULTIPLY", f, g.plage(z, -2.6 * k, -.3 * k)), self.cv.outputs[0]))))
            self.cone = revolution(q([(.33, -.36), (1.75, -2.6)]), g.m, cotes=56)
            self.cone.visible_shadow = False
            self.cone.parent = self.tete

    def pose(self, pied, tete, cible, allume=1.0, coude=(0, .4, 1)):
        pied, tete, cible = V(*pied), V(*tete), V(*cible)
        a = pied + V(0, 0, .18 * self.k)
        c, b = _coude3(a, tete, self.l1, self.l2, coude)
        self.pied.location = pied
        entre(self.b1, a, c), entre(self.b2, c, b)
        self.co.location = c
        R = Vector(cible - b).to_track_quat("-Z", "Y")
        self.tete.matrix_world = Matrix.Translation(Vector(b)) @ R.to_matrix().to_4x4()
        u = (cible - b) / np.linalg.norm(cible - b)
        self.s.location = b + u * .34 * self.k
        self.s.rotation_mode, self.s.rotation_quaternion = "QUATERNION", R
        self.s.data.energy = self.force * allume
        self.s.hide_render = bool(allume < .01)
        self.av.outputs[0].default_value = .25 + 9 * allume
        if self.cone:
            self.cv.outputs[0].default_value = .16 * allume
            self.cone.hide_render = bool(allume < .01)
        return b


def _coude3(a, b, l1, l2, vers):
    from perso import _coude
    return _coude(a, b, l1, l2, vers)


def savant(nom="sav", cheveux=(.05, .025, .012), peau_=(.80, .47, .30), cravate=(.75, .03, .03), pant=(.05, .045, .06), binocles=False, blouse=(.93, .94, .95), noeud=False):
    """Chercheur anonyme : blouse blanche, cravate."""
    b = Bonhomme(nom, blouse, "aventurier", peau=peau_, cheveux=cheveux, rug=.7)
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    b.L["ceinture"].hide_render = True
    ma = uni(nom + "_pant", pant, .7)
    for q in ("cuisseg", "cuissed", "tibiag", "tibiad"):
        b.L[q].data.materials[0] = ma
    bl, no = b.mats["habit"], uni(nom + "_bout", (.05, .05, .06), .4)
    a = np.linspace(.20, 2 * np.pi - .20, 61) + np.pi / 2                       # pan de la blouse, ouvert devant
    z = np.linspace(.10, -.19, 9)
    A, Z = np.meshgrid(a, z)
    f = (.10 - Z) / .29
    R = 1 + .24 * f + .035 * f * np.sin(A * 7)
    o = maillage("pan", np.stack([.139 * R * np.cos(A), .122 * R * np.sin(A), Z], -1).reshape(-1, 3), grille(61, 9), bl)
    s = o.modifiers.new("e", "SOLIDIFY")
    s.thickness = .010
    L = [o, boite((0, .117, .115), (.006, .01, .20), no)]
    for s in (-1, 1):                                                          # revers, poche
        q = boite((s * .035, .113, .235), (.030, .014, .11), bl, biseau=.005)
        q.rotation_euler = (-.25, s * .42, 0)
        L += [q, boite((s * .083, .108, .04), (.05, .012, .05), bl, biseau=.004)]
    for zz in (.16, .10, .04):
        q = sphere((.016, .125, zz), .008, no, s=10)
        L.append(q)
    mc = uni(nom + "_crav", cravate, .5)
    if noeud:
        for s in (-1, 1):
            q = sphere((s * .026, .105, .275), .026, mc, s=14)
            q.scale = (1.1, .6, .75)
            L.append(q)
    else:
        L.append(fuseau([(0, .098, .285), (0, .124, .225), (0, .130, .17)], [.012, .020, .010], [.008, .008, .008], mc, haut=(0, 1, 0)))
    for o in L:
        o.parent = b.racine
    b.plus = L
    if binocles:
        cr = uni(nom + "_bino", (.03, .02, .015), .3)
        for s in (-1, 1):
            o = rond(.047, .006, cr, n=32, cotes=8)
            o.rotation_euler, o.location, o.parent = (math.pi / 2, 0, 0), (s * .056, .152, .168), b.tete
            b.plus.append(o)
        o = tube([(-.012, .154, .17), (0, .158, .175), (.012, .154, .17)], .005, cr, cotes=6)
        o.parent = b.tete
        b.plus.append(o)
    return b


def montre(b, vu):
    """Fait disparaître un chercheur tout entier (ou le rend)."""
    b.cache(not vu)
    for o in b.plus:
        o.hide_render = not vu
    for q in ("lunettes", "verreg", "verred", "ceinture"):
        b.L[q].hide_render = True


def blouse_pendue(coul=(.90, .92, .95), g=1):
    """Blouse vide sur sa patère (origine : le crochet), 1,15 de haut."""
    m = Mat("toile")
    p = pos(m, 1, True)
    m.fin(m.principe(m.melange(m.plage(m.bruit(p, 3, 4), .35, .7), coul, tuple(x * .82 for x in coul)), .85, normale=relief_(m, m.bruit(p, 70, 2), .10, .01), spec=.2))
    n, k = 97, 40
    a, u = np.meshgrid(np.linspace(0, 2 * np.pi, n), np.linspace(0, 1, k))
    lx = np.interp(u, [0, .06, .14, .45, 1], [.03, .13, .225, .23, .30])
    ly = np.interp(u, [0, .06, .2, 1], [.03, .055, .075, .12])
    pl = 1 + .11 * u ** 1.2 * np.sin(a * 9 + 3 * u + g) + .05 * u * np.sin(a * 17 + g)
    Z = -.02 - 1.12 * u - .015 * np.sin(a * 5 + g) * u
    L = [maillage("blouse", np.stack([lx * pl * np.cos(a), ly * pl * np.sin(a), Z], -1).reshape(-1, 3), grille(n, k), m.m)]
    for s in (-1, 1):
        L.append(fuseau([(s * .19, 0, -.16), (s * .285, -.01, -.36), (s * .30, -.03, -.58), (s * .285, -.05, -.76)], [.062, .070, .068, .072], [.062, .066, .062, .060], m.m, haut=(0, 1, 0), ouvert=True))
        q = boite((s * .055, -.085, -.17), (.055, .02, .20), m.m, biseau=.008)
        q.rotation_euler = (.16, s * .36, 0)
        L += [q, boite((s * .15, -.115, -.62), (.12, .03, .13), m.m, biseau=.008)]
    no = uni("bouton_b", (.06, .06, .07), .4)
    for z in (-.36, -.50, -.64, -.78):
        L.append(sphere((.02, -.088 - .035 * (-z - .3), z), .012, no, s=10))
    return famille("blouse", L)


def patere(p, n=2, pas=.9):
    bo, la = bois("planche_p", (.42, .20, .08), (.22, .09, .03), 1.2), metal("laiton", (.85, .58, .22), .25)
    x, y, z = p
    boite((x, y, z), (pas * n + .1, .07, .22), bo, biseau=.02)
    for i in range(n):
        q = x + (i - (n - 1) / 2) * pas
        tube([(q, y - .03, z), (q, y - .17, z - .02), (q, y - .22, z + .05)], .022, la, cotes=10)
        sphere((q, y - .22, z + .06), .038, la, s=16)


def main_(peau_=(.80, .47, .30), manche=(.93, .94, .95), plis=(.5, .8, .6), pouce=.4, cote=1, doigts=.62, long=2.2):
    """Grande main de jouet : paume à l'origine tournée vers −z, doigts vers +y, pouce vers x·cote. plis : flexion des trois phalanges (rad)."""
    mp, mc, mb = uni("peau_m", peau_, .5, Subsurface_Weight=.15, Subsurface_Radius=(.05, .02, .01)), uni("manche_m", manche, .8), uni("poignet_m", (.55, .70, .85), .6)
    L = [fuseau([(0, -.34, .02), (0, -.1, .03), (0, .18, .02), (0, .30, .0)], [.22, .31, .33, .27], [.15, .175, .16, .12], mp)]

    def doigt(p, d0, lon, r, pl, lat=0.0):
        P, a, q = [V(*p)], 0.0, V(*p)
        for k, l in enumerate((lon * .42, lon * .33, lon * .28)):
            a += pl[k]
            q = q + l * V(math.sin(lat) * math.cos(a) * 1.0, math.cos(lat) * math.cos(a), -math.sin(a))
            P.append(q)
        return fuseau(P, [r, r * 1.04, r, r * .88], [r, r * 1.02, r * .98, r * .86], mp, haut=(0, 0, 1) if abs(sum(pl)) < 1.2 else (1, 0, 0), cotes=18, n=26)
    for i in range(4):
        x = (-.24 + .16 * i) * -cote
        L.append(doigt((x, .22, .01), 0, doigts * (.88, 1.0, 1.04, .86)[3 - i], .088 - .006 * (i == 0), plis, x * .25))
    th = [(cote * .22, -.14, -.02), (cote * .40, .06, -.08 - .10 * pouce), (cote * (.42 - .12 * pouce), .28, -.16 - .22 * pouce), (cote * (.38 - .22 * pouce), .44, -.20 - .30 * pouce)]
    L.append(fuseau(th, [.10, .105, .095, .08], [.10, .105, .095, .08], mp, cotes=18, n=26))
    L += [fuseau([(0, -.34, .02), (0, -long, .02)], [.19, .20], [.14, .17], mp, n=4), fuseau([(0, -.50, .02), (0, -.66, .02)], [.235, .24], [.19, .20], mb, n=6), fuseau([(0, -.60, .02), (0, -.9, .02), (0, -long, .02)], [.30, .33, .42], [.25, .29, .40], mc, n=12)]
    return L


class MainMobile:
    """Main qui passe d'une pose à l'autre : a = réglages fermés, b = ouverts."""

    def __init__(self, a, b, **k):
        A, B = main_(**a, **k), main_(**b, **k)
        self.A, self.B = [lit_co(o) for o in A], [lit_co(o) for o in B]
        for o in B:
            bpy.data.objects.remove(o)
        self.L, self.e = A, famille("main", A)

    def pose(self, M, k):
        for o, a, b in zip(self.L, self.A, self.B):
            bouge(o, MIX(a, b, k))
        self.e.matrix_world = M


# ------------------------------------------------------------------ le laboratoire
def mur_deux_tons(nom="mur_l", bas=(.010, .13, .14), haut=(.06, .30, .29), z0=.55):
    m = Mat(nom)
    p = pos(m)
    z = m.n("SeparateXYZ", p, sortie=2)
    b, f = m.bruit(p, .7, 6, .6), m.bruit(p, 14, 4, .6)
    c = m.melange(m.plage(z, z0 - .01, z0 + .01), bas, haut)
    c = m.melange(m.math("MULTIPLY", m.plage(b, .42, .75), .45), c, tuple(x * .55 for x in haut))
    return m.fin(m.principe(c, m.plage(z, z0 - .01, z0 + .01, .25, .7), normale=relief_(m, m.math("ADD", f, b), .12, .02)))


def carrelage(nom="carre", a=(.62, .58, .48), b=(.05, .11, .12), ech=1.1):
    m = Mat(nom)
    p = pos(m, ech)
    c = m.n("TexChecker", p, a, b, 1.0)
    u = m.bruit(p, 2, 6, .65)
    return m.fin(m.principe(m.melange(m.math("MULTIPLY", m.plage(u, .45, .75), .4), c, (.12, .10, .08)), m.plage(u, .3, .7, .12, .4), normale=relief_(m, u, .05, .02)))


def cadran(p, r=.45, n=11, rouge=3):
    """Gros cadran à aiguille (sans texte). Renvoie la fonction regle(0..1)."""
    x, y, z = p
    no, cr = uni("cad_n", (.02, .022, .026), .35, Coat_Weight=.4), metal("cad_c", (.78, .76, .70), .2)
    o = revolution([(0, .0), (r * 1.14, .0), (r * 1.16, .05), (r * 1.10, .12), (r * 1.02, .13), (r * 1.0, .08), (0, .08)], no, cotes=64)
    f = revolution([(0, .085), (r * .99, .085)], uni("cad_f", (1, .88, .60), .4, emission=.75), cotes=64)
    a_ = rond(r * 1.06, .022, cr, n=64)
    for q in (o, f, a_):
        q.rotation_euler, q.location = (math.pi / 2, 0, 0), (x, y, z)
    a_.location = (x, y - .12, z)
    A = np.radians(np.linspace(215, -35, n))
    ro = uni("cad_r", (.95, .02, .02), .4, emission=.5)
    for i, a in enumerate(A):
        tube([(x + r * .74 * math.cos(a), y - .095, z + r * .74 * math.sin(a)), (x + r * .90 * math.cos(a), y - .095, z + r * .90 * math.sin(a))], r * .022, no if i < n - rouge else ro, cotes=6)
    q = np.linspace(A[n - rouge], A[-1], 20)
    tube(np.stack([x + r * .93 * np.cos(q), np.full(20, y - .095), z + r * .93 * np.sin(q)], 1), r * .035, ro, cotes=6)
    ai = tube([(-r * .14, 0, 0), (r * .5, 0, 0), (r * .82, 0, 0)], [r * .05, r * .035, r * .008], uni("cad_a", (.03, .03, .035), .4), cotes=8)
    ai.location = (x, y - .115, z)
    sphere((x, y - .115, z), r * .09, cr, s=20)

    def regle(u):
        ai.rotation_euler = (0, -math.radians(215 - 250 * u), 0)
    regle(0)
    return regle


def armoire(x, y, z0=0.0, l=1.7, h=2.6, g=1, coul=(.10, .14, .15)):
    """Baie d'instruments : cadrans, voyants, boutons, grilles."""
    r = np.random.default_rng(g)
    pe, cr, no = peinture(f"baie{g}", coul, .35), metal("vis_b", (.7, .7, .68), .25), uni("noir_b", (.015, .017, .02), .5)
    boite((x, y + .35, z0 + h / 2), (l, .7, h), pe, biseau=.05)
    R = []
    z = z0 + h - .42
    for k in range(3):
        boite((x, y - .02, z), (l * .90, .05, .66), peinture(f"panb{g}{k}", tuple(c * q for c, q in zip(coul, (1.7, 1.6, 1.5))), .4), biseau=.02)
        if k == 0:
            for s in (-1, 1):
                R.append(cadran((x + s * l * .22, y - .05, z), .21, 9))
        elif k == 1:
            for i in range(5):
                c = [(1, .10, .02), (1, .62, .05), (.10, 1, .30), (1, .62, .05), (.10, .7, 1)][(i + g) % 5]
                sphere((x - l * .34 + i * l * .17, y - .06, z + .16), .045, uni(f"voy{g}{i}", c, .2, emission=2.2), s=14)
                o = revolution([(0, .09), (.055, .09), (.07, .0)], no, cotes=20)
                o.rotation_euler, o.location = (math.pi / 2, 0, 0), (x - l * .34 + i * l * .17, y - .04, z - .12)
        else:
            for i in range(6):
                boite((x, y - .05, z - .22 + i * .085), (l * .7, .03, .035), no, biseau=.01)
        for sx in (-1, 1):
            for sz in (-1, 1):
                sphere((x + sx * l * .42, y - .05, z + sz * .27), .018, cr, s=10)
        z -= .74
    return R


def fenetre(x, z, y=3.1, l=1.7, h=2.2, coul=(.16, .22, .85), force=1.1, bas=(1.0, .34, .16)):
    """Fenêtre à croisillons sur un ciel (dégradé) et une mesa."""
    bl = uni("chassis", (.80, .82, .78), .45)
    m = Mat("ciel_f")
    u = m.plage(m.n("SeparateXYZ", pos(m), sortie=2), z - h * .45, z + h * .45)
    m.fin(m.n("Emission", m.rampe(u, (0, bas), (.45, tuple(MIX(a, b, .6) for a, b in zip(bas, coul))), (1, coul)), force))
    boite((x, y + .02, z), (l, .05, h), m.m)
    M = [(-.5, -.5), (-.5, -.22), (-.30, -.20), (-.26, -.02), (-.02, -.02), (.03, -.24), (.22, -.26), (.26, -.14), (.40, -.14), (.43, -.30), (.5, -.30), (.5, -.5)]
    n = len(M)
    maillage("mesa_f", [(x + a * l, y - .02, z + b * h) for a, b in M] + [(x + a * l, y - .02, z - .5 * h) for a, _ in M], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], uni("mesa", (.09, .03, .10), .9), lisse=False)
    for s in (-1, 1):
        boite((x + s * l / 2, y - .05, z), (.10, .16, h + .1), bl, biseau=.015)
        boite((x, y - .05, z + s * h / 2), (l + .1, .16, .10), bl, biseau=.015)
    boite((x, y - .05, z), (.05, .10, h), bl)
    for q in (-.17, .17):
        boite((x, y - .05, z + q * h), (l, .10, .05), bl)
    boite((x, y - .12, z - h / 2 - .08), (l + .35, .32, .08), bl, biseau=.02)


def tableau(x, z, y=3.1, l=3.0, h=1.7, g=4):
    """Tableau noir : croquis à la craie, courbes, aucun texte."""
    r = np.random.default_rng(g)
    boite((x, y - .02, z), (l, .06, h), beton("ardoise", (.035, .075, .065), 2), biseau=.01)
    bo = bois("cadre_t", (.50, .26, .10), (.28, .12, .04), 1.2)
    for s in (-1, 1):
        boite((x + s * l / 2, y - .05, z), (.09, .12, h + .09), bo, biseau=.015)
        boite((x, y - .05, z + s * h / 2), (l + .09, .12, .09), bo, biseau=.015)
    boite((x, y - .14, z - h / 2 - .05), (l * .9, .2, .04), bo)
    cr = uni("craie", (.88, .90, .86), .95, emission=.25)
    jo = uni("craie_j", (1, .70, .15), .95, emission=.25)
    Y = y - .062
    t = lambda P, m=cr, e=.011: tube([(x + a, Y, z + b) for a, b in P], e, m, cotes=5)
    q = np.linspace(0, 6.3, 40)
    t([(-l * .30 + .34 * math.cos(a), .18 + .34 * math.sin(a)) for a in q])
    t([(-l * .30 + .48 * math.cos(a), .18 + .48 * math.sin(a)) for a in q[::1]], jo, .007)
    for a in np.linspace(.3, 6, 7):
        t([(-l * .30 + .55 * math.cos(a), .18 + .55 * math.sin(a)), (-l * .30 + .68 * math.cos(a), .18 + .68 * math.sin(a))], jo, .009)
    t([(.05, .55), (.05, -.35), (l * .42, -.35)])
    e = np.linspace(0, 1, 30)
    t([(.08 + a * (l * .42 - .12), -.32 + .80 * a ** 3) for a in e], jo, .016)
    for k in range(5):                                                         # gribouillis en lignes
        w, x0 = r.uniform(.5, 1.0), -l * .44
        u = np.linspace(0, w, 34)
        t([(x0 + a, -.48 - .0 * k + (k - 2) * 0 - .09 * (k % 3) + .022 * math.sin(a * 46 + k) * r.uniform(.5, 1)) for a in u] if k < 3 else [(.25 + a, .62 - .1 * (k - 3) + .02 * math.sin(a * 50 + k)) for a in u], cr, .007)


def etagere(x, z, y=3.0, l=2.2, g=2):
    r = np.random.default_rng(g)
    boite((x, y - .16, z), (l, .36, .06), bois("planche_e", (.46, .23, .09), (.26, .11, .04), 1.3), biseau=.01)
    q = x - l / 2 + .18
    C = [(1, .30, .03), (.85, .70, .12), (.05, .40, .55), (.70, .08, .10), (.90, .88, .80), (.10, .35, .16)]
    i = 0
    while q < x + l / 2 - .15:
        c, k = C[r.integers(6)], r.integers(3)
        if k == 0:                                                             # livres
            for j in range(r.integers(2, 5)):
                w, h = r.uniform(.05, .09), r.uniform(.34, .5)
                boite((q, y - .18, z + .03 + h / 2), (w * .92, .26, h), uni(f"liv{g}{i}{j}", C[r.integers(6)], .7), biseau=.008)
                q += w
            q += .10
        elif k == 1:                                                           # bocal
            revolution([(0, 0), (.10, 0), (.115, .03), (.115, .24), (.07, .30), (.07, .35), (0, .35)], uni(f"boc{g}{i}", c, .12, Coat_Weight=.8), cotes=28).location = (q + .1, y - .18, z + .03)
            revolution([(0, .34), (.085, .34), (.085, .40), (0, .40)], uni("bouchon", (.45, .28, .14), .8), cotes=20).location = (q + .1, y - .18, z + .03)
            q += .30
        else:
            boite((q + .13, y - .18, z + .03 + .13), (.26, .26, .26), uni(f"bte{g}{i}", c, .5), biseau=.03)
            q += .36
        i += 1


def labo(nuit=True, expo=.30, tab=True, baie=True, etag=True, fen=True, sol_=True, murk=None):
    """Pièce commune : établi non compris. Sol z = −2, mur du fond y = 3,2."""
    rendu(expo)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.22, .40, .80) if nuit else (.70, .78, .90), .22 if nuit else .50), m.sortie.inputs[0])
    boite((0, 3.3, 2.5), (22, .2, 10), murk or mur_deux_tons())
    boite((0, 3.17, .56), (22, .08, .10), bois("cimaise", (.50, .25, .09), (.28, .12, .04), 1))
    if sol_:
        sol(carrelage(), -2.0, 24)
        boite((0, 3.15, -1.85), (22, .1, .3), uni("plinthe", (.02, .05, .055), .4))
    if fen:
        fenetre(-2.15, 2.25, coul=(.07, .12, .60) if nuit else (.10, .45, 1.0), bas=(1.0, .30, .20) if nuit else (.75, .90, 1.0), force=1.0 if nuit else 1.9)
    if tab:
        tableau(1.15, 2.35)
    R = armoire(3.35, 2.45, -2.0, 1.5, 3.6, 3) if baie else []
    if etag:
        etagere(-4.4, 1.5)
    for i, z in enumerate((4.35, 4.55)):                                       # tuyaux au plafond
        tube([(-9, 2.9 - .2 * i, z), (9, 2.9 - .2 * i, z)], .07, peinture(f"tuy{i}", ((.55, .12, .03), (.20, .30, .30))[i], .35), cotes=14)
    return R


def etabli(l=7.0, p=2.2, y=.25, ep=.16):
    """Dessus à z = 0."""
    b = bois("etabli", (.60, .32, .13), (.34, .15, .05), .7)
    boite((0, y, -ep / 2), (l, p, ep), b, biseau=.03)
    f = bois("etabli_f", (.45, .22, .08), (.24, .10, .035), .7)
    boite((0, y - p / 2 + .12, -.42), (l * .96, .10, .50), f, biseau=.02)
    for i in (-1, 1):
        for k in (-1, 1):
            boite((i * l * .44, y + k * p * .40, -1.1), (.24, .24, 1.9), f, biseau=.02)
    la = metal("laiton", (.85, .58, .22), .25)
    for i in range(3):
        o = boite((-l * .30 + i * l * .30, y - p / 2 + .05, -.42), (l * .25, .06, .36), bois("tiroir_e", (.55, .29, .11), (.31, .14, .05), .7), biseau=.02)
        sphere((-l * .30 + i * l * .30, y - p / 2 - .03, -.42), .045, la, s=16)


def socle(p=(0, 0, 0), r=.30, h=.16):
    """Simple support rond pour que la boule ne roule pas."""
    o = revolution([(0, 0), (r * .95, 0), (r * 1.0, .03), (r * .72, h * .55), (r * .62, h), (r * .50, h), (0, h * .7)], metal("socle", (.60, .42, .18), .3), cotes=56)
    o.location = p
    return h + r * math.sqrt(1 - .55 ** 2) - .01                               # hauteur du centre de la boule au-dessus de p


def bazar(g=1, P=()):
    """Petits objets sur l'établi : crayons, carnet, tasse, pince."""
    L = []
    pa, cr = uni("papier", (.90, .86, .74), .9), uni("crayon_j", (1, .55, .03), .4)
    for k, (x, y, a) in enumerate(P):
        if k % 3 == 0:
            for j in range(3):
                o = boite((0, 0, 0), (.62, .80, .012), pa)
                o.location, o.rotation_euler = (x + .03 * j, y + .02 * j, .008 + .013 * j), (0, 0, a + .09 * j)
            for j in range(5):
                u = np.linspace(-.2, .2 - .05 * (j % 2), 24)
                o = tube([(q, .25 - j * .11, .040 + 0 * q) for q in u + .0], .005, uni("encre", (.05, .08, .25), .8), cotes=4)
                o.location, o.rotation_euler = (x + .06, y + .04, 0), (0, 0, a + .18)
            o = tube([(-.3, 0, 0), (.26, 0, 0), (.33, 0, 0)], [.028, .028, .003], cr, cotes=6)
            o.location, o.rotation_euler = (x + .30, y - .12, .07), (0, 0, a + .9)
        elif k % 3 == 1:
            from arret import tasse
            o = tasse(2.2, (.80, .82, .78))
            o.matrix_world = mat4((x, y, .02), rot(0, 0, math.degrees(a)), 2.0)
        else:
            for j in range(4):
                o = boite((0, 0, 0), (.42, .30, .07 + .02 * (j % 2)), uni(f"cahier{j}", ((.55, .05, .04), (.03, .20, .28), (.75, .45, .05), (.10, .22, .10))[j], .7), biseau=.01)
                o.location, o.rotation_euler = (x, y, .05 + .085 * j), (0, 0, a + .15 * (j % 3))
    return L


FACE = lambda a=0: rot(0, 0, 180 + a)                                          # regarde la caméra (−y)
vers = lambda p, R, K, q: tuple(np.array(R.transposed() @ Vector(V(*q) - V(*p))) / K)      # point du décor → repère du corps


# ------------------------------------------------------------------ 1 : la boule et ses deux chercheurs
def boule(d, e1=.72, e2=1.02):
    labo(True, .55, tab=False, baie=False, etag=False, fen=False)
    etabli(9, 2.6)
    patere((0, 3.1, 3.30), 2, 2.0)
    bl = [blouse_pendue(g=i) for i in (1, 4)]
    for i, o in enumerate(bl):
        o.matrix_world = mat4(((-1.0, 1.0)[i], 2.86, 3.30), rot(0, 0, (-7, 9)[i]), 2.2)
    S = [savant("s1", (.05, .025, .012), cravate=(.78, .03, .03)), savant("s2", (.42, .17, .05), (.86, .56, .40), cravate=(.02, .25, .35), binocles=True, noeud=True)]
    K = 2.5
    r = .78
    B = Boule(r, 2.1)
    z = socle((0, -.30, 0), r * .62, .20) + .17
    L = Lampe(1.45, force=420)
    spots = []
    for i in range(2):
        x = (-1.15, 1.15)[i]
        dd = bpy.data.lights.new("sp", "SPOT")
        dd.color, dd.spot_size, dd.spot_blend, dd.shadow_soft_size = (1, .86, .64), math.radians(58), .5, .15
        o = lier(bpy.data.objects.new("sp", dd))
        o.location = (x * 1.05, -.2, 6.2)
        o.rotation_mode, o.rotation_quaternion = "QUATERNION", Vector((-.02 * x, 1.7, -4.6)).to_track_quat("-Z", "Y")
        spots.append(o)
    panneau((-4.5, -2.5, 3.5), (0, -.3, .9), 2.4, 110, (.30, .55, 1.0), 1.6)
    contre = lampe((0, 2.4, .6), 60, (.12, .38, 1), .5)
    bazar(1, ((-2.5, -.35, .3), (2.5, -.2, .5)))
    c = Camera(32)

    def image(t):
        p1 = math.exp(-((t - .20) / .12) ** 2) + .55 * math.exp(-max(0, t - e1) * 5) * (t > e1) + .8 * math.exp(-max(0, t - e2) * 4) * (t > e2)
        bleu = .08 + 1.3 * p1
        B.pose((0, -.30, z), bleu, t * .25, puiss=130, dl=(0, -.9, 1.5))
        contre.data.energy = 50 + 180 * p1
        L.pose((-2.35, .55, 0), (-1.18 + .05 * math.sin(t * 3), -.75, 2.74 + .08 * SS(t, 0, .4)), (.05, -.45, .9), .9 + .1 * math.sin(t * 50) * (t < .1), (-.6, .5, .6))
        for i, (b, q) in enumerate(zip(S, (e1, e2))):
            vu = t < q + .02
            f = 1.0 if t < q else 0.0
            f *= 1 - .55 * (math.sin(t * 95) > .2) * (q - .14 < t < q)
            spots[i].data.energy = 1700 * f + 34 * SS(t, q + .05, q + .35)
            spots[i].data.color = (1, .86, .64) if t < q else (.38, .60, 1)
            montre(b, vu)
            if vu:
                x = (-1.15, 1.15)[i]
                b.pose((x * .86, .95, .74 + .01 * math.sin(t * 5 + i)), FACE((16, -16)[i]), K, ((-.20, .06, .02), (.13, .20, .12 + .0 * i), (-.075, 0, -.33), (.075, 0, -.33)), bouche=.10, yeux=1.05 + .15 * p1, regard=((.5, -.5)[i], -.9), sourcil=.35, tete=(14, 0, (-6, 6)[i]))
            bl[i].hide_render = vu
            for o in bl[i].children:
                o.hide_render = vu
        u = OUT(min(1, t / d))
        c.pose((.25 - .3 * u, -5.75 + .55 * u, 1.78 - .05 * u), (0, 0, 1.36), focale=33, tremble=.25 + .8 * p1, t=t)
        return dict(boule=(0, -.3, z), g=(-1.1, 1.2, 2), d=(1.1, 1.2, 2))
    return image


# ------------------------------------------------------------------ 6 : à la main, tout près de l'emballement
def main(d, pres=1.55, emb=2.08):
    labo(True, .50, tab=False, baie=False, etag=False, fen=False)
    etabli(8, 2.2)
    tableau(-2.0, 2.6, l=2.4, h=1.6)
    armoire(3.05, 2.3, -2.0, 1.5, 3.8, 3)
    regle = cadran((.42, 2.95, 3.02), .86, 13, 3)
    b = savant("s1")
    K, r = 2.6, .33
    B = Boule(r)
    z = socle((0, -.35, 0), .28) 
    L = Lampe(1.15, force=300)
    bazar(2, ((-1.9, -.35, .3), (1.75, -.45, .4), (1.9, .5, .1)))
    panneau((3.5, -4.5, 4), (0, .2, 1.1), 3, 190, (.75, .85, 1))
    lampe((-2.6, 2.3, 2.6), 90, (.15, .55, 1), .5)
    c = Camera(34)
    p = V(0, .62, .18)

    def image(t):
        R = FACE(6 * math.sin(t * 1.3))
        ap = SS(t, .05, 1.0)
        em = SS(t, pres - .1, emb + .1)
        trem = .012 * em * math.sin(t * 47)
        w = .62 - .26 * ap
        m = [vers(p, R, K, (s * (w + .03 * math.sin(t * 4 + s)) + trem, -.38 - .05 * math.sin(t * 3 + s), z + .10 + .10 * math.sin(t * 2.6 + 2 * s) * (1 - em))) for s in (1, -1)]
        b.pose(p, R, K, (*m, (-.075, 0, -.33), (.075, 0, -.33)), bouche=.08 + .18 * em, yeux=1.0 + .28 * em, regard=(0, -1 + .3 * em), sourcil=.25 + .55 * em, tete=(20 + 4 * ap, 4 * math.sin(t * 2), 0))
        B.pose((0, -.35, z), .06 + .30 * em + .05 * math.sin(t * 30) * em, t * .2, puiss=45)
        regle(.06 + .50 * SS(t, .1, 1.3) + .25 * em + (.010 + .018 * em) * math.sin(t * 38))
        L.pose((-1.75, .45, 0), (-.95, -.10, 1.72 - .10 * em), (0, -.35, .4), 1, (-.7, .4, .5))
        u = SS(t, 0, d)
        c.pose((.45 - .5 * u, -5.1 + .8 * u, 1.62), (.05, 0, 1.52 + .03 * u), focale=33, tremble=.15 + .5 * em, t=t)
        return dict(cadran=(.42, 2.9, 3.02), boule=(0, -.35, z), rouge=(1.1, 2.9, 2.75))
    return image


# ------------------------------------------------------------------ 7 : la brique
def brique(d, lache=1.06, choc=1.70, stop=2.28):
    labo(True, .50, tab=True, baie=False, etag=False)
    etabli(8, 2.4)
    b = savant("s1")
    K, r = 2.6, .36
    B = Boule(r)
    z = socle((0, -.40, 0), .30)
    L = Lampe(1.15, force=300)
    mb = metal("brique", (.40, .34, .30), .38, .2, .4)
    br = boite((0, 0, 0), (.62, .34, .30), mb, biseau=.03)
    tas = [boite((1.55 + .1 * i, .25, .15 + .30 * (i > 1)), (.62, .34, .30), mb, biseau=.03) for i in range(0, 1)]
    for i, (x, y, zz, a) in enumerate(((1.55, .10, .15, .1), (1.95, -.45, .15, .8), (1.62, .02, .45, .35), (-1.55, -.55, .15, -.3))):
        o = boite((0, 0, 0), (.62, .34, .30), mb, biseau=.03)
        o.location, o.rotation_euler = (x, y, zz), (0, 0, a)
    tas[0].hide_render = True
    bazar(3, ((-2.3, .1, .3),))
    panneau((3.5, -4.5, 4), (0, .2, 1.1), 3, 170, (.75, .85, 1))
    lampe((-2.6, 2.3, 2.6), 90, (.15, .55, 1), .5)
    E = Points("etinc", 160, brille("etinc", (.35, .65, 1.0), 7))
    rg = np.random.default_rng(5)
    dv = rg.normal(0, 1, (160, 3))
    dv /= np.linalg.norm(dv, axis=1)[:, None]
    kv = rg.random((160, 2))
    c = Camera(34)
    p = V(1.02, .55, .24)
    haut = V(.04, -.40, 1.66)
    top = z + r + .15

    def image(t):
        e = t - choc
        bl = 0 if e < 0 else (1.25 * math.exp(-5 * e) + .85) * (1 - .97 * SS(t, stop + .05, stop + .55)) * (1 + .08 * math.sin(t * 60))
        B.pose((0, -.40, z), .05 + bl, 0, puiss=95, dl=(0, -.5, 1.5))
        # la brique : tenue, glisse, tombe (ralenti), rebondit, emportée
        g = max(0, t - lache)
        T = choc - lache
        if t < lache:
            q = haut + V(.25 * (1 - SS(t, 0, .8)), 0, .02 * math.sin(t * 9) + .25 * (1 - SS(t, 0, .8)))
            A = (0, .05 * math.sin(t * 8), .1)
        elif t < choc:
            u = g / T
            q = V(.10 - .06 * u, -.40, MIX(haut[2], top, u * u))
            A = (.5 * u, .75 * u - .12 * u, .1 + .3 * u)
        else:
            k = min(1, e / .38)
            q = V(.04 + .36 * k, -.40 - .30 * k, top + .30 * math.sin(math.pi * min(1, k * 1.0)) * (1 - .3 * k) - .05 * k)
            A = (.5 + .6 * k, .63 + .5 * k, .4)
        prise = SS(t, stop - .20, stop - .02)
        R = FACE(-20)
        rec = (t > choc) * math.exp(-max(0, e) * 3.5) * SS(e, 0, .06)
        if t < lache:
            m = [V(1.45, -.15, .55), q + V(.34, .02, -.02)]
        else:
            w = SS(t, lache, lache + .16)
            bas = SS(t, lache + .12, choc + .02) * (1 - prise)
            m = [V(1.45 + .12 * w, -.15, .55 + .75 * w - .3 * bas), V(.44 + .06 * w, -.35, haut[2] - .02 + .10 * w - .25 * bas)]
        if prise > 0:
            fin_ = SS(t, stop, stop + .50)
            qf = MIX(q, V(.05, -.45, top + .02), prise)
            q = qf + fin_ * V(1.0, .05, .10)
            A = tuple(x * (1 - prise) for x in A)
            m = [MIX(a, q + V(s * .36, 0, .03), prise) for a, s in zip(m, (1, -1))]
        br.location, br.rotation_euler = q, A
        b.pose(p + V(.14 * SS(t, stop, stop + .5), .22 * rec, .05 * rec), R, K, (vers(p, R, K, m[0]), vers(p, R, K, m[1]), (-.075, 0, -.33), (.075, 0, -.33)), bouche=.06 + .75 * (t > lache) * SS(t, lache, lache + .12) * (1 - .5 * prise), yeux=1.0 + .42 * SS(t, lache, lache + .1), regard=(.7, -.7 if t > lache else -.2), sourcil=.1 + .8 * SS(t, lache, lache + .1), tete=(14 - 22 * rec, 0, 0))
        o = np.clip(e / .9, 0, 1)
        E.pose(V(0, -.4, z + r * .7) + dv * (.3 + 2.2 * kv[:, :1] * OUT(o)) * [1, 1, .8] + V(0, 0, .2), (.008 + .016 * kv[:, 1]) * (e > 0) * (1 - o) ** .6)
        L.pose((-1.75, .55, 0), (-1.02, 0, 1.95 + .22 * rec), (0, -.40, .5 + .2 * rec), 1 - .6 * rec * (math.sin(t * 90) > 0), (-.7, .4, .5))
        pose_cam(c, t, (0, (.35, -6.0, 1.9), (.03, 0, 1.45), 33), (lache - .05, (.25, -5.2, 1.7), (.03, 0, 1.42), 33), (choc, (.18, -4.1, 1.25), (.03, -.2, .98), 33), (choc + .10, (.18, -4.1, 1.25), (.03, -.2, .98), 33), (stop + .2, (-.15, -5.3, 1.6), (.12, 0, 1.30), 33), (d, (-.3, -5.5, 1.65), (.16, 0, 1.32), 33), tremble=.15 + (2.0 * math.exp(-5 * e) if e > 0 else 0))
        return dict(boule=(0, -.4, z), brique=tuple(q))
    return image


# ------------------------------------------------------------------ 11 : le tournevis
def tournevis(d, glisse=2.18):
    rendu(.45)
    studio((.008, .07, .10), (.004, .03, .04), (.45, .62, .80), .22, (.02, .26, .28), (.10, 1, .30), 1.6)
    mc = metal("cloche", (.62, .58, .52), .24, .25, .35)
    mp = metal("plaque", (.34, .30, .26), .30, .3, .4)
    # rien qu'un bord de couvercle et un bord de plaque : on ne montre pas l'intérieur
    R0 = 2.3
    a = np.linspace(0, np.pi / 2, 40)
    cl = revolution([(R0 * 1.06, 0), (R0 * 1.08, .07), (R0 * 1.06, .16), (R0 * 1.0, .20)] + [(R0 * .995 * math.cos(x), .20 + R0 * .80 * math.sin(x)) for x in a[1:]], mc, cotes=160)
    bord = revolution([(R0 * 1.06, 0), (0, 0)], mp, cotes=160)
    bord.parent = cl
    boite((0, 0, -1.0), (30, 30, 2.0), bois("etabli", (.58, .30, .12), (.32, .14, .05), .35), biseau=.03)
    pl = revolution([(0, 0), (R0 * 1.30, 0), (R0 * 1.34, .05), (R0 * 1.30, .22), (0, .22)], mp, cotes=160)
    fe = Mat("fente")
    fv = fe.n("Value", sortie=None)
    fe.fin(fe.n("Emission", (.04, .26, 1.0), fv.outputs[0]))
    lu = revolution([(R0 * .98, .225), (R0 * .98, .52)], fe.m, cotes=160)
    lu.visible_shadow = False
    # le tournevis
    ac, ro = metal("acier_t", (.80, .81, .83), .14, .2, .15, axe=0), uni("manche_t", (.90, .05, .015), .18, Coat_Weight=.8)
    la = boite((.16, 0, 0), (.62, .42, .085), ac, biseau=.012)
    co = np.array([(-.15, -.20, -.02), (-.15, .20, -.02), (-.15, .20, .02), (-.15, -.20, .02), (.45, -.17, -.06), (.45, .17, -.06), (.45, .17, .06), (.45, -.17, .06), (.75, -.085, -.085), (.75, .085, -.085), (.75, .085, .085), (.75, -.085, .085)], float)
    F = [(3, 2, 1, 0)] + [(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for k in (0, 4) for i in range(4)]
    bpy.data.objects.remove(la)
    la = maillage("lame", co, F, ac, lisse=False)
    ti = tube([(.70, 0, 0), (2.6, 0, 0)], .095, ac, cotes=28)
    vi = tube([(2.5, 0, 0), (2.56, 0, 0), (2.75, 0, 0), (2.78, 0, 0)], [.14, .19, .19, .15], metal("virole", (.85, .58, .22), .22), cotes=36)
    n = 120
    q, xx = np.meshgrid(np.linspace(0, 2 * np.pi, n), np.linspace(0, 1, 30))
    rr = np.interp(xx, [0, .05, .14, .24, .6, .9, 1], [.16, .27, .30, .36, .40, .34, .02]) * (1 - .07 * (np.cos(q * 8) > .55) * SS(xx, .2, .3) * (1 - SS(xx, .82, .9)))
    ma = maillage("manche", np.stack([2.76 + 1.75 * xx, rr * np.cos(q), rr * np.sin(q)], -1).reshape(-1, 3), grille(n, 30), ro)
    tv = famille("tournevis", [la, ti, vi, ma])
    hm = famille("main", main_(plis=(.75, 1.05, .75), pouce=1.0, cote=-1, long=3.4))
    L = Lampe(2.2, force=900)
    panneau((-3.5, -6, 5.5), (1.5, -2, .8), 3.2, 420, (1, .90, .76), 1.5)
    panneau((6, 2.5, 3.5), (2, -1, .6), 3.0, 300, (.25, .55, 1.0), 1.4)
    Lb = lampe((R0 + .5, -1.5, .6), 0, (.02, .18, 1), .3)
    Lu = Lueur(2.6)
    P = Points("pous", 90, brille("pous", (1, .75, .45), 1.6))
    rg = np.random.default_rng(3)
    pp, pk = rg.uniform(-1, 1, (90, 3)) * [3.0, 2.0, 2.2] + [1.6, -2.6, 2.0], rg.random((90, 3))
    c = Camera(40, pres=.05)
    an = math.radians(-62)                                                    # point du bord où la lame se glisse
    ct = V(R0 * 1.06 * math.cos(an), R0 * 1.06 * math.sin(an), 0)
    dr = V(.90, -.42, .0) / np.linalg.norm(V(.90, -.42, 0))
    ou = .23                                                                  # entrebâillement tenu par la lame (illustration)

    def image(t):
        e = t - glisse
        tr = (1 - SS(t, glisse, glisse + .03)) * (.35 + .65 * SS(t, .9, glisse))
        tb = .010 * tr * math.sin(t * 41) + .006 * tr * math.sin(t * 67)
        pente = math.radians(2.6) * (1 + .22 * tr * math.sin(t * 8.5)) if e < 0 else math.radians(2.6) * max(0, (1 - (e / .07) ** 2)) + math.radians(.35) * abs(math.sin(e * 38)) * math.exp(-e * 11) * (e > .07)
        # le couvercle bascule autour du point opposé à la lame
        ax = Vector((-ct[1], ct[0], 0)).normalized()
        piv = Vector(-ct) + Vector((0, 0, .225))
        cl.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(-pente, 4, ax) @ Matrix.Translation(Vector(ct))
        hb = .225 + 2 * R0 * 1.06 * math.sin(pente)
        ang = math.degrees(math.atan2(dr[1], dr[0]))
        w = 0 if e < 0 else OUT(min(1, e / .22))
        base = ct + V(0, 0, .265 + tb + (hb - .225 - .28) * .0) - dr * .10 + dr * (.95 * w) + V(0, 0, .10 * w + .25 * math.sin(math.pi * min(1, w)))
        Rt = rot(0, 0, ang) @ rot(0, -36 + 60 * tb + 10 * SS(t, glisse - .25, glisse) - 30 * w, 0)
        M = Matrix.Translation(Vector(base)) @ Rt.to_4x4() @ Matrix.Scale(.66, 4)
        tv.matrix_world = M
        hm.matrix_world = M @ Matrix.Translation((3.60, -.05, .66)) @ rot(0, 0, 62 + 3 * math.sin(t * 3)).to_4x4() @ Matrix.Rotation(math.radians(-6), 4, "X") @ Matrix.Diagonal((1.55, 1.55, 1.55, 1))
        f = (.05 + .03 * math.sin(t * 7)) * (e < 0) + (e >= 0) * 22 * (1 - math.exp(-e * 16)) * (1 if e < .4 else 1)
        fv.outputs[0].default_value = f
        Lb.data.energy = 6 * (e < 0) + 1300 * (e >= .05) * (1 - .3 * SS(e, .1, .5))
        Lu.pose(ct * 1.02 + V(0, 0, .25), 1.7 * (e >= .05) * (1 - .25 * SS(e, .1, .5)))
        Lb.location = ct * 1.18 + V(0, 0, .5)
        L.pose((-2.9, 1.0 + 2.4, .0), (-1.4, .6, 4.3), ct + V(0, 0, .3), 1 - .8 * (e > .05), (-.6, .6, .5))
        P.pose(pp + np.stack([.12 * np.sin(t * (1 + pk[:, 0]) + 6 * pk[:, 1]), 0 * pk[:, 0], .10 * t * (pk[:, 2] - .3)], 1), .010 + .010 * pk[:, 2])
        u = SS(t, 0, glisse)
        c.pose(MIX(V(2.2, -11.5, 2.6), V(2.0, -9.2, 2.0), u), MIX(V(1.55, -2.0, 1.25), V(1.62, -2.2, 1.05), u), focale=40, tremble=.12 + .25 * u + (3.0 * math.exp(-8 * e) if e > 0 else 0), t=t)
        return dict(lame=tuple(ct + V(0, 0, .3)))
    return image


# ------------------------------------------------------------------ explosions de jouet
class Champignon:
    """Nuage en champignon fait de boules mates. pose(p, u, k) : u = 0..1 de sa croissance."""

    def __init__(self, n=900, clair=(.97, .80, .66), ombre=(.50, .20, .16), g=2, feu=1.0):
        m = Mat("champi")
        ch = m.attr("chaud")
        b = m.bruit(pos(m), 2.2, 4, .6)
        c = m.melange(m.attr("bas"), clair, ombre)
        c = m.melange(m.math("MULTIPLY", m.plage(b, .4, .7), .25), c, ombre)
        e = m.rampe(ch, (0, (.9, .06, .01)), (.5, (1, .30, .03)), (1, (1, .78, .30)))
        m.fin(m.principe(c, .95, normale=relief_(m, b, .5, .08), emission=e, force=m.math("MULTIPLY", m.math("POWER", ch, 1.6), 5.0 * feu), spec=.1))
        self.p = Points("champi", n, m.m)
        r = np.random.default_rng(g)
        self.q = np.where(np.arange(n) < n * .56, 0, np.where(np.arange(n) < n * .84, 1, 2))
        self.a, self.f, self.k = r.uniform(0, 6.283, n), r.uniform(0, 6.283, n), r.random((n, 4))

    def pose(self, p, u, k=1.0, t=0.0):
        u = max(0.0, u)
        q, a, K = self.q, self.a, self.k
        H = 4.2 * OUT(min(1, u)) ** 1.0
        Rc = .35 + 1.25 * OUT(min(1, u))                                       # la tête : un anneau qui roule
        ro = .30 + .62 * u ** .6
        f = self.f + 2.6 * u + .5 * t
        x0 = (Rc + ro * np.cos(f) * (.75 + .3 * K[:, 0])) * (.35 + .65 * np.sqrt(K[:, 1]))
        z0 = H + ro * np.sin(f) * (.8 + .3 * K[:, 0]) + .45 * ro * (1 - K[:, 1])
        h = K[:, 1]                                                            # le pied
        x1 = (.34 + .30 * (1 - h) ** 3 + .10 * np.sin(h * 20 - u * 8)) * (.6 + .5 * K[:, 0]) * (.5 + .5 * u)
        z1 = h * H
        x2 = (.5 + 2.1 * u ** .7) * (.35 + .75 * np.sqrt(K[:, 0]))             # la jupe au sol
        z2 = .10 + .32 * K[:, 1] * u
        X = np.choose(q, [x0, x1, x2])
        Z = np.choose(q, [z0, z1, z2])
        ray = np.choose(q, [.24 + .20 * K[:, 2], .15 + .12 * K[:, 2], .14 + .16 * K[:, 2]]) * (.35 + .65 * min(1, u * 1.6)) * min(1, u * 14)
        ch = np.choose(q, [np.clip(1.25 - 1.15 * u - .55 * np.sin(f) * u, 0, 1), np.clip(1.25 - 1.0 * h - .7 * u, 0, 1), np.clip(.9 - 1.1 * u, 0, 1)])
        bas = np.choose(q, [np.clip(.45 - .5 * np.sin(f), 0, 1), .45 + .3 * (1 - h), .35 + 0 * h])
        self.p.pose(np.stack([X * np.cos(a), X * np.sin(a), Z], 1) * k + V(*p), ray * k, chaud=ch, bas=bas)


# ------------------------------------------------------------------ 2 : elle n'a jamais explosé
def jamais(d, non=.80):
    rendu(.45)
    ciel(sol=(-.4, .8, .22), zenith=(.06, .05, .34), horizon=(1.0, .36, .20), bas=(.35, .18, .14), nuages=.35, ech=.8, force=1.0, halo=1.2, teinte_nuage=(1, .62, .55))
    soleil((.55, .65, -.45), 3.4, (1, .66, .42), .03)
    soleil((-.6, .5, -.25), 1.2, (.45, .45, 1), .4)
    desert("j", y0=-8, mont=9, g=7, br=((.95, .48, .36), 70, .8))
    bo = bois("caisse", (.62, .35, .14), (.36, .17, .06), 1.4)
    for z in range(3):
        boite((0, -.62, .14 + .26 * z), (1.5, .07, .22), bo, biseau=.015)
        boite((0, .62, .14 + .26 * z), (1.5, .07, .22), bo, biseau=.015)
        for s_ in (-1, 1):
            boite((s_ * .72, 0, .14 + .26 * z), (.07, 1.2, .22), bo, biseau=.015)
    for s_ in (-1, 1):
        boite((s_ * .60, -.68, .40), (.13, .05, .78), bo, biseau=.01)
    boite((0, 0, .80), (1.56, 1.36, .07), bo, biseau=.02)
    r = .62
    B = Boule(r, 2.0)
    z = .83 + socle((0, 0, .83), r * .62, .16) + .14
    L = Lampe(1.0, force=160)
    C = Champignon(900)
    fl = lampe((0, 1.2, 1.5), 0, (1, .45, .12), .6)
    F = Fumee(70, (.98, .72, .55), .5, .3, 1.2, g=6)
    c = Camera(32)

    def image(t):
        u = .12 + .88 * OUT(LI(t, -.25, non)) if t < non else max(0, 1 - OUT(LI(t, non + .02, non + .52)))
        C.pose((0, 1.9, .05), u, 1.35, t)
        fl.data.energy = 1700 * max(0, u) * (1.25 - .7 * u)
        fl.location = (0, 1.0, 1.0 + 3.5 * u)
        B.pose((0, 0, z), 0, t * .2)
        k = SS(t, non + .05, non + .45)
        L.pose((-1.55, .1, .0), (-1.12, -.1, 1.72 + .10 * k), MIX(V(0, 2.5, 4.5), V(0, -.1, 1.4), k), 1, (-.7, .2, .6))
        F.eclate((0, 1.7, .4), t - non - .42, 1.5, .2, .6, .55, .8, .4, .4)
        pose_cam(c, t, (0, (.35, -8.6, 1.7), (0, 0, 2.75), 32), (non, (.15, -8.2, 1.7), (0, 0, 2.60), 32), (non + .55, (-.15, -5.6, 1.75), (0, 0, 1.62), 32), (d, (-.3, -5.3, 1.75), (0, 0, 1.58), 32), tremble=.25 + 1.3 * (t < non) * (1 - t / non))
        return dict(boule=(0, 0, z))
    return image


# ------------------------------------------------------------------ 3 : une orange, une boule de bowling
def orange_(r=.5):
    m = Mat("orange")
    p = pos(m, 1 / r, True)
    v = m.n("TexVoronoi", Vector=p, Scale=15.0, sortie=0)
    b = m.bruit(p, 1.2, 4)
    c = m.melange(m.plage(b, .35, .7), (1.0, .27, .006), (1.0, .17, .004))
    o = sphere((0, 0, 0), r, m.fin(m.principe(c, .30, normale=relief_(m, m.plage(v, .0, .30), .35, .02 * r), Coat_Weight=.35, Coat_Roughness=.25, Subsurface_Weight=.1, Subsurface_Radius=(.1, .03, .01))), s=72)
    ve = uni("feuille_o", (.05, .30, .03), .4, Coat_Weight=.3)
    q = [revolution([(0, r * .975), (r * .10, r * .99), (r * .07, r * 1.03), (0, r * 1.03)], ve, cotes=10)]
    u, w = np.meshgrid(np.linspace(0, 1, 14), np.linspace(-1, 1, 7))
    q.append(maillage("feuille", np.stack([r * 1.0 * u, r * .26 * w * np.sin(np.pi * u ** .8), r * (1.02 + .30 * u - .30 * u * u + .10 * np.abs(w) * np.sin(np.pi * u))], -1).reshape(-1, 3), grille(14, 7), ve))
    return famille("orange", [o] + q)


def orange(d, arr=1.25):
    labo(True, .62, tab=False, baie=False, etag=False, fen=False, sol_=False, murk=mur_deux_tons("mur_o", (.16, .030, .05), (.48, .10, .09), .55))
    etabli(9, 2.6)
    etagere(-.2, 2.35, l=5.2, g=8)
    r = .56
    B = Boule(r, 2.0)
    zc = socle((-.60, -.45, 0), r * .5, .05) + .0
    z = r + .03
    O = orange_(r * 1.0)
    L = Lampe(1.35, force=330)
    panneau((3.5, -4.5, 3.5), (0, -.3, .5), 2.4, 210, (1, .90, .78), 1.6)
    panneau((-4, 1.4, 2.4), (0, -.3, .6), 2.0, 150, (.30, .55, 1), 1.5)
    c = Camera(36)

    def image(t):
        B.pose((-.60, -.45, z), 0, t * .22)
        u = LI(t, .05, arr)
        x = 3.0 - 2.42 * (1 - (1 - u) ** 2.0)
        e = max(0, t - arr)
        x += .07 * math.exp(-e * 6) * math.sin(e * 14) * (e > 0)
        O.matrix_world = mat4((x, -.45, r), rot(0, math.degrees((x - .58) / r) - 8, 0) @ rot(0, 0, 0))
        k = SS(t, .55, arr)
        L.pose((-2.15, .75, 0), (-1.0 + .55 * k, .35, 2.15), MIX(V(-.6, -.45, .55), V(.55, -.45, .55), .55 * k), 1, (-.6, .5, .5))
        g = SS(t, 0, arr)
        c.pose((MIX(-.75, .10, g), -4.1 - .55 * g, 1.25 + .15 * g), (MIX(-.52, .0, g), -.4, .72 + .10 * g), focale=34, tremble=.15, t=t)
        return dict(boule=(-.60, -.45, 2 * r), orange=(x, -.45, 2 * r), a=(-.60 - r, -.9, z), b=(-.60 + r, -.9, z))
    return image


def bowling(d, pose_=.50):
    labo(True, .62, tab=False, baie=False, etag=False, fen=False, sol_=False, murk=mur_deux_tons("mur_w", (.20, .075, .006), (.72, .34, .035), .55))
    etabli(9, 2.6)
    la, no = metal("laiton_b", (.88, .58, .20), .2, 0, .25), uni("fonte_b", (.02, .07, .08), .35, Coat_Weight=.5)
    revolution([(0, 0), (.62, 0), (.64, .05), (.55, .10), (.14, .18), (.09, .34), (.075, 1.55), (.13, 1.62), (.05, 1.72), (0, 1.74)], no, cotes=56).location = (0, 0, 0)
    sphere((0, 0, 1.80), .085, la, s=24)
    fl = tube([(-1.30, 0, 0), (-.7, 0, .03), (0, 0, .09), (.7, 0, .03), (1.30, 0, 0)], [.035, .05, .07, .05, .035], la, cotes=16)
    plat = []
    for s_ in (-1, 1):
        q = [revolution([(0, -.02), (.40, .0), (.66, .09), (.69, .10), (.64, .11), (.38, .03), (0, .01)], la, cotes=72)]
        q += [tube([(.66 * math.cos(a), .66 * math.sin(a), .10), (0, 0, 1.02)], .010, la, cotes=6) for a in (.5, 2.6, 4.7)]
        plat.append(famille("plateau", q))
    r = .33
    B = Boule(r, 2.0)
    m = Mat("bowling")
    p = pos(m, 1, True)
    b = m.bruit(p, 1.8, 7, .62, 1.6)
    col = m.rampe(b, (.36, (.10, .003, .05)), (.5, (.62, .010, .10)), (.60, (.16, .01, .30)), (.7, (.95, .25, .30)))
    R = .62
    W = [sphere((0, 0, 0), R, m.fin(m.principe(col, .08, Coat_Weight=1, Coat_Roughness=.03)), s=80)]
    for a, e_ in ((-.17, .10), (.17, .10), (0, -.24)):
        v = V(a, -.84, .55 + e_)
        v = v / np.linalg.norm(v)
        o = revolution([(0, .008), (.075, .008), (.085, 0), (0, -.01)], uni("trou_w", (.004, .002, .004), .6), cotes=28)
        o.matrix_world = Matrix.Translation(Vector(v * R * 1.0)) @ Vector(v).to_track_quat("Z", "Y").to_matrix().to_4x4()
        W.append(o)
    Q = famille("bowling", W)
    panneau((3.5, -4.5, 3.5), (0, 0, 1), 2.4, 230, (1, .92, .8), 1.6)
    panneau((-4, 1.4, 2.6), (0, 0, 1), 2.0, 130, (.35, .6, 1), 1.5)
    L = Lampe(1.2, force=230)
    c = Camera(34)

    def image(t):
        e = t - pose_
        # la boule pèse déjà ; le bowling tombe sur l'autre plateau, le fléau revient à plat et oscille
        a = math.radians(9) if e < 0 else math.radians(9) * math.exp(-4.2 * e) * math.cos(e * 13)
        fl.matrix_world = mat4((0, 0, 1.68), rot(0, -math.degrees(a), 0))
        P = [V(s_ * 1.30 * math.cos(a), 0, 1.68 + s_ * 1.30 * math.sin(a) - 1.02) for s_ in (-1, 1)]
        for o, q in zip(plat, P):
            o.matrix_world = mat4(q)
        B.pose(P[0] + V(0, 0, r + .01), 0, t * .2)
        q = P[1] + V(0, 0, R + .01)
        if e < 0:
            q = q + V(0, 0, 9.5 * e * e * 1.0)
        Q.matrix_world = mat4(q, rot(0, 0, -18 + 14 * min(0, e)))
        L.pose((-2.5, .8, 0), (-1.75, .5, 2.15), (-.9, 0, .8), 1, (-.7, .5, .4))
        u = t / d
        c.pose((.35 - .3 * u, -6.3 + .5 * u, 1.55), (0, 0, 1.12), focale=33, tremble=.15 + 1.1 * math.exp(-6 * abs(e)) * (e > 0), t=t)
        return dict(g=tuple(P[0] + V(0, 0, 2 * r)), d=tuple(P[1] + V(0, 0, 2 * R)))
    return image


# ------------------------------------------------------------------ 4 : la troisième place
def soldat(nom="sol", coul=(.20, .24, .08), casque=False, cheveux=(.30, .14, .05), peau_=(.80, .47, .30)):
    b = Bonhomme(nom, coul, "aventurier", cheveux=cheveux, peau=peau_, rug=.75)
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    b.plus = []
    k = uni(nom + "_cal", coul, .75)
    o = fuseau([(0, -.13, .285), (0, -.02, .315), (0, .11, .295)], [.055, .085, .045], [.035, .05, .035], k)     # calot
    o.parent = b.tete
    b.plus.append(o)
    for s_ in (-1, 1):
        o = boite((s_ * .06, .110, .215), (.065, .016, .06), k, biseau=.005)
        o.parent = b.racine
        b.plus.append(o)
    return b


def bombe_jouet(coul=(.10, .17, .06)):
    """Grosse bombe de jouet, fermée : un œuf et un empennage carré."""
    pe, ja = peinture("bombe", coul, .30), uni("bande_b", (1, .55, .02), .4)
    x = np.linspace(0, 1, 60)
    z = -1.45 + 2.9 * x
    R = 1.10 * np.sqrt(np.clip(1 - np.abs(2 * x - 1) ** 2.5, 0, 1))
    L = [revolution(list(zip(R, z)), pe, cotes=72)]
    for zz in (-.42, .46):
        w = 1.10 * math.sqrt(1 - abs(2 * ((zz + 1.45) / 2.9) - 1) ** 2.5)
        L.append(rond(w + .004, .035, ja, n=72))
        L[-1].location = (0, 0, zz)
    for a in np.linspace(0, 2 * np.pi, 20, endpoint=False):
        L.append(sphere((1.108 * math.cos(a), 1.108 * math.sin(a), 0), .035, metal("rivet", (.7, .6, .4), .3), s=8))
    for s_ in (-1, 1):
        L += [boite((s_ * .62, 0, -1.75), (.05, 1.29, .80), pe, biseau=.01), boite((0, s_ * .62, -1.75), (1.29, .05, .80), pe, biseau=.01)]
    for a in (45, 135):
        o = boite((0, 0, -1.55), (1.72, .05, .9), pe, biseau=.01)
        o.rotation_euler = (0, 0, math.radians(a))
        L.append(o)
    e = famille("bombe", L)
    return e


def chariot(k=1.0):
    """Berceau à roues, arrondi en haut (longueur selon x)."""
    ja, no, cr = peinture("chariot", (.95, .36, .02), .35, .25), uni("pneu_c", (.02, .02, .022), .7), metal("moyeu", (.7, .7, .7), .25)
    L = []
    for x in (-.85, .85):
        a = np.linspace(math.radians(205), math.radians(335), 24)
        L.append(tube(np.stack([np.full(24, x), 1.16 * np.cos(a), 1.62 + 1.16 * np.sin(a)], 1), .07, ja, cotes=12))
        for s_ in (-1, 1):
            L.append(tube([(x, s_ * 1.02, 1.10), (x, s_ * .85, .42)], .06, ja, cotes=10))
            o = revolution([(0, -.10), (.20, -.10), (.28, -.07), (.28, .07), (.20, .10), (0, .10)], no, cotes=32)
            o.rotation_euler, o.location = (math.pi / 2, 0, 0), (x, s_ * .92, .28)
            q = revolution([(0, -.12), (.11, -.12), (.11, .12), (0, .12)], cr, cotes=20)
            q.rotation_euler, q.location = (math.pi / 2, 0, 0), (x, s_ * .92, .28)
            L += [o, q]
        L.append(boite((x, 0, .42), (.14, 1.8, .12), ja, biseau=.02))
    for s_ in (-1, 1):
        L.append(boite((0, s_ * .62, .42), (1.9, .12, .12), ja, biseau=.02))
    return famille("chariot", L)


def caisse(k=1.0, paille=True):
    """Petite caisse ouverte garnie de paille (centre du dessus à z = 0)."""
    bo = bois("caissette", (.72, .44, .18), (.45, .23, .08), 2)
    L = [boite((0, 0, -.62), (1.1, 1.0, .06), bo)]
    for z in (-.50, -.28, -.06):
        for s_ in (-1, 1):
            L += [boite((0, s_ * .50, z), (1.14, .06, .19), bo, biseau=.012), boite((s_ * .54, 0, z), (.06, .96, .19), bo, biseau=.012)]
    for s_ in (-1, 1):
        for q in (-1, 1):
            L.append(boite((s_ * .47, q * .545, -.28), (.10, .04, .66), bo, biseau=.01))
    if paille:
        r = np.random.default_rng(5)
        pm = uni("paille", (.92, .64, .18), .8)
        for i in range(110):
            p = V(r.uniform(-.48, .48), r.uniform(-.43, .43), r.uniform(-.14, .03))
            a, e = r.uniform(0, 6.28), r.uniform(.12, .28)
            dv = V(math.cos(a), math.sin(a), r.uniform(-.25, .4)) * e
            L.append(tube([p - dv, p + V(0, 0, .03), p + dv], .008, pm, cotes=4))
    o = fusion(L, "caisse")
    return o


def hangar(d, arret_t=2.05):
    rendu(.55)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.40, .50, .80), .36), m.sortie.inputs[0])
    sol(beton("dalle", (.34, .33, .32), 1.0, .35), 0, 40)
    to = Mat("tole")
    p = pos(to)
    x = to.n("SeparateXYZ", p, sortie=None).outputs
    on = to.math("SINE", to.math("MULTIPLY", x[0], 16))
    to.fin(to.principe(to.melange(to.plage(to.bruit(p, .5, 6), .35, .7), (.05, .16, .22), (.10, .26, .33)), .45, .3, normale=relief_(to, on, .6, .05)))
    boite((0, 5.2, 4), (40, .2, 9), to.m)
    fr, ja = peinture("poutre", (.55, .10, .04), .45, .2), uni("ligne_j", (1, .58, .02), .6)
    X = (-7.6, -3.8, 0.0)
    for x0 in (-9.5, -5.7, -1.9, 1.9, 5.7):
        boite((x0, 4.9, 4), (.30, .40, 9), fr, biseau=.02)
        for z in np.arange(.5, 8, .8):
            tube([(x0 - .12, 4.66, z), (x0 + .12, 4.66, z + .4)], .03, fr, cotes=6)
    for x0 in X:                                                                # trois places peintes au sol
        for s_ in (-1, 1):
            boite((x0 + s_ * 1.62, 2.6, .006), (.10, 3.6, .012), ja)
        boite((x0, .85, .006), (3.34, .10, .012), ja)
        o = revolution([(.0, .42), (.10, .42), (.16, .30), (.48, .02), (.50, .0)], peinture("abatj", (.02, .22, .24), .35), cotes=40)
        o.location = (x0, 2.3, 5.05)
        sphere((x0, 2.3, 5.08), .17, brille("amp", (1, .80, .5), 14), s=16)
        tube([(x0, 2.3, 5.4), (x0, 2.3, 9)], .02, uni("fil", (.02, .02, .02), .6), cotes=6)
        dd = bpy.data.lights.new("sp", "SPOT")
        dd.color, dd.spot_size, dd.spot_blend, dd.shadow_soft_size, dd.energy = (1, .78, .50), math.radians(74), .5, .2, 1500
        o = lier(bpy.data.objects.new("sp", dd))
        o.location = (x0, 2.0, 4.95)
    for x0 in X:
        e = chariot()
        e.matrix_world = mat4((x0, 2.6, 0), rot(0, 0, 0), 1.0)
    bo_ = bombe_jouet()
    bo_.matrix_world = mat4((X[2], 2.6, 1.66), rot(0, 90, 0) @ rot(0, 0, 90), .98)
    # le soldat pousse la petite caisse sur un diable
    b = soldat()
    K, r = 1.9, .30
    B = Boule(r, 2.0)
    ca = caisse()
    no, cr = uni("pneu_d", (.02, .02, .022), .7), metal("tube_d", (.75, .76, .78), .25)
    D = [boite((0, 0, .44), (1.15, .92, .06), cr, biseau=.01), tube([(-.56, -.36, .44), (-.84, -.36, 1.18), (-.84, .36, 1.18), (-.56, .36, .44)], .032, cr, cotes=10)]
    ro = []
    for xx in (-.40, .40):
        for yy in (-.44, .44):
            o = revolution([(0, -.06), (.14, -.06), (.19, -.04), (.19, .04), (.14, .06), (0, .06)], no, cotes=28)
            ro.append((o, xx, yy))
            D.append(tube([(xx, yy * .9, .19), (xx, yy * .9, .44)], .03, cr, cotes=8))
    D = famille("diable", D)
    panneau((2, -6, 4.5), (0, 0, 1.2), 3, 260, (.70, .82, 1))
    c = Camera(32)

    def image(t):
        u = LI(t, 0, arret_t)
        av = u - .10 * u ** 6
        x = MIX(-8.0, -.25, (1 - (1 - LI(t, -.35, arret_t)) ** 1.7))
        mar = 1 - SS(t, arret_t - .5, arret_t)
        D.matrix_world = mat4((x, -.1, 0))
        for o, xx, yy in ro:
            o.matrix_world = mat4((x + xx, -.1 + yy, .19), rot(90, 0, 0))
        ca.matrix_world = mat4((x, -.1, 1.02), rot(), .86)
        B.pose((x, -.1, 1.20 + .008 * math.sin(t * 40) * mar), 0, .4)
        pb = V(x - 1.42, -.1, .72 + .035 * abs(math.sin(t * 11)) * mar)
        R = rot(0, 0, -90)
        k = .5 + .5 * math.sin(t * 11)
        pi = mele("court1", "court2", k)
        m_ = [vers(pb, R, K, (x - .84, -.1 + s_ * .30, 1.18)) for s_ in (1, -1)]
        dq = mele((((0, 0, 0),) * 2 + ((-.075, 0, -.33), (.075, 0, -.33))), ((0, 0, 0),) * 2 + tuple(tuple(q) for q in pi[2:]), mar)
        g = SS(t, arret_t - .15, arret_t + .25)
        b.pose(pb, R, K, (*m_, dq[2], dq[3]), bouche=.1 + .35 * g, yeux=1 + .25 * g, regard=(0, .3 + .5 * g), sourcil=.1 + .6 * g, tete=(4 - 14 * g, 0, 38 * g))
        c.pose((MIX(x + .3, .15, g) + .2, -8.3 + .5 * g, 2.2), (MIX(x + .25, .0, g), .6, 1.80 + .10 * g), focale=31, tremble=.25, t=t)
        return dict(un=(X[0], 2.6, 1.6), deux=(X[1], 2.6, 1.6), trois=(X[2], 2.0, 3.0), boule=(x, -.1, 1.5))
    return image


# ------------------------------------------------------------------ 5 : la guerre s'arrête, elle reste
def paix(d, stop=.42, demi=.95):
    rendu(.55)
    ciel(sol=(-.5, -.5, .6), zenith=(.02, .20, .66), horizon=(.50, .78, 1.0), bas=(.55, .42, .30), nuages=.42, ech=.9, force=1.15)
    soleil((.50, .60, -.58), 4.6, (1, .92, .78), .02)
    soleil((-.6, .5, -.2), .9, (.55, .72, 1), .4)
    desert("p", y0=-9, mont=8, g=11, br=((.90, .72, .56), 80, .8))
    bo, to, bl = bois("planches", (.72, .36, .16), (.48, .20, .08), .6, axe=2), peinture("tole_t", (.03, .30, .32), .4, .25), uni("blanc_h", (.92, .90, .84), .6)
    # la baraque du laboratoire, porte ouverte
    hx = -2.55
    boite((hx, 2.4, 1.35), (3.0, 2.4, 2.7), bo)
    for i in range(9):
        boite((hx - 1.42 + i * .355, 1.185, 1.35), (.03, .03, 2.7), uni("rainure_h", (.25, .10, .04), .9))
    for s_ in (-1, 1):
        o = boite((hx, 2.4 + s_ * .78, 3.02), (3.5, 1.9, .09), to, biseau=.01)
        o.rotation_euler = (-s_ * .46, 0, 0)
    boite((hx + .45, 1.16, 1.02), (1.10, .08, 2.06), brille("porte_l", (1, .58, .18), 1.5))
    for s_ in (-1, 1):
        boite((hx + .45 + s_ * .60, 1.13, 1.05), (.12, .12, 2.15), bl, biseau=.01)
    boite((hx + .45, 1.13, 2.16), (1.36, .12, .12), bl, biseau=.01)
    boite((hx - .80, 1.15, 1.55), (.72, .06, .72), uni("vitre_h", (.03, .10, .16), .08, .2), biseau=.01)
    for s_ in (-1, 1):
        boite((hx - .80 + s_ * .40, 1.13, 1.55), (.08, .09, .88), bl), boite((hx - .80, 1.13, 1.55 + s_ * .40), (.88, .09, .08), bl)
    boite((hx + .45, .80, .06), (1.3, .6, .12), bo, biseau=.02)
    # le camion qui attendait
    ve, no, cr = peinture("camion", (.16, .20, .06), .4, .15), uni("pneu_k", (.02, .02, .022), .8), metal("phare_k", (.8, .8, .78), .2)
    K_ = [boite((3.3, 2.0, 1.10), (2.6, 1.7, .16), ve, biseau=.02), boite((1.72, 2.0, 1.30), (.9, 1.5, .72), ve, biseau=.08), boite((2.35, 2.0, 1.75), (.66, 1.6, 1.3), ve, biseau=.08), boite((2.02, 2.0, 2.05), (.04, 1.3, .5), uni("pb_k", (.03, .08, .12), .05, .3)), boite((2.35, 1.19, 2.05), (.42, .03, .45), uni("pb_k", (.03, .08, .12), .05, .3))]
    ba = Mat("bache")
    ba.fin(ba.principe((.42, .40, .22), .9))
    a = np.linspace(0, np.pi, 24)
    q, xx = np.meshgrid(a, np.linspace(2.75, 4.6, 12))
    K_.append(maillage("bache", np.stack([xx, 2.0 + .86 * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .5, 1.2 + (1.35 + .03 * np.cos(xx * 14)) * np.abs(np.sin(q)) ** .5], -1).reshape(-1, 3), grille(24, 12), ba.m))
    for s_ in (-1, 1):
        o = revolution([(0, 0), (.14, 0), (.16, .06), (0, .03)], uni("ph_k", (1, .9, .6), .2, emission=2), cotes=20)
        o.rotation_euler, o.location = (0, -math.pi / 2, 0), (1.28, 2.0 + s_ * .5, 1.40)
        K_.append(o)
        for x0 in (1.75, 3.1, 3.95):
            o = revolution([(0, -.14), (.30, -.14), (.42, -.10), (.42, .10), (.30, .14), (0, .14)], no, cotes=36)
            o.rotation_euler, o.location = (math.pi / 2, 0, 0), (x0, 2.0 + s_ * .78, .42)
            j = revolution([(0, -.16), (.18, -.16), (.18, .16), (0, .16)], ve, cotes=20)
            j.rotation_euler, j.location = (math.pi / 2, 0, 0), (x0, 2.0 + s_ * .78, .42)
            K_ += [o, j]
    K = 1.85
    b = soldat("porteur")
    joie = [savant("j1", (.42, .17, .05), blouse=(.93, .94, .95)), soldat("j2", cheveux=(.05, .02, .01), peau_=(.42, .22, .12)), savant("j3", (.03, .02, .015), (.55, .30, .17), blouse=(.85, .24, .10), noeud=True)]
    px = [(.05, 1.9), (.85, 1.35), (-.75, 1.55)]
    r = .25
    B = Boule(r, 2.0)
    ca = caisse()
    n = 260
    Cf = Eclats(n, uni("conf0", (1, .8, .1), .6), forme="bloc", g=3)
    rg = np.random.default_rng(8)
    Cs = [Eclats(70, uni(f"conf{i}", c_, .6, emission=.15), forme="bloc", g=10 + i) for i, c_ in enumerate(((1, .75, .05), (.95, .08, .06), (.05, .55, .75), (.96, .96, .92)))]
    bpy.data.objects.remove(Cf.o)
    Kf = [rg.random((70, 6)) for _ in Cs]
    cal = []
    for i in range(3):
        o = fuseau([(0, -.13, 0), (0, -.02, .03), (0, .11, .01)], [.055, .085, .045], [.035, .05, .035], uni("calot", (.20, .24, .08), .75))
        cal.append(o)
    joie[1].plus[0].hide_render = True
    c = Camera(32)

    def image(t):
        e = max(0, t - .22)
        # le porteur marche vers le camion, s'arrête, fait demi-tour vers la baraque
        x = MIX(-.95, .28, 1 - (1 - LI(t, 0, stop)) ** 2) - 2.3 * SS(t, demi, d + .25) ** 1.0
        y = -.55 + .75 * SS(t, demi + .25, d + .2)
        tr = SS(t, demi - .12, demi + .30)
        cap = MIX(-90, 78, tr)
        mar = 1 - SS(t, stop - .15, stop) + SS(t, demi, demi + .15)
        p = V(x, y, .70 + .035 * abs(math.sin(t * 12)) * mar)
        R = rot(0, 0, cap)
        pi = mele("debout", mele("court1", "court2", .5 + .5 * math.sin(t * 12)), min(1, mar))
        b.pose(p, R, K, ((-.17, .26, .10), (.17, .26, .10), pi[2], pi[3]), bouche=.15 + .5 * (stop < t < demi + .2), yeux=1 + .25 * (stop < t < demi), regard=(.0, .1), sourcil=.3, tete=(0, 0, -30 * SS(t, stop, stop + .15) * (1 - tr)))
        q = p + np.array(R @ Vector((0, .37 * K, .17 * K)))
        ca.matrix_world = mat4(q, R, .56)
        B.pose(q + V(0, 0, .17), 0, math.radians(cap))
        for i, (w, (jx, jy)) in enumerate(zip(joie, px)):
            f = e * 9 + i * 1.7
            sa = .30 * abs(math.sin(f)) * SS(t, .22, .35)
            j = SS(t, .15, .32)
            w.pose((jx, jy, .68 + sa), FACE((8, -12, 20)[i]), K * .95, agite(mele("debout", "victoire", j), t, 2.4, .05 * j), bouche=.2 + .7 * j, yeux=1.05 + .2 * j, regard=(0, .2), sourcil=.5, tete=(-8 * j, 6 * math.sin(f), 0))
            z = 2.2 + 4.4 * e - 3.4 * e * e
            cal[i].matrix_world = mat4((jx + .15 * (i - 1) * e, jy - .1, z), rot(200 * e, 90 * e * i, 40), K * .95)
            cal[i].hide_render = bool(t < .22)
        for E, k in zip(Cs, Kf):
            ch = np.stack([-3.5 + 7.5 * k[:, 0] + .3 * np.sin(t * 3 + 9 * k[:, 3]), -.6 + 3.2 * k[:, 1], 6.3 - 2.0 * k[:, 2] - (1.5 + 1.5 * k[:, 4]) * t - .2], 1)
            E.pose(ch, t * (4 + 6 * k[:, 5]) + 6 * k[:, 3], .085 * (t > -1))
        g = SS(t, demi, d)
        c.pose((.30 - .9 * g, -7.6, 1.75), (.12 - .95 * g, 1, 1.72), focale=31, tremble=.25, t=t)
        return dict(labo=(hx + .45, 1.1, 2.9), boule=tuple(q), porte=(hx + .45, 1.1, 1.2))
    return image


ORDRE = dict(boule=1, jamais=2, orange=3, bowling=(3, 1.95), hangar=4, paix=5, main=6, brique=7, calendrier=(8, 1.15), rallume=9, annee=10, tournevis=(10, 1.70), eclair=12, air=(12, 1.25),
             geste=13, sept=(13, 1.80), neuf=14, machines=15, lagon=16, fonte=17, coeurs=(17, 1.28))

SCENES = dict(boule=boule, jamais=jamais, orange=orange, bowling=bowling, hangar=hangar, paix=paix, main=main, brique=brique, tournevis=tournevis)
