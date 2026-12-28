# musique et bruitages, entièrement fabriqués ici (aucun droit d'auteur) ; 133,33 battements/min, calés sur le montage
import numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt,fftconvolve
EN=False;E1=0.;S=48000;D=36.0;N=int(D*S);B=.45;rng=np.random.default_rng(4)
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
def accords(a,t,d,br,g):
    for m in list(ACC[a])+[ACC[a][0]+12]: s=scie(hz(m),d,br,(0,-12,12,-22,21,7,-6));pose(mus,s*env(len(s),.008,.06)[:,None],t,g)

def carte(t,note,g=1.):
    pose(fx,balai(.20,700,3200),t-.18,.45*g)
    for k,m in enumerate(note): pose(fx,cloche(hz(m),1.1),t+k*.055,.30*g,(-.3,.3,0,.2)[k%4])
MEL=[81,0,79,76,0,76,79,0, 77,0,76,72,0,72,76,0, 79,0,76,79,0,84,83,0, 79,0,83,86,0,83,79,0]
AC=['Am','F','C','G']
# accroche 0-3,15 : descente de la fusée (grondement qui monte), prise à 3,15
nappe('Am',0,3.15,900,.10)
for i in range(14): pose(mus,pluck(hz((69,72,76,81)[i%4]),.45,1500+120*i),i*B/2,.14+.012*i,(-.4,.4)[i%2])
for i in range(7): pose(bat,kick(),i*B,.30+.03*i)
g=fil(bruit(3.15),'low',260)*np.linspace(.15,1,int(3.15*S))**1.5;pose(fx,g,0,.9);g=fil(bruit(3.15),'band',(300,1800))*np.linspace(.1,1,int(3.15*S))**2;pose(fx,g,0,.22)
pose(fx,balai(1.8,300,8000),1.35,.5)
for c,f in((3.15,1.0),(4.95,.55),(7.65,.8),(13.05,.65),(15.75,.65),(18.45,.6),(26.55,.7),(29.25,.6),(31.95,.8)): pose(fx,boum(1.8 if f<1 else 2.6,58),c,f);pose(fx,balai(.5,450,6000),c-.5,.42);pose(fx,eclats(.7,22),c,.32)
pose(fx,fil(bruit(1.2),'high',3500)*np.exp(-T(1.2)/.3),3.15,.25)
for k,c in enumerate(np.arange(5.05,6.0,.075)): pose(fx,fil(bruit(.05),'band',(1500,6000))*np.exp(-T(.05)/.008),c,.22,(-.6,.6)[k%2])
t0=3.15;j=0
while t0<35.9:
    a=AC[j%4];calme=18.4<=t0<24.7;fin=t0>=33.7;g=.045 if calme else .066
    if fin: nappe('Am',t0,2.2,1600,.10);basse('Am',t0,1.9,.32);pose(mus,cloche(hz(93),1.9),t0,.25);pose(bat,kick(),t0,.6);break
    for deb,du in((0,.62),(.675,.40),(1.125,.62)): accords(a,t0+deb,du,2200 if calme else 4600,g)
    for deb,du in((0,.6),(.675,.38),(1.125,.40),(1.575,.2)): basse(a,t0+deb,du,.30 if calme else .35)
    for i in range(4):
        t=t0+i*B
        if calme:
            if i%2==0: pose(bat,kick() if i==0 else claque(),t,.45 if i==0 else .3)
        else:
            pose(bat,kick(),t,.58)
            if i%2: pose(bat,claque(),t,.40)
            pose(bat,charl(True),t+B/2,.34,.2)
        for q in range(4): pose(bat,charl(),t+q*B/4,.40 if q%2==0 else .22,.25*(-1)**q)
    for i in range(8):
        m=MEL[(j%4)*8+i]
        if m and not calme and t0>7: x=scie(hz(m),.30,5200,(0,-8,8)).mean(1);pose(mus,x*env(len(x),.005,.12),t0+i*B/2,.075,.2);pose(mus,cloche(hz(m+12),.7),t0+i*B/2,.07,-.3)
        elif calme or t0<=7: pose(mus,pluck(hz(ACC[a][(0,2,1,3,2,3,1,2)[i]]+12),.3),t0+i*B/2,.18,(-.5,.5)[i%2])
    t0+=1.8;j+=1
