import * as H from './commun.js';
const {X,li,ios,out,mix,reb,fen,txt,pastille,note,cercle,crochet,onde,eclair,halo,titre,mots,marque,soustitres,ancre,nb,EN,OR,CY,RG,M}=H;
export async function dessine(t,F){
 const B=H.debut('boucle'),app=B-2.05,flou=t>=app&&t<B?18*ios(li(t,app,app+.2)):0;
 const [s,d]=await H.fond(F,{flou,ec:.32});
 marque(t,li(t,5.2,5.5)*(1-li(t,app-.1,app)));
 if(s=='accroche'){
  eclair('#BFE2FF',.8*Math.exp(-(d-.38)*8)*(d>=.38));onde(540,925,li(d,.38,1.0),'#9CD0FF',1100);
  const m=M[0].mots;titre(t,-.3,3.5,m.slice(0,EN?3:4),EN?m.slice(3,7):m.slice(4,8),EN?'PARTICLE ACCELERATOR':'ACCÉLÉRATEUR',m[EN?7:8][1],{y:1290,T:140});
  const e=M[1].mots;titre(t,3.6,4.98,e.slice(0,EN?2:3),null,EN?'SURVIVED!':'SURVÉCU !',e[EN?2:3][1],{y:1318,T:150,k:CY,hc:'#2A8CFF'});
 }
 if(s=='tunnel'){
  const a=fen(d,.05,1.75,.16,.12);if(a>0){txt('1978',540,560,250,{ech:.7+.3*a,a:li(a,0,.5),b:.06});txt('URSS · 13 juillet',540,650,64,{g:700,a:li(a,.3,1),k:OR,b:.1});}
  pastille('panne',540,520,84,{f:RG,k:'#fff',ech:reb(li(t,8.85,9.05))*(1-li(t,9.38,9.46)),rot:-.04});
  const e=t-9.47;if(e>=0){eclair('#FF4A3A',.35*Math.exp(-e*6));const c=Math.sin(e*18)>-.4?1:.35;txt('EN MARCHE',540,560,150,{k:RG,a:c,ech:1.4-.4*out(li(e,0,.15)),b:.07});pastille('la sécurité ne marche plus',540,670,46,{ech:reb(li(e,.35,.58))});}
 }
 if(s=='course'){const v=fen(d,.05,2.2,.16,.1),k=99.99*out(li(d,.1,1.3));if(v>0){halo(540,560,420,'#2A8CFF',.35*v);txt(EN?k.toFixed(2)+'%':k.toFixed(2).replace('.',',')+' %',540,560,190,{k:k>99.98?OR:'#fff',ech:v*(k>99.98?1+.12*Math.exp(-(d-1.2)*6):1),b:.065});txt('de la vitesse de la lumière',540,640,54,{g:700,a:li(v,0,.5)});}}
 if(s=='traverse'){
  const p=ancre(s,'pointe',d);if(d>=.33)onde(...(ancre(s,'nuque',d)||[300,800]).slice(0,2),li(d,.35,.8),'#FFD9A0',420);
  const a=ancre(s,'nuque',d),b=ancre(s,'nez',d);if(a)note([a[0],a[1]],[Math.max(190,Math.min(890,a[0])),470],'la nuque',56,{p2:li(d,.95,1.3),a:1-li(d,2.0,2.15)});if(b&&d>2.05)note([b[0],b[1]],[Math.max(190,Math.min(860,b[0])),1180],'le nez',56,{p2:li(d,2.05,2.4),f:OR,k:OR,a:1-li(d,2.62,2.76)});
 }
 if(s=='oeil'){
  const e=d-.55;if(e>=0){eclair('#FFF4DC',1.0*Math.exp(-e*4.5));const v=fen(d,.75,2.45,.18,.2);if(v>0){halo(540,500,520,'#FFC93F',.4*v);txt('× '+nb(Math.max(1,Math.round(1000*out(li(d,.8,1.9))))),540,520,230,{k:OR,ech:v,b:.065});txt('soleils',540,610,72,{g:700,a:li(v,0,.5)});}}
  pastille('douleur : 0',540,520,90,{f:'#fff',ech:reb(li(t,19.2,19.42))});
 }
 if(s=='dose'){
  const v=ios(li(d,.12,.35))*(1-li(d,2.9,3.03));if(v>0){X.save();X.globalAlpha=v;X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=30;X.fillStyle='rgba(5,10,24,.80)';H.boite(100,380,880,330,40);X.fill();X.restore();
   txt('dose mortelle (corps entier)',150,445,40,{al:'left',g:700,b:0,a:v});X.save();X.globalAlpha=v;X.fillStyle=CY;H.boite(150,466,9,46,4);X.fill();X.restore();txt('5 grays',178,504,46,{al:'left',k:CY,b:0,a:v});
   const u=out(li(d,.95,2.3));txt('reçu sur ce trait',150,585,40,{al:'left',g:700,b:0,a:v});X.save();X.globalAlpha=v;X.fillStyle=RG;H.boite(150,606,Math.max(9,780*u),62,14);X.fill();X.restore();if(u>0)txt(nb(Math.round(2000*u/10)*10)+' grays',175,653,46,{al:'left',k:'#fff',b:.08,a:v});
   const w=reb(li(d,2.2,2.42))*(1-li(d,2.9,3.03));pastille('400 fois plus',540,1220,110,{f:RG,k:'#fff',rot:-.05,ech:w});}
 }
 if(s=='gonfle'){
  const a=fen(d,.35,1.3,.16,.12);if(a>0)txt('« … »',540,540,190,{a:li(a,0,.5),ech:.7+.3*a});
  const p=ancre(s,'joue',d),z=li(d,2.0,2.45);if(p&&z>0)cercle(p[0],p[1]-20,270,z,{k:RG,l:11,a:1-li(d,3.05,3.18)});
  pastille('la moitié gauche',540,450,56,{f:RG,k:'#fff',ech:reb(li(d,2.15,2.38))*(1-li(d,3.05,3.18))});
 }
 if(s=='medecins'){
  const a=fen(d,.12,1.35,.16,.12);if(a>0){txt('pronostic',540,440,56,{g:700,a:li(a,.2,1)});pastille('MORT CERTAINE',540,530,92,{f:RG,k:'#fff',ech:a,rot:-.04});}
  const b=t-27.95;if(b>=0&&t<28.62)pastille('toujours vivant',540,500,84,{f:'#3DDC84',ech:reb(li(b,0,.2))*(1-li(t,28.5,28.62))});
  const e=d-2.40;if(e>=0){eclair('#FFE9B8',.35*Math.exp(-e*8));txt('DOCTEUR',540,520,190,{k:OR,ech:1.5-.5*out(li(e,0,.15)),a:li(e,0,.05),b:.07});}
 }
 if(s=='rides'&&t<app){
  const h=ancre(s,'haut',d),q=ancre(s,'bas',d),v=li(d,.3,.7)*(1-li(t,app-.2,app-.05));if(h&&q&&v>0){X.save();X.globalAlpha=.75*v;X.setLineDash([14,16]);X.lineWidth=5;X.strokeStyle='#fff';X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=8;X.beginPath();X.moveTo(mix(h[0],h[0],1),mix(h[1],470,.9));X.lineTo(mix(h[0],q[0],1),q[1]+20);X.stroke();X.restore();}
  const n=Math.round(mix(0,19,ios(li(d,.55,2.5)))),w=reb(li(d,.45,.65))*(1-li(t,app-.2,app-.05));if(w>0)txt(EN?'+'+n+' years':'+ '+n+' ans',540,430,120,{k:OR,ech:w,b:.08});
  pastille('paralysée',820,1290,50,{f:CY,ech:reb(li(d,.75,1.0))*(1-li(t,app-.2,app-.05))});pastille('normale',255,1290,50,{f:'#fff',ech:reb(li(d,1.0,1.25))*(1-li(t,app-.2,app-.05))});
 }
 if(t>=app&&s=='rides')H.recherche(t-app);
 if(s=='boucle'){const m=M.at(-1).mots;EN?titre(t,B+.05,99,m.slice(0,3),null,'TOLD ANYONE?',m[3][1],{y:1340,T:150}):titre(t,B+.05,99,m.slice(0,2),m.slice(2,5),"À QUELQU'UN ?",m[6][1],{y:1290,T:150});}
 if(!['accroche','boucle'].includes(s))soustitres(t,s=='rides'&&t>=app?1330:1500);
}
