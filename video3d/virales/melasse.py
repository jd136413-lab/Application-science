"""Boston, 15 janvier 1919 : la vague de mélasse. Tout est en mètres (bonhomme 1,75 m, cuve 15 m, vague 8 m). Jouets, pas de victimes montrées.
Fil rouge : un seau rouge, du premier plan jusqu'au pot de peinture de la fin."""
from arret import *
from pilote import equipage
from scipy.interpolate import CubicSpline

ORDRE = dict(vague=1, sprint=2, boston=3, bascule=(3, 4.32), dechire=4, part=5, attends=6, cuillere=7, montagne=8, dense=(8, 1.55), avalanche=9, arrache=10, metro=(10, 1.15), piege=11, froid=12, secours=(12, 2.72), lanternes=(13, -.12), fuites=14, repare=15, marron=16)

KH = 1.72                                       # taille d'un homme
MOUTARDE, CREME, PETROLE, SEAU = (.95, .50, .03), (.93, .86, .70), (.02, .17, .22), (.90, .015, .02)
HIVER = ((.45, .55, -.62), 4.6, (1, .90, .74))


# ------------------------------------------------------------------ matières
def mat_melasse(nom="melasse", fonce=(.050, .013, .003), ambre=(.62, .17, .012), rides=.35, ech=1.0, lueur=.16, rug=.05):
    """Sirop noir très brillant ; attribut « mince » 0..1 : là où il est fin, la lumière passe et il devient ambré."""
    m = Mat(nom)
    p = pos(m, 1, False)
    b = m.bruit(p, .55 * ech, 3, .5, .8)
    f = m.bruit(p, 2.2 * ech, 2, .5, 1.2)
    bo = m.math("POWER", m.n("LayerWeight", .5, sortie=1), 3.0)
    k = m.math("ADD", m.attr("mince"), m.math("MULTIPLY", bo, .10), borne=True)
    c = m.melange(k, fonce, ambre)
    n = relief_(m, m.math("ADD", b, m.math("MULTIPLY", f, .25)), rides, .30 / ech)
    return m.fin(m.principe(c, rug, normale=n, spec=.6, Coat_Weight=1.0, Coat_Roughness=.03, emission=ambre, force=m.math("MULTIPLY", k, lueur)))


def melasse_simple(nom="mel_s", k=0.0):
    c = tuple(MIX(a, b, k) for a, b in zip((.060, .017, .004), (.62, .20, .02)))
    return uni(nom, c, .06, Coat_Weight=1.0, Coat_Roughness=.03, emission=0) if not k else uni(nom, c, .06, emission=.18 * k, Coat_Weight=1.0, Coat_Roughness=.03)


def brique(nom="brique", coul=(.62, .13, .055), c2=(.40, .075, .035), joint_=(.55, .42, .32), ech=1.0):
    m = Mat(nom)
    p = m.n("SeparateXYZ", m.n("TexCoord", sortie=3), sortie=None).outputs
    v = m.n("CombineXYZ", m.math("ADD", p[0], p[1]), p[2], 0.0)
    k = m.n("TexBrick", Vector=v, Color1=coul, Color2=c2, Mortar=joint_, Scale=1.0 * ech, Mortar_Size=.035, Brick_Width=.62, Row_Height=.26, sortie=None)
    a = m.bruit(m.n("TexCoord", sortie=3), .5, 4)
    c = m.melange(m.plage(a, .35, .7, 0, .35), k.outputs[0], tuple(x * .55 for x in coul))
    return m.fin(m.principe(c, .85, normale=relief_(m, k.outputs[1], .35, -.03)))


