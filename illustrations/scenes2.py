from base import *
import base

def quartz(p, r, h, m, rot):
    V = []; k = 6
    for z, f in ((-.15*h,.95),(.74*h,1),(h,.0)):
        for i in range(k): a = 2*math.pi*i/k; q = r*f*(1+.10*math.sin(i*2.3+h)); V.append((q*math.cos(a), q*math.sin(a), z+(.06*h*math.sin(i*1.7+h) if f==1 else 0)))
    F = [(j*k+i, j*k+(i+1)%k, (j+1)*k+(i+1)%k, (j+1)*k+i) for j in range(2) for i in range(k)]
    o = objet(V, F, m); o.location = p; o.rotation_euler = rot; return o

def octa(M, r, m, V, F):
    b = len(V)
    for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)): V.append(tuple(M@(Vector(d)*r)))
    F.extend([(b+4,b,b+2),(b+4,b+2,b+1),(b+4,b+1,b+3),(b+4,b+3,b),(b+5,b+2,b),(b+5,b+1,b+2),(b+5,b+3,b+1),(b+5,b,b+3)])

def fougere_or(m, base_p, haut, ech, graine):
    """Or natif : il pousse en branches de petits cristaux à huit faces."""
    random.seed(graine); V, F = [], []
    def branche(p, d, l, r, niv):
        n = max(3, int(l/(r*.72))); R = Vector(d).normalized().to_track_quat('Z','Y').to_matrix().to_4x4()
        for i in range(n):
            t = i/n; q = Vector(p)+Vector(d).normalized()*l*t; octa(Matrix.Translation(q)@R@Matrix.Rotation(.3*i,4,'Z'), r*(1.15-.75*t)*random.uniform(.8,1.25), m, V, F)
            if niv and i > 0 and i % 2 == 0:
                for s in (-1,1):
                    X = R.to_3x3()@Vector((s*.86, random.uniform(-.45,.45), .62)); branche(q, X, l*.50*(1-t*.75)*random.uniform(.8,1.1), r*.66, niv-1)
    for k in range(5): a = -.75+k*.37+random.uniform(-.06,.06); branche(base_p, (math.sin(a), random.uniform(-.25,.25), math.cos(a)), haut*(1-.28*abs(a))*random.uniform(.9,1.1), ech, 2)
    o = objet(V, F, m); b = o.modifiers.new('b','BEVEL'); b.width = .006; b.segments = 2; return o

def or_():
    neuf(3); monde((.03,.02,.05), (.10,.05,.06), (.05,.02,.01), .8); br = ((.16,.055,.03), 9, 24)
    roche = matiere((.05,.032,.035), 0, .75, bump=.9, echelle=2.4, var=(.14,.075,.06), brume=br); orr = matiere((1.0,.62,.10), 1, .17)
    for k in range(34):
        a = random.uniform(-.15, 1.15)*math.pi; r = random.uniform(4.0,5.4); boule((r*math.cos(a), random.uniform(0,9), 2.0+r*math.sin(a)*1.05), random.uniform(1.1,1.9), roche, 5, bosse=.5, freq=1.4)
    for k in range(30): boule((random.uniform(-4,4), random.uniform(-3,6), random.uniform(-1.3,-.7)), random.uniform(.6,1.2), roche, 5, bosse=.45)
    blanc = matiere((.98,.94,.96), 0, .06, trans=.88, ior=1.45, bump=.10, echelle=2.5); rose = matiere((1,.80,.84), 0, .10, trans=.75, ior=1.45, bump=.12, echelle=2)
    fougere_or(orr, (0,.1,.0), 2.75, .17, 8)
    for k in range(44):
        a = random.random()*2*math.pi; r = random.uniform(.55,2.6); x, y = r*math.cos(a), r*math.sin(a)*.8+.35
        if y < -.35 and abs(x) < .9: h = random.uniform(.35,.65)
        else: h = random.uniform(.8,2.0)*(1.15-.18*r)
        quartz((x,y,-.35), random.uniform(.10,.27), max(.3,h), random.choice([blanc,blanc,rose]), (-y*.28+random.uniform(-.15,.15), x*.34+random.uniform(-.15,.15), random.random()))
    for k in range(9): quartz((random.choice([-1,1])*random.uniform(1.8,3.4), random.uniform(2,6), random.uniform(4.6,6.2)), random.uniform(.15,.35), random.uniform(1,2.4), blanc, (math.pi+random.uniform(-.4,.4), random.uniform(-.4,.4), 0))
    for k in range(40): a = random.random()*6.3; r = random.uniform(.7,2.6); boule((r*math.cos(a), -abs(r*math.sin(a))-.2, random.uniform(-.25,-.05)), random.uniform(.04,.13), orr, 3, bosse=.5, freq=2)
    ps = lueur((1,.62,.18), 5)
    for k in range(110): boule((random.uniform(-2.6,2.6), random.uniform(-3,3), random.uniform(0,5)), random.uniform(.007,.02), ps, 1)
    boule((0,1.5,.3), .35, lueur((1,.45,.10), 14), 3)
    lampe((-2.5,-4,7), (0,0,1.4), 1.6, 900, (1,.86,.66)); lampe((3.5,3.5,5.5), (0,0,1.5), 2, 1100, (1,.62,.28)); lampe((4,-5,2), (0,0,1.2), 2.5, 260, (.55,.45,1)); lampe((0,-7,2), (0,0,1.3), 5, 160, (1,.9,.8))
    camera((0,-8.6,2.4), (0,0,1.35), 50, 8.6, 2.4)

