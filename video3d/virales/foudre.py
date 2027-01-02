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
        self.f = tube([(0, .10, .93), (0, .10, .93 + max(ficelle, .01))], .016, uni("ficelle", (.92, .88, .80), .8), cotes=6)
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
    Y = 9.5
    e, B = portique()
    for o in e:
        o.location = V(*o.location) + V(0, Y, 0)
    her = Mat("herbe")
    p = pos(her)
    b1 = her.bruit(p, .5, 6, .65)
    her.fin(her.principe(her.melange(her.plage(b1, .35, .65), (.035, .12, .035), (.14, .24, .06)), .8, normale=relief_(her, her.bruit(p, 9, 4, .7), .6, .1)), ((.30, .38, .62), 120, .9))
    sol(her.m, -2.6, 300)
    Nuages([(-9, 34, 20, 6), (7, 36, 21, 7), (0, 42, 24, 8), (-16, 44, 12, 6), (17, 44, 11, 6.5)], em=.34)
    F = Fumee(190, (1.0, .74, .52), .62, .30, .7, g=3)
    fk = np.random.default_rng(3).random((190, 4))
    G = Points("feu_bas", 60, feu("feu_b", 1.0, 5.0))
    S = Stries(190, (.75, .86, 1.0), .9, 2, (14, 20, 16))
    K = 1.35
    gens = [(badaud("g1", (.05, .30, .62)), (-1.42, .50), (.95, .12, .06)), (badaud("g2", (.82, .10, .16), (.55, .28, .06)), (1.45, .35), (.02, .50, .55)), (badaud("g3", (.95, .55, .04), (.03, .02, .02), (.45, .24, .13)), (.05, -.55), None)]
    PA = [parapluie(c_ or JAUNE, r=.60) for _, _, c_ in gens]
    for o in PA[2].children:
        o.hide_render = True
    ca = Canard("c_dep")
    lf = lampe((0, Y - 2.4, 0), 1, (1, .45, .14), 1.2)
    c = Camera(30)

    def image(t):
        m = max(0, t - feu_)
        h = .10 * m + 1.05 * m ** 2
        M = mat4((0, Y, .15 + h), rot(0, 0, 30 + 6 * t))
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
            g = ((-.18, .14, .44 + .03 * math.sin(t * 3 + i)) if i < 2 else tuple(MIX(V(-.20, .08, .05), V(-.22, .12, .58), le)), MIX(V(.20, .08, .05), V(.24, .16, .56), le), (-.075, 0, -.33), (.075, 0, -.33))
            p = V(x, y, -2.6 + .36 * K + 2.6 + s)
            b.pose(p, R, K, g, tete=(-16 - 10 * SS(t, .3, 2), 0, (14, -12, 0)[i]), bouche=.6)
            pa.matrix_world = mat4(np.array(b.racine.matrix_world @ Vector((-.20, .14, .98))), R @ rot(4, -6 + 3 * math.sin(t * 2 + i), 0), K * .98)
        q = main_(gens[2][0], None)
        ca.pose(mat4(q + V(0, 0, .02), rot(0, 0, 200 + 14 * math.sin(t * 9)), .62), t=t)
        u = t / d
        pose_cam(c, t, (0, (.7, -6.6, 2.3), (-.25, 2, 3.10), 30), (d, (.2, -6.1, 2.1), (-.05, 2, 3.95), 29), tremble=.5 + .5 * on)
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
    N = Nuages([(-8, 5, 15.5, 6.5), (8, 6, 16, 7), (0, 10, 17, 8), (-17, 12, 15, 7), (18, 12, 15.5, 7), (-3, -7, 17.5, 4.2), (6, -3, 18.5, 4.5), (-20, 30, 9, 7), (21, 34, 8, 8), (3, 44, 9, 9)], g=8, em=.34, clair=(.56, .58, .80), ombre=(.20, .17, .40))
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
        l1.data.energy, l2.data.energy, l1.location.z = 40000 * k_, 36000 * k_, z + 10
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
        l1.data.energy, l2.data.energy = 11000 * k, 9000 * k
        u = t / d
        c.pose((3.2 - .8 * u, -10.8, 12.5 - 1.2 * u), (0, 0, 3.6 + 1.2 * u), 24, roulis=-.10, tremble=.5 + 2 * k, t=t)
        return dict(nez=tuple(R @ Vector((0, 0, 9.5))))
    return image


# ------------------------------------------------------------------ 15, 16 : pas d'orage… c'est elle
def orage(d):
    temps_gris(.56, .75, cle=3.2)
    her = uni("quai", (.10, .20, .09), .8)
    sol(her, -.3, 300)
    bo = bois('ponton', (.46, .30, .19), (.27, .16, .10), .7, axe=1, rug=.22)
    for i in range(-16, 17):
        boite((i * .46, -1.2, -.06), (.44, 6, .12), bo, biseau=.02)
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
        o.location, o.scale = V(*o.location) * .34 + V(9.0, 46, 1.2), (.34, .34, .34)
    for o, z in B:
        o.hide_render = True
    f, fl = Fusee(), Flamme()
    Nuages([(-13, 60, 26, 9), (4, 64, 30, 11), (20, 60, 27, 9), (-26, 70, 18, 9), (30, 74, 18, 10), (-4, 74, 20, 9)], g=8, brume=((.26, .33, .60), 160, .8), em=.25)
    n = 90
    k = np.random.default_rng(5).random((n, 4))
    F = Points("colonne", n, bouffee("colonne", (1, .88, .80), .62, .32, .35))
    S = Stries(150, (.80, .90, 1.0), .9, 2, (8, 7, 8))
    b, pa, ca = badaud("bad", (.05, .36, .55), (.50, .22, .05)), parapluie(JAUNE, (1.0, .80, .25), .50), Canard("c_or", .55)
    K = 2.0
    c = Camera(30)

    def image(t):
        z = 13 + 3.6 * t
        M = mat4((9.0, 46, z), rot(0, 0, 20), 1.7)
        f.pose(M)
        fl.pose(M, 7.5, t)
        v = k[:, 0]
        zz = 2 + v * (z - 11)
        la = .9 + 1.3 * (1 - v) ** 1.5
        F.pose(np.stack([9.0 + (k[:, 1] - .5) * la * 1.4 + .3 * np.sin(zz * .5), 46 + (k[:, 2] - .5) * la, zz], 1), la * (.7 + .6 * k[:, 3]), op=.75)
        S.pose(-t * 9, .32, .45, c=(0, 0, 3), e=.006, vide=0)
        h = SS(t, .95, 1.25)                                                        # « pas d'orage » : il hausse les épaules
        r_ = 1 - SS(t, .75, 1.0)
        R = rot(0, 0, 180 + 12)
        p = V(-.62, 0, .36 * K + .02 * math.sin(t * 4))
        g = MIX(V(.26, .26, .30), V(.40, .12, .36 + .02 * math.sin(t * 8)), h)
        b.pose(p, R, K, (g * V(-1, 1, 1), (.20, .16, .40), (-.075, 0, -.33), (.075, 0, -.33)), tete=(-14 * r_, -9 * h, 22 * r_ - 6 * h), bouche=.15 + .25 * h, yeux=1.05 + .2 * h, regard=(.5 * r_, .9 * r_), sourcil=.2 + .8 * h)
        q = np.array(b.racine.matrix_world @ Vector((.24, .17, .98)))
        A = R @ rot(3, 8, 0)
        pa.matrix_world = mat4(q, A, K * .98)
        a = np.array(mat4(q, A, K * .98) @ Vector((-.36, .26, .10)))
        ca.pend(a, .62, 180 + 20 * math.sin(t * 1.7), 7 * math.sin(t * 3.1), 4 * math.cos(t * 2.6), regard=(.6 * r_ - .3 * h, .9 * r_), t=t)
        u = t / d
        pose_cam(c, t, (0, (.1, -5.2, 1.45), (.12, 0, 1.55), 30), (d, (.2, -5.9, 1.25), (.15, 0, 2.15), 30), tremble=.10)
        return dict(ciel=(0, 20, 14), fusee=(9.0, 46, z + 9))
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
    N = Nuages([(-8, 5, 15.5, 6.5), (8, 6, 16, 7), (0, 10, 17, 8), (-17, 12, 15, 7), (18, 12, 15.5, 7), (6, -3, 18.5, 4.5), (-20, 30, 9, 7), (21, 34, 8, 8), (3, 44, 9, 9)], g=8, em=.34, clair=(.56, .58, .80), ombre=(.20, .17, .40))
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
    A, B = eclair_((0, 0, 9.8), (3.0, 3, 18.5), 31, a=.42), eclair_((0, 0, -6.0), (-6.0, -2, -23), 44, a=.55)
    H.append((Pousse(A, .17, co, m.m), 0))
    D.append((Pousse(B, .17, co, m.m), 0))
    for L_, P, s in ((H, A, 1), (D, B, -1)):
        for j in range(6):
            i = 4 + j * 4
            R_ = np.random.default_rng(60 + j + s)
            v = R_.normal(0, 1, 3) * [3.2, 1.2, .8] + np.array([0, 0, 2.8 * s])
            L_.append((Pousse(eclair_(P[min(i, len(P) - 2)], P[min(i, len(P) - 2)] + v, 70 + j, a=.5), .085, co, m.m), min(i, len(P) - 2) / (len(P) - 1)))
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
        l1.data.energy, l2.data.energy, l3.data.energy = 24000 * fl_ + 3000 * uh, 26000 * fl_, 12000 * fl_ * (ub > .6)
        pose_cam(c, t, (0, (-7.5, -27, -4), (0, 0, .3), 30), (T[1], (-4.5, -31.5, -6), (0, 0, -2.2), 30), (d, (-2.5, -33, -6.5), (0, 0, -2.6), 30), tremble=.25 + 1.3 * min(1, fl_))
        return dict(nez=(0, 0, z + 9.8), bas=(0, 0, z - 7), fusee=(1.5, 0, z + 5))
    return image


# ------------------------------------------------------------------ chiffres et écrans
SEG = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg"}
TAB = np.zeros((11, 7))
for _k, _v in SEG.items():
    for _c in _v:
        TAB[_k, "abcdefg".index(_c)] = 1