def paves(nom="paves", c1=(.25, .235, .24), c2=(.44, .40, .37), ech=3.6, mouille=.35):
    m = Mat(nom)
    p = pos(m, 1)
    q = m.n("Mapping", p, Scale=(1.0, 1.35, 1.0))
    e = m.n("TexVoronoi", Vector=q, Scale=ech, Randomness=.55, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    i = m.n("SeparateColor", m.n("TexVoronoi", Vector=q, Scale=ech, Randomness=.55, sortie=1), sortie=None).outputs[0]
    f = m.plage(e, .0, .16)
    c = m.melange(f, tuple(x * .42 for x in c1), m.melange(i, c1, c2))
    w = m.plage(m.bruit(p, .35, 4), .45, .62)
    return m.fin(m.principe(c, m.math("SUBTRACT", .62, m.math("MULTIPLY", w, mouille)), normale=relief_(m, f, .7, .06)))


def jour(expo=.36, zen=(.015, .17, .42), hor=(.52, .78, .84), nu=.42, sol_=(.5, .55, .42), lum=HIVER, contre=(.40, .62, 1.0), g=0.0, teinte=(1, .96, .90), bas=(.34, .30, .28), **k):
    rendu(expo)
    m, n = ciel(sol=sol_, zenith=zen, horizon=hor, bas=bas, nuages=nu, ech=.75, force=1.1, teinte_nuage=teinte, g=g, **k)
    soleil(lum[0], lum[1], lum[2], .025)
    d = lum[0]
    soleil((-d[0], -d[1], -.15), .9, contre, .4)
    return n


# ------------------------------------------------------------------ objets de 1919
def seau(coul=SEAU, plein=None, k=1.0):
    """Seau de tôle rouge, 30 cm de haut, origine au fond ; anse levée."""
    r, me = uni("tole_rouge", coul, .28, .15, Coat_Weight=.8), metal("zinc_s", (.80, .80, .80), .25, 0, .2)
    L = [revolution([(0, .0), (.105, .0), (.150, .30), (.143, .30), (.100, .012), (0, .012)], r, cotes=48), rond(.150, .010, me, n=48, cotes=8), rond(.112, .007, me, n=48, cotes=8), rond(.133, .006, me, n=48, cotes=8)]
    L[1].location, L[2].location, L[3].location = (0, 0, .30), (0, 0, .03), (0, 0, .17)
    a = np.linspace(0, np.pi, 25)
    L.append(tube(np.stack([.150 * np.cos(a), 0 * a, .27 + .19 * np.sin(a)], 1), .007, me, cotes=8))
    L.append(tube([(-.045, 0, .46), (0, 0, .462), (.045, 0, .46)], .016, bois("manche_s", (.55, .30, .12), (.35, .16, .05), 6), cotes=10))
    if plein is not None:
        L.append(revolution([(0, .262), (.06, .262), (.125, .258), (.136, .264)], plein, cotes=48))
    for o in L[:1]:
        pass
    return famille("seau", L)


def casquette_(b, coul=(.20, .13, .08)):
    m = uni("tweed" + b.racine.name, coul, .95)
    a = sphere((0, -.012, .222), .158, m, s=32)
    a.scale = (1.06, 1.08, .50)
    v = fuseau([(-.085, .125, .212), (0, .165, .205), (.085, .125, .212)], [.030, .040, .030], [.010, .012, .010], m, haut=(0, 0, 1))
    n = sphere((0, -.012, .300), .016, m, s=12)
    for o in (a, v, n):
        o.parent = b.tete
    for i in range(26):
        o = b.L[f"meche{i}"]
        if o.location.z > .20:
            o.hide_render = True
    return b


def moustache(b, coul=(.10, .045, .02), k=1.0):
    m = uni("moust" + b.racine.name, coul, .8)
    for s in (-1, 1):
        o = fuseau([(0, .152, .108), (s * .03 * k, .158, .104), (s * .062 * k, .140, .110), (s * .082 * k, .118, .128)], [.008, .016, .011, .004], [.008, .014, .010, .004], m, haut=(0, 0, 1))
        o.parent = b.tete
    return b


def ouvrier(nom="gus", gilet=MOUTARDE, pant=PETROLE, chev=(.16, .06, .02), peau_=(.84, .50, .32), casq=(.24, .14, .07), barbe_=True):
    """Le héros : gilet moutarde, chemise crème, casquette, moustache."""
    b = equipage(nom, chev, peau_, gilet=gilet, cravate=(.75, .04, .03))
    b.cravate.hide_render = True
    ma = uni(nom + "_pan2", pant, .7)
    for q in ("cuisseg", "cuissed", "tibiag", "tibiad"):
        b.L[q].data.materials[0] = ma
    bt = uni(nom + "_bout", (.92, .75, .35), .3, .5)
    for z in (.09, .15, .21):
        o = sphere((0, .122 if z < .2 else .108, z), .011, bt, s=12)
        o.parent = b.racine
    o = sphere((0, 0, -.035), .12, ma, s=24)                                  # fond de culotte
    o.scale, o.parent = (1.04, .96, .78), b.racine
    casquette_(b, casq)
    if barbe_:
        moustache(b, chev)
    return b


def main_(b, p, R, K, m):
    """Place d'une main dans le décor."""
    return np.array((R or rot()) @ Vector([float(x) for x in m])) * K + np.asarray(p, float)


def copie(o):
    n = bpy.data.objects.new(o.name, o.data)
    return lier(n)


def maison_b(w=5.2, d=6.0, et=3, coul=0, porte=(.05, .22, .20), bow=False, hz_=3.1):
    """Maison de brique de Boston : façade vers −y, pieds en z = 0, axe au milieu de la façade."""
    C = [((.62, .13, .055), (.40, .075, .035)), ((.72, .27, .10), (.52, .17, .06)), ((.50, .10, .07), (.32, .05, .04)), ((.80, .42, .20), (.62, .29, .12))][coul % 4]
    br = brique(f"brique{coul % 4}", *C)
    pi, vi, bl, no = uni("pierre_c", (.80, .72, .58), .8), uni("carreau", (.02, .07, .10), .06, .3, Coat_Weight=1), uni("chassis", (.92, .90, .84), .6), uni("fonte_n", (.03, .035, .04), .4, .5)
    h = et * hz_ + .5
    L = [boite((0, d / 2, h / 2), (w, d, h), br), boite((0, -.05, .30), (w + .06, .22, .60), pi, biseau=.02)]
    L += [boite((0, -.12, h - .05), (w + .25, .60, .28), pi, biseau=.04), boite((0, -.02, h - .38), (w + .05, .30, .14), pi)]
    for i in range(int(w / .42)):
        L.append(boite((-w / 2 + .24 + i * .42, -.20, h - .28), (.14, .30, .20), pi))
    nx = max(2, int(w / 1.65))
    for e in range(et):
        for i in range(nx):
            x, z = (i - (nx - 1) / 2) * w / nx, e * hz_ + 2.05
            if e == 0 and i == nx - 1:                                         # la porte et son perron
                L += [boite((x, -.06, 1.72), (1.15, .18, 2.35), pi, biseau=.03), boite((x, -.13, 1.62), (.88, .12, 2.05), uni(f"porte{coul}{porte[1]:.2f}", porte, .35, Coat_Weight=.5), biseau=.02), boite((x, -.16, 2.45), (.70, .10, .28), vi), sphere((x + .32, -.21, 1.55), .05, uni("laiton", (.95, .62, .15), .2, .9), s=12)]
                for k in range(3):
                    L.append(boite((x, -.28 - .27 * k, .48 - .17 * k), (1.5, .30, .17), pi, biseau=.02))
                continue
            L += [boite((x, -.03, z), (1.12, .12, 1.85), bl, biseau=.02), boite((x, -.075, z), (.92, .08, 1.65), vi), boite((x, -.11, z), (.92, .05, .07), bl), boite((x, -.11, z), (.06, .05, 1.65), bl), boite((x, -.10, z + 1.05), (1.35, .22, .26), pi, biseau=.02), boite((x, -.13, z - .98), (1.35, .28, .12), pi, biseau=.02)]
    for s in (-1, 1):
        L.append(boite((s * w * .32, d * .4, h + .75), (.9, .6, 1.5), br))
        L.append(boite((s * w * .32, d * .4, h + 1.5), (1.05, .75, .14), pi))
        for q in (-.2, .2):
            L.append(revolution([(.13, 0), (.10, .5), (.07, .5), (.10, 0)], uni("pot_c", (.78, .32, .15), .7), cotes=12))
            L[-1].location = (s * w * .32 + q, d * .4, h + 1.55)
    return fusion(L, "maison_b", lisse=False)


def tonneau():
    b, f = bois("douelle", (.50, .25, .09), (.28, .12, .04), 2.0, axe=2), uni("cercle_f", (.05, .05, .06), .4, .7)
    L = [revolution([(0, .03), (.25, .03), (.26, 0), (.30, .22), (.325, .45), (.30, .68), (.26, .90), (.25, .87), (0, .87)], b, cotes=24)]
    for z, r in ((.10, .283), (.30, .315), (.60, .315), (.80, .283)):
        L.append(revolution([(r, z - .03), (r + .012, z - .03), (r + .012, z + .03), (r, z + .03)], f, cotes=24))
    return fusion(L, "tonneau")


def caisse():
    b, c = bois("sapin_c", (.72, .46, .20), (.52, .30, .11), 1.5), bois("sapin_d", (.60, .36, .14), (.42, .22, .08), 1.5)
    L = [boite((0, 0, .35), (.84, .64, .64), b)]
    for s in (-1, 1):
        for z in (.08, .62):
            L += [boite((0, s * .33, z), (.90, .05, .12), c, biseau=.01), boite((s * .43, 0, z), (.05, .70, .12), c, biseau=.01)]
        for x in (-.39, .39):
            L.append(boite((x, s * .33, .35), (.12, .05, .5), c, biseau=.01))
    return fusion(L, "caisse", lisse=False)


def roue(r=.38, n=12, mat=None, larg=.07):
    b, no = mat or uni("rayon_b", (.80, .55, .18), .45, Coat_Weight=.4), uni("pneu", (.02, .02, .022), .75)
    L = [rond(r, larg * .62, no, n=40, cotes=10), rond(r * .86, larg * .34, b, n=40, cotes=8), sphere((0, 0, 0), r * .17, uni("laiton", (.95, .62, .15), .2, .9), s=14)]
    for i in range(n):
        a = i / n * 6.2832
        L.append(tube([(0, 0, 0), (r * .86 * math.cos(a), r * .86 * math.sin(a), 0)], larg * .17, b, cotes=6))
    o = fusion(L, "roue")
    co = lit_co(o)
    bouge(o, np.stack([co[:, 0], co[:, 2], co[:, 1]], 1))                          # axe selon y
    return o


def tacot(coul=(.02, .16, .20)):
    """Automobile des années 1910, 3,4 m, avant vers −x."""
    pe, no, la, cu = uni("laque_t", coul, .18, .1, Coat_Weight=1), uni("noir_t", (.02, .02, .024), .35, Coat_Weight=.5), uni("laiton", (.95, .62, .15), .2, .9), uni("cuir", (.42, .10, .04), .5)
    L = [boite((.45, 0, .95), (1.75, 1.20, .55), pe, biseau=.07), boite((-.85, 0, .95), (.95, .78, .52), pe, biseau=.09), boite((-1.35, 0, .95), (.10, .80, .62), la, biseau=.03), boite((-1.40, 0, .95), (.04, .66, .48), no), boite((0, 0, .62), (3.0, .74, .12), no, biseau=.02)]
    L += [boite((.05, 0, 1.30), (.55, 1.05, .20), cu, biseau=.06), boite((.30, 0, 1.52), (.16, 1.05, .48), cu, biseau=.06), boite((.95, 0, 1.30), (.55, 1.05, .20), cu, biseau=.06), boite((1.24, 0, 1.52), (.16, 1.05, .52), cu, biseau=.06)]
    L += [boite((.42, 0, 2.22), (2.0, 1.34, .09), no, biseau=.04)]
    for x in (-.42, 1.30):
        for s in (-1, 1):
            L.append(tube([(x, s * .60, 1.2), (x + .05, s * .62, 2.2)], .022, la, cotes=8))
    for s in (-1, 1):
        for x in (-1.10, 1.05):
            w = roue()
            w.location = (x, s * .68, .42)
            L.append(w)
            a = np.linspace(-.15, 3.3, 16)
            L.append(tube(np.stack([x - .52 * np.cos(a), np.full(16, s * .68), .44 + .50 * np.sin(a)], 1), .05, no, cotes=8))
        L.append(sphere((-1.46, s * .36, 1.02), .13, la, s=20))
        L.append(sphere((-1.53, s * .36, 1.02), .105, uni("phare_t", (1, .88, .55), .1, emission=2.0), s=18))
        L.append(boite((0, s * .68, .55), (1.3, .26, .05), no, biseau=.01))
    L.append(tube([(-.30, .25, 1.15), (-.02, .25, 1.55)], .02, no, cotes=8))
    return fusion(L, "tacot")


def charrette():
    """Charrette à bras chargée de tonneaux, 3 m."""
    b, r = bois("planche_ch", (.10, .32, .28), (.05, .20, .18), 1.0), uni("rouge_ch", (.80, .12, .04), .45, Coat_Weight=.4)
    L = [boite((0, 0, .92), (2.5, 1.35, .12), b, biseau=.02)]
    for s in (-1, 1):
        L += [boite((0, s * .66, 1.18), (2.5, .06, .30), b, biseau=.02), tube([(1.2, s * .45, .9), (2.5, s * .42, .55)], .045, r, cotes=8)]
        for x in (-.75, .75):
            w = roue(.50, 12, r, .09)
            w.location = (x, s * .80, .52)
            L.append(w)
    for x in (-.8, 0, .8):
        for y in (-.32, .32):
            t = tonneau()
            t.location = (x, y, .98)
            L.append(t)
    return fusion(L, "charrette")


def bec():
    """Réverbère à gaz, 3,6 m."""
    f, v = uni("fonte_v", (.02, .075, .06), .35, .5), uni("gaz", (1, .78, .36), .2, emission=3.0)
    L = [revolution([(0, 0), (.20, 0), (.20, .10), (.11, .30), (.09, .5), (.05, .7), (.045, 2.7), (.09, 2.75), (.045, 2.82), (.04, 3.0), (0, 3.0)], f, cotes=16), revolution([(.0, 3.0), (.12, 3.02), (.20, 3.5), (0, 3.5)], v, cotes=6), revolution([(.25, 3.5), (.10, 3.72), (.03, 3.85), (0, 3.9)], f, cotes=6)]
    for i in range(6):
        a = i / 6 * 6.2832
        L.append(tube([(.125 * math.cos(a), .125 * math.sin(a), 3.0), (.205 * math.cos(a), .205 * math.sin(a), 3.52)], .014, f, cotes=5))
    L.append(tube([(-.35, 0, 2.62), (.35, 0, 2.62)], .022, f, cotes=6))
    return fusion(L, "bec")


class Cuve:
    """La cuve : viroles de tôle rivetées, 15 m de haut, 27 m de large. a0, a1 : secteur montré en degrés (0 = vers +x, −90 = vers −y)."""

    def __init__(self, mat, R=13.7, H=15.0, a0=0.0, a1=360.0, toit=True, nr=7, nv=18, rivets=True, mat_r=None, echelle_=-70, riv=.075):
        self.R, self.H = R, H
        A0, A1 = math.radians(a0), math.radians(a1)
        n = max(8, int((A1 - A0) / 6.2832 * 220))
        a = np.linspace(A0, A1, n)
        P = []
        for k in range(nr):                                                    # chaque virole dépasse un peu de celle du dessus
            r = R + .05 * (k % 2 == 0)
            P += [(r, k * H / nr), (r, (k + 1) * H / nr)]
        P += [(R - .12, H), (R - .12, 0)]
        P = np.array(P)
        co = np.stack([P[:, :1] * np.cos(a), P[:, :1] * np.sin(a), P[:, 1:] * np.ones((1, n))], -1).reshape(-1, 3)
        self.L = [maillage("viroles", co, grille(n, len(P)), mat, lisse=False)]
        B, Q = [], []
        hk, da = H / nr, 6.2832 / nv
        for k in range(nr):
            for j in range(nv + 1):
                x = (j + .5 * (k % 2)) * da
                while x < A0:
                    x += 6.2832
                while x > A1 + 1e-6:
                    x -= 6.2832
                if x < A0:
                    continue
                r = R + .07
                b = boite((0, 0, 0), (.06, .34, hk - .02), mat)
                b.location, b.rotation_euler = (r * math.cos(x), r * math.sin(x), (k + .5) * hk), (0, 0, x)
                B.append(b)
                for z in np.arange(.22, hk, .36):
                    for s in (-1, 1):
                        Q.append(((r + .03) * math.cos(x + s * .10 / R), (r + .03) * math.sin(x + s * .10 / R), k * hk + z))
            for x in np.arange(A0, A1, .42 / R):
                for dz in (.10,):
                    Q.append(((R + .055) * math.cos(x), (R + .055) * math.sin(x), k * hk + dz))
        self.L.append(fusion(B, "couvre_joints", lisse=False))
        if rivets:
            s = sphere((0, 0, 0), riv, mat_r or mat, s=8)
            c = Copies(s, len(Q), "rivets", True)
            c.pose(np.array(Q))
            self.L.append(c.o)
        ce = np.linspace(A0, A1, n)
        for z, e in ((H, .14), (.08, .12)):
            self.L.append(tube(np.stack([(R + .06) * np.cos(ce), (R + .06) * np.sin(ce), np.full(n, z)], 1), e, mat_r or mat, cotes=8))
        if toit:
            co = np.stack([np.array([R + .25, R * .5, .01])[:, None] * np.cos(a), np.array([R + .25, R * .5, .01])[:, None] * np.sin(a), np.array([H, H + 1.3, H + 2.1])[:, None] * np.ones((1, n))], -1).reshape(-1, 3)
            self.L.append(maillage("toit_cu", co, grille(n, 3), mat_r or mat))
            self.L.append(revolution([(.7, H + 1.7), (.7, H + 2.8), (.95, H + 2.85), (0, H + 3.3)], mat_r or mat, cotes=24))
        if echelle_ is not None:
            x = math.radians(echelle_)
            u, v = V(math.cos(x), math.sin(x), 0), V(-math.sin(x), math.cos(x), 0)
            no = uni("fer_ech", (.08, .07, .07), .5, .4)
            E = [tube([u * (R + .35) + v * s + V(0, 0, 0), u * (R + .35) + v * s + V(0, 0, H + .8)], .05, no, cotes=6) for s in (-.3, .3)]
            E += [tube([u * (R + .35) - v * .3 + V(0, 0, z), u * (R + .35) + v * .3 + V(0, 0, z)], .035, no, cotes=6) for z in np.arange(.5, H + .7, .5)]
            self.L.append(fusion(E, "echelle"))
        self.o = famille("cuve", self.L)


def peinture_cuve(nom="cuve_m", coul=(.34, .10, .035), coulures=0.0, rug=.38):
    """Tôle peinte ; coulures 0..1 : longues traces brunes de mélasse qui a fui."""
    m = Mat(nom)
    p = m.n("TexCoord", sortie=3)
    q = m.n("SeparateXYZ", p, sortie=None).outputs
    an = m.math("MULTIPLY", m.math("ARCTAN2", q[1], q[0]), 13.7)
    v = m.n("CombineXYZ", an, m.math("MULTIPLY", q[2], .10), 0.0)
    b = m.bruit(p, .5, 5, .6)
    t = m.bruit(v, 1.5, 5, .65)
    c = m.melange(m.plage(b, .3, .75), coul, tuple(x * .66 for x in coul))
    c = m.melange(m.math("MULTIPLY", m.plage(t, .48, .72), .35), c, tuple(x * .45 for x in coul))
    r = rug
    if coulures:
        g = m.bruit(m.n("CombineXYZ", an, m.math("MULTIPLY", q[2], .05), 0.0), 1.1, 4, .6)
        k = m.math("MULTIPLY", m.plage(g, .56, .62), coulures)
        c = m.melange(k, c, (.13, .038, .010))
        r = m.math("SUBTRACT", rug, m.math("MULTIPLY", k, .26))
    return m.fin(m.principe(c, r, .1, normale=relief_(m, b, .08, .05), Coat_Weight=.3, Coat_Roughness=.2))


# ------------------------------------------------------------------ le sirop en mouvement
class Mur:
    """Vague de sirop vue de face, qui avance vers −y : elle s'enroule, épaisse, et goutte de sa crête."""
    PR = np.array([(16, .30), (10, .55), (5.5, .78), (3.0, .93), (1.3, 1.0), (.45, 1.0), (-.10, .965), (-.46, .87), (-.62, .72), (-.56, .64), (-.38, .66), (-.18, .66), (-.02, .55), (.03, .40), (-.06, .26), (-.28, .13), (-.62, .05), (-1.0, .015), (-1.25, .0)])

    def __init__(self, larg=14.0, nx=220, mat=None, gouttes=900, g=3, pendants=26, bords=False):
        ar = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(self.PR, axis=0).T))])
        self.ar, sp = ar, CubicSpline(ar, self.PR)
        s = np.concatenate([np.linspace(0, ar[4], 50, endpoint=False), np.linspace(ar[4], ar[-1], 170)])
        self.PY, self.PZ = sp(s).T
        self.X, self.S = np.meshgrid(np.linspace(-larg / 2, larg / 2, nx), s)
        self.larg = larg
        self.e = (lambda x: np.sqrt(np.clip(1 - np.abs(2 * x / larg) ** 3.2, 0, 1))) if bords else (lambda x: 1.0 + 0 * np.asarray(x, float))
        self.m = mat or mat_melasse()
        self.o = maillage("mur", np.zeros((nx * len(s), 3)), grille(nx, len(s)), self.m, attrs=("mince",))
        self.r = np.random.default_rng(g)
        self.g = Points("gouttes", gouttes, self.m)
        self.g.pc.attributes.new("mince", "FLOAT", "POINT")
        self.gk, self.gv = self.r.random((gouttes, 4)), self.r.normal(0, 1, (gouttes, 3))
        self.np_ = pendants
        self.pk = self.r.random((pendants, 4))
        self.cote, self.nz = 10, 16
        f = np.concatenate([grille(self.cote + 1, self.nz) + i * (self.cote + 1) * self.nz for i in range(pendants)])
        self.p = maillage("pendants", np.zeros((pendants * (self.cote + 1) * self.nz, 3)), f, self.m, attrs=("mince",))

    def lobes(self, X, S, t):
        return fbm(X * .30 + 3, S * .8 - t * .55, 3, 4) - .5, fbm(X * .95 + 7, S * 1.5 - t * .9, 3, 9) - .5

    def pose(self, t, yc, H, ride=1.0):
        X, S, PZ = self.X, self.S, self.PZ[:, None]
        a, b = self.lobes(X, S, t)
        bo = np.exp(-((S - self.ar[8]) / .30) ** 2)
        pied = SS(S, self.ar[14], self.ar[17])
        Hx = H * (1 + .20 * (fbm(X * .17 + t * .15, 0 * X + 2, 2, 5) - .5) * 2 * .6)
        sin_ = .55 * np.sin(X * .42 + 1) + .5 * (fbm(X * .35, 0 * X + t * .3, 2, 12) - .5) * 3
        Y = yc + self.PY[:, None] * H * .62 + sin_ + ride * (a * 1.5 * np.clip(PZ * 1.5, 0, 1) - bo * (1.6 * a + .7 * b) - pied * (2.6 * a + 1.2 * b))
        Z = PZ * Hx + ride * (.55 * a * (PZ > .05) + .30 * b * np.clip(PZ * 3, 0, 1) - bo * .9 * np.abs(b)) + .10 * np.sin(np.pi * pied) * (1 + 2 * b)
        ed = self.e(X)
        Y, Z = Y + (1 - ed) * 4.5, Z * ed
        self.Y, self.Z = Y, Z
        mi = np.clip(.62 * np.exp(-((S - self.ar[9]) / .10) ** 2) * (.6 + 1.8 * b) + .32 * np.clip(b * 2.4, 0, 1) * SS(S, self.ar[6], self.ar[8]) * (1 - SS(S, self.ar[11], self.ar[14])), 0, 1)
        bouge(self.o, np.stack([X, Y, Z], -1).reshape(-1, 3), mince=mi.ravel())
        # langues qui pendent de la lèvre
        k = int(np.argmin(np.abs(self.S[:, 0] - self.ar[9])))
        x0 = (self.pk[:, 0] - .5) * self.larg * .96
        ix = np.clip(((x0 / self.larg + .5) * (X.shape[1] - 1)).astype(int), 0, X.shape[1] - 1)
        ly, lz = Y[k, ix], Z[k, ix] + .25
        ln = H * (.06 + .24 * self.pk[:, 1] ** 2) * (.75 + .35 * np.sin(t * 2.2 + self.pk[:, 2] * 6))
        r0 = .10 + .16 * self.pk[:, 3]
        h = np.linspace(0, 1, self.nz)
        pr = np.where(h < .78, (1 - h / .78) ** 2 * 1.9 + .30, .30 + .50 * np.sin(np.clip((h - .78) / .22, 0, 1) * np.pi))
        pr[-1] = .01
        an = np.linspace(0, 2 * np.pi, self.cote + 1)
        R = r0[:, None] * pr[None]
        co = np.stack([x0[:, None, None] + R[..., None] * np.cos(an), ly[:, None, None] + .05 + R[..., None] * np.sin(an) + .06 * ln[:, None, None] * h[None, :, None], (lz[:, None] - ln[:, None] * h[None])[..., None] + 0 * an], -1)
        bouge(self.p, co.reshape(-1, 3), mince=np.repeat(np.tile(np.clip(h * .8, .10, .65), self.np_), self.cote + 1))
        ag = (self.gk[:, 0] + t * .8) % 1
        gx = (self.gk[:, 1] - .5) * self.larg
        gr = .025 + .16 * self.gk[:, 3] ** 4
        self.g.pose(np.stack([gx, yc - .36 * H - (1.0 + 3.6 * self.gk[:, 2]) * ag + .3 * self.gv[:, 1], H * .78 * self.e(gx) + .25 * self.gv[:, 2] + 2.0 * self.gk[:, 2] * ag - 6.5 * ag ** 2], 1), gr * (1 - .2 * ag), mince=.22)
        return self

    def oriente(self, p=(0, 0, 0), lacet=90):
        e = famille("mur_e", [self.o, self.g.o, self.p])
        e.matrix_world = mat4(p, rot(0, 0, lacet))
        return e

    def crete(self, x, k=6.5):
        i = int(np.clip((x / self.larg + .5) * (self.X.shape[1] - 1), 0, self.X.shape[1] - 1))
        j = int(np.argmin(np.abs(self.S[:, 0] - np.interp(k, np.arange(len(self.ar)), self.ar))))
        return V(x, self.Y[j, i], self.Z[j, i])