def verre_disperse(rug=0.):
    m = bpy.data.materials.new('d'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); a = None
    for c, i in (((1,0,0),2.38),((0,1,0),2.43),((0,0,1),2.49)):
        g = t.nodes.new('ShaderNodeBsdfGlass'); g.inputs['Color'].default_value = (*c,1); g.inputs['IOR'].default_value = i; g.inputs['Roughness'].default_value = rug
        if a is None: a = g.outputs[0]
        else: s = t.nodes.new('ShaderNodeAddShader'); t.links.new(a, s.inputs[0]); t.links.new(g.outputs[0], s.inputs[1]); a = s.outputs[0]
    t.links.new(a, o.inputs[0]); return m

def brillant(p, r, m, rot=(0,0,0)):
    """Taille brillant : table, couronne, rondiste, culasse."""
    V = []; an = lambda i, n, d=0: 2*math.pi*(i+d)/n
    for i in range(8): V.append((.56*math.cos(an(i,8,.5)), .56*math.sin(an(i,8,.5)), .33))
    for i in range(8): V.append((.80*math.cos(an(i,8)), .80*math.sin(an(i,8)), .19))
    for i in range(16): V.append((math.cos(an(i,16)), math.sin(an(i,16)), .03))
    for i in range(16): V.append((math.cos(an(i,16)), math.sin(an(i,16)), -.02))
    for i in range(8): V.append((.24*math.cos(an(i,8,.5)), .24*math.sin(an(i,8,.5)), -.66))
    V.append((0,0,-.87)); import bmesh
    o = objet(V, [], m); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.dissolve_limit(b, angle_limit=.02, verts=b.verts, edges=b.edges); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
    o.scale = (r,)*3; o.location = p; o.rotation_euler = rot; return o

def lit_charbon(n, zone=4.5):
    ch = matiere((.012,.012,.016), .1, .28, bump=1., echelle=3.5, vernis=.5)
    for _ in range(n): boule((random.uniform(-zone,zone), random.uniform(-3,6), random.uniform(-1.0,-.45)), random.uniform(.35,.8), ch, 3, (1,random.uniform(.7,1.1),random.uniform(.6,.9)), bosse=.55, freq=1.3, lisse=False)
    return ch

def eclats():
    """Petites lampes invisibles tout autour : ce sont elles qui font scintiller les facettes."""
    for k in range(70):
        z = random.uniform(-.1,1); a = random.random()*6.3; r = math.sqrt(1-z*z)*9; c = random.choice([(1,1,1),(1,1,1),(.6,.8,1),(1,.75,.85),(1,.9,.7)])
        o = boule((r*math.cos(a), r*math.sin(a), 1+z*9), random.uniform(.25,.75), lueur(c, random.uniform(8,24)), 2); o.visible_camera = False; o.visible_diffuse = False
    o = plan((0,2,10), (12,7), lueur((.75,.85,1), 2.6)); o.visible_camera = False; o.visible_diffuse = False

