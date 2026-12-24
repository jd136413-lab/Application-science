"""Boîte à outils des vidéos « virales » (Blender 5.3 en module Python, moteur Cycles sur processeur).

Principe : chaque scène est une fonction prepare() qui construit le décor et rend une fonction image(t).
image(t) place TOUT pour l'instant t (en secondes de vidéo) sans dépendre de l'image d'avant : on peut donc
répartir les images sur plusieurs serveurs. Aucun fichier 3D externe, aucun droit d'auteur.
"""
import math
import bpy
import numpy as np
from mathutils import Vector

IPS = 30
LI = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
IOS = lambda x: x * x * (3 - 2 * x)
MIX = lambda a, b, t: a + (b - a) * t
SS = lambda v, a, b: IOS(LI(v, a, b))
OUT = lambda x: 1 - (1 - x) ** 3
BACK = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


# ------------------------------------------------------------------ scène
def scene(ech=24, res=100, look="AgX - Medium High Contrast", expo=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"
    c.samples = ech
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.03
    c.use_denoising = True
    c.caustics_reflective = c.caustics_refractive = False
    c.denoising_quality = "FAST" if res < 90 else "HIGH"
    c.use_light_tree = False                         # peu de lampes : trois fois plus rapide sans
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 3, 1, 2
    c.transmission_bounces, c.transparent_max_bounces, c.volume_bounces = 4, 96, 0
    c.sample_clamp_indirect = 6
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, res
    s.render.fps = IPS
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = look
    s.view_settings.exposure = expo
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 96
    return s


def lier(o):
    bpy.context.scene.collection.objects.link(o)
    return o


class Camera:
    def __init__(self, focale=30, loin=60000, pres=0.05):
        d = bpy.data.cameras.new("cam")
        d.clip_end, d.clip_start, d.lens = loin, pres, focale
        d.sensor_fit = "VERTICAL"
        d.sensor_height = 36
        self.d, self.o = d, lier(bpy.data.objects.new("cam", d))
        bpy.context.scene.camera = self.o

    def pose(self, p, cible, focale=None, roulis=0.0, tremble=0.0, t=0.0, flou=None, ouv=2.8):
        p, cible = np.array(p, float), np.array(cible, float)
        if tremble:                                  # secousse lisse, identique d'un serveur à l'autre
            f = lambda k: sum(math.sin(t * w * 6.283 + k * 1.7 + w) for w in (3.1, 5.3, 8.7)) / 2
            dd = np.linalg.norm(cible - p) * 0.012 * tremble
            cible = cible + dd * np.array([f(1), f(2), f(3)])
            roulis += 0.012 * tremble * f(4)
        q = Vector(cible - p).to_track_quat("-Z", "Y")
        self.o.rotation_mode = "QUATERNION"
        from mathutils import Quaternion
        self.o.rotation_quaternion = q @ Quaternion((0, 0, 1), roulis)
        self.o.location = p
        if focale:
            self.d.lens = focale
        if flou is not None:
            self.d.dof.use_dof = True
            self.d.dof.focus_distance = flou
            self.d.dof.aperture_fstop = ouv


# ------------------------------------------------------------------ maillages animés
def maillage(nom, co, faces, mat=None, lisse=True, attrs=(), vects=()):
    me = bpy.data.meshes.new(nom)
    co = np.asarray(co, np.float32)
    faces = np.asarray(faces, np.int32)
    n, k = faces.shape
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", co.ravel())
    me.loops.add(n * k)
    me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, n * k, k, dtype=np.int32))
    me.update(calc_edges=True)
    if lisse:
        me.polygons.foreach_set("use_smooth", np.ones(n, bool))
    for a in attrs:
        me.attributes.new(a, "FLOAT", "POINT")
    for a in vects:
        me.attributes.new(a, "FLOAT_VECTOR", "POINT")
    o = lier(bpy.data.objects.new(nom, me))
    if mat:
        me.materials.append(mat)
    return o


