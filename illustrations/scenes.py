import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *

def etincelles(o, n, c=(1,.45,.08), f=40, v0=(2,5), ouvert=1.2, r=.010, haut=1.):
    ms = [lueur(c, f), lueur((1,.75,.35), f*1.6)]
    for _ in range(n):
        a = random.random()*2*math.pi; e = random.random()**.6*ouvert; v = random.uniform(*v0); d = Vector((math.sin(e)*math.cos(a), math.sin(e)*math.sin(a), math.cos(e)*haut))*v; t0 = random.random()*.9; dt = random.uniform(.04,.13)
        P = [Vector(o)+d*t+Vector((0,0,-4.9*t*t)) for t in np.linspace(t0, t0+dt, 5)]
        tube(P, r*random.uniform(.5,1.5), random.choice(ms), rayons=[.2,.7,1,.9,.3])

def mercure(creature=False):
    neuf(4); monde((.035,.02,.22), (1.0,.22,.20), (.12,.03,.22), 1.0)
    m = matiere((.86,.88,.92), 1, .035)
    # mare avec des ronds dans l'eau
    n = 260; R = 14; V = []; F = []
    for j in range(n):
        for i in range(n):
            x = (i/(n-1)-.5)*R*2; y = (j/(n-1))*30-6; d = math.hypot(x, y); z = .10*math.cos(d*5.2)*math.exp(-d*.34)*min(1, d/.8)+.05*noise.noise(Vector((x*.5, y*.5, 0)))
            V.append((x, y, z-.02))
    F = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(n-1) for i in range(n-1)]
    objet(V, F, m, True)
    mb = bpy.data.metaballs.new('mb'); mb.resolution = .05; mb.render_resolution = .035; mb.threshold = .5; o = bpy.data.objects.new('mb', mb); bpy.context.collection.objects.link(o); mb.materials.append(m)
    def g(p, r): e = mb.elements.new(); e.co = p; e.radius = r
    if creature:
        g((0,0,.95), 1.75); g((0,0,.35), 1.9); g((0,0,1.65), 1.1); g((.05,0,2.1), .62); g((.16,0,2.42), .40); g((.34,0,2.62), .27)
        for s in (-1, 1): g((s*1.02,-.25,.72), .55); g((s*1.32,-.42,.92), .38)
        noir = matiere((.01,.01,.03), 0, .04, vernis=1); blanc = lueur((1,1,1), 5); iris = matiere((.10,.02,.5), .3, .1, em=(.35,.12,1), fem=1.4)
        for s in (-1, 1):
            c = Vector((s*.40, -1.02, 1.28)); boule(c, .235, noir, 5, (1,.55,1.25)); boule(c+Vector((0,-.075,-.055)), .175, iris, 5, (1,.45,1.05)); boule(c+Vector((0,-.11,-.02)), .115, noir, 5, (1,.45,1.2)); boule(c+Vector((-.06,-.16,.11)), .055, blanc, 3); boule(c+Vector((.07,-.155,-.09)), .025, blanc, 3)
        tube([(-.17,-1.215,.93),(-.09,-1.25,.855),(0,-1.26,.835),(.09,-1.25,.855),(.17,-1.215,.93)], .022, noir)
    else:
        g((0,0,.1), 1.5); 
        for i in range(9): g((.03*math.sin(i),0,.35+i*.22), .62-.035*i)
        g((0,0,2.75), .95); g((.1,0,3.35), .30)
        for k in range(16):
            a = 2*math.pi*k/16+.1*random.random(); hh = random.uniform(.7,1.25)
            for t in np.linspace(0,1,7): r = 1.25+.75*t**1.5; g((r*math.cos(a), r*math.sin(a), hh*t**.8), .42-.18*t)
            g((2.15*math.cos(a), 2.15*math.sin(a), hh+random.uniform(.12,.35)), random.uniform(.16,.28))
    for _ in range(26):
        a = random.random()*2*math.pi; r = random.uniform(1.5,3.4); boule((r*math.cos(a), r*math.sin(a)*.9, random.uniform(.5,4.4)), random.choice([.04,.06,.09,.13,.2]), m, 4, (1,1,random.uniform(.9,1.2)))
    boule((0,24,4.2), 2.6, lueur((1,.42,.10), 2.6), 5)
    lampe((-6,-4,6), (0,0,1), 4, 900, (.45,.4,1)); lampe((6,-2,4), (0,0,1), 3, 700, (1,.35,.55)); lampe((-1.5,-7,9), (0,0,1.5), 1.6, 260)
    if creature: camera((0,-8.2,2.5), (0,0,1.05), 50)
    else: camera((0,-9.5,3.4), (0,0,1.05), 50)

