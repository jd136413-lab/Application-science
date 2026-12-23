"""Oklo, le réacteur nucléaire naturel : la roche qui s'ouvre, l'usine de 1972, la coupe du sous-sol, les grains, les neutrons."""
from base import *
from base import image as texture
from scipy.spatial import ConvexHull, HalfspaceIntersection, cKDTree

BLEU = (.10, .42, 1.0)


def nuit(haut=(.010, .016, .035), bas=(.001, .0015, .004)):
    m = Mat("nuit", monde=True)
    z = m.n("SeparateXYZ", m.n("TexCoord", sortie=0), sortie=2)
    m.t.links.new(m.n("Background", m.rampe(m.plage(z, -.6, .9, lisse=False), (0, bas), (1, haut)), 1.0), m.sortie.inputs[0])


def valeur(m, v=0.0):
    n = m.n("Value", sortie=None).outputs[0]
    n.default_value = v
    return n


def bruit3(p, f, g=0):
    """Petit bruit lisse à trois dimensions (même valeur pour un même point : les morceaux s'emboîtent)."""
    x, y, z = (p * f).T
    return (fbm(x + .7 * z, y - .4 * z, 4, g) + fbm(y + .6 * x + 9, z + .3 * x, 4, g + 5) + fbm(z - .5 * y + 4, x + .2 * y, 4, g + 9)) / 3 - .5


def morceaux(n=17, graine=4, axes=(1.32, 1.05, .98)):
    """Une roche coupée en n morceaux qui s'emboîtent parfaitement."""
    r = np.random.default_rng(graine)
    g = r.normal(0, 1, (n, 3))
    g = g / np.linalg.norm(g, axis=1)[:, None] * (.62 * r.random(n) ** .4)[:, None] + r.normal(0, .06, (n, 3))
    b = r.normal(0, 1, (46, 3))
    b /= np.linalg.norm(b, axis=1)[:, None]
    ext = np.concatenate([b, -r.uniform(.90, 1.04, 46)[:, None]], 1)
    M = []
    for i in range(n):
        o = np.delete(np.arange(n), i)
        d = g[o] - g[i]
        w = np.linalg.norm(d, axis=1)
        d /= w[:, None]
        pl = np.concatenate([ext, np.concatenate([d, -((g[o] + g[i]) / 2 * d).sum(1)[:, None]], 1)])
        S = HalfspaceIntersection(pl, g[i]).intersections
        S = np.unique(S.round(6), axis=0)
        h = ConvexHull(S)
        T = S[h.simplices]
        s = np.sign(np.einsum("ij,ij->i", np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), h.equations[:, :3]))
        T[s < 0] = T[s < 0][:, ::-1]
        dehors = np.abs(T.mean(1) @ b.T + ext[:, 3]).min(1) < 1e-4           # facette de la surface d'origine
        L = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1)
        for _ in range(5):
            a, b_, c = T[:, 0], T[:, 1], T[:, 2]
            u, v, x = (a + b_) / 2, (b_ + c) / 2, (c + a) / 2
            T = np.concatenate([np.stack(q, 1) for q in ((a, u, x), (u, b_, v), (x, v, c), (u, v, x))])
            dehors = np.tile(dehors, 4)
        P, inv = np.unique(T.reshape(-1, 3).round(5), axis=0, return_inverse=True)
        F = inv.reshape(-1, 3)
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])] if len(F) else F
        dv = np.zeros(len(P))
        np.maximum.at(dv, inv.reshape(-1, 3).ravel(), np.repeat(dehors, 3).astype(float))
        q = P + np.stack([bruit3(P, 2.3, 1), bruit3(P, 2.3, 21), bruit3(P, 2.3, 41)], 1) * .34 + np.stack([bruit3(P, 7, 3), bruit3(P, 7, 23), bruit3(P, 7, 43)], 1) * .09
        M.append((q * axes, F, dv, g[i] * axes, np.linalg.norm(P, axis=1)))
    return M


def mat_roche(nom="roche"):
    m = Mat(nom)
    A = texture("roche", tuile_bruit(1024, 1.7, 2, 3), tuile_bruit(1024, 1.0, 10, 8), tuile_dentelle(1024, 10, .06, 4))
    p = m.n("TexCoord", sortie=3)
    a, b = m.tex(A, p, .42, boite=True), m.tex(A, p, .9, None, .3, .1, boite=True)
    deh, ray = m.attr("deh"), m.attr("ray")
    ch = valeur(m)
    peau = m.melange(a[0], (.10, .065, .045), (.42, .30, .21))
    peau = m.melange(m.plage(b[0], .60, .80), peau, (.62, .42, .10))         # taches d'oxyde d'uranium
    coeur = m.melange(a[0], (.012, .012, .016), (.10, .10, .13))
    c = m.melange(deh, coeur, peau)
    f = m.math("MULTIPLY", m.math("SUBTRACT", 1.0, deh, borne=True), m.math("POWER", m.math("SUBTRACT", 1.12, ray, borne=True), 1.5))
    vei = m.plage(a[2], 0, .22, 1, .12)
    e = m.math("MULTIPLY", m.math("MULTIPLY", f, m.math("ADD", .25, vei)), m.math("MULTIPLY", ch, 1.7))
    n = m.n("Bump", Strength=.9, Distance=.05, Height=m.math("ADD", a[1], m.math("MULTIPLY", b[2], .4)), sortie=0)
    m.fin(m.principe(c, .75, normale=n, emission=(.03, .26, 1.0), force=e))
    return m.m, ch


