"""Bibliothèque commune des vidéos 3D NovaSTEM (Blender 5.3 en module Python « bpy »).

Tout est construit en code : aucun fichier 3D externe. Format vertical 720 × 1280, 30 images/s,
moteur Cycles sur processeur (les serveurs GitHub n'ont pas de carte graphique).
"""
import math
import random

import bpy  # noqa: E402  (bpy avant addon_utils)
import addon_utils  # noqa: E402
from mathutils import Vector

addon_utils.enable("cycles", default_set=True)

LARGEUR, HAUTEUR, IPS = 720, 1280, 30
CALAGE, PLAN, LANGUE = None, None, "en"      # remplis par rendu.py (17/12)


def debut_plan(pid=None):
    """Début du plan (secondes depuis le début de la vidéo) et sa durée, d'après le calage."""
    pid = pid or PLAN
    if not CALAGE:
        return 0.0, 4.0
    p = next(q for q in CALAGE["plans"] if q["id"] == pid)
    return p["debut_image"] / CALAGE["ips"], p["images"] / CALAGE["ips"]


# ----------------------------------------------------------------------------- scène et rendu
def nouvelle_scene(apercu=False, echantillons=48, resolution=75):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 12 if apercu else echantillons
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.use_persistent_data = True          # garde la scène en mémoire d'une image à l'autre
    sc.cycles.max_bounces = 6
    sc.cycles.transmission_bounces = 6
    sc.cycles.volume_bounces = 1
    sc.render.resolution_x, sc.render.resolution_y = LARGEUR, HAUTEUR
    sc.render.resolution_percentage = 50 if apercu else resolution    # 75 : 540 × 960 (brouillon) ; 150 : 1080 × 1920
    sc.render.fps = IPS
    sc.render.use_motion_blur = True               # flou de mouvement : animation plus fluide
    sc.render.motion_blur_shutter = 0.4
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.film_transparent = False
    return sc


def monde(couleur=(0.02, 0.025, 0.03), force=1.0):
    w = bpy.data.worlds.new("Monde")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*couleur, 1)
    bg.inputs["Strength"].default_value = force
    return w


def camera(position, cible, focale=50, flou=None, ouverture=2.8):
    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = focale
    cam_d.clip_start = 0.001
    cam_d.clip_end = 200
    cam = bpy.data.objects.new("Cam", cam_d)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.location = position
    vise = bpy.data.objects.new("Vise", None)
    bpy.context.scene.collection.objects.link(vise)
    vise.location = cible
    c = cam.constraints.new("TRACK_TO")
    c.target = vise
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    if flou is not None:
        cam_d.dof.use_dof = True
        cam_d.dof.focus_object = flou if isinstance(flou, bpy.types.Object) else vise
        cam_d.dof.aperture_fstop = ouverture
    return cam, vise


