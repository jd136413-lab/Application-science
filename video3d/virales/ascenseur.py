"""L'ascenseur pour l'espace. Jouets, pas à l'échelle, sauf la scène `echelle` (distances vraies, boules grossies)."""
from decor import *

ACIER, BLANC, OR_ = (.50, .52, .56), (.86, .88, .90), (1.0, .62, .14)
HABIT = (.98, .33, .02)


def moi(nom="moi", casque=False):
    b = Bonhomme(nom, HABIT, "astronaute" if casque else "aventurier", cheveux=(.10, .04, .015))
    if not casque:
        for q in ("lunettes", "verreg", "verred"):
            b.L[q].hide_render = True
    return b


def satellite(k=1.0):
    """Corps doré, deux ailes solaires, antenne ; centré, ailes selon x. Renvoie l'objet parent."""
    e = lier(bpy.data.objects.new("sat", None))
    m = Mat("feuille_or")
    p = pos(m, 3.0, True)
    v = m.n("TexVoronoi", Vector=p, Scale=2.2, sortie=0)
    m.fin(m.principe((1.0, .56, .12), .22, 1.0, normale=relief_(m, v, .6, .08)))
    g, n = uni("gris_s", BLANC, .35, Coat_Weight=.4), uni("noir_s", (.02, .025, .035), .4)
    L = [boite((0, 0, 0), (1.5, 1.3, 2.0), m.m, biseau=.06), boite((0, 0, 1.08), (1.7, 1.5, .22), g, biseau=.05), boite((0, 0, -1.08), (1.7, 1.5, .22), g, biseau=.05)]
    s = Mat("solaire")
    q = m = s
    u = q.n("TexCoord", sortie=3)
    br = q.n("TexBrick", u, (.012, .05, .22), (.02, .09, .34), (.55, .62, .70), 1.0, .018, .1, 0.0, .42, .42, props={"offset": 0.0})
    q.fin(q.principe(br, .12, .35, Coat_Weight=1.0))
    for c in (-1, 1):
        L += [tube([(c * .7, 0, 0), (c * 1.3, 0, 0)], .07, g), boite((c * 3.1, 0, 0), (3.5, .05, 1.7), s.m), boite((c * 3.1, 0, .88), (3.6, .09, .08), g), boite((c * 3.1, 0, -.88), (3.6, .09, .08), g), boite((c * 4.88, 0, 0), (.08, .09, 1.8), g), boite((c * 1.34, 0, 0), (.08, .09, 1.8), g)]
    d = revolution([(.02, 0), (.35, .05), (.62, .20), (.78, .42), (.80, .42), (.63, .17), (.35, .01), (.02, -.05)], uni("parabole", BLANC, .3, Coat_Weight=.5), cotes=48)
    d.rotation_euler, d.location = (math.radians(70), 0, math.radians(20)), (.1, -.75, .35)
    L += [d, sphere((0, 0, 1.42), .16, brille("voyant", (1, .12, .05), 5), s=20), tube([(0, 0, 1.15), (0, 0, 1.4)], .03, g)]
    for o in L:
        o.parent = e
    return e


class Cabine:
    """Cabine ouverte vers la caméra (−y) : plancher en z = 0, 3,6 de large, 4,3 de haut, hublot au fond."""

    def __init__(self, boutons=(3, 7), bois_=True):
        e = self.e = lier(bpy.data.objects.new("cabine", None))
        co = uni("coque_c", (.93, .94, .95), .25, Coat_Weight=.6)
        mu = bois("boiserie", (.50, .22, .08), (.30, .12, .04), .7, axe=2) if bois_ else uni("mur_c", (.10, .42, .55), .4)
        la, n = uni("laiton", (1, .60, .16), .2, 1.0), uni("noir_c", (.02, .022, .03), .35)
        W, H, P = 3.6, 4.3, 1.5
        self.L = [boite((0, 0, -.14), (W + .5, 2 * P + .3, .28), co, biseau=.08), boite((0, 0, H + .14), (W + .5, 2 * P + .3, .28), co, biseau=.08),
                  boite((0, 0, .012), (W, 2 * P, .03), bois("moquette", (.55, .03, .04), (.42, .02, .03), .5)),
                  trouee(W, H, 0, 2.55, 1.15, P, mu), trouee(W + .4, H, 0, 2.55, 1.2, P + .12, co)]
        for s in (-1, 1):
            self.L += [boite((s * (W / 2 + .05), 0, H / 2), (.10, 2 * P, H), mu), boite((s * (W / 2 + .17), 0, H / 2), (.14, 2 * P + .2, H), co, biseau=.04),
                       tube([(s * (W / 2 - .12), -P + .15, 1.15), (s * (W / 2 - .12), P - .1, 1.15)], .045, la, cotes=14)]
        r = rond(1.15, .075, la)
        r.rotation_euler, r.location = (math.pi / 2, 0, 0), (0, P - .02, 2.55)
        pl = boite((0, 0, H - .02), (2.2, 1.6, .05), brille("plafonnier", (1, .93, .80), 3.2), biseau=.02)
        self.L += [r, pl]
        self.B = []                                                          # panneau de boutons sur le mur de droite
        nx, nz = boutons
        pa = boite((W / 2 - .02, -.55, 1.75), (.05, .26 * nx + .18, .24 * nz + .2), la, biseau=.02)
        self.L.append(pa)
        for i in range(nx):
            for j in range(nz):
                m = uni(f"bouton{i}_{j}", (.95, .93, .85), .3, emission=.05)
                o = revolution([(0, .06), (.07, .06), (.085, .04), (.085, 0)], m, cotes=24)
                o.rotation_euler, o.location = (0, -math.pi / 2, 0), (W / 2 - .05, -.55 + (i - (nx - 1) / 2) * .26, 1.75 + (j - (nz - 1) / 2) * .24)
                self.B.append((m, j * nx + i))
                self.L.append(o)
        for z in (-.55, H + .55):                                            # bras et galets qui serrent le câble, derrière
            self.L += [boite((0, P + .30, z), (.8, .5, .5), co, biseau=.06)]
        self.lu = lampe((0, -.3, H - .5), 130, (1, .88, .70), .5)
        self.L.append(self.lu)
        for o in self.L:
            o.parent = e

    def allume(self, k):
        """k(numéro) → 0..1"""
        for m, i in self.B:
            q = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
            v = float(k(i))
            q["Emission Color"].default_value, q["Emission Strength"].default_value = (1, .55, .08, 1), .05 + 6 * v
            q["Base Color"].default_value = (*(MIX(V(.95, .93, .85), V(1, .5, .05), v)), 1)


def fil_(z0, z1, r=.07, x=0, y=0, mat=None, n=2):
    return tube([(x, y, z) for z in np.linspace(z0, z1, n)], r, mat or uni("cable", (.03, .032, .04), .3, .6), cotes=14, nom="cable")


def espace_clair(**k):
    rendu(.55)
    c = Cosmos(**{**dict(haut=(.012, .03, .16), bas=(.05, .16, .48), voile=(.22, .08, .46), force=.5), **k})
    soleil((.55, .55, -.55), 4.2, (1, .95, .86), .02)
    soleil((-.7, .5, .15), 1.0, (.45, .65, 1.0), .3)
    return c