class Fil:
    """Filet de sirop : tuyau souple dont on redonne la ligne et l'épaisseur à chaque image."""

    def __init__(self, n=40, mat=None, cotes=12, nom="fil"):
        self.n, self.c = n, cotes
        self.a = np.linspace(0, 2 * np.pi, cotes + 1)
        self.o = maillage(nom, np.zeros((n * (cotes + 1), 3)), grille(cotes + 1, n), mat or mat_melasse(nom + "_m", ech=6, rides=.1), attrs=("mince",))

    def pose(self, P, r, mince=.5):
        P = np.asarray(P, float)
        D = np.gradient(P, axis=0)
        D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9
        ref = np.where(np.abs(D[:, 1:2]) < .9, [[0, 1.0, 0]], [[1.0, 0, 0]])
        U = np.cross(D, ref)
        U /= np.linalg.norm(U, axis=1)[:, None] + 1e-9
        W = np.cross(D, U)
        R = np.broadcast_to(np.asarray(r, float), (self.n,))[:, None, None]
        co = P[:, None] + R * (np.cos(self.a)[None, :, None] * U[:, None] + np.sin(self.a)[None, :, None] * W[:, None])
        bouge(self.o, co.reshape(-1, 3), mince=np.repeat(np.broadcast_to(np.asarray(mince, float), (self.n,)), self.c + 1))


