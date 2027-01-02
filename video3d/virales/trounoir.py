"""Tu tombes dans un trou noir, avec ta bouée canard. Jouets, pas à l'échelle. La lumière courbée autour du trou est vraiment calculée
(rayons lumineux dans l'espace de Schwarzschild), le reste est dessiné. Petit trou noir : or sur bleu nuit ; géant : rose et or sur violet ; dedans : néons."""
from decor import *
import terre as T
from arret import Copies, fusion, brut, maille_libre, famille, halo, mat4, lit_co
from jupiter import vif

ORDRE = dict(spaghetti=1, minuscule=2, pieds=3, nouille=4, vise=5, geant=(5, 2.2), bord=6, pareil=7, hublot=8, doute=9, lumiere=10, demitour=11, tombe=(11, 2.35), futur=12, demain=13, minute=14, echappe=15, dixieme=(16, 1.25))

TURQ, PATE, CANARI = (.0, .50, .56), (1.0, .50, .07), (1.0, .62, .0)
ROSE, CITRON, BLANC = (.95, .06, .30), (.42, .80, .04), (.90, .90, .86)


# ------------------------------------------------------------------ le trou noir : vraie courbure de la lumière, calculée une fois puis lue comme une image
R0, PM = 40.0, .60                                                            # distance de l'observateur (en masses), demi-largeur de la carte (tangente)
BORD = math.tan(math.asin(3 * math.sqrt(3) * math.sqrt(1 - 2 / R0) / R0))     # rayon de l'ombre dans la carte


def rayons(inc=12.0, n=1400):
    """Pour chaque direction : où le rayon coupe le disque de gaz (1re et 2e fois) et de combien il est dévié."""
    from scipy.ndimage import map_coordinates
    nt, h = 2600, .012
    th = np.linspace(1e-5, math.atan(PM * 1.5), nt)
    b = R0 * np.sin(th) / math.sqrt(1 - 2 / R0)
    u = np.full(nt, 1 / R0)
    w = np.sqrt(np.maximum(1 / b ** 2 - u ** 2 + 2 * u ** 3, 0))
    m = int(7.2 / h)
    U = np.zeros((m, nt))
    fin_, pris = np.full(nt, m * h), np.zeros(nt, bool)
    libre = np.ones(nt, bool)
    f = lambda u: 3 * u * u - u
    for i in range(m):
        U[i] = u
        k1, l1 = w, f(u)
        k2, l2 = w + h / 2 * l1, f(u + h / 2 * k1)
        k3, l3 = w + h / 2 * l2, f(u + h / 2 * k2)
        k4, l4 = w + h * l3, f(u + h * k3)
        nu, nw = u + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4), w + h / 6 * (l1 + 2 * l2 + 2 * l3 + l4)
        nu, nw = np.where(libre, nu, u), np.where(libre, nw, 0)
        tombe_, part_ = libre & (nu >= .5), libre & (nu <= 0)
        fin_[part_] = (i + u[part_] / np.maximum(u[part_] - nu[part_], 1e-9)) * h
        pris |= tombe_
        libre &= ~(tombe_ | part_)
        u, w = np.clip(nu, 0, .5), nw
    a = np.linspace(-PM, PM, n)
    X, Y = np.meshgrid(a, a)
    p = np.hypot(X, Y) + 1e-9
    t = np.arctan(p)
    jt = (t - th[0]) / (th[1] - th[0])
    i = math.radians(inc)
    ex, ey = X / p, Y / p
    psi = np.arctan2(math.sin(i), -ey * math.cos(i))
    O = []
    for q in (psi, psi + np.pi):
        r = 1 / np.maximum(map_coordinates(U, [q / h, jt], order=1, mode="nearest"), 1 / 90)
        px, py, pz = r * ex * np.sin(q), r * ey * np.sin(q), -r * np.cos(q)
        O += [px / 30, (py * math.sin(i) + pz * math.cos(i)) / 30]
    de = np.interp(t, th, fin_) - (np.pi - t)                                   # déviation, effacée au bord de la carte
    de = np.clip(de, 0, 3.1) * (1 - SS(p, .62 * PM, .97 * PM))
    q = np.pi - t + de
    V3 = np.stack([ex * np.sin(q) - ex * np.sin(t), ey * np.sin(q) - ey * np.sin(t), -np.cos(q) - np.cos(t)], -1)
    noir = np.interp(t, th, pris.astype(float))
    return np.stack(O, -1).astype(np.float32), np.concatenate([V3, noir[..., None]], -1).astype(np.float32)


def carte_(nom, a):
    im = bpy.data.images.new(nom, a.shape[1], a.shape[0], alpha=True, float_buffer=True, is_data=True)
    im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(a.ravel())
    im.update()
    return im


PETIT = dict(c=((1.0, .06, .0), (1.0, .27, .0), (1.0, .66, .16)), haut=(.006, .018, .12), bas=(.012, .06, .30), voile=(.05, .05, .42))
GEANT = dict(c=((.90, .01, .22), (1.0, .13, .10), (1.0, .60, .22)), haut=(.035, .006, .14), bas=(.10, .015, .28), voile=(.34, .03, .36))


class TN:
    """Ciel avec un trou noir et son disque de gaz. regle(h : direction du trou, k : grossissement, t : le gaz tourne)."""

    def __init__(self, c=PETIT["c"], haut=PETIT["haut"], bas=PETIT["bas"], voile=PETIT["voile"], inc=12, r0=5.2, r1=19.0, force=3.6, amb=(.72, .66, .80), famb=.55, etoiles=1.0, n=1400, teinte=None):
        A, B = rayons(inc, n)
        m = Mat("trounoir", monde=True)
        M = m.math
        vec = lambda v: m.n("CombineXYZ", *v, sortie=None)
        self.h, self.u, self.d = vec((0, 1, 0)), vec((0, 0, 1)), vec((1, 0, 0))
        self.k, self.t = m.n("Value", sortie=None), m.n("Value", sortie=None)
        self.k.outputs[0].default_value = 1
        d = m.n("TexCoord", sortie=0)
        dot = lambda a, b: m.n("VectorMath", a, b, props={"operation": "DOT_PRODUCT"}, sortie=1)
        ech = lambda v, s: m.n("VectorMath", v, Scale=s, props={"operation": "SCALE"})
        plus = lambda a, b: m.n("VectorMath", a, b, props={"operation": "ADD"})
        Z = dot(d, self.h.outputs[0])
        zk = M("MULTIPLY", M("MAXIMUM", Z, .05), self.k.outputs[0])
        X, Y = M("DIVIDE", dot(d, self.d.outputs[0]), zk), M("DIVIDE", dot(d, self.u.outputs[0]), zk)
        P = m.n("CombineXYZ", X, Y, 0.0)
        ray = m.n("VectorMath", P, props={"operation": "LENGTH"}, sortie=1)
        uv = m.n("CombineXYZ", M("ADD", M("DIVIDE", X, 2 * PM), .5), M("ADD", M("DIVIDE", Y, 2 * PM), .5), 0.0)
        dans = M("MULTIPLY", M("LESS_THAN", ray, PM * .995), M("GREATER_THAN", Z, .06))

        def lit(nom, a):
            k = m.t.nodes.new("ShaderNodeTexImage")
            k.image, k.interpolation, k.extension = carte_(nom, a), "Linear", "CLIP"
            m.met(k.inputs[0], uv)
            s = m.n("SeparateColor", k.outputs[0], sortie=None).outputs
            return s[0], s[1], s[2], k.outputs[1]
        a, b = lit("croise", A), lit("devie", B)
        # fond : dégradé, voiles, étoiles, lus dans la direction d'où vient vraiment la lumière
        dv = plus(plus(ech(self.d.outputs[0], b[0]), ech(self.u.outputs[0], b[1])), ech(self.h.outputs[0], b[2]))
        v = plus(d, ech(dv, dans))
        z = m.n("SeparateXYZ", v, sortie=2)
        co = m.melange(m.plage(z, -.6, .8), bas, haut)
        co = m.melange(M("MULTIPLY", m.plage(m.bruit(v, 1.7, 6, .6, .8), .42, .80), .9), co, voile, "ADD")
        e = m.n("TexVoronoi", Vector=v, Scale=60.0, sortie=None)
        g = m.n("SeparateColor", e.outputs[1], sortie=None).outputs
        et = M("MULTIPLY", m.plage(e.outputs[0], M("ADD", .05, M("MULTIPLY", g[0], .11)), .02), m.plage(g[1], .35, .9))
        co = m.melange(M("MULTIPLY", et, etoiles, borne=True), co, m.melange(g[2], (2.8, 2.1, 1.5), (1.6, 2.2, 3.0)))
        co = m.melange(M("MULTIPLY", m.plage(ray, BORD * 1.004, BORD * .996), dans), co, (.0, .0, .004))

        def disque_(x, y, op):
            x, y = M("MULTIPLY", x, 30), M("MULTIPLY", y, 30)
            q = m.n("CombineXYZ", x, y, 0.0)
            r = M("MAXIMUM", m.n("VectorMath", q, props={"operation": "LENGTH"}, sortie=1), .5)
            w = M("MULTIPLY", M("MULTIPLY", self.t.outputs[0], -18.0), M("POWER", r, -1.5))
            s = m.n("SeparateXYZ", m.n("VectorRotate", q, Angle=w, Axis=(0, 0, 1)), sortie=None).outputs
            pol = m.n("CombineXYZ", M("DIVIDE", s[0], r), M("DIVIDE", s[1], r), M("MULTIPLY", r, .95))
            n1 = m.plage(m.bruit(pol, 2.2, 6, .62, .35), .30, .72)
            T_ = m.plage(r, r0, r1, 1.0, 0.0, lisse=False)
            dens = M("MULTIPLY", m.plage(r, r0, r0 + .9), M("POWER", T_, .75))
            dens = M("MULTIPLY", dens, M("ADD", .25, M("MULTIPLY", n1, 1.1)), borne=True)
            dop = M("POWER", M("ADD", 1.0, M("MULTIPLY", M("DIVIDE", x, r), -.38)), 2.2)
            chaud = M("ADD", M("MULTIPLY", T_, .72), M("MULTIPLY", n1, .30))
            I = M("MULTIPLY", M("MULTIPLY", dop, force), M("ADD", .18, M("POWER", chaud, 2.0)))
            cc = m.rampe(chaud, (0, tuple(.5 * q for q in c[0])), (.30, c[0]), (.62, c[1]), (.98, c[2]))
            return M("MULTIPLY", M("MULTIPLY", dens, op), dans), ech(cc, I)
        a2, c2 = disque_(a[2], a[3], .9)
        a1, c1 = disque_(a[0], a[1], 1.0)
        co = m.melange(a2, co, c2)
        an = M("SUBTRACT", ray, BORD * 1.008)                                   # anneau de photons
        an = M("EXPONENT", M("MULTIPLY", M("MULTIPLY", an, an), -1 / .0022 ** 2))
        co = m.melange(M("MULTIPLY", an, M("MULTIPLY", dans, .9)), co, tuple(1.6 * q for q in c[2]), "ADD")
        co = m.melange(a1, co, c1)
        lu = M("MULTIPLY", M("EXPONENT", M("MULTIPLY", ray, -5.5)), M("MULTIPLY", M("GREATER_THAN", ray, BORD), M("MULTIPLY", m.plage(Z, .05, .4), .16)))
        co = m.melange(lu, co, c[1], "ADD")
        if teinte is not None:
            self.te = m.n("Value", sortie=None)
            co = m.melange(self.te.outputs[0], co, m.melange(1.0, co, teinte, "MULTIPLY"))
        lp = m.n("LightPath", sortie=None)
        cam = M("MAXIMUM", lp.outputs[0], M("MAXIMUM", lp.outputs[3], lp.outputs[6]), borne=True)
        m.t.links.new(m.n("MixShader", cam, m.n("Background", amb, famb), m.n("Background", co, 1.0)), m.sortie.inputs[0])

    def regle(self, h=(0, 1, 0), k=1.0, t=0.0, roulis=0.0, haut=(0, 0, 1)):
        h = V(*h) / np.linalg.norm(h)
        d = np.cross(h, V(*haut))
        d /= np.linalg.norm(d)
        u = np.cross(d, h)
        c, s = math.cos(roulis), math.sin(roulis)
        for o, v in ((self.h, h), (self.d, c * d + s * u), (self.u, c * u - s * d)):
            for i in range(3):
                o.inputs[i].default_value = float(v[i])
        self.k.outputs[0].default_value, self.t.outputs[0].default_value = float(k), float(t)

    def accorde(self, c, C, r, t=0.0, roulis=0.0):
        """Comme si une boule noire de rayon r était vraiment posée au point C du décor (caméra c déjà posée)."""
        v = V(*C) - V(*c.o.location)
        D = np.linalg.norm(v)
        self.regle(v, r / D / BORD, t, roulis)


# ------------------------------------------------------------------ toi, ta bouée canard, et de quoi te changer en nouille
def canard(coul=CANARI):
    """Bouée canard à la taille du bonhomme (bassin à l'origine, bec devant, vers +y)."""
    ja, or_, bl, no = uni("canard", coul, .28, Coat_Weight=.5), uni("bec", (1, .22, .0), .35), uni("bl_c", (1, 1, 1), .2), uni("no_c", (.01, .01, .01), .1)
    a = np.linspace(0, 2 * np.pi, 49)
    L = [tube(np.stack([.235 * np.cos(a), .235 * np.sin(a), 0 * a + .02], 1), .088, ja, cotes=22, nom="bouee")]
    L.append(fuseau([(0, .27, .03), (0, .32, .13), (0, .32, .23)], [.085, .070, .070], [.085, .070, .070], ja, haut=(1, 0, 0), n=18))
    L.append(sphere((0, .335, .275), .105, ja, s=32))
    o = sphere((0, 0, 0), .060, or_, s=24)
    o.scale, o.location = (1.0, 1.0, .34), (0, .440, .262)
    L.append(o)
    o = sphere((0, 0, 0), .048, or_, s=20)
    o.scale, o.location = (1.0, .9, .30), (0, .425, .238)
    L.append(o)
    for s in (-1, 1):
        o = sphere((0, 0, 0), .030, bl, s=20)
        o.location = (s * .062, .400, .315)
        L.append(o)
        o = sphere((0, 0, 0), .017, no, s=16)
        o.location = (s * .068, .423, .320)
        L.append(o)
        o = sphere((0, 0, 0), .075, ja, s=20)
        o.scale, o.location = (.38, 1.1, .75), (s * .315, -.02, .065)
        L.append(o)
    L.append(fuseau([(0, -.28, .05), (0, -.36, .11), (0, -.41, .20)], [.065, .05, .012], [.065, .05, .012], ja, haut=(1, 0, 0), n=12))
    return fusion(L, "canard")


