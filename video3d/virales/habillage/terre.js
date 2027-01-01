import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,txt,pastille,crochet,onde,eclair,ancre,nb,OR,CY,RG}=H;
const K=new Set(['trou','océan','espagne','nouvelle-zélande','mur','coincé','surprise','rien','remontes','retombes','jaillis','balançoire','hole','ocean','spain','zealand','wall','stuck','surprise','nothing','back','burst','swing']);
export async function dessine(t,F){
 const [s,d]=await H.fond(F,{ec:.16,teinte:'saturate(1.2) contrast(1.07) brightness(1.05)'});const A=n=>ancre(s,n,d);
 if(s=='saut')H.petit('jouet : pas du tout à l’échelle',fen(d,.5,2.6));
 if(s=='ocean'&&d<2.1){const p=A('mer');if(p)pastille('océan Pacifique',p[0],p[1]-250,50,{ech:fen(d,.55,2.0)});}
 if(s=='espagne'){const p=A('espagne'),q=A('nz');if(p)pastille('Espagne',Math.max(200,Math.min(880,p[0])),p[1]-190,58,{ech:fen(d,.05,.95)});if(q)pastille('Nouvelle-Zélande',540,q[1]-300,58,{ech:fen(d,1.95,3.2)});}
 if(s=='tourne'){const p=A('haut'),q=A('bas'),c=(p,g)=>[mix(p[0],540,g),mix(p[1],960,g)];if(p&&d>1.2&&d<3){const z=c(p,.24);pastille('plus vite',Math.max(170,Math.min(900,z[0])),z[1],50,{f:RG,k:'#fff',ech:fen(d,1.95,2.98)});}if(q&&d<3){const z=c(q,.45);pastille('moins vite',z[0],z[1],42,{f:OR,ech:fen(d,2.42,2.98)});}const e=d-4.13;if(e>0){eclair('#fff',.35*Math.exp(-e*14));}}
 if(s=='pole'){const p=A('nord'),q=A('sud');if(d>1.75){if(p)pastille('pôle Nord',540,p[1]-70,48,{ech:reb(li(d,1.75,1.95))});if(q)pastille('pôle Sud',540,q[1]+170,48,{ech:reb(li(d,1.9,2.1))});}}
 if(s=='air'){H.compteur(nb(Math.round((EN?120:200)*out(li(d,.2,1.5)))),EN?'mph':'km/h',fen(d,.15,2.9),{k:d>1.5?RG:'#fff'});}
 if(s=='vite'){const v=d<1.4?0:mix(0,EN?22200:35700,Math.pow(li(d,1.45,4.55),1.5));H.compteur(nb(Math.round(v/100)*100),EN?'mph':'km/h',fen(d,1.45,5.1,.2,.1),{k:v>(EN?18600:30000)?OR:'#fff',T:v>(EN?18600:30000)?168:150});}
 if(s=='chaud'){H.compteur((EN?'over ':'+ de ')+nb(Math.round((EN?9000:5000)*out(li(d,.35,1.8))/100)*100),EN?'°F':'°C',fen(d,.3,3.5,.2,.1),{k:RG,T:128});}
 if(s=='centre'){const a=fen(d,.9,2.55);H.compteur(EN?'0 lb':'0 kg','sur la balance',a,{k:OR});}
 if(s=='remonte'){const m=Math.round(mix(20,38,ios(li(d,.2,2.6))));H.compteur(m+' min','depuis ton saut',fen(d,.2,3.72,.2,.08),{k:m>=38?OR:'#fff'});}
 if(s=='glace'||s=='jaillit'){const a=A('hg'),b=A('bg');if(a&&b){const t0=s=='glace'?1.55:3.75,u=ios(li(d,t0,t0+.45))*(1-li(d,s=='glace'?4.85:5.45,s=='glace'?5:5.6));if(u>0&&d>(s=='glace'?0:2.2)){const x=s=='glace'?Math.min(900,a[0]):Math.max(180,a[0]);crochet([x,a[1]],[x,b[1]],EN?'9,300 ft':nb(2800)+' m',{u,t:62,dx:s=='glace'?-10:10});}}}
 if(s=='jaillit'){const e=d-2.42;if(e>0)eclair('#EAF7FF',.4*Math.exp(-e*9));}
 if(s=='balance')H.compteur('76 min',"l'aller-retour",fen(d,.35,2.98,.2,.1),{k:OR,T:130});
 H.logo(li(t,.9,1.3));H.appli(t);H.sous(t,{cles:K});
}
