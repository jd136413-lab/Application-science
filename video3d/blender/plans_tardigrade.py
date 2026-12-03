"""Les plans de la vidéo « Tardigrade : des cellules changées en verre ».

Chaque plan est une fonction plan_X(n) qui construit la scène et l'anime sur n images.
Lancement : python rendu.py --projet tardigrade --plan p3 --images 150 [--apercu] [--fixe 75]
"""
import math
import random

import bpy
from mathutils import Vector

from commun import (Tardigrade, bokeh, camera, fond_feuillage, cle, gouttelettes, lumiere, mat_eau, mat_simple, monde,
                    tapis_mousse, _noeuds)


# ----------------------------------------------------------------------------- décor commun : la clairière de mousse
def decor_mousse(sec=0.0, densite=30000, graine=3, chaud=False):
    monde((0.42, 0.5, 0.28) if not chaud else (0.62, 0.48, 0.28), 0.7)
    sol, mm = tapis_mousse(taille=11, densite=densite, graine=graine, sec=sec, coussins=10, hauteur=0.42)
    # clairière : pas de mousse au centre (groupe de sommets « densité »)
    vg = sol.vertex_groups.new(name="Densite")
    for v in sol.data.vertices:
        d = math.hypot(v.co.x, v.co.y)
        vg.add([v.index], min(1.0, max(0.0, (d - 3.2) / 0.6)), "REPLACE")
    sol.particle_systems[0].vertex_group_density = "Densite"
    # aplanir le centre de la clairière
    for v in sol.data.vertices:
        d = math.hypot(v.co.x, v.co.y)
        if d < 3.6:
            v.co.z *= max(0.0, (d - 3.0) / 0.6) if d > 3.0 else 0.0
    sol.data.update()
    # petite pierre et gouttelettes pour l'échelle
    gouttelettes(18, 1.8, graine=graine, z=(0.03, 0.06))
    fond_feuillage(chaud)
    return sol, mm


def lumieres_macro(vise, chaud=False):
    soleil = lumiere("Soleil", "AREA", (-2.2, 2.4, 3.0), 520, (1.0, 0.88, 0.7) if not chaud else (1.0, 0.72, 0.45), 2.5, vise)
    lumiere("Contre", "AREA", (-1.6, 2.0, 0.9), 220, (0.85, 0.95, 1.0), 1.2, vise)
    lumiere("Remplir", "AREA", (2.0, -2.2, 1.6), 90, (1, 1, 1), 3, vise)
    return soleil


# ----------------------------------------------------------------------------- P1 : accroche — il se change en verre
def plan_p1(n):
    decor_mousse()
    t = Tardigrade(position=(-0.25, 0, 0.05))
    t.marcher(1, n, vitesse=0.9, avance=0.35)
    t.verre(1, 0.0)
    t.verre(int(n * 0.2), 0.0)          # le verre arrive vite : l'effet « waouh » dès la 1re seconde
    t.verre(int(n * 0.62), 1.0)
    # trois-quarts avant, tout près : la tête en grand
    cam, vise = camera((2.05, -1.05, 0.45), (0.0, 0, 0.18), focale=38, flou=True, ouverture=0.45)
    cle(cam, "location", Vector((2.05, -1.05, 0.45)), 1)
    cle(cam, "location", Vector((1.85, -0.95, 0.4)), n)
    vise.parent = t.obj
    vise.location = (0.4, 0, 0.18)
    lumieres_macro(vise)


# ----------------------------------------------------------------------------- P2 : … et revient à la vie
def plan_p2(n):
    decor_mousse()
    t = Tardigrade(position=(0.1, 0, 0.05))
    t.verre(1, 1.0)
    t.verre(int(n * 0.55), 0.0)
    t.marcher(int(n * 0.45), n, vitesse=1.1)
    cam, vise = camera((0.76, -2.47, 0.53), (0.1, 0, 0.18), focale=34, flou=True, ouverture=0.45)
    # légère orbite
    for i, f in enumerate((1, n)):
        a = math.radians(-62 + 25 * i)
        cle(cam, "location", Vector((0.1 + 1.75 * math.cos(a), 1.75 * math.sin(a), 0.42 + 0.06 * i)), f)
    vise.parent = t.obj
    vise.location = (0.35, 0, 0.2)
    lumieres_macro(vise)


