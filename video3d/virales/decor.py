"""Décors « beaux graphismes » (01/01/2027) : ciels avec nuages, studio à grands réflecteurs, vrai verre, métaux brossés, roche, béton, bois.
Tout est calculé, rien ne vient d'ailleurs. S'utilise avec base.py et perso.py."""
from base import *
from perso import *
from terre import revolution, joint, couche, pose_cam, fleche


def rendu(expo=0.0, look="AgX - Punchy", verre=0, diffus=2, lumieres=False):
    """verre : nombre de traversées (8 pour un vrai verre) ; diffus : rebonds de lumière."""
    s = bpy.context.scene
    s.view_settings.look, s.view_settings.exposure = look, expo
    c = s.cycles
    c.diffuse_bounces = diffus
    if verre:
        c.max_bounces, c.transmission_bounces, c.glossy_bounces = max(verre, 4), verre, max(3, verre // 2)
        c.sample_clamp_indirect = 4


# ------------------------------------------------------------------ mondes
def ciel(sol=(.3, -.6, .5), zenith=(.055, .20, .62), horizon=(.55, .76, .98), bas=(.30, .36, .42), nuages=.5, ech=1.1, force=1.0, halo=1.0, defile=0.0, ambiance=1.0, teinte_nuage=(1, 1, 1), g=0.0):
    """Ciel dégradé, halo du soleil et nuages en perspective (projetés sur un plafond). nuages 0..1 = couverture.
    Renvoie la matière et le décalage des nuages (noeud Mapping) pour les faire avancer."""
    m = Mat("ciel", monde=True)
    d = m.n("TexCoord", sortie=0)
    z = m.n("SeparateXYZ", d, sortie=2)
    c = m.melange(m.math("POWER", m.plage(z, -.02, .75, lisse=False), .55), horizon, zenith)
    s = np.array(sol, float) / np.linalg.norm(sol)
    dot = m.n("VectorMath", d, tuple(s), props={"operation": "DOT_PRODUCT"}, sortie=1)
    h = m.math("MULTIPLY", m.math("POWER", m.math("MAXIMUM", dot, 0), 24), .55 * halo)
    c = m.melange(h, c, (1.0, .93, .78), "ADD")
    k = None
    if nuages:
        zz = m.math("MAXIMUM", m.math("ADD", z, .10), .03)
        p = m.n("VectorMath", d, m.n("CombineXYZ", zz, zz, 1.0), props={"operation": "DIVIDE"})
        k = m.n("Mapping", p, Location=(defile + g, g * 1.7, 0), Scale=(ech, ech, 0), sortie=None)
        v = k.outputs[0]
        b = m.bruit(v, 1.0, 7, .56, .25)
        lum = m.bruit(m.n("VectorMath", v, tuple(.10 * s[:2]) + (0,), props={"operation": "ADD"}), 1.0, 5, .56, .25)
        a0 = MIX(.66, .36, nuages)
        a = m.plage(b, a0, a0 + .13)
        a = m.math("MULTIPLY", a, m.plage(z, .0, .16))
        om = m.plage(m.math("SUBTRACT", b, lum), -.05, .06)
        cn = m.melange(om, tuple(x * .55 for x in horizon), teinte_nuage)
        cn = m.melange(m.plage(b, a0 + .10, a0 + .32), cn, tuple(.72 * x for x in teinte_nuage))
        c = m.melange(a, c, cn)
    c = m.melange(m.plage(z, -.03, .0), bas, c)
    vue = m.n("Background", c, force)
    amb = m.n("Background", m.melange(m.plage(z, -.2, .6), tuple(x * .8 for x in bas), tuple(.5 * (x + y) for x, y in zip(zenith, horizon))), ambiance)
    lp = m.n("LightPath", sortie=None)
    cam = m.math("MAXIMUM", lp.outputs[0], m.math("MAXIMUM", lp.outputs[3], lp.outputs[6]), borne=True)     # caméra, reflet, traversée du verre
    m.t.links.new(m.n("MixShader", cam, amb, vue), m.sortie.inputs[0])
    return m, k


def studio(haut=(.02, .16, .24), bas=(.004, .03, .05), amb=(.5, .65, .8), force=.35, lueur=(.10, .55, .70), centre=(0, 1, .05), large=3.0):
    """Fond de studio : dégradé sombre et grande lueur ronde derrière le sujet (pour détacher le verre)."""
    m = Mat("studio", monde=True)
    d = m.n("TexCoord", sortie=0)
    z = m.n("SeparateXYZ", d, sortie=2)
    c = m.melange(m.plage(z, -.5, .7), bas, haut)
    s = np.array(centre, float) / np.linalg.norm(centre)
    dot = m.n("VectorMath", d, tuple(s), props={"operation": "DOT_PRODUCT"}, sortie=1)
    c = m.melange(m.math("POWER", m.math("MAXIMUM", dot, 0), large * 4), c, lueur, "ADD")
    lp = m.n("LightPath", sortie=None)
    cam = m.math("MAXIMUM", lp.outputs[0], lp.outputs[6], borne=True)
    m.t.links.new(m.n("MixShader", cam, m.n("Background", amb, force), m.n("Background", c, 1.0)), m.sortie.inputs[0])
    return m


def panneau(p, cible, taille, force, coul=(1, 1, 1), ratio=1.0, vu=False):
    """Grand réflecteur rectangulaire : beaux reflets longs sur le verre et le métal."""
    o = lampe(p, force, coul, type_="AREA", cible=cible, taille=taille)
    o.data.shape, o.data.size, o.data.size_y = "RECTANGLE", taille, taille * ratio
    o.visible_camera = vu
    return o


# ------------------------------------------------------------------ matières
def pos(m, ech=1.0, objet=False):
    p = m.n("TexCoord", sortie=3) if objet else m.n("NewGeometry", sortie=0)
    return p if ech == 1 else m.n("Mapping", p, Scale=(ech, ech, ech))


def relief_(m, h, f=.3, dist=.05, n=None):
    return m.n("Bump", Strength=f, Distance=dist, Height=h, Normal=n, sortie=0)


def metal(nom="metal", coul=(.55, .57, .60), rug=.28, brosse=0.0, use=.3, ech=1.0, objet=True, axe=2):
    """Métal avec micro-rayures et traces d'usage."""
    m = Mat(nom)
    p = pos(m, ech, objet)
    s = [1.0, 1.0, 1.0]
    s[axe] = .04
    fin = m.bruit(m.n("Mapping", p, Scale=tuple(60 * x for x in s)), 1.0, 2, .6)
    gr = m.bruit(p, 2.3, 5, .6)
    c = m.melange(m.math("MULTIPLY", m.plage(gr, .4, .72), use), coul, tuple(x * .45 for x in coul))
    r = m.math("ADD", rug, m.math("MULTIPLY", m.math("SUBTRACT", gr, .5), .35 * use + .05), borne=True)
    n = relief_(m, fin, .05 + .25 * brosse, .01) if brosse else None
    return m.fin(m.principe(c, r, 1.0, normale=n))


def peinture(nom, coul, rug=.32, ecaille=0.0, ech=1.0, objet=True, rouille=(.20, .06, .02)):
    """Peinture épaisse ; ecaille 0..1 laisse voir la rouille."""
    m = Mat(nom)
    p = pos(m, ech, objet)
    b = m.bruit(p, 2.0, 6, .62)
    c = m.melange(m.plage(b, .35, .75), coul, tuple(x * .72 for x in coul))
    if not ecaille:
        return m.fin(m.principe(c, rug, normale=relief_(m, b, .05, .02), Coat_Weight=.25, Coat_Roughness=.15))
    f = m.plage(m.bruit(p, 3.3, 9, .66), .66 - .32 * ecaille, .70 - .32 * ecaille)
    ro = m.melange(m.bruit(p, 9, 5, .7), rouille, tuple(min(1, x * 2.6) for x in rouille))
    return m.fin(m.principe(m.melange(f, c, ro), m.math("ADD", rug, m.math("MULTIPLY", f, .5)), normale=relief_(m, m.math("ADD", m.math("MULTIPLY", f, -1.0), m.math("MULTIPLY", m.bruit(p, 30, 4), .3)), .35, .02)))


def beton(nom="beton", coul=(.42, .41, .39), ech=1.0, humide=0.0, objet=False):
    m = Mat(nom)
    p = pos(m, ech, objet)
    a, b, v = m.bruit(p, .55, 8, .62), m.bruit(p, 7, 8, .7), m.n("TexVoronoi", Vector=p, Scale=22, sortie=0)
    c = m.melange(m.plage(a, .3, .72), tuple(x * .68 for x in coul), coul)
    c = m.melange(m.math("MULTIPLY", m.plage(b, .5, .75), .35), c, tuple(x * .5 for x in coul))
    h = m.math("ADD", b, m.math("MULTIPLY", m.plage(v, 0, .25), .35))
    r = .85 if not humide else m.plage(a, .42, .58, .85, MIX(.8, .08, humide))
    return m.fin(m.principe(c, r, normale=relief_(m, h, .35, .04)))


def bois(nom="bois", c1=(.34, .16, .06), c2=(.13, .05, .018), ech=1.0, axe=0, rug=.45):
    m = Mat(nom)
    s = [1.0, 1.0, 1.0]
    s[axe] = .08
    p = m.n("Mapping", m.n("TexCoord", sortie=3), Scale=tuple(x * ech for x in s))
    b = m.bruit(p, 3.0, 4, .6, 1.2)
    an = m.math("FRACT", m.math("MULTIPLY", b, 9.0))
    f = m.bruit(p, 40, 3, .6)
    c = m.melange(m.plage(an, .1, .95), c1, c2)
    c = m.melange(m.math("MULTIPLY", m.plage(f, .5, .7), .4), c, c2)
    return m.fin(m.principe(c, rug, normale=relief_(m, f, .12, .02), Coat_Weight=.2, Coat_Roughness=.3))


def roche(nom="roche", c=((.20, .15, .12), (.34, .27, .21), (.10, .08, .075)), ech=1.0, strates=0.0, bump=.8, objet=False, rug=.9, emission=None, force=0.0):
    """Roche fendue ; strates 0..1 ajoute des couches horizontales ondulées."""
    m = Mat(nom)
    p = pos(m, ech, objet)
    a = m.bruit(p, .7, 9, .6, .3)
    v = m.n("TexVoronoi", Vector=m.n("VectorMath", p, m.n("TexNoise", Vector=p, Scale=1.2, Detail=4.0, sortie=1), props={"operation": "ADD"}), Scale=1.1, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    fen = m.plage(v, 0, .06)
    f = m.bruit(p, 9, 7, .68)
    k = a
    if strates:
        z = m.n("SeparateXYZ", p, sortie=2)
        st = m.bruit(m.n("CombineXYZ", m.math("MULTIPLY", a, .5), 0.0, m.math("ADD", m.math("MULTIPLY", z, 1.6), m.math("MULTIPLY", a, .8))), 1.6, 4, .7)
        k = m.math("ADD", m.math("MULTIPLY", a, 1 - strates), m.math("MULTIPLY", st, strates))
    co = m.rampe(m.plage(k, .30, .70, lisse=False), (0, c[2]), (.45, c[0]), (1, c[1]))
    co = m.melange(m.math("MULTIPLY", m.math("SUBTRACT", 1.0, fen), .75), co, tuple(x * .35 for x in c[2]))
    co = m.melange(m.math("MULTIPLY", m.plage(f, .5, .8), .30), co, tuple(min(1, x * 1.5) for x in c[1]))
    h = m.math("ADD", m.math("MULTIPLY", fen, .55), m.math("ADD", m.math("MULTIPLY", a, .8), m.math("MULTIPLY", f, .28)))
    return m.fin(m.principe(co, rug, normale=relief_(m, h, bump, .12), emission=emission, force=force))


def verre(nom="verre", coul=(.97, 1.0, .99), ior=1.5, rug=0.0, teinte=None, dens=.6):
    """Vrai verre (réfraction). Demande rendu(verre=8)."""
    m = Mat(nom)
    g = m.n("BsdfGlass", coul, rug, ior)
    lp = m.n("LightPath", sortie=1)                                     # les ombres passent à travers
    m.fin(m.n("MixShader", m.math("MULTIPLY", lp, .85), g, m.n("BsdfTransparent", coul)))
    if teinte:
        m.t.links.new(m.n("VolumeAbsorption", teinte, dens), m.sortie.inputs[1])
    return m.m


def eau(nom="eau", coul=(.80, .95, 1.0), teinte=(.25, .75, .95), dens=.25, vagues=.25, ech=2.0):
    m = Mat(nom)
    b = m.bruit(pos(m), ech, 3)
    g = m.n("BsdfGlass", coul, 0.0, 1.33, relief_(m, b, vagues, .1))
    m.fin(m.n("MixShader", m.math("MULTIPLY", m.n("LightPath", sortie=1), .9), g, m.n("BsdfTransparent", coul)))
    if dens:
        m.t.links.new(m.n("VolumeAbsorption", teinte, dens), m.sortie.inputs[1])
    return m.m


def brille(nom, coul, force, opacite=None):
    m = Mat(nom)
    e = m.n("Emission", coul, force)
    return m.fin(e if opacite is None else m.n("MixShader", m.attr(opacite) if isinstance(opacite, str) else opacite, m.n("BsdfTransparent"), e))


def feu(nom="feu", ech=1.2, force=9.0, c=((1.0, .10, .01), (1.0, .42, .05), (1.0, .88, .45))):
    """Bouffée de flamme : claire au cœur, rouge au bord."""
    m = Mat(nom)
    f = m.math("SUBTRACT", 1.0, m.n("LayerWeight", .5, sortie=1))
    b = m.plage(m.bruit(pos(m), ech, 3), .3, .7, .2, 1.0)
    k = m.math("MULTIPLY", m.math("POWER", f, 1.6), b)
    a = m.math("MULTIPLY", k, m.attr("op"), borne=True)
    return m.fin(m.n("MixShader", a, m.n("BsdfTransparent"), m.n("Emission", m.rampe(k, (0, c[0]), (.45, c[1]), (.9, c[2])), force)))


def disque(r, mat, z=0.0, n=96):
    o = revolution([(0.001, z), (r, z)], mat, cotes=n)
    return o


def sol(mat, z=0.0, t=60.0):
    o = maillage("sol", [(-t, -t, z), (t, -t, z), (t, t, z), (-t, t, z)], [(0, 1, 2, 3)], mat, lisse=False)
    return o


def caillou(mat, g=1, r=1.0, s=24):
    """Un caillou irrégulier (modèle pour semis)."""
    o = sphere((0, 0, 0), r, mat, s=s)
    co = np.zeros(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    q = co / (np.linalg.norm(co, axis=1)[:, None] + 1e-9)
    rg = np.random.default_rng(g)
    d = np.ones(len(co))
    for _ in range(9):                                                  # facettes : on coupe par des plans
        v = rg.normal(0, 1, 3)
        v /= np.linalg.norm(v)
        d = np.minimum(d, rg.uniform(.62, .95) / np.maximum(q @ v, 1e-3))
    bouge(o, q * (r * d * (1 + .05 * bruit2(q[:, 0] * 4 + g, q[:, 1] * 4 + q[:, 2] * 3)))[:, None])
    return couche(o)


class Eclats:
    """Morceaux qui volent : n copies d'un modèle, position, rotation et taille libres à chaque image (un seul maillage)."""

    def __init__(self, n, mat, forme="eclat", g=1, nom="eclats"):
        r = np.random.default_rng(g)
        self.n, self.r = n, r
        if forme == "eclat":
            B = np.array([(-.5, -.35, -.06), (.55, -.25, -.05), (.1, .6, -.04), (-.42, -.28, .06), (.45, -.2, .06), (.06, .48, .05)])
            F = [(0, 2, 1, 1), (3, 4, 5, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
        else:
            B = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
            F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        self.k = len(B)
        self.B = B[None] * r.uniform(.6, 1.3, (n, 1, 3)) + (r.normal(0, .07, (n, self.k, 3)) if forme == "eclat" else 0)
        f = (np.array(F)[None] + self.k * np.arange(n)[:, None, None]).reshape(-1, 4)
        self.o = maillage(nom, np.zeros((n * self.k, 3)), f, mat, lisse=False)
        self.axe = r.normal(0, 1, (n, 3))
        self.axe /= np.linalg.norm(self.axe, axis=1)[:, None]

    def pose(self, P, tours, ech):
        a = np.broadcast_to(np.asarray(tours, float), (self.n,))[:, None, None]
        b, x = self.B, self.axe[:, None]
        q = b * np.cos(a) + np.cross(np.broadcast_to(x, b.shape), b) * np.sin(a) + x * (b * x).sum(-1, keepdims=True) * (1 - np.cos(a))
        e = np.broadcast_to(np.asarray(ech, float), (self.n,))[:, None, None]
        bouge(self.o, (q * e + np.asarray(P)[:, None]).reshape(-1, 3))


class Fumee:
    """Bouffées : p0 + v·âge, qui grossissent et s'effacent. À recalculer pour chaque instant."""

    def __init__(self, n, coul=(.9, .92, .95), dens=.5, em=.3, ech=1.3, g=1, mat=None):
        self.r = np.random.default_rng(g)
        self.n, self.k, self.d = n, self.r.random((n, 4)), self.r.normal(0, 1, (n, 3))
        self.p = Points("fumee", n, mat or bouffee(f"fumee{g}", coul, dens, em, ech))

    def jet(self, p, v, t, vie=1.0, r0=.05, r1=.5, op=1.0, etal=.3, debut=0.0, fin=99.0, courbe=(0, 0, 0)):
        """Jet continu depuis p dans la direction v, allumé entre debut et fin."""
        age = (self.k[:, 0] + t / vie) % 1 * vie
        ne = t - age
        u = age / vie
        P = np.asarray(p, float) + (np.asarray(v, float) + self.d * etal * np.linalg.norm(v)) * age[:, None] + .5 * np.asarray(courbe, float) * age[:, None] ** 2
        o = op * (1 - u) ** 1.3 * np.clip(u * 9, 0, 1) * (ne >= debut) * (ne <= fin)
        self.p.pose(P, (r0 + (r1 - r0) * u ** .7) * (.6 + .8 * self.k[:, 1]), op=o)

    def eclate(self, p, t, r=1.5, r0=.1, r1=.6, op=1.0, duree=1.5, haut=.3, plat=1.0):
        """Nuage qui part d'un point à t = 0."""
        if t < 0:
            return self.p.pose(np.zeros((self.n, 3)), 0, op=0)
        u = 1 - math.exp(-4.5 * t / duree)
        q = self.d / (np.linalg.norm(self.d, axis=1)[:, None] + 1e-9) * (.25 + .75 * self.k[:, 1:2] ** .5)
        P = np.asarray(p, float) + q * r * u * np.array([1, 1, plat]) + np.array([0, 0, haut * t])
        self.p.pose(P, (r0 + (r1 - r0) * u) * (.5 + self.k[:, 2]), op=op * max(0, 1 - t / duree) ** 1.4)


# ------------------------------------------------------------------ espace et planète (01/01/2027)
class Cosmos:
    """Fond de l'espace : dégradé, étoiles, voile lumineux. regle(k) : 0 = ciel bleu de jour, 1 = espace."""

    def __init__(self, haut=(.010, .016, .075), bas=(.030, .075, .24), voile=(.20, .07, .42), jour=None, amb=(.42, .55, .80), force=.55, etoiles=1.0, k=1.0):
        m = Mat("cosmos", monde=True)
        v = m.n("TexCoord", sortie=0)
        z = m.n("SeparateXYZ", v, sortie=2)
        c = m.melange(m.plage(z, -.6, .8), bas, haut)
        b = m.bruit(v, 1.6, 6, .6, .8)
        c = m.melange(m.math("MULTIPLY", m.plage(b, .45, .80), .8), c, voile, "ADD")
        e = m.n("TexVoronoi", Vector=v, Scale=75.0, sortie=None)
        g = m.n("SeparateColor", e.outputs[1], sortie=None).outputs
        et = m.math("MULTIPLY", m.plage(e.outputs[0], m.math("ADD", .05, m.math("MULTIPLY", g[0], .09)), .02), m.plage(g[1], .45, .9))
        c = m.melange(m.math("MULTIPLY", et, etoiles, borne=True), c, m.melange(g[2], (2.6, 2.1, 1.6), (1.6, 2.1, 2.8)))
        self.v = m.n("Value", sortie=None)
        self.v.outputs[0].default_value = k
        if jour:
            zen, hor = jour
            j = m.melange(m.math("POWER", m.plage(z, -.05, .75, lisse=False), .55), hor, zen)
            c = m.melange(self.v.outputs[0], j, c)
        lp = m.n("LightPath", sortie=None)
        cam = m.math("MAXIMUM", lp.outputs[0], lp.outputs[6], borne=True)
        m.t.links.new(m.n("MixShader", cam, m.n("Background", amb, force), m.n("Background", c, 1.0)), m.sortie.inputs[0])

    def regle(self, k):
        self.v.outputs[0].default_value = float(k)


class Globe:
    """Terre vue de l'espace : relief peint, nuages, liseré d'atmosphère. pose(p, la, lo, tour, k) tourne (la, lo) vers le haut (+z)."""

    def __init__(self, r=5.0, nuages=True, atm=True, nl=180):
        import terre as T
        self.T, self.r = T, r
        th, ph = np.linspace(1e-3, np.pi - 1e-3, nl), np.linspace(0, 2 * np.pi, nl * 2)
        P, H = np.meshgrid(ph, th)
        D = np.stack([np.sin(H) * np.cos(P), np.sin(H) * np.sin(P), np.cos(H)], -1).reshape(-1, 3)
        s = T.lit(D)
        h = .006 * SS(s[:, 0], .46, .56)
        self.e = lier(bpy.data.objects.new("globe", None))
        o = maillage("globe", D * (r * (1 + h))[:, None], grille(nl * 2, nl)[:, ::-1], T.mat_surface(), vects=("geo",))
        bouge(o, geo=D)
        L = [o]
        if nuages:
            m = Mat("nuages_g")
            g = m.attr("geo", True)
            b = m.bruit(m.n("Mapping", g, Scale=(1, 1, 1.8)), 3.2, 9, .62, .9)
            a = m.math("MULTIPLY", m.plage(b, .50, .68), .92)
            m.fin(m.n("MixShader", a, m.n("BsdfTransparent"), m.principe((.95, .97, 1), .9, emission=(.8, .9, 1), force=.06)))
            o = maillage("nuages_g", D * r * 1.014, grille(nl * 2, nl)[:, ::-1], m.m, vects=("geo",))
            bouge(o, geo=D)
            o.visible_shadow = False
            L.append(o)
            self.nu = o
        if atm:
            m = Mat("atm")
            f = m.n("LayerWeight", .5, sortie=1)
            a = m.math("MULTIPLY", m.plage(f, .45, .76), m.plage(f, .99, .74))
            m.fin(m.n("MixShader", m.math("MULTIPLY", a, .85), m.n("BsdfTransparent"), m.n("Emission", (.18, .52, 1.0), 1.25)))
            o = maillage("atm", D * r * 1.075, grille(nl * 2, nl)[:, ::-1], m.m)
            o.visible_shadow = False
            L.append(o)
        for o in L:
            o.parent = self.e

    def pose(self, p=(0, 0, 0), la=20, lo=10, tour=0.0, k=1.0, R=None):
        G = self.T.repere(la, lo, tour)                                       # décor → géographie ; l'inverse est sa transposée
        M = Matrix([[float(x) for x in l] for l in G.T])
        if R is not None:
            M = R @ M
        self.e.matrix_world = Matrix.Translation(Vector(p)) @ M.to_4x4() @ Matrix.Diagonal((k, k, k, 1))


class Lune:
    def __init__(self, r=1.0):
        m = Mat("lune")
        p = m.n("TexCoord", sortie=3)
        b = m.bruit(p, 1.6 / r, 7, .62)
        v = m.n("TexVoronoi", Vector=p, Scale=5.0 / r, sortie=0)
        c = m.melange(m.plage(b, .42, .62), (.20, .20, .22), (.62, .61, .58))
        h = m.math("ADD", m.math("MULTIPLY", m.plage(v, .0, .35), .6), m.bruit(p, 9 / r, 6, .7))
        self.o = sphere((0, 0, 0), r, m.fin(m.principe(c, .95, normale=relief_(m, h, .6, .06 * r))), s=96)


def trouee(w, h, cx, cz, r, y, mat, nom="trouee", n=96, ep=.10):
    """Plaque verticale (plan xz) percée d'un hublot rond."""
    a = np.linspace(0, 2 * np.pi, n + 1)
    ci = np.stack([cx + r * np.cos(a), np.sin(a) * r + cz], 1)
    k = np.minimum(np.where(np.cos(a) > 0, (w / 2 - cx) / np.maximum(np.cos(a), 1e-6), (w / 2 + cx) / np.maximum(-np.cos(a), 1e-6)), np.where(np.sin(a) > 0, (h - cz) / np.maximum(np.sin(a), 1e-6), cz / np.maximum(-np.sin(a), 1e-6)))
    ext = np.stack([cx + k * np.cos(a), cz + k * np.sin(a)], 1)
    co = [np.stack([q[:, 0], np.full(n + 1, y + e), q[:, 1]], 1) for q, e in ((ext, 0), (ci, 0), (ci, ep), (ext, ep))]
    return maillage(nom, np.concatenate(co), grille(n + 1, 4), mat, lisse=False)


def torons(n, r, R, pas, z0, z1, mat, k=26, ame=True):
    """Câble d'acier : n brins enroulés en hélice. Renvoie un tube par brin (déformables)."""
    L = []
    m = max(20, int((z1 - z0) / pas * k))
    z = np.linspace(z0, z1, m)
    for i in range(n):
        a = i / n * 2 * np.pi + (z - z0) / pas * 2 * np.pi
        L.append(tube(np.stack([R * np.cos(a), R * np.sin(a), z], 1), r, mat, cotes=12, nom="toron"))
    if ame:
        L.append(tube(np.stack([0 * z, 0 * z, z], 1), r, mat, cotes=12, nom="toron"))
    return L


def rond(r, e, mat, n=72, cotes=14):
    """Anneau (tore) dans le plan xy."""
    a = np.linspace(0, 2 * np.pi, n + 1)
    return tube(np.stack([r * np.cos(a), r * np.sin(a), 0 * a], 1), e, mat, cotes=cotes, nom="anneau")
