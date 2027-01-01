import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 rapide:d=>cp(nb(Math.round((EN?2200:3500)*out(li(d,.9,2.6))/10)*10),EN?'mph':'km/h',fen(d,.85,4.5),{k:d>2.6?OR:'#fff'}),
 chauffe:d=>cp(nb(Math.round((EN?570:300)*out(li(d,3.5,4.9))/10)*10),EN?'°F':'°C',fen(d,3.45,6.1),{k:RG}),
 titane:(d,A)=>{et('aluminium',A('barre'),fen(d,.15,1.3),{dy:-420,f:'#E6ECF5'});et('titane',A('barre'),fen(d,1.7,2.9),{dy:-470,T:62,f:OR});},
 allonge:d=>cp(EN?'+ 4 inches':'+ 10 cm','de long',fen(d,2.3,4.05),{k:OR,T:130}),
 fentes:(d,A)=>et('fentes faites exprès',A('fente'),fen(d,2.4,4.0),{dy:-60,T:50,f:OR}),
 reservoir:(d,A)=>et('carburant',A('avion'),fen(d,.9,2.5),{dy:-170,f:OR}),
 atlantique:d=>{const m=Math.round(115*ios(li(d,.15,2.2)));cp((m>=60?Math.floor(m/60)+' h ':'')+String(m%60).padStart(m>=60?2:1,'0')+(m>=60?'':' min'),'New York → Londres',fen(d,.1,2.75),{k:m>=115?OR:'#fff',T:130});},
},'fuit perd carburant répare rapide air écrase chaud ramollirait titane gonfle tordraient espaces réservoir goutte allumette rien s\'éteint démarrer contact verte décolle accélère ferment missiles accélérer aucun touché atterrit refroidit rétrécit fuir'.split(' '));
