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
    return m.fin(m.principe(c, rug, normale=n, spec=.45, Coat_Weight=.55, Coat_Roughness=.03, emission=ambre, force=m.math("MULTIPLY", k, lueur)))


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


def tacot(coul=(.02, .16, .20), toit=True):
    """Automobile des années 1910, 3,4 m, avant vers −x."""
    pe, no, la, cu = uni("laque_t", coul, .18, .1, Coat_Weight=1), uni("noir_t", (.02, .02, .024), .35, Coat_Weight=.5), uni("laiton", (.95, .62, .15), .2, .9), uni("cuir", (.42, .10, .04), .5)
    L = [boite((.45, 0, .95), (1.75, 1.20, .55), pe, biseau=.07), boite((-.85, 0, .95), (.95, .78, .52), pe, biseau=.09), boite((-1.35, 0, .95), (.10, .80, .62), la, biseau=.03), boite((-1.40, 0, .95), (.04, .66, .48), no), boite((0, 0, .62), (3.0, .74, .12), no, biseau=.02)]
    L += [boite((.05, 0, 1.30), (.55, 1.05, .20), cu, biseau=.06), boite((.30, 0, 1.52), (.16, 1.05, .48), cu, biseau=.06), boite((.95, 0, 1.30), (.55, 1.05, .20), cu, biseau=.06), boite((1.24, 0, 1.52), (.16, 1.05, .52), cu, biseau=.06)]
    if toit:
        L += [boite((.42, 0, 2.22), (2.0, 1.34, .09), no, biseau=.04)]
    for x in (-.42, 1.30) if toit else ():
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
    F = Fumee(30, (.92, .84, .72), .30, .35, .6, g=4)
    c = Camera(24)

    def image(t):
        u = t / d
        yc, H = 11.4 - 2.9 * u ** 1.1, 7.8 + .4 * u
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
        fr = (ek[:30, 1] - .5) * 12
        ag = (ek[:30, 2] + t * .9) % 1
        F.p.pose(np.stack([fr, yc - .60 * H - 1.5 * ag, .3 + 1.3 * ag], 1), .35 + .7 * ag, op=.22 * np.sin(np.pi * ag))
        pose_cam(c, t, (0, (.35, -5.9, 1.25), (-.02, 3, .95), 26), (d, (.15, -5.8, 1.10), (.05, 3, 1.25), 23.5), tremble=.5 + .9 * u)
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
        xf = -5.0 + 6.6 * LI(t, -.1, 2.0) ** .8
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
def viaduc(L=80, y=0.0, h=6.2, pas=8.0, x0=0.0, seg=0):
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
    no_ = seg or 1
    xs = [x0 - L / 2 + (i + .5) * L / no_ for i in range(no_)]
    for s, x0_ in ((s, x) for s in (-1, 1) for x in xs):
        l = L / no_
        G += [boite((x0_, y + s * 1.5, h + .30), (l, .16, .70), f), boite((x0_, y + s * 1.5, h + .66), (l, .34, .07), f), boite((x0_, y + s * 1.5, h - .04), (l, .34, .07), f), boite((x0_, y + s * .72, h + .80), (l, .08, .14), metal("rail", (.6, .6, .62), .3))]
    for s in (-1, 1):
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
    n = jour(.40, nu=.5, zen=(.004, .20, .40), hor=(.30, .66, .68), sol_=(-.7, -.6, .4), lum=((.50, .62, -.50), 4.8, (1, .88, .70)))
    eau_port()
    panneau((-9, -34, 16), (0, -12, 7), 5, 3800, (1, .93, .84), 3)
    panneau((11, -32, 12), (4, -12, 5), 2.5, 1500, (1, .93, .84), 4)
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
    ch.matrix_world = mat4((5.4, -33, 0), rot(0, 0, 205), 1.15)
    ta = tacot((.55, .05, .04))
    ta.matrix_world = mat4((-5.6, -32, 0), rot(0, 0, 155), 1.15)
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
        ra_ = Rm * (1 + .012 * np.sin(k * 5 + t * 2) * (w > 0)) + tr * np.sin(k * np.pi) * 1.4 + (1.1 * (fbm(A * 7, k * 1.5 + t * .25, 3, 5) - .5) * (1 - .6 * k) + .5 * (fbm(A * 22, k * 2.2 + t * .5, 2, 8) - .5)) * min(1, w * 2)
        H = 14.3
        bouge(si, np.stack([ra_ * np.cos(A), ra_ * np.sin(A), k * H], -1).reshape(-1, 3), mince=np.clip(.04 + .35 * k ** 8 + 1.1 * (fbm(A * 22, k * 2.2 + t * .5, 2, 8) - .56), 0, .8).ravel())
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
        pose_cam(c, t, (0, (-9, -50, 5.5), (0, 0, 8.6), 31), (1.45, (-5, -43, 3.6), (0, 0, 8.0), 30), (2.5, (1.9, -22.6, 1.55), (-.3, -13, 3.1), 27), (d, (1.5, -21.0, 1.45), (-.45, -13, 2.6), 27), tremble=.25 + 1.5 * math.exp(-4 * w) * (w > 0))
        return dict(cuve=(0, -13, 15.5), toi=tuple(p + V(0, 0, 1.2)), sirop=(3.0, -13, 4.5))
    return image


# ------------------------------------------------------------------ 4 : plus lourd que la tour Eiffel
def bascule(d, tombe=.10):
    """Une planche posée sur le seau rouge géant : la cuve tombe d'un côté, la tour Eiffel s'envole de l'autre."""
    rendu(.42)
    studio(haut=(.01, .26, .34), bas=(.04, .50, .52), amb=(.80, .95, 1), force=.6, lueur=(.10, .30, .26), centre=(0, 1, .25), large=1.5)
    soleil((.45, .55, -.70), 4.2, (1, .92, .80), .04)
    soleil((-.7, .3, -.2), 1.3, (.55, .75, 1), .3)
    sol(uni("fond_s", (.02, .38, .42), .8), 0, 200)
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
        g = C + np.array(R @ Vector((-2.1, 0, .10)))
        z0 = 3.2 * (1 - ch) ** 1.2 if e < .06 else 0
        sq = 1 - .10 * math.exp(-7 * max(0, e - .06)) * math.cos(22 * max(0, e - .06)) * (e > .06)
        cu.o.matrix_world = mat4(g + V(0, 0, z0), R) @ Matrix.Diagonal((.098 * (2 - sq), .098 * (2 - sq), .150 * sq, 1))
        f = max(0, e - .14)
        dr = C + np.array(R @ Vector((2.55, 0, .10)))
        pt = dr + V(-1.9 * f, 0, 5.2 * f - 2.4 * f * f)
        tr.pose(mat4(pt, rot(0, -an + 62 * f, 20), 4.3), -.35 * math.exp(-5 * f) * (f > 0))
        q = C + np.array(R @ Vector((-.28, -.35, .10)))
        b.pose(q + V(0, 0, .392 * .95), R @ rot(0, 0, 180 - 20), .95, mele("debout", "victoire", SS(e, .1, .3)), bouche=.3 + .6 * SS(e, .1, .3), yeux=1.3, regard=(-.6, .6), sourcil=.8, tete=(-14 * SS(e, .2, .5), 0, -20))
        F.eclate((-2.4, -.3, .2), e - .16, 2.6, .2, .8, .8, 1.1, .2, .35)
        pose_cam(c, t, (0, (.3, -11.2, 3.2), (0, 0, 3.5), 30), (d, (-.3, -12.0, 3.0), (0, 0, 4.1), 30), tremble=.2 + 2.2 * math.exp(-5 * max(0, e - .15)) * (e > .15))
        return dict(cuve=tuple(g + V(0, 0, 2.4)), tour=tuple(pt + V(0, 0, 2)))
    return image


# ------------------------------------------------------------------ 5 : l'acier se déchire
def charniere(o, p, a):
    o.matrix_world = Matrix.Translation(Vector(p)) @ rot(0, 0, a).to_4x4() @ Matrix.Translation(-Vector(p))


def dechire(d, ping=1.0, fend=1.28, cede=1.80):
    """Il déjeune au pied de la cuve ; derrière lui, un rivet saute, la tôle se fend, et tout sort."""
    jour(.40, nu=.4, zen=(.01, .20, .44), hor=(.95, .80, .55), sol_=(.5, .6, .4), lum=((.45, .60, -.60), 4.4, (1, .90, .72)))
    sol(paves(), 0, 120)
    br = peinture_cuve()
    R_ = 13.7
    g1, g2 = Cuve(br, a0=-152, a1=-90, toit=False, echelle_=None), Cuve(br, a0=-90, a1=-28, toit=False, echelle_=None)
    h1, h2 = [(R_ * math.cos(math.radians(a)), R_ * math.sin(math.radians(a)), 0) for a in (-152, -28)]
    for x in (-3.5, 3.5):
        panneau((x, -27, 9), (0, -13, 5), 1.6, 900, (1, .95, .88), 4)
    nx, nz = 90, 110
    Uu, Zz = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, nz))
    me = mat_melasse(rides=.4)
    bl = maillage("jaillit", np.zeros((nx * nz, 3)), grille(nx, nz), me, attrs=("mince",))
    G = Points("gouttes", 700, me)
    G.pc.attributes.new("mince", "FLOAT", "POINT")
    r = np.random.default_rng(3)
    gk, gv = r.random((700, 4)), r.normal(0, 1, (700, 3))
    a_ = np.linspace(math.radians(-165), math.radians(-15), 40)
    z_ = np.array([0, 14.3])[:, None]
    maillage('plein', np.stack([13.25 * np.cos(a_) * np.ones((2, 1)), 13.25 * np.sin(a_) * np.ones((2, 1)), z_ * np.ones(40)], -1).reshape(-1, 3), grille(40, 2), me)
    E = Eclats(70, br, forme="bloc", g=6)
    ek, ev = r.random((70, 4)), r.normal(0, 1, (70, 3))
    ri = [sphere((0, 0, 0), .09, metal("rivet_v", (.85, .55, .30), .3), s=14) for _ in range(6)]
    ca, se, be, ch = caisse(), seau(), bec(), charrette()
    ca.matrix_world = mat4((-.75, -18.6, 0), rot(0, 0, 12), 1.0)
    be.location = (3.3, -16.2, 0)
    ch.matrix_world = mat4((-4.6, -16.0, 0), rot(0, 0, 70), 1.0)
    b = ouvrier()
    mi, ja = uni("mie", (.92, .74, .42), .8), uni("jambon", (.90, .32, .26), .5)
    sa = famille("sandwich", [boite((0, 0, .035), (.20, .13, .045), mi, biseau=.018), boite((0, 0, 0), (.21, .14, .022), ja), boite((0, 0, .012), (.22, .15, .012), uni("salade", (.25, .55, .06), .6)), boite((0, 0, -.035), (.20, .13, .045), mi, biseau=.018)])
    c = Camera(27)

    def image(t):
        o1 = .9 * SS(t, fend, fend + .25) + 1.1 * SS(t, fend + .25, cede) + 24 * LI(t, cede, d + .25) ** 1.2
        sec = .12 * math.sin(t * 60) * (t > fend) * (t < cede + .2)
        charniere(g1.o, h1, -o1 + sec), charniere(g2.o, h2, o1 + sec)
        gap = 2 * 13.7 * math.sin(math.radians(31)) * math.radians(o1) * .9
        e = max(0, t - cede)
        pu = 7.0 * e ** 1.15 + .12 * SS(t, fend, cede)
        a = fbm(Uu * 2.2 + 3, Zz * 5 - t * 1.6, 3, 4) - .5
        w = (gap * .55 + .05) * (1 + .35 * a) * (1 + .5 * SS(e, .1, .6) * (1 - Zz))
        cl = np.sqrt(np.clip(1 - Uu ** 2, 0, 1))
        pr = (.55 + .45 * np.sin(np.clip(Zz * 1.25, 0, 1) * np.pi)) * (1 - .55 * Zz)
        Y = -13.5 - pu * cl * pr * (1 + .5 * a) * 1.5 + .5 * (1 - cl)
        bouge(bl, np.stack([Uu * w, Y, Zz * 14.2], -1).reshape(-1, 3), mince=np.clip(.10 + 1.2 * (a - .05) + .35 * (1 - cl), 0, .7).ravel())
        ne = gk[:, 0] * (d - fend + .1) + fend                                       # instant où chaque goutte part
        ag = np.maximum(0, t - ne)
        vi = .35 + 1.0 * (ne > cede - .1)
        P = np.stack([gv[:, 0] * .25 + gv[:, 0] * 2.6 * ag * vi, -13.8 - (4 + 8 * gk[:, 2]) * ag * vi, .8 + 11 * gk[:, 1] + 1.5 * gv[:, 2] * ag - 4.9 * ag ** 2], 1)
        G.pose(P, (.03 + .17 * gk[:, 3] ** 3) * (t > ne) * (P[:, 2] > 0), mince=.25)
        ag = max(0, t - cede)
        E.pose(np.stack([ek[:, 0] * 2 - 1 + ev[:, 0] * 3 * ag, -14 - (3 + 9 * ek[:, 1]) * ag, 1 + 11 * ek[:, 2] + 2 * ag - 4.9 * ag ** 2], 1), ek[:, 3] * 9 * ag * 3, (.10 + .28 * ek[:, 3] ** 2) * (ag > 0))
        for i, o in enumerate(ri):
            f = t - ping - (0, .30, .42, .55, .66, .76)[i]
            p0 = V((-.1, .15, -.2, .1, -.1, .2)[i], -13.85, (4.6, 7.2, 3.2, 9, 5.5, 2.4)[i])
            o.location = p0 + V((1.3, -4, 5, 2, -5, 3)[i] * max(0, f), -(8 + i) * max(0, f), 1.5 * max(0, f) - 4.9 * max(0, f) ** 2)
            o.hide_render = f < 0
        # lui : il mâche, lève un sourcil au « ping », se retourne, puis détale
        v = SS(t, ping + .12, ping + .32)
        f = SS(t, cede - .05, cede + .15)
        x = -.75 + 2.3 * max(0, t - cede) ** 1.2
        mo = SS(t, .35, .62) * (1 - SS(t, .85, 1.02))                                # il porte le sandwich à sa bouche
        ma = (1 - v) * abs(math.sin(t * 11))
        m1 = MIX(V(.10, .25, .16), V(.03, .20, .335), mo)
        A = ((-.17, .18, .02), m1, (-.09, .30, -.16), (.09, .30, -.16))
        k = (math.sin(t * 3 * 6.2832) + 1) / 2
        co = mele("court1", "court2", k)
        M = mele(A, ((-.34, .05, .40), (.34, .05, .42), co[2], co[3]), f)
        p = V(x, -18.95 - 2.9 * max(0, t - cede), MIX(.64 + .09 * KH, .40 * KH + .08 * abs(math.sin(t * 19)), f) + .15 * math.sin(np.pi * f))
        Rr = rot(4 * f, 0, 180 + 8 + 50 * f)
        b.pose(p, Rr, KH, M, bouche=.12 + .30 * ma * (1 - f) + .85 * max(f, .35 * v), yeux=.85 + .55 * v, sourcil=-.1 + 1.1 * v, regard=(.9 * v * (1 - f), .3 * v), tete=(0, 0, (38 * SS(t, ping + .2, fend + .15)) * (1 - .3 * f)))
        q = main_(b, p, Rr, KH, M[1])
        ch_ = max(0, t - cede)
        sa.matrix_world = mat4(q + V(0, -.06, .08) + V(-.6 * ch_, -.5 * ch_, 2.2 * ch_ - 4 * ch_ ** 2), rot(60 * ch_, 8, 10 + 200 * ch_), 1.5)
        se.matrix_world = mat4((.25 + 1.2 * ch_, -19.1 - 1.3 * ch_, 1.6 * ch_ - 2.5 * ch_ ** 2 if ch_ > 0 else 0), rot(0, 60 * ch_, 20), 1.5)
        pose_cam(c, t, (0, (.35, -22.6, 1.35), (-.95, -14, 2.2), 29), (ping, (.3, -23.0, 1.3), (-.7, -14, 2.7), 28.5), (cede, (.25, -24.2, 1.2), (.05, -14, 4.3), 25), (d, (.35, -26.2, 1.3), (.25, -14, 4.4), 24), tremble=.15 + .9 * SS(t, fend, fend + .2) + 1.6 * SS(t, cede, cede + .2))
        return dict(rivet=(0, -13.9, 5), toi=tuple(p + V(0, 0, 1.2)), fente=(0, -13.9, 8))
    return image


