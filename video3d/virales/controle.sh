#!/bin/bash
# controle.sh <film> : contrôle final, 3 images par scène avec les légendes (planches /tmp/v/hab_<film>_N.jpg), fichiers présents, son, musiques
cd "$(dirname "$(realpath "$0")")"; f=$1; rm -rf /tmp/w/im/$f; ./ancres.sh $f
python3 - $f <<'P'
import json,sys,re,os
f=sys.argv[1];d=json.load(open(f+'.json'));t=sum(p['n'] for p in d['plans']);print('durée',round(d['images']/30,1),'s,',len(d['plans']),'scènes');assert t+75==d['images'],'découpage faux'
if d['images']/30>66: print('TROP LONG')
s=open(f+'_son.py').read();m=sorted(set(re.findall(r"'([a-z0-9-]+)', *[\d.]+, *-\d",s)));print('musiques',m,'' if 1<=len(m)<=3 else 'ATTENTION : 1 à 3');[print('musique absente',x) for x in m if not os.path.exists(f'/tmp/w/musiques/{x}.mp3')]
P
bash essai_hab.sh $f $(python3 -c "
import json
for p in json.load(open('$f.json'))['plans']: d=p['duree']; print(f\"{p['scene']}:{.1 if p['debut'] else 0},{d/2:.2f},{d-.1:.2f}\")")
timeout 100 python3 -W ignore ${f}_son.py /tmp/w | tail -1 && PY=python3 bash monter.sh $f /tmp/w son
