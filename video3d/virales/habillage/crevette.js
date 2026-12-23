import * as H from './commun.js';
const {X,li,ios,out,mix,reb,fen,txt,pastille,note,cercle,crochet,onde,eclair,halo,titre,mots,marque,soustitres,ancre,nb,EN,OR,CY,RG,M}=H;
function etoile(x,y,r,a,k){X.save();X.translate(x,y);X.rotate(a);X.fillStyle=k;X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=10;X.beginPath();for(let i=0;i<10;i++){const q=i%2?r*.45:r;X.lineTo(Math.cos(i*Math.PI/5)*q,Math.sin(i*Math.PI/5)*q);}X.closePath();X.fill();X.restore();}
function jauge(v,k,max,s,u,x=540,y=560){if(v<=0)return;X.save();X.translate(x,y);X.scale(v,v);X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=20;X.lineCap='round';X.lineWidth=30;X.strokeStyle='rgba(255,255,255,.25)';X.beginPath();X.arc(0,40,190,Math.PI*.85,Math.PI*2.15);X.stroke();X.strokeStyle=RG;X.beginPath();X.arc(0,40,190,Math.PI*.85,Math.PI*(.85+1.3*.9*k/max));X.stroke();X.restore();txt(s,x,y+60,150,{a:li(v,0,.5),ech:v});txt(u,x,y+130,54,{g:700,a:li(v,0,.5),k:'#E9ECFF'});}
export async function dessine(t,F){
 const B=H.debut('boucle'),app=B-2.05,flou=t>=app&&t<B?18*ios(li(t,app,app+.2)):0;
 const [s,d]=await H.fond(F,{flou});
 marque(t,li(t,5.2,5.5)*(1-li(t,app-.1,app)));
 if(s=='accroche'){
  for(const [q,a,k] of [[.42,.40,'#CFF3FF'],[1.19,.75,'#FFE7B8']])eclair(k,a*Math.exp(-(d-q)*10)*(d>=q));
  const p=ancre(s,'bulle',d);if(p&&d>1.19){halo(p[0],p[1],620,'#FFC46A',.9*Math.exp(-(d-1.19)*6));onde(p[0],p[1],li(d,1.19,1.75),'#FFE9C0',1100);}
  titre(t,-.3,2.12,mots(0,0,3),null,EN?'A GUN':'UN PISTOLET',M[0].mots[3][1],{y:1330,T:165});
  const m=M[1].mots;titre(t,2.22,5.1,m.slice(0,4),m.slice(4,8),EN?'THE SUN!':'LE SOLEIL !',m[9][1],{y:1290,T:165});
  if(t>=m[9][1]){const q=ancre(s,'pince',d);if(q)halo(q[0],q[1],380,'#FFB040',.55*(1-li(t,4.95,5.1)));}
 }
 if(s=='pouce'){
  const a=ancre(s,'queue',d),b=ancre(s,'tete',d),v=out(li(d,.35,.7))*(1-li(d,1.45,1.58));if(a&&b&&v>0)crochet([62,a[1]-190],[862,a[1]-190],'3,5 cm',{u:v,t:80});
  pastille('ton pouce : 6 cm',540,470,58,{f:'#fff',ech:reb(li(d,1.0,1.22))*(1-li(d,1.5,1.62))});
  const p=ancre(s,'pince',d),z=li(d,2.35,2.8);if(p&&z>0){cercle(p[0]+30,p[1],250,li(d,2.2,2.6),{k:OR,l:12});note([p[0]+30,p[1]-250],[540,430],'presque la moitié de son corps',48,{p2:z,f:OR,k:OR});}
 }
 if(s=='arme'){
  const n=fen(d,.12,1.0,.15,.08);if(n>0){const k=li(d,.12,.95);txt('ARMEMENT',540,500,60,{a:li(n,0,.5),k:'#fff'});X.save();X.globalAlpha=li(n,0,.5);X.fillStyle='rgba(4,10,26,.65)';H.boite(240,540,600,44,22);X.fill();X.fillStyle=k>.8?RG:OR;H.boite(246,546,Math.max(32,588*k),32,16);X.fill();X.restore();}
  const e=d-1.05;if(e>=0){eclair('#E6FAFF',.65*Math.exp(-e*12));const p=ancre(s,'pince',d);if(p)onde(p[0]+250,p[1],li(e,0,.45),'#CFF3FF');txt('CLAC !',540,540,260,{k:OR,ech:1.5-.5*out(li(e,0,.14)),rot:-.07,a:li(e,0,.05),b:.07});pastille("en moins d'une milliseconde",540,660,48,{ech:reb(li(e,.18,.38))});}
 }
 if(s=='jet'){
  const k=Math.round(100*out(li(d,.15,1.15)));jauge(fen(d,.12,2.3),k,110,String(EN?Math.round(k*.6):k),EN?'mph':'km/h');
  const e=d-3.0;if(e>=0){const p=ancre(s,'bulle',d);if(p&&e<.6){onde(p[0],p[1],li(e,0,.55),'#BFF0FF',700);}}
  const p=ancre(s,'bulle',d),h=ancre(s,'bord',d),z=li(d,3.75,4.2);if(p&&h&&z>0)note([h[0]+20,h[1]+6],[540,500],"du vide, puis de la vapeur d'eau",48,{p2:z,f:CY,k:CY});
  pastille('ralenti extrême',540,1660,40,{a:.92*li(d,.3,.5)*(1-li(d,4.8,4.95)),f:'rgba(6,16,38,.78)',k:'#fff',g:700});
 }
 if(s=='eclair'){
  eclair('#FFF6E0',1.0*Math.exp(-d*5.5));
  const b=d-2.46,v=fen(d,.12,2.36,.2,.12);
  if(v>0){const k=4000*out(li(d,.15,1.0)),z=k>=3999?1+.2*Math.exp(-(d-1.0)*6)*(d>1):1;halo(540,480,480,'#FF9A2A',.35*v);txt(EN?(k>=3999?'7,000+ °F':nb(Math.round((k*1.75)/50)*50)+' °F'):(k>=3999?'+ de ':'')+nb(Math.round(k/50)*50)+' °C',540,520,k>=3999?140:150,{k:OR,ech:v*z,b:.075,max:900});
   // échelle : lave, bulle, Soleil
   const x0=150,x1=930,y=620,g=q=>mix(x0,x1,q/6000),a=ios(li(d,.7,1.0))*(1-li(d,2.25,2.36));if(a>0){X.save();X.globalAlpha=a;X.lineCap='round';X.lineWidth=22;X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=12;X.strokeStyle='rgba(255,255,255,.25)';X.beginPath();X.moveTo(x0,y);X.lineTo(x1,y);X.stroke();const G=X.createLinearGradient(x0,0,x1,0);G.addColorStop(0,'#FF4A2A');G.addColorStop(1,'#FFE14D');X.strokeStyle=G;X.beginPath();X.moveTo(x0,y);X.lineTo(g(4000*out(li(d,.75,1.25))),y);X.stroke();X.restore();for(const [q,n,z] of [[1200,'lave',.95],[4000,'cette bulle',1.15],[5500,'Soleil',1.35]]){const w=reb(li(d,z,z+.2))*a;if(w>0){X.save();X.globalAlpha=a;X.fillStyle='#fff';X.beginPath();X.arc(g(q),y,17*w,0,7);X.fill();X.restore();txt(n,g(q),y+66,40,{g:700,a:w});}}}}
  if(b>=0){eclair('#EAF7FF',.7*Math.exp(-b*9));txt('BANG !',540,570,250,{k:'#fff',ech:1.6-.6*out(li(b,0,.13))+.03*Math.sin(b*60)*Math.exp(-b*4),rot:.05,a:li(b,0,.05),b:.07});pastille("210 décibels sous l'eau",540,690,56,{f:RG,k:'#fff',ech:reb(li(b,.45,.7))});}
 }
 if(s=='proie'){
  eclair('#DDF4FF',.35*Math.exp(-d*9));const p=ancre(s,'poisson',d);
  if(p&&d>.45){const a=li(d,.45,.7);for(let i=0;i<5;i++){const q=d*3.2+i*1.2566;etoile(p[0]+Math.cos(q)*170,p[1]-150+Math.sin(q)*42,(26+8*Math.sin(q))*reb(a),q,OR);}}
  const e=M[9].mots[3][1],z=t-e;if(z>=0&&d<2.85)pastille('ASSOMMÉE',540,480,112,{f:RG,k:'#fff',rot:-.06,ech:2-out(li(z,0,.18)),a:li(z,0,.06)});
  pastille('sans aucun contact',540,640,52,{ech:reb(li(t,23.2,23.45))});
 }
 if(s=='sonar'&&t<app){
  // écran de sonar brouillé
  const v=fen(d,.35,app-H.debut('sonar')-.02,.25,.15);if(v>0){const x=540,y=625,R=205;X.save();X.translate(x,y);X.scale(v,v);X.shadowColor='rgba(0,0,0,.7)';X.shadowBlur=36;X.fillStyle='rgba(2,22,16,.94)';X.beginPath();X.arc(0,0,R+14,0,7);X.fill();X.shadowBlur=0;X.lineWidth=9;X.strokeStyle='#D7E3DE';X.stroke();X.beginPath();X.arc(0,0,R,0,7);X.clip();X.strokeStyle='rgba(80,255,170,.30)';X.lineWidth=3;for(const r of [70,140,205]){X.beginPath();X.arc(0,0,r,0,7);X.stroke();}X.beginPath();X.moveTo(-R,0);X.lineTo(R,0);X.moveTo(0,-R);X.lineTo(0,R);X.stroke();
   const an=d*3.4;const G=X.createConicGradient(an-1.3,0,0);G.addColorStop(0,'rgba(80,255,170,0)');G.addColorStop(.207,'rgba(80,255,170,.55)');G.addColorStop(.2071,'rgba(80,255,170,0)');X.fillStyle=G;X.beginPath();X.arc(0,0,R,0,7);X.fill();
   const br=li(d,.9,2.2);let g=1+Math.floor(d*15)*7919;const rn=()=>(g=(g*16807)%2147483647)/2147483647;X.fillStyle='#8CFFC9';const N=Math.round(900*br);for(let i=0;i<N;i++){const r=R*Math.sqrt(rn()),q=rn()*6.283;X.globalAlpha=.25+.7*rn();const z=2+5*rn();X.fillRect(Math.cos(q)*r,Math.sin(q)*r,z,z);}
   X.globalAlpha=1-.85*br;X.beginPath();X.arc(96,-62,15,0,7);X.fill();X.restore();}
  const z=t-M[10].mots[EN?6:5][1];if(z>=0)pastille('BROUILLÉ',540,625,96,{f:RG,k:'#fff',rot:-.08,ech:(2-out(li(z,0,.16)))*(1-li(t,app-.15,app-.03)),a:li(z,0,.06)});
  pastille('Seconde Guerre mondiale',540,880,46,{ech:reb(li(d,.15,.4))*(1-li(t,app-.15,app-.03)),f:OR});
 }
 if(t>=app&&s=='sonar')H.recherche(t-app);
 if(s=='boucle'){const m=M.at(-1).mots;titre(t,B+.08,99,m.slice(0,EN?3:2),m.slice(EN?3:2,5),EN?'IN YOUR HAND?':'DANS TA MAIN ?',m[5][1],{y:1290,T:150});}
 if(!['accroche','boucle'].includes(s))soustitres(t,s=='sonar'&&t>=app?1330:1500);
}
