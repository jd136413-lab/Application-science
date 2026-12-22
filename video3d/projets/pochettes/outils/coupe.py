import cv2,sys,numpy as np
# coupe.py sortie largeur dossier:n ...
L=[]
for a in sys.argv[3:]:
    d,n=a.split(':');i=cv2.imread(f'/home/claude/v/r/{d}/{int(n):04d}.jpg');w=int(sys.argv[2]);i=cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA);cv2.putText(i,a,(5,16),0,.5,(0,255,255),1);L.append(i)
C=max(1,1900//L[0].shape[1])
while len(L)%C and len(L)>C:L.append(L[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(L[k:k+C]) for k in range(0,len(L),C)]) if len(L)>=C else np.hstack(L))
