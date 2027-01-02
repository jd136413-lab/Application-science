"""1983 : l'avion de ligne en panne sèche qui plane jusqu'à un circuit. Jouets, pas à l'échelle, sans marque ni vraie personne.
Fil rouge : une oie du Canada avec écharpe et lunettes d'aviateur, dans tous les plans. Avion : nez vers +x ; oie et bonshommes : vers +y."""
from decor import *
from pilote import equipage, casquette, coiffe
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
        for s in (-1, 1):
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
        for s in (-1, 1):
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
                self.lun += [st(r, (s * .052, .088, .135), None, (-.95, 0, 0)), st(sphere((0, 0, 0), .044, lv, s=20), (s * .052, .088, .135), (1, 1, .45), (-.95, 0, 0))]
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
    ciel(sol=(.5, .8, .2), zenith=(.03, .24, .62), horizon=(1.0, .66, .34), bas=(.42, .36, .22), nuages=nuages, ech=.8, force=1.1, halo=.6, teinte_nuage=(1, .84, .68))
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
    be = m.melange(m.plage(m.bruit(p, .5, 6, .6), .35, .68), (.24, .235, .23), (.36, .35, .33))
    tr = m.bruit(m.n("Mapping", p, Scale=(2.2, .05, 1)), 1.0, 3, .6)                                 # traces de pneus
    be = m.melange(m.math("MULTIPLY", m.plage(tr, .52, .66), .6), be, (.07, .068, .068))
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
    sol(mat_terrain(5.2), 0, 400)
    lignes(5.2, 12, 7, 2)
    vibreurs(-5.3, -6, 46), vibreurs(5.3, -6, 46)
    foret((75, 120), (-90, 90), 240, 3, (4, 8), 7)
    J, O = Jet(), Oie()
    O2 = Oie("oie2")
    # public de dos, au premier plan et sur les côtés
    F = figurants(6, 2, ["joues", "victoire", "joues"])
    r = np.random.default_rng(5)
    gens = []
    for i, (x, y) in enumerate([(-2.45, -2.9), (2.55, -3.0), (-3.5, -1.2), (3.6, -1.0), (-4.6, 1.4), (4.6, 1.8), (-6.5, 4), (6.6, 5), (-6.9, 8), (7.0, 9.5), (-6.7, 13), (6.8, 14), (-7.1, 19), (7.0, 20)]):
        gens.append((copie(F[i % 6]), x, y, r.uniform(0, 1), 1.55 * r.uniform(.9, 1.12)))
    P = [pneus(4, .36, i % 2) for i in range(2)]
    for i in range(14):
        s = (-1, 1)[i % 2]
        copie(P[i % 2], mat4((s * 6.1, 2 + 3.2 * (i // 2), 0), rot(0, 0, i * 40)))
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
            y = 31 - 13.5 * u ** 1.15
            M = J.pose((.25 * math.sin(t * 2.2), y, 8.3 - 2.0 * u), rot(0, 0, -90) @ rot(2.2 * math.sin(t * 2.6), -4, 0), 1.62, (t * 1.2, -t * 1.0), .55)
        else:
            e = t - coupe_
            M = J.pose((0, 400, 120), rot(0, 0, -90) @ rot(1.5 * math.sin(t * 3), -3, 0), 1.62, (1.1 * (1 - math.exp(-3.2 * e)), 0), .55)
        for i, (o, x, yy, f, k) in enumerate(gens):
            h = .10 * abs(math.sin(t * 6 + f * 6))
            o.matrix_world = mat4((x, yy, h * (i > 1)), rot(0, 0, 8 * math.sin(f * 9) + (-4 if x > 0 else 4)), k)
        for f, i in DR:
            f(t + i * .4)
        pose_kart(K1, (-2.5, 4.6, 0), 14, tete=(-22, 0, -12), membres=((-.16, .17, .42), (.16, .17, .42), (-.13, .36, -.05), (.13, .36, -.05)))
        pose_kart(K2, (2.6, 6.4, 0), -16, tete=(-22, 0, 12), membres=((-.11, .31, .24), (.30, .16, .48), (-.13, .36, -.05), (.13, .36, -.05)))
        # l'oie sur la pile de pneus : elle regarde l'avion, puis se retourne vers nous
        tr = BACK(LI(t, .55, .95))
        O.pose((-.05, -3.3, 1.32 + .05 * abs(math.sin(t * 9))), rot(0, 0, 10 + 165 * tr), 1.15, t, None, cou=(0, .30, .56 + .05 * math.sin(t * 9)), tete=(-14 * (1 - tr), 0, 0), bec=.75 * tr * (.6 + .4 * math.sin(t * 20)), yeux=1.25, vent=.45)
        q = np.array(M @ Vector((Jet.MOT[0], -Jet.MOT[1], Jet.MOT[2])))
        pe = 1.0
        O2.pose(q + V(.05, -.1, .97 + .55 * pe), rot(0, 0, 180) @ rot(-20, 0, 0), 1.2, t, None, cou=(.0, .52, .18 + .03 * math.sin(t * 8)), tete=(38, 10 * math.sin(t * 5), 0), bec=.35 + .3 * math.sin(t * 14), yeux=1.2, regard=(0, -.5), vent=.9)
        if t < coupe_:
            pose_cam(c, t, (0, (.0, -9.6, 1.75), (.0, 6, 3.55), 27), (coupe_, (.1, -8.7, 1.65), (.0, 6, 3.35), 27), tremble=.35 + .5 * u)
            fum.p.pose(np.zeros((40, 3)), 0, op=0)
        else:
            e = t - coupe_
            fum.jet(q + V(.0, 1.2, .0), (0, 3.0, .5), e + 2, .9, .2, .7, .8, .25)
            c.pose(q + V(-1.5 + .5 * e, -4.1 + .5 * e, .55), q + V(.05, 0, .42), focale=30, tremble=.5, t=t)
        return dict(avion=(0, 20, 7), moteur=tuple(q))
    return image


ORDRE = dict(fonce=1, canada=2, bord=(2, 1.75), oubli=3, jauge=4, kilos=5, livres=(5, 1.75), livre=6, alarme=7, moteurs=(7, 1.62), noir=8, planeur=9, plane=10, circuit=11, travers=12, velos=13, touche=14, arret=(14, 2.35), camion=16)

SCENES = {k: globals().get(k) for k in ORDRE}
