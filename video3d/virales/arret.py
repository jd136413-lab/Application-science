"""Et si la Terre s'arrêtait de tourner d'un coup ? Toi, tu continues, sur ton canapé. Jouets, pas à l'échelle ; l'est est toujours à droite."""
from decor import *
import terre as T

JAUNE, ROUGE = (1.0, .60, .015), (.86, .025, .05)


# ------------------------------------------------------------------ outils du film
def toi(nom="toi", habit=JAUNE):
    b = Bonhomme(nom, habit, "aventurier", cheveux=(.10, .04, .015))
    for q in ("lunettes", "verreg", "verred"):
        b.L[q].hide_render = True
    return b


def lit_co(o):
    co = np.zeros(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def mat4(p=(0, 0, 0), R=None, k=1.0):
    return Matrix.Translation(Vector([float(x) for x in p])) @ (R or rot()).to_4x4() @ Matrix.Diagonal((k, k, k, 1))


def famille(nom, L):
    e = lier(bpy.data.objects.new(nom, None))
    for o in L:
        o.parent = e
    return e


def velours(coul=ROUGE):
    m = Mat("velours")
    p = pos(m, 1, True)
    b = m.bruit(p, 9, 4, .6)
    f = m.n("LayerWeight", .5, sortie=1)
    c = m.melange(m.plage(b, .35, .65), tuple(x * .72 for x in coul), coul)
    c = m.melange(m.math("MULTIPLY", m.math("POWER", f, 2.5), .55), c, tuple(min(1, x * .6 + .35) for x in coul))
    return m.fin(m.principe(c, .85, normale=relief_(m, m.bruit(p, 60, 3), .15, .01), spec=.2))


def canape(coul=ROUGE):
    """Canapé aux mesures du bonhomme : son origine est le bassin de celui qui est assis dessus, face à +y. Dessous à z = −,36."""
    v = velours(coul)
    bo = bois("pied_c", (.45, .22, .08), (.25, .10, .03), 4)
    L = [boite((0, .02, -.245), (1.16, .50, .13), v, biseau=.03), boite((0, -.25, .03), (1.16, .15, .60), v, biseau=.06)]
    for s in (-1, 1):
        L += [boite((s * .262, .035, -.145), (.505, .46, .115), v, biseau=.045), boite((s * .262, -.165, .10), (.49, .13, .36), v, biseau=.055), boite((s * .615, .01, -.10), (.15, .54, .37), v, biseau=.065)]
        for y in (-.24, .22):
            L.append(revolution([(0, -.36), (.022, -.36), (.035, -.30), (0, -.30)], bo, cotes=14))
            L[-1].location = (s * .54, y, 0)
    a = boite((0, 0, 0), (.25, .09, .25), uni("coussin", (.02, .55, .62), .8), biseau=.042)
    a.location, a.rotation_euler = (.43, -.06, .04), (.25, .12, .25)
    L.append(a)
    return famille("canape", L)


ASSIS = ((-.19, .17, .01), (.19, .17, .01), (-.09, .30, -.16), (.09, .30, -.16))
PANIQUE = ((-.34, .08, .44), (.34, .08, .44), (-.17, .22, -.18), (.19, .16, -.24))


def brut(o):
    """Sommets (dans le repère de l'objet posé) et coins de faces d'un maillage."""
    me = o.data
    co = lit_co(o)
    M = np.array(o.matrix_basis)
    co = co @ M[:3, :3].T + M[:3, 3]
    nl, nf = len(me.loops), len(me.polygons)
    vi, ls, mi = np.zeros(nl, np.int32), np.zeros(nf, np.int32), np.zeros(nf, np.int32)
    me.loops.foreach_get("vertex_index", vi)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("material_index", mi)
    return co, vi, ls, mi


def maille_libre(nom, co, vi, ls, mi, mats, lisse=True, attrs=()):
    me = bpy.data.meshes.new(nom)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    me.loops.add(len(vi))
    me.loops.foreach_set("vertex_index", vi)
    me.polygons.add(len(ls))
    me.polygons.foreach_set("loop_start", ls)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mi)
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.full(len(ls), bool(lisse)))
    for a in attrs:
        me.attributes.new(a, "FLOAT", "POINT")
    return lier(bpy.data.objects.new(nom, me))


def fusion(L, nom="fusion", lisse=True):
    """Un seul maillage avec plusieurs objets (biseaux appliqués) ; les originaux sont retirés."""
    C, VI, LS, MI, mats = [], [], [], [], []
    nv = nl = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in L:
        if o.modifiers:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            o.modifiers.clear()
            o.data = me
        co, vi, ls, mi = brut(o)
        k = []
        for m in o.data.materials:
            if m not in mats:
                mats.append(m)
            k.append(mats.index(m))
        C.append(co), VI.append(vi + nv), LS.append(ls + nl), MI.append(np.array(k)[mi])
        nv, nl = nv + len(co), nl + len(vi)
        bpy.data.objects.remove(o)
    return maille_libre(nom, np.concatenate(C), np.concatenate(VI).astype(np.int32), np.concatenate(LS).astype(np.int32), np.concatenate(MI).astype(np.int32), mats, lisse)


class Copies:
    """n copies d'un modèle dans un seul maillage : place, axe et angle de rotation, taille, libres à chaque image."""

    def __init__(self, modele, n, nom="copies", lisse=False, g=1):
        modele.location, modele.hide_render = (0, 0, 0), False
        bpy.context.view_layer.update()
        co, vi, ls, mi = brut(modele)
        self.n, self.B = n, co
        k = np.arange(n)
        self.o = maille_libre(nom, np.tile(co, (n, 1)), (vi[None] + len(co) * k[:, None]).ravel().astype(np.int32), (ls[None] + len(vi) * k[:, None]).ravel().astype(np.int32), np.tile(mi, n).astype(np.int32), list(modele.data.materials), lisse, attrs=("id",))
        bouge(self.o, id=np.repeat(np.random.default_rng(g).random(n), len(co)))
        bpy.data.objects.remove(modele)

    def pose(self, P, axe=None, angle=0.0, ech=1.0):
        q = self.B[None]
        if axe is not None:
            a = np.broadcast_to(np.asarray(angle, float), (self.n,))[:, None, None]
            x = np.asarray(axe, float)[:, None]
            b = np.broadcast_to(q, (self.n, *self.B.shape))
            q = b * np.cos(a) + np.cross(np.broadcast_to(x, b.shape), b) * np.sin(a) + x * (b * x).sum(-1, keepdims=True) * (1 - np.cos(a))
        e = np.asarray(ech, float)
        e = np.broadcast_to(e.reshape(-1, 1, 1) if e.ndim < 2 else e[:, None], (self.n, 1, e.shape[-1] if e.ndim == 2 else 1))
        bouge(self.o, (q * e + np.asarray(P, float)[:, None]).reshape(-1, 3))


class Tour:
    """La tour Eiffel, 1 de haut, pieds en z = 0, qui peut plier vers +x."""

    def __init__(self, coul=(.36, .17, .07)):
        from lituya_fjord import tour_eiffel
        m = metal("fer_tour", coul, .42, 0, .25)
        e = tour_eiffel(m)
        L = list(e.children)
        for o in L:
            o.parent = None
        L += [boite((0, 0, 57), (78, 78, 7), m), boite((0, 0, 115), (40, 40, 6), m), boite((0, 0, 276), (11, 11, 8), m)]
        for c, d in (((0, -1), 0), ((0, 1), 0), ((-1, 0), 1), ((1, 0), 1)):                    # les arches du bas
            a = np.linspace(0, np.pi, 15)
            y = 50 * np.sin(a)
            w = (62 * np.exp(-y / 92) + 1.5) * .96
            q = np.stack([36 * np.cos(a), c[1] * w, y], 1) if not d else np.stack([c[0] * w, 36 * np.cos(a), y], 1)
            L.append(tube(q, 2.2, m, cotes=6))
        self.o = fusion(L, "tour_eiffel", lisse=False)
        self.B = lit_co(self.o) / 330.0

    def pose(self, M, pli=0.0):
        z = self.B[:, 2]
        h = np.linspace(0, 1.02, 80)
        a = pli * h ** 1.6
        cx, cz = np.concatenate([[0], np.cumsum(np.sin(a[:-1]) * np.diff(h))]), np.concatenate([[0], np.cumsum(np.cos(a[:-1]) * np.diff(h))])
        A, X, Z = np.interp(z, h, a), np.interp(z, h, cx), np.interp(z, h, cz)
        x = self.B[:, 0]
        bouge(self.o, np.stack([X + x * np.cos(A), self.B[:, 1], Z - x * np.sin(A)], 1))
        self.o.matrix_world = M
        p = M @ Vector((float(cx[-1]), 0, float(cz[-1])))
        return np.array(p), float(a[-1])


def immeuble_cell(w=.8, h=.62, p=.8, mur=(.82, .70, .52)):
    """Une case d'immeuble : mur, fenêtre, volets, balcon (face avant vers −y)."""
    me, vi, vo, fe = uni("pierre", mur, .8), uni("carreau", (.02, .07, .12), .06, .3, Coat_Weight=1), uni("volet", (.90, .90, .88), .6), uni("grille_b", (.02, .025, .03), .4, .5)
    L = [boite((0, 0, 0), (w, p, h), me)]
    for s in (-1, 1):
        L += [boite((s * .17 * w / .8, -p / 2 - .008, .02), (.07, .03, h * .66), vo)]
    L += [boite((0, -p / 2 - .004, .02), (.24, .03, h * .64), vi), boite((0, -p / 2 - .02, .02), (.018, .03, h * .64), vo), boite((0, -p / 2 - .07, -h * .34), (.52, .14, .03), vo), boite((0, -p / 2 - .135, -h * .25), (.52, .012, .10), fe), boite((0, -p / 2 - .03, -h / 2 + .02), (w, .07, .035), vo)]
    return fusion(L, "cell", lisse=False)


def espace_bleu(expo=.5, **k):
    rendu(expo)
    c = Cosmos(**{**dict(haut=(.014, .035, .20), bas=(.06, .18, .52), voile=(.24, .08, .46), force=.5), **k})
    soleil((.50, .60, -.60), 4.3, (1, .95, .86), .02)
    soleil((-.8, .35, .15), 1.1, (.45, .65, 1.0), .3)
    return c


def sur(a, r, y=0.0):
    """Point et rotation à la surface d'une boule de rayon r centrée en (0, 0, −r), à l'angle a (rad, vers la droite) du sommet."""
    rr = math.sqrt(max(.01, r * r - y * y))
    return V(rr * math.sin(a), y, rr * math.cos(a) - r), rot(0, math.degrees(a), 0)


# ------------------------------------------------------------------ 1 : elle s'arrête, pas toi
def planete(t, g, r, arret_, w, lat=48, lon=2):
    """Terre dont le sommet est Paris ; tourne vers la droite jusqu'à arret_, puis plus du tout. Les nuages, eux, continuent."""
    ax = Vector((0, math.cos(math.radians(lat)), math.sin(math.radians(lat))))
    a = w * min(0, t - arret_)
    g.pose((0, 0, -r), lat, lon, 0, R=Matrix.Rotation(a, 3, ax))
    if hasattr(g, "nu"):
        g.nu.matrix_local = Matrix.Rotation(w * .75 * max(0, t - arret_), 4, "Z")
    return a


def stop(d, arret_=.50, non=2.15):
    espace_bleu(.5)
    r = 5.2
    g = Globe(r, nl=240)
    w = .80
    b, ca = toi(), canape()
    K = 2.25
    tr = Tour()
    from larme import voiture
    v1 = voiture((.02, .42, .80))
    rg = np.random.default_rng(7)
    n = 46
    an, yy = rg.uniform(-1.5, 1.2, n), rg.uniform(-2.6, 2.4, n)
    ok = ~((np.abs(an + .12) < .20) & (yy < .2)) & ~((np.abs(an - .30) < .17) & (np.abs(yy - .9) < .7)) & ~((np.abs(an + .40) < .17) & (np.abs(yy + .2) < .6))
    an, yy = an[ok], yy[ok]
    n = len(an)
    ar = Copies(T.arbre(), n, "arbres", True)
    ta = rg.uniform(.75, 1.25, n)
    m = 9
    ma = Copies(T.maison(), m, "maisons", False)
    am, ym, sm = np.array([-.62, .02, .62, .78, -.85, .50, -.30, .95, -1.1]), np.array([.9, 1.7, .3, 1.5, -.6, -1.5, 1.9, -.4, 1.2]), np.array([1.9, 1.7, 2.0, 1.8, 1.9, 1.5, 1.6, 1.8, 1.8])
    F = Fumee(120, (.80, .74, .66), .55, .35, 1.2, g=4)
    E = Eclats(140, uni("eclats_s", (.62, .42, .26), .8), forme="bloc", g=6)
    ev, ek = rg.normal(0, 1, (140, 3)), rg.random((140, 2))
    Fi = __import__("avion").Filantes(70, boite_=(20, 9, 9), em=1.5)
    c = Camera(30)
    mc = lambda a_, y_, h=0.0: sur(a_, r, y_)

    def vol(a0, y0, e, v, mont, tours, k=1.0, h=0.0):
        """Posé sur la boule puis, l'arrêt passé, tout droit vers la droite."""
        p, R = sur(a0, r, y0)
        p = p + np.array(R @ Vector((0, 0, h)))
        if e <= 0:
            return p, R
        q = p + V(v * e, 0, mont * e - .18 * e * e)
        return q, rot(0, tours * e, 0) @ R

    def image(t):
        a = planete(t, g, r, arret_, w)
        e = t - arret_
        # la tour, bien ancrée, plie et tremble
        p, R = sur(a + .30, r, .9)
        pli = 0 if e < 0 else 1.15 * OUT(min(1, e / .28)) * (.72 + .28 * math.exp(-1.6 * e) * math.cos(e * 13))
        tr.pose(mat4(p, R, 3.5), pli)
        V0 = w * r
        # toi et le canapé
        k = max(0, e)
        gl = 1 - .45 * SS(k, .25, 1.0)
        av = V0 * (k if k < .25 else .25 + (k - .25) * .62)                      # ralenti dès qu'il est en l'air
        p, R = sur(a - .12, r, -1.45)
        h = np.array(R @ Vector((0, 0, .36 * K)))
        sec = math.sin(t * 40) * .01 * (e < 0)
        if e < 0:
            pc = pb = p + h + V(0, 0, sec)
            Rc = Rb = R @ rot(0, 0, 180)
            b.pose(pb, Rb @ rot(0, -7, 0), K, mele(ASSIS, ((-.30, .10, .10), (.30, .10, .10), (-.09, .30, -.16), (.09, .30, -.16)), .5), bouche=.45, yeux=1.15, regard=(.6, 0), sourcil=.3)
        else:
            pc = p + h + V(av, 0, .95 * k + .10 * k * k)
            Rc = rot(0, 24 * k + 10 * math.sin(k * 2), 10 * k) @ R @ rot(0, 0, 180)
            pb = p + h + V(av * 1.04 + .25 * SS(k, .1, .8), -.28 * SS(k, .1, .9), 1.55 * k + .50 * SS(k, .0, .5) - .10 * k * k)
            u = SS(k, .02, .35)
            b.pose(pb, rot(-8 * u, 20 * u * math.sin(k * 2.4 + .6), 180 - 10 * u) , K, agite(mele(ASSIS, PANIQUE, u), t, 2.6, .07 * u), bouche=.45 + .55 * u, yeux=1.15 + .3 * u, regard=(.5 * (1 - SS(t, non - .3, non)), -.1), sourcil=.3 + .7 * u, tete=(-4, 0, 8 * math.sin(k * 3)))
        ca.matrix_world = mat4(pc, Rc, K)
        q, Q = vol(a - .40, -.2, k, V0 * .80, 1.5, 55)
        v1.matrix_world = mat4(q, Q @ rot(0, 0, 180), .40)
        # arbres et maisons arrachés
        P, X, A = np.zeros((n, 3)), np.tile([0, 1.0, 0], (n, 1)), np.zeros(n)
        for i in range(n):
            f = k - .03 - .12 * (i % 5) / 5
            q, _ = vol(a + an[i], yy[i], max(0, f), V0 * (.55 + .5 * (i * .37 % 1)), 1.2 + 1.2 * (i * .61 % 1), 0)
            P[i], A[i] = q, (a + an[i]) + (2.2 * max(0, f) * (.5 + (i * .23 % 1)))
        ar.pose(P, X, A, ta)
        P, X, A = np.zeros((m, 3)), np.tile([0, 1.0, 0], (m, 1)), np.zeros(m)
        for i in range(m):
            f = max(0, k - .05)
            P[i], A[i] = vol(a + am[i], ym[i], f, V0 * (.5 + .05 * i), 1.0 + .2 * (i % 3), 0)[0], a + am[i] + 1.3 * f
        ma.pose(P, X, A, sm)
        pe = np.stack([np.sin(a + ek[:, 0] * 2.2 - 1.3) * r, ev[:, 1] * 1.2 - .6, np.cos(a + ek[:, 0] * 2.2 - 1.3) * r - r], 1)
        E.pose(pe + np.stack([V0 * (.3 + .9 * ek[:, 1]) * k, .5 * ev[:, 1] * k, (.6 + 1.2 * np.abs(ev[:, 2])) * k - .25 * k * k], 1), ek[:, 0] * 20 * k, (.05 + .14 * ek[:, 1] ** 2) * (e > 0))
        F.eclate((.3, -.4, .1), e, 3.6, .25, .85, .85, 1.7, .25, .30)
        Fi.pose(t, -22, c=(0, 1, 1), op=.45 * (1 - SS(t, arret_, arret_ + .1)) + .30 * SS(t, .9, 1.4), l=2.2, vide=2.2)
        # caméra : plan large, secousse à l'arrêt, puis elle suit son visage
        s = SS(t, arret_ + .12, 1.35)
        z = SS(t, non - .35, non + .15)
        x0 = -1.55 + 1.35 * LI(t, 0, .5)
        A0, C0 = V(x0 - .4, -8.7, 1.7), V(x0, 0, .70)
        A1, C1 = pb + V(-1.9, -8.8, .9), pb + V(-.55, 0, -.75)
        A2, C2 = pb + V(-.45, -4.5, .55), pb + V(-.05, 0, .60)
        c.pose(MIX(MIX(A0, A1, s), A2, z), MIX(MIX(C0, C1, s), C2, z), focale=30, roulis=.10 * math.exp(-5 * k) * math.sin(k * 30) * (e > 0), tremble=(2.2 * math.exp(-4 * k) if e > 0 else .25), t=t)
        return dict(toi=tuple(pb + V(0, 0, 1.4)), tour=(1.5, .9, 3))
    return image


