import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,txt,pastille,note,crochet,onde,eclair,ancre,nb,OR,CY,RG}=H;const VG='#C8FF3D';
const K=new Set(['tué','noyé','nyos','volcan','soda','invisible','explose','lourd','coule','rivière','recharge','vider','réveiller','tuyau','seul','moteur','kivu','août','killed','drowned','volcano','soda','invisible','explodes','heavier','flows','river','refilling','drain','waking','pipe','motor','kivu','august']);
export async function dessine(t,F){
 const [s,d]=await H.fond(F,{ec:.15,teinte:'saturate(1.2) contrast(1.08) brightness(1.05)'});const A=n=>ancre(s,n,d);
 if(s=='accroche')H.petit('gaz coloré ici : en vrai, il est invisible',fen(d,1.1,4.5));
 if(s=='volcan'){pastille('Cameroun, 1986',540,430,58,{ech:fen(d,.35,2.2)});const p=A('gaz');if(p&&d>4.2)pastille('gaz carbonique',540,p[1]-250,52,{f:VG,ech:reb(li(d,4.45,4.65))});}
 if(s=='fond'){const p=A('eau');if(p)pastille("le poids de l'eau",540,Math.max(420,p[1]-260),54,{f:OR,ech:fen(d,.6,2.9)});}
 if(s=='eboule')pastille('21 août 1986',540,430,58,{ech:fen(d,.15,1.9)});
 if(s=='jet'){const a=A('hg'),b=A('bg');const u=ios(li(d,1.35,1.75));if(a&&b&&u>0)crochet([Math.min(905,a[0]),a[1]],[Math.min(905,a[0]),b[1]],EN?'330 ft':'100 m',{u,t:66});}
 if(s=='coule'){const p=A('gaz');if(d>1.6)pastille("plus lourd que l'air",540,430,56,{f:VG,ech:fen(d,2.0,3.7)});if(d>3.6)H.petit('gaz coloré ici : en vrai, il est invisible',fen(d,3.9,5.7));}
 if(s=='vallee'){const a=A('hg'),b=A('bg');const u=ios(li(d,.1,.4))*(1-li(d,1.0,1.15));if(a&&b&&u>0&&a[0]>60)crochet([Math.max(150,a[0]),a[1]],[Math.max(150,a[0]),b[1]],EN?'160 ft':'50 m',{u,t:60,dx:20});H.compteur(Math.round((EN?15:25)*ios(li(d,1.2,2.4)))+(EN?' miles':' km'),'parcourus',fen(d,1.15,3.1,.2,.08),{k:VG,T:140,y:450});}
 if(s=='tuyau'){const a=A('ht'),b=A('bt'),u=ios(li(d,3.0,3.5))*(1-li(d,3.9,4.05));if(a&&b&&u>0)crochet([a[0]+60,a[1]],[a[0]+60,b[1]],EN?'650 ft':'200 m',{u,t:64});const p=A('pompe');if(p&&d>4.15)pastille(d<5.5?'pompe : marche':'pompe : arrêt',Math.min(760,p[0]),p[1]-190,48,{f:d<5.5?'#38D66B':RG,k:'#fff',ech:reb(li(d,d<5.5?4.2:5.5,d<5.5?4.4:5.68))});}
 if(s=='fontaine'){const a=A('haut'),b=A('bas'),u=ios(li(d,2.55,3.0))*(1-li(d,4.2,4.35));if(a&&b&&u>0)crochet([Math.min(900,a[0]+110),b[1]-(b[1]-a[1])*1.6],[Math.min(900,a[0]+110),b[1]],EN?'120 ft':'36 m',{u,t:62});}
 if(s=='kivu'){pastille('lac Kivu',540,430,64,{ech:fen(d,1.95,2.9)});H.compteur('2 millions','de personnes autour',fen(d,3.05,4.36,.2,.08),{k:OR,T:120,y:440});}
 if(s=='boucle'){const e=d-(1.7-.35);if(e>0)eclair('#EAFFD0',.18*Math.exp(-e*8));}
 H.logo(li(t,.9,1.3));H.appli(t);H.sous(t,{cles:K});
}
