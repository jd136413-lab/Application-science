"""Apollo 12 (1969) : la fusée frappée deux fois par la foudre. Jouets, pas à l'échelle. Fil rouge : un canard de bain jaune pendu à une ficelle.
Ciel : gris, pluvieux, chargé, mais jamais d'autre éclair que ceux de la fusée. La fusée monte toujours droit ; seule la capsule perd ses repères."""
from decor import *
from arret import Copies, fusion, famille, mat4, lit_co
from jupiter import mat_nuage, cumulus, eclair_, Stries

ORDRE = dict(frappe=1, dedans=2, depart=3, trente=(3, 2.45), piles=4, alarmes=(4, 1.15), second=5, haut=(5, .98), arret=6, houston=(6, 1.15),
             reconnait=7, essai=(7, 1.75), bouton=8, chef=9, quoi=(9, 1.15), clic=10, sauves=11, toile=12, secret=13, lune=(13, 2.55), ouvrent=14, orage=15, declenche=16)

BLANC, NOIR, ROUGE, JAUNE = (.90, .91, .93), (.012, .013, .017), (.80, .03, .015), (1.0, .62, .01)


GROS = 1.28                                                                     # fusée un peu dodue : un jouet


# ------------------------------------------------------------------ outils
def rv(pts, mat, cotes=48, nom="rev"):
    """Révolution à arêtes vives (chaque point du profil est doublé)."""
    return revolution(np.repeat(np.asarray(pts, float), 2, 0), mat, nom, cotes)


def pan(r0, r1, z0, z1, a0, a1, mat, n=16):
    """Plaque courbe collée sur un cylindre ou un cône."""
    a = np.radians(np.linspace(a0, a1, n))
    co = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1) for r, z in ((r0, z0), (r1, z1))])
    return maillage("pan", co, grille(n, 2), mat)


def coups(t, *T):
    """Lumière d'un éclair : part d'un coup, tremble, s'éteint."""
    k = 0.0
    for t0 in T:
        for dt, a in ((0, 1.0), (.10, .7), (.22, .85), (.36, .4)):
            e = t - t0 - dt
            if e >= 0:
                k = max(k, a * math.exp(-9 * e))
    return k


class Canard:
    """Canard de bain, 1 de haut, posé en z = 0, face à +y. pose(M, regard, herisse, scotch)."""

    def __init__(self, nom="canard", ficelle=0.0):
        m = Mat("plastique_j")
        p = pos(m, 1, True)
        f = m.n("LayerWeight", .5, sortie=1)
        m.fin(m.principe(m.melange(m.plage(f, .2, .9), JAUNE, (1.0, .36, .0)), .22, Coat_Weight=.9, Coat_Roughness=.08, Subsurface_Weight=.2, Subsurface_Radius=(.10, .05, .01)))
        o_, b_, n_ = uni("bec", (1.0, .20, .01), .25, Coat_Weight=.6), uni("oeil_b", (.97, .97, .97), .12), uni("oeil_n", (.008, .008, .01), .08)
        L = [fuseau([(0, -.50, .44), (0, -.34, .36), (0, -.05, .28), (0, .22, .27), (0, .36, .30)], [.04, .24, .37, .33, .16], [.03, .17, .27, .26, .14], m.m, cotes=40),
             sphere((0, .12, .70), .265, m.m, s=40)]
        for s in (-1, 1):
            o = sphere((0, 0, 0), .2, m.m, s=28)
            o.scale, o.location, o.rotation_euler = (.42, 1.15, .72), (s * .335, -.06, .36), (.35, 0, s * .22)
            L.append(o)
        b = [fuseau([(0, .33, .665), (0, .43, .66), (0, .505, .675)], [.115, .125, .05], [.045, .030, .012], o_, cotes=24), fuseau([(0, .33, .625), (0, .41, .610), (0, .46, .61)], [.09, .09, .04], [.03, .022, .010], o_, cotes=24)]
        self.e = famille(nom, L + b)
        self.P, self.H = [], []
        for s in (-1, 1):
            w = sphere((s * .105, .318, .775), .072, b_, s=24)
            w.scale = (1, .55, 1.15)
            q = sphere((0, 0, 0), .036, n_, s=18)
            q.scale = (1, .5, 1.1)
            self.P.append((q, s))
            for o in (w, q):
                o.parent = self.e
        for i in range(5):                                                      # la houppette, qui se dresse quand la foudre passe
            o = fuseau([(0, 0, 0), (0, -.01, .09), (0, -.05, .17)], [.030, .026, .006], [.030, .026, .006], m.m, cotes=12, n=12)
            o.parent = self.e
            self.H.append(o)
        bl = uni("scotch", (.92, .92, .95), .5)
        self.S = [boite((0, .512, .66), (.30, .012, .075), bl), boite((0, .518, .66), (.30, .012, .075), bl)]
        for o, a in zip(self.S, (.75, -.75)):
            o.rotation_euler = (0, a, 0)
            o.parent = self.e
        self.f = tube([(0, .10, .93), (0, .10, .93 + max(ficelle, .01))], .010, uni("ficelle", (.92, .88, .80), .8), cotes=6)
        self.f.parent, self.f.hide_render = self.e, not ficelle
        self.l = ficelle

    def pose(self, M, regard=(0, 0), herisse=0.0, scotch=False, t=0.0):
        self.e.matrix_world = M
        for q, s in self.P:
            q.location = (s * .102 + .026 * regard[0], .362 - .006 * abs(regard[0]), .775 + .034 * regard[1])
        for i, o in enumerate(self.H):
            a = (i - 2) * (.16 + .40 * herisse)
            o.matrix_local = Matrix.Translation((0, .06, .945)) @ rot(22 - 24 * herisse + 6 * herisse * math.sin(t * 50 + i), math.degrees(a), 0).to_4x4() @ Matrix.Diagonal((1, 1, .7 + 1.1 * herisse, 1))
        for o in self.S:
            o.hide_render = not scotch

    def pend(self, p, k=.5, lacet=180, sx=0.0, sy=0.0, **q):
        """Pendu au point p par sa ficelle ; sx, sy : balancement en degrés."""
        h = .93 + self.l
        self.pose(Matrix.Translation(Vector([float(x) for x in p])) @ rot(sy, sx, 0).to_4x4() @ rot(0, 0, lacet).to_4x4() @ Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation((0, -.10, -h)), **q)