# ----------------------------------------------------------------------------- P3 : voici le tardigrade, à côté d'un grain de sel
def grain_de_sel(position, cote=1.1, rot=0.35, nom="Sel"):
    """Cristal de sel : un cube translucide aux arêtes adoucies, aux faces légèrement en escalier."""
    bpy.ops.mesh.primitive_cube_add(size=cote, location=position)
    c = bpy.context.active_object
    c.name = nom
    c.rotation_euler = (0.06, -0.05, rot)
    bev = c.modifiers.new("Arrondi", "BEVEL")
    bev.width = cote * 0.05
    bev.segments = 3
    m = bpy.data.materials.new("MatSel")
    nn, ll = _noeuds(m)
    b = nn["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.96, 0.98, 1)
    b.inputs["Transmission Weight"].default_value = 0.35
    b.inputs["Subsurface Weight"].default_value = 0.6
    b.inputs["Subsurface Radius"].default_value = (1.0, 1.0, 1.0)
    b.inputs["Subsurface Scale"].default_value = 0.2
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["IOR"].default_value = 1.54
    b.inputs["Coat Weight"].default_value = 0.6
    tc = nn.new("ShaderNodeTexCoord")
    vor = nn.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 5.0
    ll.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = nn.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    ll.new(vor.outputs["Distance"], bump.inputs["Height"])
    ll.new(bump.outputs["Normal"], b.inputs["Normal"])
    c.data.materials.append(m)
    return c


def plan_p3(n):
    decor_mousse(graine=7)
    t = Tardigrade(position=(-0.75, -0.1, 0.05))
    t.marcher(1, n, vitesse=1.0, avance=0.7)
    sel = grain_de_sel((-0.15, 0.95, 0.52), 1.1)
    grain_de_sel((1.0, 0.7, 0.12), 0.26, rot=0.9, nom="Sel2")
    # repères pour la barre d'échelle (queue et museau) et l'étiquette du sel
    ancre("_queue", "_queue", (-0.72, 0, 0.5), parent=t.obj, vis=(0.04, 0.97))
    ancre("_tete", "_tete", (0.86, 0, 0.5), parent=t.obj, vis=(0.04, 0.97))
    ancre("A_sel", "GRAIN OF SALT", (0.3, 0.6, 1.12), vis=(0.38, 0.97))
    # vue de côté un peu plongeante : le grain de sel apparaît juste au-dessus de l'animal
    cam, vise = camera((-0.45, -3.0, 1.05), (0, 0, 0.3), focale=32, flou=True, ouverture=0.6)
    cle(cam, "location", Vector((-0.45, -3.0, 1.05)), 1, "LINEAR")
    cle(cam, "location", Vector((0.1, -2.8, 0.98)), n, "LINEAR")
    cle(vise, "location", Vector((-0.35, 0.3, 0.42)), 1, "LINEAR")
    cle(vise, "location", Vector((0.1, 0.3, 0.42)), n, "LINEAR")
    lumieres_macro(vise)


# ----------------------------------------------------------------------------- P4 : il sèche et se replie
def plan_p4(n):
    sol, mm = decor_mousse(graine=11)
    sec = mm.node_tree.nodes["Sec"].inputs["Factor"]
    sec.default_value = 0.0
    sec.keyframe_insert("default_value", frame=1)
    sec.default_value = 0.85
    sec.keyframe_insert("default_value", frame=n)
    t = Tardigrade(position=(0.0, 0, 0.05))
    t.marcher(1, int(n * 0.3), vitesse=0.6)
    t.replier(int(n * 0.3), int(n * 0.85))
    teinte = t.materiau.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"]
    teinte.default_value = 0.6
    teinte.keyframe_insert("default_value", frame=int(n * 0.3))
    teinte.default_value = 0.15
    teinte.keyframe_insert("default_value", frame=n)
    # gouttelettes qui s'évaporent
    for g in [o for o in bpy.data.objects if o.name.startswith("Sphere") and o.parent is None]:
        g.scale = (1, 1, 0.8)
        g.keyframe_insert("scale", frame=1)
        g.scale = (0.001, 0.001, 0.001)
        g.keyframe_insert("scale", frame=int(n * random.uniform(0.3, 0.7)))
    cam, vise = camera((1.4, -1.45, 0.55), (0.0, 0, 0.2), focale=44, flou=True, ouverture=0.45)
    vise.location = (0.0, 0, 0.17)
    soleil = lumieres_macro(vise, chaud=True)
    soleil.data.energy = 520
    soleil.data.keyframe_insert("energy", frame=1)
    soleil.data.energy = 900
    soleil.data.keyframe_insert("energy", frame=n)


# ----------------------------------------------------------------------------- P5 : il attend, des années
def plan_p5(n):
    decor_mousse(sec=0.85, graine=11, chaud=True)
    t = Tardigrade(position=(0.0, 0, 0.05))
    t._etat(1, 1.0)
    teinte = t.materiau.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"]
    teinte.default_value = 0.15
    cam, vise = camera((1.05, -1.25, 0.42), (0.0, 0, 0.17), focale=44, flou=True, ouverture=0.45)
    cle(cam, "location", Vector((1.05, -1.25, 0.42)), 1, "LINEAR")
    cle(cam, "location", Vector((0.82, -0.98, 0.36)), n, "LINEAR")
    # jours et nuits qui défilent : le soleil tourne
    pivot = bpy.data.objects.new("Pivot", None)
    bpy.context.scene.collection.objects.link(pivot)
    soleil = lumiere("SoleilTemps", "SUN", (0, 0, 5), 4.0, (1.0, 0.82, 0.6), 0.03)
    soleil.parent = pivot
    soleil.rotation_euler = (math.radians(50), 0, 0)
    pivot.rotation_euler = (0, 0, 0)
    pivot.keyframe_insert("rotation_euler", frame=1)
    pivot.rotation_euler = (0, 0, math.radians(360 * 3))
    pivot.keyframe_insert("rotation_euler", frame=n)
    lumiere("Remplir", "AREA", (2.0, -2.2, 1.6), 50, (0.8, 0.85, 1), 3, vise)
    # poussières en suspension
    pm = mat_simple("Poussiere", (1, 0.9, 0.7), 0.5, emission=2.0)
    random.seed(4)
    for i in range(60):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.003, 0.008), subdivisions=1,
                                              location=(random.uniform(-0.6, 0.6), random.uniform(-0.5, 0.5),
                                                        random.uniform(0.05, 0.6)))
        p = bpy.context.active_object
        p.data.materials.append(pm)
        z0 = p.location.z
        cle(p, "location", p.location.copy(), 1, "LINEAR")
        cle(p, "location", p.location + Vector((random.uniform(-0.1, 0.1), random.uniform(-0.1, 0.1), 0.15)), n, "LINEAR")


