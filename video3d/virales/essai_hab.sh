#!/bin/bash
# essai_hab.sh film scene:t,t … : images d'essai légères + habillage, planche
f=$1; shift; cd /home/claude/application-science/video3d/virales; W=/tmp/w
python3 - $f "$@" > /tmp/v/hab_$f.txt <<'P'
import json,sys
f=sys.argv[1];J={p['scene']:p for p in json.load(open(f+'.json'))['plans']}
for a in sys.argv[2:]:
    s,t=a.split(':')
    for x in t.split(','):
        k=min(J[s]['n']-1,round(float(x)*30));print(f,s,J[s]['duree'],k,J[s]['debut']+k)
P
xargs -P 2 -L 1 bash -c '[ -f /tmp/w/im/$0/$1/$(printf %04d $3).jpg ] || python3 -W ignore rendre.py --film $0 --scene $1 --duree $2 --images $3-$3 --res 28 --ech 6 --fils 2 --sortie /tmp/w/im/$0 >/dev/null 2>&1' < /tmp/v/hab_$f.txt
L=$(awk '{printf "%s%s",s,$5;s=","}' /tmp/v/hab_$f.txt); mkdir -p $W/fin/$f
node filmer.js $f $W $W/fin/$f $L 0 1 2>&1 | grep -v 404 | head -8
python3 - $f $L <<'P'
import sys
from PIL import Image
f=sys.argv[1];F=[f"/tmp/w/fin/{f}/{int(k):04d}.jpg" for k in sys.argv[2].split(',')]
n=len(F);w,h=300,533;c=7;P=Image.new('RGB',((w+4)*min(c,n),(h+4)*-(-n//c)))
for i,x in enumerate(F):P.paste(Image.open(x).resize((w,h)),((i%c)*(w+4),(i//c)*(h+4)))
P.save(f'/tmp/v/hab_{f}.jpg',quality=88)
P