# ------------------------------------------------------------------ 1 : on accroche le câble au satellite
def crochet(d, clac=.38):
    espace_clair()
    g = Globe(46)
    s = satellite()
    b = moi(casque=True)
    cr = metal("crochet", (.75, .77, .80), .2, .1, .15)
    h = tube([(.42 * math.cos(a), 0, .42 * math.sin(a)) for a in np.linspace(-2.6, 2.1, 30)], .09, cr, cotes=16)
    hb = fuseau([(0, 0, -.42), (0, 0, -1.0)], .13, .13, uni("rouge_c", (.9, .03, .02), .3, Coat_Weight=.6), haut=(0, 1, 0))
    an = rond(.34, .075, metal("anneau", (.8, .6, .2), .2))
    an.rotation_euler = (0, math.pi / 2, 0)
    ca = fil_(0, 1, .065, n=60)
    ca.visible_shadow = False
    et = Points("etc", 60, brille("etc", (1, .75, .3), 12))
    v = np.random.default_rng(3).normal(0, 1, (60, 3))
    A = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    c = Camera(36)

    def image(t):
        g.pose((0, 14, -58), 38, 12 - 2.2 * t, 0)
        e = t - clac
        ch = .10 * math.exp(-5 * e) * math.sin(e * 24) if e > 0 else 0
        s.matrix_world = Matrix.Translation((0, 0, 3.2 + ch)) @ rot(ch * 30, 8, 18 + 3 * math.sin(t)).to_4x4()
        q = 1 - SS(t, 0, clac) ** 1.5
        ph = V(0, -.1, 1.28) + V(.9, -1.2, -1.5) * q + V(0, 0, ch)
        an.location = (0, -.1, 1.72 + ch)
        h.location = hb.location = ph
        z = np.linspace(0, 1, 60) ** 1.5
        C = (ph + V(0, 0, -1))[None] * (1 - z[:, None]) + z[:, None] * V(0, 11, -13.5) + np.stack([.5 * np.sin(z * 6 + t * 3) * np.sin(z * np.pi) * (.3 + q), 0 * z, 0 * z], 1)
        bouge(ca, (C[:, None] + .065 * np.stack([np.cos(A), np.sin(A), 0 * A], 1)[None]).reshape(-1, 3))
        et.pose(V(0, -.2, 1.5) + v * (1 - math.exp(-4 * max(e, 0))) * 1.1, .022 * max(0, 1 - e / .45) if e > 0 else 0)
        R = rot(-12, 0, -32)
        pb = ph + V(-.95, -.35, -1.9) + V(-.25, 0, .1) * SS(e, .2, 1.2)
        m = ((-.16, .30, .42), (.10, .32, .44), (-.16, -.16, -.27), (.10, -.24, -.24)) if e < .25 else mele(((-.16, .30, .42), (.10, .32, .44), (-.16, -.16, -.27), (.10, -.24, -.24)), ((-.30, .02, .42), (.10, .32, .44), (-.14, -.10, -.3), (.12, -.14, -.28)), SS(e, .25, .6))
        b.pose(pb, R, 2.3, m, tete=(-22, 0, 0))
        pose_cam(c, t, (0, (1.8, -8.6, 1.6), (.1, 0, 1.0), 34), (clac + .25, (1.4, -8.0, 1.3), (0, 0, .9), 34), (d, (3.4, -12.5, 6.4), (0, 1.5, -2.2), 34), tremble=1.0 * math.exp(-5 * e) if e > 0 else 0)
        return dict(sat=(0, 0, 3.2))
    return image


# ------------------------------------------------------------------ 2 : il arrache tout
def campagne(zen=(.03, .24, .70), nu=.5, expo=.35):
    rendu(expo)
    ciel(sol=(-.5, -.5, .6), zenith=zen, horizon=(.35, .68, 1.0), bas=(.20, .32, .12), nuages=nu, ech=.9, force=1.25)
    soleil((.5, .5, -.65), 4.5, (1, .94, .82), .02)
    m = Mat("herbe")
    p = pos(m)
    b, f = m.bruit(p, .12, 5), m.bruit(p, 6, 5, .7)
    co = m.melange(m.plage(b, .35, .65), (.05, .22, .025), (.13, .36, .05))
    sol(m.fin(m.principe(m.melange(m.math("MULTIPLY", f, .5), co, (.03, .13, .015)), .9, normale=relief_(m, f, .5, .12)), brume=((.45, .72, .98), 90, .9)), 0, 400)
    import terre as T
    r = np.random.default_rng(5)
    for k, mo in enumerate((T.arbre(), T.sapin())):
        n = 60
        x, y = r.uniform(-45, 45, n), r.uniform(9, 70, n)
        semis(f"arbres{k}", mo, np.stack([x, y, 0 * x], 1), r.uniform(2.2, 4.2, n), r.uniform(0, 6, n))
        mo.location = (0, 0, -500)


def arrache(d, tend=2.1):
    campagne()
    be, ja = beton("socle", (.62, .60, .56), .8), uni("bande", (.95, .65, .02), .4)
    st = lier(bpy.data.objects.new("station", None))
    L = [boite((0, 0, .15), (5.2, 4.2, .6), be, biseau=.08), boite((0, 0, .50), (5.3, 4.3, .12), ja, biseau=.02)]
    te = revolution([(0, -2.2), (.7, -2.0), (1.5, -1.3), (2.3, -.5), (2.7, 0), (0, 0)], roche("motte", ((.16, .08, .04), (.28, .15, .07), (.07, .035, .02)), 1.4, emission=None), cotes=40)
    L.append(te)
    for o in L:
        o.parent = st
    trou = disque(2.5, uni("trou", (.05, .025, .012), .95), .012)
    C = Cabine()
    C.e.parent = st
    C.e.location = (0, 0, .72)
    s = satellite()
    b = moi()
    ca = fil_(0, 1, .07, n=50)
    A = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    F = Fumee(110, (.50, .38, .26), .8, .2, 1.1, g=3)
    E = Eclats(160, roche("mottes", ((.16, .08, .04), (.28, .15, .07), (.07, .035, .02)), 3), forme="bloc", g=4)
    r = np.random.default_rng(6)
    v, a = r.normal(0, 1, (160, 3)) * [2.6, 2.2, 1] + [1.5, 0, 6], r.random(160)
    c = Camera(34)

    def image(t):
        u = t / tend
        ps = V(-22 + 29 * u, 9, 12.5 + 2 * u) if t < tend else V(7, 9, 14.5) + V(24, 0, 9) * (t - tend) ** 1.3
        s.matrix_world = Matrix.Translation(Vector(ps)) @ rot(20, 0, 10).to_4x4() @ Matrix.Diagonal((1.3, 1.3, 1.3, 1))
        e = t - tend
        k = max(0, e)
        P = V(2.4 * k ** 1.8, .8 * k ** 2, 4.3 * k ** 1.7)
        st.matrix_world = Matrix.Translation(Vector(P)) @ rot(-10 * min(k, 1.2), 26 * min(1.2, k) + 4 * math.sin(k * 9) * min(k * 3, 1), 12 * k).to_4x4()
        h = np.array(st.matrix_world @ Vector((0, 1.8, 5.8)))
        q = np.linspace(0, 1, 50)[:, None]
        mou = max(0, 1 - u) * 9
        Cc = h + (ps - h) * q + V(-1, 0, -.35) * mou * np.sin(q * np.pi) + V(0, 0, -1) * mou * .4 * np.sin(q * np.pi)
        bouge(ca, (Cc[:, None] + .07 * np.stack([np.cos(A), np.sin(A) * .7, np.sin(A) * .7], 1)[None]).reshape(-1, 3))
        # lui : d'abord dans la cabine, puis accroché au plancher, jambes en l'air
        M = st.matrix_world
        if e < .12:
            b.pose((-.3, -.2, .72 + .392 * 2.5), rot(0, 0, 180 - 20), 2.5, ((-.30, .05, .46 + .05 * math.sin(t * 16)), (.21, .02, .02), (-.075, 0, -.33), (.075, 0, -.33)), bouche=.5, yeux=1, tete=(-10, 0, 0), regard=(0, .5))
        else:
            w = SS(e, .12, .45)
            ac = np.array(M @ Vector((-1.6, -1.9, .4)))
            b.pose(MIX(V(-.3, -.2, 1.7), ac + V(-.55, -.2, -1.35), w), rot(30 * math.sin(t * 7), 20 - 35 * w, 180), 2.5, agite(((-.06, .05, .58), (.10, .05, .58), (-.14, -.12, -.27), (.12, .05, -.30)), t, 2.6, .05 * w), bouche=1, yeux=1.4, sourcil=1, tete=(-15, 0, 0))
        F.eclate((0, 0, .4), e, 5, .4, 1.9, .85, 2.2, .5, .4)
        E.pose(np.maximum(v * k + V(0, 0, -9) * k * k * .5 + V(0, 0, .2), [-99, -99, .05]), a * 20 * k, (.10 + .35 * a ** 2) * (e > 0))
        pose_cam(c, t, (0, (-3.0, -13, 2.4), (0, 0, 3.9), 30), (tend, (-2.2, -12.4, 1.6), (.2, 0, 3.7), 30), (d, (1, -14, 2.2), P + V(0, 0, 2.2), 30), tremble=2.6 * math.exp(-3.2 * e) if e > 0 else 0)
        return dict(sat=tuple(ps))
    return image


