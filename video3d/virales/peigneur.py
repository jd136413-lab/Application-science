"""Lac Peigneur, 20 novembre 1980 : le lac qui s'est vidé comme une baignoire. Fil rouge : un canard de bain géant, et le bouchon rouge au bout de sa chaîne.
Jouets, pas à l'échelle. Le fond du lac et la mine sont vus en coupe (plan y = 0, caméra du côté −y)."""
from decor import *
import terre as T
from arret import lit_co, mat4, famille, fusion, Copies
from kola import ouvrier

JAUNE, ORANGE, ROUGE = (1.0, .56, .008), (1.0, .20, .01), (.84, .022, .02)
DEG = math.radians


# ------------------------------------------------------------------ la vedette : le canard
class Canard:
    """Canard de bain, long d'environ 1 (regarde vers +y), ligne de flottaison à l'origine."""

    def __init__(self, coul=JAUNE):
        v = uni("vinyle", coul, .22, Coat_Weight=.8, Coat_Roughness=.06, Subsurface_Weight=.12, Subsurface_Radius=(.10, .05, .01))
        be = uni("bec", (1.0, .17, .006), .25, Coat_Weight=.6)
        bl, no = uni("oeil_b", (.96, .96, .96), .12, Coat_Weight=1), uni("oeil_n", (.008, .008, .012), .08, Coat_Weight=1)
        self.e = lier(bpy.data.objects.new("canard", None))
        co = fuseau([(0, -.62, .40), (0, -.47, .24), (0, -.16, .10), (0, .18, .10), (0, .42, .17)], [.035, .20, .37, .37, .20], [.03, .13, .28, .29, .20], v, cotes=40, n=50)
        cou = fuseau([(0, .20, .20), (0, .24, .44), (0, .25, .58)], [.26, .19, .20], [.26, .19, .20], v, haut=(0, 1, 0), cotes=32)
        for o in (co, cou):
            o.parent = self.e
        self.t = lier(bpy.data.objects.new("tete_c", None))
        self.t.parent = self.e
        self.L = {}

        def tete(n, o):
            o.parent = self.t
            self.L[n] = o
        tete("crane", sphere((0, 0, .13), .265, v, s=48))
        for n, z, s in (("haut", .085, 1), ("bas", .055, -1)):
            tete(n, fuseau([(0, .19, 0), (0, .33, .005 * s), (0, .46, .035 * s + .01)], [.135, .125, .055], [.045, .035, .016], be, cotes=24, n=20))
            self.L[n].location = (0, 0, z)
        for c, s in (("g", -1), ("d", 1)):
            tete("oeil" + c, sphere((0, 0, 0), .078, bl, s=28))
            tete("pup" + c, sphere((0, 0, 0), .042, no, s=22))
            tete("ref" + c, sphere((0, 0, 0), .013, uni("reflet_o", (1, 1, 1), .2, emission=1.5), s=10))
            tete("sour" + c, fuseau([(-.06, 0, 0), (0, .012, .014), (.06, 0, 0)], [.013, .018, .013], [.013, .018, .013], uni("sourcil_c", (.45, .13, .005), .6)))
        self.a = []
        for s in (-1, 1):
            o = fuseau([(0, .22, 0), (0, .0, -.02), (0, -.24, .02), (0, -.40, .12)], [.05, .075, .06, .015], [.10, .155, .11, .02], v, cotes=24, n=30)
            o.parent = self.e
            self.a.append((s, o))

    def pose(self, M, tete=(0, 0, 0), yeux=1.0, regard=(0, 0), bec=0.0, sourcil=0.0, ailes=0.0):
        """tete = (baisse, penche, tourne) en degrés ; sourcil 1 = inquiet, −1 = fâché ; ailes 0..1 levées."""
        self.e.matrix_world = M
        self.t.matrix_local = Matrix.Translation((0, .25, .60)) @ rot(-tete[0], tete[1], tete[2]).to_4x4()
        L = self.L
        L["haut"].rotation_euler, L["bas"].rotation_euler = (.16 * bec, 0, 0), (-.50 * bec, 0, 0)
        for c, s in (("g", -1), ("d", 1)):
            L["oeil" + c].location, L["oeil" + c].scale = (s * .108, .197, .205), (1, .55, 1.15 * yeux)
            px, pz = s * .102 + .026 * regard[0], .205 + .030 * regard[1]
            L["pup" + c].location, L["pup" + c].scale = (px, .238 - .25 * abs(px - s * .108), pz), (1, .4, min(1.1, yeux * 1.2))
            L["ref" + c].location = (px + .014, .254 - .25 * abs(px - s * .108), pz + .018)
            L["sour" + c].location, L["sour" + c].rotation_euler = (s * .112, .205, .315 + .03 * max(0, yeux - 1)), (0, s * .45 * sourcil, 0)
        for s, o in self.a:
            o.location, o.rotation_euler = (s * (.335 + .05 * ailes), .02, .20 + .03 * ailes), (.1, s * (-.25 - 1.15 * ailes), 0)


def bouchon_():
    """Bouchon de baignoire en caoutchouc rouge (rayon 1, posé sur z = 0) et son anneau."""
    r, ch = uni("caoutchouc", ROUGE, .38, Coat_Weight=.35), metal("chrome", (.86, .88, .92), .10, 0, .05)
    L = [revolution([(0, 0), (.74, 0), (.80, .03), (.88, .50), (.98, .52), (1.02, .57), (1.02, .66), (.97, .72), (.30, .76), (.26, .82), (0, .82)], r, cotes=64)]
    a = np.linspace(0, 2 * np.pi, 33)
    L.append(tube(np.stack([.20 * np.cos(a), 0 * a, .98 + .20 * np.sin(a)], 1), .045, ch, cotes=12))
    o = fusion(L, "bouchon")
    return o


class Chaine:
    """Chaînette à billes le long d'une courbe."""

    def __init__(self, n, r=.07):
        m = metal("chrome_ch", (.86, .88, .92), .12, 0, .05)
        self.r, self.o = r, Copies(fusion([sphere((0, 0, 0), r, m, s=18)], "bille"), n, "chaine", lisse=True)

    def pose(self, f):
        """f(s) → points, s en longueur depuis le bouchon."""
        self.o.pose(f(np.arange(self.o.n) * self.r * 2.35))


# ------------------------------------------------------------------ engins
def tour_acier(h, b, c, mat, e=.045, n=6, z0=0.0):
    """Derrick : treillis à 4 pieds (demi-base b, demi-sommet c)."""
    L = []
    f = lambda z: MIX(b, c, z / h)
    C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    Z = [h * (1 - (1 - i / n) ** 1.2) for i in range(n + 1)]
    for x, y in C:
        L.append(tube([(x * f(0), y * f(0), z0), (x * f(h), y * f(h), z0 + h)], e, mat, cotes=8))
    for i in range(n + 1):
        for (x, y), (u, v) in zip(C, C[1:] + C[:1]):
            L.append(tube([(x * f(Z[i]), y * f(Z[i]), z0 + Z[i]), (u * f(Z[i]), v * f(Z[i]), z0 + Z[i])], e * .6, mat, cotes=6))
            if i < n:
                for p, q in (((x, y), (u, v)), ((u, v), (x, y))):
                    L.append(tube([(p[0] * f(Z[i]), p[1] * f(Z[i]), z0 + Z[i]), (q[0] * f(Z[i + 1]), q[1] * f(Z[i + 1]), z0 + Z[i + 1])], e * .45, mat, cotes=5))
    return L


def plateforme(h=5.2, nom="plateforme"):
    """Plateforme de forage jouet : flotteur, pont, cabines, grue et derrick rouge et blanc. Eau à z = 0."""
    ro, bl, ja, gr, no = peinture("pf_r", (.86, .05, .02), .35, .12), uni("pf_b", (.93, .93, .90), .4), peinture("pf_j", (1.0, .55, .02), .35), metal("pf_g", (.46, .48, .52), .4, 0, .4), uni("pf_n", (.03, .035, .05), .5)
    vi = uni("pf_v", (1, .78, .36), .2, emission=1.1)
    L = [boite((0, 0, .02), (3.3, 2.3, .55), ro, biseau=.10), boite((0, 0, .33), (3.4, 2.4, .08), ja, biseau=.02)]
    for x in (-1.4, 0, 1.4):
        for y in (-.95, .95):
            L.append(revolution([(.10, .3), (.10, .95)], gr, cotes=14))
            L[-1].location = (x, y, 0)
    L += [boite((0, 0, 1.0), (3.5, 2.5, .14), gr, biseau=.03), boite((0, 0, 1.10), (3.56, 2.56, .07), ja, biseau=.02)]
    for s in (-1, 1):                                                            # garde-corps
        for z in (1.28, 1.44):
            L += [tube([(-1.75, s * 1.25, z), (1.75, s * 1.25, z)], .016, ja, cotes=6), tube([(s * 1.75, -1.25, z), (s * 1.75, 1.25, z)], .016, ja, cotes=6)]
        for x in np.linspace(-1.75, 1.75, 9):
            L.append(tube([(x, s * 1.25, 1.1), (x, s * 1.25, 1.44)], .016, ja, cotes=6))
        for x in np.linspace(-1.5, 1.5, 7):                                       # pneus de défense
            a = rond(.11, .045, no, 20, 8)
            a.location, a.rotation_euler = (x, s * 1.19, .08), (DEG(90), 0, 0)
            L.append(a)
    L += [boite((-1.22, .35, 1.48), (.85, 1.3, .70), bl, biseau=.05), boite((-1.22, .35, 1.88), (.95, 1.4, .08), ro, biseau=.02), boite((-1.22, .55, 2.12), (.60, .7, .42), bl, biseau=.04), boite((-1.22, .55, 2.36), (.68, .78, .06), ro, biseau=.02)]
    for y in (-.1, .3, .7):
        L.append(boite((-1.22, y - .05, 1.55), (.87, .20, .20), vi, biseau=.02))
    L.append(boite((-1.22, .55, 2.16), (.62, .5, .16), vi, biseau=.02))
    for i in range(3):
        L.append(revolution([(0, 1.13), (.19, 1.13), (.19, 1.62), (.15, 1.68), (0, 1.68)], (ja, bl, ro)[i], cotes=24))
        L[-1].location = (1.38, -.75 + .48 * i, 0)
    for i in range(5):                                                            # tiges couchées
        L.append(tube([(-.9 + .0 * i, -1.0 + .09 * i, 1.18), (.9, -1.0 + .09 * i, 1.18)], .035, gr, cotes=8))
    L += tour_acier(h, .72, .22, ro, .055, 7, 1.12)
    L += [boite((0, 0, 1.12 + h), (.62, .62, .12), bl, biseau=.02), boite((0, 0, 1.3 + h), (.24, .40, .24), ja, biseau=.03), boite((0, 0, 1.12 + h * .52), (.95, .95, .05), bl, biseau=.01), tube([(0, 0, 1.3 + h), (0, 0, 1.75 + h)], .02, no, cotes=6), sphere((0, 0, 1.78 + h), .06, uni("feu_r", (1, .05, .02), .3, emission=5), s=14)]
    L += [tube([(0, 0, -.2), (0, 0, 1.0 + h)], .05, gr, cotes=10), boite((0, 0, 1.12 + h * .34), (.22, .22, .42), ja, biseau=.03)]
    L += [revolution([(0, 1.1), (.16, 1.1), (.12, 1.9), (0, 1.9)], ja, cotes=16), tube([(0, 0, 1.85), (.8, -1.0, 2.9)], .045, ja, cotes=8), tube([(.8, -1.0, 2.9), (.8, -1.0, 1.9)], .012, no, cotes=5)]
    for o in L[-3:]:
        o.location = (1.15, .8, 0)
    return fusion(L, nom, lisse=False)


