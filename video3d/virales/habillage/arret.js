import * as H from './commun.js';
const EN=H.EN,{li,ios,out,mix,reb,fen,nb,OR,CY,RG,etiq:et,compteur:cp}=H;
export const dessine=H.film({
 paris:d=>{const v=(EN?680:1100)*out(li(d,.95,1.75));cp(nb(Math.round(v/10)*10),EN?'mph':'km/h',fen(d,.95,2.75),{k:v>=(EN?675:1095)?RG:'#fff'});},
 avion:(d,A)=>et('est →',A('toi'),fen(d,.75,2.0),{dy:-230,T:60,f:OR}),
 pole:(d,A)=>et('axe de la Terre',A('axe'),fen(d,1.0,2.55),{dy:0,T:54,f:OR}),
 bosse:(d,A)=>{const u=fen(d,3.3,4.25),a=A('bas'),b=A('haut');if(a&&b&&u>0)H.crochet(a,b,'',{u});et(EN?'5 miles':'8 km',[(a[0]+b[0])/2,a[1]],u,{dy:-130,T:76,f:OR});H.petit('très exagéré',u);},
 france_:(d,A)=>{et('Pyrénées',A('pyr'),fen(d,1.7,2.4),{dy:-120,T:54});et('Alpes',A('alpes'),fen(d,2.45,3.05),{dx:-300,dy:270,T:58});},
 marche:(d,A)=>et('Amérique →',A('panneau'),fen(d,1.7,3.05),{dx:-10,T:44,f:OR}),
 creme:d=>{const n=Math.min(6,1+Math.floor(5.999*li(d,1.9,2.5)));cp(String(n),'mois de soleil',fen(d,1.85,3.35),{k:n>5?OR:'#fff'});},
 relance:d=>{cp('elle freine','',fen(d,.55,1.7),{k:RG,T:104});cp('elle relance','',fen(d,3.1,4.0),{k:OR,T:104});},
},"arrête coup toi non emportait est avion souffle rase villes mer mur rien silence pire gonflait équateur bosse coule pôles noyée montagnes continent géant émerge monde amérique pied crème solaire lune freine relance millions".split(' '));