def rue(L=70, y0=-12, larg=11.0, maisons=True, g=2, sauf=(), cols=None):
    """Rue pavée entre deux rangées de maisons de brique, selon y."""
    sol(paves(), 0, 120)
    tr = uni("trottoir_b", (.58, .52, .46), .85)
    for s in (-1, 1):
        boite((s * (larg / 2 + .6), y0 + L / 2, .09), (1.9, L, .18), tr, biseau=.03)
    if not maisons:
        return []
    M = [maison_b(5.2, 6, 3, 0, (.04, .22, .20)), maison_b(4.8, 6, 4, 1, (.55, .05, .04)), maison_b(5.4, 6, 3, 2, (.70, .42, .05)), maison_b(5.0, 6, 3, 3, (.05, .12, .30))]
    W = [5.2, 4.8, 5.4, 5.0]
    S = []
    for s in (-1, 1):
        y, i = y0, 0 if s < 0 else 2
        while y < y0 + L:
            k = i % 4
            o = copie(M[k])
            o.location = (s * (larg / 2 + 1.55), y + W[k] / 2, 0)
            o.rotation_euler = (0, 0, math.radians(90 if s < 0 else -90))
            S.append(o)
            y += W[k] + .04
            i += 1 if s < 0 else 3
    for m in M:
        m.hide_render = True
        m.location = (0, 0, -60)
    return S