# ------------------------------------------------------------------ 6 : tout part, à 56 km/h
def part(d):
    """Vu du ciel : la cuve a éclaté, une couronne de sirop s'élargit entre les maisons."""
    jour(.40, nu=.5, bas=(.16, .42, .50), zen=(.01, .24, .50), hor=(.34, .74, .78), lum=((.52, .45, -.62), 4.8, (1, .90, .72)))
    sol(paves(ech=1.5), 0, 260)
    me = mat_melasse(rides=.5, ech=.5)
    PR = CubicSpline(Mur.PR.shape[0] and np.linspace(0, 1, len(Mur.PR)), Mur.PR)
    s = np.linspace(0, 1, 120)
    PY, PZ = PR(s).T
    PZ = np.where(PY > 1, .62 + .36 * np.exp(-(PY - 1) / 2.2), PZ)
    na = 300
    a = np.linspace(0, 2 * np.pi, na)
    A, S = np.meshgrid(a, s)
    o = maillage("couronne", np.zeros((A.size, 3)), grille(na, 120), me, attrs=("mince",))
    G = Points("gouttes", 1100, me)
    G.pc.attributes.new("mince", "FLOAT", "POINT")
    r = np.random.default_rng(3)
    gk, gv = r.random((1100, 4)), r.normal(0, 1, (1100, 3))
    br = peinture_cuve()
    PA = []
    for i in range(7):
        q = Cuve(br, a0=-20, a1=20, toit=False, echelle_=None, rivets=i % 2 == 0, riv=.11)
        for x in q.L:
            x.matrix_basis = Matrix.Translation((-13.7, 0, 0))
        PA.append((q.o, i / 7 * 360 + 12))
    M = [maison_b(5.2, 7, 3, 0, (.04, .22, .20)), maison_b(4.8, 7, 4, 1, (.55, .05, .04)), maison_b(5.4, 7, 3, 3, (.70, .42, .05)), maison_b(5.0, 7, 3, 2, (.05, .12, .30))]
    for rg, n, z in ((40, 30, 0), (52, 38, 0), (66, 46, 0)):
        for i in range(n):
            q = i / n * 2 * np.pi + .05
            if i % 6 == 5 or (rg < 60 and abs((math.degrees(q) % 360) - 270) < (17 if rg < 45 else 12)):
                continue
            k = copie(M[(i * 3 + rg) % 4])
            k.location, k.rotation_euler = (rg * math.cos(q), rg * math.sin(q), 0), (0, 0, q + math.pi / 2 + math.pi)
    for m in M:
        m.location = (0, 0, -90)
    bo = copie(M[0])
    bo.location, bo.scale = (2.6, -56, 0), (1.25, 1, 1)
    bo.rotation_euler = (0, 0, 0)
    vi = viaduc(150, 27, 6.2, 8)
    T_ = Copies(tonneau(), 40, "tonneaux", True)
    tk = r.random((40, 4))
    b, se = ouvrier(), seau()
    c = Camera(26)
    TY = 10.3

    def image(t):
        rf = 13.0 + 11.5 * t
        H = 9.5 - 1.6 * t
        rn = np.clip(rf - PY[:, None] * H * .62, 0, 99) / 30
        u, v = fbm(np.cos(A) * 4.2 * rn + 5, np.sin(A) * 4.2 * rn + 5 - t * .4, 3, 4) - .5, fbm(np.cos(A) * 11 * rn + 5, np.sin(A) * 11 * rn + 5, 3, 9) - .5
        rr = rf * (1 + .16 * u + .05 * v) - PY[:, None] * H * .62
        rr = np.where(rr < 2.5, 2.5 * np.exp((rr - 2.5) / 14), rr)
        Zz = H * PZ[:, None] * (1 + .5 * u) + .7 * v * (PZ[:, None] > .1)
        bouge(o, np.stack([rr * np.cos(A), rr * np.sin(A), Zz], -1).reshape(-1, 3), mince=np.clip(.06 + .5 * np.exp(-((S - .47) / .05) ** 2) + .9 * v, 0, .7).ravel())
        ag = (gk[:, 0] + t * 1.1) % 1
        q = gk[:, 1] * 6.2832
        R_ = rf + 1.5 + 8 * ag * gk[:, 2]
        G.pose(np.stack([R_ * np.cos(q), R_ * np.sin(q), H * .8 + 3 * gk[:, 2] * ag - 9 * ag ** 2 + .5 * gv[:, 2]], 1), .06 + .35 * gk[:, 3] ** 4, mince=.25)
        for x, an in PA:
            q = math.radians(an)
            R0 = 14.5 + 13.5 * t
            x.matrix_world = mat4((R0 * math.cos(q), R0 * math.sin(q), .5 + 5 * t - 3.0 * t * t), rot(0, 0, an) @ rot(0, 25 + 42 * t, 0))
        q = tk[:, 0] * 6.2832
        T_.pose(np.stack([(rf + 1 + 2 * tk[:, 1]) * np.cos(q), (rf + 1 + 2 * tk[:, 1]) * np.sin(q), .6 + 3 * np.abs(np.sin(t * 5 + tk[:, 2] * 6))], 1), np.stack([np.sin(q), np.cos(q), 0 * q], 1), t * 8 + tk[:, 3] * 6, 1.5)
        K = 3.3
        p = V(.9, -55.0, TY + .392 * K + .05 * abs(math.sin(t * 9)))
        Rr = rot(0, 0, -8 + 4 * math.sin(t * 3))
        M_ = agite("victoire", t, 2.2, .05)
        b.pose(p, Rr, K, M_, bouche=.9, yeux=1.4, sourcil=1, tete=(-4, 6 * math.sin(t * 8), 24))
        q = main_(b, p, Rr, K, M_[1])
        se.matrix_world = mat4(q + V(0, 0, -.55 * 2.5), rot(0, 16 * math.sin(t * 7), 0), 2.6)
        pose_cam(c, t, (0, (1.5, -66.5, 26.0), (.2, 0, -1.5), 27), (d, (-.5, -66.0, 24.0), (0, 0, -1.5), 27), tremble=.35 + .9 * math.exp(-3 * t))
        return dict(front=(0, -rf, 4), cuve=(0, 0, 8))
    return image


# ------------------------------------------------------------------ 7 : le sirop, c'est pas super lent ?
def crepe(r=.62, n=5, g=2):
    do, cr = uni("crepe_d", (.66, .30, .07), .6), uni("crepe_b", (.95, .72, .36), .7)
    q = np.random.default_rng(g)
    L = []
    for i in range(n):
        a = r * (1 - .03 * i) * q.uniform(.95, 1.05)
        o = revolution([(0, 0), (a * .94, 0), (a, .035), (a * .985, .07), (a * .90, .095), (0, .10)], cr, cotes=48)
        t = revolution([(0, .101), (a * .84, .101), (a * .92, .092)], do, cotes=48)
        for x in (o, t):
            x.location = (q.normal(0, .02), q.normal(0, .02), i * .098)
            L.append(x)
    return fusion(L, "crepes"), n * .098


def escargot():
    c, k = uni("limace", (.80, .55, .28), .4, Coat_Weight=.4), Mat("coquille")
    p = k.n("SeparateXYZ", pos(k, 1, True), sortie=None).outputs
    w = k.math("SINE", k.math("ADD", k.math("MULTIPLY", k.math("SQRT", k.math("ADD", k.math("MULTIPLY", p[0], p[0]), k.math("MULTIPLY", p[2], p[2]))), 90.0), k.math("ARCTAN2", p[2], p[0])))
    k.fin(k.principe(k.melange(k.plage(w, -.2, .2), (.85, .16, .05), (1, .66, .22)), .25, Coat_Weight=.8))
    L = [fuseau([(-.22, 0, .03), (-.05, 0, .045), (.12, 0, .05), (.19, 0, .12), (.20, 0, .16)], [.03, .055, .05, .045, .045], [.02, .04, .04, .04, .04], c, cotes=14, n=20, haut=(0, 1, 0))]
    o = sphere((0, 0, 0), .125, k.m, s=28)
    o.location, o.scale = (-.04, 0, .17), (1, .62, 1)
    L.append(o)
    for s in (-1, 1):
        L += [tube([(.20, s * .02, .18), (.235, s * .045, .27)], .008, c, cotes=6), sphere((.237, s * .047, .28), .022, uni("blanc_e", (.95, .95, .95), .2), s=12), sphere((.256, s * .047, .283), .011, uni("noir_e", (.01, .01, .01), .1), s=10)]
    return famille("escargot", L)


