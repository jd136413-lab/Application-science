cd /home/claude/v/r/en; export NODE_PATH=$(npm root -g) LOC=en-US A=15000
A=24000 SC=atlas W=1488 H=2016 E=2 DUREE=.1 FMT=png O=atlas node ../../outils/film.js &
SC=carte W=253 H=344 E=4 DUREE=.1 FMT=png O=carte node ../../outils/film.js &
SC=pochette Q="f=0" W=300 H=498 E=2 DUREE=.1 FMT=png O=poch0 node ../../outils/film.js &
SC=pochette Q="f=1" W=300 H=498 E=2 DUREE=.1 FMT=png O=poch1 node ../../outils/film.js & wait
for i in 1 3 5; do SC=carte Q="i=$i" W=253 H=344 E=2 DUREE=.1 FMT=png O=c$i node ../../outils/film.js & done; wait
for i in 6 7 9; do SC=carte Q="i=$i" W=253 H=344 E=2 DUREE=.1 FMT=png O=c$i node ../../outils/film.js & done; wait
