"""Tu tombes dans un trou noir, avec ta bouée canard. Jouets, pas à l'échelle. La lumière courbée autour du trou est vraiment calculée
(rayons lumineux dans l'espace de Schwarzschild), le reste est dessiné. Petit trou noir : or sur bleu nuit ; géant : rose et or sur violet ; dedans : néons."""
from decor import *
import terre as T
from arret import Copies, fusion, brut, maille_libre, famille, halo, mat4, lit_co
from jupiter import vif

ORDRE = dict(spaghetti=1, minuscule=2, pieds=3, nouille=4, vise=5, geant=(5, 2.2), bord=6, pareil=7, hublot=8, doute=9, lumiere=10, demitour=11, tombe=(11, 2.35), futur=12, demain=13, minute=14, echappe=15, dixieme=(16, 1.25))

TURQ, PATE, CANARI = (.0, .50, .56), (1.0, .66, .20), (1.0, .68, .0)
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

    def __init__(self, c=PETIT["c"], haut=PETIT["haut"], bas=PETIT["bas"], voile=PETIT["voile"], inc=12, r0=5.2, r1=19.0, force=3.6, amb=(.45, .55, .85), famb=.55, etoiles=1.0, n=1400, teinte=None):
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
        co = m.melange(M("MULTIPLY", m.plage(b[3], .35, .65), dans), co, (.0, .0, .004))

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
    t.links.new(a.outputs["Fac"], x.inputs[0])
    t.links.new(x.outputs[2], k.inputs["Base Color"])


HAUT = ((-.36, .10, .42), (.36, .10, .42), (-.20, -.10, -.27), (.20, -.02, -.29))
PAN = ((-.38, .12, .46), (.38, .12, .46), (-.17, .10, -.24), (.19, .06, -.28))
CALME = ((-.36, .14, .10), (.36, .14, .10), (-.09, .06, -.31), (.09, .03, -.32))
HEIN = ((-.36, .14, .10), (.16, .12, .58), (-.09, .06, -.31), (.09, .03, -.32))
NEZ = ((-.06, .30, .40), (.36, .10, .46), (-.08, .18, -.16), (.08, .18, -.16))
OUF = ((-.36, .14, .10), (.10, .24, .56), (-.09, .06, -.31), (.09, .03, -.32))


class Toi:
    """Le bonhomme au casque bulle et sa bouée canard, en un seul maillage que l'on peut étirer comme une pâte."""

    def __init__(self, nom="toi", habit=TURQ, bouee=CANARI, cheveux=(.10, .04, .015), peau=(.80, .47, .30), verre_=True):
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
    soleil(cle, fc, (1, .95, .90), .05)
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


# ------------------------------------------------------------------ 1 : il te transforme en spaghetti
def spaghetti(d, mot=1.98):
    ambiance_tn(.20, (.5, .9, -.45), 3.6, (-.15, -.9, .25), (1, .50, .12), 4.0)
    w = TN(**PETIT)
    b = Toi()
    po = Poussiere(90, (0, 16, 2.0), (2.0, 11), .030)
    c = Camera(30)
    F_ = V(-.1, 15.0, 2.6)                                                      # le trou, au loin derrière lui
    K = 1.5

    def image(t):
        e = SS(t, -.5, 1.0) * .30 + .70 * BACK(LI(t, mot - .32, mot + .25)) if t < mot + .25 else 1.0
        av = .5 * t
        p = V(.05 + .05 * math.sin(t * 3), .25 * SS(t, 0, d), -.28 + .05 * math.sin(t * 4))
        R = rot(-24 + 5 * math.sin(t * 5), 9 * math.sin(t * 3.1) - 8, 180 + 14)
        W = b.pose(p, R, K)
        H = [b.hanche(W, i) for i in (0, 1)]
        J = []
        for i in (0, 1):
            s = (-1, 1)[i]
            loin = MIX(V(.25 * s - .1, 2.2, -.35), V(.10 * s, 13.0, 2.35), e)
            J.append((vers(H[i], loin, MIX(.10, .62, e), 2.2, t * 7 + i * 2.2, 90, (-.3 * s, -.25, -1), MIX(.35, .20, e)), (1, MIX(.9, .55, e), MIX(.85, .40, e), MIX(.8, .36, e)), (0, .2 + .8 * e, .3 + .7 * e, .3 + .7 * e)))
        b.pose(p, R, K, agite(PAN, t, 2.6, .06), jambes=J, tete=(-14, 6 * math.sin(t * 6), 0), bouche=.75 + .25 * SS(t, mot - .3, mot), yeux=1.25 + .2 * SS(t, mot - .3, mot), regard=(.3 * math.sin(t * 2), -.4 + .5 * SS(t, .8, 1.1)), sourcil=.9)
        po.pose(t, .5)
        w.regle(F_ - V(0, -5, .6), 1.30 + .10 * t + .22 * SS(t, mot - .3, mot + .3), t * 1.3, .22)
        cam_(c, t, (0, (.0, -4.15, .30), (0, 1, .42), 30), (d, (.25, -3.75, .15), (0, 1, .42), 30), roulis=.03 * math.sin(t * 2), tremble=.25 + .6 * SS(t, mot - .3, mot))
        return dict(toi=tuple(p + V(0, 0, .7)), trou=tuple(F_))
    return image


SCENES = dict(spaghetti=spaghetti)
