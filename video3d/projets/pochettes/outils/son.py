# musique et bruitages, entièrement fabriqués ici (aucun droit d'auteur) ; 133,33 battements/min, calés sur le montage
import numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt,fftconvolve
L=sys.argv[1] if len(sys.argv)>1 else 'fr';EN=L=='en';E1=1.8 if EN else 0.;S=48000;D=32.6+E1;N=int(D*S);B=.45;rng=np.random.default_rng(4)
mus=np.zeros((N+4*S,2));bas=np.zeros((N+4*S,2));fx=np.zeros((N+4*S,2));bat=np.zeros((N+4*S,2))
T=lambda d:np.arange(int(d*S))/S
def pose(bus,s,t,g=1.,pan=0.,reel=False):
    if not reel and t>=18.15:t+=E1 # la version anglaise a une mesure de plus à 18,2 s
    if t<0: s=s[int(-t*S):];t=0
    i=int(t*S);n=min(len(s),len(bus)-i)
    if n<=0:return
    s=s[:n];bus[i:i+n]+= (s if s.ndim==2 else np.stack([s*np.sqrt((1-pan)/2),s*np.sqrt((1+pan)/2)],1)*1.414)*g
def fil(x,t,f,o=2): return sosfilt(butter(o,np.array(f)/(S/2),t,output='sos'),x,axis=0)
def env(n,a=.005,r=.1):
    e=np.ones(n);k=max(1,int(a*S));k=min(k,n);e[:k]=np.linspace(0,1,k);r=min(n,int(r*S));e[n-r:]*=np.linspace(1,0,r)**1.5;return e
hz=lambda m:440*2**((m-69)/12)
def scie(f,d,brill=6000,det=(0,)):
    t=T(d);o=np.zeros((len(t),2))
    for q,c in enumerate(det):
        ff=f*2**(c/1200);p=rng.random()*6.28;w=np.zeros(len(t));k=1
        while k*ff<min(14000,brill*2.2): w+=np.sin(2*np.pi*k*ff*t+p*k)/k/(1+(k*ff/brill)**3);k+=1
        pan=(q%2*2-1)*.7*(q>0);o+=np.stack([w*np.sqrt((1-pan)/2),w*np.sqrt((1+pan)/2)],1)
    return o/len(det)**.6
def bruit(d): return rng.standard_normal(int(d*S))
def kick(g=1): t=T(.42);return np.sin(2*np.pi*(46*t+ 95*.035*(1-np.exp(-t/.035))))*np.exp(-t/.13)*g+fil(bruit(.42),'high',3000)*np.exp(-t/.004)*.25
def claque(): t=T(.32);b=fil(bruit(.32),'band',(900,7500));return b*(np.exp(-t/.07)+.6*np.exp(-((t-.012)/.004)**2))*.55+np.sin(2*np.pi*190*t)*np.exp(-t/.05)*.35
def charl(o=False): d=.22 if o else .055;t=T(d);return fil(bruit(d),'high',8000)*np.exp(-t/(.07 if o else .014))*.35
def cloche(f,d=1.4,b=1.): t=T(d);return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d*.28/ (k**.6))) for k,a in((1,1),(2.0,.45*b),(3.01,.3*b),(4.2,.16*b),(5.4,.1*b)))*env(len(t),.002,.1)*.35
def pluck(f,d=.35,b=2600): t=T(d);w=sum(np.sin(2*np.pi*f*k*t)/k*np.exp(-t*(6+k*1.7)) for k in range(1,14) if f*k<b*4);return w*env(len(t),.003,.05)*.45
def balai(d,f0,f1,mont=True,q=.5):
    # bruit dont la hauteur glisse (souffle, montée)
    b=bruit(d);n=len(b);o=np.zeros(n);m=24;L=n//m
    for k in range(m+1):
        c=f0*(f1/f0)**(k/m);h=sosfilt(butter(2,np.clip(np.array([c*(1-q*.6),c*(1+q)])/(S/2),1e-4,.98),'band',output='sos'),b);w=np.clip(1-np.abs(np.arange(n)-k*L)/L,0,1);o+=h*w
    u=np.linspace(0,1,n);return o*(u**2 if mont else (1-u)**2)*1.2