def barge(i=0):
    """Barge longue de 3 (axe x), pont à z = .34, eau à z = 0."""
    C = ((.84, .05, .025), (.02, .30, .62), (.98, .48, .02), (.05, .42, .26))[i % 4]
    co, no, gr, bo = peinture(f"ba{i % 4}", C, .4, .15), uni("ba_n", (.03, .035, .05), .55), metal("ba_g", (.5, .52, .55), .4, 0, .4), bois("ba_b", (.50, .28, .12), (.30, .14, .05), 2)
    w = .60
    pr = [(-1.5, .36), (-1.28, -.14), (1.28, -.14), (1.5, .36)]
    V_ = [(x, s * w, z) for s in (-1, 1) for x, z in pr]
    L = [maillage("coque", V_, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], co, lisse=False),
         boite((0, 0, .36), (3.04, 1.26, .06), no, biseau=.01), boite((0, 0, .385), (2.8, 1.06, .03), bo)]
    for s in (-1, 1):
        L.append(boite((0, s * .60, .42), (2.96, .05, .10), co, biseau=.01))
        for x in (-1.0, -.3, .4, 1.1):
            a = rond(.11, .045, no, 20, 8)
            a.location, a.rotation_euler = (x, s * .64, .18), (DEG(90), 0, 0)
            L.append(a)
    r = np.random.default_rng(i + 2)
    if i % 4 == 0:
        for j in range(3):
            for k in range(4 - j):
                L.append(tube([(-1.1, -.3 + .19 * k + .095 * j, .50 + .165 * j), (1.0, -.3 + .19 * k + .095 * j, .50 + .165 * j)], .088, gr, cotes=12))
    elif i % 4 == 1:
        for k, c in enumerate(((1, .55, .02), (.9, .9, .87), (.84, .06, .03), (1, .55, .02))):
            L.append(boite((-.95 + .62 * k, 0, .62), (.56, .80, .46), uni(f"bac{k}", c, .45), biseau=.03))
    elif i % 4 == 2:
        for x, y in zip(r.uniform(-1.2, 1.2, 16), r.uniform(-.38, .38, 16)):
            L.append(sphere((x, y, .46 + .1 * r.random()), .17, uni("gravier", (.62, .56, .48), .9), s=12))
    else:
        L += [boite((-.85, 0, .74), (.75, .85, .68), uni("cabine_b", (.93, .93, .9), .4), biseau=.04), boite((-.85, 0, 1.11), (.86, .96, .07), co, biseau=.02), boite((-.85, 0, .84), (.77, .62, .22), uni("vitre_b", (.02, .07, .12), .1), biseau=.01)]
        for k in range(4):
            L.append(revolution([(0, .4), (.15, .4), (.15, .78), (0, .78)], uni("fut", (.02, .32, .60), .35), cotes=18))
            L[-1].location = (.05 + .36 * k, .18 * (-1) ** k, 0)
    return fusion(L, f"barge{i}", lisse=False)


def remorqueur():
    """Petit remorqueur trapu, long de 2 (avant vers +x)."""
    co, bl, ja, no = peinture("re_c", (.02, .24, .50), .35), uni("re_b", (.94, .94, .90), .4), peinture("re_j", (1.0, .52, .02), .35), uni("re_n", (.03, .035, .05), .5)
    L = [fuseau([(-.95, 0, .10), (-.3, 0, .05), (.5, 0, .08), (1.02, 0, .26)], [.40, .48, .42, .05], [.26, .30, .30, .16], co, cotes=28), boite((-.12, 0, .36), (1.35, .78, .08), ja, biseau=.03), boite((.10, 0, .62), (.72, .56, .46), bl, biseau=.05), boite((.16, 0, 1.00), (.52, .50, .36), bl, biseau=.05),
         boite((.16, 0, 1.03), (.54, .40, .16), uni("re_v", (.02, .08, .13), .1), biseau=.01), boite((.16, 0, 1.21), (.62, .58, .06), ja, biseau=.02), revolution([(0, .4), (.11, .4), (.12, 1.15), (0, 1.15)], ja, cotes=18), revolution([(.125, .95), (.125, 1.08)], no, cotes=18), tube([(.1, 0, 1.2), (.1, 0, 1.7)], .018, no, cotes=6)]
    L[6].location = L[7].location = (-.42, 0, 0)
    for s in (-1, 1):
        for x in (-.6, -.15, .3):
            a = rond(.10, .042, no, 18, 8)
            a.location, a.rotation_euler = (x, s * .49, .16), (DEG(90), 0, 0)
            L.append(a)
    return fusion(L, "remorqueur")


def canot(coul=(1.0, .24, .01)):
    """Canot à moteur long de 2,2 (avant vers +y)."""
    c, i, no = uni("ca_c", coul, .35, Coat_Weight=.4), uni("ca_i", (.90, .86, .76), .6), uni("ca_n", (.03, .035, .05), .4)
    y = np.linspace(-1.1, 1.15, 34)
    w = .52 * (1 - np.clip((y - .1) / 1.08, 0, 1) ** 2.3) + .01
    zt = .30 + .16 * np.clip(y, 0, 2) ** 2
    zb = -.16 + .30 * np.clip((y - .5) / .65, 0, 1) ** 2
    L = []
    for k, m, d in ((1.0, c, 0), (.90, i, .05)):
        q = np.linspace(0, 1, 9)
        co = [np.stack([s * w[:, None] * k * (.62 + .38 * np.sqrt(q))[None], np.repeat(y[:, None], 9, 1), zb[:, None] + d + (zt - zb - d * (m is i) * .5)[:, None] * q[None]], -1).reshape(-1, 3) for s in (-1, 1)]
        L += [maillage("cq", p, grille(9, 34), m) for p in co]
        L.append(maillage("cf", np.concatenate([np.stack([-w * k * .62, y, zb + d], 1), np.stack([w * k * .62, y, zb + d], 1)]), grille(34, 2), m, lisse=False))
    for s in (-1, 1):
        L.append(tube(np.stack([s * w, y, zt], 1), .035, i, cotes=8))
    L += [boite((0, -1.08, .07), (.90, .05, .46), c, biseau=.01), boite((0, -.45, .14), (.92, .22, .05), i, biseau=.01), boite((0, .30, .16), (.90, .22, .05), i, biseau=.01), boite((0, -1.22, .40), (.24, .28, .30), no, biseau=.06), boite((0, -1.24, .02), (.09, .12, .55), no, biseau=.02)]
    return fusion(L, "canot")


# ------------------------------------------------------------------ la Louisiane : rives, arbres, maison
def cypres(g=1):
    """Cyprès chauve des marais : pied évasé, étages de feuillage, barbe de mousse."""
    r = np.random.default_rng(g)
    tr, f1, f2, mo = uni("cy_t", (.22, .12, .065), .85), uni("cy_1", (.09, .32, .05), .8), uni("cy_2", (.20, .46, .07), .8), uni("cy_m", (.42, .50, .34), .95)
    L = [revolution([(.26, 0), (.15, .12), (.095, .35), (.07, 1.0), (.04, 1.7), (0, 1.72)], tr, cotes=14)]
    for i in range(9):
        z = .78 + .125 * i
        a, d = i * 2.4 + r.uniform(0, .6), (.40 - .034 * i)
        R = .34 - .025 * i + r.uniform(-.03, .03)
        L.append(sphere((d * .7 * math.cos(a), d * .7 * math.sin(a), z), R, (f1, f2)[i % 2], s=14))
        L[-1].scale = (1, 1, .62)
        for k in range(3):
            b = a + r.uniform(-1, 1)
            x, y, h = d * .7 * math.cos(a) + R * .8 * math.cos(b), d * .7 * math.sin(a) + R * .8 * math.sin(b), r.uniform(.16, .36)
            if i < 6:
                L.append(revolution([(0, -h), (.035, -h * .5), (.045, 0), (0, .03)], mo, cotes=6))
                L[-1].location = (x, y, z - .06)
    return couche(fusion(L, "cypres"))


def chene(g=1):
    """Grand chêne vert étalé, avec sa mousse."""
    r = np.random.default_rng(g)
    tr, f1, f2, mo = uni("ch_t", (.17, .095, .05), .85), uni("ch_1", (.045, .24, .035), .8), uni("ch_2", (.11, .36, .05), .8), uni("ch_m", (.40, .47, .33), .95)
    L = [revolution([(.22, 0), (.14, .15), (.13, .55), (0, .6)], tr, cotes=14)]
    for i in range(6):
        a = i * 1.047
        L.append(tube([(0, 0, .4), (.3 * math.cos(a), .3 * math.sin(a), .68), (.68 * math.cos(a), .68 * math.sin(a), .80)], [.08, .06, .04], tr, cotes=8))
    for i in range(15):
        a, d = i * 2.4, .80 * math.sqrt((i + .3) / 15)
        R = r.uniform(.28, .36)
        L.append(sphere((d * math.cos(a), d * math.sin(a), 1.08 - .30 * d * d), R, (f1, f2)[i % 2], s=14))
        L[-1].scale = (1, 1, .75)
        for k in range(2):
            b, h = r.uniform(0, 6.28), r.uniform(.15, .32)
            L.append(revolution([(0, -h), (.035, -h * .5), (.045, 0), (0, .03)], mo, cotes=6))
            L[-1].location = ((d + .05) * math.cos(a) + .2 * math.cos(b), (d + .05) * math.sin(a) + .2 * math.sin(b), .90 - .3 * d * d)
    return couche(fusion(L, "chene"))


def manoir():
    """Maison du Sud : murs clairs, colonnes, véranda, toit rouge, cheminée."""
    bl, to, br, vo = uni("ma_b", (.95, .90, .80), .6), uni("ma_t", (.66, .09, .04), .6), uni("ma_c", (.52, .18, .09), .8), uni("ma_v", (.05, .36, .34), .5)
    L = [boite((0, 0, .07), (1.9, 1.5, .14), br, biseau=.01), boite((0, .1, .62), (1.5, 1.0, 1.0), bl, biseau=.02), boite((0, 0, 1.16), (2.0, 1.6, .09), bl, biseau=.02)]
    L.append(maillage("toit", [(-1.1, -.9, 1.2), (1.1, -.9, 1.2), (1.1, .9, 1.2), (-1.1, .9, 1.2), (-.55, 0, 1.95), (.55, 0, 1.95)], [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4, 4), (1, 2, 5, 5)], to, lisse=False))
    for x in np.linspace(-.9, .9, 6):
        L.append(revolution([(.07, .14), (.05, .2), (.045, 1.05), (.07, 1.12)], bl, cotes=12))
        L[-1].location = (x, -.68, 0)
    for x in (-.5, .5):
        L += [boite((x, -.41, .65), (.24, .04, .50), uni("ma_f", (1, .76, .34), .3, emission=.9)), boite((x - .18, -.42, .65), (.10, .04, .54), vo), boite((x + .18, -.42, .65), (.10, .04, .54), vo), boite((x, .35, 1.9), (.20, .20, .75), br, biseau=.01)]
    L.append(boite((0, -.41, .5), (.28, .04, .72), vo))
    return fusion(L, "manoir", lisse=False)


