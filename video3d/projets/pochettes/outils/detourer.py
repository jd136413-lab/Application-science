import cv2,numpy as np
im=cv2.imread('/home/claude/v/ph/dragon.jpg');h,w=im.shape[:2]
s=cv2.resize(im,(1024,768),interpolation=cv2.INTER_AREA);f=s.astype(np.int32)
b,g,r=f[...,0],f[...,1],f[...,2]
bleu=(b-r>22)&(b-g>8)
m=np.full(s.shape[:2],cv2.GC_PR_BGD,np.uint8)
# zone autour de l'animal
poly=np.array([[180,300],[290,90],[380,-5],[470,0],[560,120],[680,180],[860,340],[860,500],[720,500],[560,480],[625,630],[470,640],[355,725],[280,720],[280,560],[200,530],[170,400]],np.int32)
z=np.zeros_like(m);cv2.fillPoly(z,[poly],1)
m[(z==1)&bleu]=cv2.GC_PR_FGD
m[z==0]=cv2.GC_BGD
sur=(b-r>60)&(z==1); m[sur]=cv2.GC_FGD
cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
k=((m==1)|(m==3)).astype(np.uint8)
n,l,st,_=cv2.connectedComponentsWithStats(k); i=l[330,480] or 1+np.argmax(st[1:,4]); k=(l==i).astype(np.uint8)
# boucher les petits trous
inv=1-k;n,l,st,_=cv2.connectedComponentsWithStats(inv)
for j in range(1,n):
    if st[j,4]<260: k[l==j]=1
a=cv2.resize(k.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a=cv2.GaussianBlur(a,(0,0),2.2);a=np.clip((a-.42)/.30,0,1)
F=im.astype(np.int32);olive=cv2.GaussianBlur(((F[...,1]>F[...,0]+2)).astype(np.float32),(0,0),1.5);yy,xx=np.mgrid[0:h,0:w];tete=((xx-1260)**2+(yy-430)**2)<110**2;a=np.where(tete,a,a*np.clip(1.6-2.2*olive,0,1)).astype(np.float32)
# retirer l'olive sur les bords : couleur prise à l'intérieur
ero=cv2.erode((a>.95).astype(np.uint8),np.ones((3,3)),iterations=2)
dist,lab=cv2.distanceTransformWithLabels(1-ero,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
ys,xs=np.where(ero==1);lut=np.zeros((lab.max()+1,3),np.uint8);lut[lab[ys,xs]]=im[ys,xs]
col=np.where((ero==1)[...,None],im,lut[lab])
out=np.dstack([col,(a*255).astype(np.uint8)])
cv2.imwrite('/home/claude/v/ph/dragon_detoure.png',out,[cv2.IMWRITE_PNG_COMPRESSION,1])
fond=np.full_like(im,(30,12,14)); v=(col*a[...,None]+fond*(1-a[...,None])).astype(np.uint8)
cv2.imwrite('/home/claude/v/ph/essai.jpg',cv2.resize(v,(1200,900)))

# photo sans l'animal (la carte, quand il en sort)
p=cv2.resize(im,(1024,768),interpolation=cv2.INTER_AREA);mm=cv2.dilate((cv2.resize(a,(1024,768))>.02).astype(np.uint8),np.ones((3,3)),iterations=9)
# remplissage doux : moyenne des alentours a plusieurs echelles
f=p.astype(np.float32);q=1-mm.astype(np.float32);res=f.copy();fait=q.copy()
for sg in (6,12,25,50,100):
    n=cv2.GaussianBlur(f*q[...,None],(0,0),sg);d=cv2.GaussianBlur(q,(0,0),sg)
    ok=(d>.12)&(fait==0);res[ok]=(n[ok]/d[ok][:,None]);fait[ok]=1
n=cv2.GaussianBlur(f*q[...,None],(0,0),100);d=cv2.GaussianBlur(q,(0,0),100);r_=fait==0;res[r_]=n[r_]/d[r_][:,None]
md=cv2.GaussianBlur(mm.astype(np.float32),(0,0),3)[...,None]
lisse=cv2.GaussianBlur(res,(0,0),7);g_=np.random.default_rng(1).normal(0,1,(768,1024,1)).astype(np.float32);g_=(cv2.GaussianBlur(g_,(0,0),2.5)*30)[...,None]
cv2.imwrite('/home/claude/v/ph/dragon_vide.jpg',np.clip(f*(1-md)+(lisse+g_)*md,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