def pateux(m, pate=PATE):
    """La matière prend la couleur des pâtes là où l'attribut « pate » vaut 1."""
    t = m.node_tree
    k = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    x, a = t.nodes.new("ShaderNodeMix"), t.nodes.new("ShaderNodeAttribute")
    x.data_type, a.attribute_name = "RGBA", "pate"
    x.inputs[6].default_value, x.inputs[7].default_value = k.inputs["Base Color"].default_value[:], (*pate, 1)
    g = t.nodes.new("ShaderNodeMapRange")                                      # passage net : un mélange lent turquoise-orange donnerait du gris
    g.interpolation_type = "SMOOTHSTEP"
    g.inputs[1].default_value, g.inputs[2].default_value = .16, .46
    t.links.new(a.outputs["Fac"], g.inputs[0])
    t.links.new(g.outputs[0], x.inputs[0])
    t.links.new(x.outputs[2], k.inputs["Base Color"])
    f = t.nodes.new("ShaderNodeMath")                                          # les pâtes luisent un peu : on les voit aussi à contre-jour
    f.operation = "MULTIPLY"
    f.inputs[1].default_value = .22
    t.links.new(g.outputs[0], f.inputs[0])
    t.links.new(f.outputs[0], k.inputs["Emission Strength"])
    k.inputs["Emission Color"].default_value = (*pate, 1)


HAUT = ((-.36, .10, .42), (.36, .10, .42), (-.20, -.10, -.27), (.20, -.02, -.29))
PAN = ((-.38, .12, .46), (.38, .12, .46), (-.17, .10, -.24), (.19, .06, -.28))
CALME = ((-.36, .14, .10), (.36, .14, .10), (-.09, .06, -.31), (.09, .03, -.32))
HEIN = ((-.36, .14, .10), (.16, .12, .58), (-.09, .06, -.31), (.09, .03, -.32))
NEZ = ((-.06, .30, .40), (.36, .10, .46), (-.08, .18, -.16), (.08, .18, -.16))
OUF = ((-.36, .14, .10), (.10, .24, .56), (-.09, .06, -.31), (.09, .03, -.32))


class Toi:
    """Le bonhomme au casque bulle et sa bouée canard, en un seul maillage que l'on peut étirer comme une pâte."""

    def __init__(self, nom="toi", habit=TURQ, bouee=CANARI, cheveux=(.10, .04, .015), peau=(.92, .46, .24), verre_=True):
        self.b = b = Bonhomme(nom, habit, "scaphandre", peau=peau, cheveux=cheveux, sombre=BLANC, rug=.38)
        ca = None
        if bouee is not None:
            ca = canard(bouee)
            ca.parent = b.racine
            b.L["canard"] = ca
        for q in ("habit", "sombre"):
            pateux(b.mats[q])
        if ca:
            for m in ca.data.materials:
                pateux(m)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        C, VI, LS, MI, self.mats, self.P = [], [], [], [], [], []
        nv = nl = 0
        for k, o in b.L.items():
            if not verre_ and k == "bulle":
                o.hide_render = True
                continue
            if o.modifiers:
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
                o.modifiers.clear()
                o.data = me
            e = bpy.data.objects.new("x", o.data)
            co, vi, ls, mi = brut(e)
            bpy.data.objects.remove(e)
            g = []
            for m in o.data.materials:
                if m not in self.mats:
                    self.mats.append(m)
                g.append(self.mats.index(m))
            self.P.append((k, o, np.concatenate([co, np.ones((len(co), 1))], 1), slice(nv, nv + len(co))))
            VI.append(vi + nv), LS.append(ls + nl), MI.append(np.array(g)[mi])
            nv, nl = nv + len(co), nl + len(vi)
            o.hide_render = True
        self.n = nv
        self.o = maille_libre(nom + "_m", np.zeros((nv, 3)), np.concatenate(VI).astype(np.int32), np.concatenate(LS).astype(np.int32), np.concatenate(MI).astype(np.int32), self.mats, True, attrs=("pate",))

    def cache(self, oui=True):
        self.o.hide_render = bool(oui)

    def pose(self, p, R=None, k=1.0, membres=CALME, jambes=None, bras=None, pate=0.0, etire=(1, 1), canard_=None, tourne=None, **kw):
        """jambes, bras = [gauche, droite] : lignes (points du monde) que les membres suivent, avec (rayon, pâte) par fraction de longueur.
        etire = (largeur, hauteur) du corps entier. canard_ = (décalage, rotation, taille) si la bouée part toute seule."""
        self.b.pose((0, 0, 0), rot(), 1.0, membres, **kw)
        bpy.context.view_layer.update()
        R_ = np.array(R if R is not None else rot())
        E = np.array([etire[0], etire[0], etire[1]])
        co, pt = np.zeros((self.n, 3)), np.zeros(self.n)
        W = lambda q: V(*p) + k * (q * E) @ R_.T
        for nom, o, B, s in self.P:
            q = B @ np.array(o.matrix_world)[:3].T
            if nom == "canard" and canard_ is not None:
                q = (B[:, :3] * canard_[2]) @ np.array(canard_[1]).T + V(*canard_[0])
            L = (jambes if nom[:-1] in ("cuisse", "tibia", "botte") else bras if nom[:-1] in ("bras", "avant", "poignet", "main") else None)
            if L is None:
                co[s], pt[s] = W(q), pate
                continue
            li = L["gd".index(nom[-1])]
            co[s], pt[s] = self._suit(nom[:-1], B[:, :3], li, k)
        bouge(self.o, co, pate=pt)
        return W

    def _suit(self, nom, b, li, k):
        C, ray, pat = li
        C = np.asarray(C, float)
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
        u = l / l[-1]
        Tg = np.gradient(C, axis=0)
        Tg /= np.linalg.norm(Tg, axis=1)[:, None] + 1e-9
        N_ = np.zeros_like(C)                                                  # repère qui suit la ligne sans tourner
        v = np.cross(Tg[0], (0, 1, 0))
        v = v if np.linalg.norm(v) > .1 else np.cross(Tg[0], (1, 0, 0))
        for i in range(len(C)):
            v = v - Tg[i] * np.dot(v, Tg[i])
            v /= np.linalg.norm(v) + 1e-9
            N_[i] = v
        I = lambda X, q: np.stack([np.interp(q, u, X[:, j]) for j in range(3)], 1)
        moitie = {"cuisse": (0, CUISSE, 0), "tibia": (.5, TIBIA, 0), "bras": (0, BRAS, 0), "avant": (.5, AVANT, 0)}
        if nom in moitie:
            q = np.clip(moitie[nom][0] + .5 * b[:, 2] / moitie[nom][1], 0, 1)
            x, y = b[:, 0], b[:, 1]
            f = np.interp(q, np.linspace(0, 1, len(ray)), ray)
            P0, T0, N0 = I(C, q), I(Tg, q), I(N_, q)
            return P0 + k * f[:, None] * (x[:, None] * N0 + y[:, None] * np.cross(T0, N0)), np.interp(q, np.linspace(0, 1, len(pat)), pat)
        # bouts rigides : botte, main, poignet
        T0, N0, B0 = Tg[-1], N_[-1], np.cross(Tg[-1], N_[-1])
        f = max(.55, ray[-1])
        if nom == "botte":
            c = b - V(0, 0, 0)
            return C[-1] + k * f * (c[:, :1] * N0 + c[:, 1:2] * B0 - c[:, 2:] * T0), np.full(len(b), pat[-1] * .0)
        dz = .03 if nom == "main" else -AVANT
        return C[-1] + k * f * (b[:, :1] * N0 + b[:, 1:2] * B0 + (b[:, 2:] + dz) * T0), np.full(len(b), 0.0)

    def W_(self, p, R=None, k=1.0, etire=(1, 1)):
        R_, E = np.array(R if R is not None else rot()), np.array([etire[0], etire[0], etire[1]])
        return lambda q: V(*p) + k * (V(*q) * E) @ R_.T

    def rouge(self):
        """Renvoie un réglage 0..1 : tout le bonhomme tourne au rouge sombre (lumière décalée vers le rouge)."""
        L = []
        for m in self.mats:
            k = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if k is None:
                continue
            t, e = m.node_tree, k.inputs["Base Color"]
            x = t.nodes.new("ShaderNodeMix")
            x.data_type = "RGBA"
            x.inputs[6].default_value, x.inputs[7].default_value = e.default_value[:], (.75, .012, .004, 1)
            if e.is_linked:
                t.links.new(e.links[0].from_socket, x.inputs[6])
            t.links.new(x.outputs[2], e)
            for q in list(k.inputs["Emission Strength"].links):
                t.links.remove(q)
            k.inputs["Emission Color"].default_value = (1, .02, .005, 1)
            L.append((x, k))

        def regle(v, lueur=.25):
            for x, k in L:
                x.inputs[0].default_value = .88 * v
                k.inputs["Emission Strength"].default_value = lueur * v
        return regle

    def hanche(self, W, c):
        return W(V((-.062, .062)[c], 0, -.045))

    def epaule(self, W, c):
        return W(V((-.135, .135)[c], 0, .245))