def mat_rive():
    """Terre des rives : vase mouillée, sable, herbe ; attribut « sec » 0..1 (vase qui sèche), « prof » profondeur dans le cratère."""
    m = Mat("rive")
    p = pos(m)
    z = m.n("SeparateXYZ", p, sortie=2)
    nz = m.n("SeparateXYZ", m.n("NewGeometry", sortie=1), sortie=2)
    b, b2 = m.bruit(p, .45, 4), m.bruit(p, 3.0, 5, .62)
    h = m.math("ADD", z, m.math("MULTIPLY", m.math("SUBTRACT", b2, .5), .22))
    he = m.melange(m.plage(b, .35, .65), (.07, .30, .025), (.24, .50, .045))
    he = m.melange(m.plage(b2, .55, .72), he, (.045, .20, .022))
    va = m.melange(m.plage(b2, .35, .7), (.20, .105, .050), (.40, .23, .12))
    v = m.n("TexVoronoi", Vector=m.n("VectorMath", p, m.n("TexNoise", Vector=p, Scale=1.4, sortie=1), props={"operation": "ADD"}), Scale=2.2, props={"feature": "DISTANCE_TO_EDGE"}, sortie=0)
    fe = m.math("MULTIPLY", m.plage(v, .05, .0), m.attr("sec"))
    va = m.melange(fe, va, (.07, .035, .02))
    c = m.melange(m.plage(h, -.02, .10), va, (.72, .52, .28))
    c = m.melange(m.plage(h, .13, .24), c, he)
    st = m.n("TexNoise", Vector=m.n("CombineXYZ", m.math("MULTIPLY", b, .6), 0.0, m.math("ADD", z, m.math("MULTIPLY", b2, .3))), Scale=1.5, Detail=3.0, sortie=0)
    pa = m.rampe(m.plage(st, .3, .7), (0, (.16, .055, .035)), (.35, (.46, .17, .07)), (.6, (.68, .36, .16)), (1, (.30, .11, .07)))
    c = m.melange(m.plage(m.attr("prof"), .35, .9), c, pa)
    ro = m.math("SUBTRACT", .92, m.math("MULTIPLY", m.plage(h, .06, -.05), .45))
    return m.fin(m.principe(c, ro, normale=relief_(m, m.math("SUBTRACT", b2, m.math("MULTIPLY", fe, .8)), .5, .10)))


class Rives:
    """Terrain polaire autour du lac (rayon R), avec rives irrégulières. cratere(rayon, profondeur) creuse le centre."""

    def __init__(self, R=10.0, loin=95.0, nr=230, na=300, g=3, coll=1.0):
        self.R, self.g = R, g
        q = np.linspace(0, 1, nr)
        r = np.where(q < .72, q / .72 * R * 1.5, R * 1.5 + (loin - R * 1.5) * np.clip((q - .72) / .28, 0, 1) ** 1.8) + .02
        a = np.linspace(0, 2 * np.pi, na + 1)
        A, Q = np.meshgrid(a, r)
        self.A, self.Q, self.X, self.Y = A, Q, Q * np.cos(A), Q * np.sin(A)
        self.coll = coll
        self.H = self.h(self.X, self.Y)
        self.o = maillage("rives", np.stack([self.X, self.Y, self.H], -1).reshape(-1, 3), grille(na + 1, nr)[:, ::-1], mat_rive(), attrs=("sec", "prof"))

    def bord(self, x, y):
        a = np.arctan2(y, x)
        return self.R * (1 + .16 * (fbm(1.5 * np.cos(a) + 5, 1.5 * np.sin(a) + 5, 3, self.g) - .5) + .035 * np.sin(a * 7 + 1))

    def h(self, x, y):
        r, R = np.hypot(x, y), self.bord(x, y)
        d = r - R
        n = fbm(x * .55, y * .55, 4, self.g + 4) - .5
        return np.where(d < 0, -.95 * (1 - np.exp(d / 1.3)) + .10 * n, .42 * (1 - np.exp(-d / .8)) + .45 * n * np.clip(d, 0, 1)) + self.coll * 7.5 * SS(d, 9, 60) * (.25 + fbm(x * .05, y * .05, 4, self.g + 8)) ** 1.5

    def cratere(self, rc=0.0, prof=8.0, sec=0.0, c=(0, 0)):
        x, y = self.X - c[0], self.Y - c[1]
        r = np.hypot(x, y) * (1 + .22 * (fbm(x * .8 + 3, y * .8, 4, 12) - .5))
        k = (1 - SS(r, rc * .55, rc)) ** .8 if rc > .05 else 0 * r
        bouge(self.o, np.stack([self.X, self.Y, self.H - prof * k], -1).reshape(-1, 3), sec=np.full(r.size, sec), prof=(prof * k).ravel())

    def foret(self, n=150, g=5, dmin=.9, dmax=26.0, vide=(), cy=.5, kmax=1.9):
        """vide : liste (x, y, rayon) sans arbre."""
        r = np.random.default_rng(g)
        M = [cypres(1), cypres(4), chene(2), chene(6)]
        L = []
        while len(L) < n:
            a, d = r.uniform(0, 2 * np.pi), dmin + (dmax - dmin) * r.random() ** 1.7
            x0, y0 = math.cos(a), math.sin(a)
            q = float(self.bord(np.array(x0), np.array(y0))) + d
            x, y = q * x0, q * y0
            if any(math.hypot(x - u, y - v) < w for u, v, w in vide):
                continue
            k = r.uniform(1.0, kmax)
            if d < 2.2 and r.random() < .5:
                k *= .75
            o = lier(bpy.data.objects.new("arbre", M[int(r.random() * 2) + 2 * (r.random() > cy)].data))
            o.location, o.scale, o.rotation_euler = (x, y, float(self.h(np.array(x), np.array(y))) - .05), (k, k, k * r.uniform(.9, 1.15)), (0, 0, r.uniform(0, 6.28))
            L.append((x, y, o))
        return L


# ------------------------------------------------------------------ l'eau
def mat_remous(nom="remous", fonce=(.002, .10, .20), clair=(.015, .46, .50), noir=(.001, .012, .035), lueur=.22):
    """Eau tourbillonnante : « file » suit le courant ; « ecume », « clair », « fond » 0..1 (gorge sombre)."""
    m = Mat(nom)
    q = m.attr("file", True)
    b, f = m.bruit(q, 1.0, 4, .6, .3), m.bruit(q, 2.9, 4, .62, .3)
    ec = m.attr("ecume")
    k = m.plage(m.math("ADD", m.math("ADD", m.math("MULTIPLY", b, .62), m.math("MULTIPLY", f, .48)), ec), .92, 1.14)
    c = m.melange(m.math("ADD", m.attr("clair"), m.math("MULTIPLY", m.math("SUBTRACT", b, .5), 1.1), borne=True), fonce, clair)
    c = m.melange(m.attr("fond"), c, noir)
    cc = m.melange(k, c, m.melange(m.attr("fond"), (.90, .97, 1.0), (.20, .42, .55)))
    h = m.math("ADD", m.math("MULTIPLY", f, .6), m.math("ADD", m.math("MULTIPLY", b, .5), m.math("MULTIPLY", k, .4)))
    return m.fin(m.principe(cc, m.math("ADD", .10, m.math("MULTIPLY", k, .55)), normale=relief_(m, h, .55, .14), emission=cc, force=m.math("ADD", .03, m.math("MULTIPLY", m.attr("clair"), lueur))))


class Tourbillon:
    """Nappe ronde avec entonnoir. prof(r) = -H / (1 + (r/a)^p)."""

    def __init__(self, R=13.5, nr=230, na=360, r0=.30, **k):
        q = np.linspace(0, 1, nr)
        self.r = r0 + (R - r0) * q ** 1.9
        a = np.linspace(0, 2 * np.pi, na + 1)
        self.A, self.Q = np.meshgrid(a, self.r)
        self.X, self.Y = self.Q * np.cos(self.A), self.Q * np.sin(self.A)
        self.o = maillage("tourbillon", np.zeros((self.A.size, 3)), grille(na + 1, nr)[:, ::-1], mat_remous(**k), attrs=("ecume", "clair", "fond"), vects=("file",))
        self.H, self.a, self.p, self.niv, self.t, self.vrille, self.w, self.bord = 6.0, 2.2, 2.0, 0.0, 0.0, 2.6, 2.4, 9.0

    def z(self, r):
        f = lambda q: 1 / (1 + (np.maximum(q, 1e-3) / self.a) ** self.p)
        return self.niv - self.H * np.maximum(f(r) - f(self.bord), 0)

    def angle(self, r, t):
        """Angle d'un objet qui tourne avec l'eau : plus vite au centre."""
        return -self.w * t / (1 + (r / (1.4 * self.a)) ** 1.1)

    def pose(self, t, H=None, a=None, niv=0.0, ecume=1.0, bras=3, agite=.06):
        if H is not None:
            self.H = H
        if a is not None:
            self.a = a
        self.niv, self.t = niv, t
        lr = np.log(self.Q / self.a)
        th = self.A + self.vrille * lr + self.w * 1.35 * t                         # bras en spirale, qui tournent
        s = lr + .55 * t
        pente = self.H / (1 + (self.Q / self.a) ** self.p)
        k = pente / max(self.H, 1e-3)                                              # 1 au fond, 0 au large
        n = fbm(3.1 * np.cos(th) + 9, 3.1 * np.sin(th) + 2.3 * s, 4, 3) - .5
        z = self.z(self.Q) + n * (.10 + .9 * min(1, self.H / 5) * k * (1 - k) * 2.2) + agite * np.sin(self.X * 1.9 + t * 3) * np.sin(self.Y * 1.7 - t * 2.6)
        br = np.exp(4.0 * (np.cos(bras * th) - 1)) * 1.0 + .55 * np.exp(6 * (np.cos(bras * th + 2.2) - 1))
        ec = ecume * (br * (.34 * SS(k, .03, .20) + .22 * SS(k, .25, .6)) + .13 * SS(k, .02, .4) + .6 * n * SS(k, .02, .2)) - .03
        cl = np.clip(.80 - .75 * SS(k, .12, .62), 0, 1)
        F = np.stack([9.5 * np.cos(th), 9.5 * np.sin(th), 2.2 * s], -1)
        bouge(self.o, np.stack([self.X, self.Y, z], -1).reshape(-1, 3), ecume=ec.ravel(), clair=cl.ravel(), fond=SS(k, .48, .90).ravel(), file=F.reshape(-1, 3))

    def M(self, r, a, k=1.0, dz=0.0, cap=90.0, tangue=(0, 0)):
        """Matrice d'un objet posé sur l'eau au rayon r, angle a ; cap : 90 = le long du courant (axe x de l'objet vers l'aval)."""
        e = .05
        p = (self.z(r + e) - self.z(r - e)) / (2 * e)
        p = min(p, 2.2)
        ur, ut = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        n = V(0, 0, 1) - p * ur
        n /= np.linalg.norm(n)
        g = ur + p * V(0, 0, 1)
        g /= np.linalg.norm(g)
        c = DEG(-cap)
        x = math.cos(c) * g + math.sin(c) * ut
        y = np.cross(n, x)
        q = ur * r + V(0, 0, float(self.z(r))) + n * dz
        R = Matrix([[float(x[i]), float(y[i]), float(n[i])] for i in range(3)])
        return Matrix.Translation(Vector([float(v) for v in q])) @ (R @ rot(*tangue)).to_4x4() @ Matrix.Diagonal((k, k, k, 1))