# ----------------------------------------------------------------------------- P6 : plongée dans le tonnelet → les cellules
def mat_cellules(nom="Cellules", couleur=(0.92, 0.74, 0.56), echelle=9.0):
    """Tapis de cellules bombées (Voronoï), comme une peau vue au microscope."""
    m = bpy.data.materials.new(nom)
    n, l = _noeuds(m)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*couleur, 1)
    b.inputs["Subsurface Weight"].default_value = 0.7
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.6, 0.35)
    b.inputs["Subsurface Scale"].default_value = 0.15
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.3
    tc = n.new("ShaderNodeTexCoord")
    vor = n.new("ShaderNodeTexVoronoi")
    vor.feature = "F1"
    vor.inputs["Scale"].default_value = echelle
    vor.name = "Vor"
    l.new(tc.outputs["Object"], vor.inputs["Vector"])
    courbe = n.new("ShaderNodeMapRange")
    courbe.inputs["From Min"].default_value = 0.0
    courbe.inputs["From Max"].default_value = 0.95
    courbe.inputs["To Min"].default_value = 1.0
    courbe.inputs["To Max"].default_value = 0.0
    courbe.interpolation_type = "SMOOTHERSTEP"
    l.new(vor.outputs["Distance"], courbe.inputs["Value"])
    disp = n.new("ShaderNodeDisplacement")
    disp.inputs["Scale"].default_value = 0.07
    disp.name = "Relief"
    l.new(courbe.outputs["Result"], disp.inputs["Height"])
    l.new(disp.outputs["Displacement"], n["Material Output"].inputs["Displacement"])
    m.displacement_method = "BUMP"
    # bords plus sombres
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (couleur[0] * 0.6, couleur[1] * 0.45, couleur[2] * 0.38, 1)
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (*couleur, 1)
    l.new(courbe.outputs["Result"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def plan_p6(n):
    monde((0.0, 0.0, 0.0), 0.0)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    tapis = bpy.context.active_object
    sub = tapis.modifiers.new("Sub", "SUBSURF")
    sub.subdivision_type = "SIMPLE"
    sub.levels = sub.render_levels = 6
    bpy.context.scene.view_settings.look = "AgX - Punchy"
    m = mat_cellules(couleur=(0.98, 0.52, 0.4))
    tapis.data.materials.append(m)
    # relief : sous-division suffisante (Blender 5 n'a plus de réglage « expérimental »)
    # plongée : la caméra descend vers la surface, en tournant
    cam, vise = camera((0, -0.4, 3.2), (0, 0, 0), focale=35, flou=True, ouverture=4.0)
    cle(cam, "location", Vector((0.0, -0.4, 3.2)), 1)
    cle(cam, "location", Vector((0.25, -0.15, 0.85)), n)      # on reste assez loin pour voir les cellules jusqu'au bout
    vor = m.node_tree.nodes["Vor"].inputs["Scale"]
    vor.default_value = 30
    vor.keyframe_insert("default_value", frame=1)
    vor.default_value = 4.5
    vor.keyframe_insert("default_value", frame=n)
    lumiere("Haut", "AREA", (-1.5, 1.0, 3.0), 300, (1, 0.92, 0.85), 3, vise)
    lumiere("Rase", "AREA", (3.0, -0.5, 0.6), 200, (0.7, 0.85, 1.0), 2, vise)


# ----------------------------------------------------------------------------- P7 → P9 : l'intérieur d'une cellule
# Une seule scène qui évolue sur les trois plans (temps global u de 0 à 1) :
#   p7 (u 0 → 0,36)    : la cellule est pleine d'eau (molécules H2O), tout flotte, les protéines souples ondulent
#   p8 (u 0,36 → 0,72) : l'eau s'en va, les protéines se raidissent et s'accrochent entre elles (un filet)
#   p9 (u 0,72 → 1)    : le filet fige tout, la cellule devient une bille de verre (la caméra recule)
PHASES = {"p7": (0.0, 0.36), "p8": (0.36, 0.72), "p9": (0.72, 1.0)}
DUREE_S = 13.0            # durée approximative des trois plans : vitesse des ondulations


def _lisse(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Bruit:
    """Mouvement doux et aléatoire (somme de sinus) : un vecteur qui ondule avec le temps."""

    def __init__(self, rng, vitesse=1.0):
        self.p = [(rng.uniform(0.5, 1.5) * vitesse, rng.uniform(0, 6.283)) for _ in range(6)]

    def __call__(self, t):
        p = self.p
        return Vector((math.sin(p[0][0] * t + p[0][1]) + 0.5 * math.sin(p[3][0] * 2.1 * t + p[3][1]),
                       math.sin(p[1][0] * t + p[1][1]) + 0.5 * math.sin(p[4][0] * 2.3 * t + p[4][1]),
                       math.sin(p[2][0] * t + p[2][1]) + 0.5 * math.sin(p[5][0] * 1.9 * t + p[5][1]))) / 1.5


def mat_brillant(nom, couleur, emission=0.0, rugosite=0.18):
    """Plastique brillant et coloré, très lisible (style « molécules » des vidéos de vulgarisation)."""
    m = mat_simple(nom, couleur, rugosite, emission=emission, sss=0.08)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.05
    return m


def _maillage_h2o():
    """Une molécule d'eau : un oxygène rouge et deux hydrogènes blancs (angle 104,5°)."""
    rouge = mat_brillant("Oxygene", (0.95, 0.07, 0.05), emission=0.15)
    blanc = mat_brillant("Hydrogene", (0.95, 0.95, 0.97))
    parts = []
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, segments=24, ring_count=12, location=(0, 0, 0))
    o = bpy.context.active_object
    o.data.materials.append(rouge)
    parts.append(o)
    for s in (-1, 1):
        a = math.radians(104.5 / 2) * s
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.038, segments=20, ring_count=10,
                                             location=(0.07 * math.sin(a), 0, 0.07 * math.cos(a)))
        h = bpy.context.active_object
        h.data.materials.append(blanc)
        parts.append(h)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    bpy.ops.object.shade_smooth()
    modele = bpy.context.active_object
    modele.name = "H2O_modele"
    modele.hide_render = True
    modele.hide_viewport = True
    return modele.data


def _points_espaces(rng, nb, rayon, ecart):
    pts = []
    essais = 0
    while len(pts) < nb and essais < 20000:
        essais += 1
        p = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * rayon
        if p.length > rayon or any((p - q).length < ecart for q in pts):
            continue
        pts.append(p)
    return pts


def ancre(nom, texte, position, parent=None, vis=(0.0, 1.0)):
    """Point suivi par une étiquette au montage (sa position à l'écran est calculée au rendu)."""
    e = bpy.data.objects.new(nom, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = position
    if parent is not None:
        e.parent = parent
    e["ancre"] = texte
    e["vis"] = list(vis)
    return e


def scene_cellule(n, plan):
    u0, u1 = PHASES[plan]
    us = {f: u0 + (u1 - u0) * (f - 1) / max(1, n - 1) for f in range(1, n + 1)}
    images = list(range(1, n + 1, 2)) + ([n] if n % 2 == 0 else [])
    monde((0.004, 0.012, 0.035), 1.0)
    bpy.context.scene.view_settings.look = "AgX - Punchy"      # couleurs franches
    rng = random.Random(31)

    # --- le filet : des nœuds, reliés chacun à leurs voisins les plus proches
    noeuds = _points_espaces(rng, 22, 1.2, 0.5)
    aretes = set()
    for i, a in enumerate(noeuds):
        proches = sorted(range(len(noeuds)), key=lambda j: (noeuds[j] - a).length)[1:4]
        for j in proches:
            if (noeuds[j] - a).length < 0.95:
                aretes.add((min(i, j), max(i, j)))
    aretes = sorted(aretes)

    # --- protéines protectrices : des chaînes souples jaune-orangé qui ondulent, puis se tendent en filet
    mp = mat_brillant("Proteine", (1.0, 0.42, 0.0), emission=0.9, rugosite=0.25)
    NP = 18
    chaines = []
    for k, (i, j) in enumerate(aretes):
        a, b = noeuds[i], noeuds[j]
        cd = bpy.data.curves.new(f"Prot{k}", "CURVE")
        cd.dimensions = "3D"
        cd.bevel_depth = 0.024
        cd.bevel_resolution = 3
        cd.use_fill_caps = True
        sp = cd.splines.new("NURBS")
        sp.points.add(NP - 1)
        sp.order_u = 4
        sp.use_endpoint_u = True
        ob = bpy.data.objects.new(f"Prot{k}", cd)
        bpy.context.scene.collection.objects.link(ob)
        cd.materials.append(mp)
        # forme pelotonnée (libre) : marche aléatoire douce autour du milieu de l'arête
        centre = (a + b) / 2 + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * 0.12
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        libre = []
        p = Vector((0, 0, 0))
        for _ in range(NP):
            libre.append(p.copy())
            d = (d + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * 0.9).normalized()
            p += d * 0.055
        moy = sum(libre, Vector()) / NP
        libre = [centre + q - moy for q in libre]
        # forme tendue (filet) : de a vers b, légèrement arquée et ondulée (jamais toute droite)
        ab = b - a
        perp1 = ab.cross(Vector((0.3, 0.2, 1))).normalized()
        perp2 = ab.cross(perp1).normalized()
        phase = rng.uniform(0, 6.283)
        tendue = []
        for q in range(NP):
            f = q / (NP - 1)
            tendue.append(a + ab * f + perp1 * 0.07 * math.sin(math.pi * f)
                          + perp2 * 0.03 * math.sin(2 * math.pi * 1.5 * f + phase) * math.sin(math.pi * f))
        chaines.append({"cd": cd, "libre": libre, "tendue": tendue, "bruit": Bruit(rng, 1.6),
                        "derive": Bruit(rng, 0.5), "debut": rng.uniform(0.42, 0.56)})

    def forme(c, u):
        s = _lisse(c["debut"], c["debut"] + 0.14, u)
        t = u * DUREE_S
        amp = 0.05 * (1 - 0.85 * s)
        derive = c["derive"](t) * 0.08 * (1 - s)
        pts = []
        for q in range(NP):
            ond = c["bruit"](t + 0.35 * q) * amp
            pts.append(c["libre"][q].lerp(c["tendue"][q], s) + ond + derive)
        return pts

    for c in chaines:
        for f in images:
            for q, pt in enumerate(forme(c, us[f])):
                c["cd"].splines[0].points[q].co = (*pt, 1)
                c["cd"].keyframe_insert(data_path=f"splines[0].points[{q}].co", frame=f)

    # nœuds du filet : de petites perles lumineuses qui apparaissent quand les chaînes s'accrochent
    mn = mat_brillant("Noeud", (1.0, 0.9, 0.45), emission=2.5)
    for i, a in enumerate(noeuds):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, segments=20, ring_count=10, location=a)
        o = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        o.data.materials.append(mn)
        for f in images:
            v = max(0.001, _lisse(0.6, 0.72, us[f]))
            o.scale = (v, v, v)
            o.keyframe_insert("scale", frame=f)

    # --- la « machinerie » de la cellule, qui sera tenue par le filet
    mv = mat_brillant("Ribosome", (0.5, 0.22, 0.95), emission=0.2)
    mvert = mat_brillant("Mito", (0.2, 0.85, 0.42), emission=0.1)
    objets = []
    for i in range(9):
        a = noeuds[(i * 5) % len(noeuds)]
        b = noeuds[(i * 5 + 3) % len(noeuds)]
        c = a.lerp(b, 0.5) + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * 0.1
        if i % 3 == 2:          # mitochondrie : une gélule verte
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, segments=32, ring_count=16, location=c)
            o = bpy.context.active_object
            o.scale = (2.0, 1.0, 1.0)
            o.data.materials.append(mvert)
        else:                   # ribosome : deux lobes violets
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=32, ring_count=16, location=c)
            o = bpy.context.active_object
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, segments=24, ring_count=12, location=c + Vector((0, 0, -0.11)))
            o2 = bpy.context.active_object
            o2.scale = (1.2, 1.0, 0.8)
            o2.parent = o
            o2.matrix_parent_inverse = o.matrix_world.inverted()
            for x in (o, o2):
                x.data.materials.append(mv)
        bpy.ops.object.shade_smooth()
        o.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3))
        objets.append((o, c.copy(), Bruit(rng, 0.7), o.rotation_euler.copy()))
    for (o, c, br, r0) in objets:
        for f in images:
            u = us[f]
            mob = 1 - _lisse(0.5, 0.72, u)
            t = u * DUREE_S
            o.location = c + br(t) * 0.12 * mob
            o.rotation_euler = (r0[0] + 0.25 * t * mob, r0[1] + 0.15 * t * mob, r0[2])
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)

    # --- l'eau : des molécules H2O partout, qui s'agitent puis quittent la cellule
    me = _maillage_h2o()
    eaux = []
    for i in range(170):
        base = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        while base.length > 1.0:
            base = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        base *= 1.5
        o = bpy.data.objects.new(f"H2O{i}", me)
        bpy.context.scene.collection.objects.link(o)
        dep = rng.uniform(0.37, 0.66)
        sortie = (base.normalized() + Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))) * 0.3).normalized()
        if sortie.y < 0.1:        # elles partent vers le fond : aucune ne frôle l'objectif
            sortie.y = abs(sortie.y) + 0.35
            sortie.normalize()
        eaux.append((o, base, dep, sortie, Bruit(rng, 1.2), Vector((rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6)))))
    for (o, base, dep, sortie, br, r0) in eaux:
        for f in images:
            u = us[f]
            t = u * DUREE_S
            p = _lisse(dep, dep + 0.08, u)
            o.location = base + br(t) * 0.09 + sortie * (3.5 * p * p)
            o.rotation_euler = (r0[0] + 1.3 * t, r0[1] + 0.9 * t, r0[2])
            v = max(0.001, 1 - p)
            o.scale = (v, v, v)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
            o.keyframe_insert("scale", frame=f)

    # --- la bille de verre (p9)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.62, segments=96, ring_count=48, location=(0, 0, 0))
    bille = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    mg = bpy.data.materials.new("Bille")
    nn, ll = _noeuds(mg)
    b = nn["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.82, 0.93, 1.0, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.18
    b.inputs["Coat Weight"].default_value = 0.4
    transp = nn.new("ShaderNodeBsdfTransparent")
    mix = nn.new("ShaderNodeMixShader")
    l_out = nn["Material Output"]
    # liseré lumineux bleuté sur le bord : on lit tout de suite « une bille de verre »
    bord = nn.new("ShaderNodeLayerWeight")
    bord.inputs["Blend"].default_value = 0.25
    lueur = nn.new("ShaderNodeEmission")
    lueur.inputs["Color"].default_value = (0.55, 0.85, 1.0, 1)
    puissance = nn.new("ShaderNodeMath")
    puissance.operation = "POWER"
    puissance.inputs[1].default_value = 2.5
    ll.new(bord.outputs["Facing"], puissance.inputs[0])
    ll.new(puissance.outputs[0], lueur.inputs["Strength"])
    ajout = nn.new("ShaderNodeAddShader")
    ll.new(b.outputs[0], ajout.inputs[0])
    ll.new(lueur.outputs[0], ajout.inputs[1])
    ll.new(transp.outputs[0], mix.inputs[1])
    ll.new(ajout.outputs[0], mix.inputs[2])
    ll.new(mix.outputs[0], l_out.inputs["Surface"])
    for f in images:
        mix.inputs["Fac"].default_value = _lisse(0.75, 0.88, us[f])
        mix.inputs["Fac"].keyframe_insert("default_value", frame=f)
    bille.data.materials.append(mg)
    bille.visible_shadow = False

    # --- fond : petites lueurs lointaines floues (bokeh) bleues et roses
    for i in range(45):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        if d.y < -0.2:
            d.y = -d.y
        bpy.ops.mesh.primitive_ico_sphere_add(radius=rng.uniform(0.03, 0.07), subdivisions=2, location=d * rng.uniform(5, 9))
        o = bpy.context.active_object
        o.data.materials.append(mat_simple(f"Lueur{i}", rng.choice([(0.3, 0.7, 1.0), (0.9, 0.4, 1.0), (0.4, 1.0, 0.9)]),
                                           0.5, emission=rng.uniform(6, 14)))
        o.visible_shadow = False

    # --- lumières de studio (elles dessinent aussi les reflets sur le verre)
    vise = bpy.data.objects.new("Centre", None)
    bpy.context.scene.collection.objects.link(vise)
    lums = [lumiere("Cle", "AREA", (-2.5, -2.5, 3.0), 650, (1.0, 0.95, 0.9), 2.5, vise),
            lumiere("Contre", "AREA", (2.5, 3.0, 1.5), 900, (0.5, 0.75, 1.0), 2.0, vise),
            lumiere("Rose", "AREA", (3.0, -1.0, -1.5), 300, (1.0, 0.5, 0.8), 1.0, vise)]
    balai = lumiere("Balai", "AREA", (-4, -3, 1), 0, (1, 1, 1), 0.6, vise)
    for lm in lums + [balai]:
        lm.data.shape = "DISK"          # reflets ronds sur le verre
    balai.visible_diffuse = False       # le balai ne crée qu'un reflet sur le verre, il n'éclaire pas les objets
    balai.visible_transmission = False
    # les lumières de studio n'éclairent pas la bille : pas de grosse tache blanche (reflet) sur le verre
    sans_bille = bpy.data.collections.new("SansBille")
    sans_bille.objects.link(bille)
    sans_bille.collection_objects[0].light_linking.link_state = "EXCLUDE"
    for lm in lums:
        lm.light_linking.receiver_collection = sans_bille
    if plan == "p9":           # un reflet qui balaie la bille quand elle devient verre
        balai.data.size = 0.35
        balai.data.energy = 0
        balai.data.keyframe_insert("energy", frame=max(2, int(n * 0.35)))
        balai.data.energy = 400
        balai.data.keyframe_insert("energy", frame=max(3, int(n * 0.55)))
        cle(balai, "location", Vector((-4, -3, 2)), max(2, int(n * 0.35)))
        cle(balai, "location", Vector((4, -3, 2)), n)
    return noeuds, chaines, eaux, bille, forme, us


def _camera_cellule(n, depart, arrivee, focale=42, ouverture=0.9, cible=(0, 0, 0)):
    cam, vise = camera(depart, cible, focale=focale, flou=True, ouverture=ouverture)
    cle(cam, "location", Vector(depart), 1)
    cle(cam, "location", Vector(arrivee), n)
    return cam, vise


def plan_p7(n):
    noeuds, chaines, eaux, bille, forme, us = scene_cellule(n, "p7")
    # étiquette WATER sur une molécule bien visible, au premier plan
    cible = min(eaux, key=lambda e: (e[1] - Vector((0.3, -0.6, 0.65))).length)
    ancre("A_eau", "WATER", (0, 0, 0.0), parent=cible[0], vis=(0.12, 0.95))
    cam, vise = _camera_cellule(n, (0.9, -3.1, 0.9), (0.2, -2.6, 0.55))
    vise.location = (0.25, -0.5, 0.25)


def plan_p8(n):
    from bpy_extras.object_utils import world_to_camera_view
    noeuds, chaines, eaux, bille, forme, us = scene_cellule(n, "p8")
    cam, vise = _camera_cellule(n, (0.2, -2.6, 0.55), (-0.7, -2.4, 0.35))
    vise.location = (0.1, -0.5, 0.15)
    # étiquette PROTEINS sur la chaîne la plus proche du centre de l'écran, qui suit sa forme
    sc = bpy.context.scene
    sc.frame_set(n // 2)

    def ecart(c):
        v = world_to_camera_view(sc, cam, forme(c, us[n // 2])[8])
        return (v.x - 0.5) ** 2 + (1 - v.y - 0.42) ** 2 + (0 if v.z < 2.6 else 1)
    c = min(chaines, key=ecart)
    a = ancre("A_prot", "PROTEINS", (0, 0, 0), vis=(0.08, 0.95))
    for f in range(1, n + 1, 2):
        a.location = forme(c, us[f])[8]
        a.keyframe_insert("location", frame=f)


def plan_p9(n):
    noeuds, chaines, eaux, bille, forme, us = scene_cellule(n, "p9")
    ancre("A_verre", "GLASS-LIKE", Vector((0.55, -0.75, 0.75)).normalized() * 1.62, vis=(0.4, 1.0))
    cam, vise = _camera_cellule(n, (-0.7, -2.4, 0.35), (-1.9, -5.6, 1.4), focale=40, ouverture=1.5)
    cle(vise, "location", Vector((0.1, -0.5, 0.15)), 1)
    cle(vise, "location", Vector((0, 0, 0)), n)


def cle_val(entree, valeur, image):
    entree.default_value = valeur
    entree.keyframe_insert("default_value", frame=image)


# ----------------------------------------------------------------------------- P10 : une goutte d'eau
def plan_p10(n):
    decor_mousse(sec=0.85, graine=11, chaud=True)
    t = Tardigrade(position=(0.0, 0, 0.05))
    t._etat(1, 1.0)
    t.materiau.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.15
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, segments=64, ring_count=32, location=(0.02, 0.0, 2.2))
    goutte = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    goutte.data.materials.append(mat_eau("Goutte"))
    cle(goutte, "location", Vector((0.02, 0, 2.2)), 1, "LINEAR")
    cle(goutte, "location", Vector((0.02, 0, 0.38)), int(n * 0.75), "LINEAR")
    cle(goutte, "scale", Vector((0.92, 0.92, 1.12)), int(n * 0.74))
    cle(goutte, "scale", Vector((1.9, 1.9, 0.45)), int(n * 0.9))
    cle(goutte, "location", Vector((0.02, 0, 0.2)), int(n * 0.9))
    cam, vise = camera((1.4, -1.55, 0.48), (0.0, 0, 0.3), focale=40, flou=True, ouverture=0.45)
    vise.location = (0.0, 0, 0.3)
    lumieres_macro(vise, chaud=True)


# ----------------------------------------------------------------------------- P11 : il se réveille et repart
def plan_p11(n):
    sol, mm = decor_mousse(graine=11)
    sec = mm.node_tree.nodes["Sec"].inputs["Factor"]
    cle_val(sec, 0.85, 1)
    cle_val(sec, 0.0, int(n * 0.6))
    t = Tardigrade(position=(0.0, 0, 0.05))
    t.deplier(1, int(n * 0.4))
    t.marcher(int(n * 0.4), n, vitesse=1.2, avance=0.9)
    # film d'eau brillant sur lui au début
    pb = t.materiau.node_tree.nodes["Principled BSDF"]
    cle_val(pb.inputs["Coat Weight"], 1.0, 1)
    cle_val(pb.inputs["Coat Weight"], 0.15, int(n * 0.6))
    cam, vise = camera((1.25, -1.9, 0.5), (0.2, 0, 0.18), focale=40, flou=True, ouverture=0.45)
    cle(cam, "location", Vector((1.25, -1.9, 0.5)), 1)
    cle(cam, "location", Vector((2.15, -1.75, 0.58)), n)
    vise.parent = t.obj
    vise.location = (0.1, 0, 0.18)
    lumieres_macro(vise)


PLANS = {f"p{i}": globals()[f"plan_p{i}"] for i in range(1, 12)}
