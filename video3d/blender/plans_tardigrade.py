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
    t.verre(int(n * 0.45), 0.0)
    t.verre(int(n * 0.85), 1.0)
    cam, vise = camera((2.09, -2.38, 0.62), (0.0, 0, 0.18), focale=44, flou=True, ouverture=0.45)
    cle(cam, "location", Vector((2.09, -2.38, 0.62)), 1)
    cle(cam, "location", Vector((1.52, -1.80, 0.50)), n)
    vise.parent = t.obj
    vise.location = (0.15, 0, 0.18)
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
        a = math.radians(-70 + 25 * i)
        cle(cam, "location", Vector((0.1 + 2.2 * math.cos(a), 2.2 * math.sin(a), 0.52 + 0.06 * i)), f)
    vise.parent = t.obj
    vise.location = (0.2, 0, 0.2)
    lumieres_macro(vise)


# ----------------------------------------------------------------------------- P3 : voici le tardigrade (0,5 mm)
def plan_p3(n):
    decor_mousse(graine=7)
    t = Tardigrade(position=(-0.55, 0.0, 0.05))
    t.marcher(1, n, vitesse=1.0, avance=0.75)
    cam, vise = camera((0.00, -2.66, 0.45), (0, 0, 0.18), focale=34, flou=True, ouverture=0.45)
    cle(cam, "location", Vector((-0.76, -2.66, 0.45)), 1, "LINEAR")
    cle(cam, "location", Vector((0.57, -2.66, 0.45)), n, "LINEAR")
    vise.parent = t.obj
    vise.location = (0.05, 0, 0.18)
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
    cam, vise = camera((1.90, -1.99, 0.69), (0.0, 0, 0.2), focale=44, flou=True, ouverture=0.45)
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
    cam, vise = camera((1.52, -1.80, 0.53), (0.0, 0, 0.17), focale=44, flou=True, ouverture=0.45)
    cle(cam, "location", Vector((1.42, -1.71, 0.53)), 1, "LINEAR")
    cle(cam, "location", Vector((1.14, -1.37, 0.45)), n, "LINEAR")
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
    m = mat_cellules()
    tapis.data.materials.append(m)
    # relief : sous-division suffisante (Blender 5 n'a plus de réglage « expérimental »)
    # plongée : la caméra descend vers la surface, en tournant
    cam, vise = camera((0, -0.4, 3.2), (0, 0, 0), focale=35, flou=True, ouverture=4.0)
    cle(cam, "location", Vector((0.0, -0.4, 3.2)), 1)
    cle(cam, "location", Vector((0.25, -0.15, 0.55)), n)
    vor = m.node_tree.nodes["Vor"].inputs["Scale"]
    vor.default_value = 30
    vor.keyframe_insert("default_value", frame=1)
    vor.default_value = 4.5
    vor.keyframe_insert("default_value", frame=n)
    lumiere("Haut", "AREA", (-1.5, 1.0, 3.0), 300, (1, 0.92, 0.85), 3, vise)
    lumiere("Rase", "AREA", (3.0, -0.5, 0.6), 200, (0.7, 0.85, 1.0), 2, vise)


# ----------------------------------------------------------------------------- P7 : dans la cellule, l'intérieur devient verre
def plan_p7(n):
    monde((0.004, 0.006, 0.012), 1.0)
    random.seed(12)
    # la cellule : une grande sphère translucide qui se transforme en verre
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=96, ring_count=48, location=(0, 0, 0))
    cel = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("Membrane")
    nn, ll = _noeuds(m)
    b = nn["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.75, 0.55, 1)
    b.inputs["Transmission Weight"].default_value = 0.85
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["IOR"].default_value = 1.35
    b.inputs["Transmission Dispersion Scale"].default_value = 0.0
    rug = b.inputs["Roughness"]
    cle_val(rug, 0.35, 1)
    cle_val(rug, 0.35, int(n * 0.35))
    cle_val(rug, 0.02, int(n * 0.8))
    ior = b.inputs["IOR"]
    cle_val(ior, 1.33, int(n * 0.35))
    cle_val(ior, 1.52, int(n * 0.8))
    col = b.inputs["Base Color"]
    cle_val(col, (0.95, 0.75, 0.55, 1), int(n * 0.35))
    cle_val(col, (0.82, 0.93, 1.0, 1), int(n * 0.8))
    disp = b.inputs["Transmission Dispersion Scale"]
    cle_val(disp, 0.0, int(n * 0.35))
    cle_val(disp, 0.8, int(n * 0.8))
    cel.data.materials.append(m)
    # la cellule se contracte (elle perd son eau)
    cle(cel, "scale", Vector((1, 1, 1)), 1)
    cle(cel, "scale", Vector((0.78, 0.78, 0.78)), int(n * 0.75))
    # molécules : elles s'agitent, puis se figent en se serrant
    couleurs = [(0.95, 0.45, 0.25), (0.35, 0.65, 0.95), (0.98, 0.8, 0.3), (0.55, 0.85, 0.45), (0.85, 0.4, 0.75)]
    mats = [mat_simple(f"Mol{i}", c, 0.3, sss=0.3) for i, c in enumerate(couleurs)]
    for i in range(140):
        d = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized() * random.uniform(0.1, 0.8)
        r = random.uniform(0.03, 0.07)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=3, location=d)
        o = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        o.data.materials.append(random.choice(mats))
        for f in range(1, n + 1, 3):
            calme = max(0.0, 1 - (f / n) / 0.7)
            serre = 1 - 0.25 * min(1.0, f / (n * 0.75))
            pos = d * serre + Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))) * 0.025 * calme
            o.location = pos
            o.keyframe_insert("location", frame=f)
    # eau : petites sphères bleues qui sortent de la cellule
    me = mat_simple("H2O", (0.45, 0.75, 1.0), 0.1, emission=1.5)
    for i in range(70):
        d = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.022, subdivisions=2, location=d * random.uniform(0.2, 0.9))
        o = bpy.context.active_object
        o.data.materials.append(me)
        depart = random.randint(1, int(n * 0.5))
        cle(o, "location", o.location.copy(), depart, "LINEAR")
        cle(o, "location", d * random.uniform(2.2, 3.0), depart + int(n * 0.35), "LINEAR")
    cam, vise = camera((0, -3.1, 0.6), (0, 0, 0), focale=50)
    cle(cam, "location", Vector((0.0, -3.1, 0.6)), 1)
    cle(cam, "location", Vector((0.9, -2.3, 0.4)), n)
    lumiere("Cle", "AREA", (-2, -1.5, 2.5), 500, (1, 0.9, 0.8), 2, vise)
    lumiere("Contre", "AREA", (1.5, 2.5, 1.0), 700, (0.55, 0.75, 1.0), 2, vise)
    lumiere("Bas", "POINT", (0, 0, -2.0), 150, (0.9, 0.6, 1.0), 0.5, vise)


