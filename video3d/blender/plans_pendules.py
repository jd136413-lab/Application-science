"""Vidéo « Les pendules qui dansent ». Projets pendules-fr et pendules-en.

Version 2 (18/12/2026, demande de Maxime : meilleur angle, mesures, explications) : pendules plus grands et plus
amples, vue de trois quarts pour l'accroche puis vue de dessus (rangée verticale) où le montage incruste les longueurs
et les compteurs d'allers-retours. Physique et caméras dans pendules_calc.py (partagé avec les incrustations).
"""
import math

import bpy
from mathutils import Matrix, Vector

import commun
from commun import IPS, camera, lumiere, mat_simple, monde, _noeuds
import pendules_calc as pc
from vue import repere


def mat_boule(nom, couleur):
    m = bpy.data.materials.new(nom)
    n, _ = _noeuds(m)
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*couleur, 1)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.03
    b.inputs["Specular IOR Level"].default_value = 0.7
    return m


def mat_bois():
    m = bpy.data.materials.new("Bois")
    n, l = _noeuds(m)
    b = n["Principled BSDF"]
    tex = n.new("ShaderNodeTexWave")
    tex.inputs["Scale"].default_value = 3.0
    tex.inputs["Distortion"].default_value = 7.0
    rampe = n.new("ShaderNodeValToRGB")
    rampe.color_ramp.elements[0].color = (0.10, 0.055, 0.03, 1)
    rampe.color_ramp.elements[1].color = (0.20, 0.11, 0.055, 1)
    l.new(tex.outputs["Fac"], rampe.inputs["Fac"])
    l.new(rampe.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Coat Weight"].default_value = 0.4
    return m


def cylindre(p0, p1, rayon, mat, nom):
    p0, p1 = Vector(p0), Vector(p1)
    bpy.ops.mesh.primitive_cylinder_add(radius=rayon, depth=(p1 - p0).length, location=(p0 + p1) / 2, vertices=12)
    o = bpy.context.active_object
    o.name = nom
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (p1 - p0).to_track_quat("Z", "Y")
    o.data.materials.append(mat)
    return o


def poser_camera(n):
    d0, D = commun.debut_plan()
    pos, cible, f, haut = pc.camera_a(commun.PLAN, 0.0)
    c, vise = camera(pos, cible, focale=f)
    c.constraints.clear()
    c.rotation_mode = "QUATERNION"
    for img in range(1, n + 1):
        pos, cible, f, haut = pc.camera_a(commun.PLAN, (img - 1) / IPS / D)
        av, dr, hi = repere(pos, cible, haut)
        m = Matrix((dr, hi, tuple(-a for a in av))).transposed()
        c.location = pos
        c.rotation_quaternion = m.to_quaternion()
        c.data.lens = f
        c.keyframe_insert("location", frame=img)
        c.keyframe_insert("rotation_quaternion", frame=img)
        c.data.keyframe_insert("lens", frame=img)


def scene(n_images):
    G = pc.duree(commun.CALAGE)
    t0, _ = commun.debut_plan()
    monde((0.98, 0.92, 0.84), 0.25)
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(mat_simple("Sol", (0.90, 0.84, 0.76), 0.7))
    bpy.ops.mesh.primitive_cylinder_add(radius=6, depth=12, location=(0, 6.5, 2), vertices=64)
    bpy.context.active_object.data.materials.append(mat_simple("Fond", (0.97, 0.82, 0.64), 0.9))
    bpy.ops.object.shade_smooth()
    metal = mat_simple("Metal", (0.8, 0.8, 0.82), 0.25, metal=1.0)
    fil = mat_simple("Fil", (0.10, 0.10, 0.10), 0.5)
    demi = (pc.NB - 1) / 2 * pc.ECART + 0.06
    # portique : poutre en métal, deux montants, socle en bois sombre
    cylindre((-demi, 0, pc.Z_POUTRE), (demi, 0, pc.Z_POUTRE), 0.006, metal, "Poutre")
    for xm in (-demi, demi):
        cylindre((xm, 0, 0.03), (xm, 0, pc.Z_POUTRE + 0.006), 0.009, metal, "Montant")
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.015))
    so = bpy.context.active_object
    so.scale = (2 * demi + 0.12, 0.34, 0.03)
    mod = so.modifiers.new("Biseau", "BEVEL")
    mod.width, mod.segments = 0.008, 3
    so.data.materials.append(mat_bois())
    pivots = []
    for k in range(pc.NB):
        lk = pc.longueur(k, G)
        piv = bpy.data.objects.new(f"Pivot{k}", None)
        bpy.context.scene.collection.objects.link(piv)
        piv.location = (pc.x_pivot(k), 0, pc.Z_POUTRE)
        piv.rotation_mode = "XYZ"
        bpy.ops.mesh.primitive_uv_sphere_add(radius=pc.R_BOULE, segments=40, ring_count=20, location=(0, 0, -lk))
        b = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        b.data.materials.append(mat_boule(f"Boule{k}", pc.couleur(k)))
        b.parent = piv
        for dx in (-0.018, 0.018):                        # suspension en V : balancement dans un seul plan
            f = cylindre((dx, 0, 0), (0, 0, -lk + pc.R_BOULE * 0.5), 0.0006, fil, f"Fil{k}")
            f.parent = piv
        pivots.append(piv)
    for f in range(1, n_images + 1):
        t = t0 + (f - 1) / IPS
        for k, piv in enumerate(pivots):
            piv.rotation_euler = (pc.angle(k, t, G), 0, 0)
            piv.keyframe_insert("rotation_euler", frame=f)
    l1 = lumiere("Cle", "AREA", (-0.8, -1.0, 1.8), 70, (1.0, 0.95, 0.88), taille=1.6)
    l1.rotation_euler = (math.radians(35), 0, math.radians(-40))
    l2 = lumiere("Remplissage", "AREA", (1.4, -1.0, 1.0), 25, (0.88, 0.93, 1.0), taille=1.8)
    l2.rotation_euler = (math.radians(60), 0, math.radians(55))
    l3 = lumiere("Dessus", "AREA", (0.0, 0.2, 2.6), 45, (1.0, 0.97, 0.92), taille=1.5)
    poser_camera(n_images)
    for o in bpy.data.objects:
        for fc in commun._courbes(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


PLANS = {f"p{i}": scene for i in range(1, 8)}
