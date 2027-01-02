"""Le gratte-ciel réparé en secret (New York, 1978). Fil rouge : un pigeon de chantier, casque jaune, qui a tout vu.
Jouets, pas à l'échelle ; le vent vient toujours de la gauche."""
from decor import *

ORDRE = dict(penche=1, quatre=2, eglise=3, etudiant=4, calcul=5, vent=6, boulon=7, renverse=8, seize=(8, 1.63), nuit=9, soudeur=(9, 1.02), matin=10, officiel=(10, 1.85),
             ouragan=11, police=12, large=13, greve=14, public=(14, 1.72), attends=15, recalcul=16, monter=17)

JAUNE, TAXI, ORANGE, SARCELLE, CREME, BRIQUE = (1.0, .62, .01), (1.0, .55, .01), (1.0, .28, .02), (.01, .36, .40), (.93, .80, .58), (.58, .16, .08)
LG, ZC, HT = .95, 4.45, 5.25                                                 # haut des pieds, début du toit en pente, sommet (largeur 1)


# ------------------------------------------------------------------ outils
def mat4(p=(0, 0, 0), R=None, k=1.0):
    k = (k, k, k) if np.isscalar(k) else k
    return Matrix.Translation(Vector([float(x) for x in p])) @ (R or rot()).to_4x4() @ Matrix.Diagonal((*k, 1))


def famille(nom, L):
    e = lier(bpy.data.objects.new(nom, None))
    for o in L:
        o.parent = e
    return e


def copie(e):
    """Copie d'une famille d'objets, maillages partagés (très léger)."""
    n = lier(bpy.data.objects.new(e.name, None))
    for c in e.children:
        o = lier(bpy.data.objects.new(c.name, c.data))
        o.matrix_basis = c.matrix_basis.copy()
        for m in c.modifiers:
            if m.type == "BEVEL":
                b = o.modifiers.new("b", "BEVEL")
                b.width, b.segments = m.width, m.segments
        o.parent = n
    return n


def montre(e, oui):
    for o in [e] + list(e.children_recursive):
        o.hide_render = not oui


def nu(b):
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    return b


def jour(expo=.38, zen=(.015, .21, .55), hor=(.42, .78, .92), nua=.35, s=(.5, .6, -.62), chaud=(1, .90, .74), force=4.5, sol_=(-.5, -.4, .6), teinte=(1, 1, 1), bas=(.40, .40, .40), fc=1.1):
    rendu(expo)
    ciel(sol=sol_, zenith=zen, horizon=hor, bas=bas, nuages=nua, ech=.9, force=fc, teinte_nuage=teinte)
    soleil(s, force, chaud, .02)
    soleil((-s[0], .35, -.15), 1.0, (.55, .74, 1), .4)


