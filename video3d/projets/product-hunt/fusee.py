# Starship rattrapée par sa tour : scène dessinée de zéro (aucune image de SpaceX). bpy 5.3
import bpy,sys,math,random
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
OUT,F0,F1,PAS,LARG,ECH=a[0],int(a[1]),int(a[2]),int(a[3]),int(a[4]),int(a[5])
FPS=60;random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def mat(n,c,m=0,r=.5,e=None,f=1):
    M=bpy.data.materials.new(n);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=r
    if e:b.inputs['Emission Color'].default_value=(*e,1);b.inputs['Emission Strength'].default_value=f
    return M
ACIER=mat('acier',(.72,.74,.78),1,.26);TUILE=mat('tuile',(.012,.012,.016),.0,.5);TOUR=mat('tour',(.05,.055,.075),.6,.5);BRAS=mat('bras',(.09,.095,.12),.7,.4);SOL=mat('sol',(.05,.045,.05),0,.8);EAU=mat('eau',(.02,.035,.06),.0,.12)
def obj(me,m,par=None,name='o'):
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o);me.materials.append(m) if m else None
    if par:o.parent=par
    return o
def tour_rev(prof,m,par,seg=96,a0=0,a1=2*math.pi,ep=0):
    v=[];f=[];full=abs(a1-a0-2*math.pi)<1e-6;n=seg if full else seg+1
    for r,z in prof:
        for i in range(n):
            t=a0+(a1-a0)*i/seg;v.append(((r+ep)*math.cos(t),(r+ep)*math.sin(t),z))
    for j in range(len(prof)-1):
        for i in range(seg):
            k=(i+1)%n;f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    me=bpy.data.meshes.new('r');me.from_pydata(v,[],f);me.update()
    for p in me.polygons:p.use_smooth=True
    return obj(me,m,par)
def boite(x0,y0,z0,x1,y1,z1,m,par=None):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new('b');me.from_pydata(v,[],f);me.update();return obj(me,m,par)
def poutre(p,q,e,m,V,Fa):
    p,q=Vector(p),Vector(q);d=(q-p).normalized();u=d.orthogonal().normalized()*e;w=d.cross(u).normalized()*e;b=len(V)
    V+=[p+u+w,p-u+w,p-u-w,p+u-w,q+u+w,q-u+w,q-u-w,q+u-w];Fa+=[(b+i,b+(i+1)%4,b+4+(i+1)%4,b+4+i) for i in range(4)]
def treillis(x0,y0,x1,y1,z0,z1,pas,e,m,par=None):
    V=[];Fa=[];c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for x,y in c:poutre((x,y,z0),(x,y,z1),e*1.5,m,V,Fa)
    z=z0;k=0
    while z<z1-1e-6:
        h=min(z+pas,z1)
        for i in range(4):
            A,B=c[i],c[(i+1)%4];poutre((*A,h),(*B,h),e,m,V,Fa)
            P,Q=(A,B) if k%2 else (B,A);poutre((*P,z),(*Q,h),e*.8,m,V,Fa)
        z=h;k+=1
    me=bpy.data.meshes.new('t');me.from_pydata([tuple(v) for v in V],[],Fa);me.update();return obj(me,m,par)
# vaisseau : 52 m, rayon 4,5 ; base en z=0
V=bpy.data.objects.new('vaisseau',None);S.collection.objects.link(V)
H=52;R=4.5;og=[(R*math.sqrt(max(0,1-(i/16)**2.05)),38+14*i/16) for i in range(17)]
prof=[(R,0),(R,38)]+og[1:-1]+[(.02,H)]
pp=[(R,z) for z in range(0,39,2)]+og[1:]
tour_rev(prof,ACIER,V)
tour_rev([(r,z) for r,z in prof],TUILE,V,48,math.radians(85),math.radians(277),.05)
for z in range(2,38,2):tour_rev([(R+.012,z-.035),(R+.05,z),(R+.012,z+.035)],ACIER,V,96)
def aile(z0,z1,larg,z2,z3,s):
    y=R*.93*s;v=[];ep=.28
    for x in(-ep,ep):v+=[(x-1.1,y,z0),(x-1.1,y+larg*s,z0+(z2)),(x-1.1,y+larg*s,z1-z3),(x-1.1,y,z1)]
    f=[(0,1,2,3),(7,6,5,4)]+[(i,(i+1)%4+0,4+(i+1)%4,4+i) for i in range(4)]
    me=bpy.data.meshes.new('a');me.from_pydata(v,[],f);me.update();obj(me,TUILE,V)