class Embruns:
    """Gouttes arrachées à la lèvre du tourbillon."""

    def __init__(self, n=2200, g=3, r=(.018, .055)):
        self.k, self.v, self.n, self.r = np.random.default_rng(g).random((n, 5)), np.random.default_rng(g + 1).normal(0, 1, (n, 3)), n, r
        self.p = Points("embruns", n, uni("embrun", (.92, .98, 1), .25, emission=.35))

    def tourne(self, W, t, r0, r1, haut=2.2, op=1.0):
        k = self.k
        age = (k[:, 0] + t * 1.1) % 1
        r = r0 + (r1 - r0) * k[:, 1]
        a = 6.283 * k[:, 2] - 2.4 * (t - age * .9) / (1 + r / 3) - 1.3 * age
        rr = r - .5 * age
        z = W.z(r) + .05 + haut * (.3 + k[:, 3]) * age - 2.6 * age ** 2 + .15 * self.v[:, 2] * age
        self.p.pose(np.stack([rr * np.cos(a), rr * np.sin(a), z], 1), (self.r[0] + (self.r[1] - self.r[0]) * k[:, 4] ** 3) * (1 - .6 * age) * op)


def jour(expo=.42, soir=False, matin=False, nuages=.38):
    rendu(expo, diffus=1)
    if soir:
        ciel(sol=(.5, .8, .16), zenith=(.10, .12, .46), horizon=(1.0, .46, .22), bas=(.40, .24, .20), nuages=nuages, ech=.8, force=1.05, teinte_nuage=(1, .72, .56))
        soleil((-.50, .45, -.42), 4.4, (1, .72, .45), .03)
        soleil((.6, -.1, -.5), 1.3, (.50, .58, 1.0), .5)
    elif matin:
        ciel(sol=(-.6, .8, .22), zenith=(.05, .30, .62), horizon=(1.0, .72, .50), bas=(.40, .38, .34), nuages=nuages, ech=.8, force=1.1, teinte_nuage=(1, .90, .80))
        soleil((.60, -.10, -.52), 4.0, (1, .84, .62), .03)
        soleil((-.4, .6, -.4), 1.5, (.60, .76, 1.0), .5)
    else:
        ciel(sol=(-.5, .6, .55), zenith=(.02, .22, .66), horizon=(.48, .78, 1.0), bas=(.34, .40, .36), nuages=nuages, ech=.8, force=1.12)
        soleil((.50, -.20, -.66), 3.9, (1, .94, .82), .02)
        soleil((-.55, .62, -.45), 2.1, (.90, .95, 1.0), .15)


# ------------------------------------------------------------------ 1 : on a retiré le bouchon
def bouchon(d):
    """Le tourbillon géant avale tout ; au-dessus, le bouchon rouge remonte au bout de sa chaîne."""
    jour(.40)
    R = Rives(10.0)
    R.cratere(13.0, 10.0)
    R.foret(300, vide=((4.5, 12.5, 2.4), (0, -14, 9.5)), dmax=44)
    W = Tourbillon()
    pf = plateforme()
    B = [barge(i) for i in range(4)]
    B += [lier(bpy.data.objects.new("barge", B[i % 4].data)) for i in range(4, 7)]
    re = remorqueur()
    ma = manoir()
    ma.matrix_world = mat4((4.6, 12.6, .55), rot(0, 0, -14), 1.5)
    ca = Canard()
    bo, ch = bouchon_(), Chaine(70, .085)
    G, Fu = Embruns(2600), Fumee(36, (.90, .97, 1.0), .30, .45, 1.0, g=4)
    Go = Points("gouttes_b", 160, uni("goutte", (.80, .95, 1), .1, emission=.3))
    gk = np.random.default_rng(5).random((160, 4))
    c = Camera(30)
    P = [(4.9, .3), (7.3, 1.75), (4.6, 2.5), (7.2, 3.1), (6.0, 4.0), (6.9, 5.35), (3.4, 3.4)]

    def image(t):
        u = t / d
        W.pose(t + 1.0, H=7.4 + .8 * u, a=3.1 + .35 * u, niv=-.1)
        for i, ((r, a), o) in enumerate(zip(P, B)):
            r = r - (.55 + .5 * (i % 3) / 2) * u * (1 + u)
            o.matrix_world = W.M(r, a + W.angle(r, t) * .8, .82, .05, 90 + 14 * math.sin(t * 2 + i), (3 * math.sin(t * 5 + i), 4 * math.sin(t * 4 + 2 * i), 0))
        re.matrix_world = W.M(5.9 - .7 * u, 4.75 + W.angle(5.9, t) * .6, .95, .05, -80, (0, 7 * math.sin(t * 9), 0))
        pf.matrix_world = W.M(5.35 - 1.1 * u, 1.05 + W.angle(5.4, t) * .30, .92, .1, 30, (0, 0, 20 * u)) @ rot(6 * math.sin(t * 3), -5 - 12 * u, 0).to_4x4()
        r = 4.3 - .7 * u
        a = -1.25 + W.angle(r, t) * .22
        ca.pose(W.M(r, a, 2.7, .02, -215, (6 * math.sin(t * 7), 8 * math.sin(t * 5.3), 0)), tete=(-12, 6 * math.sin(t * 6), 14 * math.sin(t * 3.4)), yeux=1.30, regard=(.2, .7), bec=.55 + .35 * math.sin(t * 9), sourcil=.9, ailes=.45 + .45 * math.sin(t * 15))
        zb = MIX(1.9, 4.2, OUT(LI(t, 0, d))) + .12 * math.sin(t * 5)
        ba = .10 * math.sin(t * 3.1 + .4)
        Mb = mat4((.25 + 2.2 * ba, .3, zb), rot(6 * math.sin(t * 2.3), DEG(1) + 57 * ba, t * 30), 1.28)
        bo.matrix_world = Mb
        p0 = np.array(Mb @ Vector((0, 0, 1.2)))
        ch.pose(lambda s: p0 + np.stack([-ba * 1.0 * s + .05 * np.sin(s * 1.4 + t * 5), .03 * np.sin(s + t * 4), s], 1))
        G.tourne(W, t, 1.5, 4.6)
        Fu.jet((0, 0, -6.0), (0, 0, 1.6), t + 3, 1.6, .5, 1.1, .12, .55)
        ag = (gk[:, 0] + t * 1.3) % 1
        an = gk[:, 1] * 6.283
        Go.pose(np.stack([p0[0] - 2.2 * ba + 1.05 * np.cos(an), p0[1] + 1.05 * np.sin(an), zb + .1 - 5.0 * ag ** 2], 1), (.02 + .05 * gk[:, 2] ** 2) * (1 - .5 * ag))
        pose_cam(c, t, (0, (.6, -12.4, 13.4), (.15, .2, -.2), 29), (d, (-.9, -11.2, 12.6), (.1, .2, -.1), 29.5), tremble=.35)
        return dict(bouchon=(.3, .3, zb + .4), canard=tuple(ca.e.matrix_world.translation), trou=(0, 0, -3))
    return image


# ------------------------------------------------------------------ outils communs aux scènes suivantes
def crevettier():
    """Petit crevettier blanc et rouge, bras levés, long de 2 (avant vers +y)."""
    bl, ro, bo, no, ve = uni("cr_b", (.94, .94, .90), .4), uni("cr_r", (.80, .05, .03), .4), bois("cr_p", (.55, .32, .14), (.34, .17, .06), 2), uni("cr_n", (.04, .04, .05), .5), uni("cr_v", (.02, .36, .40), .8)
    L = [fuseau([(0, -.92, .16), (0, -.3, .06), (0, .45, .10), (0, 1.02, .34)], [.34, .40, .34, .04], [.20, .28, .28, .12], bl, haut=(0, 0, 1), cotes=28), fuseau([(0, -.90, .02), (0, -.3, -.07), (0, .45, -.02), (0, .92, .20)], [.30, .36, .30, .03], [.16, .22, .22, .08], ro, haut=(0, 0, 1), cotes=24),
         boite((0, -.05, .33), (.60, 1.45, .05), bo, biseau=.01), boite((0, .22, .58), (.46, .50, .46), bl, biseau=.04), boite((0, .22, .84), (.56, .60, .06), ro, biseau=.02), boite((0, .30, .66), (.48, .38, .16), uni("cr_g", (.02, .08, .13), .1), biseau=.01), tube([(0, -.12, .3), (0, -.12, 1.75)], .025, no, cotes=8)]
    for s in (-1, 1):
        L += [tube([(s * .2, -.12, .4), (s * .85, -.25, 1.55)], .018, no, cotes=6), tube([(s * .85, -.25, 1.55), (0, -.12, 1.7)], .008, no, cotes=5), tube([(s * .85, -.25, 1.55), (s * .55, -.7, .5)], .008, no, cotes=5), fuseau([(s * .80, -.26, 1.38), (s * .68, -.40, .95), (s * .58, -.6, .6)], [.02, .09, .12], [.02, .07, .10], ve, cotes=12, n=14)]
    return fusion(L, "crevettier", lisse=False)


class Poisson:
    def __init__(self, coul=(.96, .42, .08)):
        m, no, bl = uni("poisson", coul, .25, Coat_Weight=.5), uni("po_n", (.01, .01, .01), .1), uni("po_b", (.95, .95, .95), .2)
        L = [fuseau([(0, -.30, 0), (0, -.05, 0), (0, .18, 0), (0, .34, 0)], [.02, .09, .10, .03], [.04, .15, .15, .05], m, cotes=24)]
        L += [fuseau([(0, -.28, 0), (0, -.44, .11), (0, -.52, .17)], [.012, .02, .008], [.05, .07, .03], m, cotes=12), fuseau([(0, -.28, 0), (0, -.44, -.11), (0, -.52, -.17)], [.012, .02, .008], [.05, .07, .03], m, cotes=12), fuseau([(0, .1, .13), (0, -.08, .20)], [.01, .01], [.05, .03], m, cotes=10)]
        for s in (-1, 1):
            L += [sphere((s * .085, .18, .05), .035, bl, s=14), sphere((s * .112, .19, .05), .018, no, s=10)]
        self.o = fusion(L, "poisson")


class Eau:
    """Étendue d'eau en grille, avec ronds et sillages libres."""

    def __init__(self, x=14, y0=-9.0, y1=45.0, n=260, p=1.7, **k):
        u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))
        self.Y = y0 + (y1 - y0) * v ** p
        self.X = u * (x + (self.Y - y0) * .9)
        self.n = n
        self.o = maillage("eau", np.zeros((n * n, 3)), grille(n, n), mat_remous("eau_p", **k), attrs=("ecume", "clair", "fond"), vects=("file",))

    def pose(self, t, dz=None, ecume=None, clair=.55, fond=0.0, courant=(0, 0), ech=.55, houle=.05):
        X, Y = self.X, self.Y
        z = houle * (np.sin(X * 1.3 + t * 2.3) * np.sin(Y * 1.1 - t * 1.9) + .6 * np.sin(X * 2.7 - Y * 1.9 + t * 3.4)) * np.exp(-np.maximum(Y, 0) / 30)
        if dz is not None:
            z = z + dz
        g = lambda v: np.broadcast_to(np.asarray(v, float), X.shape).ravel()
        bouge(self.o, np.stack([X, Y, z], -1).reshape(-1, 3), ecume=g(0 if ecume is None else ecume) - .04, clair=g(clair), fond=g(fond), file=np.stack([(X - courant[0] * t) * ech, (Y - courant[1] * t) * ech * 2.4, 0 * X + t * .35], -1).reshape(-1, 3))