# ------------------------------------------------------------------ 2 : Paris, 1 100 km/h, et tu ne sens rien
class Immeubles:
    """Rangée d'immeubles en cases : chaque case peut s'envoler. L = (x, y, nombre de cases en large, étages, profondeurs)."""

    def __init__(self, L, g=3, w=.8, h=.62):
        r = np.random.default_rng(g)
        P, To, self.w, self.h = [], [], w, h
        for x, y, n, e, q in L:
            for i in range(n):
                for k in range(q):
                    P += [(x + (i - (n - 1) / 2) * w, y + k * w, (j + .5) * h) for j in range(e)]
                    To.append((x + (i - (n - 1) / 2) * w, y + k * w, e * h))
        self.P, self.T = np.array(P), np.array(To)
        self.n, self.nt = len(P), len(To)
        self.c = Copies(immeuble_cell(w * .995, h * .995, w * .995), self.n, "cases")
        zi = peinture("zinc", (.20, .25, .32), .35)
        to = maillage("toit_z", [(-w / 2, -w / 2, 0), (w / 2, -w / 2, 0), (w / 2, w / 2, 0), (-w / 2, w / 2, 0), (-w / 2, -w * .30, h * .72), (w / 2, -w * .30, h * .72), (w / 2, w / 2, h * .78), (-w / 2, w / 2, h * .78)], [(0, 1, 5, 4), (4, 5, 6, 7), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5), (3, 2, 1, 0)], zi, lisse=False)
        b = uni("lucarne", (.92, .90, .86), .6)
        mo = [to, boite((0, -w * .44, h * .30), (w * .36, .16, h * .5), b, biseau=.01), boite((0, -w * .44 - .085, h * .30), (w * .22, .02, h * .36), uni("carreau", (.02, .07, .12), .06, .3)), boite((w * .30, w * .10, h * .95), (w * .22, w * .30, h * .5), uni("cheminee", (.55, .22, .12), .8))]
        for s in (-1, 1):
            mo.append(revolution([(0, 0), (.035, 0), (.03, .12), (0, .12)], uni("pot_c", (.75, .30, .14), .7), cotes=10))
            mo[-1].location = (w * .30 + s * .05, w * .10, h * 1.2)
        self.t = Copies(fusion(mo, "toit", lisse=False), self.nt, "toits")
        self.ax, self.at = r.normal(0, 1, (self.n, 3)), r.normal(0, 1, (self.nt, 3))
        self.ax /= np.linalg.norm(self.ax, axis=1)[:, None]
        self.at /= np.linalg.norm(self.at, axis=1)[:, None]
        self.v, self.vt = r.random((self.n, 4)), r.random((self.nt, 4))

    def pose(self, age=None, aget=None, force=1.0):
        """age : secondes depuis que le souffle a touché chaque case (négatif : debout)."""
        for c, P, a, ax, v in ((self.c, self.P, age, self.ax, self.v), (self.t, self.T, aget, self.at, self.vt)):
            if a is None:
                c.pose(P)
                continue
            f = np.maximum(a, 0)
            q = P + np.stack([(5 + 9 * v[:, 0]) * f + 9 * f ** 2, (v[:, 1] - .62) * 3.2 * f, (1.2 + 5.5 * v[:, 2] * (.35 + P[:, 2] * .22)) * f - 2.2 * f ** 2], 1) * np.array([force, force, 1])
            q[:, 2] = np.maximum(q[:, 2], np.minimum(P[:, 2], .25))
            c.pose(q, ax, (2 + 9 * v[:, 3]) * f)


def ville_ciel(expo=.40, soir=False):
    rendu(expo)
    if soir:
        ciel(sol=(.55, .8, .18), zenith=(.07, .16, .52), horizon=(1.0, .52, .24), bas=(.45, .30, .26), nuages=.35, ech=.8, force=1.05, halo=1.0, teinte_nuage=(1, .80, .62))
        soleil((-.55, .55, -.50), 4.6, (1, .80, .58), .03)
        soleil((.6, .1, -.3), 1.0, (.50, .62, 1.0), .4)
    else:
        ciel(sol=(-.5, -.5, .6), zenith=(.03, .22, .68), horizon=(.45, .75, 1.0), bas=(.35, .38, .42), nuages=.3, ech=.8, force=1.15)
        soleil((.45, .55, -.62), 4.6, (1, .93, .80), .02)
        soleil((-.6, .4, -.1), .9, (.55, .72, 1), .4)


def tasse(k=1.0, coul=(.96, .96, .93)):
    m = uni("faience", coul, .2, Coat_Weight=.6)
    L = [revolution([(0, 0), (.05, 0), (.075, .03), (.085, .10), (.078, .10), (.068, .035), (0, .02)], m, cotes=36), revolution([(0, .082), (.078, .082)], uni("cafe", (.10, .035, .01), .1, Coat_Weight=1), cotes=30),
         tube([(.08, 0, .08), (.12, 0, .075), (.125, 0, .045), (.075, 0, .025)], .011, m, cotes=8), revolution([(0, -.012), (.10, -.004), (.125, .01), (.10, .002), (0, .0)], m, cotes=36)]
    return famille("tasse", L)


def paris(d):
    """Il boit son café, parfaitement calme, sur les toits ; derrière, le ciel entier défile."""
    ville_ciel(.42, True)
    from jupiter import mat_nuage, cumulus
    K = 2.3
    zi = peinture("zinc_t", (.30, .36, .44), .38)
    boite((0, 1.0, -.16), (9, 4.6, .32), zi)
    for i in range(13):
        boite((-4.2 + i * .7, 1.0, .02), (.045, 4.6, .05), zi)
    boite((0, -1.32, -.42), (9.2, .22, .60), uni("corniche", (.90, .82, .68), .7), biseau=.04)
    bri = uni("brique", (.62, .24, .13), .85)
    for x, y in ((-2.35, 1.7), (2.75, 2.3)):
        boite((x, y, .75), (.85, .6, 1.5), bri, biseau=.02)
        boite((x, y, 1.53), (.95, .7, .10), uni("dalle", (.72, .66, .58), .8), biseau=.02)
        for s in (-.24, 0, .24):
            o = revolution([(.07, 0), (.10, 0), (.085, .36), (.06, .36)], uni("pot_c", (.80, .33, .15), .7), cotes=16)
            o.location = (x + s, y, 1.58)
    r = np.random.default_rng(4)
    I = Immeubles([(-9 + 3.9 * i, 9 + 3.2 * (i % 2), 4, 3 + (i * 7) % 3, 1) for i in range(6)] + [(-15 + 5.2 * i, 17, 5, 4 + (i * 5) % 3, 1) for i in range(7)])
    for o in (I.c.o, I.t.o):
        o.location = (0, 0, -3.6)
    I.pose()
    tr = Tour()
    tr.pose(mat4((1.7, 15, -3.2), rot(0, 0, 20), 13.5))
    sol(uni("rue", (.34, .27, .30), .9), -3.7, 300)
    b, ca, ta = toi(), canape(), tasse()
    va_ = Fumee(36, (1, .97, .92), .32, .5, 2.0, g=5)
    mn = mat_nuage("nuee", (1, .86, .74), (.80, .42, .42), em=.22)
    M = [cumulus(mn, 40 + i) for i in range(3)]
    N = []
    for i in range(13):
        o = M[i] if i < 3 else lier(bpy.data.objects.new("nu", M[i % 3].data))
        y = r.uniform(26, 50)
        k = r.uniform(1.8, 3.6)
        o.scale, o.rotation_euler = (k * 1.5, k * 1.1, k * 1.25), (0, 0, 0)
        N.append((o, r.random(), y, r.uniform(7, 25)))
    Fi = __import__("avion").Filantes(80, boite_=(34, 16, 15), em=1.7, coul=(1, .93, .82), g=5)
    c = Camera(32)
    Z = .36 * K + .05

    def image(t):
        for o, u, y, z in N:                                                  # le ciel file vers la gauche
            o.location = (((u - t * .50) % 1 - .5) * 84, y, z)
        Fi.pose(t, -46, c=(0, 9, 5.0), op=.50, l=4.5, vide=0)
        R = rot(0, 0, 180 - 14)
        p = V(0, .1, Z)
        ca.matrix_world = mat4(p, R, K)
        g = SS(t, .35, .8) * (1 - SS(t, 1.5, 1.95))                            # il porte la tasse à la bouche
        m = MIX(V(.11, .27, .13), V(.045, .205, .335), g)
        res = .012 * math.sin(t * 2.4)
        b.pose(p + V(0, 0, res), R @ rot(-5, 0, 0), K, (V(-.42, .0, .30) + V(0, 0, .01 * math.sin(t * 3)), m, (-.05, .32, -.10), (.12, .31, -.12 + .02 * math.sin(t * 5))), bouche=.10 + .12 * (1 - g), yeux=1.0 - .62 * g, regard=(.15 * math.sin(t), .1), sourcil=.1, tete=(3 - 8 * g, 0, 4 * math.sin(t * 1.1)))
        q = np.array(R @ rot(-5, 0, 0) @ Vector(m)) * K + p + V(0, 0, res) + V(-.02, -.14, -.05)
        ta.matrix_world = mat4(q, rot(-18 * g, 0, -30), 1.9)
        va_.jet(q + V(0, 0, .24), (.02, 0, .55), t, 1.3, .03, .15, .75 * (1 - g), .25)
        u = t / d
        c.pose((-.9 + .9 * u, -7.6 + .9 * u, 2.3), (.12, 0, 1.75 - .05 * u), focale=32)
        return dict(toi=tuple(p + V(0, 0, 1.5)), tasse=tuple(q))
    return image


# ------------------------------------------------------------------ 3 : plus vite qu'un avion de ligne
def avion(d, passe=1.45):
    from pilote import Ligne, Mer
    from avion import Filantes
    rendu(.40, diffus=1)
    ciel(sol=(-.4, -.5, .6), zenith=(.02, .17, .60), horizon=(.42, .72, 1.0), bas=(.04, .26, .62), nuages=.4, ech=.9, force=1.2)
    soleil((.45, .60, -.60), 4.4, (1, .95, .87), .02)
    soleil((-.5, .5, .5), .9, (.6, .8, 1), .4)
    A = Ligne(False)
    N = Mer(26, 5, z=(-9, -2.5), y=(4, 34))
    b, ca = toi(), canape()
    K = 1.55
    Fi = Filantes(120, boite_=(30, 12, 12), em=1.7)
    F = Fumee(90, (.97, .98, 1.0), .5, .5, 1.6, g=2)
    c = Camera(33)

    def image(t):
        A.pose((-1.3, 1.5, -.55 + .05 * math.sin(t * 5)), rot(1.5 * math.sin(t * 3), 0, 180), .74)
        N.pose(-t, 34)
        u = (t - passe) / passe
        x = -1.7 + 3.0 * LI(t, 0, passe) ** 1.25 + 4.6 * max(0, t - passe) ** 1.5
        z = 1.15 + .12 * math.sin(t * 7) + .1 * max(0, t - passe)
        R = rot(0, 9 + 4 * math.sin(t * 6), 0)
        p = V(x, -1.7, z)
        ca.matrix_world = mat4(p, R @ rot(0, 0, 180 - 38), K)
        co = SS(t, .55, .95)                                                   # il fait coucou aux passagers
        vg = 1 - SS(t, .45, .8)
        sa = .09 * math.sin(t * 17)
        m = mele(PANIQUE, ((-.42, .02, .30), (.30 + sa, .06, .50), (-.09, .30, -.16), (.09, .30, -.16)), co)
        b.pose(p + V(0, 0, .03 * abs(math.sin(t * 9))), R @ rot(0, 0, 180 - 30), K, agite(m, t, 3, .05 * vg), bouche=.9 - .35 * co, yeux=1.35 - .25 * co, regard=(-.2, .1), sourcil=.9 - .7 * co, tete=(0, 0, -8 + 30 * co * (1 - SS(t, 1.5, 1.8))))
        F.jet((x - .8, -1.7, z - .1), (-9, 0, 0), t, .6, .10, .62, .8, .05)
        Fi.pose(t, -70, c=(0, 0, 0), op=.62, l=3.4, vide=1.4)
        pose_cam(c, t, (0, (6.2, -9.0, 2.5), (.75, 0, .15), 32), (passe, (6.2, -8.9, 2.1), (1.25, 0, .15), 32), (d, (5.8, -9.2, 1.7), (2.1, -.4, .35), 32), tremble=.55)
        return dict(toi=tuple(p + V(0, 0, 1.0)), avion=(2, 1.5, -1))
    return image


# ------------------------------------------------------------------ 4 : le souffle qui rase les villes
def souffle(d, t0=.50):
    """Une avenue de Paris ; un mur de vent et de poussière arrive de la gauche et emporte les immeubles case par case."""
    ville_ciel(.38)
    I = Immeubles([(-3.55, 2.2, 3, 6, 2), (-.98, 2.2, 3, 8, 2), (1.58, 2.2, 3, 5, 2), (4.1, 2.2, 3, 7, 2), (-6.1, 2.2, 3, 7, 2)] + [(-9 + 3.4 * i, 9.5, 4, 8 + (i * 5) % 4, 1) for i in range(7)])
    tr = Tour()
    gd = uni("bitume", (.16, .17, .20), .9)
    sol(uni("pave", (.36, .30, .25), .9), 0, 200)
    boite((0, -1.6, .005), (60, 3.0, .03), gd)
    for i in range(14):
        boite((-9 + i * 1.4, -1.6, .025), (.7, .07, .01), uni("bande_b", (.92, .92, .88), .7))
    boite((0, .55, .05), (60, 1.1, .10), uni("trottoir", (.68, .65, .60), .9), biseau=.01)
    from larme import voiture
    AU = [(voiture((.95, .62, .02)), -2.4, -1.05, .44), (voiture((.90, .92, .94)), .9, -2.1, .46), (voiture((.02, .45, .36)), 3.2, -1.1, .44)]
    ar = Copies(T.arbre(), 8, "arbres", True)
    ax = np.linspace(-5.2, 5.2, 8)
    la = fusion([tube([(0, 0, 0), (0, 0, 1.5)], .035, uni("fonte", (.03, .09, .07), .4, .5)), sphere((0, 0, 1.62), .13, uni("globe_l", (1, .95, .82), .2, emission=.8), s=18), revolution([(0, 0), (.10, 0), (.06, .18), (0, .18)], uni("fonte", (.03, .09, .07), .4, .5), cotes=14)], "lampe_r")
    la = Copies(la, 5, "reverberes", True)
    lx = np.array([-4.4, -2.0, .35, 2.7, 5.0])
    rg_, bo_ = uni("rotin", (.80, .06, .05), .5), uni("plateau", (.94, .92, .86), .3)
    te = [revolution([(0, .44), (.26, .44), (.26, .47), (0, .47)], bo_, cotes=28), tube([(0, 0, 0), (0, 0, .45)], .022, uni("fonte", (.03, .09, .07), .4, .5)), revolution([(0, 0), (.15, 0), (.13, .03), (0, .03)], uni("fonte", (.03, .09, .07), .4, .5), cotes=20)]
    for q in (-1, 1):
        te += [boite((q * .48, 0, .27), (.26, .26, .035), rg_, biseau=.01), boite((q * .60, 0, .46), (.03, .26, .36), rg_, biseau=.01)] + [tube([(q * .48 + u * .11, v * .11, 0), (q * .48 + u * .11, v * .11, .26)], .013, rg_, cotes=6) for u in (-1, 1) for v in (-1, 1)]
    te = Copies(fusion(te, "terrasse"), 4, "terrasses")
    tx, ty = np.array([-2.5, -.6, 1.25, 3.1]), np.array([-3.75, -4.1, -3.7, -4.2])
    b, ca = toi(), canape()
    r = np.random.default_rng(6)
    nf = 140
    fk, fv = r.random((nf, 4)), r.normal(0, 1, (nf, 3))
    Fp = Points("poussiere", nf, bouffee("poussiere", (.86, .70, .50), .62, .30, .9))
    E = Eclats(420, uni("gravats", (.66, .54, .40), .9), forme="bloc", g=6)
    ek, ev = r.random((420, 4)), r.normal(0, 1, (420, 3))
    Fi = __import__("avion").Filantes(90, boite_=(18, 7, 9), em=1.9, coul=(1, .94, .82), g=5)
    c = Camera(28)
    VX = 4.3                                                                   # vitesse du front à l'image
    front = lambda t: -6.3 + VX * max(0, t - t0) * (1 + .04 * max(0, t - t0))
    inv = lambda x: t0 + (-1 + math.sqrt(1 + 4 * .04 * max(0, x + 6.3) / VX)) / .08  # instant où le front atteint x
    Ti, Tt = np.array([inv(x + .25 * math.sin(z * 2.1)) for x, _, z in I.P]), np.array([inv(x - .1) for x, _, _ in I.T])
    Ti, Tt = Ti + .05 * I.v[:, 1] + .05 * np.clip(I.P[:, 1] - 2, 0, 9), Tt + .05 * np.clip(I.T[:, 1] - 2, 0, 9)
    Ti[(I.P[:, 2] < .7) & (I.v[:, 3] < .62)] = 99                                # il reste des pans de murs
    Ti[(I.P[:, 2] > .7) & (I.P[:, 2] < 1.2) & (I.v[:, 3] < .22)] = 99
    Ta, Tl, Tt_ = np.array([inv(x) for x in ax]), np.array([inv(x) for x in lx]), np.array([inv(x) for x in tx])

    def image(t):
        I.pose((t - Ti) * .85, (t - Tt) * .85, .80)
        x = front(t)
        tr.pose(mat4((1.0, 24, 0), rot(0, 0, 12), 17.5), 1.35 * SS(t, inv(.4), inv(.4) + .5) + .05 * math.sin(t * 22) * (t > inv(.4)))
        for o, x0, y0, k in AU:
            f = max(0, t - inv(x0 - .6))
            o.matrix_world = mat4((x0 + 5.5 * f + 7 * f * f, y0 - .5 * f, .02 + 3.2 * f - 2.0 * f * f + .1 * f), rot(-120 * f, 260 * f, 180 + 30 * f), k)
        fa = np.maximum(0, t - Ta)
        pen = .30 * SS(t, t0 - .4, t0 + .2) * (.7 + .3 * np.sin(t * 24 + ax))
        ar.pose(np.stack([ax + 6 * fa + 7 * fa ** 2, .35 + 0 * ax, .08 + 3.5 * fa], 1), np.tile([0, 1.0, 0], (8, 1)), pen + 6 * fa, 1.75)
        fl = np.maximum(0, t - Tl)
        la.pose(np.stack([lx + 5 * fl + 7 * fl ** 2, .1 + 0 * lx, .1 + 2.4 * fl], 1), np.tile([0, 1.0, 0], (5, 1)), .10 * SS(t, t0 - .3, t0 + .2) + 7 * fl, 1.0)
        fe = np.maximum(0, t - Tt_)
        te.pose(np.stack([tx + 5 * fe + 7 * fe ** 2, ty, .02 + 3.0 * fe - .8 * fe ** 2], 1), np.tile([.3, .9, .3], (4, 1)), 8 * fe, 1.15)
        # le mur de poussière : une paroi de bouffées qui roule derrière le front
        ag = fk[:, 0]
        px = x - .6 - 9.5 * ag ** 1.5 + .35 * np.sin(t * 7 + fk[:, 1] * 9)
        pz = .2 + 7.8 * fk[:, 2] ** 1.25 * (1 - .25 * np.exp(-ag * 6)) + .25 * np.sin(t * 9 + fk[:, 3] * 9)
        py = .6 + 4.4 * (fk[:, 1] - .42)
        ra = (.66 + .85 * fk[:, 3]) * (.75 + .9 * ag)
        ra = ra * np.where(np.arange(nf) % 2, 1 - SS(ag, .45, .8), 1)               # la moitié des bouffées disparaît : calcul plus léger
        Fp.pose(np.stack([px, py, pz], 1), ra, op=(.95 - .86 * SS(ag, .10, .75)) * (.45 + .55 * (pz < 5)) * (t > t0 - .25) * (1 - .55 * SS(t, 2.0, 2.7)))
        q = (ek[:, 0] + t * 1.6) % 1
        ex = x - 3.5 + 8.5 * q
        E.pose(np.stack([ex, -1.9 + 3.6 * ek[:, 1], .15 + 6.0 * ek[:, 2] ** 1.5 * (.4 + .6 * q)], 1), t * 14 + ek[:, 3] * 9, (.04 + .13 * ek[:, 3] ** 3) * (ex < x + 2.6) * (t > t0 - .2))
        Fi.pose(t, -40, c=(0, -1.6, 4), op=.62 * SS(t, .1, t0 + .1), l=2.6, vide=0)
        # le canapé passe devant, avec toi dessus
        f = t - t0 - .12
        K = 1.35
        p = V(-6.5 + 8.2 * max(0, f), -3.1, 2.3 + 1.1 * f + .25 * math.sin(f * 8))
        R = rot(0, 30 * math.sin(f * 4), 0)
        ca.matrix_world = mat4(p, R @ rot(0, 0, 180 - 20), K)
        b.pose(p, R @ rot(0, 0, 180 - 15), K, agite(PANIQUE, t, 3, .08), bouche=1, yeux=1.4, sourcil=1, regard=(.3, 0))
        u = t / d
        pose_cam(c, t, (0, (-.7, -8.6, 1.0), (0, 2, 3.0), 30), (t0 + .3, (-.3, -8.7, 1.1), (0, 2, 3.0), 30), (d, (.6, -9.4, 1.4), (.3, 2, 3.2), 30), tremble=.15 + 1.5 * SS(t, t0, t0 + .5))
        return dict(front=(min(2, x), 0, 3), ville=(0, 2, 3))
    return image