# ------------------------------------------------------------------ 3 : 36 000 km, il tourne aussi vite que la Terre (vraies distances)
def haut(d, vite_=3.2, fige=4.0):
    espace_clair()
    R = 1.0
    g = Globe(R)
    s1, s2 = satellite(), satellite()
    m = brille("orbite", (.35, .85, 1.0), 1.4, .75)
    o1, o2 = rond(1.10 * R, .010, m, cotes=8), rond(6.61 * R, .022, m, n=200, cotes=8)
    re = uni("repere", (1, .08, .03), .3, emission=.8)
    pi = fuseau([(0, 0, 0), (0, 0, .28)], [.005, .022], [.005, .022], re, haut=(0, 1, 0), n=6)
    bo = sphere((0, 0, 0), .075, re, s=20)
    rayon = brille("rayon", (1, .75, .2), 1.6, .8)
    tr = tube([(0, 0, 0), (1, 0, 0)], .016, rayon)
    c = Camera(34)

    def image(t):
        # la Terre tourne : un tour en 3,2 s ; le satellite bas fait 16 tours par jour, ramené à 5 pour l'œil
        w = 2 * math.pi * t / vite_
        g.pose((0, 0, 0), 90, 0, 0, R=rot(0, 0, math.degrees(w) - 10))
        dirn = V(math.cos(w - 1.35), math.sin(w - 1.35), 0)
        pi.matrix_world = Matrix.Translation(Vector(dirn * R)) @ Vector(dirn).to_track_quat("Z", "Y").to_matrix().to_4x4()
        bo.location = dirn * (R + .30)
        a = w * 5 + 1
        L = V(math.cos(a), math.sin(a), 0) * 1.10 * R
        k = SS(t, .9, 2.0)
        s1.matrix_world = Matrix.Translation(Vector(L)) @ rot(0, 0, math.degrees(a)).to_4x4() @ Matrix.Diagonal((.035 + .03 * k,) * 3 + (1,))
        s2.matrix_world = Matrix.Translation(Vector(dirn * 6.61 * R)) @ rot(0, 0, math.degrees(w - 1.35) + 90).to_4x4() @ Matrix.Diagonal((.27 * BACK(LI(t, 1.3, 1.7)) + 1e-4,) * 3 + (1,))
        o2.scale = (max(1e-3, SS(t, .9, 1.9)),) * 3
        lk = SS(t, fige - .9, fige - .4)
        tr.matrix_world = Matrix.Translation(Vector(dirn * (R + .3))) @ Vector(dirn).to_track_quat("X", "Z").to_matrix().to_4x4() @ Matrix.Diagonal((max(1e-3, 5.2 * lk), 1, 1, 1))
        # la caméra s'éloigne, puis tourne avec la Terre : le satellite a l'air immobile
        f = SS(t, fige - .7, fige)
        h = MIX(4.6, 23.5, SS(t, .5, 2.0))
        ca = -math.pi / 2 + .25
        p1 = V(math.cos(ca) * h * .55, math.sin(ca) * h * .55, h * .84)
        w0 = 2 * math.pi * fige / vite_
        bb = w - 1.35
        mi = V(math.cos(bb), math.sin(bb), 0) * 3.3
        cote = V(math.sin(bb), -math.cos(bb), 0)
        p2, c2 = mi + cote * 11.0 + V(0, 0, 5.0), mi
        if t < fige - .7:
            c.pose(p1, (0, 0, 0), focale=34)
        else:                                                                # l'axe Terre-satellite devient vertical à l'image
            P, Q = MIX(p1, p2, f), MIX(V(0, 0, 0), c2, f)
            c.pose(P, Q, focale=34, roulis=0)
            z = Vector(P - Q).normalized()
            haut_ = Vector(MIX(V(0, 0, 1), dirn, f))
            x = haut_.cross(z).normalized()
            y = z.cross(x)
            c.o.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
        return dict(sat=tuple(dirn * 6.61 * R), terre=(0, 0, 0), bas=tuple(L))
    return image


# ------------------------------------------------------------------ 4 : il déroule le câble d'acier
def bobine(mat, r=1.5, l=2.2):
    """Touret, axe selon x."""
    e = lier(bpy.data.objects.new("bobine", None))
    f = uni("flasque", (.95, .50, .03), .35, Coat_Weight=.5)
    L = []
    for s in (-1, 1):
        o = revolution([(0, -.09), (r, -.09), (r + .05, 0), (r, .09), (0, .09)], f, cotes=64)
        o.rotation_euler, o.location = (0, math.pi / 2, 0), (s * l / 2, 0, 0)
        L.append(o)
        for i in range(6):
            q = revolution([(0, -.11), (.22, -.11), (.22, .11), (0, .11)], uni("creux_b", (.25, .10, .01), .6), cotes=24)
            q.rotation_euler, q.location = (0, math.pi / 2, 0), (s * l / 2, math.cos(i * 1.047) * r * .62, math.sin(i * 1.047) * r * .62)
            L.append(q)
    a = np.linspace(0, 2 * np.pi * 17, 17 * 40)
    L.append(tube(np.stack([(a / a[-1] - .5) * (l - .25), 1.16 * np.cos(a), 1.16 * np.sin(a)], 1), .066, mat, cotes=10))
    c = revolution([(0, -l / 2), (1.1, -l / 2), (1.1, l / 2), (0, l / 2)], mat, cotes=40)
    c.rotation_euler = (0, math.pi / 2, 0)
    L.append(c)
    for o in L:
        o.parent = e
    return e


def deroule(d):
    espace_clair()
    g = Globe(20)
    ac = metal("acier_c", (.62, .64, .68), .22, .3, .2)
    B = bobine(ac)
    bl = uni("pont", (.88, .90, .93), .35, Coat_Weight=.4)
    boite((0, .3, -1.95), (5.6, 3.6, .3), bl, biseau=.08)
    boite((0, .3, -1.78), (5.3, 3.3, .06), uni("pont2", (.18, .22, .30), .6), biseau=.02)
    for s in (-1, 1):
        boite((s * 1.42, 0, -.9), (.22, .7, 2.0), bl, biseau=.05)
    sa = satellite()
    sa.matrix_world = Matrix.Translation((0, 2.6, 2.4)) @ Matrix.Diagonal((1.15, 1.15, 1.15, 1))
    boite((0, 1.9, .2), (1.2, .6, 4.0), bl, biseau=.06)
    T = torons(6, .030, .045, .5, -60, 0, ac, k=6)
    for o in T:
        o.location = (0, -1.2, 0)
    ma = tube([(1.5, 0, 0), (1.95, 0, 0), (1.95, .75, 0), (2.5, .75, 0)], .07, uni("manivelle", (.85, .03, .02), .3, Coat_Weight=.5), cotes=14)
    b = moi(casque=True)
    c = Camera(32)

    def image(t):
        a = -t * 5.5
        g.pose((1.5, 10, -44), 30, 5 - 3 * t, 0)
        B.rotation_euler = (a, 0, 0)
        ma.rotation_euler = (a, 0, 0)
        po = V(2.35, .75 * math.cos(a), .75 * math.sin(a))
        for o in T:
            o.location.z = -(t * 6) % .5 - .5
            o.rotation_euler = (0, 0, 0)
        K = 2.3
        pb = V(2.95, -.55 + .10 * math.cos(a), -1.78 + .392 * K)
        loc = lambda q: tuple((np.array(rot(0, 0, 35).transposed() @ Vector(q - pb)) / K))
        m = loc(po)
        b.pose(pb, rot(0, 0, 35), K, ((m[0] - .03, m[1], m[2]), (m[0] + .05, m[1], m[2]), (-.10, .04, -.33), (.10, -.08, -.33)), tete=(6, 0, 0))
        u = t / d
        pose_cam(c, t, (0, (4.2, -9.2, 2.6), (.5, 0, -.3)), (d, (2.6, -9.6, 4.6), (.4, 0, -2.0)))
        return dict(cable=(0, -1.2, -3.2))
    return image