def rive_fond(y=16.0, x=60.0, n=70, g=5, mat=None, haut=.5, k=(1.5, 2.8)):
    """Rive lointaine couverte d'arbres, pour fermer l'horizon."""
    X, Y = np.meshgrid(np.linspace(-x, x, 200), y + np.linspace(0, 1, 60) ** 1.5 * 70)
    h = lambda a, b: haut * (1 - np.exp(-np.maximum(b - y - 1.2 * np.sin(a * .35) - 1.5, -.5) / .8)) + 4.5 * SS(b, y + 6, y + 60) * fbm(a * .06, b * .06, 3, g)
    maillage("rive_f", np.stack([X, Y, h(X, Y)], -1).reshape(-1, 3), grille(200, 60), mat or mat_rive(), attrs=("sec", "prof"))
    r = np.random.default_rng(g)
    M = [cypres(1), cypres(4), chene(2), chene(6)]
    for i in range(n):
        b = y + 2.8 + 16 * r.random() ** 1.5
        a, e = r.uniform(-.62, .62) * (b + 14), r.uniform(*k)
        o = lier(bpy.data.objects.new("arbre", M[r.integers(0, 4)].data))
        o.location, o.scale, o.rotation_euler = (a, b, float(h(np.array(a), np.array(b))) - .1), (e,) * 3, (0, 0, r.uniform(0, 6.28))


def equipe(n=4):
    H = [((.96, .36, .02), (.95, .78, .05), (.80, .47, .30)), ((.02, .30, .66), (.95, .95, .95), (.42, .22, .12)), ((.10, .46, .22), (.95, .30, .04), (.86, .60, .44)), ((.72, .06, .05), (.95, .78, .05), (.60, .34, .20))]
    return [ouvrier(f"eq{i}", *H[i]) for i in range(n)]


# ------------------------------------------------------------------ 2 : vide
def vide(d):
    """Trois heures en accéléré : l'eau file dans le trou, tout le monde reste planté dans la vase."""
    rendu(.42, diffus=1)
    ciel(sol=(-.5, .6, .55), zenith=(.05, .20, .60), horizon=(.95, .74, .55), bas=(.38, .34, .30), nuages=.4, ech=.8, force=1.1, teinte_nuage=(1, .92, .84))
    so = soleil((.5, -.2, -.66), 4.2, (1, .88, .70), .02)
    soleil((-.55, .62, -.45), 1.6, (.80, .88, 1.0), .2)
    R = Rives(10.0)
    R.foret(190, vide=((0, -14, 9.5), (-4.5, 12.5, 2.4)), dmax=40)
    W = Tourbillon()
    ma = manoir()
    ma.matrix_world = mat4((-4.6, 12.6, .55), rot(0, 0, 14), 1.5)
    ca = Canard()
    cr = crevettier()
    c2 = lier(bpy.data.objects.new("crevettier", cr.data))
    b1, re = barge(1), remorqueur()
    po = [Poisson(), Poisson((.10, .55, .75))]
    c = Camera(28)

    def image(t):
        u = SS(t, -.25, d - .45)
        niv = -.05 - 2.6 * u
        R.cratere(4.4 + .5 * u, 8.5, sec=SS(u, .55, 1))
        W.pose(t * 1.7, H=MIX(7.5, 6.0, u), a=MIX(3.0, 1.9, u), niv=niv, ecume=1.1)
        q = Vector((MIX(.75, -.55, u), -.25, -.62)).to_track_quat("-Z", "Y")
        so.rotation_quaternion = q

        def echoue(o, x, y, cap, gite, k, fl=.0):
            zs = float(R.h(np.array(x), np.array(y)))
            z = max(niv, zs + fl)
            e = SS(zs + fl - niv, 0, .25)
            o.matrix_world = mat4((x, y, z), rot(0, 0, cap) @ rot(3 * (1 - e) * math.sin(t * 9 + x), gite * e, 0), k)
        echoue(cr, 4.3, -3.6, 30, 17, 1.35, .10)
        echoue(c2, -5.6, 3.2, 200, -15, 1.25, .10)
        echoue(b1, 5.0, 4.0, 70, 6, .95, .1)
        echoue(re, -3.4, 6.4, 20, -12, 1.0, .1)
        x, y = -2.3, -5.4
        zs = float(R.h(np.array(x), np.array(y)))
        z = max(niv, zs + .0)
        pl = max(0, t - .95)
        ca.pose(mat4((x, y, z + .05), rot(0, 0, 196) @ rot(4 * math.sin(t * 8) * (niv > zs), -9 * SS(pl, 0, .2), 0), 2.1, ), tete=(-6 + 10 * SS(pl, .1, .3), 0, 22 * math.sin(max(0, pl - .2) * 9) * (pl > .2)), yeux=1.25, regard=(.8 * math.sin(max(0, pl) * 9), -.3), bec=.25, sourcil=.8, ailes=.35 * (1 - u))
        for i, (p, (x, y)) in enumerate(zip(po, ((.9, -6.2), (1.9, -5.3)))):
            zs = float(R.h(np.array(x), np.array(y)))
            e = SS(zs - niv, 0, .2)
            f = (t * 3.1 + .5 * i) % 1
            p.o.matrix_world = mat4((x, y, MIX(niv - .6, zs + .12 + .75 * 4 * f * (1 - f), e)), rot(0, 90 + 40 * math.sin(t * 20 + i), 60 + 50 * i), 1.35 * e + .01)
        pose_cam(c, t, (0, (1.0, -13.8, 8.0), (-.1, -.6, -.9), 28), (d, (.2, -12.8, 7.0), (-.2, -1.0, -1.1), 28), tremble=.25)
        return dict(trou=(0, 0, -3), canard=(-2.3, -5.4, 1.2))
    return image


# ------------------------------------------------------------------ coupe du sous-sol
def mat_coupe(nom="coupe_p", ech=1.0):
    """Terre en couches ; « sel » 0..1 = dôme de sel rose et blanc ; « creux » assombrit le fond des trous."""
    m = Mat(nom)
    p = pos(m, ech)
    x = m.n("SeparateXYZ", p, sortie=None).outputs
    a, f = m.bruit(p, .35, 6, .6, .4), m.bruit(p, 5, 6, .7)
    z = m.math("ADD", x[2], m.math("MULTIPLY", a, 2.0))
    T_ = ((.34, .15, .06), (.66, .36, .13), (.44, .20, .10), (.78, .50, .22), (.30, .13, .10), (.60, .27, .13))
    r = m.rampe(m.math("FRACT", m.math("MULTIPLY", z, .19)), *[(i / 6, c) for i, c in enumerate(T_)], (1, T_[0]))
    r = m.melange(m.math("MULTIPLY", m.plage(f, .5, .72), .4), r, (.16, .08, .05))
    v = m.n("TexVoronoi", Vector=p, Scale=3.2, sortie=0)
    r = m.melange(m.math("MULTIPLY", m.plage(v, .20, .10), .35), r, (.86, .68, .44))
    # le sel : veines plissées
    pl = m.bruit(m.n("CombineXYZ", m.math("MULTIPLY", x[0], 1.0), m.math("MULTIPLY", x[1], .6), m.math("MULTIPLY", x[2], .30)), .9, 5, .55, 2.2)
    se = m.rampe(m.math("FRACT", m.math("MULTIPLY", pl, 5.0)), (0, (.93, .83, .84)), (.55, (.97, .93, .93)), (.78, (.80, .52, .56)), (1, (.93, .83, .84)))
    s = m.plage(m.math("ADD", m.attr("sel"), m.math("MULTIPLY", m.math("SUBTRACT", f, .5), .25)), .42, .58)
    c = m.melange(s, r, se)
    c = m.melange(m.attr("creux"), c, m.melange(.60, c, (.10, .035, .07)))
    cr = m.n("TexVoronoi", Vector=p, Scale=7.0, sortie=0)
    h = m.math("ADD", m.math("MULTIPLY", f, .6), m.math("MULTIPLY", cr, .35))
    return m.fin(m.principe(c, m.math("SUBTRACT", .88, m.math("MULTIPLY", s, .50)), normale=relief_(m, h, .55, .08)))


class Coupe:
    """Face verticale du sous-sol (plan y = 0). haut(x) ; creux(x, z) = profondeur creusée ; sel(x, z) 0..1."""

    def __init__(self, X=9.0, zb=-14.0, haut=lambda x: 0 * x, nx=420, nz=560, zs=None, mat=None):
        x = np.linspace(-X, X, nx)
        s = np.linspace(0, 1, nz)
        self.X, S = np.meshgrid(x, s)
        h = haut(self.X)
        self.Z = h + (zb - h) * S
        self.o = maillage("coupe", np.stack([self.X, 0 * self.X, self.Z], -1).reshape(-1, 3), grille(nx, nz)[:, ::-1], mat or mat_coupe(), attrs=("sel", "creux"))

    def pose(self, creux=None, sel=None, ombre=3.0):
        y = 0 * self.X if creux is None else creux(self.X, self.Z)
        bouge(self.o, np.stack([self.X, y, self.Z], -1).reshape(-1, 3), sel=(0 * self.X if sel is None else np.clip(sel(self.X, self.Z), 0, 1)).ravel(), creux=np.clip(y / ombre, 0, 1).ravel())


def mat_face_eau(op=.52):
    """Tranche d'eau : on voit à travers."""
    m = Mat("face_eau")
    z = m.n("SeparateXYZ", pos(m), sortie=2)
    c = m.melange(m.plage(z, -2.0, .0), (.005, .24, .36), (.03, .62, .66))
    b = m.bruit(pos(m), 1.6, 3, .6, .6)
    e = m.n("Emission", m.melange(m.plage(b, .45, .7), c, (.25, .85, .85)), .62)
    return m.fin(m.n("MixShader", op, m.n("BsdfTransparent", (.62, .95, .98)), e))


class Bassin:
    """Demi-lac derrière la coupe : surface et tranche d'eau."""

    def __init__(self, X=11.0, Y=11.0, fond=lambda x: 0 * x - 1, n=170):
        v = np.linspace(0, 1, n) ** 1.3 * Y
        self.X, self.Y = np.meshgrid(np.linspace(-X, X, n * 2), v)
        self.s = maillage("surf", np.zeros((2 * n * n, 3)), grille(2 * n, n), mat_remous("surf_b"), attrs=("ecume", "clair", "fond"), vects=("file",))
        x = np.linspace(-X, X, 2 * n)
        self.x, self.S = np.meshgrid(x, np.linspace(0, 1, 30))
        self.F = np.minimum(fond(self.x), -.0)
        self.f = maillage("face", np.zeros((60 * n, 3)), grille(2 * n, 30)[:, ::-1], mat_face_eau())
        self.f.visible_shadow = False

    def pose(self, t, niv=0.0, dz=None, ecume=None, houle=.035, fond=None):
        X, Y = self.X, self.Y
        g = lambda f, x, y: 0 * x if f is None else f(x, y)
        h = lambda x, y: niv + houle * np.sin(x * 2.1 + t * 2.6) * np.cos(y * 1.8 - t * 2) + g(dz, x, y)
        e = g(ecume, X, Y)
        bouge(self.s, np.stack([X, Y - .02, h(X, Y)], -1).reshape(-1, 3), ecume=(e - .04 + .22 * np.exp(-Y / .05)).ravel(), clair=np.full(X.size, .6), fond=g(fond, X, Y).ravel(), file=np.stack([X * .6, Y * 1.3, 0 * X + t * .35], -1).reshape(-1, 3))
        top = np.maximum(h(self.x, 0 * self.x), self.F)
        bouge(self.f, np.stack([self.x, 0 * self.x - .02, top + (self.F - top) * self.S], -1).reshape(-1, 3))