def lumiere(nom, type_, position, force, couleur=(1, 1, 1), taille=1.0, cible=None):
    d = bpy.data.lights.new(nom, type_)
    d.energy = force
    d.color = couleur
    if type_ == "AREA":
        d.size = taille
    elif type_ in ("POINT", "SPOT"):
        d.shadow_soft_size = taille
    o = bpy.data.objects.new(nom, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = position
    if cible is not None:
        c = o.constraints.new("TRACK_TO")
        c.target = cible
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
    return o


def cle(obj, chemin, valeur, image, interpolation="BEZIER"):
    """Pose une clé d'animation (valeur à une image donnée)."""
    cible = obj
    attr = chemin
    if "." in chemin:
        *pre, attr = chemin.split(".")
        for p in pre:
            cible = getattr(cible, p)
    setattr(cible, attr, valeur)
    obj.keyframe_insert(data_path=chemin, frame=image)
    if obj.animation_data and obj.animation_data.action:
        for fc in _courbes(obj):
            for k in fc.keyframe_points:
                if int(k.co[0]) == image:
                    k.interpolation = interpolation


def _courbes(idbloc):
    """Courbes d'animation d'un bloc (API à couches de Blender 5)."""
    ad = idbloc.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    res = []
    for couche in getattr(act, "layers", []):
        for bande in couche.strips:
            for cb in getattr(bande, "channelbags", []):
                res += list(cb.fcurves)
    return res


def lisser_tout(interpolation="BEZIER", style="AUTO_CLAMPED"):
    for o in list(bpy.data.objects) + list(bpy.data.metaballs) + list(bpy.data.materials) + list(bpy.data.cameras):
        for fc in _courbes(o):
            for k in fc.keyframe_points:
                k.interpolation = interpolation
                k.handle_left_type = k.handle_right_type = style


# ----------------------------------------------------------------------------- matériaux
def _noeuds(m):
    m.use_nodes = True
    return m.node_tree.nodes, m.node_tree.links


def mat_peau_tardigrade(nom="PeauTardi", teinte=(0.86, 0.70, 0.52), verre=0.0):
    """Peau translucide (diffusion sous la surface), plis, et un mélange vers le verre (0 → 1)."""
    m = bpy.data.materials.new(nom)
    n, l = _noeuds(m)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*teinte, 1)
    b.inputs["Subsurface Weight"].default_value = 0.6
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.55, 0.3)
    b.inputs["Subsurface Scale"].default_value = 0.08
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Sheen Weight"].default_value = 0.3
    b.inputs["Coat Weight"].default_value = 0.15
    # plis et rides
    tc = n.new("ShaderNodeTexCoord")
    bruit = n.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = 28
    bruit.inputs["Detail"].default_value = 6
    vor = n.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 60
    mix = n.new("ShaderNodeMath")
    mix.operation = "ADD"
    l.new(tc.outputs["Object"], bruit.inputs["Vector"])
    l.new(tc.outputs["Object"], vor.inputs["Vector"])
    l.new(bruit.outputs["Fac"], mix.inputs[0])
    l.new(vor.outputs["Distance"], mix.inputs[1])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.name = "Rides"
    l.new(mix.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    # variation de teinte (taches de pigment)
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (teinte[0] * 0.8, teinte[1] * 0.7, teinte[2] * 0.6, 1)
    ramp.color_ramp.elements[1].color = (min(1, teinte[0] * 1.08), min(1, teinte[1] * 1.05), teinte[2], 1)
    l.new(bruit.outputs["Fac"], ramp.inputs["Fac"])
    # mélange vers le verre
    verre_b = n.new("ShaderNodeBsdfPrincipled")
    verre_b.inputs["Base Color"].default_value = (0.85, 0.95, 1.0, 1)
    verre_b.inputs["Transmission Weight"].default_value = 1.0
    verre_b.inputs["Roughness"].default_value = 0.03
    verre_b.inputs["IOR"].default_value = 1.5
    verre_b.inputs["Transmission Dispersion Scale"].default_value = 0.4
    melange = n.new("ShaderNodeMixShader")
    melange.name = "Verre"
    melange.inputs["Fac"].default_value = verre
    sortie = n["Material Output"]
    l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    l.new(b.outputs["BSDF"], melange.inputs[1])
    l.new(verre_b.outputs["BSDF"], melange.inputs[2])
    l.new(melange.outputs["Shader"], sortie.inputs["Surface"])
    return m


def mat_simple(nom, couleur, rugosite=0.5, emission=0.0, transmission=0.0, sss=0.0, metal=0.0):
    m = bpy.data.materials.new(nom)
    n, _ = _noeuds(m)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*couleur, 1)
    b.inputs["Roughness"].default_value = rugosite
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["Subsurface Weight"].default_value = sss
    if emission:
        b.inputs["Emission Color"].default_value = (*couleur, 1)
        b.inputs["Emission Strength"].default_value = emission
    return m


def mat_eau(nom="Eau"):
    m = bpy.data.materials.new(nom)
    n, _ = _noeuds(m)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.9, 0.97, 1.0, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.33
    return m


def mat_mousse(nom, couleur, sec=0.0):
    """Feuille de mousse : verte translucide, mélangée vers un brun sec (0 → 1)."""
    m = bpy.data.materials.new(nom)
    n, l = _noeuds(m)
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Subsurface Radius"].default_value = (0.4, 1.0, 0.3)
    b.inputs["Subsurface Scale"].default_value = 0.02
    b.inputs["Sheen Weight"].default_value = 0.2
    info = n.new("ShaderNodeObjectInfo")
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (couleur[0] * 0.55, couleur[1] * 0.6, couleur[2] * 0.45, 1)
    ramp.color_ramp.elements[1].color = (*couleur, 1)
    l.new(info.outputs["Random"], ramp.inputs["Fac"])
    brun = n.new("ShaderNodeRGB")
    brun.outputs[0].default_value = (0.32, 0.22, 0.11, 1)
    mixc = n.new("ShaderNodeMix")
    mixc.data_type = "RGBA"
    mixc.name = "Sec"
    mixc.inputs["Factor"].default_value = sec
    l.new(ramp.outputs["Color"], mixc.inputs[6])
    l.new(brun.outputs[0], mixc.inputs[7])
    l.new(mixc.outputs[2], b.inputs["Base Color"])
    return m