# ------------------------------------------------------------------ 5 : il casse sous son propre poids
def casse(d, tps=None):
    tps = tps or d - .75
    espace_clair(jour=((.03, .22, .68), (.40, .72, 1.0)), k=.35)
    g = Globe(60)
    ac = metal("acier_t", (.60, .62, .66), .22, .5, .25)
    n = 7
    r, R = .30, .62
    z = np.linspace(-9, 9, 260)
    A = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    haut_, bas_ = [], []
    for i in range(n):
        for L, z_ in ((haut_, z[z >= -.02]), (bas_, z[z <= .02])):
            L.append((tube(np.stack([0 * z_, 0 * z_, z_], 1), r, ac, cotes=16), z_, i))
    et = Points("etin", 260, brille("etin", (1, .62, .2), 12))
    q = np.random.default_rng(3)
    v, k = q.normal(0, 1, (260, 3)), q.random(260)
    rouge = lampe((0, -2.5, 0), 0, (1, .30, .06), .6)
    c = Camera(38)
    TC = [tps * (.45 + .55 * (i / (n - 1)) ** .7) for i in range(n)]                       # les brins claquent l'un après l'autre

    def image(t):
        g.pose((6, 60, -72), 40, 10, 0)
        ten = SS(t, 0, tps)
        for L, s in ((haut_, 1), (bas_, -1)):
            for o, z_, i in L:
                e = t - TC[i]
                a = i / (n - 1) * 2 * np.pi + z_ * (1.15 - .25 * ten)
                ra = (R * (1 - .10 * ten)) * (i < n - 1)
                am = .0
                zz = z_ * 1.0
                dx = np.zeros((len(z_), 3))
                if e > 0:                                                    # le bout libre se recourbe
                    w = np.exp(-np.abs(z_) / 1.5) * OUT(min(1, e / .30))
                    dx[:, 0], dx[:, 1] = np.cos(a) * w * 1.5, np.sin(a) * w * 1.5 * .8 - w * .3
                    zz = z_ + s * w * 1.2
                f = t - tps
                if f > 0:
                    zz = zz + (4.0 * f ** 1.2 if s > 0 else -16 * f ** 1.6)
                C = np.stack([ra * np.cos(a), ra * np.sin(a), zz], 1) + dx
                Tn = np.gradient(C, axis=0)
                Tn /= np.linalg.norm(Tn, axis=1)[:, None] + 1e-9
                U = np.cross(Tn, (0, 1, 0.01))
                U /= np.linalg.norm(U, axis=1)[:, None] + 1e-9
                W = np.cross(Tn, U)
                rr = r * (1 - .25 * ten * np.exp(-z_ ** 2 / 1.2))[:, None, None]
                bouge(o, (C[:, None] + rr * (np.cos(A)[None, :, None] * U[:, None] + np.sin(A)[None, :, None] * W[:, None])).reshape(-1, 3))
        ne = np.array(TC)[np.arange(260) % n]
        ag = t - ne
        P = v * (1 - np.exp(-3 * np.maximum(ag, 0)))[:, None] * 2.2 + V(0, -.4, -2) * np.maximum(ag, 0)[:, None] ** 2
        et.pose(P, (.02 + .03 * k) * (ag > 0) * np.clip(1 - ag / .5, 0, 1))
        rouge.data.energy = 900 * SS(t, .3 * tps, tps) * (1 if t < tps else math.exp(-4 * (t - tps)))
        f = t - tps
        pose_cam(c, t, (0, (2.2, -13.5, 1.2), (0, 0, 0)), (tps, (.8, -9.0, .2), (0, 0, 0)), (d, (.6, -10.5, .8), (0, 0, -.8)), tremble=.35 * ten + (2.6 * math.exp(-4 * f) if f > 0 else 0))
        return dict(c=(1.0, 0, 0))
    return image


# ------------------------------------------------------------------ 6 : le nanotube de carbone
def nano(d):
    rendu(.45)
    studio(haut=(.02, .03, .14), bas=(.01, .05, .14), lueur=(.05, .45, .60), centre=(0, 0, 1), large=1.2, force=.7)
    n, m, a = 12, 46, .62                                                                  # hexagones autour, anneaux
    circ = n * math.sqrt(3) * a
    R = circ / 2 / math.pi
    A = []
    for j in range(m * 2):
        for i in range(n):
            x0 = (i + (j % 2) * .5) * math.sqrt(3) * a
            A += [(x0, j * 1.5 * a), (x0, j * 1.5 * a + a)]
    A = np.array(A)
    P = np.stack([R * np.cos(A[:, 0] / R), R * np.sin(A[:, 0] / R), A[:, 1] - 12], 1)
    from scipy.spatial import cKDTree
    pa = np.array(sorted(cKDTree(P).query_pairs(a * 1.12)))
    at = uni("carbone", (.05, .32, .42), .18, .3, Coat_Weight=1.0)
    Points("atomes", len(P), at).pose(P, .145)
    li = metal("liaison", (.55, .80, .88), .2, 0, .1)
    d_ = P[pa[:, 1]] - P[pa[:, 0]]
    L = np.linalg.norm(d_, axis=1)[:, None]
    d_ /= L
    u = np.cross(d_, [.3, .5, .81])
    u /= np.linalg.norm(u, axis=1)[:, None]
    w = np.cross(d_, u)
    an = np.linspace(0, 2 * np.pi, 9)[:-1]
    ci = np.cos(an)[None, :, None] * u[:, None] + np.sin(an)[None, :, None] * w[:, None]
    co = np.concatenate([P[pa[:, 0]][:, None] + .055 * ci, P[pa[:, 1]][:, None] + .055 * ci], 1)
    f = np.array([(j, (j + 1) % 8, 8 + (j + 1) % 8, 8 + j) for j in range(8)])
    maillage("liaisons", co.reshape(-1, 3), (f[None] + 16 * np.arange(len(pa))[:, None, None]).reshape(-1, 4), li)
    lu = lampe((0, 0, 0), 260, (.35, .95, 1.0), .5)
    l2 = lampe((0, 0, 0), 260, (1, .55, .25), .5)
    soleil((.4, .5, -.7), 2.0, (1, .96, .9))
    ec = Points("electrons", 120, brille("electrons", (1, .82, .35), 9))
    k = np.random.default_rng(2).random((120, 3))
    c = Camera(24)
    zf = (m * 3 * a) - 12

    def image(t):
        x = SS(t, 0, d * .62)
        z = MIX(4, zf + 5.5, LI(t, 0, d * .62) ** 1.25)
        lu.location, l2.location = (0, 0, min(z + 7, zf + 1)), (.8, .4, z - 2.0)
        q = (k[:, 1] + t * .35) % 1
        aa = k[:, 0] * 6.283 + t * .8
        ec.pose(np.stack([(R + .25) * np.cos(aa), (R + .25) * np.sin(aa), -12 + q * (zf + 12)], 1), .05)
        if t < d * .55:                                                      # on file à l'intérieur du tube
            c.pose((.35 * math.sin(t * 2), .35 * math.cos(t * 2), z), (0, 0, z + 5), focale=20, roulis=t * .5)
        else:                                                                # puis on le voit de dehors, tout entier
            e = LI(t, d * .55, d)
            an_ = -1.57 + .9 * e
            c.pose((10.5 * math.cos(an_), 10.5 * math.sin(an_), 9 + 1.5 * e), (0, 0, 9.5), focale=32, roulis=.42)
        return dict(c=(0, 0, 9))
    return image


# ------------------------------------------------------------------ 7 : le câble tire le satellite vers le bas
def tire(d, glisse=1.1):
    espace_clair()
    g = Globe(40)
    s = satellite()
    b = moi(casque=True)
    ca = fil_(-90, 0, .12)
    ca.visible_shadow = False
    co = [tube([(0, 0, 0), (0, 0, 1)], .035, uni("corde", (.9, .8, .6), .7)) for _ in range(1)]
    F = Fumee(70, mat=feu("propulseur", 1.5, 8, ((.05, .25, 1), (.3, .65, 1), (1, 1, 1))), g=2)
    c = Camera(34)

    def image(t):
        u = LI(t, glisse, d)
        z = 3.5 - .12 * math.sin(t * 9) - 9.5 * u ** 1.6
        x = .10 * math.sin(t * 23)
        g.pose((0, 22, -56), 25, 15 - 1.5 * t, 0)
        R = rot(0, 9 * math.sin(t * 2.3) + 16 * u, 14)
        s.matrix_world = Matrix.Translation((x, 0, z)) @ R.to_4x4() @ Matrix.Diagonal((1.25,) * 3 + (1,))
        ca.location = (x, 0, z - 1.3)
        K = 2.4
        # il tire vers le haut, cramponné au sommet
        pb = V(x - .2, -.4, z + 1.45 * 1.25 + .28 + .392 * K)
        bt = .5 + .5 * math.sin(t * 8)
        b.pose(pb, rot(14 + 6 * bt, 0, 180 - 24), K, ((-.10, .24, -.20), (.10, .24, -.20), (-.15, .10, -.30), (.15, .05, -.30)), tete=(24, 6 * math.sin(t * 8), 0))
        q = co[0]
        q.matrix_world = Matrix.Translation(Vector(pb + V(0, -.3, -.5))) @ Matrix.Diagonal((1, 1, -1.1, 1))
        F.jet((x + .5, -.5, z - 1.4), (0, 0, -4), t, .45, .16, .6, 1.0, .12)
        pose_cam(c, t, (0, (3.0, -12.5, 7.6), (0, 0, 3.6)), (glisse, (2.4, -12, 7.0), (0, 0, 3.4)), (d, (1.8, -13, 7.4), (0, 0, -1.6)), tremble=.5 + .8 * u)
        return dict(sat=(x, 0, z))
    return image


