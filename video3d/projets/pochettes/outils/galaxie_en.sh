cd /home/claude/v/r/en; export LOC=en-US; export NODE_PATH=$(npm root -g); rm -rf s6
for k in 0 1 2; do PAGE=troisd/galaxie.html?l=en O=s6 IMGS="Array.from({length:88},(_,i)=>i).filter(i=>i%3==$k).map(i=>{const t=i/30,v=Math.min(1,t/2.75),u=.16*v+.84*v*v*(3-2*v);return [String(i).padStart(4,'0')+'.jpg',t,u*.965,.16*t*u]})" node ../../outils/trois.js & done; wait
python3 ../../outils/halo.py s6 0:.95 40