def accroche(duree):
    """0 → 6,9 s : la roche éclate, son cœur bleu s'allume, elle se referme. Temps négatifs : les fissures s'allument."""
    nuit()
    mr, ch = mat_roche()
    L = []
    for i, (P, F, dv, g, ray) in enumerate(morceaux()):
        F4 = np.concatenate([F, F[:, 2:]], 1)
        me = bpy.data.meshes.new("bloc")
        me.from_pydata(P.tolist(), [], F.tolist())
        for a, v in (("deh", dv), ("ray", ray)):
            me.attributes.new(a, "FLOAT", "POINT").data.foreach_set("value", v.astype(np.float32))
        me.materials.append(mr)
        L.append((lier(bpy.data.objects.new("bloc", me)), g))
    # sol humide qui reflète
    A = texture("sol", tuile_bruit(1024, 1.6, 2, 5), tuile_bruit(1024, 1.0, 14, 2))
    k = Mat("sol")
    a = k.tex(A, k.n("NewGeometry", sortie=0), .16)
    k.fin(k.principe(k.melange(a[0], (.010, .010, .012), (.055, .045, .038)), k.plage(a[0], .3, .7, .06, .55), normale=k.n("Bump", Strength=.35, Distance=.06, Height=a[1], sortie=0)), ((.004, .008, .018), 16.0, 1.0))
    maillage("sol", [(-60, -60, -1.55), (60, -60, -1.55), (60, 60, -1.55), (-60, 60, -1.55)], [(0, 1, 2, 3)], k.m)
    # cœur
    m = Mat("coeur")
    fo = valeur(m)
    b = m.bruit(m.n("TexCoord", sortie=3), 2.4, 5, .6, 1.2)
    m.fin(m.n("Emission", m.rampe(b, (.35, (.02, .16, 1.0)), (.55, (.08, .42, 1.0)), (.74, (.75, .93, 1.0))), m.math("MULTIPLY", fo, 2.6)))
    co = sphere((0, 0, 0), 1, m.m, s=64)
    hb = bouffee("halo", (.08, .36, 1.0), .07, 3.0, 1.2)
    r = np.random.default_rng(3)
    nh = 60
    H = Points("halo", nh, hb)
    hd, hw = r.normal(0, 1, (nh, 3)), r.random(nh)
    hd /= np.linalg.norm(hd, axis=1)[:, None]
    n = 2600
    me = Mat("etinc")
    me.fin(me.n("Emission", (.40, .75, 1.0), me.math("MULTIPLY", me.attr("op"), 9.0)))
    E = Points("etinc", n, me.m)
    ed, ew, ep = r.normal(0, 1, (n, 3)), r.random(n), r.uniform(0, 6.28, n)
    ed /= np.linalg.norm(ed, axis=1)[:, None]
    po = Points("poussiere", 900, uni("poussiere", (.40, .30, .22), .9))
    pd, pw = r.normal(0, 1, (900, 3)), r.random(900)
    pd /= np.linalg.norm(pd, axis=1)[:, None]
    lc = lampe((0, 0, 0), 0, (.18, .50, 1.0), .35)
    lampe((-3.5, -3.5, 4.5), 330, (1.0, .74, .48), .5, "AREA", (0, 0, 0), 1.6)
    lampe((4, 3.5, 3.0), 420, (.35, .60, 1.0), .5, "AREA", (0, 0, 0), 2.0)
    c = Camera(50)

    def image(t):
        d = t - .28
        ou = float(BACK(LI(d, 0, .55))) * (1 + .05 * math.sin(t * 1.6)) if d > 0 else 0.0
        if t > 4.6:
            ou *= 1 - IOS(LI(t, 5.1, 6.55)) ** 1.4
        fis = .012 + .030 * SS(t, -1.7, .25) + .012 * SS(t, -1.7, 0) * math.sin(t * 38)      # les fissures s'écartent en tremblant
        al = SS(t, -1.9, .2) * (.75 + .25 * math.sin(t * 5.2) ** 2)
        bat = 1 + .55 * math.exp(-max(0, d) * 3) * (d > 0) + .35 * math.exp(-max(0, t - 2.05) * 4) * (t > 2.05)
        ch.default_value = 2.2 * al * bat
        rot = .22 * t
        for i, (o, g) in enumerate(L):
            u = g / (np.linalg.norm(g) + 1e-6)
            o.location = u * (fis + ou * (.56 + .20 * math.sin(i * 2.4))) + np.array([0, 0, .06 * ou * math.sin(t * 1.3 + i)])
            o.rotation_euler = tuple(ou * .30 * math.sin(i * 1.7 + j * 2.1 + t * .5) for j in range(3))
        R = .20 + .22 * min(1.0, max(0, ou)) * (1 + .06 * math.sin(t * 7))
        co.scale, fo.default_value = (R,) * 3, al * bat
        H.pose(hd * R * (1.0 + .5 * hw[:, None]), R * (.55 + .7 * hw), op=np.full(nh, float(min(1, max(0, ou)) * .9)))
        ph = ep + t * (1.2 + 2.2 * ew)
        rr = (.5 + 1.9 * ew) * max(0.02, min(1.1, ou))
        ax = np.cross(ed, [0, 0, 1.0])
        q = ed * np.cos(ph)[:, None] + ax * np.sin(ph)[:, None]
        E.pose(q * rr[:, None], .0030 + .006 * ew ** 6, op=(.2 + .8 * ew ** 2) * min(1, max(0, ou)))
        a = max(0, d)
        po.pose(pd * (.9 + 2.6 * (1 - math.exp(-a * 3)) * pw[:, None]) - np.array([0, 0, .35 * a * a]), np.where((a > 0) & (a < 2.2), .004 + .022 * pw ** 5, 0))
        lc.data.energy = 150 * al * bat * (.12 + min(1.2, max(0, ou)))
        D = MIX(6.0, 7.3, OUT(LI(d, 0, .7)) if d > 0 else 0) - .9 * IOS(LI(t, 1.0, 5.0)) + .35 * IOS(LI(t, 5.0, 6.8))
        g = -1.35 + .13 * t
        c.pose((D * math.cos(g), D * math.sin(g), .75 + .10 * t), (0, 0, -.18), 50, tremble=.10 + .5 * SS(t, -1.5, .2) * (d < 0) + 3.2 * math.exp(-a * 5) * (d > 0), t=t, flou=D - .6, ouv=4)
        return {"coeur": (0, 0, 0)}
    return image