# ------------------------------------------------------------------ l'eau
def mat_flots(nom="flots", fonce=(.003, .09, .22), clair=(.02, .46, .55), rides=1.0, lueur=.25, op=None, echm=1.0):
    """Eau de jouet, franche et brillante. Attributs : « prof » (coordonnées qui suivent le courant), « ecume » 0..1, « clair » 0..1."""
    m = Mat(nom)
    q = m.attr("prof", True)
    b = m.bruit(m.n("Mapping", q, Scale=(.9 * echm, .22 * echm, .9 * echm)), 1.0, 3, .6, .6)
    f = m.bruit(m.n("Mapping", q, Scale=(2.6 * echm, 1.1 * echm, 2.6 * echm)), 1.0, 3, .62, .4)
    v = m.n("TexVoronoi", Vector=m.n("VectorMath", m.n("Mapping", q, Scale=(1.5 * echm, .8 * echm, 1.5 * echm)), m.n("TexNoise", Vector=q, Scale=.8 * echm, Detail=1.0, sortie=1), props={"operation": "ADD"}), Scale=1.0, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    ec = m.attr("ecume")
    k = m.plage(m.math("ADD", m.math("ADD", m.math("MULTIPLY", b, .6), m.math("MULTIPLY", f, .5)), ec), .98, 1.18)
    de = m.math("MULTIPLY", m.plage(v, .09, .0), m.plage(ec, .06, .35))
    k = m.math("MAXIMUM", k, m.math("MULTIPLY", de, .85), borne=True)
    c = m.melange(m.math("ADD", m.attr("clair"), m.math("MULTIPLY", m.math("SUBTRACT", b, .5), .5), borne=True), fonce, clair)
    cc = m.melange(k, c, (.93, .98, 1.0))
    h = m.math("ADD", m.math("MULTIPLY", f, .7), m.math("MULTIPLY", k, .5))
    sh = m.principe(cc, m.math("ADD", .08, m.math("MULTIPLY", k, .6)), normale=relief_(m, h, .45 * rides, .12), emission=cc, force=m.math("ADD", .04, m.math("MULTIPLY", m.attr("clair"), lueur)))
    if op is not None:
        sh = m.n("MixShader", m.math("MAXIMUM", op if not isinstance(op, str) else m.attr(op), k), m.n("BsdfTransparent", (.70, .95, 1)), sh)
    return m.fin(sh)


def nappe(nx, ny, mat, nom="nappe"):
    return maillage(nom, np.zeros((nx * ny, 3)), grille(nx, ny), mat, attrs=("ecume", "clair", "op"), vects=("prof",))


def phare():
    bl, ro, no = uni("blanc_p", (.93, .93, .90), .5), uni("rouge_p", (.85, .04, .03), .45), uni("noir_p", (.03, .03, .04), .4)
    L = []
    for i in range(5):
        a, b_ = MIX(.52, .34, i / 5), MIX(.52, .34, (i + 1) / 5)
        L.append(revolution([(a, i * .62), (b_, (i + 1) * .62)], (ro, bl)[i % 2], cotes=40))
    L += [revolution([(0, 3.1), (.50, 3.1), (.50, 3.2), (0, 3.2)], no, cotes=40), revolution([(.26, 3.2), (.26, 3.65), (0, 3.65)], uni("lanterne", (1, .82, .35), .2, emission=3.5), cotes=28), revolution([(.36, 3.62), (.0, 4.05)], ro, cotes=32)]
    for i in range(10):
        q = i / 10 * 6.283
        L.append(tube([(.46 * math.cos(q), .46 * math.sin(q), 3.2), (.46 * math.cos(q), .46 * math.sin(q), 3.42)], .012, no, cotes=6))
    L += [rond(.46, .014, no)]
    L[-1].location = (0, 0, 3.42)
    for z in (1.0, 2.1):
        L.append(boite((0, -.45 + .03 * z, z), (.14, .06, .24), no, biseau=.01))
    return fusion(L, "phare")


# ------------------------------------------------------------------ 5 : un mur d'eau
def mer(d):
    """Le canapé s'est planté dans le sable. Ouf… sauf que derrière, la mer arrive."""
    rendu(.38, diffus=1)
    ciel(sol=(-.5, .6, .45), zenith=(.03, .20, .46), horizon=(.55, .80, .86), bas=(.55, .44, .28), nuages=.6, ech=.8, force=1.05)
    soleil((.45, -.30, -.60), 2.6, (1, .95, .85), .03)
    soleil((-.55, .65, -.50), 3.2, (1, .93, .80), .03)
    sa = Mat("sable")
    p_ = pos(sa)
    b1, b2 = sa.bruit(p_, 1.1, 5), sa.bruit(p_, 24, 4, .7)
    sa.fin(sa.principe(sa.melange(sa.plage(b1, .35, .7), (.66, .44, .20), (.86, .64, .34)), .95, normale=relief_(sa, sa.math("ADD", b2, b1), .5, .05)))
    n = 160
    x, y = np.meshgrid(np.linspace(-14, 14, n), np.linspace(-9, 16, n))
    h = .22 * fbm(x * .5, y * .5, 4, 3) + .05 * fbm(x * 2.4, y * 2.4, 3, 8) - .12 + .20 * np.exp(-((np.hypot(x, y - .1) - 1.9) / .45) ** 2)
    maillage("plage", np.stack([x, y, h], -1).reshape(-1, 3), grille(n, n), sa.m)
    b, ca = toi(), canape()
    K = 2.15
    # le mur d'eau : un profil de vague qui s'enroule, étiré sur les côtés
    nx, ny = 300, 300
    from scipy.interpolate import CubicSpline
    pr = np.array([(14, .0), (8, .10), (4.4, .32), (2.5, .66), (1.3, .92), (.55, 1.015), (-.05, 1.0), (-.50, .90), (-.72, .74), (-.58, .71), (-.34, .78), (-.05, .74), (.16, .56), (.17, .36), (.02, .18), (-.35, .06), (-.95, .015), (-2.2, .0)])
    ar = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))])
    sp = CubicSpline(ar, pr)
    s = np.concatenate([np.linspace(0, ar[4], 70, endpoint=False), np.linspace(ar[4], ar[15], 190, endpoint=False), np.linspace(ar[15], ar[-1], 40)])
    PY, PZ = sp(s).T
    X, S = np.meshgrid(np.sinh(np.linspace(-1, 1, nx) * 1.6) / math.sinh(1.6) * 15, s)
    E = nappe(nx, ny, mat_flots(lueur=.42, echm=1.0))
    bosse_ = np.exp(-((S - ar[7]) / .28) ** 2)
    le = np.exp(-((S - ar[8]) / .10) ** 2)
    pied = SS(S, ar[14], ar[16])
    fa_ = SS(S, ar[8], ar[10]) * (1 - SS(S, ar[13], ar[15]))
    G = Points("embruns", 5200, uni("embrun", (.93, .98, 1), .3, emission=.35))
    r = np.random.default_rng(3)
    gk, gv = r.random((5200, 4)), r.normal(0, 1, (5200, 3))
    F = Points("bruine", 130, bouffee("bruine", (.88, .96, 1.0), .42, .45, .8))
    fk = r.random((130, 4))
    ph = phare()
    bt = T.bateau()
    bt.hide_render = False
    from jupiter import Parachute
    pa = boite((0, 0, 0), (.01, .01, .01), sa.m)
    ro = Mat("rayures_p")
    q = ro.n("SeparateXYZ", pos(ro, 1, True), sortie=None).outputs
    ro.fin(ro.principe(ro.melange(ro.plage(ro.math("SINE", ro.math("MULTIPLY", ro.math("ARCTAN2", q[1], q[0]), 8.0)), -.05, .05), (.02, .50, .62), (.97, .96, .92)), .7))
    om = famille("ombrelle", [revolution([(.0, .42), (.35, .38), (.75, .22), (1.05, 0), (1.03, -.02), (.72, .19), (0, .38)], ro.m, cotes=64), tube([(0, 0, .5), (0, 0, -2.0)], .03, uni("mat_p", (.92, .90, .86), .4))])
    c = Camera(24)

    def image(t):
        u = t / d
        yc, H = 15.0 - 8.4 * u ** 1.15, 7.8 + 2.6 * u
        pli = fbm(X * .22 + 3, S * .6 - t * .5, 4, 3) - .5
        d2 = fbm(X * .9, S * 1.2 + t * .8, 3, 9) - .5
        Hx = H * (1 - .0016 * X ** 2 + .16 * (fbm(X * .12 + t * .12, 0 * X + 2, 3, 5) - .5))
        Y = yc + PY[:, None] * H * .52 + .9 * np.sin(X * .25 + 1) + pli * .9 * np.clip(PZ[:, None], 0, 1) - bosse_ * .25 * H * pli
        Z = PZ[:, None] * Hx + .35 * pli * (PZ[:, None] > .05) + .30 * d2 * bosse_ - le * .10 * H * (.5 + d2) - .03 + .10 * d2 * pied
        ec = .04 + .62 * bosse_ + .9 * le + .50 * pied + .15 * np.clip(pli * 2, 0, 1) * fa_
        cl = np.clip(.15 + .85 * fa_ * np.clip((PZ[:, None] - .15) / .5, 0, 1) + .25 * (S < ar[6]), 0, 1)
        bouge(E, np.stack([X, Y, Z], -1).reshape(-1, 3), ecume=ec.ravel(), clair=cl.ravel(), prof=np.stack([X, S * H * .55 + t * 3.0, 0 * X], -1).reshape(-1, 3))
        ag = (gk[:, 0] + t * 1.1) % 1
        gx = (gk[:, 1] - .5) * 18
        py = yc - .72 * H * .52 + .9 * np.sin(gx * .25 + 1)
        G.pose(np.stack([gx + gv[:, 0] * .5 * ag, py - (.5 + 2.6 * gk[:, 2]) * ag + .25 * gv[:, 1], H * .80 * (1 - .0016 * gx ** 2) + .35 * gv[:, 2] + (1.6 * gk[:, 3]) * ag - 4.5 * ag ** 2], 1), (.018 + .055 * gk[:, 3] ** 3) * (1 - .6 * ag))
        a2 = (fk[:, 0] + t * .7) % 1
        fx = (fk[:, 1] - .5) * 20
        bas = fk[:, 2] < .55                                                   # écume au pied et sur la crête
        fy = np.where(bas, yc - .62 * H - 1.2 * a2, yc + 1.5 * a2) + .9 * np.sin(fx * .25 + 1)
        fz = np.where(bas, .3 + 1.1 * a2, H * 1.0 + .9 * a2)
        F.pose(np.stack([fx, fy, fz], 1), (.5 + 1.0 * fk[:, 3]) * (.6 + .7 * a2), op=np.sin(np.pi * a2) * .9 * np.where(bas, SS(fy, 1.2, 3.2), 1))
        ph.matrix_world = mat4((3.1, 6.3, -.1), rot(0, 13 * SS(t, d * .62, d), 0), 1.35)
        bt.matrix_world = mat4((-2.6 + .6 * u, yc + .2, H * 1.02 - .1), rot(0, -24 + 8 * math.sin(t * 6), 0) @ rot(0, 0, 65), 4.6)
        om.matrix_world = mat4((-2.25, .9, 2.0), rot(12 - 16 * u, -14 - 5 * math.sin(t * 9) * u, 0), 1.0)
        p = V(.15, 0, .36 * K - .14)
        R = rot(0, -7, 180)
        ca.matrix_world = mat4(p, R, K)
        v = SS(t, .62, .95)                                                    # ouf… puis il lève les yeux
        es = (1 - v) * max(0, math.sin(LI(t, .05, .6) * 3.1416))
        b.pose(p, R, K, mele(mele(((-.40, .0, .28), (.40, .0, .28), (-.09, .30, -.16), (.09, .30, -.16)), ((-.40, .0, .28), (.05, .17, .42), (-.09, .30, -.16), (.09, .30, -.16)), es), ((-.14, .17, .36), (.14, .17, .36), (-.06, .24, -.05), (.06, .24, -.05)), v),
               bouche=.15 + .85 * v, yeux=.75 + .70 * v, regard=(.35 * v, .9 * v), sourcil=-.1 + 1.1 * v, tete=(-26 * v + 4 * es, 0, 26 * v + 2.0 * math.sin(t * 45) * v))
        pose_cam(c, t, (0, (-.5, -6.6, 1.35), (.1, .5, 2.05), 27), (.75, (-.4, -6.8, 1.1), (.1, .8, 2.5), 25), (d, (-.2, -6.5, .75), (.1, 1.5, 3.35), 22), tremble=.15 + 1.1 * SS(t, .7, d))
        return dict(vague=(0, yc - 2, H), toi=tuple(p + V(0, 0, 1.3)))
    return image


# ------------------------------------------------------------------ 6, 7 : le pôle Sud
def chercheur(nom="cher", habit=(.95, .16, .015), peau=(.55, .30, .17)):
    b = Bonhomme(nom, habit, "aventurier", peau=peau, cheveux=(.03, .02, .015))
    f = uni(nom + "_fourrure", (.90, .84, .74), .95)
    r = np.random.default_rng(2)
    L = [sphere((0, 0, 0), .186, b.mats["habit"], s=40)]                       # capuche, ouverte devant
    o = L[0]
    co = lit_co(o)
    co[:, 1] = np.where(co[:, 1] > .03, .03 + (co[:, 1] - .03) * .05, co[:, 1])
    k = np.hypot(co[:, 0], co[:, 2])
    co[:, 1] = np.where((co[:, 1] > .02) & (k < .15), -.02, co[:, 1])
    bouge(o, co)
    o.parent, o.location = b.tete, (0, -.035, .155)
    for i in range(26):
        q = i / 26 * 6.283
        s_ = sphere((0, 0, 0), .036 + .010 * r.random(), f, s=12)
        s_.parent, s_.location = b.tete, (.158 * math.cos(q), .005 + .01 * r.random(), .155 + .163 * math.sin(q))
    for i in range(26):
        b.L[f"meche{i}"].hide_render = True
    e = uni(nom + "_echarpe", (.02, .42, .62), .85)
    t_ = tube(np.stack([.118 * np.cos(np.linspace(0, 6.2832, 33)), .105 * np.sin(np.linspace(0, 6.2832, 33)), np.full(33, .300)], 1), .034, e, cotes=12)
    t_.parent = b.racine
    p = boite((.07, .125, .185), (.075, .03, .21), e, biseau=.012)
    p.parent = b.racine
    return b


def neige(coul=(.84, .90, .98), plat=6.0):
    m = Mat("neige")
    p = pos(m)
    a = m.bruit(m.n("Mapping", p, Scale=(.35, 1.2, 1)), 1.6, 5, .55, .5)
    f = m.bruit(p, 40, 3, .7)
    m.fin(m.principe(m.melange(m.plage(a, .3, .7), tuple(x * y for x, y in zip(coul, (.74, .84, .96))), coul), .7, normale=relief_(m, m.math("ADD", a, m.math("MULTIPLY", f, .12)), .6, .12), Subsurface_Weight=.12, Subsurface_Radius=(.1, .18, .3)))
    n = 220
    x, y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))
    X, Y = x * (8 + 110 * y ** 1.5), -7 + 170 * y ** 1.8
    H = .28 * (fbm(X * .22, Y * .6, 4, 3) - .5) * SS(np.hypot(X, Y), .6, plat)
    return maillage("neige", np.stack([X, Y, H], -1).reshape(-1, 3), grille(n, n), m.m)


