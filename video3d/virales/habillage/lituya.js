import * as H from './commun.js';
const {X,li,ios,out,mix,reb,fen,txt,pastille,note,cercle,crochet,onde,eclair,halo,titre,mots,marque,soustitres,ancre,nb,EN,OR,CY,RG,M}=H;
const MT=[[0,0],[.55,8],[2.18,100],[3.13,300],[4.55,524],[5.4,516],[6.4,470]];
const haut=t=>{for(let i=1;i<MT.length;i++)if(t<=MT[i][0]){const u=li(t,MT[i-1][0],MT[i][0]);return mix(MT[i-1][1],MT[i][1],u);}return 470;};
export async function dessine(t,F){
 const app=H.debut('boucle')-2.05,flou=t>=app&&t<H.debut('boucle')?18*ios(li(t,app,app+.2)):0;
 const [s,d]=await H.fond(F,{flou});
 marque(t,li(t,5.6,5.9)*(1-li(t,app-.1,app))) ;
 if(s=='accroche'){
  EN?titre(t,-.3,2.86,mots(0,0,3),mots(0,3,6),'EIFFEL TOWER',M[0].mots[6][1],{y:1312}):titre(t,-.3,2.86,mots(0,0,4),mots(0,4,7),'LA TOUR EIFFEL',M[0].mots[7][1],{y:1312});
  const e=M[1].mots,te=e[EN?8:6][1];titre(t,3.0,5.46,e.slice(0,EN?4:3),EN?e.slice(4,7):e.slice(3,6),EN?'A 7-YEAR-OLD BOY':'UN ENFANT DE 7 ANS',te,{y:470,v:0,T:128,k:'#FFE14D',hc:'#FF7A2A'});
  const p=ancre(s,'fils',d),a=li(t,te,te+.4);if(p&&a>0)cercle(p[0],p[1],mix(46,104,ios(li(d,3.4,4.9))),a,{k:'#FFE14D',a:1-li(t,5.3,5.45)});
 }
 if(s=='seisme'){
  const a=fen(t,5.7,8.0);txt('ALASKA',520,520,170,{ech:.7+.3*a,a:li(a,0,.5),k:'#fff',b:.08});txt('9 juillet 1958 · 22 h 16',520,600,58,{g:700,a:li(a,.3,1),k:OR,b:.1});
  // sismographe
  const q=fen(t,7.75,9.0,.2,.2);if(q>0){X.save();X.globalAlpha=li(q,0,.6);X.shadowColor='rgba(0,0,0,.7)';X.shadowBlur=12;X.strokeStyle=RG;X.lineWidth=7;X.lineJoin='round';X.beginPath();for(let i=0;i<=150;i++){const u=i/150,w=t-(1-u)*1.1,z=w<7.85?.02:Math.exp(-(w-7.85)*1.1),y=520+150*z*(Math.sin(w*95)*.6+Math.sin(w*61+1)*.5);i?X.lineTo(120+800*u,y):X.moveTo(120,y);}X.stroke();X.restore();pastille('Magnitude 7,8',520,740,62,{f:RG,k:'#fff',ech:reb(li(t,8.0,8.25))*(1-li(t,8.85,9))});}
  const n=Math.min(12,Math.max(0,Math.floor((d-3.62)/.088)+1)),v=fen(t,9.05,11.25,.12,.2);if(v>0){const z=n<12?1+.10*(1-((d-3.62)/.088%1)):1+.22*Math.exp(-(d-4.68)*6);halo(520,560,480,'#FFB020',.28*v);txt(String(Math.max(1,n)),520,600,300,{k:OR,ech:z*v,b:.06});txt('pyramides de Khéops',520,690,66,{a:v});pastille('30 millions de m³ de roche',520,785,46,{ech:reb(li(t,10.1,10.35))*(1-li(t,11.1,11.25)),f:'#fff'});}
  eclair('#FFE7C2',.45*Math.exp(-Math.max(0,d-5.15)*7)*(d>=5.15));
 }
 if(s=='gifle'){
  const R=haut(d),g=[0,100,200,300,400,524].map(q=>[q,ancre(s,'m'+q,d)]),a=ios(li(d,.9,1.3))*(1-li(d,5.9,6.08));
  if(a>0&&g[0][1]){ // la règle suit la pente
   const x=Math.max(...g.map(q=>q[1][0]))>250?170:150;X.save();X.globalAlpha=a;X.lineCap='round';X.shadowColor='rgba(0,5,20,.9)';X.shadowBlur=10;const y0=g[0][1][1],y5=g[5][1][1],hy=R=>{for(let i=1;i<6;i++)if(R<=g[i][0]){return mix(g[i-1][1][1],g[i][1][1],li(R,g[i-1][0],g[i][0]));}return y5;};
   X.strokeStyle='rgba(255,255,255,.45)';X.lineWidth=10;X.beginPath();X.moveTo(x,y0);X.lineTo(x,y5);X.stroke();X.strokeStyle=CY;X.lineWidth=14;X.beginPath();X.moveTo(x,y0);X.lineTo(x,hy(R));X.stroke();
   for(const [q,p] of g){X.strokeStyle='#fff';X.lineWidth=6;X.beginPath();X.moveTo(x-22,p[1]);X.lineTo(x+22,p[1]);X.stroke();}X.restore();
   for(const [q,p] of g)if(q)txt(EN?nb(Math.round(q*.3281)*10):String(q),x-34,p[1]+13,38,{al:'right',g:700,a:a*(R>=q?1:.55),k:R>=q?CY:'#fff'});
   X.save();X.globalAlpha=.8*a;X.setLineDash([16,16]);X.strokeStyle=CY;X.lineWidth=5;X.beginPath();X.moveTo(x+30,hy(R));X.lineTo(900,hy(R));X.stroke();X.restore();}
  const A0=ancre(s,'tour',d);if(A0){const v=reb(li(d,.55,.8))*(1-li(d,5.9,6.05)),dp=R>=330&&d<4.7;pastille(R>=330?'Tour Eiffel : dépassée !':'Tour Eiffel : 330 m',Math.min(A0[0],760),A0[1]-62,R>=330?44:42,{f:R>=330?RG:OR,k:R>=330?'#fff':'#231500',ech:v*(dp?1+.18*Math.exp(-(d-3.3)*7)*(d>3.3):1)});}
  const v=ios(li(d,1.5,1.8))*(1-li(d,5.92,6.08)),fi=d>=4.55;if(v>0){const z=fi?1+.25*Math.exp(-(d-4.55)*5):1;halo(520,1350,520,fi?'#FFC93F':'#2AB7E8',(fi?.5:.2)*v);txt(nb(Math.round(Math.min(524,R<524&&fi?524:R)*(EN?3.2825:1)/(EN?10:1))*(EN?10:1))+(EN?' ft':' m'),520,1400,EN?(fi?200:170):fi?230:190,{k:fi?OR:'#fff',ech:z*(.7+.3*v),a:v,b:.07});if(fi)onde(520,1330,li(d,4.55,5.2),'#FFE9A8');}
 }
 if(s=='course'){const v=fen(d,.55,3.15),k=Math.round(150*out(li(d,.6,1.9)));if(v>0){X.save();X.translate(540,560);X.scale(v,v);X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=20;X.lineCap='round';X.lineWidth=30;X.strokeStyle='rgba(255,255,255,.25)';X.beginPath();X.arc(0,40,190,Math.PI*.85,Math.PI*2.15);X.stroke();X.strokeStyle=RG;X.beginPath();X.arc(0,40,190,Math.PI*.85,Math.PI*(.85+1.3*.86*k/150));X.stroke();X.restore();txt(EN?(k>=150?'90+':String(Math.round(k*.6))):(k>=150?'+ de ':'')+k,540,610,k>=150?104:140,{a:li(v,0,.5),ech:v});txt(EN?'mph':'km/h',540,680,54,{g:700,a:li(v,0,.5),k:'#E9ECFF'});}
  // filets de vitesse
  X.save();X.globalCompositeOperation='lighter';X.strokeStyle='rgba(190,230,255,.20)';X.lineWidth=3;for(let i=0;i<34;i++){const r=(i*2.399)%6.283,u=((d*1.9+i*.137)%1),r0=520+700*u;X.globalAlpha=Math.sin(Math.PI*u)*.9;X.beginPath();X.moveTo(540+Math.cos(r)*r0,900+Math.sin(r)*r0*1.5);X.lineTo(540+Math.cos(r)*(r0+150),900+Math.sin(r)*(r0+150)*1.5);X.stroke();}X.restore();}
 if(s=='pont'){const p=ancre(s,'vague',d);if(p)note([960,p[1]+40],[770,p[1]-230],'La vague',54,{a:1-li(d,2.3,2.45),p2:li(d,.75,1.15),f:RG,kt:'#fff'});}
 if(s=='ancre'){const p=ancre(s,'ancre',d);const v=li(d,.95,1.15);if(p&&v>0){cercle(p[0],p[1]-40,190,v,{k:RG,l:12});const z=2-1*out(li(d,1.05,1.25));if(d>1.05)pastille('COINCÉE',540,620,120,{f:RG,k:'#fff',rot:-.07,ech:z,a:li(d,1.05,1.12)});}}
 if(s=='mur'){const a=ancre(s,'bas',d),b=ancre(s,'haut',d),u=out(li(d,.1,.45));if(a&&b&&d>.1)crochet([905,a[1]],[905,Math.max(330,b[1])],'20 m',{u,dx:-40,t:78});if(d>.6)pastille('un immeuble de 7 étages',500,470,50,{ech:reb(li(d,.62,.85))});}
 if(s=='casse'){const p=ancre(s,'maillon',d)||[540,900],e=d-.42;if(e>=0){eclair('#FFF1D0',.75*Math.exp(-e*13));onde(p[0],p[1],li(e,0,.4),'#FFD9A0');txt('CRAC !',540,560,250,{k:OR,ech:1.5-.5*out(li(e,0,.14)),rot:-.08,a:li(e,0,.05),b:.07});}}
 if(s=='calme'){const v=reb(li(t,30.3,30.55));if(v>0){halo(520,560,560,'#FFC93F',.35*v);txt('SAUVÉS',520,600,220,{k:OR,ech:(.6+.4*v),a:li(v,0,.4),b:.07});}}
 if(s=='espace'&&t<app){const p=ancre(s,'cicatrice',d);const v=li(d,.35,.85);if(p)note([p[0],p[1]],[470,430],'Forêt arrachée en 1958',56,{a:1-li(t,app-.2,app-.05),p2:v,f:OR,k:OR});if(d>1.9)pastille('visible par satellite',500,530,44,{ech:reb(li(d,1.95,2.2))*(1-li(t,app-.2,app-.05))});}
 if(t>=app&&s=='espace')H.recherche(t-app);
 if(s=='boucle'){const m=M.at(-1).mots;EN?titre(t,H.debut('boucle')+.02,99,m.slice(0,3),null,'WHAT WOULD YOU DO?',m[3][1],{y:1340}):titre(t,H.debut('boucle')+.02,99,m.slice(0,2),m.slice(2,5),'TU FAIS QUOI ?',m[5][1]);}
 if(!['accroche','boucle','gifle'].includes(s))soustitres(t,s=='espace'&&t>=app?1330:1500);
 if(s=='gifle')soustitres(t,1540);
 // fondu de lumière aux coupes fortes
 for(const n of ['gifle','mur','espace'])eclair('#DDF4FF',.30*Math.exp(-(t-H.debut(n))*14)*(t>=H.debut(n)));
}
