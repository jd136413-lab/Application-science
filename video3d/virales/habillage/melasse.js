import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 vague:(d,A)=>{const u=fen(d,.95,2.4),a=A('bas'),b=A('haut');if(a&&b&&u>0){const y=Math.max(150,b[1]);H.crochet([905,a[1]],[905,y],'',{u});et(EN?'26 feet':'8 m',[905,Math.max(420,(a[1]+y)/2-60)],u,{dx:-100,T:72,f:OR});}},
 boston:(d,A)=>et(EN?'50 feet tall':'15 m de haut',A('cuve'),fen(d,.35,1.45),{dy:-70,T:54}),
 bascule:(d,A)=>et(EN?'≈ 13,000 tons':'≈ 12 000 tonnes',A('cuve'),fen(d,.28,1.4),{dy:-90,T:56,f:OR}),
 part:d=>{const v=(EN?35:56)*out(li(d,.30,1.05));cp(String(Math.round(v)),EN?'mph at the start':'km/h au départ',fen(d,.25,2.05),{k:v>=(EN?34.5:55.5)?RG:'#fff'});},
 cuillere:(d,A)=>et('viscosité',A('fil'),fen(d,1.75,2.95),{dx:230,dy:-30,T:60,f:OR}),
 dense:(d,A)=>et(EN?'≈ 1.4 × water':'≈ 1,4 × l’eau',A('eau'),fen(d,.18,1.2),{dx:40,dy:-20,T:54,f:CY}),
 froid:(d,A)=>{const u=fen(d,1.9,2.7);cp('≈ 3 ×','plus épais',u,{k:OR,T:130});H.petit('de 10 à 0 °C',u);},
},"vague sirop dépasse sprinteur boston cuve noir mélasse lourd eiffel acier déchire lent cuillère colle freine montagne dense poids avalanche arrache maisons tord métro s'arrête piège froid épaissit secours engluent fuyait enfants seaux réparée repeinte marron cacher fuites".split(' '));
