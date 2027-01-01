#!/bin/bash
# ancres.sh <film> : positions des repères de toutes les scènes (sans calcul d'image)
cd "$(dirname "$(realpath "$0")")"; f=$1; mkdir -p /tmp/w/ancres/$f
python3 -c "
import json
for p in json.load(open('$f.json'))['plans']: print(p['scene'],p['duree'],f\"0-{p['n']-1}\")" | xargs -P 2 -L 1 bash -c './place_libre.sh python3 -W ignore rendre.py --film '$f' --scene $0 --duree $1 --images $2 --ancres --sortie /tmp/w/ancres/'$f' > /tmp/w/ancres/'$f'/$0.log 2>&1 || { echo "ERREUR $0"; grep -v "^00:" /tmp/w/ancres/'$f'/$0.log | tail -4; }'
ls /tmp/w/ancres/$f/*.json | wc -l