# ------------------------------------------------------------------ 8 : le contrepoids
def contre(d):
    espace_clair(haut=(.03, .012, .13), bas=(.16, .06, .34), voile=(.40, .08, .30))
    g = Globe(26)
    s = satellite()
    K_ = uni("cable", (.03, .032, .04), .3, .6)
    fil_(-90, 0, .09, mat=K_)
    haut_ = fil_(0, 1, .09, mat=K_)
    ma = roche("caillou", ((.30, .19, .13), (.50, .36, .25), (.14, .09, .07)), .8, objet=True)
    a = caillou(ma, 7, 3.5, 64)
    a.location = (0, 0, 0)
    a.hide_render = False
    try:
        bpy.context.scene.collection.objects.link(a)
    except RuntimeError:
        pass
    fi = metal("filet", (.85, .55, .15), .25, 0, .1)
    N = []
    for i in range(5):
        o = rond(3.05, .07, fi)
        o.rotation_euler = (math.pi / 2, 0, i * math.pi / 5)
        N.append(o)
    N.append(rond(3.05, .07, fi))
    B = bobine(metal("acier_c", (.10, .10, .12), .3, .3, .2), 1.0, 1.5)
    b = moi(casque=True)
    c = Camera(34)

    def image(t):
        g.pose((0, 10, -46), 25, 15 - 1.5 * t, 0)
        s.matrix_world = Matrix.Translation((0, .5, 0)) @ rot(0, 1.5 * math.sin(t * 3), 12).to_4x4()
        h = MIX(5.2, 30, SS(t, .05, d * .82))
        haut_.scale = (1, 1, h - 2.6)
        M = Matrix.Translation((0, 0, h)) @ rot(4 * math.sin(t * 2), 5 * math.sin(t * 1.6), t * 14).to_4x4()
        a.matrix_world = M
        for i, o in enumerate(N):
            o.matrix_world = M @ (rot(0, 0, 36 * i) @ rot(90, 0, 0)).to_4x4() if i < 5 else M
        B.matrix_world = Matrix.Translation((0, -.9, 1.6)) @ rot(-t * 400, 0, 0).to_4x4() @ Matrix.Diagonal((.7, .7, .7, 1))
        b.pose((-.2, -.6, h + 3.0 + .392 * 2.6), rot(0, 0, 180 - 15), 2.6, agite("victoire", t, 1.2, .03), tete=(0, 0, 8 * math.sin(t * 3)))
        zc = MIX(1.5, h - .5, SS(t, .35, d * .86))
        c.pose((2.6, -15.5 + 1.0 * SS(t, .3, d), zc + 2.6), (0, 0, zc + .6), tremble=.3, t=t)
        return dict(poids=(3.2, 0, h), sat=(0, 0, 0))
    return image


# ------------------------------------------------------------------ 9 : vraies distances, jusqu'à la Lune
def echelle(d):
    """1 unité = 12 742 km. Câble : 96 000 km (7,5). Lune : 384 400 km (30,2)."""
    espace_clair(haut=(.016, .03, .17), bas=(.03, .10, .36))
    g = Globe(.5)
    l = Lune(.136)
    l.o.location = (0, 0, 30.17)
    ca = fil_(.5, 8.0, .03, mat=brille("cable_e", (1, .72, .12), 2.2), n=2)
    poi = sphere((0, 0, 8.0), .1, uni("poids_e", (1, .5, .05), .3, emission=1.0), s=24)
    m = brille("pointille", (.55, .80, 1), .9, .8)
    for i in range(46):
        tube([(0, 0, 8.4 + i * .47), (0, 0, 8.4 + i * .47 + .22)], .018, m, cotes=6)
    G = [rond(r, .012, m, cotes=6) for r in ()]
    c = Camera(34)

    def image(t):
        k = SS(t, .15, d * .72)
        gr = 1 + 2.0 * k                                                     # boules grossies trois fois à la fin, pour qu'on les voie
        g.pose((0, 0, .5 - .5 * gr), 90, 0, 0, k=gr, R=rot(14, 0, -100 + 30 * t))
        l.o.scale = (gr * 1.3,) * 3
        ca.scale = (.35 + 4.6 * k, .35 + 4.6 * k, 1)
        poi.scale = (1 + 2.2 * k,) * 3
        D = MIX(2.6, 33.5, k)
        z = MIX(.5, 14.6, k)
        c.pose((D * .10, -D, z + .5 * (1 - k)), (0, 0, z), focale=34)
        return dict(terre=(0, 0, .5), poids=(0, 0, 8.0), lune=(0, 0, 30.17))
    return image


# ------------------------------------------------------------------ 10 : la fronde
def fronde(d):
    espace_clair(haut=(.01, .05, .16), bas=(.02, .22, .36), voile=(.05, .25, .30))
    R = 2.6
    g = Globe(R)
    b = moi()
    K_ = uni("cable", (.95, .93, .88), .4)
    c1 = tube(np.stack([np.linspace(0, 1, 2), [0, 0], [0, 0]], 1), .05, K_)
    c2 = tube(np.stack([np.linspace(0, 1, 2), [0, 0], [0, 0]], 1), .045, uni("corde_f", (.95, .75, .35), .6))
    bo = sphere((0, 0, 0), .42, uni("boule", (.95, .04, .02), .2, Coat_Weight=1))
    a = caillou(roche("caillou", ((.20, .17, .15), (.36, .31, .27), (.10, .09, .085)), 1.5, objet=True), 7, .75, 48)
    try:
        bpy.context.scene.collection.objects.link(a)
    except RuntimeError:
        pass
    a.hide_render = False
    tr = [tube(np.zeros((40, 3)) + np.linspace(0, 1, 40)[:, None], .03, brille(f"trace{i}", ((1, .5, .2), (.5, .85, 1))[i], 1.3, "op"), cotes=6) for i in range(2)]
    for o in tr:
        o.data.attributes.new("op", "FLOAT", "POINT")
    A = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    c = Camera(34)

    def image(t):
        w = 360 * 1.15 * t
        r_ = math.radians(w)
        g.pose((0, 0, 0), 90, 0, 0, R=rot(0, 0, w))
        K = 2.7
        z = R + .392 * K - .05
        di = V(math.cos(r_), math.sin(r_), 0)
        b.pose((-.14 * di[0], -.14 * di[1], z), rot(0, 0, w - 90) @ rot(-13, 0, 0), K, ((-.05, .30, .26), (.05, .30, .26), (-.11, .12, -.32), (.11, .12, -.32)), bouche=.7, yeux=1.1, tete=(-5, 0, 0))
        P = V(0, 0, z + .26 * K) + di * 3.6 + V(0, 0, -.1)
        h = V(0, 0, z + .24 * K) + di * .75
        D_ = P - h
        c2.matrix_world = Matrix.Translation(Vector(h)) @ Vector(D_).to_track_quat("X", "Z").to_matrix().to_4x4() @ Matrix.Diagonal((np.linalg.norm(D_), 1, 1, 1))
        bo.location = P
        c1.matrix_world = Matrix.Translation(Vector(di * (R - .05))) @ rot(0, 0, w).to_4x4() @ Matrix.Diagonal((2.2, 1, 1, 1))
        a.matrix_world = Matrix.Translation(Vector(di * (R + 2.5))) @ rot(20, 10, w).to_4x4()
        for o, ra, zz in ((tr[0], 3.6, P[2]), (tr[1], R + 2.5, 0)):
            q = r_ - np.linspace(.12, 1.25, 40)
            C = np.stack([ra * np.cos(q), ra * np.sin(q), 0 * q + zz], 1)
            bouge(o, (C[:, None] + np.linspace(.14, .01, 40)[:, None, None] * np.stack([np.cos(q)[:, None] * np.cos(A), np.sin(q)[:, None] * np.cos(A), np.ones((40, 1)) * np.sin(A)], -1)).reshape(-1, 3), op=np.repeat(np.linspace(.55, 0, 40), 6))
        u = t / d
        c.pose((1.5, -19.0 + 1.2 * u, 7.0 - 1.0 * u), (0, 0, 1.9), focale=34)
        return dict(poids=tuple(di * (R + 2.5)), boule=tuple(P))
    return image