class DemiRives(Rives):
    """Seulement la moitié derrière la coupe (y ≥ 0)."""

    def __init__(self, R=10.0, loin=80.0, nr=200, na=200, g=3, coll=1.0, prof=1.35):
        self.prof_ = prof
        super().__init__(R, loin, nr, na, g, coll)
        bpy.data.objects.remove(self.o)
        a = np.linspace(0, np.pi, na + 1)
        r = self.Q[:, 0]
        self.A, self.Q = np.meshgrid(a, r)
        self.X, self.Y = self.Q * np.cos(self.A), self.Q * np.sin(self.A)
        self.H = self.h(self.X, self.Y)
        self.o = maillage("rives", np.stack([self.X, self.Y, self.H], -1).reshape(-1, 3), grille(na + 1, nr)[:, ::-1], mat_rive(), attrs=("sec", "prof"))

    def h(self, x, y):
        z = super().h(x, y)
        return np.where(z < 0, z * self.prof_ / .95, z)

    def foret(self, n=150, **k):
        L = super().foret(n * 2, **k)
        for x, y, o in L:
            if y < .9:
                bpy.data.objects.remove(o)


# ------------------------------------------------------------------ 3 : la plateforme, sur un lac pas plus profond qu'une piscine
def echelle_piscine():
    c = metal("inox", (.88, .90, .93), .10, 0, .05)
    L = []
    for s in (-.2, .2):
        q = np.linspace(0, np.pi, 14)
        L.append(tube(np.concatenate([[(s, 0, -1.2)], np.stack([0 * q + s, .22 - .22 * np.cos(q), .45 + .22 * np.sin(q)], 1), [(s, .44, .30)]]), .032, c, cotes=12))
    for z in (-1.0, -.72, -.44, -.16, .12):
        L.append(boite((0, 0, z), (.40, .09, .035), c, biseau=.01))
    return fusion(L, "echelle")


def bouee(r=.34, e=.12):
    m = Mat("bouee")
    q = m.n("SeparateXYZ", pos(m, 1, True), sortie=None).outputs
    m.fin(m.principe(m.melange(m.plage(m.math("SINE", m.math("MULTIPLY", m.math("ARCTAN2", q[1], q[0]), 6.0)), -.05, .05), (.96, .10, .22), (.97, .96, .93)), .3, Coat_Weight=.5))
    return rond(r, e, m.m, 64, 20)


def louisiane(d):
    """Matin calme en coupe : la plateforme fore sous un lac pas plus profond qu'une piscine."""
    jour(.42, matin=True)
    R = DemiRives(10.0)
    R.foret(150, vide=((0, 0, 4),), dmax=30)
    h0 = lambda x: R.h(x, 0 * x)
    C = Coupe(14, -12.5, h0, 420, 420)
    w = lambda z: .075
    C.pose(lambda x, z: np.clip(.17 - np.abs(x - 1.5), 0, .1) * 2.0 * (z < h0(x)), lambda x, z: SS(-z, 8.3 + .09 * (x - 1.5) ** 2, 8.9 + .09 * (x - 1.5) ** 2))
    E = Bassin(11, 12, h0)
    pf = plateforme(4.6)
    ro = metal("tige_p", (.72, .74, .78), .25, .2, .2)
    from kola import TuyauMou
    Ti = TuyauMou(-7.6, 1.2, .085, 120, 20)
    Ti.o.location = (1.5, .10, 0)
    from kola import Trepan
    tr = Trepan(.20)
    ca = Canard()
    bu = bouee()
    na = Bonhomme("nag", (.95, .10, .22), "aventurier", cheveux=(.45, .18, .04))
    ec = echelle_piscine()
    zc = -4.1
    ec.matrix_world = mat4((-4.55, .12, .12), rot(0, 0, 90), 1.25)
    F = fusion([sphere((0, 0, 0), .11, uni(f"fl{i}", c_, .35), s=16) for i, c_ in enumerate(((.96, .10, .10),))], "flotteur")
    F2 = fusion([sphere((0, 0, 0), .11, uni("fl2", (.96, .96, .93), .35), s=16)], "flotteur2")
    fa, fb = Copies(F, 14, "fa", lisse=True), Copies(F2, 14, "fb", lisse=True)
    O = equipe(2)
    Fu = Fumee(30, (.95, .96, 1.0), .30, .3, g=6)
    c = Camera(27)

    def image(t):
        E.pose(t)
        b = .05 * math.sin(t * 2.4)
        pf.matrix_world = mat4((1.5, 1.45, .12 + b), rot(.8 * math.sin(t * 2), 1.0 * math.sin(t * 1.7), 0), 1.05)
        Ti.pose(lambda z: -t * 11 + 0 * z)
        tr.e.location = (1.5, .08, -7.75)
        tr.tourne(t * 620)
        ca.pose(mat4((-.85, .55, .04 + .05 * math.sin(t * 2.9)), rot(4 * math.sin(t * 2.3), 0, 165 + 10 * math.sin(t * 1.3)), 1.25), tete=(4 * math.sin(t * 2), 0, 14 * math.sin(t * 1.9)), yeux=.95, regard=(.5 * math.sin(t * 1.7), 0), bec=.15, sourcil=-.1, ailes=.1 + .1 * math.sin(t * 7))
        x, zn = -2.75, .02 + .05 * math.sin(t * 2.5 + 1)
        bu.matrix_world = mat4((x, .50, zn + .08), rot(6 * math.sin(t * 2.5), 5 * math.sin(t * 2), t * 12), 1.25)
        q = 6.283 * t * 1.1
        na.pose((x, .50, zn + .10), rot(0, 0, 176), 1.5, ((-.34, .10, .24 + .04 * math.sin(q)), (.34, .10, .24 - .04 * math.sin(q)), (-.10, .10 * math.sin(q), -.31), (.10, -.10 * math.sin(q), -.31)), bouche=.45, yeux=.9, regard=(.3, 0), sourcil=-.2, tete=(0, 6 * math.sin(t * 2), -14))
        k = np.arange(14)
        xs = -4.4 + .25 * np.arange(28)
        zz = .03 + .05 * np.sin(xs * 2.1 + t * 2.6)
        P = np.stack([xs, 0 * xs + 2.3, zz], 1)
        fa.pose(P[::2]), fb.pose(P[1::2])
        for i, (o, (px, py)) in enumerate(zip(O, ((.55, .55), (2.45, .6)))):
            o.pose((px, py, 1.27 + b + .36), rot(0, 0, 180 + (20, -25)[i]), .88, mele("debout", "victoire", (0, .5 + .5 * math.sin(t * 8))[i] * SS(t, 1.4, 1.7)), bouche=.4, yeux=.95, sourcil=-.2, tete=(4, 0, 12 * math.sin(t * 2 + i)))
        Fu.jet((.35, 2.2, 3.1), (-.25, .2, 1.0), t + 3, 2.0, .10, .45, .35, .2)
        pose_cam(c, t, (0, (4.4, -10.5, 4.4), (1.2, 1.6, 2.9), 27), (1.7, (1.6, -10.6, 1.0), (1.35, .6, 1.0), 27), (2.75, (.4, -10.6, -1.1), (1.0, .3, -2.2), 27), (4.0, (-2.3, -7.0, .4), (-2.0, .5, -.30), 27), (d, (-2.4, -6.6, .35), (-2.05, .5, -.25), 27))
        xf = -3.95
        return dict(haut=(xf, -.1, .02), bas=(xf, -.1, float(h0(np.array(xf)))), tour=(1.5, 1.4, 5.5), trepan=(1.5, 0, -7.7))
    return image


