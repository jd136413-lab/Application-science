cd /home/claude/v/r/en; export LOC=en-US; export NODE_PATH=$(npm root -g) A=12000
SC=pack Q="x=1.95&d=3.6" ACT='[[0,"clic",180,500]]' DUREE=3.9 O=s1 node ../../outils/film.js &
SC=pack Q="fin=1&d=1.8" ACT='[[0,"clic",180,500]]' DUREE=1.8 O=s10 node ../../outils/film.js &
A=20000 SC=raretes Q="x=2.7" ACT='[[0,"clic",180,500]]' DUREE=4.7 O=s7 node ../../outils/film.js &
SC=ecran Q="e=collection" E=2.5 ACT='[[0.75,"clic",90,395],[1.75,"glisse",180,560,180,180,420],[2.35,"glisse",180,560,180,120,420]]' DUREE=3.6 O=ecr node ../../outils/film.js &
wait
for f in 0 1; do SC=pochette Q="f=$f" W=300 H=498 E=2 DUREE=.1 FMT=png O=poch$f node ../../outils/film.js & done
for i in 1 3; do SC=carte Q="i=$i" W=253 H=344 E=2 DUREE=.1 FMT=png O=c$i node ../../outils/film.js & done; wait
for i in 5 6 7 9; do SC=carte Q="i=$i" W=253 H=344 E=2 DUREE=.1 FMT=png O=c$i node ../../outils/film.js & done; wait
