#!/bin/bash
# monter.sh <film ou film-en> <dossier de travail> <étape : images | habiller | son | video> : assemble la vidéo finale
set -e
f=$1; B=${f%_sm}; B=${B%-en}; W=$(realpath "$2"); V=$(realpath "$(dirname "$0")"); cd "$W"; S=$f; [ $f = $B ] && S=$f-fr; PY=${PY:-env/bin/python}
N=$($PY -c "import json;print(json.load(open('$V/$B.json'))['images'])"); D=$($PY -c "print($N/30)")
case $3 in
images)  # scènes de la branche rendus-video (déjà extraites dans rendus/<film>/) → une image par fichier
  for s in $($PY -c "import json;print(*[p['scene'] for p in json.load(open('$V/$B.json'))['plans']])"); do
    [ -f rendus/$f/$s.mp4 ] || { echo "manque $s"; continue; }
    rm -rf im/$f/$s; mkdir -p im/$f/$s
    ffmpeg -v error -nostdin -i rendus/$f/$s.mp4 -start_number 0 -q:v 2 -vf "scale=in_range=tv:out_range=pc,format=yuvj444p" im/$f/$s/%04d.jpg
    echo "$s $(ls im/$f/$s | wc -l)"
  done;;
habiller) rm -rf fin/$f; mkdir -p fin/$f; for p in 0 1 2 3; do node $V/filmer.js $f . fin/$f 0-$((N-1)) $p 4 2>&1 | grep -v 404 & done; wait; ls fin/$f | wc -l;;
son)     # mise à −14 LUFS
  L=$(ffmpeg -hide_banner -nostats -i son_$f.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/ I:/{print $2}' | tail -1)
  G=$($PY -c "print(round(-14-($L),2))"); echo "$L LUFS, gain $G dB"
  ffmpeg -v error -y -i son_$f.wav -af "highpass=f=30,volume=${G}dB,aresample=192000,alimiter=limit=0.6:level=disabled,aresample=48000" -t $D son_$f.final.wav;;
video)   ffmpeg -v error -y -framerate 30 -i fin/$f/%04d.jpg -i son_$f.final.wav -t $D -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -profile:v high \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709" -c:a aac -b:a 256k -ar 48000 -movflags +faststart $S.mp4
  ffmpeg -hide_banner -i $S.mp4 2>&1 | grep -E "Duration|Stream"; ffmpeg -hide_banner -nostats -i $S.mp4 -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:";;
esac