def neon():
    neuf(5); monde((.03,.03,.12), (.05,.03,.16), (.01,.01,.03), 1)
    brique = matiere((.10,.035,.03), 0, .55, bump=.5, echelle=9, var=(.20,.06,.045)); joint = matiere((.03,.025,.03), 0, .8)
    plan((0,1.2,4), (16,14), joint, (math.pi/2,0,0))
    for j in range(38):
        for i in range(17): cube(((i-8)*.62+(.31 if j%2 else 0), 1.14, -.2+j*.235), (.58,.16,.2), brique, (0,random.uniform(-.006,.006),0), .02)
    # sol mouillé : flaques lisses et bitume rugueux
    sol = matiere((.015,.015,.02), 0, .3, bump=.12, echelle=3); t = sol.node_tree; nn = t.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = .9; r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .42; r.inputs[2].default_value = .60; r.inputs[3].default_value = .03; r.inputs[4].default_value = .32
    t.links.new(nn.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], t.nodes['Principled BSDF'].inputs['Roughness']); plan((0,-4,-.3), (20,14), sol)
    rouge = lueur((1,.13,.02), 7); verre = matiere((1,1,1), 0, 0, trans=1, ior=1.2); patte = matiere((.05,.05,.05), 1, .3)
    def neonise(P, m=rouge, rr=.055, ferme=False, lisse=False):
        tube(P, rr, m, ferme, lisse=lisse)
        for i in (0, len(P)//2): p = P[i]; tube([p, (p[0], 1.1, p[2])], .02, patte, lisse=False)
    y = .62; z = 1.75
    neonise([(-1.45,y,z),(-1.45,y,z+2.0)]); neonise([(-1.45,y,z+2.0),(-.35,y,z)]); neonise([(-.35,y,z),(-.35,y,z+2.0)])
    for q in ((-1.45,y,z+2.0),(-.35,y,z)): boule(q, .055, rouge, 3)
    neonise([(.12+.55+.56*math.cos(a), y, z+.62+.6*math.sin(a)) for a in np.linspace(0, 1.72*math.pi, 26)]); neonise([(.12,y,z+.64),(1.22,y,z+.64)])
    # atome : orbites bleues autour du nom (tube au mercure et argon), petite boule rouge
    bleu = lueur((.03,.28,1), 4); rose = lueur((1,.05,.42), 4)
    for k, (mm, inc) in enumerate(((bleu,.32),(rose,-.32))):
        P = [(-.1+2.35*math.cos(a)*math.cos(inc)-.80*math.sin(a)*math.sin(inc), y+.12+k*.08, z+1.0+2.35*math.cos(a)*math.sin(inc)+.80*math.sin(a)*math.cos(inc)) for a in np.linspace(0, 2*math.pi, 60, endpoint=False)]
        tube(P, .032, mm, True, lisse=False); boule(P[7+26*k], .11, lueur((1,.8,.5), 5), 3)
    # tuyau, boîtier, et pluie
    tube([(2.35,.9,-.3),(2.35,.9,9)], .09, matiere((.12,.10,.10), .8, .35), lisse=False); cube((-2.35,.95,1.1), (.55,.25,.8), matiere((.05,.10,.10), .6, .4, bump=.2), bis=.03)
    eau = matiere((1,1,1), 0, 0, trans=1, ior=1.33)
    goutte = lueur((.6,.7,1), .8)
    for _ in range(230): x, yy, zz = random.uniform(-3,3), random.uniform(-5,.6), random.uniform(-.2,6.5); l = random.uniform(.08,.25); tube([(x,yy,zz),(x+.02,yy,zz+l)], .0035, goutte, lisse=False)
    for _ in range(40):
        x, yy = random.uniform(-2.5,2.5), random.uniform(-5,.6); R = random.uniform(.05,.22); tube([(x+R*math.cos(a), yy+R*math.sin(a), -.295) for a in np.linspace(0,2*math.pi,20,endpoint=False)], .005, sol, True, lisse=False)
    lampe((0,-3,9), (0,0,2), 3, 60, (.4,.5,1)); lampe((0,-1.2,6), (0,-1.5,0), 2.5, 160, (1,.25,.18)); lampe((-3,-2,3), (0,1,2.5), 1.5, 60, (.2,.3,1)); camera((-.6,-9.3,3.0), (0,0,1.35), 44, 9.9, 1.6)

def uranium():
    neuf(6); monde((.0,.02,.08), (0,.05,.18), (0,.02,.10), .6)
    br = ((.0,.045,.20), 5, 24)
    acier = matiere((.20,.28,.36), .9, .28, bump=.1, brume=br); gaine = matiere((.35,.45,.55), 1, .2, brume=br)
    n = 9; pas = .74
    for i in range(n):
        for j in range(n):
            d = math.hypot(i-4, j-4)
            if d > 4.7: continue
            x, y = (i-4)*pas, (j-4)*pas; f = max(.25, 1.25-d*.21)
            bleu = lueur((.015,.20,1.0), 3.6*f); coeur = lueur((.04,.48,1.0), 9*f)
            for a in (-1,1):
                for b in (-1,1): tube([(x+a*.16,y+b*.16,-3.2),(x+a*.16,y+b*.16,.05)], .055, gaine, lisse=False)
            cube((x,y,-1.7), (.20,.20,3.1), coeur); cube((x,y,.10), (.56,.56,.10), acier, bis=.03); cube((x,y,.30), (.34,.34,.28), acier, bis=.04); tube([(x-.14,y,.42),(x-.12,y,.66),(x+.12,y,.66),(x+.14,y,.42)], .035, gaine)
            cube((x+pas/2,y,-1.5), (.04,.5,3.0), bleu)
    R = 4.6
    for k in range(28): a = 2*math.pi*k/28; cube((R*math.cos(a), R*math.sin(a), -1.1), (.5,.95,2.6), acier, (0,0,a), .05)
    tube([(R*math.cos(a), R*math.sin(a), .35) for a in np.linspace(0,2*math.pi,60,endpoint=False)], .16, gaine, True, lisse=False)
    for x in (-1.48,0,1.48): tube([(x,.0,.5),(x,.0,9)], .085, gaine, lisse=False); boule((x,0,.62), .17, gaine)
    # bassin, bulles et rayons
    for k in range(10): a = math.pi*k/9; cube((9*math.cos(a), 9*math.sin(a)+1, 3), (.4,3.3,14), matiere((.10,.16,.22), .3, .35, bump=.15, echelle=2, brume=br), (0,0,a), .05)
    plan((0,0,-3.4), (40,40), matiere((.05,.08,.12), .2, .5, brume=br))
    bu = matiere((.85,.95,1), 0, 0, trans=1, ior=.78)
    for _ in range(200): a = random.random()*6.3; r = random.random()**.7*3.4; boule((r*math.cos(a), r*math.sin(a), random.uniform(.5,5.5)), random.choice([.018,.025,.035,.055,.08]), bu, 3)
    lampe((0,0,9), (0,0,0), 5, 260, (.35,.65,1)); lampe((5,-6,4), (0,0,0), 3, 260, (.25,.9,.9)); camera((.9,-8.2,5.7), (0,.25,.35), 46)

def bismuth():
    neuf(9); monde((.05,.03,.12), (.35,.20,.50), (.02,.02,.05), .7)
    m = matiere((.72,.70,.72), 1, .16); t = m.node_tree; N = t.nodes; K = t.links; I = N['Principled BSDF'].inputs
    # couche d'oxyde très fine : ses couleurs viennent de son épaisseur, comme sur les vrais cristaux
    g = N.new('ShaderNodeNewGeometry'); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .85; no.inputs['Detail'].default_value = 1.5; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'e'; ad = N.new('ShaderNodeMath'); r = N.new('ShaderNodeValToRGB')
    K.new(g.outputs['Position'], no.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = 1.5; K.new(no.outputs[0], mu.inputs[0]); K.new(at.outputs['Fac'], mu.inputs[2]); fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; K.new(mu.outputs[0], fr.inputs[0]); K.new(fr.outputs[0], r.inputs[0])
    cs = [(0,(.95,.62,.12)),(.16,(.95,.22,.35)),(.32,(.62,.10,.75)),(.50,(.08,.22,.95)),(.66,(.02,.70,.85)),(.82,(.15,.85,.35)),(1,(.95,.62,.12))]; e = r.color_ramp.elements; e[0].color = (*cs[0][1],1); e[1].color = (*cs[-1][1],1)
    for p, c in cs[1:-1]: x = e.new(p); x.color = (*c,1)
    K.new(r.outputs[0], I['Base Color'])
    def tremie(p, taille, rot, niveaux=9, coul=None):
        V, F, E = [], [], []; coul = random.random() if coul is None else coul
        def bloc(c, d, ax, e):
            b = len(V)
            for sx in (-1,1):
                for sy in (-1,1):
                    for sz in (-1,1): V.append((c[0]+sx*d[0]/2, c[1]+sy*d[1]/2, c[2]+sz*d[2]/2)); E.append(e)
            F.extend([(b,b+1,b+3,b+2),(b+4,b+6,b+7,b+5),(b,b+4,b+5,b+1),(b+2,b+3,b+7,b+6),(b,b+2,b+6,b+4),(b+1,b+5,b+7,b+3)])
        # sur chaque face : des cadres carrés en escalier qui descendent vers le centre
        for ax in range(3):
            for sg in (-1,1):
                u, v = [k for k in range(3) if k != ax]; dec = [random.uniform(-.02,.02), random.uniform(-.02,.02)]
                for k in range(niveaux):
                    s = 1-.105*k; z = sg*(.5-.048*k); ep = .046
                    if s < .12: break
                    for w, o_ in ((u,v),(v,u)):
                        for q in (-1,1):
                            c = [0,0,0]; c[ax] = z-sg*.05; c[w] = dec[0]*k+q*(s/2-ep/2); c[o_] = dec[1]*k; d = [0,0,0]; d[ax] = .10; d[w] = ep; d[o_] = s
                            if random.random() < .10: d[o_] *= random.uniform(.45,.8); c[o_] += q*(s-d[o_])/2
                            bloc(c, d, ax, coul+.045*k)
        bloc((0,0,0), (.42,.42,.42), 0, coul+.5)
        o = objet(V, F, m); a = o.data.attributes.new('e', 'FLOAT', 'POINT'); a.data.foreach_set('value', E); o.scale = (taille,)*3; o.location = p; o.rotation_euler = rot
        b = o.modifiers.new('b', 'BEVEL'); b.width = .006; b.segments = 1; return o
    axe = Euler((.45,.30,.62))
    tremie((0,0,1.9), 2.5, axe, 10, .30)
    M = axe.to_matrix()
    for k in range(30):
        d = Vector((random.choice([-1,0,1]), random.choice([-1,0,1]), random.choice([-1,0,1])))
        if d.length < 1: continue
        t_ = random.uniform(.45,1.25); p = Vector((0,0,1.9))+M@(d*random.uniform(.85,1.25))+Vector((0,0,-random.random()*.9)); 
        if (p-Vector((0,-6,2.4))).normalized().dot(Vector((0,1,0))) > .985 and p.y < 0: continue
        tremie(p, t_, axe, 8)
    for k in range(46):
        a = random.random()*6.3; r_ = random.uniform(1.2,4.6); tremie((r_*math.cos(a), r_*math.sin(a)*.8+.6, random.uniform(-.7,.0)), random.uniform(.4,1.15), (random.uniform(-.5,.5), random.uniform(-.5,.5), random.random()*1.5), 7)
    plan((0,0,-.6), (40,40), matiere((.02,.02,.035), .3, .25, bump=.4, echelle=2))
    lampe((-5,-5,8), (0,0,1.6), 3.5, 1300, (1,.92,.85)); lampe((6,-3,3), (0,0,1.5), 3, 900, (.4,.6,1)); lampe((0,6,6), (0,0,2), 4, 1500, (1,.4,.8)); lampe((0,-9,3), (0,0,1.5), 5, 380)
    camera((0,-9.4,4.6), (0,0,1.05), 50, 9.4, 3.2)

SC = {'mercure': (mercure, {}), 'mercure_c': (lambda: mercure(True), {}), 'neon': (neon, {}), 'uranium': (uranium, dict(halo=.9, seuil=150, exposition=.25)), 'bismuth': (bismuth, {})}
import importlib, os
if True:
    import scenes2; SC.update(scenes2.SC)
if __name__ == '__main__':
    import time; k = float(sys.argv[2]); spp = int(sys.argv[3])
    for n in sys.argv[1].split(','):
        t = time.time(); f, o = SC[n]; f(); t1 = time.time(); rendu(n, spp, k, **o); print(n, 'construit', round(t1-t), 's, rendu', round(time.time()-t1), 's', flush=True)