# ----------------------------------------------------------------------------- le tardigrade
class Tardigrade:
    """Tardigrade en métaboules : corps de 5 segments, tête à museau, 4 paires de pattes
    courtes à griffes. Animation : marche, repli en « tonnelet » (tun), dépli.
    Longueur ≈ 1 unité (on dit à l'écran « 0,5 mm »)."""

    SEGMENTS = [(-0.42, 0.20), (-0.21, 0.235), (0.0, 0.245), (0.21, 0.235), (0.40, 0.20)]

    def __init__(self, nom="Tardigrade", position=(0, 0, 0), materiau=None):
        self.mb = bpy.data.metaballs.new(nom)
        self.mb.resolution = 0.025
        self.mb.render_resolution = 0.012
        self.mb.threshold = 0.6
        self.obj = bpy.data.objects.new(nom, self.mb)
        # le corps (metaballs) est recalculé à chaque instant : avec le flou de mouvement il « clignote »
        # (images fantômes). Pas de flou de mouvement dans les plans où le tardigrade apparaît.
        bpy.context.scene.render.use_motion_blur = False
        bpy.context.scene.collection.objects.link(self.obj)
        self.obj.location = position
        self.materiau = materiau or mat_peau_tardigrade()
        self.mb.materials.append(self.materiau)
        self.corps, self.pattes, self.griffes = [], [], []
        for i, (x, r) in enumerate(self.SEGMENTS):
            e = self.mb.elements.new(type="ELLIPSOID")
            e.co = (x, 0, r * 0.95)
            e.radius = r * 1.42
            e.size_x, e.size_y, e.size_z = 0.66, 1.0, 0.86
            e.stiffness = 2.4
            self.corps.append(e)
        tete = self.mb.elements.new(type="ELLIPSOID")
        tete.co = (0.6, 0, 0.17)
        tete.radius = 0.24
        tete.size_x, tete.size_y, tete.size_z = 1.0, 0.95, 0.85
        tete.stiffness = 2.0
        self.tete = tete
        museau = self.mb.elements.new(type="BALL")
        museau.co = (0.76, 0, 0.13)
        museau.radius = 0.09
        museau.stiffness = 2.0
        self.museau = museau
        # pattes : 4 paires sous les côtés
        for i, x in enumerate([-0.36, -0.12, 0.12, 0.34]):
            for cote in (-1, 1):
                p = self.mb.elements.new(type="ELLIPSOID")
                p.co = (x, cote * 0.17, 0.07)
                p.radius = 0.15
                p.size_x, p.size_y, p.size_z = 0.72, 0.72, 1.15
                p.rotation = _quat_axe((1, 0, 0), cote * math.radians(-28))
                p.stiffness = 2.2
                self.pattes.append((p, x, cote))
        # griffes : petits cônes sombres, parentés à l'objet
        mg = mat_simple("Griffe", (0.12, 0.08, 0.05), 0.3)
        for (p, x, cote) in self.pattes:
            for k in (-1, 0, 1):
                bpy.ops.mesh.primitive_cone_add(radius1=0.012, depth=0.05, location=(0, 0, 0))
                g = bpy.context.active_object
                g.data.materials.append(mg)
                g.parent = self.obj
                g.location = (x + k * 0.02 + 0.03, cote * 0.22, -0.015)
                g.rotation_euler = (math.radians(180) + cote * math.radians(25), math.radians(-35), 0)
                bpy.ops.object.shade_smooth()
                self.griffes.append((g, x, cote, k))
        # yeux : deux petites taches sombres
        me = mat_simple("Oeil", (0.03, 0.02, 0.02), 0.2)
        for cote in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.02, location=(0.655, cote * 0.075, 0.235))
            oe = bpy.context.active_object
            oe.data.materials.append(me)
            oe.parent = self.obj
            bpy.ops.object.shade_smooth()
        self.yeux = [o for o in bpy.data.objects if o.name.startswith("Sphere") and o.parent == self.obj]

    # --- marche : chaque paire bouge en décalé
    def marcher(self, debut, fin, vitesse=1.0, avance=0.0):
        pas = 8
        for f in range(debut, fin + 1, 2):
            t = (f - debut) / IPS * vitesse * 2 * math.pi
            for i, (p, x, cote) in enumerate(self.pattes):
                phase = t + (i // 2) * math.pi / 2 + (0 if cote > 0 else math.pi)
                dx = 0.05 * math.sin(phase)
                dz = max(0.0, 0.035 * math.cos(phase))
                p.co = (x + dx, cote * 0.17, 0.07 + dz)
                self.mb.keyframe_insert(data_path=f'elements[{len(self.corps) + 2 + i}].co', frame=f)
            for j, e in enumerate(self.corps):
                x0, r = self.SEGMENTS[j]
                e.co = (x0, 0.012 * math.sin(t * 0.5 + j), r * 0.95 + 0.008 * math.sin(t + j))
                self.mb.keyframe_insert(data_path=f'elements[{j}].co', frame=f)
            for (g, x, cote, k) in self.griffes:
                i = next(n for n, (p, xx, cc) in enumerate(self.pattes) if xx == x and cc == cote)
                phase = t + (i // 2) * math.pi / 2 + (0 if cote > 0 else math.pi)
                g.location = (x + k * 0.02 + 0.03 + 0.05 * math.sin(phase), cote * 0.22, -0.015 + max(0, 0.035 * math.cos(phase)))
                g.keyframe_insert("location", frame=f)
        if avance:
            x0 = self.obj.location.x
            cle(self.obj, "location", (x0, self.obj.location.y, self.obj.location.z), debut, "LINEAR")
            cle(self.obj, "location", (x0 + avance, self.obj.location.y, self.obj.location.z), fin, "LINEAR")

    # --- repli en tonnelet (tun) : pattes rentrées, corps raccourci et arrondi
    def replier(self, debut, fin, garder=True):
        self._etat(debut, 0.0)
        self._etat(fin, 1.0)

    def deplier(self, debut, fin):
        self._etat(debut, 1.0)
        self._etat(fin, 0.0)

    def _etat(self, image, repli):
        idx = {id(e): i for i, e in enumerate(self.mb.elements)}
        for j, e in enumerate(self.corps):
            x0, r = self.SEGMENTS[j]
            e.co = (x0 * (1 - 0.55 * repli), 0, r * 0.95 - 0.1 * repli)
            e.radius = r * 1.55 * (1 - 0.12 * repli)
            self.mb.keyframe_insert(data_path=f"elements[{j}].co", frame=image)
            self.mb.keyframe_insert(data_path=f"elements[{j}].radius", frame=image)
        n = len(self.corps)
        self.tete.co = (0.6 * (1 - 0.6 * repli), 0, 0.17 - 0.07 * repli)
        self.tete.radius = 0.24 * (1 - 0.35 * repli)
        self.mb.keyframe_insert(data_path=f"elements[{n}].co", frame=image)
        self.mb.keyframe_insert(data_path=f"elements[{n}].radius", frame=image)
        self.museau.radius = 0.09 * (1 - repli)
        self.mb.keyframe_insert(data_path=f"elements[{n + 1}].radius", frame=image)
        for i, (p, x, cote) in enumerate(self.pattes):
            p.co = (x * (1 - 0.5 * repli), cote * 0.17 * (1 - 0.5 * repli), 0.07 + 0.03 * repli)
            p.radius = 0.15 * (1 - 0.9 * repli)
            k = n + 2 + i
            self.mb.keyframe_insert(data_path=f"elements[{k}].co", frame=image)
            self.mb.keyframe_insert(data_path=f"elements[{k}].radius", frame=image)
        for (g, x, cote, k) in self.griffes:
            g.scale = (1 - repli,) * 3
            g.keyframe_insert("scale", frame=image)
        for oe in self.yeux:
            oe.scale = (max(0.001, 1 - repli),) * 3
            oe.keyframe_insert("scale", frame=image)
        # plus de rides quand il sèche
        rides = self.materiau.node_tree.nodes["Rides"]
        rides.inputs["Strength"].default_value = 0.35 + 0.9 * repli
        rides.inputs["Strength"].keyframe_insert("default_value", frame=image)

    def verre(self, image, valeur):
        mix = self.materiau.node_tree.nodes["Verre"]
        mix.inputs["Fac"].default_value = valeur
        mix.inputs["Fac"].keyframe_insert("default_value", frame=image)


def _quat_axe(axe, angle):
    from mathutils import Quaternion
    return Quaternion(axe, angle)


# ----------------------------------------------------------------------------- le monde de mousse
def feuille_mousse():
    """Petite feuille effilée (ellipse pointue, légèrement creusée)."""
    me = bpy.data.meshes.new("FeuilleMousse")
    verts, faces = [], []
    n = 7
    for i in range(n + 1):
        t = i / n
        larg = 0.5 * math.sin(math.pi * t) ** 0.8 * (1 - 0.6 * t)
        verts += [(t * 3, -larg, 0.15 * larg), (t * 3, 0, 0), (t * 3, larg, 0.15 * larg)]
    for i in range(n):
        a = i * 3
        faces += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new("FeuilleMousse", me)
    bpy.context.scene.collection.objects.link(o)
    o.scale = (0.03, 0.03, 0.03)
    for p in o.data.polygons:
        p.use_smooth = True
    o.hide_render = True
    o.hide_viewport = True
    return o


def tige_mousse():
    """Tige de mousse : un brin vertical couvert de petites feuilles pointues en spirale (un seul maillage)."""
    import bmesh
    bm = bmesh.new()
    h = 1.0
    # brin
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.018, radius2=0.01, depth=h,
                          matrix=__import__("mathutils").Matrix.Translation((0, 0, h / 2)))
    # feuilles
    n = 26
    for i in range(n):
        z = 0.08 + (h - 0.1) * i / n
        a = i * 2.4
        longueur = 0.16 * (1 - 0.55 * i / n)
        larg = 0.035 * (1 - 0.4 * i / n)
        ouv = math.radians(55 - 25 * i / n)
        d = Vector((math.cos(a), math.sin(a), 0))
        haut = Vector((0, 0, 1))
        axe = (d * math.sin(ouv) + haut * math.cos(ouv)).normalized()
        cote = d.cross(haut).normalized() * larg
        base = Vector((0, 0, z))
        pts = [base - cote * 0.4, base + axe * longueur * 0.45 - cote, base + axe * longueur,
               base + axe * longueur * 0.45 + cote, base + cote * 0.4]
        vs = [bm.verts.new(p) for p in pts]
        bm.faces.new(vs)
    me = bpy.data.meshes.new("TigeMousse")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new("TigeMousse", me)
    bpy.context.scene.collection.objects.link(o)
    o.hide_render = True
    o.hide_viewport = True
    return o


def tapis_mousse(taille=6.0, densite=26000, graine=3, sec=0.0, coussins=14, hauteur=0.45):
    """Sol de mousse : coussins bombés couverts de milliers de petites feuilles (particules)."""
    random.seed(graine)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=taille)
    sol = bpy.context.active_object
    sol.name = "SolMousse"
    # coussins : bosses douces
    bosses = [(random.uniform(-taille / 2, taille / 2), random.uniform(-taille / 2, taille / 2),
               random.uniform(0.35, 0.9), random.uniform(0.08, 0.28)) for _ in range(coussins)]
    for v in sol.data.vertices:
        z = 0
        for (bx, by, br, bh) in bosses:
            d = math.hypot(v.co.x - bx, v.co.y - by)
            if d < br:
                z = max(z, bh * (1 - (d / br) ** 2) ** 0.7)
        v.co.z = z
    sol.data.update()
    bpy.ops.object.shade_smooth()
    terre = mat_simple("Terre", (0.05, 0.045, 0.02), 0.9)
    sol.data.materials.append(terre)
    feuille = tige_mousse()
    mm = mat_mousse("Mousse", (0.28, 0.55, 0.12), sec)
    feuille.data.materials.append(mm)
    ps = sol.modifiers.new("Mousse", "PARTICLE_SYSTEM").particle_system
    st = ps.settings
    st.type = "HAIR"
    st.count = densite
    st.hair_length = 1.0
    st.render_type = "OBJECT"
    st.instance_object = feuille
    st.particle_size = hauteur
    st.size_random = 0.5
    st.use_advanced_hair = True
    st.use_rotations = True
    st.rotation_mode = "GLOB_X"
    st.rotation_factor_random = 0.06
    st.phase_factor_random = 2.0
    st.use_rotation_instance = False
    ps.seed = graine
    ps2 = sol.modifiers.new("MousseBasse", "PARTICLE_SYSTEM").particle_system
    st2 = ps2.settings
    st2.type = "HAIR"
    st2.count = int(densite * 2.2)
    st2.hair_length = 1.0
    st2.render_type = "OBJECT"
    st2.instance_object = feuille
    st2.particle_size = hauteur * 0.16
    st2.size_random = 0.6
    st2.use_advanced_hair = True
    st2.use_rotations = True
    st2.rotation_mode = "GLOB_X"
    st2.rotation_factor_random = 0.15
    st2.phase_factor_random = 2.0
    ps2.seed = graine + 1
    return sol, mm


