"""Vidéo « Quelle bille gagne ? » (série « Qui gagne ? », 17/12/2026) : la courbe la plus rapide (brachistochrone)
et la courbe où tout arrive en même temps (tautochrone). Projets billes-fr et billes-en (même scène, LANGUE).

La physique est calculée ici, exactement : bille pleine qui roule sans glisser (g' = 5/7 g), sans frottement.
Le mouvement est posé image par image (clés linéaires) ; la course continue d'un plan à l'autre grâce au calage
(commun.debut_plan). Le texte à l'écran (titre, choix A/B/C, « ralenti ») est ajouté au montage (script.json).

Repère Blender : x vers la droite, z vers le haut, y = profondeur (la caméra regarde vers +y).
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import commun
from commun import IPS, camera, cle, lumiere, mat_simple, monde, _noeuds

G = 9.81 * 5 / 7                 # bille pleine qui roule : l'énergie se partage entre avancer et tourner
H = 0.50                         # dénivelé entre départ et arrivée (m)
L = math.pi / 2 * H              # largeur : la cycloïde finit exactement à son point le plus bas
R_CYC = H / 2                    # rayon du cercle qui engendre la cycloïde
A = (-L / 2, 0.62)               # départ (x, z)
RB = 0.032                       # rayon des billes
ECART_RAIL = 0.017               # demi-écart entre les deux rails d'une piste
R_RAIL = 0.0055
PROF = (0.20, 0.0, -0.20)        # profondeur des 3 pistes : A droite (devant), B courbe, C plongée (derrière)
COUL = {"A": (0.95, 0.16, 0.14), "B": (1.0, 0.72, 0.05), "C": (0.10, 0.75, 0.30)}
T_DEPART = 0.15                  # la barrière s'ouvre 0,15 s après le début du plan p2
N = 4000


# ----------------------------------------------------------------------------- les pistes et leur physique
def _chemin(sorte):
    u = np.linspace(0, 1, N)
    if sorte == "A":                                   # ligne droite
        x, z = L * u, -H * u
    elif sorte == "B":                                 # cycloïde (brachistochrone)
        th = np.pi * u
        x, z = R_CYC * (th - np.sin(th)), -R_CYC * (1 - np.cos(th))
    else:                                              # plongée : descend sous l'arrivée puis remonte
        x, z = L * u, -H * u - 0.35 * np.sin(np.pi * u)
    return x + A[0], z + A[1]


class Piste:
    def __init__(self, sorte, y):
        self.sorte, self.y = sorte, y
        self.x, self.z = _chemin(sorte)
        ds = np.hypot(np.diff(self.x), np.diff(self.z))
        self.s = np.concatenate([[0], np.cumsum(ds)])
        chute = A[1] - (self.z[:-1] + self.z[1:]) / 2
        v = np.sqrt(2 * G * np.maximum(chute, 1e-9))
        self.t = np.concatenate([[0], np.cumsum(ds / v)])        # temps d'arrivée à chaque point (départ arrêté)
        self.duree = float(self.t[-1])
        tx, tz = np.gradient(self.x), np.gradient(self.z)
        n = np.hypot(tx, tz)
        self.nx, self.nz = -tz / n, tx / n                        # normale vers le haut (tangente tournée de 90°)

    def point(self, s, decal=0.0):
        """Point de la ligne des rails à l'abscisse curviligne s, décalé le long de la normale."""
        s = min(max(s, 0.0), self.s[-1])
        x = np.interp(s, self.s, self.x) + decal * np.interp(s, self.s, self.nx)
        z = np.interp(s, self.s, self.z) + decal * np.interp(s, self.s, self.nz)
        return x, z

    def abscisse(self, tau):
        """Abscisse curviligne de la bille au temps physique tau (s) après le départ."""
        if tau <= 0:
            return 0.0
        return float(np.interp(tau, self.t, self.s))


def tautochrone(theta0, tau):
    """Bille lâchée sur la cycloïde au paramètre theta0 : position (theta) au temps tau.
    Abscisse depuis le bas s = 4 r cos(theta/2), mouvement s(t) = s0 cos(w t), w = sqrt(g / 4r) :
    elle atteint le bas au bout de pi·sqrt(r/g), d'où qu'elle parte."""
    w = math.sqrt(G / (4 * R_CYC))
    s0 = 4 * R_CYC * math.cos(theta0 / 2)
    t_bas = math.pi / (2 * w)
    s = s0 * math.cos(w * min(max(tau, 0.0), t_bas))
    return 2 * math.acos(max(-1.0, min(1.0, s / (4 * R_CYC))))