COURSE = lambda t, f=2.6: (.5 + .5 * math.sin(t * f * 6.2832), abs(math.cos(t * f * 6.2832)))


# ------------------------------------------------------------------ 1 : la vague
def vague(d):
    """Une rue de Boston ; un mur de sirop noir de 8 mètres fonce sur un homme qui court avec son seau rouge."""
    jour(.42, nu=.35, lum=((-.50, .62, -.55), 4.2, (1, .90, .74)), sol_=(.6, .7, .35), zen=(.01, .20, .46), hor=(.62, .86, .88))
    soleil((.35, .80, -.45), 2.2, (1, .86, .66), .05)
    rue(60, -9)
    m = Mur(12.2, 240, mat_melasse(rides=.45))
    for x in (-4, 4):
        panneau((x, -9, 9), (0, 6, 4), 2.2, 420, (1, .95, .88), 3.0)
    be = bec()
    L = []
    for x, y in ((-5.0, 1.0), (5.0, 4.0)):
        o = copie(be)
        o.location = (x, y, .18)
        L.append(o)
    be.location = (0, 0, -60)
    ta = tacot((.02, .30, .34))
    b, se = ouvrier(), seau()
    To, Ca = Copies(tonneau(), 5, "tonneaux", True), Copies(caisse(), 4, "caisses")
    r = np.random.default_rng(5)
    E = Eclats(90, bois("debris_b", (.62, .38, .16), (.40, .22, .08), 2), forme="bloc", g=6)
    E.B[:, :, 0] *= 4.0
    E.B[:, :, 2] *= .35
    ek = r.random((90, 4))
    F = Fumee(60, (.92, .84, .72), .30, .35, .6, g=4)
    c = Camera(24)

    def image(t):
        u = t / d
        yc, H = 11.6 - 6.4 * u ** 1.1, 7.8 + .6 * u
        m.pose(t, yc, H)
        # lui : il court vers nous et se retourne
        y = -1.9 - .5 * u
        s_, h_ = math.sin(t * 2.7 * 6.2832), abs(math.cos(t * 2.7 * 6.2832))
        k = (s_ + 1) / 2
        M = mele("court1", "court2", k)
        R = rot(10, 4 * s_, 180 + 6)
        p = V(-.25 + .15 * u, y, .40 * KH + .07 * h_)
        M = (V(-.34, .10 + .10 * s_, .34), V(.30, .02 - .14 * s_, .02), M[2], M[3])
        v = SS(t, .55, .85) * (1 - SS(t, 1.75, 2.05))
        b.pose(p, R, KH, M, bouche=.95, yeux=1.35, sourcil=1, regard=(-.7 * v, .35 * v), tete=(-6, 0, 42 * v))
        q = main_(b, p, R, KH, M[1])
        se.matrix_world = mat4(q + V(0, .03, -.52 * 1.1), rot(28 * s_, 10, 0), 1.25)
        # ce qu'elle pousse devant elle
        a = np.arange(5)
        To.pose(np.stack([np.array([-4.2, -1.9, 2.9, 4.4, 1.2]), yc - .62 * H - .8 - 1.2 * r0(a), .33 + 1.5 * np.abs(np.sin(t * 5 + a * 1.9)) * np.exp(-.0 * t)], 1), np.tile([1.0, .25, 0], (5, 1)), t * 7 + a, 1.0)
        a = np.arange(4)
        Ca.pose(np.stack([np.array([-3.0, .2, 3.9, 2.0]), yc - .60 * H - .3 - .9 * r0(a + 7), .6 + 1.2 * np.abs(np.sin(t * 4 + a * 2.3))], 1), np.tile([.8, .5, .3], (4, 1)), t * 5 + a * 2, 1.0)
        q = (ek[:, 0] + t * .9) % 1
        E.pose(np.stack([(ek[:, 1] - .5) * 11.5, yc - .58 * H - 2.5 * q, .2 + 4.2 * ek[:, 2] * np.sin(np.pi * q)], 1), t * 9 + ek[:, 3] * 9, .10 + .22 * ek[:, 3] ** 2)
        ta.matrix_world = mat4((3.1, yc - .70 * H - .3, 1.1 + .25 * math.sin(t * 6)), rot(24 * math.sin(t * 3 + 1), -26, 62 + 20 * u), 1.0)
        fr = (ek[:60, 1] - .5) * 12
        ag = (ek[:60, 2] + t * .9) % 1
        F.p.pose(np.stack([fr, yc - .60 * H - 1.5 * ag, .3 + 1.3 * ag], 1), .35 + .7 * ag, op=.22 * np.sin(np.pi * ag))
        pose_cam(c, t, (0, (.35, -6.3, 1.25), (-.05, 3, 2.1), 25), (d, (.15, -6.2, 1.05), (0, 3, 2.25), 23.5), tremble=.5 + .9 * u)
        return dict(haut=tuple(m.crete(-2.0)), toi=tuple(p + V(0, 0, 1.2)), bas=(-2.0, yc - .6 * H, 0))
    return image