def attends(d):
    """À table, il verse le seau rouge sur ses crêpes : un seul filet, interminable. Un escargot a le temps de passer."""
    rendu(.42)
    studio(haut=(.9, .6, .2), bas=(.6, .3, .1), amb=(1, .93, .82), force=.55)
    pp = Mat("papier")
    q = pp.n("SeparateXYZ", pos(pp), sortie=None).outputs
    w = pp.math("SINE", pp.math("MULTIPLY", q[0], 11.0))
    pp.fin(pp.principe(pp.melange(pp.plage(w, -.05, .05), (.96, .58, .07), (1.0, .70, .18)), .8))
    boite((0, 2.3, 2), (12, .1, 9), pp.m)
    boite((0, 2.2, -.1), (12, .12, 1.7), uni("soubass", (.02, .30, .32), .5), biseau=.01)
    boite((0, 2.16, .80), (12, .20, .12), uni("moulure", (.95, .90, .78), .5), biseau=.02)
    na = Mat("nappe")
    q = na.n("SeparateXYZ", pos(na), sortie=None).outputs
    k = [na.plage(na.math("SINE", na.math("MULTIPLY", x, 12.0)), -.05, .05) for x in q[:2]]
    na.fin(na.principe(na.melange(na.math("MULTIPLY", na.math("ADD", k[0], k[1]), .5), (.95, .92, .86), (.02, .42, .46)), .85))
    boite((0, .1, -.10), (7, 2.9, .20), na.m, biseau=.05)
    boite((0, -1.34, -.55), (7, .03, 1.0), na.m)
    soleil((.50, .55, -.65), 3.6, (1, .92, .78), .06)
    panneau((-3.5, -4, 4.5), (0, 0, .8), 2.5, 260, (.75, .88, 1.0))
    # horloge
    bo = bois("horl", (.40, .17, .06), (.22, .08, .03), 1)
    ca_ = revolution([(0, 0), (.52, 0), (.60, .05), (.60, .14), (0, .14)], bo, cotes=48)
    cd = revolution([(0, .145), (.47, .145)], uni("cadran", (.97, .94, .86), .4), cotes=48)
    no = uni("aig", (.03, .03, .03), .4)
    L = [ca_, cd] + [boite((.40 * math.sin(i * .5236), .40 * math.cos(i * .5236), .15), (.03, .03, .01), no) for i in range(12)]
    ho = famille("horloge", L)
    ho.matrix_world = mat4((-1.15, 2.2, 3.55), rot(90, 0, 0))
    ag = [famille("a1", [boite((0, .14, .16), (.035, .30, .01), no)]), famille("a2", [boite((0, .20, .17), (.022, .42, .01), no)])]
    as_ = revolution([(0, 0), (.55, 0), (.80, .05), (.84, .09), (.78, .08), (.5, .03), (0, .03)], uni("assiette", (.95, .95, .93), .15, Coat_Weight=1), cotes=64)
    cr, hc = crepe()
    for o in (as_,):
        o.location = (.05, -.35, 0)
    cr.location = (.05, -.35, .03)
    hc += .03
    be = boite((.02, -.32, hc + .05), (.20, .18, .09), uni("beurre", (1, .84, .30), .35), biseau=.02)
    be.rotation_euler = (0, 0, .5)
    for s, x in ((1, 1.12), (-1, -1.0)):
        boite((x, -.45, .012), (.05, .75, .02), metal("couvert", (.85, .85, .86), .15), biseau=.008)
    b, se, es = ouvrier(), seau(plein=melasse_simple()), escargot()
    f = Fil(30, mat_melasse("fil_m", ech=8, rides=.1, lueur=.35))
    K = 2.5
    c = Camera(33)

    def image(t):
        for o, w in zip(ag, (.5, 6.0)):
            o.matrix_world = mat4((-1.15, 2.2, 3.55), rot(90, 0, 0) @ rot(0, 0, -60 - 57.3 * w * t))
        p = V(-.18, .98, .36)
        R = rot(-3, 0, 180)
        po = SS(t, .0, .4)
        S_ = V(.72, -.10, 2.05)                                                  # le seau penché, tenu par l'anse
        inc = -112
        se.matrix_world = mat4(S_, rot(0, inc, 0) , 2.0)
        lev = S_ + np.array(rot(0, inc, 0) @ Vector((-.145, 0, .30))) * 2.0
        bas = MIX(lev[2] - .10, hc + .10, LI(t, -.35, 2.15) ** 1.25)
        u = np.linspace(0, 1, 30)
        Pz = lev[2] + .05 + (bas - lev[2] - .05) * u
        rr = .085 * (1 - u) ** 3 + .020 + .050 * np.exp(-((u - .95) / .05) ** 2)
        rr[-1] = .004
        f.pose(np.stack([lev[0] + .015 * np.sin(u * 4 + t * 2) * u, np.full(30, lev[1]), Pz], 1), rr, .25 + .45 * u)
        # il s'ennuie, regarde la goutte, puis nous
        v = SS(t, 1.35, 1.6)
        cl = 1 - .85 * max(0, 1 - abs(t - 1.15) / .12)
        h = np.array(R.transposed() @ Vector(S_ + V(-.25, .30, .12) - p)) / K
        b.pose(p, R, K, ((.10, .24, .315), tuple(h), (-.09, .30, -.16), (.09, .30, -.16)) if False else (tuple(h), (.135, .17, .345), (-.09, .30, -.16), (.09, .30, -.16)), bouche=.06 + .22 * v * abs(math.sin(t * 12)), yeux=(.72 + .28 * v) * cl, sourcil=-.5 + 1.0 * v, regard=(.75 * (1 - v), -.55 * (1 - v)), tete=(2 - 5 * v, 10 - 4 * v, 14 * v - 16 * (1 - v)))
        es.matrix_world = mat4((-1.75 + .62 * t, -1.02, .0), rot(0, 0, 0), 1.5) @ Matrix.Diagonal((1 + .06 * math.sin(t * 9), 1, 1, 1))
        pose_cam(c, t, (0, (.05, -6.9, 1.85), (.0, .2, 1.28), 33), (d, (.02, -6.1, 1.75), (.0, .2, 1.28), 33))
        return dict(goutte=(lev[0], lev[1], bas), toi=tuple(p + V(0, 0, 1.3)), escargot=(-1.75 + .62 * t, -1.02, .5))
    return image


# ------------------------------------------------------------------ 8 : il colle, donc il se freine
def cuillere(d, colle=1.70, frein=2.35):
    """Gros plan : le sirop file de la cuillère et s'enroule sur lui-même, comme une corde, de plus en plus lentement."""
    rendu(.45)
    studio(haut=(.30, .03, .10), bas=(.72, .12, .12), amb=(1, .90, .84), force=.45, lueur=(.75, .30, .10), centre=(0, 1, .0), large=1.0)
    soleil((.35, .75, -.50), 3.2, (1, .88, .70), .05)
    panneau((-2.6, -2.6, 3.2), (0, 0, .8), 1.4, 110, (1, .96, .90), 2.2)
    panneau((2.8, .8, 2.2), (0, 0, .9), 1.0, 90, (1, .80, .55), 2.5)
    as_ = revolution([(0, 0), (1.1, 0), (1.5, .08), (1.58, .14), (1.48, .13), (1.0, .05), (0, .05)], uni("assiette", (.93, .94, .93), .12, Coat_Weight=1), cotes=96)
    cr, hc = crepe(1.02, 5, 4)
    cr.location = (0, 0, .05)
    hc += .05
    sol(uni("table_r", (.50, .05, .07), .5), 0, 30)
    be = boite((-.50, -.34, hc + .07), (.30, .26, .13), uni("beurre", (1, .84, .30), .3, Coat_Weight=.3), biseau=.03)
    be.rotation_euler = (0, 0, .4)
    ar = metal("argent", (.90, .89, .86), .10, 0, .1)
    n = 48
    th, q = np.meshgrid(np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, 1, 16))
    lo = 1 + .22 * np.cos(th)                                                     # cuillère, pointe vers −x
    P = np.stack([-.46 * q * np.cos(th) * lo, .30 * q * np.sin(th), -.15 * (1 - q ** 2)], -1).reshape(-1, 3)
    bo = maillage("bol", P, grille(n + 1, 16), ar)
    bo.modifiers.new("e", "SOLIDIFY").thickness = .016
    mc = tube([(.34, 0, .0), (.60, 0, .07), (1.0, 0, .17), (1.7, 0, .28), (2.6, 0, .36)], [.05, .035, .035, .05, .07], ar, cotes=14)
    me = mat_melasse("mel_c", ech=5, rides=.10, lueur=.22, ambre=(.50, .12, .006))
    pl = maillage("plein_c", np.stack([-.43 * q * np.cos(th) * lo, .28 * q * np.sin(th), .045 * (1 - q ** 3) - .008], -1).reshape(-1, 3), grille(n + 1, 16), me, attrs=("mince",))
    bouge(pl, mince=(.15 + .4 * q ** 4).ravel())
    cu = famille("cuillere", [bo, mc, pl])
    f = Fil(420, me, 14, "corde")
    nf = 90
    a = np.linspace(0, 2 * np.pi, nf + 1)
    fl = maillage("nappage", np.zeros(((nf + 1) * 14, 3)), grille(nf + 1, 14), me, attrs=("mince",))
    c = Camera(40)

    def image(t):
        # avance du filet : vite, puis il se freine
        s = lambda x: 2.1 * min(x, colle) + 1.05 * (1 - math.exp(-2.0 * max(0, x - colle)))
        ph = s(t + .35) * 6.2832
        C = V(-.56, 0, 2.10 + .03 * math.sin(t * 1.3))
        cu.matrix_world = mat4(C + V(.56, 0, 0), rot(0, -13, 0))
        L0 = C + V(.03, 0, -.10)
        tours = ph / 6.2832
        vis = 4.0                                                                  # tours encore visibles, les plus vieux fondent
        pas, ep = .060, .046
        k = np.linspace(0, 1, 300)
        age = (1 - k) * min(tours, vis)                                            # 0 = au contact
        haut_ = hc + .10 + pas * min(tours, vis)
        ray = .105 + .060 * age ** 1.3
        zz = haut_ - pas * age * (1 + .0 * age) - .010 * age ** 2
        an = ph - age * 6.2832
        co = np.stack([L0[0] + ray * np.cos(an), ray * np.sin(an), zz], 1)
        u = np.linspace(0, 1, 120)
        w = SS(u, .55, 1)
        fi = np.stack([L0[0] + (co[-1, 0] - L0[0]) * w, co[-1, 1] * w, L0[2] + (co[-1, 2] - L0[2]) * u], 1)
        fin_ = fi[::-1]
        rr = np.concatenate([np.full(300, ep) * (1 + .25 * np.clip(age / vis, 0, 1)), (.030 + .085 * u ** 0 * (1 - u) ** 5 + .010 * u ** 3)[::-1]])
        mi = np.concatenate([.18 + .35 * (1 - np.clip(age / 2, 0, 1)), (.75 - .25 * (1 - u) ** 4)[::-1]])
        f.pose(np.concatenate([co, fin_]), rr, mi)
        # la nappe qui s'étale dessous
        g = np.linspace(0, 1, 14)[:, None]
        ra = (.34 + .16 * math.sqrt(max(.02, t + .3))) * (1 + .16 * np.sin(a * 3 + 1) + .09 * np.sin(a * 7))
        z = hc + .012 + (.10 + .02 * tours / 3) * np.sqrt(np.clip(1 - g ** 2.6, 0, 1))
        bouge(fl, np.stack([L0[0] + g * ra * np.cos(a), g * ra * np.sin(a), np.broadcast_to(z, (14, nf + 1))], -1).reshape(-1, 3), mince=np.broadcast_to(.04 + .55 * g ** 6, (14, nf + 1)).ravel())
        pose_cam(c, t, (0, (-.15, -5.0, 1.75), (-.30, 0, 1.32), 41), (colle, (-.35, -4.0, 1.55), (-.42, 0, 1.22), 41), (d, (-.55, -3.0, 1.35), (-.52, 0, 1.02), 41))
        return dict(fil=(L0[0], 0, 1.45), corde=(L0[0], 0, haut_))
    return image


# ------------------------------------------------------------------ 9 : une montagne, plus dense que l'eau
def montagne(d, mot=1.02):
    """Une vraie montagne de sirop ; lui, tout petit, à son pied."""
    jour(.42, nu=.55, zen=(.01, .24, .38), hor=(1.0, .66, .34), sol_=(-.55, .8, .22), lum=((.55, .55, -.45), 4.6, (1, .82, .60)), teinte=(1, .84, .68), contre=(.60, .80, .95))
    soleil((-.55, .55, -.35), 1.7, (1, .70, .55), .1)
    sol(paves(ech=2.4), 0, 300)
    for x in (-6, 7):
        panneau((x * 1.5, -20, 24), (0, 0, 6), 6, 6500, (1, .94, .88), 2)
    na, nr = 300, 170
    A, Q = np.meshgrid(np.linspace(0, 2 * np.pi, na), np.linspace(0, 1, nr))
    me = mat_melasse(rides=.75, ech=1.1, fonce=(.040, .010, .002), lueur=.08)
    o = maillage("mont", np.zeros((na * nr, 3)), grille(na, nr), me, attrs=("mince",))
    cA, sA = np.cos(A), np.sin(A)
    ar = fbm(cA * 2.6 + 9, sA * 2.6 + 9, 3, 3) - .5                                # arêtes
    de = fbm(cA * 4.5 * (.7 + .5 * Q) + 3, sA * 4.5 * (.7 + .5 * Q) + 3, 3, 6)
    b, se = ouvrier(), seau()
    M = [maison_b(5.2, 6, 3, 0, (.04, .22, .20)), maison_b(4.8, 6, 4, 3, (.55, .05, .04))]
    for i, x in enumerate((-23, -17.5, 17.5, 23)):
        k = copie(M[i % 2])
        k.location = (x, 13, 0)
    for m in M:
        m.location = (0, 0, -90)
    dr = famille("drapeau", [tube([(0, 0, 0), (0, 0, 2.2)], .05, uni("hampe", (.9, .88, .82), .4)), ])
    c = Camera(26)

    def image(t):
        H = 15.0
        f = 1 - .035 * math.sin(t * 5) * .4
        R = 13.5 * Q * (1 + .55 * ar * Q)
        co = np.clip(1 - Q, 0, 1)
        Z = H * f * (.60 * co ** 1.35 + .40 * np.exp(-(Q / .30) ** 2)) * (1 + .20 * (de - .5)) + 2.6 * (de - .42) * np.sin(np.pi * np.clip(Q * 1.1, 0, 1)) + .6 * np.sqrt(np.clip(1 - Q ** 6, 0, 1)) - .6
        bouge(o, np.stack([R * cA, R * sA, Z], -1).reshape(-1, 3), mince=np.clip(  .03 + 1.1 * (de - .58)  , 0, .4).ravel())
        v = SS(t, .25, .55)
        p = V(-.9, -16.6, .392 * KH * 1.15)
        b.pose(p, rot(0, 0, 8), KH * 1.15, mele("debout", ((-.16, .10, .44), (.21, .02, .02), (-.075, 0, -.33), (.075, 0, -.33)), v), bouche=.4, tete=(-28 * v, 0, -6))
        se.matrix_world = mat4((.1, -16.7, 0), rot(0, 0, 20), 1.7)
        dr.matrix_world = mat4((0, 0, 14.0), rot(0, 0, 0), .01)
        pose_cam(c, t, (0, (-.5, -21.4, .95), (-.3, -6, 2.6), 27), (mot + .1, (-.1, -23.6, 1.0), (0, 0, 7.4), 25), (d, (-.1, -23.9, 1.0), (0, 0, 7.5), 25))
        return dict(sommet=(0, 0, 15.5), toi=tuple(p + V(0, 0, 1.3)))
    return image


