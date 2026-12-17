"""Vidéo « Les pendules qui dansent » (série « Qui gagne ? », 17/12/2026). Projets pendules-fr et pendules-en.

15 pendules indépendants. Le pendule n fait exactement N0 + n allers-retours pendant toute la vidéo (durée G) :
période T_n = G / (N0 + n), longueur l_n = g·(T_n / 2π)². Ils sont donc tous réalignés à la dernière image,
qui est identique à la première : la vidéo boucle parfaitement. Petits angles : theta = theta0·cos(2π t / T_n).
Le temps est celui de la vidéo entière (commun.debut_plan), pas celui du plan : le mouvement ne saute jamais.
"""
import colorsys
import math

import bpy
from mathutils import Vector

import commun
from commun import IPS, camera, lumiere, mat_simple, monde, _noeuds

NB, N0 = 15, 30
ECART = 0.034                  # distance entre deux pendules le long de la poutre (m)
R_BOULE = 0.0115
Z_POUTRE = 0.20
D_LACHER = 0.022               # tous lâchés du même plan : même écart sur le côté (comme les vrais montages)


def duree_video():
    if commun.CALAGE:
        return commun.CALAGE["total_images"] / commun.CALAGE["ips"]
    return 20.0


def longueur(n, G):
    return 9.81 * (G / (N0 + n) / (2 * math.pi)) ** 2


def angle(n, t, G):
    th0 = math.asin(D_LACHER / longueur(n, G))
    return th0 * math.cos(2 * math.pi * (N0 + n) * t / G)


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
    rampe.color_ramp.elements[0].color = (0.30, 0.17, 0.08, 1)
    rampe.color_ramp.elements[1].color = (0.50, 0.31, 0.16, 1)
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


def scene(n_images):
    G = duree_video()
    t0, _ = commun.debut_plan()
    monde((0.98, 0.90, 0.80), 0.25)
    # fond chaud et clair, sol mat
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(mat_simple("Sol", (0.92, 0.86, 0.78), 0.7))
    bpy.ops.mesh.primitive_cylinder_add(radius=5, depth=10, location=(0, 5.5, 2), vertices=64)
    bpy.context.active_object.data.materials.append(mat_simple("Fond", (0.98, 0.84, 0.66), 0.9))
    bpy.ops.object.shade_smooth()
    bois = mat_bois()
    metal = mat_simple("Metal", (0.8, 0.8, 0.82), 0.25, metal=1.0)
    fil = mat_simple("Fil", (0.12, 0.12, 0.12), 0.5)
    long_poutre = (NB - 1) * ECART + 0.12
    # portique : une tige fine en métal (vue du dessus, elle ne cache pas les boules) + deux montants + socle blanc
    cylindre((-long_poutre / 2, 0, Z_POUTRE), (long_poutre / 2, 0, Z_POUTRE), 0.0032, metal, "Tige")
    # la tige continue vers la caméra : le montant du bout le plus proche reste hors de l'image
    cylindre((long_poutre / 2, 0, Z_POUTRE), (0.75, 0, Z_POUTRE), 0.0032, metal, "Tige2")
    for xm in (-long_poutre / 2, 0.75):
        cylindre((xm, 0, 0.0), (xm, 0, Z_POUTRE + 0.004), 0.006, metal, "Montant")
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.01))
    s = bpy.context.active_object
    s.scale = (long_poutre + 0.08, 0.20, 0.02)
    mod = s.modifiers.new("Biseau", "BEVEL")
    mod.width, mod.segments = 0.006, 3
    s.data.materials.append(mat_simple("Socle", (0.07, 0.08, 0.11), 0.45))
    # les pendules : un pivot (vide) qui tourne autour de l'axe x, la boule et deux fils (suspension en V)
    pivots = []
    for k in range(NB):
        lk = longueur(k, G)
        x = -long_poutre / 2 + 0.06 + k * ECART
        piv = bpy.data.objects.new(f"Pivot{k}", None)
        bpy.context.scene.collection.objects.link(piv)
        piv.location = (x, 0, Z_POUTRE)
        piv.rotation_mode = "XYZ"
        coul = colorsys.hsv_to_rgb(k / NB * 0.85, 1.0, 0.85)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=R_BOULE, segments=40, ring_count=20, location=(0, 0, -lk))
        b = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        b.data.materials.append(mat_boule(f"Boule{k}", coul))
        b.parent = piv
        for dx in (-0.010, 0.010):
            f = cylindre((dx, 0, 0), (0, 0, -lk + R_BOULE * 0.5), 0.0005, fil, f"Fil{k}")
            f.parent = piv
        pivots.append(piv)
    for f in range(1, n_images + 1):
        t = t0 + (f - 1) / IPS
        for k, piv in enumerate(pivots):
            piv.rotation_euler = (angle(k, t, G), 0, 0)
            piv.keyframe_insert("rotation_euler", frame=f)
    # lumières douces
    l1 = lumiere("Cle", "AREA", (-0.6, -0.8, 1.2), 45, (1.0, 0.95, 0.88), taille=1.4)
    l1.rotation_euler = (math.radians(45), 0, math.radians(-40))
    l2 = lumiere("Remplissage", "AREA", (1.2, -0.8, 0.7), 18, (0.88, 0.93, 1.0), taille=1.6)
    l2.rotation_euler = (math.radians(65), 0, math.radians(55))
    l3 = lumiere("Contre", "AREA", (0.2, 1.0, 1.2), 30, (1.0, 0.85, 0.7), taille=1.0)
    l3.rotation_euler = (math.radians(-45), 0, math.radians(175))
    # caméra : au-dessus du bout de la poutre, qui regarde le long des pendules (la poutre monte dans l'image, les
    # boules oscillent de gauche à droite : la vague se lit comme un serpent). Léger va-et-vient qui revient au départ.
    c, vise = camera((0.50, 0.0, 0.46), (-0.04, 0.0, 0.10), focale=32)
    for f in range(1, n_images + 1):
        t = t0 + (f - 1) / IPS
        u = 2 * math.pi * t / G
        c.location = (0.50 - 0.03 * math.sin(u), 0.07 * math.sin(u), 0.46 + 0.02 * math.sin(2 * u))
        c.keyframe_insert("location", frame=f)
    for o in bpy.data.objects:
        for fc in commun._courbes(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


PLANS = {f"p{i}": scene for i in range(1, 8)}