T_BAS = math.pi * math.sqrt(R_CYC / G)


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
    boite("Planche", (0, 0, -0.10), (L + 0.36, 0.62, 0.04), mat_bois("Planche"))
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
    x, z = piste.point(s, RB + R_RAIL * 0.4)
    o.location = (x, piste.y, z)
    o.rotation_euler = (0, s / RB, 0)                 # elle roule : un tour tous les 2·pi·R
    o.keyframe_insert("location", frame=image)
    o.keyframe_insert("rotation_euler", frame=image)


def lineaire():
    for o in bpy.data.objects:
        for fc in commun._courbes(o):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def badge(nom, texte, couleur, position, t_image):
    """Pastille ronde avec un chiffre (place à l'arrivée) qui apparaît en rebondissant."""
    bpy.ops.mesh.primitive_cylinder_add(radius=0.034, depth=0.008, location=position, vertices=48)
    d = bpy.context.active_object
    d.name = nom
    d.rotation_euler = (math.radians(90), 0, 0)
    d.data.materials.append(mat_simple(f"M{nom}", couleur, 0.3, emission=0.6))
    cu = bpy.data.curves.new(f"T{nom}", "FONT")
    cu.body = texte
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.size = 0.042
    cu.extrude = 0.002
    t = bpy.data.objects.new(f"T{nom}", cu)
    bpy.context.scene.collection.objects.link(t)
    t.parent = d
    t.location = (0, 0.006, 0)
    t.rotation_euler = (math.radians(-90), 0, 0)
    cu.materials.append(mat_simple(f"MT{nom}", (1, 1, 1), 0.4, emission=1.5))
    for f, e in ((t_image - 1, 0.001), (t_image, 0.001), (t_image + 4, 1.25), (t_image + 7, 1.0)):
        d.scale = (e, e, e)
        d.keyframe_insert("scale", frame=max(1, f))
    return d


# ----------------------------------------------------------------------------- caméra commune
def cam(n, depart=(0.05, -1.55, 0.55), arrivee=None, cible=(0.0, 0.0, 0.30), focale=30):
    c, v = camera(depart, cible, focale=focale)
    if arrivee:
        cle(c, "location", Vector(depart), 1)
        cle(c, "location", Vector(arrivee), n)
    return c


CAM_LARGE, CIBLE = (0.03, -1.52, 0.93), (0.0, 0.0, 0.26)


def pistes():
    return {k: Piste(k, y) for k, y in zip("ABC", PROF)}


def scene_course(n, t_course=None, trainees=False):
    """Les trois pistes et leurs billes. t_course(image) = temps physique de la course pour cette image."""
    decor()
    P = pistes()
    mat_pied = mat_simple("Pied", (0.75, 0.76, 0.78), 0.3, metal=1.0)
    billes = {}
    for k, p in P.items():
        construire_piste(p, mat_simple(f"Rail{k}", COUL[k], 0.25, metal=0.8), mat_pied)
        billes[k] = bille(f"Bille{k}", COUL[k])
    return P, billes, None


# ----------------------------------------------------------------------------- les plans
def _temps(image):
    d0, _ = commun.debut_plan()
    return d0 + (image - 1) / IPS


def _ralenti():
    """Facteur de ralenti : la courbe (B) arrive pile à la fin du plan p2."""
    d2, D2 = commun.debut_plan("p2")
    return max(1.0, (D2 - T_DEPART - 0.1) / Piste("B", 0).duree), d2


def plan_p1(n):
    """« Trois billes, même départ, même arrivée. Laquelle gagne ? » : les billes attendent derrière la barrière."""
    P, billes, _ = scene_course(n)
    for k, p in P.items():
        for f in (1, n):
            poser(billes[k], p, 0.0, f)
    cam(n, (0.05, -1.66, 1.00), CAM_LARGE, cible=CIBLE)
    lineaire()


def plan_p2(n, suite=False):
    """La course, au ralenti (elle continue dans p3)."""
    P, billes, barre = scene_course(n)
    k_lent, d2 = _ralenti()
    for f in range(1, n + 1):
        tau = (_temps(f) - d2 - T_DEPART) / k_lent
        for k, p in P.items():
            poser(billes[k], p, p.abscisse(tau), f)
    if suite:                              # on s'approche de l'arrivée
        cam(n, CAM_LARGE, (0.20, -1.05, 0.62), cible=(0.16, 0.0, 0.16), focale=32)
    else:
        cam(n, CAM_LARGE, CAM_LARGE, cible=CIBLE)
    lineaire()


