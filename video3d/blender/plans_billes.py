"""Vidéo « Quelle bille gagne ? » (série « Qui gagne ? ») : la courbe la plus rapide (brachistochrone) et la courbe
où tout arrive en même temps (tautochrone). Projets billes-fr et billes-en (même scène).

Version 2 (18/12/2026, demande de Maxime : meilleur angle, mesures, explications) : la physique, le minutage et la
caméra sont dans billes_calc.py (sans Blender), partagés avec les incrustations du montage (chronos, cotes, flèches de
vitesse, graphique) pour qu'elles tombent pile sur les billes.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import commun
from commun import IPS, camera, lumiere, mat_simple, monde, _noeuds
from billes_calc import (A, COUL_RVB, ECART_RAIL, L, PROF, R_RAIL, RB, RB_SUR_RAILS, T_BAS, THETA0, Piste, Temps,
                         camera_a, pistes, s_theta, tautochrone)

COUL = COUL_RVB


# ----------------------------------------------------------------------------- décor
def mat_bois(nom="Bois", clair=False):
    m = bpy.data.materials.new(nom)
    n, l = _noeuds(m)
    b = n["Principled BSDF"]
    tex = n.new("ShaderNodeTexWave")
    tex.wave_type = "BANDS"
    tex.inputs["Scale"].default_value = 2.5
    tex.inputs["Distortion"].default_value = 6.0
    tex.inputs["Detail"].default_value = 3.0
    rampe = n.new("ShaderNodeValToRGB")
    c0, c1 = ((0.55, 0.36, 0.20), (0.72, 0.50, 0.30)) if clair else ((0.36, 0.21, 0.11), (0.52, 0.33, 0.18))
    rampe.color_ramp.elements[0].color = (*c0, 1)
    rampe.color_ramp.elements[1].color = (*c1, 1)
    l.new(tex.outputs["Fac"], rampe.inputs["Fac"])
    l.new(rampe.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Coat Weight"].default_value = 0.3
    return m


def mat_bille(nom, couleur):
    """Plastique laqué de la couleur de la piste, avec une bande blanche (on voit la bille rouler)."""
    m = bpy.data.materials.new(nom)
    n, l = _noeuds(m)
    b = n["Principled BSDF"]
    coord = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    absz = n.new("ShaderNodeMath")
    absz.operation = "ABSOLUTE"
    seuil = n.new("ShaderNodeMath")
    seuil.operation = "LESS_THAN"
    seuil.inputs[1].default_value = 0.0055
    mel = n.new("ShaderNodeMix")
    mel.data_type = "RGBA"
    mel.inputs["A"].default_value = (*couleur, 1)
    mel.inputs["B"].default_value = (0.95, 0.95, 0.95, 1)
    l.new(coord.outputs["Object"], sep.inputs["Vector"])
    l.new(sep.outputs["Y"], absz.inputs[0])
    l.new(absz.outputs[0], seuil.inputs[0])
    l.new(seuil.outputs[0], mel.inputs["Factor"])
    l.new(mel.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.05
    return m


def tube(points, rayon, mat, nom):
    """Tube lisse le long d'une liste de points 3D (courbe de Bézier épaissie)."""
    cu = bpy.data.curves.new(nom, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = rayon
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for i, p in enumerate(points):
        sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(nom, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(mat)
    return o


def boite(nom, centre, taille, mat, biseau=0.004):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centre)
    o = bpy.context.active_object
    o.name = nom
    o.scale = taille
    bpy.ops.object.transform_apply(scale=True)
    if biseau:
        mod = o.modifiers.new("Biseau", "BEVEL")
        mod.width = biseau
        mod.segments = 3
    o.data.materials.append(mat)
    return o


def cylindre(nom, p0, p1, rayon, mat):
    p0, p1 = Vector(p0), Vector(p1)
    bpy.ops.mesh.primitive_cylinder_add(radius=rayon, depth=(p1 - p0).length, location=(p0 + p1) / 2, vertices=20)
    o = bpy.context.active_object
    o.name = nom
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (p1 - p0).to_track_quat("Z", "Y")
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def decor():
    """Studio clair (fond gris-bleu chaud), planche en bois, éclairage doux de trois côtés."""
    monde((0.45, 0.58, 0.85), 0.22)
    sol = mat_simple("Sol", (0.80, 0.82, 0.86), rugosite=0.6)
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.12))
    bpy.context.active_object.data.materials.append(sol)
    # fond courbe (cyclo) : un grand cylindre vu de l'intérieur derrière la scène
    bpy.ops.mesh.primitive_cylinder_add(radius=6, depth=12, location=(0, 6.5, 2), vertices=64)
    cyc = bpy.context.active_object
    cyc.data.materials.append(mat_simple("Fond", (0.42, 0.62, 0.92), rugosite=0.9))
    bpy.ops.object.shade_smooth()
    boite("Planche", (0, 0, -0.10), (L + 0.40, 0.78, 0.04), mat_bois("Planche"))
    cle_l = lumiere("Cle", "AREA", (-1.2, -1.4, 1.9), 70, (1.0, 0.95, 0.88), taille=1.6)
    cle_l.rotation_euler = (math.radians(50), 0, math.radians(-40))
    rem = lumiere("Remplissage", "AREA", (1.6, -1.2, 0.8), 25, (0.85, 0.92, 1.0), taille=2.0)
    rem.rotation_euler = (math.radians(65), 0, math.radians(50))
    con = lumiere("Contre", "AREA", (0.3, 1.2, 1.6), 40, (1.0, 0.9, 0.8), taille=1.2)
    con.rotation_euler = (math.radians(-40), 0, math.radians(170))