def carbone(creature=False):
    neuf(12); monde((.05,.10,.38), (.22,.30,.75) if creature else (.42,.30,.95), (.10,.05,.26), 1.0); ch = lit_charbon(0 if creature else 120); eclats(); d = verre_disperse()
    for x, z, r, c, f in () if True else ((-4.5,6.5,1.6,(.20,.45,1),5),(4.8,5.5,1.3,(1,.25,.65),5),(-3.5,1.5,.9,(.1,.9,1),4),(3.8,1.2,.9,(1,.65,.2),4),(0,8.5,1.8,(.8,.85,1),5)): boule((x,7,z), r, lueur(c, f), 3)
    if creature:
        neige = matiere((.62,.74,.95), 0, .5, bump=.3, echelle=3, brume=((.22,.30,.75), 7, 22)); glace = matiere((.70,.85,1), 0, .05, trans=.85, ior=1.35, brume=((.22,.30,.75), 9, 28))
        for _ in range(60): boule((random.uniform(-7,7), random.uniform(-2.5,14), random.uniform(-1.25,-1.0)), random.uniform(.9,1.6), neige, 4, (1.5,1.5,.62), bosse=.15)
        plan((0,150,-.75), (600,320), neige)
        for k in range(46): x = random.choice([-1,1])*random.uniform(1.6,6); quartz((x, random.uniform(1.5,11), -.6), random.uniform(.18,.5), random.uniform(1.0,3.6), glace, (random.uniform(-.25,.25), x*.06+random.uniform(-.2,.2), random.random()))
        for k in range(14): a = random.random()*6.3; brillant((random.uniform(-2.2,2.2), random.uniform(-2.8,-1.2), random.uniform(-.40,-.28)), random.uniform(.08,.2), d, (random.uniform(-.7,.7), random.uniform(-.7,.7), 0))
        ch = matiere((.030,.032,.045), .2, .30, bump=.8, echelle=4, vernis=.6)
        # une petite tortue de charbon, carapace de diamants
        y0 = 0
        boule((0,.25,.45), 1.0, ch, 5, (1.12,1.2,.62), bosse=.16, freq=2.5)
        boule((0,-1.15,1.0), .60, ch, 5, (1.05,.95,.95), bosse=.07, freq=3)
        for sx in (-1,1):
            boule((sx*.80,-.65,.05), .34, ch, 4, (.9,1,.95), bosse=.1); boule((sx*.88,.9,.05), .34, ch, 4, bosse=.1)
        brillant((0,.38,1.02), 1.02, d, (math.pi-.12,0,.2))
        for k in range(9): a = 2*math.pi*k/9; brillant((1.0*math.cos(a),.35+1.02*math.sin(a),.92+.05*math.sin(3*a)), .34, d, (math.pi-.8*math.sin(a),.8*math.cos(a),a))
        noir = matiere((.01,.01,.02), 0, .04, vernis=1); bl = lueur((1,1,1), 4); iris = matiere((.02,.35,.6), .2, .1, em=(.05,.75,1), fem=1.6)
        for s in (-1,1):
            c = Vector((s*.25,-1.66,1.07)); blanc = matiere((.95,.96,1), 0, .15); boule(c+Vector((0,.05,0)), .185, blanc, 5, (.95,.6,1.2)); boule(c+Vector((-s*.02,-.05,-.01)), .145, iris, 5, (.9,.5,1.15)); boule(c+Vector((-s*.02,-.09,0)), .095, noir, 5, (.9,.5,1.2)); boule(c+Vector((-.05,-.135,.08)), .04, bl, 3); boule(c+Vector((.05,-.13,-.07)), .02, bl, 3)
        tube([(-.11,-1.70,.78),(-.05,-1.73,.745),(.0,-1.735,.74),(.05,-1.73,.745),(.11,-1.70,.78)], .015, lueur((.3,.8,1), 1.5))
        for s in (-1,1): brillant((s*.30,-1.05,1.56), .15, d, (.2,s*.35,0))
        lampe((-1,-6,4.5), (0,-1,1), 2.2, 650, (1,.95,.9)); lampe((-4,-3,5), (0,0,1), 2, 420, (.4,.65,1)); lampe((4,-1,4), (0,0,1), 2, 420, (1,.4,.75)); camera((-2.7,-7.6,3.0), (0,-.1,.95), 50, 6.9, 2.8)
    else:
        brillant((0,0,2.15), 1.42, d, (.30,.16,.2)); setattr(boule((0,.6,.2), .5, lueur((.55,.7,1), 6), 3), 'visible_camera', False)
        for k in range(16): a = random.random()*6.3; r = random.uniform(1.3,3); brillant((r*math.cos(a), r*math.sin(a)*.8-.2, random.uniform(-.25,0)), random.uniform(.10,.26), d, (random.uniform(-.8,.8), random.uniform(-.8,.8), 0))
        lampe((0,-6,7), (0,0,1.5), 1.5, 900); lampe((-5,-1,4), (0,0,1.5), 1.5, 700, (.3,.6,1)); lampe((5,-1,3), (0,0,1.5), 1.5, 700, (1,.35,.7)); lampe((0,3,.3), (0,0,1.5), 1.2, 300, (.8,.9,1)); camera((0,-7.6,3.0), (0,0,1.15), 50, 7.4, 2.6)
    ps = lueur((.75,.88,1), 4)
    for k in range(70): boule((random.uniform(-3,3), random.uniform(-3,3), random.uniform(0,5)), random.uniform(.006,.018), ps, 1)