def boum(d=2.2,f=52): t=T(d);return np.sin(2*np.pi*(f*.62*t+f*.5*.12*(1-np.exp(-t/.12))))*np.exp(-t/(d*.24))+fil(bruit(d),'low',420)*np.exp(-t/.16)*.8+fil(bruit(d),'high',2500)*np.exp(-t/.05)*.25
def eclats(d,n,f=(2200,7000)):
    o=np.zeros((int((d+.6)*S),2))
    for _ in range(n):
        x=cloche(np.exp(rng.uniform(np.log(f[0]),np.log(f[1]))),.5,.5);i=int(rng.random()**1.6*d*S);p=rng.uniform(-.8,.8);o[i:i+len(x)]+=np.stack([x*(1-p),x*(1+p)],1)*rng.uniform(.1,.35)
    return o
LA=57;ACC={'Am':(57,60,64,69),'F':(53,57,60,65),'C':(55,60,64,67),'G':(55,59,62,67),'E':(52,56,59,64)}
FOND={'Am':33,'F':29,'C':36,'G':31,'E':28}
def nappe(a,t,d,br=1200,g=.10):
    for m in ACC[a]: s=scie(hz(m),d,br,(0,-9,9,-17,16));pose(mus,s*env(len(s),.10,.25)[:,None],t,g)