def construire_piste(p, mat_rail, mat_pied):
    pts = [(float(x), 0.0, float(z)) for x, z in zip(p.x[::40], p.z[::40])] + [(float(p.x[-1]), 0.0, float(p.z[-1]))]
    for k, dy in enumerate((-ECART_RAIL, ECART_RAIL)):
        tube([(x, p.y + dy, z) for x, _, z in pts], R_RAIL, mat_rail, f"Rail{p.sorte}{k}")
    # pieds : tiges verticales jusqu'à la planche
    for s in np.linspace(0.04, p.s[-1] - 0.02, 7):
        x, z = p.point(s, -R_RAIL)
        cylindre(f"Pied{p.sorte}", (x, p.y, -0.08), (x, p.y, z - 0.002), 0.0035, mat_pied)
    # butée en feutre à l'arrivée et petit socle au départ
    xa, za = p.point(p.s[-1])
    boite(f"Butee{p.sorte}", (xa + 0.035, p.y, za + 0.02), (0.03, 0.05, 0.05), mat_simple("Feutre", (0.12, 0.12, 0.14), 0.9))


def bille(nom, couleur):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=RB, segments=48, ring_count=24)
    o = bpy.context.active_object
    o.name = nom
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat_bille(f"Mat{nom}", couleur))
    o.rotation_mode = "XYZ"
    return o


def poser(o, piste, s, image):
    o.location = piste.centre_bille(s)
    o.rotation_euler = (0, s / RB, 0)                 # elle roule : un tour tous les 2·pi·R
    o.keyframe_insert("location", frame=image)
    o.keyframe_insert("rotation_euler", frame=image)


def lineaire():
    for o in bpy.data.objects:
        for fc in commun._courbes(o):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


# ----------------------------------------------------------------------------- les plans
TEMPS = None


def temps():
    global TEMPS
    if TEMPS is None:
        TEMPS = Temps(commun.CALAGE)
    return TEMPS


def t_image(f):
    """Temps (s, depuis le début de la vidéo) de l'image f du plan en cours."""
    d0, _ = commun.debut_plan()
    return d0 + (f - 1) / IPS


def poser_camera(n):
    """Caméra du plan, image par image, exactement comme billes_calc.camera_a (utilisée par les incrustations)."""
    d0, D = commun.debut_plan()
    pos, cible, f = camera_a(commun.PLAN, 0.0)
    c, vise = camera(pos, cible, focale=f)
    for img in range(1, n + 1):
        pos, cible, f = camera_a(commun.PLAN, (img - 1) / IPS / D)
        c.location = pos
        vise.location = cible
        c.data.lens = f
        c.keyframe_insert("location", frame=img)
        vise.keyframe_insert("location", frame=img)
        c.data.keyframe_insert("lens", frame=img)
    return c


