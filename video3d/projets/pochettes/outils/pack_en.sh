cd /home/claude/v/r/en; export LOC=en-US; export NODE_PATH=$(npm root -g) A=12000
SC=pack Q="x=1.0&d=3.6" ACT='[[0,"clic",180,500]]' DUREE=3.9 O=s1 node ../../outils/film.js &
SC=pack Q="fin=1&d=1.8" ACT='[[0,"clic",180,500]]' DUREE=1.8 O=s10 node ../../outils/film.js &
wait
