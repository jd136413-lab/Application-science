import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 fournaise:(d,A)=>{cp(nb(Math.round((EN?106000:170000)*out(li(d,.15,1.5))/1000)*1000),EN?'mph':'km/h',fen(d,.1,2.3));et(EN?'my surface: 10,000 °F':'ma surface : 5 500 °C',A('soleil'),fen(d,3.5,5.2),{dy:-230,dx:-80,T:46,f:OR});},
 bouclier:d=>cp('228 ×','ton poids',fen(d,2.9,4.8),{k:RG}),
 ammoniac:d=>cp(EN?'−220 °F':'−140 °C','',fen(d,1.5,2.95),{k:CY,T:130}),
 vingt:d=>cp(EN?'68 °F':'20 °C','',fen(d,1.0,3.0),{k:OR}),
 orage:(d,A)=>et('la France',A('france'),fen(d,1.0,2.8),{dy:190,T:56}),
 ecrase:d=>{cp(EN?'300 °F':'150 °C','',fen(d,.9,2.2),{k:RG});cp('23 ×','la pression sur Terre',fen(d,2.95,4.7),{k:OR});},
 sonde:(d,A)=>{et('sonde Galileo',A('sonde'),fen(d,.2,1.35),{dy:330});cp('1995','',fen(d,1.9,3.15));},
 ocean:(d,A)=>cp('hydrogène','liquide',fen(d,3.3,5.2),{k:CY,T:112}),
 coule:d=>{const v=d<1.45?1000:d<2.25?5000:10000,t0=d<1.45?.85:d<2.25?1.6:2.4;cp(nb(EN?{1000:600,5000:3000,10000:6000}[v]:v),EN?'miles':'km',fen(d,t0,d<2.25?t0+.72:3.0,.12,.06),{k:v>9000?OR:'#fff'});},
 balance:(d,A)=>et('hydrogène écrasé',A('hydro'),fen(d,1.1,3.05),{dy:150,T:46,f:OR}),
},'jupiter sol chaud soleil bouclier poids parachute ammoniac pipi chat chaud profites-en orages france écrase galileo lâché noir océan liquide coules arrêtes lourd flottes toujours mars'.split(' '));
