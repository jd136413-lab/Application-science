import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,txt,pastille,crochet,onde,eclair,ancre,nb,X,OR,CY,RG,boite}=H;
const K=new Set(['nasa','lâcher','exploser','geler','pire','everest','bouillir','salive','sang','oxygène','cerveau','s\'éteint','s\'effondre','oreille','déjeuner','nasa','failed','explode','freeze','worse','everest','boil','boiling','saliva','blood','oxygen','brain','collapses','earache','lunch']);
// temps affiché du chrono : [début du film, fin, valeur au début, valeur à la fin]
const CH=[[1.85,3.47,14,12.9],[10.44,12.37,14,12.6],[12.37,15.96,12.6,11],[15.96,20.13,11,9],[30.22,33.07,7,5.2],[33.07,36.33,5.2,3.8],[36.33,41.6,3.8,.1],[41.6,43.65,0,0]];
export async function dessine(t,F){
 const [s,d]=await H.fond(F,{ec:.14,teinte:'saturate(1.22) contrast(1.08) brightness(1.04)'});const A=n=>ancre(s,n,d);
 const z=CH.find(q=>t>=q[0]&&t<q[1]);
 if(z&&s!='chambre'){const v=mix(z[2],z[3],li(t,z[0],z[1])),n=Math.ceil(v-.001),a=z===CH[0]||z===CH[1]?reb(li(t,z[0],z[0]+.22)):1;H.chrono(v/14,String(n),a,{k:n<=4?RG:OR,...(s=='poumons'?{x:900,y:380,R:92}:{})});}
 if(s=='accroche'&&d<.5)eclair('#fff',.35*Math.exp(-d*9));
 if(s=='chambre'){H.petit('scène reconstituée, personnage imaginaire',fen(d,.35,3.6));pastille('NASA, 1966',540,430,62,{ech:fen(d,.35,1.85)});const a=fen(d,2.0,5.5);if(a>0){const v=1-ios(li(d,2.1,5.0));txt('air',540,410,52,{g:700,a});X.save();X.globalAlpha=li(a,0,.5);X.fillStyle='rgba(6,14,32,.7)';boite(290,440,500,46,23);X.fill();X.fillStyle=v<.25?RG:CY;boite(297,447,Math.max(32,486*v),32,16);X.fill();X.restore();}}
 if(s=='tuyau'){const e=d-1.42;if(e>0)eclair('#fff',.5*Math.exp(-e*12));}
 if(s=='explose'){const e=d-1.72;if(e>0)eclair('#fff',.35*Math.exp(-e*12));}
 if(s=='pression'){pastille("l'air appuie",540,440,60,{f:'#2E7BFF',k:'#fff',ech:fen(d,1.55,2.75)});pastille('le couvercle : l’air',540,440,54,{f:'#2E7BFF',k:'#fff',ech:fen(d,3.75,5.1)});}
 if(s=='everest'){H.compteur(EN?'160 °F':'70 °C','ça bout déjà',fen(d,.95,2.5,.2,.1),{k:RG,T:130,y:440});}
 if(s=='bout')H.compteur(EN?'98.6 °F':'37 °C','la chaleur de ton corps',fen(d,.55,2.35,.2,.08),{k:RG,T:130,y:440});
 if(s=='sang')pastille('sous pression',540,640,52,{ech:fen(d,1.9,3.15)});
 if(s=='poumons'){const p=A('o2');if(p&&d<3.3)pastille('oxygène',Math.min(820,p[0]+250),Math.max(560,p[1]+30),50,{f:'#2E9BFF',k:'#fff',ech:fen(d,1.6,3.2)});}
 if(s=='tombe'){const e=d-1.62;if(e>0)onde(540,1150,li(e,0,.5),'#fff',500);}
 if(s=='vannes'){const v=Math.round(87*ios(li(d,1.0,4.0)));H.compteur(v+' s','',fen(d,.9,5.0,.2,.15),{k:v>=87?OR:'#fff'});}
 H.logo(li(t,.9,1.3));H.appli(t);H.sous(t,{cles:K});
}