def fer():
    from scenes import etincelles
    neuf(21); monde((.03,.03,.09), (.10,.03,.03), (.10,.02,.0), .8); br = ((.045,.010,.006), 8, 20)
    acier = matiere((.42,.44,.48), 1, .26, bump=.10, echelle=6); sombre = matiere((.10,.095,.10), .9, .42, bump=.5, echelle=5); cuir = matiere((.10,.03,.015), 0, .55, bump=.6, echelle=14); laiton = matiere((.85,.45,.15), 1, .25)
    # épée plantée dans l'enclume, chauffée à blanc près du métal
    V = []; L_ = 3.9; n = 60
    for i in range(n+1):
        t = i/n; z = t*L_; w = .30-.05*t; e = .065
        V += [(-w,0,z),(-w*.28,-e,z),(w*.28,-e,z),(w,0,z),(w*.28,e,z),(-w*.28,e,z)]
    F = [(i*6+k, i*6+(k+1)%6, (i+1)*6+(k+1)%6, (i+1)*6+k) for i in range(n) for k in range(6)]
    lame = matiere((.62,.65,.72), 1, .16); t = lame.node_tree; N = t.nodes; co = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3; ma = N.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = .9; r = N.new('ShaderNodeValToRGB'); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .2; mr.inputs[2].default_value = 3.6
    t.links.new(co.outputs['Object'], sp.inputs[0]); t.links.new(co.outputs['Object'], no.inputs[0]); t.links.new(no.outputs[0], ma.inputs[0]); t.links.new(sp.outputs[2], ma.inputs[2]); t.links.new(ma.outputs[0], mr.inputs[0]); t.links.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    e[0].color = (1,.62,.20,1); e[1].color = (0,0,0,1); e[1].position = .80
    for p, c in ((.18,(1,.32,.04)),(.38,(.75,.07,.005)),(.60,(.12,.004,0))): x = e.new(p); x.color = (*c,1)
    b = N['Principled BSDF']; t.links.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 5
    epee = [objet(V, F, lame)]
    g = L_; epee += [cube((0,0,g+.08), (1.5,.24,.18), laiton, bis=.05), boule((-.78,0,g+.08), .14, laiton, 4), boule((.78,0,g+.08), .14, laiton, 4), boule((0,-.13,g+.08), .10, matiere((.7,.02,.02), 0, .03, trans=.6, em=(1,.05,.02), fem=1.2), 4)]
    epee.append(tube([(0,0,g+.15),(0,0,g+1.05)], .105, cuir, lisse=False)); 
    for k in range(9): epee.append(tube([(.112*math.cos(a), .112*math.sin(a), g+.22+k*.09+.03*a/6.3) for a in np.linspace(0,6.28,16)], .013, laiton, lisse=False))
    epee.append(boule((0,0,g+1.16), .17, laiton, 4))
    # enclume
    cube((0,0,-.35), (3.3,1.25,.7), sombre, bis=.10); cube((0,0,-1.0), (1.6,.95,.8), sombre, bis=.12); cube((0,0,-1.6), (2.5,1.35,.5), sombre, bis=.12)
    c = boule((-2.1,0,-.28), .52, sombre, 5, (1.9,.95,.62)); boule((0,-.02,.0), .36, lueur((1,.42,.08), 7), 4, (1.3,1,.14))
    braise = matiere((.02,.012,.01), 0, .8, em=(1,.13,.01), fem=0, brume=br); chaude = matiere((.02,.01,.01), 0, .8, em=(1,.16,.015), fem=1.1, brume=((.05,.01,.005),9,24))
    for _ in range(520): boule((random.uniform(-6,6), random.uniform(1.2,8), random.uniform(-2.3,-1.6)+random.random()*.4), random.uniform(.09,.26), random.choice([braise,braise,chaude]), 2, bosse=.5, lisse=False)
    mur = matiere((.05,.035,.035), 0, .8, bump=.7, echelle=3, brume=br)
    for j in range(16):
        for i in range(9): cube(((i-4)*1.5+(.75 if j%2 else 0), 8.5, -2+j*.72), (1.42,.6,.65), mur, bis=.07)
    etincelles((0,-.1,.08), 260, v0=(2.5,7.5), ouvert=1.35, f=9, r=.011)
    for _ in range(120): boule((random.uniform(-3.5,3.5), random.uniform(-3,5), random.uniform(-1.5,6)), random.uniform(.008,.026), lueur((1,.34,.05), 7), 1)
    lampe((0,-.8,.9), (0,0,2), .8, 60, (1,.4,.1)); lampe((0,5,-1), (0,0,2), 6, 700, (1,.22,.04)); lampe((-4,-4,7), (0,0,3), 2, 520, (.45,.6,1)); lampe((3.5,-5,4.5), (0,0,2.5), 2.5, 280, (1,.75,.6)); camera((.9,-10.6,1.7), (0,0,1.75), 50, 10.6, 2.4)

