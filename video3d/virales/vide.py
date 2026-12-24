"""14 secondes dans le vide (chambre de la NASA, 1966) : un caisson d'acier coupé en deux, un ingénieur en combinaison (personnage inventé,
aucune ressemblance voulue), le tuyau qui lâche, puis ce que le vide fait vraiment au corps."""
from base import *
from base import image as texture
from perso import *
from terre import revolution, joint, couche, Filets, etoiles4, fleche

COUPES = dict(accroche=(0, 3.47), chambre=(3.47, 9.02), tuyau=(9.02, 12.37), explose=(12.37, 15.96), gele=(15.96, 20.13), pression=(20.13, 25.27),
              everest=(25.27, 27.85), bout=(27.85, 30.22), langue=(30.22, 33.07), sang=(33.07, 36.33), poumons=(36.33, 41.6), tombe=(41.6, 43.65),
              vannes=(43.65, 48.86), oreille=(48.86, 51.15), midi=(51.15, 52.6), souvenir=(52.6, 56.06), boucle=(56.06, 59.0))
K = 2.6                                                                       # taille du bonhomme
PIED = .392 * K                                                               # hauteur du bassin quand il est debout
RC, HC = 3.7, 8.2                                                             # rayon et hauteur du caisson
BLANC, ROUGE, BLEU = (.86, .87, .90), (.90, .03, .015), (.02, .30, .85)


def ambiance(haut=(.10, .16, .30), bas=(.02, .035, .08), amb=(.50, .60, .78), force=.8, expo=.72):
    bpy.context.scene.view_settings.look = "AgX - Punchy"
    bpy.context.scene.view_settings.exposure = expo
    m = Mat("salle", monde=True)
    z = m.n("SeparateXYZ", m.n("TexCoord", sortie=0), sortie=2)
    a = m.n("Background", m.rampe(m.plage(z, -.7, .8, lisse=False), (0, bas), (1, haut)), 1.0)
    m.t.links.new(m.n("MixShader", m.n("LightPath", sortie=0), m.n("Background", amb, force), a), m.sortie.inputs[0])


def mat_acier(coul=(.035, .27, .33), rug=.45):
    m = Mat("acier")
    p = m.n("NewGeometry", sortie=0)
    b = m.bruit(m.n("VectorMath", p, (1, 1, .25), props={"operation": "MULTIPLY"}), 2.2, 5, .6)
    c = m.melange(m.plage(b, .35, .7), coul, tuple(x * .72 for x in coul))
    return m.fin(m.principe(c, rug, .12, normale=m.n("Bump", Strength=.12, Distance=.05, Height=b, sortie=0)))


def caisson(h=HC, techniciens=True, alarme=True):
    """Le caisson coupé : la moitié avant est ôtée."""
    ac, ro, lu = mat_acier(), uni("tranche", (1.0, .22, .005), .4), uni("neon", (.80, .95, 1.0), emission=3.2)
    a = np.linspace(0, np.pi, 90)
    prof = [(0.001, 0), (RC, 0), (RC, h)] + [(RC * math.cos(q), h + 1.5 * math.sin(q)) for q in np.linspace(.1, np.pi / 2, 12)]
    P = np.array(prof)
    co = np.stack([P[:, :1] * np.cos(a), P[:, :1] * np.sin(a), P[:, 1:] * np.ones((1, 90))], -1).reshape(-1, 3)
    maillage("coque", co, grille(90, len(P)), ac)
    # tranche orange : on voit l'épaisseur de l'acier
    t = [(-RC - .02, 0, 0), (-RC - .02, 0, h)] + [(-RC * math.cos(q), 0, h + 1.5 * math.sin(q)) for q in np.linspace(.08, np.pi - .08, 40)] + [(RC + .02, 0, h), (RC + .02, 0, 0)]
    T = np.array(t)
    pr = T.copy()
    pr[:, 0] *= 1.10
    pr[:, 2] = np.where(T[:, 2] > h, h + (T[:, 2] - h) * 1.26, T[:, 2])
    n = len(T)
    co = np.concatenate([T, pr, pr + (0, .5, 0), T + (0, .5, 0)])
    maillage("tranche", co, [(i + n * k, i + 1 + n * k, i + 1 + n * ((k + 1) % 4), i + n * ((k + 1) % 4)) for i in range(n - 1) for k in range(4)], ro, lisse=False)
    # cerclages, rivets, néons, hublot
    cer = uni("cerclage", (.012, .12, .16), .4, .2)
    for z in (1.6, 3.9, 6.2, h):
        b = np.linspace(.02, np.pi - .02, 60)
        tube(np.stack([(RC - .04) * np.cos(b), (RC - .04) * np.sin(b), 0 * b + z], 1), .10, cer)
    rv = couche(sphere((0, 0, 0), 1, uni("rivet", (.55, .60, .62), .3, .9), s=10))
    R_ = [((RC - .05) * math.cos(b), (RC - .05) * math.sin(b), z + d) for z in (1.6, 3.9, 6.2) for d in (-.24, .24) for b in np.linspace(.06, np.pi - .06, 34)]
    semis("rivets", rv, np.array(R_), .045)
    for b in (.55, np.pi - .55):
        tube([((RC - .16) * math.cos(b), (RC - .16) * math.sin(b), z) for z in (2.0, 3.0, 4.6, 5.8)], .075, lu)
    revolution([(0, .0), (RC, .0)], uni("sol", (.03, .15, .20), .5), cotes=60).location = (0, 0, .012)
    for r in (1.0, 2.0, 3.0):
        b = np.linspace(0, 2 * np.pi, 60)
        tube(np.stack([r * np.cos(b), r * np.sin(b), 0 * b + .02], 1), .02, cer, cotes=6)
    # hublot au fond
    e = revolution([(.80, -.12), (1.02, -.12), (1.02, .14), (.80, .14), (.80, -.12)], uni("bride", (.62, .66, .68), .28, .9), cotes=48)
    e.rotation_euler, e.location = (math.pi / 2, 0, 0), (0, RC - .12, 5.05)
    v = revolution([(0, 0), (.82, 0)], uni("vitre", (.10, .50, 1.0), emission=.8), cotes=48)
    v.rotation_euler, v.location = (math.pi / 2, 0, 0), (0, RC - .16, 5.05)
    # prise d'air au mur, à gauche
    s = revolution([(0, .0), (.26, 0), (.26, .28), (.17, .34), (.17, .5), (0, .5)], uni("prise", ROUGE, .35), cotes=28)
    s.rotation_euler, s.location = (0, math.pi / 2, .35), (-RC + .12, .9, 3.0)
    # la salle autour
    boite((0, 4, -.55), (40, 30, 1.0), uni("sol2", (.03, .075, .28), .35))
    boite((0, 9.5, 8), (40, .4, 20), uni("mur2", (.03, .08, .28), .8))
    L = {}
    if techniciens:
        for i, (x, y, lac) in enumerate(((-5.55, .6, -70), (5.55, .5, 70), (5.9, 2.4, 95))):
            q = Bonhomme(f"tech{i}", (.72, .86, .92), "technicien", peau=((.80, .47, .30), (.42, .22, .12), (.86, .56, .40))[i])
            L[i] = (q, x, y, lac)
        for x in (-5.0, 5.0):
            p = boite((x, .15, .8), (1.1, .7, 1.6), uni("pupitre", (.55, .60, .66), .4), biseau=.06)
            for j in range(6):
                sphere((x - .35 + .14 * j, -.22, 1.35), .045, uni(f"bt{j}{x}", ((1, .1, .05), (.1, .9, .3), (1, .7, .05))[j % 3], emission=2.0), s=12)
    al = None
    if alarme:
        al = sphere((0, .7, h + .55), .26, uni("gyro", (1.0, .03, .01), .3, emission=1.0), s=24)
        L["gyro"] = al
        L["rouge"] = lampe((0, -.5, h - .6), 1, (1.0, .06, .03), .5)
    soleil((.45, .85, -.62), 2.5, (1.0, .95, .88), .15)
    lampe((0, -2.0, h - .3), 380, (.85, .95, 1.0), 1.2)
    return L


def techs(L, t, inquiet=0.0):
    for i in (0, 1, 2):
        if i in L:
            q, x, y, lac = L[i]
            k = agite(mele("pousse", "joues", inquiet if i != 1 else 0), t, 2 + 3 * inquiet, .02 + .03 * inquiet)
            q.pose((x, y, PIED + .10 * inquiet * abs(math.sin(t * 9 + i))), rot(0, 0, lac * 1.0 - (180 if False else 0)), K, k, bouche=.15 + .75 * inquiet, yeux=1 + .2 * inquiet)


