"""Un trou à travers la Terre. Le puits suit toujours l'axe z du décor ; la Terre est coupée en deux, la moitié avant (y < 0) est ôtée.
Une unité ≈ 640 km ; le bonhomme et le puits sont des jouets, énormes par rapport à la Terre (c'est dit à l'image : pas à l'échelle)."""
import os
from base import *
from base import image as texture
from perso import *

R, W = 10.0, 1.12                                                            # rayon de la Terre, demi-largeur du puits
ORANGE, ARGENT = (.0, .52, .56), (.80, .82, .86)
COUPES = dict(saut=(0, 3.66), ocean=(3.66, 7.72), espagne=(7.72, 10.62), tourne=(10.62, 15.2), pole=(15.2, 17.5), air=(17.5, 21.95),
              vite=(21.95, 26.85), chaud=(26.85, 30.35), combi=(30.35, 32.5), centre=(32.5, 37.0), remonte=(37.0, 40.72), glace=(40.72, 46.34),
              jaillit=(46.34, 52.02), balance=(52.02, 55.0), fin=(55.0, 58.0))


def fond(haut=(.055, .20, .52), bas=(.010, .035, .12), force=1.0, etoiles=True):
    bpy.context.scene.view_settings.look = "AgX - Punchy"
    bpy.context.scene.view_settings.exposure = .60
    m = Mat("ciel", monde=True)
    v = m.n("TexCoord", sortie=0)
    z = m.n("SeparateXYZ", v, sortie=2)
    c = m.rampe(m.plage(z, -.9, .9, lisse=False), (0, bas), (1, haut))
    if etoiles:
        e = m.n("TexVoronoi", Vector=v, Scale=70.0, sortie=0)
        k = m.math("MULTIPLY", m.plage(e, .10, .03), m.plage(m.n("TexNoise", Vector=v, Scale=9.0, sortie=0), .5, .7))
        vu = m.n("LightPath", sortie=0)
        c = m.melange(m.math("MULTIPLY", k, vu), c, (1.6, 1.8, 2.2))
    a = m.n("Background", c, force)
    b = m.n("Background", (.42, .55, .80), .75)                              # lumière d'ambiance, plus claire que le fond vu
    m.t.links.new(m.n("MixShader", m.n("LightPath", sortie=0), b, a), m.sortie.inputs[0])


def lumieres(coeur=150, soleil_=4.2):
    soleil((.55, .75, -.75), soleil_, (1.0, .93, .82), .12)
    soleil((-.8, .5, -.1), 1.2, (.55, .75, 1.0), .4)
    if coeur:
        return lampe((0, -2.6, 0), coeur, (1.0, .50, .14), 1.2)


# ------------------------------------------------------------------ géographie
_carte = None


def carte():
    global _carte
    if _carte is None:
        im = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "terre_carte.png"))
        im.colorspace_settings.name = "Non-Color"
        a = np.zeros(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(a)
        _carte = im, a.reshape(im.size[1], im.size[0], 4)
    return _carte


def lit(g):
    a = carte()[1]
    la, lo = np.arcsin(np.clip(g[..., 2], -1, 1)), np.arctan2(g[..., 1], g[..., 0])
    j, i = (la / np.pi + .5) * a.shape[0], (lo / 2 / np.pi + .5) * a.shape[1]
    return a[np.clip(j.astype(int), 0, a.shape[0] - 1), i.astype(int) % a.shape[1]]


def dir_(la, lo):
    la, lo = math.radians(la), math.radians(lo)
    return V(math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))


def repere(la, lo, tour=0.0):
    """Matrice 3 × 3 : direction du décor → direction géographique, l'axe z du décor pointant vers (la, lo)."""
    z = dir_(la, lo)
    n = V(0, 0, 1) if abs(la) < 89 else V(1, 0, 0)
    x = np.cross(n, z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    a = math.radians(tour)
    x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
    return np.stack([x, y, z], 1)


def mat_surface():
    m = Mat("surface")
    g = m.n("VectorMath", m.attr("geo", True), props={"operation": "NORMALIZE"})
    x = m.n("SeparateXYZ", g, sortie=None).outputs
    u = m.math("ADD", m.math("DIVIDE", m.math("ARCTAN2", x[1], x[0]), 2 * math.pi), .5)
    v = m.math("ADD", m.math("DIVIDE", m.math("ARCSINE", x[2]), math.pi), .5)
    k = m.t.nodes.new("ShaderNodeTexImage")
    k.image, k.interpolation, k.extension = carte()[0], "Cubic", "REPEAT"
    m.met(k.inputs[0], m.n("CombineXYZ", u, v, 0.0))
    c = m.n("SeparateColor", k.outputs[0], sortie=None).outputs
    b1, b2 = m.bruit(g, 34.0, 5, .6), m.bruit(g, 9.0, 4)
    sd = m.math("ADD", c[0], m.math("MULTIPLY", m.math("SUBTRACT", b1, .5), .16))
    terre = m.plage(sd, .49, .515)
    vert = m.melange(m.plage(b2, .35, .65), (.035, .17, .022), (.13, .36, .05))
    vert = m.melange(m.plage(b1, .5, .72), vert, (.025, .11, .025))
    sol = m.melange(m.plage(m.math("ADD", c[1], m.math("MULTIPLY", m.math("SUBTRACT", b1, .5), .5)), .35, .65), vert, (.74, .46, .17))
    sol = m.melange(m.plage(sd, .56, .52), sol, (.80, .62, .34))
    glace = m.plage(m.math("ADD", c[2], m.math("MULTIPLY", m.math("SUBTRACT", b1, .5), .5)), .45, .55)
    eau = m.melange(m.plage(sd, .20, .50), (.004, .065, .27), (.02, .42, .55))
    cc = m.melange(terre, eau, sol)
    cc = m.melange(glace, cc, (.86, .92, .98))
    rug = m.math("ADD", .13, m.math("MULTIPLY", m.math("MAXIMUM", terre, glace), .6))
    n = m.n("Bump", Strength=.55, Distance=.16, Height=m.math("ADD", m.math("MULTIPLY", terre, 1.0), m.math("MULTIPLY", b1, m.math("ADD", .12, m.math("MULTIPLY", terre, .6)))), sortie=0)
    f = m.math("POWER", m.n("LayerWeight", .25, sortie=1), 2.0)               # liseré d'atmosphère
    return m.fin(m.principe(cc, rug, normale=n, emission=m.melange(f, (0, 0, 0), (.16, .5, 1.0)), force=.55))


def mat_coupe(vif=1.0):
    """Les couches, selon la distance au centre : croûte, manteau, noyau liquide, graine."""
    m = Mat("coupe")
    p = m.n("NewGeometry", sortie=0)
    r = m.n("VectorMath", m.n("VectorMath", p, (1, 0, 1), props={"operation": "MULTIPLY"}), props={"operation": "LENGTH"}, sortie=1)
    b = m.bruit(p, .55, 5, .6, 1.2)
    b2 = m.bruit(p, 2.6, 4, .6)
    r = m.math("ADD", r, m.math("MULTIPLY", m.math("SUBTRACT", b2, .5), .16))
    k = m.math("DIVIDE", r, R)
    man = m.melange(m.plage(k, .56, .96), (.62, .055, .006), (.20, .022, .010))
    man = m.melange(m.plage(b, .42, .68), man, m.melange(m.plage(k, .56, .96), (.85, .14, .010), (.34, .050, .016)))
    noy = m.melange(m.plage(b, .35, .65), (.95, .22, .008), (1.0, .42, .02))
    gr = m.melange(m.plage(b2, .3, .7), (1.0, .66, .12), (1.0, .88, .42))
    cr = m.melange(m.plage(b2, .4, .6), (.20, .11, .06), (.32, .20, .11))
    c = m.melange(m.plage(k, .193, .20), gr, noy)
    c = m.melange(m.plage(k, .543, .553), c, man)
    c = m.melange(m.plage(k, .955, .962), c, cr)
    e = m.rampe(k, (0, (1, 1, 1)), (.19, (.92, .92, .92)), (.21, (.55, .55, .55)), (.54, (.40, .40, .40)), (.56, (.13, .13, .13)), (.95, (.015, .015, .015)))
    ombre = m.plage(m.attr("creux"), 0, 1, 1.0, .42)                          # le fond du puits est plus sombre
    n = m.n("Bump", Strength=.5, Distance=.12, Height=m.math("ADD", b2, m.math("MULTIPLY", b, .6)), sortie=0)
    return m.fin(m.principe(m.melange(.42, m.melange(ombre, (.05, .008, .004), c), (0, 0, 0)), .72, normale=n, emission=c, force=m.math("MULTIPLY", m.math("MULTIPLY", e, .62 * vif), ombre)))


class Terre:
    """coupe=True : la moitié avant est ôtée et l'on voit les couches ; sinon planète entière, percée aux deux bouts."""

    def __init__(self, la=46, lo=2, tour=0, coupe=True, nl=420, nc=560, puits=True, bas_ouvert=0):
        self.G = G = repere(la, lo, tour)
        a0 = math.asin((W + .03) / R)
        th = np.linspace(a0, np.pi - max(a0, bas_ouvert), nl)
        ph = np.linspace(0, np.pi, nc) if coupe else np.linspace(0, 2 * np.pi, nc * 2)
        P, T = np.meshgrid(ph, th)
        D = np.stack([np.sin(T) * np.cos(P), np.sin(T) * np.sin(P), np.cos(T)], -1)
        g = D @ G.T
        s = lit(g)
        h = .10 * SS(s[..., 0], .46, .56) + .10 * SS(s[..., 2], .4, .6)
        self.surf = maillage("surface", ((R + h)[..., None] * D).reshape(-1, 3), grille(P.shape[1], P.shape[0])[:, ::-1], mat_surface(), vects=("geo",))
        bouge(self.surf, geo=g.reshape(-1, 3))
        self.objets = [self.surf]
        if coupe:
            z = np.sort(np.concatenate([np.linspace(-R, R, 420), R - np.geomspace(.001, .3, 14), -R + np.geomspace(.001, .3, 14)]))
            xi = np.sin(np.linspace(-np.pi / 2, np.pi / 2, 41)) * W
            ex = np.linspace(0, 1, 110) ** 1.25
            X = []
            for q in z:
                b = math.sqrt(max(0, R * R - q * q)) + .06
                X.append(np.concatenate([-(W + (b - W) * ex[::-1]) if b > W else np.linspace(-b, -b * .999, 110), xi if b > W else np.linspace(-b, b, 41) * .99, W + (b - W) * ex if b > W else np.linspace(b * .999, b, 110)]))
            self.X, self.Z = np.array(X), z[:, None] * np.ones((1, 261))
            rr = np.hypot(self.X, self.Z)
            self.Y0 = .16 * SS(-rr, -9.62, -9.50) + .30 * SS(-rr, -5.52, -5.38) + .34 * SS(-rr, -2.02, -1.90)
            self.Y0[np.abs(self.X) > 1e9] = 0
            self.face = maillage("coupe", np.zeros((self.X.size, 3)), grille(261, len(z)), mat_coupe(), attrs=("creux",))
            self.objets.append(self.face)
            self.creuse(-99 if puits else 99)

    def creuse(self, zf):
        """Puits creusé du haut jusqu'à la hauteur zf."""
        q = np.sqrt(np.clip(W * W - self.X ** 2, 0, None)) * SS(self.Z, zf - .5, zf + .5)
        Y = np.maximum(self.Y0, q) if zf < 50 else self.Y0
        bouge(self.face, np.stack([self.X, Y, self.Z], -1).reshape(-1, 3), creux=np.clip(q / W, 0, 1))

    def sol(self, D):
        """Point du sol et nature (terre, sec, glace) dans la direction D du décor."""
        D = np.asarray(D, float) / np.linalg.norm(D, axis=-1, keepdims=True)
        s = lit(D @ self.G.T)
        return D * (R + .10 * SS(s[..., 0], .46, .56) + .10 * SS(s[..., 2], .4, .6))[..., None], s


def couche(o):
    o.hide_render, o.location = True, (0, 0, -999)
    return o


def plante(nom, modele, T, D, ech, g=1, d=-.02):
    """Pose un modèle debout sur la planète, dans les directions D."""
    P, s = T.sol(D)
    o = semis(nom, modele, P + d * D, ech)
    a = np.random.default_rng(g).uniform(0, 6.283, len(P))
    E = np.array([(Vector(v).to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(q, 3, "Z")).to_euler() for v, q in zip(D, a)])
    o.data.attributes["penche"].data.foreach_set("vector", E.astype(np.float32).ravel())
    return o


def autour(n, a0, a1, g=1, cote=1, axe=1):
    """Directions au hasard à moins de a1 et plus de a0 radians de l'axe z (axe=-1 : en bas) ; cote=1 : seulement la moitié gardée."""
    r = np.random.default_rng(g)
    c = np.arccos(r.uniform(math.cos(a1), math.cos(a0), n))
    p = r.uniform(.04, np.pi - .04, n) if cote else r.uniform(0, 6.283, n)
    return np.stack([np.sin(c) * np.cos(p), np.sin(c) * np.sin(p), axe * np.cos(c)], 1)


def revolution(profil, mat, nom="rev", cotes=20):
    P = np.asarray(profil, float)
    a = np.linspace(0, 2 * np.pi, cotes, endpoint=False)
    co = np.stack([P[:, :1] * np.cos(a), P[:, :1] * np.sin(a), P[:, 1:] * np.ones((1, cotes))], -1).reshape(-1, 3)
    f = [(i * cotes + j, i * cotes + (j + 1) % cotes, (i + 1) * cotes + (j + 1) % cotes, (i + 1) * cotes + j) for i in range(len(P) - 1) for j in range(cotes)]
    return maillage(nom, co, f, mat)


def joint(objs, nom="modele"):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(objs) > 1:
        bpy.ops.object.join()
    return couche(bpy.context.view_layer.objects.active)


def arbre():
    t = revolution([(.0, 0), (.05, 0), (.04, .25), (0, .25)], uni("tronc", (.16, .075, .03), .8), cotes=10)
    c = [sphere((x, y, z), r, uni("feuilles", (.05, .28, .03), .7), s=14) for x, y, z, r in ((0, 0, .42, .20), (.12, .05, .34, .14), (-.11, .06, .36, .15), (.02, -.11, .35, .14), (0, .02, .58, .13))]
    return joint([t] + c)


def sapin():
    t = revolution([(.0, 0), (.04, 0), (.03, .2), (0, .2)], uni("tronc2", (.14, .07, .03), .8), cotes=8)
    v = uni("aiguilles", (.018, .13, .05), .75)
    return joint([t] + [revolution([(0, z), (r, z), (0, z + h)], v, cotes=14) for z, r, h in ((.12, .24, .32), (.30, .19, .28), (.46, .13, .26))])


def maison():
    a = boite((0, 0, .11), (.30, .24, .22), uni("mur", (.86, .74, .55), .8), biseau=.01)
    t = maillage("toit", [(-.19, -.16, .21), (.19, -.16, .21), (.19, .16, .21), (-.19, .16, .21), (-.19, 0, .38), (.19, 0, .38)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4, 4), (1, 2, 5, 5), (3, 2, 1, 0)], uni("toit", (.60, .10, .04), .7), lisse=False)
    p = boite((0, -.125, .07), (.07, .02, .14), uni("porte", (.12, .06, .03), .6))
    return joint([a, t, p])


