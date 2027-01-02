import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 poids:d=>cp(EN?'2,000 lb':'900 kg','',fen(d,.36,1.46),{k:OR,T:130}),
 nevada_:(d,A)=>{cp('1957','Nevada',fen(d,.25,1.75),{k:OR});et('bombe',A('bombe'),fen(d,2.45,3.85),{dx:290,dy:0,T:56,f:RG,k:'#fff'});},
 calcul:(d,A)=>et('oups',A('dessin'),fen(d,1.62,2.4),{dx:60,dy:120,T:60,f:OR}),
 camera:d=>{const n=Math.round(1000*out(li(d,2.15,2.75)));cp(nb(n),EN?'frames per second':'images par seconde',fen(d,2.1,3.18),{k:n>=1000?OR:'#fff'});},
 pellicule:(d,A)=>{et('1 image',A('haut'),fen(d,.42,1.22),{dy:-10,T:62,f:OR});H.petit('reconstitution',fen(d,.25,2.2));},
 vitesse:d=>{const v=(EN?125000:200000)*out(li(d,.35,2.1));cp('> '+nb(Math.round(v/1000)*1000),EN?'mph (calculated)':'km/h (calculés)',fen(d,.3,3.0),{k:v>=(EN?124500:199500)?RG:'#fff',T:130});},
 marseille:(d,A)=>{const n=Math.min(12,Math.round(12*li(d,.16,1.42)));cp(n+' s','Marseille → Paris',fen(d,.1,1.78),{k:n>=12?OR:'#fff',y:400,T:130});},
 colonne:(d,A)=>{const u=fen(d,1.72,2.62),a=A('bas'),b=A('haut');if(a&&b&&u>0)H.crochet(a,b,'',{u});if(a&&b)et(EN?'33 feet':'10 m',[a[0]+150,(a[1]+b[1])/2],u,{dx:20,T:70,f:OR});et('l\'air',A('toi'),fen(d,.35,1.0),{dx:330,dy:-330,T:56,f:CY});},
 brule:d=>cp(EN?'< 1 second':'< 1 seconde','',fen(d,2.0,3.35),{k:OR,T:112}),
 etoile:(d,A)=>et('↑',A('etoile'),fen(d,.75,1.75),{dx:150,dy:30,T:60,f:OR}),
},"bombe atomique décoller kilos acier personne jamais retrouvés nevada puits soude couvercle contenir calcul caméra images boum seule rien vitesse paris quitter terre espace air eau mur brûlé étoile filante l'envers extraterrestre appelle".split(' '));