def cle_val(entree, valeur, image):
    entree.default_value = valeur
    entree.keyframe_insert("default_value", frame=image)


# ----------------------------------------------------------------------------- P8 : les machines à protéines s'arrêtent
def plan_p8(n):
    monde((0.004, 0.005, 0.01), 1.0)
    random.seed(21)
    lueur = bpy.data.materials.new("Ribosome")
    nn, ll = _noeuds(lueur)
    b = nn["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.35, 0.55, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Subsurface Weight"].default_value = 0.4
    b.inputs["Emission Color"].default_value = (0.4, 0.7, 1.0, 1)
    em = b.inputs["Emission Strength"]
    cle_val(em, 3.0, 1)
    cle_val(em, 3.0, int(n * 0.3))
    cle_val(em, 0.0, int(n * 0.75))
    col = b.inputs["Base Color"]
    cle_val(col, (0.35, 0.55, 1.0, 1), int(n * 0.3))
    cle_val(col, (0.25, 0.26, 0.3, 1), int(n * 0.75))
    brin = mat_simple("Proteine", (1.0, 0.55, 0.25), 0.3, emission=1.2)
    for i in range(7):
        c = Vector((random.uniform(-1.1, 1.1), random.uniform(-0.6, 0.8), random.uniform(-1.6, 1.6)))
        # ribosome : deux lobes
        for (dz, r) in ((0.12, 0.2), (-0.1, 0.15)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c + Vector((0, 0, dz)))
            o = bpy.context.active_object
            o.scale = (1.15, 0.9, 0.85)
            bpy.ops.object.shade_smooth()
            o.data.materials.append(lueur)
            ro = random.uniform(0, 6)
            for f in (1, n):
                o.rotation_euler = (0, 0, ro + (0.6 if f == n else 0))
                o.keyframe_insert("rotation_euler", frame=f)
        # chaîne de protéine qui sort, puis s'arrête
        perles = []
        for k in range(14):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=c)
            p = bpy.context.active_object
            bpy.ops.object.shade_smooth()
            p.data.materials.append(brin)
            but = c + Vector((0.28 + 0.07 * k, 0.03 * math.sin(k), 0.06 * math.sin(k * 0.8)))
            depart = 1 + int(k * n * 0.03)
            cle(p, "location", c.copy(), depart, "LINEAR")
            cle(p, "location", but, min(int(n * 0.7), depart + int(n * 0.25)), "LINEAR")
    cam, vise = camera((0, -4.2, 0.2), (0, 0, 0), focale=45, flou=True, ouverture=3.5)
    cle(cam, "location", Vector((0.0, -4.2, 0.2)), 1)
    cle(cam, "location", Vector((0.4, -3.4, 0.3)), n)
    lumiere("Cle", "AREA", (-2, -2, 2), 300, (1, 0.9, 0.85), 3, vise)
    lumiere("Contre", "AREA", (2, 2.5, 1), 400, (0.5, 0.7, 1.0), 2, vise)


# ----------------------------------------------------------------------------- P9 : une goutte d'eau
def plan_p9(n):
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
    cam, vise = camera((1.90, -2.09, 0.50), (0.0, 0, 0.3), focale=44, flou=True, ouverture=0.45)
    vise.location = (0.0, 0, 0.3)
    lumieres_macro(vise, chaud=True)


# ----------------------------------------------------------------------------- P10 : il se réveille et repart
def plan_p10(n):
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
    cam, vise = camera((1.71, -2.38, 0.56), (0.2, 0, 0.18), focale=44, flou=True, ouverture=0.45)
    cle(cam, "location", Vector((1.71, -2.66, 0.56)), 1)
    cle(cam, "location", Vector((2.47, -2.56, 0.69)), n)
    vise.parent = t.obj
    vise.location = (0.1, 0, 0.18)
    lumieres_macro(vise)


PLANS = {f"p{i}": globals()[f"plan_p{i}"] for i in range(1, 11)}