def nuages(T, n=26, g=5, haut=1.15, a0=.35, cote=1):
    r = np.random.default_rng(g)
    m = Mat("nuage")
    m.fin(m.principe((.96, .97, 1.0), .9, emission=(.7, .82, 1.0), force=.16))
    s = couche(sphere((0, 0, 0), 1, m.m, s=20))
    D = autour(n, a0, np.pi - a0, g, cote)
    P, E = [], []
    for d in D:
        u = np.cross(d, (0, .3, 1))
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        L = r.uniform(.5, 1.0)
        for q in np.linspace(-1, 1, 7):
            e = (1 - .55 * q * q) * r.uniform(.24, .36) * (.7 + .5 * L)
            P.append(d * (R + haut + r.uniform(-.05, .05)) + u * q * L + v * r.uniform(-.18, .18))
            E.append(e)
    return semis("nuages", s, np.array(P), np.array(E))


def margelle(z=1, plein=False, coul=(.42, .40, .40), y0=0):
    """Bord de pierre autour du trou."""
    n = 11 if not plein else 22
    m, L = uni("pierre", coul, .85), []
    for i in range(n):
        a = (i + .5) / n * (2 * np.pi if plein else np.pi)
        b = boite((0, 0, 0), (.40, .34, .30), m, biseau=.05)
        r = W + .20
        b.location = (r * math.cos(a), r * math.sin(a), z * (math.sqrt(R * R - r * r) + .14))
        b.rotation_euler = (0, 0, a + np.pi / 2)
        L.append(b)
    return L


def decor(la=46, lo=2, tour=0, vert=True, coeur=420, bas=True, **k):
    fond()
    L = lumieres(coeur)
    T = Terre(la, lo, tour, **k)
    nuages(T)
    margelle(1)
    if bas:
        margelle(-1)
    if vert:
        for nom, mod, n, g, e in (("arbres", arbre(), 420, 2, (.75, 1.35)), ("sapins", sapin(), 420, 3, (.8, 1.5)), ("maisons", maison(), 46, 4, (.8, 1.2))):
            D = np.concatenate([autour(n, .19, 1.0, g), autour(n * 2, 1.0, 2.94, g + 9)])
            s = T.sol(D)[1]
            D = D[(s[:, 0] > .58) & (s[:, 1] < .4) & (s[:, 2] < .3)]
            if len(D):
                plante(nom, mod, T, D, np.random.default_rng(g).uniform(*e, len(D)), g)
    return T, L


class Filets:
    """Traits de vitesse : fines aiguilles parallèles à z, dans le puits et autour."""

    def __init__(self, n=70, coul=(1, 1, 1), g=1, em=1.6, rayon=.008):
        r = np.random.default_rng(g)
        self.n, self.k = n, r.random((n, 4))
        m = Mat("filet")
        m.fin(m.n("MixShader", m.attr("op"), m.n("BsdfTransparent"), m.n("Emission", coul, em)))
        a = np.linspace(0, 2 * np.pi, 5, endpoint=False)
        self.C = np.stack([np.cos(a), np.sin(a)], 1) * rayon
        f = [(i * 10 + j, i * 10 + (j + 1) % 5, i * 10 + 5 + (j + 1) % 5, i * 10 + 5 + j) for i in range(n) for j in range(5)]
        self.o = maillage("filets", np.zeros((n * 10, 3)), f, m.m, attrs=("op",))

    def pose(self, z, phase, long, op=1.0, h=7.0, large=1.0, avant=.9):
        """Autour de la hauteur z ; phase avance avec la vitesse (positif : les traits montent)."""
        k = self.k
        a = np.where(k[:, 3] < .82, k[:, 0] * np.pi, -k[:, 0] * np.pi)                # presque tous derrière lui
        r = W * (.62 + .36 * k[:, 1]) * large
        x, y = r * np.cos(a), np.where(np.sin(a) < 0, avant, 1) * r * np.sin(a)
        zz = z + ((k[:, 2] + phase * (.7 + .6 * k[:, 3])) % 1 - .5) * h
        L = long * (.5 + k[:, 3])
        P = np.zeros((self.n, 10, 3))
        P[:, :, 0] = x[:, None] + np.tile(self.C[:, 0], 2)
        P[:, :, 1] = y[:, None] + np.tile(self.C[:, 1], 2)
        P[:, :5, 2], P[:, 5:, 2] = (zz - L / 2)[:, None], (zz + L / 2)[:, None]
        o = op * np.clip(2.4 * (1 - np.abs(zz - z) / h * 2), 0, 1)
        bouge(self.o, P.reshape(-1, 3), op=np.repeat(o, 10))