def plan_p3(n):
    """« …c'est la courbe ! Pourtant, elle est plus longue que la ligne droite. » : arrivées et pastilles."""
    plan_p2(n, suite=True)


def plan_p4(n):
    """« Elle plonge tout de suite : la bille prend de la vitesse plus tôt. » : la course rejouée avec des traînées."""
    P, billes, _ = scene_course(n)
    _, D = commun.debut_plan()
    k_lent = max(1.0, (D - 0.3) / Piste("B", 0).duree * 0.9)
    ghosts = {}
    for k in P:
        ghosts[k] = []
        for j in range(1, 9):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=RB * (0.85 - 0.07 * j), segments=24, ring_count=12)
            g = bpy.context.active_object
            mg = mat_simple(f"Trace{k}{j}", COUL[k], 0.3, emission=2.0 * (1 - j / 9))
            b = mg.node_tree.nodes["Principled BSDF"]
            b.inputs["Alpha"].default_value = 0.45 * (1 - j / 9)
            g.data.materials.append(mg)
            ghosts[k].append(g)
    for f in range(1, n + 1):
        tau = ((f - 1) / IPS - 0.15) / k_lent
        for k, p in P.items():
            poser(billes[k], p, p.abscisse(tau), f)
            for j, g in enumerate(ghosts[k], 1):
                x, z = p.point(p.abscisse(tau - 0.022 * j), RB + R_RAIL * 0.4)
                g.location = (x, p.y, z)
                g.keyframe_insert("location", frame=f)
    cam(n, (-0.10, -1.30, 0.80), (0.00, -1.38, 0.74), cible=(-0.06, 0.0, 0.30), focale=32)
    lineaire()


def scene_tautochrone():
    """Trois pistes en cycloïde identiques ; billes posées à trois hauteurs différentes."""
    decor()
    mat_pied = mat_simple("Pied", (0.75, 0.76, 0.78), 0.3, metal=1.0)
    P = {k: Piste("B", y) for k, y in zip("ABC", PROF)}
    for k, p in P.items():
        p.sorte = k
        construire_piste(p, mat_simple(f"Rail{k}", COUL[k], 0.25, metal=0.8), mat_pied)
    billes = {k: bille(f"Bille{k}", COUL[k]) for k in P}
    return P, billes


THETA0 = {"A": 0.0, "B": 0.42 * math.pi, "C": 0.70 * math.pi}


def _s_theta(theta):
    """Abscisse curviligne depuis le départ de la cycloïde pour le paramètre theta."""
    return 4 * R_CYC * (1 - math.cos(theta / 2))


def plan_p5(n):
    """« Et le plus fou : sur cette courbe, lâche trois billes de hauteurs différentes… »"""
    P, billes = scene_tautochrone()
    for k, p in P.items():
        for f in (1, n):
            poser(billes[k], p, _s_theta(THETA0[k]), f)
    cam(n, (0.05, -1.66, 1.00), CAM_LARGE, cible=CIBLE)
    lineaire()


def plan_p6(n):
    """« …elles arrivent toutes en même temps. Alors, tu avais parié sur laquelle ? » puis retour au début (boucle)."""
    P, billes = scene_tautochrone()
    _, D = commun.debut_plan()
    k_lent = max(1.0, min(6.0, (D * 0.45) / T_BAS))
    t_lacher = 0.1
    for f in range(1, n + 1):
        tau = ((f - 1) / IPS - t_lacher) / k_lent
        for k, p in P.items():
            poser(billes[k], p, _s_theta(tautochrone(THETA0[k], tau)), f)
    # éclair blanc à l'arrivée commune
    img = int(round((t_lacher + T_BAS * k_lent) * IPS)) + 1
    xa, za = P["B"].point(P["B"].s[-1])
    lum = lumiere("Eclair", "POINT", (xa, -0.25, za + 0.15), 0, (1, 1, 0.9), taille=0.1)
    for f, e in ((img - 1, 0), (img + 1, 60), (img + 12, 0)):
        lum.data.energy = e
        lum.data.keyframe_insert("energy", frame=max(1, f))
    cam(n, CAM_LARGE, (0.05, -1.66, 1.00), cible=CIBLE)
    lineaire()


PLANS = {"p1": plan_p1, "p2": plan_p2, "p3": plan_p3, "p4": plan_p4, "p5": plan_p5, "p6": plan_p6}
