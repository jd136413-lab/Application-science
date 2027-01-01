import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 depart:d=>{cp('1990','',fen(d,.1,1.0));cp('81','passagers',fen(d,1.05,2.05),{k:OR});},
 parebrise:d=>{const v=Math.round((EN?17000:5000)*out(li(d,.5,1.7))/100)*100;cp(nb(v),EN?'feet':'mètres',fen(d,.4,2.55));},
 pression:(d,A)=>et('air sous pression',A('cabine'),fen(d,.5,1.95),{dy:-330,T:52,f:CY}),
 genoux:d=>cp(nb(EN?370:600),EN?'mph':'km/h',fen(d,3.7,5.3),{k:RG}),
 reacteur:d=>{const m=Math.round(20*ios(li(d,2.6,3.8)));cp(m+' min','',fen(d,2.5,4.2),{k:m>=20?OR:'#fff'});},
 vivant:(d,A)=>{et('os cassés',A('bras'),fen(d,2.0,2.85),{dy:-210,T:52});et('engelures',A('doigts'),fen(d,2.9,3.72),{dy:-210,T:52,f:CY});},
 retour:d=>cp('< 5 mois','plus tard',fen(d,.05,1.2),{T:130}),
 veille:d=>cp('la veille','',fen(d,.9,2.9),{T:110}),
 vis:(d,A)=>{const n=Math.round(84*li(d,.55,2.0));cp(n+' / 90','vis trop fines',fen(d,.6,2.7),{k:RG,T:130});et(EN?'1/32 inch':'moins de 1 mm',A('jeu'),fen(d,4.2,5.35),{dx:230,dy:210,T:52,f:OR});},
},'dehors vole soleil pare-brise s\'envole pression dehors commandant genoux toit ceinture jambes pique seul bouge mort lâcher moteur vivant cassés engelures pilotait veille vis fines'.split(' '));