P0 = V(0, -.06, 0)                                                            # le bonhomme est juste devant l'axe, bien visible



def pose_cam(c, t, *cles, roulis=0.0, tremble=0.0):
    """Caméra continue : cles = (temps, position, cible[, focale]) ; passage doux de l'une à l'autre."""
    T = [k[0] for k in cles]
    i = max(0, min(len(cles) - 2, sum(t >= x for x in T) - 1))
    a, b = cles[i], cles[min(i + 1, len(cles) - 1)]
    u = SS(t, a[0], b[0]) if b[0] > a[0] else 0
    fa, fb = (k[3] if len(k) > 3 else 30 for k in (a, b))
    c.pose(MIX(V(*a[1]), V(*b[1]), u), MIX(V(*a[2]), V(*b[2]), u), MIX(fa, fb, u), roulis=roulis, tremble=tremble, t=t)


def saut(d):
    """0 → 3,66 s : il est déjà en l'air au-dessus du trou, il tombe, traverse toute la planète et ressort en bas."""
    T, L = decor(47, 2.5, 20)
    b, c, F = Bonhomme(habit=ORANGE), Camera(30), Filets(34)

    def image(t):
        if t < 2.3:
            z = 12.6 - .5 * t - 5.05 * max(0, t - .2) ** 2.05
        else:                                                                 # il ressort et ralentit au-dessus des antipodes
            z = -10.7 - 5.4 * (1 - math.exp(-1.7 * (t - 2.3)))
        v = SS(t, .5, 1.3) * (1 - SS(t, 2.4, 3.0))
        b.pose(P0 + (0, 0, z), rot(-18 * math.sin(t * 5), 14 * math.sin(t * 3.3), 180 + 24 * math.sin(t * 2.6)), 2.1, agite("chute", t, 2.6, .10),
               bouche=.95, yeux=1.25, regard=(0, -.9 * (1 - SS(t, .6, 1.0))), sourcil=1)
        F.pose(z + 1.8, t * 3.0, 1.1, .5 * v)
        zc = z * (1 - .06 * v)
        dist = MIX(7.6, 10.8, SS(t, .5, 1.5)) - 2.0 * SS(t, 2.1, 3.0)
        c.pose((1.4 * math.cos(t), -dist, zc + MIX(4.2, .6, SS(t, .15, 1.0)) - 3.4 * SS(t, 2.1, 2.9)), (0, .2, zc + MIX(-1.5, -.2, SS(t, .1, 1.0)) + 1.0 * SS(t, 2.1, 2.9)), roulis=.05 * math.sin(t * 1.7))
        return dict(b=(0, 0, z))
    return image


# ------------------------------------------------------------------ l'océan se vide dans le trou
def mat_eau_vive():
    m = Mat("eau_vive")
    q = m.attr("fil", True)
    b = m.bruit(q, 1.0, 5, .62, .8)
    e = m.plage(m.math("ADD", b, m.attr("ecume")), .60, .74)
    c = m.melange(m.plage(b, .30, .60), (.004, .10, .34), (.02, .42, .62))
    n = m.n("Bump", Strength=.6, Distance=.15, Height=b, sortie=0)
    return m.fin(m.principe(m.melange(e, c, (.90, .97, 1.0)), m.math("ADD", .10, m.math("MULTIPLY", e, .6)), normale=n, emission=m.melange(e, c, (.7, .85, 1.0)), force=.22))


def bateau():
    r = uni("coque", (.75, .05, .03), .4)
    w = uni("blancb", (.9, .9, .88), .5)
    a = fuseau([(0, -.55, .1), (0, 0, .06), (0, .62, .16)], [.16, .24, .03], [.12, .15, .05], r, haut=(0, 0, 1))
    b = boite((0, -.1, .30), (.26, .36, .24), w, biseau=.03)
    e = boite((0, -.2, .52), (.05, .05, .30), uni("mat", (.1, .1, .1), .5))
    return joint([a, b, e])


def ocean(d):
    """3,66 → 7,72 s : la caméra est la tête en bas, face à l'océan des antipodes ; l'eau tourbillonne et s'engouffre dans le puits."""
    T, L = decor(47, 2.5, 20, bas=False, bas_ouvert=.42)
    b, c, F = Bonhomme(habit=ORANGE), Camera(30), Filets(24, (.7, .9, 1))
    nr, na = 46, 90
    r = np.concatenate([np.full(1, W * .90), np.linspace(W * .93, 4.4, nr - 1) ** 1.0])
    a = np.linspace(0, np.pi, na)
    RR, AA = np.meshgrid(r, a, indexing="ij")
    m = mat_eau_vive()
    E = maillage("entonnoir", np.zeros((nr * na, 3)), grille(na, nr), m, attrs=("ecume",), vects=("fil",))
    nz, nc = 150, 64
    ac = np.linspace(0, 2 * np.pi, nc)
    C = maillage("colonne", np.zeros((nz * nc, 3)), grille(nc, nz), m, attrs=("ecume",), vects=("fil",))
    rg = np.random.default_rng(2)
    G = Points("gouttes", 900, uni("goutte", (.75, .92, 1.0), .15, emission=.25))
    gk, gv = rg.random((900, 3)), rg.normal(0, 1, (900, 3))
    ba = bateau()
    ba.hide_render = False

    def image(t):
        tir = SS(t, 1.75, 2.25)                                               # l'eau commence à plonger
        hz = np.sqrt(R * R - RR ** 2) + .07
        creux = (.15 + 1.5 * tir) * np.exp(-((RR - W) / .75)) * (1 + .06 * np.sin(AA * 3 + t * 9))
        X, Y, Z = RR * np.cos(AA), RR * np.sin(AA), -(hz - creux)
        sp = AA + 1.6 * np.log(RR) + t * (.6 + 2.2 * tir)
        bouge(E, np.stack([X, Y, Z], -1).reshape(-1, 3), fil=np.stack([np.cos(sp * 1) * 2.4, np.sin(sp) * 2.4, RR * 1.3 + t * 2.5 * tir], -1).reshape(-1, 3),
              ecume=(.16 * tir * np.exp(-((RR - W) / .8)) - .02).ravel())
        zh = -9.4 + 12.6 * LI(t, 2.15, 3.05) ** 1.35 + 1.6 * SS(t, 3.05, 4.1)
        s = np.linspace(0, 1, nz)
        S, A = np.meshgrid(s, ac, indexing="ij")
        ZC = -9.0 + (zh + 9.0) * S
        tete = np.sqrt(np.clip(1 - np.clip((S * (zh + 9) - (zh + 9 - 1.0)) / 1.0, 0, 1) ** 2, 0, 1))
        rc = W * .93 * (.90 + .14 * fbm(np.cos(A) * 1.6 + 9, np.sin(A) * 1.6 + ZC * .9 - t * 9, 3, 4)) * tete + .001
        bouge(C, np.stack([rc * np.cos(A), rc * np.sin(A) * .92, np.where(t > 2.15, ZC, -30)], -1).reshape(-1, 3),
              fil=np.stack([np.cos(A) * 1.7, np.sin(A) * 1.7, ZC * .55 - t * 6], -1).reshape(-1, 3), ecume=(.30 * SS(ZC, zh - 2.2, zh - .1) + .02).ravel())
        k = (gk[:, 0] + t * 2.2) % 1
        q = np.stack([gv[:, 0] * (.35 + .55 * k), gv[:, 1] * .4 - .3, zh - .4 + k * 2.4 * (.4 + gk[:, 1]) - 1.8 * k * k], 1)
        G.pose(np.where(t > 2.25, q, 99), .075 * (1 - k) * (.4 + gk[:, 2]))
        an = 1.5 - .55 * t - 1.9 * max(0, t - 1.6) ** 2
        rb = 3.1 - .55 * max(0, t - 1.4)
        db = V(rb * math.cos(an), abs(rb * math.sin(an)), 0)
        ba.location = (db[0], db[1], -math.sqrt(R * R - rb * rb) - .10)
        ba.rotation_euler = (math.pi, .12 * math.sin(t * 6), -an + (0 if math.sin(an) > 0 else math.pi))
        ba.scale = (1.35,) * 3
        zb = max(zh + 1.15, 5.4 - 3.2 * SS(t, 2.0, 2.9)) if t < 3.02 else zh + 1.15 + .15 * math.sin(t * 14)
        b.pose(P0 + (0, -.1, zb), rot(-10 * math.sin(t * 6), 10 * math.sin(t * 9), 180 + 14 * math.sin(t * 5)), 2.1, agite("chute", t, 3.2, .12), tete=(18, 0, 0), bouche=1, yeux=1.3, regard=(0, -1), sourcil=1)
        F.pose(zb, -t * 2, .8, .4 * SS(t, 3.0, 3.3))
        if t < 2.12:
            u = t / 2.12
            c.pose((2.4 - 3.2 * u, -7.6 + .8 * u, -17.4 + .6 * u), (0, 1.1, -9.9), roulis=math.pi - .08 + .16 * u)
        else:
            u = SS(t, 2.12, 2.8)
            c.pose((.6 - 1.2 * SS(t, 2.6, 4.1), -MIX(9.5, 10.2, u), MIX(-9.0, zh + .5, u)), (0, .2, MIX(-7.5, zh + .5, u)), roulis=0, tremble=.5 * SS(t, 2.9, 3.05), t=t)
        return dict(b=(0, 0, zb), mer=(0, 1.5, -9.9))
    return image


