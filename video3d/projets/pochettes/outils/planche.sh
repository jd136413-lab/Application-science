#!/bin/bash
# planche.sh dossier sortie colonnes largeur
ls $1/*.jpg | head -60 > /tmp/l_$$; montage @/tmp/l_$$ -tile $3x -geometry $4x+4+4 $2 2>/dev/null || python3 - "$@" <<'P'
import sys,glob,cv2,numpy as np
d,o,c,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
f=sorted(glob.glob(d+'/*.jpg'))[:60];I=[cv2.imread(x) for x in f];h=int(I[0].shape[0]*w/I[0].shape[1]);I=[cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA) for i in I]
for i,x in zip(I,f): cv2.putText(i,x[-8:-4],(4,14),0,.45,(0,255,255),1)
while len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]))
P