def r0(a):
    return (np.sin(np.asarray(a, float) * 127.1 + 3.3) * 43758.5453) % 1


# ------------------------------------------------------------------ 2 : plus vite que le meilleur sprinteur
def coureur():
    b = Bonhomme("sprint", (.0, .55, .58), "aventurier", peau=(.42, .21, .11), cheveux=(.02, .012, .01))
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    p = b.mats["peau"]
    for q in ("brasg", "brasd", "avantg", "avantd", "poignetg", "poignetd", "tibiag", "tibiad"):
        b.L[q].data.materials[0] = p
    o = uni("short", (.95, .30, .02), .6)
    for q in ("cuisseg", "cuissed", "botteg", "botted", "ceinture"):
        b.L[q].data.materials[0] = o
    a = np.linspace(0, 6.2832, 41)
    t = tube(np.stack([.150 * np.cos(a), .146 * np.sin(a), np.full(41, .228)], 1), .016, o, cotes=8)
    t.parent = b.tete
    return b


def foule(x0, x1, y, rangs=7, g=4, n=34):
    """Gradins remplis de têtes et de manteaux colorés."""
    r = np.random.default_rng(g)
    L = [boite(((x0 + x1) / 2, y + k * .95, .55 + k * .62), (x1 - x0, .95, 1.1 + 0 * k), bois("gradin", (.60, .36, .16), (.42, .22, .09), .5)) for k in range(rangs)]
    C = ((.85, .10, .05), (.95, .62, .05), (.02, .42, .48), (.92, .88, .78), (.12, .16, .38), (.90, .38, .10))
    P = [(x0 + (i + .5 + .3 * r.uniform(-1, 1)) * (x1 - x0) / n, y + k * .95 - .1, 1.1 + k * .62, r.integers(0, 6), r.random()) for k in range(rangs) for i in range(n) if r.random() < .9]
    P = np.array(P)
    G = []
    for c in range(6):
        q = P[P[:, 3] == c]
        o = fuseau([(0, 0, .1), (0, 0, .62)], [.20, .13], [.16, .11], uni(f"manteau{c}", C[c], .8), cotes=10, n=6, haut=(0, 1, 0))
        m = Copies(o, len(q), "manteaux", True)
        t = Copies(sphere((0, 0, .83), .17, uni("teint", (.80, .48, .32), .6), s=10), len(q), "tetes", True)
        h = Copies(sphere((0, .02, .93), .165, uni(f"chapeau{c}", C[(c + 2) % 6], .8), s=10), len(q), "chapeaux", True)
        G.append((q, m, t, h))

    def anime(t, f=1.0):
        for q, m, tt, h in G:
            z = q[:, :3] + np.stack([0 * q[:, 0], 0 * q[:, 0], .16 * f * np.abs(np.sin(t * 7 + q[:, 4] * 9))], 1)
            m.pose(z), tt.pose(z), h.pose(z)
    return anime


def sprint(d):
    """Au stade, le meilleur sprinteur du monde à fond ; dans le couloir d'à côté, la mélasse le double, le seau rouge sur la crête."""
    jour(.40, nu=.5, zen=(.10, .13, .50), hor=(1.0, .62, .42), sol_=(-.5, .7, .25), lum=((.45, .60, -.55), 4.6, (1, .86, .66)), teinte=(1, .80, .72), contre=(.55, .60, 1.0))
    soleil((-.35, .80, -.35), 1.6, (1, .90, .80), .1)
    sol(uni("pelouse", (.10, .34, .07), .9), -.02, 200)
    pi = Mat("piste")
    pi.fin(pi.principe(pi.melange(pi.plage(pi.bruit(pos(pi), 30, 3, .7), .3, .7), (.66, .11, .05), (.84, .19, .08)), .8))
    boite((0, 4, .0), (300, 14, .04), pi.m)
    bl = uni("ligne_b", (.95, .94, .90), .6)
    for y in (-2.6, -1.0, .75, 11):
        boite((0, y, .025), (300, .07, .012), bl)
    an = foule(-16, 18, 14.5)
    m = Mur(9.0, 170, mat_melasse(rides=.45), gouttes=700, pendants=22, bords=True)
    e = m.oriente()
    b, se = coureur(), seau()
    Fi = __import__("avion").Filantes(70, boite_=(18, 9, 7), em=1.8, coul=(1, .95, .85), g=5)
    F = Fumee(40, (.90, .45, .30), .4, .35, 2.0, g=5)
    T_ = Copies(boite((0, 0, 0), (.07, 1.1, .012), bl), 40, "reperes")
    c = Camera(24)

    def image(t):
        an(t)
        V0 = 11.5
        x = V0 * t
        # front de la vague dans le repère du coureur
        xf = -4.2 + 7.4 * SS(t, -.25, 1.75)
        m.pose(t, 0, 7.6)
        e.matrix_world = mat4((x + xf, 6.1, 0), rot(0, 0, 90))
        ph = t * 2.9 * 6.2832
        s_, h_ = math.sin(ph), abs(math.cos(ph))
        M = mele("court1", "court2", (s_ + 1) / 2)
        M = tuple(V(q[0], q[1] * 1.5, q[2] + (.06 if i < 2 else 0)) for i, q in enumerate(M))
        v = SS(t, .35, .65)
        p = V(x, .0, .40 * KH + .10 * h_)
        b.pose(p, rot(16, 0, -90), KH * 1.05, M, bouche=.35 + .6 * v, yeux=1.05 + .45 * v, sourcil=-.5 + 1.5 * v, regard=(-.9 * v, .3 * v), tete=(4, 0, 50 * v))
        cr = m.crete(1.2, 6.2)
        q = np.array(e.matrix_world @ Vector(cr))
        se.matrix_world = mat4(q + V(0, 0, .15 + .15 * math.sin(t * 9)), rot(14 * math.sin(t * 6), -18, 0), 2.6)
        Fi.pose(t, 30, c=(x, 1, 2.6), op=.45, l=2.0, vide=0)
        F.jet((x - .25, 0, .1), (-3.0, 0, .8), t, .5, .08, .35, .8, .25)
        k = np.arange(40)
        T_.pose(np.stack([np.floor(x / 2.5) * 2.5 + (k % 20 - 10) * 2.5, np.where(k < 20, -1.8, -.1), np.full(40, .035)], 1))
        pose_cam(c, t, (0, (x + 2.9, -4.3, .95), (x - .5, 3, 2.0), 23), (d, (x + 1.9, -4.6, 1.05), (x + .1, 3, 2.15), 23), tremble=.9)
        return dict(toi=tuple(p + V(0, 0, 1.0)), vague=(x + xf, 4, 7))
    return image