def dense(d):
    """Un bac d'eau bleue en coupe : le sirop versé du seau rouge tombe droit au fond."""
    rendu(.42, diffus=1)
    studio(haut=(.90, .42, .06), bas=(1.0, .58, .14), amb=(1, .90, .75), force=.42, lueur=(.3, .2, .1))
    soleil((.45, .60, -.62), 3.8, (1, .94, .82), .04)
    sol(uni("fond_d", (.98, .48, .06), .8), -.25, 60)
    w, h = 2.9, 2.6
    ve, ea = uni("cadre_b", (.93, .92, .88), .3, Coat_Weight=.6), Mat("eau_bac")
    z_ = ea.n("SeparateXYZ", pos(ea), sortie=2)
    cf = ea.melange(ea.plage(z_, 0, h), (.005, .17, .42), (.05, .62, .82))
    ea.fin(ea.principe(cf, .5, emission=cf, force=.35))
    boite((0, 1.0, h / 2), (w, .04, h), ea.m)                                       # le fond bleu, puis l'avant ouvert : c'est une coupe
    for s in (-1, 1):
        boite((s * (w / 2 + .05), .45, h / 2 + .1), (.10, 1.2, h + .2), ve, biseau=.03)
    boite((0, .45, -.08), (w + .3, 1.25, .16), ve, biseau=.03)
    su = Mat("surf")
    su.fin(su.principe((.25, .80, .95), .08, emission=(.1, .5, .7), force=.25, normale=relief_(su, su.bruit(pos(su), 5, 2), .3, .05)))
    nx = 120
    X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-.1, 1.0, 20))
    sf = maillage("surface", np.zeros((nx * 20, 3)), grille(nx, 20), su.m)
    me = mat_melasse("mel_d", ech=3, rides=.2, lueur=.25, ambre=(.50, .12, .006))
    f = Fil(60, me, 20, "panache")
    U, Q = np.meshgrid(np.linspace(0, 2 * np.pi, 121), np.linspace(0, 1, 24))
    fd = maillage("fond_mel", np.zeros((121 * 24, 3)), grille(121, 24), me, attrs=("mince",))
    vo = [Fil(40, me, 12, f"volute{i}") for i in range(4)]
    se, b = seau(plein=melasse_simple()), ouvrier()
    bu = Points("bulles", 60, uni("bulle", (.85, .97, 1), .1, emission=.4))
    r = np.random.default_rng(2).random((60, 4))
    c = Camera(34)

    def image(t):
        bas = MIX(h - .5, .12, LI(t, -.10, .62) ** 1.4)
        S_ = V(.62, .30, h + .78)
        se.matrix_world = mat4(S_, rot(0, -118, 0), 2.3)
        le = S_ + np.array(rot(0, -118, 0) @ Vector((-.145, 0, .30))) * 2.3
        u = np.linspace(0, 1, 60)
        z = le[2] + .04 + (bas - le[2]) * u
        x = le[0] + .05 * np.sin(z * 4 + t * 6) * np.clip(h - z, 0, 1)
        te = np.clip((z - bas) / .55, 0, 1)
        rr = .10 + .05 * (1 - u) ** 4 + (z < h) * .05 * np.sin(z * 9 - t * 12) + (.24 * (1 - te) ** 1.2) * np.sqrt(np.clip((z - bas) / .10, .01, 1)) * (bas > .2)
        f.pose(np.stack([x, np.full(60, .32), z], 1), rr, .20 + .25 * np.sin(z * 7) ** 2)
        g = SS(t, .50, d + .25)
        ra = .25 + 1.15 * g
        hh = (.10 + .40 * g) * (1 - .6 * Q ** 2) * np.sqrt(np.clip(1 - Q ** 5, 0, 1)) * (1 + .18 * np.sin(U * 3 + Q * 6 - t * 7)) * (g > 0)
        bouge(fd, np.stack([np.clip(le[0] + Q * ra * np.cos(U), -w / 2 + .01, w / 2 - .01), .42 + Q * .50 * np.sin(U) * min(1, ra), hh + .003], -1).reshape(-1, 3), mince=(.08 + .5 * Q ** 6).ravel())
        for i, v in enumerate(vo):
            s_ = (-1, 1)[i % 2]
            k = np.linspace(0, 1, 40)
            e = max(0, t - .45 - .1 * i)
            an = k * (4 + i) + t * 3
            q = .05 + .20 * k
            v.pose(np.stack([le[0] + s_ * (.15 + (.5 + .2 * i) * e * 1.6 + q * np.cos(an)), np.full(40, .25), .15 + .35 * e + .9 * q * np.sin(an) + .25], 1) if e > 0 else np.stack([k * .01, k * 0, -50 + k * .01], 1), .05 * (1 - k) ** .6 * min(1, e * 4) + .003, .55)
        bouge(sf, np.stack([X, Y, h + .05 * np.sin(np.abs(X - le[0]) * 9 - t * 16) * np.exp(-np.abs(X - le[0]) * 1.2)], -1).reshape(-1, 3))
        q = (r[:, 0] + t * .9) % 1
        bu.pose(np.stack([le[0] + (r[:, 1] - .5) * 1.1, np.full(60, .15), .3 + q * (h - .4)], 1), (.012 + .035 * r[:, 2] ** 2) * (q < .97))
        p = V(1.30, 1.75, h - .10)
        K = 1.9
        R = rot(0, 0, 180 + 32)
        h_ = np.array(R.transposed() @ Vector(S_ + V(.20, .25, .30) - p)) / K
        b.pose(p, R, K, ((-.20, .10, .05), tuple(h_), (-.08, 0, -.33), (.08, 0, -.33)), bouche=.35, yeux=1.2, regard=(.6, -.8), sourcil=.5, tete=(18, 0, 14))
        pose_cam(c, t, (0, (.25, -6.6, 2.25), (.20, .3, 1.75), 34), (d, (.15, -5.9, 1.85), (.15, .3, 1.55), 34))
        return dict(eau=(-.85, 0, 1.7), fond=(-.6, 0, .25))
    return image


# ------------------------------------------------------------------ 11 : elle part en avalanche
def avalanche(d, gagne=.70, file=1.35):
    """La montagne s'affaisse au bout de la rue et dévale comme une avalanche ; il fuit en automobile."""
    jour(.42, nu=.45, zen=(.01, .18, .50), hor=(.50, .74, .86), sol_=(.4, .8, .3), lum=((-.50, .55, -.60), 4.5, (1, .86, .62)), teinte=(1, .90, .76))
    rue(150, -60, 11)
    me = mat_melasse(rides=.45)
    m = Mur(12.4, 230, me, gouttes=800)
    for x in (-3, 3):
        panneau((x, -4, 17), (0, 6, 4), 2.2, 1500, (1, .94, .86), 3)
    nx, ny = 120, 110
    X, Y = np.meshgrid(np.linspace(-16, 16, nx), np.linspace(-3, 50, ny))
    mo = maillage("masse", np.zeros((nx * ny, 3)), grille(nx, ny), me, attrs=("mince",))
    ta = tacot((.02, .34, .36), False)
    b, se = ouvrier(), seau()
    To, Ca = Copies(tonneau(), 9, "tonneaux", True), Copies(caisse(), 6, "caisses")
    be = bec()
    for y in range(-52, 40, 13):
        for s_ in (-1, 1):
            o = copie(be)
            o.location = (s_ * 4.95, y + 3 * s_, .18)
    be.location = (0, 0, -80)
    F = Fumee(60, (.90, .74, .54), .5, .35, .9, g=4)
    r = np.random.default_rng(3)
    k_ = r.random((9, 4))
    c = Camera(26)

    def image(t):
        g, f = SS(t, gagne - .15, file), max(0, t - file)
        yc = 24 - 2.2 * t - 7.0 * g - 17.5 * f - 4 * f * f
        H = 7.2 + .6 * g
        m.pose(t, yc, H)
        a = fbm(X * .16 + 2, Y * .13 - t * .5, 3, 4) - .5
        h = MIX(22, 8.5, SS(t, gagne - .2, file + .25))                            # la masse derrière : haute, puis étalée
        Z = (4.0 + h * SS(Y, 0, 9) * (1 - .25 * SS(Y, 12, 50)) * np.sqrt(np.clip(1 - (np.abs(X) / 17) ** 3, 0, 1))) * (1 + .35 * a)
        bouge(mo, np.stack([X * (1 + .1 * a), yc + 4.5 + Y, Z], -1).reshape(-1, 3), mince=np.clip(.05 + 1.3 * (a - .06), 0, .6).ravel())
        av = 3.5 * t + 6.5 * max(0, t - .5) + 3.2 * max(0, t - .5) ** 2
        yv = 4.0 - av
        sa_ = .05 * abs(math.sin(t * 17))
        R = rot(0, 0, 90 + 4 * math.sin(t * 5)) @ rot(2 * math.sin(t * 13), 0, 0)
        ta.matrix_world = mat4((-.3 + .5 * math.sin(t * 2.3), yv, sa_), R, 1.25)
        M = ta.matrix_world
        p = np.array(M @ Vector((.25, 0, 1.56)))
        v = SS(t, .5, .75)
        Rr = R @ rot(0, 0, 90)
        b.pose(p, Rr, KH * 1.1, ((-.12, .28, .22), (.16, .27, .24), (-.09, .30, -.14), (.09, .30, -.14)), bouche=.3 + .65 * v, yeux=1.0 + .4 * v, sourcil=.2 + .8 * v, tete=(0, 6 * math.sin(t * 9), 95 * v * (1 - SS(t, 1.5, 1.7))))
        q = np.array(M @ Vector((1.75, 0, .95)))
        se.matrix_world = mat4(q + V(0, 0, -.35 + .1 * math.sin(t * 15)), rot(-35 - 20 * math.sin(t * 9), 0, 0), 1.7)
        i = np.arange(9)
        To.pose(np.stack([-4.6 + 1.15 * i, yc - .62 * H - 1.0 - 1.8 * k_[:, 0], .4 + 2.2 * np.abs(np.sin(t * 5 + k_[:, 1] * 6))], 1), np.tile([1.0, .2, 0], (9, 1)), t * 9 + i, 1.15)
        i = np.arange(6)
        Ca.pose(np.stack([-4 + 1.6 * i, yc - .58 * H - .5 - k_[:6, 2], .8 + 1.8 * np.abs(np.sin(t * 4 + k_[:6, 3] * 6))], 1), np.tile([.8, .5, .3], (6, 1)), t * 6 + i, 1.2)
        F.jet((-.3, yv + 2.4, .2), (0, 2.4, .7), t, .9, .15, .9, .5, .35)
        cy = yv
        pose_cam(c, t, (0, (1.6, cy - 12.5, 7.0), (0, cy + 9, 4.0), 27), (gagne, (1.4, cy - 11.5, 6.0), (0, cy + 9, 4.2), 27), (d, (.9, cy - 8.0, 3.8), (-.1, cy + 9, 2.5), 25), tremble=.2 + 1.3 * SS(t, gagne, file))
        return dict(masse=(0, yc, 9), toi=tuple(p + V(0, 0, 1.2)))
    return image


# ------------------------------------------------------------------ 12 : elle arrache des maisons
def maison_bois(coul=(.95, .62, .08)):
    """Maison de planches à pignon, 6 m, façade vers −y."""
    pl, bl, to, vi, po = uni("bardage", coul, .6), uni("blanc_m", (.94, .92, .86), .6), uni("ardoise", (.16, .19, .25), .7), uni("carreau", (.02, .07, .10), .06, .3, Coat_Weight=1), uni("porte_r", (.02, .32, .34), .4)
    w, d, h = 6.0, 6.0, 5.4
    L = [boite((0, 0, h / 2), (w, d, h), pl)]
    for i in range(13):
        for s in (-1, 1):
            L.append(boite((0, s * d / 2, .25 + i * .42), (w + .06, .10, .05), uni("ombre_b", tuple(x * .6 for x in coul), .8)))
            L.append(boite((s * w / 2, 0, .25 + i * .42), (.10, d + .06, .05), uni("ombre_b", tuple(x * .6 for x in coul), .8)))
    for a in (-1, 1):
        for q in (-1, 1):
            L.append(boite((a * w / 2, q * d / 2, h / 2), (.28, .28, h), bl))
    L.append(maillage("pignon", [(-w / 2, -d / 2, h), (w / 2, -d / 2, h), (0, -d / 2, h + 2.9), (-w / 2, d / 2, h), (w / 2, d / 2, h), (0, d / 2, h + 2.9)], [(0, 1, 2, 2), (4, 3, 5, 5)], pl, lisse=False))
    for s in (-1, 1):
        t = boite((0, 0, 0), (4.75, d + .9, .22), to)
        t.location, t.rotation_euler = (s * 1.62, 0, h + 1.50), (0, s * math.atan2(2.9, 3.0), 0)
        L.append(t)
    L.append(boite((1.5, .8, h + 2.6), (.8, .8, 2.2), brique("brique0")))
    for e in (1.6, 4.0):
        for x in (-1.7, 1.7):
            for q in (-1, 1):
                L += [boite((x, q * (d / 2 + .03), e), (1.35, .14, 1.55), bl), boite((x, q * (d / 2 + .08), e), (1.10, .10, 1.30), vi), boite((x, q * (d / 2 + .12), e), (.07, .08, 1.3), bl), boite((x, q * (d / 2 + .12), e), (1.1, .08, .07), bl)]
            for q in (-1, 1):
                L += [boite((q * (w / 2 + .03), x, e), (.14, 1.35, 1.55), bl), boite((q * (w / 2 + .08), x, e), (.10, 1.10, 1.30), vi)]
    L += [boite((0, -d / 2 - .06, 1.15), (1.25, .18, 2.3), bl), boite((0, -d / 2 - .12, 1.10), (1.0, .14, 2.05), po, biseau=.03), sphere((.35, -d / 2 - .22, 1.1), .07, uni("laiton", (.95, .62, .15), .2, .9), s=12), boite((0, -d / 2 - .05, h + 1.3), (.8, .12, .8), bl), boite((0, -d / 2 - .10, h + 1.3), (.6, .10, .6), vi)]
    return fusion(L, "maison_bois", lisse=False)