def usine(duree):
    """1972 : des fûts d'uranium à perte de vue ; six disparaissent (4,25 s), six silhouettes rouges restent."""
    nuit((.012, .016, .022), (.002, .003, .004))
    BR = ((.010, .014, .020), 34.0, 1.0)
    A = texture("beton", tuile_bruit(1024, 1.5, 2, 5), tuile_bruit(1024, 1.0, 12, 2))
    k = Mat("beton")
    a = k.tex(A, k.n("NewGeometry", sortie=0), .12)
    k.fin(k.principe(k.melange(a[0], (.035, .038, .042), (.13, .13, .13)), k.plage(a[0], .35, .7, .08, .5), normale=k.n("Bump", Strength=.15, Distance=.02, Height=a[1], sortie=0)), BR)
    maillage("sol", [(-60, -60, 0), (60, -60, 0), (60, 90, 0), (-60, 90, 0)], [(0, 1, 2, 3)], k.m)
    # profil d'un fût (tour)
    pr = [(0, 0), (.29, 0), (.30, .02), (.30, .27), (.318, .285), (.318, .30), (.30, .315), (.30, .57), (.318, .585), (.318, .60), (.30, .615), (.30, .86), (.312, .87), (.312, .89), (.29, .89), (.285, .865), (0, .865)]
    N = 48
    an = np.linspace(0, 2 * np.pi, N + 1)
    co = np.array([(q[0] * math.cos(x), q[0] * math.sin(x), q[1]) for q in pr for x in an])
    f = grille(N + 1, len(pr))
    j = Mat("fut")
    z = j.n("SeparateXYZ", j.n("TexCoord", sortie=3), sortie=2)
    sa = j.bruit(j.n("TexCoord", sortie=3), 5, 5)
    bande = j.math("MULTIPLY", j.plage(z, .33, .335), j.plage(z, .555, .56, 1, 0))
    cj = j.melange(bande, (.90, .46, .015), (.025, .025, .028))
    cj = j.melange(j.plage(sa, .62, .72), cj, (.16, .07, .03))
    j.fin(j.principe(cj, j.plage(sa, .3, .7, .22, .55), .25, Coat_Weight=.3), BR)
    fut = maillage("fut", co, f, j.m)
    fut.hide_render = True
    # silhouettes rouges
    h = Mat("fantome")
    fr = h.n("LayerWeight", .35, sortie=1)
    v = valeur(h, 1)
    zz = h.n("SeparateXYZ", h.n("NewGeometry", sortie=0), sortie=2)
    li = h.plage(h.math("SINE", h.math("MULTIPLY", zz, 120)), -.2, .5, .35, 1)
    h.fin(h.n("AddShader", h.n("BsdfTransparent"), h.n("Emission", (1.0, .05, .03), h.math("MULTIPLY", h.math("MULTIPLY", h.math("ADD", .06, h.math("POWER", fr, 1.8)), li), h.math("MULTIPLY", v, 3.2)))))
    pos = [(x * .82, y * .95 + (.0 if e == 0 else 0), e * .90) for y in range(26) for x in range(-7, 8) for e in range(2) if abs(x) > 1 or y > 8]
    abs6 = [(-1.15, .2, 0), (-.35, .55, 0), (.45, .55, 0), (1.25, .2, 0), (-.75, .40, .90), (.85, .40, .90)]
    P = np.array(pos)
    bpy.context.view_layer.update()

    def copies(L, mat=None):
        O = []
        for q in L:
            me = fut.data
            if mat:
                me = fut.data.copy()
                me.materials.clear()
                me.materials.append(mat)
            o = lier(bpy.data.objects.new("f", me))
            o.location, o.rotation_euler = q, (0, 0, (q[0] * 7 + q[1] * 3) % 6)
            O.append(o)
        return O
    copies(P)
    V, G = copies(abs6), copies(abs6, h.m)
    for y in range(0, 30, 5):
        for x in (-3.4, 3.4):
            lampe((x, y, 5.2), 240, (1.0, .84, .62), .5, "AREA", (x * .6, y, 0), 1.4)
            boite((x, y, 5.3), (1.3, .35, .08), uni("neon%d%d" % (x > 0, y), (1.0, .88, .70), .5, emission=9.0))
    rg = lampe((0, .3, 1.2), 0, (1.0, .06, .03), .4)
    sc = lampe((0, -2.5, 2.6), 160, (.55, .80, 1.0), .3, "AREA", (0, .4, .7), .8)
    r = np.random.default_rng(1)
    n = 5000
    me = Mat("dis")
    me.fin(me.n("Emission", (1.0, .35, .10), me.math("MULTIPLY", me.attr("op"), 8.0)))
    D = Points("dis", n, me.m)
    q0 = np.array(abs6)[r.integers(0, 6, n)] + np.stack([.31 * np.cos(q := r.uniform(0, 6.28, n)), .31 * np.sin(q), r.uniform(0, .88, n)], 1)
    vv, w = r.normal(0, 1, (n, 3)) * (.5, .5, .4) + (0, -.1, .5), r.random(n)
    c = Camera(40)

    def image(t):
        d = t - 4.25
        for o in V:
            o.hide_render = bool(d >= 0)
        for o in G:
            o.hide_render = bool(d < 0)
        a = max(0.0, d)
        v.default_value = float((.75 + .25 * math.sin(t * 11)) * (1 + 3 * math.exp(-a * 6)))
        rg.data.energy = float(42 * (d >= 0) * (1 + 3 * math.exp(-a * 5)))
        D.pose(q0 + vv * (1 - np.exp(-a * 1.8))[..., None] * 1.0 if False else q0 + vv * (1 - math.exp(-a * 1.8)), np.where(a > 0, .008 * (.3 + w) * max(0, 1 - a / 2.4), 0), op=np.full(n, max(0., 1 - a / 2.4)))
        u = IOS(LI(t, 0, 3.7))
        oe = np.array([MIX(-1.1, .25, u), MIX(-9.5, -4.7, u) - .9 * OUT(LI(a, 0, 1.2)) + .15 * a, MIX(2.6, 1.55, u)])
        c.pose(oe, (0, MIX(3, .4, u), MIX(1.0, .86, u)), MIX(30, 42, u), tremble=.10 + 1.6 * math.exp(-a * 5) * (d > 0), t=t, flou=float(np.linalg.norm(oe - (0, .4, .8))), ouv=5.6)
        return {"fut": (.45, .55, .95), "haut": (0, .5, 1.95)}
    return image