def pole(d, axe=1.05, rien=2.05):
    """Pile sur l'axe : rien ne bouge, même pas le café."""
    rendu(.32)
    ciel(sol=(-.75, .8, .16), zenith=(.012, .10, .46), horizon=(1.0, .56, .40), bas=(.45, .58, .82), nuages=.22, ech=.6, force=1.0, ambiance=.62, teinte_nuage=(1, .80, .74))
    soleil((.62, -.45, -.30), 3.4, (1, .62, .36), .03)
    soleil((.55, .62, -.50), 3.6, (1, .93, .84), .04)
    neige()
    # la station, sur pilotis
    bl, vi = uni("station", (.05, .22, .42), .45, Coat_Weight=.3), uni("fenetre_s", (1, .78, .36), .2, emission=2.4)
    for i, x in enumerate((-4.6, .4, 5.4)):
        boite((x, 15, 2.3), (4.7, 2.6, 1.9), (bl, uni("station_r", (.80, .07, .04), .45, Coat_Weight=.3), bl)[i], biseau=.25)
        for k in range(4):
            boite((x - 1.5 + k * 1.0, 13.68, 2.45), (.55, .08, .5), vi, biseau=.03)
        for k in (-1.6, 1.6):
            tube([(x + k, 15, 0), (x + k, 15, 1.5)], .12, uni("pilotis", (.75, .78, .82), .4))
    sphere((8.9, 17, 2.1), 1.9, uni("dome", (.92, .93, .95), .5), s=40)
    # le poteau rayé et sa boule miroir
    ra = Mat("berlingot")
    q = ra.n("SeparateXYZ", pos(ra, 1, True), sortie=None).outputs
    w = ra.math("SINE", ra.math("ADD", ra.math("MULTIPLY", q[2], 11.0), ra.math("ARCTAN2", q[1], q[0])))
    ra.fin(ra.principe(ra.melange(ra.plage(w, -.06, .06), (.88, .02, .02), (.95, .95, .95)), .25, Coat_Weight=.6))
    tube([(0, 0, -.2), (0, 0, 1.0), (0, 0, 2.05)], .135, ra.m, cotes=32)
    sphere((0, 0, 2.38), .36, uni("miroir", (.92, .94, .97), .02, 1.0), s=56)
    # fanions qui pendent : pas un souffle de vent
    hp = uni("hampe", (.86, .87, .90), .3, .6)
    for i in range(9):
        a = math.radians(18 + 18 * i)
        x, y = 4.3 * math.cos(a), 1.2 + 3.8 * math.sin(a)
        tube([(x, y, -.2), (x, y, 2.5)], .03, hp)
        z, u = np.linspace(0, 1, 14), np.linspace(0, 1, 16)
        U, Z = np.meshgrid(u, z)
        co = np.stack([x + .03 + .26 * U + .02 * np.sin(U * 9 + i), y + .07 * np.sin(U * 12 + Z * 2 + i) * (.4 + Z), 2.45 - .85 * Z - .42 * U ** 1.2], -1)
        maillage("fanion", co.reshape(-1, 3), grille(16, 14), uni(f"tissu{i}", ((.95, .65, .02), (.02, .42, .70), (.88, .05, .05), (.03, .52, .26), (.92, .92, .92))[i % 5], .8))
    b = chercheur()
    ta = tasse(coul=(.02, .50, .62))
    vap = Fumee(44, (.97, .98, 1), .36, .6, 2.0, g=5)
    K = 2.35
    lu = brille("axe", (1, .78, .18), 7.0, "op")
    ax = tube([(0, 0, z) for z in np.linspace(0, 40, 30)], .035, lu, cotes=10)
    ax.data.attributes.new("op", "FLOAT", "POINT")
    an = [rond(r_, .030, lu, cotes=8) for r_ in (.55, .95)]
    for o in an:
        o.data.attributes.new("op", "FLOAT", "POINT")
    fl = flocons_(120)
    c = Camera(32)

    def image(t):
        fl(t)
        a = SS(t, axe, axe + .30)
        ax.location = (0, 0, 2.72 - 40 * (1 - a))
        bouge(ax, op=np.full(len(ax.data.vertices), .95 * (t > axe)))
        for i, o in enumerate(an):
            e = (t - axe - .12 * i) / .9
            o.scale, o.location = (max(.01, 1 + 1.6 * OUT(min(1, max(0, e)))),) * 3, (0, 0, .07)
            bouge(o, op=np.full(len(o.data.vertices), float(np.clip(1 - e, 0, 1) * (e > 0)) * .9))
        g = SS(t, .25, .7) * (1 - SS(t, 1.25, 1.6))
        h = BACK(LI(t, rien, rien + .22)) * (1 - SS(t, d - .1, d + .3))         # « rien » : il hausse les épaules
        m = MIX(V(.11, .24, .10), V(.045, .205, .335), g)
        p, R = V(1.25, -.9, .392 * K), rot(0, 0, 180 + 12)
        b.pose(p + V(0, 0, .05 * h), R, K, ((-.20 - .14 * h, .05 + .12 * h, .03 + .19 * h), m + V(.14, .03, .06) * h, (-.08, 0, -.33), (.08, 0, -.33)), bouche=.08 + .10 * h, yeux=1.0 - .62 * g + .1 * h, regard=(-.5 * (1 - g), .25 * SS(t, axe, axe + .3) * (1 - h)), sourcil=.1 + .6 * h, tete=(4 - 10 * g, 10 * h, 16 * (1 - g) * (1 - h)))
        q = np.array(R @ Vector(m + V(.14, .03, .06) * h)) * K + p + V(-.02, -.14, -.05 + .05 * h)
        ta.matrix_world = mat4(q, rot(-18 * g, 0, -30), 1.9)
        vap.jet(q + V(0, 0, .24), (.0, 0, .62), t, 1.5, .03, .17, .8 * (1 - g), .16)
        u = t / d
        pose_cam(c, t, (0, (1.9, -7.0, 1.3), (.62, 0, 1.55)), (axe, (1.3, -6.9, 1.2), (.56, 0, 1.75)), (rien, (1.1, -6.1, 1.4), (.66, 0, 1.65)), (d, (1.1, -5.3, 1.5), (.85, 0, 1.55)))
        return dict(pole=(0, 0, 2.38), axe=(0, 0, 3.6), cher=tuple(p + V(0, 0, 1.6)))
    return image


def flocons_(n=120, b=(12, 12, 8), c=(0, -1, 3)):
    r = np.random.default_rng(1)
    k = r.random((n, 4))
    P = Points("flocons", n, uni("flocon", (1, 1, 1), .6, emission=.6))

    def pose(t):
        q = (k[:, :3] + np.array([0, 0, -.05]) * t * (.5 + k[:, 3:])) % 1 - .5
        P.pose(q * np.array(b) + np.array(c), .012 + .016 * k[:, 3])
    return pose


def radio(d):
    """Dans la station : le poste est muet, l'aiguille à zéro, la ligne plate."""
    rendu(.34)
    m = Mat("amb", monde=True)
    m.t.links.new(m.n("Background", (.50, .60, .85), .38), m.sortie.inputs[0])
    boite((0, 2.6, 2), (16, .2, 9), bois("lambris", (.42, .22, .10), (.26, .12, .05), .6, axe=2))
    for i in range(14):
        boite((-5.2 + i * .8, 2.48, 2), (.03, .05, 9), uni("rainure", (.10, .05, .02), .9))
    boite((0, .9, -.14), (9, 3.4, .28), bois("bureau", (.62, .34, .15), (.38, .18, .07), .8), biseau=.04)
    boite((0, -.70, -1.7), (9, .12, 3.0), bois("facade_b", (.50, .26, .11), (.30, .14, .05), .8, axe=2))
    for i in range(5):
        boite((-3.4 + i * 1.7, -.78, -1.0), (1.5, .06, 1.2), bois("tiroir", (.58, .31, .13), (.36, .17, .06), .8), biseau=.03)
        sphere((-3.4 + i * 1.7, -.84, -1.0), .06, uni("bouton_t", (.85, .65, .25), .25, 1.0), s=16)
    boite((0, -4.5, -.96), (12, 7.6, .2), bois("plancher", (.34, .17, .07), (.20, .09, .03), .5, axe=1))
    # hublot givré
    fe = boite((2.0, 2.45, 3.35), (1.9, .12, 1.7), uni("cadre", (.90, .91, .93), .4), biseau=.08)
    boite((2.0, 2.37, 3.35), (1.6, .08, 1.4), brille("jour_r", (.52, .78, 1.0), 1.7))
    boite((2.0, 2.31, 3.35), (.07, .08, 1.4), fe.data.materials[0])
    # le poste
    ve, cr, no = peinture("vert_r", (.05, .34, .30), .32), metal("chrome", (.80, .81, .83), .18), uni("noir_r", (.02, .022, .028), .5)
    boite((-.55, .75, 1.02), (2.9, 1.1, 1.95), ve, biseau=.14)
    boite((-.55, .18, 1.02), (2.62, .06, 1.68), uni("facade", (.86, .82, .70), .5, Coat_Weight=.3), biseau=.06)
    for s in (-1, 1):
        for z in (.30, 1.74):
            o = revolution([(0, .03), (.045, .02), (.05, 0)], cr, cotes=16)
            o.rotation_euler, o.location = (math.pi / 2, 0, 0), (-.55 + s * 1.2, .145, z)
    boite((-1.08, .13, 1.42), (1.30, .05, .62), no, biseau=.04)                  # écran : ligne plate
    boite((-1.08, .10, 1.42), (1.18, .03, .50), uni("ecran", (.004, .05, .035), .15, emission=.35), biseau=.03)
    for i in range(1, 6):
        boite((-1.67 + i * .197, .082, 1.42), (.006, .004, .48), brille("grille_e", (.03, .35, .22), .6))
    li = tube([(x, 0, 0) for x in np.linspace(-.57, .57, 120)], .014, brille("trace", (.25, 1.0, .50), 5.5), cotes=8)
    li.location = (-1.08, .072, 1.42)
    L0 = lit_co(li)
    boite((.28, .13, 1.42), (.92, .05, .62), no, biseau=.04)                     # cadran à aiguille
    boite((.28, .10, 1.42), (.82, .03, .52), uni("cadran", (1, .86, .55), .3, emission=.9), biseau=.03)
    for i in range(9):
        a = math.radians(145 - 110 * i / 8)
        tube([(.28 + .30 * math.cos(a), .078, 1.24 + .30 * math.sin(a)), (.28 + .36 * math.cos(a), .078, 1.24 + .36 * math.sin(a))], .008, no if i < 6 else uni("rouge_r", (.9, .04, .03), .4), cotes=6)
    ai = tube([(0, 0, 0), (0, 0, .36)], .011, uni("aiguille", (.85, .02, .02), .4, emission=.3), cotes=8)
    ai.location = (.28, .068, 1.24)
    for i in range(3):                                                         # boutons
        o = revolution([(0, .15), (.10, .15), (.125, .11), (.125, 0)], no, cotes=32)
        o.rotation_euler, o.location = (math.pi / 2, 0, 0), (-.08 + i * .34, .16, .66)
        boite((-.08 + i * .34, .005, .72), (.018, .012, .09), cr)
    for i in range(7):                                                         # haut-parleur
        boite((-1.15, .13, .36 + i * .098), (1.05 - .05 * abs(i - 3), .04, .045), no, biseau=.015)
    vo = uni("voyant", (1, .08, .03), .2, emission=4)
    sphere((.82, .13, 1.0), .05, vo, s=18)
    tube([(.72, .9, 1.9), (.95, .9, 3.3), (1.15, .9, 4.4)], .022, cr)
    b = chercheur()
    mg = tasse(coul=(.02, .50, .62))
    mg.matrix_world = mat4((-1.9, -.25, .02), rot(0, 0, 40), 2.1)
    lampe((-2.6, -2.2, 3.4), 190, (1, .80, .52), .5)
    lampe((2.6, 1.6, 3.2), 130, (.50, .75, 1), .5)
    panneau((1.5, -5, 4), (0, 0, 1.2), 3, 170, (1, .92, .82))
    K = 2.5
    c = Camera(34)

    def image(t):
        q = .33 + 0
        co = L0.copy()
        co[:, 2] += .004 * np.sin(co[:, 0] * 90 + t * 60)
        bouge(li, co)
        ta = max((math.exp(-9 * (t - a)) * math.sin((t - a) * 40) for a in (.52, .86) if t >= a), default=0)
        ai.rotation_euler = (0, math.radians(-56 + 7 * ta), 0)
        f = max(0, 1 - abs(t - .52) / .10, 1 - abs(t - .86) / .10)               # il tapote le poste
        p, R = V(1.25, -1.20, .10), rot(0, 0, 180 - 42)
        l = R.transposed() @ Vector(V(.70, .02, 1.72 + .22 * (1 - f)) - p) / K
        fi = SS(t, 1.05, 1.3)
        b.pose(p, R, K, ((-.24, .08 + .04 * fi, -.02 + .20 * fi), mele((tuple(l),) * 4, ((.22, .17, .16),) * 4, fi)[0], (-.08, 0, -.33), (.08, 0, -.33)), bouche=.06 + .1 * fi, yeux=1.0 + .2 * fi, regard=(.6 * (1 - fi), -.1), sourcil=.15 + .7 * fi, tete=(6, -12 * (1 - fi) + 6 * fi, 14 * (1 - fi)))
        u = t / d
        c.pose((.35 - .2 * u, -7.4 + .8 * u, 2.0), (.02, 0, 1.05), flou=7.0, ouv=3.5)
        return dict(ecran=(-1.08, 0, 1.42), cadran=(.28, 0, 1.42))
    return image


# ------------------------------------------------------------------ 8 : le vent retombe, le pire commence
def retombe(d, pire=1.28):
    rendu(.36, diffus=1)
    ciel(sol=(.5, .8, .20), zenith=(.03, .16, .52), horizon=(1.0, .58, .30), bas=(.42, .28, .22), nuages=.5, ech=.7, force=1.0, halo=1.2, ambiance=.75, teinte_nuage=(1, .80, .66))
    soleil((-.50, .62, -.42), 2.6, (1, .78, .52), .04)
    soleil((.55, -.50, -.30), 3.4, (1, .62, .34), .03)
    sol(uni("terre_r", (.20, .15, .14), .95), 0, 300)
    I = Immeubles([(-7.5 + 4.6 * i, 7 + 3 * (i % 2), 5, 3, 1) for i in range(5)], g=9)
    a = np.full(I.n, 99.0)
    a[(I.P[:, 2] < .4) | ((I.P[:, 2] < 1.1) & (I.v[:, 0] < .6)) | (I.v[:, 1] < .25) & (I.P[:, 2] < 1.1)] = -1
    I.pose(a, np.full(I.nt, 99.0))
    r = np.random.default_rng(5)
    ng = 230
    gr = Copies(immeuble_cell(.5, .4, .5), ng, "gravats_r")
    gx, gy = r.uniform(-9, 9, ng), r.uniform(-1.5, 12, ng)
    gy = np.where(np.abs(gx + 2.1) < 1.2, np.abs(gy) * .5 + 3, gy)
    an = r.normal(0, 1, (ng, 3))
    gr.pose(np.stack([gx, gy, r.uniform(-.05, .25, ng)], 1), an / np.linalg.norm(an, axis=1)[:, None], r.uniform(0, 6, ng), r.uniform(.4, 1.3, ng))
    tr = Tour()
    b, ca = toi(), canape()
    K = 1.55
    pl = Eclats(60, uni("papiers", (.95, .92, .84), .8, emission=.1), g=3)
    pk = r.random((60, 4))
    F = Points("poussiere_r", 110, bouffee("poussiere_r", (.95, .68, .46), .34, .4, .6))
    fk = r.random((110, 4))
    nx, ny = 200, 240
    X, Y0 = np.meshgrid(np.linspace(-11, 11, nx), np.linspace(0, 1, ny))
    X_ = X * (1 + 17 * Y0 ** 2)
    E = nappe(nx, ny, mat_flots("flots_r", (.006, .10, .20), (.03, .40, .48), lueur=.30))
    G = Points("embruns_r", 1600, uni("embrun", (.93, .98, 1), .3, emission=.35))
    gk = r.random((1600, 4))
    c = Camera(28)

    def image(t):
        so = math.exp(-1.6 * t)
        H, a_ = tr.pose(mat4((-2.25, 2.2, 0), rot(0, 0, 0), 7.6), 1.25 + .05 * math.sin(t * 5) * so + .012 * math.sin(t * 3))
        R = rot(0, 24 + 4 * math.sin(t * 2.6), 0)
        p = H + V(.15, -.35, -.05)
        ca.matrix_world = mat4(p, R @ rot(0, 0, 180 - 12), K)
        v = SS(t, pire - .15, pire + .15)
        # il s'est agrippé à l'accoudoir, jambes dans le vide ; puis il regarde en bas
        ba = .05 * math.sin(t * 5)
        b.pose(p + V(-.1, -.25, .05), R @ rot(0, -20, 180 - 8), K, mele(((-.30, .10, .12), (.30, .10, .14), (-.09 + ba, .30, -.16), (.09 + ba, .30, -.18)), ((-.14, .17, .38), (.14, .17, .38), (-.07 + ba, .30, -.12), (.09 + ba, .30, -.14)), v), bouche=.10 + .80 * v, yeux=.65 + .75 * v, regard=(-.2, -.9 * v), sourcil=-.1 + 1.1 * v, tete=(2 + 20 * v, 0, 6 * math.sin(t * 2) * (1 - v)))
        q = (pk[:, 2] - t * .13 * (.6 + pk[:, 3])) % 1
        pl.pose(np.stack([(pk[:, 0] - .5) * 9 + .5 * np.sin(t * 2.4 + pk[:, 3] * 9), pk[:, 1] * 5 - 1.5, .1 + 9 * q], 1), t * 2.6 + pk[:, 3] * 9, .10 + .10 * pk[:, 3])
        F.pose(np.stack([(fk[:, 0] - .5) * 18 + 1.5 * (1 - math.exp(-t)), fk[:, 1] * 12 - .5, .2 + 5 * fk[:, 2] ** 2 * so], 1), .6 + 1.2 * fk[:, 3], op=.15 + .75 * so)
        # l'eau arrive du fond, entre les ruines
        yf = 17 - 15.8 * LI(t, pire - .05, d + .1) ** .85
        Yb = 290.0
        yl = yf + .9 * (fbm(X[0] * .35, 0 * X[0] + t * .5, 4, 3) - .5) * 3 + .03 * X[0] ** 2 * .3
        Y = yl[None] + (Yb - yl[None]) * Y0 ** 3.2
        dd = Y - yl[None]
        ni = .15 + 1.05 * SS(t, pire, d)
        Z = (ni * (1 - np.exp(-dd / .55)) + .35 * np.exp(-((dd - .9) / .6) ** 2) + .16 * (fbm(X * .9, Y * .9 + t * 2, 4, 5) - .5)) * (t > pire - .1) - .05
        bouge(E, np.stack([X_, Y, Z], -1).reshape(-1, 3), ecume=np.clip(.75 * np.exp(-dd / .8) + .12 * np.exp(-dd / 4) + .05, 0, 1).ravel(), clair=np.clip(.35 + .5 * np.exp(-dd / 2), 0, 1).ravel(), prof=np.stack([X, Y + t * 7, 0 * X], -1).reshape(-1, 3))
        ag = (gk[:, 0] + t * 1.6) % 1
        ex = (gk[:, 1] - .5) * 20
        G.pose(np.stack([ex, np.interp(ex, X[0], yl) + .4 - .9 * ag, ni * .8 + (1.0 + 1.5 * gk[:, 2]) * ag - 2.6 * ag ** 2], 1), (.02 + .05 * gk[:, 3] ** 3) * (t > pire))
        pose_cam(c, t, (0, (1.9, -5.2, 6.4), (1.0, 1, 6.5), 30), (pire - .25, (1.5, -6.2, 6.2), (.9, 1, 6.2), 30), (d, (.2, -10.6, 6.4), (.05, 2, 3.5), 30), tremble=.9 * SS(t, pire - .1, pire + .4))
        return dict(toi=tuple(p + V(0, 0, 1)), eau=(0, yf, .5))
    return image