# ------------------------------------------------------------------ le gratte-ciel
class Gratte:
    """59 étages : 4 pieds au milieu des côtés, bandes d'aluminium et de vitres, toit en pente. Largeur 1, pieds en z = 0. Peut plier."""

    def __init__(self, nuit=0.0, os_=False, coeur=True, teinte=(.62, .67, .72)):
        m = Mat("alu_t")
        r0 = m.attr("r0", True)
        q = m.n("SeparateXYZ", r0, sortie=None).outputs
        h = m.math("ADD", q[0], q[1])
        j = m.plage(m.math("ABSOLUTE", m.math("SUBTRACT", m.math("FRACT", m.math("MULTIPLY", h, 12.0)), .5)), .47, .49)
        b = m.bruit(r0, 3.0, 4)
        c = m.melange(m.plage(b, .35, .7), teinte, tuple(x * .82 for x in teinte))
        c = m.melange(m.math("MULTIPLY", j, .5), c, (.12, .14, .17))
        self.vg = m.n("Value", sortie=None)
        self.vx, self.vy, self.vo = (m.n("Value", sortie=None) for _ in range(3))
        fx = m.math("MULTIPLY", m.plage(q[0], -.478, -.482), self.vx.outputs[0])
        fy = m.math("MULTIPLY", m.plage(q[1], -.478, -.482), self.vy.outputs[0])
        ro = m.math("MAXIMUM", fx, fy)
        ve = self.vg.outputs[0]
        ec = m.melange(m.plage(ve, 0, .01), (1, .05, .015), (.05, .9, .30))
        ef = m.math("MAXIMUM", ro, ve)
        al = m.m
        m.fin(m.principe(m.melange(m.math("MULTIPLY", ef, .75), c, ec), .30, .55, emission=ec, force=m.math("MULTIPLY", ef, .55)))
        g = Mat("vitre_t")
        r0 = g.attr("r0", True)
        q = g.n("SeparateXYZ", r0, sortie=None).outputs
        h = g.math("MULTIPLY", g.math("ADD", q[0], q[1]), 24.0)
        me = g.plage(g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", h), .5)), .41, .44)
        ce = g.n("CombineXYZ", g.math("FLOOR", h), g.math("FLOOR", g.math("MULTIPLY", g.math("SUBTRACT", q[2], LG), 1 / .07)), g.math("FLOOR", g.math("MULTIPLY", q[0], 1.9)))
        w = g.n("TexWhiteNoise", ce, sortie=0)
        c = g.melange(w, (.006, .045, .075), (.02, .12, .18))
        c = g.melange(me, c, (.40, .44, .48))
        self.gx, self.gy, self.gg = (g.n("Value", sortie=None) for _ in range(3))
        fx = g.math("MULTIPLY", g.plage(q[0], -.478, -.482), self.gx.outputs[0])
        fy = g.math("MULTIPLY", g.plage(q[1], -.478, -.482), self.gy.outputs[0])
        ef = g.math("MAXIMUM", g.math("MAXIMUM", fx, fy), self.gg.outputs[0])
        ec = g.melange(g.plage(self.gg.outputs[0], 0, .01), (1, .05, .015), (.05, .9, .30))
        al_ = g.math("MULTIPLY", g.plage(w, 1 - .42 * nuit, 1 - .42 * nuit + .01) if nuit else 0.0, g.math("SUBTRACT", 1.0, me))
        em = g.melange(ef, (1, .66, .26), ec)
        g.fin(g.principe(g.melange(g.math("MULTIPLY", ef, .6), c, ec), .08, .1, emission=em, force=g.math("ADD", g.math("MULTIPLY", al_, 2.6), g.math("MULTIPLY", ef, .7)), Coat_Weight=.8))
        for v in (self.vg, self.vx, self.vy, self.vo, self.gx, self.gy, self.gg):
            v.outputs[0].default_value = 0
        # corps : anneaux carrés empilés
        prof, mi = [(LG, .5)], []
        z, e = LG, .07
        while z < HT - .05:
            haut = z < ZC - .001
            prof += [(z + .030, .5), (z + .030, .486), (z + e, .486), (z + e, .5)]
            mi += [0, 0, 1 if haut or z < ZC + .30 else 0, 0]
            z += e
        y0 = lambda z_, h_: -h_ if z_ <= ZC else -h_ + (z_ - ZC) / (HT - ZC) * .98
        co = [(x, y, z_) for z_, h_ in prof for x, y in ((-h_, y0(z_, h_)), (h_, y0(z_, h_)), (h_, h_), (-h_, h_))]
        f, mat = [], []
        for i, k in enumerate(mi):
            for s in range(4):
                f.append((i * 4 + s, i * 4 + (s + 1) % 4, (i + 1) * 4 + (s + 1) % 4, (i + 1) * 4 + s))
                mat.append(0 if s == 0 and prof[i][0] >= ZC - .001 else k)
        n = len(prof) * 4
        f += [(3, 2, 1, 0), (n - 4, n - 3, n - 2, n - 1)]
        mat += [0, 0]
        self.O = []

        def ajoute(o, rest=None):
            co_ = np.array(co if rest is None else rest, float)
            if "r0" not in o.data.attributes:
                o.data.attributes.new("r0", "FLOAT_VECTOR", "POINT")
            bouge(o, r0=co_)
            self.O.append([o, co_])
            return o
        o = ajoute(maillage("corps_t", co, f, al, lisse=False))
        o.data.materials.append(g.m)
        o.data.polygons.foreach_set("material_index", np.array(mat, np.int32))
        # pieds
        p = Mat("pied_t")
        r0 = p.attr("r0", True)
        q = p.n("SeparateXYZ", r0, sortie=None).outputs
        j = p.plage(p.math("ABSOLUTE", p.math("SUBTRACT", p.math("FRACT", p.math("MULTIPLY", q[2], 9.0)), .5)), .455, .48)
        a = p.attr("al")
        c = p.melange(p.math("MULTIPLY", j, .55), teinte, (.14, .16, .19))
        ro = p.attr("rg")
        ca = p.melange(ro, (1, .30, .01), (1, .02, .01))
        p.fin(p.principe(p.melange(a, c, ca), .30, .5, emission=ca, force=p.math("MULTIPLY", a, .45)))
        self.P = []
        w, nz = .115, 12
        zz = np.linspace(0, LG + .01, nz)
        base = np.array([(sx * w, sy * w, z_) for z_ in zz for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        fp = [(i * 4 + s, i * 4 + (s + 1) % 4, (i + 1) * 4 + (s + 1) % 4, (i + 1) * 4 + s) for i in range(nz - 1) for s in range(4)]
        for i in range(4):
            o = maillage(f"pied{i}", base, fp, p.m, lisse=False, attrs=("al", "rg"), vects=("r0",))
            bouge(o, r0=base)
            self.P.append(o)
        self.base = base
        if coeur:
            zz = np.linspace(0, LG + .01, 6)
            b_ = np.array([(sx * .15, sy * .15, z_) for z_ in zz for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            ajoute(maillage("coeur", b_, fp[:20], uni("coeur", (.03, .05, .065), .2), lisse=False), b_)
        self.os = None
        if os_:
            self.mo = Mat("os_t")
            a = self.mo.attr("ch")
            cc = self.mo.melange(a, (1, .42, .03), (1, .03, .01))
            self.mo.fin(self.mo.principe(cc, .35, .2, emission=cc, force=self.mo.math("ADD", .25, self.mo.math("MULTIPLY", a, 1.1))))
            L = []
            for s in range(4):
                R_ = np.array(rot(0, 0, 90 * s))
                T = [np.array([(0, -.515, z_) for z_ in np.linspace(LG, ZC, 25)])]
                et = (ZC - LG) / 6
                for k in range(6):
                    for sg in (-1, 1):
                        u = np.linspace(0, 1, 8)[:, None]
                        T.append(np.array([0, -.515, LG + k * et]) + u * np.array([sg * .49, 0, et]))
                for q_ in T:
                    L.append(tube(q_ @ R_.T, .026, self.mo.m, cotes=6))
            o = fusion(L, "os")
            o.data.attributes.new("ch", "FLOAT", "POINT")
            rest = lit_co(o)
            self.O.append([o, rest])
            self.os = o

    def plie(self, co, pli, d=(1.0, 0.0), exp_=1.15):
        if abs(pli) < 1e-5:
            return co
        h = np.linspace(0, HT + .02, 90)
        a = pli * (h / HT) ** exp_
        dh = np.diff(h)
        X, Z = np.concatenate([[0], np.cumsum(np.sin(a[:-1]) * dh)]), np.concatenate([[0], np.cumsum(np.cos(a[:-1]) * dh)])
        z = co[:, 2]
        A, cx, cz = np.interp(z, h, a), np.interp(z, h, X), np.interp(z, h, Z)
        s = co[:, 0] * d[0] + co[:, 1] * d[1]
        q = cx + s * np.cos(A) - s
        return np.stack([co[:, 0] + q * d[0], co[:, 1] + q * d[1], cz - s * np.sin(A)], 1)

    def pose(self, M, pli=0.0, d=(1.0, 0.0), al=0.0, rg=0.0, coins=0.0, rouge=(0, 0), vert=0.0, ch=0.0, dz=(0, 0, 0, 0)):
        """al : pieds allumés (un nombre ou 4) ; coins : 0 pieds au milieu, 1 aux coins ; rouge : faces −x et −y ; ch : tension des diagonales."""
        for o, r in self.O:
            bouge(o, self.plie(r, pli, d))
            o.matrix_world = M
        al, rg = (np.broadcast_to(np.asarray(x, float), (4,)) for x in (al, rg))
        for i, o in enumerate(self.P):
            m = V(*((0, -1), (1, 0), (0, 1), (-1, 0))[i], 0) * .385
            c = V(*((-1, -1), (1, -1), (1, 1), (-1, 1))[i], 0) * .385
            q = self.base + MIX(m, c, coins) + V(0, 0, dz[i])
            bouge(o, self.plie(q, pli, d), al=np.full(len(q), al[i]), rg=np.full(len(q), rg[i]))
            o.matrix_world = M
        for a, b in ((self.vx, self.gx), (self.vy, self.gy)):
            a.outputs[0].default_value = b.outputs[0].default_value = float(rouge[0] if a is self.vx else rouge[1])
        self.vg.outputs[0].default_value = self.gg.outputs[0].default_value = float(vert)
        if self.os:
            bouge(self.os, ch=np.full(len(self.os.data.vertices), ch))
        self.M, self.pli, self.d = M, pli, d

    def point(self, p):
        """Un point de la tour (repère 1 de large), après pliage et placement."""
        return np.array(self.M @ Vector(self.plie(np.array([p], float), self.pli, self.d)[0]))


def lit_co(o):
    co = np.zeros(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


from arret import fusion, Copies, tasse  # noqa: E402  (outils du film « arret »)


# ------------------------------------------------------------------ le pigeon
class Pigeon:
    """Haut de 1, pattes en z = 0, regarde vers +y. Casque de chantier jaune."""

    def __init__(self, nom="pig", casque=True, vieux=False):
        g, gf, no = uni("pg_gris", (.30, .37, .50), .6), uni("pg_fonce", (.10, .125, .19), .6), uni("pg_noir", (.012, .012, .015), .1)
        bl, orr = uni("pg_blanc", (.95, .95, .95), .15), uni("pg_orange", (1, .24, .03), .4)
        ir = Mat("pg_iris")
        f = ir.n("LayerWeight", .45, sortie=1)
        c = ir.rampe(ir.math("ADD", ir.math("MULTIPLY", f, .8), ir.math("MULTIPLY", ir.bruit(pos(ir, 1, True), 7, 2), .3)), (.1, (.01, .33, .28)), (.45, (.16, .06, .42)), (.85, (.45, .05, .30)))
        ir = ir.fin(ir.principe(c, .28, .35, Coat_Weight=.5))
        self.e = lier(bpy.data.objects.new(nom, None))
        z = (1, 0, 0)
        L = [fuseau([(0, -.40, .30), (0, -.16, .37), (0, .08, .44), (0, .17, .58)], [.10, .215, .235, .15], [.07, .19, .215, .15], g, haut=(0, 0, 1)),
             fuseau([(0, .10, .47), (0, .15, .60), (0, .17, .72)], [.19, .155, .13], [.18, .15, .125], ir, haut=(0, 1, 0), n=20),
             fuseau([(0, -.34, .31), (0, -.52, .25), (0, -.70, .20)], [.09, .12, .15], [.035, .028, .016], gf, haut=(0, 0, 1), n=16)]
        for s in (-1, 1):
            L.append(tube([(s * .095, .0, .26), (s * .095, .01, .13), (s * .095, .0, .02)], .024, orr, cotes=10))
            for a in (-.55, 0, .55, math.pi):
                l = .13 if a != math.pi else .07
                L.append(tube([(s * .095, 0, .02), (s * .095 + l * .6 * math.sin(a), l * .6 * math.cos(a), .028), (s * .095 + l * math.sin(a), l * math.cos(a), .012)], [.022, .020, .010], orr, cotes=8))
        for o in L:
            o.parent = self.e
        self.t = lier(bpy.data.objects.new(nom + "_t", None))
        self.t.parent = self.e
        T = [sphere((0, 0, .09), .155, g, s=40)]
        self.oe, self.pu = [], []
        for s in (-1, 1):
            o = sphere((0, 0, 0), .070, orr, s=24)
            o.location, o.scale = (s * .088, .093, .125), (.75, .75, 1)
            T.append(o)
            o = sphere((0, 0, 0), .062, bl, s=28)
            o.location, o.scale = (s * .092, .104, .125), (.75, .75, 1)
            self.oe.append(o)
            o = sphere((0, 0, 0), .030, no, s=20)
            self.pu.append(o)
            T.append(sphere((s * .026, .165, .088), .026, bl, s=16))
        self.b1 = fuseau([(0, .12, .055), (0, .20, .052), (0, .275, .020)], [.045, .034, .010], [.030, .024, .008], uni("pg_bec", (.16, .13, .13), .35), n=14, cotes=14)
        self.b2 = fuseau([(0, 0, 0), (0, .07, 0), (0, .12, .002)], [.036, .027, .009], [.016, .013, .006], uni("pg_bec2", (.11, .09, .09), .35), n=12, cotes=14)
        T += self.oe + self.pu + [self.b1, self.b2]
        if casque:
            m = uni("pg_casque", JAUNE, .22, Coat_Weight=.8)
            h = revolution([(.195, 0), (.198, .012), (.150, .022), (.148, .055), (.122, .105), (.07, .136), (.001, .146)], m, cotes=44)
            h.location, h.rotation_euler = (0, -.005, .175), (math.radians(6), 0, 0)
            a = fuseau([(0, -.128, .06), (0, -.055, .128), (0, .045, .128), (0, .118, .065)], .020, .018, m, haut=(1, 0, 0))
            a.parent = h
            T.append(h)
            self.casque = h
        if vieux:
            w = uni("pg_barbe", (.95, .95, .95), .9)
            T.append(fuseau([(0, .12, .02), (0, .16, -.10), (0, .12, -.26)], [.085, .075, .01], [.05, .05, .01], w, haut=(0, 1, 0), n=18))
            for s in (-1, 1):
                o = fuseau([(-.05, 0, 0), (0, .01, .018), (.05, 0, -.01)], .018, .014, w, n=10, cotes=10)
                o.location = (s * .09, .145, .205)
                T.append(o)
        for o in T:
            o.parent = self.t
        self.A = []
        for s in (-1, 1):
            a = lier(bpy.data.objects.new(nom + "_a", None))
            a.parent = self.e
            W = [fuseau([(0, .03, .03), (s * .02, -.02, -.14), (0, -.09, -.36), (0, -.13, -.47)], [.028, .038, .028, .010], [.13, .145, .085, .02], g, haut=(0, 1, 0), n=26, cotes=18)]
            for q, zz in enumerate((-.19, -.29)):
                o = fuseau([(s * .018, .07 - q * .03, zz), (s * .030, -.03 - q * .03, zz - .02), (s * .018, -.13 - q * .02, zz - .01)], [.020, .024, .018], [.022, .024, .018], gf, n=10, cotes=10)
                W.append(o)
            for o in W:
                o.parent = a
            self.A.append(a)

    def pose(self, p, R=None, k=1.0, ailes=(0, 0), tete=(0, 0, 0), bec=0.0, yeux=1.0, regard=(0, 0), ecrase=1.0, avance=(0, 0)):
        """ailes : angle levé en degrés (0 repliée, 90 à l'horizontale) ; avance : aile portée devant (0..1)."""
        q = 1 / math.sqrt(max(.2, ecrase))
        self.e.matrix_world = mat4(p, R, (k * q, k * q, k * ecrase))
        for a, s, w, v in zip(self.A, (-1, 1), ailes, avance):
            a.matrix_local = Matrix.Translation((s * (.185 + .02 * min(1, w / 60)), .05 + .06 * v, .585)) @ rot(0, 0, s * 44 * v).to_4x4() @ rot(118 * v, 0, 0).to_4x4() @ rot(0, -s * (w + 4) * (1 - v), 0).to_4x4() @ rot(0, 0, s * 55 * min(1, w / 90) * (1 - v) if w > 1 else 0).to_4x4()
        self.t.matrix_local = Matrix.Translation((0, .175, .715)) @ rot(-tete[0], tete[1], tete[2]).to_4x4()
        for o, u, s in zip(self.oe, self.pu, (-1, 1)):
            o.scale = (.75 * (.9 + .1 * yeux), .75, max(.05, yeux))
            u.location = (s * .100 + .018 * regard[0], .143, .125 + .024 * regard[1])
            u.scale = (1, .55, min(1.0, max(.05, yeux * 1.2)))
        self.b2.matrix_local = Matrix.Translation((0, .125, .035)) @ rot(-34 * bec, 0, 0).to_4x4()

    def tete_monde(self, dz=.12):
        return np.array(self.e.matrix_world @ self.t.matrix_local @ Vector((0, .05, dz)))


# ------------------------------------------------------------------ la ville
def mat_facade(nom, mur, w=.30, h=.42, nuit=0.0, cadre=None, objet=False, rug=.85):
    m = Mat(nom)
    p = pos(m, 1, objet)
    q = m.n("SeparateXYZ", p, sortie=None).outputs
    nz = m.n("SeparateXYZ", m.n("NewGeometry", sortie=1), sortie=2)
    u, v = m.math("MULTIPLY", m.math("ADD", q[0], q[1]), 1 / w), m.math("MULTIPLY", q[2], 1 / h)
    a = m.math("ABSOLUTE", m.math("SUBTRACT", m.math("FRACT", u), .5))
    b = m.math("ABSOLUTE", m.math("SUBTRACT", m.math("FRACT", v), .5))
    fl = m.math("SUBTRACT", 1.0, m.plage(m.math("ABSOLUTE", nz), .4, .5))
    vi = m.math("MULTIPLY", m.math("MULTIPLY", m.plage(a, .29, .27), m.plage(b, .33, .31)), fl)
    ca = m.math("MULTIPLY", m.math("MULTIPLY", m.plage(a, .36, .34), m.plage(b, .40, .38)), fl)
    cr = m.plage(m.math("MINIMUM", a, m.math("ABSOLUTE", m.math("SUBTRACT", b, .02))), .012, .03)
    n_ = m.n("TexWhiteNoise", m.n("CombineXYZ", m.math("FLOOR", u), m.math("FLOOR", v), 0.0), sortie=0)
    g = m.bruit(p, 1.2, 6, .6)
    c = m.melange(m.plage(g, .3, .7), tuple(x * .78 for x in mur), mur)
    c = m.melange(m.math("MULTIPLY", ca, .85), c, cadre or tuple(min(1, x * .55 + .38) for x in mur))
    vit = m.melange(n_, (.010, .045, .075), (.05, .16, .22))
    c = m.melange(m.math("MULTIPLY", vi, cr), c, vit)
    al = m.math("MULTIPLY", m.math("MULTIPLY", vi, cr), m.plage(n_, 1 - .40 * nuit, 1 - .40 * nuit + .01)) if nuit else 0.0
    return m.fin(m.principe(c, m.math("SUBTRACT", rug, m.math("MULTIPLY", vi, rug - .12)), emission=(1, .62, .22), force=m.math("MULTIPLY", al, 2.2) if nuit else 0.0, normale=relief_(m, m.math("SUBTRACT", 0.0, ca), .5, .03)))


MURS = ((.66, .15, .07), (.95, .60, .24), (.85, .30, .09), (.16, .34, .40), (.95, .76, .48), (.45, .15, .14))


def citerne(k=1.0):
    """Le réservoir d'eau des toits de New York."""
    b = bois("citerne", (.44, .24, .11), (.24, .11, .05), 6, axe=2)
    L = [revolution([(0, .5), (.28, .5), (.29, .75), (.28, 1.05), (.30, 1.05), (.0, 1.34)], b, cotes=24)]
    f = uni("citerne_p", (.05, .05, .06), .6)
    for s in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        L.append(tube([(s[0] * .2, s[1] * .2, 0), (s[0] * .2, s[1] * .2, .5)], .022, f, cotes=6))
    for z in (.60, .78, .96):
        L.append(tube([(.292 * math.cos(a), .292 * math.sin(a), z) for a in np.linspace(0, 6.2832, 25)], .010, f, cotes=5))
    return fusion(L, "citerne")


def immeuble(x, y, w, p, h, m, r, cit=None, z=0.0, ville_=None):
    """Immeuble à corniche, parfois en gradins."""
    co = uni("corniche_v", (.80, .68, .50), .8)
    L = [boite((x, y, z + h / 2), (w, p, h), m, biseau=.0), boite((x, y, z + h + .03), (w + .16, p + .16, .10), co, biseau=.02)]
    if h > 5 and r.random() < .7:
        L += [boite((x, y, z + h + .9), (w * .68, p * .68, 1.8), m), boite((x, y, z + h + 1.83), (w * .68 + .12, p * .68 + .12, .08), co)]
        if r.random() < .5:
            L += [boite((x, y, z + h + 2.5), (w * .36, p * .36, 1.3), m), revolution([(.10, 0), (.07, .3), (.02, 1.4), (0, 1.5)], co, cotes=8)]
            L[-1].location = (x, y, z + h + 3.1)
    else:
        L.append(boite((x + w * .2, y + p * .1, z + h + .25), (w * .3, p * .3, .5), m))
        if cit is not None:
            o = lier(bpy.data.objects.new("cit", cit.data))
            o.location, o.rotation_euler = (x - w * .2, y - p * .12, z + h + .08), (0, 0, r.uniform(0, 6))
            o.scale = (r.uniform(.9, 1.3),) * 3
    return L


def ville(nuit=0.0, g=1, libre=4.0, avant=-3.0, fond=34, haut=1.0, cote=17.0):
    """Quartier autour du gratte-ciel (celui-ci en (0, 0), 3 de large) ; rien devant y = avant."""
    r = np.random.default_rng(g)
    M = [mat_facade(f"mur{i}", tuple(x * (.35 if nuit else 1) for x in c), r.uniform(.26, .36), r.uniform(.38, .46), nuit) for i, c in enumerate(MURS)]
    ci = citerne()
    ci.location = (0, 0, -50)
    for x in np.arange(-cote, cote + 1, 3.1):
        for y in np.arange(avant, fond, 3.6):
            if abs(x) < libre and y < libre + .6:
                continue
            w, p = r.uniform(2.1, 2.8), r.uniform(2.2, 3.0)
            h = r.uniform(2.8, 6.2) * (1 + .030 * max(0, y)) * haut
            if r.random() < .14:
                h *= 1.5
            immeuble(x + r.uniform(-.2, .2), y, w, p, h, M[r.integers(len(M))], r, ci if y < 16 else None)
    return M


def chaussee(nuit=0.0, mouille=.25):
    """Rue de long en large devant la tour, trottoirs, passages piétons, place en damier."""
    b = Mat("bitume")
    p = pos(b)
    n_ = b.bruit(p, .7, 6, .6)
    f = 1 - .55 * nuit
    b.fin(b.principe(b.melange(b.plage(n_, .3, .7), (.045 * f, .05 * f, .065 * f), (.10 * f, .105 * f, .12 * f)), b.math("SUBTRACT", .78, b.math("MULTIPLY", b.plage(n_, .5, .62), mouille)), normale=relief_(b, b.bruit(p, 40, 3), .2, .01)))
    sol(b.m, 0, 120)
    d = Mat("dalles")
    p = pos(d)
    br = d.n("TexBrick", Vector=p, Scale=1.0, Color1=(.62 * f, .50 * f, .38 * f), Color2=(.52 * f, .40 * f, .30 * f), Mortar=(.28 * f, .22 * f, .18 * f), Mortar_Size=.018, Brick_Width=.55, Row_Height=.55, props={"offset": 0.0}, sortie=0)
    d.fin(d.principe(br, .65, normale=relief_(d, d.bruit(p, 12, 4), .15, .02)))
    boite((0, .2, .03), (6.6, 6.4, .12), d.m, biseau=.02)
    for x in (-13.5, 13.5):
        boite((x, 6, .02), (17, 18, .10), d.m, biseau=.02)
    bl = uni("peinture_r", (.85 * f, .82 * f, .74 * f), .7)
    for i in range(9):
        for s in (-1, 1):
            boite((s * 4.15, -2.6 + i * .5, .006), (1.1, .24, .012), bl)
    for i in range(-9, 10):
        boite((i * 1.5, -5.6, .006), (.75, .07, .012), uni("ligne_j", (.95 * f, .60 * f, .02), .7) if i == -9 else bpy.data.materials["ligne_j"])
    return b.m


def taxi(coul=TAXI, toit=True):
    from larme import voiture
    e = voiture(coul)
    if toit:
        for o in (boite((.45, 0, 1.78), (.34, .75, .20), uni("lumin", (1, .88, .55), .3, emission=1.6), biseau=.05), boite((.1, -.872, .86), (2.5, .02, .11), damier(), biseau=.0), boite((.1, .872, .86), (2.5, .02, .11), damier())):
            o.parent = e
    return e


def damier():
    if "damier" in bpy.data.materials:
        return bpy.data.materials["damier"]
    m = Mat("damier")
    return m.fin(m.principe(m.n("TexChecker", m.n("TexCoord", sortie=3), (.01, .01, .01), (.95, .95, .92), 18.0, sortie=0), .4))


def reverbere(h=2.6, k=1.0, allume=0.0):
    f = uni("fonte", (.015, .075, .060), .35, .4)
    L = [revolution([(.16, 0), (.16, .08), (.10, .14), (.075, .5), (.05, .6), (.045, h), (.07, h + .03), (0, h + .05)], f, cotes=20),
         tube([(0, 0, h - .02), (.10, 0, h + .22), (.36, 0, h + .30), (.60, 0, h + .24)], .032, f, cotes=8),
         revolution([(.0, .12), (.06, .10), (.17, 0), (.15, -.02), (0, -.02)], f, cotes=24), sphere((.62, 0, h + .13), .10, uni("ampoule", (1, .85, .55), .3, emission=.6 + 5 * allume), s=20)]
    L[2].location = (.62, 0, h + .16)
    return famille("reverbere", L)


def feuilles(n, g=2, taille=.16):
    """Feuilles de papier (journaux) qui volent."""
    u, v = np.meshgrid(np.linspace(-.5, .5, 5), np.linspace(-.5, .5, 5))
    p = maillage("papier", np.stack([u * taille * 1.4, v * taille, .22 * taille * np.sin(u * 4)], -1).reshape(-1, 3), grille(5, 5), uni("papier_v", (.93, .91, .84), .8, emission=.08))
    c = Copies(p, n, "papiers", True, g)
    c.k = np.random.default_rng(g).random((n, 6))
    a = np.random.default_rng(g + 1).normal(0, 1, (n, 3))
    c.axe = a / np.linalg.norm(a, axis=1)[:, None]
    return c


def vole(c, t, centre, boite_, v, ech=1.0):
    """Les papiers filent vers +x dans une boîte."""
    k = c.k
    x = ((k[:, 0] + t * v / boite_[0] * (.6 + .8 * k[:, 3])) % 1 - .5) * boite_[0]
    P = np.stack([x, (k[:, 1] - .5) * boite_[1], (k[:, 2] - .5) * boite_[2] + .25 * np.sin(t * 5 + 9 * k[:, 4])], 1) + np.asarray(centre, float)
    c.pose(P, c.axe, t * 9 * (k[:, 4] - .2) + 9 * k[:, 5], ech)


def pietons(P, g=3, k=.34):
    """Petits passants (un seul maillage par couleur)."""
    r = np.random.default_rng(g)
    pe = uni("pas_peau", (.80, .47, .30), .5)
    for i, (x, y, z) in enumerate(P):
        c = uni(f"pas{i}", [(.85, .10, .05), (.02, .34, .42), (.95, .45, .05), (.20, .10, .36), (.90, .85, .75)][i % 5], .5)
        n = uni("pas_n", (.03, .035, .05), .5)
        L = [fuseau([(0, 0, .38), (0, 0, .68)], [.13, .10], [.10, .08], c, haut=(0, 1, 0), n=8, cotes=12), sphere((0, 0, .85), .13, pe, s=18), sphere((0, -.02, .90), .125, uni("pas_ch", (.06, .03, .02), .8), s=16)]
        for s in (-1, 1):
            a = .16 * s * (1 if i % 2 else -1)
            L += [tube([(s * .06, 0, .40), (s * .07, a * .5, .2), (s * .07, a, .02)], .045, n, cotes=8), tube([(s * .14, 0, .64), (s * .18, -a * .5, .5), (s * .17, -a, .40)], .035, c, cotes=8)]
        o = fusion(L, "passant")
        o.matrix_world = mat4((x, y, z), rot(0, 0, r.uniform(0, 360)), k)


# ------------------------------------------------------------------ 1 : elle plie, et c'est un secret
def penche(d, tombe=1.20, secret=1.93):
    """Au ras de la rue : la tour sur ses 4 pieds plie sous la rafale ; un passant flotte au réverbère ; le pigeon dit « chut »."""
    jour(.62, zen=(.006, .13, .26), hor=(.34, .74, .74), nua=.60, s=(.42, .62, -.50), chaud=(1, .82, .56), force=5.2, sol_=(-.5, .5, .35), teinte=(.92, .96, .92), bas=(.25, .30, .30), fc=1.05)
    ville(g=3, avant=3.2, fond=26, haut=.92)
    chaussee(mouille=.4)
    G = Gratte()
    S = 3.0
    tx = taxi()
    tx.matrix_world = mat4((2.9, -5.0, 0), rot(0, 0, 180), .42)
    t2 = copie(tx)
    t2.matrix_world = mat4((-4.6, -6.4, 0), rot(0, 0, 0), .42)
    t3 = copie(tx)
    t3.matrix_world = mat4((4.5, 1.5, 0), rot(0, 0, 90), .42)
    pietons([(1.5, -3.2, .09), (-1.3, -2.6, .09), (.1, .6, .09)], k=.42)
    re = reverbere(2.25)
    X0, Y0 = -1.45, -12.4
    re.matrix_world = mat4((X0, Y0, 0), rot(0, 0, 0), 1.0)
    b = nu(Bonhomme("b", (.90, .08, .10), "aventurier", cheveux=(.10, .04, .015)))
    pi = Pigeon()
    pa = feuilles(46, 2, .30)
    p2 = feuilles(26, 7, .16)
    Fi = __import__("avion").Filantes(90, boite_=(30, 16, 16), em=1.2, coul=(.85, 1, 1))
    c = Camera(24)
    zl = 2.25 + .30

    def image(t):
        u = SS(t, 0, .35)
        raf = .215 + .05 * math.sin(t * 6.5) + .17 * SS(t, tombe - .55, tombe + .15) * (1 - .25 * SS(t, tombe + .3, secret + .2)) + .012 * math.sin(t * 31)
        G.pose(mat4((0, 0, .09), rot(0, 0, 24), S), raf, (math.cos(math.radians(24)), -math.sin(math.radians(24))))
        vole(pa, t, (0, -3, 4.5), (26, 11, 9), 13)
        vole(p2, t, (0, -14.2, 2.2), (9, 3.0, 4.0), 8)
        Fi.pose(t, -40, c=(0, -3, 6), op=.42, l=3.0, vide=0)
        w = math.sin(t * 17)
        R = rot(0, -74 + 7 * math.sin(t * 9) - 6 * SS(t, tombe - .4, tombe), 0) @ rot(0, 0, 180)
        m = ((-.06, .05, .52), (.06, .05, .52), (-.09, -.05 + .07 * w, -.33), (.09, -.05 - .07 * w, -.33))
        h = V(X0 + .10, Y0 - .10, 1.38)
        b.pose(h + np.array(R @ Vector((0, 0, -.57 * 1.3))), R, 1.3, m, bouche=.95, yeux=1.3, regard=(.1 * w, .4), sourcil=1, tete=(-8, 6 * w, 0))
        # le pigeon, en équilibre sur la lanterne
        s = SS(t, secret - .25, secret + .10)
        f = .5 + .5 * math.sin(t * 26)
        ch = SS(t, secret + .02, secret + .28)
        pp = V(X0 + .62, Y0, zl + .02)
        pi.pose(pp, rot(0, 9 * (1 - s) + 3 * math.sin(t * 11), 180 + 20 * (1 - s)), .62, (MIX(50 + 50 * f, 8, s), MIX(70 + 40 * f, 78, s)), tete=(2 - 4 * s, 4 * math.sin(t * 9) * (1 - s), 14 * math.sin((t - secret) * 7) * s), bec=.8 * (1 - s), yeux=1.15 - .25 * ch, regard=(.9 * math.sin((t - secret) * 7) * s, 0), avance=(0, 1.0 * ch))
        q = pp + V(0, 0, .42)
        k = IOS(LI(t, secret - .38, secret + .12))
        A, B = V(-.10 + .2 * t, -17.3 + .5 * t, 1.15), V(.45, 0, 5.75)
        A2, B2 = q + V(.18, -1.55 - .1 * (t - secret), .02), q + V(.16, 0, .06)
        c.pose(MIX(A, A2, k), MIX(B, B2 + (B2 - A2) * 4, k) if k < 1 else B2 + (B2 - A2) * 4, MIX(24, 27, k), roulis=-.05 * (1 - k) - .02 * math.sin(t * 3), tremble=.5 * (1 - k) + .12, t=t)
        return dict(pigeon=tuple(pi.tete_monde()), haut=tuple(G.point((0, 0, 5.0))))
    return image


# ------------------------------------------------------------------ 2 : New York 1978, 59 étages, 4 pieds
def quatre(d, etages=2.0, pieds=3.15):
    """La caméra dévale la façade avec le pigeon, puis découvre les 4 pieds, qui s'allument un par un."""
    jour(.58, zen=(.01, .24, .60), hor=(.55, .86, .92), nua=.32, s=(-.55, .62, -.50), chaud=(1, .86, .62), force=4.9, sol_=(.5, -.4, .5), bas=(.50, .74, .78))
    ville(g=5, avant=5.2, fond=62, haut=.9, cote=27)
    chaussee()
    G = Gratte(coeur=False)
    tx = taxi()
    T = [tx] + [copie(tx) for _ in range(3)]
    from larme import voiture
    T += [voiture((.02, .30, .55)), voiture((.75, .06, .03))]
    pietons([(2.4, -2.5, .09), (-2.6, -2.2, .09), (-.9, -2.7, .09), (.9, .9, .09), (2.7, .9, .09)], k=.40)
    for x, y in ((-3.1, -3.0), (3.1, -3.0)):
        r_ = reverbere(2.0)
        r_.matrix_world = mat4((x, y, .08), rot(0, 0, 0 if x > 0 else 180), .8)
    pi = Pigeon()
    c = Camera(28)
    S = 3.0

    def image(t):
        L = [SS(t, pieds - .25 + .13 * i, pieds - .10 + .13 * i) for i in range(4)]
        G.pose(mat4((0, 0, .09), rot(0, 0, 16), S), .006 * math.sin(t * 5), al=[x * (.80 + .2 * math.sin(t * 9)) for x in L])
        for i, o in enumerate(T):
            x = (i * 5.2 + t * (2.6 + .2 * i)) % 26 - 13
            sg = 1 if i % 2 else -1
            o.matrix_world = mat4((sg * x, -6.3 - 1.5 * (i % 2), 0), rot(0, 0, 180 if sg > 0 else 0), .42)
        cles = ((0, (4.6, -11.5, 16.6), (.1, 0, 14.3), 27), (etages - .15, (6.0, -21.5, 9.2), (.0, 0, 6.9), 27), (pieds - .15, (2.6, -11.6, 5.4), (-.1, 0, 1.75), 27), (d, (1.6, -10.9, 5.0), (-.1, 0, 1.70), 27))
        pose_cam(c, t, *cles, roulis=.06 * math.sin(t * 1.5) * (1 - SS(t, 2.4, 3.1)), tremble=.1)
        # le pigeon plane devant la caméra, puis se pose
        a = SS(t, 2.5, 3.15)
        cam = np.array(c.o.location)
        M = c.o.rotation_quaternion.to_matrix()
        dv = np.array(M @ Vector((.42 + .25 * math.sin(t * 1.9), -.30 + .55 * SS(t, .0, 1.2) - .9 * SS(t, 1.3, 2.0), -4.2)))
        p = MIX(cam + dv, V(-1.75, -2.75, .09), a)
        f = math.sin(t * 15)
        pi.pose(p, rot(-32 * (1 - a), 14 * math.sin(t * 2) * (1 - a), MIX(160, 205, a)), MIX(.75, 1.25, a), (MIX(92 + 24 * f, 4 + 76 * SS(t, 3.35, 3.55), a),) * 1 + (MIX(92 + 24 * f, 4, a),), tete=(MIX(18, 0, a), 0, 0), yeux=1.05, bec=.35 * a * (t > 3.3), regard=(0, .2))
        return dict(toit=tuple(G.point((0, 0, 3.0))), pied=(0, -1.2, 2.2), pigeon=tuple(p + V(0, 0, 1)))
    return image


# ------------------------------------------------------------------ 3 : une église prend le coin
def eglise_():
    """Petite église de pierre, clocher pointu ; entrée vers −y, pied du clocher à l'avant gauche."""
    pi_ = beton("pierre_e", (.74, .60, .46), 1.2)
    ar, vi, bo = peinture("ardoise", (.16, .25, .34), .45), uni("vitrail", (1, .55, .08), .2, emission=1.1), bois("porte_e", (.38, .14, .06), (.20, .07, .03), 3, axe=2)
    L = [boite((0, .5, .62), (1.25, 2.0, 1.24), pi_, biseau=.02)]
    L.append(maillage("toit_e", [(-.72, -.56, 1.2), (.72, -.56, 1.2), (.72, 1.56, 1.2), (-.72, 1.56, 1.2), (0, -.56, 1.95), (0, 1.56, 1.95)], [(0, 1, 4, 4), (1, 2, 5, 4), (2, 3, 5, 5), (3, 0, 4, 5), (3, 2, 1, 0)], ar, lisse=False))
    L.append(maillage("pignon", [(-.62, -.58, 1.2), (.62, -.58, 1.2), (0, -.58, 1.84)], [(0, 1, 2, 2)], pi_, lisse=False))
    L += [boite((-.78, -.42, 1.15), (.56, .56, 2.3), pi_, biseau=.02), boite((-.78, -.42, 2.32), (.64, .64, .07), pi_)]
    t = revolution([(.43, 0), (0, 1.25)], ar, cotes=4)
    t.location, t.rotation_euler = (-.78, -.42, 2.35), (0, 0, math.pi / 4)
    L.append(t)
    o_ = metal("or_e", (1, .66, .16), .2, 0, .1)
    L += [boite((-.78, -.42, 3.72), (.035, .035, .34), o_), boite((-.78, -.42, 3.76), (.20, .035, .035), o_)]
    for z in (1.55, 1.85):
        L.append(boite((-.78, -.705, z), (.18, .03, .22), vi, biseau=.01))
    ro = revolution([(0, 0), (.20, 0), (.20, .03), (0, .03)], vi, cotes=32)
    ro.location, ro.rotation_euler = (.05, -.56, 1.25), (math.pi / 2, 0, 0)
    an = rond(.215, .028, pi_, n=32)
    an.location, an.rotation_euler = (.05, -.585, 1.25), (math.pi / 2, 0, 0)
    L += [ro, an, boite((.05, -.51, .36), (.40, .06, .72), bo, biseau=.02), boite((.05, -.60, .04), (.7, .3, .08), pi_)]
    for y in (0, .55, 1.1):
        L.append(boite((.635, y, .68), (.02, .22, .55), vi, biseau=.01))
    return famille("eglise", L)


def eglise(d, non=.42, pose_=1.38):
    """Les pieds voudraient être aux coins ; l'église tombe pile dessus, et ils filent au milieu."""
    jour(.58, zen=(.01, .22, .56), hor=(.55, .84, .86), nua=.28, s=(-.50, .58, -.58), chaud=(1, .87, .64), force=4.9, sol_=(.5, -.4, .5))
    ville(g=8, avant=5.8, fond=24, haut=.95, cote=17)
    chaussee()
    G = Gratte(coeur=False)
    e = eglise_()
    pi = Pigeon()
    F = Fumee(90, (.86, .76, .62), .55, .3, 1.5, g=4)
    tx = taxi()
    tx.matrix_world = mat4((4.3, -4.6, 0), rot(0, 0, 180), .42)
    t2 = copie(tx)
    t2.matrix_world = mat4((5.0, 2.2, 0), rot(0, 0, 90), .42)
    pietons([(2.5, -2.5, .09), (2.9, .6, .09)], k=.42)
    c = Camera(30)
    S = 3.0
    E0 = V(-1.42, -1.35, .09)

    def image(t):
        ch = LI(t, pose_ - .30, pose_)
        z = 6.5 * (1 - ch ** 2)
        x = max(0, t - pose_)
        sq = 1 - .22 * math.exp(-7 * x) * math.cos(x * 22) * (t >= pose_)
        k = BACK(LI(t, pose_ - .02, pose_ + .42))
        sec = .012 * math.sin(t * 60) * math.exp(-5 * x) * (t >= pose_)
        ro = (.55 + .45 * math.sin(t * 16)) * SS(t, non - .2, non) * (1 - SS(t, pose_, pose_ + .2))
        ok = SS(t, pose_ + .30, pose_ + .5)
        sa = [.10 * math.sin(math.pi * LI(t, pose_ + .04 * i, pose_ + .30 + .04 * i)) for i in range(4)]
        G.pose(mat4((sec, 0, .09), None, S), .010 * math.sin(t * 20) * math.exp(-3 * x) * (t >= pose_), al=max(ro, .85 * ok), rg=1 - ok, coins=1 - k, dz=[-.0 * s for s in sa])
        e.matrix_world = mat4(E0 + V(0, 0, z), rot(0, 0, 0), (1.12 / math.sqrt(sq), 1.12 / math.sqrt(sq), 1.12 * sq))
        montre(e, t > pose_ - .31)
        F.eclate(E0 + V(0, -.5, .05), t - pose_, 2.1, .15, .55, .75, 1.3, .25, .25)
        top = np.array(e.matrix_world @ Vector((-.78, -.42, 3.93)))
        f = math.sin(t * 24) * (1 - SS(t, pose_, pose_ + .4))
        pi.pose(top + V(0, 0, -.02 + .25 * math.exp(-4 * x) * abs(math.sin(x * 9)) * (t >= pose_)), rot(0, 0, 180 + 18), 1.0, (100 * (1 - ok) + 25 * f * (1 - ok) + 3, 100 * (1 - ok) + 25 * f * (1 - ok) + 3), bec=.7 * (1 - ok), yeux=1.2 - .2 * ok, regard=(.3, -.3), tete=(4, 0, 0))
        montre(pi.e, t > pose_ - .31)
        u = t / d
        c.pose((4.6 - 1.0 * u, -11.4 + .9 * u, 5.4 - .5 * u), (-.62, 0, 2.55), 28, tremble=.10 + 1.6 * math.exp(-6 * x) * (t >= pose_), t=t)
        return dict(coin=(1.3, -1.3, 2.9), eglise=tuple(E0 + V(-.1, -.5, 1.5)))
    return image


# ------------------------------------------------------------------ intérieurs et accessoires
def piece(mur, plancher=None, expo=.5, y=3.2, amb=(.80, .84, .95), force=.5, l=30):
    """Pièce : mur du fond, plancher, réflecteurs chaud et froid."""
    rendu(expo)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", amb, force), m.sortie.inputs[0])
    boite((0, y + .1, 4), (l, .2, 16), mur)
    boite((0, 0, -.15), (l, 14, .3), plancher or bois("parquet", (.55, .27, .10), (.30, .12, .04), .35, axe=1))
    boite((0, y - .04, .16), (l, .08, .32), uni("plinthe", CREME, .6))
    panneau((-5, -5, 7), (0, 0, 1.6), 4, 900, (1, .90, .76), 1.3)
    panneau((6, -2.5, 4.5), (0, 1, 1.6), 3, 420, (.60, .82, 1), 1.5)


def papier_peint(c1, c2, ech=1.0):
    """Ronds des années 70."""
    m = Mat("papier_p")
    q = m.n("SeparateXYZ", pos(m, ech), sortie=None).outputs
    u, v = (m.math("SUBTRACT", m.math("FRACT", x), .5) for x in (q[0], q[2]))
    r_ = m.math("SQRT", m.math("ADD", m.math("MULTIPLY", u, u), m.math("MULTIPLY", v, v)))
    a = m.plage(m.math("ABSOLUTE", m.math("SUBTRACT", r_, .33)), .09, .08)
    b = m.plage(r_, .15, .14)
    c = m.melange(a, c1, c2)
    return m.fin(m.principe(m.melange(b, c, tuple(min(1, x * .5 + .4) for x in c2)), .8))


def fenetre(x, z, w=1.7, h=2.2, y=3.05, coul=(.45, .78, 1), f=1.6):
    ca = uni("cadre_f", (.95, .92, .84), .4)
    boite((x, y, z), (w + .25, .14, h + .25), ca, biseau=.04)
    boite((x, y - .06, z), (w, .06, h), brille("jour_f", coul, f))
    boite((x, y - .10, z), (.07, .05, h), ca)
    boite((x, y - .10, z), (w, .05, .07), ca)
    boite((x, y - .20, z - h / 2 - .12), (w + .4, .40, .08), ca, biseau=.02)


def combine(coul=(.90, .03, .02)):
    """Combiné de téléphone (tenu le long de la tête), 0,30 de long, vertical."""
    m = uni("tel_r", coul, .2, Coat_Weight=.7)
    a = np.linspace(-1, 1, 14)
    L = [tube(np.stack([.035 * (1 - a ** 2), 0 * a, .12 * a], 1), .021, m, cotes=12)]
    for z in (-.12, .12):
        o = fuseau([(.015, 0, z), (-.035, 0, z * .96)], [.036, .042], [.036, .042], m, n=8, cotes=18)
        L.append(o)
    return famille("combine", L)


def telephone(coul=(.90, .03, .02)):
    m = uni("tel_r", coul, .2, Coat_Weight=.7)
    L = [boite((0, 0, .09), (.42, .40, .16), m, biseau=.06), boite((0, .08, .19), (.34, .14, .10), m, biseau=.04), revolution([(0, 0), (.14, 0), (.13, .03), (0, .035)], uni("cadran", (.95, .92, .85), .3), cotes=36)]
    L[-1].location, L[-1].rotation_euler = (0, -.10, .165), (.35, 0, 0)
    for i in range(10):
        a = .6 + i * .5
        o = sphere((.095 * math.cos(a), -.10 + .09 * math.sin(a), .20 + .034 * math.sin(a)), .018, uni("trou_c", (.03, .02, .02), .5), s=10)
        L.append(o)
    return famille("telephone", L)


def tient_tel(b, c, cote=1):
    c.parent = b.tete
    c.matrix_basis = mat4((cote * .195, .035, .135), rot(-8, 0, 0 if cote > 0 else 180), 1.0)


def rondes(b, coul=(.02, .02, .025)):
    """Lunettes rondes."""
    m = uni(b.racine.name + "_lun", coul, .2)
    for s in (-1, 1):
        o = rond(.050, .0075, m, n=32, cotes=8)
        o.parent, o.location, o.rotation_euler = b.tete, (s * .057, .158, .168), (math.pi / 2, 0, s * .12)
    o = tube([(-.010, .166, .170), (.010, .166, .170)], .006, m, cotes=6)
    o.parent = b.tete


def ingenieur(nom="ing"):
    from pilote import equipage
    b = equipage(nom, (.30, .27, .25), (.82, .50, .34), gilet=(.50, .19, .04), cravate=(.95, .32, .02))
    rondes(b)
    return b


def etudiant_(nom="etu"):
    b = nu(Bonhomme(nom, (.03, .42, .22), "aventurier", peau=(.42, .21, .11), cheveux=(.015, .010, .008)))
    for k, o in b.L.items():                                                  # grosse coiffure ronde
        if k.startswith("meche"):
            o.location = (o.location.x * 1.16, o.location.y * 1.16 - .012, .15 + (o.location.z - .15) * 1.16)
            o.scale = (1.5, 1.5, 1.35)
    for z in (.10, .18):
        o = fuseau([(0, 0, z), (0, 0, z + .030)], [.143, .143], [.121, .121], uni(nom + "_raie", (1, .70, .08), .5), haut=(0, 1, 0), n=4)
        o.parent = b.racine
    return b


def soudeur_(nom, habit=(.95, .34, .02)):
    """Ouvrier avec masque de soudure relevable (renvoie b, pivot du masque)."""
    from kola import ouvrier
    b = ouvrier(nom, habit, JAUNE)
    m = uni(nom + "_mq", (.05, .06, .075), .35, .4)
    pv = lier(bpy.data.objects.new(nom + "_pv", None))
    pv.parent = b.tete
    a, h = np.meshgrid(np.linspace(-1.25, 1.25, 22), np.linspace(0, 1, 14))
    r_ = .205 - .03 * h ** 2
    P = np.stack([r_ * np.sin(a), r_ * np.cos(a) * 1.02, .11 - .30 * h], -1).reshape(-1, 3)
    o = maillage("masque", P, grille(22, 14), m)
    o.modifiers.new("e", "SOLIDIFY").thickness = .012
    v = boite((0, .212, .035), (.155, .016, .075), uni(nom + "_vt", (.02, .30, .16), .05, emission=.5, Coat_Weight=1), biseau=.008)
    for q in (o, v):
        q.parent = pv
    return b, pv


def leve(pv, k):
    pv.matrix_local = Matrix.Translation((0, 0, .165)) @ rot(78 * k, 0, 0).to_4x4()


class Etincelles:
    """Gerbe de soudure : billes incandescentes, éclat et lampe qui clignotent."""

    def __init__(self, n=170, g=1, puissance=90, r=.016, v=2.6):
        q = np.random.default_rng(g)
        self.k, self.n, self.r, self.v, self.g, self.w = q.random((n, 4)), n, r, v, g, puissance
        self.d = q.normal(0, 1, (n, 3))
        m = Mat(f"etinc{g}")
        a = m.attr("ch")
        m.fin(m.n("Emission", m.melange(a, (1, .16, .01), (1, .80, .42)), m.math("ADD", 2.0, m.math("MULTIPLY", a, 9.0))))
        self.p = Points("etincelles", n, m.m)
        self.f = sphere((0, 0, 0), 1, brille("arc", (.75, .90, 1), 26), s=16)
        self.l = lampe((0, 0, 0), puissance, (.65, .82, 1), .05)

    def pose(self, p, t, dirn=(0, -1, .5), on=1.0, sol_=0.0, vie=.75):
        p = np.asarray(p, float)
        a = (self.k[:, 0] + t / vie) % 1 * vie
        v0 = self.v * (.35 + .9 * self.k[:, 1])[:, None] * (np.asarray(dirn, float) + .55 * self.d)
        P = p + v0 * a[:, None] + np.array([0, 0, -4.2]) * (a ** 2)[:, None]
        z = P[:, 2]
        P[:, 2] = np.where(z < sol_, sol_ + .25 * np.abs(np.sin((sol_ - z) * 3)) * np.exp(sol_ - z), z)
        u = a / vie
        self.p.pose(P, self.r * (1 - u) ** .6 * (.5 + self.k[:, 2]) * on, ch=(1 - u) ** 1.6)
        fl = (.55 + .45 * math.sin(t * 71 + self.g) * math.sin(t * 43 + 2 * self.g)) * on
        self.f.location, self.f.scale = p, (self.r * (1.6 + 2.2 * fl) * (on > .02),) * 3
        self.l.location, self.l.data.energy = p + np.asarray(dirn, float) * .18, self.w * fl


def pansement(w=.5, l=1.6):
    """Gros pansement beige, face vers −y."""
    m = uni("pansement", (.95, .55, .32), .6)
    a = [boite((0, 0, 0), (l, .05, w), m, biseau=.024), boite((0, -.022, 0), (w * 1.05, .04, w * .78), uni("gaze", (1, .84, .66), .8), biseau=.015)]
    n = uni("trou_p", (.60, .26, .12), .8)
    for s in (-1, 1):
        for i in range(3):
            for j in (-1, 0, 1):
                a.append(sphere((s * (l * .33 + i * .08 * l / 1.6), -.026, j * w * .24), .016, n, s=8))
    return famille("pansement", a)


def assis_debout(K):
    return .392 * K


# ------------------------------------------------------------------ 4 : la question de l'étudiant
def etudiant(d, demande=.60, place=1.60):
    """Au téléphone, il pousse du doigt la maquette posée sur ses 4 pieds : elle se dandine. Le pigeon écoute à la fenêtre."""
    piece(papier_peint((.95, .36, .05), (.98, .66, .12), 1.15), expo=.52)
    fenetre(-1.75, 3.35, 1.5, 2.0)
    be = bois("bureau_e", (.66, .34, .13), (.40, .18, .06), .8)
    boite((0, -.55, 1.02), (5.4, 1.5, .13), be, biseau=.04)
    boite((0, .1, .5), (5.0, .1, 1.0), be)
    for i, (c_, w) in enumerate((((.02, .34, .42), 1.0), ((.80, .08, .05), .86), ((.95, .76, .30), .94))):
        boite((1.72 + .04 * i, -.55, 1.15 + i * .13), (w, .66, .125), uni(f"livre{i}", c_, .6), biseau=.015)
    for x, z, c1, c2 in ((1.5, 3.9, (.02, .30, .38), (1, .78, .30)), (2.35, 2.95, (.55, .05, .25), (1, .45, .1))):    # affiches abstraites
        boite((x, 3.08, z), (.95, .04, 1.25), uni(f"af{z}", c1, .7))
        o = revolution([(0, 0), (.32, 0), (.32, .03), (0, .03)], uni(f"ag{z}", c2, .7), cotes=40)
        o.location, o.rotation_euler = (x, 3.05, z + .1), (math.pi / 2, 0, 0)
    po = revolution([(0, 0), (.11, 0), (.12, .26), (.10, .26), (.09, .03), (0, .03)], uni("pot_e", SARCELLE, .4), cotes=28)
    po.location = (-1.75, -.75, 1.09)
    for i in range(5):
        tube([(-1.75, -.75, 1.12), (-1.75 + .06 * (i - 2), -.75 + .03 * (i % 2), 1.55 + .05 * (i % 3))], .016, uni(f"cr{i}", [(.9, .1, .05), (1, .7, .05), (.05, .5, .3), (.1, .3, .8), (1, .4, .1)][i], .5), cotes=6)
    te = telephone()
    te.matrix_world = mat4((-1.08, -.80, 1.085), rot(0, 0, 14), 1.05)
    K = 2.5
    b = etudiant_()
    co = combine()
    tient_tel(b, co, 1)
    G = Gratte(coeur=False)
    pi = Pigeon()
    c = Camera(34)
    S = .39
    fil = tube(np.zeros((70, 3)) + np.arange(70)[:, None], .010, uni("fil_t", (.75, .02, .02), .4), cotes=6)
    ce = np.linspace(0, 2 * np.pi, 6, endpoint=False)

    def image(t):
        po_ = SS(t, place - .25, place)                                       # il pousse
        x = max(0, t - place)
        pl = (.055 * math.sin(x * 15) * math.exp(-1.2 * x)) + .03 * po_
        pa = .5 + .5 * math.sin(t * 14)
        M = mat4((.62, -.72, 1.085), rot(0, 5.5 * math.sin(x * 11) * math.exp(-1.0 * x) * (x > 0), 0) @ rot(0, 0, 22), S)
        G.pose(M, pl, (math.cos(math.radians(22)), -math.sin(math.radians(22))), al=[.75 * SS(t, demande + .5 + .14 * i, demande + .62 + .14 * i) for i in range(4)])
        R = rot(0, 0, 180 - 10 + 16 * SS(t, .7, 1.1))
        p = V(-.42, .24, .50 * K - .04)
        doigt = MIX(V(-.25, .24, .26), V(-.315, .28, .225), po_)
        b.pose(p, R, K, (doigt, V(.225, .07, .44), (-.075, 0, -.33), (.075, 0, -.33)), bouche=.15 + .5 * pa * (t > demande) * (t < place + .75), yeux=1.05 + .2 * SS(t, place, place + .2), regard=(-.5, -.35), sourcil=.35, tete=(8 - 4 * SS(t, 2.0, 2.3), 7, 18 - 12 * SS(t, 2.0, 2.3)))
        bpy.context.view_layer.update()
        a = np.array(co.matrix_world @ Vector((0, 0, -.14)))
        e = V(-.98, -.72, 1.25)
        u = np.linspace(0, 1, 70)[:, None]
        Q = a + (e - a) * u + V(-.10, -.30, -.12) * np.sin(u * np.pi) + .035 * np.concatenate([np.cos(u * 90), np.sin(u * 90), 0 * u], 1)
        T_ = np.gradient(Q, axis=0)
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        U = np.cross(T_, [0, 1.0, 0])
        U /= np.linalg.norm(U, axis=1)[:, None] + 1e-6
        W = np.cross(T_, U)
        bouge(fil, (Q[:, None] + .010 * (np.cos(ce)[None, :, None] * U[:, None] + np.sin(ce)[None, :, None] * W[:, None])).reshape(-1, 3))
        pi.pose((-1.62, 2.78, 2.28), rot(0, 0, 180 - 22 + 6 * math.sin(t * 3)), 1.05, tete=(8 + 10 * math.sin(t * 7) * (t < 1), 16 * SS(t, 1.6, 1.9), 0), yeux=1.1, regard=(-.6, -.4))
        k = t / d
        c.pose((.35 - .35 * k, -6.4 + .9 * k, 2.15), (-.02, 0, 1.80), 39)
        return dict(pieds=tuple(np.array(M @ Vector((0, 0, .5)))), toi=tuple(p + V(0, 0, 1.3)))
    return image


# ------------------------------------------------------------------ 5 : oui… mais il refait le calcul
def calcul(d, oui=.66, mais=1.28):
    """Sûr de lui, pouce levé ; puis il se jette sur ses calculs, le ruban de la machine déborde."""
    piece(papier_peint((.02, .30, .34), (.03, .44, .46), .9), expo=.55)
    fenetre(1.9, 3.5, 1.7, 2.3, coul=(1, .80, .48), f=1.5)
    be = bois("bureau_i", (.46, .19, .07), (.24, .09, .03), .8)
    boite((0, -.55, 1.02), (6.0, 1.7, .14), be, biseau=.05)
    boite((0, .15, .5), (5.6, .1, 1.0), be)
    bp = Mat("plan_b")                                                         # le plan, bleu
    q = bp.n("TexBrick", Vector=pos(bp, 1, True), Scale=7.0, Color1=(.01, .12, .42), Color2=(.01, .14, .46), Mortar=(.30, .55, .90), Mortar_Size=.012, Brick_Width=.5, Row_Height=.5, props={"offset": 0.0}, sortie=0)
    bp.fin(bp.principe(q, .7))
    boite((.48, -.80, 1.10), (1.7, 1.0, .015), bp.m)
    bl = uni("trait_p", (.85, .93, 1), .6, emission=.3)
    for x0, x1, y0, y1 in ((-.15, -.15, -1.1, -.45), (.25, .25, -1.1, -.45), (-.15, .25, -1.1, -1.1), (-.15, .25, -.45, -.45), (-.15, .25, -1.1, -.45), (.25, -.15, -1.1, -.45)):
        tube([(x0 + .3, y0, 1.112), (x1 + .3, y1, 1.112)], .009, bl, cotes=5)
    K = 2.55
    b = ingenieur()
    co = combine()
    tient_tel(b, co, 1)
    te = telephone()
    te.matrix_world = mat4((1.65, -.62, 1.09), rot(0, 0, -14), 1.1)
    ma = famille("machine", [boite((0, 0, .14), (.62, .55, .26), uni("machine_c", CREME, .4), biseau=.06), boite((0, .14, .32), (.56, .22, .16), uni("machine_n", (.05, .05, .06), .4), biseau=.03)])
    for i in range(16):
        o = boite((-.20 + .13 * (i % 4), -.20 + .09 * (i // 4), .285), (.085, .06, .05), uni(f"touche{i % 3}", [(.95, .30, .03), (.95, .92, .85), (.10, .10, .12)][i % 3], .4), biseau=.012)
        o.parent = ma
    ma.matrix_world = mat4((-1.02, -.80, 1.09), rot(0, 0, 14), 1.15)
    ru = maillage("ruban", np.zeros((160, 3)), grille(2, 80), uni("ruban", (.96, .94, .88), .8, emission=.12))
    pi = Pigeon()
    cr = famille("crayon", [tube([(0, 0, 0), (0, 0, .30)], .016, uni("cr_j", JAUNE, .4), cotes=6), revolution([(.016, 0), (.0, -.05)], uni("cr_b", (.8, .55, .3), .6), cotes=6)])
    pa = feuilles(16, 4, .30)
    k_ = pa.k
    gt = [sphere((0, 0, 0), .016, uni("sueur", (.55, .85, 1), .05, emission=.25), s=12) for _ in range(4)]
    c = Camera(34)

    def image(t):
        a = SS(t, oui - .25, oui)
        m = SS(t, mais, mais + .22)
        x = max(0, t - mais)
        w = math.sin(t * 34)
        co.hide_render = False
        montre(co, m < .4)
        p = V(.22, .30, .5 * K - .04)
        g = MIX(MIX(V(-.25, .16, .12), V(-.23, .24, .36), a), V(-.13, .30, .16), m)
        r_ = MIX(V(.225, .07, .44), V(.10 + .05 * math.sin(t * 27), .31, .145 + .008 * w), m)
        b.pose(p, rot(0, 0, 180 + 14 * (1 - m)) @ rot(-15 * m, 0, 0), K, (g, r_, (-.075, 0, -.33), (.075, 0, -.33)), bouche=MIX(.30 + .35 * a, .55, m), yeux=MIX(1 - .72 * a, 1.35, m), regard=(.4 * math.sin(t * 20) * m, -.7 * m), sourcil=MIX(.15, .95, m), tete=(MIX(-5 * a + 7 * math.sin((t - oui) * 9) * a, 12, m), 0, 8 * math.sin(t * 9) * m * .4))
        h = np.array(b.racine.matrix_world @ Vector(r_))
        cr.matrix_world = mat4(h + V(-.02, -.05, -.04), rot(22, 14 * math.sin(t * 27), 0), 1.1)
        montre(cr, m > .4)
        # le ruban jaillit de la machine
        u = np.linspace(0, 1, 80)
        L = .05 + 3.4 * OUT(LI(t, mais + .05, d)) * 1.0
        s = u * L
        b0 = V(-1.02, -.66, 1.60)
        X = b0[0] - .06 * np.sin(s * 7 - t * 8) * np.minimum(1, s) - .10 * s
        Y = b0[1] - .55 * np.minimum(s, 1.4) - .12 * np.sin(s * 5 + t * 6)
        Z = np.maximum(b0[2] + .62 * np.sin(np.minimum(s, 1.2) * 2.3) - .50 * np.maximum(0, s - .9) ** 1.2, 1.10 + .02 * np.sin(s * 20))
        P = np.stack([np.stack([X - .11, Y, Z], 1), np.stack([X + .11, Y, Z], 1)], 1)
        bouge(ru, P.reshape(-1, 3))
        ma.matrix_world = mat4((-1.02 + .01 * w * m, -.80, 1.09 + .015 * abs(w) * m), rot(0, 0, 14), 1.15)
        pi.pose((-1.20, .25, 1.10 + .05 * abs(math.sin(t * 12)) * m), rot(0, 0, 180 - 28), .95, (70 * m + 20 * w * m, 70 * m - 20 * w * m), tete=(MIX(0, 12, m), 0, -10), bec=.8 * m, yeux=1 + .3 * m, regard=(-.2, -.5 * m))
        q = V(.1, .2, 1.2) + np.stack([(k_[:, 0] - .5) * 4.6, (k_[:, 1] - .3) * 1.6, x * (1.2 + 2.6 * k_[:, 2]) - 1.5 * x * x * k_[:, 3]], 1)
        pa.pose(q, pa.axe, 9 * k_[:, 4] + x * 7 * (k_[:, 5] - .3), (t > mais) * np.ones(16))
        for i, o in enumerate(gt):
            f = (x * 1.6 + i * .25) % 1
            o.location = np.array(b.tete.matrix_world @ Vector(((-1) ** i * (.17 + .14 * f), .06, .25 + .16 * f - .34 * f * f))) if m > .5 else (0, 0, -9)
        z = SS(t, mais - .05, mais + .22)
        c.pose((.15, MIX(-6.9 + .3 * t, -6.0 - .15 * x, z), 2.35 + .15 * z), (-.10, 0, 1.82 - .04 * z), 40, roulis=.05 * z * math.sin(t * 4), tremble=.5 * math.exp(-4 * x) * (t > mais), t=t)
        return dict(toi=tuple(p + V(0, 0, 1.3)))
    return image


# ------------------------------------------------------------------ 6 : le vent, de face puis de travers
def vent(d, face=.75, tourne=1.62, pousse=2.55):
    """Table de dessin : des flèches de vent. De face, la tour ne bronche pas ; de travers, deux côtés rougissent et elle plie."""
    rendu(.55)
    studio(haut=(.01, .05, .20), bas=(.005, .03, .14), amb=(.55, .70, 1), force=.45, lueur=(.05, .42, .80), centre=(.2, 1, .0), large=1.6)
    bp = Mat("plan_sol")
    q = bp.n("TexBrick", Vector=pos(bp), Scale=1.0, Color1=(.006, .075, .30), Color2=(.006, .085, .33), Mortar=(.10, .42, .90), Mortar_Size=.012, Brick_Width=.5, Row_Height=.5, props={"offset": 0.0}, sortie=0)
    bp.fin(bp.principe(q, .45, Coat_Weight=.3), brume=((.01, .08, .28), 30, .95))
    sol(bp.m, -.22, 60)
    pl = famille("plateau", [revolution([(0, -.22), (1.35, -.22), (1.38, -.12), (1.30, 0), (0, 0)], uni("plateau", CREME, .4, Coat_Weight=.3), cotes=80)])
    for i in range(24):
        o = boite((1.22 * math.cos(i * math.pi / 12), 1.22 * math.sin(i * math.pi / 12), .005), (.10, .025, .012), uni("grad", (.9, .25, .03), .5))
        o.rotation_euler = (0, 0, i * math.pi / 12)
        o.parent = pl
    soleil((.45, .55, -.60), 3.6, (1, .90, .76), .04)
    soleil((-.5, .6, .0), 1.6, (.35, .70, 1), .3)
    G = Gratte(coeur=False, os_=True)
    montre(G.os, False)
    pi = Pigeon()
    mf = uni("fl_vent", (.03, .55, 1.0), .25, emission=.55, Coat_Weight=.6)
    mr = uni("fl_rouge", (1, .12, .02), .25, emission=.7, Coat_Weight=.6)
    from terre import fleche
    F = [fleche(mf) for _ in range(9)]
    E = [fleche(mr) for _ in range(6)]
    Fi = __import__("avion").Filantes(70, boite_=(16, 9, 8), em=1.5, coul=(.6, .9, 1))
    c = Camera(30)
    r = np.random.default_rng(3).random((9, 3))

    def vise(o, p, q, k):
        o.matrix_world = Matrix.Translation(Vector([float(x) for x in p])) @ Vector([float(x) for x in q]).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((k, k, k, 1))

    def image(t):
        a = BACK(LI(t, tourne, tourne + .50))
        th = 45 * a
        s = SS(t, pousse - .25, pousse + .25)
        pli = .30 * BACK(LI(t, pousse, pousse + .7)) * (1 + .08 * math.sin(t * 13)) + .004 * math.sin(t * 40)
        R = rot(0, 0, -th)
        dr = R.transposed() @ Vector((1, 0, 0))
        ok = SS(t, face, face + .2) * (1 - SS(t, tourne - .15, tourne))
        G.pose(mat4((0, 0, 0), R, 1.0), pli, (dr.x, dr.y), rouge=(.62 * s, .62 * s), vert=.20 * ok, ch=s)
        pl.matrix_world = mat4((0, 0, 0), R)
        montre(G.os, t > pousse - .1)
        for i, o in enumerate(F):                                             # le vent arrive de la gauche, cogne et s'écrase
            z = 1.35 + (i // 3) * 1.18
            y = ((i % 3) - 1) * .34
            u = (t * 1.55 + r[i, 0] * .5) % 1
            but = -.55 - .48 * a * (1 - abs(y) * 1.4) + (.0 if t < pousse else .15 * z * pli * 3)
            x = MIX(-6.5, but - 1.10, min(1, u / .72) ** .9) - .44
            k = 1.12 * min(1, u * 6) * (1 - SS(u, .80, .98))
            vise(o, (x, y, z), (1, 0, 0), max(.001, k))
        for i, o in enumerate(E):                                             # de travers : deux poussées, une par côté
            z = 1.5 + (i // 2) * 1.15
            sg = -1 if i % 2 else 1
            n = V(-1, sg, 0) / math.sqrt(2)
            dx = float(G.point((0, 0, z))[0])
            p = V(dx, 0, z) + n * (.62 + 1.46 + .16 * math.sin(t * 12 + i)) + V(.02, 0, 0)
            vise(o, p, -n, max(.001, 1.10 * BACK(LI(t, pousse + .22 * (i % 2) * 1.4, pousse + .22 + .22 * (i % 2) * 1.4))))
        Fi.pose(t, -26, c=(0, 0, 2.8), op=.34, l=2.2, vide=1.1)
        h = G.point((0, .30, 5.16))
        fl = math.sin(t * 27)
        pi.pose(h, rot(0, math.degrees(pli) * .8, 180 - 30), 1.0, (MIX(3, 95 + 30 * fl, s), MIX(3, 95 - 30 * fl, s)), bec=.9 * s, yeux=MIX(.55 if t > .9 else 1, 1.3, SS(t, tourne, tourne + .2)), regard=(-.6, 0), tete=(0, 8 * fl * s, 0))
        u = SS(t, tourne - .1, pousse)
        c.pose((MIX(-2.6, -4.0, u) + .1 * t, MIX(-10.3, -9.0, u), MIX(4.0, 5.2, u)), (MIX(-.35, -.20, u), 0, 2.72), MIX(37, 35, u), tremble=.35 * s, t=t)
        return dict(haut=(0, 0, 4.2), gauche=(-.9, -.9, 3.2), droite=(.1, -1.0, 2.4))
    return image


# ------------------------------------------------------------------ 7 : des boulons à la place des soudures
def boulon(d, saute=.55, tire=1.45):
    """Gros plan : le cordon de soudure brillant s'éteint, des boulons se vissent à la place ; puis ça tire."""
    rendu(.55)
    studio(haut=(.02, .16, .20), bas=(.005, .04, .06), amb=(1, .80, .62), force=.45, lueur=(.05, .55, .60), centre=(-.2, 1, .25), large=1.5)
    ac = peinture("poutre", (.62, .10, .03), .42)
    pq = metal("plaque_b", (.46, .50, .56), .30, .4, .35)
    A = famille("gauche", [boite((-2.6, 0, .0), (5.1, 1.55, .20), ac, biseau=.03), boite((-2.6, .68, -.0), (5.1, .18, 1.1), ac, biseau=.03), boite((-2.6, -.68, -.22), (5.1, .18, .62), ac, biseau=.03)])
    B = famille("droite", [boite((2.6, 0, .0), (5.1, 1.55, .20), ac, biseau=.03), boite((2.6, .68, -.0), (5.1, .18, 1.1), ac, biseau=.03), boite((2.6, -.68, -.22), (5.1, .18, .62), ac, biseau=.03)])
    P = famille("eclisse", [boite((0, 0, .16), (2.3, 1.05, .12), pq, biseau=.03)])
    ch = Mat("cordon")
    vc = ch.n("Value", sortie=None)
    ch.fin(ch.principe((.35, .33, .33), .35, .8, emission=(1, .36, .05), force=vc.outputs[0]))
    so = []
    for i in range(17):
        o = sphere((-.02, -.56 + i * .07, .14), .10, ch.m, s=18)
        o.scale = (1.15, .62, .7)
        so.append(o)
    from kola import ouvrier
    mb = metal("boulon", (.80, .74, .62), .20, .2, .2)
    Bo = []
    for x in (-.78, -.42, .42, .78):
        for y in (-.30, .30):
            o = famille("boulon", [revolution([(0, 0), (.165, 0), (.165, .11), (.145, .135), (0, .135)], mb, cotes=6), revolution([(0, -.02), (.205, -.02), (.205, .015), (0, .015)], mb, cotes=32), revolution([(0, .12), (.075, .12), (.075, .20), (.06, .22), (0, .22)], mb, cotes=20)])
            o.children[0].data.polygons.foreach_set("use_smooth", np.zeros(len(o.children[0].data.polygons), bool))
            Bo.append((o, x, y))
    cl = famille("cle", [tube([(0, 0, 0), (0, .55, .04), (0, 1.15, .07)], [.055, .050, .058], metal("cle", (.72, .75, .80), .2, .2, .1), cotes=14), rond(.205, .062, bpy.data.materials["cle"], n=28)])
    pi = Pigeon()
    Ec = Etincelles(120, 5, 60, .020, 2.2)
    panneau((-4, -4, 6), (0, 0, 0), 3, 420, (1, .88, .70), 1.5)
    panneau((4, 1, 4), (0, 0, 0), 2.5, 380, (.45, .72, 1), 1.5)
    c = Camera(36)
    pas = .085

    def image(t):
        vc.outputs[0].default_value = float(5.5 * (1 - SS(t, saute - .25, saute)) * (.8 + .2 * math.sin(t * 40)))
        for i, o in enumerate(so):
            o.scale = tuple(x * max(.001, 1 - SS(t, saute - .1 + i * .012, saute + .05 + i * .012)) for x in (1.15, .62, .7))
        te = SS(t, tire, tire + .5)
        sec = .012 * math.sin(t * 70) * te
        A.matrix_world, B.matrix_world = mat4((-.13 * te + sec, 0, 0)), mat4((.13 * te - sec, 0, 0))
        P.matrix_world = mat4((0, 0, .10 * (1 - BACK(LI(t, saute - .05, saute + .15))) * 8 + .01 * te), rot(0, 0, 1.2 * sec * 40))
        montre(P, t > saute - .06)
        act = None
        for i, (o, x, y) in enumerate(Bo):
            t0 = saute + .10 + i * pas
            k = LI(t, t0, t0 + .16)
            sg = -1 if x < 0 else 1
            inc = 13 * te * (1 + .4 * math.sin(i * 2.1))
            o.matrix_world = mat4((x + sg * .05 * te, y, .22 + 1.1 * (1 - k) ** 2 + .03 * te), rot(0, sg * inc, 0) @ rot(0, 0, 900 * (1 - k) + 20), 1.0)
            montre(o, k > 0)
            if 0 < k < 1:
                act = (x, y)
        dernier = Bo[7]
        x_, y_ = act if act else (dernier[1], dernier[2])
        cl.matrix_world = mat4((x_, y_, .30 + 1.5 * SS(t, tire - .15, tire + .1)), rot(0, 0, -200 + 420 * math.sin(t * 9)), 1.0)
        montre(cl, saute + .08 < t < tire)
        Ec.pose((-.02, -.56 + 1.12 * ((t * 1.9) % 1), .24), t, (0, -.2, 1.0), on=1 - SS(t, saute - .2, saute - .05), sol_=-.5)
        f = math.sin(t * 22)
        pi.pose((-.05, .98, .55 + .10 * abs(math.sin(t * 16)) * (1 - te) * (t > saute)), rot(0, 0, 180 + 8), 1.15, (30 * te + 12 * f * te, 30 * te - 12 * f * te), tete=(12, 0, MIX(0, 24 * math.sin(t * 8), 1 - te)), yeux=1 + .35 * te, bec=.6 * te, regard=(0, -.7))
        u = t / d
        c.pose((.9 - 1.2 * u, -4.3 + .25 * u, 2.75 - .1 * u), (0, .25, .46), 41, tremble=.5 * te, t=t)
        return dict(boulon=(.42, -.30, .5), cordon=(0, -.2, .3))
    return image


# ------------------------------------------------------------------ 8 : une tempête peut le renverser
def ventilo():
    """Gros ventilateur turquoise, souffle vers +x. Renvoie (famille, pale)."""
    m, cr, me = uni("vent_c", (.01, .48, .50), .25, Coat_Weight=.6), uni("vent_b", CREME, .35), metal("grille_v", (.80, .82, .84), .2, 0, .1)
    L = [revolution([(0, 0), (.52, 0), (.54, .06), (.40, .12), (.10, .16), (.07, .30), (.07, 1.0), (0, 1.0)], m, cotes=48), fuseau([(-.42, 0, 1.25), (-.10, 0, 1.25), (.06, 0, 1.25)], [.14, .24, .16], [.14, .24, .16], m, haut=(0, 0, 1))]
    for x, r_ in ((.12, .80), (.30, .74), (.34, .45), (.35, .18)):
        o = rond(r_, .016 if r_ < .8 else .03, me, n=56, cotes=8)
        o.location, o.rotation_euler = (x, 0, 1.25), (0, math.pi / 2, 0)
        L.append(o)
    for i in range(20):
        a = i * math.pi / 10
        L.append(tube([(.12, .80 * math.cos(a), 1.25 + .80 * math.sin(a)), (.28, .76 * math.cos(a), 1.25 + .76 * math.sin(a)), (.35, .15 * math.cos(a), 1.25 + .15 * math.sin(a))], .010, me, cotes=5))
    pa = []
    for i in range(4):
        a = np.linspace(-.42, .42, 9)
        r_ = np.linspace(.08, .70, 8)
        A, R_ = np.meshgrid(a, r_)
        q = np.stack([.12 * np.sin(A * 2.2) * R_ + .08, R_ * np.cos(A + i * math.pi / 2), R_ * np.sin(A + i * math.pi / 2)], -1).reshape(-1, 3)
        pa.append(maillage("pale", q, grille(9, 8), cr))
    pa.append(sphere((.10, 0, 0), .10, m, s=20))
    p = famille("pales", pa)
    f = famille("ventilo", L)
    p.parent = f
    p.location = (0, 0, 1.25)
    return f, p


def renverse(d, chute_=.72, attrape=1.14):
    """Sur son bureau, un ventilateur joue la tempête : la maquette bascule, le pigeon la rattrape de justesse."""
    piece(papier_peint((.62, .08, .05), (.80, .20, .06), .9), expo=.56)
    be = bois("bureau_i", (.46, .19, .07), (.24, .09, .03), .8)
    boite((0, -.3, .95), (7.4, 2.4, .16), be, biseau=.05)
    r = np.random.default_rng(5)
    M = [mat_facade(f"mq{i}", x, .085, .11, objet=True) for i, x in enumerate(MURS)]
    for x in np.arange(-1.3, 2.9, .36):                                        # le quartier miniature
        for y in (.35, .70):
            h = r.uniform(.35, .85)
            boite((x + r.uniform(-.03, .03), y, 1.03 + h / 2), (.27, .28, h), M[r.integers(6)], biseau=.0)
    boite((.6, -.25, 1.035), (4.0, 1.0, .03), uni("rue_m", (.10, .11, .13), .7), biseau=.01)
    from larme import voiture
    tx = taxi()
    tx.matrix_world = mat4((1.55, -.60, 1.05), rot(0, 0, 180), .085)
    t2 = copie(tx)
    t2.matrix_world = mat4((-.45, -.62, 1.05), None, .085)
    G = Gratte(coeur=False)
    f, p = ventilo()
    f.matrix_world = mat4((-1.50, -.55, 1.03), rot(0, 0, -24), .88)
    K = 2.6
    b = ingenieur()
    pi = Pigeon()
    Fi = __import__("avion").Filantes(60, boite_=(7, 1.8, 1.9), em=1.6, coul=(1, .96, .88))
    pa = feuilles(20, 9, .17)
    c = Camera(34)
    S = .46

    def image(t):
        p.matrix_basis = Matrix.Translation((0, 0, 1.25)) @ rot(t * 1500, 0, 0).to_4x4()
        x = LI(t, chute_, attrape)
        an = 5 * math.sin(t * 14) * (t < chute_) * LI(t, 0, .5) + 47 * x ** 2
        y = max(0, t - attrape)
        an += 4 * math.sin(y * 18) * math.exp(-4 * y)
        bord = V(.12, -.30, 1.05)                                             # bascule autour du pied de droite
        R = rot(0, an, 0)
        M_ = Matrix.Translation(Vector(bord)) @ R.to_4x4() @ Matrix.Translation(Vector((-.5 * S, 0, 0))) @ Matrix.Diagonal((S, S, S, 1))
        G.pose(M_, .10 * (1 - x) + .02 * math.sin(t * 20), al=.0)
        Fi.pose(t, -11, c=(.6, -.3, 2.25), op=.42, l=1.2, vide=0)
        vole(pa, t, (.6, -.5, 2.3), (7, 1.6, 2.2), 6)
        # le pigeon accourt et soutient la tour
        q = G.point((.5, 0, 3.55))
        u = SS(t, chute_ + .02, attrape)
        pp = MIX(V(3.0, -.75, 1.04), V(q[0] + .22, -.34, 1.04), u)
        sq = 1 - .28 * math.exp(-6 * y) * (t > attrape)
        pi.pose(pp + V(0, 0, .12 * abs(math.sin(t * 22)) * (1 - LI(t, attrape - .1, attrape))), rot(0, 0, 180 - 62 + 22 * u), .98, (MIX(20, 128, u), MIX(20, 112, u)), ecrase=sq, bec=.85, yeux=1.35, regard=(-.5, .7), tete=(-16 * u, 0, 0))
        a = SS(t, chute_ - .1, chute_ + .2)
        tr = .01 * math.sin(t * 40) * a
        b.pose((.95 - .35 * a, 1.35, .22 + .5 * K), rot(0, 0, 180 - 12), K, mele(((-.13, .24, .28), (.13, .24, .28), (-.075, 0, -.33), (.075, 0, -.33)), ((-.20 + tr, .16, .46), (.20 - tr, .16, .46), (-.075, 0, -.33), (.075, 0, -.33)), a), bouche=.25 + .7 * a, yeux=1.0 + .35 * a, regard=(.6 - .5 * a, -.4), sourcil=.4 + .6 * a, tete=(4, 0, -8))
        k = t / d
        c.pose((.15 + .2 * k, -7.2 + .6 * k, 2.75), (.14, 0, 1.98), 37, roulis=.03 * math.sin(t * 5), tremble=.25 + 1.2 * math.exp(-7 * y) * (t > attrape), t=t)
        return dict(tour=tuple(q))
    return image


# ------------------------------------------------------------------ 9 : tous les 16 ans environ
def seize(d, c0=.12, c1=1.02):
    """Gâteau d'anniversaire : 16 bougies s'allument une à une… et un nuage d'orage les souffle."""
    rendu(.55)
    studio(haut=(.16, .03, .20), bas=(.05, .01, .08), amb=(.90, .75, 1), force=.45, lueur=(.75, .20, .38), centre=(0, 1, .22), large=1.5)
    sol(uni("nappe", (.30, .04, .16), .6), -.02, 30)
    cr, ro, bi = uni("creme_g", (.98, .90, .74), .35, Coat_Weight=.3), uni("glacage", (.98, .24, .30), .25, Coat_Weight=.5), uni("biscuit", (.72, .36, .10), .8)
    revolution([(0, 0), (2.0, 0), (2.1, .05), (2.05, .09), (0, .09)], metal("plat_g", (.85, .86, .88), .2, 0, .1), cotes=90)
    for z, r_, h in ((.09, 1.66, .62), (.71, 1.40, .50)):
        revolution([(0, z), (r_, z), (r_ + .03, z + .06), (r_ + .03, z + h * .42), (r_ - .01, z + h * .44), (r_ - .01, z + h * .54), (r_ + .03, z + h * .56), (r_ + .03, z + h - .05), (r_ - .02, z + h), (0, z + h)], cr, cotes=90)
        for k in range(26):
            a = k * 2 * math.pi / 26
            sphere(((r_ + .01) * math.cos(a), (r_ + .01) * math.sin(a), z + h - .01), .105, ro if k % 2 else cr, s=14).scale = (1, 1, .85)
        q = np.linspace(0, 2 * np.pi, 105)
        tube(np.stack([(r_ + .03) * np.cos(q), (r_ + .03) * np.sin(q), z + h * .62 - .11 * np.abs(np.sin(q * 6.5))], 1), .035, ro, cotes=8)
    L = []
    for i in range(16):
        r_ = 1.12 if i < 11 else .55
        a = (i / 11 if i < 11 else (i - 11) / 5 + .1) * 2 * math.pi - 1.57
        p = V(r_ * math.cos(a), r_ * math.sin(a), 1.21)
        tube([p, p + V(0, 0, .46)], .045, uni(f"boug{i % 4}", [(.02, .55, .58), (1, .66, .05), (.95, .95, .92), (.90, .12, .25)][i % 4], .4), cotes=12)
        L.append(p + V(0, 0, .50))
    fm = Mat("flamme_b")
    w = fm.n("LayerWeight", .5, sortie=1)
    fm.fin(fm.n("Emission", fm.melange(fm.math("SUBTRACT", 1.0, w), (1, .32, .03), (1, .86, .40)), 5.0))
    Fl = []
    for i in range(16):
        o = revolution([(0, 0), (.035, .02), (.062, .07), (.055, .13), (.025, .21), (0, .28)], fm.m, cotes=14)
        Fl.append(o)
    Lp = [lampe((0, -.6, 2.3), 60, (1, .62, .25), .6)]
    from jupiter import mat_nuage, cumulus
    n_ = cumulus(mat_nuage("orage_n", (.34, .38, .52), (.10, .11, .24), em=.10), 7)
    ey, no = uni("oeil_n", (.97, .97, .97), .2), uni("pup_n", (.01, .01, .015), .1)
    V_ = []                                                                    # le nuage a un visage
    for s in (-1, 1):
        a, b_ = sphere((0, 0, 0), .17, ey, s=24), sphere((0, 0, 0), .085, no, s=18)
        so_ = fuseau([(-.18, 0, 0), (0, 0, .02), (.18, 0, 0)], .035, .03, no, n=10, cotes=10)
        V_.append((a, b_, so_, s))
    bo = sphere((0, 0, 0), .15, no, s=24)
    Fi = __import__("avion").Filantes(70, boite_=(7, 2.2, 1.5), em=1.6, coul=(.85, .9, 1))
    fu = Fumee(48, (.8, .8, .86), .35, .45, 2, g=3)
    pi = Pigeon()
    panneau((-4, -5, 6), (0, 0, 1), 3.5, 620, (1, .88, .74), 1.3)
    panneau((5, 2, 4), (0, 0, 1), 2.5, 420, (.6, .5, 1), 1.5)
    c = Camera(34)
    so0 = c1 + .30

    def image(t):
        n = 16 * LI(t, c0, c1)
        x = max(0, t - so0)
        for i, (o, p) in enumerate(zip(Fl, L)):
            k = BACK(LI(n, i, i + 1.6)) * (1 - SS(t, so0 + .10 + .05 * (p[0] + 1.2), so0 + .24 + .05 * (p[0] + 1.2)))
            pen = 8 * math.sin(t * 11 + i) + 62 * SS(t, so0, so0 + .15)
            o.matrix_world = mat4(p, rot(6 * math.sin(t * 9 + 2 * i), pen, 0), (max(.001, k), max(.001, k), max(.001, k * (1 + .12 * math.sin(t * 23 + i)))))
        Lp[0].data.energy = 75 * n / 16 * (1 - SS(t, so0 + .1, so0 + .35))
        e = BACK(LI(t, c1 - .28, c1 + .10))
        g = SS(t, c1 + .05, so0)
        sf = SS(t, so0, so0 + .08)
        q = V(-3.6 + 2.55 * e - .16 * g + .22 * sf, .25, 3.02 + .06 * math.sin(t * 3))
        gr = 1 + .14 * g - .12 * sf
        n_.matrix_world = mat4(q, None, (1.02 * gr, .75 * gr, .95 * gr))
        for a, b_, so_, s in V_:
            z = q + V(.30 + s * .25, -.72, .12)
            a.location, a.scale = z, (1, .6, 1.1)
            b_.location = z + V(.055, -.085, -.03)
            so_.matrix_world = mat4(z + V(0, -.05, .22), rot(0, s * -22, 0), 1)
        bo.location, bo.scale = q + V(.50, -.74, -.26), (.55 + .25 * sf, .4, .65 + .3 * sf)
        Fi.pose(t, -14, c=(1.2, -.2, 2.25), op=.5 * sf, l=1.4, vide=0)
        fu.jet((0, -.2, 1.8), (1.1, 0, .9), t, .9, .05, .22, .8 * SS(t, so0 + .2, so0 + .35), .7)
        pi.pose((1.22, -2.05, .0), rot(0, 9 * sf, 180 + 20), 1.15, (8 + 60 * sf, 8 + 45 * sf), tete=(-6, 0, 12), bec=.15 + .6 * sf, yeux=1.05 + .25 * sf, regard=(-.6, .5))
        u = t / d
        c.pose((.5 - .7 * u, -8.7 + .8 * u, 3.5), (-.03, 0, 1.55), 34, tremble=.4 * sf, t=t)
        return dict(gateau=(0, 0, 2.6))
    return image


# ------------------------------------------------------------------ 10 : chaque nuit
def ciel_nuit(expo=.95, horizon=(.26, .14, .46), zen=(.012, .024, .15)):
    rendu(expo)
    ciel(sol=(.4, .6, .3), zenith=zen, horizon=horizon, bas=(.05, .05, .12), nuages=.25, ech=.8, force=1.0, halo=.2, ambiance=.55, teinte_nuage=(.30, .24, .50))
    soleil((-.45, .55, -.50), 1.9, (.45, .58, 1.0), .04)


def nuit(d):
    """La ville dort ; sur le gratte-ciel, des éclats de soudure crépitent à tous les étages."""
    ciel_nuit()
    ville(nuit=1.0, g=5, avant=5.2, fond=40, haut=1.0, cote=20)
    chaussee(nuit=.6, mouille=.9)
    lu = Lune(1.9)
    lu.o.location = (-7.5, 42, 27)
    lu.o.data.materials[0] = brille("lune_b", (1, .93, .78), 2.2)
    G = Gratte(nuit=.10, coeur=False)
    tx = taxi()
    tx.matrix_world = mat4((-3.9, -5.2, 0), None, .42)
    for x in (-3.3, 3.3):
        r_ = reverbere(2.0, allume=1)
        r_.matrix_world = mat4((x, -3.0, .08), rot(0, 0, 0 if x < 0 else 180), .8)
        lampe((x * .84, -3.0, 2.0), 60, (1, .62, .28), .15)
    E = [Etincelles(80, 11 + i, 230, .050, 2.4) for i in range(6)]
    Q = [(-.20, -.52, 1.75), (.30, -.52, 2.45), (-.34, -.52, 3.15), (.12, -.52, 3.75), (.52, -.1, 2.9), (.38, -.52, 1.35)]
    pi = Pigeon()
    c = Camera(27)
    S = 3.0

    def image(t):
        M = mat4((0, 0, .09), rot(0, 0, -20), S)
        G.pose(M)
        for i, (e, q) in enumerate(zip(E, Q)):
            p = np.array(M @ Vector(q))
            n = np.array(M.to_3x3() @ Vector((0, -1, 0) if i != 4 else (1, 0, 0))) / S
            e.pose(p, t + .3 * i, n * .8 + V(0, 0, .25), on=1.0 if math.sin(t * 9 + i * 2.1) > -.75 else .15, sol_=-5, vie=1.1)
        u = t / d
        c.pose((3.6 - 1.4 * u, -18.5 + 3.2 * u, 3.4 + 1.2 * u), (-.1, 0, 7.0 + .3 * u), 27)
        return dict(tour=(0, 0, 9))
    return image


def soudeur(d):
    """Dans les étages : cloison ouverte, une grande diagonale d'acier, des soudeurs, et le pigeon masqué."""
    rendu(.62)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.20, .26, .55), .55), m.sortie.inputs[0])
    nf = mat_facade("loin_n", (.05, .055, .12), .30, .42, 1.0)
    r = np.random.default_rng(4)
    for i in range(9):                                                         # la ville par la baie vitrée
        h = r.uniform(2.5, 6)
        boite((-7 + i * 1.75, 12, h / 2 - 1.2), (1.5, 1.5, h), nf)
    boite((0, 20, 5), (60, .1, 40), brille("nuit_f", (.035, .035, .16), 1.0))
    lu = sphere((2.6, 18, 8.8), .95, brille("lune_b", (1, .93, .78), 2.2), s=40)
    boite((0, 0, -.15), (16, 8, .3), bois("parquet_s", (.34, .17, .10), (.20, .09, .05), .4, axe=1))
    al, pl = metal("montant", (.55, .58, .64), .3, 0, .2), uni("platre", (.80, .68, .52), .8)
    for x in np.arange(-5, 5.1, 1.25):
        boite((x, 2.2, 2.4), (.07, .10, 4.8), al)
    boite((0, 2.2, .42), (12, .12, .84), pl)
    boite((0, 2.2, 4.9), (12, .12, .50), pl)
    boite((-3.3, 1.9, 1.5), (1.7, .08, 3.0), pl).rotation_euler = (-.14, .03, 0)    # panneau de cloison déposé
    ac = peinture("diago", (.62, .10, .03), .45, .2)
    pq = metal("plaque_s", (.58, .62, .70), .28, .3, .2)
    A, B = V(-3.2, 1.35, 5.2), V(1.9, 1.35, -.1)
    q = (Vector(B) - Vector(A)).to_track_quat("X", "Z").to_matrix()
    for dz in (-.26, .26):
        o = boite((0, 0, 0), (7.6, .62, .09), ac, biseau=.02)
        o.matrix_world = mat4((A + B) / 2, q) @ Matrix.Translation((0, 0, dz))
    o = boite((0, 0, 0), (7.6, .10, .52), ac)
    o.matrix_world = mat4((A + B) / 2, q)
    o = boite((0, -.36, 0), (1.9, .07, .78), pq, biseau=.02)
    C_ = A + (B - A) * .56
    o.matrix_world = mat4(C_, q) @ Matrix.Translation((0, -.05, 0))
    for sx in (-.85, .85):
        for z in (-.3, .3):
            s_ = sphere((0, 0, 0), .05, pq, s=12)
            s_.matrix_world = mat4(C_, q) @ Matrix.Translation((sx, -.13, z))
    K = 2.3
    b1, p1 = soudeur_("s1")
    b2, p2 = soudeur_("s2", (.03, .30, .55))
    E1, E2 = Etincelles(260, 3, 130, .018, 2.6), Etincelles(150, 8, 90, .015, 2.2)
    pi = Pigeon(casque=True)
    mq = boite((0, .175, .10), (.27, .035, .26), uni("mq_p", (.05, .06, .075), .35, .4), biseau=.015)
    vt = boite((0, .197, .115), (.17, .012, .075), uni("mq_v", (.02, .30, .16), .05, emission=.6, Coat_Weight=1), biseau=.006)
    for o in (mq, vt):
        o.parent = pi.t
    es = metal("escabeau", (.95, .55, .05), .4, 0, .2)
    for x in (-1.72, -1.02):
        tube([(x, .55, 0), (x + .05 * (1 if x < -1.3 else -1), .8, 1.25)], .035, es, cotes=8)
    for z in (.35, .75, 1.22):
        boite((-1.37, .60 + .18 * z, z), (.72, .22, .05), es)
    lampe((-3, -2.5, 3.5), 130, (1, .55, .25), .5)
    lampe((4, -1, 4), 150, (.40, .50, 1), .6)
    Fu = Fumee(70, (.65, .72, .95), .30, .5, 1.6, g=6)
    c = Camera(32)
    M_ = mat4(C_, q)
    w1, w2 = np.array(M_ @ Vector((.96, -.45, .10))), np.array(M_ @ Vector((-.96, -.45, .05)))

    def image(t):
        E1.pose(w1 + V(0, 0, .03 * math.sin(t * 5)), t, (-.15, -.85, .45))
        E2.pose(w2, t + .4, (-.3, -.8, .35))
        h = .02 * math.sin(t * 31)
        b1.pose((1.72, .38, .392 * K), rot(0, 0, 40), K, ((-.16, .25, .20 + h * .3), (.05, .27, .20), (-.10, .04, -.33), (.10, -.06, -.33)), tete=(8, 0, 12))
        b2.pose((-1.40, .55, 1.25 + .392 * K * .93), rot(0, 0, -18), K * .93, ((-.05, .25, .16), (.16, .25, .18), (-.08, .02, -.33), (.08, -.02, -.33)), tete=(6, 0, -10))
        leve(p1, 0)
        leve(p2, 0)
        pi.pose((.20, -.55, 0), rot(0, 0, 180 - 24 + 30 * math.sin(t * 2.2)), 1.05, (6, 70 + 14 * math.sin(t * 16)), tete=(4, 0, 0), yeux=1, avance=(0, 0))
        Fu.jet((w1[0], w1[1], w1[2] + .1), (-.1, .1, 1.0), t, 1.5, .08, .5, .6, .3)
        u = t / d
        c.pose((-.9 + 1.0 * u, -6.9 + .7 * u, 2.15), (.05, 0, 2.15), 32)
        return dict(plaque=tuple(C_ + V(0, -.6, .6)))
    return image


# ------------------------------------------------------------------ 12 : le matin, les employés reviennent
def plante(x, y, k=1.0, g=8):
    r = np.random.default_rng(g)
    po = revolution([(0, 0), (.34, 0), (.45, .62), (.41, .62), (.37, .55), (0, .55)], uni("pot_b", (.95, .42, .05), .35, Coat_Weight=.5), cotes=36)
    f = uni("feuille_b", (.03, .34, .08), .35, Coat_Weight=.3)
    L = [po]
    for i in range(15):
        a, h = i * 2.4, r.uniform(1.0, 2.1)
        t_ = V(math.cos(a), math.sin(a) * .8, 0)
        L.append(fuseau([V(0, 0, .5), V(0, 0, .5 + h * .7) + t_ * .22, V(0, 0, .5 + h) + t_ * .75], [.03, .19, .015], [.015, .02, .008], f, n=14, cotes=10))
    e = famille("plante", L)
    e.matrix_world = mat4((x, y, 0), None, k)
    return e


def gobelet():
    m = uni("gob", (.96, .94, .90), .5)
    return famille("gobelet", [revolution([(0, 0), (.030, 0), (.040, .095), (0, .095)], m, cotes=20), revolution([(0, .093), (.043, .093), (.043, .108), (0, .112)], uni("gob_c", (.30, .13, .05), .4), cotes=20), revolution([(.0345, .030), (.0385, .070)], uni("gob_b", (.02, .45, .48), .6), cotes=20)])


def employe(i):
    from pilote import equipage
    g, c_, ch, pe = [((.02, .28, .50), (1, .62, .05), (.10, .04, .015), (.80, .47, .30)), ((.72, .07, .16), (.95, .90, .75), (.015, .01, .008), (.40, .20, .11)), ((.03, .38, .28), (.90, .20, .04), (.62, .30, .08), (.92, .62, .46)), ((.40, .12, .42), (.98, .72, .2), (.30, .28, .27), (.70, .40, .24))][i % 4]
    return equipage(f"emp{i}", ch, pe, gilet=g, cravate=c_)


def marche_(b, p, R, K, t, ph=0.0, f=1.6, mains=None, **k):
    """Pas de marche vers l'avant du corps."""
    w = t * f * 6.283 + ph
    pi_ = lambda s, q: (s * .07, .17 * math.sin(w + q), -.33 + .07 * max(0, math.cos(w + q)))
    m = mains or ((-.20, -.13 * math.sin(w), .04), (.20, .13 * math.sin(w), .04))
    b.pose(np.asarray(p, float) + V(0, 0, .392 * K + .03 * K * abs(math.cos(w))), R, K, (m[0], m[1], pi_(-1, 0), pi_(1, math.pi)), **k)


def matin(d):
    """Grand soleil : les employés passent avec leur café ; derrière la plante, soudeur et pigeon retiennent leur souffle."""
    piece(uni("mur_m", (.98, .70, .24), .8), uni("moquette", (.05, .36, .36), .95), expo=.58, y=4.2)
    for x in (-3.0, -.2, 2.6):
        fenetre(x, 3.4, 2.3, 2.5, y=4.05, coul=(1, .86, .56), f=2.0)
    soleil((-.35, .55, -.62), 2.6, (1, .84, .58), .03)
    be = bois("bureau_m", (.68, .36, .14), (.42, .20, .07), .8)
    for x, y in ((-3.0, 2.6), (.6, 2.8)):
        boite((x, y, .95), (2.0, .9, .10), be, biseau=.03)
        for s in (-.9, .9):
            boite((x + s, y, .46), (.08, .8, .92), be)
        boite((x, y, 1.14), (.62, .46, .26), uni("machine_e", (.02, .44, .46), .35), biseau=.06)      # machine à écrire
        boite((x, y + .14, 1.36), (.46, .02, .34), uni("feuille_e", (.96, .95, .90), .8, emission=.1))
    K = 2.15
    pl = [plante(1.42, .05, 1.0, 8)]
    b, pv = soudeur_("s1")
    pi = Pigeon()
    Em = [employe(i) for i in range(3)]
    Go = [gobelet() for _ in range(2)]
    ma = famille("mallette", [boite((0, 0, 0), (.13, .46, .32), uni("cuir", (.30, .10, .03), .4, Coat_Weight=.3), biseau=.03), tube([(0, -.09, .16), (0, -.07, .22), (0, .07, .22), (0, .09, .16)], .016, uni("cuir_p", (.10, .04, .02), .4), cotes=8)])
    Fu = Fumee(40, (.9, .9, .92), .38, .45, 1.8, g=2)
    c = Camera(33)

    def image(t):
        R = rot(0, 0, -90)
        X = [-1.45 + .85 * t, -2.75 + .95 * t, -4.2 + 1.1 * t]
        Y = [1.35, 1.15, 1.5]
        for i, (e, x, y) in enumerate(zip(Em, X, Y)):
            ca = (.17, .25, .20)
            if i < 2:
                marche_(e, (x, y, 0), rot(0, 0, -90 - 26), K, t, i * 2.1, 1.5, ((-.20, .05 * math.sin(t * 9), .03), ca), yeux=.8 + .25 * (i == 1), bouche=.25 + .2 * math.sin(t * 8 + i) ** 2, regard=(.1, 0), tete=(0, 0, 10), sourcil=.1)
                h = np.array(e.racine.matrix_world @ Vector(ca))
                Go[i].matrix_world = mat4(h + V(.02, -.05, -.06), rot(0, 0, 0), K * .95)
            else:
                marche_(e, (x, y, 0), rot(0, 0, -90 - 20), K, t, 1, 1.5, yeux=.9, bouche=.15, tete=(0, 0, 8))
            if i == 0:
                ma.matrix_world = mat4(np.array(e.racine.matrix_world @ Vector((-.20, .05 * math.sin(t * 9), .03))) + V(0, 0, -.44), rot(0, 0, -90 - 26 + 90), 1.0)
        # le soudeur caché, une feuille dans chaque main
        re = SS(t, .15, .45)
        w = .01 * math.sin(t * 50)
        b.pose((1.02, .62, .392 * K - .02 + .02 * re), rot(0, 0, 180 + 22), K, ((-.19 + w, .22, .26), (.13 + w, .16, .46), (-.10, .05, -.28), (.10, .05, -.28)), yeux=1.35, regard=(.95 * math.sin(t * 2.2 - .6), .0), bouche=.06, sourcil=1, tete=(-3, 0, 26 + 8 * math.sin(t * 2.2 - .6)))
        leve(pv, 1.25)
        pl[0].matrix_world = mat4((1.42 + .01 * math.sin(t * 40), .05, 0), None, 1.0)
        pi.pose((.42, -.55, 0), rot(0, 0, 180 + 12), 1.05, (4, 6), avance=(0, SS(t, .2, .5)), tete=(-4, 0, 16 * math.sin(t * 3)), yeux=1.15, regard=(.8 * math.sin(t * 3), .1))
        Fu.jet((1.62, .55, 2.75), (.05, 0, .8), t, 1.1, .04, .22, .8, .25)
        u = t / d
        c.pose((-.35 + .35 * u, -6.6 + .5 * u, 2.05), (.05, 0, 1.55), 41)
        return dict(soudeur=(1.5, .8, 2.5))
    return image


# ------------------------------------------------------------------ 13 : version officielle
def officiel(d, danger=1.30):
    """Conférence de presse au pied de la tour : grand sourire, pouce levé… et la tour couverte de pansements derrière."""
    jour(.60, zen=(.01, .24, .60), hor=(.50, .86, .92), nua=.30, s=(.45, .62, -.55), chaud=(1, .88, .66), force=4.8, sol_=(-.5, -.4, .5), bas=(.50, .74, .78))
    ville(g=6, avant=5.4, fond=30, haut=.95, cote=17)
    chaussee()
    G = Gratte(coeur=False)
    S = 3.0
    M0 = mat4((0, 0, .09), rot(0, 0, 12), S)
    for x, z, a, k in ((-.16, 1.62, 28, 1.25), (.20, 2.55, -24, 1.45), (-.14, 3.40, 20, 1.3), (.24, 1.25, -8, .8)):
        o = pansement(.42, 1.5)
        o.matrix_world = M0 @ Matrix.Translation((x, -.515, z)) @ rot(0, a, 0).to_4x4() @ Matrix.Diagonal((k / S, k / S, k / S, 1))
    b = employe(0)
    for k in ("brasg", "brasd"):
        pass
    bo, no, me = bois("pupitre", (.52, .22, .08), (.30, .11, .04), 1.2, axe=2), uni("mic_n", (.02, .02, .025), .4), metal("mic_m", (.75, .77, .80), .25, 0, .1)
    Y0 = -9.2
    boite((0, Y0, .60), (1.35, .55, 1.2), bo, biseau=.04)
    boite((0, Y0 - .05, 1.23), (1.55, .75, .10), bo, biseau=.03)
    o = revolution([(0, 0), (.26, 0), (.26, .04), (.20, .05), (0, .05)], uni("medaille", (1, .66, .10), .25, .6), cotes=40)
    o.location, o.rotation_euler = (0, Y0 - .28, .68), (math.pi / 2, 0, 0)
    for i, x in enumerate((-.42, -.22, 0, .22, .42)):
        tube([(x, Y0 - .15, 1.27), (x * .8, Y0 - .22, 1.45), (x * .7, Y0 - .18, 1.58 + .04 * (i % 2))], .018, me, cotes=8)
        s_ = sphere((x * .7, Y0 - .17, 1.64 + .04 * (i % 2)), .075, no, s=18)
        rond(.060, .018, uni(f"bague{i}", [(.9, .1, .05), (1, .65, .05), (.02, .45, .5), (.95, .95, .9), (.5, .1, .4)][i], .4), n=24).location = (x * .7, Y0 - .17, 1.60 + .04 * (i % 2))
    K = 2.05
    pi = Pigeon()
    # photographes de dos, en bas
    Ph = [nu(Bonhomme(f"ph{i}", x, "aventurier", cheveux=h)) for i, (x, h) in enumerate((((.90, .30, .03), (.05, .02, .01)), ((.02, .36, .40), (.50, .22, .05))))]
    Ap = []
    for i in range(2):
        a = famille("photo", [boite((0, 0, 0), (.20, .10, .13), no, biseau=.02), revolution([(0, 0), (.06, .0), (.085, .05), (.078, .05), (.05, .02), (0, .02)], me, cotes=32)])
        a.children[1].location, a.children[1].rotation_euler = (.16, .05, .10), (-math.pi / 2, 0, 0)
        Ap.append((a, sphere((0, 0, 0), .11, brille(f"flash{i}", (1, .97, .9), 30), s=16), lampe((0, 0, 0), 0, (1, .95, .88), .1)))
    c = Camera(29)

    def image(t):
        G.pose(M0, .008 * math.sin(t * 7))
        a = SS(t, danger - .25, danger)
        b.pose((0, Y0 + .62, .392 * K + .62), rot(0, 0, 180 + 5 * math.sin(t * 2)), K, (MIX(V(-.20, .18, .20), V(-.22, .22, .18), a), MIX(V(.19, .20, .20), V(.27, .20, .43), a), (-.075, 0, -.33), (.075, 0, -.33)), bouche=.30 + .35 * abs(math.sin(t * 12)) * (1 - a) + .35 * a, yeux=1.0 - .35 * a * (t < danger + .5), regard=(.3 * math.sin(t * 3), 0), sourcil=.5, tete=(-2, 7 * a, 6 * math.sin(t * 3)))
        pi.pose((1.05, Y0 + .1, .0), rot(0, 0, 180 + 24), 1.15, (5, 5), avance=(0, 0), tete=(-26 * SS(t, .8, 1.1) * (1 - SS(t, 1.7, 1.9)), 0, 30 * SS(t, .8, 1.1) * (1 - SS(t, 1.7, 1.9))), yeux=1.2, regard=(-.5 + .4 * math.sin(t * 4), .7), bec=.05)
        for i, (p, (ap, fl, lp)) in enumerate(zip(Ph, Ap)):
            x = (-1.12, 1.18)[i]
            q = V(x, Y0 - 1.85, .30 + .02 * math.sin(t * 6 + i))
            p.pose(q, rot(0, 0, -18 if x > 0 else 18) @ rot(0, 0, 0), 1.55, ((-.10, .20, .44), (.10, .20, .44), (-.075, 0, -.33), (.075, 0, -.33)))
            h = np.array(p.racine.matrix_world @ Vector((0, .26, .47)))
            ap.matrix_world = mat4(h, rot(0, 0, -18 if x > 0 else 18), 1.5)
            T_ = (danger + .05, danger + .45) if i else (danger + .22, .55, danger + .62)
            f = max(math.exp(-((t - z) / .035) ** 2) for z in T_)
            fl.location = lp.location = np.array(ap.matrix_world @ Vector((.16, .14, .12)))
            fl.scale = (.001 + 1.2 * f,) * 3
            lp.data.energy = 260 * f
        u = t / d
        c.pose((.55 - .55 * u, Y0 - 5.9 + .6 * u, 1.55), (.0, Y0 + .6, 2.62), 29)
        return dict(pouce=(.5, Y0, 2.3))
    return image


# ------------------------------------------------------------------ 14, 16 : l'ouragan, au large
COTE = [(-82, 30), (-81.3, 31), (-80.8, 32.1), (-79.3, 33.1), (-78, 33.9), (-76.6, 34.6), (-75.5, 35.25), (-75.9, 36.6), (-76.1, 37.2), (-75.3, 38), (-75, 38.8), (-74.2, 39.6), (-74, 40.5), (-72.2, 40.9), (-70.9, 41.5), (-70, 41.7), (-70.5, 42.5), (-70.3, 43.5), (-68.5, 44.3), (-66.5, 44.9), (-62, 46.5), (-55, 52), (-50, 80), (-98, 80), (-98, 30)]
carte_xy = lambda lon, lat: V((lon + 71.5) * .42, (lat - 37.2) * .55, 0)
OURAGAN = [(-69.3, 30.8), (-70.6, 32.2), (-71.3, 33.4), (-71.3, 34.3), (-70.2, 35.3), (-67.0, 37.0), (-62.0, 39.2), (-56, 41.5)]


def trajet(u):
    from scipy.interpolate import CubicSpline
    q = CubicSpline(np.linspace(0, 1, len(OURAGAN)), np.array(OURAGAN))(np.asarray(u, float))
    return carte_xy(q[0], q[1]) if np.ndim(u) == 0 else np.stack([(q[:, 0] + 71.5) * .42, (q[:, 1] - 37.2) * .55, 0 * q[:, 0]], 1)


class Ouragan:
    """Spirale de ouate qui tourne dans le sens inverse des aiguilles d'une montre, œil au centre."""

    def __init__(self, n=2600, R=2.05, g=2):
        r = np.random.default_rng(g)
        self.n, self.R = n, R
        m = Mat("ouate")
        h = m.attr("h")
        m.fin(m.principe(m.melange(h, (.42, .58, .78), (1, .97, .93)), .95, emission=(.9, .95, 1), force=.10))
        k = r.random(n)
        self.r = R * (.17 + .83 * k ** .75)
        bras = r.integers(0, 3, n) * 2 * np.pi / 3
        et = .22 + .30 * (1 - self.r / R)
        self.a = bras - 2.35 * np.log(self.r / (.17 * R)) + r.normal(0, 1, n) * et * (.9 if True else 1)
        plein = self.r < .52 * R
        self.a[plein] = r.uniform(0, 2 * np.pi, plein.sum())
        self.z = .10 + .55 * np.exp(-((self.r / R - .22) / .22) ** 2) * r.random(n) + .12 * r.random(n)
        self.t = (.055 + .075 * r.random(n)) * (1.25 - .55 * self.r / R)
        self.p = Points("ouate", n, m.m)
        self.h = np.clip(self.z / .55 + .35 * r.random(n), 0, 1)

    def pose(self, p, t, k=1.0, w=1.7):
        a = self.a + w * t
        P = np.stack([self.r * np.cos(a), self.r * np.sin(a), self.z], 1) * k + np.asarray(p, float)
        self.p.pose(P, self.t * k, h=self.h)


def carte_mer(expo=.60):
    rendu(expo)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.55, .75, 1), .55), m.sortie.inputs[0])
    o_ = Mat("ocean_c")
    p = pos(o_)
    b = o_.bruit(p, .55, 6, .6, .6)
    w = o_.bruit(o_.n("Mapping", p, Scale=(1, 2.2, 1)), 5.0, 4, .6, .8)
    o_.fin(o_.principe(o_.melange(o_.plage(b, .3, .7), (.004, .10, .30), (.01, .30, .46)), .22, normale=relief_(o_, w, .45, .05), Coat_Weight=.3))
    sol(o_.m, 0, 60)
    C = [carte_xy(*q) for q in COTE]
    n = len(C)

    def terre_(ep, k, mat, z0=0.0):
        co = [(x, y, z0) for x, y, _ in C] + [(x, y, z0 + ep) for x, y, _ in C]
        me = bpy.data.meshes.new("cote")
        me.from_pydata(co, [], [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
        me.materials.append(mat)
        o = lier(bpy.data.objects.new("cote", me))
        b_ = o.modifiers.new("b", "BEVEL")
        b_.width, b_.segments = k, 2
        return o
    g_ = Mat("herbe_c")
    p = pos(g_)
    g_.fin(g_.principe(g_.melange(g_.plage(g_.bruit(p, 1.1, 6, .6), .35, .65), (.10, .40, .08), (.62, .52, .18)), .9, normale=relief_(g_, g_.bruit(p, 6, 5), .4, .05)))
    sa = terre_(.10, .03, uni("sable_c", (.95, .76, .42), .9))
    bouge_ = lit_co(sa)
    bouge(sa, bouge_ + np.array([.10, -.05, 0]))
    terre_(.20, .04, g_.m)
    from terre import arbre
    a = arbre()
    r = np.random.default_rng(3)
    P = np.array([(x, y, .2) for x, y in zip(r.uniform(-5, 4, 420), r.uniform(-4, 13, 420)) if x < (-2.2 + .32 * y if y < 2.4 else -.6 + .42 * (y - 2.4)) and not (abs(x + 1.3) < 1.0 and abs(y - 1.9) < .9)])
    semis("arbres_c", a, P, r.uniform(.30, .55, len(P)))
    soleil((.50, .45, -.62), 4.6, (1, .90, .74), .02)
    soleil((-.6, .2, -.35), 1.0, (.5, .72, 1), .4)


def scene_carte(d, u0, u1, large_=False, ap=1.15):
    carte_mer()
    G = Gratte(coeur=False)
    ny = carte_xy(-74.0, 40.75) + V(-.16, .10, .20)
    S = .46
    M = [mat_facade(f"mc{i}", x, .07, .09, objet=True) for i, x in enumerate(MURS)]
    r = np.random.default_rng(2)
    for i in range(22):
        a, q = r.uniform(0, 6.28), r.uniform(.42, .85)
        x, y, h = ny[0] - .12 + q * math.cos(a) * .8, ny[1] + .08 + q * math.sin(a) * .55, r.uniform(.18, .48)
        if x < ny[0] + .32:
            boite((x, y, .2 + h / 2), (.17, .17, h), M[i % 6])
    ho = Ouragan()
    pi = Pigeon()
    tr = tube(np.zeros((50, 3)) + np.arange(50)[:, None], .035, uni("trace_c", (1, .25, .02), .4, emission=.9), cotes=8)
    from terre import fleche
    po = fleche(bpy.data.materials["trace_c"])
    ce = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    Fi = None
    jl = [voilier() for _ in range(3)]
    c = Camera(33)

    def image(t):
        if not large_:
            u = MIX(u0, u1, LI(t, -.15, d + .3) ** 1.15)
        else:
            u = MIX(u0, u1, SS(t, .05, d + .35) ** 1.0)
        p = trajet(u)
        ho.pose(p, t, 1.0 + .10 * (0 if large_ else SS(t, ap, ap + .25)) * (1 + .3 * math.sin(t * 9)), 2.6)
        peur = (1 - SS(t, .55, 1.0)) if large_ else SS(t, ap - .1, ap + .2)
        G.pose(mat4(ny, rot(0, 0, 20), S), -.05 * peur * math.sin(t * 16) * .6, (0, 1))
        for i, (o, (x, y)) in enumerate(zip(jl, ((2.5, 1.6), (1.15, 3.0), (3.1, -3.6)))):
            o.matrix_world = mat4((x + .2 * t, y + .05 * math.sin(t * 2 + i), .02), rot(6 * math.sin(t * 5 + i), 8 * math.sin(t * 4 + i), 30 * i), .55)
        # trajectoire (derrière, puis devant quand il tourne)
        v = np.linspace(u0 if not large_ else 0, u if not large_ else MIX(u0, min(1, u1 + .12), SS(t, .15, 1.2)), 50)
        Q = trajet(v) + V(0, 0, .07)
        T_ = np.gradient(Q, axis=0) + 1e-9
        T_ /= np.linalg.norm(T_, axis=1)[:, None]
        U = np.cross(T_, [0, 0, 1.0])
        bouge(tr, (Q[:, None] + .035 * (np.cos(ce)[None, :, None] * U[:, None] + np.sin(ce)[None, :, None] * V(0, 0, 1)[None, None])).reshape(-1, 3))
        montre(tr, large_)
        montre(po, large_ and t > .25)
        po.matrix_world = Matrix.Translation(Vector(Q[-1])) @ Vector(T_[-1]).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((.62, .62, .62, 1))
        f = math.sin(t * 24)
        if large_:
            s = SS(t, .75, 1.0)
            pi.pose(ny + V(-.95, -.55, .0 + .22 * abs(math.sin((t - .8) * 9)) * s), rot(0, 0, 180 + 38), .95, (110 * s, 110 * s), tete=(4, 0, -6), yeux=1.25 - .35 * s, bec=.7 * s, regard=(.5, -.4))
        else:
            pi.pose(ny + V(-.95, -.55, 0), rot(0, 0, 180 + 30), .95, (20 + 80 * peur + 20 * f * peur, 20 + 80 * peur - 20 * f * peur), tete=(8, 0, 10), yeux=1.05 + .3 * peur, bec=.15 + .7 * peur, regard=(.5, -.8))
        k = t / d
        if not large_:
            c.pose((.35 - .1 * k, -8.2 + .45 * k, 7.2 - .3 * k), (-.10, -.80 + .2 * k, .1), 34, tremble=.25 * peur, t=t)
        else:
            c.pose((.25 + .75 * k, -7.5 + .1 * k, 7.1 + .5 * k), (-.05 + .85 * k, -.55 + .25 * k, .1), 33)
        return dict(oeil=tuple(p + V(0, 0, .5)), ny=tuple(ny + V(0, 0, 2.4)))
    return image


def voilier():
    b = uni("coque_v", (.85, .07, .04), .35)
    v = uni("voile_v", (.98, .95, .86), .7)
    return famille("voilier", [fuseau([(-.42, 0, .06), (0, 0, .05), (.45, 0, .10)], [.10, .15, .02], [.07, .09, .03], b, haut=(0, 0, 1), n=16, cotes=14), tube([(0, 0, .1), (0, 0, .95)], .014, uni("mat_v", (.5, .3, .15), .5), cotes=6), maillage("voile", [(.02, 0, .18), (.02, 0, .92), (-.38, .05, .20), (.05, 0, .18), (.05, 0, .80), (.38, .04, .18)], [(0, 1, 2, 2), (3, 5, 4, 4)], v, lisse=False)])


def ouragan(d):
    """Vu du ciel : la spirale remonte vers la ville, au large de la côte."""
    return scene_carte(d, .02, .40)


def large(d):
    """… et elle tourne vers le large. Le pigeon fait la fête."""
    return scene_carte(d, .40, .76, True)


# ------------------------------------------------------------------ 15 : la police se prépare
def gyro_police():
    """Voiture blanche et bleue à gyrophares (sans inscription). Renvoie (famille, lampes)."""
    from larme import voiture
    e = voiture((.90, .92, .95))
    bl = uni("bande_p", (.02, .12, .55), .25, Coat_Weight=1)
    L = [boite((-.05, s * .875, .80), (3.4, .025, .30), bl, biseau=.01) for s in (-1, 1)]
    L.append(boite((.40, 0, 1.74), (.26, 1.1, .10), uni("rampe_p", (.05, .05, .06), .4), biseau=.02))
    mats = []
    for s, k in ((-1, (1, .03, .02)), (1, (.03, .16, 1))):
        m = Mat(f"gyro{s}")
        v = m.n("Value", sortie=None)
        m.fin(m.principe(k, .2, emission=k, force=v.outputs[0]))
        L.append(boite((.40, s * .30, 1.86), (.22, .44, .18), m.m, biseau=.05))
        mats.append(v)
    for o in L:
        o.parent = e
    return e, mats


def police(d, evac=.95):
    """À l'aube, au pied de la tour : voitures, barrières, bus vides alignés ; l'agent étudie le plan. Le pigeon salue."""
    jour(.62, zen=(.03, .07, .34), hor=(1.0, .50, .30), nua=.40, s=(.55, .55, -.34), chaud=(1, .66, .42), force=3.6, sol_=(-.4, .8, .15), teinte=(1, .72, .62), bas=(.35, .26, .30))
    ville(nuit=.5, g=9, avant=5.4, fond=30, haut=.95, cote=17)
    chaussee(nuit=.15, mouille=.6)
    G = Gratte(nuit=.2, coeur=False)
    P1, mt = gyro_police()
    P2 = copie(P1)
    from pilote import equipage, casquette, coiffe
    b = Bonhomme("pol", (.03, .08, .32), "aventurier", peau=(.55, .30, .17), cheveux=(.03, .02, .015))
    nu(b)
    ca = casquette()
    coiffe(ca, b, (0, 0, .0))
    o = boite((-.055, .118, .20), (.045, .012, .05), uni("insigne", (1, .66, .10), .25, .7), biseau=.012)
    o.parent = b.racine
    js, bt = uni("bus_j", (1, .52, .01), .3, Coat_Weight=.6), uni("bus_v", (.01, .03, .05), .08, .2, Coat_Weight=1)
    bus = [boite((0, 0, 1.25), (6.4, 1.9, 1.9), js, biseau=.22)] + [boite((-2.5 + .85 * i, 0, 1.68), (.68, 1.94, .55), bt, biseau=.05) for i in range(7)] + [boite((0, 0, .95), (6.45, 1.94, .08), uni("bus_n", (.03, .03, .03), .5))]
    for x in (-2.0, 2.0):
        w = revolution([(0, -1.0), (.42, -1.0), (.42, 1.0), (0, 1.0)], uni("pneu", (.012, .012, .014), .8), cotes=32)
        w.location, w.rotation_euler = (x, 0, .42), (math.pi / 2, 0, 0)
        bus.append(w)
    bus = famille("bus", bus)
    u2 = copie(bus)
    ro, bb = uni("bar_r", (.95, .10, .03), .4), uni("bar_b", (.96, .94, .90), .5)
    Ba = []
    for i in range(3):                                                         # barrières rayées
        L = []
        for k in range(8):
            L.append(boite((-.7 + .2 * k, 0, .78), (.2, .07, .20), ro if k % 2 else bb))
        for s in (-.6, .6):
            L += [tube([(s, -.28, 0), (s, 0, .85)], .035, bb, cotes=8), tube([(s, .28, 0), (s, 0, .85)], .035, bb, cotes=8)]
        Ba.append(famille("barriere", L))
    pl = famille("plan", [boite((0, 0, 0), (.60, .02, .44), uni("plan_f", (.96, .92, .78), .7, emission=.1), biseau=.005)])
    r = np.random.default_rng(2)
    for i in range(12):                                                        # îlots du quartier, et le cercle rouge
        o = boite((-.22 + .145 * (i % 4), -.014, -.135 + .135 * (i // 4)), (.11, .012, .10), uni("ilot", (.55, .62, .62), .8))
        o.parent = pl
    an = rond(.15, .013, uni("cercle_p", (.95, .05, .02), .4, emission=.6), n=32, cotes=8)
    an.rotation_euler = (math.pi / 2, 0, 0)
    an.location = (.0, -.028, 0)
    an.parent = pl
    pi = Pigeon()
    lb, lr = lampe((0, 0, 0), 0, (.10, .30, 1), .3), lampe((0, 0, 0), 0, (1, .10, .05), .3)
    c = Camera(30)
    K = 2.15
    Y = -8.4

    def image(t):
        G.pose(mat4((0, 0, .09), rot(0, 0, 16), 3.0))
        x = -1.1 * (1 - OUT(LI(t, 0, .6)))
        P1.matrix_world = mat4((-2.55 + 2.2 * x, Y + 1.9, 0), rot(0, 0, 180 + 24 - 20 * (1 - OUT(LI(t, 0, .6)))), .62)
        P2.matrix_world = mat4((2.75 - 1.6 * x, Y + 2.3, 0), rot(0, 0, -22), .62)
        bus.matrix_world = mat4((-3.9 - x, -3.2 + .3, 0), rot(0, 0, 180), .62)
        u2.matrix_world = mat4((3.9 - 1.5 * x, -2.9, 0), None, .62)
        f = (t * 3.2) % 1
        mt[0].outputs[0].default_value, mt[1].outputs[0].default_value = (12.0, .2) if f < .5 else (.2, 14.0)
        lr.location, lb.location = (-2.1, Y + 1.2, 1.7), (2.2, Y + 1.5, 1.7)
        lr.data.energy, lb.data.energy = (190 if f < .5 else 5), (5 if f < .5 else 260)
        for i, o in enumerate(Ba):
            k = BACK(LI(t, evac - .30 + .16 * i, evac + .02 + .16 * i))
            o.matrix_world = mat4((-1.9 + 1.9 * i, Y + .95, 1.4 * (1 - min(1, k)) * (k < 1)), rot(0, 0, 0), (1, 1, max(.01, k)))
            montre(o, k > 0)
        m = SS(t, evac - .2, evac + .05)
        ma = (V(-.16, .24, .25), MIX(V(.16, .24, .25), V(.30, .14, .46), m))
        b.pose((-.35, Y, .392 * K), rot(0, 0, 180 - 8 + 14 * m), K, (*ma, (-.085, 0, -.33), (.085, 0, -.33)), bouche=.15 + .6 * m * abs(math.sin(t * 13)), yeux=1.05, regard=(.2, -.6 * (1 - m)), sourcil=-.3, tete=(12 * (1 - m), 0, 14 * m))
        pl.matrix_world = b.racine.matrix_world @ Matrix.Translation((-.06 - .05 * m, .31, .22)) @ rot(24, 0, 180).to_4x4() @ Matrix.Diagonal((.62, .62, .62, 1))
        pi.pose((.95, Y - .25, 0), rot(0, 0, 180 + 16), 1.12, (138 * SS(t, .25, .45), 4), tete=(-4, 0, 0), yeux=1.05, regard=(-.3, .1), bec=.1)
        u = t / d
        c.pose((.55 - .5 * u, Y - 6.5 + .6 * u, 1.75), (.05, Y + .6, 2.05), 30)
        return dict(plan=(-.5, Y - .5, 1.6))
    return image


# ------------------------------------------------------------------ 17, 18 : pas de journaux, puis 1995
def kiosque(plein=False):
    """Kiosque à journaux vert, auvent rayé, présentoirs vides. Ouvert vers −y."""
    ve, cr, ro = peinture("kio", (.01, .26, .18), .35), uni("kio_c", CREME, .5), uni("kio_r", (.88, .10, .04), .6)
    L = [boite((0, .9, 1.55), (3.5, .10, 3.1), ve), boite((-1.72, .2, 1.55), (.10, 1.5, 3.1), ve), boite((1.72, .2, 1.55), (.10, 1.5, 3.1), ve), boite((0, .1, 3.16), (3.9, 2.0, .14), ve, biseau=.03), boite((0, -.50, .48), (3.5, .20, .96), ve, biseau=.02), boite((0, -.58, 1.0), (3.7, .62, .09), cr, biseau=.03)]
    for i in range(3):
        L.append(boite((-1.1 + 1.1 * i, -.62, .50), (.90, .03, .62), uni("kio_f", (.02, .34, .24), .5), biseau=.02))
    n = 12
    for i in range(n):                                                         # auvent
        w = 3.9 / n
        x = -1.95 + (i + .5) * w
        a = np.linspace(0, 1, 7)
        Y, Z = -.85 - .95 * a, 3.10 - .42 * a ** 1.3
        P = np.concatenate([np.stack([np.full(7, x - w / 2), Y, Z], 1), np.stack([np.full(7, x + w / 2), Y, Z], 1), [(x - w / 2, Y[-1], Z[-1] - .16), (x + w / 2, Y[-1], Z[-1] - .16)]])
        o = maillage("auvent", P, [(k, k + 7, k + 8, k + 1) for k in range(6)] + [(6, 13, 15, 14)], ro if i % 2 else cr, lisse=False)
        o.modifiers.new("e", "SOLIDIFY").thickness = .02
        L.append(o)
    me = metal("fil_k", (.70, .72, .76), .25, 0, .1)
    for s in (-1, 1):                                                          # présentoirs en fil de fer
        for z in (1.45, 1.95, 2.45):
            L += [tube([(s * .55, .72, z), (s * 1.6, .72, z)], .014, me, cotes=6), tube([(s * .55, .66, z - .13), (s * 1.6, .66, z - .13)], .014, me, cotes=6)]
        for x in np.linspace(.55, 1.6, 6):
            L.append(tube([(s * x, .74, 1.25), (s * x, .74, 2.75)], .009, me, cotes=5))
    return famille("kiosque", L)


def rue_kiosque(g=4, expo=.58, soir=False):
    if soir:
        jour(expo, zen=(.04, .12, .46), hor=(1.0, .62, .34), nua=.40, s=(-.5, .55, -.45), chaud=(1, .76, .48), force=4.6, sol_=(.5, .6, .3), teinte=(1, .84, .70), bas=(.6, .5, .45))
    else:
        jour(expo, zen=(.02, .20, .44), hor=(.60, .82, .82), nua=.55, s=(-.5, .55, -.55), chaud=(1, .88, .68), force=4.3, sol_=(.5, -.4, .5), bas=(.55, .70, .70))
    ville(g=g, avant=5.6, fond=26, haut=1.0, cote=15, libre=0.5)
    b = chaussee()
    boite((0, 1.6, .03), (30, 9, .10), bpy.data.materials["dalles"], biseau=.02)


def greve(d, grv=.92):
    """Kiosque vide, toile d'araignée, pancartes blanches qui défilent : pas un journal."""
    rue_kiosque()
    k = kiosque()
    k.matrix_world = mat4((0, 1.0, .08), None, 1.0)
    K = 2.05
    b = nu(Bonhomme("kio", (.98, .62, .10), "aventurier", peau=(.82, .50, .34), cheveux=(.55, .53, .50)))
    mo = uni("moust", (.55, .53, .50), .8)
    o = fuseau([(-.075, .135, .095), (0, .150, .112), (.075, .135, .095)], [.014, .030, .014], [.012, .022, .012], mo)
    o.parent = b.tete
    fi = uni("toile", (.95, .97, 1), .5, emission=.35)                         # toile d'araignée
    O_ = V(1.60, .30, 2.92)
    T_ = []
    for i in range(6):
        a = math.pi + i * math.pi / 10
        T_.append(O_ + .95 * V(math.cos(a), 0, math.sin(a)))
        tube([O_, T_[-1]], .006, fi, cotes=4)
    for r_ in (.25, .48, .72, .92):
        tube([O_ + (q - O_) * r_ * (1 - .10 * (i % 2)) for i, q in enumerate(T_)], .006, fi, cotes=4)
    ar = sphere((1.05, .25, 2.35), .05, uni("araign", (.02, .02, .025), .4), s=14)
    pi = Pigeon()
    Gr = []
    for i in range(4):                                                         # grévistes, pancartes blanches
        e = nu(Bonhomme(f"gr{i}", [(.02, .34, .44), (.80, .12, .06), (.30, .12, .36), (.05, .38, .18)][i], "aventurier", peau=[(.80, .47, .30), (.42, .22, .12), (.90, .60, .44), (.62, .36, .2)][i], cheveux=[(.1, .04, .015), (.01, .01, .01), (.5, .22, .06), (.05, .03, .02)][i]))
        p = famille("pancarte", [tube([(0, 0, -.35), (0, 0, .55)], .016, uni("manche_p", (.60, .34, .14), .6), cotes=8), boite((0, 0, .72), (.52, .03, .36), uni("carton", (.97, .94, .86), .7), biseau=.01), boite((0, -.02, .72), (.34, .012, .05), uni("trait_r", (.90, .07, .03), .6)), boite((0, -.022, .72), (.34, .012, .05), bpy.data.materials["trait_r"])])
        q_ = [o for o in p.children if o.name.startswith('boite')][-2:]
        q_[0].rotation_euler, q_[1].rotation_euler = (0, .6, 0), (0, -.6, 0)
        Gr.append((e, p))
    fe = feuilles(5, 3, .30)
    c = Camera(31)

    def image(t):
        a = SS(t, grv - .25, grv)
        b.pose((-.42, 1.05, .08 + .392 * K + .22), rot(0, 0, 180), K, mele(((-.19, .20, .20), (.19, .20, .20), (-.075, 0, -.33), (.075, 0, -.33)), ((-.30, .16, .36), (.30, .16, .36), (-.075, 0, -.33), (.075, 0, -.33)), a), bouche=.10 + .15 * a, yeux=.75 + .25 * a, regard=(.4 * math.sin(t * 3), 0), sourcil=.5 + .5 * a, tete=(0, 9 * a, 0))
        for i, (e, p) in enumerate(Gr):
            x = -4.3 + 1.55 * i + 1.05 * t
            h = (.17, .20, .36 + .03 * math.sin(t * 10 + i))
            marche_(e, (x, -1.45 - .25 * (i % 2), 0), rot(0, 0, -90 - 15), 1.45, t, i * 1.7, 1.5, ((-.20, .1 * math.sin(t * 9 + i), .05), h), bouche=.3 + .5 * abs(math.sin(t * 8 + i)), yeux=.95, sourcil=-.5, tete=(-3, 0, 20))
            p.matrix_world = mat4(np.array(e.racine.matrix_world @ Vector(h)) + V(0, 0, .0), rot(0, 8 * math.sin(t * 8 + i), 0), 1.5)
        ar.location = (1.05, .25, 2.35 - .22 * (1 + math.sin(t * 4)) * .5)
        pi.pose((.72, .42, 1.13), rot(0, 0, 180 - 8), 1.0, (35 * a, 35 * a), tete=(18 * (1 - a), 14 * a, 30 * math.sin(t * 4) * (1 - a)), yeux=1.0, regard=(0, -.5 * (1 - a)), bec=.25 * a)
        u = t / d
        c.pose((.55 - .5 * u, -8.3 + .5 * u, 2.15), (.0, .6, 1.95), 31)
        return dict(kiosque=(0, .5, 2.9))
    return image


def magazine(k=1.0):
    """Magazine, couverture vers −y : une tour en relief devant un soleil (aucun texte)."""
    cv, pg, al, rg, so_ = uni("couv", (.90, .10, .03), .35, Coat_Weight=.5), uni("page", (.97, .95, .90), .7), uni("tour_m", (.88, .93, .98), .4), uni("vitre_m", (.05, .18, .28), .4), uni("soleil_m", (1, .66, .05), .5)
    di = revolution([(0, 0), (.145, 0), (.145, .008), (0, .008)], so_, cotes=40)
    di.location, di.rotation_euler = (0, -.016, .03), (math.pi / 2, 0, 0)
    L = [boite((0, -.010, 0), (.42, .014, .54), cv, biseau=.004), boite((0, .008, 0), (.41, .022, .53), pg), di, boite((0, -.022, .235), (.34, .008, .035), pg),
         boite((0, -.030, .03), (.12, .014, .27), al), maillage("pt", [(-.06, -.037, .165), (.06, -.037, .165), (.06, -.037, .215)], [(0, 1, 2, 2)], al, lisse=False)]
    L += [boite((0, -.037, -.085 + .036 * i), (.121, .008, .014), rg) for i in range(7)] + [boite((x, -.030, -.150), (.022, .012, .09), al) for x in (-.048, 0, .048)]
    return famille("magazine", L)


def public(d, revele=1.28):
    """Les années passent (jour, nuit, jour…) ; en 1995, les magazines arrivent et tout le monde tombe des nues."""
    rue_kiosque(soir=True)
    W = bpy.context.scene.world
    so = [o for o in bpy.data.objects if o.type == "LIGHT"]
    en = [o.data.energy for o in so]
    k = kiosque(True)
    k.matrix_world = mat4((0, 1.9, .08), None, 1.0)
    Mg = [magazine() for _ in range(3)]
    M0 = Mg[0]
    St = []
    for i in range(14):                                                        # exemplaires en rayon
        o = copie(M0)
        x = [-1.45, -1.08, -.71, .71, 1.08, 1.45][i % 6] if i < 12 else (-.9 + 1.6 * (i - 12))
        z = [1.66, 2.16][i // 6] if i < 12 else 1.32
        St.append((o, V(x, 2.50 if i < 12 else 1.28, z + .08)))
    K = 2.15
    Pe = [nu(Bonhomme("l0", (1.0, .55, .03), "aventurier", peau=(.80, .47, .30), cheveux=(.10, .04, .015))), nu(Bonhomme("l1", (.03, .42, .52), "aventurier", peau=(.42, .22, .12), cheveux=(.015, .01, .01))), nu(Bonhomme("l2", (.68, .08, .28), "aventurier", peau=(.92, .62, .46), cheveux=(.62, .30, .08)))]
    X = [(-1.18, -1.25, 14), (1.12, -1.15, -16), (-.05, -.15, 0)]
    p1, p2 = Pigeon("pj"), Pigeon("pv", vieux=True)
    F = Fumee(60, (1, .92, .75), .5, .5, 1.5, g=4)
    c = Camera(31)

    def image(t):
        a = LI(t, .05, revele - .08)                                          # 17 années défilent
        j = .5 + .5 * math.cos(a * 5 * 2 * math.pi) if a < 1 else 1
        for o, e in zip(so, en):
            o.data.energy = e * (.12 + .88 * j)
        x = max(0, t - revele)
        r = BACK(LI(t, revele - .05, revele + .22))
        for i, (o, p) in enumerate(St):
            s = BACK(LI(t, revele - .25 + .02 * i, revele + .0 + .02 * i))
            o.matrix_world = mat4(p, rot(8, 0, 0), max(.001, s * .88))
        for i, (b, (px, py, an)) in enumerate(zip(Pe, X)):
            e = OUT(LI(t, revele - .55 + .08 * i, revele + .02 + .05 * i))
            sg = -1 if px < 0 else 1
            q = V(px + sg * 2.6 * (1 - e) * (1 if i < 2 else 0), py + (2.2 * 0 if i < 2 else 0), .08 + .392 * K)
            sau = .16 * abs(math.sin(x * 9)) * math.exp(-3 * x) * (x > .05)
            m = ((-.155, .27, .17), (.155, .27, .17), (-.08, 0, -.33), (.08, 0, -.33))
            b.pose(q + V(0, 0, sau), rot(0, 0, 180 + an), K, m, bouche=.15 + .85 * r, yeux=1 + .4 * r, regard=(0, -.75 + .75 * SS(t, revele + .55, revele + .7)), sourcil=.2 + .8 * r, tete=(10 - 12 * SS(t, revele + .55, revele + .75), 0, 0))
            montre_b = (i < 2) or t > revele - .5
            b.racine.scale = b.racine.scale
            Mg[i].matrix_world = b.racine.matrix_world @ Matrix.Translation((0, .31, .19)) @ rot(-14, 0, 180).to_4x4() @ Matrix.Diagonal((.92, .92, .92, 1))
            if i == 2 and not montre_b:
                b.racine.matrix_world = Mg[2].matrix_world = mat4((0, 0, -20))
        v = a >= .55
        P_ = (.02, -2.05, .0)
        for p, oui in ((p1, not v), (p2, v)):
            montre(p.e, oui)
            p.pose(P_, rot(0, 0, 180 + 10 * math.sin(t * 2)), 1.0, (30 * r * v, 30 * r * v), tete=(0, 10 * math.sin(t * 9) * (1 - a), 0), bec=.7 * r * v, yeux=(1.0 if r < .1 else 1.3) if not (0.2 < a < .9) else .45, regard=(0, .5 * r))
        F.jet((0, -2.2, .1), (0, -.1, .6), t, .8, .05, .3, .0, .8)
        u = t / d
        c.pose((-.35 + .35 * u, -8.9 + .9 * SS(t, revele - .2, d), 2.05), (0, .4, 1.70), 35, tremble=.5 * math.exp(-5 * x) * (t > revele), t=t)
        return dict(tous=(0, -1, 2.6))
    return image


# ------------------------------------------------------------------ 19 : attends, donc il a failli tomber ?
def attends(d, failli=1.05):
    """Il se retourne vers la tour : derrière lui, il l'imagine qui penche."""
    jour(.60, zen=(.01, .24, .62), hor=(.46, .86, .94), nua=.36, s=(.50, .62, -.52), chaud=(1, .88, .66), force=4.8, sol_=(-.5, -.4, .5), bas=(.50, .74, .78))
    ville(g=12, avant=5.4, fond=30, haut=.95, cote=17)
    chaussee()
    G = Gratte(coeur=False)
    b = nu(Bonhomme("l0", (1.0, .55, .03), "aventurier", peau=(.80, .47, .30), cheveux=(.10, .04, .015)))
    mg = magazine()
    pi = Pigeon()
    tx = taxi()
    tx.matrix_world = mat4((3.4, -5.2, 0), rot(0, 0, 180), .42)
    pietons([(2.3, -2.5, .09), (-2.4, -2.2, .09)], k=.4)
    c = Camera(27)
    K = 1.55
    Y = -11.6

    def image(t):
        s = SS(t, failli - .2, failli + .25)
        G.pose(mat4((0, 0, .09), rot(0, 0, 18), 3.0), .32 * BACK(LI(t, failli, failli + .5)) + .01 * math.sin(t * 8), (math.cos(math.radians(18)), -math.sin(math.radians(18))))
        v = SS(t, .55, .9)
        p = V(-.72, Y, .392 * K)
        b.pose(p, rot(0, 0, 180 + 12 - 30 * v), K, mele(((-.12, .27, .17), (.15, .27, .17), (-.08, 0, -.33), (.08, 0, -.33)), ((-.17, .22, .12), (.24, .02, .50), (-.08, 0, -.33), (.08, 0, -.33)), v), bouche=.20 + .55 * abs(math.sin(t * 11)) * (1 - s) + .6 * s, yeux=1.1 + .3 * s, regard=(.7 * v, .5 * v), sourcil=.5 + .5 * s, tete=(-10 * v, 0, -26 * v))
        mg.matrix_world = b.racine.matrix_world @ Matrix.Translation((-.10 * v, .31, .19 - .06 * v)) @ rot(-24, 0, 180 + 10 * v).to_4x4() @ Matrix.Diagonal((.85, .85, .85, 1))
        f = math.sin(t * 24)
        pi.pose(p + V(.72, .28, -.392 * K), rot(0, 0, 180 - 36), .95, (30 * s + 14 * f * s, 30 * s - 14 * f * s), tete=(-14, 10 * s, 0), yeux=1.1 + .25 * s, bec=.5 * s, regard=(.3, .6))
        u = t / d
        c.pose((.15 - .25 * u, Y - 4.1 - .1 * u, .95), (.12, Y + 1.5, 2.72), 23, roulis=-.05 * s)
        return dict(haut=tuple(G.point((0, 0, 4.6))))
    return image


# ------------------------------------------------------------------ 20 : on recalcule
def recalcul(d, souffle_=1.45, rien=2.35):
    """Soufflerie : la maquette, seule, en plein vent ; la tour passe au vert, le pigeon s'envole, elle ne bouge pas."""
    rendu(.60)
    studio(haut=(.05, .04, .20), bas=(.01, .01, .06), amb=(.72, .80, 1), force=.5, lueur=(.25, .16, .70), centre=(0, 1, .1), large=1.4)
    bl, me = uni("tunnel_b", (.90, .93, .92), .35, Coat_Weight=.4), metal("tunnel_m", (.60, .66, .70), .28, 0, .15)
    so_ = Mat("tunnel_s")
    so_.fin(so_.principe((.05, .045, .17), .35, normale=relief_(so_, so_.bruit(pos(so_), 30, 2), .05, .01), Coat_Weight=.3))
    sol(so_.m, -.02, 30)
    boite((0, .2, .22), (9, 2.9, .44), bl, biseau=.06)
    boite((0, 1.85, 2.6), (12, .10, 6.0), uni("fond_t", (.09, .07, .34), .7))
    for x in np.arange(-5.4, 5.5, 1.35):
        boite((x, 1.78, 2.9), (.05, .05, 5.0), me)
    for z in (1.2, 2.3, 3.4, 4.5):
        boite((0, 1.78, z), (12, .05, .03), me)
    G = Gratte(coeur=False)
    f, p = ventilo()
    f.matrix_world = mat4((-2.35, -.05, .44), None, 1.62)
    S = .72
    X0 = .35
    # filets de fumée qui contournent la tour (posée de travers, une arête face au vent)
    n, m_ = 18, 70
    fu = Mat("filet")
    a_ = fu.attr("op")
    fu.fin(fu.n("MixShader", a_, fu.n("BsdfTransparent"), fu.n("Emission", (.85, 1, .97), 1.5)))
    r = np.random.default_rng(4)
    Fl = []
    for i in range(n):
        Fl.append(tube(np.stack([np.linspace(0, 1, m_), np.zeros(m_), np.zeros(m_)], 1), .020, fu.m, cotes=6))
        Fl[-1].data.attributes.new("op", "FLOAT", "POINT")
        Fl[-1].visible_shadow = False
    Yi, Zi = np.tile([-.62, -.22, .22], 6), np.repeat(np.linspace(.95, 3.9, 6), 3)
    ce = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    blouse = []
    for i, (pe, ch) in enumerate((((.55, .30, .17), (.02, .015, .01)), ((.90, .60, .44), (.45, .18, .04)))):
        b = nu(Bonhomme(f"ch{i}", (.95, .96, .98), "aventurier", peau=pe, cheveux=ch))
        rondes(b, (.90, .15, .05) if i else (.02, .02, .03))
        blouse.append(b)
    od = famille("portable", [boite((0, 0, 0), (.62, .42, .03), uni("pc", (.55, .58, .62), .3, .5), biseau=.01), boite((0, .21, .21), (.62, .03, .42), bpy.data.materials["pc"], biseau=.01)])
    ec = Mat("ecran_pc")
    ve = ec.n("Value", sortie=None)
    ec.fin(ec.n("Emission", ec.melange(ve.outputs[0], (.05, .30, .75), (.05, .80, .30)), 1.6))
    o = boite((0, .192, .215), (.56, .012, .36), ec.m)
    o.parent = od
    G2 = [boite((-.10, .182, .20), (.05, .01, .26), uni("ic_t", (.95, .98, 1), .4, emission=1.2))] + [tube([(.02, .18, .20), (.08, .18, .13), (.20, .18, .31)], .018, bpy.data.materials["ic_t"], cotes=6)]
    for o in G2:
        o.parent = od
    G2 = [(o, o.matrix_basis.copy()) for o in G2]
    tb = boite((1.72, -1.75, .98), (1.5, .75, .07), uni("table_l", CREME, .4), biseau=.02)
    for x in (1.1, 2.34):
        tube([(x, -1.75, 0), (x, -1.75, .96)], .035, me, cotes=8)
    pi = Pigeon()
    panneau((-4, -6, 7), (0, 0, 2), 4, 900, (1, .94, .84), 1.3)
    panneau((6, -2, 5), (0, 0, 2), 3, 520, (.45, .85, 1), 1.5)
    c = Camera(32)
    K = 1.85

    def image(t):
        v = SS(t, souffle_ - .3, souffle_ + .2)
        ok = SS(t, rien - .1, rien + .25)
        p.matrix_basis = Matrix.Translation((0, 0, 1.25)) @ rot(t * 300 + 900 * max(0, t - souffle_ + .2) ** 1.0, 0, 0).to_4x4()
        G.pose(mat4((X0, -.05, .44), rot(0, 0, -45), S), .004 * math.sin(t * 30) * v, (.707, .707), vert=.42 * ok * (.85 + .15 * math.sin(t * 7)))
        for i, o in enumerate(Fl):
            s = np.linspace(-1.9, 4.2, m_)
            y0 = Yi[i] * .8
            sg = np.sign(y0) if y0 else 1
            D = .62 * S + .08
            bo = sg * np.sqrt(np.maximum(0, (abs(y0)) ** 2 + (D ** 2) * np.exp(-((s - .05) / (.62 + .30 * (s > 0))) ** 2)))
            on = .10 * np.clip(s - .5, 0, 3) * np.sin(s * 5 - t * 16 + i)
            yy, zz = bo + on, Zi[i] + .5 * on * np.cos(i)
            Q = np.stack([X0 + s, -.05 + yy, zz], 1)
            T_ = np.gradient(Q, axis=0)
            T_ /= np.linalg.norm(T_, axis=1)[:, None]
            U = np.cross(T_, [0, 0, 1.0])
            W_ = np.cross(T_, U)
            bouge(o, (Q[:, None] + .017 * (np.cos(ce)[None, :, None] * U[:, None] + np.sin(ce)[None, :, None] * W_[:, None])).reshape(-1, 3))
            av = SS(6.1 * (t - souffle_ + .15) * .9 - 1.9 - s, 0, .6)
            o.data.attributes["op"].data.foreach_set("value", np.repeat(av * (.32 + .30 * np.sin(s * 7 - t * 22 + i * 2)) * np.clip((4.0 - s) / 1.5, 0, 1), 6).astype(np.float32))
        # le pigeon s'accroche, puis décolle
        x = max(0, t - rien - .05)
        fl = math.sin(t * 27)
        b0 = V(-.62, -.95, .44)
        q = b0 + V(3.6 * x ** 1.5, -.5 * x, 1.9 * x - .3 * x * x)
        pi.pose(q, rot(0, 22 * v * (x <= 0) + 260 * x, 180 + 20 + 30 * v), 1.05, (MIX(4, 85 + 30 * fl, v), MIX(4, 70 - 30 * fl, v)), tete=(-6, 0, 20), yeux=1 + .35 * v, bec=.8 * v, regard=(-.7, .2))
        a = SS(t, .1, .45) * (1 - SS(t, .75, .95))                            # « pas sûr » : haussement d'épaules
        h = SS(t, rien + .55, rien + .8)
        for i, b in enumerate(blouse):
            w = .03 * math.sin(t * 30 + i) * SS(t, .9, 1.0) * (1 - ok)
            base = ((-.15, .27, .15 + w), (.15, .27, .15 - w), (-.08, 0, -.33), (.08, 0, -.33)) if i == 0 else ((-.14, .18, .18), (.12, .24, .36), (-.08, 0, -.33), (.08, 0, -.33))
            m = mele(base, ((-.32, .12, .34), (.32, .12, .34), (-.08, 0, -.33), (.08, 0, -.33)), max(a, h))
            b.pose([(1.72, -1.02, .392 * K + .02), (-1.50, -1.95, .392 * K)][i], rot(0, 0, [180 + 8, 180 - 30][i]), [K, K][i], m, tete=(6 * (1 - h), 10 * max(a, h) * (1 - 2 * i), (-10, 30)[i] * (1 - max(a, h))), yeux=1.0 + .3 * ok, bouche=.12 + .35 * ok, regard=((-.5, .6)[i] * (1 - a), (-.4, .1)[i]), sourcil=.3 + .5 * max(a, h))
        od.matrix_world = mat4((1.72, -1.78, 1.02), rot(0, 0, 180 - 8 + 180), 1.0)
        for o, mm in G2:
            montre(o, ok > .3)
        ve.outputs[0].default_value = float(ok)
        u = t / d
        c.pose((-.25 + .5 * u, -9.0 + .9 * u, 2.65), (.12, 0, 2.12), 34)
        return dict(tour=tuple(G.point((0, 0, 4.5))), ecran=(1.72, -1.6, 1.3))
    return image


# ------------------------------------------------------------------ 21 : tu serais monté ?
def monter(d, ouvre=.35, doute=1.45):
    """Le hall : l'ascenseur s'ouvre, le pigeon liftier fait signe ; la cabine tangue un peu. Toi, tu hésites."""
    rendu(.60)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.85, .82, .90), .5), m.sortie.inputs[0])
    ma = Mat("mur_hall")                                                       # lambris bleu canard à filets
    q = ma.n("SeparateXYZ", pos(ma), sortie=None).outputs
    u_ = ma.math("ABSOLUTE", ma.math("SUBTRACT", ma.math("FRACT", ma.math("MULTIPLY", q[0], 1.25)), .5))
    ma.fin(ma.principe(ma.melange(ma.plage(u_, .44, .455), (.012, .17, .25), (.90, .55, .16)), .45, normale=relief_(ma, ma.plage(u_, .40, .46), .6, .05)))
    so_ = Mat("damier_s")
    so_.fin(so_.principe(so_.n("TexChecker", pos(so_), (.93, .82, .62), (.80, .20, .04), 1.15, sortie=0), .12, Coat_Weight=.4))
    lo, hi = 1.15, 3.75
    sol(so_.m, 0, 20)
    for s in (-1, 1):
        boite((s * (lo + 3.0), 1.6, 3.2), (6.0, .5, 9.0), ma.m)
    boite((0, 1.6, hi + 2.5), (2 * lo + .02, .5, 5.0), ma.m)
    la = metal("laiton_a", (1, .62, .20), .22, .2, .1)
    for s in (-1, 1):
        boite((s * (lo + .07), 1.30, hi / 2), (.20, .14, hi), la, biseau=.03)
    boite((0, 1.30, hi + .09), (2 * lo + .48, .14, .22), la, biseau=.03)
    # cadran d'étages en demi-cercle, aiguille
    a = np.linspace(0, np.pi, 40)
    tube(np.stack([.62 * np.cos(a), 0 * a + 1.27, hi + .48 + .62 * np.sin(a)], 1), .035, la, cotes=10)
    boite((0, 1.27, hi + .46), (1.34, .06, .07), la)
    for i in range(9):
        q_ = math.pi * (i + .5) / 9
        sphere((.48 * math.cos(q_), 1.28, hi + .48 + .48 * math.sin(q_)), .035, brille("plot", (1, .78, .35), 2.0), s=12)
    ai = boite((0, 0, .21), (.05, .04, .46), uni("aiguille", (.95, .08, .03), .3, emission=.4), biseau=.01)
    # cabine
    ca = [boite((0, 3.55, hi / 2), (2 * lo + .2, .08, hi), uni("cab_f", (.95, .32, .04), .5, Coat_Weight=.3)), boite((-lo - .05, 2.7, hi / 2), (.08, 1.8, hi), uni("cab_c", (.98, .62, .14), .5)), boite((lo + .05, 2.7, hi / 2), (.08, 1.8, hi), bpy.data.materials["cab_c"]), boite((0, 2.7, .0), (2 * lo, 1.8, .06), uni("cab_s", (.55, .05, .04), .9)), boite((0, 2.7, hi - .05), (2 * lo, 1.8, .06), brille("cab_l", (1, .90, .68), 2.4))]
    for i in range(3):
        ca.append(tube([(-lo + .1, 3.42, 1.35 + .05 * 0), (lo - .1, 3.42, 1.35)], .035, la, cotes=10))
    cab = famille("cabine", ca)
    lc = lampe((0, 2.4, hi - .5), 130, (1, .84, .58), .5)
    ac = metal("porte_a", (.74, .78, .82), .22, .6, .15, axe=2)
    Po = [famille("porte", [boite((0, 0, hi / 2), (lo, .07, hi), ac, biseau=.015), boite((0, -.045, hi / 2), (lo * .72, .03, hi * .82), la, biseau=.02), boite((0, -.06, hi / 2), (lo * .64, .03, hi * .78), ac, biseau=.02)]) for _ in range(2)]
    bt = boite((lo + .62, 1.32, 1.65), (.30, .06, .55), la, biseau=.03)
    fb = sphere((lo + .62, 1.28, 1.76), .075, brille("bouton_h", (1, .45, .05), 4), s=20)
    sphere((lo + .62, 1.28, 1.54), .075, uni("bouton_b", (.3, .2, .1), .3), s=20)
    plante(-2.15, .55, 1.15, 5)
    b = nu(Bonhomme("l0", (1.0, .55, .03), "aventurier", peau=(.80, .47, .30), cheveux=(.10, .04, .015)))
    pi = Pigeon()
    panneau((-4, -5, 6), (0, 1, 2), 3.5, 620, (1, .90, .74), 1.3)
    panneau((4, -4, 5), (0, 1, 2), 3, 380, (.55, .80, 1), 1.4)
    c = Camera(30)
    K = 2.15

    def image(t):
        o_ = IOS(LI(t, ouvre - .30, ouvre + .30))
        for s, p in zip((-1, 1), Po):
            p.matrix_world = mat4((s * (lo / 2 + lo * .97 * o_), 1.72, 0))
        ta = 1.6 * math.sin(t * 3.4) * SS(t, ouvre, 1.2)
        cab.matrix_world = mat4((0, 0, .02 * math.sin(t * 6)), rot(0, ta, 0))
        lc.data.energy = 130 * (.35 if 1.28 < t < 1.34 or 1.42 < t < 1.46 else 1)
        ai.matrix_world = mat4((0, 1.22, hi + .48), rot(0, 70 * math.sin(t * 2.4 - .8), 0))
        inv = .5 + .5 * math.sin(t * 9)
        pi.pose((.30, 2.55, .05 + .02 * math.sin(t * 6)), rot(0, ta * 1.5, 180 + 14), 1.62, (MIX(70, 120, inv) * SS(t, ouvre + .1, ouvre + .4), 5), tete=(0, 8 * math.sin(t * 4), 0), yeux=1.0, bec=.15 + .35 * abs(math.sin(t * 9)) * (t > .5), regard=(-.3, .2))
        # il avance, puis recule d'un pas et se tourne vers toi
        av = SS(t, .25, .9)
        v = SS(t, doute - .2, doute + .15)
        x = V(-.95 + .28 * av - .08 * v, -.35 + .55 * av - .25 * v, .392 * K + .03 * abs(math.sin(t * 11)) * av * (1 - SS(t, .9, 1.0)))
        gr = .04 * math.sin(t * 12) * v
        b.pose(x, rot(0, 0, 0 - 18 + 172 * v), K, mele(((-.20, .06 * math.sin(t * 11), .04), (.20, -.06 * math.sin(t * 11), .04), (-.075, .10 * math.sin(t * 11) * (1 - v), -.33), (.075, -.10 * math.sin(t * 11) * (1 - v), -.33)), ((-.15, .22, .33 + gr), (.15, .22, .33 - gr), (-.06, .02, -.33), (.06, .02, -.33)), v), tete=(-4 * (1 - v), 6 * math.sin(t * 5) * v, -10 * (1 - v)), yeux=1.3, bouche=.10 + .22 * v, sourcil=1.0, regard=(.5 * math.sin(t * 4), .1))
        u = t / d
        c.pose((.35 - .25 * u, -7.4 + .8 * u, 2.05), (-.08, .8, 1.98), 35)
        return dict(pigeon=tuple(pi.tete_monde()))
    return image


SCENES = dict(penche=penche, quatre=quatre, eglise=eglise, etudiant=etudiant, calcul=calcul, vent=vent, boulon=boulon, renverse=renverse, seize=seize, nuit=nuit, soudeur=soudeur, matin=matin,
              officiel=officiel, ouragan=ouragan, police=police, large=large, greve=greve, public=public, attends=attends, recalcul=recalcul, monter=monter)
