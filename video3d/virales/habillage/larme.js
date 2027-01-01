import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 fonte:(d,A)=>et('eau froide',A('eau'),fen(d,1.55,3.0),{f:CY}),
 durcit:(d,A)=>{et('dur',A('bord'),fen(d,.35,1.6),{dy:-150,T:62});et('mou et brûlant',A('coeur'),fen(d,2.0,3.65),{dy:40,T:58,f:RG,k:'#fff'});},
 ecrase:d=>cp(nb(Math.round(7000*out(li(d,2.0,3.0))/100)*100)+' ×','la pression de l’air',fen(d,1.95,4.55),{k:OR}),
 queue:(d,A)=>et('mine de crayon',A('mine'),fen(d,1.55,2.7),{dy:-170}),
 course:d=>{const v=Math.round(6000*out(li(d,.4,1.5))/100)*100;cp((v>=6000?'+ de ':'')+nb(EN?Math.round(v*.62/100)*100:v),EN?'mph':'km/h',fen(d,.35,3.7),{k:v>=6000?OR:'#fff',T:v>=6000?130:150});},
 roi:d=>{cp('1661','',fen(d,.1,2.1));cp('+ de 350 ans','pour tout comprendre',fen(d,3.3,5.8),{k:OR,T:112});},
 tel:(d,A)=>et('même astuce',A('tel'),fen(d,1.2,2.55),{dy:-120}),
},'explose expose eau durcit mou brûlant tire surface écrasée fissure voiture tient queue casses tendu élastique tête balle poudre roi téléphone exploser'.split(' '));