# ------------------------------------------------------------------ 4 : ça bloque
def bloque(d, clac_=.92):
    """Sur le plancher de forage : la tige tourne… puis se coince, tout penche."""
    jour(.40)
    E = Eau(14, 3.0, 60, 140)
    rive_fond(24, n=60)
    ja, ro, gr = peinture("bl_j", (1.0, .52, .02), .35, .1), peinture("bl_r", (.84, .05, .02), .35, .15), metal("bl_g", (.42, .45, .50), .42, .3, .4, axe=0)
    L = [boite((0, .4, -.10), (7, 5.2, .2), gr, biseau=.02), boite((0, 2.96, .05), (7, .12, .22), ja, biseau=.02)]
    for x in np.linspace(-3.4, 3.4, 9):
        L.append(tube([(x, 2.95, 0), (x, 2.95, 1.0)], .035, ja, cotes=8))
    for z in (.55, 1.0):
        L.append(tube([(-3.5, 2.95, z), (3.5, 2.95, z)], .035, ja, cotes=8))
    for s in (-1, 1):
        for y in (-.9, 2.4):
            L.append(tube([(s * 2.0, y, 0), (s * 1.15, y * .6 + .5, 7.5)], .13, ro, cotes=12))
        for k in range(4):
            a, b = k * 1.6, (k + 1) * 1.6
            f = lambda z: 2.0 - .113 * z
            g = lambda z, y: y + (y * .6 + .5 - y) * z / 7.5
            L += [tube([(s * f(a), g(a, -.9), a), (s * f(b), g(b, 2.4), b)], .05, ro, cotes=6), tube([(s * f(a), g(a, 2.4), a), (s * f(b), g(b, -.9), b)], .05, ro, cotes=6), tube([(s * f(b), g(b, -.9), b), (s * f(b), g(b, 2.4), b)], .06, ro, cotes=6)]
    for k in range(4):
        a, b = k * 1.6, (k + 1) * 1.6
        L += [tube([(-f(a), g(a, 2.4), a), (f(b), g(b, 2.4), b)], .05, ro, cotes=6), tube([(f(a), g(a, 2.4), a), (-f(b), g(b, 2.4), b)], .05, ro, cotes=6)]
    L += [revolution([(0, 0), (.80, 0), (.80, .14), (.62, .20), (.34, .22), (0, .22)], ja, cotes=40), boite((-1.55, 1.9, .55), (.8, .6, 1.1), uni("pup_b", (.03, .30, .48), .4), biseau=.05)]
    for i in range(3):
        L.append(revolution([(0, 0), (.09, 0), (.09, .03), (0, .03)], uni(f"cad{i}", (.95, .95, .92), .3), cotes=24))
        L[-1].location, L[-1].rotation_euler = (-1.80 + .25 * i, 1.58, .85), (DEG(90), 0, 0)
    P = famille("plancher", [fusion(L, "plancher_f", lisse=False)])
    from kola import TuyauMou
    Ti = TuyauMou(.1, 7.4, .20, 300, 30)
    Ti.o.parent = P
    al = uni("alarme", (1, .03, .01), .3, emission=.5)
    a_ = sphere((1.62, 1.2, 2.9), .17, al, s=24)
    a_.parent = P
    la = lampe((1.5, .7, 2.7), 0, (1, .08, .03), .2)
    O = equipe(2)
    Et = Points("etincelles", 300, uni("etin", (1, .55, .12), .4, emission=9))
    r = np.random.default_rng(4)
    ek, ev = r.random((300, 3)), r.normal(0, 1, (300, 3))
    Fu = Fumee(70, (.85, .86, .88), .5, .3, g=7)
    ca = Canard()
    c = Camera(27)

    def image(t):
        q = max(0, t - clac_)
        v = q > 0
        gi = -14 * SS(q, .0, .55) + 1.5 * math.sin(q * 40) * math.exp(-7 * q) * v
        RP = rot(0, gi, 0)
        P.matrix_world = mat4((0, 0, 0), RP)
        E.pose(t, dz=np.full(E.X.shape, -1.9), clair=.5, courant=(.4, 0))
        sec = .018 * math.sin(t * 70) * (1 + 2.5 * SS(t, .35, clac_) - 2.5 * v)
        Ti.pose(lambda z: -14 * min(t, clac_) - 5.0 * SS(t, .45, clac_) * (z / 7.4) * 1.3 + .9 * math.sin(q * 30) * math.exp(-6 * q) * v * z / 7, axe=lambda z: ((sec + .16 * SS(t, .5, clac_) * math.sin(t * 24)) * np.sin(z * .84) + .22 * v * np.sin(z * .84) * math.exp(-2 * q), 0 * z))
        e = 1.0 if (int(t * 9) % 2 == 0 and v) else .05
        n_ = next(k for k in al.node_tree.nodes if k.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
        n_.default_value, la.data.energy = .4 + 7 * e * v, 160 * e * v
        M = RP
        for i, (o, (x, y, cap)) in enumerate(zip(O, ((-1.10, -.25, -62), (1.15, -.1, 58)))):
            k = .36 * 2.0
            p = np.array(M @ Vector((x + .25 * (1, 1)[i] * SS(q, .1, .5), y, k)))
            pan = SS(q, .02, .16)
            tr = .025 * math.sin(t * 60 + i) * (1 - v) * SS(t, .3, .9)
            me = mele(((-.10, .32, .20 + tr), (.10, .32, .12 - tr), (-.11, .02, -.33), (.11, .0, -.33)), ((-.34, .05, .50), (.34, .08, .46), (-.17, .06, -.31), (.15, -.06, -.32)), pan)
            o.pose(p, M @ rot(-10 * (1 - pan) + 8 * pan, 0, cap + (180 - cap) * .0 + (-35, 40)[i] * pan * -1), 2.0, me, bouche=.25 + .75 * pan, yeux=.85 + .55 * pan, regard=((.5, -.5)[i] * (1 - pan), .1), sourcil=-.4 * (1 - pan) + pan, tete=(8 * (1 - pan) - 12 * pan, 0, (-55, 55)[i] * pan))
        ag = (ek[:, 0] * .5 + t * 1.9) % .5
        on = SS(t, .25, .8) * (1 - SS(q, .15, .4))
        Et.pose(np.stack([ev[:, 0] * 2.4 * ag, -.2 - np.abs(ev[:, 1]) * 2.2 * ag, .25 + np.abs(ev[:, 2]) * 3.2 * ag - 5 * ag ** 2], 1), .022 * (1 - ag / .5) * on * (ek[:, 1] < .25 + .75 * SS(t, .5, clac_)))
        Fu.jet((0, -.2, .25), (0, -.5, 1.3), t, .8, .12, .7, .55 * SS(t, .3, .9), .5)
        ca.pose(mat4((.25, 5.4, -1.75 + .06 * math.sin(t * 4)), rot(0, 0, 180), 2.3), yeux=1 + .35 * v, bec=.1 + .8 * SS(q, 0, .1), sourcil=.8 * v, tete=(-6, 0, 0), regard=(0, .2))
        pose_cam(c, t, (0, (.35, -6.0, 1.75), (0, .5, 1.75), 27), (clac_, (.1, -5.3, 1.7), (0, .5, 1.72), 27), (d, (-.1, -5.1, 1.5), (0, .5, 1.68), 27), tremble=.3 + 2.2 * math.exp(-5 * q) * v + .5 * SS(t, .4, clac_), roulis=DEG(-5) * SS(q, .0, .5))
        return dict(tige=(0, 0, 1.6))
    return image


# ------------------------------------------------------------------ 4 bis : tout le monde s'enfuit
def place_equipage(O, M, t, k=.80, peur=1.0, regard=(0, 0), tete=(0, 0, 0), bras=None):
    """L'équipe assise dans le canot (repère du canot M, avant +y)."""
    for i, (o, (x, y)) in enumerate(zip(O, ((-.24, .34), (.24, .30), (.20, -.42), (-.22, -.46)))):
        p = np.array(M @ Vector((x, y, .32)))
        s = M.to_scale()[0]
        R = M.to_3x3().normalized()
        o.pose(p, R, k * s, bras[i] if bras else mele("assis", ((-.33, .05, .46), (.33, .05, .46), (-.09, .30, -.10), (.09, .30, -.10)), peur * (.5 + .5 * math.sin(t * 13 + 1.7 * i))), bouche=.3 + .7 * peur, yeux=.95 + .4 * peur, sourcil=peur, regard=regard, tete=(tete[0] + 5 * math.sin(t * 11 + i), tete[1], tete[2] + 6 * math.sin(t * 7 + i)))


def fuite(d):
    """Le canot fonce vers nous ; derrière, la plateforme se couche ; le canard court aussi."""
    jour(.40)
    E = Eau(12, -9, 60, 300)
    rive_fond(30, n=80)
    pf = plateforme(5.4)
    cn, O, ca = canot(), equipe(4), Canard()
    G = Points("gerbes", 1500, uni("gerbe", (.93, .98, 1), .3, emission=.35))
    r = np.random.default_rng(3)
    k, v = r.random((1500, 4)), r.normal(0, 1, (1500, 3))
    c = Camera(26)

    def image(t):
        u = t / d
        yb = 1.2 - 4.4 * u
        yd = .6 - 4.9 * u
        xd = 1.75
        X, Y = E.X, E.Y
        si = lambda x0, y0, l: np.exp(-((np.abs(X - x0) - .32 * (Y - y0)) / (.16 + .05 * np.maximum(Y - y0, 0))) ** 2) * SS(Y - y0, -.7, .3) * np.exp(-np.maximum(Y - y0, 0) / l)
        w = si(-.35, yb - .6, 7) + .8 * si(xd, yd - .3, 4) * (np.abs(X - xd) < 2)
        E.pose(t, dz=.26 * np.minimum(w, 1.2), ecume=.55 * np.minimum(w, 1) + .30 * np.exp(-((X + .35) / .35) ** 2) * SS(Y, yb, yb + 1) * np.exp(-np.maximum(Y - yb, 0) / 9), courant=(0, 5), clair=.5)
        M = mat4((-.35 + .06 * math.sin(t * 9), yb, .16 + .10 * abs(math.sin(t * 10))), rot(0, 0, 180) @ rot(9 + 4 * math.sin(t * 10), 4 * math.sin(t * 7), 0), 1.30)
        cn.matrix_world = M
        place_equipage(O, M, t, tete=(-4, 0, 0))
        ca.pose(mat4((xd, yd, .22 + .14 * abs(math.sin(t * 12))), rot(0, 0, 183) @ rot(14, 7 * math.sin(t * 12), 0), 1.35), tete=(-10, 0, 8 * math.sin(t * 12)), yeux=1.35, bec=.8 + .2 * math.sin(t * 20), sourcil=1, ailes=.5 + .5 * math.sin(t * 24))
        pf.matrix_world = mat4((.55, 12.5, .1 - .7 * u), rot(-3 - 4 * u, 12 + 13 * u, 14), 1.55)
        ag = (k[:, 0] + t * 2.2) % 1
        s = np.where(k[:, 1] < .5, -1, 1)
        du = k[:, 2] < .30
        x0, y0 = np.where(du, xd, -.35), np.where(du, yd - .35, yb - .6)
        G.pose(np.stack([x0 + s * (.35 + (1.5 + .5 * v[:, 0]) * ag), y0 + .9 * k[:, 3] + 1.6 * ag, .1 + (1.9 + .6 * v[:, 2]) * ag - 2.6 * ag ** 2], 1), (.018 + .05 * k[:, 3] ** 3) * (1 - .6 * ag))
        pose_cam(c, t, (0, (.55, -8.6, 2.3), (.25, 3, 1.75), 26), (d, (.35, -9.0, 1.9), (.25, 3, 1.75), 26), tremble=.9)
        return dict(equipe=(-.35, yb, 1.6))
    return image


# ------------------------------------------------------------------ 5 : la tour coule à pic
def tour(d, part=.30, fini=2.12):
    """Quarante-cinq mètres d'acier disparaissent dans un lac où l'on aurait presque pied."""
    jour(.40)
    E = Eau(12, -8, 60, 320)
    rive_fond(22, n=80, k=(1.3, 2.4))
    pf = plateforme(7.4)
    cn, O, ca = canot(), equipe(4), Canard()
    G = Points("ecl", 2200, uni("gerbe", (.93, .98, 1), .3, emission=.35))
    r = np.random.default_rng(3)
    k, v = r.random((2200, 4)), r.normal(0, 1, (2200, 3))
    Fu = Fumee(70, (.92, .97, 1), .5, .4, 1.0, g=4)
    c = Camera(25)
    px, py = .55, 2.6

    def image(t):
        u = LI(t, part, fini)
        z = .15 - 12.2 * u ** 1.35
        f = max(0, t - fini)
        rr = np.hypot(E.X - px, E.Y - py)
        bo = SS(t, .1, .6)
        on = .16 * bo * np.sin(rr * 3.0 - t * 11) * np.exp(-rr / 4.5)
        plop = 1.15 * np.exp(-(rr / .5) ** 2) * math.sin(min(1, f / .32) * math.pi) if f > 0 else 0
        E.pose(t, dz=on - .55 * bo * np.exp(-(rr / 1.9) ** 2) * (1 - SS(f, 0, .25)) + plop, ecume=.75 * bo * np.exp(-((rr - 1.3) / .9) ** 2) + .25 * bo * np.clip(np.sin(rr * 3.0 - t * 11), 0, 1) * np.exp(-rr / 4), clair=.5)
        pf.matrix_world = mat4((px, py, z), rot(2 - 2 * u, 9 * (1 - SS(t, 0, .9)) + 2 * math.sin(t * 8), 20 + 22 * u), 1.12)
        M = mat4((-1.05, -2.9, .12 + .07 * math.sin(t * 5)), rot(0, 0, -28) @ rot(3 * math.sin(t * 4), 5 * math.sin(t * 4.6), 0), 1.05)
        cn.matrix_world = M
        st = ((-.14, .17, .36), (.14, .17, .36), (-.09, .30, -.10), (.09, .30, -.10))
        place_equipage(O, M, t, peur=.9, tete=(-20 + 18 * SS(t, .5, 2.0), 0, 0), regard=(0, .5 - .8 * u), bras=[mele("assis", st, SS(t, .2 + .12 * i, .5 + .12 * i)) for i in range(4)])
        ca.pose(mat4((1.75, -2.5, .05 + .08 * math.sin(t * 5 + 1)), rot(0, 0, 24) @ rot(3 * math.sin(t * 5), 0, 0), 1.25), tete=(-32 + 34 * SS(t, .4, 2.1), 0, 0), yeux=1.3, bec=.5, sourcil=.9, ailes=.3 * (1 + math.sin(t * 14)) * (t < .8))
        ag = (k[:, 0] + t * 1.5) % 1
        a = k[:, 1] * 6.283
        q = .9 + .7 * k[:, 2]
        H = 2.6 * bo * (1 - .75 * SS(t, 1.5, fini))
        G.pose(np.stack([px + (q + .8 * ag) * np.cos(a), py + (q + .8 * ag) * np.sin(a), (H * (.4 + k[:, 3])) * ag - 3.2 * ag ** 2], 1), (.018 + .055 * k[:, 3] ** 3) * (1 - .5 * ag) * (1 - SS(f, .1, .3)))
        Fu.jet((px, py, .1), (0, 0, .9), t + 1, 1.1, .5, 1.3, .35 * bo * (1 - SS(t, 1.4, fini)), 1.1)
        pose_cam(c, t, (0, (.35, -8.4, 1.7), (.2, 2, 4.1), 24), (1.5, (.25, -8.2, 1.9), (.2, 2, 2.6), 25), (d, (.15, -7.4, 2.1), (.3, 1.5, .9), 27), tremble=.35 + .8 * bo * (1 - SS(t, 1.6, fini)))
        return dict(haut=(px + .9, py, max(.2, z + 1.12 * 9.0)), eau=(px + .9, py, .1))
    return image


# ------------------------------------------------------------------ 6 : attends… dans une piscine ?
def mat_carreaux(nom="carreaux", c1=(.10, .66, .78), c2=(.05, .52, .70), pas=.30, caust=True):
    m = Mat(nom)
    p = pos(m)
    x = m.n("SeparateXYZ", p, sortie=None).outputs
    n = m.n("SeparateXYZ", m.n("NewGeometry", sortie=1), sortie=None).outputs
    g = []
    for i in range(3):
        f = m.math("ABSOLUTE", m.math("SUBTRACT", m.math("FRACT", m.math("DIVIDE", x[i], pas)), .5))
        g.append(m.math("MULTIPLY", m.plage(f, .455, .485), m.plage(m.math("ABSOLUTE", n[i]), .8, .5)))
    jo = m.math("MAXIMUM", g[0], m.math("MAXIMUM", g[1], g[2]))
    ca = m.n("TexWhiteNoise", m.n("VectorMath", m.n("VectorMath", p, (1 / pas,) * 3, props={"operation": "MULTIPLY"}), props={"operation": "FLOOR"}), sortie=0)
    c = m.melange(jo, m.melange(ca, c1, c2), (.80, .92, .93))
    em, fo = c, 0.0
    if caust:
        v = m.n("TexVoronoi", Vector=m.n("VectorMath", m.n("VectorMath", p, m.n("CombineXYZ", m.attr("t_"), m.attr("t_"), 0.0), props={"operation": "ADD"}), m.n("TexNoise", Vector=p, Scale=1.2, sortie=1), props={"operation": "ADD"}), Scale=1.5, props={"feature": "SMOOTH_F1"}, sortie=0)
        em, fo = (.45, .95, 1.0), m.math("MULTIPLY", m.math("POWER", m.plage(v, .25, .75), 2.5), .8)
    return m.fin(m.principe(c, .25, normale=relief_(m, jo, -.3, .02), emission=em, force=fo))


def attends(d, plop=1.02):
    """Une vraie piscine de jardin : la pointe de la tour disparaît dedans. Le chef n'y croit pas."""
    jour(.42)
    he = Mat("gazon")
    p = pos(he)
    b = he.bruit(p, 1.2, 5)
    he.fin(he.principe(he.melange(he.plage(b, .35, .65), (.10, .36, .03), (.26, .55, .05)), .9, normale=relief_(he, he.bruit(p, 30, 3, .7), .7, .05)))
    LX, LY, PR_ = 1.75, 2.6, 1.35
    a = 60
    bp = lambda c_, d_, m: boite(c_, d_, m)
    for c_, d_ in (((-a / 2 - LX - .45, 0, -.1), (a, 2 * a, .2)), ((a / 2 + LX + .45, 0, -.1), (a, 2 * a, .2)), ((0, -a / 2 - LY - .45, -.1), (2 * LX + 1, a, .2)), ((0, a / 2 + LY + .45, -.1), (2 * LX + 1, a, .2))):
        bp(c_, d_, he.m)
    mg = beton("margelle", (.86, .74, .60), 1.5)
    for c_, d_ in (((-LX - .25, 0, -.02), (.5, 2 * LY + 1, .2)), ((LX + .25, 0, -.02), (.5, 2 * LY + 1, .2)), ((0, -LY - .25, -.02), (2 * LX, .5, .2)), ((0, LY + .25, -.02), (2 * LX, .5, .2))):
        boite(c_, d_, mg, biseau=.05)
    n = 40
    mc = mat_carreaux()
    CA = []
    for co in ([(-LX, -LY, -PR_), (LX, -LY, -PR_), (LX, LY, -PR_), (-LX, LY, -PR_)], [(-LX, LY, -PR_), (LX, LY, -PR_), (LX, LY, 0), (-LX, LY, 0)], [(-LX, -LY, -PR_), (-LX, LY, -PR_), (-LX, LY, 0), (-LX, -LY, 0)], [(LX, LY, -PR_), (LX, -LY, -PR_), (LX, -LY, 0), (LX, LY, 0)], [(LX, -LY, -PR_), (-LX, -LY, -PR_), (-LX, -LY, 0), (LX, -LY, 0)]):
        CA.append(maillage("bassin", co, [(0, 1, 2, 3)], mc, lisse=False, attrs=("t_",)))
    X, Y = np.meshgrid(np.linspace(-LX, LX, 150), np.linspace(-LY, LY, 200))
    me = Mat("eau_pis")
    bu_ = me.bruit(pos(me), 2.6, 2)
    nn = relief_(me, bu_, .25, .06)
    fr = me.n("LayerWeight", .28, nn, sortie=1)
    me.fin(me.n("MixShader", me.math("ADD", me.attr("ecume"), me.math("MULTIPLY", fr, .55), borne=True), me.n("BsdfTransparent", (.55, .93, 1.0)), me.principe((.75, .96, 1.0), .06, normale=nn, emission=(.3, .8, .9), force=.12)))
    S = maillage("surf_p", np.zeros((X.size, 3)), grille(150, 200), me.m, attrs=("ecume",))
    S.visible_shadow = False
    m = peinture("pf_r", (.86, .05, .02), .35, .12)
    bl, ja = uni("pf_b", (.93, .93, .90), .4), peinture("pf_j", (1.0, .55, .02), .35)
    h = 3.4
    dk = fusion(tour_acier(h, .46, .17, m, .045, 5) + [boite((0, 0, h + .05), (.48, .48, .10), bl, biseau=.02), boite((0, 0, h + .2), (.2, .32, .2), ja, biseau=.03), sphere((0, 0, h + .42), .07, uni("feu_r", (1, .05, .02), .3, emission=6), s=14)], "derrick", lisse=False)
    ch = equipe(1)[0]
    ca = Canard()
    ec = echelle_piscine()
    ec.matrix_world = mat4((-LX + .06, 1.3, .02), rot(0, 0, 90), 1.0)
    bu = bouee(.36, .13)
    R = np.random.default_rng(6)
    M = [chene(2), cypres(1), chene(6)]
    for i in range(26):
        o = lier(bpy.data.objects.new("arbre", M[i % 3].data))
        k = R.uniform(1.5, 2.3)
        o.location, o.scale = (-11 + 22 * (i % 13) / 12 + R.uniform(-.4, .4), 9 + 4 * (i // 13) + R.uniform(-.7, .7), -.05), (k,) * 3
    bo_ = uni("barriere", (.95, .94, .90), .5)
    L = [boite((0, 7.0, .45), (20, .05, .07), bo_), boite((0, 7.0, .85), (20, .05, .07), bo_)]
    for x in np.arange(-9, 9.1, .42):
        L.append(boite((x, 6.96, .52), (.22, .05, 1.0), bo_, biseau=.02))
    fusion(L, "barriere", lisse=False)
    tr_ = uni("toile", (.02, .50, .62), .8)
    pa = famille("parasol", [revolution([(0, 2.35), (.5, 2.24), (1.15, 1.85), (1.14, 1.82), (.5, 2.19), (0, 2.28)], uni("parasol", (.98, .32, .05), .7), cotes=8), tube([(0, 0, 0), (0, 0, 2.4)], .035, bo_)])
    pa.matrix_world = mat4((3.1, 4.3, 0), rot(0, 8, 0), 1.0)
    G = Points("bulles_p", 400, uni("ecl_p", (.93, .98, 1), .3, emission=.35))
    k, v = R.random((400, 4)), R.normal(0, 1, (400, 3))
    c = Camera(27)
    px, py = .35, .5

    def image(t):
        u = LI(t, -.1, plop)
        z = -1.5 - 2.6 * u ** 1.2
        f = max(0, t - plop)
        rr = np.hypot(X - px, Y - py)
        am = .05 * (1 - SS(f, .0, .6)) + .015
        zz = -.12 + am * np.sin(rr * 9 - t * 16) * np.exp(-rr / 1.6) + .55 * np.exp(-(rr / .16) ** 2) * math.sin(min(1, f / .26) * math.pi) * (f > 0) + .010 * np.sin(X * 6 + t * 5) * np.sin(Y * 5 - t * 4)
        bouge(S, np.stack([X, Y, zz], -1).reshape(-1, 3), ecume=(.75 * np.exp(-((rr - .42) / .22) ** 2) * (1 - SS(f, .05, .4)) + .5 * np.exp(-(rr / .2) ** 2) * (0 < f < .35)).ravel())
        for o in CA:
            bouge(o, t_=np.full(4, t * .35))
        dk.matrix_world = mat4((px, py, z), rot(0, 7 - 7 * u, 25 + 60 * u), 1.15)
        dk.hide_render = z < -5.3
        qq = SS(t, .25, .5)
        ch.pose((-1.95, -1.05 + .1, .07 + .36 * 1.55), rot(0, 0, -40 - 95 * SS(t, plop + .10, plop + .32)) @ rot(-14 * (1 - SS(t, plop + .1, plop + .3)), 0, 0), 1.55, mele(((-.21, .10, .02), (.12, .33, .30), (-.09, .02, -.33), (.09, .02, -.33)), ((-.34, .10, .20), (.34, .10, .20), (-.09, 0, -.33), (.09, 0, -.33)), SS(t, plop + .15, plop + .35)), bouche=.35 + .4 * SS(t, plop, plop + .1), yeux=1.15 + .2 * SS(t, plop, plop + .1), sourcil=.7, regard=(.2, -.5 + .5 * SS(t, plop + .1, plop + .3)), tete=(12 - 14 * SS(t, plop + .1, plop + .3), 10 * SS(t, plop + .3, plop + .5), 0))
        ca.pose(mat4((.85, -1.65, -.10 + .05 * math.sin(t * 6)), rot(0, 0, 12 + 120 * SS(t, plop + .12, plop + .38)) @ rot(3 * math.sin(t * 6), 0, 0), .95), tete=(-14 + 20 * SS(t, .2, plop), 0, 0), yeux=1.2, bec=.25 + .5 * SS(f, 0, .1), sourcil=.8, ailes=.6 * max(0, math.sin(min(1, f / .25) * math.pi)) if f else 0)
        bu.matrix_world = mat4((-.9, 1.55, -.02 + .03 * math.sin(t * 5)), rot(4 * math.sin(t * 5), 0, 20 * t), 1.0)
        ag = np.clip(f / .55, 0, 1)
        G.pose(np.stack([px + v[:, 0] * .55 * ag, py + v[:, 1] * .55 * ag, -.1 + (.8 + 2.2 * k[:, 0]) * ag * .9 - 2.7 * ag ** 2], 1), (.012 + .035 * k[:, 1] ** 2) * (f > 0) * (ag < 1))
        pose_cam(c, t, (0, (.55, -6.9, 4.1), (-.1, .2, .45), 27), (d, (.25, -6.2, 3.5), (-.15, .1, .42), 27), tremble=.1)
        return dict(eau=(px, py, .2), chef=(-1.95, -1, 1.6))
    return image


ORDRE = dict(bouchon=1, vide=2, louisiane=3, bloque=4, fuite=(4, 1.42), tour=5, attends=6, mine=7, mineurs=8, electricien=9, monte=(9, 3.2), sel=10, avale=(10, 2.95), canal=11, cascade=12, remonte=13, pizza=14, enquete=15)

SCENES = {k: globals().get(k) for k in ORDRE}