class Chiffres:
    """Chiffres à sept bâtons (plan xz, face à −y), nx × ny. pose(valeurs, rouge, M) ; −1 = vide."""

    def __init__(self, nx, ny, w, h, force=3.2, groupe=0, nom="chiffres"):
        self.nx, self.ny = nx, ny
        gx = np.arange(nx) + (np.arange(nx) // groupe * .9 if groupe else 0)
        px, pz = w / (gx[-1] + 1), h / ny
        cx, cz = (gx + .5) * px - w / 2, h / 2 - (np.arange(ny) + .5) * pz
        a, b, e = px * .32, pz * .34, min(px, pz) * .065
        q = [(0, b, a, e), (a, b / 2, e, b / 2), (a, -b / 2, e, b / 2), (0, -b, a, e), (-a, -b / 2, e, b / 2), (-a, b / 2, e, b / 2), (0, 0, a, e)]
        P = np.array([[(x - l, z - m), (x + l, z - m), (x + l, z + m), (x - l, z + m)] for x, z, l, m in q])
        P[..., 0] += P[..., 1] * .10
        C = P[None, None] + np.stack(np.broadcast_arrays(cx[None, :], cz[:, None]), -1)[:, :, None, None]
        self.B = C                                                               # ny, nx, 7, 4, 2
        m = Mat(nom)
        m.fin(m.n("MixShader", m.attr("op"), m.n("BsdfTransparent"), m.n("Emission", m.melange(m.attr("rg"), (.10, 1.0, .38), (1.0, .10, .02)), force)))
        n = ny * nx * 7
        self.o = maillage(nom, np.zeros((n * 4, 3)), np.arange(n * 4).reshape(n, 4), m.m, lisse=False, attrs=("op", "rg"))

    def pose(self, v, M, rouge=0.0, op=1.0, dx=None, casse=None):
        on = TAB[np.asarray(v, int)] * op
        if casse is not None:
            on = np.where(casse, on, op * .9 * (1 - TAB[np.asarray(v, int)]))
        C = self.B.copy()
        if dx is not None:
            C[..., 0] += np.asarray(dx)[:, None, None, None]
        bouge(self.o, np.stack([C[..., 0], 0 * C[..., 0], C[..., 1]], -1).reshape(-1, 3), op=np.repeat(on.ravel(), 4), rg=np.full(on.size * 4, rouge))
        self.o.matrix_world = M

    def fou(self, t, M, rouge=1.0, op=1.0, v=13):
        """Chiffres absurdes : ils sautent, glissent, perdent des bâtons (toujours le même désordre d'une scène à l'autre)."""
        R = np.random.default_rng(100 + int(t * v) % 40)
        R2 = np.random.default_rng(7)
        x = np.where(R2.random((self.ny, self.nx)) < .45, R.integers(0, 10, (self.ny, self.nx)), R2.integers(0, 10, (self.ny, self.nx)))
        x = np.where(R.random(x.shape) < .10, -1, x)
        w = (self.B[0, -1, 0, 0, 0] - self.B[0, 0, 0, 0, 0]) * .05
        self.pose(x, M, rouge, op * (.75 + .25 * R.random()), R.normal(0, w, self.ny) * (R.random(self.ny) < .4), R.random((self.ny, self.nx, 7)) > .16)

    def sage(self, t, M, op=1.0):
        R = np.random.default_rng(21)
        x = R.integers(0, 10, (self.ny, self.nx))
        x[:, -1] = (x[:, -1] + (t * 6 + np.arange(self.ny) * 1.7).astype(int)) % 10
        self.pose(x, M, 0.0, op)


MENTHE = (.34, .58, .52)


class Tele:
    """Pupitre à gros tube cathodique, face à −y ; origine au sol, devant, au milieu."""

    def __init__(self, w=1.7, h=1.35, z=1.15, nx=6, ny=6, coul=MENTHE, pied=True, force=3.2):
        me, no = peinture("caisse", coul, .35), uni("noir_tv", (.02, .024, .026), .35, Coat_Weight=.4)
        ver = uni("tube_v", (.004, .05, .035), .12, emission=.5, Coat_Weight=1)
        cr = metal("chrome_tv", (.80, .81, .83), .2)
        L = [boite((0, .62, z + h / 2), (w + .34, 1.1, h + .34), me, biseau=.11), boite((0, .07, z + h / 2), (w + .12, .08, h + .12), no, biseau=.05), boite((0, .03, z + h / 2), (w, .05, h), ver, biseau=.05)]
        if pied:
            L += [boite((0, .55, (z - .17) / 2), (w + .30, .95, z - .17), peinture("caisse2", tuple(x * .72 for x in coul), .4), biseau=.05), boite((0, -.10, z - .25), (w + .34, .62, .10), me, biseau=.04)]
            bo = [uni("b" + str(i), c_, .35, emission=.35) for i, c_ in enumerate(((1, .15, .05), (1, .7, .1), (.95, .95, .9), (.1, .5, .9)))]
            for i in range(9):
                for j in range(2):
                    L.append(boite((-(w - .2) / 2 + i * (w - .2) / 8, -.28 + j * .17, z - .185), (.11, .10, .05), bo[(i * 3 + j * 5) % 4], biseau=.012))
        for s in (-1, 1):
            o = rv([(0, .05), (.05, .05), (.06, 0)], cr, 20)
            o.rotation_euler, o.location = (math.pi / 2, 0, 0), (s * (w / 2 + .09), .07, z - .04)
            L.append(o)
        self.e = famille("tele", L)
        self.c = Chiffres(nx, ny, w * .88, h * .86, force, groupe=3)
        self.M = Matrix.Translation((0, -.01, z + h / 2))
        self.haut = z + h + .17

    def place(self, M):
        self.e.matrix_world = M
        return M @ self.M


# ------------------------------------------------------------------ les gens
def astronaute(nom, cheveux, peau=(.80, .47, .30), col=ROUGE):
    b = Bonhomme(nom, (.86, .88, .93), "scaphandre", peau=peau, cheveux=cheveux)
    b.L["col"].data.materials[0] = uni(nom + "_col2", col, .3, Coat_Weight=.4)
    b.L["sac"].hide_render = True
    return b


CDT = dict(cheveux=(.52, .30, .09), peau=(.84, .52, .36), col=ROUGE)
PIL = dict(cheveux=(.035, .02, .012), peau=(.78, .46, .30), col=(1.0, .55, .02))
LUN = dict(cheveux=(.20, .08, .03), peau=(.82, .50, .33), col=(.02, .30, .75))


def controleur(nom, cheveux=(.10, .05, .02), peau=(.80, .47, .30), cravate=(.02, .05, .20), gilet=None):
    from pilote import equipage
    b = equipage(nom, cheveux, peau, gilet or (.90, .92, .95), cravate, casque=True)
    o = fuseau([(0, 0, -.052), (0, 0, .015)], [.121, .139], [.101, .119], uni(nom + "_pant2", (.018, .03, .09), .6), haut=(0, 1, 0), n=8)
    o.parent = b.racine
    return b


def inge(nom="inge"):
    """Le jeune ingénieur : chemise blanche, cravate rouge, cheveux en bataille, lunettes rondes."""
    b = controleur(nom, (.16, .07, .025), (.84, .54, .38), (.85, .05, .03))
    m = uni("monture", (.02, .02, .025), .3)
    for s in (-1, 1):
        o = tube(np.stack([s * .056 + .052 * np.cos(np.linspace(0, 6.2832, 31)), np.full(31, .158), .168 + .056 * np.sin(np.linspace(0, 6.2832, 31))], 1), .006, m, cotes=6)
        o.parent = b.tete
    o = tube([(-.01, .160, .172), (.01, .160, .172)], .006, m, cotes=6)
    o.parent = b.tete
    return b


def sourire(b):
    """Grand sourire (croissant et dents) ; renvoie une fonction met(oui)."""
    a = np.linspace(0, 1, 21)
    x = (a - .5) * .115
    y = lambda x_: .147 * np.sqrt(np.clip(1 - (x_ / .16) ** 2, 0, 1)) - .010
    h, l = .058 + 3.2 * x ** 2 * 1.2, .058 + 13.0 * x ** 2 - .043
    l = np.minimum(l, h)
    L = []
    for k0, k1, m, dy in ((0, 1, uni("bouche_s", (.16, .012, .015), .5), .004), (.0, .42, uni("dents", (.95, .94, .90), .25), .007)):
        A, B = h + (l - h) * k0, h + (l - h) * k1
        L.append(maillage("sourire", np.concatenate([np.stack([x, y(x) + dy + .002, A], 1), np.stack([x, y(x) + dy, B], 1)]), grille(21, 2), m))
    for o in L:
        o.parent = b.tete

    def met(oui):
        for o in L:
            o.hide_render = not oui
        b.L["bouche"].hide_render = bool(oui)
    return met


def vers(p, R, K, P):
    """Point du décor → repère du corps (pour poser une main)."""
    return V(*((R or rot()).inverted() @ Vector([float(x) for x in (np.asarray(P, float) - np.asarray(p, float)) / K])))


MAIN_BAS = ((-.20, .10, .0), (.20, .10, .0), (-.075, 0, -.33), (.075, 0, -.33))
PAF = ((-.30, .16, .40), (.30, .16, .40), (-.12, .10, -.28), (.12, .10, -.28))
TETE = ((-.17, .10, .50), (.17, .10, .50), (-.09, 0, -.33), (.09, 0, -.33))
BOF = ((-.31, .14, .30), (.31, .14, .30), (-.075, 0, -.33), (.075, 0, -.33))


# ------------------------------------------------------------------ la cabine
def manette(m1, m2):
    """Petit interrupteur : écrou et levier qui pointe vers −y, baissé."""
    o = rv([(0, .018), (.052, .018), (.060, 0)], m1, 14)
    o.rotation_euler = (math.pi / 2, 0, 0)
    l = tube([(0, 0, 0), (0, -.085, -.035), (0, -.17, -.07)], [.014, .017, .026], m2, cotes=8)
    b = sphere((0, -.175, -.072), .027, m2, s=10)
    return fusion([o, l, b], "manette")


class Cabine:
    """Fond de la capsule derrière l'équipage : parois menthe, hublots, boutons ; lampe d'alarme rouge et flash des hublots."""

    def __init__(self, expo=.42, amb=(.45, .62, .80), f=.42):
        rendu(expo)
        m = Mat("amb", monde=True)
        m.t.links.new(m.n("Background", amb, f), m.sortie.inputs[0])
        pa, cl, ga = peinture("paroi", (.05, .24, .28), .45), peinture("plaque", (.66, .60, .46), .4), uni("joint", (.05, .07, .08), .5)
        boite((0, 2.6, 2), (12, .3, 12), pa)
        R = np.random.default_rng(4)
        for i in range(-3, 4):
            boite((i * 1.02, 2.42, 1.4), (.06, .10, 12), ga)
            for j in range(-2, 7):
                if abs(i + .5) > 1.2 or j > 3 or j < 1:
                    boite((i * 1.02 + .51, 2.40, j * .82), (.84, .10, .64), cl if (i + j) % 3 else pa, biseau=.05)
        ma = Copies(manette(metal("ecrou", (.7, .71, .74), .25), uni("levier", (.90, .90, .88), .3)), 120, "manettes", True)
        gx = np.repeat(np.arange(-3, 3), 20) * 1.02 + .51 + np.tile((np.arange(5) - 2) * .145, 24)
        gz = np.tile(np.repeat(np.array([-.3, .0, 3.2, 3.5]), 5), 6) * 1.0 + .1
        ma.pose(np.stack([gx, np.full(120, 2.33), gz], 1))
        an = metal("cerclage", (.72, .74, .78), .25)
        for s in (-1, 1):                                                       # hublots
            o = rond(.52, .085, an)
            o.location, o.rotation_euler = (s * 1.25, 2.30, 2.45), (math.pi / 2, 0, 0)
            o = disque(.50, brille("jour_h", (.30, .42, .85), 1.1))
            o.location, o.rotation_euler = (s * 1.25, 2.33, 2.45), (math.pi / 2, 0, 0)
        for s in (-1, 1):
            for j, c_ in enumerate(((.85, .25, .05), (.9, .88, .8), (.05, .25, .55))):
                x = s * (2.05 + .12 * j)
                tube([(x, 2.2, -2), (x + .05 * s, 2.1, 1), (x - .15 * s, 2.15, 3), (x + .1 * s, 2.2, 6)], .05, uni("cable" + str(j), c_, .5), cotes=8)
        panneau((-2.6, -4.2, 4.6), (0, 0, 1.4), 2.6, 330, (1, .90, .76))
        panneau((3.2, 1.4, 3.4), (0, 0, 1.6), 1.6, 190, (.40, .66, 1.0))
        self.fl = lampe((0, 1.4, 3.4), 1, (.66, .72, 1), .5)
        self.al = lampe((1.6, -2.6, .2), 1, (1, .05, .02), .5)

    def pupitre(self, z, y=-1.15, n=17):
        """Tableau de bord au premier plan (vu de dos, boutons sur le dessus) : cache les jambes."""
        boite((0, y, z - 1.5), (9, .7, 3.0), peinture("pup", (.60, .55, .43), .4), biseau=.10)
        boite((0, y - .36, z - .30), (9, .06, .30), uni("joint2", (.05, .07, .08), .5), biseau=.02)
        L = [brille("pv" + str(i), c_, f) for i, (c_, f) in enumerate((((1, .04, .01), 1.8), ((1, .38, .01), 1.6), ((1, .04, .01), 1.8)))] + [uni("pv3", (.90, .88, .80), .4), uni("pv4", (.04, .20, .45), .35)]
        self.P = []
        for i in range(n):
            for j in (-1, 1):
                q = (i * 5 + j * 3) % 5
                o = boite(((i - (n - 1) / 2) * .22, y + j * .14, z + .02), (.13, .13, .07), L[q], biseau=.02)
                if q < 3:
                    self.P.append((o, i * 1.7 + j))
        for i in range(n):
            o = rv([(0, .03), (.03, .02), (.035, 0)], metal("vis_p", (.8, .8, .84), .25), 12)
            o.rotation_euler, o.location = (math.pi / 2, 0, 0), ((i - (n - 1) / 2) * .30, y - .36, z - .62)

    def clignote(self, t):
        for o, f in self.P:
            o.scale = (1, 1, 1.0 if math.sin(t * 16 + f) > 0 else .55)

    def dossier(self, x, y, z, k=1.0):
        c = uni("siege_c", (.72, .60, .42), .8)
        boite((x, y + .42 * k, z + .30 * k), (.95 * k, .18 * k, 1.5 * k), c, biseau=.07)
        for s in (-1, 1):
            boite((x + s * .36 * k, y + .32 * k, z + .88 * k), (.14 * k, .30 * k, .50 * k), c, biseau=.05)

    def lum(self, flash=0.0, alarme=0.0):
        self.fl.data.energy, self.al.data.energy = 1400 * flash, 330 * alarme


def dedans(d):
    C = Cabine()
    C.pupitre(.62)
    K = 2.05
    P = [(-.78, 0, .72), (.02, .85, 1.42), (.82, 0, .72)]                         # à l'image : pilote du module lunaire, pilote, commandant
    B = [astronaute("lun", **LUN), astronaute("pil", **PIL), astronaute("cdt", **CDT)]
    for p in P:
        C.dossier(*p, 1.1)
    ca = Canard("c_cab", .9)
    S = Foudre(lambda g: [(grimpe(.34, .25, .95, g, .8, g + j), .012) for j in range(2)], 3, halo=4, force=10)
    c = Camera(30)

    def image(t):
        k = coups(t, -.03, .40)
        C.clignote(t)
        C.lum(k, .2 + .6 * (math.sin(t * 20) > 0))
        for i, (b, p) in enumerate(zip(B, P)):
            s = .035 * np.array([math.sin(t * 47 + i * 2), 0, math.sin(t * 53 + i)])
            b.pose(V(*p) + s, rot(3 * math.sin(t * 31 + i), 4 * math.sin(t * 37 + i * 3), 180 + (-16, 0, 16)[i]), K, agite(mele(PAF, TETE, (.0, .8, .25)[i]), t, 3.2, .05),
                   bouche=(.9, .75, 1)[i], yeux=1.35, regard=(.35 * math.sin(t * 9 + i), .5), sourcil=.9, tete=(-6, 7 * math.sin(t * 33 + i), (8, -10, -8)[i]))
        q = V(.02, -1.15, 3.66)
        ca.pend(q, .62, 180 + 50 * math.sin(t * 5), 20 * math.sin(t * 8 + .6), 12 * math.cos(t * 7), regard=(0, .6), herisse=1.0, t=t)
        S.pose(t, k, mat4(q + V(0, 0, -1.6)))
        u = t / d
        c.pose((.30 - .4 * u, -5.1 + .6 * u, 2.25), (.02, 0, 1.92), 31, roulis=.05 * math.sin(t * 9), tremble=1.9, t=t)
        return dict(canard=tuple(q + V(0, 0, -1)))
    return image


class Tableau:
    """Le grand tableau de bord (plan xz, face à −y) : voyants, boule d'horizon, cadrans, interrupteurs."""

    def __init__(self, expo=.40):
        rendu(expo)
        m = Mat("amb", monde=True)
        m.t.links.new(m.n("Background", (.45, .58, .85), .34), m.sortie.inputs[0])
        fo, pl, no = peinture("tab_f", (.20, .27, .29), .5), peinture("tab_p", (.40, .50, .49), .42), uni("tab_n", (.018, .02, .025), .4, Coat_Weight=.4)
        boite((0, .25, 2), (9, .3, 11), fo)
        L = [(0, 4.35, 3.3, 1.75), (0, 2.05, 2.1, 2.1), (-1.72, 2.05, 1.15, 2.1), (1.72, 2.05, 1.15, 2.1), (-1.15, .28, 2.2, 1.1), (1.15, .28, 2.2, 1.1), (0, 6.0, 4.5, 1.2), (0, -1.0, 4.5, 1.2), (-2.55, 4.35, 1.5, 1.75), (2.55, 4.35, 1.5, 1.75)]
        for x, z, w, h in L:
            boite((x, .08, z), (w, .10, h), pl, biseau=.045)
        vi = metal("vis_t", (.75, .76, .78), .3)
        for x, z, w, h in L:
            for a in (-1, 1):
                for b in (-1, 1):
                    o = rv([(0, .03), (.03, .02), (.035, 0)], vi, 12)
                    o.rotation_euler, o.location = (math.pi / 2, 0, 0), (x + a * (w / 2 - .09), .03, z + b * (h / 2 - .09))
        # voyants d'alarme : 5 × 5
        self.n = 25
        boite((0, .03, 4.35), (2.95, .06, 1.46), no, biseau=.03)
        mv = Mat("voyants")
        on, rg = mv.attr("on"), mv.attr("rg")
        co = mv.melange(rg, (1.0, .30, .0), (1.0, .012, .003))
        mv.fin(mv.principe(mv.melange(on, tuple(x * .10 for x in (1, .6, .4)), co), .25, emission=co, force=mv.math("MULTIPLY", on, 1.25), Coat_Weight=.5))
        from arret import maille_libre
        b = boite((0, 0, 0), (.50, .07, .215), mv.m, biseau=.025)
        self.v = Copies(b, self.n, "voyants")
        for a in ("on", "rg"):
            self.v.o.data.attributes.new(a, "FLOAT", "POINT")
        self.v.pose([((i % 5 - 2) * .565, -.02, 4.35 + (2 - i // 5) * .275) for i in range(self.n)])
        self.nv = len(self.v.B)
        bouge(self.v.o, rg=np.repeat([(i * 7 % 5) < 2 for i in range(self.n)], self.nv).astype(float))
        self.ordre = np.random.default_rng(3).permutation(self.n)
        # boule d'horizon
        bm = Mat("boule")
        p = bm.n("SeparateXYZ", bm.n("TexCoord", sortie=3), sortie=None).outputs
        la = bm.math("ARCSINE", bm.math("DIVIDE", p[2], .72, borne=False))
        lo = bm.math("ARCTAN2", p[1], p[0])
        li = lambda x, n_: bm.plage(bm.math("ABSOLUTE", bm.math("SUBTRACT", bm.math("FRACT", bm.math("ADD", bm.math("MULTIPLY", x, n_ / 6.2832), .5)), .5)), .030, .018)
        g = bm.math("MAXIMUM", li(la, 16), bm.math("MULTIPLY", li(lo, 12), bm.plage(bm.math("ABSOLUTE", p[2]), .69, .66)))
        c_ = bm.melange(bm.plage(p[2], -.004, .004), (.015, .016, .02), (.10, .42, .85))
        c_ = bm.melange(g, c_, (.95, .95, .92))
        c_ = bm.melange(bm.plage(bm.math("ABSOLUTE", p[2]), .665, .675), c_, (1.0, .05, .02))
        c_ = bm.melange(bm.plage(bm.math("ABSOLUTE", p[2]), .030, .022), c_, (1.0, .55, .02))
        bm.fin(bm.principe(c_, .25, emission=c_, force=.25, Coat_Weight=.8))
        self.b = sphere((0, .05, 2.05), .72, bm.m, s=64)
        an = rond(.80, .10, no)
        an.location, an.rotation_euler = (0, -.02, 2.05), (math.pi / 2, 0, 0)
        an = rond(.90, .035, metal("cercle_b", (.80, .81, .84), .2))
        an.location, an.rotation_euler = (0, -.02, 2.05), (math.pi / 2, 0, 0)
        ji = uni("repere_b", (1.0, .55, .02), .3, emission=.6)
        for s in (-1, 1):
            boite((s * .50, -.72, 2.05), (.26, .03, .035), ji, biseau=.008)
        # cadrans
        self.A = []
        cd = uni("cadran", (.92, .90, .80), .4, emission=.25)
        for s in (-1, 1):
            for z in (2.62, 2.05, 1.48):
                x = s * 1.72
                o = disque(.23, cd)
                o.location, o.rotation_euler = (x, .015, z), (math.pi / 2, 0, 0)
                o = rond(.235, .03, no)
                o.location, o.rotation_euler = (x, .01, z), (math.pi / 2, 0, 0)
                for i in range(9):
                    a = math.radians(215 - 250 * i / 8)
                    tube([(x + .16 * math.cos(a), .005, z + .16 * math.sin(a)), (x + .20 * math.cos(a), .005, z + .20 * math.sin(a))], .007, no if i < 6 else uni("r_c", ROUGE, .4), cotes=5)
                o = tube([(0, 0, -.04), (0, 0, .17)], .010, uni("aig", (.85, .03, .02), .4, emission=.3), cotes=6)
                self.A.append((o, x, z))
        G = [(x + i * .205, z) for x, n_ in ((-2.02, 9), (.33, 9)) for z in (.04, .50) for i in range(n_)] + [(-2.0 + i * .222, z) for z in (5.72, 6.2, -1.25, -.78) for i in range(19)] + [(s * 2.55 + i * .22, z) for s in (-1, 1) for z in (3.85, 4.35, 4.85) for i in (-2, -1, 0, 1, 2)]
        self.m = Copies(manette(metal("ecrou", (.7, .71, .74), .25), uni("levier", (.92, .92, .90), .3)), len(G), "manettes", True)
        hb = np.random.default_rng(2).random(len(G)) < .35
        self.m.pose([(x, .02, z) for x, z in G], np.tile([0, 1.0, 0], (len(G), 1)), np.pi * hb)
        self.cle = panneau((-3.4, -4.6, 6.2), (0, 0, 3), 2.2, 420, (1, .90, .76))
        panneau((4.0, -2.0, 1.0), (0, 0, 2.5), 1.6, 130, (.40, .62, 1.0))
        self.al = lampe((0, -1.3, 4.2), 1, (1, .08, .02), .8)

    def pose(self, t, n=0, clig=True, boule=None, folles=0.0):
        r = np.empty(self.n)
        r[self.ordre] = np.arange(self.n)
        on = np.clip(n - r, 0, 1) * (.62 + .38 * (np.sin(t * 21 + r * .9) > -.2) if clig else 1)
        bouge(self.v.o, on=np.repeat(on, self.nv))
        self.al.data.energy = 9 * on.sum()
        if boule is not None:
            self.b.rotation_mode = "QUATERNION"
            self.b.rotation_quaternion = boule.to_quaternion()
        for i, (o, x, z) in enumerate(self.A):
            a = 70 - 130 * folles * SS(t, 0, .4) + (60 * math.sin(t * 17 + i * 2)) * folles
            o.matrix_world = Matrix.Translation((x, -.02, z)) @ rot(0, a, 0).to_4x4()


def alarmes(d):
    T = Tableau()
    ca = Canard("c_al", .9)
    c = Camera(30)

    def image(t):
        T.pose(t, 1.5 + 25 * SS(t, .12, .85), boule=rot(8, 12, 30), folles=1)
        T.cle.data.energy = 420 * (1 - .55 * SS(t, .2, .8))
        q = V(.74, -1.55, 4.95)
        ca.pend(q, .62, 180 + 30 + 20 * math.sin(t * 4), 12 * math.sin(t * 6), 7 * math.cos(t * 5), regard=(-.8, .7), herisse=1, t=t)
        u = OUT(t / d)
        c.pose((-.15, -3.9 - 1.0 * u, 3.5), (0, 0, 3.75 - .12 * u), 30, roulis=.03 * math.sin(t * 8), tremble=.7, t=t)
        return dict(voyants=(0, 0, 5.1))
    return image


def haut_(d):
    """La boule d'horizon devient folle : le canard, lui, pend toujours vers le bas (la fusée monte droit)."""
    T = Tableau()
    ca = Canard("c_ha", 1.1)
    c = Camera(32)

    def image(t):
        a = 90 * t + 300 * t ** 1.5
        B_ = rot(0, a, 0) @ rot(40 * math.sin(t * 3.1), 0, 50 * t)
        T.pose(t, 17, boule=B_, folles=1)
        q = V(-.76, -1.35, 4.20)
        w = t * 7.5
        ca.pend(q, .78, 180 - 24, 3 * math.sin(t * 5), 3 * math.cos(t * 4), regard=(math.cos(w), math.sin(w)), herisse=.55 + .2 * math.sin(t * 9), t=t)
        u = t / d
        c.pose((-.35 + .3 * u, -5.0 + .9 * IOS(u), 2.35), (-.12, 0, 2.55 - .15 * u), 32, tremble=.45, t=t)
        v = np.array(B_ @ Vector((0, 0, 1)))
        return dict(pole=(v[0] * 1.12, -.6, 2.05 + v[2] * 1.12), boule=(0, -.7, 2.05))
    return image


def manche():
    """Poignée d'arrêt d'urgence : boîtier à rayures jaunes et noires, grosse poignée rouge en T."""
    m = Mat("rayures")
    p = m.n("SeparateXYZ", pos(m, 1, True), sortie=None).outputs
    k = m.plage(m.math("SINE", m.math("MULTIPLY", m.math("ADD", p[0], p[2]), 26.0)), -.1, .1)
    m.fin(m.principe(m.melange(k, (.02, .02, .022), (1.0, .60, .01)), .35, Coat_Weight=.4))
    r = uni("rouge_m", (.88, .02, .012), .25, Coat_Weight=.8)
    return famille("manche", [boite((0, 0, -.30), (.62, .46, .46), m.m, biseau=.05), boite((0, 0, -.045), (.34, .26, .06), uni("soufflet", (.03, .03, .035), .6), biseau=.02), tube([(0, 0, -.05), (0, 0, .26)], .055, metal("tige_m", (.75, .76, .8), .2), cotes=18),
                              fuseau([(-.25, 0, .30), (-.10, 0, .31), (.10, 0, .31), (.25, 0, .30)], [.07, .085, .085, .07], [.07, .085, .085, .07], r, cotes=24)])


def arret(d):
    C = Cabine()
    C.pupitre(.90)
    K = 2.9
    b = astronaute("cdt", **CDT)
    C.dossier(0, 0, .8, 1.5)
    ma = manche()
    ma.matrix_world = mat4((.60, -1.28, 1.02), rot(0, 0, -16), 1.05)
    ca = Canard("c_ar", .9)
    c = Camera(32)

    def image(t):
        C.clignote(t)
        C.lum(0, .35 + .65 * (math.sin(t * 15) > 0))
        p, R = V(-.16, 0, .95), rot(0, 0, 186)
        tr = .035 * np.array([math.sin(t * 44), math.sin(t * 51), math.sin(t * 47)])
        m = vers(p, R, K, V(.58, -.86, 1.64 + .08 * math.sin(t * 5)) + tr)
        b.pose(p, R, K, (m, (.22, .12, .02), (-.09, .30, -.16), (.09, .30, -.16)), bouche=.25 + .1 * math.sin(t * 30), yeux=1.3, regard=(.75 - 1.1 * SS(t, .55, .75), -.75 + .8 * SS(t, .55, .75)), sourcil=.8, tete=(12 - 12 * SS(t, .5, .75), 2 * math.sin(t * 40), -14 + 14 * SS(t, .5, .75)))
        ca.pend(V(-.72, -.9, 4.02), .60, 180 + 24, 7 * math.sin(t * 5), 4 * math.cos(t * 4), regard=(.8, -.7), herisse=.9, t=t)
        u = t / d
        c.pose((.35 - .25 * u, -4.7 + .6 * u, 2.35), (.06, 0, 2.02), 32, tremble=.5, t=t)
        return dict(manche=(.75, -1.1, 1.3))
    return image


def quoi(d, geste=.95):
    C = Cabine()
    C.pupitre(.90)
    K = 2.9
    b = astronaute("cdt", **CDT)
    C.dossier(0, 0, .8, 1.5)
    ca = Canard("c_qu", .9)
    c = Camera(32)

    def image(t):
        C.clignote(t)
        C.lum(0, .30 + .30 * (math.sin(t * 12) > 0))
        g = BACK(LI(t, geste - .1, geste + .18))
        p, R = V(.16, 0, .95 + .05 * g), rot(0, 0, 176)
        b.pose(p, R, K, mele(MAIN_BAS, BOF, g), bouche=.10 + .55 * g * (.6 + .4 * math.sin(t * 22)), yeux=1.05 + .25 * g, regard=(-.6 + .6 * g + .25 * math.sin(t * 2), .25), sourcil=.1 + .9 * g, tete=(-3 * g, 15 * g + 2 * math.sin(t * 6), 14 - 12 * g))
        ca.pend(V(-.72, -1.0, 4.05), .62, 180 + 20 - 40 * SS(t, geste, geste + .3), 7 * math.sin(t * 4) + 16 * g, 3, regard=(.7 - .7 * g, .1 + .3 * g), herisse=.7, t=t)
        u = SS(t, geste - .2, geste + .3)
        c.pose((-.2 + .1 * t, -4.7 + .7 * u, 2.35), (.04, 0, 2.10 + .08 * u), 32, tremble=.25, t=t)
        return dict(cdt=tuple(p + V(0, 0, 1.9)))
    return image


def clic(d, T=1.49):
    C = Cabine()
    C.pupitre(.72)
    K = 2.7
    b = astronaute("lun", **LUN)
    pl, no = peinture("tab_p", (.40, .50, .49), .42), uni("tab_n", (.018, .02, .025), .4, Coat_Weight=.4)
    so_ = sourire(b)
    X = 1.05
    boite((X + .25, .1, 2), (.5, 3.4, 9), pl, biseau=.06)
    for z in (-.1, .75, 3.15, 4.0):
        boite((X - .01, .1, z), (.05, 3.0, .72), no, biseau=.03)
    G = [(y, z + e) for z in (-.1, .75, 3.15, 4.0) for e in (-.17, .17) for y in np.linspace(-1.2, 1.4, 11)]
    M = Copies(manette(metal("ecrou", (.7, .71, .74), .25), uni("levier", (.92, .92, .90), .3)), len(G), "manettes", True)
    M.pose([(0, -.02, 0)] * len(G))
    M.pose([(y, 0, z) for y, z in G])
    M.o.matrix_world = Matrix.Translation((X - .03, 0, 0)) @ rot(0, 0, -90).to_4x4() @ Matrix.Diagonal((-1, 1, 1, 1))
    P = V(X - .02, -.30, 1.95)                                                   # LE bouton
    jb = uni("socle_b", (1.0, .60, .01), .3, emission=.25, Coat_Weight=.5)
    boite(P + V(.01, 0, 0), (.06, .62, .74), jb, biseau=.03)
    boite(P + V(-.025, 0, 0), (.05, .46, .58), no, biseau=.03)
    an = rond(.115, .03, metal("ecrou2", (.8, .81, .84), .2))
    an.location, an.rotation_euler = P + V(-.06, 0, 0), (0, math.pi / 2, 0)
    le = famille("levier", [tube([(0, 0, 0), (-.20, 0, 0), (-.40, 0, 0)], [.045, .055, .075], uni("lev2", (.90, .03, .015), .2, emission=.2, Coat_Weight=.8), cotes=18), sphere((-.41, 0, 0), .078, uni("lev2b", (.90, .03, .015), .2, emission=.2, Coat_Weight=.8), s=24)])
    V_ = [boite(P + V(-.05, .0, .225), (.03, .30, .06), brille("voy_v", (.10, 1, .30), 5), biseau=.01), boite(P + V(-.05, .0, .225), (.03, .30, .06), uni("voy_0", (.03, .10, .05), .3), biseau=.01)]
    ca = Canard("c_cl", .9)
    E = Points("etinc", 26, brille("etinc", (1, .85, .35), 7))
    ek = np.random.default_rng(3).normal(0, 1, (26, 3))
    lv = lampe(P + V(-.5, -.5, .4), 1, (.2, 1, .4), .3)
    c = Camera(32)

    def image(t):
        C.clignote(t)
        C.lum(0, .5 * (1 - SS(t, T, T + .1)) * (math.sin(t * 12) > -.3))
        k = BACK(LI(t, T - .02, T + .09))
        a = MIX(26, -26, k)                                                       # baissé, puis relevé
        le.matrix_world = Matrix.Translation(Vector(P + V(-.06, 0, 0))) @ rot(0, -a, 0).to_4x4()
        V_[0].hide_render, V_[1].hide_render = bool(t < T + .03), bool(t >= T + .03)
        lv.data.energy = 45 * (t >= T + .03)
        bout = np.array(le.matrix_world @ Vector((-.44, 0, 0)))
        ap = SS(t, .62, 1.15)
        so = SS(t, .55, .85)                                                     # « si » : il sourit
        p, R = V(-.52 + .22 * ap, .05, .95), rot(0, 0, 180 + 34 + 22 * ap)
        vise = bout + V(-.02, -.02, -.10 + .05 * k) + V(-.10, 0, -.12) * (1 - SS(t, T - .22, T - .02)) + V(-.25, -.1, .25) * SS(t, T + .22, T + .4)
        m = MIX(V(-.20, .12, .02), vers(p, R, K, vise), ap)
        b.pose(p, R, K, (m, MIX(V(.20, .10, .0), V(.24, .10, .10), ap), (-.09, .30, -.16), (.09, .30, -.16)), bouche=.12 + .12 * so, yeux=1.05 + .15 * (1 - so), regard=(-.9 + .3 * ap, .1 + .1 * ap), sourcil=.5 - .35 * so, tete=(0, -8 * so, -14 + 4 * ap))
        so_(so > .5)
        ca.pend(V(-.86, -.6, 4.2), .58, 180 - 30, 5 * math.sin(t * 4), 3, regard=(.9, -.2), herisse=.5, t=t)
        e = max(0, t - T)
        E.pose(P + V(-.2, 0, .1) + ek * e * 2.4 * math.exp(-e), .018 * (e > 0) * max(0, 1 - e / .35))
        z = SS(t, T - .55, T - .08)
        pose = MIX(V(-.1, -4.7, 2.3), V(.16, -3.75, 2.25), z)
        c.pose(pose, MIX(V(-.02, 0, 2.05), V(.22, 0, 2.08), z), 32, tremble=.15 + 2.5 * math.exp(-14 * e) * (e > 0), t=t)
        return dict(bouton=tuple(P + V(-.2, -.1, .75)))
    return image


def bouton(d, T=.98):
    """Des centaines de boutons… un seul s'allume."""
    rendu(.40)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.45, .60, .85), .22), m.sortie.inputs[0])
    fo, no = peinture("tab_p", (.36, .47, .47), .42), uni("tab_n", (.018, .02, .025), .4, Coat_Weight=.4)
    boite((0, .25, 0), (24, .4, 30), fo)
    nx, nz = 34, 40
    X, Z_ = np.meshgrid((np.arange(nx) - 16) * .30 + (np.arange(nx) // 4 - 4) * .14, (np.arange(nz) - 20) * .36 + (np.arange(nz) // 3 - 6) * .16)
    for j in range(nz // 3):
        for i in range(nx // 4 + 1):
            x, z = X[0, min(i * 4, nx - 1)] + .45, Z_[j * 3 + 1, 0]
            boite((x, .045, z), (1.22, .05, 1.10), no if (i * 2 + j) % 5 else uni("tab_o", (.55, .20, .05), .45), biseau=.03)
    X, Z_ = X.ravel(), Z_.ravel()
    i0 = int(np.argmin(np.hypot(X - .2, Z_ + .1)))
    P = V(X[i0], 0, Z_[i0])
    k = np.arange(len(X)) != i0
    C = Copies(manette(metal("ecrou", (.7, .71, .74), .25), uni("levier", (.92, .92, .90), .3)), int(k.sum()), "manettes", True)
    hb = np.random.default_rng(2).random(int(k.sum())) < .4
    C.pose(np.stack([X[k], 0 * X[k], Z_[k]], 1), np.tile([0, 1.0, 0], (int(k.sum()), 1)), np.pi * hb, 1.25)
    u_ = manette(metal("ecrou3", (.8, .81, .84), .2), uni("lev3", (.90, .03, .015), .2, emission=.5, Coat_Weight=.8))
    u_.matrix_world = mat4(P, None, 1.5)
    an = rond(.17, .022, brille("anneau_b", (1, .62, .05), 6))
    an.rotation_euler = (math.pi / 2, 0, 0)
    cl = panneau((-4, -7, 7), (0, 0, 0), 4, 1500, (1, .92, .80))
    fr = panneau((6, -5, -3), (0, 0, 0), 3, 500, (.40, .62, 1.0))
    sp = lampe(P + V(-.5, -2.0, 1.1), 1, (1, .80, .45), .12)
    sp.data.type = "SPOT"
    sp.rotation_mode = "QUATERNION"
    sp.rotation_quaternion = Vector(V(.5, 2.0, -1.1)).to_track_quat("-Z", "Y")
    sp.data.spot_size, sp.data.spot_blend = math.radians(24), .5
    ca = Canard("c_bo", 2.5)
    c = Camera(30)

    def image(t):
        o_ = SS(t, T - .10, T + .08)
        cl.data.energy, fr.data.energy, sp.data.energy = 1500 * (1 - .93 * o_), 500 * (1 - .75 * o_), 420 * o_
        an.location, an.scale = P + V(0, -.03, 0), (1 + 2.5 * (1 - BACK(LI(t, T - .05, T + .2))),) * 3
        an.hide_render = bool(t < T - .05)
        z = IOS(LI(t, .25, T + .05))
        c.pose(MIX(V(-3.2 + 1.5 * t, -6.4, 3.4 - 1.5 * t), P + V(.25, -2.25 + .25 * LI(t, T, d), .18), z), MIX(V(-1.2 + 1.5 * t, 0, 1.2 - 1.2 * t), P + V(0, 0, .10), z), 30, roulis=.25 * (1 - z), tremble=.2, t=t)
        ca.pend(P + V(.47, -.35, 1.92), .30, 180 + 30, 4 * math.sin(t * 4), 3, regard=(-.8, -.9), herisse=.4, t=t)
        return dict(bouton=tuple(P + V(0, 0, .30)))
    return image


# ------------------------------------------------------------------ dans la fusée : les piles
def piles(d, T=(.62, .76, .90)):
    rendu(.42)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.30, .36, .75), .30), m.sortie.inputs[0])
    or_ = metal("isolant", (1.0, .60, .16), .25, 0, .2)
    me, no, cr = metal("alu_p", (.62, .65, .70), .35, .3, .3), uni("noir_p", (.02, .022, .028), .4), metal("chr_p", (.82, .83, .86), .18)
    w = Mat("matelas")
    p = pos(w, 2.0, True)
    v = w.n("TexVoronoi", Vector=p, Scale=1.6, sortie=0)
    w.fin(w.principe((.95, .55, .14), .24, 1.0, normale=relief_(w, v, .7, .10)))
    boite((0, 1.6, 2), (10, .2, 9), w.m)
    for x in (-1.72, 1.72, -.57, .57):
        boite((x, 1.35, 2), (.10, .25, 9), me)
    boite((0, .3, -.12), (7, 2.8, .24), me, biseau=.05)
    for i in range(12):
        sphere((-2.6 + i * .47, -1.0, .02), .045, cr, s=12)
    X = (-1.14, 0, 1.14)
    CO = ((.02, .42, .70), (.86, .88, .90), (.95, .22, .05))
    lv = brille("vert_p", (.10, 1, .28), 5), brille("rouge_p", (1, .04, .01), 6)
    V1, V2 = [], []
    for x, co in zip(X, CO):
        q = peinture("pile" + str(x), co, .28)
        o = rv([(0, 0), (.47, 0), (.50, .05), (.50, 1.75), (.44, 1.86), (.20, 1.90), (.20, 1.98), (0, 1.98)], q, 64)
        o.location = (x, 0, 0)
        for z in (.18, 1.58):
            o = rv([(.49, z), (.53, z + .015), (.53, z + .085), (.49, z + .10)], cr, 64)
            o.location = (x, 0, 0)
        boite((x, -.49, .92), (.40, .08, .62), no, biseau=.03)
        for L_, c_ in ((V1, lv[0]), (V2, lv[1])):
            L_.append([boite((x, -.545, .78 + .17 * j), (.26, .03, .11), c_, biseau=.01) for j in range(3)])
        o = rv([(.16, 1.98), (.18, 2.02), (.18, 2.12), (.11, 2.12), (.11, 2.0)], no, 40)
        o.location = (x, 0, 0)
    pr = [famille("prise", [rv([(0, 0), (.10, 0), (.10, .12), (.17, .14), (.17, .40), (.09, .50), (0, .50)], uni("prise_j", (1.0, .55, .01), .3, Coat_Weight=.5), 32)] + [boite((s * .045, 0, -.07), (.03, .05, .16), cr) for s in (-1, 1)]) for _ in X]
    ca_ = [tube(np.stack([0 * np.linspace(0, 1, 26)] * 3, 1) + np.linspace(0, 1, 26)[:, None] * [0, 0, 1], .055, uni("cable_p", (.05, .05, .06), .5), cotes=10) for _ in X]
    an = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    E = Points("etincelles", 110, brille("etinc", (.75, .85, 1), 9))
    ek = np.random.default_rng(5)
    ev, ea = ek.normal(0, 1, (110, 3)), ek.random((110, 2))
    F = [Foudre(lambda g, x=x: [(grimpe(.50, .05, 1.95, g, .9, g + j) + V(x, 0, 0), .022) for j in range(3)], 3, halo=5, force=11, g=3 + i) for i, x in enumerate(X)]
    panneau((-3, -5, 5), (0, 0, 1.2), 2.6, 420, (1, .90, .76))
    panneau((3.6, 1.0, 4.2), (0, 0, 1), 1.4, 220, (.40, .60, 1.0))
    fl, al = lampe((0, -1.8, 2.8), 1, (.62, .68, 1), .5), lampe((0, -2.2, .7), 1, (1, .06, .02), .5)
    ca = Canard("c_pi", .8)
    c = Camera(30)

    def image(t):
        k = coups(t, -.02, .46)
        nb = 0
        pts = np.zeros((110, 3))
        ra = np.zeros(110)
        for i, x in enumerate(X):
            e = t - T[i]
            off = e > 0
            nb += off
            s = .012 * math.sin(t * 60 + i) * (e < 0)
            h = 2.02 + (0 if e < 0 else .95 * OUT(min(1, e / .28)) + .05 * math.sin(e * 9))
            M = mat4((x + s, 0, h), rot(0, 0 if e < 0 else (28, -20, -30)[i] * OUT(min(1, e / .3)), 0))
            pr[i].matrix_world = M
            A = np.array(M @ Vector((0, 0, .48)))
            Bz = V(x * .75, .55, 4.9)
            u = np.linspace(0, 1, 26)[:, None]
            to = np.array(M.to_3x3() @ Vector((0, 0, 1))) * 1.0
            Q = A * (1 - u) ** 3 + 3 * (A + to) * u * (1 - u) ** 2 + 3 * (Bz - V(0, 0, 1.0)) * u ** 2 * (1 - u) + Bz * u ** 3
            bouge(ca_[i], (Q[:, None] + .055 * (np.cos(an)[None, :, None] * V(1, 0, 0) + np.sin(an)[None, :, None] * V(0, 1, 0))).reshape(-1, 3))
            for o in V1[i]:
                o.hide_render = bool(off)
            for o in V2[i]:
                o.hide_render = bool(not off or math.sin(t * 40) < -.5)
            F[i].pose(t + i * .05, k if e < .05 else 0)
            z = np.arange(110) % 3 == i
            if 0 < e < .5:
                pts[z] = V(x, -.1, 2.1) + ev[z] * V(1.3, .8, 1.0) * e * 1.6 + V(0, 0, 1) * (1.5 * e - 4 * e * e)
                ra[z] = (.014 + .022 * ea[z, 0]) * (1 - e / .5)
        E.pose(pts, ra)
        fl.data.energy, al.data.energy = 520 * k, 60 * nb
        ca.pend(V(-.57, -1.0, 4.35), .58, 180 - 25, 16 * math.sin(t * 7), 8 * math.cos(t * 6), regard=(.8, -.7), herisse=1, t=t)
        u = t / d
        c.pose((.7 - .6 * u, -5.1 + .35 * u, 2.25), (0, 0, 1.92 + .10 * u), 30, tremble=1.0 + 1.0 * k, t=t)
        return dict(piles=(0, -.5, 2.9))
    return image


# ------------------------------------------------------------------ le centre de contrôle
class Salle:
    """Mur d'écrans géants (chiffres et trajectoire), rangées de pupitres vus de dos des contrôleurs. Chaud : bois et orange ; écrans verts."""

    def __init__(self, pupitres=True, expo=.42):
        rendu(expo)
        m = Mat("amb", monde=True)
        m.t.links.new(m.n("Background", (.60, .62, .80), .36), m.sortie.inputs[0])
        bo, no = bois("lambris_s", (.50, .24, .10), (.30, .13, .05), .6, axe=2), uni("cadre_s", (.02, .024, .03), .4)
        boite((0, 8.2, 3), (22, .3, 12), bo)
        for i in range(-10, 11):
            boite((i * 1.05, 8.02, 3), (.05, .06, 12), uni("rainure_s", (.12, .05, .02), .8))
        sol(uni("moquette", (.46, .13, .05), .95), 0, 30)
        ve = uni("ecran_g", (.004, .045, .05), .3, emission=.7)
        for x, w, z, h in ((0, 4.3, 4.35, 2.5), (-4.6, 3.6, 4.35, 2.5), (4.6, 3.6, 4.35, 2.5)):
            boite((x, 7.95, z), (w + .3, .2, h + .3), no, biseau=.08)
            boite((x, 7.84, z), (w, .06, h), ve)
        boite((0, 3, 7.55), (24, 12, .2), uni('plafond', (.62, .50, .36), .9))
        for i in range(-3, 4):
            boite((i * 2.6, 7.6, 7.2), (1.9, .9, .12), brille("neon", (1, .86, .66), 2.2), biseau=.03)
        self.c = Chiffres(9, 5, 4.0, 2.2, 2.6, groupe=3, nom="mur")
        self.M = Matrix.Translation((0, 7.78, 4.35))
        self.d = [Chiffres(6, 5, 3.2, 2.2, 1.8, groupe=3, nom="mur2") for _ in (0, 1)]
        self.T = []
        if pupitres:
            for y, L_ in ((2.35, (-1.9, 0, 1.9)), (5.1, (-3.2, -1.1, 1.1, 3.2))):
                for x in L_:
                    if y > 3:
                        q = Tele(1.3, .85, .85, 4, 4, force=2.2)
                    else:
                        q = Tele(1.35, .9, .80, 6, 4, force=2.6)
                    self.T.append((q, mat4((x, y, 0))))
        panneau((-4.0, -4.5, 5.6), (0, 1.5, 1.4), 3.0, 620, (1, .88, .72))
        panneau((4.6, 3.0, 5.2), (0, 0, 1.6), 2.0, 420, (.45, .72, 1.0))
        self.al = lampe((0, 3.4, 4.6), 1, (1, .10, .03), .8)
        self.v = lampe((0, 3.4, 4.6), 1, (.20, 1, .45), .8)

    def pose(self, t, bon=0.0):
        """bon : 0 = chiffres absurdes, 1 = vrais chiffres."""
        L = [(self.c, self.M)] + [(q, self.M @ Matrix.Translation((s * 4.6, 0, 0))) for q, s in zip(self.d, (-1, 1))] + [(q.c, q.place(M)) for q, M in self.T]
        for i, (q, M) in enumerate(L):
            if bon * 1.3 > i / len(L) * .3 + .5:
                q.sage(t + i, M)
            else:
                q.fou(t + i * .37, M)
        self.al.data.energy, self.v.data.energy = 260 * (1 - bon) * (.6 + .4 * math.sin(t * 9)), 260 * bon


EQ = (dict(cheveux=(.03, .02, .015), peau=(.45, .24, .13), cravate=(.95, .55, .04)), dict(cheveux=(.55, .30, .08), peau=(.84, .54, .38), cravate=(.03, .30, .55)), dict(cheveux=(.25, .24, .24), peau=(.80, .48, .32), cravate=(.05, .30, .12)), dict(cheveux=(.30, .07, .02), peau=(.86, .56, .42), cravate=(.40, .05, .25)))


class Feuilles:
    """Papiers qui volent."""

    def __init__(self, n=60, g=3):
        m = Mat("papier")
        m.fin(m.principe((.95, .94, .90), .8, emission=(1, 1, .95), force=.10))
        q = maillage("feuille", [(-.11, -.15, .01), (.11, -.15, -.01), (.11, 0, .012), (-.11, 0, -.005), (.11, .15, -.01), (-.11, .15, .012)], [(0, 1, 2, 3), (3, 2, 4, 5)], m.m, lisse=False)
        self.n, self.q = n, Copies(q, n, "feuilles")
        r = np.random.default_rng(g)
        self.k, self.a = r.random((n, 5)), r.normal(0, 1, (n, 3))
        self.a /= np.linalg.norm(self.a, axis=1)[:, None]

    def pose(self, t, b=(5, 4), c=(0, 0), z0=1.2, v=5.5):
        e = np.maximum(0, t - .25 * self.k[:, 4])
        z = z0 + v * (.6 + .6 * self.k[:, 2]) * (1 - np.exp(-2.2 * e)) / 2.2 - .55 * e
        x = (self.k[:, 0] - .5) * b[0] + c[0] + .3 * np.sin(e * 4 + self.k[:, 3] * 9)
        self.q.pose(np.stack([x, (self.k[:, 1] - .5) * b[1] + c[1], z], 1), self.a, e * (4 + 5 * self.k[:, 3]), 1.0 * (e > 0))


def houston(d, tourne=1.25):
    S = Salle()
    K = 1.72
    X = ((-1.02, .95, 0), (.98, 1.0, 1), (-.02, -.05, 2), (-2.1, 2.9, 3), (2.15, 2.9, 0))
    B = [controleur("h" + str(i), **EQ[q]) for i, (_, _, q) in enumerate(X)]
    F = Feuilles(26)
    c = Camera(28)

    def image(t):
        S.pose(t)
        for i, (b, (x, y, _)) in enumerate(zip(B, X)):
            to = SS(t, tourne + .12 * i - .1, tourne + .22 + .12 * i) if i < 3 else 0
            s = (-1, 1, 1)[i % 3]
            m = mele(mele(MAIN_BAS, BOF, .5 + .5 * math.sin(t * 5 + i * 2)), TETE, to if i < 3 else SS(t, .3, .6))
            b.pose((x + .05 * math.sin(t * 7 + i) * (1 - to), y, .36 * K + .05 * abs(math.sin(t * 9 + i))), rot(0, 0, s * (158 + 8 * i) * to), K, m, bouche=.5 + .5 * to, yeux=1.35, regard=(.3 * math.sin(t * 6 + i), 0), sourcil=.95, tete=(-12 * (1 - to), 5 * math.sin(t * 11 + i), (1 - to) * 22 * math.sin(t * 5 + i * 2)))
        F.pose(t - tourne, (3, 2), (0, .6), 1.0, 4.5)
        u = t / d
        pose_cam(c, t, (0, (.5, -3.9, 2.75), (0, 7, 3.0), 33), (1.1, (.3, -4.2, 2.3), (0, 5, 2.45), 31), (d, (-.1, -4.2, 2.0), (0, 2, 1.75), 32), tremble=.3)
        return dict(mur=(0, 7.7, 5.9))
    return image


def sauves(d, bon=.62, joie=1.20):
    S = Salle()
    K = 1.72
    X = ((-1.02, .85, 0), (1.0, .95, 1), (-.02, -.05, 2), (-2.1, 2.9, 3), (2.15, 2.9, 0))
    B = [inge("h0")] + [controleur("h" + str(i), **EQ[q]) for i, (_, _, q) in enumerate(X) if i]
    SO = [sourire(b) for b in B]
    F = Feuilles(90)
    ca = Canard("c_sa")
    c = Camera(28)

    def image(t):
        S.pose(t, 1.0 if t >= bon else 0.0)
        for i, (b, (x, y, _)) in enumerate(zip(B, X)):
            to = SS(t, joie - .32 + .05 * i, joie + .02 + .05 * i)
            e = max(0, t - joie + .12 - .05 * i)
            s = (-1, 1, -1)[i % 3]
            h = .42 * abs(math.sin(e * 7.5)) * (e > 0)
            b.pose((x, y, .36 * K + h), rot(0, 0, s * (164 + 5 * i) * to), K, mele(TETE, agite("victoire", t, 2.5, .05), to), bouche=.5 + .35 * to, yeux=1.1, sourcil=.5, tete=(-10, 8 * math.sin(e * 9) * to, 0))
            SO[i](to > .5)
        q = main_(B[2], None, "g" if 0 else "d")
        ca.pose(mat4(q + V(0, 0, .03), rot(0, 10 * math.sin(t * 9), 180), .62), t=t)
        ca.e.scale = ca.e.scale * 1.0
        F.pose(t - joie + .15, (5, 4), (0, .8), 1.0, 6.5)
        pose_cam(c, t, (0, (.35, -3.6, 2.85), (0, 7, 3.25), 33), (bon + .1, (.25, -3.7, 2.75), (0, 7, 3.1), 33), (joie + .15, (0, -4.7, 1.9), (0, 2, 2.0), 30), (d, (-.2, -4.4, 1.8), (0, 2, 2.05), 30), tremble=.25)
        return dict(mur=(0, 7.7, 5.9))
    return image


def chef_():
    return controleur("chef", (.10, .10, .11), (.80, .47, .32), (.02, .02, .03), gilet=(.42, .04, .05))


def chef(d, geste=.52):
    S = Salle()
    K = 2.5
    b, i_ = chef_(), inge()
    G = [controleur("g" + str(i), **EQ[i]) for i in (0, 1)]
    ca = Canard("c_ch")
    c = Camera(30)

    def image(t):
        S.pose(t)
        g = BACK(LI(t, geste - .12, geste + .14))
        b.pose((.16, 0, .36 * K + .05 * g), rot(0, 0, 184), K, mele(MAIN_BAS, BOF, g), bouche=.08 + .35 * g, yeux=1.05 + .2 * g, regard=(.7 - .7 * SS(t, .25, .45), .15), sourcil=.1 + .9 * g, tete=(0, -13 * g, -22 * (1 - SS(t, .2, .45))))
        for j, q in enumerate(G):                                                # derrière, tout le monde hausse les épaules aussi
            h = BACK(LI(t, geste + .10 + .10 * j, geste + .36 + .10 * j))
            q.pose(((-1.28, 1.45)[j], 1.35, .36 * 1.8 + .05 * h), rot(0, 0, 180 + (-14, 12)[j]), 1.8, mele(MAIN_BAS, BOF, h), bouche=.1 + .4 * h, yeux=1.1, sourcil=.9 * h, tete=(0, (12, -12)[j] * h, 0))
        i_.pose((9, 9, -9))
        ca.pose(mat4((-.95, -.35, .92), rot(0, 14 * g, 180 - 24), .62), regard=(.8 * (1 - g), .5), t=t)
        u = t / d
        c.pose((.3 - .3 * u, -4.6 + .45 * u, 1.95), (0, 0, 1.72), 30, tremble=.15, t=t)
        return dict(chef=(0, 0, 3.1))
    q = Tele(.9, .6, 0, 3, 3, pied=False)
    boite((-.95, -.1, .44), (1.1, .9, .90), peinture("caisse_x", MENTHE, .4), biseau=.06)
    q.place(mat4((0, 0, -20)))
    q.c.pose(np.full((3, 3), -1), mat4((0, 0, -20)))
    return image


def secret(d, chut=1.22, colle=1.72):
    """Au sol, ils savent. Un doigt sur la bouche… et du scotch sur le bec du canard."""
    S = Salle()
    K = 2.15
    b, i_ = chef_(), inge()
    g_ = controleur("g0", **EQ[0])
    ca = Canard("c_se")
    boite((0, -1.35, .30), (4.4, .9, .60), peinture("caisse_x", MENTHE, .4), biseau=.06)
    mi = famille("micro", [tube([(0, 0, 0), (0, .02, .25), (0, -.10, .50)], .022, metal("col_m", (.7, .71, .74), .25), cotes=10), rv([(0, 0), (.16, 0), (.14, .05), (0, .05)], uni("pied_m", (.03, .03, .035), .4), 32), sphere((0, -.13, .55), .075, uni("bonnette", (.02, .02, .025), .9), s=20), boite((.0, -.13, .045), (.05, .04, .03), brille("rouge_mi", (1, .05, .02), 5))])
    mi.matrix_world = mat4((.72, -1.25, .60), rot(0, 0, 0), 1.25)
    fo = fuseau([(0, 0, 0), (0, .004, .05), (0, .006, .105)], [.017, .016, .013], [.017, .016, .013], b.L["maind"].data.materials[0], haut=(0, 1, 0), n=10, cotes=14)
    fo.parent = b.racine
    c = Camera(30)

    def image(t):
        S.pose(t, 1.0)
        n_ = (1 - SS(t, chut - .25, chut))
        h = SS(t, chut - .15, chut + .12)
        doigt = V(.035, .215, .255)
        b.pose((0, 0, .36 * K + .55), rot(0, 0, 180), K, (MIX(V(-.20, .10, .0), V(-.20, .16, .12), h), MIX(V(.20, .10, .0), doigt, h), *MAIN_BAS[2:]), bouche=.12 + .10 * n_, yeux=1.15, regard=(.8 * math.sin(t * 9) * n_ + .7 * math.sin(t * 5) * (1 - n_), .0), sourcil=.5 - .7 * h, tete=(2, 0, 24 * math.sin(t * 10) * n_))
        fo.hide_render = bool(h < .5)
        fo.location = Vector(b.L['maind'].location) + Vector((-.012, .012, .03))
        h2 = SS(t, chut + .15, chut + .38)
        i_.pose((-1.02, .45, .36 * 1.95 + .35), rot(0, 0, 180 - 16), 1.95, mele(MAIN_BAS, ((-.05, .20, .375), (.05, .21, .365), *MAIN_BAS[2:]), h2), bouche=.5, yeux=1.3, regard=(.6 * (1 - h2), 0), sourcil=.8, tete=(4, 0, 12 * math.sin(t * 9) * n_))
        g_.pose((1.06, .50, .36 * 1.95 + .35), rot(0, 0, 180 + 16), 1.95, mele(MAIN_BAS, ((-.05, .20, .375), (.05, .21, .365), *MAIN_BAS[2:]), SS(t, chut + .25, chut + .48)), bouche=.4, yeux=1.3, regard=(-.6 * (1 - h2), 0), sourcil=.8, tete=(4, 0, -12 * math.sin(t * 9 + 1) * n_))
        e = max(0, t - colle)
        sq = 1 - .14 * math.exp(-9 * e) * math.cos(e * 30) * (e > 0)
        ca.pose(mat4((-.48, -1.30, .60), rot(0, 0, 180 - 14), 1.0) @ Matrix.Diagonal((1 / sq, 1, sq, 1)), regard=(.3 * math.sin(t * 3), .2 + .5 * (e > 0)), scotch=bool(e > 0), t=t)
        z = SS(t, colle - .25, colle + .25)
        c.pose(MIX(V(.2, -5.4, 2.15), V(-.12, -4.9, 1.85), z), MIX(V(0, 0, 1.68), V(-.10, 0, 1.55), z), 31, tremble=.12, t=t)
        return dict(micro=(.72, -1.4, 1.4), canard=(-.48, -1.4, 1.8))
    return image


# ------------------------------------------------------------------ le jeune ingénieur, et un an plus tôt
def reconnait(d, eureka=.98):
    S = Salle(False)
    q = Tele(1.75, 1.5, 1.15, 6, 6)
    K = 2.5
    b = inge()
    ca = Canard("c_re")
    pa = boite((.15, -.42, 1.0), (.5, .36, .02), uni("papier_r", (.95, .94, .88), .8))
    pa.rotation_euler.z = .2
    gl = lampe((-.2, -1.1, 2.2), 1, (1, .25, .08), .4)
    gl.visible_glossy = False
    c = Camera(31)

    def image(t):
        S.pose(t)
        q.c.fou(t, q.place(mat4((-.62, .25, 0), rot(0, 0, 10))))
        gl.data.energy = 30
        g = BACK(LI(t, eureka - .05, eureka + .2))
        v = SS(t, eureka - .2, eureka)
        b.pose((.92, -.35, .36 * K + .02), rot(0, 0, 180 - 52 + 40 * v), K, (V(-.19, .12, .02), MIX(V(.10, .22, .30), V(.20, .14, .60), g), *MAIN_BAS[2:]), bouche=.15 + .55 * g, yeux=.85 + .55 * g, regard=(.8 * (1 - v), .1), sourcil=-.2 + 1.2 * g, tete=(6 * (1 - v), 4 * g, 14 * (1 - v)))
        h = .25 * abs(math.sin(LI(t, eureka, eureka + .3) * 3.1416))
        ca.pose(mat4((-.95, .70, q.haut + h), rot(0, 0, 180 - 30), .80), regard=(.8, .2), herisse=.6 * g, t=t)
        u = SS(t, eureka - .3, eureka + .25)
        c.pose((.1 + .1 * u, -5.0 + .5 * u, 2.25), (.02 + .18 * u, 0, 2.0 + .1 * u), 31, tremble=.2, t=t)
        return dict(ecran=(-.7, 0, 2.8), tete=(.9, -.3, 3.2))
    return image


class Capsule:
    """Capsule conique, base en z = 0, rayon 1, haut 1,45. ouvert : le nez est en écorché (face à −y), on voit trois parachutes pliés."""

    def __init__(self, ouvert=False, module=False, chaud=False):
        ar = Mat("argent_c")
        p = pos(ar, 1, True)
        b = ar.bruit(p, 2.5, 5, .6)
        cc = (.80, .83, .90) if not chaud else (.62, .46, .34)
        ar.fin(ar.principe(ar.melange(ar.math("MULTIPLY", ar.plage(b, .45, .75), .5), cc, tuple(x * .5 for x in cc)), .30, .55, normale=relief_(ar, ar.bruit(p, 30, 3), .05, .01)))
        ar, no, br = ar.m, uni("noir_c", (.02, .022, .028), .4), uni("bouclier", (.20, .09, .04), .8)
        cr = metal("chr_c", (.82, .83, .86), .18)
        L = [rv([(0, -.12), (.5, -.10), (.96, -.02), (1.0, .03), (1.0, .08)], br, 72), rv([(1.0, .08), (.52, 1.0)], ar, 96)]
        for a in range(0, 360, 30):
            co = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z) for r, z in ((1.005, .08), (.525, 1.0))]
            L.append(tube(co, .008, no, cotes=5))
        for z, r in ((.30, .885), (.72, .668)):
            L.append(rv([(r + .004, z), (r + .012, z + .01), (r + .008, z + .025), (r, z + .035)], cr, 96))
        if ouvert:
            A0, A1 = -30, 210                                                   # paroi seulement derrière
            L += [pan(.52, .26, 1.0, 1.45, A0, A1, ar, 40), pan(.50, .24, 1.0, 1.45, A0, A1, uni("dedans_c", (.10, .12, .16), .6), 40), rv([(0, 1.005), (.52, 1.005)], uni("plancher_c", (.16, .18, .22), .5), 64), rv([(.13, 1.0), (.13, 1.50), (.17, 1.52), (.17, 1.56), (0, 1.56)], cr, 40)]
            for a in (A0, A1):
                a = math.radians(a)
                L.append(tube([(.52 * math.cos(a), .52 * math.sin(a), 1.0), (.26 * math.cos(a), .26 * math.sin(a), 1.45)], .018, uni("tranche_c", (1, .30, .05), .4, emission=.3), cotes=6))
        else:
            L += [rv([(.52, 1.0), (.26, 1.45), (.20, 1.48), (.20, 1.53), (0, 1.53)], ar, 72)]
        if module:
            L += [rv([(0, -2.35), (.99, -2.35), (.99, -.06), (0, -.06)], uni("sm", (.70, .73, .80), .38, .30, Coat_Weight=.3), 96), rv([(.16, -2.35), (.20, -2.5), (.50, -3.25), (.47, -3.25), (.14, -2.45)], metal("cloche_m", (.30, .30, .34), .35, 0, .3), 64)]
            for k in range(6):
                a = math.radians(60 * k + 10)
                L.append(tube([(1.0 * math.cos(a), 1.0 * math.sin(a), -2.3), (1.0 * math.cos(a), 1.0 * math.sin(a), -.1)], .010, no, cotes=5))
            for z in (-.45, -2.1):
                L.append(rv([(.995, z), (1.005, z + .01), (1.005, z + .05), (.995, z + .06)], no, 96))
            for k in range(4):
                a = math.radians(45 + 90 * k)
                o = boite((1.06 * math.cos(a), 1.06 * math.sin(a), -.9), (.10, .16, .26), no, biseau=.02)
                o.rotation_euler.z = a
                L.append(o)
        bl = uni("vitre_c", (.03, .09, .18), .05, emission=.5, Coat_Weight=1)
        for a in (-90 - 34, -90 + 34):                                           # hublots
            r, z = .78, .52
            a = math.radians(a)
            n = Vector((math.cos(a) * .886, math.sin(a) * .886, .463))
            for q, dd in ((rond(.13, .03, cr), .0), (disque(.125, bl), .006)):
                q.rotation_mode = "QUATERNION"
                q.rotation_quaternion = n.to_track_quat("Z", "Y")
                q.location = V(r * math.cos(a), r * math.sin(a), z) + np.array(n) * dd
                L.append(q)
        self.e = famille("capsule", [fusion(L, "capsule")])
        q = disque(.19, brille("porte_l", (1, .78, .42), 1.5))                   # hublot de l'écoutille, éclairé
        an = rond(.20, .038, cr)
        n = Vector((0, -.886, .463))
        for o, dd in ((q, .008), (an, 0)):
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = n.to_track_quat("Z", "Y")
            o.location = V(0, -.765, .55) + np.array(n) * dd
            o.parent = self.e

    def pose(self, M):
        self.e.matrix_world = M


def essai(d, paf=1.52):
    """Un an plus tôt, la nuit : un technicien se prend les pieds dans le câble, le courant saute, les chiffres deviennent fous."""
    rendu(.45)
    m = Mat("amb", monde=True)
    am = m.n("Background", (.30, .42, .95), .30, sortie=None)
    m.t.links.new(am.outputs[0], m.sortie.inputs[0])
    sol(beton("dalle_e", (.30, .32, .40), .7, humide=.5), 0, 40)
    mu = uni("bardage", (.07, .12, .30), .6)
    boite((0, 6.5, 3), (20, .3, 12), mu)
    for i in range(-12, 13):
        boite((i * .75, 6.3, 3), (.10, .14, 12), mu)
    boite((0, 6.25, 5.1), (5.2, .1, 1.9), uni("cadre_e", (.02, .03, .07), .5), biseau=.03)       # grande fenêtre : la nuit et la lune
    boite((0, 6.18, 5.1), (4.9, .06, 1.6), brille("nuit", (.02, .05, .24), 1.0))
    o = disque(.42, brille("lune_e", (1, .95, .78), 2.2))
    o.location, o.rotation_euler = (1.35, 6.12, 5.25), (math.pi / 2, 0, 0)
    for i in range(-2, 3):
        boite((i * .98, 6.12, 5.1), (.05, .05, 1.6), uni("cadre_e", (.02, .03, .07), .5))
    C = Capsule()
    C.pose(mat4((-.55, 3.3, 1.30), rot(0, 0, 8), 1.75))
    ja = peinture("echaf", (1.0, .58, .02), .4)
    for x in (-2.1, 1.0):
        for y in (1.9, 4.6):
            tube([(x, y, 0), (x, y, 3.6)], .05, ja, cotes=8)
    for z in (1.12, 2.3, 3.5):
        for a, b_ in (((-2.1, 1.9), (1.0, 1.9)), ((-2.1, 4.6), (1.0, 4.6)), ((-2.1, 1.9), (-2.1, 4.6)), ((1.0, 1.9), (1.0, 4.6))):
            if z < 2 or a[1] > 2:
                tube([(*a, z), (*b_, z)], .045, ja, cotes=8)
    boite((-.55, 3.3, 1.08), (3.2, 2.8, .10), metal("plateau_e", (.5, .52, .58), .4))
    from kola import ouvrier
    te, b = ouvrier("tec", (.96, .36, .02)), inge()
    Kt, K = 1.9, 1.95
    q = Tele(1.25, 1.05, 1.05, 6, 6)
    Mq = mat4((.22, .15, 0), rot(0, 0, 8))
    ca = Canard("c_es")
    ta = famille("tasse_e", [rv([(0, 0), (.07, 0), (.08, .16), (.07, .16), (.06, .02)], uni("mug", (.90, .05, .03), .3, Coat_Weight=.5), 28)])
    pris = boite((-.92, 1.30, .22), (.34, .20, .44), uni("socle_e", (.03, .035, .05), .4), biseau=.03)
    fi = famille("fiche", [boite((0, 0, 0), (.16, .20, .16), uni("fiche_j", (1, .6, .02), .35), biseau=.03)] + [boite((s * .04, .13, 0), (.02, .10, .03), metal("chr_e", (.8, .8, .84), .2)) for s in (-1, 1)])
    tu = tube(np.stack([np.linspace(0, 1, 30)] * 3, 1), .045, uni("cable_e", (.02, .02, .025), .5), cotes=10)
    an = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    E = Points("etinc", 60, brille("etinc", (1, .80, .35), 9))
    ev = np.random.default_rng(6).normal(0, 1, (60, 3))
    L1 = panneau((-2.6, -3.6, 5.6), (0, 1.5, 1.3), 2.6, 900, (1, .82, .56))
    L2 = panneau((.2, 2.6, 6.6), (-.5, 3, 1.5), 1.6, 380, (1, .85, .60))
    panneau((3.6, 4.0, 4.6), (0, .8, 1.2), 1.6, 190, (.35, .50, 1.0))
    gl = lampe((.35, -1.0, 1.7), 1, (1, .22, .06), .3)
    gl.visible_glossy = False
    c = Camera(29)

    def image(t):
        e = t - paf
        nuit = SS(t, paf + .02, paf + .08)
        L1.data.energy, L2.data.energy = 900 * (1 - .94 * nuit), 380 * (1 - .97 * nuit)
        gl.data.energy = 16 * nuit
        M = q.place(Mq)
        q.c.fou(t, M) if e > .06 else q.c.sage(t, M)
        # le technicien recule avec sa caisse, puis s'étale
        x = MIX(-2.2, -1.36, LI(t, 0, paf))
        k = SS(t, paf - .02, paf + .34)
        w = t * 2.3
        jb = mele("court1", "court2", .5 + .5 * math.sin(w * 6.283))
        g = mele((V(-.12, .26, .22), V(.12, .26, .22), *jb[2:]), ((-.34, .10, .44), (.34, .10, .44), (-.16, .16, -.22), (.16, .22, -.14)), k)
        p = V(x + .18 * k, .15, .36 * Kt + .05 * abs(math.sin(w * 6.283)) * (1 - k) + .25 * math.sin(3.1416 * min(1, max(0, e) / .34)) - .14 * k)
        te.pose(p, rot(-62 * k, 0, 180 + 30), Kt, g, bouche=.15 + .8 * k, yeux=1 + .35 * k, sourcil=.8 * k, tete=(0, 0, 20 * (1 - k)))
        # fiche et câble
        f0 = V(-.92, 1.17, .28)
        f = f0 + (V(-.05, -1.0, .35) * OUT(min(1, max(0, e) / .25)) + V(0, 0, .5 * math.sin(3.1416 * min(1, max(0, e) / .3)) - .30 * LI(e, .1, .35)) if e > 0 else V(0, 0, 0))
        fi.matrix_world = mat4(f, rot(-70 * LI(e, 0, .3), 0, 30 * LI(e, 0, .3)))
        u = np.linspace(0, 1, 30)[:, None]
        Q = (1 - u) ** 2 * f + 2 * u * (1 - u) * V(-1.0, .2, .05 + .45 * (e > 0) * math.exp(-6 * max(0, e))) + u ** 2 * V(-3.4, -.3, .05)
        Q[:, 2] = np.maximum(Q[:, 2], .05)
        bouge(tu, (Q[:, None] + .045 * (np.cos(an)[None, :, None] * V(0, 1, 0) + np.sin(an)[None, :, None] * V(0, 0, 1))).reshape(-1, 3))
        h = max(0, e)
        E.pose(f0 + V(0, -.1, 0) + ev * V(.9, .8, 1.0) * h * 1.7 + V(0, 0, 1.4 * h - 4 * h * h), .020 * (h > 0) * max(0, 1 - h / .5))
        # l'ingénieur boit son café, puis voit l'écran
        r = SS(t, paf + .15, paf + .38)
        Rb = rot(0, 0, 180 - 20 - 26 * r)
        pb = V(1.34, -.30, .36 * K + .02)
        bo_ = SS(t, .35, .7) * (1 - SS(t, 1.15, 1.45))
        mm = MIX(V(-.10, .24, .20), V(-.045, .215, .385), bo_)
        b.pose(pb, Rb, K, (mm, V(.19, .12, .04), *MAIN_BAS[2:]), bouche=.1 + .5 * r, yeux=.95 - .5 * bo_ + .45 * r, regard=(.8 * r, .1), sourcil=.1 + .9 * r, tete=(-6 * bo_, 0, 0))
        ta.matrix_world = mat4(np.array(b.racine.matrix_world @ Vector(mm)) + V(-.02, -.10, -.06), rot(0, 0, 0))
        ca.pose(mat4(np.array(Mq @ Vector((-.35, .6, q.haut))), rot(0, 0, 180 - 10), .58), regard=(-.8 + .9 * r, -.2), t=t)
        z = SS(t, paf - .1, paf + .55)
        c.pose(MIX(V(-.25, -5.6, 2.15), V(.25, -4.7, 2.15), z), MIX(V(-.12, 1, 1.85), V(.42, 1, 1.70), z), 30, tremble=.15 + 1.2 * math.exp(-7 * h) * (e > 0), t=t)
        return dict(ecran=(.72, -.1, 1.7), nuit=(0, 6, 5))
    return image


# ------------------------------------------------------------------ 12, 13, 14 : les parachutes, la Lune, le retour
def sac_para(k=1.0):
    m = Mat("sac_p")
    p = m.n("SeparateXYZ", pos(m, 1, True), sortie=None).outputs
    f = m.plage(m.math("SINE", m.math("MULTIPLY", m.math("ARCTAN2", p[1], p[0]), 7.0)), -.1, .1)
    co = m.melange(f, (1.0, .12, .03), (.95, .94, .90))
    br = m.attr("brule")
    co = m.melange(m.math("MULTIPLY", br, m.plage(m.bruit(pos(m, 1, True), 9, 5, .65), .35, .55)), co, (.012, .010, .010))
    m.fin(m.principe(co, .75, normale=relief_(m, m.bruit(pos(m, 1, True), 14, 4), .25, .02), emission=co, force=.10))
    o = sphere((0, 0, 0), .19, m.m, s=40)
    q = lit_co(o)
    an = np.arctan2(q[:, 1], q[:, 0])
    bouge(o, q * np.stack([1 + .05 * np.cos(an * 14), 1 + .05 * np.cos(an * 14), 1.12 + 0 * an], 1))
    o.data.attributes.new("brule", "FLOAT", "POINT")
    s = uni("sangle", (.05, .22, .45), .6)
    return o, [rond(.198, .014, s, n=40, cotes=8)]


def espace_f(expo=.5):
    rendu(expo)
    Cosmos(haut=(.012, .02, .11), bas=(.03, .09, .30), voile=(.18, .07, .40), force=.42)
    soleil((.55, .62, -.50), 4.2, (1, .94, .84), .02)
    soleil((-.8, .2, .1), 1.6, (.40, .60, 1.0), .3)


def toile(d, zoom=.95, brule=1.72):
    """La capsule en orbite ; son nez en écorché : trois parachutes pliés… et s'ils avaient grillé ?"""
    espace_f(.5)
    g = Globe(9, nl=200)
    g.pose((0, 7, -12.2), 20, -40, 10)
    C = Capsule(True, True)
    K = 1.7
    SA = [sac_para() for _ in range(3)]
    A = [(-90, .0), (28, .0), (152, .0)]
    ca = Canard("c_to")
    F = Fumee(70, (.16, .15, .17), .75, .15, 2.2, g=3)
    def crep(g_):
        L = []
        for j, (A_, B_, C_) in enumerate((((-.50, -.10, 1.10), (-.06, -.56, 1.22), (.48, -.12, 1.16)), ((-.40, -.30, 1.34), (.06, -.50, 1.08), (.36, -.34, 1.36)))):
            L.append((np.concatenate([eclair_(A_, B_, g_ + j, a=.45), eclair_(B_, C_, g_ + j + 5, a=.45)[1:]]), .010))
            L += [(q, .006) for q, _ in branches(L[-1][0], 3, .16, .01, g_ + j, (0, -.3, .5))]
        return L
    S = Foudre(crep, 3, halo=5, force=12, g=4)
    lf = lampe((0, -1.6, 2.6), 1, (.6, .68, 1), .3)
    panneau((-2.5, -4, 4.5), (0, 0, 2), 1.6, 130, (1, .92, .82))
    c = Camera(32)

    def image(t):
        R = rot(0, 9 + 2 * math.sin(t * 1.3), 6 * math.sin(t * .9))
        M = mat4((0, 0, 0), R, K)
        C.pose(M)
        k = coups(t, brule - .30, brule + .02)
        bq = SS(t, brule - .05, brule + .25)
        for i, ((o, L), (a, _)) in enumerate(zip(SA, A)):
            a = math.radians(a)
            s = 1 + .03 * math.sin(t * 5 + i * 2)
            m_ = M @ Matrix.Translation((.285 * math.cos(a), .285 * math.sin(a), 1.20)) @ rot(0, 0, math.degrees(a) * .7).to_4x4() @ Matrix.Diagonal((s, s, s, 1))
            o.matrix_world = m_
            bouge(o, brule=np.full(len(o.data.vertices), bq * (1 if i == 0 else .75)))
            for q in L:
                q.matrix_world = m_ @ rot(90, 0, 40).to_4x4()
        ca.pose(M @ Matrix.Translation((.0, .0, 1.56)) @ rot(0, 0, 180).to_4x4() @ Matrix.Diagonal((.30, .30, .30, 1)), regard=(.1 * math.sin(t * 3), -.9 * SS(t, zoom, zoom + .3)), herisse=bq, t=t)
        S.pose(t, k, M)
        lf.data.energy = 160 * k
        q = np.array(M @ Vector((0, -.35, 1.30)))
        F.jet(q, (.10, -.05, .62), t, .9, .05, .22, .9 * bq, .30, debut=brule)
        z = SS(t, zoom - .25, zoom + .45)
        c.pose(MIX(V(.9, -8.0, 1.2), V(.35, -3.05, 3.05), z) + V(0, .25, 0) * t, MIX(V(.05, 0, .55), V(.38, 0, 2.18), z), 32, tremble=.06, t=t)
        return dict(para=tuple(np.array(M @ Vector((0, -.5, 1.2)))), nez=tuple(np.array(M @ Vector((0, 0, 2.0)))))
    return image


def lune_(d):
    espace_f(.5)
    L = Lune(5.2)
    L.o.location = (3.4, 17, 9.6)
    g = Globe(3.0, nl=140)
    panneau((-4, -6, 3.5), (-.4, 0, 0), 2.5, 420, (1, .93, .84)).visible_glossy = False
    C = Capsule(False, True)
    fl = Flamme(30, 50, 2.2)
    for o in fl.L:
        o.data.materials[0] = o.data.materials[0]
    ca = Canard("c_lu")
    from ascenseur import satellite
    c = Camera(30)

    def image(t):
        u = t / d
        g.pose((-5.2, 20, -7.5), 10, -60, 20 + 4 * t)
        R = rot(-14, 36, 0)
        p = V(-.55 + .45 * u, .2 + 1.2 * u * u, .35 + .6 * u)
        M = mat4(p, R @ rot(0, 0, 20 + 14 * t), 1.0)
        C.pose(M)
        fl.pose(mat4(p, R) @ Matrix.Translation((0, 0, -3.15)), 2.6 + .2 * math.sin(t * 40), t, .62, .9)
        L.o.rotation_euler = (.3, .1, .4 + .04 * t)
        q = p + V(1.15, -1.3, -1.35) + .10 * np.array([math.sin(t * 2), 0, math.cos(t * 2.3)])
        ca.pose(mat4(q, rot(20 * math.sin(t * 1.5), 30 + 40 * t, 180 - 30), .8), regard=(.2, .9), t=t)
        c.pose((.2, -7.2 + .5 * u, -.2), (.25, 2, 1.35), 29, tremble=.08, t=t)
        return dict(lune=(3.4, 12, 10))
    return image


def ouvrent(d, ouvre=.84):
    """Le retour : les trois parachutes claquent, s'ouvrent, et la capsule se balance au-dessus du Pacifique."""
    from arret import mat_flots, nappe
    from jupiter import Parachute
    rendu(.45)
    ciel(sol=(-.5, .5, .6), zenith=(.02, .20, .66), horizon=(.50, .78, 1.0), bas=(.05, .35, .60), nuages=.35, ech=.8, force=1.15)
    soleil((.45, .60, -.60), 4.4, (1, .94, .83), .02)
    soleil((-.6, -.5, .2), 1.2, (.55, .75, 1), .4)
    o = nappe(160, 160, mat_flots(echm=.35, lueur=.3))
    X, Y = np.meshgrid(np.linspace(-90, 90, 160), np.linspace(-20, 190, 160))
    bouge(o, np.stack([X, Y, 0 * X - 16], -1).reshape(-1, 3), ecume=np.full(X.size, .05), clair=np.full(X.size, .35), prof=np.stack([X, Y, 0 * X], -1).reshape(-1, 3))
    N = Nuages([(-13, 34, -5, 4), (12, 40, -4, 5), (-5, 60, -4, 7), (22, 70, -3, 8), (-28, 70, -3, 8)], g=6, clair=(1, .99, .97), ombre=(.60, .74, .92), em=.15)
    C = Capsule(chaud=True)
    PA = [Parachute(2.05, n=12) for _ in range(3)]
    ca = Canard("c_ou", .55)
    F = Fumee(40, (1, 1, 1), .5, .4, 1.5, g=3)
    c = Camera(30)
    D_ = [(-1.75, .25, 5.4), (1.75, .1, 5.5), (0, 1.3, 6.1)]

    def image(t):
        e = t - ouvre
        ch = -2.2 * min(0, e) if e < 0 else -.55 * (1 - math.exp(-3 * e)) + .25 * math.exp(-5 * e) * math.sin(e * 14)
        sw = 9 * math.sin(t * 3.0) * (1 - .4 * SS(t, ouvre, d))
        p = V(.25 * math.sin(t * 2.4), 0, ch * .55)
        M = mat4(p, rot(4, sw * .7, 8), 1.2)
        C.pose(M)
        h = np.array(M @ Vector((0, 0, 1.5)))
        for i, (P_, q) in enumerate(zip(PA, D_)):
            o = .06 + .05 * math.sin(t * 20 + i) + .92 * BACK(LI(t, ouvre - .08 + .09 * i, ouvre + .26 + .09 * i)) * (1 + .05 * math.sin(t * 9 + i))
            f = MIX(.30, 1.0, min(1, o))
            r = MIX(V(q[0] * .35, q[1], 4.2), V(*q), min(1, o))
            P_.pose(p + r + V(.12 * math.sin(t * 2 + i), 0, 0), h, min(1.06, o), rot(0, q[0] * 9 * f + sw * .3, 0), t)
        a = np.array(M @ Vector((0, -.95, .22)))
        ca.pend(a + V(0, -.25, 0), 1.05, 180 + 25 * math.sin(t * 2), -sw * 1.3, 4 * math.sin(t * 4), regard=(0, .9 * (1 - SS(t, 1.45, 1.6))), herisse=.5 * (e < 0), t=t)
        u = t / d
        c.pose((1.6 - 1.4 * u, -11.6 - .9 * SS(t, ouvre - .2, ouvre + .4), .1), (0, 0, 2.9 + .35 * u), 30, tremble=.5 * (1 - SS(t, ouvre, ouvre + .4)) + .1, t=t)
        N.pose((.6 * t, 0, .5 * t))
        return dict(para=(0, 0, 7.6), capsule=tuple(p + V(0, 0, .5)))
    return image


SCENES = dict(frappe=frappe, dedans=dedans, depart=depart, trente=trente, piles=piles, alarmes=alarmes, second=second, haut=haut_, arret=arret, houston=houston, reconnait=reconnait, essai=essai,
              bouton=bouton, chef=chef, quoi=quoi, clic=clic, sauves=sauves, toile=toile, secret=secret, lune=lune_, ouvrent=ouvrent, orage=orage, declenche=declenche)