# ------------------------------------------------------------------ 11 à 17 : dans la cabine
def dehors(k0=1.0, nua=True):
    """Ce qu'on voit par le hublot et autour de la cabine : la Terre qui descend, le ciel qui noircit."""
    rendu(.30)
    co = Cosmos(haut=(.010, .022, .12), bas=(.03, .11, .36), jour=((.03, .24, .72), (.42, .74, 1.0)), k=k0, force=.6)
    soleil((.35, .75, -.45), 3.6, (1, .95, .86), .02)
    panneau((-4, -8, 6), (0, 0, 2), 4, 420, (1, .96, .9), 1.4)
    g = Globe(70)
    F = Points("nuees", 130, bouffee("nuees", (1, 1, 1), .55, .45, .35)) if nua else None
    k = np.random.default_rng(4).random((130, 4))
    ca = fil_(-60, 60, .10, 0, 1.95)

    def regle(h, v=0.0, t=0.0):
        """h : 0 (sol) à 1 (400 km)."""
        co.regle(SS(h, .12, .55))
        g.pose((0, 45, -72 - 3 - 42 * h ** .6), 38, 10, 0)
        if F:
            z = (k[:, 2] - v) % 1 * 46 - 23
            x = (k[:, 0] - .5) * 42
            y = 5 + 30 * k[:, 1]
            o = (1 - SS(h, .12, .32)) * SS(h, .0, .02)
            F.pose(np.stack([x, y, z], 1), 1.5 + 3.5 * k[:, 3], op=o * np.clip((23 - np.abs(z)) / 6, 0, 1))
    return regle


def monte(d, saute=None):
    saute = saute or d - 1.25
    reg = dehors()
    C = Cabine()
    b = moi()
    c = Camera(36)
    K = 2.55

    def image(t):
        h = .015 + LI(t, .55, saute) ** 1.25
        reg(h, 3.0 * LI(t, .4, saute) ** 1.6, t)
        C.allume(lambda i: 1.0 if i == 20 and t > .25 else 0)
        e = t - saute
        s = 0
        if 0 < e:
            q = e % .62 if e < 1.24 else 0
            s = 4.2 * q * (.62 - q) / .62 * 1.15 if e < 1.24 else 0
        vib = .012 * math.sin(t * 60) * (.5 < t < saute)
        ent = SS(t, 0, .25)
        ap = t < .5
        m = ((-.21, .02, .02), (.20, .22, .22) if ap else (.21, .02, .02), (-.075, 0, -.33), (.075, 0, -.33))
        if e > 0:
            m = mele("debout", "victoire", min(1, s * 2.2))
        b.pose((.15 if ap else 0, -.1, .03 + .392 * K + s + vib), rot(0, 0, 180 - (38 if ap else 0) + 0), K, m, bouche=.25 if e < 0 else .6 * min(1, s * 3) + .08, yeux=1.0 + (.2 if e > 0 else 0), regard=(0, .5 if e < 0 else -.6 * (s < .1)), sourcil=.3 if e < 0 else .6, tete=(-8 if e < 0 else 6, 0, 0), ecrase=(1, 1, 1 - .05 * SS(t, .5, .8) * (1 - SS(t, saute - .5, saute))))
        pose_cam(c, t, (0, (.9, -11.5, 2.9), (0, 0, 2.1)), (d, (-.5, -9.6, 2.7), (0, 0, 2.15)), tremble=.25 * (e < 0))
        return dict(pieds=(0, -.5, 0))
    return image


def iss(d):
    """Dans la station : deux astronautes flottent, avec une boule d'eau."""
    rendu(.35, verre=6)
    m = Mat("fond_iss", monde=True)
    m.t.links.new(m.n("Background", (.55, .70, .90), .55), m.sortie.inputs[0])
    bl, gr, bu = uni("iss_b", (.86, .88, .90), .4), uni("iss_g", (.35, .40, .46), .5), uni("iss_bleu", (.03, .22, .55), .5)
    n = 8
    r_ = 3.3
    rg = np.random.default_rng(2)
    for j in range(7):                                                        # couloir de casiers
        y = -4 + j * 2.1
        for i in range(n):
            a = (i + .5) / n * 2 * np.pi
            p = V(math.cos(a) * r_, y, math.sin(a) * r_)
            o = boite((0, 0, 0), (2.5, 1.95, .5), (bl, bl, gr, bu)[rg.integers(0, 4)], biseau=.06)
            o.matrix_world = Matrix.Translation(Vector(p)) @ Matrix.Rotation(-a + math.pi / 2, 4, "Y")
            for q in range(2):
                h = boite((rg.uniform(-.7, .7), rg.uniform(-.6, .6), -.27), (rg.uniform(.3, .8), rg.uniform(.2, .6), .08), (gr, bl, bu, uni("iss_o", (.95, .42, .03), .4))[rg.integers(0, 4)], biseau=.02)
                h.parent = o
        for s in (-1, 1):
            boite((s * 1.0, y, r_ * .88), (.25, 1.4, .06), brille("neon", (.9, .96, 1), 5))
    disque_ = revolution([(0, 0), (1.5, 0)], brille("fond_terre", (.10, .42, .95), 1.2), cotes=48)
    disque_.rotation_euler, disque_.location = (math.pi / 2, 0, 0), (0, 11.5, 0)
    boite((0, 11.9, 0), (8, .2, 8), bl)
    r = rond(1.55, .16, gr)
    r.rotation_euler, r.location = (math.pi / 2, 0, 0), (0, 11.45, 0)
    for p, f in (((0, -2, 2.4), 260), ((0, 4, 2.2), 260)):
        panneau(p, (0, p[1], 0), 1.6, f, (.95, .98, 1))
    a = Bonhomme("a", (.05, .30, .80), "technicien", cheveux=(.3, .12, .03))
    a.L["charlotte"].hide_render = True
    a2 = moi("a2")
    go = sphere((0, 0, 0), .34, eau("goutte", dens=0, vagues=0), s=64)
    co = lit_co(go)
    Po = Points("gouttes", 26, eau("goutte2", dens=0, vagues=0))
    k = rg.random((26, 4))
    c = Camera(30)

    def image(t):
        a.pose((-.95 + .10 * math.sin(t), .3, .65 + .22 * math.sin(t * 1.1)), rot(10 * math.sin(t * .8), 24 + 10 * t, 180 + 30), 2.0, agite("etoile", t, .35, .05), bouche=.6, yeux=1.0, tete=(0, 0, 10 * math.sin(t * 2)))
        a2.pose((1.0, .6, .1 + .2 * math.cos(t * 1.2)), rot(0, 180 - 22 - 12 * t, 180 - 25), 2.0, agite("chute", t, .4, .06), bouche=.75, yeux=1.1)
        q = co / .34
        w = 1 + .10 * np.sin(q[:, 0] * 4 + t * 6) * np.cos(q[:, 2] * 3 + t * 5)
        bouge(go, co * w[:, None])
        go.location = (.05 + .1 * math.sin(t * 1.3), -1.0, -1.1 + .25 * t)
        Po.pose(np.stack([(k[:, 0] - .5) * 3.6, -1 + 2.5 * k[:, 1], (k[:, 2] - .5) * 4.6 + .12 * t], 1), .025 + .06 * k[:, 3] ** 2)
        u = t / d
        c.pose((.3 * math.sin(t), -7.6 + .9 * u, .2), (0, 0, .05), roulis=.10 * math.sin(t * .9))
        return dict(a=(-.95, 0, 1.6))
    return image