def gouttelettes(n=40, zone=2.0, graine=5, z=(0.15, 0.4)):
    random.seed(graine)
    eau = mat_eau("Gouttelette")
    res = []
    for _ in range(n):
        r = random.uniform(0.012, 0.05)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(random.uniform(-zone, zone), random.uniform(-zone, zone),
                                                                  random.uniform(*z)))
        g = bpy.context.active_object
        g.scale.z = 0.8
        g.data.materials.append(eau)
        bpy.ops.object.shade_smooth()
        res.append(g)
    return res


def rendre_image(chemin, image=1):
    sc = bpy.context.scene
    sc.frame_set(image)
    sc.render.filepath = chemin
    bpy.ops.render.render(write_still=True)


def rendre_sequence(dossier, debut, fin):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = debut, fin
    sc.render.filepath = dossier.rstrip("/") + "/f_"
    bpy.ops.render.render(animation=True)


def bokeh(n=30, graine=8, couleur=(1.0, 0.85, 0.6), force=6.0, rayon=(4.5, 7.0)):
    random.seed(graine)
    m = mat_simple("Bokeh", couleur, 0.5, emission=force)
    for _ in range(n):
        a = random.uniform(math.radians(20), math.radians(160))
        d = random.uniform(*rayon)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.04, 0.12), subdivisions=2,
                                              location=(d * math.cos(a), d * math.sin(a), random.uniform(0.3, 2.2)))
        bpy.context.active_object.data.materials.append(m)