# ------------------------------------------------------------------ 9, 10 : la bosse d'eau, et l'eau qui repart
def mat_sec():
    """Surface de la Terre avec un curseur u : 0 = aujourd'hui, 1 = arrêtée (équateur à sec, pôles et Europe noyés)."""
    m = Mat("surface_seche")
    U = m.n("Value", sortie=None)
    u = U.outputs[0]
    g = m.n("VectorMath", m.attr("geo", True), props={"operation": "NORMALIZE"})
    x = m.n("SeparateXYZ", g, sortie=None).outputs
    k = m.t.nodes.new("ShaderNodeTexImage")
    k.image, k.interpolation, k.extension = T.carte()[0], "Cubic", "REPEAT"
    m.met(k.inputs[0], m.n("CombineXYZ", m.math("ADD", m.math("DIVIDE", m.math("ARCTAN2", x[1], x[0]), 2 * math.pi), .5), m.math("ADD", m.math("DIVIDE", m.math("ARCSINE", x[2]), math.pi), .5), 0.0))
    c = m.n("SeparateColor", k.outputs[0], sortie=None).outputs
    b1, b2, b0 = m.bruit(g, 34.0, 5, .6), m.bruit(g, 9.0, 4), m.bruit(g, 2.6, 5, .6, .4)
    sd = m.math("ADD", c[0], m.math("MULTIPLY", m.math("SUBTRACT", b1, .5), .16))
    te = m.plage(sd, .49, .515)
    la = m.math("ABSOLUTE", x[2])
    f = m.math("ADD", m.math("SUBTRACT", m.math("SUBTRACT", m.math("MULTIPLY", u, .96), .36), la), m.math("ADD", m.math("MULTIPLY", m.math("SUBTRACT", b0, .5), .30), m.math("ADD", m.math("MULTIPLY", m.math("SUBTRACT", b1, .5), .05), m.math("MULTIPLY", c[0], .10))))
    sec = m.plage(f, -.004, .006)
    no = m.plage(m.math("ADD", m.math("SUBTRACT", la, m.math("SUBTRACT", 1.25, m.math("MULTIPLY", u, .61))), m.math("MULTIPLY", m.math("SUBTRACT", .5, b2), .12)), -.006, .006)
    vert = m.melange(m.plage(b2, .35, .65), (.035, .17, .022), (.13, .36, .05))
    vert = m.melange(m.plage(b1, .5, .72), vert, (.025, .11, .025))
    sol_ = m.melange(m.plage(m.math("ADD", c[1], m.math("MULTIPLY", m.math("SUBTRACT", b1, .5), .5)), .35, .65), vert, (.74, .46, .17))
    sol_ = m.melange(m.plage(sd, .56, .52), sol_, (.80, .62, .34))
    eau_ = m.melange(m.plage(sd, .20, .50), (.004, .065, .27), (.02, .42, .55))
    eau_ = m.melange(m.math("MULTIPLY", m.plage(f, -.09, -.005), m.plage(u, .1, .5)), eau_, (.03, .50, .60))
    v = m.n("TexVoronoi", Vector=m.n("VectorMath", m.n("Mapping", g, Scale=(9, 9, 9)), m.n("TexNoise", Vector=g, Scale=12.0, Detail=3.0, sortie=1), props={"operation": "ADD"}), Scale=1.0, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    fo = m.melange(m.plage(b0, .34, .62), (.40, .17, .07), (.86, .52, .22))             # fond de l'océan à sec
    fo = m.melange(m.plage(b1, .45, .75), fo, (.95, .74, .46))
    fo = m.melange(m.math("MULTIPLY", m.plage(v, .05, .0), .55), fo, (.22, .09, .04))
    cc = m.melange(te, m.melange(sec, eau_, fo), m.melange(no, sol_, m.melange(m.plage(b2, .3, .7), (.01, .20, .40), (.02, .34, .50))))
    gl = m.plage(m.math("ADD", c[2], m.math("MULTIPLY", m.math("SUBTRACT", b1, .5), .5)), .45, .55)
    cc = m.melange(gl, cc, (.86, .92, .98))
    dur = m.math("MAXIMUM", m.math("MAXIMUM", m.math("MULTIPLY", te, m.math("SUBTRACT", 1.0, no)), sec), gl)
    h = m.math("ADD", m.math("MULTIPLY", dur, 1.0), m.math("MULTIPLY", m.math("ADD", b1, m.math("MULTIPLY", b0, 1.2)), m.math("ADD", .12, m.math("MULTIPLY", dur, .7))))
    fr = m.math("POWER", m.n("LayerWeight", .25, sortie=1), 2.0)
    m.fin(m.principe(cc, m.math("ADD", .13, m.math("MULTIPLY", dur, .6)), normale=m.n("Bump", Strength=.6, Distance=.16, Height=h, sortie=0), emission=m.melange(fr, (0, 0, 0), (.16, .5, 1.0)), force=.55))
    return m.m, U


class GlobeSec(Globe):
    def __init__(self, r=5.0, nuages=True, nl=180, atm=True):
        super().__init__(r, nuages, atm, nl)
        m, self.U = mat_sec()
        next(o for o in self.e.children if o.name.startswith("globe")).data.materials[0] = m

    def sec(self, u):
        self.U.outputs[0].default_value = float(u)


class Coque:
    """Peau d'eau transparente autour du globe : gonflée à l'équateur de A fois le rayon."""

    def __init__(self, r, nl=170):
        self.r = r
        th, ph = np.linspace(1e-3, np.pi - 1e-3, nl), np.linspace(0, 2 * np.pi, nl * 2)
        self.P, self.H = np.meshgrid(ph, th)
        self.D = np.stack([np.sin(self.H) * np.cos(self.P), np.sin(self.H) * np.sin(self.P), np.cos(self.H)], -1)
        m = Mat("coque_eau")
        q = m.attr("prof", True)
        f = m.n("LayerWeight", .5, sortie=1)
        b = m.bruit(m.n("Mapping", q, Scale=(7, 7, 1.6)), 1.0, 5, .6, .5)
        st = m.math("MULTIPLY", m.plage(b, .54, .68), m.attr("ecume"))
        a = m.math("ADD", m.math("ADD", .30, m.math("MULTIPLY", m.math("POWER", f, 2.2), .62)), m.math("MULTIPLY", st, .6), borne=True)
        a = m.math("MULTIPLY", a, m.attr("op"))
        c = m.melange(m.math("POWER", f, 1.6), (.01, .28, .62), (.10, .72, .95))
        c = m.melange(st, c, (.92, .98, 1))
        m.fin(m.n("MixShader", a, m.n("BsdfTransparent", (.82, .95, 1)), m.principe(c, .06, normale=relief_(m, b, .25, .06), emission=c, force=.30)))
        self.o = maillage("coque_eau", np.zeros((self.D.size // 3, 3)), grille(nl * 2, nl)[:, ::-1], m.m, attrs=("ecume", "op"), vects=("prof",))
        self.o.visible_shadow = False

    def rayon(self, A, t, H=None):
        H = self.H if H is None else H
        return self.r * (1.006 + A * np.sin(H) ** 2.4)

    def pose(self, A, t, op=1.0, ecume=0.0, flux=0.0, R=None, p=(0, 0, 0)):
        ra = self.rayon(A, t) * (1 + .010 * np.sin(self.P * 9 + t * 5) * np.sin(self.H) ** 2 * (A > .01))
        s = np.sign(np.cos(self.H))
        bouge(self.o, (self.D * ra[..., None]).reshape(-1, 3), op=np.full(self.P.size, float(op)), ecume=(ecume * (.25 + .75 * np.sin(self.H) ** 1.5)).ravel(),
              prof=np.stack([np.cos(self.P) * 1.5, np.sin(self.P) * 1.5, np.abs(np.cos(self.H)) * 3 - flux + 7 * (s > 0)], -1).reshape(-1, 3))
        self.o.matrix_world = Matrix.Translation(Vector(p)) @ (R or rot()).to_4x4()


def anneau_fleche(r, mat, a0=-2.4, a1=.35, e=.07, n=60):
    """Flèche courbe dans le plan xy : (corps, pointe)."""
    a = np.linspace(a0, a1, n)
    c = tube(np.stack([r * np.cos(a), r * np.sin(a), 0 * a], 1), e, mat, cotes=14, nom="arc_f")
    p = revolution([(0, 0), (e * 3.0, 0), (0, e * 6.5)], mat, cotes=32)
    p.matrix_world = Matrix.Translation((r * math.cos(a1), r * math.sin(a1), 0)) @ Vector((-math.sin(a1), math.cos(a1), 0)).to_track_quat("Z", "Y").to_matrix().to_4x4()
    c.visible_shadow = p.visible_shadow = False
    return famille("fleche_ronde", [c, p])


def halo(r0, r1, coul, force=1.0, op=.6, n=96):
    """Lueur ronde et douce (plan xy), à tourner vers la caméra."""
    a, k = np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, 1, 24)
    R_ = r0 + (r1 - r0) * k
    o = maillage("halo", np.stack([R_[:, None] * np.cos(a)[None], R_[:, None] * np.sin(a)[None], np.zeros((24, n + 1))], -1).reshape(-1, 3), grille(n + 1, 24), brille("halo_" + str(round(r1, 1)), coul, force, "op"), attrs=("op",))
    bouge(o, op=np.repeat(op * (1 - k) ** 2.2, n + 1))
    o.visible_shadow = False
    return o


PENCHE = rot(16, 0, 0)                                                        # l'équateur se voit un peu d'en haut


def bosse(d, zoom=2.62):
    """Elle tourne, l'eau se bombe à l'équateur ; puis gros plan sur le bord : 8 km (très exagéré)."""
    espace_bleu(.5, haut=(.03, .012, .14), bas=(.16, .06, .36), voile=(.42, .10, .32))
    r = 2.05
    g = GlobeSec(r, nl=200)
    g.nu.hide_render = True
    C = Coque(r)
    f = anneau_fleche(r * 1.55, brille("fl_t", (1, .46, .01), 1.25), -2.75, -.75, .065)
    bt = T.bateau()
    bt.hide_render = False
    c = Camera(32)
    w = 2.7

    def image(t):
        a = w * t * (1 - .5 * SS(t, zoom - .3, d)) if t < zoom - .3 else w * (zoom - .3) + w * .42 * (t - zoom + .3)
        R = PENCHE @ rot(0, 0, math.degrees(a))
        g.pose((0, 0, 0), 90, 0, 0, R=R)
        g.sec(0)
        A = .30 * (1 - math.exp(-3.2 * max(0, t - .35)) * math.cos(5.5 * max(0, t - .35))) * (t > .35)
        C.pose(A, t, op=SS(t, .05, .4), R=PENCHE @ rot(0, 0, math.degrees(a)))
        f.matrix_world = (PENCHE @ rot(0, 0, 14 * math.sin(t * 2.4))).to_4x4()
        k = 1 - SS(t, zoom - .25, zoom + .05)
        for o in f.children:
            o.hide_render = bool(k < .5)
        x = C.rayon(A, t, np.array(np.pi / 2))
        bt.matrix_world = Matrix.Translation((float(x) + .02, -.06, .02 + .03 * math.sin(t * 5))) @ rot(8 * math.sin(t * 4), 90, 0).to_4x4() @ Matrix.Diagonal((.55, .55, .55, 1))
        pose_cam(c, t, (0, (0, -10.6, 1.0), (0, 0, .05)), (.5, (0, -10.9, 1.0), (0, 0, .05)), (zoom - .15, (.1, -10.6, 1.0), (.05, 0, .05)), (zoom + .55, (2.15, -4.6, .5), (2.15, 0, -.08)), (d, (2.25, -4.3, .45), (2.2, 0, -.08)))
        return dict(bas=(r * 1.0, 0, 0), haut=(float(x), 0, 0), globe=(0, 0, r))
    return image


def coule(d, part=.35):
    """À l'arrêt : la bosse s'effondre, l'eau file vers les deux pôles, l'équateur se découvre."""
    espace_bleu(.5)
    r = 2.55
    g = GlobeSec(r, nl=220)
    g.nu.hide_render = True
    C = Coque(r)
    m = brille("fl_e", (.10, .85, 1.0), 1.2)
    FL = []
    for lo in (-52, 0, 52):
        for s in (-1, 1):
            FL.append((tube(np.zeros((40, 3)) + np.arange(40)[:, None], .06, m, cotes=12), revolution([(0, 0), (.20, 0), (0, .42)], m, cotes=28), math.radians(lo), s))
    cer = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    c = Camera(32)

    def image(t):
        g.pose((0, 0, 0), 90, 0, 0, R=PENCHE @ rot(0, 0, -158 + 6 * t))
        u = SS(t, part, d - .35)
        g.sec(u)
        q = max(0, t - part)
        A = .30 * math.exp(-2.6 * q)
        C.pose(A, t, op=1 - SS(t, part + .5, d - .35), ecume=SS(t, part, part + .3), flux=2.6 * q, R=PENCHE)
        for i, (o, p, lo, s) in enumerate(FL):
            e = LI(t, part + .05 + .05 * (i // 2), part + .85 + .05 * (i // 2))
            l1 = MIX(.10, 1.05, OUT(e))
            l0 = MIX(.08, .55, SS(t, part + .7, d))
            L = np.linspace(l0, max(l0 + .02, l1), 40)
            ra = r * (1.10 + .30 * np.exp(-2.6 * q) * np.cos(L) ** 2.4)
            P = np.stack([ra * np.cos(L) * math.sin(lo), -ra * np.cos(L) * math.cos(lo), s * ra * np.sin(L)], 1)
            Tn = np.gradient(P, axis=0)
            Tn /= np.linalg.norm(Tn, axis=1)[:, None]
            U = np.cross(Tn, P / np.linalg.norm(P, axis=1)[:, None])
            W = np.cross(Tn, U)
            k = .065 * BACK(LI(t, part, part + .25)) * (.5 + .5 * np.linspace(0, 1, 40)) * (1 - SS(t, d - .35, d - .1)) + 1e-4
            bouge(o, (P[:, None] + np.reshape(k, (-1, 1, 1)) * (np.cos(cer)[None, :, None] * U[:, None] + np.sin(cer)[None, :, None] * W[:, None])).reshape(-1, 3))
            o.matrix_world = PENCHE.to_4x4()
            p.matrix_world = PENCHE.to_4x4() @ Matrix.Translation(Vector(P[-1])) @ Vector(Tn[-1]).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((float(k[-1]) / .065 + 1e-4,) * 3 + (1,))
        v = t / d
        c.pose((.9 - 1.5 * v, -11.4 + .9 * v, .9), (0, 0, .0), focale=32, tremble=.35 * math.exp(-3 * q) * (q > 0), t=t)
        return dict(nord=(0, 0, r), sud=(0, 0, -r), eq=(0, -r, 0))
    return image


# ------------------------------------------------------------------ 11 : la France sous l'eau
def france_(d, noye=(.45, 1.55)):
    from jupiter import FRANCE, CORSE
    from PIL import Image as Im, ImageDraw
    from scipy.ndimage import distance_transform_edt as edt
    rendu(.36, diffus=1)
    ciel(sol=(-.5, .5, .6), zenith=(.03, .22, .66), horizon=(.50, .78, 1.0), bas=(.10, .36, .55), nuages=.4, ech=.8, force=1.1)
    soleil((.62, .30, -.52), 4.4, (1, .93, .80), .02)
    soleil((-.5, .5, -.2), .8, (.55, .72, 1), .4)
    n, ec = 420, .60
    lo, la = np.meshgrid(np.linspace(-7.5, 12.5, n), np.linspace(39.5, 53.0, n))
    cs = math.cos(math.radians(46.5))
    X, Y = (lo - 2.2) * cs * ec, (la - 46.7) * ec
    im = Im.new("L", (n, n), 0)
    for P in (FRANCE, CORSE):
        ImageDraw.Draw(im).polygon([((a + 7.5) / 20 * (n - 1), (b_ - 39.5) / 13.5 * (n - 1)) for a, b_ in P], fill=1)
    ma = np.array(im) > 0
    di = (edt(ma) - edt(~ma)) * 20 / n * cs * ec

    def crete_(pts, s):
        P = np.array(pts, float)
        D = np.full(lo.shape, 9.0)
        for a, b_ in zip(P[:-1], P[1:]):
            v = (b_ - a) * [cs, 1]
            q = np.clip((((lo - a[0]) * cs * v[0]) + (la - a[1]) * v[1]) / (v @ v), 0, 1)
            D = np.minimum(D, np.hypot((lo - a[0]) * cs - q * v[0], la - a[1] - q * v[1]))
        return np.exp(-(D / s) ** 2)
    cr = fbm(X * 1.9, Y * 1.9, 6, 4, crete=True)
    b0 = fbm(X * 1.1, Y * 1.1, 5, 7)
    alp, pyr = crete_([(6.9, 43.95), (6.6, 44.7), (6.6, 45.3), (6.9, 45.95)], .80), crete_([(-.9, 42.95), (.6, 42.75), (2.3, 42.55)], .42)
    mc, ju, vo = crete_([(2.9, 45.5), (3.4, 44.6)], .95), crete_([(5.9, 46.3), (6.8, 47.2)], .28), crete_([(7.0, 47.9), (7.2, 48.6)], .25)
    co_ = crete_([(9.0, 42.4), (9.1, 41.8)], .30)
    H = .17 + .10 * b0 + .30 * mc * (.5 + cr) + .20 * (ju + vo) + alp * (.40 + 1.30 * cr) + pyr * (.40 + 1.0 * cr) + .55 * co_ * (.4 + cr)
    H = np.where(di > 0, H * SS(di, 0, .10) + .03, .03) - .75 * SS(-di, 0, .16)
    m = Mat("relief_f")
    p = pos(m)
    z = m.n("SeparateXYZ", p, sortie=2)
    b1, b2 = m.bruit(p, 2.2, 6, .6), m.bruit(p, 9, 6, .68)
    zz = m.math("ADD", z, m.math("MULTIPLY", m.math("SUBTRACT", b2, .5), .22))
    ve = m.melange(m.plage(b1, .35, .65), (.05, .24, .03), (.20, .46, .07))
    ve = m.melange(m.plage(b2, .52, .7), ve, (.60, .50, .14))
    c_ = m.melange(m.plage(zz, .44, .60), ve, m.melange(b2, (.17, .14, .13), (.40, .34, .30)))
    c_ = m.melange(m.plage(zz, .80, .90), c_, (.93, .96, 1.0))
    c_ = m.melange(m.plage(z, .06, -.02), c_, (.66, .50, .28))
    m.fin(m.principe(c_, .85, normale=relief_(m, m.math("ADD", b2, b1), .5, .06)))
    maillage("france_r", np.stack([X, Y, H], -1).reshape(-1, 3), grille(n, n), m.m)
    nx = 420
    Xe, Ye = np.meshgrid(*[np.sinh(np.linspace(-1, 1, nx) * 4.6) / math.sinh(4.6) * 250] * 2)
    from scipy.interpolate import RegularGridInterpolator as RGI
    Ht = RGI((Y[:, 0], X[0]), H, bounds_error=False, fill_value=-.72)(np.stack([Ye, Xe], -1))
    E = nappe(nx, nx, mat_flots("flots_f", (.004, .13, .30), (.03, .58, .66), lueur=.25, op="op", echm=1.6))
    tr = Tour((.50, .24, .10))
    im_ = Copies(T.maison(), 26, "maisons_f")
    r = np.random.default_rng(8)
    V_ = [(2.35, 48.85), (4.85, 45.75), (-.58, 44.84), (1.44, 43.6), (3.06, 50.63), (-1.55, 47.2), (5.4, 43.5), (-1.7, 48.1)]
    hx = lambda a, b_: V((a - 2.2) * cs * ec, (b_ - 46.7) * ec, 0)
    zt = RGI((Y[:, 0], X[0]), H)
    Pm = []
    for i in range(26):
        a, b_ = V_[i % 8]
        q = hx(a, b_) + V(r.normal(0, .14) + .22 * (i % 8 == 0), r.normal(0, .12) - .10 * (i % 8 == 0), 0)
        q[2] = float(zt((q[1], q[0]))) - .01
        Pm.append(q)
    im_.pose(np.array(Pm), np.tile([0, 0, 1.0], (26, 1)), r.uniform(0, 6, 26), .48)
    pa = hx(2.35, 48.85)
    pa[2] = float(zt((pa[1], pa[0])))
    k = np.argmax(np.where(alp > .5, H, -9))
    so = V(X.flat[k], Y.flat[k], H.flat[k])
    kp = np.argmax(np.where(pyr > .5, H, -9))
    sp = V(X.flat[kp], Y.flat[kp], H.flat[kp])
    b, ca = toi(), canape()
    K = .62
    c = Camera(32)

    def image(t):
        L = -.10 + .76 * (.5 * LI(t, *noye) + .5 * SS(t, *noye)) + .012 * math.sin(t * 5)
        tr.pose(mat4(pa, rot(), 1.05), 1.1)
        cl = np.clip(1.0 - (L - Ht) * 1.2, 0, 1)
        bo = np.exp(-np.maximum(L - Ht, 0) / .035) * (Ht < L + .05)
        z = L + .020 * np.sin(Xe * 3.1 + t * 4) * np.sin(Ye * 2.7 - t * 3) * np.exp(-np.hypot(Xe, Ye) / 9)
        bouge(E, np.stack([Xe, Ye, z], -1).reshape(-1, 3), ecume=(.62 * bo + .02).ravel(), clair=cl.ravel(), op=np.clip(.52 + .42 * LI(L - Ht, 0, .55), 0, 1).ravel(), prof=np.stack([Xe, Ye - t * .9, 0 * Xe], -1).reshape(-1, 3))
        q = so + V(0, -.05, .36 * K - .03)
        v = SS(t, 1.75, 2.1)
        R = rot(0, 3 * math.sin(t * 5), 180 + 24)
        ca.matrix_world = mat4(q, R, K)
        b.pose(q, R, K, mele(PANIQUE, ((-.19, .17, .01), (.30 + .09 * math.sin(t * 16), .06, .52), (-.09, .30, -.16), (.09, .30, -.16)), v), bouche=.9 - .4 * v, yeux=1.35 - .3 * v, regard=(0, -.5 * (1 - v)), sourcil=.9 - .7 * v)
        u = t / d
        pose_cam(c, t, (0, (-.6, -7.4, 7.0), (.15, -.10, .1), 40), (1.6, (.2, -7.3, 6.0), (.3, -.10, .2), 40), (d, (1.9, -6.3, 3.1), (1.0, -.5, .55), 42))
        return dict(alpes=tuple(so + V(0, 0, .7)), pyr=tuple(sp + V(0, 0, .15)), france=(0, 0, .2))
    return image


# ------------------------------------------------------------------ 12 à 16 : le fond de l'océan à sec
class Poulpe:
    """Le poulpe surpris de se retrouver au sec. Devant = +y, posé sur z = 0, environ 1 de haut."""

    def __init__(self, coul=(.82, .16, .48), nom="poulpe"):
        m = Mat(nom)
        p_ = pos(m, 1, True)
        v = m.n("TexVoronoi", Vector=p_, Scale=7.0, sortie=0)
        c = m.melange(m.plage(v, .20, .34), tuple(min(1, x * .5 + .45) for x in coul), coul)
        m.fin(m.principe(c, .28, Coat_Weight=.6, Subsurface_Weight=.15, Subsurface_Radius=(.08, .03, .04)))
        self.e = lier(bpy.data.objects.new(nom, None))
        te = fuseau([(0, 0, .22), (0, .02, .42), (0, -.02, .72), (0, -.08, .98)], [.20, .25, .34, .22], [.20, .24, .32, .22], m.m, haut=(0, 1, 0))
        bl, no = uni(nom + "_oeil", (.97, .97, .93), .12, Coat_Weight=.5), uni(nom + "_pup", (.01, .01, .012), .1)
        self.Y, self.Pu = [], []
        for s in (-1, 1):
            self.Y.append(sphere((s * .135, .225, .52), .092, bl, s=28))
            self.Pu.append(sphere((s * .130, .305, .52), .046, no, s=20))
        self.bo = sphere((0, .25, .345), .040, uni(nom + "_bouche", (.25, .01, .06), .5), s=18)
        for o in [te, *self.Y, *self.Pu, self.bo]:
            o.parent = self.e
        self.B = []
        for i in range(8):
            o = tube(np.zeros((26, 3)) + np.arange(26)[:, None], .05, m.m, cotes=12)
            o.parent = self.e
            self.B.append(o)
        self.cer = np.linspace(0, 2 * np.pi, 12, endpoint=False)

    def pose(self, M, t, yeux=1.0, regard=(0, 0), leve=(), bouche=1.0):
        self.e.matrix_world = M
        for s, o, q in zip((-1, 1), self.Y, self.Pu):
            o.scale = (1, .8, yeux)
            q.location = (s * .130 + .030 * regard[0], .300, .52 + .035 * regard[1])
            q.scale = (1, .6, min(1, yeux * 1.4))
        self.bo.scale = (1, .6, .25 + bouche)
        u = np.linspace(0, 1, 26)
        for i, o in enumerate(self.B):
            a = (i + .5) / 8 * 2 * np.pi
            w = .10 * np.sin(u * 7 - t * 4 + i * 1.7) * u
            ra = .15 + .52 * u
            z = .24 * (1 - u) ** 2 + .045 + .03 * np.sin(u * 9 - t * 3 + i) * u
            if i in leve:
                ra, z = .15 + .34 * u, .22 + .62 * u ** 1.3 + .05 * np.sin(t * 9 + i)
            P = np.stack([ra * np.cos(a) - w * np.sin(a), ra * np.sin(a) + w * np.cos(a), z], 1)
            Tn = np.gradient(P, axis=0)
            Tn /= np.linalg.norm(Tn, axis=1)[:, None]
            U = np.cross(Tn, [0, 0, 1.0])
            U /= np.linalg.norm(U, axis=1)[:, None] + 1e-6
            W = np.cross(Tn, U)
            k = (.085 * (1 - u) ** .8 + .018)[:, None, None]
            bouge(o, (P[:, None] + k * (np.cos(self.cer)[None, :, None] * U[:, None] + np.sin(self.cer)[None, :, None] * W[:, None])).reshape(-1, 3))


def cargo():
    """Petit porte-conteneurs, long de 4,6 selon x, quille à z = 0."""
    ro, no, bl = peinture("coque_ca", (.72, .05, .03), .4), peinture("coque_cn", (.03, .07, .16), .4), uni("blanc_ca", (.93, .93, .90), .4)
    L = []
    x = np.linspace(-2.3, 2.3, 50)
    lar = .48 * (1 - np.clip((x - 1.1) / 1.25, 0, 1) ** 2.2) * (1 - .25 * np.clip((-x - 1.9) / .4, 0, 1))
    for z0, z1, m, k0, k1 in ((0, .34, ro, .72, .96), (.34, .80, no, .96, 1.06)):
        v = np.linspace(0, 1, 7)
        co = []
        for s in (-1, 1):
            co.append(np.stack([np.repeat((x + .18 * np.clip(x - 1.4, 0, 1) * (z0 - .2))[:, None], 7, 1) + .16 * np.clip(x[:, None] - 1.2, 0, 1) * v[None], s * lar[:, None] * (k0 + (k1 - k0) * v[None]), (z0 + (z1 - z0) * v[None]) * np.ones((50, 1))], -1).reshape(-1, 3))
        for q in co:
            L.append(maillage("bord", q, grille(7, 50), m))
    pt = np.concatenate([np.stack([x, -lar * 1.02, 0 * x + .74], 1), np.stack([x, lar * 1.02, 0 * x + .74], 1)])
    L.append(maillage("pont_ca", pt, grille(50, 2), uni("pont_cm", (.30, .12, .08), .7), lisse=False))
    bo = np.concatenate([np.stack([x, -lar * .72, 0 * x], 1), np.stack([x, lar * .72, 0 * x], 1)])
    L.append(maillage("fond_ca", bo, grille(50, 2), ro, lisse=False))
    L.append(boite((-2.27, 0, .42), (.06, .72, .72), no))
    L += [boite((-1.72, 0, 1.18), (.55, .78, .90), bl, biseau=.03), boite((-1.68, 0, 1.70), (.48, .96, .22), bl, biseau=.03), boite((-1.43, 0, 1.70), (.03, .86, .12), uni("vitre_ca", (.02, .08, .13), .1)), revolution([(0, 1.7), (.13, 1.7), (.13, 2.25), (0, 2.25)], uni("chem_ca", (.95, .55, .02), .4), cotes=20)]
    L[-1].location = (-1.92, 0, 0)
    C = [uni(f"cont{i}", c, .5) for i, c in enumerate(((.02, .38, .66), (.90, .32, .03), (.04, .50, .28), (.86, .72, .10), (.70, .05, .10)))]
    r = np.random.default_rng(3)
    for i in range(6):
        for j in (-.24, 0, .24):
            if i == 5 and j:
                continue
            for k in range(r.integers(1, 4)):
                L.append(boite((-1.18 + i * .45, j, .86 + k * .225), (.42, .225, .215), C[r.integers(0, 5)], biseau=.008))
    return fusion(L, "cargo")


def mat_fond_sec(nom="fond_sec", brume=None):
    """Vase craquelée, sel blanc, ocre."""
    m = Mat(nom)
    p = pos(m)
    a, f = m.bruit(p, .5, 7, .6, .3), m.bruit(p, 7, 7, .68)
    v = m.n("TexVoronoi", Vector=m.n("VectorMath", p, m.n("VectorMath", m.n("TexNoise", Vector=p, Scale=1.4, Detail=3.0, sortie=1), (.5, .5, .5), props={"operation": "MULTIPLY"}), props={"operation": "ADD"}), Scale=1.6, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    fe = m.plage(v, .0, .055)
    c = m.melange(m.plage(a, .32, .68), (.50, .24, .10), (.84, .54, .26))
    c = m.melange(m.math("MULTIPLY", m.plage(f, .48, .75), .5), c, (.96, .84, .66))
    c = m.melange(m.math("SUBTRACT", 1.0, fe), c, (.16, .07, .04))
    h = m.math("ADD", m.math("MULTIPLY", fe, .7), m.math("MULTIPLY", f, .35))
    return m.fin(m.principe(c, .88, normale=relief_(m, h, .7, .08)), brume=brume)


def corail(g=1, coul=(.95, .25, .22)):
    r = np.random.default_rng(g)
    m = uni(f"corail{g}", coul, .6)
    L = []

    def br(p, v, l, e, n):
        q = p + v * l
        L.append(tube([p, (p + q) / 2 + r.normal(0, .03, 3), q], [e, e * .9, e * .75], m, cotes=8))
        L.append(sphere(tuple(q), e * .78, m, s=10))
        if n:
            for _ in range(2 + (n > 1)):
                w = v + r.normal(0, .45, 3)
                w[2] = abs(w[2]) + .3
                br(q, w / np.linalg.norm(w), l * .72, e * .74, n - 1)
    br(V(0, 0, -.05), V(0, 0, 1), .34, .075, 2)
    return fusion(L, f"corail_{g}")


def etoile_mer(coul=(1, .40, .05)):
    a = np.linspace(0, 2 * np.pi, 81)
    R_ = .10 + .20 * np.abs(np.cos(a * 2.5)) ** 1.6
    k = np.linspace(0, 1, 9)
    co = np.stack([R_[None] * k[:, None] * np.cos(a)[None], R_[None] * k[:, None] * np.sin(a)[None], .07 * (1 - k[:, None] ** 2) + 0 * R_[None]], -1)
    return maillage("etoile", co.reshape(-1, 3), grille(81, 9)[:, ::-1], uni("etoile_m", coul, .7))


def deco_mer(P, g=3, sauf=None):
    """Coraux, étoiles de mer et cailloux posés aux points P (x, y, z)."""
    r = np.random.default_rng(g)
    Cs = [corail(1, (.96, .22, .20)), corail(2, (.98, .60, .10)), corail(3, (.60, .18, .62))]
    es = etoile_mer()
    ro = couche(caillou(roche("roche_d", ((.34, .20, .13), (.55, .36, .22), (.18, .10, .07)), 1.6, objet=True), 4, 1.0))
    M = Cs + [es, ro]
    for o in M:
        o.location = (0, 0, -900)
    for i, (x, y, z) in enumerate(P):
        k = (i * 7 + i // 3) % 5
        o = lier(bpy.data.objects.new("deco", M[k].data))
        o.location, o.rotation_euler = (x, y, z + (.02 if k == 3 else 0)), (0, 0, r.uniform(0, 6.28))
        o.scale = (r.uniform(.8, 1.35) * (1 if k < 4 else .45),) * 3


def emerge(d, sort=.55):
    """Le niveau de la mer s'effondre : montagnes sous-marines, cargo échoué, poulpe vexé."""
    rendu(.36, diffus=1)
    ciel(sol=(-.5, .55, .55), zenith=(.015, .17, .62), horizon=(.40, .74, 1.0), bas=(.45, .36, .24), nuages=.45, ech=.8, force=1.1)
    soleil((.55, .42, -.58), 4.5, (1, .92, .78), .02)
    soleil((-.5, .45, -.15), .9, (.55, .74, 1), .4)
    n = 420
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))
    X, Y = u * (6.5 + 62 * v ** 1.6), -8.3 + 93 * v ** 1.7
    cr = fbm(X * .22 + 4, Y * .22, 6, 9, crete=True)
    H = -1.9 + 3.2 * cr * SS(Y, 4.5, 12) + 7 * SS(Y, 22, 60) * fbm(X * .05, Y * .05, 5, 3, crete=True)
    for x, y, h, w in ((1.75, -1.0, 1.55, .85), (-2.5, 1.6, 2.7, 1.0), (3.6, 3.6, 3.3, 1.2), (.1, 2.6, .55, 1.5)):
        q = np.hypot(X - x, (Y - y) * .95) * (1 + .5 * (fbm(X * .9 + x, Y * .9, 4, 6) - .5))
        H = np.maximum(H, -1.95 + (h + .25 * fbm(X * 1.5, Y * 1.5, 4, 5)) * (1 - SS(q, w * .55, w * 1.25)))
    H += .18 * (fbm(X * 1.1, Y * 1.1, 5, 2) - .5)
    maillage("fond", np.stack([X, Y, H], -1).reshape(-1, 3), grille(n, n), mat_fond_sec("fond_e", ((.62, .78, .96), 90, .8)))
    from scipy.interpolate import griddata, LinearNDInterpolator
    near = (Y < 9)
    ht = LinearNDInterpolator(np.stack([X[near], Y[near]], 1), H[near])
    r = np.random.default_rng(4)
    P = [(x, y, float(ht(x, y)) - .03) for x, y in zip(r.uniform(-4.2, 4.6, 46), r.uniform(-2.6, 5.5, 46)) if math.hypot(x - 1.75, y + 1.0) > .55 and not (abs(x - .1) < 2.6 and abs(y - 2.6) < .9)]
    deco_mer(P)
    nx = 320
    Xe, V_ = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, nx))
    Xe, Ye = Xe * (7 + 110 * V_ ** 1.8), -8.3 + 170 * V_ ** 1.9
    from scipy.spatial import cKDTree
    kd = cKDTree(np.stack([X.ravel(), Y.ravel()], 1))
    Ht = H.ravel()[kd.query(np.stack([Xe.ravel(), Ye.ravel()], 1))[1]].reshape(nx, nx)
    E = nappe(nx, nx, mat_flots("flots_e", (.004, .14, .30), (.03, .56, .62), lueur=.25, op="op"))
    cg = cargo()
    po = Poulpe()
    zr = float(ht(1.75, -1.0))
    G = Points("cascades", 2600, uni("embrun", (.90, .97, 1), .25, emission=.30))
    gk = r.random((2600, 4))
    so = []
    for x, y, w in ((1.75, -1.0, .80), (-2.5, 1.6, 1.0), (3.6, 3.6, 1.2)):
        for a in np.linspace(3.4, 6.1, 9):
            so.append((x + w * .72 * math.cos(a), y + w * .72 * math.sin(a), math.cos(a), math.sin(a)))
    so = np.array(so)
    sz = np.array([float(ht(x, y)) for x, y in so[:, :2]])
    i_ = (gk[:, 1] * len(so)).astype(int)
    c = Camera(30)

    def image(t):
        k = SS(t, sort, 2.25)
        L = MIX(1.05, -2.15, k ** .9) + .02 * math.sin(t * 4)
        cl = np.clip(1 - (L - Ht) * .5, 0, 1)
        bo = np.exp(-np.maximum(L - Ht, 0) / .07)
        z = L + .05 * np.sin(Xe * 1.7 + t * 3.5) * np.sin(Ye * 1.5 - t * 3) * np.exp(-np.hypot(Xe, Ye) / 14)
        bouge(E, np.stack([Xe, Ye, z], -1).reshape(-1, 3), ecume=(.60 * bo + .01).ravel(), clair=cl.ravel(), op=np.clip(.50 + .45 * LI(L - Ht, 0, 1.0), 0, 1).ravel(), prof=np.stack([Xe, Ye - t * 4, 0 * Xe], -1).reshape(-1, 3))
        # le cargo descend avec l'eau puis se couche
        zf = float(ht(.1, 2.6)) + .02
        zc = L - .34
        ec = SS(-(zc - zf), -.02, .55)
        e = max(0, t - 1.95)
        cg.matrix_world = mat4((.0, 2.6, max(zc, zf + .12 * ec) + .03 * math.sin(t * 5) * (1 - ec)), rot(20 * ec + 3 * math.exp(-5 * e) * math.sin(e * 24) * (e > 0), -9 * ec + 2 * math.sin(t * 3) * (1 - ec), 14), 1.18)
        q = SS(t, 1.55, 1.8)
        sa = BACK(LI(t, 1.6, 1.85))
        po.pose(mat4((1.75, -1.05, zr - .02 + .12 * math.sin(min(1, max(0, (t - 1.6) / .25)) * 3.14)), rot(0, 0, 180 - 10 + 12 * math.sin(t * 2.2)), 1.05 + .08 * (sa - 1)), t, yeux=.9 + .5 * q, regard=(.8 * math.sin(t * 3.2), .2), leve=(3, 0) if q > .5 else (), bouche=.5 + q)
        ag = gk[:, 0] * .0 + (gk[:, 0] + t * 1.5) % 1
        s_ = so[i_]
        ok = (sz[i_] > L + .05)
        G.pose(np.stack([s_[:, 0] + s_[:, 2] * .35 * ag + .07 * (gk[:, 2] - .5), s_[:, 1] + s_[:, 3] * .35 * ag + .07 * (gk[:, 3] - .5), sz[i_] + .04 - 2.6 * ag ** 2], 1), (.014 + .026 * gk[:, 2] ** 2) * ok * (sz[i_] - 2.6 * ag ** 2 > L) * SS(t, sort, sort + .3) * (1 - .6 * SS(t, 2.1, d)))
        pose_cam(c, t, (0, (-.8, -8.6, 2.5), (.35, 1, .75)), (d, (.7, -8.9, 1.7), (.45, 1, -.15)), tremble=.15 + .5 * 4 * k * (1 - k))
        return dict(cargo=(0, 2.6, 1.6), poulpe=(1.75, -1, zr + 1))
    return image


def anneau(d):
    """Vu de l'espace : un seul continent, tout autour du monde."""
    espace_bleu(.55, haut=(.012, .03, .16), bas=(.05, .20, .42), voile=(.05, .25, .38))
    r = 2.75
    g = GlobeSec(r, nl=240)
    o = rond(r * 1.16, .036, brille("liser", (1, .46, .01), 1.3), n=160)
    o.visible_shadow = False
    c = Camera(32)

    def image(t):
        u = t / d
        R = PENCHE @ rot(0, 0, 60 - 215 * OUT(u) ** .9)
        g.pose((0, 0, 0), 90, 0, 0, R=R)
        g.nu.scale = (1.0,) * 3
        g.sec(1)
        k = BACK(LI(t, .05, .45))
        o.matrix_world = PENCHE.to_4x4() @ Matrix.Diagonal((k + .001, k + .001, 1, 1))
        c.pose((.5 - u, -11.9 + .8 * u, .9), (0, 0, 0), focale=32)
        return dict(eq=(0, -r, 0), globe=(0, 0, 0))
    return image


def desert(nom, y0=-5.5, mont=7.0, g=5, br=((.95, .74, .52), 60, .85), plat=2.6):
    """Plaine : l'ancien fond de l'océan, avec des crêtes au loin."""
    n = 360
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))
    X, Y = u * (6.0 + 75 * v ** 1.6), y0 + 110 * v ** 1.7
    H = .16 * (fbm(X * .8, Y * .8, 5, g) - .5) * SS(np.hypot(X, Y), .5, plat) + mont * SS(Y, 20, 62) * fbm(X * .05 + g, Y * .05, 6, g + 2, crete=True) + .8 * SS(Y, 6, 14) * (fbm(X * .25, Y * .25, 4, 8) - .45)
    return maillage(nom, np.stack([X, Y, H], -1).reshape(-1, 3), grille(n, n), mat_fond_sec("sec_" + nom, br))


def chapeau(b, coul=(.90, .66, .28)):
    m = uni("paille_ch", coul, .8)
    o = revolution([(.0, .165), (.085, .155), (.118, .10), (.125, .02), (.19, .005), (.275, -.015), (.272, -.03), (.12, -.002), (0, .0)], m, cotes=56)
    q = tube(np.stack([.127 * np.cos(np.linspace(0, 6.2832, 41)), .127 * np.sin(np.linspace(0, 6.2832, 41)), np.full(41, .035)], 1), .014, uni("ruban", ROUGE, .7), cotes=8)
    for w in (o, q):
        w.parent, w.location, w.rotation_euler = b.tete, (0, -.02, .262), (-.10, 0, 0)
    return o


def lunettes(b):
    nr = uni("solaire_l", (.01, .01, .012), .05, Coat_Weight=1)
    L = []
    for s in (-1, 1):
        o = sphere((0, 0, 0), .05, nr, s=24)
        o.parent, o.location, o.scale = b.tete, (s * .056, .148, .172), (1.05, .35, .85)
        L.append(o)
    o = tube([(-.06, .155, .178), (.06, .155, .178)], .008, nr, cotes=8)
    o.parent = b.tete
    return L + [o]


def panneau_bois():
    """Poteau indicateur, une flèche vers la droite (le texte est dessiné après)."""
    b1, b2 = bois("planche", (.80, .50, .22), (.52, .28, .10), 2), bois("poteau", (.50, .28, .12), (.30, .15, .06), 2, axe=2)
    co = np.array([(-.75, 0, -.24), (.55, 0, -.24), (.90, 0, 0), (.55, 0, .24), (-.75, 0, .24)])
    n = 5
    P = np.concatenate([co + [0, -.05, 0], co + [0, .05, 0]])
    f = maillage("fleche_b", P[[0, 1, 3, 4, 5, 6, 8, 9, 1, 2, 3, 3, 6, 7, 8, 8]], [(0, 1, 2, 3), (7, 6, 5, 4), (8, 9, 10, 11), (15, 14, 13, 12), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4), (8, 12, 13, 9), (9, 13, 14, 10)], b1, lisse=False)
    f.location = (.1, -.10, 2.05)
    return famille("panneau_b", [f, tube([(0, 0, -.2), (0, 0, 1.2), (0, 0, 2.5)], .07, b2, cotes=12)])