def sous_sol():
    """La coupe du terrain, il y a deux milliards d'années : couches, eau qui descend, seize foyers de réaction."""
    nuit((.05, .07, .17), (.30, .12, .06))
    W, H, n = 60.0, 70.0, 1024
    X, Z = np.meshgrid(np.linspace(-30, 30, n), np.linspace(-70, 0, n))
    on = 4.5 * np.sin(X / 13 + .6) + 5 * (fbm(X / 16 + 5, Z / 40 + 5, 4, 2) - .5)
    s = (Z + on) / 5.5
    couche = np.floor(s)
    ton = np.mod(np.sin(couche * 12.9898) * 43758.5453, 1)
    fin = .5 + .5 * np.sin(s * 2 * np.pi * 4 + 3 * fbm(X / 5, Z / 2, 4, 6))
    bord = np.clip(np.abs(s - np.round(s)) * 9, 0, 1)
    fail = tuile_dentelle(n, 8, .10, 6)
    r = np.random.default_rng(16)
    foy = [(-1.5, -40, 7.4, 3.0, 0.0)] + [(x, z, a, a * .38, p) for x, z, a, p in ((-17, -33, 4.6, .35), (14, -34, 5.0, .62), (-12, -50, 5.2, .15), (11, -49, 5.6, .80), (-22, -44, 3.6, .55), (22, -43, 3.8, .25), (1, -58, 4.6, .45), (-9, -27, 2.6, .7), (6, -26, 2.8, .1))]
    ch, ph = np.zeros((n, n)), np.zeros((n, n))
    for x, z, a, b, p in foy:
        g = np.exp(-(((X - x) / a) ** 2 + ((Z - z - .16 * (X - x)) / b) ** 2) ** 1.4 * 1.1)
        ph = np.where(g > ch, p, ph)
        ch = np.maximum(ch, g)
    ch = ch * (.35 + .9 * fbm(X / 1.3, Z / .7, 5, 11))
    I1 = texture("c1", (.45 * ton + .35 * fin + .2 * fbm(X, Z, 5, 3)).clip(0, 1), bord, fbm(X / .8, Z / .4, 5, 9))
    I2 = texture("c2", ch.clip(0, 1), ph, (1 - np.clip(fail / .05, 0, 1)) * (.25 + .75 * fbm(X / 6, Z / 6, 3, 31)))
    k = Mat("coupe")
    p = k.n("NewGeometry", sortie=0)
    q = k.n("SeparateXYZ", p, sortie=None).outputs
    uv = k.n("CombineXYZ", k.math("DIVIDE", k.math("ADD", q[0], 30), 60), k.math("DIVIDE", k.math("ADD", q[2], 70), 70), 0.0)
    a, b = k.tex(I1, uv), k.tex(I2, uv)
    c = k.rampe(a[0], (.12, (.050, .022, .016)), (.35, (.22, .075, .040)), (.55, (.46, .20, .085)), (.75, (.60, .36, .17)), (.92, (.30, .22, .19)))
    c = k.melange(k.math("MULTIPLY", k.math("SUBTRACT", 1.0, a[1]), .7), c, (.03, .015, .012))
    c = k.melange(k.plage(b[0], .05, .35), c, (.012, .012, .016))            # le minerai, noir
    tps, eau, forc = valeur(k), valeur(k), valeur(k, 1)
    # cycle : allumé 1/6 du temps, chaque foyer avec son retard
    cy = k.math("FRACT", k.math("ADD", tps, b[1]))
    al = k.math("MULTIPLY", k.plage(cy, 0, .035), k.plage(cy, .16, .24, 1, 0))
    fe = k.math("MULTIPLY", k.math("POWER", b[0], 1.3), k.math("ADD", .02, k.math("MULTIPLY", al, forc)))
    front = k.plage(k.math("ADD", q[2], k.math("MULTIPLY", eau, 62.0)), 0, 3)            # l'eau descend dans les failles
    fi = k.math("MULTIPLY", k.math("MULTIPLY", b[2], front), k.math("MULTIPLY", k.plage(q[2], -62, -45), .9))
    em = k.n("AddShader", k.n("Emission", k.rampe(b[0], (0, (.02, .15, 1.0)), (.6, (.04, .34, 1.0)), (1.0, (.55, .85, 1.0))), k.math("MULTIPLY", fe, 5.0)), k.n("Emission", (.05, .50, .85), k.math("MULTIPLY", fi, .9)))
    h = k.math("ADD", k.math("MULTIPLY", a[1], .5), k.math("ADD", a[2], k.math("MULTIPLY", a[0], .6)))
    k.fin(k.n("AddShader", k.principe(c, .85, normale=k.n("Bump", Strength=1.0, Distance=.55, Height=h, sortie=0)), em))
    gx, gz = np.meshgrid(np.linspace(-30, 30, 400), np.linspace(-70, 0, 460))
    gy = 1.1 * (fbm(gx / 3, gz / 1.6, 5, 4) - .5) + .5 * np.sin((gz + 4.5 * np.sin(gx / 13 + .6)) / 5.5 * 2 * np.pi) * .5
    sol = lambda x, y: 1.6 * (fbm(x / 9 + 3, y / 9 + 1, 5, 8) - .5) + 13 * SS(y, 22, 75) * fbm(x / 22 + 1, y / 22, 6, 5, crete=True)
    top = sol(gx[-1], np.zeros(400))
    gz = gz + top * LI(gz, -8, 0)
    maillage("coupe", np.stack([gx, gy * (1 - LI(gz, -2, 0) * .7), gz], -1).reshape(-1, 3), grille(400, 460), k.m)
    # la surface : roche nue, mares, volcans au loin (pas une plante sur la Terre)
    A = texture("sol", tuile_bruit(1024, 1.6, 2, 5), tuile_bruit(1024, 1.0, 14, 2))
    m = Mat("surface")
    a = m.tex(A, m.n("NewGeometry", sortie=0), .045)
    m.fin(m.principe(m.melange(a[0], (.11, .045, .030), (.40, .19, .10)), .9, normale=m.n("Bump", Strength=.8, Distance=.4, Height=a[1], sortie=0)), ((.16, .085, .075), 120., .95))
    x, y = np.meshgrid(np.linspace(-90, 90, 360), np.concatenate([np.linspace(0, 40, 140), np.linspace(40.6, 130, 130)]))
    x = np.where(y < 40, x / 3 + x * 2 / 3 * LI(y, 0, 40), x)
    zt = sol(x, y)
    o = maillage("surface", np.stack([x, y, zt], -1).reshape(-1, 3), grille(360, 270), m.m)
    ea = Mat("mare")
    ea.fin(ea.principe((.02, .07, .09), .06, normale=ea.n("Bump", Strength=.1, Distance=.1, Height=ea.bruit(ea.n("NewGeometry", sortie=0), .9, 3), sortie=0)), ((.16, .085, .075), 160., .95))
    maillage("mare", [(-90, .6, -.10), (90, .6, -.10), (90, 60, -.10), (-90, 60, -.10)], [(0, 1, 2, 3)], ea.m)
    soleil((.6, .8, -.42), 4.0, (1.0, .66, .42), .03)
    lampe((-26, -44, 4), 26000, (1.0, .72, .50), 5, "AREA", (0, 0, -30), 16)
    lampe((30, -36, -50), 15000, (.35, .55, 1.0), 5, "AREA", (0, 0, -40), 16)
    lum = [(lampe((x, -4, z), 0, (.15, .45, 1.0), 2.0), p, a) for x, z, a, b, p in foy[:7]]
    nv = 260
    vap = Points("vapeur", nv, bouffee("vapeur", (.80, .90, 1.0), .16, .0, .25))
    vi, vx, vw = r.integers(0, len(foy), nv), r.normal(0, 1, nv), r.random(nv)
    F = np.array(foy)

    def pose(tp, e, force=1.0, t=0.0):
        tps.default_value, eau.default_value, forc.default_value = float(tp), float(e), float(force)
        A_ = lambda c_: LI(c_, 0, .035) * (1 - SS(c_, .16, .24))
        for l, p, a in lum:
            l.data.energy = float(260 * a * force * A_((tp + p) % 1))
        # la vapeur s'échappe vers le haut juste après la chauffe
        cy = (tp + F[vi, 4]) % 1
        v = np.clip((cy - .12) / .35, 0, 1)
        al_ = np.sin(np.pi * v) * (force > .5)
        P = np.stack([F[vi, 0] + vx * F[vi, 2] * .5, -1.2 - 1.0 * vw, F[vi, 1] + 1 + v * (5 + 9 * vw)], 1)
        vap.pose(P, 1.2 + 2.2 * v, op=al_ * .8)
    return pose