# ------------------------------------------------------------------ 3 : la cuve
def viaduc(L=80, y=0.0, h=6.2, pas=8.0, x0=0.0):
    """Métro aérien : piliers et poutres rivetées, selon x."""
    f = peinture("vert_metro", (.06, .20, .15), .4)
    bo = bois("traverse", (.30, .17, .08), (.18, .09, .04), 1)
    G = []
    for i in range(int(L / pas) + 1):
        x = x0 - L / 2 + i * pas
        for s in (-1, 1):
            G += [boite((x, y + s * 1.5, h / 2), (.34, .34, h), f), boite((x, y + s * 1.5, .15), (.7, .7, .3), f)]
            G.append(tube([(x, y + s * 1.5, h - 1.5), (x + 1.2, y + s * 1.5, h - .1)], .08, f, cotes=6))
            G.append(tube([(x, y + s * 1.5, h - 1.5), (x - 1.2, y + s * 1.5, h - .1)], .08, f, cotes=6))
        G.append(boite((x, y, h - .2), (.3, 3.4, .4), f))
    for s in (-1, 1):
        G += [boite((x0, y + s * 1.5, h + .30), (L, .16, .70), f), boite((x0, y + s * 1.5, h + .66), (L, .34, .07), f), boite((x0, y + s * 1.5, h - .04), (L, .34, .07), f), boite((x0, y + s * .72, h + .80), (L, .08, .14), metal("rail", (.6, .6, .62), .3))]
        for k in range(int(L / 1.0)):
            G.append(boite((x0 - L / 2 + k, y + s * 1.60, h + .30), (.07, .06, .62), f))
    for k in range(int(L / .8)):
        G.append(boite((x0 - L / 2 + k * .8, y, h + .68), (.28, 3.4, .12), bo))
    return fusion(G, "viaduc", lisse=False)


def rame(coul=(.80, .30, .03)):
    """Voiture du métro aérien, 9 m, bois verni ; roues à z = 0."""
    c, cr, vi, no, la = uni("bois_rame", coul, .3, Coat_Weight=.8), uni("creme_r", CREME, .5), uni("vitre_r", (1, .80, .45), .1, emission=.8), uni("noir_r", (.03, .03, .035), .5), uni("laiton", (.95, .62, .15), .2, .9)
    L = [boite((0, 0, 1.25), (9, 2.5, 1.3), c, biseau=.06), boite((0, 0, 2.25), (8.9, 2.4, .95), cr), boite((0, 0, 2.95), (9.3, 2.75, .28), no, biseau=.10), boite((0, 0, 3.18), (7.8, 1.5, .30), c, biseau=.06), boite((0, 0, .50), (8.6, 2.1, .25), no)]
    for s in (-1, 1):
        for i in range(8):
            L.append(boite((-3.72 + i * 1.063, s * 1.21, 2.25), (.78, .06, .72), vi, biseau=.02))
        L.append(boite((0, s * 1.27, 1.62), (8.9, .03, .07), la))
        L += [boite((s * 4.47, 0, 2.25), (.06, 1.7, .70), vi), sphere((s * 4.56, 0, 1.35), .20, uni("fanal", (1, .9, .6), .1, emission=5), s=18)]
        for x in (-3.1, -1.9, 1.9, 3.1):
            o = revolution([(0, -.06), (.36, -.06), (.36, .06), (0, .06)], no, cotes=20)
            o.location, o.rotation_euler = (x, s * .72, .36), (math.pi / 2, 0, 0)
            L.append(o)
    return fusion(L, "rame")


def eau_port(z=-1.2, t_=160):
    m = Mat("port")
    p = pos(m)
    b = m.bruit(m.n("Mapping", p, Scale=(.35, 1, 1)), .8, 4, .6, .4)
    m.fin(m.principe(m.melange(m.plage(b, .35, .7), (.005, .13, .20), (.03, .38, .44)), .12, normale=relief_(m, b, .5, .3)))
    return sol(m.m, z, t_)