def helium():
    neuf(31); monde((.05,.12,.42), (1.0,.36,.24), (.55,.22,.32), 1.0)
    soleil = boule((-3.2,40,3.4), 5.5, lueur((1,.62,.22), 2.2), 5)
    # mer de nuages : boules bosselées qui laissent passer la lumière
    def nuage(p, r, br): 
        return boule(p, r, br, 5, (1.35,1,.72), bosse=.42, freq=1.5)
    loin = matiere((.95,.72,.74), 0, 1, sss=.0, brume=((1.0,.40,.28), 10, 42)); pres = matiere((.97,.80,.84), 0, 1, brume=((1.0,.40,.28), 10, 42))
    for _ in range(150):
        y = random.uniform(-1,34); nuage((random.uniform(-1,1)*(5+y*.65), y, random.uniform(-3.6,-2.7)-(0 if y>4 else .7)), random.uniform(.7,1.7)*(1+y*.03), pres)
    for x, y, z in ((-5.5,16,1.0),(6.5,20,3.2),(5.2,14,-.6),(-7,24,4.6)):
        for k in range(8): nuage((x+(k-3.5)*.72, y+random.random(), z+.45*math.sin(k)+.2), random.uniform(.5,.95), loin)
    # bouquet de ballons et nacelle
    def ballon(p, r, c, rot=(0,0,0)):
        m = matiere(c, 0, .16, vernis=1, sss=.0, trans=.12); o = boule(p, r, m, 5, (1,1,1.16)); 
        for v in o.data.vertices:
            if v.co.z < 0: k = 1-.38*(-v.co.z)**2.2; v.co.x *= k; v.co.y *= k
        boule((p[0],p[1],p[2]-r*1.17), r*.09, m, 2); return p
    cs = [(.95,.04,.06),(1,.42,.02),(1,.75,.03),(.05,.55,.25),(.02,.25,.85),(.42,.05,.75),(.95,.10,.45),(.02,.65,.80)]; fil = matiere((.9,.85,.8), 0, .5); Q = []
    for k in range(58):
        z = 1-2*(k+.5)/58; a = k*2.39996; r = math.sqrt(1-z*z); p = Vector((r*math.cos(a)*1.45, r*math.sin(a)*1.45, 2.95+z*1.25+(.25 if z>0 else 0)))*1; Q.append(p); ballon(p, random.uniform(.36,.46), cs[k%8])
    for p in Q[::2]: tube([p-Vector((0,0,.45)), (0,0,.2)], .006, fil, lisse=False)
    osier = matiere((.42,.20,.07), 0, .6, bump=1, echelle=22, var=(.62,.34,.13))
    boule((0,0,-.55), .42, osier, 4, (1.05,1.05,.95)); cube((0,0,-.30), (.86,.86,.5), osier, bis=.12); tube([(.47*math.cos(a),.47*math.sin(a),-.05) for a in np.linspace(0,2*math.pi,24,endpoint=False)], .05, osier, True, lisse=False)
    for a in (0.8,2.4,3.9,5.5): tube([(.45*math.cos(a),.45*math.sin(a),-.05),(0,0,.45)], .014, fil, lisse=False)
    noir = matiere((.03,.02,.04), 0, .7)
    for k in range(9): x, y, z = random.uniform(-4,4), random.uniform(8,14), random.uniform(2.5,6); tube([(x-.22,y,z+.10),(x-.09,y,z+.13),(x,y,z),(x+.09,y,z+.13),(x+.22,y,z+.10)], .018, noir)
    lampe((-7,9,5), (0,0,2), 4, 2600, (1,.55,.25)); lampe((5,-7,7), (0,0,2), 5, 700, (.75,.8,1)); camera((.6,-9.6,1.4), (0,0,1.45), 46)