# ------------------------------------------------------------------ Espagne ↔ Nouvelle-Zélande : la planète entière fait demi-tour
def espagne(d):
    fond()
    lumieres(0)
    T = Terre(40, -4, 0, coupe=False)
    objs = [T.surf, nuages(T, 40, 8, a0=.28, cote=0)] + margelle(1, True) + margelle(-1, True)
    for nom, mod, g, n in (("arbres", arbre(), 2, 1500), ("sapins", sapin(), 3, 1500), ("maisons", maison(), 4, 200)):
        D = autour(n, .19, 2.95, g, 0)
        s = T.sol(D)[1]
        D = D[(s[:, 0] > .57) & (s[:, 1] < .4) & (s[:, 2] < .3)]
        objs.append(plante(nom, mod, T, D, np.random.default_rng(g).uniform(.8, 1.3, len(D)), g))
    for z, g in ((1, 1), (-1, 2)):                                            # une île verte autour de chaque trou, sinon la Nouvelle-Zélande disparaît dessous
        A, Q = np.meshgrid(np.linspace(0, 2 * np.pi, 121), np.linspace(0, 1, 14))
        be = 2.1 + .75 * fbm(np.cos(A) * 1.5 + 4 * g, np.sin(A) * 1.5, 4, g)
        rr = W + (be - W) * Q
        zz = np.sqrt(R * R - rr ** 2) + .17 - .22 * Q ** 4
        objs.append(maillage("ile", np.stack([rr * np.cos(A), rr * np.sin(A), z * zz], -1).reshape(-1, 3), grille(121, 14), uni(f"herbe{g}", (.07, .25, .03), .8)))
        D = autour(15, .16, .20, 5 + g, 0, z)
        objs.append(plante("bosquet", (arbre, sapin)[g - 1](), T, D, np.random.default_rng(g).uniform(.6, 1.0, len(D)), g, d=.10))
    for z in (1, -1):                                                         # le trou : un puits sombre
        o = revolution([(W + .05, z * 9.95), (W, z * 8), (W * .9, z * 5), (.01, z * 5)], uni("paroi", (.20, .07, .03), .8), cotes=40)
        objs.append(o)
    e = lier(bpy.data.objects.new("planete", None))
    for o in objs:
        o.parent = e
    b, c = Bonhomme(habit=ORANGE), Camera(30)
    G = Matrix(T.G.tolist())

    def image(t):
        a = math.radians(-90 + 4 - 10 + 178 * SS(t, .75, 2.0) + 3 * t)
        Q = Matrix.Rotation(a, 3, "Z") @ G
        e.matrix_world = Q.to_4x4()
        ax = np.array(Q @ Vector((0, 0, 1)))
        if t < 1.0:
            h, s, pl = 12.6 - 9.0 * max(0, t - .12) ** 2, 1, "plonge"
            R_ = (Vector(ax).to_track_quat("Z", "Y").to_matrix() @ rot(180, 0, 0 + 200 * t))
        else:
            h, s, pl = 7.5 + 4.6 * OUT(LI(t, 1.95, 2.55)) - .4 * LI(t, 2.5, 2.9), -1, "victoire"
            R_ = Vector(-ax).to_track_quat("Z", "Y").to_matrix() @ rot(0, 0, 0)
            m = Vector((0, -1, 0))                                            # il fait face à la caméra
            z_ = Vector(-ax)
            y_ = (m - z_ * m.dot(z_)).normalized()
            R_ = Matrix((y_.cross(z_), y_, z_)).transposed()
        p = ax * s * h
        b.pose(p, R_, 2.1, agite(pl, t, 3, .04), bouche=.8, yeux=1.15)
        u = SS(t, .7, 2.0)
        c.pose((.4, -MIX(21, 21.5, u) - 3.5 * math.sin(math.pi * u), MIX(15.5, -9.0, u)), (0, -4, MIX(6.2, -6.4, u)), roulis=.10 * math.sin(math.pi * u))
        return dict(b=tuple(p), espagne=tuple(ax * 11.5), nz=tuple(-ax * 11.5))
    return image


# ------------------------------------------------------------------ la Terre tourne : le haut du puits va plus vite que le bas
def arc(r, a0, a1, mat, ep, y=-.35, n=40):
    a = np.linspace(a0, a1, n)
    e = np.concatenate([np.linspace(.15, 1, n - 9), [1, 1.0, 2.6, 2.1, 1.6, 1.1, .6, .2, .02]]) * ep
    return tube(np.stack([r * np.sin(a), np.full(n, y), r * np.cos(a)], 1), e, mat, cotes=12)


def tourne(d):
    T, L = decor(20, 5, 20)
    b, c, F = Bonhomme(habit=ORANGE), Camera(30), Filets(34)
    mr, mj = uni("rouge", (1.0, .02, .02), .4, emission=.8), uni("jaune", (1.0, .75, .02), .4, emission=.8)
    AR = [arc(9.0, -.15 - 1.0 * k / 7, -.15 + .0, mr, .20) for k in range(1, 8)]
    AJ = [arc(3.6, -.35 - 1.0 * k / 7, -.35 + .0, mj, .20) for k in range(1, 8)]
    for o in AR + AJ:
        o.scale = (-1, 1, 1)
    et = [boite((0, 0, 0), (.10, .10, .55), uni("eclat", (1, .75, .05), emission=1.2), biseau=.03) for _ in range(9)]

    def image(t):
        rl = 1.15 * t - .5
        k = int(min(6, 7 * LI(t, 1.0, 2.6)))
        for i, (o, q) in enumerate(zip(AR, AJ)):
            o.hide_render = not (t > 1.0 and t < 3.05 and i == k)
            q.hide_render = not (t > 1.7 and t < 3.05 and i == int(min(6, 7 * LI(t, 1.7, 2.6))))
        cho = 4.13
        u = LI(t, 3.0, cho)
        z = 12.4 - 2.2 * t * t * .45 if t < 3.0 else 6.4 - 2.8 * u - .9 * max(0, t - cho - .15)
        x = (W - .34) * u ** 2.4
        q = LI(t, cho - .02, cho + .05)
        reb = math.exp(-max(0, t - cho) * 7) * math.sin(max(0, t - cho) * 38) * .12
        ec = (1 - .52 * q + reb, 1 + .1 * q, 1 + .16 * q)
        b.pose((x + .16 * q, -.1, z), rot(0, 12 * (1 - q) * math.sin(t * 5), 180 - 8 * q), 2.1, mele(agite("chute", t, 3, .1), "etoile", q), tete=(0, 0, 0), bouche=1 - .55 * q, yeux=1.25 - .55 * q * (t < cho + .5), regard=(0, 0), ecrase=ec, sourcil=1)
        for i, o in enumerate(et):
            a = i / 9 * 2 * np.pi
            r = .7 + 2.2 * OUT(LI(t, cho, cho + .28))
            o.location = (W - .1 + r * math.cos(a) * .7, -.7, z + .25 + r * math.sin(a))
            o.rotation_euler = (0, math.pi / 2 - a, 0)
            o.hide_render = not (cho < t < cho + .28)
        F.pose(z + 1, t * 2.4, .9, .45 * (t > 3) * (1 - q))
        if t < 3.0:
            v = SS(t, 0, .9)
            c.pose((0, -MIX(15, 25.5, v), MIX(8, 1.0, v)), (0, 0, MIX(8, 1.4, v)), roulis=rl)
        else:
            v = SS(t, 3.0, 4.4)
            c.pose((-1.2 + .8 * v, -7.4 + 1.2 * v, z + .5), (.15, .2, z + .1), roulis=.32 - .25 * v, tremble=2.2 * math.exp(-max(0, t - cho) * 6) * (t > cho), t=t)
        return dict(b=(x, 0, z), haut=(0, 0, 9), bas=(0, 0, 3.6))
    return image


# ------------------------------------------------------------------ d'un pôle à l'autre : la foreuse
def pole(d):
    T, L = decor(90, 0, 0, vert=False, bas=False)
    b, c = Bonhomme(habit=ORANGE), Camera(30)
    acier, jaune = uni("acier", (.55, .57, .60), .25, 1.0), uni("jaunef", (1.0, .52, .01), .35)
    e = lier(bpy.data.objects.new("foreuse", None))
    vis = [revolution([(.0, -2.0), (.12, -1.9), (.95, -.15), (1.02, 0), (0, 0)], acier, cotes=40)]
    a = np.linspace(0, 6 * 2 * np.pi, 260)
    rr = np.linspace(.10, 1.02, 260)
    vis.append(tube(np.stack([rr * np.cos(a), rr * np.sin(a), np.linspace(-1.95, -.05, 260)], 1), np.linspace(.05, .13, 260), uni("filet_vis", (.18, .19, .21), .35, .9)))
    corps = [revolution([(0, 0), (1.0, 0), (1.06, .08), (1.06, .95), (.95, 1.05), (0, 1.05)], jaune, cotes=48)]
    corps += [revolution([(1.07, .35), (1.10, .36), (1.10, .60), (1.07, .61)], uni("bande", (.02, .02, .02), .5), cotes=48)]
    for o in vis + corps:
        o.parent = e
    rg = np.random.default_rng(5)
    n = 420
    caillou = couche(joint([boite((0, 0, 0), (1, .8, .7), uni("eclats", (.55, .16, .05), .8, emission=.12), biseau=.15)]))
    D = semis("debris", caillou, np.zeros((n, 3)), rg.uniform(.05, .20, n), rg.uniform(0, 6, n))
    dk, dv = rg.random((n, 3)), rg.normal(0, 1, (n, 3))

    def image(t):
        zf = 12.0 - 24.5 * SS(t, .10, 1.95) if t < 1.95 else -12.5
        T.creuse(zf + .3)
        e.location = (0, -.05, zf + 1.7)
        for o in vis:
            o.rotation_euler = (0, 0, -t * 26)
        b.pose((0, -.12, zf + 1.7 + 1.28 + .05 * math.sin(t * 55)), rot(0, 4 * math.sin(t * 40), 180), 1.75, agite("assis", t, 8, .02), bouche=.9, yeux=1.1)
        k = (dk[:, 0] + t * 1.9) % 1
        p = np.stack([dv[:, 0] * (.4 + 1.2 * k), -.4 - np.abs(dv[:, 1]) * 1.1 * k, zf + .6 + 3.2 * k * dk[:, 1] - 2.8 * k * k], 1)
        bouge(D, np.where((zf < 9.9) & (zf > -9.9), p, 99.0))
        u, w = SS(t, 0, .5), SS(t, 1.3, 2.2)
        c.pose((1.6 - 1.6 * w, -MIX(10.5, 13.5, u) - 10 * w, MIX(zf + 2.6, 0, w)), (0, .3, MIX(zf + 1.0, 0, w)), tremble=.55 * (1 - w) * SS(t, .3, .5), t=t, roulis=.06 * math.sin(t * 3))
        return dict(b=(0, 0, zf + 2), nord=(0, 0, 10.6), sud=(0, 0, -10.6))
    return image


