import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 arrache:d=>cp(nb(Math.round((EN?17500:28000)*out(li(d,.15,1.1))/100)*100),EN?'mph':'km/h',fen(d,.1,2.05),{k:RG}),
 haut:d=>{const v=Math.round((EN?22000:36000)*ios(li(d,.5,3.0))/100)*100;cp(nb(v),EN?'miles':'km',fen(d,.4,3.95),{k:v>=(EN?22000:36000)?OR:'#fff'});cp('immobile','vu d’ici',fen(d,4.1,5.25),{k:OR,T:120});},
 casse:d=>{const v=Math.round((EN?19:30)*ios(li(d,.15,1.5)));cp(v+(EN?' miles':' km'),'d’acier',fen(d,.1,1.85),{k:v>=(EN?18:28)?RG:'#fff',T:130});},
 nano:d=>{cp('100 ×','plus solide',fen(d,.75,2.0),{k:OR});cp('nanotubes','de carbone',fen(d,2.05,3.3),{T:112});},
 contre:(d,A)=>et('contrepoids',A('poids'),fen(d,2.2,3.45),{dy:-170,f:OR}),
 echelle:d=>{const v=Math.round((EN?60000:96000)*ios(li(d,.1,1.7))/1000)*1000;cp(nb(v),EN?'miles':'km',fen(d,.05,2.15),{k:OR});cp('¼','du chemin vers la Lune',fen(d,2.2,3.7),{T:150});},
 monte:d=>{const v=Math.round((EN?250:400)*ios(li(d,.5,2.3)));cp(nb(v)+(EN?' miles':' km'),'d’altitude',fen(d,.4,2.8),{T:130});},
 tombe:(d,A)=>{et('en chute libre',A('st'),fen(d,.3,2.0),{dy:-190,f:CY});et('posé sur un plancher',A('plancher'),fen(d,2.5,3.85),{dy:90,T:48,f:OR});},
 semaine:d=>cp('7 jours','dans la cabine',fen(d,.25,1.7),{k:OR,T:130}),
 japon:(d,A)=>{const a=A('g'),b=A('d');if(a&&b&&d>2.3)H.crochet([a[0],a[1]+215],[b[0],b[1]+215],EN?'20 inches':'50 cm',{u:ios(li(d,2.4,2.8))*(1-li(d,3.85,4.0)),t:66});},
},'ascenseur espace arrache haut câble acier casse nanotubes carbone bas contrepoids lune fronde flottes flottent tombent plancher semaine musique japonais étages'.split(' '));