for c in(8.4,9.6): pose(fx,cloche(hz(88),.4),c,.22);pose(fx,fil(bruit(.03),'band',(1500,5000))*np.exp(-T(.03)/.004),c,.4)
for k in range(5): pose(fx,cloche(hz((69,72,76,81,84)[k]),.8),13.4+k*.13,.24,(-.4,.4)[k%2])
pose(fx,cloche(hz(88),1.4),14.4,.32);pose(fx,boum(.8,70),14.4,.4)
for k in range(8): pose(fx,fil(bruit(.03),'band',(2000,7000))*np.exp(-T(.03)/.004),16.65+k*.07,.35,.2)
for k,m in enumerate((81,84,88)): pose(fx,cloche(hz(m),1.2),17.6+k*.09,.28,(-.3,.3)[k%2])
n=int(.45*S);u=np.linspace(0,1,n);cr=fil(bruit(.45),'high',1800)*(.25+.75*(rng.random(n//160+1).repeat(160)[:n]>.45))*np.sin(np.pi*u)**.35*(.6+.6*u);pose(fx,cr,18.95,.45);pose(fx,boum(1.5,70),19.35,.6);pose(fx,eclats(.8,30,(1800,6000)),19.35,.5)
carte(20.9,(76,));carte(21.6,(76,81));carte(22.4,(76,81,84));carte(23.3,(76,81,84,88),1.15)
pose(fx,balai(1.2,250,7500),23.55,.5)
for k in range(8): pose(fx,fil(bruit(.09),'high',2600)*np.exp(-T(.09)/.012),23.85+.85*(1-(1-k/8)**1.6),.12+.05*k,rng.uniform(-.6,.6))
pose(fx,boum(3.2,58),24.75,1.0);pose(fx,fil(bruit(1.8),'high',4500)*np.exp(-T(1.8)/.45),24.75,.26);pose(fx,eclats(1.6,70),24.75,.6)
for k,m in enumerate((69,76,81,84,88,93)): pose(fx,cloche(hz(m),1.8),24.75+k*.05,.30,(-.4,.4)[k%2])
t=26.65
while t<28.0: pose(fx,fil(bruit(.02),'band',(2500,8000))*np.exp(-T(.02)/.003),t,.30,rng.uniform(-.5,.5));t+=max(.028,.09-.05*(t-26.65))
pose(fx,cloche(hz(88),1.6),28.1,.32);pose(fx,cloche(hz(93),1.6),28.15,.26)
for k in range(8): pose(fx,fil(bruit(.03),'band',(1200,6000))*np.exp(-T(.03)/.005),32.9+k*.075,.4,rng.uniform(-.2,.2))
for k,m in enumerate((81,88)): pose(fx,cloche(hz(m),1.4),33.6+k*.08,.28)
pose(fx,fil(bruit(.04),'band',(1200,5000))*np.exp(-T(.04)/.005),34.6,.5);pose(fx,cloche(hz(93),1.6),34.65,.3)
ri=np.stack([rng.standard_normal(int(1.9*S)),rng.standard_normal(int(1.9*S))],1)*np.exp(-T(1.9)/.42)[:,None];ri=fil(ri,'band',(250,6500));ri/=np.sqrt((ri**2).sum(0))
rv=lambda x:np.stack([fftconvolve(x[:,c],ri[:,c])[:len(x)] for c in(0,1)],1)
pomp=np.ones(len(mus));t0=3.15
while t0<33.6:
    k=int(t0*S);n=int(.30*S);pomp[k:k+n]=np.minimum(pomp[k:k+n],.35+.65*np.linspace(0,1,n)**.7);t0+=1.8
x=(mus+.30*rv(mus))*pomp[:,None]+bas*pomp[:,None]+bat+.06*rv(bat)+fx+.33*rv(fx)
x=x[:N];x/=np.abs(x).max()*.5;x=np.tanh(x*1.1)*.8
f=int(1.3*S);x[-f:]*=np.linspace(1,0,f)[:,None]**1.4
sf.write('/tmp/film/musique36.wav',x,S)