def boston(d, ouvre=1.50):
    """Le port de Boston : la cuve géante ; son devant s'ouvre comme une boîte : elle est pleine à ras bord de sirop noir."""
    n = jour(.40, nu=.5, zen=(.01, .22, .46), hor=(.95, .80, .58), sol_=(.7, .6, .28), lum=((.50, .62, -.50), 4.8, (1, .88, .70)))
    eau_port()
    boite((0, -12, -.6), (150, 75, 1.2), paves(ech=1.4))
    br = peinture_cuve()
    Cuve(br, a0=-22, a1=202, echelle_=None)
    av = Cuve(br, a0=-158, a1=-22, toit=False, echelle_=-52)
    sir = mat_melasse("sirop", rides=.25, ech=.5)
    a = np.linspace(0, 2 * np.pi, 241)
    z = np.linspace(0, 1, 60)
    A, Z = np.meshgrid(a, z)
    si = maillage("gelee", np.zeros((A.size, 3)), grille(241, 60), sir, attrs=("mince",))
    de = maillage("dessus", np.zeros((241 * 12, 3)), grille(241, 12), sir, attrs=("mince",))
    vi = viaduc(150, 21, 6.2, 8)
    ra = [rame(), rame()]
    M = [maison_b(5.2, 6, 3, 0, (.04, .22, .20)), maison_b(4.8, 6, 4, 1, (.55, .05, .04)), maison_b(5.4, 6, 3, 3, (.70, .42, .05))]
    for i in range(26):
        o = copie(M[i % 3])
        x = -66 + i * 5.3
        o.location = (x, 27 + 3 * ((i * 7) % 3 == 0), 0)
    for m in M:
        m.location = (0, 0, -80)
    To, be = tonneau(), bec()
    r = np.random.default_rng(8)
    T_ = Copies(To, 22, "tonneaux", True)
    P = [(-9 + .68 * i, -17.6 + .1 * (i % 2), 0) for i in range(5)] + [(-8.66 + .68 * i, -17.6, .9) for i in range(4)] + [(-8.3 + .68 * i, -17.6, 1.8) for i in range(3)] + [(8 + .7 * i, -18.5, 0) for i in range(4)] + [(8.35 + .7 * i, -18.5, .9) for i in range(3)] + [(12, -22, 0), (-12, -24, 0), (11.2, -22.6, 0)]
    T_.pose(np.array(P))
    for x, y in ((-7.5, -23), (7.5, -23)):
        o = copie(be)
        o.location = (x, y, 0)
    be.location = (0, 0, -80)
    ch = charrette()
    ch.matrix_world = mat4((6.2, -25, 0), rot(0, 0, 205), 1.1)
    b, se = ouvrier(), seau()
    f = Fil(26, mat_melasse("fil_m", ech=5, rides=.1))
    c = Camera(30)
    Rm = 13.45

    def image(t):
        u = BACK(LI(t, ouvre, ouvre + .55))
        av.o.matrix_world = mat4((0, -2.5 * u, 24 * u + 6 * LI(t, ouvre + .5, d)), rot(-6 * u, 0, 0))
        w = max(0, t - ouvre)
        tr = .22 * math.exp(-1.6 * w) * math.sin(w * 15) * (w > 0)
        k = Z
        ra_ = Rm * (1 + .012 * np.sin(k * 5 + t * 2) * (w > 0)) + tr * np.sin(k * np.pi) * 1.4 + .30 * (fbm(A * 3, k * 4 - t * .2, 3, 5) - .5) * min(1, w * 2)
        H = 14.3
        bouge(si, np.stack([ra_ * np.cos(A), ra_ * np.sin(A), k * H], -1).reshape(-1, 3), mince=np.clip(.10 + .35 * k ** 6, 0, 1).ravel())
        q = np.linspace(1, 0, 12)
        Q = np.stack([q[:, None] * ra_[-1] * np.cos(a), q[:, None] * ra_[-1] * np.sin(a), H + .20 * np.sin(q[:, None] * 9 - t * 5) * abs(tr) * 3 + 0 * a], -1)
        bouge(de, Q.reshape(-1, 3), mince=np.full(Q.shape[0] * Q.shape[1], .12))
        for i, o in enumerate(ra):
            o.matrix_world = mat4((-38 + 9.0 * t - 9.4 * i, 21, 7.07))
        # il recule d'un pas quand la cuve s'ouvre, puis touche du doigt
        g = SS(t, ouvre, ouvre + .3) * (1 - SS(t, 2.3, 2.7))
        to = SS(t, 2.75, 3.05)
        ti = SS(t, 3.25, 3.75)
        y = -15.45 - .55 * g - .30 * ti
        x = -.9
        p = V(x, y, .392 * KH)
        M_ = mele(mele("debout", "victoire", .7 * g), ((-.20, .03, .06), (.16, .30, .27), (-.085, .02, -.33), (.085, 0, -.33)), to)
        R_ = rot(-8 * g, 0, -28 - 20 * ti)
        b.pose(p, R_, KH, M_, bouche=.2 + .6 * g + .4 * ti, yeux=1.0 + .4 * g, sourcil=.2 + .8 * g, regard=(-.2, .4 * (1 - to)), tete=(-22 * (1 - to) + 2, 0, 35 * ti))
        h = main_(b, p, R_, KH, V(*M_[1]) + V(.01, .05, 0))
        s0 = V(h[0] + .0, -math.sqrt(Rm ** 2 - h[0] ** 2) + .25, h[2])
        uu = np.linspace(0, 1, 26)
        on = float(t > 3.0)
        L = s0 + (h - s0) * uu[:, None] - V(0, 0, 1) * (.20 * ti * np.sin(np.pi * uu) ** 1.0)[:, None]
        f.pose(L if on else L * 0 - V(0, 0, 50), .035 + .10 * (1 - uu) ** 3 + .02 * uu ** 4 - .016 * ti * np.sin(np.pi * uu), .5)
        se.matrix_world = mat4((x + .75, -16.3, 0), rot(0, 0, 30), 1.5)
        pose_cam(c, t, (0, (-13, -62, 15), (1, 0, 9.0), 34), (1.45, (-8, -52, 9.5), (0, 0, 7.8), 33), (2.5, (1.9, -22.6, 1.55), (-.3, -13, 3.1), 27), (d, (1.5, -21.0, 1.45), (-.45, -13, 2.6), 27), tremble=.25 + 1.5 * math.exp(-4 * w) * (w > 0))
        return dict(cuve=(0, -13, 15.5), toi=tuple(p + V(0, 0, 1.2)), sirop=(3.0, -13, 4.5))
    return image


# ------------------------------------------------------------------ 4 : plus lourd que la tour Eiffel
def bascule(d, tombe=.10):
    """Une planche posée sur le seau rouge géant : la cuve tombe d'un côté, la tour Eiffel s'envole de l'autre."""
    rendu(.42)
    studio(haut=(.85, .30, .22), bas=(.98, .60, .38), amb=(1, .86, .76), force=.75, lueur=(.35, .22, .10), centre=(0, 1, .25), large=1.5)
    soleil((.45, .55, -.70), 4.2, (1, .92, .80), .04)
    soleil((-.7, .3, -.2), 1.3, (.55, .75, 1), .3)
    sol(uni("fond_s", (.92, .42, .26), .85), 0, 200)
    se = seau(k=1)
    se.matrix_world = mat4((0, 0, 1.75), rot(180, 0, 0), 5.8)
    for o in se.children:
        if o.name.startswith("tube") and o.data.vertices and max(v.co.z for v in o.data.vertices) > .40:
            o.hide_render = True
    pl = famille("planche", [boite((0, 0, 0), (7.2, 1.35, .20), bois("planche_b", (.70, .42, .17), (.50, .27, .10), .5), biseau=.04)])
    cu = Cuve(peinture_cuve("cuve_p", (.36, .11, .04)), echelle_=-60)
    tr = Tour()
    F = Fumee(70, (1, .88, .76), .5, .35, 1.2, g=4)
    b = ouvrier()
    c = Camera(30)

    def image(t):
        e = t - tombe
        ch = LI(t, 0, tombe + .06)
        an = MIX(-15, 15, BACK(LI(e, .04, .22)) if e > .04 else 0)                # + : la gauche (cuve) descend
        R = rot(0, -an, 0)
        C = V(0, 0, 1.90)
        pl.matrix_world = mat4(C, R)
        g = C + np.array(R @ Vector((-2.35, 0, .10)))
        z0 = 3.2 * (1 - ch) ** 1.2 if e < .06 else 0
        sq = 1 - .10 * math.exp(-7 * max(0, e - .06)) * math.cos(22 * max(0, e - .06)) * (e > .06)
        cu.o.matrix_world = mat4(g + V(0, 0, z0), R) @ Matrix.Diagonal((.088 * (2 - sq), .088 * (2 - sq), .125 * sq, 1))
        f = max(0, e - .14)
        dr = C + np.array(R @ Vector((2.55, 0, .10)))
        pt = dr + V(-1.15 * f, 0, 7.4 * f - 3.6 * f * f)
        tr.pose(mat4(pt, rot(0, -an + 250 * f * .55, 20), 4.3), -.35 * math.exp(-5 * f) * (f > 0))
        q = C + np.array(R @ Vector((-.75, -.35, .10)))
        b.pose(q + V(0, 0, .392 * .95), R @ rot(0, 0, 180 - 20), .95, mele("debout", "victoire", SS(e, .1, .3)), bouche=.3 + .6 * SS(e, .1, .3), yeux=1.3, regard=(-.6, .6), sourcil=.8, tete=(-14 * SS(e, .2, .5), 0, -20))
        F.eclate((-2.4, -.3, .2), e - .16, 2.6, .2, .8, .8, 1.1, .2, .35)
        pose_cam(c, t, (0, (.3, -13.2, 3.4), (0, 0, 4.1), 30), (d, (-.3, -14.0, 3.2), (0, 0, 4.7), 30), tremble=.2 + 2.2 * math.exp(-5 * max(0, e - .15)) * (e > .15))
        return dict(cuve=tuple(g + V(0, 0, 2.4)), tour=tuple(pt + V(0, 0, 2)))
    return image


SCENES = dict(vague=vague, sprint=sprint, boston=boston, bascule=bascule)
