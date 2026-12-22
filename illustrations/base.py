"""Atelier des illustrations d'éléments (Blender, rendu Cycles, gratuit)."""
import bpy, math, os, random, sys
from mathutils import Vector, Matrix, noise, Euler
import numpy as np
L, H = 760, 1034
SORTIE = os.environ.get('SORTIE', '/tmp/illus')

def neuf(graine=1):
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(graine)

def monde(haut, milieu, bas, force=1.0):
    w = bpy.data.worlds.new('m'); bpy.context.scene.world = w; w.use_nodes = True; n = w.node_tree; n.nodes.clear()
    co = n.nodes.new('ShaderNodeTexCoord'); sp = n.nodes.new('ShaderNodeSeparateXYZ'); mr = n.nodes.new('ShaderNodeMapRange'); r = n.nodes.new('ShaderNodeValToRGB')
    mr.inputs[1].default_value = -1; bg = n.nodes.new('ShaderNodeBackground'); o = n.nodes.new('ShaderNodeOutputWorld')
    n.links.new(co.outputs['Generated'], sp.inputs[0]); n.links.new(sp.outputs[2], mr.inputs[0]); n.links.new(mr.outputs[0], r.inputs[0]); n.links.new(r.outputs[0], bg.inputs[0]); n.links.new(bg.outputs[0], o.inputs[0])
    e = r.color_ramp.elements; e[0].position = .40; e[0].color = (*bas, 1); e[1].position = .75; e[1].color = (*haut, 1); m = e.new(.52); m.color = (*milieu, 1)
    bg.inputs[1].default_value = force

def matiere(couleur=(.8,.8,.8), metal=0., rug=.4, em=None, fem=0., trans=0., ior=1.45, bump=0., echelle=8., brume=None, vernis=0., film=None, sss=0., var=None):
    m = bpy.data.materials.new('x'); m.use_nodes = True; t = m.node_tree; N = t.nodes; K = t.links
    b = N['Principled BSDF']; o = N['Material Output']; I = b.inputs
    I['Base Color'].default_value = (*couleur, 1); I['Metallic'].default_value = metal; I['Roughness'].default_value = rug; I['IOR'].default_value = ior
    I['Transmission Weight'].default_value = trans; I['Coat Weight'].default_value = vernis
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (1,.6,.4)
    if em: I['Emission Color'].default_value = (*em, 1); I['Emission Strength'].default_value = fem
    co = N.new('ShaderNodeTexCoord')
    if bump or var or film:
        no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = echelle; no.inputs['Detail'].default_value = 6; K.new(co.outputs['Object'], no.inputs['Vector'])
        if bump:
            bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .08; K.new(no.outputs[0], bu.inputs['Height']); K.new(bu.outputs[0], I['Normal'])
        if var:
            r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = (*couleur, 1); r.color_ramp.elements[1].color = (*var, 1); K.new(no.outputs[0], r.inputs[0]); K.new(r.outputs[0], I['Base Color'])
    s = b.outputs[0]
    if brume:                       # brume = (couleur, début, distance) : la couleur gagne avec l'éloignement, sans bruit
        c, d0, d1 = brume; cd = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = d0; mr.inputs[2].default_value = d1
        e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); mx = N.new('ShaderNodeMixShader'); K.new(cd.outputs['View Distance'], mr.inputs[0]); K.new(mr.outputs[0], mx.inputs[0]); K.new(s, mx.inputs[1]); K.new(e.outputs[0], mx.inputs[2]); s = mx.outputs[0]
    K.new(s, o.inputs[0]); return m

def lueur(c, f): 
    m = bpy.data.materials.new('e'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = f; o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0]); return m

def objet(verts, faces, m, lisse=False, nom='o'):
    me = bpy.data.meshes.new(nom); me.from_pydata(verts, [], faces); me.update(); o = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    if lisse: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    return o

def boule(p, r, m, sub=4, ech=(1,1,1), bosse=0., freq=1.5, lisse=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1, location=p); o = bpy.context.object; g = Vector((random.random()*50, random.random()*50, 0))
    if bosse:
        for v in o.data.vertices: v.co *= 1 + bosse*noise.fractal(v.co*freq+g, 1, 2, 5)
    o.scale = [r*k for k in ech]; o.data.materials.append(m)
    if lisse: bpy.ops.object.shade_smooth()
    return o

def cube(p, d, m, rot=(0,0,0), bis=0.):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p, rotation=rot); o = bpy.context.object; o.scale = d; o.data.materials.append(m)
    if bis:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = bis; b.segments = 2
    return o

def plan(p, d, m, rot=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=p, rotation=rot); o = bpy.context.object; o.scale = (*d, 1); o.data.materials.append(m); return o

def tube(pts, r, m, ferme=False, rayons=None, lisse=True):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = True
    s = c.splines.new('NURBS' if lisse else 'POLY'); s.points.add(len(pts)-1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = rayons[i] if rayons else 1
    s.use_cyclic_u = ferme
    if lisse: s.use_endpoint_u = True; s.order_u = 4; s.resolution_u = 8
    o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); c.materials.append(m); return o

def lampe(p, vers, taille, force, c=(1,1,1), cam=False):
    d = bpy.data.lights.new('l', 'AREA'); d.energy = force; d.color = c; d.shape = 'DISK'; d.size = taille; o = bpy.data.objects.new('l', d); o.location = p
    o.rotation_euler = (Vector(vers)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = cam; bpy.context.collection.objects.link(o); return o

def camera(p, vers, focale=50, flou=None, ouv=2.0):
    c = bpy.data.cameras.new('c'); c.lens = focale; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o = bpy.data.objects.new('c', c); o.location = p; o.rotation_euler = (Vector(vers)-Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
    if flou: c.dof.use_dof = True; c.dof.focus_distance = flou; c.dof.aperture_fstop = ouv

def rendu(nom, spp=96, k=1.0, exposition=0., sat=1.06, halo=.5, seuil=205):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True
    c.max_bounces = 16; c.transmission_bounces = 16; c.glossy_bounces = 5; c.diffuse_bounces = 3; c.sample_clamp_indirect = 6; c.caustics_refractive = False; c.caustics_reflective = False
    s.render.resolution_x = int(L*k); s.render.resolution_y = int(H*k); s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = exposition
    s.render.image_settings.file_format = 'PNG'; s.render.filepath = f'{SORTIE}/{nom}_brut.png'; bpy.ops.render.render(write_still=True)
    from PIL import Image, ImageFilter, ImageEnhance, ImageChops
    im = Image.open(s.render.filepath).convert('RGB'); w, h = im.size; q = im.resize((w//4, h//4), Image.BILINEAR)
    forts = q.point(lambda v: max(0, int((v-seuil)*255/(255-seuil)*.9+ (v*.12))))
    for r, f in ((3, halo), (12, halo*.8), (36, halo*.7)):
        g = forts.filter(ImageFilter.GaussianBlur(r*w/760)).resize((w, h), Image.BICUBIC).point(lambda v, f=f: int(v*f)); im = ImageChops.screen(im, g)
    im = ImageEnhance.Color(im).enhance(sat); im = im.filter(ImageFilter.UnsharpMask(1.2, 60, 2)); im.save(f'{SORTIE}/{nom}.jpg', quality=94)