# ------------------------------------------------------------------ l'air freine
def air(d):
    T, L = decor(90, 0, 0, vert=False)
    b, c = Bonhomme(habit=ORANGE), Camera(30)
    F = Filets(60, (.75, .93, 1.0), rayon=.012)
    rg = np.random.default_rng(6)
    n = 170
    B = Points("air", n, bouffee("air", (.72, .90, 1.0), .34, .55, 1.4))
    k = rg.random((n, 4))

    def image(t):
        if t < 2.95:
            z = 9.0 - 1.9 * t
            v = 1.0
            b.pose((0, -.1, z), rot(-78 + 4 * math.sin(t * 11), 5 * math.sin(t * 7), 180 + 6 * math.sin(t * 5)), 2.1, agite("etoile", t, 7, .035), tete=(-62, 3 * math.sin(t * 31), 0),
                   bouche=.55 + .4 * abs(math.sin(t * 27)), yeux=.8 + .25 * math.sin(t * 23), ecrase=(1 + .03 * math.sin(t * 37), 1, 1))
            c.pose((1.8 * math.sin(.6 + t * .9), -5.6 - .3 * t, z - 1.9 + .9 * t), (0, 0, z + .35), roulis=.12 * math.sin(t * 2), tremble=.35, t=t)
        else:
            u = t - 2.95
            z = 2.4 * math.exp(-1.6 * u) * math.cos(5.2 * u)
            v = .35 * math.exp(-2 * u)
            b.pose((0, -.1, z), rot(6 * math.sin(u * 3), 9 * math.sin(u * 2.2), 180), 2.1, mele("etoile", "mou", SS(u, .2, .9)), tete=(4, 14 * SS(u, .7, 1.0), 0), bouche=.12, yeux=1.0 if not 1.02 < u < 1.12 else .1, regard=(.0, .0), sourcil=-1 * SS(u, .5, .9))
            c.pose((0, -13.5 + 4.6 * SS(u, .1, 1.3), .4), (0, .2, .2))
        F.pose(z, t * (1.6 if t < 2.95 else .3), .8, .5 * v)
        a = k[:, 0] * 6.283
        zz = z + ((k[:, 2] + t * (.75 if t < 2.95 else .10)) % 1 - .5) * 11
        B.pose(np.stack([W * .8 * k[:, 1] ** .5 * np.cos(a), .35 + W * .55 * np.sin(a) * k[:, 1], zz], 1), .22 + .26 * k[:, 3], op=.75 * np.clip(3 * (1 - np.abs(zz - z) / 5.5), 0, 1))
        return dict(b=(0, 0, z))
    return image


# ------------------------------------------------------------------ on aspire l'air, puis 35 000 km/h
def aspirateur():
    rouge, noir, gris = uni("rougea", (.80, .02, .015), .25, Coat_Weight=.6), uni("noira", (.03, .03, .035), .5), uni("grisa", (.55, .57, .6), .3, .9)
    e = lier(bpy.data.objects.new("aspi", None))
    L = [revolution([(0, 0), (.95, 0), (1.05, .1), (1.05, 1.25), (.98, 1.35), (0, 1.35)], gris, cotes=48), revolution([(1.09, 1.25), (1.12, 1.35), (1.0, 1.95), (.55, 2.2), (0, 2.25)], rouge, cotes=48),
         revolution([(1.10, 1.18), (1.16, 1.22), (1.16, 1.34), (1.10, 1.38)], noir, cotes=48)]
    L += [sphere((x, -1.0, 1.7), .13, uni("oeila", (.95, .95, .95), .2), s=20) for x in (-.28, .28)] + [sphere((x, -1.12, 1.7), .06, noir, s=16) for x in (-.28, .28)]
    for a in (.8, 2.4, 3.9, 5.5):
        L.append(sphere((.8 * math.cos(a), .8 * math.sin(a), -.02), .16, noir, s=16))
    for o in L:
        o.parent = e
    return e


def vite(d):
    T, L = decor(90, 0, 0, vert=False)
    b, c = Bonhomme(habit=ORANGE), Camera(30)
    F = Filets(100, (1.0, .92, .75), rayon=.009, em=1.8)
    asp = aspirateur()
    P = np.array([(3.0, .9, 10.9), (2.6, .6, 12.6), (1.6, .3, 13.4), (.6, .1, 13.0), (0, .0, 12.0), (0, 0, 11.4)])
    from scipy.interpolate import CubicSpline
    S = CubicSpline(np.linspace(0, 1, 6), P)(np.linspace(0, 1, 90))
    noir = uni("tuyau", (.05, .05, .06), .45)
    tu = tube(S, .30 * (1 + .10 * np.sign(np.sin(np.arange(90) * 1.6))), noir, cotes=20)
    bu = revolution([(.34, 11.5), (.42, 11.4), (1.25, 10.55), (1.25, 10.35), (1.10, 10.35), (.30, 11.3)], uni("buse", (.80, .02, .015), .25, Coat_Weight=.6), cotes=48)
    rg = np.random.default_rng(6)
    n = 260
    B = Points("air", n, bouffee("air", (.72, .90, 1.0), .42, .65, 1.4))
    k = rg.random((n, 4))

    def image(t):
        tc = 1.36
        a = k[:, 0] * 6.283
        if t < tc:
            asp.location = (3.1, .9, 9.55 + .05 * math.sin(t * 70))
            s = 1 + .035 * math.sin(t * 60)
            asp.scale = (s * 1.05, s * 1.05, 1.05 + .06 * math.sin(t * 32))
            q = (k[:, 2] + t * (.6 + .5 * k[:, 3])) % 1
            zz = -8 + 18.6 * q ** .8
            f = 1 - .75 * SS(zz, 8.6, 10.6)
            B.pose(np.stack([W * .8 * k[:, 1] ** .5 * np.cos(a) * f, (.3 + W * .5 * np.sin(a) * k[:, 1]) * f, zz], 1), (.22 + .28 * k[:, 3]) * f, op=.9 * (k[:, 3] > LI(t, .3, tc) * 1.02))
            b.pose((-2.9, .5, 10.42 + .05 * abs(math.sin(t * 9))), rot(0, 0, -90), 2.0, agite("pousse", t, 1, .02), tete=(8, 0, -35), bouche=.5, yeux=1.1, regard=(.6, -.3))
            F.pose(0, t * 3, .9, .5, h=16)
            c.pose((-.6 + .8 * t, -13.6 + .8 * t, 11.2), (.3, .3, 9.5), roulis=-.03)
            z = 10.4
        else:
            tu.hide_render = bu.hide_render = True
            asp.scale = (.001,) * 3
            B.pose(np.zeros((n, 3)) + 99, 0)
            u = t - tc
            z = 9.6 - .30 * u - .62 * u * u
            v = LI(u, 0, 3.2)
            b.pose((.05 * math.sin(t * 31) * v, -.1, z), rot(180 + 5 * math.sin(t * 7), 0, 20 * math.sin(t * 2.2)), 2.1, agite("plonge", t, 9, .012 + .02 * v), tete=(-35, 0, 0), bouche=.7 + .3 * v, yeux=1.2, ecrase=(1 - .10 * v, 1 - .06 * v, 1 + .20 * v))
            F.pose(z, -0 + 1.2 * u + 1.9 * u * u, .7 + 3.6 * v, .22 + .33 * v, h=10)
            c.pose((1.5 * math.cos(1.2 + u * .8), -6.0 - .9 * v, z - 1.0 - 1.4 * v), (0, .2, z - .3 - .3 * v), 30 - 7 * v, roulis=.10 * math.sin(u * 1.8), tremble=.2 + 1.0 * v, t=t)
        return dict(b=(0, 0, z), trou=(0, 0, 10))
    return image


