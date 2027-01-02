"""1983 : l'avion de ligne en panne sèche qui plane jusqu'à un circuit. Jouets, pas à l'échelle, sans marque ni vraie personne.
Fil rouge : une oie du Canada avec écharpe et lunettes d'aviateur, dans tous les plans. Avion : nez vers +x ; oie et bonshommes : vers +y."""
from decor import *
from pilote import equipage, casquette, coiffe
from terre import sapin, arbre
from scipy.interpolate import PchipInterpolator as Pc

CREME, MOUT, ORA, BRI, SAR = (.93, .90, .82), (1.0, .56, .03), (1.0, .24, .02), (.55, .05, .02), (.01, .33, .36)


# ------------------------------------------------------------------ outils
def mat4(p=(0, 0, 0), R=None, k=1.0):
    k = (k,) * 3 if np.isscalar(k) else k
    return Matrix.Translation(Vector([float(x) for x in p])) @ (R or rot()).to_4x4() @ Matrix.Diagonal((*[float(x) for x in k], 1))


def famille(nom, L):
    e = lier(bpy.data.objects.new(nom, None))
    for o in L:
        o.parent = e
    return e


def fige(L, nom="fige", lisse=True):
    """Un seul maillage à partir d'objets posés (repère du monde) ; les originaux partent."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    C, VI, LS, MI, mats, nv, nl = [], [], [], [], [], 0, 0
    for o in L:
        if o.hide_render or o.type != "MESH":
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)) if o.modifiers else o.data
        n = len(me.vertices)
        co = np.zeros(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        M = np.array(o.matrix_world)
        co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        vi, ls, mi = np.zeros(len(me.loops), np.int32), np.zeros(len(me.polygons), np.int32), np.zeros(len(me.polygons), np.int32)
        me.loops.foreach_get("vertex_index", vi)
        me.polygons.foreach_get("loop_start", ls)
        me.polygons.foreach_get("material_index", mi)
        k = []
        for m in me.materials:
            if m not in mats:
                mats.append(m)
            k.append(mats.index(m))
        C.append(co), VI.append(vi + nv), LS.append(ls + nl), MI.append(np.array(k or [0])[np.minimum(mi, max(0, len(k) - 1))])
        nv, nl = nv + n, nl + len(vi)
    for o in list(L):
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(nom)
    me.vertices.add(nv)
    me.vertices.foreach_set("co", np.concatenate(C).ravel())
    me.loops.add(nl)
    me.loops.foreach_set("vertex_index", np.concatenate(VI).astype(np.int32))
    ls = np.concatenate(LS).astype(np.int32)
    me.polygons.add(len(ls))
    me.polygons.foreach_set("loop_start", ls)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.concatenate(MI).astype(np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.full(len(ls), bool(lisse)))
    return lier(bpy.data.objects.new(nom, me))


def copie(o, M=None, nom="copie"):
    q = lier(bpy.data.objects.new(nom, o.data))
    if M is not None:
        q.matrix_world = M
    return q


def rayures(nom, c1, c2, n=8.0, axe=0, rug=.5, damier=False, ech=1.0, em=0.0):
    """Bandes ou damier dans le repère de l'objet."""
    m = Mat(nom)
    p = m.n("SeparateXYZ", m.n("TexCoord", sortie=3), sortie=None).outputs
    f = lambda a: m.plage(m.math("FRACT", m.math("ADD", m.math("MULTIPLY", p[a], n * ech), 100.0)), .49, .51)
    k = f(axe)
    if damier:
        b = f((axe + 2) % 3 if axe != 2 else 1)
        k = m.math("ABSOLUTE", m.math("SUBTRACT", k, b))
    c = m.melange(k, c1, c2)
    return m.fin(m.principe(c, rug, emission=c if em else None, force=em, Coat_Weight=.15))


# ------------------------------------------------------------------ l'avion
_X = [-6.4, -5.2, -3.6, -2.2, 3.5, 4.4, 4.95, 5.45, 5.78, 5.95]
_F = [Pc(_X, q) for q in ([.66, .82, .97, 1.0, 1.0, .97, .86, .48, .16, -.16], [.36, -.08, -.66, -1.0, -1.0, -.98, -.90, -.68, -.46, -.18], [.05, .38, .82, 1.0, 1.0, .93, .80, .55, .31, .01])]


def surf(x, a, dr=0.0):
    a = np.radians(a)
    t, b, w = (f(x) for f in _F)
    return np.stack([x * np.ones_like(a), (w + dr) * np.cos(a), (t + b) / 2 + ((t - b) / 2 + dr) * np.sin(a)], -1)


def peau(x0, x1, a0, a1, mat, nx=60, na=73, dr=0.0, nom="peau"):
    X, A = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(a0, a1, na), indexing="ij")
    return maillage(nom, surf(X, A, dr).reshape(-1, 3), grille(na, nx)[:, ::-1], mat)


def livree():
    """Crème, trois bandes années 80 (moutarde, orange, brique), ventre gris clair, lignes de tôles."""
    m = Mat("livree")
    p = pos(m, 1, True)
    q = m.n("SeparateXYZ", p, sortie=None).outputs
    x, z = q[0], q[2]
    h = m.math("ADD", z, m.math("MULTIPLY", m.plage(x, -6.4, -2.0), .62))
    h = m.math("ADD", h, -.62)
    h = m.math("SUBTRACT", h, m.math("MULTIPLY", m.plage(x, 3.6, 5.9), -.30))
    c = m.melange(m.plage(h, -.60, -.58), (.52, .54, .56), CREME)
    for a, co in ((-.46, BRI), (-.33, ORA), (-.20, MOUT)):
        c = m.melange(m.math("MULTIPLY", m.plage(h, a - .005, a + .005), m.plage(h, a + .135, a + .125)), c, co)
    br = m.n("TexBrick", m.n("Mapping", p, Scale=(1, 1, 1)), (1, 1, 1), (.9, .9, .9), (0, 0, 0), 1.0, .006, .2, 0.0, 1.3, .9, sortie=None)
    c = m.melange(m.math("MULTIPLY", br.outputs[1], .22), c, (.25, .22, .2))
    return m.fin(m.principe(c, .26, Coat_Weight=.5, Coat_Roughness=.08))


def profil_aile(ys, av, ar, ep, z, n=22):
    q = np.linspace(0, 1, n)
    qq = np.concatenate([q, q[::-1][1:]])
    sg = np.concatenate([np.ones(n), -np.ones(n - 1) * .55])
    pr = np.sqrt(qq) * (1 - qq) * 2.4
    X = av[:, None] + (ar - av)[:, None] * qq[None]
    return X, sg[None] * pr[None] * ep[:, None] + z[:, None], 2 * n - 1


class Jet:
    """Avion de ligne jouet, deux gros réacteurs sous les ailes. coupe : flanc gauche (−y) ouvert. avant : 0..1 sortie de la roue avant."""
    MOT = (1.55, 2.35, -1.22)

    def __init__(self, roues=True, coupe=False, nom="jet"):
        e = self.e = lier(bpy.data.objects.new(nom, None))
        m = self.m = livree()
        vi, jo = uni("vitre_j", (.012, .035, .055), .05, .1, Coat_Weight=1), uni("joint_j", (.30, .31, .33), .4, .5)
        L = self.L = []
        if coupe:
            L += [peau(-6.4, -3.3, -90, 270, m), peau(3.5, 5.95, -90, 270, m, 70), peau(-3.3, 3.5, -60, 97, m), peau(-3.3, 3.5, -60, 97, uni("int_j", (.74, .80, .80), .7), dr=-.05)]
        else:
            L += [peau(-6.4, 3.5, -90, 270, m, 90), peau(3.5, 5.95, -90, 270, m, 90, 97)]
        for i in range(17):                                                   # hublots
            x = 3.35 - i * .40
            for a in (166, 14):
                if coupe and a == 166 and -3.4 < x < 3.6:
                    continue
                o = sphere(tuple(surf(np.array([x]), np.array([float(a)]), .004)[0]), .088, vi, s=18)
                o.scale = (.72, .16, 1.15)
                L.append(o)
        for a0, a1, x0, x1 in ((58, 88, 4.86, 5.27), (92, 122, 4.86, 5.27), (24, 53, 4.68, 5.14), (127, 156, 4.68, 5.14)):   # pare-brise
            L += [peau(x0 - .05, x1 + .05, a0 - 3, a1 + 3, jo, 14, 20, .006), peau(x0, x1, a0, a1, vi, 14, 20, .014)]
        for s in (-1, 1):
            d = [surf(np.full(20, x), np.linspace(*((152, 205) if s < 0 else (-25, 28)), 20), .008) for x in (3.72, 4.18)]      # porte
            L.append(tube(np.concatenate([d[0], d[1][::-1], d[0][:1]]), .012, jo, cotes=6))
        ga = uni("aile_j", (.70, .72, .74), .32, .1, Coat_Weight=.3)
        ro = uni("bout_j", ORA, .3, Coat_Weight=.4)
        for s in ((1,) if coupe else (-1, 1)):
            ys = np.linspace(.6, 6.4, 36)
            av, ar = np.interp(ys, [.6, 2.2, 6.4], [2.5, 1.45, -1.5]), np.interp(ys, [.6, 2.4, 6.4], [-1.25, -1.35, -2.35])
            X, Z, n = profil_aile(ys, av, ar, np.interp(ys, [.6, 6.4], [.24, .06]), -.62 + .10 * (ys - .6))
            o = maillage("aile", np.stack([X, s * ys[:, None] * np.ones_like(X), Z], -1).reshape(-1, 3), grille(n, 36) if s > 0 else grille(n, 36)[:, ::-1], ga)
            L.append(o)
            X, Z, n = profil_aile(np.linspace(0, .42, 8), np.linspace(-1.5, -1.95, 8), np.linspace(-2.35, -2.45, 8), np.full(8, .05), np.zeros(8))
            L.append(maillage("bout", np.stack([X, s * (6.4 + Z * .6 + np.linspace(0, .15, 8)[:, None]), -.04 + np.linspace(0, .8, 8)[:, None] * np.ones_like(X)], -1).reshape(-1, 3), grille(n, 8), ro))
            ys = np.linspace(0, 2.5, 14)
            X, Z, n = profil_aile(ys, np.interp(ys, [0, 2.5], [-4.7, -5.8]), np.interp(ys, [0, 2.5], [-6.0, -6.5]), np.linspace(.10, .05, 14), .55 + .10 * ys)
            L.append(maillage("emp", np.stack([X, s * ys[:, None] * np.ones_like(X), Z], -1).reshape(-1, 3), grille(n, 14) if s > 0 else grille(n, 14)[:, ::-1], ga))
        zs = np.linspace(0, 1, 24)
        X, E, n = profil_aile(zs, np.interp(zs, [0, .12, 1], [-3.1, -4.1, -5.9]), np.interp(zs, [0, 1], [-6.3, -7.0]), np.linspace(.15, .07, 24), np.zeros(24))
        dv = Mat("derive_j")
        q = dv.n("SeparateXYZ", pos(dv, 1, True), sortie=None).outputs
        h = dv.math("ADD", q[2], dv.math("MULTIPLY", q[0], .55))
        c = dv.melange(dv.plage(h, -1.58, -1.56), CREME, BRI)
        for a, co in ((-1.15, ORA), (-.62, MOUT)):
            c = dv.melange(dv.plage(h, a, a + .02), c, co)
        L.append(maillage("derive", np.stack([X, E, (.72 + 2.75 * zs)[:, None] * np.ones_like(X)], -1).reshape(-1, 3), grille(n, 24), dv.fin(dv.principe(c, .28, Coat_Weight=.5))))
        # réacteurs
        self.souf = []
        al, chr_ = metal("aube", (.33, .35, .38), .30, 0, .1), metal("levre", (.82, .83, .85), .12, 0, .05)
        nr, cb = uni("creux_j", (.012, .013, .016), .8), uni("cone_j", (.05, .05, .055), .3)
        for s in ((1,) if coupe else (-1, 1)):
            x, y, z = self.MOT[0], s * self.MOT[1], self.MOT[2]
            P = [revolution([(.30, -1.15), (.46, -.95), (.585, -.35), (.60, .25), (.57, .62)], m, cotes=56), revolution([(.57, .62), (.55, .74), (.50, .76), (.465, .70), (.46, .2), (.0, .15)], chr_, cotes=56),
                 revolution([(.462, .5), (.455, .18), (0, .16)], nr, cotes=40), revolution([(.0, -1.55), (.14, -1.25), (.20, -1.0), (.0, -.95)], al, cotes=32), revolution([(.445, -.9), (.30, -1.16), (.27, -1.1), (.25, -.7), (0, -.7)], nr, cotes=40)]
            for o in P:
                o.rotation_euler, o.location = (0, math.pi / 2, 0), (x, y, z)
            band = revolution([(.604, -.10), (.606, .02), (.606, .10), (.604, .14)], uni("band_j", ORA, .3, Coat_Weight=.4), cotes=56)
            band.rotation_euler, band.location = (0, math.pi / 2, 0), (x, y, z)
            L += P + [band, boite((x - .85, y, z + .62), (1.5, .09, .55), ga, biseau=.03)]
            # soufflante : aubes vrillées + cône à spirale
            B = []
            for i in range(18):
                u, v = np.meshgrid(np.linspace(-.5, .5, 5), np.linspace(0, 1, 7))
                r = .12 + .33 * v
                tw = np.radians(25 + 38 * v)
                w = .052 + .055 * v
                a = i / 18 * 2 * np.pi + (u * 2 * w * np.sin(tw)) / r
                B.append(maillage("aube", np.stack([.46 + u * 2 * w * np.cos(tw), r * np.cos(a), r * np.sin(a)], -1).reshape(-1, 3), grille(5, 7), al))
            co = revolution([(0, .30), (.05, .28), (.105, .20), (.13, .06), (.13, .0)], cb, cotes=32)
            co.rotation_euler, co.location = (0, math.pi / 2, 0), (.42, 0, 0)
            a = np.linspace(0, 2 * np.pi * 1.25, 50)
            sp = tube(np.stack([np.interp(a, [0, 7.85], [.725, .47]), np.interp(a, [0, 7.85], [.012, .135]) * np.cos(a), np.interp(a, [0, 7.85], [.012, .135]) * np.sin(a)], 1), .014, uni("spir", (.95, .93, .86), .4), cotes=6)
            bpy.context.view_layer.update()
            f = fige(B + [co, sp], "soufflante")
            f.parent, f.location = e, (x, y, z)
            self.souf.append(f)
        # train
        self.roues, self.avant = [], None
        if roues:
            pn, mt, ja = uni("pneu_j", (.03, .03, .034), .75), metal("jambe_j", (.75, .77, .79), .25), uni("jante_j", (.85, .84, .80), .4)

            def roue(p):
                a = revolution([(.0, -.085), (.20, -.10), (.26, -.05), (.26, .05), (.20, .10), (0, .085)], pn, cotes=28)
                b = revolution([(0, -.104), (.11, -.104), (.14, -.09), (.14, .09), (.11, .104), (0, .104)], ja, cotes=20)
                for w in (a, b):
                    w.rotation_euler, w.location = (math.pi / 2, 0, 0), p
                return [a, b]
            for s in (-1, 1):
                g = [tube([(-.55, s * 1.15, -.55), (-.55, s * 1.15, -1.95)], .075, mt, cotes=12), tube([(-.55, s * 1.15, -1.35), (-.55, s * .55, -.8)], .04, mt, cotes=8), tube([(-.95, s * 1.15, -1.97), (-.15, s * 1.15, -1.97)], .05, mt, cotes=8)]
                for dx in (-.33, .33):
                    for dy in (-.15, .15):
                        g += roue((-.55 + dx, s * 1.15 + dy, -2.0))
                self.roues += g
            g = [tube([(0, 0, 0), (0, 0, -1.08)], .06, mt, cotes=12)] + roue((0, .11, -1.08)) + roue((0, -.11, -1.08))
            self.avant = famille("avant", g)
            self.avant.parent, self.avant.location = e, (4.25, 0, -.90)
            L += self.roues
        for o in L:
            o.parent = e

    def pose(self, p=(0, 0, 0), R=None, k=1.0, tour=(0, 0), avant=1.0):
        M = mat4(p, R, k)
        self.e.matrix_world = M
        for f, a in zip(self.souf, tour):
            f.rotation_euler = (a, 0, 0)
        if self.avant:
            self.avant.rotation_euler = (0, math.radians(-95 * (1 - avant)), 0)
        return M