def marche(d, doute=1.0):
    """Il traverse l'Atlantique à pied, en traînant son canapé ; le poulpe profite du voyage."""
    rendu(.36)
    ciel(sol=(.5, .6, .42), zenith=(.015, .20, .64), horizon=(.46, .78, 1.0), bas=(.60, .40, .22), nuages=.42, ech=.7, force=1.1)
    soleil((-.52, .40, -.55), 4.5, (1, .90, .74), .02)
    soleil((.6, .3, -.2), .9, (.60, .78, 1), .4)
    desert("plaine", br=((.58, .80, 1.0), 85, .8))
    cg = cargo()
    cg.matrix_world = mat4((-2.9, 11.5, .25), rot(17, -7, 24), 2.0)
    r = np.random.default_rng(9)
    P = [(x, y, 0) for x, y in zip(r.uniform(-9, 14, 60), r.uniform(-2.9, 9, 60)) if not -.95 < y < .75 and not (abs(x - 1.4) < .8 and y < 2)]
    deco_mer(P, 6)
    an = metal("ancre_m", (.28, .20, .17), .6, 0, .8)
    a = np.linspace(-2.6, -.54, 24)
    A = famille("ancre", [tube([(0, 0, 0), (0, 0, 1.5)], .07, an), tube(np.stack([.72 * np.cos(a), 0 * a, .62 + .72 * np.sin(a)], 1), .075, an), tube([(-.35, 0, 1.25), (.35, 0, 1.25)], .05, an), rond(.14, .035, an)])
    A.children[-1].matrix_basis = Matrix.Translation((0, 0, 1.62)) @ rot(90, 0, 0).to_4x4()
    A.matrix_world = mat4((-1.9, 3.4, .1), rot(0, 28, 25), 1.25)
    pb = panneau_bois()
    pb.matrix_world = mat4((1.42, 1.15, 0), rot(0, 3, 0), 1.12)
    b, ca, po = toi(), canape(), Poulpe()
    chapeau(b)
    co = tube(np.zeros((30, 3)) + np.arange(30)[:, None], .022, uni("corde_m", (.92, .80, .55), .8), cotes=8)
    cer = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    F = Fumee(70, (.90, .68, .46), .45, .3, 1.5, g=3)
    K = 2.1
    c = Camera(32)

    def image(t):
        vit = 1.05
        mv = LI(t, 0, doute - .1) + 0
        # il avance, s'arrête pour poser sa question, puis repart
        x = -.95 + vit * (min(t, doute) + max(0, t - 2.35) * 1.15)
        m = 1 - SS(t, doute - .1, doute + .1) * (1 - SS(t, 2.3, 2.45))
        ph = t * 9.5
        s1, s2 = math.sin(ph), math.sin(ph + math.pi)
        pi = lambda s_, q: (q * .075, .19 * s_ * m, -.33 + .10 * max(0, math.cos(ph + (0 if q < 0 else math.pi))) * m)
        corps = V(x, -.1, .392 * K + .05 * abs(math.cos(ph)) * m)
        v = SS(t, doute, doute + .22)
        v2 = SS(t, 2.25, 2.45)
        vu = v * (1 - v2)
        R = rot(0, 9 * m, 0) @ rot(0, 0, -90 - 62 * vu)
        mn = mele(((-.10, .10, .22), (.10, -.06, .24), pi(s1, -1), pi(s2, 1)), ((-.15, .18, .30), (.30, .18, .40), (-.075, 0, -.33), (.075, .02, -.33)), vu)
        b.pose(corps, R, K, mn, bouche=.18 + .45 * vu * abs(math.sin(t * 11)), yeux=.95 + .35 * vu, regard=(.3 * vu, .1), sourcil=.1 + .7 * vu, tete=(-2, 9 * vu, 0))
        h = np.array(R @ Vector(mn[0])) * K + corps
        xc = x - 2.55
        ca.matrix_world = mat4((xc, -.05, .36 * K + .02 * math.sin(t * 30) * m), rot(0, -2, 0) @ rot(0, 0, 180 + 90 - 62), K)
        po.pose(mat4((xc + .05, -.02, .36 * K - .17), rot(0, 0, 180 + 90 - 62 + 8 * math.sin(t * 2)), .95), t, yeux=.75, regard=(.3, .1), leve=(1,), bouche=.2)
        ac = V(xc + 1.05, -.35, .36 * K - .35)
        u = np.linspace(0, 1, 30)
        Pc = ac + (h - ac) * u[:, None] + V(0, 0, -1) * (.10 + .30 * vu) * np.sin(u * np.pi)[:, None]
        Tn = np.gradient(Pc, axis=0)
        Tn /= np.linalg.norm(Tn, axis=1)[:, None]
        U = np.cross(Tn, [0, 1.0, 0])
        U /= np.linalg.norm(U, axis=1)[:, None]
        W = np.cross(Tn, U)
        bouge(co, (Pc[:, None] + .022 * (np.cos(cer)[None, :, None] * U[:, None] + np.sin(cer)[None, :, None] * W[:, None])).reshape(-1, 3))
        F.jet((xc - .6, -.3, .08), (-.9, -.1, .35), t, 1.0, .06, .40, .6 * m + .05, .5)
        cx = x - .55
        pose_cam(c, t, (0, (cx - .6, -8.6, 2.1), (cx - .25, 0, 1.55)), (doute, (cx + .2, -7.9, 1.9), (cx + .05, 0, 1.55)), (2.35, (cx + .8, -6.8, 1.8), (cx + .55, 0, 1.60)), (d, (cx + .7, -7.6, 1.8), (cx + .55, 0, 1.55)))
        bpy.context.view_layer.update()
        return dict(panneau=tuple(pb.matrix_world @ Vector((.1, -.1, 2.05))), toi=tuple(corps + V(0, 0, 1.3)))
    return image