def coupe(duree):
    """« Un vol ? Non. Il avait déjà brûlé, tout seul, sous la terre. » : on plonge de la surface au foyer."""
    S, c = sous_sol(), Camera(34)

    def image(t):
        S(MIX(-.10, .10, LI(t, 1.6, 3.2)) if t < 3.2 else .10, .0, 1.0 * SS(t, 2.2, 2.9), t)
        u = IOS(LI(t, .75, 2.9)) ** 1.05
        v = IOS(LI(t, 2.6, 4.8))
        z = MIX(4.5, -39, u)
        y = MIX(-26, -44, u) + 12 * v
        c.pose((MIX(-7, -1.5, u), y, z + MIX(3.0, 2.0, u)), (-1.5, MIX(14, 0, u), z + MIX(-1.2, .4, u)), MIX(30, 36, u), tremble=.12 + 1.0 * math.sin(math.pi * LI(t, .75, 2.9)), t=t)
        return {"foyer": (-1.5, -1, -40), "foyer_h": (-1.5, -1, -36.5)}
    return image


def cycle(duree):
    """30 minutes allumé, 2 h 30 éteint : le grand foyer, puis tous, de plus en plus vite."""
    S, c = sous_sol(), Camera(34)

    def tp(t):                                                                # 1 = un cycle de trois heures
        if t < 2.55:
            return -.02 + .22 * LI(t, 0, 1.15) + .80 * IOS(LI(t, 1.15, 2.5))
        a = t - 2.55
        return 1.0 + .55 * a + .42 * a ** 2.1

    def image(t):
        S(tp(t), 1.0, 1.0, t)
        u = IOS(LI(t, 2.2, 4.6))
        c.pose((MIX(2, 5, u), MIX(-30, -84, u) - 1.0 * t, MIX(-36, -25, u)), (-1.0, 0, MIX(-39.5, -31, u)), MIX(36, 42, u), tremble=.08, t=t)
        return {"foyer": (-1.5, -1, -40), "foyer_h": (-1.5, -1, -36.5)}
    return image