# ------------------------------------------------------------------ l'oie
class Oie:
    """Oie du Canada, écharpe et lunettes d'aviateur ; 1 = longueur du corps environ, pieds en z = −.48, regarde vers +y."""

    def __init__(self, nom="oie", echarpe=(.95, .05, .03), lunettes=True):
        e = self.e = lier(bpy.data.objects.new(nom, None))
        br, cl, no, bl = uni("oie_b", (.27, .15, .075), .75), uni("oie_c", (.62, .50, .36), .8), uni("oie_n", (.012, .012, .015), .42, Coat_Weight=.2), uni("oie_bl", (.94, .93, .90), .6)
        gr = uni("oie_p", (.05, .05, .055), .5)
        co = Mat("oie_corps")
        g = co.n("SeparateXYZ", co.n("TexCoord", sortie=3), sortie=None).outputs
        ba = co.plage(co.math("FRACT", co.math("ADD", co.math("MULTIPLY", g[1], 11.0), co.math("MULTIPLY", co.bruit(co.n("TexCoord", sortie=3), 5, 2), .8))), .35, .65)
        c = co.melange(co.math("MULTIPLY", ba, .45), (.30, .17, .085), (.50, .34, .20))
        c = co.melange(co.plage(co.math("ADD", g[2], co.math("MULTIPLY", g[1], -.25)), .02, -.10), c, (.72, .60, .46))
        c = co.melange(co.plage(g[1], -.36, -.42), c, (.94, .93, .90))
        cm = co.fin(co.principe(c, .8))
        L = [fuseau([(0, -.56, .10), (0, -.30, .03), (0, .05, -.02), (0, .30, .06), (0, .40, .14)], [.05, .20, .27, .20, .10], [.04, .17, .24, .20, .10], cm, cotes=36)]
        for i in range(-2, 3):                                                # queue
            o = sphere((0, 0, 0), 1, no, s=12)
            o.scale, o.location, o.rotation_euler = (.045, .15, .016), (.045 * i, -.64, .12), (-.25, 0, -.16 * i)
            L.append(o)
        # ailes repliées
        self.pli, self.ouv = [], []
        for s in (-1, 1):
            o = sphere((s * .235, -.10, .06), 1, br, s=24)
            o.scale, o.rotation_euler = (.055, .36, .17), (.10, 0, s * .10)
            self.pli.append(o)
            for i in range(3):
                q = sphere((s * (.19 - .02 * i), -.44 - .05 * i, .07 + .035 * i), 1, no if i else br, s=12)
                q.scale, q.rotation_euler = (.022, .17, .045), (.10, 0, -s * .18)
                self.pli.append(q)
            # aile ouverte : bras puis main
            A, B = [], []
            for (x0, lx, yc, ly, liste) in ((.0, .52, .0, .17, A), (.0, .50, .0, .14, B)):
                w = sphere((0, 0, 0), 1, br, s=24)
                w.scale, w.location = (lx * .60, ly, .045), (s * lx * .5, 0, 0)
                liste.append(w)
                for i in range(6):
                    f = sphere((0, 0, 0), 1, (no if liste is B else uni("plume", (.17, .09, .045), .8)), s=12)
                    u = (i + .5) / 6
                    f.scale = (.055, .20 - .03 * abs(u - .5), .012)
                    f.location = (s * (x0 + lx * 1.02 * u), -.17 + .05 * (u if liste is B else 0), -.005 * i)
                    f.rotation_euler = (0, 0, s * (.0 + (.95 * u if liste is B else .15 * u)))
                    liste.append(f)
                if liste is B:
                    for i in range(3):
                        f = sphere((0, 0, 0), 1, no, s=12)
                        f.scale, f.location, f.rotation_euler = (.05, .19, .012), (s * (.50 + .05 * i), -.04 + .06 * i, 0), (0, 0, s * (1.15 + .22 * i))
                        liste.append(f)
            ea, eb = famille("bras_o", A), famille("main_o", B)
            ea.parent, ea.location = e, (s * .17, .08, .13)
            eb.parent, eb.location = ea, (s * .52, 0, 0)
            self.ouv.append((s, ea, eb, A + B))
        # pattes
        self.pat = []
        for s in (-1, 1):
            p = famille("patte", [tube([(0, 0, 0), (0, .01, -.14), (0, .0, -.27)], .020, gr, cotes=8)] + [fuseau([(0, 0, -.275), (a, .13 - abs(a) * .3, -.285)], [.016, .022], [.012, .010], gr, n=5, cotes=8) for a in (-.07, 0, .07)] + [maillage("palme", [(0, 0, -.275), (-.07, .11, -.288), (0, .135, -.288), (.07, .11, -.288)], [(0, 3, 2, 1)], gr, lisse=False)])
            p.parent, p.location = e, (s * .10, -.02, -.19)
            self.pat.append(p)
        # cou souple et tête
        self.cou = tube(np.stack([np.zeros(16), np.linspace(0, .1, 16), np.linspace(0, .4, 16)], 1), .07, no, cotes=16)
        L.append(self.cou)
        t = self.t = lier(bpy.data.objects.new(nom + "_tete", None))
        T_ = []

        def st(o, p=(0, 0, 0), s=None, r=None):
            o.location = p
            if s:
                o.scale = s
            if r:
                o.rotation_euler = r
            T_.append(o)
            return o
        st(sphere((0, 0, 0), .135, no, s=32), (0, 0, 0), (.95, 1.08, .98))
        st(sphere((0, 0, 0), .135, bl, s=28), (0, -.022, -.028), (1.0, .80, .86), (-.35, 0, 0))      # jugulaire blanche
        st(fuseau([(0, .10, .0), (0, .20, -.008), (0, .285, -.022)], [.066, .058, .034], [.040, .028, .014], gr, n=14), (0, 0, 0))
        self.bas = st(fuseau([(0, 0, 0), (0, .09, .0), (0, .165, .004)], [.055, .050, .028], [.016, .014, .010], uni("oie_bec", (.95, .28, .06), .5), n=10), (0, .10, -.036))
        bw, bn = uni("oie_oe", (.97, .97, .95), .12), uni("oie_pu", (.008, .007, .007), .08)
        self.oe, self.pu, self.pa = [], [], []
        for s in (-1, 1):
            self.oe.append(st(sphere((0, 0, 0), .052, bw, s=24), (s * .070, .082, .055)))
            self.pu.append(st(sphere((0, 0, 0), .027, bn, s=16), (s * .078, .125, .057)))
            self.pa.append(st(sphere((0, 0, 0), .056, no, s=20), (s * .070, .078, .057)))
        self.lun = []
        if lunettes:
            cu, lv = uni("cuir", (.32, .12, .04), .6), uni("oie_lv", (.02, .45, .55), .04, .5, Coat_Weight=1)
            a = np.linspace(0, 2 * np.pi, 33)
            self.lun.append(st(tube(np.stack([.137 * np.cos(a), .150 * np.sin(a), 0 * a], 1), .014, cu, cotes=8), (0, -.005, .082), None, (.42, 0, 0)))
            for s in (-1, 1):
                r = rond(.045, .013, metal("laiton", (.95, .62, .22), .25, 0, .1), n=28, cotes=8)
                self.lun += [st(r, (s * .052, .074, .152), None, (-.95, 0, 0)), st(sphere((0, 0, 0), .044, lv, s=20), (s * .052, .074, .152), (1, 1, .45), (-.95, 0, 0))]
        for o in T_:
            o.parent = t
        t.parent = e
        # écharpe
        ec = self.mec = rayures("echarpe", echarpe, (.98, .93, .82), 9.0, 0, .9)
        self.col = rond(.085, .042, uni("ech_col", echarpe, .9), n=28, cotes=12)
        L.append(self.col)
        self.bout = maillage("ech_bout", np.zeros((2 * 20, 3)), grille(2, 20), ec)
        so = self.bout.modifiers.new("e", "SOLIDIFY")
        so.thickness = .018
        L.append(self.bout)
        for o in L + self.pli:
            o.parent = e

    def pose(self, p, R=None, k=1.0, t=0.0, vol=None, cou=(0, .34, .52), tete=(0, 0, 0), bec=0.0, yeux=1.0, regard=(0, 0), pattes=(0, 0), vent=.3, ecrase=1.0):
        """vol : None = ailes pliées, sinon (bras, main) en degrés vers le haut ; cou : place de la tête ; tete : (penche en avant, côté, tourne)."""
        M = mat4(p, R, (k, k, k * ecrase))
        self.e.matrix_world = M
        for o in self.pli:
            o.hide_render = vol is not None
        for s, ea, eb, L in self.ouv:
            for o in L:
                o.hide_render = vol is None
            if vol is not None:
                a, b = vol if np.ndim(vol[0]) == 0 else vol[0 if s < 0 else 1]
                ea.rotation_euler = (0, -s * math.radians(a), 0)
                eb.rotation_euler = (0, -s * math.radians(b), 0)
        for o, a in zip(self.pat, pattes):
            o.rotation_euler = (math.radians(a), 0, 0)
        a, b = V(0, .30, .10), V(*cou)
        u = np.linspace(0, 1, 16)[:, None]
        vole = vol is not None and cou[2] < .35
        c1, c2 = a + V(0, .14, .10 if not vole else .03), b + V(0, -.05, -.20) if not vole else b + V(0, -.15, .0)
        P = (1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * c1 + 3 * u ** 2 * (1 - u) * c2 + u ** 3 * b
        Tn = np.gradient(P, axis=0)
        Tn /= np.linalg.norm(Tn, axis=1)[:, None]
        U = np.cross(Tn, [1.0, 0, 0])
        U /= np.linalg.norm(U, axis=1)[:, None]
        W = np.cross(Tn, U)
        an = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        r = np.interp(u[:, 0], [0, .35, 1], [.115, .078, .070])[:, None, None]
        bouge(self.cou, (P[:, None] + r * (np.cos(an)[None, :, None] * U[:, None] + np.sin(an)[None, :, None] * W[:, None])).reshape(-1, 3))
        q = 4
        self.col.matrix_local = Matrix.Translation(Vector(P[q])) @ Vector(Tn[q]).to_track_quat("Z", "Y").to_matrix().to_4x4()
        s = np.linspace(0, 1, 20)
        d = vent
        x = .085 + .05 * s + .05 * np.sin(s * 6 - t * 13) * s * d
        y = P[q, 1] - .04 - s * .50 * d - .02
        z = P[q, 2] - .02 - s * .42 * (1 - d) + .07 * np.sin(s * 8 - t * 15) * s * d
        la = np.array([0, 0, 1.0]) * .055 * max(.15, d) + np.array([0, 1.0, 0]) * .055 * (1 - d)
        bouge(self.bout, np.stack([np.stack([x, y, z], 1) - la, np.stack([x, y, z], 1) + la], 1).reshape(-1, 3))
        self.t.matrix_local = Matrix.Translation(Vector(b + V(0, .02, .05))) @ rot(-tete[0], tete[1], tete[2]).to_4x4()
        self.bas.rotation_euler = (-math.radians(38 * bec), 0, 0)
        for i, s_ in enumerate((-1, 1)):
            self.oe[i].scale = (1, .8, 1.1 * min(1.25, max(yeux, .9)))
            self.pu[i].location = (s_ * .078 + .018 * regard[0], .122 - .006 * abs(regard[0]), .057 + .018 * regard[1])
            pf = max(0, 1 - yeux)                                             # paupière : descend quand yeux < 1
            self.pa[i].location = (s_ * .070, .078 + .008 * pf, .057 + .075 * (1 - pf) - .01)
            self.pa[i].hide_render = pf < .05
        return M

    def bat(self, t, f=3.0, a=32, moy=6):
        """Battement d'ailes."""
        w = t * f * 6.283
        return moy + a * math.sin(w), -6 + a * .9 * math.sin(w - 1.1)


PLANE = (8, -4)


# ------------------------------------------------------------------ bonshommes
def perso(nom, habit, peau_=(.80, .47, .30), cheveux=(.10, .04, .015), bas=None):
    b = Bonhomme(nom, habit, "aventurier", peau=peau_, cheveux=cheveux)
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    if bas:
        mb = uni(nom + "_bas", bas, .6)
        for q in ("cuisseg", "cuissed", "tibiag", "tibiad"):
            b.L[q].data.materials[0] = mb
    return b


PEAUX = [(.80, .47, .30), (.42, .22, .12), (.88, .58, .42), (.62, .36, .20)]
CHEV = [(.10, .04, .015), (.02, .015, .01), (.65, .36, .08), (.30, .10, .03), (.55, .53, .50)]
HABITS = [(.95, .10, .05), (1.0, .60, .03), (.02, .40, .62), (.10, .50, .20), (.80, .15, .42), (.95, .88, .75), (.30, .12, .45), (.02, .50, .48)]


def casque(b, coul, visiere=True):
    """Casque de pilote de kart (rond, bande blanche)."""
    L = [sphere((0, 0, 0), .172, uni("casq", coul, .18, Coat_Weight=.8), s=36), tube(np.stack([.0 * np.linspace(0, 1, 20), .174 * np.cos(np.linspace(.9, np.pi + .2, 20)), .174 * np.sin(np.linspace(.9, np.pi + .2, 20))], 1), .016, uni("casq_b", (.95, .94, .90), .3), cotes=8)]
    for o, p in zip(L, ((0, -.022, .165), (0, -.022, .165))):
        o.parent, o.location = b.tete, p
    L[0].scale = (1, .98, 1)
    co = L[0].data
    # ouverture pour le visage
    n = len(co.polygons)
    c = np.zeros(n * 3, np.float32)
    co.polygons.foreach_get("center", c)
    c = c.reshape(-1, 3)
    tr = (c[:, 1] > .085) & (np.abs(c[:, 2] - .0) < .088)
    co.materials.append(uni("trou_casq", (0, 0, 0)))
    m = Mat("vide_c")
    m.fin(m.n("BsdfTransparent"))
    co.materials[1] = m.m
    co.polygons.foreach_set("material_index", tr.astype(np.int32))
    return L


def casquette_(b, coul):
    """Casquette de mécano."""
    m = uni("cas_m", coul, .7)
    a, r = np.meshgrid(np.linspace(.35, np.pi - .35, 20), np.linspace(.13, .245, 5))
    L = [revolution([(0, .125), (.08, .115), (.135, .07), (.155, .0), (.150, -.02)], m, cotes=36), maillage("vis", np.stack([r * np.cos(a), r * np.sin(a), -.12 * (r - .13)], -1).reshape(-1, 3), grille(20, 5), m), sphere((0, 0, .125), .016, m, s=10)]
    L[1].modifiers.new("e", "SOLIDIFY").thickness = .012
    for o in L:
        q = o.location.copy()
        o.parent, o.location = b.tete, q + Vector((0, -.008, .222))
    return L


def moustache(b, coul=(.62, .60, .57)):
    m = uni("moust", coul, .8)
    for s in (-1, 1):
        o = fuseau([(0, .160, .098), (s * .035, .158, .100), (s * .078, .135, .088), (s * .10, .118, .098)], [.014, .022, .016, .005], [.016, .024, .016, .005], m, n=14, cotes=12)
        o.parent = b.tete


def commandant(nom="cdt", casq=False):
    b = equipage(nom, (.55, .53, .50), casque=casq)
    moustache(b)
    c = casquette()
    coiffe(c, b)
    b.cas = c
    return b


def figurants(n=6, g=1, poses=None, enfants=False, chapeaux=True):
    """Modèles de spectateurs figés (un maillage chacun), pieds en z = 0, 1 de haut environ, regardent vers +y."""
    r = np.random.default_rng(g)
    M = []
    for i in range(n):
        b = perso(f"f{g}{i}", HABITS[(i * 3 + g) % 8], PEAUX[(i + g) % 4], CHEV[(i * 2 + g) % 5], [(.05, .10, .25), (.55, .45, .30), (.08, .08, .09), (.80, .75, .65)][i % 4])
        X = []
        if chapeaux and i % 3 == 0:
            casquette_(b, HABITS[(i + 4) % 8])
        po = (poses or ["joues", "victoire", "debout"])[i % len(poses or [1, 2, 3])]
        b.pose((0, 0, .385), rot(0, 0, 0), 1, agite(po, r.random() * 3, 1, .03), bouche=r.uniform(.5, .95), yeux=1.25, regard=(0, .6), sourcil=.8, tete=(-16, r.uniform(-8, 8), r.uniform(-12, 12)))
        bpy.context.view_layer.update()
        L = [o for o in b.racine.children_recursive if o.type == "MESH"]
        f = fige(L, f"figurant{g}{i}")
        bpy.data.objects.remove(b.tete)
        bpy.data.objects.remove(b.racine)
        f.location = (0, 0, -500)
        M.append(f)
    return M


# ------------------------------------------------------------------ le circuit
def soir(expo=.38, nuages=.42, sol=(-.55, -.55, .42)):
    """Lumière dorée de fin de journée, soleil derrière la caméra à gauche."""
    rendu(expo, diffus=1)
    ciel(sol=(.5, .8, .2), zenith=(.015, .17, .56), horizon=(1.0, .52, .20), bas=(.42, .36, .22), nuages=nuages, ech=.8, force=1.1, halo=.6, teinte_nuage=(1, .84, .68))
    soleil((-sol[0], -sol[1], -sol[2]), 4.6, (1, .84, .62), .02)
    soleil((.3, -.8, -.25), 1.5, (.60, .74, 1.0), .3)


def mat_terrain(w=6.0, x0=0.0, brume=((1.0, .74, .48), 130, .75)):
    """Herbe blonde et piste de vieux béton le long de y."""
    m = Mat("terrain")
    p = pos(m)
    q = m.n("SeparateXYZ", p, sortie=None).outputs
    ax = m.math("ABSOLUTE", m.math("SUBTRACT", q[0], x0))
    a, b, f = m.bruit(p, .18, 6, .6), m.bruit(p, 1.6, 5, .65), m.bruit(p, 14, 3, .7)
    he = m.rampe(m.math("ADD", m.math("MULTIPLY", a, .55), m.math("MULTIPLY", b, .45)), (.30, (.10, .22, .03)), (.50, (.26, .36, .05)), (.68, (.52, .48, .12)))
    he = m.melange(m.math("MULTIPLY", m.plage(f, .45, .7), .5), he, (.08, .15, .02))
    br = m.n("TexBrick", m.n("Mapping", p, Rotation=(0, 0, math.pi / 2)), (1, 1, 1), (.84, .84, .84), (0, 0, 0), 1.0, .018, .1, 0.0, 5.0, 3.0, props={"offset": 0.0}, sortie=None)
    be = m.melange(m.plage(m.bruit(p, .5, 6, .6), .35, .68), (.105, .100, .105), (.175, .165, .165))
    tr = m.bruit(m.n("Mapping", p, Scale=(2.2, .05, 1)), 1.0, 3, .6)                                 # traces de pneus
    be = m.melange(m.math("MULTIPLY", m.plage(tr, .52, .66), .6), be, (.035, .034, .036))
    be = m.melange(m.math("MULTIPLY", br.outputs[1], .75), be, (.10, .12, .05))
    k = m.plage(m.math("ADD", ax, m.math("MULTIPLY", m.math("SUBTRACT", b, .5), .25)), w - .05, w + .05)
    c = m.melange(k, be, he)
    return m.fin(m.principe(c, .85, normale=relief_(m, m.math("ADD", f, b), .35, .05)), brume=brume)


def lignes(w=6.0, n=14, pas=7.0, y0=-10):
    bl = uni("peint", (.90, .88, .82), .7)
    L = [boite((0, y0 + i * pas, .012), (.30, 3.4, .012), bl) for i in range(n)]
    return fige(L, "lignes", False)


def vibreurs(x, y0, y1, pas=1.0):
    r, b = uni("vib_r", (.90, .04, .02), .5), uni("vib_b", (.94, .92, .87), .5)
    return fige([boite((x, y0 + (i + .5) * pas, .05), (.55, pas * .99, .10), (r, b)[i % 2], biseau=.02) for i in range(int((y1 - y0) / pas))], "vibreurs", False)


def pneus(n=4, r=.34, coul=None):
    pn, c = uni("pneu_t", (.022, .022, .025), .75), [uni("pneu_r", (.90, .05, .02), .55), uni("pneu_w", (.93, .91, .86), .55)]
    L = []
    for i in range(n):
        o = tube(np.stack([(r - .11) * np.cos(np.linspace(0, 6.2832, 29)), (r - .11) * np.sin(np.linspace(0, 6.2832, 29)), np.full(29, .11 + .215 * i)], 1), .115, pn if coul is None else c[(i + coul) % 2], cotes=10)
        L.append(o)
    return fige(L, "pile")


def drapeau(h=2.6, damier=True, coul=None, L_=.95):
    """Mât et drapeau ; renvoie (mât, fonction pour l'agiter)."""
    ma = tube([(0, 0, 0), (0, 0, h)], .030, uni("mat_d", (.88, .87, .84), .4), cotes=8)
    u, v = np.meshgrid(np.linspace(0, 1, 18), np.linspace(0, 1, 10))
    o = maillage("drap", np.zeros((180, 3)), grille(18, 10), uni("drap_u", coul, .8) if coul else None)
    if not coul:
        me = o.data
        for c in ((.02, .02, .022), (.95, .94, .90)):
            me.materials.append(uni("dam", c, .8))
        k = np.arange(len(me.polygons))
        me.polygons.foreach_set("material_index", ((((k % 17) // 2.84).astype(int) + (k // 17) // 2.3).astype(int) % 2).astype(np.int32))
    o.parent = ma

    def agite_(t, vent=1.0):
        s = u * L_
        bouge(o, np.stack([s * .96, .13 * np.sin(s * 6.5 - t * 9) * u * vent, h - .05 - v * L_ * .66 - .10 * s + .04 * np.sin(s * 8 - t * 10)], -1).reshape(-1, 3))
    return ma, agite_


def fanions(a, b, n=18, fleche_=.5, g=0):
    """Guirlande de fanions colorés entre deux points."""
    a, b = V(*a), V(*b)
    u = np.linspace(0, 1, n + 1)[:, None]
    P = a + (b - a) * u - V(0, 0, 1) * fleche_ * 4 * u * (1 - u)
    L = [tube(P, .012, uni("ficelle", (.9, .88, .8), .8), cotes=5)]
    d = (b - a) / np.linalg.norm(b - a)
    for i in range(n):
        p = (P[i] + P[i + 1]) / 2
        L.append(maillage("fan", [p - d * .15, p + d * .15, p - V(0, 0, .36), p - V(0, 0, .36)], [(0, 1, 2, 3)], uni("fan", HABITS[(i + g) % 8], .8), lisse=False))
    return fige(L, "fanions", False)


def tente(coul=(1, .45, .03), c2=(.95, .90, .78), l=2.6, p=2.2, h=1.75):
    m, m2, no = uni("toile_t", coul, .8), uni("toile_2", c2, .8), uni("trou_t", (.05, .03, .02), .9)
    n = 14
    x = np.linspace(-1, 1, n)
    z = h * (1 - np.abs(x) ** 1.25)
    L = []
    for i, y in enumerate(np.linspace(-p / 2, p / 2, 7)[:-1]):
        co = np.concatenate([np.stack([x * l / 2, 0 * x + y, z], 1), np.stack([x * l / 2, 0 * x + y + p / 6, z], 1)])
        L.append(maillage("toile", co, grille(n, 2), (m, m2)[i % 2]))
    for y in (-p / 2 + .02, p / 2 - .02):
        L.append(maillage("pan", np.concatenate([np.stack([x * l / 2, 0 * x + y, z], 1), np.stack([x * l / 2, 0 * x + y, 0 * x], 1)]), grille(n, 2), m))
    L.append(maillage("entree", [(-.45, -p / 2 - .01, 0), (.45, -p / 2 - .01, 0), (0, -p / 2 - .01, h * .8), (0, -p / 2 - .01, h * .8)], [(0, 1, 2, 3)], no, lisse=False))
    return fige(L, "tente")


def kart(coul=(.95, .10, .03), nom="k"):
    """Kart : avant vers +y, posé sur z = 0. Renvoie (racine, roues, pilote)."""
    c, no, ac = uni(nom + "_c", coul, .22, Coat_Weight=.7), uni(nom + "_n", (.025, .025, .03), .6), metal("tube_k", (.7, .71, .73), .25, 0, .1)
    bl = uni("plaque_k", (.95, .93, .86), .4)
    L = [boite((0, .05, .16), (.62, 1.5, .06), no, biseau=.02), fuseau([(0, .62, .20), (0, .95, .20), (0, 1.16, .15)], [.30, .26, .10], [.10, .08, .04], c, n=14), boite((0, -.34, .34), (.46, .12, .48), no, biseau=.05), boite((0, -.12, .20), (.46, .46, .10), no, biseau=.04),
         boite((.33, -.46, .33), (.26, .34, .30), ac, biseau=.04), tube([(-.52, .45, .17), (-.56, 0, .17), (-.52, -.45, .17)], .085, c, cotes=12), tube([(.52, .45, .17), (.56, 0, .17), (.52, -.45, .17)], .085, c, cotes=12), tube([(-.46, 1.12, .14), (0, 1.26, .14), (.46, 1.12, .14)], .05, no, cotes=10),
         tube([(0, .60, .28), (0, .30, .56)], .02, ac, cotes=8), boite((0, .80, .31), (.30, .22, .02), bl, biseau=.005)]
    vo = rond(.13, .020, no, n=24, cotes=8)
    vo.location, vo.rotation_euler = (0, .29, .57), (-.85, 0, 0)
    L.append(vo)
    R = []
    for x in (-.52, .52):
        for y, r, w in ((.66, .15, .07), (-.52, .19, .11)):
            x_ = x * (1.0 if y > 0 else 1.12)
            a = revolution([(0, -w), (r * .8, -w), (r, -w * .7), (r, w * .7), (r * .8, w), (0, w)], no, cotes=24)
            b = revolution([(0, -w * 1.06), (r * .5, -w * 1.06), (r * .5, w * 1.06), (0, w * 1.06)], bl, cotes=12)
            for q in (a, b):
                q.rotation_euler = (0, math.pi / 2, 0)
            bpy.context.view_layer.update()
            o = fige([a, b], "roue_k")
            o.location = (x_, y, r)
            R.append((o, r))
    bpy.context.view_layer.update()
    e = famille(nom, [fige(L, nom + "_corps")] + [o for o, _ in R])
    b = perso(nom + "_p", tuple(min(1, x * .8 + .05) for x in coul) if coul[0] < .9 else (.95, .92, .85), PEAUX[int(coul[1] * 10) % 4])
    casque(b, coul)
    return e, R, b


PILOTE_K = ((-.11, .31, .24), (.11, .31, .24), (-.13, .36, -.05), (.13, .36, -.05))


def pose_kart(K, p, lacet=0.0, t=0.0, v=0.0, tete=(0, 0, 0), membres=None, **kw):
    e, R, b = K
    M = mat4(p, rot(0, 0, lacet))
    e.matrix_world = M
    for o, r in R:
        o.rotation_euler = (-t * v / r, 0, 0)
    b.pose(M @ Vector((0, -.08, .42)), rot(0, 0, lacet) @ rot(8, 0, 0), .98, membres or PILOTE_K, tete=tete, **{**dict(bouche=.3, yeux=1, sourcil=.2), **kw})


def foret(y=(70, 110), x=(-70, 70), n=260, g=2, k=(3.5, 7), trou=0.0, z=0.0):
    r = np.random.default_rng(g)
    s = sapin()
    s.data.materials[1] = uni("sapin_s", (.035, .12, .05), .8, brume=((1.0, .72, .46), 150, .75))
    s.location = (0, 0, -900)
    X = r.uniform(*x, n)
    X = np.where(np.abs(X) < trou, X + np.sign(X) * trou, X)
    return semis("foret", s, np.stack([X, r.uniform(*y, n), np.full(n, z)], 1), r.uniform(*k, n), r.uniform(0, 6, n))


def ombre(nom="ombre"):
    """Ombre douce de l'avion au sol, quand le soleil ne la met pas où il faut."""
    m = Mat(nom)
    m.fin(m.n("MixShader", m.attr("op"), m.n("BsdfTransparent"), m.n("BsdfDiffuse", (.01, .01, .02))))
    return m.m


# ------------------------------------------------------------------ 1 : il fonce sur le circuit, moteurs éteints
def fonce(d, coupe_=2.17):
    soir(.42)
    sol(mat_terrain(4.0), 0, 400)
    lignes(4.0, 12, 7, 2)
    vibreurs(-4.1, -6, 46), vibreurs(4.1, -6, 46)
    foret((75, 120), (-90, 90), 240, 3, (4, 8), 7)
    J, O = Jet(), Oie()
    O2 = Oie("oie2")
    # public de dos, au premier plan et sur les côtés
    F = figurants(6, 2, ["joues", "victoire", "joues"])
    r = np.random.default_rng(5)
    gens = []
    for i, (x, y) in enumerate([(-1.75, -3.3), (1.8, -3.5), (-2.75, -1.6), (2.8, -1.4), (-4.9, 2.0), (4.9, 2.4), (-5.4, 4.6), (5.5, 5.4), (-5.6, 8), (5.7, 9.5), (-5.4, 13), (5.6, 14), (-5.8, 19), (5.7, 20)]):
        gens.append((copie(F[i % 6]), x, y, r.uniform(0, 1), 1.55 * r.uniform(.9, 1.12)))
    P = [pneus(4, .36, i % 2) for i in range(2)]
    for i in range(14):
        s = (-1, 1)[i % 2]
        copie(P[i % 2], mat4((s * 4.75, 3 + 3.2 * (i // 2), 0), rot(0, 0, i * 40)))
    P[0].matrix_world, P[1].matrix_world = mat4((-.05, -3.3, 0)), mat4((0, 0, -50))
    DR = []
    for i in range(6):
        s = (-1, 1)[i % 2]
        m_, f_ = drapeau(3.1, i % 4 < 2, None if i % 4 < 2 else HABITS[i])
        m_.matrix_world = mat4((s * (6.4 + .3 * (i // 2)), 3.4 + 7 * (i // 2), 0), rot(0, 0, 0 if s > 0 else 180))
        DR.append((f_, i))
    for i, (x, y) in enumerate([(-9.5, 11), (-10.5, 17), (9.6, 13), (10.8, 19)]):
        tente(HABITS[(i * 3 + 1) % 8]).matrix_world = mat4((x, y, 0), rot(0, 0, (40, 30, -40, -30)[i]), 1.5)
    K1, K2 = kart((1.0, .55, .02), "k1"), kart((.02, .42, .72), "k2")
    fum = Fumee(40, (.35, .34, .36), .5, .1, 1.5, g=4)
    c = Camera(27)

    def image(t):
        u = t / coupe_
        if t < coupe_:
            y = 24.5 - 10.5 * u ** 1.1
            M = J.pose((.25 * math.sin(t * 2.2), y, 9.6 - 2.1 * u), rot(0, 0, -90) @ rot(2.2 * math.sin(t * 2.6), -4, 0), 2.3, (t * 1.2, -t * 1.0), .55)
        else:
            e = t - coupe_
            M = J.pose((0, 60 - 8 * e, 24 - e), rot(0, 0, -90) @ rot(1.5 * math.sin(t * 3), -3, 0), 1.62, (1.1 * (1 - math.exp(-3.2 * e)), 0), .55)
        for i, (o, x, yy, f, k) in enumerate(gens):
            h = .10 * abs(math.sin(t * 6 + f * 6))
            o.matrix_world = mat4((x, yy, h * (i > 1)), rot(0, 0, 8 * math.sin(f * 9) + (-4 if x > 0 else 4)), k)
        for f, i in DR:
            f(t + i * .4)
        pose_kart(K1, (-2.3, 3.4, 0), 14, tete=(-22, 0, -12), membres=((-.16, .17, .42), (.16, .17, .42), (-.13, .36, -.05), (.13, .36, -.05)))
        pose_kart(K2, (2.4, 5.0, 0), -16, tete=(-22, 0, 12), membres=((-.11, .31, .24), (.30, .16, .48), (-.13, .36, -.05), (.13, .36, -.05)))
        # l'oie sur la pile de pneus : elle regarde l'avion, puis se retourne vers nous
        tr = BACK(LI(t, .55, .95))
        O.pose((-.05, -3.3, 1.32 + .05 * abs(math.sin(t * 9))), rot(0, 0, 10 + 165 * tr), 1.15, t, None, cou=(0, .30, .56 + .05 * math.sin(t * 9)), tete=(-14 * (1 - tr), 0, 0), bec=.75 * tr * (.6 + .4 * math.sin(t * 20)), yeux=1.25, vent=.45)
        q = np.array(M @ Vector((Jet.MOT[0], -Jet.MOT[1], Jet.MOT[2])))
        pe = 1.0
        O2.pose(q + V(.05, -.1, .97 + .55 * pe), rot(0, 0, 180) @ rot(-20, 0, 0), 1.2, t, None, cou=(.0, .52, .18 + .03 * math.sin(t * 8)), tete=(38, 10 * math.sin(t * 5), 0), bec=.35 + .3 * math.sin(t * 14), yeux=1.2, regard=(0, -.5), vent=.9)
        if t < coupe_:
            pose_cam(c, t, (0, (.0, -9.6, 1.75), (.0, 6, 4.1), 27), (coupe_, (.1, -8.8, 1.65), (.0, 6, 4.0), 27), tremble=.35 + .5 * u)
            fum.p.pose(np.zeros((40, 3)), 0, op=0)
        else:
            e = t - coupe_
            fum.jet(q + V(.0, 1.2, .0), (0, 3.0, .5), e + 2, .9, .2, .7, .8, .25)
            c.pose(q + V(-1.5 + .5 * e, -4.1 + .5 * e, .55), q + V(.05, 0, .42), focale=30, tremble=.5, t=t)
        return dict(avion=(0, 20, 7), moteur=tuple(q))
    return image


# ------------------------------------------------------------------ décors de jour
def jour(expo=.60, nuages=.5, ech=.8, zen=(.01, .20, .66), hor=(.40, .74, 1.0), bas=(.30, .55, .75), sol=(-.5, -.6, .6), cont=1.2):
    rendu(expo, diffus=1)
    ciel(sol=sol, zenith=zen, horizon=hor, bas=bas, nuages=nuages, ech=ech, force=1.1)
    soleil((-sol[0], -sol[1], -sol[2]), 4.5, (1, .93, .80), .02)
    soleil((-.4, -.8, -.1), cont, (.60, .78, 1.0), .3)


def tarmac():
    m = Mat("tarmac_g")
    p = pos(m)
    b, f = m.bruit(p, .4, 7, .6), m.bruit(p, 9, 5, .7)
    br = m.n("TexBrick", p, (1, 1, 1), (.9, .9, .9), (0, 0, 0), 1.0, .014, .1, 0.0, 5.0, 5.0, props={"offset": 0.0}, sortie=None)
    c = m.melange(m.plage(b, .35, .68), (.27, .29, .32), (.38, .39, .40))
    c = m.melange(m.math("MULTIPLY", br.outputs[1], .7), c, (.10, .11, .13))
    sol(m.fin(m.principe(c, m.plage(b, .40, .62, .8, .45), normale=relief_(m, f, .2, .02)), brume=((.50, .78, 1.0), 120, .8)), 0, 300)
    o = boite((0, 0, .008), (200, .22, .012), uni("jaune_s", (1.0, .62, .02), .6))
    return o


def aeroport(y=24):
    """Hangars et tour de contrôle au loin."""
    tu, bl, vi = uni("bardage", (.05, .42, .50), .5), uni("mur_a", (.92, .88, .78), .7), uni("vitre_to", (.02, .10, .15), .05, .2, Coat_Weight=1)
    L = []
    for x0 in (-13, 11):
        a = np.linspace(0, np.pi, 30)
        X, Y = np.meshgrid(a, np.linspace(0, 12, 2))
        L.append(maillage("toit", np.stack([x0 + 6.5 * np.cos(X), y + Y, 5.2 * np.sin(X)], -1).reshape(-1, 3), grille(30, 2), tu))
        L.append(maillage("fd", np.concatenate([np.stack([x0 + 6.5 * np.cos(a), 0 * a + y, 5.2 * np.sin(a)], 1), np.stack([x0 + 6.5 * np.cos(a), 0 * a + y, 0 * a], 1)]), grille(30, 2), bl, lisse=False))
        for i in range(4):
            L.append(boite((x0 - 3.3 + 2.2 * i, y - .1, 1.7), (2.05, .1, 3.4), uni("pte", ((1.0, .50, .03), (.95, .36, .02))[i % 2], .5), biseau=.03))
    t = [revolution([(.9, 0), (.65, 6.5), (1.5, 7.4), (1.5, 7.5), (0, 7.5)], bl, cotes=10), revolution([(1.45, 7.5), (1.75, 8.7), (0, 8.7)], vi, cotes=10), revolution([(1.95, 8.7), (1.9, 8.95), (0, 9.2)], uni("toit_to", ORA, .5), cotes=10), tube([(0, 0, 9.1), (0, 0, 10.8)], .05, bl)]
    for o in t:
        o.location = (-3.2, y + 4, 0)
    bpy.context.view_layer.update()
    return fige(L + t, "aeroport", True)


def jerrican(coul=(1.0, .22, .02)):
    """Bidon de carburant, posé sur z = 0, 1 de haut ; croix en relief."""
    m, no = uni("jerry", coul, .32, Coat_Weight=.6), uni("jerry_n", (.05, .05, .055), .5)
    L = [boite((0, 0, .42), (.62, .30, .84), m, biseau=.07)]
    for s in (-1, 1):
        for q in (-1, 1):
            L.append(tube([(-.21 * q, s * .150, .16), (.21 * q, s * .150, .66)], .028, m, cotes=8))
    for x in (-.13, .0, .13):
        L.append(tube([(x - .04, -.10, .92), (x - .04, .10, .92)], .022, m, cotes=8))
    L += [boite((-.06, 0, .87), (.34, .06, .10), m, biseau=.02), tube([(.22, 0, .82), (.29, 0, .97)], .055, no, cotes=12)]
    return fige(L, "jerrican")


def goutte(r=.06, mat=None):
    return revolution([(.001, -r), (r * .55, -r * .84), (r * .95, -r * .3), (r * .95, r * .2), (r * .6, r * .95), (r * .25, r * 1.7), (.001, r * 2.3)], mat or brille("carb_g", (1.0, .42, .03), 1.3), cotes=18)


def mecano(nom="meca", coul=SAR, cas=(1.0, .56, .03), i=0):
    b = perso(nom, coul, PEAUX[i], CHEV[i])
    casquette_(b, cas)
    o = boite((0, .118, .12), (.12, .03, .10), uni(nom + "_poche", tuple(x * .6 for x in coul), .6), biseau=.01)
    o.parent = b.racine
    return b


# ------------------------------------------------------------------ 2 : 1983, Canada
def canada(d):
    jour(.60, .45, sol=(-.45, -.65, .55))
    from pilote import Mer
    m = Mat("lac")
    p = pos(m)
    b = m.bruit(m.n("Mapping", p, Scale=(.5, 1.6, 1)), 1.2, 4)
    m.fin(m.principe((.010, .17, .30), .12, normale=relief_(m, b, .25, .2)), brume=((.45, .76, 1.0), 220, .7))
    sol(m.m, -15, 500)
    # rives et montagnes
    nx, ny = 200, 110
    X, Y = np.meshgrid(np.linspace(-110, 110, nx), np.linspace(8, 150, ny))
    bord_ = 22 + 7 * np.sin(X * .05) + 9 * (fbm(X * .06, Y * 0, 3, 3) - .5)
    u = np.clip((Y - bord_) / 30, 0, 1)
    Z = -16.5 + 2.6 * SS(Y, bord_, bord_ + 4) + 42 * np.clip((Y - 62) / 70, 0, 1) ** 1.2 * (.25 + fbm(X * .035, Y * .035, 6, 8, crete=False) ** 1.5) * 1.6 + 3 * fbm(X * .07, Y * .07, 4, 2) * u
    t_ = Mat("rive")
    g = t_.n("SeparateXYZ", pos(t_), sortie=None).outputs
    n_ = t_.n("SeparateXYZ", t_.n("NewGeometry", sortie=1), sortie=2)
    bb = t_.bruit(pos(t_), .25, 6, .65)
    c = t_.melange(t_.plage(bb, .35, .65), (.05, .20, .05), (.12, .30, .06))
    c = t_.melange(t_.plage(t_.math("ADD", g[2], t_.math("MULTIPLY", bb, 6)), -6, -1), c, (.24, .25, .32))
    c = t_.melange(t_.math("MULTIPLY", t_.plage(t_.math("ADD", g[2], t_.math("MULTIPLY", bb, 10)), 7, 9), t_.plage(n_, .35, .6)), c, (.93, .95, 1.0))
    maillage("rive", np.stack([X, Y, Z], -1).reshape(-1, 3), grille(nx, ny), t_.fin(t_.principe(c, .9), brume=((.45, .74, 1.0), 260, .75)))
    r = np.random.default_rng(7)
    x, y = r.uniform(-60, 60, 1500), r.uniform(18, 72, 1500)
    i, j = np.clip(((x + 110) / 220 * (nx - 1)).astype(int), 0, nx - 1), np.clip(((y - 8) / 142 * (ny - 1)).astype(int), 0, ny - 1)
    z = Z[j, i]
    ok = z > -14.6
    s = sapin()
    s.location = (0, 0, -900)
    semis("foret_c", s, np.stack([x, y, z - .1], 1)[ok], r.uniform(3.2, 6.5, ok.sum()), r.uniform(0, 6, ok.sum()))
    J, O = Jet(roues=False), Oie()
    copains = [Oie(f"cop{i}", HABITS[2 + i], False) for i in range(2)]
    N = Mer(10, 5, z=(6, 16), y=(40, 90), r=(3, 6), L=140)
    from avion import Filantes
    Fi = Filantes(60, boite_=(30, 14, 12), em=1.5)
    c = Camera(30)

    def image(t):
        J.pose((-.3 + .9 * t, 1.5, 1.45 + .08 * math.sin(t * 3)), rot(0, -3, 0) @ rot(2 * math.sin(t * 2), 0, 0), .60, (t * 40, t * 40))
        N.pose(-t, 12)
        Fi.pose(t, 38, op=.35, vide=1.6)
        for k, (o, p) in enumerate(((O, (.35, -4.6, -.75)), (copains[0], (-1.25, -3.4, -1.75)), (copains[1], (-2.6, -2.4, -2.35)))):
            bt = O.bat(t + .11 * k, 3.4)
            o.pose(V(*p) + V(.5 * t, 0, -.04 * bt[0] / 10 + .05 * math.sin(t * 4 + k)), rot(0, 0, -90 - 14) @ rot(4, 0, 0), (1.45, 1.1, 1.0)[k], t + k, bt, cou=(0, .66, .20), tete=(4, 0, 30 if k == 0 else 0), bec=.35 * (k == 0) * abs(math.sin(t * 9)), yeux=1.05, pattes=(75, 75), vent=1.0)
        u = t / d
        c.pose((-1.2 + 1.6 * u, -11.2 + .5 * u, .9), (-.1 + .55 * u, 1.5, .1), focale=31, tremble=.25, t=t)
        return dict(avion=(0, 1.5, 3))
    return image


# ------------------------------------------------------------------ 2b : 69 personnes, et la moitié du carburant
def assis_fige(n, g=3, seul=None):
    r = np.random.default_rng(g)
    M = []
    for i in range(n):
        b = perso(f"as{g}{i}", HABITS[(i * 3 + 1) % 8], PEAUX[i % 4], CHEV[(i * 2) % 5], [(.05, .10, .25), (.55, .45, .30), (.08, .08, .09)][i % 3])
        if i % 4 == 1:
            casquette_(b, HABITS[(i + 2) % 8])
        po = (((-.17, .18, .02), (.17, .18, .02), (-.09, .32, -.05), (.09, .32, -.05)), ((-.24, .03, .50), (.24, .03, .50), (-.09, .32, -.05), (.09, .32, -.05)), ((-.10, .20, .22), (.10, .20, .22), (-.09, .32, -.05), (.09, .32, -.05)))[i % 3]
        b.pose((0, 0, 0), rot(), 1, po, bouche=r.uniform(.3, .8), yeux=1.05, sourcil=.2, tete=(0, r.uniform(-6, 6), (25, 0, 35, 10)[i % 4]), regard=(.4, 0))
        bpy.context.view_layer.update()
        f = fige([o for o in b.racine.children_recursive if o.type == "MESH"], f"assis{i}")
        f.location = (0, 0, -500)
        M.append(f)
    return M


def verre_leger(nom="verre_l", coul=(.75, .92, 1.0), base=.07, bord=.6):
    g = Mat(nom)
    f = g.n("LayerWeight", .35, sortie=1)
    return g.fin(g.n("MixShader", g.math("ADD", base, g.math("MULTIPLY", g.math("POWER", f, 2.0), bord)), g.n("BsdfTransparent", (.93, .98, 1)), g.n("BsdfGlossy", coul, .04)))


def bord(d, descend=1.42, moitie=2.25):
    jour(.60, .5, hor=(.35, .70, 1.0))
    from pilote import Mer
    J, O = Jet(roues=False, coupe=True), Oie()
    N = Mer(16, 8, z=(-9, 8), y=(10, 40), r=(1.6, 3.6))
    e = J.e
    L = [boite((.1, .12, -.22), (6.8, 1.72, .07), uni("moq", (.55, .05, .03), .95))]
    si = uni("sieg", SAR, .7)
    for i in range(10):
        for y in (-.38, .42):
            x = 2.95 - .66 * i
            L += [boite((x - .17, y, .15), (.10, .46, .62), si, biseau=.04), boite((x + .02, y, -.02), (.36, .46, .12), si, biseau=.04)]
    L.append(boite((.1, .55, .80), (6.7, .5, .22), uni("coffre_j", (.93, .91, .85), .4, Coat_Weight=.3), biseau=.06))
    tr = uni("tranche_j", ORA, .4, Coat_Weight=.4)
    xs = np.linspace(-3.3, 3.5, 60)
    L += [tube(surf(xs, np.full(60, 97.0), -.02), .035, tr, cotes=8), tube(surf(xs, np.full(60, -60.0), -.02), .035, tr, cotes=8)]
    for x in (-3.3, 3.5):
        L.append(tube(surf(np.full(60, x), np.linspace(97, 300, 60), -.02), .035, tr, cotes=8))
        a = np.linspace(0, 2 * np.pi, 49)
        L.append(maillage("cloison_j", np.concatenate([surf(np.full(49, x), np.degrees(a), -.03), np.tile([[x, 0, 0]], (49, 1))]), grille(49, 2), uni("cloi", (.80, .76, .66), .7)))
    # réservoir transparent
    X0, X1, R_, ZR = -3.0, 3.2, .36, -.62
    a, x = np.meshgrid(np.linspace(0, 2 * np.pi, 41), np.linspace(X0, X1, 70))
    bo = np.clip(1 - np.maximum(0, (np.abs(x - (X0 + X1) / 2) - 2.8) / .31) ** 2, 0, 1) ** .5
    cy, cz = np.cos(a) * bo, np.sin(a) * bo
    f = lambda k: np.stack([x, -.06 + k * 1.35 * R_ * cy, ZR + k * R_ * cz], -1).reshape(-1, 3)
    L.append(maillage("cuve", f(1.0), grille(41, 70), verre_leger()))
    ca = Mat("carbu")
    ca.fin(ca.principe((1.0, .36, .02), .12, emission=(1.0, .30, .01), force=.55, Coat_Weight=1))
    liq = maillage("liq", f(.95), grille(41, 70), ca.m)
    L.append(liq)
    for x_ in (-1.5, .1, 1.7):
        q = np.linspace(0, 2 * np.pi, 41)
        L.append(tube(np.stack([0 * q + x_, -.06 + 1.37 * R_ * np.cos(q), ZR + 1.02 * R_ * np.sin(q)], 1), .018, uni("cercl", (.85, .84, .80), .3, .8), cotes=6))
    for o in L:
        o.parent = e
    G = assis_fige(9)
    gens, r = [], np.random.default_rng(2)
    for i in range(10):
        for j, y in enumerate((-.38, .42)):
            if (i, j) == (3, 0):
                continue
            o = copie(G[(i * 2 + j) % 9])
            o.parent = e
            gens.append((o, 2.95 - .66 * i, y, r.uniform(0, 6)))
    bulles_ = Points("bul", 30, brille("bulle_c", (1, .75, .3), 1.2))
    kb = np.random.default_rng(4).random((30, 4))
    c = Camera(34)

    def image(t):
        M = J.pose((0, 0, .03 * math.sin(t * 4)), rot(1.2 * math.sin(t * 2), 0, 0), 1, (t * 40, t * 40))
        N.pose(-t, 22)
        for o, x, y, f_ in gens:
            o.matrix_basis = mat4((x, y, .03 + .035 * abs(math.sin(t * 6 + f_))), rot(0, 0, -90 - 12), .66)
        O.pose(M @ Vector((2.95 - .66 * 3, -.40, .20 + .02 * math.sin(t * 6))), rot(0, 0, -90 - 20 - 20 * SS(t, .5, .8)) @ rot(20, 0, 0), .66, t, None, cou=(0, .26, .56), tete=(20 * SS(t, moitie - .2, moitie + .2), 0, -35 * SS(t, .5, .8)), bec=.3 * abs(math.sin(t * 7)), yeux=1.1, vent=0)
        niv = MIX(.80, -.14, BACK(LI(t, moitie, moitie + .55)))
        w = .05 * np.sin(x * 2.2 - t * 9) + .03 * np.sin(x * 4.1 + t * 12)
        w = w * (1 + 2.0 * math.exp(-4 * abs(t - moitie - .35)))
        P = f(.95)
        P[:, 2] = np.minimum(P[:, 2], ZR + R_ * (niv + w.ravel()))
        bouge(liq, P)
        bx = X0 + .4 + 5.4 * kb[:, 0]
        bulles_.pose(np.stack([bx, np.full(30, -.50), ZR - .30 + (.25 + .3 * niv) * ((kb[:, 1] + t * .8) % 1)], 1), .012 + .012 * kb[:, 2])
        pose_cam(c, t, (0, (1.9, -4.3, .60), (1.4, 0, .18), 34), (descend - .25, (.3, -4.2, .50), (.2, 0, .14), 34), (moitie, (.1, -5.6, -.45), (.1, 0, -.42), 34), (d, (.25, -5.2, -.5), (.1, 0, -.46), 34), tremble=.2)
        return dict(plein=tuple(M @ Vector((.1, -.5, ZR + .30))), niveau=tuple(M @ Vector((-.6, -.5, ZR - .05))), cabine=tuple(M @ Vector((0, 0, 1))))
    return image


# ------------------------------------------------------------------ 3 : comment on oublie la moitié du plein ?
def camion_citerne():
    o, c, n, v = uni("cit_o", (1.0, .30, .02), .25, Coat_Weight=.6), uni("cit_c", CREME, .3, Coat_Weight=.5), uni("cit_n", (.03, .03, .035), .7), uni("cit_v", (.02, .08, .12), .05, Coat_Weight=1)
    q = fuseau([(-1.5, 0, 1.25), (1.5, 0, 1.25)], [.85, .85], [.72, .72], c, n=10, cotes=36)
    L = [q, boite((0, 0, .55), (4.6, 1.3, .22), n, biseau=.03), boite((-2.25, 0, 1.15), (1.15, 1.5, 1.45), o, biseau=.16), boite((-2.55, 0, 1.45), (.70, 1.53, .50), v, biseau=.05)]
    for x in (-.8, .0, .8):
        a = np.linspace(0, 2 * np.pi, 41)
        L.append(tube(np.stack([0 * a + x, .865 * np.cos(a), 1.25 + .735 * np.sin(a)], 1), .035, o, cotes=8))
    for x in (-2.2, .4, 1.4):
        for s in (-1, 1):
            w = revolution([(0, -.14), (.30, -.15), (.40, -.10), (.40, .10), (.30, .15), (0, .14)], n, cotes=28)
            j = revolution([(0, -.16), (.18, -.155), (.18, .155), (0, .16)], c, cotes=18)
            for z in (w, j):
                z.rotation_euler, z.location = (math.pi / 2, 0, 0), (x, s * .62, .40)
                L.append(z)
    return fige(L, "citerne")


def tuyau_mobile(n, r, mat, cotes=12):
    o = tube(np.zeros((n, 3)) + np.arange(n)[:, None], r, mat, cotes=cotes)
    an = np.linspace(0, 2 * np.pi, cotes, endpoint=False)

    def pose_(P):
        T_ = np.gradient(P, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9
        U = np.cross(T_, [.13, .95, .28])
        U /= np.linalg.norm(U, axis=1)[:, None] + 1e-9
        W = np.cross(T_, U)
        bouge(o, (P[:, None] + r * (np.cos(an)[None, :, None] * U[:, None] + np.sin(an)[None, :, None] * W[:, None])).reshape(-1, 3))
    return o, pose_


def bez(a, b, c_, d_, n=30):
    u = np.linspace(0, 1, n)[:, None]
    a, b, c_, d_ = (np.asarray(x, float) for x in (a, b, c_, d_))
    return (1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u ** 2 * (1 - u) * c_ + u ** 3 * d_


def oubli(d, tombe_=1.72):
    jour(.60, .35)
    tarmac(), aeroport(26)
    J, O, b = Jet(), Oie(), mecano()
    J.pose((1.6, 7.2, 3.9), rot(0, 0, -128), 1.75, (.4, .9), 1)
    ci = camion_citerne()
    ci.matrix_world = mat4((-3.9, 8.5, 0), rot(0, 0, 20), 1.15)
    tu, pt = tuyau_mobile(40, .085, uni("tuy", (.03, .03, .035), .5, Coat_Weight=.3))
    ne = famille("lance", [tube([(0, 0, 0), (0, .30, 0), (0, .46, -.10)], [.075, .065, .05], metal("lan", (.8, .8, .82), .2, 0, .1), cotes=14), boite((0, -.06, 0), (.16, .22, .16), uni("lan_r", (1, .22, .02), .35), biseau=.03)])
    g, fl = goutte(.075), revolution([(.001, .006), (.16, .004), (.20, 0)], brille("flq", (1.0, .36, .02), .9), cotes=24)
    K = 2.0
    c = Camera(32)

    def image(t):
        h = SS(t, .30, .60)
        p = V(.62, 0, .385 * K)
        sec = .05 * math.sin(t * 24) * (SS(t, .9, 1.0) - SS(t, 1.5, 1.6))
        mg = V(-.25, .24, .20 + sec)
        md = MIX(V(.22, .05, .06), V(.15 + .012 * math.sin(t * 26), .02, .60), h)
        R = rot(0, 0, 180 + 14)
        b.pose(p, R, K, (mg, md, (-.085, .02, -.33), (.085, 0, -.33)), bouche=.25 + .35 * h * abs(math.sin(t * 9)), yeux=1.1, regard=(-.5 * SS(t, .9, 1.1), -.5 * SS(t, .9, 1.1)), sourcil=.6, tete=(4, 10 * h + 3 * math.sin(t * 5), -14 * SS(t, .9, 1.15)))
        q = np.array(R @ Vector(mg)) * K + p
        ne.matrix_world = mat4(q + V(0, -.02, 0), rot(0, 0, 100) @ rot(-22 - 40 * SS(t, .9, 1.2), 0, 0), 1.15)
        bu = np.array(ne.matrix_world @ Vector((0, .47, -.13)))
        ar = np.array(ne.matrix_world @ Vector((0, -.15, 0)))
        pt(bez(ar, ar + V(.45, .05, .10), V(1.6, .9, -.1), V(2.3, 2.6, .09), 40))
        e = t - tombe_
        if e < 0:                                                             # la dernière goutte grossit, puis tombe
            g.matrix_world = mat4(bu + V(0, 0, -.05), None, 1.35 * SS(t, .9, tombe_ - .05))
        else:
            z = max(.05, bu[2] - .05 - 4.9 * e * e)
            g.matrix_world = mat4((bu[0], bu[1], z), None, 1.35 if z > .06 else 0)
        fl.matrix_world = mat4((bu[0], bu[1], .01), None, BACK(LI(e, .42, .60)) * 1.1)
        gz = (bu[2] - .1) if e < 0 else max(.1, bu[2] - 4.9 * e * e)
        O.pose((-1.05, -.55, .48 * 1.5), rot(0, 0, 212 + 45), 1.5, t, None, cou=(0, .32 + .10 * (1 - gz / 1.6), .46 + .10 * gz), tete=(MIX(46, 8, min(1, gz / 1.3)), 0, 0), bec=.15 + .5 * (e > .35), yeux=1.2, regard=(.2, -.3), vent=.15)
        u = t / d
        c.pose((-.15 + .25 * u, -6.9 + .8 * u, 1.55), (-.02, 0, .98), focale=34, tremble=.15, t=t)
        return dict(goutte=tuple(bu), toi=tuple(p + V(0, 0, 1.3)))
    return image


# ------------------------------------------------------------------ 4 : la jauge, puis le boulier
def cadran(r=1.0, aig=(1.0, .22, .02)):
    """Grand cadran : renvoie (racine, aiguille). Zone rouge à gauche, verte à droite, petites graduations."""
    cr, no, ch = uni("cad_f", (.95, .92, .82), .5), uni("cad_n", (.02, .02, .025), .4), metal("cad_c", (.86, .84, .80), .15, 0, .05)
    L = [revolution([(0, .0), (r, .0)], cr, cotes=64), revolution([(r * .98, -.05), (r * .98, .09), (r * 1.06, .13), (r * 1.15, .08), (r * 1.18, -.08)], ch, cotes=72)]
    for i in range(11):
        a = math.radians(210 - 24 * i)
        w = .035 if i % 5 else .06
        L.append(tube([(r * .74 * math.cos(a), r * .74 * math.sin(a), .012), (r * .92 * math.cos(a), r * .92 * math.sin(a), .012)], w * .5 * r, no, cotes=6))
    for a0, a1, co in ((214, 165, (.92, .04, .02)), (40, -34, (.05, .55, .18))):
        a = np.radians(np.linspace(a0, a1, 24))
        L.append(maillage("zone", np.concatenate([np.stack([q * r * np.cos(a), q * r * np.sin(a), 0 * a + .008], 1) for q in (.58, .69)]), grille(24, 2), uni("zone", co, .5), lisse=False))
    # petite pompe dessinée
    L += [boite((-.03 * r, -.42 * r, .012), (.20 * r, .28 * r, .02), no, biseau=.01), boite((-.03 * r, -.36 * r, .024), (.13 * r, .09 * r, .01), cr), tube([(.08 * r, -.50 * r, .015), (.15 * r, -.48 * r, .015), (.15 * r, -.34 * r, .015), (.10 * r, -.28 * r, .015)], .014 * r, no, cotes=6)]
    e = famille("cadran", L)
    a = famille("aiguille", [maillage("aig", [(0, -.05 * r, .03), (.70 * r, 0, .03), (.70 * r, 0, .045), (0, .05 * r, .03), (-.18 * r, .03 * r, .03), (-.18 * r, -.03 * r, .03), (0, 0, .07), (0, 0, .07)], [(0, 1, 6, 6), (1, 3, 6, 6), (3, 4, 6, 6), (5, 0, 6, 6), (4, 5, 6, 6)], uni("aig", aig, .3), lisse=False), sphere((0, 0, .03), .085 * r, no, s=20)])
    return e, a


def boulier(nr=5):
    bo = bois("boul", (.55, .25, .08), (.30, .12, .03), 3)
    L = [boite((0, 0, .03), (1.5, .09, .07), bo, biseau=.015), boite((0, 0, .98), (1.5, .09, .07), bo, biseau=.015), boite((-.72, 0, .5), (.08, .10, 1.0), bo, biseau=.015), boite((.72, 0, .5), (.08, .10, 1.0), bo, biseau=.015)]
    B = []
    for i in range(nr):
        z = .18 + .16 * i
        L.append(tube([(-.70, 0, z), (.70, 0, z)], .012, metal("tige_b", (.8, .8, .8), .2, 0, 0), cotes=6))
        m = uni(f"bille{i}", [(1, .22, .02), (1, .62, .03), (.02, .50, .52), (.85, .10, .06), (.10, .52, .22)][i], .2, Coat_Weight=.8)
        for j in range(7):
            o = sphere((0, 0, 0), .074, m, s=20)
            o.scale = (.72, 1, 1)
            B.append((o, i, j, z))
    e = famille("boulier", L + [o for o, *_ in B])
    return e, B


def jauge(d, coupe_=1.22, tombe_=.62):
    jour(.60, .4)
    tarmac(), aeroport(26)
    Y = 300.0
    # tableau de bord
    pa = peinture("tablo", (.10, .30, .34), .5, .06)
    boite((0, Y + .2, 22), (9, .3, 9), pa)
    sc = metal("vis_t", (.75, .73, .70), .25, 0, .2)
    for x in (-1.75, 1.75):
        for z in (.2, 3.9):
            o = revolution([(0, .03), (.10, .03), (.13, 0)], sc, cotes=20)
            o.rotation_euler, o.location = (math.pi / 2, 0, 0), (x, Y + .05, z + 20)
    e, ai = cadran(1.38)
    e.matrix_world = mat4((0, Y, 22.0), rot(90, 0, 0))
    for i, (x, z) in enumerate([(-1.35, .0), (0, -.25), (1.35, .0), (-1.35, 4.35), (1.35, 4.35)]):
        q, a_ = cadran(.42, MOUT)
        q.matrix_world, a_.matrix_world = mat4((x, Y, z + 20), rot(90, 0, 0)), mat4((x, Y, z + 20), rot(90, 0, 0) @ rot(0, 0, 200))
    res = tube(np.stack([.05 * np.cos(np.linspace(0, 50, 160)), .05 * np.sin(np.linspace(0, 50, 160)), np.linspace(0, .5, 160)], 1), .010, sc, cotes=6)
    panneau((-3, Y - 5, 25), (0, Y, 22), 3, 260, (1, .92, .82))
    O, b = Oie(), mecano()
    # la table du calcul
    Jet().pose((2.6, 11, 3.9), rot(0, 0, -128), 1.75)
    ta = bois("table", (.75, .45, .18), (.50, .26, .09), 1.5)
    boite((0, -.2, .76), (3.1, 1.0, .09), ta, biseau=.02)
    for x in (-1.4, 1.4):
        for y in (-.6, .2):
            tube([(x, y, 0), (x * .97, y, .73)], .05, ta)
    bo, B = boulier()
    pp = uni("feuille_g", (.97, .96, .90), .8, emission=.05)
    r = np.random.default_rng(3)
    F = []
    u, v = np.meshgrid(np.linspace(-.5, .5, 7), np.linspace(-.5, .5, 7))
    for i in range(12):
        F.append((maillage("f", np.stack([u * .42, v * .58, .05 * np.sin(u * 5 + i)], -1).reshape(-1, 3), grille(7, 7), pp), r.random(5)))
    cr = famille("crayon", [tube([(0, 0, 0), (0, 0, .62)], .045, uni("cray", (1, .62, .02), .35), cotes=6), revolution([(0, -.15), (.045, 0)], uni("cray_b", (.85, .62, .38), .7), cotes=6), revolution([(0, -.15), (.014, -.10)], uni("cray_m", (.02, .02, .02), .5), cotes=6), revolution([(.046, .62), (.046, .70), (0, .72)], uni("gomme", (.95, .35, .40), .7), cotes=12)])
    K = 1.9
    c = Camera(32)

    def image(t):
        if t < coupe_:
            s_ = .5 + .5 * math.sin(t * 26) * (t < .45)
            a = 200 - 150 * SS(t, 0, .2) + 35 * math.sin(t * 30) * LI(t, .1, .3) if t < tombe_ else 0
            f = t - tombe_
            if f < 0:
                ai.matrix_world = mat4((0, Y, 22.0), rot(90, 0, 0) @ rot(0, 0, a))
            else:                                                             # l'aiguille saute de son axe
                ai.matrix_world = mat4((.25 * f, Y - .25 - 1.0 * f, 22.05 + 1.6 * f - 6.5 * f * f), rot(90 - 120 * f, 0, 0) @ rot(0, 0, -30 - 700 * f))
            sp = BACK(LI(f, 0, .12))
            res.matrix_world = mat4((0, Y - .05, 22.0), rot(90 + 14 * math.sin(f * 30) * math.exp(-4 * max(f, 0)), 10 * math.sin(f * 26) * math.exp(-4 * max(f, 0)), 0), (1.8, 1.8, max(.001, 1.9 * sp)))
            # l'oie tapote la vitre du bec
            co = [math.exp(-((t - x) / .05) ** 2) for x in (.18, .38, .58)]
            k = max(co)
            O.pose((-1.45, Y - 1.75, 21.05), rot(0, 0, -38), 2.1, t, None, cou=(.06, .34 + .22 * k, .62 - .05 * k), tete=(4, 0, -12 - 14 * SS(f, .05, .2)), bec=.55 * SS(f, .05, .15), yeux=1.0 + .25 * (f > 0), regard=(.4, .2), vent=.1)
            pose_cam(c, t, (0, (.1, Y - 7.4, 22.15), (0, Y, 22.0), 33), (coupe_, (.05, Y - 6.4, 22.1), (0, Y, 22.0), 33), tremble=.2 + 1.2 * math.exp(-8 * abs(f)))
        else:
            e_ = t - coupe_
            bo.matrix_world = mat4((-.66, -.30, .81), rot(0, 0, 14), .86)
            for o, i, j, z in B:                                              # les billes filent à droite ou à gauche
                n = (i * 2 + 3) % 7
                f_ = 4.2 + i
                q = int(3.5 + 3.4 * math.sin(e_ * 7 + i * 1.9))
                w = .5 + .5 * math.tanh(4 * math.sin(e_ * 9 + i * 1.7 - j * .25))
                o.location = (MIX(-.60 + .107 * j, .60 - .107 * (6 - j), w), 0, z)
            p = V(.42, .78, .385 * K + .06)
            co = math.sin(e_ * 22)
            mg = V(-.26 + .02 * co, .33, .17 + .03 * co)
            md = V(.20, .24, .28 + .02 * math.sin(e_ * 15))
            R = rot(0, 0, 180)
            b.pose(p, R, K, (mg, md, (-.085, .02, -.33), (.085, 0, -.33)), bouche=.15 + .2 * abs(math.sin(e_ * 12)), yeux=1.1, regard=(-.3 + .5 * math.sin(e_ * 7), -.5), sourcil=-.5, tete=(10, 5 * math.sin(e_ * 6), 6 * math.sin(e_ * 9)))
            q = np.array(R @ Vector(md)) * K + p
            cr.matrix_world = mat4(q + V(0, -.05, -.10), rot(20 + 8 * math.sin(e_ * 15), 35, 0), 1.0)
            O.pose((1.38, .1, .48 * 1.3 + .80), rot(0, 0, 118 + 10 * math.sin(e_ * 3)), 1.3, t, None, cou=(0, .36, .50 - .04 * math.cos(e_ * 14)), tete=(15 + 12 * math.sin(e_ * 14), 0, 0), bec=.3 + .3 * math.sin(e_ * 14), yeux=1.15, regard=(0, -.3), vent=.2)
            for i, (o, k) in enumerate(F):                                    # les feuilles de brouillon s'envolent
                a_ = (e_ * .9 + k[0]) % 1.0
                o.matrix_world = mat4((MIX(-1.6, 1.6, k[1]) + .3 * math.sin(a_ * 6), .5 + 1.8 * k[2], 1.1 + 2.9 * a_), rot(360 * k[3] + 200 * a_, 300 * a_, 90 * k[4]), 1.0)
            pose_cam(c, e_, (0, (.35, -5.7, 1.95), (.18, .2, 1.18), 32), (d - coupe_, (.0, -5.0, 1.85), (.18, .2, 1.18), 32), tremble=.15)
        return dict(cadran=(0, Y, 23.0))
    return image


# ------------------------------------------------------------------ 5 : 22 300 kilos… et 22 300 livres
def poids(h, coul, nom="poids"):
    """Poids de balance, posé sur z = 0."""
    L = [revolution([(0, 0), (.36 * h, 0), (.40 * h, .04 * h), (.40 * h, .60 * h), (.36 * h, .66 * h), (.14 * h, .70 * h), (.11 * h, .78 * h), (.19 * h, .86 * h), (.19 * h, .94 * h), (.12 * h, h), (0, h)], coul, cotes=48), rond(.405 * h, .018 * h, coul, n=48, cotes=8)]
    L[1].location = (0, 0, .12 * h)
    return fige(L, nom)


def kilos(d):
    """Dix gros bidons tombent en pyramide : voilà ce qu'il faut."""
    jour(.60, .35)
    tarmac(), aeroport(26)
    Jet().pose((3.4, 12, 3.9), rot(0, 0, -128), 1.75)
    je = jerrican()
    K = 1.18
    P = []
    for l, n in enumerate((4, 3, 2, 1)):
        for i in range(n):
            P.append((V((i - (n - 1) / 2) * .76 * K, 1.0 + .05 * ((i + l) % 2), .16 + l * .93 * K), .06 + .085 * len(P), len(P)))
    L = [copie(je) for _ in P]
    je.location = (0, 0, -500)
    boite((0, 1.0, .08), (4.2, 1.3, .16), bois("palette", (.70, .45, .22), (.48, .27, .10), 2), biseau=.02)
    O, b = Oie(), mecano()
    F = Fumee(60, (.85, .82, .76), .5, .3, 1.4, g=6)
    c = Camera(32)
    T_ = [p[1] + .30 for p in P]

    def image(t):
        for o, (p, t0, i) in zip(L, P):
            h = 5.5 * (1 - LI(t, t0, t0 + .30) ** 2)
            e = t - t0 - .30
            sq = 1 - .20 * math.exp(-9 * e) * math.cos(e * 30) if e > 0 else 1.06
            o.matrix_world = mat4(p + V(0, 0, h), rot(0, 0, 5 * math.sin(i * 7) + 90 * (1 - LI(t, t0, t0 + .3))), (K * (2 - sq), K * (2 - sq), K * sq))
            o.hide_render = bool(t < t0)
        sec = sum(math.exp(-10 * (t - a)) for a in T_ if t > a)
        n = sum(t > a for a in T_)
        haut = (.9, 1.9, 2.9, 3.8)[0 if n < 4 else 1 if n < 7 else 2 if n < 9 else 3]
        O.pose((-1.42, -.55, .48 * 1.45 + .05 * abs(math.sin(t * 20)) * sec), rot(0, 0, -38), 1.45, t, None, cou=(0, .26, .58 + .07 * haut), tete=(-10 - 7 * haut, 0, 0), bec=.2 + .15 * haut, yeux=1.15 + .03 * haut, regard=(.3, .5), vent=.2)
        K2 = 1.8
        b.pose((1.32, -.45, .385 * K2 + .08 * min(1, sec) * abs(math.sin(t * 25))), rot(0, 0, 180 - 30), K2, mele("debout", "victoire", SS(t, 1.05, 1.3)), bouche=.4 + .4 * SS(t, 1.05, 1.3), yeux=1.1, regard=(-.3, .2), sourcil=.2, tete=(-4, 6, 0))
        F.eclate((0, .5, .2), t - T_[9], 2.6, .15, .7, .5, 1.0, .2, .3)
        pose_cam(c, t, (0, (-.3, -7.6, 1.7), (0, .6, 1.35), 31), (1.2, (.0, -8.3, 2.0), (0, .6, 1.55), 31), (d, (.1, -8.0, 2.0), (0, .6, 1.55), 31), tremble=.15 + .5 * min(sec, 1.5))
        return dict(pile=(0, .8, 4.6))
    return image


def livres(d):
    """Le décollage, tout le monde est content."""
    jour(.60, .45, sol=(-.55, -.6, .5))
    tarmac(), aeroport(34)
    bl = uni("bl_p", (.92, .91, .87), .7)
    fige([boite((-40 + 6 * i, 13, .012), (3.2, .35, .012), bl) for i in range(20)], "axe", False)
    foret((60, 90), (-70, 70), 180, 3, (4, 8))
    J, O, b = Jet(), Oie(), mecano()
    F = [Fumee(70, (.95, .90, .82), .5, .4, 1.5, g=5 + i) for i in range(2)]
    c = Camera(31)
    K = 1.95

    def image(t):
        u = t / d
        x, m = -8.5 + 12.5 * u ** 1.15, SS(t, .15, 1.0)
        z = 3.95 + 7.6 * max(0, u - .10) ** 1.45
        M = J.pose((x, 13.5 - 2.0 * u, z), rot(0, 0, 10) @ rot(0, -16 * m, 0), 1.72, (t * 50, t * 50), 1 - .0 * u)
        for i, f in enumerate(F):
            q = M @ Vector((Jet.MOT[0] - 1.7, (-1, 1)[i] * Jet.MOT[1], Jet.MOT[2]))
            f.jet(tuple(q), (-15, 0, -1.5), t + 1, .7, .15, 1.1, .5, .09)
        h = abs(math.sin(t * 7))
        co = .09 * math.sin(t * 15)
        b.pose((.72, -.4, .385 * K + .06 * h), rot(0, 0, 180 + 24), K, ((-.30 + co, .05, .52), (.22, .20, .20), (-.085, .0, -.33), (.085, 0, -.33)), bouche=.65, yeux=1.05, regard=(.1, 0), sourcil=.1, tete=(0, 6 * math.sin(t * 6), 0))
        bt = O.bat(t, 3.2, 34)
        O.pose((-1.45 + .75 * u, 1.0 - .9 * u, .95 + 1.0 * u + .10 * math.sin(t * 20)), rot(0, 0, -72) @ rot(12, 0, 0), 1.45, t, bt, cou=(0, .62, .28), tete=(0, 0, 26), bec=.4 + .3 * math.sin(t * 14), yeux=1.15, pattes=(50 + 30 * math.sin(t * 22), 50 - 30 * math.sin(t * 22)), vent=1)
        pose_cam(c, t, (0, (-.2, -7.4, 1.5), (-.15, 2, 2.35), 31), (d, (.25, -7.0, 1.45), (.05, 2, 2.75), 31), tremble=.3)
        return dict(avion=tuple(M @ Vector((0, 0, 1))))
    return image


# ------------------------------------------------------------------ 6 : une livre, moins d'un demi-kilo
def livre(d, pose1=.16, pose2=.62):
    rendu(.55, diffus=1)
    studio(haut=(.02, .28, .32), bas=(.005, .08, .10), amb=(.55, .75, .8), force=.55, lueur=(.95, .42, .06), centre=(0, 1, .08), large=2.2)
    panneau((-4, -5, 6), (0, 0, 1.4), 4, 620, (1, .92, .80)), panneau((4.5, 1.5, 4), (0, 0, 1.4), 3, 420, (1, .62, .25)), panneau((0, -6, .5), (0, 0, 1), 3, 90, (.6, .9, 1))
    la = metal("laiton_b", (.95, .60, .18), .20, 0, .12)
    ac = metal("acier_b", (.80, .82, .85), .18, 0, .1)
    disque(30, uni("table_b", (.02, .17, .19), .35, Coat_Weight=.5))
    revolution([(0, 0), (.95, 0), (.95, .10), (.60, .20), (.14, .34), (.09, .6), (.085, 2.75), (.15, 2.8), (.15, 2.95), (.0, 3.1)], la, cotes=56)
    sphere((0, 0, 3.18), .14, la)
    fl = famille("fleau", [tube([(-1.45, 0, .0), (-.7, 0, .09), (0, 0, .12), (.7, 0, .09), (1.45, 0, .0)], [.035, .055, .08, .055, .035], la, cotes=12), sphere((0, -.02, .1), .13, la), tube([(0, -.16, .1), (0, -.16, -.75)], [.03, .006], uni("aig_b", (1, .2, .02), .3), cotes=8), sphere((-1.45, 0, 0), .06, la, s=16), sphere((1.45, 0, 0), .06, la, s=16)])
    PL = []
    for _ in range(2):
        L = [revolution([(0, -.10), (.35, -.085), (.62, .0), (.66, .03), (.60, .02), (.33, -.06), (0, -.075)], la, cotes=56)]
        L += [tube([(.60 * math.cos(a), .60 * math.sin(a), .02), (0, 0, 1.45)], .010, la, cotes=5) for a in (.5, 2.6, 4.71)]
        PL.append(famille("plateau", L))
    wg, wp = poids(1.0, ac, "demi"), poids(.965, uni("fonte_b", (1.0, .25, .02), .25, Coat_Weight=.8), "livre_p")
    O = Oie()
    c = Camera(34)
    tp = d - .62

    def image(t):
        def f(t0):
            return t - t0
        # inclinaison : + = le demi-kilo (à droite) descend
        a = 0.0
        e1, e2, e3 = t - pose1, t - pose2, t - tp
        if e1 > 0:
            a = -15 * (1 - math.exp(-6 * e1) * math.cos(e1 * 10))
        if e2 > 0:
            a += 23 * (1 - math.exp(-4.5 * e2) * math.cos(e2 * 9))
        fl.matrix_world = mat4((0, 0, 2.86), rot(0, a, 0))
        P = [np.array(fl.matrix_world @ Vector((s * 1.45, 0, 0))) for s in (-1, 1)]
        for o, p in zip(PL, P):
            o.matrix_world = mat4(p - V(0, 0, 1.45))
        for o, p, e in ((wp, P[0], e1), (wg, P[1], e2)):
            o.matrix_world = mat4(p - V(0, 0, 1.52) + V(0, 0, 3.0 * LI(-e, 0, .25) ** .8), None, 1.0)
            o.hide_render = bool(e < -.25)
        k = SS(t, pose2 + .05, pose2 + .35)
        O.pose((0, -1.35, .48 * .98), rot(0, 0, 180), .98, t, None, cou=(MIX(-.16, .20, k) * (e1 > -.2), .26, .46 - .05 * k), tete=(4, 14 * (k - .5) * 2, MIX(28, -30, k)), bec=.15 + .4 * (e2 > .25), yeux=1.2, regard=(MIX(-.8, .8, k) * -1, .3), vent=.05)
        pose_cam(c, t, (0, (-.35, -7.9, 2.35), (0, 0, 1.55), 33), (d, (.35, -7.2, 2.3), (0, 0, 1.55), 33), tremble=.1 + .5 * math.exp(-9 * abs(e2)))
        return dict(livre=tuple(P[0] + V(0, 0, -1.0)), demi=tuple(P[1] + V(0, 0, -1.0)))
    return image


# ------------------------------------------------------------------ cockpit
class Poste:
    """Poste de pilotage jouet. Avant de l'avion vers +y, tableau à y = 1.05, sièges à y = 0, cloison à y = −1.5."""
    EC = [(-.98, 1.02), (-.50, 1.02), (.0, 1.06), (.50, 1.02), (.98, 1.02), (.0, .66)]

    def __init__(self, devant=True, derriere=True, lum=1.0):
        pa, no, cr = peinture("poste", (.12, .34, .37), .5), uni("poste_n", (.035, .045, .05), .5), uni("poste_c", (.80, .74, .62), .6)
        boite((0, 0, -.03), (3.6, 4, .06), uni("plan_p", (.10, .07, .06), .9))
        for s in (-1, 1):
            boite((s * 1.72, 0, 1.0), (.10, 4, 2.4), pa)
        boite((0, -.3, 2.42), (3.5, 3.4, .10), pa)
        r = np.random.default_rng(3)
        self.v, self.ec = [], []
        col = [(.15, 1.0, .45), (1, .62, .10), (.25, .75, 1), (1, .25, .08)]
        if derriere:
            boite((0, -1.55, 1.2), (3.6, .08, 2.6), cr)
            boite((0, -1.49, 1.02), (.95, .06, 2.0), uni("porte_p", (.62, .55, .42), .5), biseau=.03)
            sphere((.34, -1.42, 1.0), .05, metal("poi_p", (.85, .8, .6), .2), s=16)
            for s in (-1, 1):                                                 # armoires à voyants
                boite((s * 1.14, -1.47, 1.35), (.95, .08, 1.55), pa, biseau=.02)
                for i in range(5):
                    for j in range(7):
                        o = sphere((s * 1.14 - .34 + .17 * i, -1.42, .72 + .20 * j), .034, brille(f"vo{i}{j}{s}", col[r.integers(4)], 1.6), s=10)
                        self.v.append(o)
        if devant:
            tb = boite((0, 1.22, .80), (3.3, .30, .98), no, biseau=.06)
            boite((0, 1.10, 1.36), (3.3, .55, .09), uni("casq_t", (.06, .045, .04), .9), biseau=.03)
            for i, (x, z) in enumerate(self.EC):
                w = .40 if i != 5 else .44
                boite((x, 1.055, z), (w + .06, .04, .36), uni("cad_e", (.16, .17, .18), .4), biseau=.015)
                boite((x, 1.045, z), (w, .03, .30), uni("dalle_e", (.008, .012, .014), .08, Coat_Weight=1))
                self.ec.append(self.ecran(i, x, z, w))
            for i in range(12):
                o = revolution([(0, .03), (.030, .03), (.034, 0)], uni("bout_p", (.75, .72, .66), .4), cotes=14)
                o.rotation_euler, o.location = (math.pi / 2, 0, 0), (-1.24 + .225 * i, 1.06, .46)
            self.vp = [sphere((-.60 + .24 * i, 1.05, 1.275), .030, brille(f"vp{i}", col[i % 4], 2.2), s=10) for i in range(6)]
            # montants du pare-brise
            mo = uni("mont", (.16, .30, .32), .5)
            for x0, x1 in ((0, 0), (-.95, -1.0), (.95, 1.0)):
                tube([(x0, 1.34, 1.36), (x1 * .96, 1.05, 2.45)], .060, mo, cotes=10)
            tube([(-1.75, 1.36, 1.40), (1.75, 1.36, 1.40)], .05, mo, cotes=10)
        # console et manettes
        boite((0, .62, .42), (.42, .85, .55), no, biseau=.05)
        for i in range(2):
            tube([(-.08 + .16 * i, .60, .68), (-.08 + .16 * i, .52, .90)], .02, metal("man", (.8, .8, .8), .2), cotes=8)
            boite((-.08 + .16 * i, .51, .92), (.11, .06, .08), uni("man_b", (1, .25, .02), .3), biseau=.02)
        ro = uni("sieg_p", (.62, .20, .05), .8)
        for x in (-.68, .68):
            boite((x, -.02, .36), (.58, .56, .16), ro, biseau=.06), boite((x, -.32, .78), (.56, .16, .80), ro, biseau=.06), boite((x, -.33, 1.30), (.34, .13, .22), ro, biseau=.05)
        self.vol = []
        for x in (-.68, .68):
            W = [tube([(0, .30, .30), (0, .10, .74)], .032, no, cotes=10), tube([(-.22, .07, .92), (-.20, .08, .78), (0, .09, .74), (.20, .08, .78), (.22, .07, .92)], .030, no, cotes=10)]
            v = famille("volant", W)
            v.location = (x, .30, 0)
            self.vol.append(v)

    def ecran(self, i, x, z, w):
        L = []
        y = 1.026
        v, c, o, b = (brille(f"e{k}", q, 1.7) for k, q in (("v", (.12, 1.0, .40)), ("c", (.10, .75, 1.0)), ("o", (1.0, .50, .05)), ("b", (.9, .95, 1))))
        P = lambda a, q, m: L.append(maillage("trait", [(x + a[0], y, z + a[1]), (x + q[0], y, z + a[1]), (x + q[0], y, z + q[1]), (x + a[0], y, z + q[1])], [(0, 1, 2, 3)], m, lisse=False))
        if i in (1, 3):                                                       # horizon artificiel
            P((-.13, 0), (.13, .12), c), P((-.13, -.12), (.13, 0), o), P((-.05, -.008), (.05, .008), b)
        elif i in (0, 4):
            a = np.linspace(0, 2 * np.pi, 33)
            L.append(tube(np.stack([x + .11 * np.cos(a), 0 * a + y, z + .11 * np.sin(a)], 1), .006, v, cotes=5))
            L.append(tube([(x, y, z), (x + .07, y, z + .06)], .008, o, cotes=5))
        else:
            for j in range(5):
                h = .05 + .035 * ((j * 3 + i) % 5)
                P((-.15 + .065 * j, -.11), (-.11 + .065 * j, -.11 + h), (v, c, o)[j % 3])
        return fige(L, f"ecran{i}", False)


ASSIS_P = ((-.14, .33, .17), (.14, .33, .17), (-.09, .30, -.14), (.09, .30, -.14))


def copilote(nom="cop"):
    b = equipage(nom, (.10, .05, .02), (.42, .22, .12), casque=True)
    return b


def alarme(d, sonne=.95):
    """Vus depuis le tableau de bord : café, et soudain la lampe rouge."""
    rendu(.75, diffus=1)
    m = Mat("amb_p", monde=True)
    m.t.links.new(m.n("Background", (.55, .75, 1.0), .55), m.sortie.inputs[0])
    Poste(devant=False)
    A, B, O = commandant(), copilote(), Oie()
    panneau((-1.2, 3.4, 3.0), (0, 0, 1), 2.4, 95, (1, .90, .74))
    lr = lampe((.0, .7, 2.1), 0, (1, .03, .01), .25)
    no = uni("socle_l", (.08, .08, .09), .5)
    revolution([(0, 2.37), (.17, 2.37), (.17, 2.30), (0, 2.30)], no, cotes=32).location = (0, .15, 0)
    gy = famille("gyro", [revolution([(0, 0), (.11, .02), (.13, .10), (.13, .20), (0, .20)], brille("gyro_r", (1.0, .02, .008), 3.2), cotes=32)])
    gy.location = (0, .15, 2.10)
    gm = gy.children[0].data.materials[0]
    cone = maillage("faisceau", np.zeros((48, 3)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(23)], brille("fais", (1, .05, .02), 1.6, "op"), attrs=("op",))
    ta = []
    for i in range(2):
        m_ = uni("gobelet", (.96, .93, .84), .4)
        ta.append(famille("gob", [revolution([(0, 0), (.055, 0), (.070, .15), (.062, .15), (.050, .02), (0, .02)], m_, cotes=24), revolution([(.058, .05), (.0655, .10)], uni("gob_o", ORA, .4), cotes=24), revolution([(0, .125), (.06, .125)], uni("cafe_g", (.10, .035, .01), .1), cotes=20)]))
    G = Points("gouttes_c", 40, uni("cafe_v", (.16, .055, .015), .15, Coat_Weight=1))
    k = np.random.default_rng(3)
    vg = k.normal(0, 1, (40, 3)) * [.5, .3, .5] + [0, .5, 1.6]
    c = Camera(30)
    K = 1.28

    def image(t):
        e = t - sonne
        s = SS(e, -.02, .10)
        n = gm.node_tree.nodes
        for q in n:
            if q.type == "EMISSION":
                q.inputs[1].default_value = .12 + (3.0 + 2.2 * math.sin(t * 22)) * s
        lr.data.energy = (70 + 60 * math.sin(t * 22)) * s
        an = t * 9
        u = np.linspace(-.30, .30, 24)
        R = np.stack([np.cos(an + u), np.sin(an + u), 0 * u], 1)
        P = np.stack([V(0, .15, 2.20) + .14 * R, V(0, .15, 2.20) + 1.9 * R - V(0, 0, .2)], 1).reshape(-1, 3)
        bouge(cone, P, op=np.stack([.30 * s * np.cos(u / .30 * 1.5), 0 * u], 1).ravel())
        sau = .10 * math.exp(-5 * e) * abs(math.sin(e * 14)) if e > 0 else 0
        for i, (b, x, f) in enumerate(((A, .68, 0), (B, -.68, 1.1))):         # face à la caméra : le commandant est à sa place, à gauche de l'avion
            x = -x
            bois_ = (.5 + .5 * math.sin(t * 5 + f * 2)) * (1 - s) if i == 0 else .25 * (1 - s)
            md = MIX(MIX(V(.13, .28, .16), V(.05, .22, .36), bois_), V(.34, .10, .46), s)
            mg = MIX(V(-.14, .30, .05), V(-.34, .10, .44), s)
            p = V(x, -.02, .53 + sau)
            b.pose(p, rot(0, 0, 0), K, (mg, md, *ASSIS_P[2:]), bouche=.15 + .75 * s, yeux=.95 + .35 * s, regard=((-.5 if i == 0 else .5) * (1 - s), .6 * s), sourcil=.9 * s, tete=(-8 * s, 0, (18 if i else -18) * (1 - s)))
            q = p + np.array(md) * K
            ta[i].matrix_world = mat4(q + V(0, .07, -.06 + .3 * s), rot(-30 * bois_ + 40 * s, 30 * s, 0), 1.2)
        kk = min(1, max(0, e) * 3)
        O.pose((0, -.55, .78 + sau * 1.4), rot(0, 0, 0), 1.0, t, ((20 + 20 * math.sin(t * 24), 30) if s > .4 else None), cou=(0, .30, .46 + .10 * s), tete=(-12 * s, 6 * math.sin(t * 4) * (1 - s), 0), bec=.15 + .75 * s, yeux=.72 + .55 * s, regard=(0, .6 * s), vent=.0)
        ee = max(0, e)
        G.pose(V(-.5, .3, 1.15) + vg * ee - V(0, 0, 4.0) * ee ** 2 + np.array([[0, 0, 0], [1.0, 0, 0]])[np.arange(40) % 2], .016 * (e > 0))
        pose_cam(c, t, (0, (.10, 4.6, 1.55), (0, 0, 1.16), 31), (sonne, (.02, 4.2, 1.5), (0, 0, 1.20), 31), (d, (-.05, 3.7, 1.5), (0, 0, 1.26), 31), tremble=.1 + 1.0 * s)
        return dict(lampe=(0, .15, 2.2))
    return image


# ------------------------------------------------------------------ 7b : un moteur s'éteint, puis l'autre
def moteurs(d, t1=1.00, t2=1.66):
    rendu(.55, diffus=1)
    ciel(sol=(.5, .8, .35), zenith=(.01, .09, .40), horizon=(.95, .55, .42), bas=(.55, .42, .55), nuages=.3, ech=.8, force=1.05, halo=.7, teinte_nuage=(1, .82, .74))
    soleil((.55, .35, -.55), 4.4, (1, .86, .68), .02), soleil((-.3, .8, .25), 1.6, (.60, .66, 1.0), .3)
    from pilote import Mer
    J, O = Jet(roues=False), Oie()
    N = Mer(26, 11, z=(-16, -7), y=(4, 60), r=(2.5, 5), L=90, clair=(1, .90, .84), ombre=(.70, .52, .66))
    fl = [Points(f"flam{i}", 46, brille(f"flam{i}", (1.0, .45, .08), 5.0, "op")) for i in range(2)]
    coe = [revolution([(.27, 0), (.24, .5), (.14, 1.1), (.001, 1.7)], brille(f"coe{i}", (1.0, .62, .18), 3.0, "op"), cotes=28) for i in range(2)]
    for o in coe:
        o.data.attributes.new("op", "FLOAT", "POINT")
    F = [Fumee(90, (.07, .065, .08), .75, .05, 1.5, g=8 + i) for i in range(2)]
    rg = np.random.default_rng(2).random((46, 4))
    c = Camera(30)

    def image(t):
        R = rot(0, 0, 90 + 12) @ rot(1.5 * math.sin(t * 2), -2 - 3 * SS(t, t2, d), 0)
        M = J.pose((0, 1 + .0 * t, .6 - .35 * SS(t, t2, d)), R, .95, (t * 40 if t < t1 else t1 * 40 + 6 * OUT(LI(t, t1, t1 + .9)), -(t * 40 if t < t2 else t2 * 40 + 6 * OUT(LI(t, t2, t2 + .9)))))
        for o, _, y, z in N.T:
            pass
        N.pose(0, 0)
        for o, u, y, z in N.T:                                                # les nuages viennent vers nous
            o.location = ((u - .5) * 75, ((y / 70 - t * .11) % 1) * 110 - 6, z)
        for i, t0 in enumerate((t1, t2)):
            s = (-1, 1)[i] * 1                                                # moteur gauche puis droit, à l'image
            hoq = 1.0 if t < t0 - .35 else (.25 + .75 * (math.sin(t * 46) > -.1)) * (1 - LI(t, t0 - .02, t0 + .04))
            q = M @ Vector((Jet.MOT[0] - 1.05, -s * Jet.MOT[1], Jet.MOT[2]))
            ax = (M.to_3x3() @ Vector((-1, 0, 0))).normalized()
            Q = ax.to_track_quat("Z", "Y").to_matrix()
            coe[i].matrix_world = mat4(q, Q, (1, 1, .9 + .15 * math.sin(t * 60 + i)))
            bouge(coe[i], op=np.full(len(coe[i].data.vertices), .85 * hoq))
            a = (rg[:, 0] + t * 5) % 1
            P = np.array(q) + np.array(ax)[None] * (a * 2.4)[:, None] + (rg[:, 1:] - .5) * (.34 * (1 - a) + .05)[:, None]
            fl[i].pose(P, .07 * (1 - a) * (hoq > .05), op=.5 * hoq * (1 - a))
            F[i].jet(tuple(q), tuple(np.array(ax) * 5.5), t + 0, .9, .12, .62, 1.0 * (t > t0 - .05), .16, t0 - .05, t0 + .55)
        bt = O.bat(t, 2.8, 30)
        k = SS(t, t2 - .15, t2 + .1)
        O.pose((-.25 + .15 * math.sin(t * 2), -2.6, -1.95 + .06 * math.sin(t * 17)), rot(0, 0, 8) @ rot(6, 0, 0), 1.05, t, bt, cou=(0, .55, .34), tete=(-10, 0, MIX(38, -42, k)), bec=.2 + .6 * (t > t1), yeux=1.2, pattes=(75, 75), vent=1)
        pose_cam(c, t, (0, (.3, -10.6, 2.1), (0, 1, -.15), 31), (d, (-.3, -9.6, 1.8), (0, 1, -.15), 31), tremble=.35)
        g, dr = (M @ Vector((.4, -s_ * Jet.MOT[1], Jet.MOT[2])) for s_ in (-1, 1))
        return dict(gauche=tuple(g), droite=tuple(dr))
    return image


# ------------------------------------------------------------------ 8 : écrans noirs, silence
def noir(d, t0=.08, silence=1.02):
    rendu(.85, diffus=1)
    ciel(sol=(.1, .9, .3), zenith=(.02, .07, .30), horizon=(.75, .42, .40), bas=(.35, .28, .42), nuages=.55, ech=.8, force=.95, halo=.5, ambiance=.28, teinte_nuage=(.95, .72, .70))
    P = Poste(derriere=False)
    A, B, O = commandant(), copilote(), Oie()
    la = lampe((0, .55, 1.15), 22, (.45, 1.0, .75), .3)
    panneau((0, 2.9, 2.9), (0, 0, 1), 2.0, 60, (.80, .74, 1.0))
    panneau((-1.5, -2.6, 2.1), (0, .4, 1), 1.4, 16, (.55, .70, 1))
    ts = [t0 + .10 * i for i in (0, 2, 3, 1, 4, 5)]
    c = Camera(30)
    K = 1.28

    def image(t):
        n = 0
        for o, q in zip(P.ec, ts):
            al = t < q or (q + .05 < t < q + .09)
            n += al
            o.hide_render = not al
        for i, o in enumerate(P.vp):
            o.hide_render = bool(t > t0 + .25 + .07 * i)
        la.data.energy = 3.6 * n
        k = SS(t, silence - .05, silence + .30)
        st = math.exp(-8 * max(0, t - t0)) * (t > t0)
        for i, (b, x) in enumerate(((A, -.68), (B, .68))):
            s = -1 if x > 0 else 1                                            # il se tourne vers l'autre
            b.pose((x, -.02, .53 + .02 * st), rot(0, 0, 0), K, (ASSIS_P[0], ASSIS_P[1], *ASSIS_P[2:]), bouche=.25, yeux=1.3, regard=(s * .5 * k, 0), sourcil=.8, tete=(0, 0, -s * 88 * k))
        O.pose((0, -.62, .88), rot(0, 0, 0), 1.02, t, None, cou=(0, .26 - .10 * k, .46), tete=(4 * k, 0, 172 * SS(t, silence + .05, silence + .42)), bec=.30 * k, yeux=1.25, vent=0)
        pose_cam(c, t, (0, (.05, -4.2, 1.62), (0, .4, 1.14), 31), (d, (.0, -3.6, 1.58), (0, .4, 1.14), 31), tremble=.1)
        return dict(ecran=(0, 1.0, 1.1))
    return image


ORDRE = dict(fonce=1, canada=2, bord=(2, 1.75), oubli=3, jauge=4, kilos=5, livres=(5, 1.75), livre=6, alarme=7, moteurs=(7, 1.62), noir=8, planeur=9, plane=10, circuit=11, travers=12, velos=13, touche=14, arret=(14, 2.35), camion=16)

SCENES = {k: globals().get(k) for k in ORDRE}