def bouge(o, co=None, **attrs):
    me = o.data
    if co is not None:
        me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    for a, v in attrs.items():
        at = me.attributes[a]
        at.data.foreach_set("vector" if at.data_type == "FLOAT_VECTOR" else "value", np.asarray(v, np.float32).ravel())
    me.update()


def grille(nx, ny):
    """Indices des faces d'une grille [ny][nx]."""
    i = np.arange(nx - 1)[None] + nx * np.arange(ny - 1)[:, None]
    i = i.ravel()
    return np.stack([i, i + 1, i + nx + 1, i + nx], 1)


class Points:
    """Nuage de billes (embruns, poussière, neutrons…) : Cycles les dessine directement, très léger."""

    def __init__(self, nom, n, mat):
        self.pc = bpy.data.pointclouds.new(nom)
        self.pc.resize(n)
        self.o = lier(bpy.data.objects.new(nom, self.pc))
        self.pc.materials.append(mat)
        self.n = n
        self.pc.attributes.new("radius", "FLOAT", "POINT") if "radius" not in self.pc.attributes else None

    def pose(self, p, r, **attrs):
        self.pc.attributes["position"].data.foreach_set("vector", np.asarray(p, np.float32).ravel())
        r = np.broadcast_to(np.asarray(r, np.float32), (self.n,)).copy()
        attrs = {a: np.broadcast_to(np.asarray(v, np.float32), (self.n,)).copy() for a, v in attrs.items()}
        if "op" in attrs:                            # une bouffée invisible ne doit rien coûter
            r[np.asarray(attrs["op"]) < 0.01] = 0
        self.pc.attributes["radius"].data.foreach_set("value", r)
        for a, v in attrs.items():
            if a not in self.pc.attributes:
                self.pc.attributes.new(a, "FLOAT", "POINT")
            self.pc.attributes[a].data.foreach_set("value", np.asarray(v, np.float32).ravel())
        self.pc.update_tag()


