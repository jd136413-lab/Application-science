import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 gare:d=>cp('2013','',fen(d,.45,1.75),{T:120}),
 tour:(d,A)=>et('en chantier',A('haut'),fen(d,.75,1.7),{dy:-70,T:50,f:OR}),
 rayons:(d,A)=>et('façade creuse',A('tour'),fen(d,.65,1.5),{dx:-60,dy:-60,T:50,f:OR}),
 lames:(d,A)=>et("lames d'ombre",A('lames'),fen(d,1.95,2.8),{dx:60,dy:-190,T:50,f:OR}),
 degres:d=>{const k=li(d,2.45,3.5);if(d<2.4)cp(String(Math.round(36*out(li(d,.5,1.2)))),EN?'°C expected':'°C prévus',fen(d,.6,2.35),{});else cp(String(Math.round(36+36*ios(k))),EN?'°C or more':'°C et plus',fen(d,2.4,4.0),{k:k>.5?RG:'#fff'});},
 vegas:(d,A)=>et('même creux',A('creux'),fen(d,1.75,2.55),{dy:-150,T:52,f:OR}),
 ajoute:(d,A)=>et('en 2014',A('lame'),fen(d,1.0,1.9),{dx:-40,dy:-120,T:52,f:OR}),
 toits:d=>cp(EN?'up to ×15':"jusqu'à ×15",EN?'vs. direct sunlight':'par rapport au soleil direct',fen(d,.35,1.68),{k:OR,T:104}),
 passants:d=>cp(EN?'without clouds':'sans nuages','',fen(d,.1,1.45),{T:96}),
},"gratte-ciel fondre voiture forme londres 2013 gare heure rétroviseur fondu tour finie creuse cuillère vitres soleil même endroit journaliste cuire œuf rien lames ombre supprimées économiser 36 degrés double pire hôtel vegas défaut piscine cheveux roussi ajouter calculé fort toits nuages affaiblissaient passants brûlés sauvée météo pourrie".split(' '));