def basse(a,t,d,g=.36,br=500): s=scie(hz(FOND[a]),d,br).mean(1)*1.4+np.sin(2*np.pi*hz(FOND[a])*T(d))*.9;pose(bas,s*env(len(s),.006,.05),t,g)
# --- 0 → 3,8 : le mystère
nappe('Am',0,3.9,700,.10);pose(mus,fil(nz:=bruit(3.8),'low',300)*np.linspace(.2,1,int(3.8*S)),0,.05)
for i in range(8): pose(mus,pluck(hz((69,72,76,81)[i%4]),.5,1600),.2+i*B,.17+.02*i,(-.4,.4)[i%2])
pose(fx,boum(1.8,48),0,.55);pose(fx,balai(.55,300,2600),0,.25);pose(fx,cloche(1318,1.2),.10,.10)
XD=1.06 if EN else 2.06
t=T(1.35);pose(fx,(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*110.7*t)+.35*np.sin(2*np.pi*(880+25*np.sin(2*np.pi*17*t))*t/1.0))*np.sin(np.pi*np.linspace(0,1,len(t)))**.7*(.75+.25*np.sin(2*np.pi*17*t)),XD-.06,.20)
pose(fx,boum(1.6,60),XD-.04,.75);pose(fx,eclats(.9,26),XD-.04,.5);pose(fx,balai(.5,500,5000),3.35,.20)
# --- 3,85 → 5,6 : on déchire
n=int(.50*S);u=np.linspace(0,1,n);cr=fil(bruit(.5),'high',1800)*(.25+.75*(rng.random(n//160+1).repeat(160)[:n]>.45))*np.sin(np.pi*u)**.35*(.6+.6*u);pose(fx,cr,3.85,.42);pose(fx,balai(.5,900,6500),3.85,.35)
pose(fx,boum(1.5,70),4.33,.7);pose(fx,fil(bruit(.35),'high',2200)*np.exp(-T(.35)/.06),4.33,.45);pose(fx,eclats(.8,30,(1800,6000)),4.35,.55);pose(fx,balai(.75,2600,300,False),4.45,.35)
def carte(t,note,g=1.):
    pose(fx,balai(.20,700,3200),t-.18,.45*g);x=fil(bruit(.05),'band',(1200,6000))*np.exp(-T(.05)/.010);pose(fx,x,t+.02,.5*g)
    for k,m in enumerate(note): pose(fx,cloche(hz(m),1.1),t+k*.055,.30*g,(-.3,.3,0,.2)[k%4])
def range_(t): pose(fx,balai(.28,2600,600,False),t,.30);pose(fx,fil(bruit(.04),'band',(500,3000))*np.exp(-T(.04)/.008),t+.27,.5)
carte(5.60,(76,));range_(6.15);carte(6.95,(76,81));range_(7.5);carte(8.30,(76,81,84));range_(8.85)
for x in(9.3,9.55,9.75): pose(fx,kick()*.6,x,.4)
carte(10.10,(76,81,84,88),1.2);pose(fx,boum(1.4,62),10.10,.55);pose(fx,eclats(.8,22),10.12,.45);range_(11.62)
for a,t in(('F',5.6),('C',7.4),('G',9.2)): nappe(a,t,1.85,1500,.075)
nappe('Am',11.0,1.0,1300,.07)
for i in range(13):
    t=5.6+i*B
    if t<11.6: pose(bat,kick(),t,.50) if i%2==0 else pose(bat,claque(),t,.30)
    if t<11.4: pose(bat,charl(),t+B/2,.5);pose(bat,charl(),t+B*.75,.25,.3)
for a,t0 in(('F',5.6),('C',7.4),('G',9.2),('Am',11.0)):
    for i in range(8):
        t=t0+i*B/2
        if t<11.6: pose(mus,pluck(hz(ACC[a][(0,2,1,3,2,3,1,2)[i]]+12),.3),t,.20,(-.5,.5)[i%2])
    basse(a,t0,.40 if a=='Am' else 1.7,.26)
# --- 11,7 → 14,6 : la dernière carte
def coeur(t,g): pose(fx,kick(),t,g);pose(fx,kick(),t+.17,g*.7)
t=12.0;p=.62
while t<14.35: coeur(t,.45+.18*(t-12));t+=p;p*=.90
pose(fx,balai(2.75,250,7000),11.85,.42);d=2.7;tt=T(d);u=tt/d;ph=np.cumsum(110*2**(u*2))/S;pose(mus,sum(np.sin(2*np.pi*ph*k*c)/k for k in(1,2,3,4) for c in(1,1.006))*u**2,11.88,.10);nappe('E',11.9,2.65,900,.07)
for k in range(9): pose(fx,fil(bruit(.09),'high',2600)*np.exp(-T(.09)/.012),12.75+1.65*(1-(1-k/9)**1.6),.12+.05*k,rng.uniform(-.6,.6))
pose(fx,balai(.12,3000,9000),14.38,.4)
# --- 14,6 : LE DRAGON, et la suite
pose(fx,boum(3.2,58),14.6,1.1);pose(fx,fil(bruit(1.8),'high',4500)*np.exp(-T(1.8)/.45),14.6,.30);pose(fx,eclats(1.6,70),14.6,.7)
for k,m in enumerate((69,76,81,84,88,93)): pose(fx,cloche(hz(m),1.8),14.6+k*.05,.32,(-.4,.4)[k%2])
SUITE=[('Am',14.6),('F',16.4),('C',18.2),('G',20.0),('Am',21.8),('F',23.6),('C',25.4),('G',27.2),('Am',29.0)]
def accords(a,t,d,br,g):
    for m in list(ACC[a])+[ACC[a][0]+12]: s=scie(hz(m),d,br,(0,-12,12,-22,21,7,-6));pose(mus,s*env(len(s),.008,.06)[:,None],t,g)
MEL=[81,0,79,76,0,76,79,0, 77,0,76,72,0,72,76,0, 79,0,76,79,0,84,83,0, 79,0,83,86,0,83,79,0]
for j,(a,t0) in enumerate(SUITE):
    calme=t0 in(16.4,) or t0>=27.2 ; g=.050 if calme else .068
    for deb,du in((0,.62),(.675,.40),(1.125,.62)): accords(a,t0+deb,du,2600 if calme else 4200,g)
    for deb,du in((0,.6),(.675,.38),(1.125,.40),(1.575,.2)): basse(a,t0+deb,du,.34)
    for i in range(4):
        t=t0+i*B
        if 21.4<=t<24.4 and i%2==0: pose(bat,kick(),t,.45)
        elif 24.3<=t<24.49: pass
        else: pose(bat,kick(),t,.62) if i in(0,) else pose(bat,claque(),t,.42) if i==2 else None
        if i==1 and not 21.4<=t<24.4: pose(bat,kick(),t+B/2,.5)
        for q in range(4): pose(bat,charl(q==2 and i%2==1),t+q*B/4,.42 if q%2==0 else .22,.25*(-1)**q)
    for i in range(8):
        m=MEL[(j%4)*8+i]
        if m and not calme: x=scie(hz(m),.30,5200,(0,-8,8)).mean(1);pose(mus,x*env(len(x),.005,.12),t0+i*B/2,.085,.2);pose(mus,cloche(hz(m+12),.7),t0+i*B/2,.07,-.3)
if EN: # la mesure en plus : sol, calme
    g=.050
    for deb,du in((0,.62),(.675,.40),(1.125,.62)):
        for m in list(ACC['G'])+[ACC['G'][0]+12]: x=scie(hz(m),du,2600,(0,-12,12,-22,21,7,-6));pose(mus,x*env(len(x),.008,.06)[:,None],18.2+deb,g,reel=True)
    for deb,du in((0,.6),(.675,.38),(1.125,.40),(1.575,.2)): x=scie(hz(FOND['G']),du,500).mean(1)*1.4+np.sin(2*np.pi*hz(FOND['G'])*T(du))*.9;pose(bas,x*env(len(x),.006,.05),18.2+deb,.34,reel=True)
    for i in range(4):
        pose(bat,(kick,claque)[i%4==2]() if i in(0,2) else charl(),18.2+i*B,.5,reel=True)
        for q in range(4): pose(bat,charl(),18.2+(i+q/4)*B,.42 if q%2==0 else .22,.25*(-1)**q,reel=True)
    pose(fx,eclats(.6,18,(3000,8000)),18.95,.4,reel=True)
    for t in(18.7,19.4): pose(fx,fil(balai(.6,350,900),'low',1200),t,.35,rng.uniform(-.5,.5),reel=True)
# le dragon sort et nage
pose(fx,balai(.55,300,2400),16.05,.35)
for t in(16.6,17.35,18.05): pose(fx,fil(balai(.6,350,900),'low',1200),t,.35,rng.uniform(-.5,.5))
pose(fx,cloche(1760,.8),16.75,.16);pose(fx,cloche(2093,.8),17.05,.16)
for k in range(10): f=rng.uniform(500,1100);tt=T(.09);pose(fx,np.sin(2*np.pi*f*(tt+3.5*tt**2))*np.sin(np.pi*tt/.09),16.3+k*.25+rng.uniform(0,.12),.10,rng.uniform(-.7,.7))
tt=T(.8);pose(fx,np.sin(2*np.pi*(300+90*np.sin(2*np.pi*23*tt))*tt)*np.sin(np.pi*tt/.8)**2,17.85,.10);pose(fx,eclats(.6,18,(3000,8000)),17.9,.4)
# recul jusqu'à la galaxie : compteur qui s'emballe
pose(fx,balai(2.6,180,5200),19.05,.42);pose(fx,boum(1.2,55),19.1,.5)
t=19.25
while t<21.35: pose(fx,fil(bruit(.02),'band',(2500,8000))*np.exp(-T(.02)/.003),t,.30,rng.uniform(-.5,.5));t+=max(.028,.10-.04*(t-19.25))
pose(fx,cloche(hz(88),1.6),21.38,.30);pose(fx,cloche(hz(93),1.6),21.44,.25);pose(fx,boum(1.,66),21.38,.45)
# les 11 raretés : une note par cran
CR=[21.95+k*(24.5-21.95)/10 for k in range(11)];GA=[69,71,72,74,76,79,81,83,84,88,93]
for k in range(10): pose(fx,cloche(hz(GA[k]),.8),CR[k]+.05,.24+.012*k,(-.4,.4)[k%2]);pose(fx,balai(.14,900,3500),CR[k]-.08,.28)
pose(fx,balai(1.5,400,9000),23.0,.34)
pose(fx,boum(3.,56),24.5,1.15);pose(fx,fil(bruit(1.8),'high',4500)*np.exp(-T(1.8)/.5),24.5,.34);pose(fx,eclats(1.8,95),24.5,.8)
for k,m in enumerate((81,84,88,93,96)): pose(fx,cloche(hz(m),1.9),24.5+k*.045,.28,(-.4,.4)[k%2])
pose(fx,balai(.4,2800,400,False),26.2,.40);pose(fx,balai(.35,500,3000),28.75,.32)
for t in(27.0,27.35,27.7): pose(fx,cloche(hz({27.0:81,27.35:84,27.7:88}[t]),.6),t,.16)
for k in range(8): pose(fx,fil(bruit(.03),'band',(1500,6500))*np.exp(-T(.03)/.005),29.50+k*.085,.55,rng.uniform(-.2,.2))
pose(fx,cloche(1568,.7),30.35,.22);pose(fx,cloche(2093,.9),30.43,.22);pose(fx,balai(.5,400,3000),30.6,.32)
# --- retour au début (boucle)
nappe('F',30.8,1.0,1000,.09);nappe('G',31.7,.95,900,.09);basse('F',30.8,.85,.28);basse('G',31.7,.85,.28)
for i in range(4): pose(mus,pluck(hz((65,69,72,77)[i]+12),.5,1600),30.8+i*B/2,.22,(-.4,.4)[i%2]);pose(mus,pluck(hz((67,71,74,79)[i]+12),.5,1600),31.7+i*B/2,.24,(-.4,.4)[i%2])
pose(fx,balai(.8,300,2600),31.8,.22);pose(fx,boum(1.2,58),30.8,.5)
# réverbération, pompage au rythme, mixage
ri=np.stack([rng.standard_normal(int(1.9*S)),rng.standard_normal(int(1.9*S))],1)*np.exp(-T(1.9)/.42)[:,None];ri=fil(ri,'band',(250,6500));ri/=np.sqrt((ri**2).sum(0))
rv=lambda x:np.stack([fftconvolve(x[:,c],ri[:,c])[:len(x)] for c in(0,1)],1)
pomp=np.ones(len(mus))
for j,(a,t0) in enumerate(SUITE):
    for i in(0,1.5,): k=int((t0+i*B+(E1 if t0>=18.15 else 0))*S);n=int(.30*S);pomp[k:k+n]=np.minimum(pomp[k:k+n],.35+.65*np.linspace(0,1,n)**.7)
music=(mus+.30*rv(mus))*pomp[:,None]+bas*pomp[:,None]+bat+.06*rv(bat);eff=fx+.33*rv(fx)
music,eff=[np.concatenate([z[:N]]) for z in(music,eff)]
# la queue de réverbération de la fin passe au début : la boucle ne claque pas
v,sv=sf.read(f'/home/claude/v/voix/{L}.wav');v=np.interp(np.arange(N)/S,np.arange(len(v))/sv,v)
v=fil(v,'high',85);v=v+.25*fil(v,'high',3500);e=np.abs(v);e=fil(e,'low',6);
c=np.maximum(fil(np.abs(v),'low',25,1),1e-4);gain=np.minimum(1,(.11/c)**.45);v=v*gain;v*=.215/np.sqrt(np.mean(v[np.abs(v)>.02]**2))
pr=np.clip(fil((np.abs(v)>.02).astype(float),'low',3.2,1)*1.5,0,1);duck=1-.60*pr
mix=music*.40*duck[:,None]+eff*.44*(1-.38*pr)[:,None]+v[:,None]
mix=np.tanh(mix*1.05)/np.tanh(1.05)*.93
f=int(.012*S);mix[:f]*=np.linspace(0,1,f)[:,None];mix[-f:]*=np.linspace(1,0,f)[:,None]
sf.write(f'/home/claude/v/son_{L}.wav',mix,S)
r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
q=pr>.6;print('pendant la voix : musique %.1f, effets %.1f, voix %.1f'%(r((music*.40*duck[:,None])[q]),r((eff*.44*(1-.38*pr)[:,None])[q]),r(v[q])))
