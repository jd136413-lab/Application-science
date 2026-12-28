# efface le petit point lumineux resté dans le ciel à côté de l'antenne ; v/ -> n/
import json,sys,os,numpy as np
from PIL import Image
P=json.load(open('/tmp/fusee/point.json'));os.makedirs('/tmp/fusee/n',exist_ok=True)
for i in range(int(sys.argv[1]),int(sys.argv[2])):
    A=np.array(Image.open(f'/tmp/fusee/v/{i:04d}.jpg'));x,y=map(round,P[i]);r=7+i//40
    if y-r>=0:
        y0,y1=y-r,y+r+1;g=A[y0:y1,x-r-2:x-r].astype(float).mean(1);d=A[y0:y1,x+r+1:x+r+3].astype(float).mean(1);w=np.linspace(0,1,2*r+1)[None,:,None];A[y0:y1,x-r:x+r+1]=(g[:,None]*(1-w)+d[:,None]*w).astype(np.uint8)
    elif y+r>0:
        y1=y+r+1;g=A[:y1,x-r-2:x-r].astype(float).mean(1);d=A[:y1,x+r+1:x+r+3].astype(float).mean(1);w=np.linspace(0,1,2*r+1)[None,:,None];A[:y1,x-r:x+r+1]=(g[:,None]*(1-w)+d[:,None]*w).astype(np.uint8)
    Image.fromarray(A).save(f'/tmp/fusee/n/{i:04d}.jpg',quality=96)
