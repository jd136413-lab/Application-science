cd /home/claude/v/r; export NODE_PATH=$(npm root -g); rm -rf s8
PAGE=troisd/telephone.html O=s8 IMGS='Array.from({length:88},(_,i)=>[String(i).padStart(4,"0")+".jpg",i/30,"/r/ecr/"+String(i).padStart(4,"0")+".jpg"])' node ../outils/trois.js
