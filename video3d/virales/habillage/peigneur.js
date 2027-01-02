import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,fen,OR,CY,RG,etiq:et,compteur:cp,crochet:cr}=H;
export const dessine=H.film({
 vide:d=>{const n=Math.min(3,1+Math.floor(2.999*li(d,.05,.75)));cp(String(n),EN?(n>1?'hours':'hour'):(n>1?'heures':'heure'),fen(d,.05,1.7),{k:n>2?OR:'#fff'});},
 louisiane:(d,A)=>{const u=fen(d,3.85,4.7),a=A('haut'),b=A('bas');if(a&&b&&u>0)cr(a,b,EN?'10 ft':'3 m',{u,T:56,t:58});},
 tour:d=>{const v=(EN?150:45)*out(li(d,.45,1.05));cp(String(Math.round(v)),EN?'feet':'mètres',fen(d,.45,2.3),{k:v>=(EN?149.5:44.5)?RG:'#fff'});},
 mine:(d,A)=>{const u=fen(d,2.25,2.97),a=A('haut'),b=A('bas');if(a&&b&&u>0)cr(a,b,EN?'75 ft':'23 m',{u,t:58});},
 mineurs:d=>{const v=Math.round(50*out(li(d,.15,.75)));cp(String(v),EN?'people':'personnes',fen(d,.15,1.65),{k:v>=50?OR:'#fff'});},
 avale:d=>{const v=Math.min(11,1+Math.floor(10.999*li(d,.1,1.0)));cp(String(v),v>1?'barges':'barge',fen(d,.08,1.56),{k:v>10?RG:'#fff'});},
 canal:(d,A)=>{et('vers la mer',A('fleche'),fen(d,.55,1.8),{dy:-235,T:52});et('vers le lac',A('fleche'),fen(d,2.1,2.7),{dy:-235,T:52,f:OR});},
 remonte:d=>{const n=d<.8?1:2;cp(EN?'day '+n:'jour '+n,'',fen(d,.08,1.7),{T:120,k:n>1?OR:'#fff'});},
 pizza:(d,A)=>et('suspect n° 1',A('trou'),fen(d,.35,1.75),{dx:-210,dy:30,T:52,f:OR}),
},"bouchon vide pétrole lac piscine foreuse bloque s'enfuit tour pic mine sel immeuble électricien clignoter lumière vivants dissout grandit barges canal l'envers mer cascade louisiane plein remontent bouchons doute trou pizza l'enquête trancher l'eau".split(' '));
