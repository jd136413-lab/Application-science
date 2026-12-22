# halo lumineux : halo.py dossier force [seuil] (force « a:b » = du début à la fin)
import cv2,glob,sys,numpy as np
from multiprocessing import Pool
d=sys.argv[1];A,B=[float(x) for x in (sys.argv[2]+':'+sys.argv[2]).split(':')[:2]];S=float(sys.argv[3])
L=sorted(glob.glob(d+'/*.jpg'))
def f(k):
    x=L[k];F=A+(B-A)*k/max(1,len(L)-1);i=cv2.imread(x);p=cv2.resize(i,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32);p=np.maximum(p-S,0)
    b=sum(cv2.GaussianBlur(p,(0,0),s)*w for s,w in((3,.5),(9,.4),(28,.35)));b=cv2.resize(np.clip(b*F,0,255).astype(np.uint8),(1080,1920),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(x,cv2.add(i,b),[1,95])
if __name__=='__main__': Pool(4).map(f,range(len(L)))