def creme(d, mois=(1.85, 2.85)):
    """Bronzette de six mois : la crème, puis le coup de soleil."""
    rendu(.34)
    ciel(sol=(-.18, .85, .52), zenith=(.95, .30, .04), horizon=(1.0, .70, .22), bas=(.60, .38, .20), nuages=0, force=1.05, halo=1.2, ambiance=.8)
    soleil((.40, .30, -.62), 4.6, (1, .88, .66), .02)
    soleil((-.55, .35, -.30), 1.2, (1, .74, .50), .3)
    desert("plage_s", mont=5.0, g=11, br=((1.0, .66, .24), 60, .85))
    r = np.random.default_rng(2)
    deco_mer([(x, y, 0) for x, y in zip(r.uniform(-7, 7, 40), r.uniform(-2.6, 10, 40)) if not (abs(x) < 2.3 and -1.5 < y < 1.2)], 4)
    so = sphere((1.5, 30, 14.0), 4.3, brille("soleil_g", (1, .80, .22), 2.6), s=64)
    ha = [halo(3.4, 11.0, (1, .72, .18), 1.5, .95)]
    for o in ha:
        o.location, o.rotation_euler = (1.5, 30.0, 14.0), (math.radians(90 + 19), 0, 0)
    b, ca, po = toi(), canape(), Poulpe()
    L = lunettes(b)
    bl = uni("creme_b", (.98, .98, .96), .35, Coat_Weight=.3)
    N = [sphere((0, 0, 0), .030, bl, s=18)]                                    # crème : nez, joues, front
    N[0].parent, N[0].location, N[0].scale = b.tete, (0, .152, .134), (1.1, .9, 1.0)
    for x, z, k in ((-.095, .105, .75), (.095, .105, .75), (0, .255, .9)):
        o = sphere((0, 0, 0), .036, bl, s=18)
        q = V(x, 0, z - .15)
        y = math.sqrt(max(0, .148 ** 2 - q[0] ** 2 - q[2] ** 2))
        o.parent, o.location, o.scale = b.tete, (x, y, z), (1.3 * k, .35, .6 * k)
        N.append(o)
    fl = famille("flacon", [revolution([(0, 0), (.075, 0), (.085, .03), (.085, .20), (.05, .25), (0, .25)], uni("orange_f", (1, .42, .02), .3, Coat_Weight=.5), cotes=32), revolution([(0, .25), (.035, .25), (.03, .31), (0, .31)], bl, cotes=20), revolution([(.087, .07), (.087, .15)], uni("bande_f", (1, .92, .30), .4), cotes=32)])
    F = Fumee(60, (.97, .96, .94), .42, .5, 1.6, g=7)
    jet = Points("giclee", 50, bl)
    jk = r.random((50, 3))
    for o in po.Y + po.Pu:
        pass
    K = 2.35
    c = Camera(32)

    def image(t):
        R = rot(0, 0, 180 + 8)
        p = V(-.25, 0, .36 * K)
        ca.matrix_world = mat4(p + V(.25, 0, 0), R, K)
        g = SS(t, .35, .55) * (1 - SS(t, 1.35, 1.6))                            # il s'étale de la crème
        fr = .025 * math.sin(t * 22) * g
        al = SS(t, 1.45, 1.8)                                                  # puis s'allonge, bras derrière la tête
        cu = LI(t, *mois)                                                      # le temps file : il cuit
        m = mele(((-.20, .17, .10), (.16, .24, .14), (-.09, .30, -.16), (.09, .30, -.16)), ((-.055 + fr, .215, .345 + fr), (.18, .24, .12), (-.09, .30, -.16), (.09, .30, -.16)), g)
        m = mele(m, ((-.25, -.05, .44), (.25, -.05, .44), (-.07, .36, -.10), (.11, .37, -.06)), al)
        b.pose(p, R @ rot(5 * al, 0, 0), K, m, bouche=.18 + .25 * al - .25 * SS(t, mois[1] - .3, mois[1]), yeux=1, regard=(0, 0), sourcil=.0 + .7 * SS(t, mois[1] - .3, mois[1]), tete=(-6 - 6 * al, 5 * math.sin(t * 2) * (1 - cu), 0))
        ro = SS(cu, .05, .95)
        b.couleur(tuple(MIX(V(.80, .47, .30), V(.93, .035, .02), ro)), quoi="peau")
        for i, o in enumerate(N):
            k = BACK(LI(t, .50 + .12 * i, .68 + .12 * i))
            o.scale = tuple(x * max(k, .001) for x in ((1.1, .9, 1.0), (.97, .26, .45), (.97, .26, .45), (1.17, .32, .54))[i])
        for o in L:                                                            # les lunettes tombent sur son nez
            o.location.z = {0: .172, 1: .172, 2: 0}[L.index(o)] + 1.6 * (1 - SS(t, 1.45, 1.72))
            o.hide_render = bool(t < 1.45)
        q = np.array(R @ Vector(mele(m, m, 0)[1])) * K + p
        w = 1 - al
        fl.matrix_world = mat4(MIX(V(1.05, -.55, .02), q + V(0, -.10, -.02), w), rot(0, -30 * w, 0), 1.9)
        a = (jk[:, 0] + t * 3) % 1
        jet.pose(np.stack([q[0] - .10 - .55 * a + .05 * jk[:, 1], q[1] - .12 + .1 * jk[:, 2], q[2] + .55 + .30 * a - .5 * a * a], 1), .018 * (.5 + jk[:, 1]) * (.12 < t < .48))
        po.pose(mat4((.92, .02, .36 * K - .18), rot(0, 0, 180 - 8 + 6 * math.sin(t * 2)), .95), t, yeux=.9 - .55 * al + .9 * SS(t, mois[1] - .25, mois[1]), regard=(-.5, .3), leve=(5, 2), bouche=.25)
        h = np.array(b.tete.matrix_world.translation) if False else p + np.array(R @ Vector((0, 0, .62))) * K
        F.jet(h + V(0, 0, .15), (.05, 0, .9), t, 1.1, .05, .30, .9 * ro, .30)
        so.scale = (1 + .02 * math.sin(t * 8),) * 3
        for i, o in enumerate(ha):
            o.scale = (1 + .03 * math.sin(t * 6 - i),) * 3
        pose_cam(c, t, (0, (-.35, -6.0, 1.6), (-.02, 0, 1.85)), (1.35, (-.3, -5.7, 1.6), (-.05, 0, 1.85)), (mois[0], (.1, -7.6, 1.55), (.05, 0, 2.15)), (d, (.25, -7.0, 1.55), (.05, 0, 2.05)))
        return dict(toi=tuple(h), soleil=(1.5, 30, 14.0))
    return image