def meduse():
    neuf(8); monde((.015,.02,.10), (.02,.03,.16), (.0,.005,.03), 1.0); br = ((.008,.014,.075), 8, 26)
    rouge = lueur((1,.11,.015), 3.6); orange = lueur((1,.26,.03), 3); rose = lueur((1,.06,.30), 3.2); tete = matiere((1,.55,.45), 0, .05, trans=.93, ior=1.12)
    z0 = 2.35; R = 1.25
    dome = lambda t, a: Vector((R*math.sin(t)*math.cos(a)*(1+.03*math.cos(8*a)*t), R*math.sin(t)*math.sin(a)*(1+.03*math.cos(8*a)*t), z0+R*.98*math.cos(t)))
    for k in range(16): a = 2*math.pi*k/16; tube([dome(t, a) for t in np.linspace(.12,1.78,12)], .024, rouge if k%2 else orange, rayons=[.8]*3+[1]*9)
    for t, r_ in ((.55,.018),(1.05,.018),(1.72,.042)): tube([dome(t,a) for a in np.linspace(0,2*math.pi,64,endpoint=False)], r_, rouge, True)
    o = boule((0,0,z0), R*.975, tete, 6)
    for v in o.data.vertices:
        if v.co.z < -.20: v.co.z = -.20-(v.co.z+.20)*.35
    for k in range(8): a = 2*math.pi*k/8+.2; tube([(.42*math.cos(a)*f, .42*math.sin(a)*f, z0+.10+h) for f, h in ((.2,.35),(1,.42),(1.35,.12),(.9,-.15),(.35,-.05))], .035, rose)
    for k in range(18):
        a = 2*math.pi*k/18; l = random.uniform(2.3,3.6); ph = random.random()*6; P = [(1.18*math.cos(a)*(1-.10*t)+.16*t*math.sin(ph+t*3.2), 1.18*math.sin(a)*(1-.10*t)+.16*t*math.cos(ph+t*2.7), z0-.18-l*t) for t in np.linspace(0,1,12)]; tube(P, .017, random.choice([rouge,orange,rose]), rayons=list(np.linspace(1,.35,12)))
    for k in range(5):
        a = 2*math.pi*k/5; ph = random.random()*6; tube([(.30*math.cos(a)+.24*t*math.sin(ph+t*5), .30*math.sin(a)+.24*t*math.cos(ph+t*4), z0-.1-2.6*t) for t in np.linspace(0,1,16)], .055, matiere((1,.35,.35), 0, .2, trans=.5, em=(1,.10,.08), fem=1.0), rayons=list(np.linspace(1.4,.3,16)))
    bl = lueur((1,1,1), 4); noir = matiere((.02,.005,.02), 0, .03, vernis=1); iris = lueur((1,.5,.1), 1.3)
    for s in (-1,1):
        c = Vector((s*.40,-1.18,z0+.22)); boule(c, .20, noir, 5, (.9,.5,1.2)); boule(c+Vector((0,-.06,-.05)), .13, iris, 4, (.9,.4,1)); boule(c+Vector((0,-.085,-.02)), .085, noir, 4, (.9,.4,1.2)); boule(c+Vector((-.055,-.115,.09)), .045, bl, 3); boule(c+Vector((.05,-.115,-.09)), .02, bl, 3)
    tube([(-.12,-1.31,z0-.03),(-.05,-1.33,z0-.075),(.05,-1.33,z0-.075),(.12,-1.31,z0-.03)], .017, noir)
    # fond marin : coraux et tours sombres, plancton
    roc = matiere((.03,.04,.09), 0, .7, bump=.8, echelle=3, brume=br)
    for _ in range(60): x = random.uniform(-7,7); y = random.uniform(2,16); boule((x, y, -2.1+.25*abs(x)*.6), random.uniform(.6,1.6), roc, 4, (1,1,random.uniform(.8,2.2)), bosse=.5, freq=1.6)
    plan((0,4,-2.3), (50,40), matiere((.05,.06,.12), 0, .6, bump=.6, echelle=1.5, brume=br))
    for _ in range(26):
        x = random.choice([-1,1])*random.uniform(1.4,4.6); y = random.uniform(0,6); c = random.choice([(.05,.35,1),(.4,.08,1),(.0,.75,.75)]); mm = lueur(c, 1.3)
        for k in range(5): d = random.uniform(-.5,.5); tube([(x,y,-2.2),(x+d*.4,y,-1.7),(x+d,y+.1,-1.2-random.random()*.4)], .035, mm, rayons=[1.4,1,.5]); boule((x+d,y+.1,-1.2), .055, mm, 2)
    for _ in range(220): boule((random.uniform(-4,4), random.uniform(-4,8), random.uniform(-2,6)), random.uniform(.006,.024), random.choice([lueur((.3,.7,1), 2.5), orange]), 1)
    bu = matiere((.9,.95,1), 0, 0, trans=1, ior=.8)
    for _ in range(40): boule((random.uniform(-2.8,2.8), random.uniform(-2,3), random.uniform(-1,5.5)), random.choice([.03,.05,.08,.12]), bu, 3)
    lampe((0,2,8), (0,0,2), 4, 420, (.2,.45,1)); lampe((-4,-4,4), (0,0,2), 2, 160, (.35,.4,1)); camera((.0,-8.8,2.0), (0,0,1.35), 48)