def roche_poreuse():
    """À l'intérieur du grès : des grains gros comme des immeubles, l'eau qui se faufile."""
    nuit((.010, .012, .020), (.002, .002, .004))
    B = ((.004, .006, .014), 9.0, 1.0)
    r = np.random.default_rng(7)
    g = np.array([(x + .5 * ((y + z) % 2), y * .866 + .29 * (z % 2), z * .816) for x in range(-6, 7) for y in range(0, 9) for z in range(-8, 9)], float) * 1.12
    g += r.normal(0, .07, g.shape) + (0, .2, 0)
    A = texture("grain", tuile_bruit(1024, 1.7, 2, 3), tuile_bruit(1024, 1.1, 9, 8))
    M, O = [], []
    ch = []
    for i, (c1, c2, em) in enumerate((((.34, .16, .06), (.78, .50, .24), 0), ((.40, .24, .13), (.85, .66, .42), 0), ((.010, .010, .013), (.06, .06, .075), 1))):
        m = Mat("grain%d" % i)
        p = m.n("TexCoord", sortie=3)
        a, b = m.tex(A, p, .5, boite=True), m.tex(A, p, 1.1, None, .4, .2, boite=True)
        h = m.math("ADD", a[0], b[0])
        v = valeur(m)
        ch.append((v, em))
        e = m.math("MULTIPLY", m.math("MULTIPLY", m.plage(a[0], .35, .75, .15, 1.0), v), 1.5 if em else .20)
        m.fin(m.principe(m.melange(m.math("MULTIPLY", h, .5), c1, c2), .38 if em else .45, normale=m.n("Bump", Strength=.7, Distance=.08, Height=m.math("ADD", h, m.math("MULTIPLY", a[1], .4)), sortie=0), Coat_Weight=.5, Coat_Roughness=.15,
                          emission=(1.0, .20, .02) if em else (1.0, .22, .04), force=e), B)
        M.append(m.m)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=.60)
        o = bpy.context.object
        co = np.array([q.co for q in o.data.vertices])
        co = co * (1 + .30 * bruit3(co, 2.2, 30 + i))[:, None]
        bouge(o, co)
        o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
        o.data.materials.append(m.m)
        o.location = (0, 0, -500)
        O.append(o)
    lot = np.where(r.random(len(g)) < .20, 2, r.integers(0, 2, len(g)))
    libre = np.linalg.norm(g[:, [0, 2]] * (1, .8), axis=1) + .25 * g[:, 1] > .8
    for i in range(3):
        q = (lot == i) & (libre | (g[:, 1] > 1.6))
        semis("grains%d" % i, O[i], g[q], r.uniform(.88, 1.06, q.sum()), r.uniform(0, 6.28, q.sum()))
    # l'eau : des milliers de gouttes brillantes dans les vides
    n = 60000
    P = np.stack([r.uniform(-4, 4, n), r.uniform(-.6, 6, n), r.uniform(-6.5, 6.5, n)], 1)
    T = cKDTree(g)
    for _ in range(4):
        d, j = T.query(P)
        P += (P - g[j]) / (d[:, None] + 1e-6) * np.maximum(0, .64 - d)[:, None]
    m = Mat("goutte")
    m.fin(m.n("MixShader", .55, m.n("Emission", m.melange(m.attr("va"), (.03, .38, .95), (.85, .92, 1.0)), m.math("MULTIPLY", m.attr("op"), 1.3)), m.n("BsdfGlossy", (.6, .85, 1.0), .08)), B)
    G = Points("eau", n, m.m)
    G.pc.attributes.new("va", "FLOAT", "POINT") if "va" not in G.pc.attributes else None
    w, f0 = r.random(n), r.uniform(0, 6.28, n)
    nb = 1500                                                                # le corps de l'eau : un voile bleu qui remplit les vides
    Bl = Points("nappe", nb, bouffee("nappe", (.02, .34, .95), .16, 1.55, .9))
    bp = P[:nb].copy()
    bs = r.uniform(.16, .34, nb)
    nv = 340
    V = Points("vapeur", nv, bouffee("vapeur", (.85, .90, 1.0), .16, 1.12, .9))
    vp, vw = np.stack([r.uniform(-2.6, 2.6, nv), r.uniform(-.6, 3, nv), r.uniform(-4, 3, nv)], 1), r.random(nv)
    lampe((-2.5, -3.5, 4), 260, (1.0, .82, .60), .5, "AREA", (0, 1, 0), 1.5)
    lampe((3, -2.5, -3), 170, (.30, .60, 1.0), .5, "AREA", (0, 1, 0), 1.5)
    br = [lampe(tuple(q), 0, (1.0, .30, .06), .2) for q in ((-.9, 1.4, -.9), (1.0, 1.7, .6), (.1, 2.6, 1.8), (-.4, 2.4, -2.4))]

    def pose(t, front, chaud, vapeur):
        """front : altitude du front d'eau ; chaud 0..1 ; vapeur 0..1 (l'eau s'en va)."""
        for v, em in ch:
            v.default_value = float(chaud)
        for l in br:
            l.data.energy = float(60 * chaud)
        ag = .02 + .10 * chaud
        q = P + ag * np.stack([np.sin(t * (6 + 9 * w) + f0), np.sin(t * (5 + 8 * w) + 2 * f0), np.cos(t * (7 + 7 * w) + f0)], 1)
        q[:, 2] -= .8 * ((t * (.5 + w)) % 1) * (1 - chaud) * .5
        mouil = SS(P[:, 2] + .7 * np.sin(P[:, 0] * 2.1) + .5 * w, front, front + .6)
        part = LI(vapeur * 1.5 - w * .5, 0, 1)                                # chaque goutte s'envole à son tour
        q[:, 2] += 7 * part ** 2
        G.pose(q, (.009 + .030 * w ** 5) * mouil * (1 + 1.3 * part) * (1 - SS(part, .5, 1)), op=(.35 + .65 * w), va=part)
        Bl.pose(bp + .05 * np.sin(t * 1.3 + bp[:, ::-1] * 3), bs, op=SS(bp[:, 2], front, front + .8) * (1 - SS(vapeur + .25 * np.sin(bp[:, 0] * 3), .1, .8)))
        a = (vw + t * (.55 + .4 * vw)) % 1
        V.pose(vp + np.array([0, 0, 1])[None] * (5 * a)[:, None], .30 + .9 * a, op=np.sin(np.pi * a) * math.sin(math.pi * min(1, max(0, vapeur))) ** .7 * .9)
    return pose