for s in(1,-1):aile(.6,13,4.6,.4,6.2,s);aile(38.5,46,2.6,1.2,3.6,s)
for s in(1,-1):boite(-.5,s*R-.1*s,36.2,.5,s*(R+.9),36.8,ACIER,V)
for i in range(3):
    t=i*2*math.pi/3;o=tour_rev([(.45,0),(.95,-1.5),(1.05,-1.7)],TOUR,V,24);o.location=(1.5*math.cos(t),1.5*math.sin(t),.2)
# flamme : volume émissif en cône
def feu(nom,r0,L,col,force,dens):
    prof=[(r0*.55,0),(r0,-L*.12),(r0*.95,-L*.35),(r0*.6,-L*.7),(.05,-L)]
    M=bpy.data.materials.new(nom);M.use_nodes=True;t=M.node_tree;n=t.nodes;n.clear()
    out=n.new('ShaderNodeOutputMaterial');em=n.new('ShaderNodeEmission');tr=n.new('ShaderNodeBsdfTransparent');ad=n.new('ShaderNodeAddShader')
    tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');mr=n.new('ShaderNodeMapRange');lw=n.new('ShaderNodeLayerWeight');mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';p2=n.new('ShaderNodeMath');p2.operation='POWER';p2.inputs[1].default_value=2.2;inv=n.new('ShaderNodeMath');inv.operation='SUBTRACT';inv.inputs[0].default_value=1
    mr.inputs['From Min'].default_value=-L;mr.inputs['From Max'].default_value=0;mr.inputs['To Min'].default_value=0;mr.inputs['To Max'].default_value=force
    t.links.new(tc.outputs['Object'],sep.inputs[0]);t.links.new(sep.outputs['Z'],mr.inputs['Value']);lw.inputs['Blend'].default_value=.5
    t.links.new(lw.outputs['Facing'],inv.inputs[1]);t.links.new(inv.outputs[0],p2.inputs[0]);t.links.new(p2.outputs[0],mu.inputs[0]);t.links.new(mr.outputs['Result'],mu.inputs[1])
    em.inputs['Color'].default_value=(*col,1);t.links.new(mu.outputs[0],em.inputs['Strength']);t.links.new(em.outputs[0],ad.inputs[0]);t.links.new(tr.outputs[0],ad.inputs[1]);t.links.new(ad.outputs[0],out.inputs['Surface'])
    o=tour_rev(prof,M,V,32);o.visible_shadow=False;return o
feux=[]
for i in range(3):
    t=i*2*math.pi/3
    for r0,L,c,f in((1.35,32,(1,.13,.0),6),(.6,17,(1,.42,.06),14)):
        o=feu('f',r0,L,c,f,1);o.location=(1.5*math.cos(t),1.5*math.sin(t),-1.4);feux.append(o)
Lf=bpy.data.lights.new('lf','POINT');Lf.color=(1,.5,.2);Lf.shadow_soft_size=4;lf=bpy.data.objects.new('lf',Lf);S.collection.objects.link(lf);lf.parent=V;lf.location=(0,0,-12)
# tour et bras (la tour est du côté -Y… bras vers +X)
TX=-24
treillis(TX-6,-6,TX+6,6,0,140,9,.38,TOUR)
boite(TX-6.6,-6.6,140,TX+6.6,6.6,142,TOUR);boite(TX-.4,-.4,142,TX+.4,.4,156,TOUR)
Zb=88
ch=boite(TX+5,-7,Zb-7,TX+9,7,Zb+3,BRAS)
bras=[]
for s in(1,-1):
    p=bpy.data.objects.new('p',None);S.collection.objects.link(p);p.location=(TX+8,s*6,Zb)
    treillis(0,-1.3,36,1.3,-4.2,-.4,3.8,.24,BRAS,p)
    b=boite(0,-1.5,-.4,36,1.5,.3,BRAS,p)
    VV=[];FF=[]
    for k in range(9):poutre((k*4,-1.3,-.4 if k%2 else -4.2),(k*4+4,-1.3,-4.2 if k%2 else -.4),.2,BRAS,VV,FF);poutre((k*4,1.3,-.4 if k%2 else -4.2),(k*4+4,1.3,-4.2 if k%2 else -.4),.2,BRAS,VV,FF)
    me=bpy.data.meshes.new('d');me.from_pydata([tuple(v) for v in VV],[],FF);me.update();obj(me,BRAS,p);bras.append((p,s))
    for x in(3,17,33):
        l=bpy.data.meshes.new('l');q=boite(x-.25,-.25,.3,x+.25,.25,.7,mat('l%d%d'%(x,s),(1,.2,.1),0,.5,(1,.12,.05),25),p)
