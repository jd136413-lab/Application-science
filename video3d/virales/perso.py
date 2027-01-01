"""Le bonhomme des vidéos au nouveau format : jouet articulé (grosse tête, corps rond), 1 unité de haut, bassin à l'origine.
Repère du corps : x = sa droite, y = devant lui, z = le haut. On donne la place des mains et des pieds, coudes et genoux suivent."""
from base import *
from mathutils import Matrix

V = lambda *a: np.array(a, float)
ROUGE_COL = (.90, .03, .015)
CUISSE, TIBIA, BRAS, AVANT = .165, .165, .14, .135
# mains (gauche, droite) puis pieds (gauche, droite)
POSES = dict(
    debout=((-.21, .02, .02), (.21, .02, .02), (-.075, 0, -.33), (.075, 0, -.33)),
    chute=((-.36, .06, .42), (.36, .06, .42), (-.20, -.10, -.27), (.20, -.02, -.29)),
    etoile=((-.40, .02, .30), (.40, .02, .30), (-.20, .02, -.28), (.20, .02, -.28)),
    plonge=((-.09, .02, .55), (.09, .02, .55), (-.05, -.02, -.33), (.05, -.02, -.33)),
    boule=((-.13, .22, .02), (.13, .22, .02), (-.07, .20, -.08), (.07, .20, -.08)),
    assis=((-.17, .16, .00), (.17, .16, .00), (-.09, .32, -.05), (.09, .32, -.05)),
    victoire=((-.24, .03, .52), (.24, .03, .52), (-.12, .03, -.31), (.12, -.03, -.31)),
    joues=((-.14, .17, .38), (.14, .17, .38), (-.08, 0, -.33), (.08, 0, -.33)),
    mou=((-.24, .12, .12), (.24, .12, .12), (-.10, .10, -.28), (.10, .06, -.30)),
    pousse=((-.10, .30, .30), (.10, .30, .30), (-.09, -.12, -.31), (.09, .08, -.32)),
    court1=((-.18, .20, .16), (.18, -.16, .10), (-.07, -.20, -.24), (.07, .16, -.29)),
    court2=((-.18, -.16, .10), (.18, .20, .16), (-.07, .16, -.29), (.07, -.20, -.24)),
)


def mele(a, b, k):
    a, b = (POSES[q] if isinstance(q, str) else q for q in (a, b))
    return tuple(MIX(V(*x), V(*y), k) for x, y in zip(a, b))


def agite(pose, t, f=2.2, a=.07):
    """Bras et jambes qui battent l'air."""
    P = [V(*x) for x in (POSES[pose] if isinstance(pose, str) else pose)]
    for i, p in enumerate(P):
        w = t * f * 6.283 + i * 1.9
        p += a * V(.6 * math.cos(w), math.sin(w), .9 * math.sin(w * 1.1 + 1))
    return tuple(P)


def rot(x=0.0, y=0.0, z=0.0):
    """Rotation du corps en degrés : tangage (x), roulis (y), lacet (z)."""
    r = math.radians
    return Matrix.Rotation(r(z), 3, "Z") @ Matrix.Rotation(r(x), 3, "X") @ Matrix.Rotation(r(y), 3, "Y")


def _coude(a, b, l1, l2, vers):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    n = np.linalg.norm(d) + 1e-9
    L = min(n, (l1 + l2) * .995)
    u = d / n
    b = a + u * L
    x = (l1 ** 2 - l2 ** 2 + L ** 2) / (2 * L)
    h = math.sqrt(max(0, l1 ** 2 - x ** 2))
    v = np.asarray(vers, float) - u * np.dot(vers, u)
    v /= np.linalg.norm(v) + 1e-9
    return a + u * x + v * h, b


def _calotte(r, ouv, mat, nom, haut=.0, n=28, larg=1.0):
    """Morceau de sphère tourné vers +y (visière) : ouverture en degrés, plus large que haute."""
    a, k = np.linspace(0, 2 * np.pi, 48, endpoint=False), np.linspace(0, 1, n)
    A, K = np.meshgrid(a, k)
    c = (np.abs(np.cos(A)) ** 3.2 + np.abs(np.sin(A)) ** 3.2) ** (-1 / 3.2)          # rectangle arrondi
    th = np.radians(ouv) * K
    X, Z = np.sin(th * larg * c) * np.cos(A), np.sin(th * c * .78) * np.sin(A) + haut * K * 0
    Y = np.sqrt(np.clip(1 - X ** 2 - Z ** 2, 0, 1))
    f = [(i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j) for i in range(n - 1) for j in range(48)]
    return maillage(nom, r * np.stack([X, Y, Z], -1).reshape(-1, 3), f, mat)