def arrache(d, coup=.12):
    """La vague prend la maison par le côté, l'arrache de ses fondations et l'emporte ; il s'accroche à la cheminée."""
    jour(.42, nu=.5, zen=(.20, .05, .55), hor=(1.0, .42, .34), sol_=(-.6, .7, .2), lum=((.55, .55, -.55), 4.8, (1, .84, .62)), teinte=(1, .74, .62), contre=(.6, .6, 1))
    sol(paves(), 0, 200)
    M = [maison_b(5.2, 6, 3, 0, (.04, .22, .20)), maison_b(4.8, 6, 4, 2, (.55, .05, .04)), maison_b(5.4, 6, 3, 3, (.70, .42, .05))]
    for i in range(9):
        k = copie(M[i % 3])
        k.location = (-20 + i * 5.3, 15, 0)
    for m in M:
        m.location = (0, 0, -90)
    me = mat_melasse(rides=.45)
    m = Mur(15.0, 200, me, gouttes=900, bords=True, pendants=20)
    e = m.oriente()
    panneau((-9, -16, 12), (0, 0, 4), 3, 1700, (1, .92, .84), 3)
    ho = maison_bois()
    fo = uni("fondation", (.42, .38, .36), .9)
    for s in (-1, 1):
        boite((1.2, s * 2.9, .25), (6.1, .4, .5), fo), boite((1.2 + s * 2.9, 0, .25), (.4, 6.1, .5), fo)
    b, se = ouvrier(), seau()
    E = Eclats(120, bois("planche_j", (.95, .62, .12), (.62, .36, .05), 1), forme="bloc", g=6)
    E.B[:, :, 0] *= 4.5
    E.B[:, :, 2] *= .3
    r = np.random.default_rng(3)
    ek, ev = r.random((120, 4)), r.normal(0, 1, (120, 3))
    F = Fumee(50, (.95, .80, .66), .5, .35, .8, g=4)
    c = Camera(26)

    def image(t):
        x = -8.0 + 7.5 * t
        m.pose(t, 0, 7.4)
        e.matrix_world = mat4((x + 3.2, .5, 0), rot(0, 0, 90))
        f = max(0, t - coup)
        u = SS(t, coup, coup + .9)
        p = V(1.2 + 5.2 * f * (.55 + .45 * u), -.2 * f, 1.9 * u + .18 * math.sin(t * 14) * u)
        R = rot(5 * math.sin(f * 9) * u, 20 * u + 4 * math.sin(f * 11) * u, 8 * u)
        ho.matrix_world = mat4(p, R)
        q = np.array(ho.matrix_world @ Vector((0, -2.5, 8.62)))
        b.pose(q, R @ rot(0, 0, 165), KH * 1.15, ((-.30, .10, .44), (.34, .05, .36), (-.17, .20, -.20), (.17, .20, -.20)), bouche=.95, yeux=1.45, sourcil=1, regard=(.5, -.4), tete=(6, 0, 20))
        h = main_(b, q, R @ rot(0, 0, 165), KH * 1.15, V(-.30, .10, .44))
        se.matrix_world = mat4(h + V(0, 0, -.55 * 1.35), rot(0, 30 * math.sin(t * 10), 0), 1.5)
        ag = np.maximum(0, f - .25 * ek[:, 0])
        E.pose(np.stack([1.0 - 3 + 7 * ek[:, 1] + (3 + 7 * ek[:, 2]) * ag, -3.2 - 3 * np.abs(ev[:, 0]) * ag, .3 + (4 + 4 * ek[:, 3]) * ag - 5 * ag ** 2], 1), ek[:, 3] * 9 + 11 * ag, (.12 + .25 * ek[:, 0] ** 2) * (ag > 0))
        F.eclate((-1.5, -3, .6), f, 4.0, .3, .9, .3, 1.0, .6, .5)
        s_ = p[0]
        pose_cam(c, t, (0, (1.6, -20.0, 2.6), (1.0, 0, 4.6), 26), (d, (5.2, -19.8, 2.4), (5.0, 0, 5.5), 26), tremble=.4 + 1.5 * math.exp(-3 * f) * (f > 0))
        return dict(maison=tuple(p + V(0, -3, 6)))
    return image


# ------------------------------------------------------------------ 13 : le métro aérien
def metro(d, choc=.25):
    """Le viaduc plie sous la vague ; la rame, vide, freine pile au bord du creux."""
    jour(.44, nu=.45, zen=(.005, .13, .22), hor=(.36, .78, .62), sol_=(.6, .7, .2), lum=((-.45, .60, -.55), 4.4, (1, .88, .66)), teinte=(.92, 1, .90), contre=(.5, .9, .8))
    sol(paves(), 0, 200)
    me = mat_melasse(rides=.45)
    m = Mur(34.0, 260, me, gouttes=900, pendants=40)
    for x in (-9, 9):
        panneau((x, -24, 13), (0, 2, 4), 3, 2400, (1, .95, .86), 3)
    vi = viaduc(56, 0, 6.2, 8, x0=0, seg=70)
    bpy.context.view_layer.update()
    B = lit_co(vi)
    M = [maison_b(5.2, 6, 3, 0, (.04, .22, .20)), maison_b(4.8, 6, 4, 2, (.55, .05, .04)), maison_b(5.4, 6, 3, 3, (.70, .42, .05))]
    for i in range(11):
        k = copie(M[i % 3])
        k.location = (-27 + i * 5.3, 24, 0)
    for q in M:
        q.location = (0, 0, -90)
    ra = rame()
    g = Points("etincelles", 260, uni("etinc", (1, .62, .12), .3, emission=14))
    r = np.random.default_rng(3)
    k, v = r.random((260, 4)), r.normal(0, 1, (260, 3))
    To = Copies(tonneau(), 7, "tonneaux", True)
    se = seau()
    c = Camera(26)

    def image(t):
        yc = 12.5 - 11.0 * LI(t, -.1, .75) ** .9 - 2.2 * max(0, t - .75)
        m.pose(t, yc, 6.4)
        f = max(0, t - choc)
        a = BACK(LI(f, 0, .42)) if f else 0
        x0 = 2.6
        G = np.exp(-((B[:, 0] - x0) / 4.6) ** 2)
        co = B.copy()
        bas = SS(B[:, 2], 6.0, 0)                                                   # les pieds des piliers partent plus loin
        co[:, 1] -= a * G * (1.3 + 2.0 * bas)
        co[:, 2] -= a * G * 3.0 * SS(B[:, 2], 0, 6)
        co[:, 0] += a * G * .25 * (x0 - B[:, 0]) * .3
        bouge(vi, co)
        xr = -6.6 + 4.3 * (1 - (1 - LI(t, -.5, .95)) ** 2)
        gg = math.exp(-((xr + 3.4 - x0) / 4.6) ** 2)
        ra.matrix_world = mat4((xr - 1.2, -a * .25, 7.07 - .18 * a), rot(0, 5.5 * a * gg / .8, -2.5 * a), 1.0)
        ag = (k[:, 0] + t * 2.2) % 1
        vx = t < 1.0
        g.pose(np.stack([xr - 4.3 + 6.2 * (k[:, 1] > .5) + (2 + 4 * k[:, 2]) * ag, -.75 - 1.6 * np.abs(v[:, 1]) * ag, 7.15 + 1.6 * k[:, 3] * ag - 3.5 * ag ** 2], 1), .035 * (1 - ag) * (1.0 if vx else .3))
        i = np.arange(7)
        To.pose(np.stack([-5 + 1.7 * i, yc - 4.6 - 1.2 * r0(i), .4 + 1.6 * np.abs(np.sin(t * 5 + i))], 1), np.tile([1.0, .2, 0], (7, 1)), t * 8 + i, 1.2)
        cr = m.crete(3.4, 6.3)
        se.matrix_world = mat4((2.2, yc - 5.4, 1.2 + .5 * abs(math.sin(t * 6))), rot(40 * math.sin(t * 5), 35, 0), 3.0)
        pose_cam(c, t, (0, (2.6, -19.5, 6.6), (.0, 0, 5.2), 27), (d, (1.9, -17.8, 6.2), (.2, 0, 5.0), 27), tremble=.3 + 1.8 * math.exp(-3 * f) * (f > 0))
        return dict(pont=(x0, -2, 5.5), rame=(xr, 0, 10))
    return image


# ------------------------------------------------------------------ 14, 15, 16 : le piège
def crepuscule(expo=.42, nuit=0.0):
    rendu(expo)
    ciel(sol=(-.7, .7, .10), zenith=(.020, .060, .22), horizon=(.60, .40, .46), bas=(.10, .10, .16), nuages=.45, ech=.7, force=.95, halo=.7, ambiance=.75, teinte_nuage=(.72, .58, .66))
    soleil((.55, .50, -.45), 2.6, (1, .70, .52), .05)
    soleil((-.55, .35, -.50), 1.5, (.45, .62, 1.0), .3)


def lac(nx=230, ny=230, x=(-16, 16), y=(-7, 20), mat=None):
    """Nappe de sirop immobile, dont la surface se déforme. Renvoie (objet, X, Y)."""
    X, Y = np.meshgrid(np.sinh(np.linspace(-1, 1, nx) * 1.8) / math.sinh(1.8) * x[1], np.linspace(0, 1, ny))
    Y = y[0] + (y[1] - y[0]) * (.55 * Y + .45 * Y ** 2)
    o = maillage("lac", np.zeros((nx * ny, 3)), grille(nx, ny), mat or mat_melasse(rides=.22, ech=.8), attrs=("mince",))
    return o, X, Y


def rue_fond(y0=9, n=7, allume=.45):
    M = [maison_b(5.2, 6, 3, 0, (.04, .22, .20)), maison_b(4.8, 6, 4, 2, (.55, .05, .04)), maison_b(5.4, 6, 3, 3, (.70, .42, .05))]
    for i in range(n):
        k = copie(M[i % 3])
        k.location = ((i - (n - 1) / 2) * 5.3, y0, 0)
    for m in M:
        m.location = (0, 0, -90)
    lu = uni("lueur_f", (1, .58, .18), .3, emission=2.2)
    r = np.random.default_rng(4)
    for i in range(n):
        for e in range(3):
            if r.random() < allume:
                boite(((i - (n - 1) / 2) * 5.3 + r.choice((-1.62, 0)), y0 - .125, 2.05 + e * 3.1), (.90, .02, 1.60), lu)


def reverbere(x, y, z=0.0, force=90):
    b = bec()
    b.location = (x, y, z)
    lampe((x, y - .1, z + 3.25), force, (1, .66, .30), .15)
    return b