# ------------------------------------------------------------------ matériaux
class Mat:
    """Petit langage pour écrire les nœuds : m = Mat('eau'); m.n('Noise', Scale=3) …"""

    def __init__(self, nom, monde=False):
        if monde:
            self.m = bpy.data.worlds.new(nom)
            bpy.context.scene.world = self.m
        else:
            self.m = bpy.data.materials.new(nom)
            self.m.cycles.emission_sampling = "NONE"     # une matière qui brille n'est pas comptée comme une lampe (très lent)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.sortie = self.t.nodes.new("ShaderNodeOutputWorld" if monde else "ShaderNodeOutputMaterial")

    def n(self, type_, *entrees, sortie=0, props=None, **noms):
        k = self.t.nodes.new("ShaderNode" + type_)
        for a, v in (props or {}).items():
            setattr(k, a, v)
        for i, v in enumerate(entrees):
            self.met(k.inputs[i], v)
        for a, v in noms.items():
            self.met(k.inputs[a.replace("_", " ")], v)
        return k.outputs[sortie] if sortie is not None else k

    def met(self, prise, v):
        if v is None:
            return
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, prise)
        elif isinstance(v, (tuple, list)) and prise.type == "RGBA" and len(v) == 3:
            prise.default_value = (*v, 1)
        else:
            prise.default_value = v

    def math(self, op, a, b=0.0, c=None, borne=False):
        k = self.t.nodes.new("ShaderNodeMath")
        k.operation, k.use_clamp = op, borne
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self.met(k.inputs[i], v)
        return k.outputs[0]

    def attr(self, nom, vect=False):
        k = self.t.nodes.new("ShaderNodeAttribute")
        k.attribute_name = nom
        return k.outputs["Vector" if vect else "Fac"]

    def plage(self, v, a, b, c=0.0, d=1.0, lisse=True):
        k = self.t.nodes.new("ShaderNodeMapRange")
        k.interpolation_type = "SMOOTHSTEP" if lisse else "LINEAR"
        for i, x in enumerate((v, a, b, c, d)):
            self.met(k.inputs[i], x)
        return k.outputs[0]

    def melange(self, f, a, b, mode="MIX"):
        k = self.t.nodes.new("ShaderNodeMix")
        k.data_type, k.blend_type = "RGBA", mode
        self.met(k.inputs[0], f)
        self.met(k.inputs[6], a)
        self.met(k.inputs[7], b)
        return k.outputs[2]

    def rampe(self, f, *stops):
        k = self.t.nodes.new("ShaderNodeValToRGB")
        e = k.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for x, (p, c) in zip(e, stops):
            x.position, x.color = p, (*c, 1)
        self.met(k.inputs[0], f)
        return k.outputs[0]

    def tex(self, im, v, sx=1.0, sy=None, dx=0.0, dy=0.0, cubique=False, boite=False):
        """Lit une texture ; renvoie (rouge, vert, bleu)."""
        k = self.t.nodes.new("ShaderNodeTexImage")
        k.image, k.interpolation, k.extension = im, "Cubic" if cubique else "Linear", "REPEAT"
        if boite:                                    # posée sur les six faces d'une boîte : pas d'étirement sur un volume
            k.projection, k.projection_blend = "BOX", .35
        self.met(k.inputs[0], self.n("Mapping", v, Scale=(sx, sx if sy is None else sy, sx if boite else 1.0), Location=(dx, dy, 0.0)))
        return self.n("SeparateColor", k.outputs[0], sortie=None).outputs

    def bruit(self, v, ech, detail=4, rug=0.55, dist=0.0, sortie=0):
        return self.n("TexNoise", Vector=v, Scale=ech, Detail=detail, Roughness=rug, Distortion=dist, sortie=sortie)

    def principe(self, couleur, rug=0.5, metal=0.0, emission=None, force=0.0, normale=None, spec=0.5, **k):
        n = {"Base_Color": couleur, "Roughness": rug, "Metallic": metal, "Specular_IOR_Level": spec}
        if emission is not None:
            n.update(Emission_Color=emission, Emission_Strength=force)
        if normale is not None:
            n["Normal"] = normale
        n.update(k)
        return self.n("BsdfPrincipled", **n)

    def fin(self, shader, brume=None):
        """brume = (couleur, distance, plafond) : l'air devient plus épais avec la distance."""
        if brume:
            coul, dist, plaf = brume
            d = self.n("CameraData", sortie=2)
            f = self.math("SUBTRACT", 1.0, self.math("EXPONENT", self.math("DIVIDE", d, -dist)))
            f = self.math("MULTIPLY", f, plaf)
            vu = self.n("LightPath", sortie=0)
            shader = self.n("MixShader", self.math("MULTIPLY", f, vu), shader, self.n("Emission", coul, 1.0))
        self.t.links.new(shader, self.sortie.inputs[0])
        return self.m


def uni(nom, couleur, rug=0.5, metal=0.0, emission=0.0, brume=None, eclaire=False, **k):
    m = Mat(nom)
    if emission and eclaire:
        m.m.cycles.emission_sampling = "AUTO"
    return m.fin(m.principe(couleur, rug, metal, couleur if emission else None, emission, **k), brume)


def bouffee(nom, couleur, dens=0.12, em=0.0, ech=1.5):
    """Boule vaporeuse (brume, poussière) : opaque au centre, invisible au bord."""
    m = Mat(nom)
    f = m.n("LayerWeight", 0.5, sortie=1)
    a = m.math("POWER", m.math("SUBTRACT", 1.0, f), 2.2)
    b = m.plage(m.bruit(m.n("NewGeometry", sortie=0), ech, 2), 0.25, 0.75, 0.35, 1.0)
    a = m.math("MULTIPLY", m.math("MULTIPLY", a, b), m.math("MULTIPLY", dens, m.attr("op")), borne=True)
    s = m.n("BsdfDiffuse", couleur) if em < 1 else m.n("Emission", couleur, em - 1)
    if 0 < em < 1:
        s = m.n("AddShader", s, m.n("Emission", couleur, em))
    return m.fin(m.n("MixShader", a, m.n("BsdfTransparent"), s))


def soleil(direction, force, couleur=(1, 1, 1), angle=0.03):
    d = bpy.data.lights.new("soleil", "SUN")
    d.energy, d.color, d.angle = force, couleur, angle
    o = lier(bpy.data.objects.new("soleil", d))
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector(direction).to_track_quat("-Z", "Y")
    return o


