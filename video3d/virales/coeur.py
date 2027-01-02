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
        k = g.math("ADD", g.math("MULTIPLY", g.math("POWER", f, 3.0), .8), g.math("MULTIPLY", g.math("POWER", f, 9.0), 1.6))
        g.fin(g.n("AddShader", g.n("BsdfTransparent"), g.n("Emission", (.035, .22, 1.0), g.math("MULTIPLY", k, self.g.outputs[0]))))
        self.a = sphere((0, 0, 0), r * aura, g.m, s=48)
        self.a.visible_shadow = False
        self.l = lampe((0, 0, 0), 0, (.10, .36, 1.0), r * 1.1)
        self.o.visible_shadow = True

    def pose(self, p, bleu=0.0, tour=0.0, feu=0.0, k=1.0, puiss=60.0, dl=(0, -1.6, .8)):
        self.o.location = self.a.location = p
        self.o.scale = (k, k, k)
        self.o.rotation_euler = (.3, tour, .4)
        self.g.outputs[0].default_value = float(bleu)
        self.a.hide_render = bleu < .01
        self.l.location = V(*p) + V(*dl) * self.r
        self.l.data.energy = float(puiss * bleu)
        self.l.hide_render = bleu < .01
        self.v.outputs[0].default_value = float(feu)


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
        self.s.hide_render = allume < .01
        self.av.outputs[0].default_value = .25 + 9 * allume
        if self.cone:
            self.cv.outputs[0].default_value = .16 * allume
            self.cone.hide_render = allume < .01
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
    if binocles:
        cr = uni(nom + "_bino", (.03, .02, .015), .3)
        for s in (-1, 1):
            o = rond(.047, .006, cr, n=32, cotes=8)
            o.rotation_euler, o.location, o.parent = (math.pi / 2, 0, 0), (s * .056, .152, .168), b.tete
        o = tube([(-.012, .154, .17), (0, .158, .175), (.012, .154, .17)], .005, cr, cotes=6)
        o.parent = b.tete
    return b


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
    labo(True, .30, tab=False, baie=False, etag=False, fen=False)
    etabli(9, 2.6)
    patere((0, 3.1, 2.95), 2, 2.15)
    bl = [blouse_pendue(g=i) for i in (1, 4)]
    for i, o in enumerate(bl):
        o.matrix_world = mat4(((-1.075, 1.075)[i], 2.86, 2.95), rot(0, 0, (-7, 9)[i]), 2.15)
    S = [savant("s1", (.05, .025, .012), cravate=(.78, .03, .03)), savant("s2", (.42, .17, .05), (.86, .56, .40), cravate=(.02, .25, .35), binocles=True, noeud=True)]
    K = 2.5
    r = .78
    B = Boule(r, 2.1)
    z = socle((0, -.30, 0), r * .62, .20) + .17
    L = Lampe(1.5, force=420)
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
        bleu = .10 + 1.1 * p1
        B.pose((0, -.30, z), bleu, t * .25, puiss=130, dl=(0, -.9, 1.5))
        contre.data.energy = 50 + 180 * p1
        L.pose((-2.35, .55, 0), (-1.45 + .06 * math.sin(t * 3), .05, 2.38 + .06 * SS(t, 0, .4)), (0, -.35, .8), .9 + .1 * math.sin(t * 50) * (t < .1), (-.6, .5, .6))
        for i, (b, q) in enumerate(zip(S, (e1, e2))):
            vu = t < q + .02
            f = 1.0 if t < q else 0.0
            f *= 1 - .55 * (math.sin(t * 95) > .2) * (q - .14 < t < q)
            spots[i].data.energy = 1500 * f + 34 * SS(t, q + .05, q + .35)
            spots[i].data.color = (1, .86, .64) if t < q else (.38, .60, 1)
            b.cache(not vu)
            if vu:
                for s in ("lunettes", "verreg", "verred", "ceinture"):
                    b.L[s].hide_render = True
                x = (-1.15, 1.15)[i]
                b.pose((x, 1.15, .36 + .01 * math.sin(t * 5 + i)), FACE((16, -16)[i]), K, ((-.20, .06, .02), (.13, .20, .12 + .0 * i), (-.075, 0, -.33), (.075, 0, -.33)), bouche=.10, yeux=1.05 + .15 * p1, regard=((.5, -.5)[i], -.9), sourcil=.35, tete=(14, 0, (-6, 6)[i]))
            for o in b.racine.children_recursive:
                if "_bino" in o.name or o.name.startswith(("pan", "anneau", "tube")) or o not in b.L.values():
                    o.hide_render = not vu
            bl[i].hide_render = vu
            for o in bl[i].children:
                o.hide_render = vu
        u = OUT(min(1, t / d))
        c.pose((.25 - .3 * u, -7.4 + .55 * u, 1.75 - .05 * u), (0, 0, 1.52), focale=33, tremble=.25 + .8 * p1, t=t)
        return dict(boule=(0, -.3, z), g=(-1.1, 1.2, 2), d=(1.1, 1.2, 2))
    return image