def piege(d, pris=1.42, ferme=1.98):
    """Tout s'arrête. Ouf… il veut repartir : ses jambes ne suivent plus, le sirop remonte et se referme."""
    crepuscule(.46)
    rue_fond(19, 9)
    reverbere(-2.6, 5.2)
    o, X, Y = lac()
    me = o.data.materials[0]
    panneau((1.5, -5.5, 5.5), (0, 0, .6), 1.6, 260, (.80, .88, 1.0), 2.5)
    b, se = ouvrier(), seau()
    fs = [Fil(24, me, 12, f"brin{i}") for i in range(6)]
    To, Ca = Copies(tonneau(), 4, "tonneaux", True), Copies(caisse(), 3, "caisses")
    c = Camera(33)
    K = 1.75
    N = .42                                                                     # niveau du sirop

    def image(t):
        q = math.exp(-2.6 * t)                                                     # les dernières vagues meurent
        ti = SS(t, pris, pris + .30)
        fe = SS(t, ferme, d)
        z = N + q * .42 * np.sin(Y * 1.1 + 3.2 * t) + q * .22 * np.sin(X * 1.7 - 5 * t + Y)
        px = .0
        z = z + .05 * (fbm(X * .5 + 2, Y * .5, 2, 3) - .5)
        rr = np.hypot(X - px, Y)
        z = z + (.10 + .34 * fe) * np.exp(-(rr / (.34 + .25 * fe)) ** 2) - .10 * np.exp(-((rr - .85) / .30) ** 2) * (ti + fe) * .6
        bra = V(.35, -.25, 0)
        z = z + .22 * ti * (1 - fe) * np.exp(-(np.hypot(X - .25, Y + .28) / .16) ** 2)
        bouge(o, np.stack([X, Y, z], -1).reshape(-1, 3), mince=np.clip(.02 + .55 * np.exp(-((rr - .30) / .16) ** 2) * (ti * .6 + fe * .4), 0, .6).ravel())
        sou = SS(t, .30, .55) * (1 - SS(t, 1.05, 1.3))                              # il souffle, s'essuie le front
        zb = .392 * K + .02 - .24 * fe
        ef = ti * (1 - fe) * math.sin(t * 24) * .012
        p = V(px + ef, 0, zb)
        R = rot(-4 - 8 * ti * (1 - fe), 9 * ti * (1 - fe), 186)
        A = ((-.24, .04, .04), MIX(V(.22, .06, .06), V(.07, .16, .44), sou), (-.085, 0, -.33), (.085, 0, -.33))
        T_ = ((-.24, .16, .06), (.26, .06, .30), (-.10, 0, -.33), (.11, .20, -.14))
        H_ = ((-.36, .10, .36), (.36, .06, .38), (-.085, 0, -.33), (.085, 0, -.33))
        M = mele(mele(A, T_, ti), H_, fe)
        b.pose(p, R, K, M, bouche=.10 + .25 * sou + .45 * ti + .25 * fe, yeux=1.0 - .55 * sou + .4 * ti, sourcil=-.1 + 1.1 * ti, regard=(0, -.9 * ti * (1 - fe) + .1 * fe), tete=(-8 * sou + 12 * ti * (1 - fe) - 4 * fe, 0, 6 * math.sin(t * 2)))
        for i, f in enumerate(fs):
            an = i * 1.05 + .4
            u = np.linspace(0, 1, 24)
            on = (ti * (1 - fe)) if i < 4 else fe
            h0 = main_(b, p, R, K, M[3]) if i < 4 else p + V(0, 0, .05)
            a0 = h0 + .07 * V(math.cos(an), math.sin(an), 0)
            a1 = V(.25, -.28, N + .10) + .24 * V(math.cos(an), math.sin(an), 0) if i < 4 else V(.42 * math.cos(an), -.3, N + .1)
            P = a0 + (a1 - a0) * u[:, None]
            f.pose(P if on > .03 else P - V(0, 0, 60), (.014 + .05 * u ** 3 + .035 * (1 - u) ** 3) * min(1, on * 2), .6)
        se.matrix_world = mat4((.95, .15, N - .10 + .06 * q * math.sin(5 * t)), rot(12, 20, 30), 1.9)
        fl = q * .2
        To.pose(np.array([(-1.9, 1.9, N - .2), (2.0, 2.9, N - .15), (-2.9, 4.4, N - .2), (3.1, 5.5, N - .2)]) + V(0, 0, 1) * (fl * np.sin(t * 4 + np.arange(4)))[:, None], np.array([(1, .2, 0), (.2, 1, 0), (1, 0, 0), (0, 1, 0.)]), np.array([1.2, 1.3, .3, 1.5]), 1.0)
        Ca.pose(np.array([(1.5, 5.0, N - .3), (-1.0, 3.6, N - .25), (4.0, 7.5, N - .2)]), np.array([(1, .2, 0), (.2, 1, 0), (1, 0, 0.)]), np.array([.3, .25, .4]), 1.1)
        pose_cam(c, t, (0, (.55, -6.0, 1.75), (.10, 0, 1.02), 33), (pris, (.45, -5.0, 1.45), (.10, 0, .92), 33), (d, (.35, -4.2, 1.35), (.08, 0, .92), 33), tremble=.1 + .6 * q)
        return dict(jambes=(-.3, -.1, N + .05), toi=tuple(p + V(0, 0, 1.2)))
    return image


def thermometre(mr):
    """Grand thermomètre d'émail, 2,2 m ; renvoie (racine, colonne)."""
    em, no, ro = uni("email", (.94, .93, .88), .25, Coat_Weight=.8), uni("trait", (.04, .05, .07), .5), mr
    L = [boite((0, 0, 1.15), (.52, .07, 2.3), em, biseau=.03), boite((0, .03, 1.15), (.62, .07, 2.42), uni("bord_t", (.02, .30, .34), .35, Coat_Weight=.5), biseau=.05)]
    for i in range(17):
        L.append(boite((.13, -.04, .55 + i * .095), (.14 if i % 4 == 0 else .08, .012, .016 if i % 4 else .028), no))
    L += [tube([(-.06, -.07, .30), (-.06, -.07, 2.12)], .050, uni("verre_t", (.70, .80, .84), .08, Coat_Weight=1), cotes=16), sphere((-.06, -.08, .28), .115, ro, s=28)]
    co = tube([(-.06, -.085, 0), (-.06, -.085, 1)], .042, ro, cotes=16)
    e = famille("thermo", L + [co])
    return e, co


def froid(d, fige=1.80):
    """Le thermomètre descend ; il tire sur son seau : les fils s'étirent, épaississent, et le reprennent."""
    crepuscule(.50)
    rue_fond(19, 9)
    reverbere(2.9, 5.5)
    o, X, Y = lac(x=(-14, 14), y=(-5, 20))
    me = o.data.materials[0]
    panneau((-2.0, -4.5, 3.8), (0, 0, .6), 1.3, 170, (.78, .88, 1.0), 2.5)
    th, col = thermometre(uni("alcool", (.90, .03, .02), .2, emission=.35, Coat_Weight=.6))
    th.matrix_world = mat4((-.86, .55, .12), rot(0, 5, 8), 1.0)
    b, se = ouvrier(), seau()
    fs = [Fil(30, me, 14, f"brin{i}") for i in range(7)]
    fl = flocons_(90, (7, 6, 5), (0, 1, 1.8))
    bu = Fumee(26, (.80, .88, 1.0), .5, .4, 2.0, g=4)
    c = Camera(36)
    N = .35

    def image(t):
        fl(t)
        ch = SS(t, .15, 1.9)
        col.matrix_local = Matrix.Translation((0, 0, .28)) @ Matrix.Diagonal((1, 1, MIX(1.36, .52, ch), 1))
        le = .62 * SS(t, .25, 1.55) * (1 - .78 * SS(t, fige, fige + .35)) + .02 * math.sin(t * 26) * SS(t, 1.0, 1.5) * (1 - SS(t, fige, fige + .1))
        S_ = V(.30, -.05, N - .10 + le)
        K_ = 2.1
        ro_ = 7 * math.sin(t * 3) * (1 - SS(t, fige, fige + .2))
        se.matrix_world = mat4(S_, rot(0, ro_, 20), K_)
        rr = np.hypot(X - .30, Y + .05)
        g = np.clip(le / .5, 0, 1)
        gr = SS(t, 1.3, 2.0)                                                       # le sirop devient raide : des plis qui restent
        z = N + .04 * (fbm(X * .7 + 2, Y * .7, 2, 3) - .5) + (.10 + .16 * g) * np.exp(-(rr / .36) ** 2) - .06 * np.exp(-((rr - .75) / .2) ** 2) + gr * .035 * np.sin(rr * 26) * np.exp(-((rr - .55) / .32) ** 2)
        bouge(o, np.stack([X, Y, z], -1).reshape(-1, 3), mince=np.clip(.55 * g * np.exp(-((rr - .28) / .14) ** 2), 0, .5).ravel())
        for i, f in enumerate(fs):
            an = i / 7 * 6.283 + .3
            u = np.linspace(0, 1, 30)
            a0 = S_ + V(.20 * math.cos(an), .20 * math.sin(an), .04)
            a1 = V(.30 + .30 * math.cos(an), -.05 + .30 * math.sin(an), N + .06)
            P = a0 + (a1 - a0) * u[:, None]
            P[:, :2] -= (P[:, :2] - S_[:2]) * (.35 * np.sin(np.pi * u) * g)[:, None]
            e = MIX(.016, .052, gr)
            f.pose(P, (e + .07 * u ** 4 + .05 * (1 - u) ** 4) * (1 if le > .06 else .3), .55 - .35 * gr)
        # lui, à droite, tire à deux mains
        K = 1.75
        p = V(1.02, .22, .62)
        R = rot(-10 - 10 * g, 0, 180 - 62)
        an_ = S_ + np.array(rot(0, ro_, 20) @ Vector((0, 0, .46))) * K_
        h = np.array(R.transposed() @ Vector(an_ - p)) / K
        v = SS(t, fige, fige + .25)
        b.pose(p, R, K, (tuple(h + V(-.03, 0, 0)), tuple(h + V(.04, 0, 0)), (-.085, 0, -.33), (.085, 0, -.33)), bouche=.25 + .55 * v, yeux=.70 + .6 * v, sourcil=-.6 + 1.5 * v, regard=(-.2, -.7), tete=(2, 0, 30))
        m = p + np.array(R @ Vector((0, .17, .42))) * K
        bu.jet(m, (-.35, -.25, .25), t, 1.0, .03, .20, .55, .25)
        pose_cam(c, t, (0, (-.05, -4.9, 1.45), (.02, 0, 1.18), 36), (1.5, (.06, -4.3, 1.35), (.14, 0, 1.12), 36), (d, (.12, -4.1, 1.25), (.20, 0, 1.05), 36))
        return dict(thermo=tuple(np.array(th.matrix_world @ Vector((-.06, -.1, .28 + MIX(1.36, .52, ch))))), fils=(.30, 0, N + .2))
    return image


def marin(nom, peau_=(.80, .47, .30)):
    b = equipage(nom, (.12, .05, .02), peau_, gilet=(.02, .06, .20), cravate=(.9, .9, .9))
    m = b.mats["habit"]
    for q in ("brasg", "brasd", "avantg", "avantd"):
        b.L[q].data.materials[0] = m
    for q in ("cuisseg", "cuissed", "tibiag", "tibiad"):
        b.L[q].data.materials[0] = uni(nom + "_pm", (.02, .06, .20), .7)
    bl = uni(nom + "_bl", (.94, .94, .92), .7)
    o = sphere((0, 0, -.035), .12, m, s=24)
    o.scale, o.parent = (1.04, .96, .78), b.racine
    a = np.linspace(0, 6.2832, 41)
    L = [tube(np.stack([.140 * np.cos(a), .136 * np.sin(a), np.full(41, .262)], 1), .026, bl, cotes=10), sphere((0, -.005, .275), .140, bl, s=28)]
    L[1].scale = (1, 1, .45)
    for x in L:
        x.parent = b.tete
    for i in range(26):
        q = b.L[f"meche{i}"]
        if q.location.z > .19:
            q.hide_render = True
    return b


def lanterne(k=1.0, force=9.0):
    """Lanterne tempête, 34 cm."""
    f, v = uni("fer_l", (.05, .05, .055), .35, .6), uni("flamme_v", (1, .55, .14), .3, emission=force)
    L = [revolution([(0, 0), (.085, 0), (.09, .045), (.06, .06), (0, .06)], f, cotes=20), revolution([(0, .06), (.045, .06), (.062, .12), (.045, .19), (0, .19)], v, cotes=20), revolution([(.065, .19), (.07, .21), (.03, .25), (.03, .27), (0, .28)], f, cotes=20)]
    for s in (-1, 1):
        L.append(tube([(s * .08, 0, .04), (s * .092, 0, .12), (s * .07, 0, .20)], .007, f, cotes=6))
    a = np.linspace(0, np.pi, 15)
    L.append(tube(np.stack([.085 * np.cos(a), 0 * a, .18 + .15 * np.sin(a)], 1), .005, f, cotes=6))
    return fusion(L, "lanterne")


def secours(d):
    """La nuit tombe ; trois marins avancent à grand-peine, du sirop jusqu'aux genoux, avec une échelle et des lanternes."""
    crepuscule(.50)
    rue_fond(21, 9)
    reverbere(-3.2, 7.5)
    o, X, Y = lac(x=(-16, 16), y=(-6, 22))
    me = o.data.materials[0]
    panneau((3.0, -5.5, 5.0), (0, 1, .8), 1.8, 320, (.80, .88, 1.0), 2.5)
    B = [marin("m1"), marin("m2", (.50, .28, .16)), marin("m3", (.86, .56, .40))]
    bo = bois("echelle_b", (.78, .50, .20), (.55, .32, .12), 2)
    ec = fusion([tube([(0, s * .24, 0), (4.2, s * .24, 0)], .035, bo, cotes=8) for s in (-1, 1)] + [tube([(.25 + i * .37, -.24, 0), (.25 + i * .37, .24, 0)], .024, bo, cotes=8) for i in range(11)], "echelle")
    la = lanterne()
    lu = lampe((0, 0, 0), 26, (1, .60, .25), .08)
    fs = [Fil(20, me, 10, f"brin{i}") for i in range(9)]
    se = seau()
    c = Camera(32)
    N = .46
    P0 = [V(-.15, -.2, 0), V(-.95, 1.5, 0), V(.75, 2.6, 0)]

    def image(t):
        z = N + .05 * (fbm(X * .5 + 2, Y * .5, 2, 3) - .5)
        mi = 0 * X
        n = 0
        for i, b in enumerate(B):
            ph = t * 4.0 + i * 1.3
            s_ = math.sin(ph)
            av = .55 * (t + .18 * math.sin(2 * ph) / 2)
            p = P0[i] + V(0, -av, .392 * 1.75 + .03 * abs(s_))
            R = rot(17 + 4 * math.cos(ph * 2), 6 * s_, 180 + (4, -3, 8)[i])
            pied = lambda q: (q * .09, .13 * q * s_, -.33 + .17 * max(0, q * math.cos(ph)))
            m = (pied(-1), pied(1))
            if i == 0:
                M = ((-.25, .22, .12), (.27, .24, .30), *m)
            elif i == 1:
                M = ((-.20, .18, .24), (.24, .12, .36), *m)
            else:
                M = ((-.24, .12, .36), (.22, .16, .20), *m)
            b.pose(p, R, 1.75, M, bouche=.25 + .15 * math.cos(ph * 2), yeux=.85, sourcil=-.5, regard=(0, -.2), tete=(-15, 4 * s_, 6 * math.sin(t * 2 + i)))
            for k, q in enumerate((-1, 1)):
                f0 = main_(b, p, R, 1.75, m[k])
                h = max(0, q * math.cos(ph))
                rr = np.hypot(X - f0[0], Y - f0[1])
                z = z + (.07 + .18 * h) * np.exp(-(rr / .20) ** 2) - .03 * np.exp(-((rr - .42) / .14) ** 2)
                mi = mi + (.25 + .3 * h) * np.exp(-((rr - .16) / .10) ** 2)
                u = np.linspace(0, 1, 20)
                if n < 9 and k < 3:
                    a0, a1 = f0 + V(.05 * q, -.02, .08), V(f0[0] + .22 * q, f0[1] - .10, N + .08)
                    fs[n].pose(a0 + (a1 - a0) * u[:, None] + V(0, 0, -.05) * np.sin(np.pi * u)[:, None], .012 + .045 * u ** 3 + .03 * (1 - u) ** 3, .55)
                    n += 1
            if i == 0:
                h_ = main_(b, p, R, 1.75, M[1]) + V(0, -.04, -.05)
            if i == 1:
                e0 = main_(b, p, R, 1.75, M[1]) + V(0, 0, .05)
            if i == 2:
                e1 = main_(b, p, R, 1.75, M[0]) + V(0, 0, .05)
        for f in fs[n:]:
            f.pose(np.linspace(0, .01, 20)[:, None] + V(0, 0, -50), .001)
        bouge(o, np.stack([X, Y, z], -1).reshape(-1, 3), mince=np.clip(mi, 0, .55).ravel())
        la.matrix_world = mat4(h_ + V(0, 0, -.33 * 1.5), rot(7 * math.sin(t * 5), 0, 20), 1.5)
        lu.location = h_ + V(0, -.25, -.25)
        D = Vector(e1 - e0)
        ec.matrix_world = Matrix.Translation(Vector(e0) - D.normalized() * 1.2) @ D.to_track_quat("X", "Z").to_matrix().to_4x4()
        se.matrix_world = mat4((1.25, .4, N - .14), rot(14, 18, 40), 1.7)
        pose_cam(c, t, (0, (.55, -6.3, 1.75), (.05, 0, 1.22), 32), (d, (.25, -6.2, 1.6), (.0, 0, 1.18), 32))
        return dict(genoux=(-.3, -.8, N))
    return image