def eau(duree):
    """L'eau s'infiltre dans la roche."""
    S, c = roche_poreuse(), Camera(32)

    def image(t):
        S(t, MIX(4.2, -7, LI(t, -.1, 1.25)), 0, 0)
        u = LI(t, 0, duree)
        c.pose((.5 - .5 * u, -4.4 + .7 * u, 2.6 - 3.0 * IOS(u)), (0, 1.5, 1.0 - 1.9 * IOS(u)), 34, tremble=.15, t=t, roulis=.12 - .16 * u)
        return {"c": (0, 0, 0)}
    return image


def chauffe(duree):
    """Ça chauffe, l'eau s'évapore… et tout s'arrête (1,8 s)."""
    S, c = roche_poreuse(), Camera(32)

    def image(t):
        ch = SS(t, 0, .7) * (1 - SS(t, 1.75, 2.05)) * (1 + .12 * math.sin(t * 17))
        S(t + 3, -8, ch, LI(t, .55, 2.0))
        u = IOS(LI(t, 0, duree))
        c.pose((-.5 + .6 * u, -4.0 + .45 * u, -.2 + .5 * u), (0, 1.5, .1 + .2 * u), 34, tremble=.15 + 1.0 * ch, t=t, roulis=-.04 + .08 * u)
        return {"c": (0, 0, 0)}
    return image