def vers(a, b, flex=0.0, tours=2.0, phase=0.0, n=60, depart=(0, 0, -1), raide=.25):
    """Ligne souple de a vers b : part dans la direction « depart », ondule de flex (unités), se calme au bout."""
    a, b = V(*a), V(*b)
    u = np.linspace(0, 1, n)[:, None]
    L = np.linalg.norm(b - a)
    c1, c2 = a + V(*depart) * L * raide, a + (b - a) * .66
    C = (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * c1 + 3 * (1 - u) * u ** 2 * c2 + u ** 3 * b
    T_ = (b - a) / (L + 1e-9)
    N1 = np.cross(T_, (0, 0, 1)) if abs(T_[2]) < .9 else np.cross(T_, (0, 1, 0))
    N1 /= np.linalg.norm(N1)
    N2 = np.cross(T_, N1)
    w = flex * np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** .8
    q = 6.283 * tours * u + phase
    return C + w * (np.sin(q) * N1 + .6 * np.cos(q * .8) * N2)


def ambiance_tn(expo=.15, cle=(.55, .75, -.35), fc=3.6, contre=(-.2, -.9, .1), cc=(1.0, .55, .18), fk=3.0):
    """Lumière des plans au bord du trou : clé blanche de devant, contre-jour de la couleur du disque."""
    rendu(expo)
    soleil(cle, fc, (1, .91, .80), .05)
    soleil(contre, fk, cc, .15)


class Poussiere:
    """Grains de gaz qui filent vers le trou en se courbant (traînées courtes)."""

    def __init__(self, n, c, r=(1.5, 9), ep=.018, coul=(1, .45, .08), force=2.5, g=1, axe=(0, 1, 0), plat=1.0):
        q = np.random.default_rng(g)
        self.q, self.c, self.r, self.ep = q.random((n, 5)), V(*c), r, ep
        self.pts = Points("gaz", n * 7, brille("gaz%d" % g, coul, force))
        self.n = n
        self.plat = plat

    def pose(self, t, v=.35):
        u = (self.q[:, 0] + t * v * (.6 + .8 * self.q[:, 1])) % 1
        P, R_ = [], []
        for j in range(7):
            w = np.clip(u - j * .008, 0, 1)
            r = MIX(self.r[1], self.r[0], w ** 1.6)
            a = 6.283 * self.q[:, 2] + 3.5 * w ** 2
            h = (self.q[:, 3] - .5) * 2 * self.plat * r * .5
            P.append(self.c + np.stack([r * np.cos(a), h, r * np.sin(a)], 1))
            R_.append(self.ep * (.5 + self.q[:, 4]) * (1 - j / 8) * np.sin(np.pi * np.clip(w, 0, 1)) ** .5)
        self.pts.pose(np.concatenate(P), np.concatenate(R_))


def cam_(c, t, *cles, **k):
    pose_cam(c, t, *cles, **k)


class Mini:
    """Petit trou noir en vrai volume : boule noire, disque de gaz strié, arc de lumière courbée tourné vers la caméra."""

    def __init__(self, r=1.0, c=PETIT["c"], force=3.0):
        self.e = lier(bpy.data.objects.new("mini", None))
        b = sphere((0, 0, 0), r, brille("nuit", (0, 0, .002), 1.0), s=64)
        m = Mat("gaz_m")
        p = m.n("TexCoord", sortie=3)
        ra = m.n("VectorMath", p, props={"operation": "LENGTH"}, sortie=1)
        self.t = m.n("Value", sortie=None)
        q = m.n("SeparateXYZ", m.n("VectorRotate", p, Angle=self.t.outputs[0], Axis=(0, 0, 1)), sortie=None).outputs
        pol = m.n("CombineXYZ", m.math("DIVIDE", q[0], ra), m.math("DIVIDE", q[1], ra), m.math("MULTIPLY", ra, 5.0 / r))
        n = m.plage(m.bruit(pol, 2.0, 5, .6, .3), .3, .7)
        k = m.plage(ra, 1.25 * r, 3.1 * r, 1, 0, lisse=False)
        a = m.math("MULTIPLY", m.math("MULTIPLY", m.plage(ra, 1.22 * r, 1.45 * r), m.math("POWER", k, .7)), m.math("ADD", .3, n), borne=True)
        m.fin(m.n("MixShader", a, m.n("BsdfTransparent"), m.n("Emission", m.rampe(m.math("ADD", m.math("MULTIPLY", k, .75), m.math("MULTIPLY", n, .25)), (0, c[0]), (.4, c[1]), (.95, c[2])), force)))
        an = np.linspace(0, 2 * np.pi, 97)
        R_ = np.linspace(1.2 * r, 3.15 * r, 14)
        d = maillage("gaz_d", np.stack([R_[:, None] * np.cos(an)[None], R_[:, None] * np.sin(an)[None], np.zeros((14, 97))], -1).reshape(-1, 3), grille(97, 14), m.m)
        self.f = rond(1.14 * r, .055 * r, brille("arc_m", c[2], 2.4))
        self.h = halo(1.15 * r, 2.3 * r, c[1], 1.6, .75)
        self.d = d
        for o in (b, d, self.f, self.h):
            o.parent = self.e
            o.visible_shadow = False

    def pose(self, p, c, t=0.0, k=1.0, penche=(14, 10)):
        self.e.location, self.e.scale = p, (k + 1e-5,) * 3
        self.t.outputs[0].default_value = -2.2 * t
        self.d.rotation_euler = (math.radians(penche[0]), math.radians(penche[1]), 0)
        q = (Vector(c.o.location) - Vector(p)).to_track_quat("Z", "Y")
        for o in (self.f, self.h):
            o.rotation_mode, o.rotation_quaternion = "QUATERNION", q


class Ligne:
    """Le bord du trou noir, dessiné en tirets lumineux (cercle dans le plan xz)."""

    def __init__(self, r, a0, a1, n=40, ep=.045, coul=(1, .92, .70), force=2.6):
        L = (a1 - a0) * r / n
        self.c = Copies(boite((0, 0, 0), (L * .58, ep, ep), brille("tirets", coul, force), biseau=ep * .3), n, "tirets")
        self.c.o.visible_shadow = False
        self.r, self.a, self.n = r, a0 + (np.arange(n) + .5) / n * (a1 - a0), n

    def pose(self, C, glisse=0.0, k=1.0):
        a = self.a + glisse
        self.c.pose(V(*C) + self.r * np.stack([np.cos(a), 0 * a, np.sin(a)], 1), np.tile([0, 1.0, 0], (self.n, 1)), -(a + np.pi / 2), k)


def neon(haut=(.03, .01, .16), bas=(.005, .0, .03), bande=(.10, .75, 1.0), z0=.10, large=.10, force=1.6, amb=(.5, .5, .85), famb=.6, etoiles=1.0):
    """Dedans : tout le ciel écrasé en une bande de lumière, du noir au-dessous."""
    m = Mat("dedans", monde=True)
    d = m.n("TexCoord", sortie=0)
    z = m.n("SeparateXYZ", d, sortie=2)
    t = m.n("Value", sortie=None)
    c = m.melange(m.plage(z, -.45, .7), bas, haut)
    c = m.melange(m.math("MULTIPLY", m.plage(m.bruit(d, 1.5, 5, .6, .9), .42, .8), .7), c, tuple(.28 * x for x in bande), "ADD")
    q = m.n("Mapping", d, Scale=(1.5, 1.5, 26))
    q = m.n("VectorMath", q, m.n("CombineXYZ", 0.0, 0.0, t.outputs[0]), props={"operation": "ADD"})
    st = m.plage(m.bruit(q, 1.6, 5, .62), .32, .70)
    u = m.math("DIVIDE", m.math("SUBTRACT", z, z0), large)
    g = m.math("EXPONENT", m.math("MULTIPLY", m.math("MULTIPLY", u, u), -1.0))
    c = m.melange(m.math("MULTIPLY", g, m.math("ADD", .25, st), borne=True), c, m.melange(m.math("MULTIPLY", g, st), tuple(force * x for x in bande), tuple(.85 * force * (.62 * x + .38) for x in bande)))
    e = m.n("TexVoronoi", Vector=m.n("Mapping", d, Scale=(1, 1, 2.2)), Scale=46.0, sortie=None)
    et = m.math("MULTIPLY", m.plage(e.outputs[0], .09, .02), m.plage(z, -.12, .25))
    c = m.melange(m.math("MULTIPLY", et, etoiles, borne=True), c, (2.2, 2.3, 2.6))
    lp = m.n("LightPath", sortie=None)
    cam = m.math("MAXIMUM", lp.outputs[0], m.math("MAXIMUM", lp.outputs[3], lp.outputs[6]), borne=True)
    m.t.links.new(m.n("MixShader", cam, m.n("Background", amb, famb), m.n("Background", c, 1.0)), m.sortie.inputs[0])
    return t.outputs[0]


def flecher(coul=(1, .80, .02)):
    o = T.fleche(uni("fleche_", coul, .35, emission=.55))
    o.visible_shadow = False
    return o


def pose_fleche(o, p, k, L=1.0, sens=-1):
    """Flèche verticale : part de p, largeur k, longueur L."""
    o.matrix_world = Matrix.Translation(Vector([float(x) for x in p])) @ (Matrix.Rotation(math.pi, 4, "X") if sens < 0 else Matrix.Identity(4)) @ Matrix.Diagonal((max(k, 1e-4), max(k, 1e-4), max(L, 1e-4) / 1.35, 1))


class Traits:
    """Traînées de vitesse fines, le long d'une direction."""

    def __init__(self, n, boite_, c=(0, 0, 0), L=.8, coul=(.75, .88, 1.0), force=1.6, ep=.008, g=2):
        r = np.random.default_rng(g)
        self.q, self.B, self.c, self.L = r.random((n, 4)), V(*boite_), V(*c), L
        self.o = Copies(boite((0, 0, 0), (ep, ep, 1), brille("traits%d" % g, coul, force)), n, "traits")
        self.o.o.visible_shadow = False

    def pose(self, t, v=6.0, k=1.0):
        q = self.q[:, :3].copy()
        q[:, 2] = (q[:, 2] + t * v / (2 * self.B[2]) * (.7 + .6 * self.q[:, 3])) % 1
        e = np.stack([np.ones(len(q)), np.ones(len(q)), self.L * (.4 + self.q[:, 3]) * k * np.sin(np.pi * q[:, 2]) + 1e-4], 1)
        self.o.pose(self.c + (2 * q - 1) * self.B, ech=e)


def fourchette(k=1.0):
    """Fourchette géante, dents vers le bas, pointe des dents à l'origine."""
    m = metal("inox", (.80, .82, .86), .16, .1, .1)
    L = []
    for i in range(4):
        x = (i - 1.5) * .19
        L.append(fuseau([(x, 0, 0), (x, -.02, .25), (x, .0, .75), (x * .98, .03, 1.02)], [.012, .036, .045, .055], [.012, .030, .034, .040], m, haut=(0, 1, 0), n=20))
    L.append(fuseau([(0, .03, .92), (0, .05, 1.15), (0, .05, 1.45)], [.345, .33, .11], [.045, .05, .05], m, haut=(0, 1, 0), n=20))
    L.append(fuseau([(0, .05, 1.35), (0, .04, 2.2), (0, .05, 3.6), (0, .08, 5.0)], [.10, .075, .12, .16], [.05, .05, .05, .06], m, haut=(0, 1, 0), n=30))
    o = fusion(L, "fourchette")
    return o


def plat_pates(g=4):
    """Une assiette de spaghettis, avec sauce et boulettes."""
    r = np.random.default_rng(g)
    L = [revolution([(0, 0), (.45, 0), (.95, .16), (1.0, .18), (.97, .21), (.45, .05), (0, .05)], uni("assiette", (.92, .93, .95), .15, Coat_Weight=.6), cotes=64)]
    mp = uni("pates", (1.0, .62, .16), .38, Coat_Weight=.2)
    for i in range(46):
        a = r.uniform(0, 6.28) + np.linspace(0, r.uniform(2.5, 5.5), 30)
        R_ = r.uniform(.15, .58) * (1 + .25 * np.sin(a * 2.3 + r.uniform(0, 6)))
        h = .10 + .34 * np.sqrt(np.clip(1 - (R_ / .72) ** 2, 0, 1)) * r.uniform(.5, 1) + .03 * np.sin(a * 3 + i)
        L.append(tube(np.stack([R_ * np.cos(a) + r.normal(0, .07), R_ * np.sin(a) + r.normal(0, .07), h], 1), .030, mp, cotes=8))
    sa = uni("sauce", (.62, .03, .01), .22, Coat_Weight=.5)
    for x, y, z, k in ((0, 0, .44, .26), (.12, -.14, .38, .20), (-.14, .05, .40, .18)):
        o = sphere((0, 0, 0), k, sa, s=24)
        o.scale, o.location = (1, 1, .38), (x, y, z)
        L.append(o)
    bo = uni("boulette", (.24, .07, .02), .55)
    for x, y, z in ((.05, -.04, .58), (-.20, -.12, .50), (.18, .14, .50)):
        o = sphere((0, 0, 0), .12, bo, s=20)
        o.location = (x, y, z)
        L.append(o)
    return fusion(L, "plat")


def reveil(k=1.0, coul=(.95, .10, .06)):
    """Gros réveil à cloches, face vers −y, centre à l'origine, rayon 1. Renvoie (parent, aiguille des minutes, des heures, marteau)."""
    ro, bl, no, la = uni("rv", coul, .25, Coat_Weight=.6), uni("cadran", (.97, .95, .86), .4, emission=.25), uni("rv_n", (.02, .02, .03), .3), metal("laiton", (.98, .66, .22), .2, 0, .1)
    e = lier(bpy.data.objects.new("reveil", None))
    def disq(r, y0, y1, m, b=.05):
        o = revolution([(0, -y1), (r - b, -y1), (r, -y1 + b), (r, -y0 - b), (r - b, -y0), (0, -y0)], m, cotes=72)
        o.rotation_euler = (math.pi / 2, 0, 0)
        return o
    L = [disq(1.0, -.30, .30, ro, .08), disq(.84, .0, .33, bl, .01)]
    for o in L:                                                               # l'axe z de la pièce devient −y
        o.rotation_euler = (math.pi / 2, 0, 0)
        o.scale = (1, 1, -1)
    for i in range(12):
        a = i / 12 * 2 * np.pi
        g = i % 3 == 0
        o = boite((0, 0, 0), (.05 if g else .03, .03, .18 if g else .10), no)
        o.location, o.rotation_euler = (.70 * math.sin(a), -.335, .70 * math.cos(a)), (0, a, 0)
        L.append(o)
    for s_ in (-1, 1):
        o = revolution([(0, .22), (.16, .18), (.27, .06), (.29, 0), (0, 0)], la, cotes=32)
        o.location, o.rotation_euler = (s_ * .58, 0, .92), (0, s_ * .55, 0)
        L.append(o)
        o = fuseau([(0, 0, 0), (0, 0, -.38)], [.07, .05], [.07, .05], la, haut=(0, 1, 0), n=6)
        o.location, o.rotation_euler = (s_ * .62, 0, -.80), (0, -s_ * .5, 0)
        L.append(o)
    f = fusion(L, "reveil_c")
    A = []
    for l, w in ((.60, .045), (.40, .065)):
        o = fuseau([(0, 0, -.10), (0, 0, l)], [w, w * .5], [.02, .02], no, haut=(0, 1, 0), n=8)
        o.location = (0, -.37, 0)
        A.append(o)
    b = sphere((0, -.37, 0), .07, ro, s=20)
    ma = fusion([fuseau([(0, 0, 0), (0, 0, .28)], .025, .025, no, haut=(0, 1, 0), n=5), sphere((0, 0, .30), .08, no, s=16)], "marteau")
    ma.location = (0, 0, .95)
    for o in [f, b, ma] + A:
        o.parent = e
    return e, A[0], A[1], ma


# ------------------------------------------------------------------ 1 : il te transforme en spaghetti
def spaghetti(d, mot=1.98):
    ambiance_tn(.25, (.35, .9, -.35), 4.6, (-.15, -.9, .25), (1, .50, .12), 4.0)
    w = TN(**PETIT)
    b = Toi()
    po = Poussiere(70, (1.6, 16, 2.2), (2.0, 11), .026)
    c = Camera(30)
    K = 1.72

    def image(t):
        a = LI(t, mot - .30, mot + .22)
        e = .42 + .18 * SS(t, 0, 1.6) + .40 * BACK(a)
        p = V(-.42 + .05 * math.sin(t * 3), 0, -.12 + .05 * math.sin(t * 4))
        R = rot(-14 + 5 * math.sin(t * 5), 20 + 7 * math.sin(t * 3.1), 180 + 10)
        H, J = [b.hanche(b.W_(p, R, K), i) for i in (0, 1)], []
        for i in (0, 1):
            u = np.linspace(0, 1, 110)
            cle_ = np.array([H[i], H[i] + V(.10, -.1, -.50), V(.75 + .15 * i, .1, -1.15 - .10 * i), V(1.55, 1.2, -.55 + .1 * i), V(1.75, 4.0, .6), V(1.7, 9.0, 1.9), V(1.5, 14.0, 2.6)])
            from scipy.interpolate import PchipInterpolator as Pc
            C = Pc([0, .09, .30, .52, .70, .86, 1.0], cle_)(u * min(1.0, e))
            q = np.sin(np.pi * np.clip(u * 1.05, 0, 1)) * (.10 + .10 * a)
            f = 6.283 * (3.2 * u - t * 2.2) + i * 2.6
            C += np.stack([q * np.sin(f), 0 * u, q * np.cos(f * .9)], 1)
            J.append((C, (1, MIX(.85, .62, e), MIX(.8, .5, e), .5), (0, min(1, 1.9 * e), 1, 1)))
        b.pose(p, R, K, agite(PAN, t, 2.6, .06), jambes=J, tete=(-8, 6 * math.sin(t * 6) - 6, 0), bouche=.75 + .25 * SS(t, mot - .3, mot), yeux=1.25 + .2 * SS(t, mot - .3, mot), regard=(.5 - .6 * SS(t, .7, .9) + .6 * SS(t, mot - .3, mot), -.5 + .5 * SS(t, .7, .9) - .5 * SS(t, mot - .3, mot)), sourcil=.9)
        po.pose(t, .5)
        cam_(c, t, (0, (.0, -4.9, .35), (.18, 1, .28), 30), (d, (.25, -4.4, .15), (.18, 1, .28), 30), roulis=.03 * math.sin(t * 2), tremble=.25 + .6 * SS(t, mot - .3, mot))
        w.accorde(c, (1.55, 15, 3.0), 3.15 + .25 * t + .5 * SS(t, mot - .3, mot + .3), t * 1.3, .22)
        return dict(toi=tuple(p + V(0, 0, .7)))
    return image


# ------------------------------------------------------------------ 2 : 60 km de large
def minuscule(d, petit_=.67, mesure=1.42):
    from jupiter import FRANCE, CORSE
    from PIL import Image as Im, ImageDraw
    from scipy.ndimage import distance_transform_edt as edt
    rendu(.25)
    Cosmos(haut=(.05, .02, .30), bas=(.02, .12, .48), voile=(.35, .05, .45), amb=(.6, .7, 1.0), force=.75)
    soleil((.5, .6, -.75), 4.2, (1, .95, .86), .04)
    soleil((-.6, -.6, .0), 1.6, (1, .5, .2), .3)
    n, ec = 380, .62
    lo, la = np.meshgrid(np.linspace(-7, 11, n), np.linspace(40.5, 52.5, n))
    cs = math.cos(math.radians(46.5))
    X, Y = (lo - 2.35) * cs * ec, (la - 48.0) * ec
    im = Im.new("L", (n, n), 0)
    for P in (FRANCE, CORSE):
        ImageDraw.Draw(im).polygon([((a + 7) / 18 * (n - 1), (b_ - 40.5) / 12 * (n - 1)) for a, b_ in P], fill=1)
    ma_ = np.array(im) > 0
    di = (edt(ma_) - edt(~ma_)) * 18 / n * cs * ec
    mont = np.exp(-(((lo - 6.9) / .9) ** 2 + ((la - 45.2) / 1.1) ** 2)) + .8 * np.exp(-(((lo - .6) / 2.2) ** 2 + ((la - 42.8) / .35) ** 2)) + .45 * np.exp(-(((lo - 3) / 1.1) ** 2 + ((la - 45.1) / 1) ** 2))
    H = .05 * fbm(X * 3, Y * 3, 4, 2) + mont * (.10 + .75 * fbm(X * 3.2, Y * 3.2, 5, 5, crete=True))
    H = np.where(di > 0, H * SS(di, 0, .12) + .05 * SS(di, 0, .03), -.35)
    m = Mat("relief")
    p = pos(m)
    z, no = m.n("SeparateXYZ", p, sortie=2), m.bruit(p, 5, 5, .65)
    c_ = m.melange(m.plage(m.bruit(p, 1.6, 4, .6), .4, .6), (.06, .34, .03), (.30, .56, .06))
    c_ = m.melange(m.plage(m.math("ADD", z, m.math("MULTIPLY", no, .12)), .22, .34), c_, (.32, .24, .19))
    c_ = m.melange(m.plage(z, .36, .44), c_, (.95, .97, 1))
    c_ = m.melange(m.plage(z, .03, -.02), c_, (.44, .24, .11))
    m.fin(m.principe(c_, .85, normale=relief_(m, no, .4, .05)))
    f = grille(n, n)
    garde = (di.ravel()[f] > -.03).any(1)
    maillage("france_n", np.stack([X, Y, H], -1).reshape(-1, 3), f[garde], m.m)
    r = np.random.default_rng(8)
    ok = np.argwhere((di > .12) & (H < .2) & (np.hypot(X, Y) > .45))
    q = ok[r.integers(0, len(ok), 150)]
    PA = np.stack([X[q[:, 0], q[:, 1]], Y[q[:, 0], q[:, 1]], H[q[:, 0], q[:, 1]] - .01], 1)
    Copies(T.arbre(), 120, "arbres").pose(PA[:120], ech=r.uniform(.16, .30, 120))
    ms = Copies(T.maison(), 30, "maisons")
    R60 = 60 / 111 * ec / 2                                                   # 60 km à l'échelle de la carte
    mi = Mini(R60, force=3.4)
    l = lampe((0, 0, 1), 26, (1, .55, .15), .15)
    b = Toi()
    c = Camera(34)
    K = 1.55

    def image(t):
        h = V(0, 0, .62 + .03 * math.sin(t * 3))
        u = (r_ := np.random.default_rng(3)).random((14, 3))
        a = 6.283 * u[:, 0] + t * (2.2 + 2 * u[:, 1])
        rr = .62 + .30 * u[:, 2] - .10 * t * u[:, 1]
        ax = r_.normal(0, 1, (14, 3))
        ax /= np.linalg.norm(ax, axis=1)[:, None]
        P = np.concatenate([PA[120:136], h + np.stack([rr * np.cos(a), rr * np.sin(a) * .9, -.16 + .25 * (u[:, 1] - .5) + .1 * np.sin(a)], 1)])
        ms.pose(P, np.concatenate([np.tile([0, 0, 1.0], (16, 1)), ax]), np.concatenate([np.linspace(0, 6, 16), a * 1.5]), np.concatenate([np.full(16, .30), np.full(14, .20)]))
        v, g = SS(t, petit_ - .15, petit_ + .2), SS(t, mesure + .1, mesure + .5)
        rit = .5 + .5 * math.sin(t * 17)
        pt = V(1.15, .75, 1.02 + .03 * rit * v)
        b.pose(pt, rot(-20 - 6 * v, -6, 180 - 52 + 4 * math.sin(t * 2)), K, mele(CALME, ((-.34, .34, .18), (.14, .46, .34), (-.09, .04, -.32), (.09, .03, -.32)), v), tete=(-12, 5 * math.sin(t * 9) * v, 0), bouche=.25 + .5 * v * rit, yeux=1.15, regard=(-.2, -.6), sourcil=.5)
        l.location = h + V(0, -.25, .1)
        cam_(c, t, (0, (-.9, -6.3, 4.6), (.25, -.15, .55), 33), (mesure, (-.5, -5.3, 3.3), (.35, .0, .75), 35), (d, (-.3, -4.2, 2.3), (.30, .0, .80), 36))
        mi.pose(h, c, t, 1.0, (10, 12))
        g_ = np.array(c.o.matrix_basis.to_3x3() if False else c.o.rotation_quaternion.to_matrix())[:, 0]
        return dict(g=tuple(h - g_ * R60), d=tuple(h + g_ * R60), trou=tuple(h))
    return image


# ------------------------------------------------------------------ 3 : tes pieds plus fort que ta tête
def pieds(d, mp=.95, mt=2.07):
    ambiance_tn(.25, (.5, .9, -.3), 4.4, (-.2, -.8, .6), (1, .45, .10), 4.0)
    w = TN(**PETIT)
    b = Toi()
    F1, F2 = flecher((1, .12, .0)), flecher((1, .12, .0))
    tr = Traits(50, (3, 2, 4), (0, 2.5, 0), .7, (1, .7, .35), 1.8)
    po = Poussiere(60, (0, 9, -5.5), (2.0, 9), .024, g=3)
    c = Camera(32)
    K = 1.75

    def image(t):
        e = .25 * SS(t, .1, .6) + .75 * BACK(LI(t, mp - .15, mp + .35))
        p = V(-.15, 0, .38 + .04 * math.sin(t * 5))
        R = rot(4 * math.sin(t * 4), 3 * math.sin(t * 3), 180 + 24)
        H = [b.hanche(b.W_(p, R, K), i) for i in (0, 1)]
        J = []
        for i in (0, 1):
            fin_ = H[i] + V((-.05, .10)[i], .1, -.50 - 1.05 * e)
            J.append((vers(H[i], fin_, .03 + .05 * e, 2.5, -t * 14 + i * 2, 70, (0, 0, -1), .3), (1, MIX(.9, .60, e), MIX(.85, .5, e), .6), (0, .7 * e, .9 * e, .8 * e)))
        b.pose(p, R, K, agite(PAN if t > mp - .1 else CALME, t, 2.2, .05), jambes=J, tete=(18 - 24 * SS(t, mt - .2, mt + .1), 0, 0), bouche=.35 + .55 * SS(t, mp - .1, mp + .2), yeux=1.25, regard=(0, -.8 + .8 * SS(t, mt - .25, mt)), sourcil=.8)
        k1, k2 = BACK(LI(t, .20, .5)), BACK(LI(t, mt - .30, mt))
        g = 1 + .9 * BACK(LI(t, mp - .1, mp + .3)) + .05 * math.sin(t * 22)
        pose_fleche(F1, (1.08, .1, -.52), .78 * k1 * g, .60 * k1 * g)
        pose_fleche(F2, (1.08, .1, 1.34), .55 * k2, .42 * k2)
        tr.pose(-t, 5)
        po.pose(t, .5)
        cam_(c, t, (0, (.5, -5.5, .9), (.22, 0, .16), 32), (d, (-.4, -5.0, .5), (.22, 0, .10), 32), tremble=.3 * e)
        w.accorde(c, (.1, 16, -8.2), 2.9 + .2 * t, t * 1.2, -.16)
        return dict(tete=(1.08, .1, 1.45), pieds=(1.08, 0, -1.2))
    return image


# ------------------------------------------------------------------ 4 : en nouille, avant même le bord
def nouille(d, mot=.86, bord_=1.95):
    ambiance_tn(.25, (.45, .9, -.45), 4.4, (-.2, -.9, .2), (1, .50, .12), 3.5)
    w = TN(**PETIT, inc=14)
    b = Toi()
    C0, Rh = V(.05, 2.0, -.30), .78
    li_ = Ligne(Rh * 1.16, 0, 2 * np.pi, 40, .035, (1, 1, 1), 3.0)
    po = Poussiere(60, tuple(C0), (1.0, 5.5), .016, g=5)
    c = Camera(32)
    K = 1.12

    def image(t):
        e = .10 + .90 * BACK(LI(t, mot - .45, mot + .30))
        p = V(-.95 + .04 * math.sin(t * 4), .2, 1.28 + .04 * math.sin(t * 5))
        R = rot(-8 + 6 * math.sin(t * 6), -24 + 5 * math.sin(t * 4), 180 + 6)
        eh = (1 - .22 * e, 1 + .30 * e)
        H = [b.hanche(b.W_(p, R, K, eh), i) for i in (0, 1)]
        J = []
        for i in (0, 1):
            h0 = H[i] - C0
            a0, r0 = math.atan2(h0[2], h0[0]), math.hypot(h0[0], h0[2])
            u = np.linspace(0, 1, 120)
            a = a0 + u * (MIX(.35, 9.2 + .5 * i, e)) + .25 * t * u
            r = MIX(r0, MIX(r0 * .95, Rh * 1.55 + .10 * i, e), u ** .62) + .05 * np.sin(u * 40 - t * 9 + i) * u * e
            C = C0 + np.stack([r * np.cos(a), MIX(h0[1], -.15 - .12 * i, np.clip(u * 3, 0, 1)) + .12 * np.sin(a + i), r * np.sin(a)], 1)
            J.append((C, (1, MIX(1, .62, e), MIX(1, .55, e), MIX(1, .5, e)), (0, e, e, e)))
        b.pose(p, R, K, agite(PAN, t, 2.4, .05), jambes=J, etire=eh, tete=(0, 8 * math.sin(t * 5), 0), bouche=.9, yeux=1.4, regard=(.5, -.7), sourcil=.9)
        li_.pose(C0 + V(0, -.05, 0), -.25 * t, 1e-4 + BACK(LI(t, bord_ - .75, bord_ - .45)))
        po.pose(t, .6)
        cam_(c, t, (0, (-.3, -4.6, .9), (-.35, .5, .75), 30), (mot + .3, (.0, -5.4, .45), (-.05, 1, .28), 30), (d, (.2, -5.0, .3), (.0, 1, .20), 31), tremble=.35 * math.exp(-3 * abs(t - mot)))
        w.accorde(c, C0, Rh, t * 1.4, .16)
        return dict(bord=tuple(C0 + V(.25, -.1, -Rh * 1.16)), toi=tuple(p))
    return image


# ------------------------------------------------------------------ 5 : vise le géant de notre galaxie
def vise(d, mot=.98):
    rendu(.25)
    Cosmos(haut=(.02, .012, .12), bas=(.012, .05, .22), voile=(.16, .03, .34), etoiles=.9)
    soleil((.4, .9, -.35), 4.2, (1, .95, .9), .05)
    soleil((-.2, -.9, .3), 3.2, (.55, .45, 1.0), .2)
    r = np.random.default_rng(6)

    def bras(n, large, g):
        u = r.random(n) ** .7
        R_ = .35 + 6.0 * u
        a = (r.integers(0, 2, n) * np.pi) + 2.35 * np.log(R_ / .35) + r.normal(0, large, n) / (.55 + .25 * R_)
        return np.stack([R_ * np.cos(a), R_ * np.sin(a), r.normal(0, .07, n) * (1 + 1.2 * np.exp(-R_))], 1), R_
    e = lier(bpy.data.objects.new("gal", None))
    PP = []
    for n, l, coul, f, ray in ((5200, .34, (.28, .55, 1.0), 2.4, (.008, .022)), (2600, .30, (1.0, .55, .25), 2.2, (.008, .024)), (260, .16, (1.0, .18, .42), 2.6, (.022, .05))):
        P, R_ = bras(n, l, 1)
        o = Points("et", n, brille("et%d" % n, coul, f))
        o.pose(P, r.uniform(*ray, n))
        PP.append(o)
    P = r.normal(0, 1, (2200, 3)) * [.62, .62, .28]
    o = Points("bulbe", 2200, brille("bulbe", (1, .50, .12), 2.4))
    o.pose(P, r.uniform(.010, .030, 2200))
    PP.append(o)
    P, R_ = bras(170, .25, 2)
    o = Points("voile_g", 170, bouffee("voile_g", (.20, .30, .95), .16, 1.9, .8))
    o.pose(P, .35 + .10 * R_, op=np.full(170, .8))
    PP.append(o)
    for o in PP:
        o.o.parent = e
    hb = halo(.0, 1.5, (1, .66, .25), 1.5, .9)
    b = Toi()
    vi = Traits(40, (2.6, 2.6, 6), (0, 1, 0), .9, (.8, .88, 1), 1.6, g=7)
    c = Camera(30)
    K = 1.55
    G = V(.2, 9.5, 1.55)

    def image(t):
        zo = SS(t, mot, d) ** 1.5
        g = MIX(G, V(.1, 4.6, 1.15), zo)
        e.matrix_world = mat4(g, rot(58, -16, 0) @ rot(0, 0, -t * 14), MIX(.92, 1.0, zo))
        p = V(-.05 + .05 * math.sin(t * 3), .1 + 1.0 * zo, -.45 + .05 * math.sin(t * 4))
        v = SS(t, .45, .75)
        b.pose(p, rot(-6, -10 + 6 * math.sin(t * 2), 180 + 30 + 118 * v), K, mele(HEIN, ((-.34, .16, .14), (.20, .42, .46), (-.10, -.08, -.31), (.10, .04, -.33)), v), tete=(-14 * v, 0, 10 * (1 - v)), bouche=.3 + .4 * v, yeux=1.2, regard=(.4, .4), sourcil=.5)
        cam_(c, t, (0, (.3, -4.6, .2), (.05, 1, .28), 30), (d, (.05, -3.7, .25), (.05, 1, .38), 32))
        hb.matrix_world = mat4(g, rot(90, 0, 0), .75)
        vi.o.o.matrix_world = mat4((0, 0, 0), rot(90, 0, 0))
        vi.pose(-t, 7, .3 + zo)
        return dict(centre=tuple(g), toi=tuple(p))
    return image


# ------------------------------------------------------------------ 6 : 4 millions de Soleils
def geant(d, mot=.53, egal=1.15):
    rendu(.25)
    Cosmos(haut=(.10, .012, .26), bas=(.30, .03, .30), voile=(.50, .10, .20), amb=(.9, .7, .9), force=.8)
    panneau((-5, -6, 7), (0, 0, 2), 4, 650, (1, .94, .9), 1.3)
    panneau((6, 3, 5), (0, 0, 2), 3, 700, (1, .5, .8), 1.5)
    la_ = metal("laiton", (.98, .66, .24), .18, 0, .1)
    revolution([(0, -.9), (1.0, -.9), (1.0, -.78), (.55, -.68), (.13, -.5), (.09, .0), (.09, 3.0), (.17, 3.1), (.10, 3.25), (0, 3.3)], la_, cotes=64)
    fl = fuseau([(-1.25, 0, 0), (0, 0, .12), (1.25, 0, 0)], [.06, .12, .06], [.06, .10, .06], la_, haut=(0, 1, 0))
    pl = []
    for s in (-1, 1):
        e = lier(bpy.data.objects.new("plateau", None))
        L = [revolution([(0, 0), (.55, .02), (.86, .20), (.89, .20), (.58, -.03), (0, -.05)], la_, cotes=72)]
        L += [tube([(.88 * math.cos(a), .88 * math.sin(a), .20), (0, 0, 2.1)], .014, la_, cotes=6) for a in np.arange(3) * 2.094 + .5]
        for o in L:
            o.parent = e
        pl.append(e)
    mi = Mini(.50, GEANT["c"], 3.0)
    ms = Mat("soleil_p")
    b_ = ms.bruit(pos(ms, 1, True), 9, 4, .6)
    ms.fin(ms.n("Emission", ms.melange(ms.n("LayerWeight", .45, sortie=1), ms.melange(ms.plage(b_, .35, .65), (1, .36, .01), (1, .62, .06)), (1, .12, .0)), 1.7))
    N_ = 170
    so = Copies(sphere((0, 0, 0), .105, ms.m, s=16), N_, "soleils", lisse=True)
    r = np.random.default_rng(4)
    cib = []
    for i in range(N_):                                                       # tas conique
        q = i / N_
        h = .10 + 1.15 * q ** .8
        R_ = .74 * (1 - q) ** .6 * math.sqrt(r.random()) * (1 if i > 30 else 1.0)
        a = r.uniform(0, 6.283)
        cib.append((R_ * math.cos(a), R_ * math.sin(a), h * (1 - .35 * (R_ / .8))))
    cib, tt = np.array(cib), np.sort(r.uniform(-.55, egal, N_))
    li = lampe((1.25, -1.2, 2.6), 90, (1, .6, .2), .4)
    b = Toi()
    c = Camera(33)

    def image(t):
        k = LI(t, 0, egal)
        a = 13 * (1 - SS(t, .25, egal + .05)) + (3 * math.exp(-4 * (t - egal)) * math.sin((t - egal) * 12) if t > egal else 0)
        ra = math.radians(a)
        fl.location, fl.rotation_euler = (0, 0, 3.12), (0, -ra, 0)
        z = [3.12 - 1.25 * math.sin(ra) - 2.1, 3.12 + 1.25 * math.sin(ra) - 2.1]
        x = 1.25 * math.cos(ra)
        pl[0].location, pl[1].location = (-x, 0, z[0]), (x, 0, z[1])
        ch = np.clip((t - tt) / .35, 0, 1) ** 2
        P = V(x, 0, z[1]) + cib + np.stack([.5 * (1 - ch) * np.sin(tt * 30), 0 * ch, 3.6 * (1 - ch)], 1)
        so.pose(P, np.tile([0, 0, 1.0], (N_, 1)), tt * 9, np.where(t > tt, 1.0, 1e-4))
        b.pose((0, -.05, 3.55 + .70 * .392 + .02 * math.sin(t * 9)), rot(0, 5 * math.sin(t * 7), 180 + 8), .78, agite(CALME, t, 1.5, .04), tete=(8, 0, -28 + 10 * math.sin(t * 2)), bouche=.6, yeux=1.35, regard=(-.6, -.6), sourcil=.8)
        cam_(c, t, (0, (.8, -7.5, 2.9), (0, 0, 2.30), 31), (d, (-.3, -6.5, 2.6), (0, 0, 2.25), 31), tremble=.2)
        mi.pose((-x, 0, z[0] + .62), c, t, 1.0, (12, 8))
        return dict(trou=(-x, 0, z[0] + 1.3), soleils=(x, 0, z[1] + 1.5))
    return image


def ciel_geant(expo=.25, **k):
    ambiance_tn(expo, (.4, .9, -.35), 4.4, (-.3, -.8, -.25), (1, .30, .35), 3.5)
    return TN(**{**GEANT, **k})


# ------------------------------------------------------------------ 7 : tu passes le bord… et rien
def bord(d, passe_=.72, rien=1.25, chat=2.5):
    w = ciel_geant()
    b = Toi()
    C0, Rh = V(0, 8.0, -7.2), 7.4
    YL = 1.0
    li_ = Ligne(6.0, .9, np.pi - .9, 30, .055)
    tr = Traits(40, (2.4, 1.5, 4), (0, 2.4, 0), .8, (1, .75, .7), 1.6, g=9)
    c = Camera(31)
    K = 1.55

    def image(t):
        x = LI(t, 0, passe_ + .1)
        z = 2.15 - 2.60 * x ** 1.15 - .50 * SS(t, passe_, d)
        oe = SS(t, rien - .05, rien + .15)                                       # il ouvre les yeux
        ha = SS(t, chat - .25, chat + .05)
        p = V(-.05, 0, z + .03 * math.sin(t * 4))
        M = mele(mele(NEZ, CALME, SS(t, rien, rien + .3)), ((-.42, .16, .34), (.42, .16, .34), (-.10, .05, -.31), (.10, .03, -.32)), ha)
        b.pose(p, rot(0, 10 * math.sin(t * 3) * (1 - oe), 180 + 12), K, M, tete=(4 - 10 * ha, 12 * ha, 26 * math.sin((t - rien) * 4.5) * oe * (1 - ha)), bouche=.05 + .30 * ha, yeux=.16 + 1.05 * oe, regard=(.8 * math.sin((t - rien) * 4.5) * oe, 0), sourcil=-.5 + 1.1 * oe)
        li_.pose((0, YL, -6.0 + .10), 0)
        tr.pose(t, 7, 1 - .85 * SS(t, passe_, rien))
        cam_(c, t, (0, (.35, -6.2, .55), (0, 0, .72), 31), (passe_, (.1, -5.5, .25), (0, 0, .20), 31), (d, (-.25, -3.9, -.10), (0, 0, -.28), 31))
        w.accorde(c, C0 + V(0, 0, .45), Rh, t, .05)
        return dict(bord=(1.25, YL, -.10), toi=tuple(p))
    return image


# ------------------------------------------------------------------ 8 : tes pieds et ta tête, presque pareil
def pareil(d, mp=1.48, mt=2.08, eg=2.5):
    w = ciel_geant(inc=16)
    b = Toi()
    F1, F2 = flecher((1, .58, .0)), flecher((1, .58, .0))
    ve = fusion([revolution([(0, 0), (.075, 0), (.10, .24), (.09, .24), (.07, .02), (0, .02)], uni("coupe", (1, .30, .45), .2), cotes=24), revolution([(0, .18), (.092, .18), (0, .185)], uni("jus", (1, .55, .05), .2), cotes=24), tube([(0, 0, .05), (.03, 0, .28), (.08, 0, .40)], .012, uni("paille", (.95, .95, .95), .4), cotes=8)], "verre_j")
    c = Camera(32)
    K = 1.6

    def image(t):
        p = V(-.32, 0, .30 + .04 * math.sin(t * 2.2))
        R = rot(3 * math.sin(t * 1.5), 4 * math.sin(t * 1.8), 180 + 20)
        M = ((-.36, .16, .12), (.40, .20, .30 + .03 * math.sin(t * 2)), (-.09, .03 + .05 * math.sin(t * 3), -.32), (.09, .03 - .05 * math.sin(t * 3), -.32))
        W = b.pose(p, R, K, M, tete=(2, 0, 8 * math.sin(t * 1.4)), bouche=.12 + .35 * SS(t, eg, eg + .2), yeux=.95 - .25 * SS(t, .2, .5) + .35 * SS(t, mp - .2, mp), regard=(-.6 * SS(t, mp - .2, mp), -.5 + 1.1 * SS(t, mt - .25, mt)), sourcil=.3)
        ve.matrix_world = mat4(W((.43, .24, .33 + .03 * math.sin(t * 2))), R @ rot(0, 0, 160), 1.25)
        k1, k2 = BACK(LI(t, mp - .25, mp + .05)), BACK(LI(t, mt - .25, mt + .05))
        pu = 1 + .10 * math.sin(np.pi * LI(t, eg - .1, eg + .25))
        pose_fleche(F1, (.98, .1, -.02), .95 * k1 * pu, .80 * k1)
        pose_fleche(F2, (.98, .1, 1.30), .95 * k2 * pu, .80 * k2)
        cam_(c, t, (0, (1.6, -9.5, 2.6), (.1, 0, .9), 30), (1.15, (.3, -5.5, .8), (.12, 0, .22), 31), (d, (-.3, -4.9, .5), (.12, 0, .22), 31))
        w.accorde(c, (0, 26, -22.6), 22, t, -.05)
        return dict(egal=(.98, .1, .22), tete=(.98, .1, 1.35), pieds=(.98, .1, -.9))
    return image


def ami(nom, coul, peau, chv):
    b = Bonhomme(nom, coul, "aventurier", peau=peau, cheveux=chv, sombre=(.10, .08, .16))
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    return b


AMI1, AMI2 = dict(coul=ROSE, peau=(.50, .27, .15), chv=(.02, .012, .01)), dict(coul=CITRON, peau=(.86, .58, .42), chv=(.75, .28, .05))


# ------------------------------------------------------------------ 9 : tes amis te voient ralentir, rougir, te figer
def hublot(d, lent=1.05, rouge_=2.03, fige=2.99):
    w = ciel_geant(.3, inc=14)
    b = Toi("toi")
    rg = b.rouge()
    mu = peinture("cloison", (.16, .22, .50), .35)
    q = trouee(16, 14, 0, 3.25, 1.62, 0, mu, ep=.35)
    q.visible_shadow = False
    boite((0, -4, -.05), (16, 9, .1), uni("plancher", (.10, .10, .26), .3))
    boite((0, -.30, .25), (16, .5, .5), uni("plinthe", (.95, .45, .08), .4), biseau=.06)
    jo = metal("cadre_h", (.95, .62, .25), .22, 0, .15)
    o = rond(1.66, .13, jo)
    o.location, o.rotation_euler = (0, -.06, 3.25), (math.pi / 2, 0, 0)
    Copies(sphere((0, 0, 0), .055, jo, s=12), 16, "rivets", lisse=True).pose(np.stack([1.92 * np.cos(np.arange(16) * .3927), np.full(16, -.02), 3.25 + 1.92 * np.sin(np.arange(16) * .3927)], 1))
    boite((0, -.35, .78), (6, .75, .55), uni("pupitre", (.85, .84, .80), .4), biseau=.10)
    r = np.random.default_rng(2)
    for i in range(16):
        q = boite((-2.1 + .28 * i, -.55, 1.09), (.13, .13, .07), uni("bt%d" % (i % 4), ((1, .15, .1), (1, .7, .05), (.1, .8, .5), (.2, .6, 1))[i % 4], .3, emission=.9), biseau=.02)
    lampe((0, -4.5, 5.8), 330, (1, .88, .76), .8)
    lampe((-3.0, -3.0, 3.0), 120, (.5, .7, 1.0), .6)
    lampe((0, .6, 3.2), 70, (1, .45, .35), .6)
    a1, a2 = ami("a1", **AMI1), ami("a2", **AMI2)
    pc = fusion([revolution([(0, 0), (.12, 0), (.16, .30), (.15, .30), (0, .27)], uni("seau", (.95, .10, .08), .5), cotes=20)] + [sphere(tuple(r.normal(0, .055, 2)) + (.31 + r.uniform(0, .05),), .042, uni("mais", (1, .90, .62), .7), s=8) for _ in range(26)], "popcorn")
    vo = Copies(sphere((0, 0, 0), .05, uni("mais2", (1, .90, .62), .7), s=8), 16, "popcorn_v", lisse=True)
    c = Camera(30)
    K, k2 = 1.55, 1.30
    C0, Rh = V(.2, 15.0, .9), 3.1

    def image(t):
        # le temps qu'ils voient : il ralentit puis s'arrête
        s = t if t < lent - .3 else (lent - .3) + .95 * (1 - math.exp(-(t - lent + .3) / .55)) * .8
        u = 1 - math.exp(-s * 1.35)
        p = MIX(V(-.62, 2.2, 4.25), V(.06, 4.2, 3.22), u)
        v, f = SS(t, rouge_ - .25, rouge_ + .55), SS(t, fige, d)
        rg(v, .30)
        b.pose(p, rot(10 * math.sin(s * 5), 16 * math.sin(s * 4) + 10 * u, 180 + 10), k2, agite(HAUT, s * 1.4, 2.0, .09), tete=(0, 8 * math.sin(s * 6), 0), bouche=.65, yeux=1.2, regard=(0, -.1), sourcil=.6)
        su = SS(t, fige - .05, fige + .2)
        zo = SS(t, 1.3, fige + .1)
        xa, za = MIX(1.02, .74, zo), 1.34 + .62 * zo
        a1.pose((-xa, -1.55, za + .02 * math.sin(t * 3)), rot(0, 0, -26 - 22 * su), K, mele("debout", ((-.20, .10, .05), (.22, .26, .50), (-.08, 0, -.33), (.08, 0, -.33)), SS(t, .2, .5) * (1 - su)) if su < 1 else "joues", tete=(-10, 0, -14 - 8 * su), bouche=.3 + .5 * su, yeux=1.15 + .3 * su, regard=(.8, .2), sourcil=.5 + .4 * su)
        W = lambda q: V(xa, -1.55, za) + K * np.array(rot(0, 0, 26 + 22 * su)) @ V(*q)
        a2.pose((xa, -1.55, za + .02 * math.sin(t * 3 + 1)), rot(0, 0, 26 + 22 * su), K, ((-.14, .24, .12), MIX(V(.14, .24, .12), V(.04, .22, .36 + .04 * math.sin(t * 9)), (1 - su) * SS(math.sin(t * 5), 0, .6)), (-.08, 0, -.33), (.08, 0, -.33)), tete=(-10, 0, 12 + 8 * su), bouche=.25 + .6 * su, yeux=1.1 + .35 * su, regard=(-.8, .2), sourcil=.4 + .5 * su)
        tb = max(0, t - fige - .05)
        pc.matrix_world = mat4(W((0, .34, .10)) - V(0, 0, 4.9 * tb ** 2), rot(50 * min(1, tb * 3), 0, 0), 1.15)
        g = np.random.default_rng(5)
        V0 = g.normal(0, .8, (16, 3)) + [0, .1, 1.6]
        vo.pose(W((0, .34, .42)) + V0 * tb - np.array([0, 0, 4.9]) * tb ** 2, ech=1.0 if tb > 0 else 1e-4)
        cam_(c, t, (0, (.25, -8.2, 2.75), (0, 0, 2.75), 31), (1.25, (.1, -7.5, 2.9), (0, 0, 2.85), 31), (fige, (.05, -5.1, 3.05), (.03, 1, 3.02), 37), (d, (-.05, -4.7, 3.05), (.03, 1, 3.02), 38))
        w.accorde(c, C0, Rh, t, .10)
        return dict(toi=tuple(p + V(0, 0, .7)))
    return image


# ------------------------------------------------------------------ 10 : dedans ou dehors ?
def doute(d, de=1.17, ho=1.65):
    w = ciel_geant(.25, inc=14)
    b, f = Toi("toi"), Toi("image", verre_=False)
    f.rouge()(1, .35)
    li_ = Ligne(6.0, .95, np.pi - .95, 28, .05)
    c = Camera(31)
    K = 1.75

    def image(t):
        v1, v2 = SS(t, de - .2, de + .05), SS(t, ho - .15, ho + .10)
        G = mele(mele(HEIN, ((-.06, .22, .26), (.16, .12, .58), (-.09, .06, -.31), (.09, .03, -.32)), v1), ((-.06, .22, .26), (.36, .16, .58), (-.09, .06, -.31), (.09, .03, -.32)), v2)
        p = V(-.38, -.4, -.52 + .03 * math.sin(t * 3))
        b.pose(p, rot(0, -4 + 3 * math.sin(t * 2.5), 180 - 8), K, G, tete=(6 * v1 * (1 - v2) - 8 * v2, 14 * math.sin(t * 2.4) * (1 - v2), -26 * v2), bouche=.22 + .18 * abs(math.sin(t * 11)), yeux=1.15 + .2 * v2, regard=(-.8 * v2 + .5 * math.sin(t * 4) * (1 - v1), -.8 * v1 * (1 - v2) + .8 * v2), sourcil=.3 + .6 * v2)
        f.pose((.78, 1.6, 1.28), rot(4, 14, 180 + 10), .92, HAUT, bouche=.65, yeux=1.2, sourcil=.6)
        li_.pose((0, 1.5, -5.35), 0)
        cam_(c, t, (0, (.1, -5.1, .55), (0, 0, .30), 31), (d, (.1, -4.5, .45), (.06, 0, .36), 31))
        w.accorde(c, (0, 9.0, -6.9), 7.5, t, .05)
        return dict(dehors=(.78, 1.6, 2.0), toi=(-.38, -.4, .4))
    return image


def soucoupe():
    """La navette des amis : soucoupe rose et blanche, ouverte en haut."""
    bl, ro, la = uni("sc_b", (.90, .90, .93), .25, Coat_Weight=.5), uni("sc_r", ROSE, .25, Coat_Weight=.5), brille("sc_l", (1, .85, .35), 3.0)
    L = [revolution([(0, -.42), (.35, -.40), (.80, -.20), (1.25, -.04), (1.30, .0), (1.25, .05)], ro, cotes=64), revolution([(1.25, .05), (.95, .14), (.62, .22), (.58, .22), (.55, .05), (0, .05)], bl, cotes=64), rond(.60, .05, ro)]
    L[2].location = (0, 0, .23)
    for i in range(12):
        a = i / 12 * 6.283
        L.append(sphere((1.06 * math.cos(a), 1.06 * math.sin(a), -.12), .07, la, s=12))
    return fusion(L, "soucoupe")


# ------------------------------------------------------------------ 11 : eux ne voient que ta dernière lumière
def lumiere(d, eux=.90, der=1.85):
    w = ciel_geant(.25, inc=14)
    b, f = Toi("toi"), Toi("image", verre_=False)
    f.rouge()(1, .40)
    so = soucoupe()
    a1, a2 = ami("a1", **AMI1), ami("a2", **AMI2)
    li_ = Ligne(6.0, .95, np.pi - .95, 28, .05)
    r = np.random.default_rng(3)
    n = 26
    gr = [Points("lum%d" % i, n * 6, brille("lum%d" % i, c_, 2.2)) for i, c_ in enumerate(((1, .55, .06), (1, .20, .02), (1, .02, .01)))]
    q = r.random((n, 3))
    c = Camera(31)
    ZL = .22

    def image(t):
        p = V(-.10 + .04 * math.sin(t * 3), -.2, -.42 - .30 * t)
        b.pose(p, rot(0, 6 * math.sin(t * 2), 180 + 8), 1.12, mele(((-.06, .22, .26), (.36, .14, .10), (-.09, .06, -.31), (.09, .03, -.32)), ((-.36, .14, .10), (.34, .10, .50 + .05 * math.sin(t * 14)), (-.09, .06, -.31), (.09, .03, -.32)), SS(t, .55, .85)), tete=(-14, 0, 0), bouche=.45, yeux=1.15, regard=(0, .7), sourcil=.5)
        f.pose((-.10, .2, ZL + .42 + .03 * SS(t, 0, d)), rot(4, 10, 180 + 10), .68, HAUT, bouche=.65, yeux=1.2, sourcil=.6)
        s = V(.05 + .04 * math.sin(t * 2), .3, 2.62 + .05 * math.sin(t * 3))
        so.matrix_world = mat4(s, rot(14, 5 * math.sin(t * 2), t * 30), .82)
        v = SS(t, eux - .1, eux + .2)
        for a, x, sg in ((a1, -.24, 1), (a2, .24, -1)):
            a.pose(s + V(x, -.05, .30), rot(-16, 0, 180 - 16 * sg), .80, mele("debout", ((-.24, .12, .44), (.20, .18, .30), (-.05, 0, -.20), (.05, 0, -.20)), v if sg > 0 else .6 * v), tete=(26, 0, 0), bouche=.3 + .4 * v, yeux=1.25, regard=(.1 * sg, -.9), sourcil=.6)
        u = (q[:, 0] + t * .42) % 1
        for i, g in enumerate(gr):
            P, R_ = [], []
            for j in range(6):
                w_ = np.clip(u - j * .010, 0, 1)
                h = ZL + .45 + 1.70 * w_ ** 2.2                                 # elle met un temps fou à quitter le bord
                P.append(np.stack([-.10 + (q[:, 1] - .5) * (.45 + .6 * w_) + .05 * np.sin(h * 7 + q[:, 2] * 6), np.full(n, .25), h], 1))
                ici = np.where(u < .45, 0, np.where(u < .72, 1, 2)) == i
                R_.append(np.where(ici, .062 * (1 - j / 7) * np.sin(np.pi * np.clip(u, 0, 1)) ** .5, 0) * (.4 + .6 * SS(t, .5, 1.0)))
            g.pose(np.concatenate(P), np.concatenate(R_))
        li_.pose((0, .8, -6.0 + ZL), 0)
        cam_(c, t, (0, (.3, -5.6, .9), (0, 0, .45), 30), (eux + .2, (.1, -6.9, 1.2), (0, 0, .98), 30), (d, (-.1, -6.2, 1.15), (0, 0, .98), 30))
        w.accorde(c, (0, 9.0, -7.35), 7.5, t, .05)
        return dict(lum=(-.10, .2, ZL + .9), amis=tuple(s + V(0, 0, 1.0)), bord=(1.2, .8, ZL - .15))
    return image


# ------------------------------------------------------------------ 12 : demi-tour, moteurs à fond !
def demitour(d, tour_=.37, feu_=1.0):
    rendu(.25)
    nt = neon((.10, .01, .26), (.02, .0, .08), (1.0, .06, .45), .16, .13, 1.6)
    soleil((.4, .9, -.25), 4.4, (1, .95, .9), .05)
    soleil((-.3, -.8, -.5), 3.6, (1, .25, .6), .2)
    b = Toi()
    ro, bl = uni("fu_r", (.95, .08, .04), .25, Coat_Weight=.5), uni("fu_b", (.92, .92, .94), .3)
    mt = metal("tuyere", (.5, .5, .55), .25)
    FU = []
    for s_ in (-1, 1):                                                          # deux fusées jouets sur la bouée
        L = [revolution([(0, -.30), (.10, -.30), (.13, -.05), (.12, .22), (.06, .42), (0, .50)], bl, cotes=28), revolution([(.122, .18), (.062, .42), (0, .51)], ro, cotes=28), revolution([(.06, -.28), (.11, -.42), (.10, -.42), (.05, -.28)], mt, cotes=24)]
        for a in (0, 2.09, 4.19):
            o = boite((0, 0, 0), (.13, .025, .18), ro, biseau=.01)
            o.location, o.rotation_euler = (.16 * math.cos(a), .16 * math.sin(a), -.22), (0, 0, a)
            L.append(o)
        FU.append(fusion(L, "fusee"))
    fl = [Fumee(70, mat=feu("flam%d" % i, 3.0, 8.0), g=i + 3) for i in range(2)]
    fm = Fumee(60, (.95, .55, .75), .55, .45, 1.6, g=9)
    l = lampe((0, 0, -2), 0, (1, .45, .12), .4)
    tr = Traits(80, (3.6, 2.2, 5), (0, 3.4, 0), 1.0, (1, .75, .95), 1.7, g=4)
    c = Camera(31)
    K = 1.6

    def image(t):
        v = BACK(LI(t, tour_ - .15, tour_ + .45))
        g = SS(t, feu_ - .1, feu_ + .15) * (1 + .6 * SS(t, 1.5, 1.8))
        vib = .02 * g
        p = V(vib * math.sin(t * 70), vib * math.sin(t * 83), .30 - .10 * BACK(LI(t, feu_, feu_ + .3)) + .20 * LI(t, feu_, d))
        R = rot(0, 178 * (1 - v) + 5 * math.sin(t * 5) * v, 180 + 16)
        W = b.pose(p, R, K, mele("plonge", ((-.36, .18, .12), (.36, .18, .12), (-.07, -.05, -.33), (.07, -.02, -.33)), SS(t, .3, .7)), tete=(-16 * v, 0, 0), bouche=.35 + .2 * g, yeux=1.1 - .35 * min(1, g), regard=(0, .6), sourcil=-.9 * v)
        for i, s_ in enumerate((-1, 1)):
            q = W((s_ * .40, -.02, .10))
            FU[i].matrix_world = mat4(q, R, K * .95)
            dr = np.array(R) @ V(0, 0, -1)
            fl[i].jet(q + dr * .62, dr * (2.2 + 1.5 * g), t, .34, .10, .20 + .07 * g, 1.3 * min(1, g), .07)
        dr = np.array(R) @ V(0, 0, -1)
        fm.jet(p + dr * 1.5, dr * 2.6, t, .7, .08, .26, .45 * min(1, g), .25, debut=feu_)
        l.location, l.data.energy = p + dr * 1.5 + V(0, -.8, 0), 160 * min(1, g) * (.85 + .15 * math.sin(t * 60))
        tr.pose(t, 5 + 3 * g)
        nt.default_value = t * 1.4
        cam_(c, t, (0, (.5, -6.1, .4), (0, 0, .30), 31), (feu_, (.2, -5.9, -.1), (0, 0, .22), 31), (d, (-.4, -5.1, -.6), (0, 0, .22), 31), tremble=.2 + .8 * min(1, g))
        return dict(toi=tuple(p + V(0, 0, .8)))
    return image


# ------------------------------------------------------------------ 13 : même la lumière tombe
def tombe(d, lum=1.05, mot=1.77):
    rendu(.25)
    nt = neon((.005, .07, .16), (.0, .015, .05), (.05, .90, .85), -.02, .11, 1.4)
    soleil((.4, .9, -.35), 4.2, (1, .95, .9), .05)
    soleil((-.3, -.8, .1), 3.0, (.2, .9, 1.0), .2)
    b = Toi()
    no, ja = uni("lp_n", (.05, .05, .07), .35), uni("lp_j", (1, .30, .02), .3, Coat_Weight=.4)
    to = fusion([revolution([(0, -.20), (.055, -.20), (.055, .10), (0, .10)], ja, cotes=24), revolution([(.055, .08), (.12, .20), (.12, .27), (.105, .27), (.05, .12), (0, .12)], no, cotes=28), revolution([(0, .235), (.10, .235), (0, .24)], brille("lp_l", (1, .95, .7), 5), cotes=24)], "torche")
    n, ct = 90, 14
    a = np.linspace(0, 2 * np.pi, ct + 1)
    m = Mat("rayon_l")
    f = m.math("SUBTRACT", 1.0, m.n("LayerWeight", .5, sortie=1))
    m.fin(m.n("MixShader", m.math("MULTIPLY", m.math("MULTIPLY", m.math("POWER", f, 1.3), .85), m.attr("op"), borne=True), m.n("BsdfTransparent"), m.n("Emission", (1.0, .66, .08), 2.4)))
    ray = maillage("rayon", np.zeros((n * (ct + 1), 3)), grille(ct + 1, n), m.m, attrs=("op",))
    ray.visible_shadow = False
    ph = Points("photons", 60, brille("photon", (1, .97, .75), 4.5))
    q = np.random.default_rng(4).random((60, 3))
    l = lampe((0, 0, 0), 0, (1, .88, .45), .3)
    tr = Traits(50, (3.4, 2.2, 5), (0, 3.4, 0), .8, (.6, 1, 1), 1.3, g=5)
    c = Camera(31)
    K = 1.55

    def image(t):
        p = V(-.62, 0, -.12 + .03 * math.sin(t * 3))
        R = rot(0, -4, 180 + 2)
        al = SS(t, lum - .5, lum - .38)
        M = ((-.36, .14, .10), (-.44 + .0, .16, .44), (-.09, .06, -.31), (.09, .03, -.32))
        M = ((-.40, .18, .42), (.36, .14, .10 + .3 * SS(t, mot, mot + .2)), (-.09, .06, -.31), (.09, .03, -.32))
        te = SS(t, mot - .35, mot + .3)
        W = b.pose(p, R, K, M, tete=(-16 + 22 * te, 0, 22 - 4 * te), bouche=.3 + .55 * te, yeux=1.1 + .35 * te, regard=(-.7, .8 - 1.5 * te), sourcil=.3 + .6 * te)
        m_ = W((-.40, .20, .46))
        dr = V(.34, 0, 1)
        dr /= np.linalg.norm(dr)
        to.matrix_world = mat4(m_, rot(0, math.degrees(math.atan2(dr[0], dr[2])), 0), 1.35)
        o = m_ + dr * .34
        pli = MIX(.14, 1.0, BACK(LI(t, mot - .45, mot + .15)))                  # le rayon monte, puis retombe comme un jet d'eau
        L = 3.3 * SS(t, lum - .45, lum - .1) + 1e-3 + 1.9 * te
        s = np.linspace(0, 1, n) * L
        v0, g = 3.0, 2.9 * pli
        ta = s / v0 * 1.35
        C = o + np.stack([dr[0] * v0 * ta * 1.25, 0 * s, dr[2] * v0 * ta - .5 * g * ta ** 2 * 1.75], 1)
        Tg = np.gradient(C, axis=0)
        Tg /= np.linalg.norm(Tg, axis=1)[:, None] + 1e-9
        N1 = np.stack([-Tg[:, 2], 0 * s, Tg[:, 0]], 1)
        rr = .13 + .035 * s
        co = C[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * N1[:, None] + np.sin(a)[None, :, None] * np.array([0, 1.0, 0]))
        bouge(ray, co.reshape(-1, 3), op=np.repeat(al * np.clip(s * 5, .4, 1) * (1 - .75 * SS(s, L * .6, L)), ct + 1))
        u = (q[:, 0] + t * .9) % 1
        P = np.stack([np.interp(u * L, s, C[:, j]) for j in range(3)], 1) + (q[:, 1:2] - .5) * .2 * np.stack([np.interp(u * L, s, N1[:, j]) for j in range(3)], 1) + np.stack([0 * u, (q[:, 2] - .5) * .16 - .1, 0 * u], 1)
        ph.pose(P, al * .022 * np.sin(np.pi * u) ** .4)
        l.location, l.data.energy = o + V(.3, -.6, .5), 45 * al
        tr.pose(t, 3)
        nt.default_value = t * .9
        cam_(c, t, (0, (.0, -6.2, .9), (.10, 0, .55), 31), (d, (.35, -5.5, .55), (.14, 0, .62), 31))
        return dict(haut=tuple(C[int(n * .45)]), toi=tuple(p))
    return image


# ------------------------------------------------------------------ 14 : le centre n'est plus un endroit, c'est ton futur
def futur(d, pouf=1.15, mot=2.55):
    rendu(.25)
    nt = neon((.30, .05, .02), (.10, .01, .05), (1.0, .55, .08), .02, .12, 1.4, (1, .8, .7), .7)
    soleil((.5, .9, -.45), 4.2, (1, .95, .88), .05)
    soleil((-.4, -.8, .2), 3.2, (1, .5, .2), .2)
    ro = uni("ep_r", (.95, .05, .03), .2, Coat_Weight=.7)
    u = np.linspace(0, 1, 26)
    P = [(0, 0)] + [(.62 * math.sin(x * math.pi * .5) ** .85 if x < 1 else .62, 0) for x in ()]
    th = np.linspace(-.52, np.pi / 2, 30)
    pr = [(0.001, 0.0)] + [(.62 * math.cos(x), 1.28 + .62 * math.sin(x)) for x in th]
    pr[-1] = (0.001, 1.90)
    ep = fusion([revolution(pr, ro, cotes=56), (lambda o: (setattr(o, "location", (0, -.50, 1.30)), setattr(o, "scale", (1, .45, 1)), o)[2])(sphere((0, 0, 0), .27, uni("ep_b", (.97, .97, .97), .3), s=32))], "epingle")
    ci = [rond(x, .035, brille("cible", (1, .85, .35), 2.4)) for x in (.45, .85, 1.3)]
    rv, am, ah, ma = reveil()
    fm = Fumee(90, (1, .80, .55), .8, .5, 1.6, g=6)
    b = Toi()
    c = Camera(31)
    K = 1.35
    B = V(.42, 1.0, -.10)

    def image(t):
        nt.default_value = t * .8
        x = LI(t, pouf - .06, pouf + .10)
        reb_ = BACK(LI(t, .0, .38))
        k = (.55 + .45 * reb_) * (1 + .25 * math.sin(np.pi * LI(t, pouf - .2, pouf))) * (1 - x)
        ep.matrix_world = mat4(B + V(0, 0, .25 * (1 - reb_)), rot(0, 6 * math.sin(t * 6) * math.exp(-2 * t), 14), max(1e-4, 1.02 * k))
        for i, o in enumerate(ci):
            o.location, o.scale = B + V(0, 0, .0), (max(1e-4, (1 + .08 * math.sin(t * 7 - i)) * (1 - x)),) * 3
        fm.eclate(B + V(0, -.5, .95), t - pouf, 1.75, .12, .34, .85, .6, .2)
        y = BACK(LI(t, pouf + .10, pouf + .50))
        so_ = SS(t, mot - .15, mot)
        rv.matrix_world = mat4(B + V(0, 0, 1.02 + .06 * abs(math.sin(t * 26)) * so_), rot(-4, 5 * math.sin(t * 40) * so_ + 3, -10), max(1e-4, 1.18 * y))
        tt = (t - pouf) * (1.5 + 2.2 * SS(t, 1.7, mot))
        am.rotation_euler, ah.rotation_euler, ma.rotation_euler = (0, 6.283 * tt, 0), (0, .8 + .5236 * tt, 0), (0, .5 * math.sin(t * 80) * so_, 0)
        v, e = SS(t, pouf - .05, pouf + .2), SS(t, mot - .2, mot + .05)
        p = V(-.88, -.55, -.10 + .03 * math.sin(t * 3))
        b.pose(p, rot(0, 4 + 3 * math.sin(t * 2), 180 + 60 - 14 * v - 20 * e), K, mele(mele(((-.36, .14, .10), (.12, .42, .36), (-.09, .06, -.31), (.09, .03, -.32)), HAUT, v * (1 - SS(t, pouf + .4, pouf + .8))), ((-.18, .28, .44), (.18, .28, .44), (-.09, .06, -.31), (.09, .03, -.32)), e), tete=(-10, 0, 22 * v), bouche=.25 + .5 * v, yeux=1.15 + .3 * v, regard=(.5, .3), sourcil=.4 + .5 * v)
        cam_(c, t, (0, (.1, -6.0, 1.3), (-.05, 0, .62), 31), (pouf, (.0, -5.5, 1.0), (-.05, 0, .62), 31), (d, (.1, -5.1, .8), (-.02, 0, .68), 31), tremble=.5 * so_)
        return dict(epingle=tuple(B + V(0, 0, 2.15)), reveil=tuple(B + V(0, 0, 2.4)))
    return image


# ------------------------------------------------------------------ 15 : fuir demain
def demain(d):
    rendu(.25)
    nt = neon((.02, .06, .30), (.01, .01, .10), (.35, .35, 1.0), .10, .12, 1.4)
    soleil((.35, .9, -.5), 4.4, (1, .95, .9), .05)
    soleil((-.3, -.8, -.1), 3.0, (.5, .5, 1.0), .2)
    rv, am, ah, ma = reveil()
    b = Toi()
    ta = uni("tapis", (.10, .06, .28), .5)
    boite((0, 4.0, -.72), (3.0, 16, .20), ta, biseau=.05)
    for s_ in (-1, 1):
        boite((s_ * 1.58, 4.0, -.66), (.20, 16, .34), uni("bord_t", (1, .45, .05), .35, Coat_Weight=.4), biseau=.05)
    lt = Copies(boite((0, 0, 0), (2.7, .22, .05), uni("latte", (.35, .28, .85), .45), biseau=.015), 24, "lattes")
    pa = fusion([boite((0, 0, 0), (.50, .02, .56), uni("page", (.97, .96, .92), .6)), boite((0, -.005, .22), (.50, .025, .13), uni("page_r", (.95, .08, .05), .5))] + [boite((-.15 + .15 * i, -.012, .06 - .13 * j), (.09, .01, .07), uni("case", (.65, .66, .72), .6)) for i in range(3) for j in range(3)], "page_c", lisse=False)
    pg = Copies(pa, 16, "pages")
    r = np.random.default_rng(5)
    q, ax = r.random((16, 4)), r.normal(0, 1, (16, 3))
    ax /= np.linalg.norm(ax, axis=1)[:, None]
    c = Camera(31)
    K = 1.5

    def image(t):
        nt.default_value = t
        f = t * 3.2
        k = .5 + .5 * math.cos(f * 6.283)
        p = V(-.05 + .05 * math.sin(t * 5), .1 + .25 * LI(t, 0, d), -.62 + .39 * K + .09 * abs(math.sin(f * 6.283)))
        cr = mele(((-.36, .24, .30), (.36, -.14, .16), (-.07, -.22, -.20), (.07, .18, -.28)), ((-.36, -.14, .16), (.36, .24, .30), (-.07, .18, -.28), (.07, -.22, -.20)), k)
        b.pose(p, rot(-12, 5 * math.sin(f * 6.283), 180 + 6), K, cr, tete=(4, 0, 30 * SS(math.sin(t * 3.6), .4, .8)), bouche=.8, yeux=1.4, regard=(.9 * SS(math.sin(t * 3.6), .2, .6), 0), sourcil=.9)
        y = 4.2 - 1.55 * SS(t, 0, d)
        rv.matrix_world = mat4((.05, y, .86 + .10 * abs(math.sin(t * 9))), rot(-5, 9 * math.sin(t * 9), 0), 1.30)
        am.rotation_euler, ah.rotation_euler, ma.rotation_euler = (0, 9 * t, 0), (0, 1 + .8 * t, 0), (0, .5 * math.sin(t * 80), 0)
        lt.pose(np.stack([np.zeros(24), -3.8 + (np.arange(24) * .62 + t * 4.2) % 14.9, np.full(24, -.60)], 1))
        u = (q[:, 0] + t * .55) % 1
        P = np.stack([(q[:, 1] - .5) * 4.4, 5.0 - 7.2 * u, .2 + 2.6 * q[:, 2] + .3 * np.sin(6 * u)], 1)
        P[:, 0] += np.sign(P[:, 0]) * .75
        pg.pose(P, ax, 6 * u + t * 4, .9)
        cam_(c, t, (0, (.55, -4.9, .75), (.0, 0, .46), 31), (d, (-.35, -4.3, .55), (.0, 0, .46), 31), tremble=.9)
        return dict(reveil=(.05, y, 2.2), toi=tuple(p))
    return image


# ------------------------------------------------------------------ 16 : dans une minute, au mieux
def minute(d, vite_=.86, mot=1.96, mieux=2.55):
    rendu(.25)
    nt = neon((.0, .16, .17), (.0, .03, .06), (.15, 1.0, .60), .05, .12, 1.2)
    soleil((.45, .9, -.45), 4.0, (1, .95, .9), .05)
    soleil((-.4, -.8, .1), 2.6, (.3, 1, .7), .2)
    la_, bl, no, ro = metal("or_c", (1.0, .68, .22), .18, 0, .1), uni("cad", (.96, .95, .88), .4, emission=.22), uni("noir_c", (.03, .03, .05), .35), uni("rouge_c", (.95, .07, .04), .3, emission=.5)
    Z = 1.0
    L = [revolution([(0, .25), (1.50, .25), (1.68, .12), (1.68, -.10), (1.60, -.20), (1.50, -.16), (1.50, -.05), (0, -.05)], la_, cotes=96), revolution([(0, -.06), (1.5, -.06), (1.5, -.04), (0, -.04)], bl, cotes=72)]
    for o in L:
        o.rotation_euler = (-math.pi / 2, 0, 0)
    for i in range(60):
        a, g = i / 60 * 2 * np.pi, i % 5 == 0
        o = boite((0, 0, 0), (.055 if g else .020, .03, .20 if g else .09), no)
        o.location, o.rotation_euler = ((1.38 - (.05 if g else 0)) * math.sin(a), -.08, (1.38 - (.05 if g else 0)) * math.cos(a)), (0, a, 0)
        L.append(o)
    for a, l in ((0, .26), (.62, .16)):
        o = revolution([(0, 0), (.13, 0), (.13, l), (.20, l), (.20, l + .16), (0, l + .16)], la_, cotes=28)
        o.location, o.rotation_euler = (1.64 * math.sin(a), 0, 1.64 * math.cos(a)), (0, a, 0)
        L.append(o)
    ch = fusion(L, "chrono")
    ch.location = (0, 0, Z)
    # part écoulée
    na = 73
    m = Mat("part")
    m.fin(m.n("MixShader", m.attr("op"), m.n("BsdfTransparent"), m.n("Emission", (1, .16, .03), 1.1)))
    pr = maillage("part", np.zeros((na * 2, 3)), grille(na, 2), m.m, attrs=("op",))
    ai = fusion([fuseau([(0, 0, -.28), (0, 0, 0), (0, 0, 1.16)], [.07, .05, .03], [.03, .03, .03], ro, haut=(0, 1, 0), n=10), sphere((0, -.02, 0), .11, ro, s=24)], "aiguille")
    b = Toi()
    c = Camera(31)
    K = 1.32

    def image(t):
        nt.default_value = t * .9
        u = .10 + .90 * (LI(t, 0, mieux + .25) ** 1.15) + (.0 if t < mieux + .25 else .012 * math.sin((t - mieux) * 40) * math.exp(-8 * (t - mieux - .25)))
        u = u + .004 * math.sin(t * 50)
        a = 2 * np.pi * u
        ai.matrix_world = Matrix.Translation((0, -.20, Z)) @ Matrix.Rotation(a, 4, "Y")
        bt = V(1.08 * math.sin(a), -.42, Z + 1.08 * math.cos(a))
        w = math.cos(a - .35)
        tr = MIX(0, 24, 1) * math.sin(a) * .9
        R = rot(0, -tr, 180 + 10)
        h = np.array(R) @ V(0, .06, .58 * K)
        M = agite(((-.10, .08, .60), (.10, .08, .60), (-.12, .0, -.30), (.12, .06, -.28)), t, 2.2, .04)
        M = ((-.08, .06, .62), (.08, .06, .62), M[2], M[3])
        b.pose(bt - h, R, K, M, tete=(-10, 0, 12 * math.sin(t * 3)), bouche=.7, yeux=1.35, regard=(0, .6), sourcil=.9)
        q = np.linspace(0, min(1, u), na) * 2 * np.pi
        bouge(pr, np.concatenate([np.stack([0 * q, np.full(na, -.09), Z + 0 * q], 1), np.stack([1.18 * np.sin(q), np.full(na, -.09), Z + 1.18 * np.cos(q)], 1)]), op=np.full(na * 2, .55))
        pu = SS(t, mot - .1, mot + .2)
        cam_(c, t, (0, (.8, -7.2, 1.2), (.0, 0, .78), 31), (d, (-.6, -6.5, .9), (.0, 0, .78), 31), tremble=.25 + .4 * pu)
        return dict(haut=(0, -.2, Z + 2.2), toi=tuple(bt))
    return image


def ciel_fin(t0=0):
    rendu(.25)
    nt = neon((.22, .0, .16), (.05, .0, .07), (1.0, .22, .02), .06, .14, 1.5, (1, .80, .75), .7)
    soleil((.45, .9, -.4), 4.3, (1, .95, .9), .05)
    soleil((-.4, -.8, .15), 3.2, (1, .45, .25), .2)
    return nt


# ------------------------------------------------------------------ 17 : au moins, tu as échappé aux spaghettis ? Non.
def echappe(d, spa=.92, non=1.58):
    nt = ciel_fin()
    b = Toi()
    pl = plat_pates()
    fo = fourchette()
    va_ = Traits(40, (3.4, 2.2, 5), (0, 3.4, 0), .6, (1, .8, .6), 1.1, g=8)
    c = Camera(31)
    K = 1.65

    def image(t):
        nt.default_value = t * .8
        v, x = SS(t, spa - .3, spa), SS(t, non - .05, non + .12)
        p = V(-.45, 0, .05 + .03 * math.sin(t * 3) + .10 * math.sin(np.pi * LI(t, non, non + .25)))
        G = mele(OUF, ((-.36, .14, .10), (.34, .30, .34 + .03 * math.sin(t * 9)), (-.09, .06, -.31), (.09, .03, -.32)), v)
        G = mele(G, PAN, x)
        e = SS(t, non + .45, d) * .5                                            # ses jambes commencent à filer
        R = rot(0, 4 * math.sin(t * 2), 180 + 6)
        H = [b.hanche(b.W_(p, R, K), i) for i in (0, 1)]
        J = None
        if e > 0:
            J = [(vers(H[i], H[i] + V((-.10, .12)[i], .1, -.50 - 1.0 * e), .02 + .10 * e, 2.5, -t * 16 + 2 * i, 60, (0, 0, -1), .3), (1, 1 - .5 * e, 1 - .6 * e, 1 - .5 * e), (0, e, 1.5 * e, 1.5 * e)) for i in (0, 1)]
        b.pose(p, R, K, G, jambes=J, tete=(-8 * (1 - v) + 6 * x, 8 * (1 - v), -26 * v * (1 - x)), bouche=.35 + .2 * abs(math.sin(t * 12)) * (1 - x) + .55 * x, yeux=(.75 + .35 * v) * (1 - x) + 1.5 * x, regard=(-.7 * v * (1 - x), .3 - .5 * v + .9 * x), sourcil=-.1 + .2 * v + .9 * x)
        q = V(.98 + .03 * math.sin(t * 2) + .10 * v, .25, -.05 + .05 * math.sin(t * 2.4))
        pl.matrix_world = mat4(q, rot(24, 7 * math.sin(t * 1.7), t * 25), .62)
        ar = BACK(LI(t, non - .12, non + .28))                                   # la fourchette géante
        fo.matrix_world = mat4((-.38 + .02 * math.sin(t * 11) * x, .75, 4.6 - 3.05 * ar), rot(0, 4, 0), 1.45)
        va_.pose(t, 2)
        cam_(c, t, (0, (.35, -5.6, .55), (.10, 0, .42), 31), (non - .1, (.2, -4.7, .45), (.08, 0, .45), 31), (non + .2, (.1, -5.4, .25), (.04, 0, .58), 31), (d, (.0, -5.0, .15), (.0, 0, .55), 31), tremble=.1 + .5 * x)
        return dict(plat=tuple(q + V(0, 0, .6)), toi=tuple(p + V(0, 0, .9)))
    return image


# ------------------------------------------------------------------ 18 : pour le dernier dixième de seconde
def dixieme(d, der=.38, mot=.72):
    nt = ciel_fin()
    b = Toi()
    fo = fourchette()
    gt = Points("sauce", 46, uni("goutte", (.80, .04, .01), .2, Coat_Weight=.6))
    r = np.random.default_rng(6)
    dv = r.normal(0, 1, (46, 3)) * [1.5, .5, 1.0] + [0, -.3, 1.2]
    br = sphere((0, 0, 0), .16, uni("boul", (.30, .08, .02), .5), s=28)
    tr = Traits(60, (3.4, 2.2, 5), (0, 3.6, 0), 1.0, (1, .8, .6), 1.5, g=9)
    c = Camera(31)
    K = 1.35
    F0 = V(.0, .35, -.62)

    def image(t):
        nt.default_value = t * 1.5
        e = BACK(LI(t, mot - .28, mot + .22)) if t < mot + .22 else 1.0
        e0 = .22 * SS(t, 0, .3)
        e = max(e0, e)
        tour_ = 2.6 * max(0, t - mot + .15) + .6 * t
        p = V(-.45 * (1 - e) - .02, MIX(0, -.10, e), .05 + 1.05 * e + .03 * math.sin(t * 6))
        R = rot(-4, 10 * math.sin(t * 5) * (.4 + .6 * e), 180 + 6 + 16 * math.sin(t * 3) * e)
        eh = (1 - .16 * e, 1 + .22 * e)
        fo.matrix_world = mat4(F0 + V(0, 0, -.10 * e), rot(0, 4 * (1 - e), 0) @ rot(0, 0, math.degrees(tour_) * .0), 1.45)
        H = [b.hanche(b.W_(p, R, K, eh), i) for i in (0, 1)]
        J = []
        n = 190
        u = np.linspace(0, 1, n)
        for i in (0, 1):                                                        # les jambes s'enroulent autour de la fourchette
            a = -2.0 + 6.283 * (4.6 * e) * u + i * 3.14 + tour_
            z = F0[2] + 1.30 - 1.15 * u + .10 * np.sin(u * 37 + i * 2)
            rr = (.44 + .26 * np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ** .8 + .04 * np.sin(u * 23 + i)) * (.9 + .1 * e)
            sp = F0 + V(0, 0, -F0[2]) * 0 + np.stack([rr * np.cos(a), rr * .62 * np.sin(a), z - F0[2]], 1)
            dr = H[i] + np.stack([(-.10, .12)[i] * u + .04 * np.sin(u * 15 - t * 15), .1 * u, -(.5 + .6 * e) * u], 1)
            k = np.clip(u * 9, 0, 1)[:, None] * np.clip((e - .25) / .5, 0, 1)
            C = dr * (1 - k) + sp * k
            J.append((C, (1, MIX(.9, .60, e), .58 if e > .5 else .8, .55 if e > .5 else .8), (0, min(1, 1.5 * e), min(1, 1.5 * e), min(1, 1.5 * e))))
        Ep = [b.epaule(b.W_(p, R, K, eh), i) for i in (0, 1)]
        B_ = None
        if e > .3:
            B_ = [(vers(Ep[i], Ep[i] + V((.62, -.62)[i] * (1 + .5 * e), -.1, .55 + .15 * math.sin(t * 9 + i)), .10 * e, 1.5, t * 9 + i * 2, 50, ((1, -1)[i], 0, .2), .3), (1, .7, .6, .7), (0, .8 * e, e, e)) for i in (0, 1)]
        b.pose(p, R, K, agite(PAN, t, 2.4, .05), jambes=J, bras=B_, etire=eh, tete=(0, 10 * math.sin(t * 5), 0), bouche=.55 + .4 * math.exp(-3 * max(0, t - mot)), yeux=1.4 - .25 * SS(t, 1.3, 1.6), regard=(.5 * math.sin(t * 4), -.5 + .5 * SS(t, 1.2, 1.4)), sourcil=.8)
        s = max(0, t - mot + .1)
        gt.pose(V(0, -.2, .3) + dv * s - np.array([0, 0, 1.6]) * s ** 2, (.02 + .035 * r.random(46) * 0 + .02 * np.abs(dv[:, 0])) * (s > 0) * (1 - LI(s, .9, 1.5)))
        br.location = (-.75 + .5 * s, -.3, -.25 + 1.0 * s - .5 * s ** 2) if s > 0 else (0, 0, -50)
        tr.pose(t, 3)
        cam_(c, t, (0, (.0, -5.0, .15), (.0, 0, .55), 31), (mot + .1, (.15, -5.6, .5), (.0, 0, .58), 31), (d, (-.25, -4.6, .6), (.0, 0, .66), 31), tremble=.3 + .9 * math.exp(-5 * abs(t - mot)))
        return dict(toi=tuple(p))
    return image


SCENES = dict(spaghetti=spaghetti, minuscule=minuscule, pieds=pieds, nouille=nouille, vise=vise, geant=geant, bord=bord, pareil=pareil, hublot=hublot, doute=doute, lumiere=lumiere, demitour=demitour, tombe=tombe, futur=futur, demain=demain, minute=minute, echappe=echappe, dixieme=dixieme)
