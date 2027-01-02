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
        w, nz = .125, 12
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
            m = V(*((0, -1), (1, 0), (0, 1), (-1, 0))[i], 0) * .375
            c = V(*((-1, -1), (1, -1), (1, 1), (-1, 1))[i], 0) * .375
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
            a.matrix_local = Matrix.Translation((s * (.185 + .02 * min(1, w / 60)), .05 + .05 * v, .585)) @ rot(75 * v, 0, 0).to_4x4() @ rot(0, -s * (w + 4), 0).to_4x4() @ rot(0, 0, s * 30 * v).to_4x4() @ rot(0, 0, 0 if w < 1 else s * 55 * min(1, w / 90)).to_4x4()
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
    c = m.melange(m.math("MULTIPLY", ca, .85), c, cadre or tuple(min(1, x * .5 + .45) for x in mur))
    vit = m.melange(n_, (.010, .045, .075), (.05, .16, .22))
    c = m.melange(m.math("MULTIPLY", vi, cr), c, vit)
    al = m.math("MULTIPLY", m.math("MULTIPLY", vi, cr), m.plage(n_, 1 - .40 * nuit, 1 - .40 * nuit + .01)) if nuit else 0.0
    return m.fin(m.principe(c, m.math("SUBTRACT", rug, m.math("MULTIPLY", vi, rug - .12)), emission=(1, .62, .22), force=m.math("MULTIPLY", al, 2.2) if nuit else 0.0, normale=relief_(m, m.math("SUBTRACT", 0.0, ca), .5, .03)))


MURS = (BRIQUE, (.86, .68, .44), (.72, .30, .14), (.50, .44, .42), (.90, .78, .62), (.36, .20, .18))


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
    jour(.42, zen=(.008, .10, .20), hor=(.30, .66, .68), nua=.62, s=(.42, .62, -.50), chaud=(1, .82, .56), force=5.2, sol_=(-.5, .5, .35), teinte=(.92, .96, .92), bas=(.25, .30, .30), fc=1.05)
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
    X0, Y0 = -1.28, -12.6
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
        raf = .14 + .05 * math.sin(t * 6.5) + .17 * SS(t, tombe - .55, tombe + .15) * (1 - .25 * SS(t, tombe + .3, secret + .2)) + .012 * math.sin(t * 31)
        G.pose(mat4((0, 0, .09), rot(0, 0, 24), S), raf, (math.cos(math.radians(24)), -math.sin(math.radians(24))))
        vole(pa, t, (0, -3, 4.5), (26, 11, 9), 13)
        vole(p2, t, (0, -14.2, 2.2), (9, 3.0, 4.0), 8)
        Fi.pose(t, -40, c=(0, -3, 6), op=.42, l=3.0, vide=0)
        w = math.sin(t * 17)
        R = rot(0, -74 + 7 * math.sin(t * 9) - 6 * SS(t, tombe - .4, tombe), 0) @ rot(0, 0, 180)
        m = ((-.06, .05, .52), (.06, .05, .52), (-.09, -.05 + .07 * w, -.33), (.09, -.05 - .07 * w, -.33))
        h = V(X0 + .06, Y0 - .10, 1.45)
        b.pose(h + np.array(R @ Vector((0, 0, -.57 * .95))), R, .95, m, bouche=.95, yeux=1.3, regard=(.1 * w, .4), sourcil=1, tete=(-8, 6 * w, 0))
        # le pigeon, en équilibre sur la lanterne
        s = SS(t, secret - .25, secret + .10)
        f = .5 + .5 * math.sin(t * 26)
        ch = SS(t, secret + .02, secret + .28)
        pp = V(X0 + .62, Y0, zl + .02)
        pi.pose(pp, rot(0, 9 * (1 - s) + 3 * math.sin(t * 11), 180 + 20 * (1 - s)), .62, (MIX(50 + 50 * f, 8, s), MIX(70 + 40 * f, 78, s)), tete=(2 - 4 * s, 4 * math.sin(t * 9) * (1 - s), 14 * math.sin((t - secret) * 7) * s), bec=.8 * (1 - s), yeux=1.15 - .25 * ch, regard=(.9 * math.sin((t - secret) * 7) * s, 0), avance=(0, 1.0 * ch))
        q = pp + V(0, 0, .42)
        k = IOS(LI(t, secret - .38, secret + .12))
        A, B = V(-.25 + .25 * t, -19.2 + .5 * t, 1.25), V(.15, 0, 6.35)
        A2, B2 = q + V(.18, -1.55 - .1 * (t - secret), .02), q + V(.16, 0, .06)
        c.pose(MIX(A, A2, k), MIX(B, B2 + (B2 - A2) * 4, k) if k < 1 else B2 + (B2 - A2) * 4, MIX(24, 27, k), roulis=-.05 * (1 - k) - .02 * math.sin(t * 3), tremble=.5 * (1 - k) + .12, t=t)
        return dict(pigeon=tuple(pi.tete_monde()), haut=tuple(G.point((0, 0, 5.0))))
    return image


