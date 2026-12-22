cd /home/claude/v/r/en; export LOC=en-US; export NODE_PATH=$(npm root -g); rm -rf s8
PAGE=troisd/telephone.html?l=en O=s8 IMGS='Array.from({length:88},(_,i)=>[String(i).padStart(4,"0")+".jpg",i/30,"/r/en/ecr/"+String(i).padStart(4,"0")+".jpg"])' node ../../outils/trois.js
