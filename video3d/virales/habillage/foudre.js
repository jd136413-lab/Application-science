import * as H from './commun.js';
const EN=H.EN,{li,fen,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 depart:d=>cp('1969','',fen(d,.10,1.35),{k:'#fff',T:170}),
 trente:d=>{const n=Math.round(36*li(d,.15,1.62));cp(n+' s','après le décollage',fen(d,.10,2.25),{k:n>=36?OR:'#fff',y:1180,T:140});},
 second:d=>cp('52 s','après le décollage',fen(d,.02,.95),{k:OR,y:1180,T:140}),
 haut:(d,A)=>et('haut ?',A('pole'),fen(d,.15,1.52),{T:56,f:OR}),
 arret:(d,A)=>et("arrêt d'urgence",A('manche'),fen(d,.15,1.12),{dx:-90,dy:-470,T:50,f:RG,k:'#fff'}),
 clic:(d,A)=>et('SCE → AUX',A('bouton'),fen(d,.75,1.90),{dy:-90,T:54,f:OR}),
 toile:(d,A)=>et('3 parachutes pliés',A('para'),fen(d,.75,1.62),{dy:330,T:52}),
 orage:d=>cp('0','éclair avant le décollage',fen(d,1.30,2.24),{k:CY,T:170,y:440}),
 declenche:(d,A)=>et('fusée + feu = un fil géant',A('bas'),fen(d,1.05,2.48),{dy:30,T:50,f:OR}),
},"foudre frapper fusée trois hommes éclair apollo lune piles débranchent alarmes deuxième haut arrêter absurdes jeune ingénieur reconnaît raté seul bouton chef commandant quoi astronaute clic vrais sauvés presque abîmé parachutes impossible rien équipage s'ouvrent ouf fou orage éclairs déclenchés".split(' '));