def lune(d):
    """La nuit de six mois ; la Lune se lève. Vus de dos : toi et le poulpe."""
    rendu(.42)
    Cosmos(haut=(.008, .014, .075), bas=(.05, .16, .42), voile=(.16, .08, .40), amb=(.30, .42, .80), force=.34, etoiles=1.2)
    soleil((.10, -.85, -.42), 2.6, (.62, .78, 1.0), .03)
    soleil((-.5, .6, -.35), .9, (.35, .50, 1.0), .3)
    desert("nuit", mont=3.2, g=17, br=((.10, .24, .52), 60, .85))
    L = Lune(6.2)
    q = next(x for x in L.o.data.materials[0].node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    L.o.data.materials[0].node_tree.links.new(q.inputs["Base Color"].links[0].from_socket, q.inputs["Emission Color"])
    q.inputs["Emission Strength"].default_value = 1.15
    L.o.rotation_euler = (.3, 0, .5)
    s_ = soleil((-.35, .90, -.10), 2.6, (1, .95, .82), .01)
    ha = [halo(6.1, 13.0, (.50, .72, 1), 1.1, .75)]
    r = np.random.default_rng(12)
    deco_mer([(x, y, 0) for x, y in zip(r.uniform(-7, 7, 34), r.uniform(-1.8, 12, 34)) if abs(x) > 2.0 or y > 2], 4)
    b, ca, po = toi(), canape(), Poulpe()
    K = 2.1
    lampe((-2.6, -3.0, 3.2), 150, (1, .72, .42), .6)
    c = Camera(34)

    def image(t):
        z = 8.4 + 3.4 * SS(t, 0, d)
        L.o.location = (.5, 34, z)
        for o in ha:
            o.location, o.rotation_euler = (.5, 34.5, z), (math.pi / 2, 0, 0)
        p = V(-.1, 0, .36 * K)
        R = rot(0, 0, 14)
        ca.matrix_world = mat4(p + V(.1, 0, 0), R, K)
        g = SS(t, .95, 1.2)                                                    # il montre la Lune du doigt
        b.pose(p + np.array(R @ Vector((-.27, -.24, .405))) * K, R, K, mele(ASSIS, ((-.19, .17, .01), (.22, .22, .50), (-.09, .30, -.16), (.09, .30, -.16)), g), tete=(-14 * SS(t, .2, .7), 6, -22 * (1 - g)), yeux=1.2)
        po.pose(mat4(p + np.array(R @ Vector((.32, -.24, .315))) * K, R @ rot(0, 0, -6), .95), t, regard=(0, .8), leve=(1,) if t > 1.2 else ())
        u = t / d
        c.pose((.5 - .4 * u, -7.6 + .5 * u, 2.0), (.1, 0, 2.55 + .15 * u), focale=34)
        return dict(lune=(.5, 34, z))
    return image


# ------------------------------------------------------------------ 17 : la Lune freine, puis relance
class Visage:
    """Yeux, sourcils et bouche à coller sur une boule de rayon 1 (devant = −y)."""

    def __init__(self, nom="vis"):
        bl, no, bo = uni(nom + "b", (.97, .97, .95), .12, Coat_Weight=.5), uni(nom + "n", (.01, .01, .012), .1), uni(nom + "r", (.30, .03, .05), .5)
        self.e = lier(bpy.data.objects.new(nom, None))
        self.Y = [sphere((s * .33, -.86, .18), .23, bl, s=32) for s in (-1, 1)]
        self.P = [sphere((s * .33, -1.06, .18), .115, no, s=24) for s in (-1, 1)]
        self.S = [fuseau([(-.20, 0, 0), (0, 0, .05), (.20, 0, 0)], [.045, .06, .045], [.045, .06, .045], uni(nom + "s", (.10, .10, .13), .7)) for _ in range(2)]
        self.B = sphere((0, -.93, -.34), .17, bo, s=28)
        for o in [*self.Y, *self.P, *self.S, self.B]:
            o.parent = self.e

    def pose(self, M, regard=(0, 0), effort=0.0, bouche=.4):
        self.e.matrix_world = M
        for s, y, q, w in zip((-1, 1), self.Y, self.P, self.S):
            y.scale = (1, .6, 1.1 - .35 * effort)
            q.location, q.scale = (s * .33 + .08 * regard[0], -1.0, .18 + .08 * regard[1]), (1, .5, 1 - .15 * effort)
            w.location, w.rotation_euler = (s * .33, -1.02, .50 - .10 * effort), (0, s * (-.25 + .75 * effort), 0)
        self.B.scale = (1.0 - .2 * bouche + .4 * effort, .45, .25 + .7 * bouche)


def relance(d, tour_=1.75, tire_=2.05):
    """Vue d'en haut : d'abord la Lune traîne derrière et freine ; puis la Terre est arrêtée, et la Lune la remorque."""
    espace_bleu(.5, haut=(.03, .012, .14), bas=(.10, .08, .38), voile=(.34, .10, .36))
    r = 1.62
    g1, g2 = Globe(r, nl=180), GlobeSec(r, nl=180)
    g2.sec(1)
    l = Lune(.66)
    Vi = Visage("vl")
    ga = [sphere((0, 0, 0), .17, uni("gant", (.97, .97, .96), .5), s=24) for _ in range(2)]
    co = tube(np.zeros((60, 3)) + np.arange(60)[:, None], .035, uni("corde_l", (.98, .78, .36), .6, emission=.25), cotes=10)
    cer = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    pi = famille("piton", [tube([(0, 0, -.1), (0, 0, .24)], .06, uni("piton", (.90, .05, .03), .3, Coat_Weight=.5)), sphere((0, 0, .27), .11, uni("piton", (.90, .05, .03), .3, Coat_Weight=.5), s=24)])
    tr = Tour((.55, .26, .10))
    ro, ve = brille("fl_r", (1, .03, .015), 1.3), brille("fl_v", (.03, .85, .12), 1.2)
    f2 = anneau_fleche(r * 1.34, ve, 2.45, 4.35, .075)
    f1 = anneau_fleche(r * 1.34, ro, 2.75, 4.65, .075)
    a1 = 2.72
    f1.children[1].matrix_basis = Matrix.Translation((r * 1.34 * math.cos(a1), r * 1.34 * math.sin(a1), 0)) @ Vector((math.sin(a1), -math.cos(a1), 0)).to_track_quat("Z", "Y").to_matrix().to_4x4()
    E = Points("etinc", 130, brille("etinc", (1, .70, .2), 9))
    ek = np.random.default_rng(2).random((130, 4))
    Q = rot(52, 0, 0)                                                         # on regarde le pôle Nord d'en haut
    D_ = 2.78
    c = Camera(32)

    def image(t):
        un = t < tour_
        # angles (sens direct = sens de rotation de la Terre)
        if un:
            a_t = 4.6 * (t - .28 * t * t / 1.0 * .62)                         # elle ralentit
            a_l = math.radians(8 + 8 * t)
            cr = a_l + .66 + .08 * math.sin(t * 9)                             # la corde accroche le bourrelet, en avance sur la Lune
        else:
            e = max(0, t - tire_)
            a_l = math.radians(14 + 36 * (1 - math.exp(-1.3 * max(0, t - tour_))) + 10 * max(0, t - tour_))
            a_t = .75 * max(0, e - .18) ** 1.5
            cr = math.radians(-14) + a_t
        for g, v in ((g1, un), (g2, not un)):
            for o in g.e.children:
                o.hide_render = not v
        g1.pose((0, 0, 0), 90, 0, 0, R=Q @ rot(0, 0, math.degrees(a_t) - 60))
        g2.pose((0, 0, 0), 90, 0, 0, R=Q @ rot(0, 0, math.degrees(a_t) - 60))
        bob = .05 * math.sin(t * 8)
        pl = np.array(Q @ Vector((D_ * math.cos(a_l), D_ * math.sin(a_l), 0)))
        ef = SS(t, .1, .5) if un else SS(t, tire_ - .1, tire_ + .25)
        l.o.matrix_world = mat4(pl + V(0, 0, bob), rot(10, 0, 20))
        sens = 1 if un else -1
        Vi.pose(mat4(pl + V(0, 0, bob), rot(0, 8 * math.sin(t * 7) * ef, 12 if pl[0] > 0 else -12), .66), regard=(-.8 if un else -.3 + 1.0 * (pl[0] < 0), -.2), effort=ef, bouche=.25 + .5 * ef)
        dc = Q @ Vector((math.cos(cr), math.sin(cr), 0))
        pc = np.array(dc) * r
        pi.matrix_world = Matrix.Translation(Vector(pc)) @ dc.to_track_quat("Z", "Y").to_matrix().to_4x4()
        ac = np.array(dc) * (r + .27)
        # la corde va du piton aux mains de la Lune
        v = pl + V(0, 0, bob) - ac
        n_ = np.linalg.norm(v)
        m1 = ac + v / n_ * (n_ - .86)
        m2 = ac + v / n_ * (n_ - .60) + V(0, -.45, -.18)
        m1 = m1 + V(0, -.25, 0)
        ga[0].location, ga[1].location = m1, m2
        u = np.linspace(0, 1, 60)
        mou = (.05 if un else .55 * (1 - SS(t, tour_, tire_ + .12)))
        P = ac + (m1 - ac) * u[:, None] + (V(0, -.3, -1) * mou + V(0, 0, .02 * math.sin(t * 50)) * ef) * np.sin(u * np.pi)[:, None]
        k = u > .88
        P[k] = MIX(P[k], m2, ((u[k] - .88) / .12)[:, None])
        Tn = np.gradient(P, axis=0)
        Tn /= np.linalg.norm(Tn, axis=1)[:, None]
        U = np.cross(Tn, [.1, 1.0, .05])
        U /= np.linalg.norm(U, axis=1)[:, None]
        W = np.cross(Tn, U)
        bouge(co, (P[:, None] + .038 * (np.cos(cer)[None, :, None] * U[:, None] + np.sin(cer)[None, :, None] * W[:, None])).reshape(-1, 3))
        # la tour Eiffel (48° N) montre si ça tourne
        a = a_t + 1.0 - math.radians(60) - (.9 if un else 1.1)
        dt = Q @ Vector((math.cos(math.radians(48)) * math.cos(a), math.cos(math.radians(48)) * math.sin(a), math.sin(math.radians(48))))
        tr.pose(Matrix.Translation(Vector(dt) * r * .99) @ dt.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((.85, .85, .85, 1)), 0 if un else 1.1)
        for f, v_, s_ in ((f1, un, -1), (f2, (not un) and t > tire_ + .1, 1)):
            for o in f.children:
                o.hide_render = not v_
            kb = BACK(LI(t, .15, .45)) if un else BACK(LI(t, tire_ + .1, tire_ + .4))
            f.matrix_world = (Q @ rot(0, 0, 10 * math.sin(t * 5) * 1.0 + s_ * 6)).to_4x4() @ Matrix.Diagonal((kb + .001,) * 3 + (1,))
        # étincelles de freinage au piton
        ag = (ek[:, 0] + t * 3) % 1
        tg = np.array(Q @ Vector((-math.sin(cr), math.cos(cr), 0)))
        E.pose(pc + tg * (1.1 * ag * (.4 + ek[:, 1]))[:, None] + (ek[:, 1:4] - .5) * .5 * ag[:, None] + np.array(dc) * .05, (.012 + .02 * ek[:, 3]) * (1 - ag) * (un and t > .25) * (1 - SS(t, 1.3, tour_)))
        u = t / tour_ if un else (t - tour_) / (d - tour_)
        if un:
            c.pose((.70 - .3 * u, -9.9 + .5 * u, .6), (.55, 0, -.05), focale=32)
        else:
            c.pose((.2 - .3 * u, -10.2 + .5 * u, .6), (.26 - .3 * u, 0, .25), focale=32, tremble=.5 * math.exp(-3 * max(0, t - tire_)) * (t > tire_), t=t)
        return dict(lune=tuple(pl), terre=(0, 0, r), fl=(0, -r, -1))
    return image


# ------------------------------------------------------------------ 18 : il attend
def barbe(b, n=60, nc=30):
    """Barbe blanche accrochée au menton ; pose(k) : longueur 0..1."""
    m = Mat("barbe")
    q = m.attr("fil", True)
    f = m.bruit(m.n("Mapping", q, Scale=(16, 1.2, 1)), 1.0, 4, .6, .4)
    m.fin(m.principe(m.melange(m.plage(f, .3, .7), (.62, .64, .70), (.97, .97, .98)), .8, normale=relief_(m, f, .7, .03), emission=(.9, .92, 1), force=.10))
    o = maillage("barbe", np.zeros((n * (nc + 1), 3)), grille(nc + 1, n), m.m, vects=("fil",))
    o.parent = b.racine
    a = np.linspace(0, 2 * np.pi, nc + 1)
    from scipy.interpolate import PchipInterpolator, CubicSpline
    C_ = CubicSpline([0, .16, .36, .55, .75, 1], [(0, .125, .385), (0, .20, .25), (0, .235, .10), (0, .335, -.06), (.03, .47, -.27), (.34, .74, -.335)])
    L_ = PchipInterpolator([0, .1, .3, .55, .8, 1], [.085, .155, .185, .145, .085, .008])

    def pose(k, t):
        s = np.linspace(0, 1, n)
        k = max(k, .02)
        C = C_(s * k)
        w = L_(s) * (.35 + .65 * min(1, k * 1.4))
        C[:, 0] += .012 * np.sin(s * 9 + t * 3) * s
        Tn = np.gradient(C, axis=0)
        Tn /= np.linalg.norm(Tn, axis=1)[:, None]
        U = np.cross(Tn, np.cross([1.0, 0, 0], Tn))
        U = np.tile([1.0, 0, 0], (n, 1)) - Tn * Tn[:, :1]
        U /= np.linalg.norm(U, axis=1)[:, None]
        W = np.cross(Tn, U)
        bo = 1 + .11 * np.sin(a[None] * 7 + 3 + 5 * s[:, None]) * (.3 + s[:, None]) + .05 * np.sin(s[:, None] * 26 + 2 * a[None])
        P = C[:, None] + w[:, None, None] * bo[..., None] * (np.cos(a)[None, :, None] * U[:, None] + .36 * np.sin(a)[None, :, None] * W[:, None])
        bouge(o, P.reshape(-1, 3), fil=np.stack([np.repeat(np.cos(a)[None] , n, 0), np.repeat((s * k * 2)[:, None], nc + 1, 1), np.repeat(np.sin(a)[None], n, 0)], -1).reshape(-1, 3))
    return o, pose


def attend(d, pousse=(.25, 1.55)):
    """Retour au sommet du monde. Des millions d'années plus tard : la barbe, et la Terre qui repart tout doucement."""
    espace_bleu(.5)
    r = 5.2
    g = GlobeSec(r, nl=240)
    g.sec(.92)
    b, ca, po = toi(), canape(), Poulpe()
    K = 2.35
    for i in range(26):                                                       # cheveux blancs à la fin
        pass
    ba, pb = barbe(b)
    bp = fusion([fuseau([(0, .27, .30), (0, .34, .16), (0, .36, .02)], [.09, .11, .015], [.05, .06, .012], uni("barbe_p", (.95, .95, .97), .8), haut=(0, 1, 0))], "barbe_poulpe")
    bp.parent = po.e
    tr = Tour()
    l = Lune(1.15)
    la = metal("laiton_s", (.95, .62, .20), .25)
    vr = Mat("verre_s")
    f = vr.n("LayerWeight", .4, sortie=1)
    vr = vr.fin(vr.n("MixShader", vr.math("ADD", .08, vr.math("MULTIPLY", f, .6), borne=True), vr.n("BsdfTransparent", (.95, 1, 1)), vr.n("BsdfGlossy", (1, 1, 1), .05)))
    sb = uni("sable_s", (.98, .66, .22), .8, emission=.15)
    S = famille("sablier", [revolution([(0, -.50), (.30, -.50), (.30, -.44), (0, -.44)], la, cotes=36), revolution([(0, .44), (.30, .44), (.30, .50), (0, .50)], la, cotes=36), revolution([(.24, -.44), (.24, -.26), (.03, 0), (.24, .26), (.24, .44)], vr, cotes=40), revolution([(0, -.44), (.22, -.44), (.16, -.30), (0, -.20)], sb, cotes=32), revolution([(0, .02), (.05, .04), (.12, .12), (0, .10)], sb, cotes=32), tube([(0, 0, .04), (0, 0, -.25)], .010, sb, cotes=6)] + [tube([(.265 * math.cos(q), .265 * math.sin(q), -.46), (.265 * math.cos(q), .265 * math.sin(q), .46)], .018, la, cotes=8) for q in (.8, 2.9, 5.0)])
    c = Camera(30)
    ax = Vector((0, math.cos(math.radians(8)), math.sin(math.radians(8))))
    me = b.L

    def image(t):
        u = t / d
        a = .10 * SS(t, .9, d) ** 1.5 * 1.3                                    # elle repart, tout doucement
        g.pose((0, 0, -r), 8, -25, 0, R=Matrix.Rotation(a, 3, ax))
        p, R = sur(a - .03, r, -1.3)
        h = np.array(R @ Vector((0, 0, .36 * K)))
        R2 = R @ rot(0, 0, 180)
        ca.matrix_world = mat4(p + h, R2, K)
        k = LI(t, *pousse)
        cl = 1.0 if not (1.75 < t < 1.87) else .08
        b.pose(p + h + np.array(R @ Vector((-.42, 0, 0))), R2, K, ((-.30, .10, .08), (-.02 + .0, .24, .40) if False else (.19, .17, .01), (-.09, .30, -.16), (.09, .30, -.16)), bouche=.10 + .30 * SS(t, 1.9, 2.15), yeux=(1.0 - .45 * k) * cl + .35 * SS(t, 1.85, 2.0), regard=(.6 * math.sin(t * 1.3), .1), sourcil=.2 - .4 * k + .8 * SS(t, 1.85, 2.05), tete=(3 - 6 * SS(t, 1.85, 2.05), 7 * (1 - SS(t, 1.8, 2.0)), 0))
        b.couleur(tuple(MIX(V(.10, .04, .015), V(.93, .93, .95), SS(k, .1, .7))), quoi="cheveux") if "cheveux" in b.mats else None
        for n_ in b.L:
            if n_.startswith("meche0"):
                q = next(x for x in b.L[n_].data.materials[0].node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs
                q["Base Color"].default_value = (*MIX(V(.10, .04, .015), V(.93, .93, .95), SS(k, .1, .7)), 1)
        pb(.05 + .95 * OUT(k) ** 1.1, t)
        po.pose(mat4(p + h + np.array(R @ Vector((.62, .02, -.18))), R2 @ rot(0, 0, 8), .98), t * .6, yeux=.55 * cl + .4 * SS(t, 1.85, 2.0), regard=(-.4, 0), bouche=.1)
        bp.scale = (1, 1, 1) if k > .15 else (.001,) * 3
        bp.location = (0, .0, 0)
        q, Q = sur(a + .29, r, -2.0)
        S.matrix_world = mat4(q + np.array(Q @ Vector((0, 0, .50))), Q @ rot(0, 0, 25), 1.05)
        q, Q = sur(a + .33, r, 1.3)
        tr.pose(mat4(q, Q, 3.3), 1.2)
        an = -2.0 + 2.6 * u                                                    # la Lune passe
        l.o.location = (3.9 * math.sin(an), 7.5, 3.4 + 1.6 * math.cos(an))
        pose_cam(c, t, (0, (-.25, -8.4, 1.9), (-.05, 0, 1.15)), (d, (.0, -9.1, 1.8), (.0, 0, .95)))
        return dict(toi=tuple(p + h + V(-.4, 0, 1.4)))
    return image


ORDRE = dict(stop=1, paris=2, avion=3, souffle=4, mer=5, pole=6, radio=(6, 2.8), retombe=7, bosse=8, coule=9, france_=10, emerge=11, anneau=(11, 2.75), marche=12, creme=13, lune=14, relance=15, attend=16)

SCENES = {k: globals().get(k) for k in ORDRE}