def fond_feuillage(chaud=False, rayon=7.5, graine=2):
    """Rideau de végétation lointaine, flou à l'image : verts et dorés, avec des reflets de soleil
    qui deviennent des bokehs ronds."""
    import bmesh
    bm = bmesh.new()
    segs = 48
    hauts, bas = [], []
    for i in range(segs + 1):
        a = math.radians(-10 + 200 * i / segs)
        x, y = rayon * math.cos(a), rayon * math.sin(a)
        bas.append(bm.verts.new((x, y, -0.5)))
        hauts.append(bm.verts.new((x, y, 6.0)))
    for i in range(segs):
        bm.faces.new((bas[i], bas[i + 1], hauts[i + 1], hauts[i]))
    me = bpy.data.meshes.new("Fond")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Fond", me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("Feuillage")
    n, l = _noeuds(m)
    for k in list(n):
        if k.type == "BSDF_PRINCIPLED":
            n.remove(k)
    tc = n.new("ShaderNodeTexCoord")
    bruit = n.new("ShaderNodeTexNoise")
    bruit.inputs["Scale"].default_value = 1.6
    bruit.inputs["Detail"].default_value = 4
    l.new(tc.outputs["Object"], bruit.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    if chaud:
        els[0].color = (0.10, 0.07, 0.03, 1)
        els[1].color = (0.75, 0.55, 0.25, 1)
    else:
        els[0].color = (0.03, 0.08, 0.02, 1)
        els[1].color = (0.45, 0.65, 0.18, 1)
    l.new(bruit.outputs["Fac"], ramp.inputs["Fac"])
    vor = n.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 3.5
    l.new(tc.outputs["Object"], vor.inputs["Vector"])
    seuil = n.new("ShaderNodeMapRange")
    seuil.inputs["From Min"].default_value = 0.06
    seuil.inputs["From Max"].default_value = 0.0
    l.new(vor.outputs["Distance"], seuil.inputs["Value"])
    plus = n.new("ShaderNodeMix")
    plus.data_type = "RGBA"
    plus.blend_type = "ADD"
    l.new(seuil.outputs["Result"], plus.inputs["Factor"])
    l.new(ramp.outputs["Color"], plus.inputs[6])
    plus.inputs[7].default_value = (1.0, 0.92, 0.7, 1) if not chaud else (1.0, 0.8, 0.5, 1)
    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.1
    l.new(plus.outputs[2], em.inputs["Color"])
    l.new(em.outputs["Emission"], n["Material Output"].inputs["Surface"])
    o.data.materials.append(m)
    o.visible_shadow = False
    return o