# lumières de tour
for z in(20,45,70,100,125,155):boite(TX+6.2,-.3,z,TX+6.7,.3,z+.6,mat('lt%d'%z,(1,1,1),0,.5,(1,.85,.6),30))
# sol, eau, pas de tir, cuves
boite(-4000,-4000,-2,4000,4000,-1.99,EAU);boite(-260,-170,-1.98,170,230,0,SOL)
for i in range(7):
    o=tour_rev([(5,0),(5,17),(4,19.5),(.02,21)],ACIER,None,32);o.location=(-85-13*i,70+4*(i%2),0)
boite(-160,-90,0,-120,-50,22,TOUR);boite(-118,-84,0,-100,-60,12,TOUR)
# fumée / nuages au sol : sphères de volume trop chères -> disques doux
def voile(n,x,y,z,r,c,al,seedv):
    me=bpy.data.meshes.new('q');me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);uv=me.uv_layers.new();
    for i,u in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=u
    M=bpy.data.materials.new('v');M.use_nodes=True;t=M.node_tree;N=t.nodes;N.clear();o_=N.new('ShaderNodeOutputMaterial');mx=N.new('ShaderNodeMixShader');tr=N.new('ShaderNodeBsdfTransparent');em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(*c,1)
    tc=N.new('ShaderNodeTexCoord');vm=N.new('ShaderNodeVectorMath');vm.operation='DISTANCE';vm.inputs[1].default_value=(.5,.5,0);no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3.2;no.inputs['Detail'].default_value=5;no.noise_dimensions='4D';no.inputs['W'].default_value=seedv
    r1=N.new('ShaderNodeMapRange');r1.inputs[1].default_value=.5;r1.inputs[2].default_value=.05;r1.inputs[3].default_value=0;r1.inputs[4].default_value=1;r1.interpolation_type='SMOOTHSTEP'
    r2=N.new('ShaderNodeMapRange');r2.inputs[1].default_value=.35;r2.inputs[2].default_value=.7;m=N.new('ShaderNodeMath');m.operation='MULTIPLY';m2=N.new('ShaderNodeMath');m2.operation='MULTIPLY';m2.inputs[1].default_value=al
    L=t.links.new;L(tc.outputs['UV'],vm.inputs[0]);L(tc.outputs['UV'],no.inputs['Vector']);L(vm.outputs['Value'],r1.inputs[0]);L(no.outputs[0],r2.inputs[0]);L(r1.outputs[0],m.inputs[0]);L(r2.outputs[0],m.inputs[1]);L(m.outputs[0],m2.inputs[0]);L(m2.outputs[0],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],o_.inputs[0])
    ob=obj(me,M);ob.location=(x,y,z);ob.scale=(r,r,1);ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_glossy=False;return ob,no,m2
nuees=[]
for i in range(12):
    an=random.uniform(0,6.28);d=random.uniform(4,60);nuees.append((*voile('n',d*math.cos(an),d*math.sin(an),random.uniform(4,22),random.uniform(26,46),(.62+random.uniform(-.1,.1),.36,.30),.55,i*3.1),d))
