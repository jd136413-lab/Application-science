import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 minuscule:(d,A)=>{const u=fen(d,1.5,2.82),a=A('g'),b=A('d');if(a&&b&&u>0)H.crochet([a[0],a[1]-100],[b[0],b[1]-100],'',{u});et(EN?'37 miles':'60 km',a&&b&&[(a[0]+b[0])/2,a[1]],u,{dy:-205,T:76,f:OR});H.petit('exemple : un trou noir de 10 Soleils',u);},
 geant:d=>cp(nb(Math.round(4e6*out(li(d,.1,1.05))/1e5)*1e5),'Soleils',fen(d,.1,1.82),{y:330,T:94,k:d>1?OR:'#fff'}),
 bord:(d,A)=>et('le bord',A('bord'),fen(d,.15,1.15),{dy:-70,T:50}),
 pareil:(d,A)=>et('≈',A('egal'),fen(d,2.3,3.4),{T:84,f:OR}),
 hublot:d=>H.petit('ce que voient tes amis',fen(d,.35,4.3)),
 doute:(d,A)=>et('ton image',A('dehors'),fen(d,1.5,2.12),{dy:-90,T:52}),
 minute:d=>cp(Math.round(66*Math.pow(li(d,0,2.8),1.15))+' s',d>2.75?'au grand maximum':'',fen(d,.3,3.05),{y:330,T:120,k:d>2.5?RG:'#fff'}),
 dixieme:d=>cp(EN?'≈ 0.1 s':'≈ 0,1 s','avant la fin',fen(d,.72,2.16),{y:330,T:120,k:OR}),
},"trou noir spaghetti minuscule pieds tête nouille bord géant galaxie millions soleils rien chatouille grand pareil ralentir rougir figer dedans dehors dernière lumière demi-tour fond tombe centre futur fuir demain minute échappé spaghettis non dixième seconde".split(' '));