def lit_co(o):
    co = np.zeros(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def tombe(d, toi=None):
    """La station tombe autour de la Terre ; lui est posé au bout d'une tour : le câble."""
    toi = toi or d * .56
    espace_clair()
    R = 9.0
    g = Globe(R)
    st = satellite()
    a = Bonhomme("a", (.05, .30, .80), "astronaute")
    r1 = R + 2.6
    m = brille("orbite", (.35, .85, 1.0), 1.6, .9)
    q = np.linspace(-.9, .9, 90)
    tr = tube(np.stack([r1 * np.sin(q), 0 * q, r1 * np.cos(q)], 1), .045, m, cotes=8)
    f = fleche(uni("fl", (1, .10, .03), .3, emission=.9))
    fil_(R - .3, R + 30, .10)
    C = Cabine()
    b = moi()
    c = Camera(34)

    def image(t):
        g.pose((0, 0, 0), 42, 8, 0, R=rot(0, 0, 0))
        w = -.42 + .30 * t
        p = V(math.sin(w), 0, math.cos(w)) * r1 + V(0, -1.2, 0)
        if t > toi + .05:
            p = p + V(0, 0, -60)                                             # la caméra est sur la cabine
        st.matrix_world = Matrix.Translation(Vector(p)) @ rot(0, math.degrees(w), 0).to_4x4() @ Matrix.Diagonal((.62,) * 3 + (1,))
        a.pose(p + V(math.sin(w + .12) * 1.1 + .6, -1.0, 1.2), rot(0, math.degrees(w) * 1.0 + 30 * t, 180), 1.5, agite("chute", t, .6, .07))
        di = -V(math.sin(w), 0, math.cos(w))
        k = 1.25 * BACK(LI(t, .25, .5))
        f.matrix_world = Matrix.Translation(Vector(p + di * .95 + V(0, -.9, 0))) @ Vector(di).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((max(k, 1e-4),) * 3 + (1,))
        # la cabine, posée sur le câble, hors champ au début
        C.e.matrix_world = Matrix.Translation((6.4, -1.9, R + .6)) @ Matrix.Diagonal((.8, .8, .8, 1))
        K = 2.0
        sa = abs(math.sin((t - toi) * 5.5)) * .25 * (toi + .5 < t < toi + 1.64)
        b.pose((6.4, -2.0, R + .6 + .03 + .392 * K + sa), rot(0, 0, 180), K, "debout", bouche=.2, regard=(0, -.7), tete=(10, 0, 0))
        pose_cam(c, t, (0, (0, -17, R + 3.4), (-.6, 0, R + 1.2)), (toi - .25, (.8, -17, R + 3.4), (.2, 0, R + 1.2)), (toi + .25, (6.4, -11.5, R + 3.0), (6.4, 0, R + 2.3)), (d, (6.4, -9.8, R + 2.8), (6.4, 0, R + 2.3)))
        return dict(st=tuple(p), plancher=(6.4, -2.9, R + .6))
    return image


ATTENTES = [("debout", 0, 180), ("joues", 0, 165), ("assis", -.72, 200), ("etoile", -.9, 180), ("assis", -.72, 150), ("mou", 0, 190), ("boule", -.75, 180)]


def semaine(d):
    """Une semaine en accéléré : il change de pose chaque jour, sa barbe pousse."""
    reg = dehors(nua=False)
    C = Cabine()
    b = moi()
    pf = uni("barbe", (.10, .04, .015), .85)
    r = np.random.default_rng(4)
    BB = []
    for i in range(34):
        a, h = r.uniform(-1.25, 1.25), r.uniform(-.95, -.28)
        o = sphere((0, 0, 0), .035, pf, s=10)
        o.parent = b.tete
        n = V(math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h))
        o.location = n * .148 + V(0, 0, .15)
        BB.append((o, n))
    c = Camera(36)
    K = 2.55

    def image(t):
        u = LI(t, 0, d - .15)
        j = min(6, int(u * 7))
        e = u * 7 - j
        reg(1.0, 0)
        C.allume(lambda i: 1.0 if i == 20 else 0)
        m, dz, la = ATTENTES[j]
        pose, R = m, rot(0, 0, la)
        z = .03 + .392 * K + dz * K * .35
        if j == 3:                                                           # couché par terre
            R, z = rot(-90, 0, 180) , .36
        b.pose((.25 * math.sin(j * 2.2), -.2, z + .05 * math.exp(-e * 8)), R, K, agite(pose, t, .5, .015), bouche=(.12, .05, .1, .5, .05, .25, .05)[j], yeux=(1, .8, .7, .3, .6, .5, .9)[j], tete=((0, 0, 0), (12, 0, 0), (18, 10, 0), (0, 0, 0), (-20, 0, 20), (25, 0, 0), (28, 0, 0))[j], regard=((0, .3), (0, -.5), (.8, 0), (0, 0), (-.8, .4), (0, -1), (0, -.6))[j], sourcil=.3 - .1 * j)
        for o, n in BB:
            k = .15 + 1.0 * (j + e) / 7
            o.scale = (k, k, k * 1.25)
            o.location = V(0, 0, .15) + n * .142 + V(0, .0, -.045) * (j + e) / 7
        c.pose((.5 - .8 * u, -10.3 + 1.0 * u, 2.6), (0, 0, 2.05))
        return dict(tete=(0, 0, 2.6))
    return image


def notes_(n, g=1):
    """Notes de musique en volume."""
    L = []
    for i in range(n):
        m = uni(f"note{i}", ((1, .75, .05), (1, .25, .35), (.15, .75, 1), (.35, .95, .45))[i % 4], .25, emission=.5, Coat_Weight=1)
        e = lier(bpy.data.objects.new("note", None))
        P = [(0, 0), (.42, .10)] if i % 2 else [(0, 0)]
        for x, z in P:
            o = sphere((x, 0, z), .13, m, s=24)
            o.scale, o.rotation_euler = (1.25, .55, .9), (0, -.4, 0)
            q = tube([(x + .135, 0, z + .03), (x + .135, 0, z + .72)], .028, m)
            o.parent = q.parent = e
        if i % 2:
            q = fuseau([(.135, 0, .72), (.555, 0, .82)], .03, .075, m, haut=(0, 0, 1), n=6)
        else:
            q = fuseau([(.135, 0, .70), (.30, 0, .55), (.27, 0, .34)], [.03, .04, .01], [.03, .05, .01], m, haut=(0, 1, 0), n=12)
        q.parent = e
        L.append(e)
    return L


def musique(d):
    """Gros plan : il n'en peut plus. Des notes sortent du haut-parleur."""
    reg = dehors(nua=False)
    C = Cabine()
    b = moi()
    pf = uni("barbe", (.10, .04, .015), .85)
    r = np.random.default_rng(4)
    for i in range(44):
        a, h = r.uniform(-1.3, 1.3), r.uniform(-.98, -.28)
        o = sphere((0, 0, 0), .042, pf, s=12)
        n = V(math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h))
        o.parent, o.location, o.scale = b.tete, V(0, 0, .15) + n * .146 + V(0, 0, -.05), (1, 1, 1.35)
    hp = boite((-1.15, 1.2, 3.55), (.95, .35, .70), uni("hp", (.10, .11, .13), .4), biseau=.06)
    me = revolution([(0, .02), (.10, .05), (.24, -.02), (.27, .03)], uni("membrane", (.9, .55, .1), .4), cotes=40)
    me.rotation_euler = (math.pi / 2, 0, 0)
    N = notes_(9)
    k = r.random((9, 4))
    c = Camera(40)
    K = 2.55

    def image(t):
        reg(1.0, 0)
        C.allume(lambda i: 1.0 if i == 20 else 0)
        bt = abs(math.sin(t * math.pi * 1.9))
        me.location = (-1.15, 1.0 - .05 * bt, 3.55)
        hp.scale = (1 + .04 * bt,) * 3
        b.pose((.15, -.2, .03 + .392 * K), rot(0, 0, 178), K, "debout", bouche=.02, yeux=.62 + (.3 * SS(t, d - .8, d - .6)), regard=(0, -.05), sourcil=-.5, tete=(4, 5 * math.sin(t * math.pi * 1.9), 0))
        for i, e in enumerate(N):
            q = (k[i, 0] + t * .33) % 1
            p = MIX(V(-1.15, .7, 3.5), V((-1.55 + .75 * k[i, 1]) if i % 2 else (.95 + .6 * k[i, 1]), -.9, 1.3 + 2.4 * k[i, 2]), OUT(q)) + V(.12 * math.sin(t * 5 + i), 0, .15 * math.sin(t * 4 + i * 2))
            s = .62 * BACK(LI(q, 0, .15)) * (1 - LI(q, .88, 1))
            e.matrix_world = Matrix.Translation(Vector(p)) @ rot(0, 14 * math.sin(t * 6 + i), 10).to_4x4() @ Matrix.Diagonal((max(s, 1e-4),) * 3 + (1,))
        u = LI(t, 0, d)
        c.pose((.1, MIX(-8.2, -4.6, u ** 1.2), MIX(2.6, 2.35, u)), (.1, 0, MIX(2.35, 2.22, u)), flou=MIX(8.0, 4.4, u ** 1.2), ouv=1.4)
        return dict(hp=(-1.15, 1, 4))
    return image