def neutrons(duree):
    """Un neutron trop rapide ricoche sur l'eau, ralentit, touche un noyau (1,62 s) : réaction en chaîne."""
    nuit((.006, .012, .035), (.001, .002, .008))
    B = ((.002, .006, .020), 26.0, 1.0)
    r = np.random.default_rng(21)
    # noyaux : une grille désordonnée ; le premier au centre
    Q = np.array([(x * 2.3, y * 2.5, z * 2.3) for x in range(-3, 4) for y in range(0, 4) for z in range(-5, 6)], float) + r.normal(0, .42, (7 * 4 * 11, 3))
    Q[np.argmin(np.linalg.norm(Q, axis=1))] = 0
    Q = Q[np.argsort(np.linalg.norm(Q, axis=1))]
    # chaque noyau est touché par un neutron venu d'un noyau déjà cassé
    nn, T0 = len(Q), np.full(len(Q), 99.0)
    T0[0] = 1.62
    pere = np.zeros(nn, int)
    D = np.linalg.norm(Q[:, None] - Q[None], axis=2)
    libre, file = set(range(1, nn)), [0]
    while libre and file:
        file.sort(key=lambda j: T0[j])
        k = file.pop(0)
        for j in sorted(libre, key=lambda j: D[k, j] * r.uniform(.8, 1.3))[:3]:
            T0[j], pere[j] = T0[k] + .06 + D[k, j] / 11.0, k
            libre.discard(j)
            file.append(j)
    nb = 46
    i = np.arange(nb) + .5
    ph, th = np.arccos(1 - 2 * i / nb), np.pi * (1 + 5 ** .5) * i
    b = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) * .40 * (1 - .45 * (np.arange(nb) % 3 == 0))[:, None]
    type_ = (np.arange(nb) * 7 % 5) < 2
    mr = [uni("proton", (1.0, .16, .06), .25, brume=B, emission=.12, Coat_Weight=.7), uni("neutron", (.22, .34, .55), .25, brume=B, emission=.10, Coat_Weight=.7)]
    C = [Points("nuc%d" % k, nn * int((type_ == k).sum()), mr[1 - k]) for k in (0, 1)]
    axe = r.normal(0, 1, (nn, 3))
    axe /= np.linalg.norm(axe, axis=1)[:, None]
    cote = np.sign(np.einsum("ij,kj->ik", axe, b))[..., None]
    # eau : petites molécules en V
    ne = 1500
    E = np.stack([r.uniform(-9, 9, ne), r.uniform(-2.5, 9, ne), r.uniform(-13, 13, ne)], 1)
    ok = np.linalg.norm(E[:, None] - Q[None], axis=2).min(1) > .95
    E = E[ok]
    ne = len(E)
    eo, eh = Points("O", ne, uni("oxy", (.10, .42, .95), .12, brume=B, emission=.35, Coat_Weight=1.0)), Points("H", ne * 2, uni("hyd", (.80, .93, 1.0), .15, brume=B, emission=.35))
    a1, a2 = r.normal(0, 1, (ne, 3)), r.normal(0, 1, (ne, 3))
    a1 /= np.linalg.norm(a1, axis=1)[:, None]
    a2 -= a1 * (a1 * a2).sum(1)[:, None]
    a2 /= np.linalg.norm(a2, axis=1)[:, None]
    # le premier neutron : cinq rebonds, de plus en plus lents
    K = np.array([(-5.5, -3.0, 6.0), (1.7, -1.0, 2.9), (-1.6, -.4, 1.9), (1.35, -.9, 1.0), (-1.0, -.6, .55), (0, 0, 0)], float)
    KT = np.array([-.10, .22, .50, .84, 1.20, 1.62])
    heurt = [(K[j], KT[j]) for j in range(1, 5)]
    for q, _ in heurt:
        E[np.argmin(np.linalg.norm(E - q, axis=1))] = q + (0, .16, 0)
    premier = lambda t: np.stack([np.interp(t, KT, K[:, j]) for j in range(3)], -1)
    tr = 90
    mn = Mat("trainee")
    mn.fin(mn.n("Emission", mn.melange(mn.attr("op"), (.03, .30, 1.0), (.75, .95, 1.0)), mn.math("MULTIPLY", mn.attr("op"), 5.0)))
    T = Points("trainee", (nn + 2 * nn) * 26 + tr, mn.m)
    ej = r.normal(0, 1, (2 * nn, 3))
    ej /= np.linalg.norm(ej, axis=1)[:, None]
    me = Mat("eclat")
    me.fin(me.n("Emission", me.melange(me.attr("op"), (1.0, .20, .02), (1.0, .80, .40)), me.math("MULTIPLY", me.attr("op"), 6.0)))
    ec = Points("eclat", nn, me.m)
    ha = Points("lueur", nn, bouffee("lueur", (1.0, .30, .05), .16, 2.2, .8))
    lampe((-6, -7, 6), 900, (1.0, .86, .70), 1, "AREA", (0, 0, 0), 3)
    lampe((7, -4, -5), 700, (.30, .55, 1.0), 1, "AREA", (0, 0, 0), 3)
    lp = [lampe(tuple(Q[j]), 0, (1.0, .5, .2), .3) for j in range(7)]
    ln = lampe((0, 0, 0), 60, (.5, .8, 1.0), .1)
    c = Camera(40)

    def image(t):
        d = t - T0
        ec_ = np.maximum(0, d)
        s = (1.5 * (1 - np.exp(-ec_ * 3.2)) + .25 * ec_)[:, None, None]
        vib = .035 * np.sin(t * 23 + np.arange(nn)[:, None, None] * 1.7 + np.arange(nb)[None, :, None] * 2.1 + np.arange(3)) * (1 + 2.5 * np.exp(-np.abs(d) * 14))[:, None, None]
        A = Q[:, None] + b[None] * (1 + .10 * np.sin(t * 2 + np.arange(nn))[:, None, None] * 0) + vib + axe[:, None] * cote * s
        for k in (0, 1):
            C[k].pose(A[:, type_ == k].reshape(-1, 3), .155)
        o = t * .5 + np.arange(ne)
        ee = E + .06 * np.stack([np.sin(o * 2), np.sin(o * 1.7), np.cos(o * 1.3)], 1)
        for q, th_ in heurt:
            j = np.argmin(np.linalg.norm(E - q, axis=1))
            ee[j] += (0, .5 * (1 - math.exp(-max(0, t - th_) * 5)), -.4 * (1 - math.exp(-max(0, t - th_) * 5)))
        eo.pose(ee, .105)
        co, si = np.cos(o)[:, None], np.sin(o)[:, None]
        u1, u2 = a1 * co + a2 * si, a2 * co - a1 * si
        eh.pose(np.concatenate([ee + .12 * u1 + .06 * u2, ee - .06 * u1 + .12 * u2]), .062)
        # traînées
        j = np.arange(26) / 26
        L, R, O = [], [], []
        tt = t - np.arange(tr) * .0045
        L.append(premier(np.clip(tt, KT[0], KT[-1])))
        vis = (tt > KT[0]) & (t < 1.72)
        f = 1 - np.arange(tr) / tr
        R.append(np.where(vis, .010 + .055 * f ** 4, 0))
        O.append(f ** 1.5)
        q = (t - T0[pere])[:, None] - .13 * j[None]
        du = np.maximum(T0 - T0[pere], .05)[:, None]
        x = np.clip(q / du, 0, 1)
        L.append((Q[pere][:, None] * (1 - x)[..., None] + Q[:, None] * x[..., None]).reshape(-1, 3))
        ok = (q > 0) & (q / du < 1) & (np.arange(nn)[:, None] > 0)
        R.append(np.where(ok, .010 + .040 * (1 - j) ** 3, 0).ravel())
        O.append(np.broadcast_to(1 - j, ok.shape).ravel())
        p2 = np.repeat(np.arange(nn), 2)
        q = (t - T0[p2])[:, None] - .13 * j[None]
        L.append((Q[p2][:, None] + ej[:, None] * (np.maximum(q, 0) * 8)[..., None]).reshape(-1, 3))
        R.append(np.where((q > 0) & (q < 1.3), .008 + .030 * (1 - j) ** 3, 0).ravel())
        O.append(np.broadcast_to(.85 * (1 - j), q.shape).ravel())
        T.pose(np.concatenate(L), np.concatenate(R), op=np.concatenate(O))
        g = np.where(d > 0, np.exp(-ec_ * 5.0), 0)
        ec.pose(Q, .44 * g ** .6 * (d > 0), op=g)
        ha.pose(Q, (.7 + 2.4 * (1 - np.exp(-ec_ * 4))) * (d > 0), op=np.exp(-ec_ * 3.4) * (d > 0))
        for l, k in zip(lp, range(7)):
            l.data.energy = float(1500 * g[k])
        pn = premier(min(t, KT[-1]))
        ln.location, ln.data.energy = pn, 70. if t < 1.62 else 0.
        u = IOS(LI(t, 1.75, duree))
        su = pn * .45 * (1 - LI(t, 1.0, 1.62))
        a = -1.55 + .10 * t
        Dc = MIX(MIX(7.6, 5.2, IOS(LI(t, 0, 1.6))), 17.5, u)
        c.pose((Dc * math.cos(a), Dc * math.sin(a), .5 + 1.5 * u), su + np.array([0, 1.0 * u, 0]), 42, tremble=.12 + 2.2 * math.exp(-max(0, t - 1.62) * 5) * (t > 1.62) + .5 * u, t=t)
        return {"neutron": pn.tolist(), "noyau": (0, 0, 0), "n": (0, 0, int((d > 0).sum()))}
    return image


def boucle(duree):
    f = accroche(6.9)
    return lambda t: f(t - duree)


SCENES = {f.__name__: f for f in (accroche, usine, coupe, eau, neutrons, chauffe, cycle, boucle)}
