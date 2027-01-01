#!/bin/bash
# essai.sh <film> <scène>:t1,t2 … : images d'essai (24 %, un cœur, chacun son tour), planche /tmp/v/es_<film>.jpg. RES=45 ECH=12 pour mieux voir une image.
f=$1; shift; cd "$(dirname "$(realpath "$0")")"; O=/tmp/v/es/$f/$(date +%H%M%S); mkdir -p $O
for a in "$@"; do s=${a%%:*}; d=$(python3 -c "import json;print(next(p['duree'] for p in json.load(open('$f.json'))['plans'] if p['scene']=='$s'))") || { echo "scène inconnue $s"; continue; }; echo "$s $d ${a#*:}"; done |
xargs -P 4 -L 1 bash -c './place_libre.sh timeout 400 python3 -W ignore rendre.py --film '$f' --scene $0 --duree $1 --t $2 --res '${RES:-24}' --ech '${ECH:-5}' --fils 1 --sortie '$O' > '$O'/$0.log 2>&1 || (echo "ERREUR $0"; grep -v "^00:" '$O'/$0.log | tail -6)'
I=(); for a in "$@"; do I+=($(ls $O/${a%%:*}/*.jpg 2>/dev/null)); done
python3 - /tmp/v/es_$f.jpg ${COL:-6} "${I[@]}" <<'P'
import sys
from PIL import Image, ImageDraw
o,c,F=sys.argv[1],int(sys.argv[2]),sys.argv[3:]
n=len(F); c=min(c,n); w=300 if n>3 else 480; h=w*16//9; P=Image.new('RGB',((w+4)*c,(h+22)*-(-n//c)))
for i,f in enumerate(F):
    x,y=(i%c)*(w+4),(i//c)*(h+22); P.paste(Image.open(f).resize((w,h)),(x,y+18)); ImageDraw.Draw(P).text((x+4,y+3),'/'.join(f.split('/')[-2:]),fill='white')
P.save(o,quality=88)
P
grep -h "rendu" $O/*.log | grep -v "^00" | awk '{n++;s+=$NF;if($NF>6)print "lent :",$0}END{print n" images, "s/n" s en moyenne"}'