def gyro(L, t, k):
    a = k * (.5 + .5 * math.sin(t * 12))
    L["rouge"].data.energy = 900 * a + .001
    n = next(x for x in L["gyro"].data.materials[0].node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    n.inputs["Emission Strength"].default_value = .4 + 7 * a


class Tuyau:
    """Tuyau souple annelé entre des points qui bougent."""

    def __init__(self, r=.115, coul=ROUGE, n=110, cotes=14):
        self.n, self.c, self.r = n, cotes, r
        self.a = np.linspace(0, 2 * np.pi, cotes, endpoint=False)
        f = [(i * cotes + j, i * cotes + (j + 1) % cotes, (i + 1) * cotes + (j + 1) % cotes, (i + 1) * cotes + j) for i in range(n - 1) for j in range(cotes)]
        self.o = maillage("tuyau", np.zeros((n * cotes, 3)), f, uni("tuyau", coul, .35, Coat_Weight=.4))
        ch = uni("embout", (.70, .72, .75), .2, 1.0)
        self.e = revolution([(0, .16), (.10, .16), (.15, .10), (.19, .10), (.19, -.18), (.13, -.24), (0, -.24)], ch, cotes=28)

    def pose(self, pts):
        from scipy.interpolate import CubicSpline
        P = np.asarray(pts, float)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        C = CubicSpline(d / d[-1], P)(np.linspace(0, 1, self.n))
        T = np.gradient(C, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        U = np.cross(T, (.13, .97, .21))
        U /= np.linalg.norm(U, axis=1)[:, None]
        V_ = np.cross(T, U)
        r = self.r * (1 + .13 * np.sin(np.arange(self.n) * 1.9))
        bouge(self.o, (C[:, None] + r[:, None, None] * (np.cos(self.a)[None, :, None] * U[:, None] + np.sin(self.a)[None, :, None] * V_[:, None])).reshape(-1, 3))
        self.e.location = C[-1]
        self.e.rotation_mode = "QUATERNION"
        self.e.rotation_quaternion = Vector(T[-1]).to_track_quat("Z", "Y")
        return C[-1], T[-1]


PRISE = V(-RC + .6, 1.05, 3.0)
def prise_torse(z=PIED, x=0.0, y=0.0):                                        # connecteur sur le ventre du bonhomme, qui regarde vers −y
    return V(x - .17 * K * .55, y - .145 * K, z + .085 * K)


def connecteur(b):
    o = revolution([(0, 0), (.040, 0), (.040, .035), (.030, .045), (.030, .07), (0, .07)], uni("connecteur", ROUGE, .3), cotes=24)
    o.parent = b.racine
    o.rotation_euler, o.location = (-math.pi / 2, 0, 0), (.17 * .55, .085, .085)
    return o


class Gaz:
    """Jet de gaz blanc qui sort d'un point dans une direction."""

    def __init__(self, n=150, coul=(.88, .96, 1.0), dens=.55, g=1):
        self.n = n
        r = np.random.default_rng(g)
        self.k, self.v = r.random((n, 4)), r.normal(0, 1, (n, 3))
        self.p = Points("gaz", n, bouffee("gaz", coul, dens, .6, 2.0))

    def pose(self, p, d, t, force=1.0, long=3.2, large=.32, taille=.16):
        q = (self.k[:, 0] + t * 2.1 * (.7 + .6 * self.k[:, 1])) % 1
        P = V(*p) + V(*d) * (q * long)[:, None] + self.v * (large * q ** .8)[:, None]
        self.p.pose(P, taille * (.35 + 2.4 * q) * (.6 + .6 * self.k[:, 2]), op=force * (1 - q) ** 1.3 * (self.k[:, 3] < force * 1.1))


def scaph(nom="s"):
    b = Bonhomme(nom, BLANC, "scaphandre", rug=.5)
    b.co = connecteur(b)
    return b


FACE = rot(0, 0, 180)


# ------------------------------------------------------------------ scènes dans le caisson
def cam_debut(c, u, t, d):
    """Cadre commun au tout début et à la toute fin (boucle)."""
    c.pose((-1.0 + .5 * u, -6.5 + .7 * u, 2.6), (-.25, 0, 2.05), tremble=.9 * d, t=t, roulis=-.05 + .03 * u)


def fouet(t, n=0.0):
    """Le tuyau détaché qui fouette l'air."""
    a = t * 13
    return [PRISE, PRISE + (.55, -.4, -.35), V(-2.3 + .25 * math.sin(a * .7), -.6, 1.7 + .3 * math.sin(a * .9)), V(-1.75 + .5 * math.sin(a), -1.3, 2.3 + .55 * math.cos(a * .8)), V(-1.45 + .6 * math.sin(a + .9), -1.55, 3.0 + .55 * math.cos(a * .8 + .8))]


def accroche(d):
    """0 → 3,47 s : le tuyau vient de sauter, le gaz s'échappe, l'alarme tourne."""
    ambiance()
    L, b, T, G, G2, c = caisson(), scaph(), Tuyau(), Gaz(170), Gaz(70, g=3), Camera(30)

    def image(t):
        rec = .20 * OUT(LI(t, 0, .25)) + .12 * SS(t, .3, 3.4)
        z = PIED
        k = SS(t, .1, .7)
        b.pose((rec * .6, rec, z), rot(8 * math.exp(-t * 3) + 2 * math.sin(t * 11), 3 * math.sin(t * 9), 180 - 8), K, agite(mele("chute", ((-.30, .22, .36), (.07, .24, .10), (-.12, .06, -.33), (.12, -.08, -.32)), k), t, 3.4, .05),
               tete=(16 * k, 0, 10 * k * (1 - SS(t, 1.7, 2.0))), bouche=.95, yeux=1.3, regard=(.5 * k * (1 - SS(t, 1.7, 2)), -.9 * k * (1 - SS(t, 1.7, 2))), sourcil=1, ecrase=(1.06 - .06 * SS(t, .2, 2.5),) * 2 + (1,))
        e, u = T.pose(fouet(t))
        p = prise_torse(z, rec * .6, rec)
        G.pose(p + (0, -.12, 0), (-.86, -.45, -.22), t + 5, 1.0 - .45 * SS(t, 1.5, 3.4), 2.8, .26, .13)
        G2.pose(e, u, t + 3, .8 - .3 * SS(t, 1.5, 3.4), 1.6, .2, .10)
        techs(L, t, 1.0)
        gyro(L, t + .3, 1)
        cam_debut(c, t / d, t, math.exp(-t * 1.6) + .2)
        return dict(b=(0, 0, z + 1), tete=(rec * .6, rec, z + .9 * K))
    return image


def chambre(d):
    """3,47 → 9,02 s : retour en arrière, tout va bien ; on vide l'air du caisson."""
    ambiance()
    L, b, T, c = caisson(alarme=True), scaph(), Tuyau(), Camera(30)
    r = np.random.default_rng(2)
    n = 210
    k = r.random((n, 4))
    A = Points("air", n, bouffee("air", (.12, .55, 1.0), .5, .7, .9))
    # pompe en bas à droite, tuyau d'aspiration dans le plancher
    noir = uni("pompe", (.95, .55, .02), .35)
    boite((RC + .9, -1.6, .55), (1.3, 1.0, 1.1), noir, biseau=.10)
    vo = revolution([(0, 0), (.42, 0), (.42, .16), (0, .16)], uni("volant", (.12, .13, .15), .4, .6), cotes=12)
    vo.rotation_euler, vo.location = (math.pi / 2, 0, 0), (RC + .9, -2.1, .60)
    tube([(RC + .4, -1.6, .6), (RC - .7, -1.7, .45), (RC - 1.3, -1.2, .30), (RC - 1.5, -.3, .15), (RC - 1.5, .3, .05)], .20, uni("asp", (.15, .16, .18), .5), cotes=18)
    revolution([(.0, .05), (.42, .05), (.52, .0)], uni("bonde", (.03, .03, .035), .5), cotes=28).location = (RC - 1.5, .4, .03)
    B = V(RC - 1.5, .4, .1)

    def image(t):
        z = PIED + .03 * abs(math.sin(t * 3))
        b.pose((0, 0, z), rot(0, 3 * math.sin(t * 1.5), 180 + 16 * math.sin(t * .9)), K, mele("debout", ((-.30, .05, .50), (.20, .10, .10), (-.075, 0, -.33), (.075, 0, -.33)), SS(t, 1.6, 2.1) * (1 - SS(t, 3.4, 3.8))) if t < 4 else mele("debout", "joues", 0),
               tete=(0, 0, 0), bouche=.35, yeux=1.0 if not 1.0 < t < 1.1 else .1)
        T.pose([PRISE, PRISE + (.7, -.6, -.75), V(-1.7, -1.0, 1.0), V(-1.0, -1.0, 1.0), prise_torse(z) + (0, -.20, -.04)])
        q = LI(t, 1.9 + 2.4 * k[:, 3], 1.9 + 2.4 * k[:, 3] + 1.3)
        a = k[:, 0] * np.pi
        P0_ = np.stack([RC * .9 * np.sqrt(k[:, 1]) * np.cos(a) + .1 * np.sin(t * 2 + k[:, 3] * 20), RC * .85 * np.sqrt(k[:, 1]) * np.sin(a), .4 + 8.4 * k[:, 2] + .1 * np.cos(t * 1.7 + k[:, 3] * 30)], 1)
        s = q[:, None] ** 2
        P = P0_ * (1 - s) + B * s + np.stack([np.sin(q * 9) * .6 * (1 - q), 0 * q, 0 * q], 1)
        A.pose(P, (.30 + .24 * k[:, 1]) * (1 - .7 * q), op=.8 * (q < .98))
        vo.rotation_euler = (math.pi / 2, t * 9 * SS(t, 1.7, 2.3), 0)
        techs(L, t, 0)
        gyro(L, t, 0)
        u = SS(t, 0, 2.2)
        c.pose((MIX(8.5, 1.4, u) - .35 * t, -MIX(13.5, 13.6, u) + .75 * t, MIX(6.4, 4.4, u) - .25 * t), (MIX(.6, 0, u), .3, MIX(3.6, 3.7, u) - .30 * t), roulis=.06 * (1 - u))
        return dict(b=(0, 0, z + 1), tete=(0, 0, z + K * .95))
    return image


def tuyau(d):
    """9,02 → 12,37 s : gros plan sur le raccord ; il lâche à 1,55 s (« se détache »)."""
    ambiance()
    L, b, T, G, G2, c = caisson(techniciens=False), scaph(), Tuyau(), Gaz(200, dens=.65), Gaz(90, g=3), Camera(34)

    def image(t):
        m = 1.42
        z = PIED
        j = t - m
        p = prise_torse(z)
        if j < 0:
            w = .035 * math.sin(t * 34) * SS(t, .3, 1.2)
            T.pose([PRISE, PRISE + (.7, -.6, -.75), V(-1.7, -1.1, 1.05), V(-1.0, -1.15, .95 + w), p + (w, -.20 - .05 * SS(t, .8, 1.4), -.04 + w * .5)])
            b.pose((0, 0, z), FACE, K, "debout", bouche=.2)
            G.pose(p, (0, -1, 0), t, .25 * SS(t, .7, 1.4), .8, .12, .05)
            G2.pose(p, (0, -1, 0), t, 0)
        else:
            f = fouet(j + .2)
            g0 = [PRISE, PRISE + (.7, -.6, -.75), V(-1.7, -1.1, 1.05), V(-1.0, -1.15, .95), p + (0, -.25, -.04)]
            u = OUT(LI(j, 0, .22))
            e, dr = T.pose([MIX(a, q, u) for a, q in zip(g0, f)])
            re = .15 * OUT(LI(j, 0, .3))
            b.pose((re * .5, re, z), rot(10 * math.exp(-j * 4), 3 * math.sin(t * 13), 180), K, agite(mele("debout", "chute", SS(j, 0, .2)), t, 3.5, .05), tete=(22, 0, 0), bouche=.95, yeux=1.3, regard=(.3, -.9), sourcil=1,
                   ecrase=(1.12 - .14 * SS(j, .2, 1.8), 1.12 - .14 * SS(j, .2, 1.8), 1))
            G.pose(p + (re * .5, re - .12, 0), (-.86, -.45, -.18), t + 5, 1.0 - .35 * SS(j, .8, 1.9), 3.2, .30, .13)
            G2.pose(e, dr, t + 2, .9, 1.7, .2, .10)
        gyro(L, t, float(j > 0))
        u = SS(t, 0, 1.3)
        v = SS(t, m, m + .5)
        c.pose((MIX(-1.3, -.7, u) - .3 * v, MIX(-3.8, -3.0, u) - 2.8 * v, MIX(1.8, 1.5, u) + .8 * v), (-.28, -.2, 1.25 + .75 * v), roulis=.08 - .08 * v, tremble=1.8 * math.exp(-max(0, j) * 3) * (j > 0) + .25 * (j > 0), t=t)
        return dict(p=tuple(p), b=(0, 0, z))
    return image


def explose(d):
    """12,37 → 15,96 s : gonflé comme un ballon… puis non."""
    ambiance()
    L, b, c = caisson(), scaph(), Camera(30)
    sc = etoiles4(8, 1)
    G = Gaz(120, dens=.5)

    def image(t):
        m = 1.72                                                              # « Non. »
        g = SS(t, .0, 1.5)
        dg = LI(t, m, m + .16)
        e = 1 + .16 * math.sin(max(0, t - m) * 26) * math.exp(-max(0, t - m) * 5) * (t > m)
        gf = (g + .05 * math.sin(t * 22) * g) * (1 - dg)
        z = PIED + 1.1 * g * (1 - dg)
        b.pose((0, 0, z), rot(0, 9 * math.sin(t * 6) * g * (1 - dg), 180), K, agite(mele("etoile", "debout", dg), t, 3, .03 * (1 - dg)), ecrase=(e, e, 2 - e), gonfle=gf,
               tete=(0, 0, 26 * math.sin((t - m) * 11) * SS(t, m + .1, m + .3) * (1 - SS(t, m + .9, m + 1.1))), bouche=MIX(.9, .12, dg), yeux=1.25 - .3 * dg, regard=(0, 0), sourcil=1 - 1.6 * dg)
        G.pose((0, -.6, z + .4), (0, -.2, .3), t, 1.0 * (t > m) * (1 - SS(t, m, m + .5)), 2.5, 1.4, .2)
        for i, o in enumerate(sc):
            o.scale = (.0001,) * 3
        techs(L, t, 1 - .6 * dg)
        gyro(L, t, .6)
        c.pose((.5 - .25 * t, -MIX(7.0, 8.4, g) + 1.6 * SS(t, m, m + .4), 2.6 + .5 * g), (0, 0, MIX(2.0, 2.9, g * (1 - dg)) + .1 * dg), roulis=.04 * math.sin(t * 2), tremble=1.2 * math.exp(-max(0, t - m) * 6) * (t > m), t=t)
        return dict(b=(0, 0, z), tete=(0, 0, z + K * .6))
    return image


def mat_glacon():
    m = Mat("glacon")
    b = m.bruit(m.n("NewGeometry", sortie=0), 1.7, 4, .6)
    f = m.n("LayerWeight", .4, sortie=1)
    a = m.math("ADD", .20, m.math("ADD", m.math("MULTIPLY", f, .5), m.math("MULTIPLY", m.plage(b, .5, .7), .30)))
    g = m.principe((.45, .80, 1.0), .08, emission=(.35, .75, 1.0), force=.25, normale=m.n("Bump", Strength=.5, Distance=.1, Height=b, sortie=0))
    return m.fin(m.n("MixShader", m.math("MULTIPLY", a, 1.0, borne=True), m.n("BsdfTransparent", (.85, .95, 1.0)), g))


def gele(d):
    """15,96 → 20,13 s : pris dans un glaçon… puis non : la chaleur reste avec lui."""
    ambiance()
    L, b, c = caisson(), scaph(), Camera(30)
    mg = mat_glacon()
    r = np.random.default_rng(4)
    # glaçon en 14 morceaux
    M = []
    for i in range(3):
        for j in range(2):
            for k in range(4):
                o = boite((0, 0, 0), (.86, 1.0, .92), mg, biseau=.05)
                M.append((o, V((i - 1) * .88, (j - .5) * 1.02, .48 + k * .94), r.normal(0, 1, 3)))
    h = Points("chaleur", 120, bouffee("chaleur", (1.0, .28, .02), .55, 2.0, 1.2))
    hk = r.random((120, 4))

    def image(t):
        m = 1.12                                                              # « Non plus. »
        g = BACK(LI(t, .05, .45))
        e = max(0, t - m)
        for o, p, v in M:
            q = V(v[0] * 1.6 + p[0] * 3.2, v[1] * 1.0 - 1.5, 2.2 + 1.3 * abs(v[2])) * e - V(0, 0, 7.5) * e * e
            o.location = p + q
            o.scale = (max(.0001, g),) * 3
            o.rotation_euler = tuple(v * e * 2.4)
            o.hide_render = bool(e > 1.1)
        ch = SS(t, 1.8, 2.6)
        tr = .02 * math.sin(t * 60) * (t < m) * (t > .4)
        b.pose((tr, 0, PIED), rot(0, 2 * math.sin(t * 3), 180), K, mele("debout", ((-.13, .16, .20), (.13, .16, .20), (-.075, 0, -.33), (.075, 0, -.33)), 1 - SS(t, m, m + .3)) if t < 1.7 else mele("debout", ((-.24, .14, .26), (.24, .14, .26), (-.075, 0, -.33), (.075, 0, -.33)), ch),
               tete=(0, 0, 24 * math.sin((t - m) * 11) * SS(t, m + .1, m + .25) * (1 - SS(t, m + .6, m + .75))), bouche=.4 if t < m else .15, yeux=1.2 if t < m else 1.0, sourcil=1 if t < m else -.3)
        b.couleur(tuple(MIX(V(*BLANC), V(1.0, .16, .01), .9 * ch)), emission=((1.0, .12, .0), .35 * ch))
        a = hk[:, 0] * 6.283
        rr = (.55 + .55 * hk[:, 1]) * (1 + .06 * np.sin(t * 3 + hk[:, 2] * 9))
        h.pose(np.stack([rr * np.cos(a + .3 * t), .25 + rr * .7 * np.abs(np.sin(a)), .3 + 2.6 * hk[:, 2] + .1 * np.sin(t * 2 + a)], 1), .34 + .22 * hk[:, 3], op=.42 * ch)
        techs(L, t, .4)
        gyro(L, t, .5 * (1 - ch))
        c.pose((-1.4 + .75 * t, -8.6 - .15 * t, 2.6), (0, 0, 1.95), roulis=-.04 + .02 * t, tremble=1.0 * math.exp(-e * 6) * (e > 0), t=t)
        return dict(b=(0, 0, PIED), tete=(0, 0, PIED + K * .6))
    return image


# ------------------------------------------------------------------ l'air appuie : le bocal géant
def mat_verre(coul=(.8, .95, 1.0), a=.10):
    m = Mat("verre")
    f = m.math("POWER", m.n("LayerWeight", .3, sortie=1), 1.6)
    return m.fin(m.n("MixShader", m.math("ADD", a * .5, m.math("MULTIPLY", f, .6)), m.n("BsdfTransparent"), m.n("BsdfGlossy", coul, .04)))


def mat_eau():
    m = Mat("eau")
    b = m.bruit(m.n("NewGeometry", sortie=0), 1.6, 3)
    f = m.n("LayerWeight", .3, sortie=1)
    g = m.principe((.01, .30, .75), .06, emission=(.02, .42, .95), force=.45, normale=m.n("Bump", Strength=.25, Distance=.1, Height=b, sortie=0))
    return m.fin(m.n("MixShader", m.math("ADD", .42, m.math("MULTIPLY", f, .4), borne=True), m.n("BsdfTransparent", (.7, .9, 1.0)), g))


class Bocal:
    """Casserole de verre pleine d'eau, coupée devant pour bien voir les bulles."""

    def __init__(self, r=1.6, h=2.6, n=170, g=1):
        self.r, self.h, self.n = r, h, n
        self.e = lier(bpy.data.objects.new("bocal", None))
        v = revolution([(0, 0), (r, 0), (r + .06, .1), (r + .06, h + .5), (r - .02, h + .5)], mat_verre(), cotes=64)
        o = revolution([(0, .05), (r - .06, .05), (r - .06, 0 + 1), (0, 1)], mat_eau(), cotes=64)
        self.eau = o
        b = tube([(1.02 * r * math.cos(a), 1.02 * r * math.sin(a), h + .5) for a in np.linspace(0, 2 * np.pi, 60)], .06, uni("bord", (.8, .9, .95), .1, .9))
        an = [tube([(s * r, 0, h - .1), (s * (r + .5), 0, h - .15), (s * (r + .5), 0, h - .65), (s * r, 0, h - .75)], .09, uni("anse", (.05, .05, .06), .4)) for s in (-1, 1)]
        for x in [v, o, b] + an:
            x.parent = self.e
        rg = np.random.default_rng(g)
        self.k = rg.random((n, 4))
        m = Mat("bulle")
        f = m.math("POWER", m.n("LayerWeight", .4, sortie=1), 1.3)
        m.fin(m.n("MixShader", m.math("ADD", .15, m.math("MULTIPLY", f, .8), borne=True), m.n("BsdfTransparent"), m.n("Emission", (.85, .97, 1.0), 1.25)))
        self.B = Points("bulles", n, m.m)
        self.B.o.parent = self.e
        self.V = Points("vapeur", 90, bouffee("vapeur", (.95, .97, 1.0), .5, .55, 1.4))
        self.V.o.parent = self.e

    def pose(self, p, t, bout, ech=1.0, niveau=1.0, vap=1.0):
        self.e.location, self.e.scale = p, (ech,) * 3
        r, h = self.r, self.h * niveau
        co = np.zeros(len(self.eau.data.vertices) * 3, np.float32)
        self.eau.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        N = len(co) // 64
        i = np.arange(len(co)) // 64
        co[:, 2] = np.where(i >= 2, h + .06 * bout * np.sin(co[:, 0] * 6 + t * 13) * np.cos(co[:, 1] * 5 - t * 11), .05)
        bouge(self.eau, co)
        k = self.k
        q = (k[:, 0] + t * (.5 + .6 * k[:, 3])) % 1
        a = k[:, 1] * 6.283
        rr = (r - .25) * np.sqrt(k[:, 2])
        P = np.stack([rr * np.cos(a) + .06 * np.sin(q * 14 + a), rr * np.sin(a), .12 + (h - .12) * q], 1)
        self.B.pose(P, (.05 + .15 * q) * (.4 + k[:, 3]) * (k[:, 2] * .999 < bout), op=1.0 * (k[:, 2] < bout) + .0)
        q = (k[:90, 0] + t * .45) % 1
        self.V.pose(np.stack([rr[:90] * np.cos(a[:90]) * (.7 + .5 * q), rr[:90] * np.sin(a[:90]) * .7, h + .2 + 2.6 * q], 1), .22 + .5 * q, op=vap * bout * (1 - q) * np.clip(q * 8, 0, 1) * .8)


class Billes:
    """L'air, montré comme des billes bleues qui poussent."""

    def __init__(self, n, g=1, coul=(.03, .35, 1.0), r=.13):
        rg = np.random.default_rng(g)
        self.n, self.k, self.v, self.r = n, rg.random((n, 4)), rg.normal(0, 1, (n, 3)), r
        self.p = Points("billes", n, uni("billes", coul, .25, emission=.35, Coat_Weight=.6))


def pression(d):
    """20,13 → 25,27 s : l'air appuie sur lui, et sur l'eau."""
    ambiance((1.0, .42, .04), (.85, .22, .02), (.95, .80, .65), .75, .35)
    boite((0, 3, -.5), (60, 40, 1.0), uni("sol", (.95, .30, .025), .45))
    soleil((.4, .8, -.8), 3.0, (1, .96, .9), .15)
    b, c = Bonhomme("a", (.02, .42, .20)), Camera(30)
    bo = Bocal(1.45, 2.3)
    bo.e.rotation_euler = (0, 0, .2)
    X = 8.0
    # réchaud
    revolution([(0, .0), (1.25, .0), (1.35, .1), (1.35, .55), (1.2, .62), (0, .62)], uni("rechaud", (.10, .10, .12), .35, .5), cotes=48).location = (X, 0, 0)
    fl = Points("flamme", 80, bouffee("flamme", (.05, .30, 1.0), .9, 3.0, 2.5))
    r = np.random.default_rng(1)
    fk = r.random((80, 3))
    n = 520
    A, C_ = Billes(n, 1), Billes(620, 2)
    FL = [fleche(uni("fl", (.0, .20, 1.0), .3, emission=.6)) for _ in range(8)]
    FM = [fleche(uni("fl2", (.0, .20, 1.0), .3, emission=.6)) for _ in range(3)]
    # billes autour du bonhomme : sphère d'air qui pousse vers lui
    u_ = A.v / np.linalg.norm(A.v, axis=1)[:, None]

    def image(t):
        cl = 1.0 if not .5 < t < .6 else .1
        po = SS(t, 1.5, 2.0)
        s = 1 - .035 * po * (1 + .5 * math.sin(t * 20))
        b.pose((0, 0, PIED), FACE, K, mele("debout", "etoile", .35), bouche=.2 + .25 * po, yeux=(1 + .15 * po) * cl, ecrase=(s, s, s), regard=(.6 * math.sin(t * 3), .3))
        rr = 1.15 + 2.6 * A.k[:, 0] ** .8 + .12 * np.sin(t * 6 + A.k[:, 1] * 30)
        P = np.stack([u_[:, 0] * rr * .95, u_[:, 1] * rr * .8 + .3, 1.55 + u_[:, 2] * rr * 1.25], 1) + .05 * np.sin(t * 9 + A.k * 40)[:, :3]
        ok = (P[:, 2] > .15) & (P[:, 1] > -1.0 - 0 * rr) & ~((P[:, 1] < .2) & (np.abs(P[:, 0]) < .75) & (np.abs(P[:, 2] - 1.6) < 1.5))
        A.p.pose(P, np.where(ok, .13 * SS(t, .1, .5), 0))
        for i, o in enumerate(FL):
            a = i / 8 * 2 * np.pi + .39
            k = BACK(LI(t, .75 + .05 * i, 1.05 + .05 * i))
            rf = 2.75 - .22 * math.sin(t * 8) - .35 * k
            o.location = (rf * math.cos(a) * .85, -1.15, 1.75 + rf * math.sin(a) * 1.05)
            o.rotation_euler = (0, -math.pi / 2 - a, 0)
            o.scale = (1.15 * k + .0001,) * 3
        # l'eau, à 3,1 s
        q = SS(t, 2.95, 3.35)
        bo.pose((X, 0, .62), t, .16, vap=0)
        z = (fk[:, 0] + t * 3) % 1
        a = fk[:, 1] * 6.283
        fl.pose(np.stack([X + 1.0 * np.cos(a), 1.0 * np.sin(a), .58 + .28 * z], 1), .13 * (1 - z * .6), op=(1 - z))
        k = C_.k
        rb = 1.36 * np.sqrt(k[:, 0])
        a = k[:, 1] * 6.283
        bat = .05 * abs(math.sin(t * 7))
        nz = 7
        zc = np.floor(k[:, 2] * nz)
        zz = .62 + 2.3 + .16 + zc * .27 + (.05 * np.sin(t * 9 + k[:, 3] * 30) if True else 0) - bat
        C_.p.pose(np.stack([X + rb * np.cos(a), rb * np.sin(a), zz], 1), .15 * (1 - .06 * zc))
        for i, o in enumerate(FM):
            kk = BACK(LI(t, 3.55 + .1 * i, 3.85 + .1 * i))
            o.location = (X - .85 + .85 * i, -1.65, 6.6 - .25 * math.sin(t * 8))
            o.rotation_euler = (math.pi, 0, 0)
            o.scale = (1.35 * kk + .0001,) * 3
        c.pose((MIX(-.8 + .4 * t, X - .6 + .25 * t, q), -MIX(7.9 - .3 * t, 10.6 - .4 * t, q) - 1.5 * math.sin(math.pi * q), MIX(2.4, 4.1, q)), (MIX(0, X, q), 0, MIX(1.75, 3.0, q)), roulis=.10 * math.sin(math.pi * q))
        return dict(b=(0, 0, PIED), eau=(X, 0, 2.2), air=(X, 0, 4.2))
    return image


def everest(d):
    """25,27 → 27,85 s : la casserole tout en haut de l'Everest."""
    ambiance((.01, .13, .55), (.16, .42, .80), (.55, .68, .95), .7, .35)
    soleil((.62, .55, -.55), 4.2, (1.0, .92, .80), .06)
    nx, ny = 420, 420
    X, Y = np.meshgrid(np.linspace(-26, 26, nx), np.linspace(-9, 40, ny))
    def rel(x, y):
        r = np.hypot(x * .95, y)
        cr = fbm(x / 7 + 3, y / 7 + 8, 8, 5, crete=True)
        h = 8.6 - 1.42 * r ** .93 + (cr - .45) * 5.2 * SS(r, .8, 6)
        p2 = 5.0 - 1.2 * np.hypot(x - 11, y - 14) + (cr - .4) * 4
        p3 = 4.0 - 1.1 * np.hypot(x + 12, y - 17) + (cr - .4) * 4
        base = -9 + 3.5 * cr
        h = np.maximum(np.maximum(h, p2), np.maximum(p3, base))
        return np.where(r < 1.7, np.minimum(h, 7.6), h)
    Z = rel(X, Y)
    m = Mat("neige")
    p = m.n("NewGeometry", sortie=0)
    nz = m.n("SeparateXYZ", m.n("NewGeometry", sortie=1), sortie=2)
    b = m.bruit(p, .8, 6, .62)
    f = m.plage(m.math("ADD", nz, m.math("MULTIPLY", m.math("SUBTRACT", b, .5), .5)), .46, .60)
    cc = m.melange(f, m.melange(b, (.06, .055, .07), (.25, .21, .20)), (.88, .92, 1.0))
    m.fin(m.principe(cc, .8, normale=m.n("Bump", Strength=.6, Distance=.3, Height=b, sortie=0)), ((.12, .34, .74), 80.0, .7))
    maillage("mont", np.stack([X, Y, Z], -1).reshape(-1, 3), grille(nx, ny), m.m)
    bo = Bocal(.72, 1.1, 150)
    b_, c = Bonhomme("a", (1.0, .23, .02)), Camera(30)
    rl = revolution([(0, 0), (.62, 0), (.66, .05), (.66, .28), (0, .30)], uni("rechaud", (.10, .10, .12), .35, .5), cotes=36)
    rl.location = (.55, -.35, 7.55)
    tube([(-.95, .5, 7.5), (-.95, .5, 8.8), (-.95, .5, 10.2)], .035, uni("hampe", (.8, .8, .82), .3))
    FX, FZ = np.meshgrid(np.linspace(0, 1.1, 24), np.linspace(0, .65, 12))
    fa = maillage("drapeau", np.zeros((288, 3)), grille(24, 12), uni("tissu", (.90, .05, .02), .7))
    r = np.random.default_rng(1)
    N = Points("neige", 300, uni("fl", (1, 1, 1), .8, emission=.4))
    k = r.random((300, 4))

    def image(t):
        bo.pose((.55, -.35, 7.85), t * 1.3, SS(t, .5, 1.0))
        b_.pose((-.62, -.25, 7.6 + .392 * 1.75), rot(0, 0, 180 + 40), 1.75, agite(((-.18, .24, .22), (.20, .28, .24), (-.075, 0, -.33), (.075, 0, -.33)), t, 5, .012), tete=(14, 0, 22), bouche=.7, yeux=1.2)
        bouge(fa, np.stack([-.95 + FX, .5 + .14 * FX * np.sin(FX * 7 - t * 11), 9.5 + FZ + .05 * np.sin(FX * 6 - t * 9)], -1).reshape(-1, 3))
        x = ((k[:, 0] + t * .5) % 1 - .5) * 12
        N.pose(np.stack([x, k[:, 1] * 6 - 3, 6 + 7 * k[:, 2] + .2 * np.sin(t * 3 + x)], 1), .012 + .02 * k[:, 3])
        u = OUT(LI(t, 0, 1.0))
        c.pose((MIX(7, 1.1, u) - .3 * t, -MIX(17, 6.4, u) + .25 * t, MIX(4.5, 9.2, u)), (0, 0, MIX(4.5, 8.75, u)), roulis=.12 * (1 - u))
        return dict(eau=(.55, -.35, 8.6), sommet=(0, 0, 8))
    return image


def bout(d):
    """27,85 → 30,22 s : dans le caisson, l'eau bout dans ses mains."""
    ambiance()
    L, b, c = caisson(techniciens=False), scaph(), Camera(30)
    bo = Bocal(.50, .78, 150)
    h = Points("chaleur", 90, bouffee("chaleur", (1.0, .28, .02), .6, 2.0, 1.6))
    r = np.random.default_rng(1)
    k = r.random((90, 4))

    def image(t):
        z = PIED
        b.pose((0, 0, z), FACE, K, ((-.225, .27, .02), (.225, .27, .02), (-.075, 0, -.33), (.075, 0, -.33)), tete=(20, 0, 0), bouche=.2 + .6 * SS(t, .7, 1.0), yeux=1.05 + .2 * SS(t, .7, 1), regard=(0, -.8), sourcil=.8)
        ch = SS(t, .5, 1.3)
        bo.pose((0, -.74, z - .30), t * 1.6, SS(t, .25, .9), .85, vap=.10)
        q = (k[:, 0] + t * .7) % 1
        s = np.where(k[:, 3] < .5, -1, 1)
        h.pose(np.stack([s * MIX(.62, .30, q), -.30 - .35 * q + .1 * k[:, 1], z + .35 + .5 * (k[:, 2] - .5)], 1), .10 + .06 * k[:, 1], op=ch * np.sin(np.pi * q) * .7)
        gyro(L, t, .5)
        c.pose((-.9 + .7 * t, -4.9 - .1 * t, 3.3), (0, -.3, 1.75), roulis=-.03)
        return dict(eau=(0, -.68, z + .6), b=(0, 0, z))
    return image


# ------------------------------------------------------------------ la langue
def tete_geante():
    """Gros plan du visage dans son casque, langue sortie."""
    b = scaph("g")
    ro = Mat("langue")
    n = ro.bruit(ro.n("NewGeometry", sortie=0), 16.0, 3)
    ro.fin(ro.principe((.86, .13, .16), .22, normale=ro.n("Bump", Strength=.35, Distance=.03, Height=n, sortie=0), Coat_Weight=.6))
    l = fuseau([(0, 0, 0), (0, .05, -.004), (0, .085, -.030), (0, .10, -.062)], [.030, .032, .030, .020], [.012, .012, .012, .010], ro.m, haut=(0, .5, 1))
    l.parent = b.tete
    b.langue = l
    m = Mat("bulles")
    f = m.math("POWER", m.n("LayerWeight", .4, sortie=1), 1.4)
    m.fin(m.n("MixShader", m.math("ADD", .22, m.math("MULTIPLY", f, .75), borne=True), m.n("BsdfTransparent"), m.n("Emission", (.88, .97, 1.0), 1.2)))
    b.bulles = Points("salive", 120, m.m)
    b.bulles.o.parent = b.tete
    r = np.random.default_rng(1)
    b.bk = r.random((120, 4))
    return b


def petille(b, t, u, sort=1.0):
    """u : force du pétillement ; sort : langue sortie."""
    b.langue.location = (0, .118 - .06 * (1 - sort), .072)
    b.langue.scale = (1.25, 1.1 * max(.02, sort), 1.1)
    b.langue.hide_render = bool(sort < .05)
    k = b.bk
    q = (k[:, 0] + t * (1.2 + k[:, 1])) % 1
    s = k[:, 2]                                                               # place le long de la langue
    y = np.interp(s, [0, .5, .85, 1], [0, .05, .085, .10])
    z = np.interp(s, [0, .5, .85, 1], [.012, .008, -.018, -.055])
    P = np.stack([(k[:, 3] - .5) * .060, .124 + 1.1 * y * sort + .008 * q, .072 + z + .004 + .035 * np.clip(q - .55, 0, 1)], 1)
    b.bulles.pose(P, (.0012 + .0062 * np.minimum(q * 1.6, 1)) * (.45 + k[:, 1]) * (k[:, 3] * .999 < u) * (q < .92) * (sort > .3))


def langue(d):
    ambiance()
    L, b, c = caisson(techniciens=False), tete_geante(), Camera(36)
    lampe((-1.5, -4.5, 4.5), 90, (1, .95, .9), .8)

    def image(t):
        s = BACK(LI(t, .35, .65))
        b.pose((0, 0, PIED), rot(0, 3 * math.sin(t * 2), 180), K, "chute", tete=(-6, 4 * math.sin(t * 5), 0), bouche=.45 + .5 * s, yeux=1.2 + .1 * math.sin(t * 9), regard=(0, -1 * SS(t, .5, .8)), sourcil=1)
        petille(b, t, .15 + .85 * SS(t, .9, 1.6), max(.02, s))
        gyro(L, t, .6)
        z = PIED + .325 * K + .085 * K
        u = SS(t, .3, 1.7)
        c.pose((-.5 + .35 * u, -MIX(3.4, 1.95, u), z + MIX(.25, .12, u)), (0, -.3, z + MIX(.12, -.02, u)), roulis=.05 - .05 * u)
        return dict(l=(0, -.60, z - .06))
    return image


def souvenir(d):
    ambiance()
    L, b, c = caisson(techniciens=False), tete_geante(), Camera(36)
    lampe((-1.5, -4.5, 4.5), 90, (1, .95, .9), .8)

    def image(t):
        s = BACK(LI(t, 1.25, 1.5))
        pens = 1 - SS(t, 1.1, 1.3)
        b.pose((0, 0, PIED), rot(0, 3 * math.sin(t * 2), 180 - 14 * pens), K, mele("debout", ((-.21, .02, .02), (.07, .20, .27), (-.075, 0, -.33), (.075, 0, -.33)), pens), tete=(-8 * pens, -10 * pens, 0), bouche=.15 * pens + (1 - pens) * (.35 + .5 * s), yeux=1.05, regard=(-.6 * pens, .9 * pens - 1.0 * (1 - pens)), sourcil=.5)
        petille(b, t, SS(t, 1.4, 1.9), max(.02, s))
        gyro(L, t, 0)
        z = PIED + .325 * K + .085 * K
        u = SS(t, 1.0, 3.2)
        c.pose((.7 - .8 * u, -MIX(4.0, 1.75, u), z + MIX(.3, .10, u)), (0, -.3 * u, z + MIX(.02, -.03, u)), roulis=-.05 + .05 * u)
        return dict(l=(0, -.60, z - .06))
    return image


# ------------------------------------------------------------------ le sang, les poumons, le cerveau
def ambiance_corps():
    ambiance((.20, .015, .03), (.05, .004, .012), (.9, .45, .42), .55, .5)
    soleil((.5, .8, -.6), 3.0, (1.0, .90, .84), .2)
    lampe((-3, -5, 3), 260, (1.0, .7, .6), 1.5)


def mat_chair(c1, c2, ech=1.4, rug=.32, em=.05):
    m = Mat("chair")
    b = m.bruit(m.n("NewGeometry", sortie=0), ech, 5, .6, .4)
    c = m.melange(m.plage(b, .35, .65), c1, c2)
    return m.fin(m.principe(c, rug, normale=m.n("Bump", Strength=.3, Distance=.12, Height=b, sortie=0), emission=c, force=em, Coat_Weight=.4))


def globule():
    r = np.linspace(0, 1, 18)
    e = np.sqrt(np.clip(1 - r ** 2, 0, 1)) * (.10 + .55 * r ** 2 - .33 * r ** 4) * .95
    P = np.concatenate([np.stack([r, e], 1), np.stack([r[::-1], -e[::-1]], 1)])
    return couche(revolution(P[::-1], uni("globule", (.78, .012, .015), .28, Coat_Weight=.6, emission=.06), cotes=28))


def sang(d):
    """33,07 → 36,33 s : dans un vaisseau coupé, la paroi serre le sang et empêche les bulles."""
    ambiance_corps()
    c = Camera(30)
    nz, na = 160, 80
    a = np.linspace(-.12, np.pi + .12, na)
    Z, A = np.meshgrid(np.linspace(-12, 12, nz), a, indexing="ij")
    p1 = maillage("paroi", np.zeros((nz * na, 3)), grille(na, nz), mat_chair((.62, .05, .06), (.85, .16, .13)))
    p2 = maillage("tranche", np.zeros((nz * 4, 3)), [q for s in (0, 2) for q in (grille(2, nz) + 0).tolist()] and np.concatenate([np.array([(i * 4 + s, i * 4 + s + 1, (i + 1) * 4 + s + 1, (i + 1) * 4 + s) for i in range(nz - 1)]) for s in (0, 2)]), uni("tr", (.95, .42, .34), .4))
    n = 150
    g = semis("globules", globule(), np.zeros((n, 3)), .42)
    r = np.random.default_rng(1)
    k = r.random((n, 5))
    m = Mat("bulle")
    f = m.math("POWER", m.n("LayerWeight", .4, sortie=1), 1.4)
    m.fin(m.n("MixShader", m.math("ADD", .22, m.math("MULTIPLY", f, .75), borne=True), m.n("BsdfTransparent"), m.n("Emission", (.80, .95, 1.0), 1.4)))
    B = [sphere((0, 0, 0), 1, m.m, s=40) for _ in range(3)]
    FL = [fleche(uni("fl", (1.0, .72, .02), .3, emission=.7)) for _ in range(6)]

    def image(t):
        se = SS(t, 1.35, 1.75)                                                # les parois serrent
        R0 = 2.35 + .10 * np.sin(Z * .8 - t * 7) - .22 * se * np.exp(-(Z / 4.5) ** 2)
        bouge(p1, np.stack([R0 * np.cos(A), R0 * np.sin(A), Z], -1).reshape(-1, 3))
        rz, z = R0[:, 0], Z[:, 0]
        x0, y0 = rz * math.cos(a[0]), rz * math.sin(a[0])
        bouge(p2, np.stack([np.stack([x0, y0, z], 1), np.stack([x0 * 1.17, y0, z], 1), np.stack([-x0, y0, z], 1), np.stack([-x0 * 1.17, y0, z], 1)], 1).reshape(-1, 3))
        zz = ((k[:, 0] + t * .16 * (1 - .3 * k[:, 3])) % 1 - .5) * 20
        rr = 1.75 * np.sqrt(k[:, 1])
        an = k[:, 2] * np.pi
        x, y = rr * np.cos(an) * (1 - .08 * se), rr * np.sin(an) + .1
        d_ = np.exp(-((x / 1.0) ** 2 + (zz / 1.3) ** 2)) * SS(t, .0, .6)
        bouge(g, np.stack([x + np.sign(x) * d_ * .7, y, zz + np.sign(zz) * d_ * .6], 1))
        g.data.attributes["penche"].data.foreach_set("vector", np.stack([k[:, 3] * 6 + t * (1 + k[:, 4]), k[:, 4] * 6 + t * .7, k[:, 2] * 6], 1).astype(np.float32).ravel())
        for i, o in enumerate(B):
            gro = SS(t, .1 + .2 * i, 1.1 + .1 * i) * (1 - SS(t, 1.5 + .12 * i, 1.85 + .12 * i))
            o.location = ((0, -.75, .85)[i], .25, (.1, 1.5, -1.3)[i])
            o.scale = ((.72, .42, .36)[i] * gro * (1 + .05 * math.sin(t * 21 + i)) + .0001,) * 3
        for i, o in enumerate(FL):
            s = -1 if i < 3 else 1
            kk = BACK(LI(t, 1.35 + .06 * (i % 3), 1.6 + .06 * (i % 3)))
            o.location = (s * (3.75 - .22 * math.sin(t * 9)), -.7, (i % 3 - 1) * 2.1)
            o.rotation_euler = (0, -s * math.pi / 2, 0)
            o.scale = (.95 * kk + .0001,) * 3
        c.pose((-.9 + .5 * t, -11.4 + .3 * t, .6 - .2 * t), (0, 0, 0), roulis=.10 - .04 * t)
        return dict(bulle=(0, 0, .1), paroi=(2.4, 0, 2.2))
    return image


def poumons(d):
    """36,33 → 41,6 s : l'oxygène quitte le sang par les poumons ; le cerveau s'éteint (4,07 → 5 s)."""
    ambiance((.03, .07, .16), (.008, .012, .035), (.55, .62, .85), .5, .5)
    soleil((.5, .8, -.6), 2.6, (1.0, .92, .86), .2)
    c = Camera(30)
    r = np.random.default_rng(1)
    P = []
    for s in (-1, 1):
        o = fuseau([(s * .55, 0, 2.6), (s * 1.0, .05, 1.6), (s * 1.25, .05, .3), (s * 1.18, .05, -.75)], [.30, .72, .92, .62], [.28, .60, .74, .5], mat_chair((.80, .20, .22), (.95, .42, .38), 2.4), haut=(0, 1, 0), n=60, cotes=60,
                   bosse=lambda u, a: 1 + .035 * np.sin(u * 40) * np.sin(a * 9) + .03 * np.sin(u * 17 + a * 5))
        P.append(o)
    tr = uni("trachee", (.93, .74, .64), .4)
    q = np.linspace(0, 1, 60)
    tube(np.stack([0 * q, -.25 + 0 * q, MIX(5.3, 2.35, q)], 1), .26 * (1 + .09 * np.sign(np.sin(q * 70))), tr, cotes=24)
    for s in (-1, 1):
        tube([(0, -.25, 2.45), (s * .35, -.35, 2.05), (s * .85, -.45, 1.55)], [.20, .17, .13], tr, cotes=18)
    # artère vers le cerveau, veine
    ar = mat_chair((.75, .02, .02), (.95, .06, .04), 3, .25)
    AR = [tube([(s * .30, -.55, .2), (s * .42, -.62, 1.6), (s * .62, -.45, 3.2), (s * .72, -.3, 4.8), (s * .55, -.1, 6.2)], .13, ar, cotes=16) for s in (-1, 1)]
    co = fuseau([(-.1, -.65, 1.0), (.05, -.75, .35), (.25, -.7, -.35)], [.42, .55, .16], [.36, .46, .14], ar, haut=(0, 1, 0))
    # cerveau
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1)
    u = np.array([v.co for v in bm.verts])
    F = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    pl = np.abs(np.sin(6.5 * u[:, 0] + 3.0 * np.sin(4.2 * u[:, 2] + 1) + 1.2 * np.sin(7 * u[:, 1])) + .6 * np.sin(8 * u[:, 2] + 3 * np.sin(5 * u[:, 0])))
    fi = np.exp(-(u[:, 0] / .05) ** 2)
    B = u * V(1.75, 1.45, 1.30) * (1 + .055 * np.minimum(pl, 1) - .16 * fi)[:, None]
    from bugorski import triangles
    m = Mat("cerveau")
    pp = m.n("NewGeometry", sortie=0)
    act = m.attr("act")
    cr = m.plage(m.attr("pli"), .1, .7)
    cc = m.melange(cr, (.55, .16, .17), (.95, .52, .48))
    br = m.math("MULTIPLY", act, m.plage(m.bruit(pp, 1.5, 3), .45, .62, .25, 1.6))
    k0 = m.math("ADD", .35, m.math("MULTIPLY", act, .65))
    m.fin(m.principe(m.melange(k0, (.09, .08, .13), cc), .35, emission=(1.0, .55, .10), force=m.math("MULTIPLY", br, .9), Coat_Weight=.4))
    ce = triangles("cerveau", B + (0, 0, 7.1), F, m.m, attrs=("act", "pli"))
    fuseau([(0, .25, 6.2), (0, .30, 5.5), (0, .30, 4.9)], [.42, .30, .24], [.40, .28, .22], m.m, haut=(0, 1, 0))
    # oxygène
    n = 260
    k = r.random((n, 5))
    O = Points("o2", n, uni("o2", (.02, .55, 1.0), .2, emission=1.1))
    ph = r.random(len(B)) * .35 + .5 * (B[:, 2] - B[:, 2].min()) / np.ptp(B[:, 2])

    def image(t):
        res = 1 + .06 * math.sin(t * 3.4)
        for o in P:
            o.scale = (res, res, 1 + .03 * math.sin(t * 3.4))
        s = np.where(k[:, 0] < .5, -1, 1)
        vit = .55 * (t + .25)
        q = (k[:, 1] + vit) % 1
        # du sang (artères du poumon) → alvéole → bronche → trachée → dehors
        w = np.array([0, .30, .52, .70, 1.0])
        d0 = np.stack([s * (.75 + 1.1 * k[:, 2]), -.80 - .15 * k[:, 3], -.9 + 2.6 * k[:, 4]], 1)
        d1 = np.stack([s * (.85 + .1 * k[:, 2]), -.80 + 0 * s, 1.6 + 0 * s], 1)
        d2 = np.stack([s * .22, -.72 + 0 * s, 2.35 + 0 * s], 1)
        d3 = np.stack([.18 * (k[:, 2] - .5), -.62 + 0 * s, 3.6 + 0 * s], 1)
        d4 = np.stack([2.2 * (k[:, 2] - .5), -1.2 - k[:, 3], 5.6 + 1.0 * k[:, 4]], 1)
        D = [d0, d1, d2, d3, d4]
        p = np.zeros((n, 3))
        for i in range(4):
            f = IOS(LI(q, w[i], w[i + 1]))[:, None]
            sel = (q >= w[i]) & (q <= w[i + 1])
            p[sel] = (D[i] + (D[i + 1] - D[i]) * f)[sel]
        reste = 1 - .85 * SS(t, 2.6, 4.4)
        O.pose(p, (.085 + .04 * k[:, 3]) * np.clip(q * 8, 0, 1) * np.clip((1 - q) * 9, 0, 1) * (k[:, 4] < reste))
        et = SS(t, 3.9, 4.75)
        al = np.clip(1 - 1.0 * LI(et, ph * .8, ph * .8 + .15), 0, 1)
        if 4.0 < t < 4.8:
            al = al * (.6 + .4 * np.sign(math.sin(t * 60)))
        bouge(ce, act=al, pli=np.minimum(pl, 1) * (1 - fi))
        v = SS(t, 3.35, 4.1)
        c.pose((-1.6 + .5 * t, -MIX(10.2 - .5 * t, 7.6, v), MIX(1.9, 7.0, v)), (0, 0, MIX(1.9, 6.95, v)), roulis=.05 * math.sin(t))
        return dict(o2=(0, -1, 5.2), cerveau=(0, 0, 7.1), poumon=(1.3, 0, .6))
    return image


# ------------------------------------------------------------------ il s'effondre, l'air revient, il va bien
def corps_tombe(b, u, t):
    """u = 0 debout … 1 allongé sur le dos."""
    a = LI(u, 0, .45)
    e = LI(u, .45, 1) ** 1.6
    z = MIX(MIX(PIED, .70, IOS(a)), .42, e)
    m = mele(mele("debout", ((-.20, .10, .0), (.20, .10, .0), (-.09, -.18, -.20), (.09, -.18, -.20)), a), ((-.36, .0, .20), (.36, .0, .10), (-.12, .02, -.32), (.14, .06, -.30)), e)
    b.pose((0, .1 - .2 * e, z), rot(0 + 0 * a, 0, 180) if e <= 0 else rot(0, 0, 180) @ rot(8 * a + 74 * e, 0, 0), K, m, tete=(24 * a * (1 - e), 12 * a, 14 * e), bouche=.25, yeux=MIX(.6, .06, a), sourcil=.6)


def tombe(d):
    ambiance()
    L, b, c = caisson(), scaph(), Camera(30)

    def image(t):
        corps_tombe(b, LI(t, .35, 1.65), t)
        techs(L, t, 1)
        gyro(L, t, 1)
        c.pose((.8 - .3 * t, -7.2 + .5 * t, 3.0 + .7 * t), (0, 0, 2.1 - .95 * SS(t, .4, 1.6)), roulis=.05 * t, tremble=.9 * math.exp(-max(0, t - 1.6) * 6) * (t > 1.6), t=t)
        return dict(tete=(0, 0, 3.6))
    return image


def volant(mat):
    e = lier(bpy.data.objects.new("vanne", None))
    a = np.linspace(0, 2 * np.pi, 49)
    L = [tube(np.stack([.95 * np.cos(a), 0 * a, .95 * np.sin(a)], 1), .11, mat, cotes=16)]
    for q in range(3):
        w = q * np.pi / 3
        L.append(tube([(-.95 * math.cos(w), 0, -.95 * math.sin(w)), (0, 0, 0), (.95 * math.cos(w), 0, .95 * math.sin(w))], .07, mat, cotes=10))
    L.append(sphere((0, 0, 0), .20, uni("moyeu", (.6, .62, .65), .25, 1.0), s=24))
    for o in L:
        o.parent = e
    return e


def vannes(d):
    """43,65 → 48,86 s : les collègues ouvrent la vanne, l'air revient ; 87 secondes ; il ouvre les yeux à 4,5 s."""
    ambiance()
    L, b, c = caisson(), scaph(), Camera(30)
    v = volant(uni("vanne", ROUGE, .3, Coat_Weight=.5))
    v.location = (-6.0, -1.25, 2.55)
    tube([(-6.0, -1.0, 2.55), (-6.0, 0, 2.55), (-5.4, .8, 2.6), (-RC - .1, 1.2, 3.0)], .22, uni("conduite", (.5, .53, .56), .3, .9), cotes=20)
    r = np.random.default_rng(5)
    n = 230
    k = r.random((n, 4))
    A = Points("air", n, bouffee("air", (.12, .55, 1.0), .5, .7, .9))
    q0, _, _, _ = L[0]

    def image(t):
        techs(L, t, 1 - SS(t, 3.0, 4.5))
        v.rotation_euler = (0, -t * 7 * (1 - SS(t, 1.6, 2.4)), 0)
        a = t * 7
        if t < 2.4:
            q0.pose((-6.0, -2.05, PIED + .05 * math.sin(t * 14)), rot(-6, 8 * math.sin(a), 0), K, ((-.20 + .05 * math.cos(a), .30, .22 + .14 * math.sin(a)), (.20 + .05 * math.cos(a), .30, .22 - .14 * math.sin(a)), (-.12, -.06, -.32), (.12, .04, -.32)), bouche=.8, yeux=1.2)
        e = LI(t, 4.05, 4.45)
        # allongé ; il se redresse un peu quand il ouvre les yeux
        b.pose((0, -.1, .42), rot(0, 0, 180) @ rot(82 - 16 * SS(t, 4.3, 5.0), 0, 0), K, ((-.36, .0, .20), (.36, .0, .10), (-.12, .02, -.32), (.14, .06, -.30)), tete=(12 * SS(t, 4.2, 4.8), 0, 14 * (1 - e)), bouche=.15 + .5 * SS(t, 4.6, 4.9), yeux=MIX(.06, 1.25, e), regard=(0, .2), sourcil=.8 * e)
        g = LI(t, .8, 3.4)
        q = np.clip((t - .75 - 2.2 * k[:, 3]) / .9, 0, 1)
        a = k[:, 0] * np.pi
        fin_ = np.stack([RC * .9 * np.sqrt(k[:, 1]) * np.cos(a), RC * .85 * np.sqrt(k[:, 1]) * np.sin(a) + .2, .3 + 8.4 * k[:, 2] ** 1.3], 1)
        s = OUT(q)[:, None]
        P = PRISE * (1 - s) + fin_ * s + .12 * np.sin(t * 2 + k[:, :3] * 30)
        A.pose(P, (.10 + .30 * q) * (.7 + .6 * k[:, 1]), op=.75 * (q > .01) * (1 - .75 * SS(t, 3.6, 4.4)))
        gyro(L, t, 1 - SS(t, 2.0, 3.0))
        w, y = SS(t, .85, 1.7), SS(t, 3.35, 4.25)
        p = MIX(MIX(V(-5.4, -7.4, 3.6), V(1.6, -13.5, 6.2), w), V(.5, -4.6, 5.0), y)
        q_ = MIX(MIX(V(-5.8, -1.4, 2.3), V(0, .4, 3.6), w), V(0, .55, .95), y)
        c.pose(p, q_, roulis=.06 * (1 - w), tremble=.3 * (1 - w), t=t)
        return dict(b=(0, 0, 1), tete=(0, .8, 1))
    return image


def oreille(d):
    ambiance()
    L, b, c = caisson(), scaph(), Camera(30)
    b.L["bulle"].hide_render = True
    ok = ((-.34, .16, .30), (.21, .02, .02), (-.075, 0, -.33), (.075, 0, -.33))
    po = sphere((0, 0, 0), .022, uni("gant", (.03, .035, .05), .4), s=16)
    po.parent, po.scale = b.L["maing"], (1, 1, 2.3)
    po.location = (0, 0, .055)

    def image(t):
        k = SS(t, 1.0, 1.3)
        b.pose((0, 0, PIED), rot(0, 0, 180 + 6 * math.sin(t * 2)), K, mele(ok, ((-.21, .02, .02), (.205, .02, .46), (-.075, 0, -.33), (.075, 0, -.33)), k), tete=(0, 13 * k, 0), bouche=.45 - .2 * k, yeux=1.05 - .35 * k, regard=(.9 * k, 0), sourcil=.3 + .5 * k)
        po.hide_render = bool(k > .3)
        techs(L, t, 0)
        gyro(L, t, 0)
        c.pose((-.5 + .5 * t, -6.4 + .5 * t, 2.75), (0, 0, 2.05), roulis=.02)
        return dict(oreille=(.42, -.1, PIED + .325 * K + .4), b=(0, 0, PIED))
    return image


def midi(d):
    """51,15 → 52,6 s : à table."""
    ambiance((.95, .62, .25), (.55, .26, .08), (.95, .82, .65), .75, .35)
    soleil((.5, .7, -.7), 3.2, (1.0, .90, .72), .1)
    b, c = Bonhomme("a", BLANC, "scaphandre", rug=.5), Camera(30)
    b.L["bulle"].hide_render = True
    boite((0, 4.2, 4), (16, .3, 10), uni("mur", (.98, .60, .22), .8))
    boite((0, 1, -.5), (16, 12, 1), uni("parquet", (.40, .18, .07), .5))
    boite((0, -1.35, 1.62), (4.6, 2.0, .16), uni("table", (.55, .24, .08), .4), biseau=.05)
    maillage("nappe", [(-1.5, -2.38, 1.712), (1.5, -2.38, 1.712), (1.5, -.35, 1.712), (-1.5, -.35, 1.712)], [(0, 1, 2, 3)], uni("nappe", (.85, .06, .03), .7), lisse=False)
    revolution([(0, .02), (.62, .02), (.86, .10), (.88, .13), (.6, .06), (0, .06)], uni("assiette", (.95, .95, .95), .15), cotes=48).location = (0, -1.45, 1.71)
    revolution([(0, 0), (.20, 0), (.24, .62), (.21, .62), (.18, .05), (0, .05)], mat_verre(a=.3), cotes=36).location = (1.15, -1.5, 1.72)
    revolution([(0, .04), (.19, .04), (.21, .42), (0, .42)], uni("jus", (1.0, .45, .02), .2, emission=.2), cotes=36).location = (1.15, -1.5, 1.72)
    f = lier(bpy.data.objects.new("sandwich", None))                          # sandwich
    S = [boite((0, 0, z), (.86, .50, h), uni(f"s{i}", co, .7), biseau=h * .4) for i, (z, h, co) in enumerate(((-.16, .15, (.80, .48, .18)), (-.05, .07, (.10, .42, .04)), (.01, .06, (.90, .10, .04)), (.06, .05, (1.0, .70, .10)), (.16, .15, (.80, .48, .18))))]
    for o in S:
        o.parent = f
    fe = revolution([(.85, 0), (1.0, 0), (1.0, .12), (.85, .12), (.85, 0)], uni("cadre", (.95, .95, .92), .5), cotes=48)
    fe.rotation_euler, fe.location = (math.pi / 2, 0, 0), (2.2, 4.0, 5.2)
    ci = revolution([(0, 0), (.9, 0)], uni("ciel", (.35, .75, 1.0), emission=1.3), cotes=48)
    ci.rotation_euler, ci.location = (math.pi / 2, 0, 0), (2.2, 4.02, 5.2)

    def image(t):
        m = .5 + .5 * math.sin(t * 15)
        z = 1.62
        up = SS(t, .0, .35)
        b.pose((0, .35, z), FACE, K, ((-.16, .30, .26 + .02 * up), (.16, .30, .26 + .02 * up), (-.09, .32, -.05), (.09, .32, -.05)), tete=(4 * m, 0, 0), bouche=.25 + .55 * m, yeux=1.0 - .25 * m, regard=(0, -.4), sourcil=.3)
        f.location = (0, .35 - .345 * K, z + .315 * K + .02 * m)
        f.rotation_euler = (.25, 0, .05)
        c.pose((-.8 + .5 * t, -7.6 + .7 * t, 3.4), (0, 0, 2.55), roulis=.02)
        return dict(b=(0, 0, 3))
    return image


def boucle(d):
    """56,06 → 59 s : on rebranche le tuyau… qui lâche encore : c'est la première image."""
    ambiance()
    L, b, T, G, G2, c = caisson(), scaph(), Tuyau(), Gaz(170), Gaz(70, g=3), Camera(30)

    def image(t):
        z = PIED
        p = prise_torse(z)
        m = d - .10
        kl = SS(t, .35, .75)
        w = .05 * math.sin(t * 30) * SS(t, 1.6, 2.7)
        a = V(-1.2, -1.7, 2.1)
        T.pose([PRISE, PRISE + (.7, -.6, -.75), V(-1.7, -1.1, 1.05), V(-1.0, -1.15, .95 + w), MIX(a, p + (0, -.20, -.04), kl) + (w, 0, w * .5)])
        lv = SS(t, .9, 1.2) * (1 - SS(t, 1.75, 2.0))
        main = ((-.21, .02, .02), (.12, .26, .11), (-.075, 0, -.33), (.075, 0, -.33))
        po = mele(mele(main, "debout", SS(t, .75, .95)), ((-.34, .16, .30), (.21, .02, .02), (-.075, 0, -.33), (.075, 0, -.33)), lv)
        j = LI(t, m, d)
        b.pose((0, 0, z), rot(8 * j, 0, 180 - 8 * j), K, mele(po, "chute", j), tete=(18 * SS(t, 1.95, 2.3), 0, 0), bouche=.3 + .65 * j, yeux=1.0 + .3 * j, regard=(.4 * SS(t, 1.95, 2.3), -.9 * SS(t, 1.95, 2.3)), sourcil=.2 + .8 * j, ecrase=(1 + .06 * j, 1 + .06 * j, 1))
        G.pose(p + (0, -.12, 0), (-.86, -.45, -.22), t + 5 - d, .18 * SS(t, 1.8, 2.4) + .8 * j, 1.2 + 1.4 * j)
        G2.pose(p, (0, -1, 0), t, 0)
        techs(L, t, 0)
        gyro(L, t, 0)
        u = SS(t, .6, d)
        q = MIX(V(.2, -5.0, 2.2), V(-1.0, -6.5, 2.6), u)
        c.pose(q, MIX(V(-.2, 0, 1.75), V(-.25, 0, 2.05), u), roulis=-.05 * u)
        return dict(p=tuple(p))
    return image


SCENES = {k: globals()[k] for k in COUPES}