def scene_course():
    decor()
    P = pistes()
    mat_pied = mat_simple("Pied", (0.75, 0.76, 0.78), 0.3, metal=1.0)
    billes = {}
    for k, p in P.items():
        construire_piste(p, mat_simple(f"Rail{k}", COUL[k], 0.25, metal=0.8), mat_pied)
        billes[k] = bille(f"Bille{k}", COUL[k])
    return P, billes


def plan_attente(n):
    """p1 : les trois billes attendent au départ (léger travelling avant)."""
    P, billes = scene_course()
    for k, p in P.items():
        for f in (1, n):
            poser(billes[k], p, 0.0, f)
    poser_camera(n)
    lineaire()


def plan_course(n):
    """p2 et p3 : la course au ralenti, en temps global (elle continue d'un plan à l'autre)."""
    P, billes = scene_course()
    T = temps()
    for f in range(1, n + 1):
        tau = T.tau_course(t_image(f))
        for k, p in P.items():
            poser(billes[k], p, p.abscisse(tau), f)
    poser_camera(n)
    lineaire()


def plan_rejeu(n):
    """p4 : la course rejouée, avec une traînée derrière chaque bille (les flèches de vitesse sont au montage)."""
    P, billes = scene_course()
    T = temps()
    traces = {}
    for k in P:
        traces[k] = []
        for j in range(1, 9):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=RB * (0.85 - 0.07 * j), segments=24, ring_count=12)
            g = bpy.context.active_object
            mg = mat_simple(f"Trace{k}{j}", COUL[k], 0.3, emission=2.0 * (1 - j / 9))
            mg.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.45 * (1 - j / 9)
            g.data.materials.append(mg)
            traces[k].append(g)
    for f in range(1, n + 1):
        tau = T.tau_replay(t_image(f))
        for k, p in P.items():
            poser(billes[k], p, p.abscisse(tau), f)
            for j, g in enumerate(traces[k], 1):
                g.location = p.centre_bille(p.abscisse(tau - 0.022 * j))
                g.keyframe_insert("location", frame=f)
    poser_camera(n)
    lineaire()


def scene_tautochrone():
    """Trois pistes en cycloïde identiques ; billes posées à trois hauteurs différentes."""
    decor()
    mat_pied = mat_simple("Pied", (0.75, 0.76, 0.78), 0.3, metal=1.0)
    P = {k: Piste("B", PROF[k]) for k in "ABC"}
    for k, p in P.items():
        p.sorte = k
        construire_piste(p, mat_simple(f"Rail{k}", COUL[k], 0.25, metal=0.8), mat_pied)
    billes = {k: bille(f"Bille{k}", COUL[k]) for k in P}
    return P, billes


def plan_tauto_attente(n):
    """p5 : sur trois cycloïdes identiques, trois billes à trois hauteurs différentes."""
    P, billes = scene_tautochrone()
    for k, p in P.items():
        for f in (1, n):
            poser(billes[k], p, s_theta(THETA0[k]), f)
    poser_camera(n)
    lineaire()


def plan_tauto(n):
    """p6 : on les lâche… elles arrivent ensemble. La caméra revient au cadrage du début (boucle)."""
    P, billes = scene_tautochrone()
    T = temps()
    for f in range(1, n + 1):
        tau = T.tau_tauto(t_image(f))
        for k, p in P.items():
            poser(billes[k], p, s_theta(tautochrone(THETA0[k], tau)), f)
    k_lent, t0 = T.ralenti_tauto()
    d0, _ = commun.debut_plan()
    img = int(round((t0 + T_BAS * k_lent - d0) * IPS)) + 1
    xa, za = P["B"].point(P["B"].s[-1])
    lum = lumiere("Eclair", "POINT", (xa, -0.35, za + 0.15), 0, (1, 1, 0.9), taille=0.1)
    for f, e in ((img - 1, 0), (img + 1, 60), (img + 12, 0)):
        lum.data.energy = e
        lum.data.keyframe_insert("energy", frame=max(1, f))
    poser_camera(n)
    lineaire()


PLANS = {"p1": plan_attente, "p2": plan_course, "p3": plan_course, "p4": plan_rejeu, "p5": plan_tauto_attente,
         "p6": plan_tauto}