class Fusee:
    """Saturn V en jouet : bas des tuyères en z = −.15, pointe à 9,8."""

    def __init__(self, tuy=True):
        w = Mat("blanc_f")                                                       # tôle blanche à nervures
        p = pos(w, 1, True)
        x = w.n("SeparateXYZ", p, sortie=None).outputs
        ner = w.math("SINE", w.math("MULTIPLY", w.math("ARCTAN2", x[1], x[0]), 90.0))
        b = w.bruit(p, 2.2, 5, .6)
        c = w.melange(w.math("MULTIPLY", w.plage(b, .50, .78), .5), BLANC, (.60, .62, .66))
        w.fin(w.principe(c, .36, normale=relief_(w, ner, .16, .02), Coat_Weight=.25))
        w, n, ar, ro = w.m, uni("noir_f", NOIR, .32, Coat_Weight=.4), metal("argent_f", (.80, .82, .86), .22, .3, .2), uni("rouge_f", ROUGE, .35, Coat_Weight=.4)
        tu = metal("tuyere", (.22, .20, .20), .35, 0, .5)
        R, r2, r3 = .66, .44, .26
        L = [rv([(0, .32), (R, .35), (R, 3.30), (R - .015, 3.32), (R - .015, 3.72), (R, 3.75), (R, 5.55), (r2, 6.0), (r2, 7.05), (r3, 7.75)], w, 96), rv([(r3, 7.75), (r3, 8.33)], ar, 64), rv([(r3 + .012, 8.33), (r3 + .012, 8.37), (.07, 8.78), (.05, 8.80), (0, 8.80)], w, 64)]
        for z, h, d in ((.55, .55, 0), (1.75, .50, 45), (3.32, .40, 0)):
            for k in range(4):
                L.append(pan(R + .006, R + .006, z, z + h, k * 90 + d, k * 90 + d + 45, n))
        L += [rv([(R + .008, 2.50), (R + .008, 2.62)], ro, 72), rv([(R + .007, 5.42), (R + .007, 5.55)], n, 72), rv([(r2 + .006, 6.0), (r2 + .006, 6.16)], n, 64), rv([(r2 + .006, 6.90), (r2 + .006, 7.05)], n, 64), rv([(r3 + .006, 7.78), (r3 + .006, 7.82)], n, 48), rv([(r3 + .006, 8.24), (r3 + .006, 8.30)], n, 48)]
        for z in (1.30, 2.95, 4.35, 4.95):
            L.append(rv([(R, z), (R + .014, z + .01), (R + .014, z + .05), (R, z + .06)], w, 72))
        for k in range(4):
            a = math.radians(45 + 90 * k)
            o = rv([(.24, 0), (.24, .25), (.03, 1.0), (0, 1.0)], w, 28)
            o.location = (.60 * math.cos(a), .60 * math.sin(a), .30)
            L.append(o)
            o = tube([(.67 * math.cos(a + .785), .67 * math.sin(a + .785), .6), (.67 * math.cos(a + .785), .67 * math.sin(a + .785), 5.3)], .022, w, cotes=8)
            L.append(o)
        if tuy:
            for x, y in [(0, 0)] + [(.44 * math.cos(math.radians(45 + 90 * k)), .44 * math.sin(math.radians(45 + 90 * k))) for k in range(4)]:
                o = rv([(.08, .36), (.10, .22), (.155, .02), (.185, -.15), (.165, -.15), (.08, .2)], tu, 28)
                o.location = (x, y, 0)
                L.append(o)
        # tour de sauvetage
        L += [rv([(0, 9.12), (.062, 9.12), (.062, 9.62), (.02, 9.80), (0, 9.80)], w, 28), rv([(.064, 9.20), (.064, 9.27)], ro, 28), rv([(.064, 9.52), (.064, 9.56)], n, 28)]
        for k in range(4):
            a, q = math.radians(45 + 90 * k), math.radians(135 + 90 * k)
            A, B, A2 = V(.10 * math.cos(a), .10 * math.sin(a), 8.72), V(.045 * math.cos(a), .045 * math.sin(a), 9.14), V(.045 * math.cos(q), .045 * math.sin(q), 9.14)
            L += [tube([A, B], .011, ro, cotes=6), tube([A, A2], .008, ro, cotes=6)]
        a = fusion(L, "saturn")
        F = []
        for k in range(4):                                                        # ailerons
            o = maillage("aileron", [(.70, -.02, .30), (1.22, -.012, .22), (1.22, -.012, .55), (.70, -.02, 1.0), (.70, .02, .30), (1.22, .012, .22), (1.22, .012, .55), (.70, .02, 1.0)], [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (3, 2, 6, 7), (0, 4, 5, 1)], w, lisse=False)
            o.rotation_euler.z = math.radians(45 + 90 * k)
            F.append(o)
        self.e = famille("fusee", [a, fusion(F, "ailerons", lisse=False)])

    def pose(self, M):
        self.e.matrix_world = M @ Matrix.Diagonal((GROS, GROS, 1, 1))