def lampe(p, force, couleur=(1, 1, 1), rayon=0.2, type_="POINT", cible=None, taille=1.0):
    d = bpy.data.lights.new("lampe", type_)
    d.energy, d.color = force, couleur
    if type_ == "AREA":
        d.shape, d.size = "DISK", taille
    else:
        d.shadow_soft_size = rayon
    o = lier(bpy.data.objects.new("lampe", d))
    o.location = p
    if cible is not None:
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = (Vector(cible) - Vector(p)).to_track_quat("-Z", "Y")
    return o


# ------------------------------------------------------------------ bruits numpy (terrains, vagues)
def _h(i, j, g):
    x = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + g * 1442695041) & 0xFFFFFFFF
    x = ((x ^ (x >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((x ^ (x >> 16)) & 0xFFFF) / 65535.0


def bruit2(x, y, g=0):
    i, j = np.floor(x), np.floor(y)
    u, v = x - i, y - j
    u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)
    i, j = i.astype(np.int64), j.astype(np.int64)
    a, b, c, d = _h(i, j, g), _h(i + 1, j, g), _h(i, j + 1, g), _h(i + 1, j + 1, g)
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v


def fbm(x, y, oct=6, g=0, lac=2.03, gain=0.5, crete=False):
    s, a, n = 0.0, 1.0, 0.0
    for k in range(oct):
        b = bruit2(x + 17.3 * k, y - 9.1 * k, g + k)
        if crete:
            b = (1 - np.abs(2 * b - 1)) ** 2
        s, n, a = s + a * b, n + a, a * gain
        x, y = x * lac * 0.8 - y * lac * 0.6, x * lac * 0.6 + y * lac * 0.8
    return s / n


class Houle:
    """Mer du vent : somme de sinusoïdes (relation des vagues en eau profonde)."""

    def __init__(self, n=46, lmin=1.2, lmax=70, pente=0.055, dir=(0.3, -1), etal=1.0, g=1):
        r = np.random.default_rng(g)
        L = np.exp(r.uniform(np.log(lmin), np.log(lmax), n))
        a0 = math.atan2(dir[1], dir[0]) + r.normal(0, etal, n)
        k = 2 * np.pi / L
        self.kx, self.ky, self.w, self.ph = k * np.cos(a0), k * np.sin(a0), np.sqrt(9.81 * k), r.uniform(0, 6.28, n)
        self.a = pente * L / 2 / np.pi * 0.62 * (L / lmax) ** 0.12

    def z(self, x, y, t, mini=0.0):
        s = np.zeros(np.broadcast(x, y).shape, np.float32)
        for kx, ky, w, p, a in zip(self.kx, self.ky, self.w, self.ph, self.a):
            if 2 * np.pi / math.hypot(kx, ky) < mini:
                continue
            q = np.sin(kx * x + ky * y - w * t + p)
            s += a * (q + 0.35 * q * np.abs(q))         # crêtes un peu plus pointues que les creux
        return s


# ------------------------------------------------------------------ textures fabriquées une fois, qui se répètent sans raccord
def tuile_bruit(n=1024, pente=1.8, kmin=2, g=0, aniso=1.0):
    """Bruit continu de bord à bord (spectre en 1/k^pente), ramené à 0..1 avec une répartition régulière."""
    r = np.random.default_rng(g)
    kx, ky = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)
    k = np.hypot(kx, ky * aniso)
    f = np.fft.fft2(r.standard_normal((n, n))) * np.where(k < kmin, 0, 1 / np.maximum(k, 1) ** pente)
    z = np.real(np.fft.ifft2(f))
    z = (z - z.mean()) / z.std()
    from scipy.special import ndtr
    return ndtr(z).astype(np.float32)


def tuile_dentelle(n=1024, cases=26, trouble=0.03, g=0):
    """Mousse en dentelle : distance aux bords d'un pavage de Voronoï, déformé, continu de bord à bord."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(g)
    p = r.random((cases * cases, 2))
    a = np.arange(n) / n
    X, Y = np.meshgrid(a, a)
    X = (X + trouble * 2 * (tuile_bruit(n, 1.9, 3, g + 1) - .5)) % 1
    Y = (Y + trouble * 2 * (tuile_bruit(n, 1.9, 3, g + 2) - .5)) % 1
    d, _ = cKDTree(p, boxsize=1).query(np.stack([X.ravel(), Y.ravel()], 1), 2)
    return np.clip(((d[:, 1] - d[:, 0]) * cases).reshape(n, n), 0, 1).astype(np.float32)


def image(nom, *couches):
    """1 à 3 couches 0..1 → une image pour Mat.tex (rouge, vert, bleu)."""
    n = couches[0].shape[0]
    a = np.ones((n, n, 4), np.float32)
    for i in range(3):
        a[..., i] = couches[min(i, len(couches) - 1)]
    im = bpy.data.images.new(nom, n, n, float_buffer=True, is_data=True)
    im.pixels.foreach_set(a.ravel())
    im.update()
    im.pack()
    return im


# ------------------------------------------------------------------ formes utiles
def tube(points, r, mat, nom="tube", cotes=8):
    """Tuyau le long d'une ligne brisée (r : un rayon ou un rayon par point)."""
    P = np.asarray(points, float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    ref = np.array([0, 0, 1.0]) if abs(T[0, 2]) < 0.9 else np.array([1.0, 0, 0])
    U = np.cross(T, ref)
    U /= np.linalg.norm(U, axis=1)[:, None] + 1e-9
    V = np.cross(T, U)
    a = np.linspace(0, 2 * np.pi, cotes, endpoint=False)
    R = np.broadcast_to(np.asarray(r, float), (n,))
    co = P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * V[:, None])
    f = []
    for i in range(n - 1):
        for j in range(cotes):
            k = (j + 1) % cotes
            f.append((i * cotes + j, i * cotes + k, (i + 1) * cotes + k, (i + 1) * cotes + j))
    return maillage(nom, co.reshape(-1, 3), f, mat)


def fuseau(points, rx, rz, mat, nom="fuseau", cotes=24, n=40, haut=(0, 0, 1), bosse=None, ouvert=False):
    """Volume organique : section ovale (rx de côté, rz vers le haut) le long d'une courbe lissée, bouts fermés.
    Attribut « u » : 0 au début, 1 au bout ; « v » : angle autour (0..1)."""
    from scipy.interpolate import CubicSpline, PchipInterpolator
    P = np.asarray(points, float)
    k = np.linspace(0, 1, len(P))
    t = np.linspace(0, 1, n)
    C = CubicSpline(k, P)(t) if len(P) > 2 else P[0] + t[:, None] * (P[1] - P[0])
    f = lambda r: np.maximum(PchipInterpolator(np.linspace(0, 1, len(np.atleast_1d(r))), r)(t) if np.size(r) > 1 else np.full(n, float(r)), 1e-4)
    RX, RZ = f(rx), f(rz)
    # bouts arrondis : trois anneaux de plus de chaque côté, qui se referment
    e0, e1 = C[0] - C[1], C[-1] - C[-2]
    e0, e1 = e0 / np.linalg.norm(e0), e1 / np.linalg.norm(e1)
    q = np.array([.45, .8, .99])
    r0, r1, c = min(RX[0], RZ[0]), min(RX[-1], RZ[-1]) * (-.6 if ouvert else 1), np.sqrt(1 - q ** 2)      # ouvert : creux au bout
    C = np.concatenate([(C[0] + e0 * (q * r0)[:, None])[::-1], C, C[-1] + e1 * (q * r1 * (3 if ouvert else 1))[:, None]])
    RX, RZ = (np.concatenate([(R[0] * c)[::-1], R, R[-1] * c]) for R in (RX, RZ))
    t = np.concatenate([[0, 0, 0], t, [1, 1, 1]])
    n += 6
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    U = np.cross(T, np.asarray(haut, float))
    U /= np.linalg.norm(U, axis=1)[:, None]
    V = np.cross(U, T)
    a = np.linspace(0, 2 * np.pi, cotes, endpoint=False)
    b = 1 if bosse is None else bosse(t[:, None], a[None])[..., None]
    co = C[:, None] + b * (RX[:, None, None] * np.cos(a)[None, :, None] * U[:, None] + RZ[:, None, None] * np.sin(a)[None, :, None] * V[:, None])
    co = np.concatenate([co.reshape(-1, 3), C[:1], C[-1:]])
    fa = [(i * cotes + j, i * cotes + (j + 1) % cotes, (i + 1) * cotes + (j + 1) % cotes, (i + 1) * cotes + j) for i in range(n - 1) for j in range(cotes)]
    z = n * cotes
    fa += [(z, (j + 1) % cotes, j, z) for j in range(cotes)] + [(z + 1, (n - 1) * cotes + j, (n - 1) * cotes + (j + 1) % cotes, z + 1) for j in range(cotes)]
    # les triangles des bouts : on passe par des quadrilatères aplatis d'un sommet
    q = [x for x in fa if len(set(x)) == 4]
    o = maillage(nom, co, q, mat, attrs=("u", "v"))
    bouge(o, u=np.concatenate([np.repeat(t, cotes), [0, 1]]), v=np.concatenate([np.tile(a / 2 / np.pi, n), [0, 0]]))
    return o


def boite(c, d, mat, nom="boite", biseau=0.0):
    x, y, z = np.array(d) / 2
    co = np.array([(a * x, b * y, e * z) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)])
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = maillage(nom, co, f, mat, lisse=False)
    o.location = c
    if biseau:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = biseau, 3
    return o