def japon(d, petit_=None):
    """Le laboratoire : la maquette de la tour, et le plus long nanotube, 50 cm."""
    petit_ = petit_ or d * .42
    rendu(.35)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.62, .78, .95), .55), m.sortie.inputs[0])
    boite((0, 5.5, 5), (40, .2, 20), uni("mur_l", (.07, .30, .42), .7))
    boite((0, 0, -.1), (40, 14, .2), beton("sol_l", (.55, .60, .62), .6))
    panneau((-5, -6, 8), (0, 0, 2), 4, 900, (1, .96, .9), 1.3)
    panneau((6, -3, 6), (0, 1, 2), 3, 500, (.7, .88, 1), 1.5)
    pl = boite((-1.5, 5.3, 5.4), (4.4, .1, 6.4), uni("plan", (.02, .10, .42), .6), biseau=.03)        # plan bleu de la tour
    tb = brille("trait_b", (.85, .95, 1), 1.0)
    for q in ([(-1.5, 2.9), (-1.5, 8.2)], [(-2.9, 2.9), (-.1, 2.9)], [(-3.2, 8.2), (.2, 8.2)], [(-2.0, 5.4), (-1.0, 5.4)], [(-2.0, 5.4), (-2.0, 6.1)], [(-1.0, 5.4), (-1.0, 6.1)], [(-2.0, 6.1), (-1.0, 6.1)]):
        tube([(x, 5.2, z) for x, z in q], .028, tb, cotes=6)
    o = rond(.55, .028, tb, cotes=6)
    o.rotation_euler, o.location = (math.pi / 2, 0, 0), (-1.5, 5.2, 7.5)
    boite((0, -.75, 1.35), (6.4, 1.2, .16), bois("table", (.62, .38, .18), (.45, .25, .10), .5), biseau=.04)   # table
    for x in (-2.8, 2.8):
        boite((x, -.75, .65), (.16, 1.0, 1.3), metal("pied", (.5, .52, .55), .3))
    bl = Bonhomme("ing", (.90, .92, .95), "technicien", cheveux=(.02, .015, .012), peau=(.86, .58, .40))
    bl.L["charlotte"].hide_render = True
    mq = uni("cheveux_i", (.02, .015, .012), .6)
    r = np.random.default_rng(3)
    for i in range(30):
        a, h = r.uniform(0, 6.283), r.uniform(.05, .95)
        q = V(math.sin(h * 1.25) * math.cos(a), math.sin(h * 1.25) * math.sin(a) * .9 - .22, math.cos(h * 1.25))
        s = sphere((0, 0, 0), .052, mq, s=14)
        s.parent, s.location = bl.tete, q / np.linalg.norm(q) * .14 + V(0, 0, .15)
    re = boite((0, 0, 0), (4.0, .04, .42), uni("regle", (1, .78, .10), .35, Coat_Weight=.5), biseau=.015)
    nr = uni("graduation", (.03, .03, .04), .5)
    for i in range(51):
        h = .20 if i % 10 == 0 else .13 if i % 5 == 0 else .08
        q = boite((-1.9 + i * 3.8 / 50, -.025, .20 - h / 2), (.016, .01, h), nr)
        q.parent = re
    fn = tube([(x, -.06, .30 + .02 * math.sin(x * 3)) for x in np.linspace(-1.9, 1.9, 40)], .016, uni("nanotube", (.01, .01, .012), .3, emission=0), cotes=8)
    fn.parent = re
    K = 2.9
    c = Camera(36)

    def image(t):
        k = SS(t, petit_, petit_ + .45)
        pr = V(0, -.62, MIX(1.66, 1.86, k))
        re.location = pr
        re.rotation_euler = (math.radians(-6), math.radians(3 * math.sin(t * 2)), 0)
        pb = V(0, .35, .392 * K)
        loc = lambda q: tuple(np.array(rot(0, 0, 180).transposed() @ Vector(q - pb)) / K)
        g1, g2 = loc(pr + V(1.15, .10, -.12)), loc(pr + V(-1.15, .10, -.12))
        b_ = (1 - k)
        bl.pose(pb + V(0, 0, 0), rot(0, 0, 180), K, (g1, g2, (-.075, 0, -.33), (.075, 0, -.33)), bouche=.45 if t < petit_ else .05 + .1 * math.sin(t * 5) ** 2, yeux=1.05, regard=(0, .2 if t < petit_ else -.85), sourcil=.5 if t < petit_ else -.35, tete=(-4 if t < petit_ else 14, 0, 0))
        pose_cam(c, t, (0, (-1.8, -9.5, 4.4), (-.7, 0, 4.3)), (petit_, (-1.0, -9.0, 3.8), (-.5, 0, 3.7)), (min(d, petit_ + .9), (0, -7.4, 2.9), (0, 0, 2.35)), (d, (0, -6.6, 2.8), (0, 0, 2.3)))
        a_ = re.matrix_basis
        M = Matrix.Translation(Vector(pr)) @ re.rotation_euler.to_matrix().to_4x4()
        return dict(g=tuple(M @ Vector((-1.9, 0, .42))), d=tuple(M @ Vector((1.9, 0, .42))), plan=(-1.5, 5, 9))
    return image


def boutons(d, appui=.55):
    """Il s'appuie sur le panneau : tous les étages s'allument."""
    reg = dehors(nua=False)
    C = Cabine(boutons=(6, 13))
    b = moi()
    c = Camera(36)
    K = 2.55
    ro = lampe((1.2, -.5, 1.9), 0, (1, .55, .1), .6)

    def image(t):
        reg(1.0, 0)
        e = t - appui
        C.allume(lambda i: SS(e * 90 - i * .55, 0, 3) if e > 0 else float(i == 40))
        ro.data.energy = 90 * SS(e, 0, .5)
        k = SS(t, .1, appui)
        q = SS(e, .55, .85)                                                  # il se retourne et comprend
        pen = 12 * k * (1 - q)
        P = V(MIX(.1, .82, k) - .30 * q, -.45, .03 + .392 * K)
        m = mele("debout", ((-.18, .03, .10), (.30, .10, .30), (-.10, 0, -.33), (.06, 0, -.33)), k)
        m = mele(m, "joues", q)
        b.pose(P, rot(0, -pen, 180 - 20 * (1 - q) - 20 * q), K, m, bouche=.12 * (1 - q) + .85 * q, yeux=(.55 if e < .55 else .55 + .9 * q), regard=(.9 * (1 - q) * 0 + .9 * q * 0, 0), sourcil=-.2 + 1.2 * q, tete=(8 * (1 - q), 0, -35 * SS(e, .2, .55) * (1 - q)))
        u = LI(t, 0, d)
        pose_cam(c, t, (0, (-1.6, -9.8, 2.7), (.15, 0, 2.05)), (appui + .3, (-2.0, -8.0, 2.5), (.5, 0, 1.95)), (d, (-1.9, -6.4, 2.5), (.55, 0, 2.05)))
        return dict(pan=(1.7, -.55, 3.4))
    return image


ORDRE = dict(crochet=1, arrache=2, haut=3, deroule=4, casse=5, nano=6, tire=7, contre=8, echelle=9, fronde=10, monte=11, iss=12, tombe=13, semaine=14, musique=15, japon=16, boutons=17)
SCENES = {k: globals()[k] for k in ORDRE}