class Flamme:
    """Panache sous la fusée : manteau orange et cœur clair, dans le repère de la fusée (vers −z)."""

    def __init__(self, na=40, nz=70, force=3.6):
        self.na, self.nz = na, nz
        self.L = []
        for i, (c, f, p_) in enumerate((((1.0, .07, .004), force * .62, 1.4), ((1.0, .72, .28), force * 1.4, 1.1))):
            m = Mat(f"panache{i}")
            fa = m.math("POWER", m.math("SUBTRACT", 1.0, m.n("LayerWeight", .5, sortie=1)), p_)
            k = m.attr("k")
            co = m.rampe(k, (0, (1.0, .55, .16) if i == 0 else (1, .90, .62)), (.22, (1.0, .24, .015) if i == 0 else (1, .62, .18)), (.75, c if i == 0 else (1.0, .28, .03)))
            m.fin(m.n("MixShader", m.math("MULTIPLY", fa, m.attr("op"), borne=True), m.n("BsdfTransparent"), m.n("Emission", co, f)))
            o = maillage(f"panache{i}", np.zeros(((na + 1) * nz, 3)), grille(na + 1, nz), m.m, attrs=("k", "op"))
            o.visible_shadow = False
            self.L.append(o)

    def pose(self, M, long, t, r=1.0, op=1.0):
        k = np.linspace(0, 1, self.nz)
        a = np.linspace(0, 2 * np.pi, self.na + 1)
        A, K = np.meshgrid(a, k)
        for i, o in enumerate(self.L):
            l = long * (1, .62)[i]
            z = K * l
            n = fbm(np.cos(A) * 1.3 + 5 + i, np.sin(A) * 1.3 + z * .9 - t * 13, 3, 7) - .5
            ra = r * GROS * (.62, .34)[i] * (.75 + .55 * np.sin(np.clip(K * 1.9, 0, 1.57)) - .55 * K ** 2.2 * (1, 1.4)[i]) * (1 + n * (.35 + .9 * K))
            bouge(o, np.stack([ra * np.cos(A), ra * np.sin(A), -.05 - z], -1).reshape(-1, 3), k=K.ravel(), op=(op * np.clip(K * 14 + .3, 0, 1) * (1 - K ** 1.5)).ravel())
            o.matrix_world = M


class Foudre:
    """Éclair : cœur blanc, halo violet, branches. tracé(graine) → liste de (points, rayon) ; plusieurs variantes qui se succèdent en tremblant."""

    def __init__(self, trace, n=3, halo=6.0, coul=(.62, .74, 1.0), force=16, g=1):
        co = brille("coeur_f", coul, force)
        m = Mat("halo_f")
        f = m.math("POWER", m.math("SUBTRACT", 1.0, m.n("LayerWeight", .5, sortie=1)), 3.0)
        m.fin(m.n("MixShader", m.math("MULTIPLY", f, .50), m.n("BsdfTransparent"), m.n("Emission", (.30, .26, 1.0), 3.2)))
        self.V = []
        for i in range(n):
            A, B = [], []
            for P, r in trace(g + i * 11):
                u = np.linspace(0, 1, len(P))
                A.append(tube(P, r * (1 - .55 * u) * (.8 + .4 * np.random.default_rng(i).random(len(P))), co, cotes=7))
                B.append(tube(P[::2], r * halo * (1 - .6 * u[::2]), m.m, cotes=12))
            a, b = fusion(A, "eclair"), fusion(B, "halo")
            for o in (a, b):
                o.visible_shadow = False
            self.V.append((a, b))

    def pose(self, t, on, M=None):
        """on : intensité 0..1 ; sous 0,12, invisible."""
        q = int(t * 15) % len(self.V)
        for i, V_ in enumerate(self.V):
            for o in V_:
                o.hide_render = bool(i != q or on < .12)
                if M is not None:
                    o.matrix_world = M