class Bonhomme:
    """style : 'aventurier' (visage, lunettes), 'astronaute' (casque à visière miroir), 'technicien' (visage, blouse, charlotte)."""

    def __init__(self, nom="b", habit=(1.0, .23, .02), style="aventurier", peau=(.80, .47, .30), sombre=(.03, .035, .05), cheveux=(.07, .03, .015), rug=.45, metal=0.0):
        N = lambda s: f"{nom}_{s}"
        self.racine = lier(bpy.data.objects.new(nom, None))
        mh = uni(N("habit"), habit, rug, metal, Coat_Weight=.15)
        md = uni(N("sombre"), sombre, .4)
        mp = uni(N("peau"), peau, .5, Subsurface_Weight=.15, Subsurface_Radius=(.03, .012, .006))
        mc = uni(N("clair"), tuple(min(1, c * .4 + .55) for c in habit), .4)
        self.mats, self.L = dict(habit=mh, peau=mp, sombre=md), {}
        L = self.L

        def met(k, o, p=None):
            o.parent = self.racine
            if p is not None:
                o.location = p
            L[k] = o
            return o
        z = (0, 1, 0)
        tore = lambda R_, r_, z_, mat: tube(np.stack([R_ * np.cos(np.linspace(0, 6.2832, 41)), .96 * R_ * np.sin(np.linspace(0, 6.2832, 41)), np.full(41, z_)], 1), r_, mat, cotes=14)
        met("torse", fuseau([(0, 0, -.045), (0, 0, .06), (0, .0, .18), (0, 0, .285)], [.115, .135, .140, .095], [.095, .115, .115, .080], mh, haut=z))
        met("ceinture", fuseau([(0, 0, .012), (0, 0, .042)], [.139, .140], [.119, .120], md, haut=z, n=4))
        for c, s in (("g", -1), ("d", 1)):
            met("bras" + c, fuseau([(0, 0, 0), (0, 0, BRAS)], [.050, .044], [.050, .044], mh, haut=z))
            met("avant" + c, fuseau([(0, 0, 0), (0, 0, AVANT)], [.044, .040], [.044, .040], mh, haut=z))
            met("poignet" + c, fuseau([(0, 0, AVANT - .025), (0, 0, AVANT)], [.046, .046], [.046, .046], mc, haut=z, n=4))
            met("main" + c, sphere((0, 0, 0), .050, md if style in ("astronaute", "scaphandre") else mp, s=20))
            met("cuisse" + c, fuseau([(0, 0, 0), (0, 0, CUISSE)], [.066, .056], [.066, .056], mh, haut=z))
            met("tibia" + c, fuseau([(0, 0, 0), (0, 0, TIBIA)], [.056, .052], [.056, .052], mh, haut=z))
            met("botte" + c, fuseau([(0, -.035, .0), (0, .03, .0), (0, .085, -.008)], [.052, .056, .046], [.046, .050, .036], md, haut=(0, 0, 1)))
        self.tete = lier(bpy.data.objects.new(N("tete"), None))
        self.tete.parent = self.racine

        def surtete(k, o, p=(0, 0, 0), ech=None):
            o.parent = self.tete
            o.location = p
            if ech:
                o.scale = ech
            L[k] = o
            return o
        self.style = style
        H = .15
        if style != "astronaute":
            surtete("crane", sphere((0, 0, 0), H, mp, s=48), (0, 0, H), (1, .97, 1.02))
            mb = uni(N("blanc"), (.95, .95, .95), .15)
            mn = uni(N("noir"), (.01, .008, .008), .1)
            for c, s in (("g", -1), ("d", 1)):
                surtete("oeil" + c, sphere((0, 0, 0), .043, mb, s=28), (s * .055, H * .80, H * 1.12), (1, .55, 1.12))
                surtete("pupille" + c, sphere((0, 0, 0), .021, mn, s=20), (s * .052, H * .80 + .0215, H * 1.12), (1, .45, 1))
                surtete("sourcil" + c, fuseau([(-.032, 0, 0), (0, .004, .008), (.032, 0, 0)], [.008, .010, .008], [.008, .010, .008], uni(N("poil"), cheveux, .7)), (s * .056, H * .93, H * 1.52))
                surtete("oreille" + c, sphere((0, 0, 0), .032, mp, s=16), (s * H * .98, 0, H), (.5, .8, 1))
            surtete("nez", sphere((0, 0, 0), .020, mp, s=16), (0, H * 1.0, H * .88))
            surtete("bouche", sphere((0, 0, 0), .034, uni(N("bouche"), (.16, .012, .015), .5), s=24), (0, H * .86, H * .50), (1, .35, .5))
            mq = uni(N("cheveux"), cheveux, .75)
            if style in ("aventurier", "scaphandre"):
                r = np.random.default_rng(3)
                for i in range(26):                                                      # mèches
                    a, b = r.uniform(0, 6.283), r.uniform(.05, .95)
                    d = V(math.sin(b * 1.25) * math.cos(a), math.sin(b * 1.25) * math.sin(a) * .9 - .22, math.cos(b * 1.25))
                    d /= np.linalg.norm(d)
                    surtete(f"meche{i}", sphere((0, 0, 0), .052, mq, s=14), tuple(d * H * .93 + V(0, 0, H)), (1, 1, .8))
            if style == "aventurier":
                surtete("lunettes", fuseau([(-.14, .02, .245), (-.08, .115, .255), (0, .145, .26), (.08, .115, .255), (.14, .02, .245)], .017, .017, md))
                for c, s in (("g", -1), ("d", 1)):
                    surtete("verre" + c, sphere((0, 0, 0), .044, uni(N("verre"), (.05, .55, .75), .05, .6), s=24), (s * .052, .135, .262), (1, .45, .85))
            if style == "technicien":
                surtete("charlotte", sphere((0, 0, 0), H * 1.07, uni(N("charlotte"), (.75, .88, .92), .8), s=32), (0, -.022, H * 1.28), (1, .98, .80))
        self.casque = []
        if style == "scaphandre":                                             # bulle de verre : on voit le visage
            g = Mat(N("bulle"))
            f = g.n("LayerWeight", .35, sortie=1)
            g.fin(g.n("MixShader", g.math("ADD", .05, g.math("MULTIPLY", g.math("POWER", f, 2.0), .75)), g.n("BsdfTransparent"), g.n("BsdfGlossy", (.85, .95, 1.0), .03)))
            surtete("bulle", sphere((0, 0, 0), .215, g.m, s=56), (0, 0, H + .012))
            met("col", tore(.125, .026, .300, uni(N("collier"), ROUGE_COL, .3)))
            met("sac", boite((0, 0, 0), (.24, .12, .30), mc, biseau=.03), (0, -.16, .16))
            met("panneau", boite((0, 0, 0), (.13, .035, .085), md, biseau=.012), (0, .112, .185))
        elif style != "technicien":
            mk = uni(N("coque"), habit if style == "astronaute" else (.75, .78, .82), .25, .0 if style == "astronaute" else .95, Coat_Weight=.5)
            mv = uni(N("visiere"), (.95, .50, .10), .06, 1.0)
            a = surtete("coque", sphere((0, 0, 0), .185, mk, s=56), (0, 0, H + .005))
            b = surtete("visiere", _calotte(.189, 50, mv, N("vis")), (0, 0, H + .008))
            c = surtete("cadre", tube([(math.cos(q) * .150 * (abs(math.cos(q)) ** 3.2 + abs(math.sin(q)) ** 3.2) ** (-1 / 3.2), 0, math.sin(q) * .118 * (abs(math.cos(q)) ** 3.2 + abs(math.sin(q)) ** 3.2) ** (-1 / 3.2)) for q in np.linspace(0, 6.2832, 49)], .009, md), (0, 0, H + .008))
            co = np.zeros(len(c.data.vertices) * 3, np.float32)
            c.data.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            co[:, 1] += np.sqrt(np.clip(.189 ** 2 - co[:, 0] ** 2 - co[:, 2] ** 2, 0, 1))
            bouge(c, co)
            d = met("sac", boite((0, 0, 0), (.22, .11, .27), mc if style == "astronaute" else mk, biseau=.03), (0, -.155, .16))
            e = met("col", tore(.105, .022, .302, md))
            f = met("panneau", boite((0, 0, 0), (.13, .035, .085), md, biseau=.012), (0, .112, .185))
            self.casque = [a, b, c, d, e, f]
            if style == "aventurier":
                self.met_casque(False)

    def met_casque(self, oui):
        for o in self.casque:
            o.hide_render = not oui
        for k, o in self.L.items():                          # sous le casque : pas de tête ni de lunettes qui dépassent
            if o.parent == self.tete and o not in self.casque:
                o.hide_render = oui

    def couleur(self, c, rug=None, metal=None, quoi="habit", emission=None):
        k = next(n for n in self.mats[quoi].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
        k["Base Color"].default_value = (*c, 1)
        if rug is not None:
            k["Roughness"].default_value = rug
        if metal is not None:
            k["Metallic"].default_value = metal
        if emission is not None:
            k["Emission Color"].default_value, k["Emission Strength"].default_value = (*emission[0], 1), emission[1]

    def cache(self, oui=True):
        for o in list(self.L.values()):
            if o not in self.casque or oui:
                o.hide_render = oui

    def pose(self, p, R=None, k=1.0, membres="debout", tete=(0, 0, 0), bouche=.2, yeux=1.0, regard=(0, 0), ecrase=(1, 1, 1), sourcil=0.0, gonfle=0.0):
        """k = hauteur ; tete = (penche en avant, sur le côté, tourne) en degrés ; bouche 0..1 ; regard −1..1."""
        M = (R or rot()).to_4x4()
        self.racine.matrix_world = Matrix.Translation(Vector(p)) @ M @ Matrix.Diagonal((k * ecrase[0], k * ecrase[1], k * ecrase[2], 1))
        G = POSES[membres] if isinstance(membres, str) else membres
        L = self.L

        gm = Matrix.Diagonal((1 + 1.25 * gonfle, 1 + 1.25 * gonfle, 1, 1))

        def os(nom, a, b):
            d = Vector(b) - Vector(a)
            L[nom].matrix_local = Matrix.Translation(Vector(a)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ gm
        L["torse"].scale = L["ceinture"].scale = (1 + 1.15 * gonfle, 1 + 1.3 * gonfle, 1 + .12 * gonfle)
        for i, (c, s) in enumerate((("g", -1), ("d", 1))):
            a = V(s * (.135 + .10 * gonfle), 0, .245)
            co, m = _coude(a, G[i], BRAS, AVANT, (s * .7, -.9, -.6))
            os("bras" + c, a, co), os("avant" + c, co, m), os("poignet" + c, co, m)
            L["main" + c].location = m + (m - co) / AVANT * .035
            a = V(s * (.062 + .05 * gonfle), 0, -.045 - .02 * gonfle)
            ge, f = _coude(a, G[2 + i], CUISSE, TIBIA, (s * .25, 1, .15))
            os("cuisse" + c, a, ge), os("tibia" + c, ge, f)
            u = Vector(f - ge)
            q = Vector((0, 0, -1)).rotation_difference(u)
            L["botte" + c].matrix_local = Matrix.Translation(Vector(f)) @ q.to_matrix().to_4x4()
        self.tete.matrix_local = Matrix.Translation((0, 0, .325)) @ rot(-tete[0], tete[1], tete[2]).to_4x4()
        if self.style != "astronaute":
            H = .15
            for c, s in (("g", -1), ("d", 1)):
                L["oeil" + c].scale = (1 * (.85 + .15 * yeux), .55, 1.12 * yeux)
                L["pupille" + c].scale = (1, .45, min(1, yeux * 1.3))
                L["pupille" + c].location = (s * .052 + .016 * regard[0], H * .80 + .0215 - .004 * abs(regard[0]), H * 1.12 + .018 * regard[1])
                L["sourcil" + c].location = (s * .056, H * .93, H * (1.44 + .20 * max(0, yeux - .8) + .1 * sourcil))
                L["sourcil" + c].rotation_euler = (0, s * .35 * sourcil, 0)
            L["bouche"].scale = (1 - .25 * bouche, .35, .12 + 1.15 * bouche)
