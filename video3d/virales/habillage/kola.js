import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 assiette:(d,A)=>{const c=(a,b,s,t0,t1,x=0)=>{const p=A(a),q=A(b);if(p&&q)H.crochet(p,q,s,{u:ios(li(d,t0,t0+.35))*(1-li(d,t1-.15,t1)),t:60,dx:x});};if(d<1.7)c('a1','a2',EN?'9 inches':'23 cm',.8,1.65);else if(d<3.3)c('som','fond',EN?'29,032 ft':nb(8849)+' m',2.1,3.25);else c('haut','som',EN?'2 miles':'3 km',3.45,4.3);},
 urss:d=>cp('1970','Union soviétique',fen(d,.15,1.9)),
 pointe:(d,A)=>{et('seule la pointe tourne',A('pointe'),fen(d,.35,1.5),{dy:60,T:48,f:OR});et('boue sous pression',A('boue'),fen(d,1.6,3.0),{dy:-20,T:48});},
 fossiles:(d,A)=>{cp(EN?'4 miles':'6 km','sous terre',fen(d,.15,1.5),{T:130});cp(EN?'2 billion':'2 milliards','d’années',fen(d,3.1,4.7),{k:OR,T:118});},
 coince:(d,A)=>{cp('1984','',fen(d,.2,1.7));const p=A('haut'),q=A('bas');if(p&&q&&d>2.8)H.crochet([Math.min(900,p[0]),Math.max(430,p[1])],[Math.min(900,q[0]),Math.min(1300,q[1])],EN?'3 miles':'5 km',{u:ios(li(d,3.0,3.4))*(1-li(d,5.2,5.35)),t:64});},
 detour:d=>{cp('1989','',fen(d,2.1,3.0));const v=Math.round((EN?40230:12262)*(1-Math.pow(1-li(d,3.05,4.42),2)));cp(nb(v),EN?'feet':'mètres',fen(d,3.0,5.1),{k:d>4.4?OR:'#fff'});},
 thermo:(d,A)=>{et(EN?'212 °F':'100 °C',A('cent'),fen(d,.25,1.3),{dx:170,T:58});et(EN?'356 °F':'180 °C',A('q180'),fen(d,1.75,2.65),{dx:170,T:70,f:RG,k:'#fff'});},
 centre:(d,A)=>{const p=A('haut'),q=A('centre');if(p&&q)H.crochet([p[0],Math.max(330,p[1])],[q[0],Math.min(1330,q[1])],EN?'3,951 miles':nb(6359)+' km',{u:ios(li(d,1.2,1.8))*(1-li(d,3.1,3.25)),t:62});},
 legende:(d,A)=>H.petit('légende',fen(d,.3,2.9)),
 cinema:d=>cp('FAUX','',fen(d,.15,1.75),{k:RG,T:170}),
},'trou profond assiette everest creuser terre casse pointe boue fossiles marins eau casse coincés record chaud molle referme centre pomme peau cris enfer faux horreur couvercle vérifier'.split(' '));