def lanternes(d):
    """Vingt et une lanternes sur des planches, dans la nuit calme. Rien d'autre."""
    rendu(.50)
    ciel(sol=(-.5, .8, .05), zenith=(.006, .020, .085), horizon=(.10, .15, .30), bas=(.02, .03, .07), nuages=.30, ech=.7, force=1.0, halo=.3, ambiance=.5, teinte_nuage=(.16, .20, .34))
    soleil((.35, .60, -.50), .7, (.50, .65, 1.0), .1)
    rue_fond(40, 17, .03)
    o, X, Y = lac(150, 150, (-34, 34), (-6, 42), mat_melasse(rides=.10, ech=.8, rug=.07))
    bouge(o, np.stack([X, Y, .03 * (fbm(X * .5 + 2, Y * .5, 2, 3) - .5)], -1).reshape(-1, 3), mince=np.zeros(X.size))
    r = np.random.default_rng(6)
    la = Copies(lanterne(force=3.2), 21, "lanternes", True)
    pl = Copies(boite((0, 0, .03), (.52, .24, .06), bois("planche_l", (.55, .33, .15), (.36, .19, .08), 2)), 21, "planches")
    P = []
    for y, n, l in ((-1.5, 5, 2.3), (.5, 7, 3.9), (3.0, 9, 6.0)):
        P += [((i - (n - 1) / 2) * l / (n - 1) * 1.0 + .05 * r.normal(), y + .16 * r.normal() + .22 * math.cos((i - (n - 1) / 2) * .9), 0) for i in range(n)]
    P = np.array(P)
    for x, y, f in ((0, -.5, 16), (-1.7, 1.8, 20), (1.7, 1.8, 20), (0, 4.0, 24)):
        lampe((x, y, 1.5), f, (1, .55, .20), .25)
    an = r.uniform(-.6, .6, 21)
    et = Points("etoiles", 160, uni("etoile", (.85, .92, 1), .3, emission=3.0))
    q = r.random((160, 3))
    et.pose(np.stack([(q[:, 0] - .5) * 260, np.full(160, 190.0), 40 + 200 * q[:, 1]], 1), .18 + .35 * q[:, 2] ** 3)
    se = seau()
    lampe((.9, -4.2, 1.6), 30, (1, .72, .45), .4)
    c = Camera(34)

    def image(t):
        z = .012 * np.sin(t * 1.1 + np.arange(21))
        Q = P + np.stack([0 * z, 0 * z, z], 1)
        pl.pose(Q, np.tile([0, 0, 1.0], (21, 1)), an, 1.0)
        la.pose(Q + V(0, 0, .06), np.tile([0, 0, 1.0], (21, 1)), an, 1.65)
        se.matrix_world = mat4((.0, -2.75, -.10), rot(0, 9, 25), 1.25)
        u = t / d
        pose_cam(c, t, (0, (.25, -7.4, 2.7), (0, .6, .10), 34), (d, (.05, -6.9, 2.8), (0, .6, .08), 34))
        return dict(centre=(0, 0, .6))
    return image


# ------------------------------------------------------------------ 17 : elle fuyait depuis le premier jour
BLEU = (.03, .22, .48)


def enfant(nom, habit, chev, peau_, robe=False, casq=None):
    b = equipage(nom, chev, peau_, gilet=habit, cravate=(.9, .9, .9))
    b.cravate.hide_render = True
    m = b.mats["habit"]
    for q in ("cuisseg", "cuissed"):
        b.L[q].data.materials[0] = m if robe else uni(nom + "_cul", (.20, .12, .07), .7)
    for q in ("tibiag", "tibiad"):
        b.L[q].data.materials[0] = b.mats["peau"]
    if robe:
        j = revolution([(.118, .05), (.165, -.06), (.215, -.17), (.205, -.175), (.10, -.02)], m, cotes=32)
        j.parent = b.racine
        mc = uni(nom + "_ch", chev, .75)
        ru = uni(nom + "_ru", (.95, .85, .20), .5)
        for s in (-1, 1):
            for k in range(4):
                o = sphere((s * (.155 + .012 * k), -.02, .13 - .045 * k), .034 - .003 * k, mc, s=12)
                o.parent = b.tete
            o = sphere((s * .20, -.02, -.055), .026, ru, s=12)
            o.parent = b.tete
    else:
        o = sphere((0, 0, -.035), .12, uni(nom + "_cul", (.20, .12, .07), .7), s=24)
        o.scale, o.parent = (1.04, .96, .78), b.racine
    if casq:
        casquette_(b, casq)
    return b


class Fuites:
    """Coulures de sirop sur la paroi (cylindre) : elles descendent, avec une goutte au bout."""

    def __init__(self, L, mat, R=13.78):
        self.L, self.R = L, R                                                     # (angle°, z départ, z fin, rayon, début, durée)
        self.f = [Fil(44, mat, 10, f"fuite{i}") for i in range(len(L))]

    def pose(self, t):
        for (an, z0, z1, r, d0, du), f in zip(self.L, self.f):
            u = np.linspace(0, 1, 44)
            e = LI(t, d0, d0 + du) if du else 1
            z = z0 + (z1 - z0) * e * u
            q = math.radians(an) + .0035 * np.sin(z * 1.1 + an) * np.clip(u * 4, 0, 1)
            rr = 1.35 * r * (.80 + .20 * np.sin(z * 2.1 - t * 2.5 + an)) * (1 + .8 * np.exp(-((u - .94) / .045) ** 2)) * np.clip(u / .06, .05, 1) ** .5 * np.sqrt(np.clip(1 - (np.clip(u - .94, 0, 1) / .0605) ** 2, 0, 1)) * min(1, .15 + 5 * e)
            f.pose(np.stack([self.R * np.cos(q), self.R * np.sin(q), z], 1), rr, .22 + .15 * np.sin(z * 2) ** 2)


def fuites(d, bas=2.45):
    """Retour en arrière, grand soleil : la cuve bleue fuit de partout ; en bas, des enfants remplissent leurs seaux."""
    jour(.42, nu=.5, zen=(.01, .24, .60), hor=(.62, .86, 1.0), sol_=(-.5, -.6, .5), lum=((.48, .58, -.60), 4.8, (1, .93, .80)))
    sol(paves(c1=(.42, .33, .25), c2=(.64, .53, .42)), 0, 120)
    Cuve(peinture_cuve("cuve_b", BLEU, 1.0, .32), a0=-170, a1=-10, toit=False, echelle_=-104, mat_r=peinture_cuve("riv_b", (.05, .28, .55)))
    panneau((-4.5, -23, 9), (-.5, -14, 4), 1.4, 800, (1, .96, .90), 4)
    me = mat_melasse("fuite_m", ech=3, rides=.1, lueur=.10, ambre=(.50, .12, .006))
    r = np.random.default_rng(12)
    L = [(-90.2, 9.2, .95, .060, -3, 5.6), (-84.9, 6.3, .95, .055, -3.2, 5.2), (-94.8, 7.4, .95, .050, -2.5, 5)]
    L += [(-90 + x, z, z - l, .035 + .03 * q, -1 - 2 * q, 5.5) for x, z, l, q in zip(r.uniform(-13, 13, 20), r.uniform(3.5, 13.5, 20), r.uniform(1.5, 5.5, 20), r.random(20))]
    F = Fuites(L, me)
    G = [enfant("lea", (.90, .06, .10), (.45, .16, .04), (.90, .60, .44), True), enfant("tom", (.95, .62, .05), (.10, .05, .03), (.52, .30, .17), False, (.10, .22, .30)), enfant("sam", (.10, .52, .36), (.70, .36, .08), (.88, .58, .42), False, (.45, .25, .12))]
    Se = [seau(), seau((.95, .68, .05)), seau((.02, .48, .50))]
    pl = [maillage(f"plein{i}", np.zeros((33 * 6, 3)), grille(33, 6), me, attrs=("mince",)) for i in range(3)]
    a, q = np.meshgrid(np.linspace(0, 2 * np.pi, 33), np.linspace(1, 0, 6))
    c = Camera(32)
    X = [math.cos(math.radians(k[0])) * 13.95 for k in L[:3]]
    Yp = [math.sin(math.radians(k[0])) * 13.95 for k in L[:3]]
    K = 1.32

    def image(t):
        F.pose(t)
        for i, (b, s_) in enumerate(zip(G, Se)):
            x, y = X[i], Yp[i]
            sp = V(x, y - .12, .30 + .03 * math.sin(t * 2 + i))
            s_.matrix_world = mat4(sp, rot(0, 0, 20 * i), 1.75)
            n = MIX(.10, .262, LI(t, .5, d)) if i else MIX(.16, .285, LI(t, .5, 4.1))
            rs = (.105 + .045 * n / .30) * .97
            bouge(pl[i], np.stack([sp[0] + 1.75 * q * rs * np.cos(a), sp[1] + 1.75 * q * rs * np.sin(a), np.full(a.shape, sp[2] + 1.75 * n) + .05 * np.exp(-(q / .25) ** 2)], -1).reshape(-1, 3), mince=np.full(a.size, .18))
            cote = (-.60, .62, -.62)[i] if i != 1 else .62
            p = V(x + (.58, .60, -.58)[i], y - .62, .392 * K + .03 * abs(math.sin(t * 5 + i)))
            R = rot(0, 0, (180 - 55, 180 - 50, 180 + 55)[i] - 180 + (0 if True else 0))
            # tournés à moitié vers nous : mains sur le seau
            lac_ = (122, 128, -122)[i]
            R = rot(6, 0, lac_)
            hh = [np.array(R.transposed() @ Vector(sp + V(w * .24, -.12, .42) - p)) / K for w in (-1, 1)]
            g = SS(t, 3.0 + .2 * i, 3.3 + .2 * i) * (1 - SS(t, 4.05, 4.3)) if i == 0 else 0
            go = V(.03, .19, .34)                                                    # elle goûte du bout du doigt
            M = (tuple(hh[1]), tuple(MIX(hh[0], go, g)), (-.085, 0, -.33), (.085, 0, -.33))
            b.pose(p, R, K, M, bouche=.35 + .25 * math.sin(t * 6 + i) ** 2 * (1 - g), yeux=1.1 - .7 * g, regard=(0, -.5 + .5 * g), sourcil=.35, tete=(6 - 10 * g, 5 * math.sin(t * 2.5 + i), (28, 24, -28)[i] * (.4 + .6 * SS(t, 2.9, 3.4))))
        pose_cam(c, t, (0, (1.2, -20.4, 9.2), (-.2, -13.6, 8.6), 32), (1.0, (.9, -20.4, 7.2), (-.2, -13.6, 6.6), 32), (bas + .25, (.35, -21.3, 1.85), (.02, -14, 1.50), 30), (d, (.15, -20.4, 1.55), (.02, -14, 1.15), 28))
        return dict(fuite=(X[0], -13.9, 7.2), seaux=(X[1], -14, 1.0))
    return image