# ------------------------------------------------------------------ 6 : à la main, tout près de l'emballement
def main(d, pres=1.55, emb=2.08):
    labo(True, .32, tab=False, baie=False, etag=False, fen=False)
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
        c.pose((.5 - .55 * u, -6.0 + 1.0 * u, 1.55), (.06, 0, 1.45 + .03 * u), focale=33, tremble=.15 + .5 * em, t=t)
        return dict(cadran=(.42, 2.9, 3.02), boule=(0, -.35, z), rouge=(1.1, 2.9, 2.75))
    return image


# ------------------------------------------------------------------ 7 : la brique
def brique(d, lache=1.06, choc=1.70, stop=2.28):
    labo(True, .30, tab=True, baie=False, etag=False)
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
    p = V(.12, .66, .20)
    haut = V(.10, -.40, 1.62)
    top = z + r + .15

    def image(t):
        e = t - choc
        bl = 0 if e < 0 else (1.25 * math.exp(-5 * e) + .85) * (1 - .97 * SS(t, stop + .05, stop + .55)) * (1 + .08 * math.sin(t * 60))
        B.pose((0, -.40, z), .05 + bl, 0, puiss=95)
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
        R = FACE(-4)
        rec = (t > choc) * math.exp(-max(0, e) * 3.5) * SS(e, 0, .06)
        if t < lache:
            m = [q + V(s * .36, .0, .05) for s in (1, -1)]
        else:
            w = SS(t, lache, lache + .16)
            bas = SS(t, lache + .12, choc + .02) * (1 - prise)
            m = [V(s * (.44 + .22 * w), -.40 + .1 * w, haut[2] + .18 * w - .35 * bas) for s in (1, -1)]
        if prise > 0:
            fin_ = SS(t, stop, stop + .50)
            qf = MIX(q, V(.05, -.45, top + .02), prise)
            q = qf + fin_ * V(1.35, .25, .55)
            A = tuple(x * (1 - prise) for x in A)
            m = [MIX(a, q + V(s * .36, 0, .03), prise) for a, s in zip(m, (1, -1))]
        br.location, br.rotation_euler = q, A
        b.pose(p + V(.30 * SS(t, stop, stop + .5), .22 * rec, .05 * rec), R, K, (vers(p, R, K, m[0]), vers(p, R, K, m[1]), (-.075, 0, -.33), (.075, 0, -.33)), bouche=.06 + .75 * (t > lache) * SS(t, lache, lache + .12) * (1 - .5 * prise), yeux=1.0 + .42 * SS(t, lache, lache + .1), regard=(0, -.7 if t > lache else -.5), sourcil=.1 + .8 * SS(t, lache, lache + .1), tete=(14 - 22 * rec, 0, 0))
        o = np.clip(e / .9, 0, 1)
        E.pose(V(0, -.4, z + r * .7) + dv * (.3 + 2.2 * kv[:, :1] * OUT(o)) * [1, 1, .8] + V(0, 0, .2), (.008 + .016 * kv[:, 1]) * (e > 0) * (1 - o) ** .6)
        L.pose((-1.75, .55, 0), (-1.02, 0, 1.95 + .22 * rec), (0, -.40, .5 + .2 * rec), 1 - .6 * rec * (math.sin(t * 90) > 0), (-.7, .4, .5))
        pose_cam(c, t, (0, (.35, -6.0, 1.9), (.03, 0, 1.45), 33), (lache - .05, (.25, -5.2, 1.7), (.03, 0, 1.42), 33), (choc, (.18, -4.1, 1.25), (.03, -.2, .98), 33), (choc + .10, (.18, -4.1, 1.25), (.03, -.2, .98), 33), (stop + .2, (-.15, -5.3, 1.6), (.12, 0, 1.30), 33), (d, (-.3, -5.5, 1.65), (.16, 0, 1.32), 33), tremble=.15 + (2.0 * math.exp(-5 * e) if e > 0 else 0))
        return dict(boule=(0, -.4, z), brique=tuple(q))
    return image


