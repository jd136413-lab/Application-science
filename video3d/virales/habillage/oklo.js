import * as H from './commun.js';
const {X,li,ios,out,mix,reb,fen,txt,pastille,note,cercle,crochet,onde,eclair,halo,titre,mots,marque,soustitres,ancre,nb,EN,OR,CY,RG,M}=H;
function bombe(x,y,r,z){if(z<=0)return;X.save();X.translate(x,y);X.scale(z,z);X.shadowColor='rgba(255,60,40,.8)';X.shadowBlur=34;X.fillStyle='#14161D';X.beginPath();X.arc(0,8,r,0,7);X.fill();X.shadowBlur=0;X.lineWidth=5;X.strokeStyle='#FF5A4E';X.stroke();X.fillStyle='#14161D';X.fillRect(-r*.24,-r*1.12,r*.48,r*.4);X.strokeRect(-r*.24,-r*1.12,r*.48,r*.3);X.strokeStyle='#D9B98A';X.lineWidth=7;X.beginPath();X.moveTo(0,-r*1.1);X.quadraticCurveTo(r*.1,-r*1.6,r*.62,-r*1.45);X.stroke();halo(r*.66,-r*1.45,r*.6,'#FFC93F',1);X.fillStyle='rgba(255,255,255,.35)';X.beginPath();X.ellipse(-r*.38,-r*.28,r*.2,r*.32,.6,0,7);X.fill();X.restore();}
export async function dessine(t,F){
 const B=H.debut('boucle'),app=B-2.05,flou=t>=app&&t<B?18*ios(li(t,app,app+.2)):0;
 const [s,d]=await H.fond(F,{flou,ec:.34});
 marque(t,li(t,7.0,7.3)*(1-li(t,app-.1,app)));
 if(s=='accroche'){
  eclair('#9CD0FF',.55*Math.exp(-(d-.28)*9)*(d>=.28));onde(540,900,li(d,.28,.95),'#8CC8FF',1100);
  const m=M[0].mots,T1=m[EN?6:7][1]-.12;
  titre(t,-.3,T1,m.slice(0,EN?4:5),null,EN?'NUCLEAR REACTOR':'RÉACTEUR NUCLÉAIRE',m[EN?4:5][1],{y:1340,T:150,k:CY,hc:'#2A8CFF'});
  titre(t,T1+.1,4.8,EN?m.slice(6,7):m.slice(7,11),null,EN?'2 BILLION YEARS AGO':"2 MILLIARDS D'ANNÉES",m[EN?7:11][1],{y:1340,T:150});
  const n=M[1].mots;titre(t,4.95,6.88,n.slice(0,EN?2:4),null,EN?'BUILT IT!':'CONSTRUIT !',n[EN?2:4][1],{y:1340,T:160,k:CY,hc:'#2A8CFF'});
 }
 if(s=='usine'){
  const a=fen(d,.06,1.35,.16,.12);if(a>0)txt('1972',540,600,270,{ech:.7+.3*a,a:li(a,0,.5),b:.06});
  // teneur attendue / mesurée
  const v=ios(li(d,1.45,1.75))*(1-li(d,4.05,4.2));if(v>0){X.save();X.globalAlpha=v;X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=30;X.fillStyle='rgba(5,10,24,.80)';H.boite(110,390,860,330,40);X.fill();X.restore();txt("Uranium 235 dans l'échantillon",540,455,42,{g:700,a:v,b:0});
   [['normal',.7202,CY,1.75],['mesuré',.7171,RG,2.45]].forEach(([n,q,k,w],i)=>{const u=out(li(d,w,w+.6)),y=530+110*i;X.save();X.globalAlpha=v;X.fillStyle='rgba(255,255,255,.14)';H.boite(330,y-34,360,50,25);X.fill();X.fillStyle=k;H.boite(330,y-34,Math.max(50,(i?300:352)*u),50,25);X.fill();X.restore();txt(n,310,y+6,42,{al:'right',g:700,b:0,a:v});txt((EN?(q*u).toFixed(4)+'%':(q*u).toFixed(4).replace('.',',')+' %'),712,y+8,44,{al:'left',b:0,a:v,k});});}
  const e=d-4.25;if(e>=0){eclair('#FF6A5A',.45*Math.exp(-e*9));const z=1-li(d,5.7,5.85);txt('− 200 kg',540,560,220,{k:RG,ech:(1.45-.45*out(li(e,0,.16)))*mix(.62,1,z),a:li(e,0,.06)*z,b:.07});
   const g=M[5].mots[3][1]-6.9;if(d>5.8){for(let i=0;i<6;i++)bombe(350+190*(i%3),480+190*Math.floor(i/3),62,reb(li(d,5.86+i*.12,6.06+i*.12)));}}
 }
 if(s=='coupe'){
  const a=1-li(t,15.1,15.2),n=t-15.2;if(a>0)txt('UN VOL ?',540,560,210,{ech:reb(li(t,14.5,14.7)),a,b:.07});
  if(n>=0&&t<16.1){eclair('#FFF',.25*Math.exp(-n*10));txt('NON',540,600,330,{k:RG,rot:-.06,ech:1.6-.6*out(li(n,0,.13)),a:li(n,0,.05)*(1-li(t,15.95,16.1)),b:.06});}
  pastille('il y a 2 milliards d\'années',540,480,48,{ech:reb(li(t,16.15,16.4))*(1-li(t,17.3,17.45)),f:OR});
  const p=ancre(s,'foyer_h',d),z=li(d,2.95,3.45);if(p&&z>0)note([p[0],p[1]],[540,540],'réacteur naturel',68,{p2:z,f:CY,k:CY,a:1-li(d,4.55,4.7)});
 }
 if(s=='eau')pastille("grès + uranium + eau",540,480,54,{ech:reb(li(d,.15,.38))*(1-li(d,1.45,1.58)),f:CY});
 if(s=='neutrons'){
  const p=ancre(s,'neutron',d);if(p&&d<1.55){const v=Math.round(mix(100,2,Math.pow(li(d,.1,1.5),.6)));cercle(p[0],p[1],52,1,{k:CY,l:6});pastille(d<.62?'neutron : trop rapide':d<1.2?"freiné par l'eau":'assez lent !',540,470,62,{f:d<.62?RG:d<1.2?CY:OR,k:d<.62?'#fff':'#07122B',ech:1+.12*Math.exp(-(d-(d<.62?0:d<1.2?.62:1.2))*9)});}
  for(const h of [.22,.5,.84,1.2])if(p&&d>=h)onde(p[0],p[1],li(d,h,h+.28),'#7FE3FF',150);
  const e=d-1.62;if(e>=0){eclair('#FFE1B0',.7*Math.exp(-e*8));const n=Math.min(300,Math.round(Math.pow(3,e/.33))),q=Math.pow(3,Math.floor(Math.log(Math.max(1,n))/Math.log(3)));halo(540,520,430,'#FF8A2A',.35);txt(nb(n),540,570,250,{k:OR,b:.06,ech:1+.05*Math.sin(e*40)*Math.exp(-e)});txt(n>1?'noyaux cassés':'noyau cassé',540,655,60,{a:1});}
 }
 if(s=='chauffe'){const off=d>=1.75;if(!off)pastille('plusieurs centaines de degrés',540,480,52,{f:'#FF8A2A',k:'#231000',ech:reb(li(d,.15,.4))});else{const e=d-1.75;txt('STOP',540,600,270,{k:'#fff',ech:1.4-.4*out(li(e,0,.14)),a:li(e,0,.05),b:.065});pastille("plus d'eau, plus de réaction",540,710,48,{ech:reb(li(e,.2,.42)),f:CY});X.fillStyle=`rgba(0,2,10,${.35*li(e,0,.3)})`;}}
 if(s=='cycle'&&t<app){
  const v=fen(d,.02,2.42,.16,.12);if(v>0){const on=d<1.17,u=on?li(d,.05,1.12):li(d,1.17,2.4),k=on?CY:'#B9C2D6';X.save();X.translate(540,570);X.scale(v,v);X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=24;X.fillStyle='rgba(5,10,24,.78)';X.beginPath();X.arc(0,0,205,0,7);X.fill();X.shadowBlur=0;X.lineWidth=26;X.strokeStyle='rgba(255,255,255,.16)';X.beginPath();X.arc(0,0,176,0,7);X.stroke();X.strokeStyle=k;X.lineCap='round';const a0=-Math.PI/2,s6=2*Math.PI/6;X.beginPath();on?X.arc(0,0,176,a0,a0+s6*u):X.arc(0,0,176,a0+s6,a0+s6+s6*5*u);X.stroke();if(!on){X.strokeStyle=CY;X.globalAlpha=.55;X.beginPath();X.arc(0,0,176,a0,a0+s6*.97);X.stroke();}X.restore();txt(on?'30 min':'2 h 30',540,580,92,{a:v,b:.05,k});txt(on?'ALLUMÉ':'ÉTEINT',540,645,50,{a:v,b:.06,g:800});}
  const e=d-2.55;if(e>=0){const n=Math.min(100000,Math.pow(10,e*1.55)*3),z=n>=100000,w=reb(li(e,0,.2));halo(540,540,470,'#2A8CFF',.3*w);txt(EN?nb(z?100000:Math.round(n))+(z?'+ years':' years'):(z?'+ de ':'')+nb(z?100000:Math.round(n))+' ans',540,570,z?130:150,{k:z?OR:'#fff',ech:w*(z?1+.18*Math.exp(-(e-2.92)*6)*(e>2.9):1),max:940,b:.075});txt('allumé, éteint, allumé, éteint...',540,650,46,{g:700,a:li(e,.2,.5)});}
 }
 if(t>=app&&s=='cycle')H.recherche(t-app);
 if(s=='boucle'){const m=M.at(-1).mots;titre(t,B+.1,99,m.slice(0,EN?2:4),null,EN?'UNDER YOUR FEET?':'IL Y A QUOI ?',m[EN?2:4][1],{y:1340,T:160,k:CY,hc:'#2A8CFF'});}
 if(!['accroche','boucle'].includes(s))soustitres(t,s=='cycle'&&t>=app?1330:1500);
}