def baleine():
    neuf(17); monde((.04,.16,.50), (1.0,.46,.34), (.60,.30,.42), 1.0); br = ((1.0,.48,.40), 11, 44)
    boule((-9,40,11), 4.2, lueur((1,.72,.35), 2.0), 5); nua = matiere((.98,.84,.88), 0, 1, brume=br)
    for _ in range(140): y = random.uniform(0,34); boule((random.uniform(-1,1)*(5+y*.65), y, random.uniform(-3.4,-2.6)-(0 if y>4 else .5)), random.uniform(.7,1.7)*(1+y*.03), nua, 5, (1.35,1,.72), bosse=.42)
    for x, y, z in ((-6,16,1.4),(6.2,19,.4),(-7,25,5.6)):
        for k in range(8): boule((x+(k-3.5)*.72, y, z+.45*math.sin(k)), random.uniform(.5,.95), nua, 5, (1.3,1,.75), bosse=.42)
    peau = matiere((.04,.30,.85), 0, .20, vernis=1); ventre = matiere((1,.86,.72), 0, .25, vernis=1); cote = matiere((1,.55,.06), 0, .22, vernis=1)
    M = Matrix.Translation((0,0,2.35))@Euler((.10,-.14,-.98)).to_matrix().to_4x4(); P = []
    def corps(q):       # q sur la sphère unité ; x = avant
        x, y, z = q; f = 1-.62*max(0,-x)**1.7; return Vector((x*1.75-(.55*max(0,-x)**3), y*1.32*f, z*1.28*f+.55*max(0,-x)**2))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1); o = bpy.context.object; me = o.data; me.materials.append(peau); me.materials.append(ventre); me.materials.append(cote)
    for p in me.polygons:
        c = p.center; p.use_smooth = True; a = math.atan2(c.y, c.z)
        p.material_index = 1 if c.z < -.30-.10*c.x else 0
    for v in me.vertices:
        q = v.co.copy(); k = 1+.018*math.cos(16*math.atan2(q.y,q.z))*(1-abs(q.x))**.5 if q.z < .1 else 1; v.co = corps(q)*k
    o.matrix_world = M
    def patte(pts, r, m, ray, plat=.25):
        mb = tube([M@Vector(p) for p in pts], r, m, rayons=ray); return mb
    for s in (-1,1):   # nageoires et queue, plates
        for (p, d, ech) in (((.35,s*1.35,-.45),(-.25,s*1,-.35),(.42,.95,.10)),((-2.20,s*.02,.62),(-.55,s*1,.40),(.36,.78,.10))):
            f = boule((0,0,0), 1, peau, 4); D = Vector(d).normalized(); Q = D.to_track_quat('Y','Z').to_matrix().to_4x4(); f.matrix_world = M@Matrix.Translation(Vector(p)+D*ech[1]*.6)@Q@Matrix.Diagonal((*ech,1))
    bl = lueur((1,1,1), 4); noir = matiere((.01,.01,.03), 0, .03, vernis=1); joue = matiere((1,.35,.40), 0, .4)
    def pose(q, r, m, h, ech=(1,.35,1)):
        q = Vector(q).normalized(); p = corps(q); e = .01; n = (corps((q+Vector((0,0,e))).normalized())-p).cross(corps((q+Vector((0,e,0))).normalized())-p); n = n if n.dot(p) > 0 else -n; n.normalize()
        f = boule((0,0,0), 1, m, 4); f.matrix_world = M@Matrix.Translation(p+n*h)@n.to_track_quat('-Y','Z').to_matrix().to_4x4()@Matrix.Diagonal((r*ech[0], r*ech[1], r*ech[2], 1)); return f
    for s in (-1,1):
        pose((.80,s*.62,.10), .21, noir, 0, (.92,.35,1.2)); pose((.80,s*.60,.185), .065, bl, .07); pose((.80,s*.66,.03), .03, bl, .07); pose((.80,s*.72,-.12), .13, joue, -.02, (1.3,.25,.7))
    tube([M@(corps(Vector((1,y,-.02-.10*math.cos(y*4.2))).normalized())*1.012) for y in np.linspace(-.28,.28,9)], .022, noir)
    # nacelle suspendue et petits ballons
    fil = matiere((.9,.85,.8), 0, .5); osier = matiere((.42,.20,.07), 0, .6, bump=1, echelle=22, var=(.62,.34,.13)); z0 = -.25
    cube((.05,0,z0-.15), (.85,.75,.5), osier, (0,0,-.5), .1); tube([(.05+.50*math.cos(a), .45*math.sin(a), z0+.12) for a in np.linspace(0,2*math.pi,24,endpoint=False)], .05, osier, True, lisse=False)
    for a in (.6,2.4,3.8,5.6): tube([(.05+.46*math.cos(a), .42*math.sin(a), z0+.12), (.05+1.0*math.cos(a), .75*math.sin(a), 1.55)], .014, fil, lisse=False)
    for x, y, z, r, c in ((-2.2,1.5,4.6,.34,(1,.1,.15)),(-1.75,1.6,5.05,.30,(1,.7,.05)),(2.3,1,3.9,.30,(.1,.65,.35)),(2.0,3,.4,.32,(.95,.15,.5)),(-2.3,2,.7,.28,(1,.45,.05))):
        boule((x,y,z), r, matiere(c, 0, .15, vernis=1), 4, (1,1,1.16)); tube([(x,y,z-r),(x+.05,y,z-r-.5),(x-.04,y,z-r-1.0)], .007, fil)
    lampe((6,6,6), (0,0,2), 4, 1800, (1,.62,.35)); lampe((-4,-8,7), (0,0,2), 4, 900, (.85,.9,1)); lampe((3,-7,1), (0,0,2), 4, 200, (1,.7,.6)); camera((0,-10.4,1.6), (0,0,1.55), 46)

SC = {'helium_c': (baleine, {}), 'or': (or_, dict(exposition=.35)), 'carbone': (carbone, {}), 'carbone_c': (lambda: carbone(True), {}), 'fer': (fer, {}), 'helium': (helium, {}), 'neon_c': (meduse, {})}