# ciel : aube, dégradé
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;t=W.node_tree;N=t.nodes;bg=N['Background'];tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');cr=N.new('ShaderNodeValToRGB');mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=-.15;mr.inputs[2].default_value=.75
E=cr.color_ramp.elements;E[0].position=0;E[0].color=(.10,.05,.08,1);E[1].position=1;E[1].color=(.006,.012,.06,1)
for p,c in((.165,(.95,.36,.14)),(.24,(.85,.25,.2)),(.36,(.32,.12,.27)),(.55,(.07,.055,.2))):e=E.new(p);e.color=(*c,1)
t.links.new(tc.outputs['Generated'],sp.inputs[0]);t.links.new(sp.outputs['Z'],mr.inputs[0]);t.links.new(mr.outputs[0],cr.inputs[0]);t.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.0
su=bpy.data.lights.new('s','SUN');su.energy=3.2;su.color=(1,.55,.32);su.angle=.03;so=bpy.data.objects.new('s',su);S.collection.objects.link(so);so.rotation_euler=(math.radians(80),0,math.radians(118))
su=bpy.data.lights.new('s2','SUN');su.energy=.7;su.color=(.4,.55,1);so=bpy.data.objects.new('s2',su);S.collection.objects.link(so);so.rotation_euler=(math.radians(50),0,math.radians(20))
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;cam.clip_end=9000
sm=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
Zfin=Zb-36.2+.3       # les taquets du vaisseau posés sur les bras
CATCH=3.15
def poser(t):
    u=t/CATCH
    # descente freinée : vitesse qui tombe à zéro au moment de la prise
    h=Zfin+(max(0,1-u))**2.1*150
    reb=-.55*math.exp(-(t-CATCH)*4)*math.sin((t-CATCH)*13) if t>CATCH else 0
    V.location=(max(0,1-u)**1.6*46,max(0,1-u)**2*-10,h+reb)
    V.rotation_euler=(math.radians(-5*max(0,1-u)*math.cos(t*2)),math.radians(26*sm(1-u*1.15)),0)
    k=1 if t<CATCH-.02 else max(0,1-(t-CATCH+.02)/.35)
    for i,o in enumerate(feux):o.scale=(k*(.92+.1*math.sin(t*61+i*2)),)*2+(max(.001,k*(1+.09*math.sin(t*47+i)+.05*math.sin(t*113+i*5))),);o.hide_render=k<.01
    Lf.energy=900000*k*(1+.12*math.sin(t*53))
    f=sm((t-1.3)/(CATCH-1.3));ang=math.radians(20*(1-f)+.2)
    for p,s in bras:p.rotation_euler=(0,0,s*ang);p.location.y=s*(6.2-.1*f)
    for i,(ob,no,m2,d) in enumerate(nuees):
        g=sm((t-.9)/2);an=math.atan2(ob.location.y,ob.location.x);no.inputs['W'].default_value=i*3.1+t*.35;m2.inputs[1].default_value=.95*g
        ob['r']=ob.get('r',ob.scale[0]);r=ob['r']*(.6+.5*g+.05*t);ob.scale=(r,r,1);ob.rotation_euler=co.rotation_euler
    # caméra : part du bas et loin, monte et s'approche en tournant, sans jamais s'arrêter
    q=sm(t/4.6);q2=t/4.6
    az=math.radians(-64+44*q2);D=165-88*q;z=26+58*q
    T_=Vector((-4*q,0,0))+Vector((0,0,112*(1-q)+76*q))*1
    T_=T_.lerp(Vector((V.location.x*.55-6*q,0,V.location.z+18)),.55)
    tr=.35*math.exp(-abs(t-CATCH)*3.5)
    co.location=(D*math.cos(az)+tr*math.sin(t*70),D*math.sin(az)+tr*math.sin(t*83),z)
    d=T_-co.location;co.rotation_euler=d.to_track_quat('-Z','Y').to_euler();cam.lens=30+3*q;cam.shift_x=-.15
S.render.engine='CYCLES';c=S.cycles;c.device='CPU';c.samples=ECH;c.use_adaptive_sampling=True;c.adaptive_threshold=.08;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=4;c.diffuse_bounces=1;c.glossy_bounces=2;c.transparent_max_bounces=14;c.caustics_reflective=False;c.caustics_refractive=False;S.render.use_persistent_data=True
S.render.resolution_x=LARG;S.render.resolution_y=LARG*9//16;S.render.resolution_percentage=100;S.view_settings.view_transform='AgX'
try:S.view_settings.look='AgX - Punchy'
except Exception as e:print(e)
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
for i in range(F0,F1,PAS):
    import time;t0=time.time();poser(i/FPS);S.render.filepath=f'{OUT}/{i:04d}.jpg';bpy.ops.render.render(write_still=True);print('IMG',i,round(time.time()-t0,1),flush=True)