# ------------------------------------------------------------------ 18, 19 : la réparation
def patron():
    """Le propriétaire de la cuve : costume noir, haut-de-forme, grande moustache."""
    b = equipage("patron", (.30, .28, .27), (.90, .60, .46), gilet=(.045, .04, .06), cravate=(.80, .04, .05))
    no = b.mats["habit"]
    for q in ("brasg", "brasd", "avantg", "avantd"):
        b.L[q].data.materials[0] = no
    pa = uni("pantalon_r", (.16, .16, .19), .7)
    for q in ("cuisseg", "cuissed", "tibiag", "tibiad"):
        b.L[q].data.materials[0] = pa
    o = sphere((0, 0, -.035), .12, pa, s=24)
    o.scale, o.parent = (1.04, .96, .78), b.racine
    v = fuseau([(0, .088, .27), (0, .112, .18), (0, .112, .06)], [.040, .055, .030], [.02, .02, .02], uni("plastron", (.95, .94, .90), .6), haut=(0, 1, 0))
    v.parent = b.racine
    b.cravate.hide_render = True
    ro = uni("noeud", (.85, .03, .04), .5)
    for s in (-1, 1):
        o = fuseau([(0, .118, .275), (s * .055, .118, .278)], [.012, .030], [.010, .016], ro, n=8)
        o.parent = b.racine
    ha = uni("feutre", (.035, .03, .045), .45, Coat_Weight=.3)
    L = [revolution([(0, .245), (.235, .245), (.24, .258), (.135, .262), (.130, .48), (.140, .50), (0, .505)], ha, cotes=48), tube(np.stack([.136 * np.cos(np.linspace(0, 6.2832, 41)), .136 * np.sin(np.linspace(0, 6.2832, 41)), np.full(41, .285)], 1), .018, ro, cotes=8)]
    for o in L:
        o.parent = b.tete
    moustache(b, (.55, .53, .50), 1.25)
    for i in range(26):
        q = b.L[f"meche{i}"]
        if q.location.z > .19:
            q.hide_render = True
    mo = rond(.050, .006, uni("laiton", (.95, .62, .15), .2, .9), n=32, cotes=6)
    mo.parent, mo.location, mo.rotation_euler = b.tete, (.053, .150, .168), (math.pi / 2, 0, 0)
    return b


def mur_bleu(peint=True):
    """Morceau de cuve bleue avec coulures ; renvoie le réglage du front de peinture (x)."""
    m = Mat("bleu_peint")
    g = m.n("NewGeometry", sortie=0)
    q = m.n("SeparateXYZ", g, sortie=None).outputs
    v = m.n("CombineXYZ", q[0], m.math("MULTIPLY", q[2], .07), 0.0)
    b, t = m.bruit(g, .8, 4), m.bruit(v, 1.35, 4, .6)
    c = m.melange(m.plage(b, .3, .75), BLEU, tuple(x * .62 for x in BLEU))
    k = m.plage(t, .54, .60)
    c = m.melange(k, c, (.13, .038, .010))
    w = m.n("Value", sortie=None)
    w.outputs[0].default_value = -99
    bo = m.math("ADD", q[0], m.math("ADD", m.math("MULTIPLY", m.math("SUBTRACT", m.bruit(m.n("CombineXYZ", q[0], m.math("MULTIPLY", q[2], 1.0), 0.0), 2.2, 4), .5), .8), m.math("MULTIPLY", m.math("SINE", m.math("MULTIPLY", q[2], 2.3)), .22)))
    p = m.math("LESS_THAN", bo, w.outputs[0])
    st = m.bruit(m.n("CombineXYZ", m.math("MULTIPLY", q[0], 7.0), m.math("MULTIPLY", q[2], .5), 0.0), 1.0, 3)
    c = m.melange(p, c, m.melange(st, (.20, .062, .018), (.34, .12, .04)))
    m.fin(m.principe(c, m.math("SUBTRACT", .38, m.math("MULTIPLY", p, .22)), normale=relief_(m, m.math("ADD", b, m.math("MULTIPLY", m.math("MULTIPLY", st, p), .6)), .12, .05), Coat_Weight=.4, Coat_Roughness=.12))
    return m.m, w.outputs[0]


def repare(d, idee=.62):
    """Le propriétaire, devant sa cuve qui fuit, a une idée."""
    jour(.42, nu=.4, zen=(.01, .24, .60), hor=(.62, .86, 1.0), lum=((.48, .58, -.60), 4.6, (1, .93, .80)))
    sol(paves(c1=(.42, .33, .25), c2=(.64, .53, .42)), 0, 120)
    m, w = mur_bleu()
    Cuve(m, a0=-130, a1=-50, toit=False, echelle_=None)
    panneau((-4.5, -23, 9), (-.5, -14, 4), 1.4, 800, (1, .96, .90), 4)
    me = mat_melasse("fuite_m", ech=3, rides=.1, lueur=.10, ambre=(.50, .12, .006))
    F = Fuites([(-97, 6.5, .4, .055, -3, 5), (-84.5, 5.6, .5, .06, -3, 4.6), (-79, 7, 1.5, .05, -3, 5), (-102, 5, .8, .05, -3, 5), (-93.3, 6.6, 3.2, .05, -3, 6)], me)
    b, se = patron(), seau(plein=melasse_simple())
    go = Points("goutte", 14, me)
    go.pc.attributes.new("mince", "FLOAT", "POINT")
    r = np.random.default_rng(2)
    gv = r.normal(0, 1, (14, 3))
    fl = flaque_(me, 1.25, 4)
    fl.location = (1.15, -15.6, .01)
    c = Camera(34)
    K = 1.85

    def image(t):
        F.pose(t)
        w.default_value = -99
        i = BACK(LI(t, idee, idee + .22))
        ta = max(0, math.sin(t * 13)) * (1 - i)
        p = V(-.05, -16.6, .392 * K + .06 * i * abs(math.sin(max(0, t - idee) * 7)))
        R = rot(0, 0, 180 + 4)
        b.pose(p, R, K, ((-.20, .06, .02), MIX(V(.055 + .01 * ta, .185, .275 + .012 * ta), V(.25, .14, .50), i), (-.08, 0, -.33), (.08, 0, -.33)), bouche=.06 + .42 * i, yeux=.72 + .55 * i, sourcil=-.5 + 1.4 * i, regard=(.7 * (1 - i), .5 * (1 - i)), tete=(-4 - 4 * i, 8 * (1 - i), -12 * (1 - i) + 5))
        hx = p + V(0, 0, 1.56)
        u = t - .30
        if u < 0:
            P = np.tile(hx + V(.02, .02, 4.9 * (.64 ** 2 - (u + .64) ** 2) if u > -.64 else 3), (14, 1))
            rr = np.where(np.arange(14) == 0, .065, 0)
        else:
            P = hx + gv * V(1.1, .8, .0) * u + np.stack([0 * gv[:, 0], 0 * gv[:, 0], (.9 + .5 * np.abs(gv[:, 2])) * u - 4.9 * u * u], 1)
            rr = .028 * (u < .5) * np.ones(14)
        go.pose(P, rr, mince=.3)
        se.matrix_world = mat4((.95, -16.2, .02), rot(0, 0, 25), 1.75)
        pose_cam(c, t, (0, (.25, -21.2, 1.55), (.0, -16, 1.25), 34), (d, (.1, -19.9, 1.55), (.0, -16, 1.32), 34))
        return dict(toi=tuple(p + V(0, 0, 1.7)), fuite=(1.3, -13.7, 2.6))
    return image


def flaque_(mat, r=1.2, g=3):
    a = np.linspace(0, 2 * np.pi, 97)
    ra = r * (1 + .20 * np.sin(a * 2 + g) + .12 * np.sin(a * 5 + g * 2))
    ra[-1] = ra[0]
    k = np.linspace(0, 1, 10)[:, None]
    co = np.stack([k * ra * np.cos(a), k * ra * np.sin(a) * .6, .05 * np.sqrt(np.clip(1 - k ** 5, 0, 1)) * np.ones(97)], -1)
    return maillage("flaque", co.reshape(-1, 3), grille(97, 10), mat, attrs=("mince",))


def marron(d, debut_=.12, fini=1.72, plic=2.42):
    """Il repeint tout en marron au rouleau géant : on ne voit plus les fuites… et le seau rouge sert de pot."""
    jour(.42, nu=.4, zen=(.01, .24, .60), hor=(.62, .86, 1.0), lum=((.48, .58, -.60), 4.6, (1, .93, .80)))
    sol(paves(c1=(.42, .33, .25), c2=(.64, .53, .42)), 0, 120)
    m, w = mur_bleu()
    Cuve(m, a0=-130, a1=-50, toit=False, echelle_=None)
    panneau((-4.5, -23, 9), (-.5, -14, 4), 1.4, 800, (1, .96, .90), 4)
    me = mat_melasse("fuite_m", ech=3, rides=.1, lueur=.10, ambre=(.50, .12, .006))
    F = Fuites([(-97, 6.5, .6, .055, -3, 2), (-84.5, 5.6, .5, .06, -3, 2), (-79, 7, 1.5, .05, -3, 2), (-102, 5, .8, .05, -3, 2), (-92.3, 6.6, 1.2, .05, -3, 2), (-88, 7.5, 3.5, .05, -3, 2)], me)
    F2 = Fuites([(-94.0, 4.3, 2.0, .055, plic - .25, 1.3), (-86.6, 4.9, 2.2, .055, plic + .05, 1.5), (-90.4, 5.2, 3.4, .045, plic + .35, 1.5)], mat_melasse("fuite_n", ech=3, rides=.1, lueur=.9, fonce=(.30, .08, .01)), R=13.84)
    b, se = patron(), seau(plein=uni("peinture_m", (.24, .075, .022), .12, Coat_Weight=1))
    ma, pe = bois("manche_r", (.85, .62, .30), (.66, .42, .18), 2), uni("rouleau", (.22, .07, .02), .4, Coat_Weight=.7)
    ro = tube([(-.62, 0, 0), (.62, 0, 0)], .17, pe, cotes=28)
    fe = metal("fer_r", (.75, .75, .76), .25)
    ar = [Fil(2, ma, 10, "manche"), Fil(4, fe, 8, "etrier")]
    go = Points("peint_g", 60, uni("peint_g", (.24, .075, .022), .2, Coat_Weight=1))
    r = np.random.default_rng(2)
    gk, gv = r.random((60, 4)), r.normal(0, 1, (60, 3))
    fl = flaque_(uni("peinture_m2", (.24, .075, .022), .12, Coat_Weight=1), .8, 4)
    fl.location = (1.25, -16.35, .01)
    c = Camera(32)
    K = 1.85

    def image(t):
        u = LI(t, debut_, fini)
        xf = -4.2 + 8.6 * IOS(u) ** .9
        w.default_value = float(xf if t > debut_ else -99) + (20 * SS(t, fini - .05, fini + .15))
        F.pose(t)
        for f, L in zip(F.f, F.L):                                                  # une fois recouvertes, les coulures disparaissent
            f.o.hide_render = bool(13.7 * math.cos(math.radians(L[0])) < xf - .15 or t > fini)
        F2.pose(t)
        for f, L in zip(F2.f, F2.L):
            f.o.hide_render = t < L[4]
        pf = SS(t, fini - .02, fini + .28)                                          # il pose, fier
        rz = 2.9 + 1.25 * math.sin(t * 8.5)
        rx = min(xf - .25, 1.9)
        ry = -math.sqrt(13.95 ** 2 - min(rx, 3) ** 2) - .12
        RO = V(rx, ry, rz)
        x = MIX(-1.05 + 1.5 * u, .0, pf)
        p = V(x, -16.5, .392 * K + .05 * abs(math.sin(t * 8.5)) * (1 - pf))
        R1, R2 = 20 - 40 * u, 180 - 4
        R = rot(0, 0, MIX(R1, R2, pf))
        me_ = MIX(RO, V(.95, -16.4, .30), .78)
        g0 = V(1.05, -16.25, .55)                                                     # le rouleau posé contre le mur à la fin
        RO = MIX(RO, V(1.55, -14.05, 2.85), pf)
        bas_ = MIX(p + V(.15, .15, .15), V(1.45, -15.6, .05), pf)
        d_ = (RO - bas_) / np.linalg.norm(RO - bas_)
        ro.matrix_world = mat4(RO, rot(t * 400 * (1 - pf), 0, 0))
        ar[0].pose(np.stack([bas_, RO - d_ * .42]), .032)
        ar[1].pose(np.stack([RO - d_ * .42, RO - d_ * .40 + V(.72, 0, 0), RO + V(.74, 0, 0), RO + V(.60, 0, 0)]), .016)
        h = [np.array(R.transposed() @ Vector(bas_ + d_ * q - p)) / K for q in (.55, .95)]
        fi = ((-.17, .09, .02), (.17, .09, .02), (-.10, 0, -.33), (.10, 0, -.33))         # mains sur les hanches
        M = mele((tuple(h[0]), tuple(h[1]), (-.10, .03, -.33), (.10, -.03, -.33)), fi, pf)
        gl = SS(t, plic + .18, plic + .36)                                          # les fuites reviennent : il regarde de côté
        b.pose(p, R, K, M, bouche=.35 * (1 - gl) + .10, yeux=.80 + .45 * gl, sourcil=.35 + .5 * gl, regard=(-.95 * gl, .35 * gl), tete=(-6 * pf + 3 * gl, 0, -8 * gl), ecrase=(1, 1, 1))
        ag = (gk[:, 0] + t * 1.6) % 1
        go.pose(RO + np.stack([(gk[:, 1] - .5) * 1.3, -.1 - 1.3 * gk[:, 2] * ag, .5 * gk[:, 3] * ag - 3.5 * ag ** 2], 1), (.012 + .03 * gk[:, 3] ** 2) * (1 - pf) * (t > debut_))
        se.matrix_world = mat4((.98, -16.9, .02), rot(0, 0, 25), 1.75)
        pose_cam(c, t, (0, (.15, -22.2, 1.9), (.0, -15, 2.05), 32), (fini, (.1, -21.8, 1.8), (.0, -15, 2.05), 32), (d, (.05, -20.7, 1.65), (.05, -15.5, 1.60), 32))
        return dict(toi=tuple(p + V(0, 0, 1.75)), mur=(0, -13.8, 4.2))
    return image


SCENES = dict(vague=vague, sprint=sprint, boston=boston, bascule=bascule, dechire=dechire, part=part, attends=attends, cuillere=cuillere, montagne=montagne, dense=dense, avalanche=avalanche, arrache=arrache, metro=metro, piege=piege, froid=froid, secours=secours, lanternes=lanternes, fuites=fuites, repare=repare, marron=marron)