# ------------------------------------------------------------------ le centre : la chaleur, la combinaison, l'apesanteur
def chaud(d):
    T, L = decor(90, 0, 0, vert=False)
    b, c, F = Bonhomme(habit=ORANGE), Camera(30), Filets(50, (1.0, .75, .35), em=2.0, rayon=.009)
    rg = np.random.default_rng(8)
    n = 150
    k = rg.random((n, 4))
    feu = Points("feu", n, bouffee("feu", (1.0, .16, .008), 1.0, 2.5, 2.2))
    fu = Points("fumee", n, bouffee("fumee", (.95, .92, .90), .55, .5, 1.6))

    def image(t):
        z = 4.6 - 3.4 * (1 - math.exp(-1.0 * t)) - .12 * t
        h, br = SS(t, .3, 1.5), SS(t, 2.10, 2.35)
        b.couleur(tuple(MIX(V(*ORANGE), V(1.0, .03, .005), h)), .45, emission=((1.0, .06, .005), .35 * h))
        b.couleur(tuple(MIX(V(.80, .47, .30), V(.95, .07, .035), h)), quoi="peau", emission=((1.0, .06, .02), .22 * h))
        cl = 1.0 if not (2.55 < t < 2.66 or 2.85 < t < 2.94) else .08
        b.pose((0, -.1, z), rot(-14 + 8 * math.sin(t * 3), 8 * math.sin(t * 4), 180 + 10 * math.sin(t * 2.3) * (1 - br)), 2.1, mele(agite("chute", t, 4.5, .12), "mou", br), tete=(12 * (1 - br), 0, 0),
               bouche=MIX(1.0, .55, br), yeux=1.3 * cl, regard=(0, MIX(-.9, 0, SS(t, .8, 1.4))), sourcil=1)
        q = (k[:, 0] + t * 1.5) % 1
        a = k[:, 1] * 6.283
        r = (.30 + .35 * k[:, 2]) * (1 - .5 * q)
        feu.pose(np.stack([r * np.cos(a), .15 + r * np.sin(a) * .6, z - .5 + 2.7 * q], 1), (.30 * (1 - q) + .05) * (.6 + k[:, 3]) * h, op=h * (1 - br) * (1 - q) * (k[:, 3] < .2 + .9 * h))
        fu.pose(np.stack([.35 * np.cos(a) * (1 + q) * k[:, 2] + .1 * np.sin(t * 3 + q * 5), .1 + .3 * np.sin(a) * k[:, 2], z + .3 + 2.8 * q], 1), .16 + .34 * q, op=br * .8 * (1 - q) * (k[:, 3] < .5))
        F.pose(z, t * 3 * math.exp(-.3 * t), 1.4, .5 * (1 - SS(t, .6, 1.8)))
        c.pose((-1.0 + .5 * t, -7.6 + .75 * t, z - 1.0 + .3 * t), (0, .2, z + .2), roulis=-.05 + .03 * t, tremble=.25 * h * (1 - br), t=t)
        return dict(b=(0, 0, z))
    return image


def etoiles4(n, r):
    m = uni("scintille", (1, 1, 1), emission=6)
    L = []
    for i in range(n):
        co = [(0, 0, 1), (.13, 0, .13), (1, 0, 0), (.13, 0, -.13), (0, 0, -1), (-.13, 0, -.13), (-1, 0, 0), (-.13, 0, .13), (0, 0, 0)]
        L.append(maillage("sc", co, [(8, 7, 0, 1), (8, 1, 2, 3), (8, 3, 4, 5), (8, 5, 6, 7)], m, lisse=False))
    return L


def combi(d):
    T, L = decor(90, 0, 0, vert=False)
    b, s, c = Bonhomme("a", habit=ORANGE), Bonhomme("s", habit=ARGENT, metal=1.0, rug=.22), Camera(30)
    s.met_casque(True)
    b.couleur((1.0, .03, .005), emission=((1.0, .06, .005), .35)), b.couleur((.95, .07, .035), quoi="peau", emission=((1.0, .06, .02), .22))
    on = revolution([(1.0, -.03), (1.06, 0), (1.0, .03), (.94, 0), (1.0, -.03)], uni("anneau", (.45, .95, 1.0), emission=5), cotes=64)
    sc = etoiles4(7, 1)
    rg = np.random.default_rng(3)
    SP = rg.normal(0, 1, (7, 2))
    rob = [Bonhomme(f"m{i}", habit=ARGENT, metal=1.0, rug=.22) for i in range(0)]

    def image(t):
        z, m = .85 - .12 * t, .68
        p = BACK(LI(t, m, m + .30))
        av = t < m
        b.cache(not av)
        s.cache(av)
        if not av:
            s.met_casque(True)
        cl = 1.0 if not .2 < t < .3 else .08
        b.pose((0, -.1, z), rot(0, 0, 180), 2.1, "mou", bouche=.4, yeux=1.2 * cl, regard=(0, .0 if t < .35 else 1.0))
        k = 1 + .25 * math.sin(LI(t, m, m + .5) * 9) * math.exp(-5 * max(0, t - m)) * (t > m)
        s.pose((0, -.1, z), rot(0, 0, 180 + 360 * OUT(LI(t, m, m + .75))), 2.1 * (.75 + .25 * p), mele("boule", "victoire", BACK(LI(t, m + .15, m + .6))), ecrase=(k, k, 2 - k))
        q = LI(t, m - .42, m)
        on.location = (0, -.1, z + (1.7 - 2.9 * q if t < m else 0))
        q2 = .72 if t < m else .72 + 5 * OUT(LI(t, m, m + .35))
        on.scale = (q2, q2, 1)
        on.hide_render = bool(t < m - .42 or t > m + .30)
        for i, o in enumerate(sc):
            u = LI(t, m + .35 + .11 * i, m + .75 + .11 * i)
            o.location = (.62 * SP[i, 0], -.75, z + .3 + .75 * SP[i, 1])
            o.scale = (.42 * math.sin(math.pi * u) + .0001,) * 3
        c.pose((.6 - .4 * t, -5.9 - .5 * SS(t, .6, 1.0) + .5 * SS(t, 1.0, 2.1), z + .1), (0, .2, z + .22), roulis=.04 - .03 * t, tremble=1.5 * math.exp(-max(0, t - m) * 8) * (t > m), t=t)
        return dict(b=(0, 0, z))
    return image


def fleche(mat):
    e = revolution([(0, .0), (.10, .0), (.10, .85), (.27, .85), (.0, 1.35)], mat, cotes=28)
    return e


def centre(d):
    T, L = decor(90, 0, 0, vert=False)
    s, c = Bonhomme("s", habit=ARGENT, metal=1.0, rug=.22), Camera(30)
    s.met_casque(True)
    mf = uni("fl", (.0, .22, 1.0), .3, emission=.6)
    FL = [fleche(mf) for _ in range(8)]
    rouge = uni("pomme", (.75, .02, .015), .2, Coat_Weight=.5)
    po = sphere((0, 0, 0), .20, rouge, s=28)
    qu = tube([(0, 0, .17), (.02, 0, .25), (.05, 0, .32)], .018, uni("queue", (.12, .06, .03), .8))
    fe = sphere((0, 0, 0), .08, uni("feuille", (.10, .45, .05), .5), s=16)
    for o in (qu, fe):
        o.parent = po
    fe.location, fe.scale = (.12, 0, .28), (1, .35, .5)

    def image(t):
        fr = math.exp(-2.4 * t)
        z = .75 * fr + .07 * math.sin(t * 1.6)
        tr = SS(t, 2.6, 3.6)
        w = 1 + .05 * math.sin(t * 26) * tr
        s.pose((0, -.1, z), rot(20 * math.sin(t * .8) + 10, 22 * math.sin(t * .7 + .4), 180 + 34 * math.sin(t * .9)), 2.0, mele(agite("mou", t, .5, .06), "etoile", tr), ecrase=(w, w, 2 - w))
        po.location = (1.15 * math.cos(t * .9 + .4), -.8 - .3 * math.sin(t * .9), .9 + .35 * math.sin(t * 1.1))
        po.rotation_euler = (t * 1.1, t * .7, .3)
        for i, o in enumerate(FL):
            a = i / 8 * 2 * np.pi + np.pi / 8 * 0
            k = BACK(LI(t, 2.72 + .11 * i, 3.0 + .11 * i))
            r = 1.55 + .20 * math.sin(t * 9)
            o.location = (r * math.cos(a), -.45, z + .15 + r * math.sin(a) * 1.05)
            o.rotation_euler = (0, math.pi / 2 - a, 0)
            o.scale = (1.0 * k + .0001,) * 3
        u = SS(t, 0, 4.5)
        c.pose((1.6 * math.sin(.5 - t * .35), -7.4 - 2.3 * SS(t, 2.2, 3.2), .4), (0, .2, .2), roulis=.25 * math.sin(t * .55))
        return dict(b=(0, 0, z))
    return image


def remonte(d):
    """37 → 40,72 s : le pôle Sud est maintenant en haut."""
    T, L = decor(-90, 0, 0, vert=False)
    s, c, F = Bonhomme("s", habit=ARGENT, metal=1.0, rug=.22), Camera(30), Filets(70, (1, .92, .8), rayon=.009, em=1.8)
    s.met_casque(True)
    lampe((0, -1.0, 11.5), 700, (.75, .90, 1.0), .8)

    def image(t):
        z = 8.6 * (1 - (1 - LI(t, -.35, 4.0)) ** 1.75) - .6
        v = 1 - SS(t, 2.2, 3.7)
        s.pose((0, -.1, z), rot(8 * math.sin(t * 3), 5 * math.sin(t * 2), 180 + 40 * t), 2.1, agite("plonge" if t > 1.4 else mele("chute", "plonge", SS(t, .3, 1.3)), t, 3, .03), tete=(-20, 0, 0))
        F.pose(z, -(3.4 * t - .35 * t * t), 1.9 * v + .3, .6 * v)
        u = SS(t, 1.3, 2.7)
        c.pose((1.8 - 1.0 * u, -MIX(9.5, 5.4, u), z + MIX(.4, -4.2, u)), (0, MIX(.2, .3, u), z + MIX(.4, 1.6, u)), MIX(30, 25, u), roulis=.12 * math.sin(t * 1.5))
        return dict(b=(0, 0, z), sortie=(0, 0, 10))
    return image


# ------------------------------------------------------------------ pôle Sud (2 800 m de glace) et banquise du pôle Nord : décors rapprochés
H28 = 5.2                                                                    # 2 800 mètres dans ces décors
BL = (.42, .62, .86)