# ------------------------------------------------------------------ 11 : le tournevis
def tournevis(d, glisse=2.18):
    rendu(.32)
    studio((.02, .13, .15), (.004, .03, .04), (.45, .62, .80), .30, (.10, .42, .42), (.15, 1, .12), 2.2)
    mc = metal("cloche", (.62, .58, .52), .24, .25, .35)
    mp = metal("plaque", (.34, .30, .26), .30, .3, .4)
    # rien qu'un bord de couvercle et un bord de plaque : on ne montre pas l'intérieur
    R0 = 3.1
    a = np.linspace(0, np.pi / 2, 40)
    cl = revolution([(R0 * 1.06, 0), (R0 * 1.08, .07), (R0 * 1.06, .16), (R0 * 1.0, .20)] + [(R0 * .995 * math.cos(x), .20 + R0 * .80 * math.sin(x)) for x in a[1:]], mc, cotes=160)
    bord = revolution([(R0 * 1.06, 0), (0, 0)], mp, cotes=160)
    bord.parent = cl
    boite((0, 0, -1.0), (30, 14, 2.0), bois("etabli", (.58, .30, .12), (.32, .14, .05), .35), biseau=.03)
    pl = revolution([(0, 0), (R0 * 1.30, 0), (R0 * 1.34, .05), (R0 * 1.30, .22), (0, .22)], mp, cotes=160)
    fe = Mat("fente")
    fv = fe.n("Value", sortie=None)
    fe.fin(fe.n("Emission", (.04, .26, 1.0), fv.outputs[0]))
    lu = revolution([(R0 * .98, .225), (R0 * .98, .60)], fe.m, cotes=160)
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
    Lb = lampe((R0 + .5, -1.5, .6), 0, (.08, .32, 1), .3)
    P = Points("pous", 90, brille("pous", (1, .75, .45), 1.6))
    rg = np.random.default_rng(3)
    pp, pk = rg.uniform(-1, 1, (90, 3)) * [3.0, 2.0, 2.2] + [1.6, -2.6, 2.0], rg.random((90, 3))
    c = Camera(40, pres=.05)
    an = math.radians(-62)                                                    # point du bord où la lame se glisse
    ct = V(R0 * 1.06 * math.cos(an), R0 * 1.06 * math.sin(an), 0)
    dr = V(.80, -.52, .0) / np.linalg.norm(V(.80, -.52, 0))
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
        Rt = rot(0, 0, ang) @ rot(0, -14 + 60 * tb + 10 * SS(t, glisse - .25, glisse) - 30 * w, 0)
        M = Matrix.Translation(Vector(base)) @ Rt.to_4x4()
        tv.matrix_world = M
        hm.matrix_world = M @ Matrix.Translation((3.55, .0, .60)) @ (rot(0, 0, 0) @ rot(0, 0, 90 + 4 * math.sin(t * 3)) ).to_4x4() @ Matrix.Rotation(math.radians(-6), 4, "X") @ Matrix.Diagonal((1.55, 1.55, 1.55, 1))
        f = (.35 + .15 * math.sin(t * 7)) * (e < 0) + (e >= 0) * 30 * (1 - math.exp(-e * 16)) * (1 if e < .4 else 1)
        fv.outputs[0].default_value = f
        Lb.data.energy = 6 * (e < 0) + 2600 * (e >= .05) * (1 - .3 * SS(e, .1, .5))
        Lb.location = ct * 1.18 + V(0, 0, .5)
        L.pose((-2.9, 1.0 + 2.4, .0), (-1.4, .6, 4.3), ct + V(0, 0, .3), 1 - .8 * (e > .05), (-.6, .6, .5))
        P.pose(pp + np.stack([.12 * np.sin(t * (1 + pk[:, 0]) + 6 * pk[:, 1]), 0 * pk[:, 0], .10 * t * (pk[:, 2] - .3)], 1), .010 + .010 * pk[:, 2])
        u = SS(t, 0, glisse)
        c.pose(MIX(V(2.4, -10.8, 2.5), V(2.15, -8.6, 1.55), u), MIX(V(1.75, -2.2, 1.05), V(1.85, -2.4, .80), u), focale=40, tremble=.12 + .25 * u + (3.0 * math.exp(-8 * e) if e > 0 else 0), t=t)
        return dict(lame=tuple(ct + V(0, 0, .3)))
    return image


ORDRE = dict(boule=1, jamais=2, orange=3, bowling=(3, 1.95), hangar=4, paix=5, main=6, brique=7, calendrier=(8, 1.15), rallume=9, annee=10, tournevis=(10, 1.70), eclair=12, air=(12, 1.25),
             geste=13, sept=(13, 1.80), neuf=14, machines=15, lagon=16, fonte=17, coeurs=(17, 1.28))

SCENES = dict(boule=boule, main=main, brique=brique, tournevis=tournevis)