def branches(P, n, l, r, g, sens=(0, 0, -1)):
    """Petites fourches qui partent d'un trait."""
    R = np.random.default_rng(g)
    L = []
    for i in range(n):
        k = R.integers(len(P) // 8, len(P) * 7 // 8)
        v = R.normal(0, 1, 3) * [1, .6, .7] + np.array(sens) * .9
        v *= l * R.uniform(.5, 1.2) / np.linalg.norm(v)
        q = eclair_(P[k], P[k] + v, int(R.integers(9999)), a=.55)
        L.append((q, r * R.uniform(.35, .6)))
        if i % 2:
            w = R.normal(0, 1, 3) * .5 + v / np.linalg.norm(v)
            j = len(q) // 2
            L.append((eclair_(q[j], q[j] + w * l * .35, int(R.integers(9999)), a=.55), r * .25))
    return L


def grimpe(r, z0, z1, a0, tours, g, e=.05):
    """Étincelle qui court sur un cylindre."""
    R = np.random.default_rng(g)
    u = np.linspace(0, 1, 46)
    a = a0 + tours * 6.283 * u + np.cumsum(R.normal(0, .11, 46))
    z = z0 + (z1 - z0) * u + R.normal(0, .05, 46)
    rr = np.array([(r(q) if callable(r) else r) for q in z]) + e + np.abs(R.normal(0, .03, 46))
    return np.stack([rr * np.cos(a), rr * np.sin(a), z], 1)


def profil_f(z):
    return float(np.interp(z, [0, 5.55, 6.0, 7.05, 7.75, 8.35, 8.8, 9.8], [.68, .68, .46, .46, .28, .28, .09, .07])) * GROS


def temps_gris(expo=.45, nuages=.85, force=1.0, cle=3.0, vif=1.0):
    """Ciel couvert et pluvieux, bleu-violet ; lumière chaude de côté, contre-jour froid. Renvoie (soleil, contre-jour)."""
    rendu(expo)
    ciel(sol=(-.5, .7, .35), zenith=(.022, .045, .17), horizon=(.22, .30, .60), bas=(.10, .15, .28), nuages=nuages, ech=1.3, force=force, halo=.5, teinte_nuage=(.30, .35, .62))
    return soleil((.55, .60, -.55), cle, (1, .90, .78), .05), soleil((-.7, -.45, -.25), 2.2, (.42, .62, 1.0), .2)


class Nuages:
    """Gros nuages choux-fleurs posés un par un : L = (x, y, z, taille)."""

    def __init__(self, L, g=5, clair=(.62, .62, .80), ombre=(.14, .11, .27), em=.05, brume=None):
        m = mat_nuage("nuee_f", clair, ombre, em=em, brume=brume)
        M, self.L = [cumulus(m, g * 10 + i) for i in range(3)], []
        R = np.random.default_rng(g)
        for i, (x, y, z, s) in enumerate(L):
            o = M[i] if i < 3 else lier(bpy.data.objects.new("nu", M[i % 3].data))
            o.scale, o.rotation_euler, o.location = (s * 1.35, s * 1.1, s), (0, 0, R.uniform(0, 6.28)), (x, y, z)
            self.L.append((o, V(x, y, z)))
        for o in M[len(L):]:
            o.location = (0, 0, 900)

    def pose(self, d=(0, 0, 0), par=0.0):
        for o, p in self.L:
            o.location = p + np.array(d, float) * (1 if not par else par / (par + max(0, p[1])))


def cote(z=-26.0, t=420.0, brume=((.36, .46, .70), 150, .92)):
    """La côte vue de haut : mer, plage, terre verte, champs et lagunes."""
    m = Mat("cote")
    p = pos(m)
    b = m.bruit(p, .035, 7, .58, .3)
    x = m.n("SeparateXYZ", p, sortie=0)
    h = m.math("ADD", b, m.math("MULTIPLY", x, -.0045))
    g = m.bruit(p, .22, 6, .62)
    te = m.melange(m.plage(g, .38, .62), (.030, .135, .045), (.16, .25, .06))
    c = m.rampe(h, (0, (.010, .085, .20)), (.44, (.02, .22, .34)), (.49, (.10, .46, .50)), (.505, (.80, .66, .40)), (.53, (.70, .55, .30)), (1, (0, 0, 0)))
    c = m.melange(m.plage(h, .525, .545), c, te)
    m.fin(m.principe(c, m.plage(h, .49, .51, .14, .9), normale=relief_(m, m.bruit(p, .8, 5, .65), .25, .3)), brume)
    return sol(m.m, z, t)


# ------------------------------------------------------------------ 1 : frappée
def trace_fusee(haut, bas, r=.075):
    """Du nuage à la pointe, le long de la fusée, puis par le feu jusqu'en bas (repère de la fusée)."""
    def f(g):
        A = eclair_(haut, (0, 0, 9.8), g, a=.42)
        B = eclair_((0, 0, -3.0), bas, g + 1, a=.40)
        L = [(A, r), (B[::-1], r * .9)] + branches(A, 6, 3.2, r, g, (.3, 0, -.5)) + branches(B, 5, 3.0, r, g + 2)
        for k in range(3):
            L.append((grimpe(profil_f, 9.5, .2, k * 2.1 + g, .55 * (-1) ** k, g + k), r * .42))
        return L
    return f


def frappe(d, T=(-.05, .62, 1.15)):
    temps_gris(.50)
    f, fl = Fusee(), Flamme()
    cote()
    e = Foudre(trace_fusee((4.4, 2.0, 17.5), (-2.6, -1.0, -19), .10), 4)
    N = Nuages([(-7, 13, 12.5, 5.2), (6.5, 12, 13.5, 5.6), (0, 16, 15.5, 6.5), (-10, 17, 4.5, 4.6), (10.5, 16, 4.0, 5.0), (-5, 20, -3, 4.6), (8, 21, -5, 5.5), (1, 24, 3, 6)])
    F = Fumee(150, (.95, .80, .70), .55, .25, .8, g=2)
    S = Stries(170, (.72, .84, 1.0), .9, 2, (20, 14, 24))
    l1, l2, l3 = lampe((2.0, -2.5, 11.5), 1, (.60, .70, 1), 1.0), lampe((-3.2, 5, 4), 1, (.50, .55, 1), 1.5), lampe((0, -1.6, -2.4), 900, (1, .42, .12), .8)
    c = Camera(30)

    def image(t):
        k = coups(t, *T)
        M = mat4((.55 - .10 * t, 0, -.9 + .55 * t), rot(0, -14, 0) @ rot(0, 0, 20 + 14 * t))
        f.pose(M)
        R = mat4((.55 - .10 * t, 0, -.9 + .55 * t), rot(0, -14, 0))
        fl.pose(R, 8.5 + .6 * math.sin(t * 30), t)
        e.pose(t, k, R)
        q = np.array(R @ Vector((0, 0, -6.5)))
        F.jet(q, (.6, 0, -6.5), t, 1.2, .7, 2.0, .9, .10)
        S.pose(-t * 26, .9, .40)
        l1.data.energy, l2.data.energy = 26000 * k, 22000 * k
        N.pose((0, 0, -1.6 * t))
        u = t / d
        c.pose((1.6 - 1.2 * u, -15.0 + 1.7 * OUT(u), -.2), (-.05, 0, 3.15 + .3 * u), 30, tremble=.5 + 1.3 * k, t=t)
        return dict(nez=tuple(R @ Vector((0, 0, 9.5))))
    return image


# ------------------------------------------------------------------ 3, 4 : le départ, puis l'éclair à 36 secondes
def portique():
    """Tour de lancement rouge (à gauche de la fusée) et table ; les bras tournent à part."""
    ro, gr = uni("rouge_t", (.78, .05, .02), .45), beton("table", (.40, .40, .42), .6)
    L = []
    X, Y, H = (-3.5, -2.1), (-.7, .7), 11.0
    for x in X:
        for y in Y:
            L.append(boite((x, y, H / 2), (.14, .14, H), ro))
    for k in range(12):
        z = k * 1.0
        for y in Y:
            L.append(boite((-2.8, y, z), (1.5, .09, .09), ro))
            if k < 11:
                L.append(tube([(X[k % 2], y, z), (X[1 - k % 2], y, z + 1)], .04, ro, cotes=5))
        for x in X:
            L.append(boite((x, 0, z), (.09, 1.5, .09), ro))
        L.append(boite((-2.8, 0, z + .02), (1.4, 1.4, .05), uni("gris_t", (.35, .36, .40), .6)))
    L += [boite((-2.8, 0, 11.5), (.5, .5, 1.0), ro), boite((-2.1, 0, 12.0), (2.8, .22, .22), ro), tube([(-2.8, 0, 12), (-2.8, 0, 13.4)], .05, uni("blanc_t", BLANC, .4))]
    e = [fusion(L, "portique", lisse=False), boite((-.9, 0, -.75), (8.2, 5.0, .9), gr, biseau=.08), boite((-.9, 0, -1.9), (11, 7, 1.5), gr, biseau=.2)]
    bj = uni("bras", (.90, .58, .05), .45)
    B = []
    for z in (2.9, 5.0, 6.6, 8.5):
        o = fusion([boite((.55, 0, 0), (1.1, .26, .05), bj), boite((.55, -.12, .14), (1.1, .03, .03), bj), boite((.55, .12, .14), (1.1, .03, .03), bj), boite((1.08, 0, .06), (.10, .34, .30), bj)], "bras", lisse=False)
        B.append((o, z))
    return e, B


def parapluie(c1=JAUNE, c2=None, r=.62):
    m = Mat("toile_p")
    q = m.n("SeparateXYZ", pos(m, 1, True), sortie=None).outputs
    k = m.plage(m.math("SINE", m.math("MULTIPLY", m.math("ARCTAN2", q[1], q[0]), 4.0)), -.05, .05)
    m.fin(m.principe(m.melange(k, c1, c2 or tuple(x * .78 for x in c1)), .5, emission=c1, force=.10, Coat_Weight=.3))
    a, k = np.meshgrid(np.linspace(0, 2 * np.pi, 65), np.linspace(.02, 1, 12))
    R_ = r * np.sin(k * 1.35) * (1 - .06 * np.abs(np.sin(4 * a)) * k ** 2)
    o = maillage("parapluie", np.stack([R_ * np.cos(a), R_ * np.sin(a), r * .72 * np.cos(k * 1.35) + .02 * np.abs(np.sin(4 * a)) * k], -1).reshape(-1, 3), grille(65, 12), m.m)
    f = uni("manche", (.06, .05, .05), .3, .4)
    return famille("parapluie", [o, tube([(0, 0, r * .85), (0, 0, -.62), (0, .05, -.70), (0, .11, -.66)], .016, f, cotes=8), sphere((0, 0, r * .86), .03, f, s=12)])


def badaud(nom, habit, cheveux=(.08, .04, .02), peau=(.80, .47, .30)):
    b = Bonhomme(nom, habit, "aventurier", cheveux=cheveux, peau=peau)
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    return b


def main_(b, M, c="d"):
    """Place d'une main dans le décor (après b.pose)."""
    return np.array(b.racine.matrix_world @ b.L["main" + c].location)


def depart(d, feu_=.10):
    temps_gris(.52, cle=3.2)
    f, fl = Fusee(), Flamme()
    Y = 17.0
    e, B = portique()
    for o in e:
        o.location = V(*o.location) + V(0, Y, 0)
    her = Mat("herbe")
    p = pos(her)
    b1 = her.bruit(p, .5, 6, .65)
    her.fin(her.principe(her.melange(her.plage(b1, .35, .65), (.035, .12, .035), (.14, .24, .06)), .8, normale=relief_(her, her.bruit(p, 9, 4, .7), .6, .1)), ((.30, .38, .62), 120, .9))
    sol(her.m, -2.6, 300)
    Nuages([(-9, 34, 20, 6), (7, 36, 21, 7), (0, 42, 24, 8), (-16, 44, 12, 6), (17, 44, 11, 6.5)])
    F = Fumee(190, (1.0, .74, .52), .62, .30, .7, g=3)
    fk = np.random.default_rng(3).random((190, 4))
    G = Points("feu_bas", 60, feu("feu_b", 1.0, 5.0))
    S = Stries(190, (.75, .86, 1.0), .9, 2, (14, 20, 16))
    K = 1.5
    gens = [(badaud("g1", (.05, .30, .62)), (-1.15, .55), (.95, .12, .06)), (badaud("g2", (.82, .10, .16), (.55, .28, .06)), (1.25, .25), (.02, .50, .55)), (badaud("g3", (.95, .55, .04), (.03, .02, .02), (.45, .24, .13)), (.22, -.45), JAUNE)]
    PA = [parapluie(c_, r=.60) for _, _, c_ in gens]
    ca = Canard("c_dep")
    lf = lampe((0, Y - 2.4, 0), 1, (1, .45, .14), 1.2)
    c = Camera(30)

    def image(t):
        m = max(0, t - feu_)
        h = .10 * m + 1.05 * m ** 2
        M = mat4((0, Y, .15 + h), rot(0, 0, 30))
        f.pose(M)
        on = SS(t, 0, .12)
        fl.pose(mat4((0, Y, .15 + h)), 1.2 + 5.5 * SS(t, .1, 1.6), t, 1.05, on)
        lf.location.z = h - 1.0
        lf.data.energy = 5200 * on
        for i, (o, z) in enumerate(B):
            o.matrix_world = mat4((-2.1, Y, z), rot(0, 0, 78 * SS(t, .05 + i * .06, .75 + i * .06)))
        # la fumée roule des deux côtés de la table
        u = (fk[:, 0] + t * .42 + .18) % 1
        s_ = np.where(fk[:, 1] < .5, -1, 1)
        x = s_ * (1.0 + 9.5 * u ** .8 * (.5 + .8 * fk[:, 2]))
        z = -1.4 + 3.4 * u ** 1.2 * fk[:, 3] + .5 * np.sin(u * 7 + fk[:, 3] * 9)
        F.p.pose(np.stack([x, Y - 2.2 + 3.5 * (fk[:, 2] - .5) * (1 + u), z], 1), (.5 + 1.6 * u) * (.7 + .6 * fk[:, 1]), op=.95 * np.clip(u * 9, 0, 1) * (1 - u) ** .8 * on)
        v = (fk[:60, 0] * 3 + t * 2.4) % 1
        G.pose(np.stack([(fk[:60, 1] - .5) * (1.5 + 5 * v), Y - 2.0 + 0 * v, -.9 + 1.0 * v * fk[:60, 2]], 1), (.35 + .8 * v), op=np.sin(np.pi * v) * on * .9)
        S.pose(-t * 15, .55, .55, c=(0, 4, 4), e=.007, vide=0)
        for i, ((b, (x, y), _), pa) in enumerate(zip(gens, PA)):
            s = .04 * max(0, math.sin(t * 9 + i * 2)) * (t > .5)
            le = SS(t, .25 + .12 * i, .6 + .12 * i)
            R = rot(0, 0, (12, -10, 4)[i])
            g = ((-.18, .14, .44 + .03 * math.sin(t * 3 + i)), MIX(V(.20, .08, .05), V(.24, .16, .56), le), (-.075, 0, -.33), (.075, 0, -.33))
            p = V(x, y, -2.6 + .36 * K + 2.6 + s)
            b.pose(p, R, K, g, tete=(-16 - 10 * SS(t, .3, 2), 0, (14, -12, 0)[i]), bouche=.6)
            pa.matrix_world = mat4(np.array(b.racine.matrix_world @ Vector((-.20, .14, .98))), R @ rot(4, -6 + 3 * math.sin(t * 2 + i), 0), K * .98)
        q = main_(gens[2][0], None)
        ca.pose(mat4(q + V(0, 0, .02), rot(0, 0, 200 + 14 * math.sin(t * 9)), .62), t=t)
        u = t / d
        pose_cam(c, t, (0, (.5, -5.9, 1.05), (0, 2, 3.35), 27), (d, (.1, -5.3, .85), (0, 2, 4.35), 27), tremble=.5 + .5 * on)
        return dict(fusee=(0, Y, h + 9), gens=(0, 0, 2))
    boite((0, 0, -1.3), (40, 6, 2.6), her.m)
    return image


def trente(d, T=1.72):
    temps_gris(.50, .9, cle=2.8)
    f, fl = Fusee(), Flamme()
    Z = -24.0
    cote(Z, brume=((.24, .32, .58), 130, .9))
    e, B = portique()
    for o in e:
        o.location, o.scale = V(*o.location) * .55 + V(0, 0, Z + 1.3), (.55, .55, .55)
    for o, z in B:
        o.hide_render = True
    N = Nuages([(-8, 5, 15.5, 6.5), (8, 6, 16, 7), (0, 10, 17, 8), (-17, 12, 15, 7), (18, 12, 15.5, 7), (-3, -7, 17.5, 4.2), (6, -3, 18.5, 4.5), (-20, 30, 9, 7), (21, 34, 8, 8), (3, 44, 9, 9)], g=8)
    n = 130
    k = np.random.default_rng(5).random((n, 4))
    F = Points("colonne", n, bouffee("colonne", (1, .86, .76), .62, .30, .35))
    S = Stries(200, (.75, .86, 1.0), .9, 2, (34, 16, 44))
    e_ = Foudre(trace_fusee((-3.5, 3, 20), (0, 0, -22), .13), 4, g=3)
    l1, l2 = lampe((1, -3, 11), 1, (.60, .70, 1), 2), lampe((-5, -2, 13), 1, (.50, .45, 1), 3)
    lf = lampe((0, -2.5, -4), 1500, (1, .42, .12), 1)
    c = Camera(30)

    def image(t):
        k_ = coups(t, T)
        z = -5.5 + 2.7 * t + .55 * t * t
        R = mat4((0, 0, z), rot(0, 0, 0))
        f.pose(R @ rot(0, 0, 20 + 8 * t).to_4x4())
        fl.pose(R, 7.5, t, 1.0)
        lf.location.z = z - 3
        e_.pose(t, k_, mat4((0, 0, z)))
        v = (k[:, 0] - t * .05) % 1                                                # la colonne de fumée, de la table à la flamme
        zz = Z + 1 + v * (z - 6.5 - Z)
        la = .55 + 1.0 * (1 - v) ** 1.5
        F.pose(np.stack([(k[:, 1] - .5) * la * 1.6 + .35 * np.sin(zz * .5), (k[:, 2] - .5) * la, zz], 1), la * (.7 + .6 * k[:, 3]), op=.75)
        S.pose(-t * 30, 1.4, .45, e=.02, vide=0)
        l1.data.energy, l2.data.energy, l1.location.z = 50000 * k_, 60000 * k_, z + 10
        u = t / d
        pose_cam(c, t, (0, (6.5, -36, -8), (0, 0, -3.8), 30), (T, (3.5, -33, -6.5), (0, 0, -2.8), 30), (d, (3.0, -31, -6), (0, 0, -2.2), 30), tremble=.25 + 1.6 * k_)
        return dict(fusee=(1.4, 0, z + 5), nez=(0, 0, z + 9.8))
    return image


# ------------------------------------------------------------------ 7 : le deuxième, dans les nuages
def second(d, T=.36):
    temps_gris(.48, .9, cle=3.0)
    f, fl = Fusee(), Flamme()
    N = Nuages([(-8.5, 1, 9, 5.0), (8.8, 2, 7, 5.2), (-9, 4, -1, 5.5), (9.5, 3, -3, 5.5), (-6.5, 9, 3, 5), (7, 10, 2, 5), (0, 15, 6, 7), (-3, 8, -12, 5), (5, 5, -13, 5), (0, 14, -6, 7), (-10, -2, -9, 4.5), (11, -3, -10, 4.5)], g=11)

    def tr(g):
        A, B = eclair_((-8.5, 1.0, 10.5), (0, 0, 9.8), g, a=.42), eclair_((0, 0, -2.2), (8.5, 1, -6.5), g + 1, a=.42)
        return [(A, .11), (B[::-1], .10)] + branches(A, 6, 2.6, .10, g, (.8, 0, -.4)) + branches(B, 6, 2.6, .10, g + 2, (.5, 0, -.5)) + [(grimpe(profil_f, 9.5, .2, j * 2.1 + g, .6 * (-1) ** j, g + j), .045) for j in range(4)]
    e = Foudre(tr, 4, g=5)
    l1, l2, l3 = lampe((-5, -3, 10), 1, (.62, .55, 1), 2), lampe((5, -4, -3), 1, (.62, .55, 1), 2), lampe((0, -1.8, -2.5), 1000, (1, .42, .12), 1)
    S = Stries(120, (.8, .88, 1.0), 1.0, 3, (16, 12, 26))
    c = Camera(26)

    def image(t):
        k = coups(t, T, T + .30)
        R = mat4((0, 0, -3.2 + 3.0 * t), rot(0, 6, 0))
        f.pose(R @ rot(0, 0, 60 + 20 * t).to_4x4())
        fl.pose(R, 7.5, t)
        e.pose(t, k, R)
        N.pose((0, 0, -5 * t))
        S.pose(-t * 40, 1.5, .5, vide=1.2)
        l1.data.energy, l2.data.energy = 30000 * k, 24000 * k
        u = t / d
        c.pose((3.2 - .8 * u, -10.8, 12.5 - 1.2 * u), (0, 0, 3.6 + 1.2 * u), 24, roulis=-.10, tremble=.5 + 2 * k, t=t)
        return dict(nez=tuple(R @ Vector((0, 0, 9.5))))
    return image


# ------------------------------------------------------------------ 15, 16 : pas d'orage… c'est elle
def orage(d):
    temps_gris(.56, .75, cle=3.2)
    her = uni("quai", (.10, .20, .09), .8)
    sol(her, 0, 300)
    w = uni("barriere", (.88, .89, .92), .4, Coat_Weight=.3)
    for i in range(-5, 6):
        boite((i * 1.1, 1.5, .42), (.09, .09, .84), w, biseau=.02)
    boite((0, 1.5, .80), (13, .08, .10), w, biseau=.02)
    boite((0, 1.5, .46), (13, .06, .08), w, biseau=.02)
    ea = Mat("lagune")
    ea.fin(ea.principe((.03, .16, .24), .12, normale=relief_(ea, ea.bruit(pos(ea), 1.4, 4), .25, .1)), ((.24, .32, .58), 90, .85))
    boite((0, 33, .02), (200, 60, .02), ea.m)
    e, B = portique()
    for o in e:
        o.location, o.scale = V(*o.location) * .34 + V(3.2, 46, 1.2), (.34, .34, .34)
    for o, z in B:
        o.hide_render = True
    f, fl = Fusee(), Flamme()
    Nuages([(-13, 60, 26, 9), (4, 64, 30, 11), (20, 60, 27, 9), (-26, 70, 18, 9), (30, 74, 18, 10), (-4, 74, 20, 9)], g=8, brume=((.26, .33, .60), 160, .8))
    n = 90
    k = np.random.default_rng(5).random((n, 4))
    F = Points("colonne", n, bouffee("colonne", (1, .88, .80), .62, .32, .35))
    S = Stries(150, (.80, .90, 1.0), .9, 2, (8, 7, 8))
    b, pa, ca = badaud("bad", (.05, .36, .55), (.50, .22, .05)), parapluie(JAUNE, (1.0, .80, .25), .66), Canard("c_or", .55)
    K = 2.0
    c = Camera(30)

    def image(t):
        z = 13 + 2.6 * t
        M = mat4((3.2, 46, z), rot(0, 0, 20), .9)
        f.pose(M)
        fl.pose(M, 7.5, t)
        v = k[:, 0]
        zz = 2 + v * (z - 7.5)
        la = .5 + .9 * (1 - v) ** 1.5
        F.pose(np.stack([3.2 + (k[:, 1] - .5) * la * 1.4 + .3 * np.sin(zz * .5), 46 + (k[:, 2] - .5) * la, zz], 1), la * (.7 + .6 * k[:, 3]), op=.75)
        S.pose(-t * 9, .32, .45, c=(0, 0, 3), e=.006, vide=0)
        h = SS(t, .95, 1.25)                                                        # « pas d'orage » : il hausse les épaules
        r_ = 1 - SS(t, .75, 1.0)
        R = rot(0, 0, 180 + 12)
        p = V(-.55, 0, .36 * K + .02 * math.sin(t * 4))
        g = MIX(V(.26, .26, .30), V(.40, .12, .36 + .02 * math.sin(t * 8)), h)
        b.pose(p, R, K, ((-.20, .16, .40), g, (-.075, 0, -.33), (.075, 0, -.33)), tete=(-14 * r_, -9 * h, 22 * r_ - 6 * h), bouche=.15 + .25 * h, yeux=1.05 + .2 * h, regard=(.5 * r_, .9 * r_), sourcil=.2 + .8 * h)
        q = np.array(b.racine.matrix_world @ Vector((-.22, .17, .98)))
        A = R @ rot(3, 5, 0)
        pa.matrix_world = mat4(q, A, K * .98)
        a = np.array(mat4(q, A, K * .98) @ Vector((-.56, .22, .16)))
        ca.pend(a, .62, 180 + 20 * math.sin(t * 1.7), 7 * math.sin(t * 3.1), 4 * math.cos(t * 2.6), regard=(.6 * r_ - .3 * h, .9 * r_), t=t)
        u = t / d
        pose_cam(c, t, (0, (-.1, -5.6, 1.35), (-.05, 0, 1.75), 30), (d, (.1, -6.3, 1.1), (.05, 0, 2.35), 30), tremble=.10)
        return dict(ciel=(0, 20, 14), fusee=(3.2, 46, z + 5))
    return image


class Pousse:
    """Trait de foudre qui s'allonge de son début vers sa fin : pose(u) avec u de 0 à 1."""

    def __init__(self, P, r, coeur_, halo_, h=6.0):
        self.L = []
        for Q, ra, m, c in ((P, r, coeur_, 7), (P[::2], r * h, halo_, 12)):
            o = tube(Q, ra, m, cotes=c)
            o.visible_shadow = False
            self.L.append((o, lit_co(o).reshape(len(Q), c, 3), np.asarray(Q)))

    def pose(self, u, M=None, on=1.0):
        for o, C, Q in self.L:
            n = len(Q)
            i = np.arange(n)
            k = min(n - 1, max(0, u * (n - 1)))
            ce = Q[np.minimum(i, int(k))]
            ep = np.clip((k - i) / 5, 0, 1)[:, None, None]
            bouge(o, (ce[:, None] + (C - Q[:, None]) * ep).reshape(-1, 3))
            o.hide_render = bool(u <= .01 or on < .12)
            if M is not None:
                o.matrix_world = M


def declenche(d, T=(.70, 1.02)):
    """Elle monte, calme ; de sa pointe part un trait vers le nuage, de son feu un autre vers le sol."""
    temps_gris(.50, .9, cle=2.8)
    f, fl = Fusee(), Flamme()
    Z = -24.0
    cote(Z, brume=((.24, .32, .58), 130, .9))
    N = Nuages([(-8, 5, 15.5, 6.5), (8, 6, 16, 7), (0, 10, 17, 8), (-17, 12, 15, 7), (18, 12, 15.5, 7), (6, -3, 18.5, 4.5), (-20, 30, 9, 7), (21, 34, 8, 8), (3, 44, 9, 9)], g=8)
    n = 130
    k = np.random.default_rng(5).random((n, 4))
    F = Points("colonne", n, bouffee("colonne", (1, .86, .76), .62, .30, .35))
    S = Stries(160, (.75, .86, 1.0), .9, 2, (34, 16, 44))
    z0 = -2.2
    co = brille("coeur_p", (.62, .74, 1.0), 16)
    m = Mat("halo_p")
    fa = m.math("POWER", m.math("SUBTRACT", 1.0, m.n("LayerWeight", .5, sortie=1)), 3.0)
    m.fin(m.n("MixShader", m.math("MULTIPLY", fa, .50), m.n("BsdfTransparent"), m.n("Emission", (.30, .26, 1.0), 3.2)))
    H, D = [], []
    A, B = eclair_((0, 0, 9.8), (3.0, 3, 18.5), 31, a=.42), eclair_((0, 0, -6.0), (-3.0, 0, -22), 44, a=.40)
    H.append((Pousse(A, .12, co, m.m), 0))
    D.append((Pousse(B, .12, co, m.m), 0))
    for L_, P, s in ((H, A, 1), (D, B, -1)):
        for j in range(6):
            i = 30 + j * 10
            R_ = np.random.default_rng(60 + j + s)
            v = R_.normal(0, 1, 3) * [3.2, 1.2, .8] + np.array([0, 0, 2.8 * s])
            L_.append((Pousse(eclair_(P[min(i, len(P) - 2)], P[min(i, len(P) - 2)] + v, 70 + j, a=.5), .05, co, m.m), min(i, len(P) - 2) / (len(P) - 1)))
    ser = [Pousse(grimpe(profil_f, .2, 9.5, j * 2.1, .5 * (-1) ** j, 7 + j), .05, co, m.m) for j in range(3)]
    l1, l2, l3 = lampe((1, -3, 11), 1, (.60, .70, 1), 2), lampe((3, -2, 15), 1, (.50, .45, 1), 3), lampe((-2, -3, -14), 1, (.50, .50, 1), 3)
    lf = lampe((0, -2.5, -4), 1500, (1, .42, .12), 1)
    c = Camera(30)

    def image(t):
        z = z0 + .9 * (t - T[0])
        R = mat4((0, 0, z))
        f.pose(mat4((0, 0, z), rot(0, 0, 20 + 8 * t)))
        fl.pose(R, 7.5, t)
        lf.location.z = z - 3
        v = k[:, 0]
        zz = Z + 1 + v * (z - 6.5 - Z)
        la = .55 + 1.0 * (1 - v) ** 1.5
        F.pose(np.stack([(k[:, 1] - .5) * la * 1.6 + .35 * np.sin(zz * .5), (k[:, 2] - .5) * la, zz], 1), la * (.7 + .6 * k[:, 3]), op=.75)
        S.pose(-t * 30, 1.4, .45, e=.02, vide=0)
        uh, ub = LI(t, T[0], T[0] + .28), LI(t, T[1], T[1] + .30)
        vac = .75 + .25 * math.sin(t * 61) * math.sin(t * 23)                       # le canal reste allumé et tremble
        for L_, u in ((H, uh), (D, ub)):
            for p_, a in L_:
                p_.pose(min(1, max(0, (u - a * .8) / .2 * .5)) if a else u, R, vac)
        for j, p_ in enumerate(ser):
            p_.pose(LI(t, T[0] - .55 + j * .08, T[0] + .02), R, 1.0 if int(t * 20 + j) % 3 else 0)
        fl_ = (uh >= 1) * max(.35 * vac, math.exp(-7 * (t - T[0] - .28))) + (ub >= 1) * max(.3 * vac, math.exp(-7 * (t - T[1] - .30)))
        l1.data.energy, l2.data.energy, l3.data.energy = 30000 * fl_ + 3000 * uh, 50000 * fl_, 22000 * fl_ * (ub > .6)
        pose_cam(c, t, (0, (-7.5, -27, -4), (0, 0, .3), 30), (T[1], (-4.5, -31.5, -6), (0, 0, -2.2), 30), (d, (-2.5, -33, -6.5), (0, 0, -2.6), 30), tremble=.25 + 1.3 * min(1, fl_))
        return dict(nez=(0, 0, z + 9.8), bas=(0, 0, z - 7), fusee=(1.5, 0, z + 5))
    return image


SCENES = dict(frappe=frappe, depart=depart, trente=trente, second=second, orage=orage, declenche=declenche)