def mat_glace(epais):
    """Coupe : neige, glace bleue, puis roche."""
    m = Mat("glace")
    p = m.n("NewGeometry", sortie=0)
    z = m.n("SeparateXYZ", p, sortie=2)
    b = m.bruit(m.n("VectorMath", p, (1, 1, 3.2), props={"operation": "MULTIPLY"}), .8, 5, .6, .5)
    b2 = m.bruit(p, 2.2, 5, .65)
    zz = m.math("ADD", z, m.math("MULTIPLY", m.math("SUBTRACT", b, .5), .9))
    g = m.rampe(m.plage(zz, -epais, 0, lisse=False), (0, (.012, .16, .42)), (.55, (.06, .38, .68)), (.93, (.38, .70, .90)), (1, (.86, .94, 1.0)))
    g = m.melange(m.math("MULTIPLY", m.plage(b2, .5, .62), .35), g, (.65, .88, 1.0))
    ro = m.melange(m.plage(b2, .35, .65), (.10, .060, .045), (.30, .19, .13))
    f = m.plage(zz, -epais - .05, -epais + .05)
    c = m.melange(f, ro, g)
    n = m.n("Bump", Strength=.7, Distance=.25, Height=m.math("ADD", b2, m.math("MULTIPLY", b, .6)), sortie=0)
    o = m.plage(m.attr("creux"), 0, 1, 1.0, .50)
    c = m.melange(o, (.005, .02, .05), c)
    return m.fin(m.principe(c, m.math("SUBTRACT", .85, m.math("MULTIPLY", f, .5)), normale=n, emission=c, force=m.math("MULTIPLY", f, .30)))


def bloc(x0, mat, larg=11.0, bas=-27.0, prof=9.0, relief=.35, g=1, w=W):
    """Pavé de terrain coupé (face avant y = 0) avec son puits ; dessus vallonné."""
    xs = np.concatenate([-(w + (larg - w) * np.linspace(1, 0, 90)[:-1] ** 1.6), np.sin(np.linspace(-np.pi / 2, np.pi / 2, 41)) * w, w + (larg - w) * np.linspace(0, 1, 90)[1:] ** 1.6])
    haut = lambda x, y: relief * (fbm(x / 2.6 + 3 * g, y / 2.6, 4, g) - .5) * 2 * SS(np.hypot(x, y), w * 1.1, w * 2.6)
    zs = np.concatenate([np.linspace(0, 1, 160)])
    X, S = np.meshgrid(xs, zs)
    ht = haut(X, 0 * X)
    Z = bas + (ht - bas) * S
    q = np.sqrt(np.clip(w * w - X ** 2, 0, None))
    a = maillage("face", np.stack([X + x0, q, Z], -1).reshape(-1, 3), grille(len(xs), 160), mat, attrs=("creux",))
    bouge(a, creux=q / w)
    v = np.linspace(0, 1, 90) ** 1.4
    X, S = np.meshgrid(xs, v)
    y0 = np.sqrt(np.clip(w * w - X ** 2, 0, None))
    Y = y0 + (prof - y0) * S
    b = maillage("dessus", np.stack([X + x0, Y, haut(X, Y)], -1).reshape(-1, 3), grille(len(xs), 90), mat, attrs=("creux",))
    return haut


def manchot():
    n, bl, o = uni("mn", (.012, .014, .022), .35), uni("mb", (.92, .93, .95), .5), uni("mo", (1.0, .36, .01), .45)
    L = [fuseau([(0, 0, .05), (0, 0, .30), (0, 0, .62), (0, 0, .80)], [.17, .23, .17, .13], [.16, .21, .16, .13], n, haut=(0, 1, 0)),
         fuseau([(0, .055, .08), (0, .075, .30), (0, .055, .56)], [.13, .185, .11], [.12, .155, .10], bl, haut=(0, 1, 0)), sphere((0, .01, .86), .145, n, s=24)]
    for s in (-1, 1):
        L += [sphere((s * .06, .115, .89), .045, bl, s=14), sphere((s * .062, .150, .89), .020, n, s=10), fuseau([(s * .20, 0, .56), (s * .30, .02, .40), (s * .31, .03, .24)], [.03, .035, .02], [.07, .08, .04], n, haut=(1, 0, 0)),
              fuseau([(s * .09, .02, .02), (s * .10, .17, .02)], [.055, .075], [.03, .025], o, haut=(0, 0, 1))]
    L.append(revolution([(.05, 0), (.035, .06), (0, .14)], o, cotes=12))
    L[-1].rotation_euler, L[-1].location = (-math.pi / 2, 0, 0), (0, .13, .845)
    return joint(L)


def manchots(P, x0=0):
    m = manchot()
    r = np.random.default_rng(2)
    L = []
    for i, (x, y, z, a, e) in enumerate(P):
        o = bpy.data.objects.new("manchot", m.data)
        lier(o)
        o.location, o.scale = (x + x0, y, z), (e,) * 3
        o["a"], o["z"], o["p"] = a, z, r.uniform(0, 6)
        L.append(o)
    return L


def anime_manchots(L, t, saute=0.0, vise=None):
    for o in L:
        o.rotation_euler = (0, .10 * math.sin(t * 5 + o["p"]), math.radians(o["a"]))
        o.location.z = o["z"] + saute * .35 * abs(math.sin(t * 9 + o["p"]))


def ambiance_froide():
    fond((.10, .38, .72), (.30, .52, .72), 1.0, etoiles=False)
    soleil((.55, .60, -.60), 4.0, (1.0, .95, .86), .1)
    soleil((-.7, .5, -.2), 1.3, (.55, .75, 1.0), .4)


def flocons(n=260, g=1, x0=0):
    r = np.random.default_rng(g)
    p = Points("flocons", n, uni("flocon", (1, 1, 1), .8, emission=.35))
    k = r.random((n, 4))

    def pose(t, z=0.0):
        zz = z + ((k[:, 2] - t * .10 * (.5 + k[:, 3])) % 1 - .5) * 16
        p.pose(np.stack([x0 + (k[:, 0] - .5) * 16 + .3 * np.sin(t + k[:, 3] * 9), k[:, 1] * 6 - .6, zz], 1), .018 + .03 * k[:, 3])
    return pose


def drapeau(x, y, z):
    tube([(x, y, z), (x, y, z + .9), (x, y, z + 1.9)], .035, uni("hampe", (.75, .06, .04), .4))
    sphere((x, y, z + 1.95), .10, uni("boule", (.9, .9, .92), .08, 1.0), s=20)


def pole_sud(x0=0):
    h = bloc(x0, mat_glace(H28), g=1)
    P = [(-2.2, .55, 200, 1.25), (-3.2, 1.5, 215, 1.1), (2.3, .7, 160, 1.3), (3.3, 1.7, 150, 1.15), (1.5, 2.6, 175, 1.05), (-1.4, 2.8, 190, 1.1), (-4.4, .9, 230, 1.2), (4.6, 1.0, 140, 1.2)]
    L = manchots([(x, y, float(h(np.array(x), np.array(y))) - .02, a, e) for x, y, a, e in P], x0)
    drapeau(x0 - 1.95, 2.0, 0)
    return L


def glace(d):
    ambiance_froide()
    M = pole_sud()
    s, c, F, N = Bonhomme("s", habit=ARGENT, metal=1.0, rug=.22), Camera(30), Filets(50, (.8, .93, 1), em=1.4), flocons()
    s.met_casque(True)
    lampe((0, -2.6, -6.5), 260, (.65, .85, 1.0), .8)

    def image(t):
        ap = 2.35
        z = -H28 - .55 - 2.0 * (t - ap) ** 2 if t < ap else -H28 - .55 - .05 * math.sin((t - ap) * 5)
        if t > 4.78:
            z -= 9.0 * (t - 4.78) ** 2
        ch = SS(t, 4.6, 4.8)
        s.pose((0, -.1, z), rot(6 * math.sin(t * 4), 8 * math.sin(t * 3), 180), 2.1, agite(mele("plonge", "chute", ch), t, 3.5, .05 + .09 * SS(t, ap, ap + .3)), tete=(-16 * (1 - ch) + 20 * ch, 0, 0))
        F.pose(z, -3 * t, 1.0, .55 * (1 - SS(t, 1.0, 2.0)))
        anime_manchots(M, t)
        N(t, -1)
        u, w = SS(t, .5, 2.2), SS(t, 4.75, 5.3)
        c.pose((1.4 - 1.6 * u, -MIX(8.0, 12.4, u) + 3.4 * SS(t, 2.9, 4.6), MIX(z, -2.1, u) - 1.2 * SS(t, 2.9, 4.6) - 2.2 * w), (0, .3, MIX(z + .8, -2.6, u) - 1.5 * SS(t, 2.9, 4.6) - 2.4 * w), roulis=.05 * math.sin(t))
        return dict(b=(0, 0, z), haut=(0, 0, 0), bas=(0, 0, -H28), hg=(2.1, 0, 0), bg=(2.1, 0, -H28))
    return image


def ours():
    bl, n, cr = uni("ob", (.88, .86, .80), .8), uni("on", (.015, .012, .012), .3), uni("ocr", (.70, .66, .58), .8)
    corps = [fuseau([(0, -.05, .16), (0, 0, .55), (0, .02, 1.05), (0, .04, 1.25)], [.45, .56, .40, .28], [.42, .52, .36, .26], bl, haut=(0, 1, 0))]
    for s in (-1, 1):
        corps += [fuseau([(s * .34, .05, 1.0), (s * .52, .22, .72), (s * .42, .42, .45)], [.16, .15, .14], [.16, .15, .14], bl, haut=(0, 1, 0)),
                  fuseau([(s * .28, .15, .20), (s * .36, .55, .16), (s * .38, .80, .20)], [.22, .19, .17], [.20, .17, .20], bl, haut=(0, 0, 1)), sphere((s * .38, .97, .22), .10, cr, s=16)]
    c = lier(bpy.data.objects.new("ours", None))
    t = lier(bpy.data.objects.new("ours_tete", None))
    te = [sphere((0, 0, .18), .34, bl, s=32), fuseau([(0, .22, .08), (0, .46, .05)], [.17, .13], [.14, .11], bl, haut=(0, 0, 1)), sphere((0, .57, .11), .065, n, s=16)]
    for s in (-1, 1):
        te += [sphere((s * .13, .285, .26), .042, n, s=14), sphere((s * .25, -.05, .46), .11, bl, s=18), sphere((s * .25, .02, .46), .065, cr, s=14)]
    for o in corps:
        o.parent = c
    for o in te:
        o.parent = t
    t.parent = c
    t.location = (0, .08, 1.32)
    return c, t