def sphere(p, r, mat, nom="sphere", s=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=s, ring_count=s // 2, radius=r, location=p)
    o = bpy.context.object
    o.name = nom
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    o.data.materials.append(mat)
    return o


def semis(nom, modele, P, ech, rot=None):
    """Sème un modèle (objet) sur des points, avec taille et rotation propres (nœuds géométriques)."""
    me = bpy.data.meshes.new(nom)
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel())
    for a, v in (("ech", ech), ("rot", rot if rot is not None else np.zeros(len(P)))):
        at = me.attributes.new(a, "FLOAT", "POINT")
        at.data.foreach_set("value", np.broadcast_to(np.asarray(v, np.float32), (len(P),)).copy())
    pen = me.attributes.new("penche", "FLOAT_VECTOR", "POINT")
    o = lier(bpy.data.objects.new(nom, me))
    g = bpy.data.node_groups.new(nom, "GeometryNodeTree")
    g.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = g.nodes.new
    e, s = N("NodeGroupInput"), N("NodeGroupOutput")
    inst, ob = N("GeometryNodeInstanceOnPoints"), N("GeometryNodeObjectInfo")
    ob.inputs["Object"].default_value = modele
    ob.inputs["As Instance"].default_value = True
    ae, ar = N("GeometryNodeInputNamedAttribute"), N("GeometryNodeInputNamedAttribute")
    ae.data_type = "FLOAT"
    ae.inputs[0].default_value = "ech"
    ar.data_type = "FLOAT_VECTOR"
    ar.inputs[0].default_value = "penche"
    g.links.new(e.outputs[0], inst.inputs["Points"])
    g.links.new(ob.outputs["Geometry"], inst.inputs["Instance"])
    g.links.new(ar.outputs[0], inst.inputs["Rotation"])
    g.links.new(ae.outputs[0], inst.inputs["Scale"])
    g.links.new(inst.outputs[0], s.inputs[0])
    v = np.zeros((len(P), 3), np.float32)
    if rot is not None:
        v[:, 2] = rot
    pen.data.foreach_set("vector", v.ravel())
    o.modifiers.new("semis", "NODES").node_group = g
    return o


def ecran(p):
    """Position à l'image (pixels 1080 × 1920) d'un point du décor, et s'il est devant la caméra."""
    from bpy_extras.object_utils import world_to_camera_view
    s = bpy.context.scene
    bpy.context.view_layer.update()
    v = world_to_camera_view(s, s.camera, Vector(p))
    return [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), v.z > 0]
