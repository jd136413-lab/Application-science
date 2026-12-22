cd /home/claude/v/r/en; export LOC=en-US; export NODE_PATH=$(npm root -g)
export SC=ouvrir A=24000 ACT="$(cat act.json)" DE0=3.6 COURBE='[[3.6,1.25],[3.85,1.5],[4.35,2.0],[5.3,4.05],[5.6,4.42],[6.15,5.4],[6.95,6.55],[7.5,7.4],[8.3,8.45],[8.85,9.4],[10.1,11.75],[11.6,13.35],[12.15,14.0],[14.6,17.0],[19.6,22.0]]'
[ -n "$TOUT" ] && DUREE=5.4 O=ouv1 node ../../outils/film.js &
[ -n "$TOUT" ] && DE=9 DUREE=9.6 O=ouv2 node ../../outils/film.js &
[ -n "$TOUT$TROIS" ] && DE=13.2 DUREE=15.8 O=ouv3 node ../../outils/film.js &
[ -n "$TOUT" ] && VIDE=1 DE=15.8 DUREE=15.8 O=ouv_vide node ../../outils/film.js &
wait