def jaillit(d):
    """46,34 → 52,02 s : il saute du pôle Sud, puis jaillit au-dessus de la banquise du pôle Nord."""
    ambiance_froide()
    M = pole_sud()
    X = 60.0
    # banquise : eau + plaques de glace, percées du puits
    m = Mat("mer_nord")
    p = m.n("NewGeometry", sortie=0)
    z = m.n("SeparateXYZ", p, sortie=2)
    b = m.bruit(p, .9, 5, .6)
    cz = m.rampe(m.plage(m.math("ADD", z, m.math("MULTIPLY", m.math("SUBTRACT", b, .5), .8)), -7, -.55, lisse=False), (0, (.002, .02, .10)), (.75, (.008, .17, .40)), (.97, (.03, .42, .62)), (1, (.90, .96, 1.0)))
    v = m.n("TexVoronoi", Vector=m.n("VectorMath", p, m.n("CombineXYZ", b, b, 0.0), props={"operation": "ADD"}), Scale=.42, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    fis = m.plage(v, .035, .06)
    ny = m.plage(m.n("SeparateXYZ", m.n("NewGeometry", sortie=1), sortie=2), .5, .7)
    dess = m.melange(fis, (.01, .22, .40), (.88, .94, 1.0))
    c_ = m.melange(m.math("MULTIPLY", ny, 1.0), cz, dess)
    o_ = m.plage(m.attr("creux"), 0, 1, 1.0, .50)
    c_ = m.melange(o_, (.004, .02, .06), c_)
    mm = m.fin(m.principe(c_, .45, normale=m.n("Bump", Strength=.6, Distance=.2, Height=m.math("ADD", m.math("MULTIPLY", fis, .8), m.math("MULTIPLY", b, .6)), sortie=0), emission=c_, force=.22))
    bloc(X, mm, larg=13, relief=.10, g=4)
    margelle_froide(X)
    ou, ot = ours()
    ou.location, ou.scale = (X + 2.75, 1.0, -.02), (1.55,) * 3
    ou.rotation_euler = (0, 0, math.radians(120))
    s, c, F, N, N2 = Bonhomme("s", habit=ARGENT, metal=1.0, rug=.22), Camera(30), Filets(50, (.9, .97, 1), em=1.6), flocons(), flocons(320, 2, X)
    s.met_casque(True)
    rg = np.random.default_rng(3)
    n = 500
    G = Points("neige", n, uni("neige", (.92, .97, 1.0), .7, emission=.3))
    gk, gv = rg.random((n, 3)), rg.normal(0, 1, (n, 3))

    def image(t):
        tc = 2.14
        anime_manchots(M, t, saute=SS(t, .2, .5))
        N(t, 1), N2(t, 3)
        if t < tc:
            if t < 1.05:                                                      # élan, puis plongeon
                u = LI(t, .30, 1.05)
                x, z, pl, Rr = MIX(-1.75, 0, IOS(u)), .75 + 2.9 * math.sin(math.pi * .62 * u), mele("debout", "victoire", SS(t, .1, .35)), rot(-180 * u ** 1.6, 0, -90 * (1 - u))
            else:
                u = t - 1.05
                x, z, pl, Rr = 0, .75 + 2.9 * math.sin(math.pi * .62) - 3.2 * u - 7.5 * u * u, "plonge", rot(-180, 0, 0)
            s.pose((x, -.1 + .5 * (1 - LI(t, .3, .9)), z), Rr, 2.0, agite(pl, t, 3, .03))
            F.pose(z, -3 * t, 1, .6 * SS(t, 1.35, 1.6))
            G.pose(np.zeros((n, 3)) + 99, 0)
            w = SS(t, 1.0, 1.9)
            c.pose((-1.0 + .8 * t, -10.2 + .7 * t, 2.4 - 6.2 * w), (0, .5, 1.1 - 5.4 * w), roulis=-.03)
            return dict(b=(x, 0, z), haut=(X, 0, H28), bas=(X, 0, 0))
        u = t - 2.42                                                          # sort du trou à 2,42 s
        h = H28 * 1.0
        z = -7 + 7.0 * LI(t, tc, 2.42) if u < 0 else h * (1 - (1 - LI(u, 0, 2.2)) ** 2.1) if u < 2.2 else h - .5 * (u - 2.2) ** 2
        s.pose((X, -.1, z + .15), rot(6 * math.sin(t * 5), 6 * math.sin(t * 3), 180 + 420 * OUT(LI(u, .1, 2.0))), 2.1, agite(mele("plonge", "victoire", SS(u, .9, 1.6)), t, 3, .04))
        F.pose(z - 1.2, -4 * t, 1.6, .6 * (1 - SS(u, .4, 1.4)), h=5)
        F.o.location.x = X
        k = np.clip(u, 0, 9)
        q = np.stack([X + gv[:, 0] * (.5 + 1.2 * k), .3 + gv[:, 1] * (.3 + .7 * k), (5.5 * gk[:, 0] + 1.0) * k - 3.0 * k * k], 1)
        G.pose(np.where((u > 0) & (q[:, 2:] > -.1), q, 99.0), .035 + .08 * gk[:, 1])
        d_ = V(X, 0, z) - V(X + 2.75, 1.0, 2.0)
        ot.rotation_euler = (min(.95, math.atan2(max(0, d_[2]), 2.9)), 0, .18)
        w = SS(u, .15, 1.8)
        c.pose((X - .9 + .5 * w, -MIX(8.0, 12.6, w) + .5 * SS(u, 1.8, 3.2), MIX(1.6, 2.6, w)), (X + .5, .4, MIX(1.4, 3.0, w)), roulis=.03 * math.sin(t), tremble=1.6 * math.exp(-max(0, u) * 5) * (u > 0), t=t)
        return dict(b=(X, 0, z), haut=(X, 0, H28), bas=(X, 0, 0), hg=(X - 1.9, 0, H28), bg=(X - 1.9, 0, 0))
    return image


def margelle_froide(x0):
    m = uni("glacon", (.75, .90, 1.0), .3, emission=.1)
    for i in range(9):
        a = (i + .5) / 9 * np.pi
        o = boite((x0 + (W + .20) * math.cos(a), (W + .20) * math.sin(a), .10), (.46, .34, .34), m, biseau=.06)
        o.rotation_euler = (0, 0, a + np.pi / 2)


# ------------------------------------------------------------------ la balançoire et la fin en boucle
def balance(d):
    T, L = decor(90, 0, 0, vert=False)
    s, c = Bonhomme("s", habit=ARGENT, metal=1.0, rug=.22), Camera(30)
    s.met_casque(True)
    m = Mat("trainee")
    m.fin(m.n("MixShader", m.attr("op"), m.n("BsdfTransparent"), m.n("Emission", (.35, .85, 1.0), 2.6)))
    n = 60
    a = np.linspace(0, 2 * np.pi, 13)
    TR = maillage("trainee", np.zeros((n * 13, 3)), grille(13, n), m.m, attrs=("op",))
    pos = lambda t: 12.6 * math.cos(2 * math.pi * t / 1.9 + .15)

    def image(t):
        z, z2 = pos(t), pos(t - .01)
        v = (z - z2) / .01
        s.pose((0, -.1, z), rot(6 * math.sin(t * 4), 6 * math.sin(t * 5), 180), 2.5, agite("victoire", t, 3, .05))
        q = np.array([pos(t - .011 * i) for i in range(n)])
        k = np.linspace(1, 0, n)
        r = .55 * k ** .7
        P = np.stack([r[:, None] * np.cos(a), .10 + .6 * r[:, None] * np.sin(a), q[:, None] + 0 * a], -1)
        bouge(TR, P.reshape(-1, 3), op=np.repeat(.55 * k ** 1.5, 13))
        c.pose((2.2 * math.sin(.4 - .3 * t), -24.5 + 1.2 * t, .8), (0, 0, 0), roulis=.10 * math.sin(2 * math.pi * t / 1.9))
        return dict(b=(0, 0, z))
    return image


def fin(d):
    """55 → 58 s : arrêté tout en haut, il nous regarde… et l'image finit exactement là où la vidéo commence."""
    T, L = decor(47, 2.5, 20)
    s, c, F = Bonhomme("s", habit=ORANGE), Camera(30), Filets(20)

    def image(t):
        z = 12.6 - 2.2 * (1 - LI(t, 0, .8)) ** 2 + .12 * math.sin(max(0, t - .8) * 3.2) * (1 - SS(t, 2.3, 2.9))
        ph = SS(t, .85, 1.15) * (1 - SS(t, 2.45, 2.75))                       # il hausse les épaules
        haus = ((-.33, .13, .33), (.33, .13, .33), (-.09, .02, -.32), (.09, .02, -.32))
        k = LI(t, 2.45, 2.98)
        s.pose(P0 + (0, 0, z), rot(0, 6 * ph * math.sin(t * 3), 180 + 24 * math.sin(t * 2.6) * k), 2.1, mele(mele("victoire", haus, SS(t, .5, 1.0)), agite("chute", t - d, 2.6, .10), k),
               tete=(8 * SS(t, 1.4, 1.6) * (1 - k), 12 * ph, 0), bouche=MIX(.25, .95, k), yeux=(1.1 if not 1.72 < t < 1.82 else .08) + .15 * k, regard=(0, -.9 * SS(t, 1.95, 2.1)), sourcil=MIX(-.6 * ph, 1, k))
        F.pose(z, 0, 1, 0)
        u = SS(t, 1.9, 2.98)
        a = V(1.4, -7.6, z + 4.2)
        b = V(0, .2, z - 1.5)
        c.pose(MIX(V(.4, -6.0, z + .5), a, u), MIX(V(0, .2, z + .15), b, u))
        return dict(b=(0, 0, z))
    return image


SCENES = {k: globals()[k] for k in COUPES if k in globals()}