# ------------------------------------------------------------------ 2 : New York 1978, 59 étages, 4 pieds
def quatre(d, etages=2.0, pieds=3.15):
    """La caméra dévale la façade avec le pigeon, puis découvre les 4 pieds, qui s'allument un par un."""
    jour(.42, zen=(.01, .24, .60), hor=(.55, .84, .92), nua=.32, s=(-.55, .62, -.50), chaud=(1, .86, .62), force=4.9, sol_=(.5, -.4, .5))
    ville(g=5, avant=5.2, fond=30, haut=.9, cote=20)
    chaussee()
    G = Gratte()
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
        G.pose(mat4((0, 0, .09), rot(0, 0, 33), S), .006 * math.sin(t * 5), al=[x * (.80 + .2 * math.sin(t * 9)) for x in L])
        for i, o in enumerate(T):
            x = (i * 5.2 + t * (2.6 + .2 * i)) % 26 - 13
            sg = 1 if i % 2 else -1
            o.matrix_world = mat4((sg * x, -4.7 - 1.7 * (i % 2), 0), rot(0, 0, 180 if sg > 0 else 0), .42)
        cles = ((0, (4.6, -9.2, 18.2), (.1, 0, 14.6), 27), (etages - .15, (6.0, -21.5, 9.2), (.0, 0, 6.9), 27), (pieds - .15, (1.2, -11.6, 1.05), (0, 0, 2.25), 25), (d, (.2, -10.9, .95), (0, 0, 2.15), 25))
        pose_cam(c, t, *cles, roulis=.06 * math.sin(t * 1.5) * (1 - SS(t, 2.4, 3.1)), tremble=.1)
        # le pigeon plane devant la caméra, puis se pose
        a = SS(t, 2.5, 3.15)
        cam = np.array(c.o.location)
        M = c.o.rotation_quaternion.to_matrix()
        dv = np.array(M @ Vector((.42 + .25 * math.sin(t * 1.9), -.30 + .55 * SS(t, .0, 1.2) - .9 * SS(t, 1.3, 2.0), -4.2)))
        p = MIX(cam + dv, V(-1.25, -4.4, .02), a)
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
    jour(.42, zen=(.01, .22, .56), hor=(.62, .84, .84), nua=.28, s=(-.50, .58, -.58), chaud=(1, .87, .64), force=4.9, sol_=(.5, -.4, .5))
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
        pi.pose(top + V(0, 0, -.02 + .25 * math.exp(-4 * x) * abs(math.sin(x * 9)) * (t >= pose_)), rot(0, 0, 180 + 18), .62, (100 * (1 - ok) + 25 * f * (1 - ok) + 3, 100 * (1 - ok) + 25 * f * (1 - ok) + 3), bec=.7 * (1 - ok), yeux=1.2 - .2 * ok, regard=(.3, -.3), tete=(4, 0, 0))
        montre(pi.e, t > pose_ - .31)
        u = t / d
        c.pose((5.2 - 1.0 * u, -12.4 + .9 * u, 5.0 - .5 * u), (-.25, 0, 2.35), 29, tremble=.10 + 1.6 * math.exp(-6 * x) * (t >= pose_), t=t)
        return dict(coin=(1.3, -1.3, 2.9), eglise=tuple(E0 + V(-.1, -.5, 1.5)))
    return image


SCENES = dict(penche=penche, quatre=quatre, eglise=eglise)
