// Habillage commun des vidéos « virales » : images 3D, lumière, textes karaoké, mesures, recherche Google Play.
export const c=document.getElementById('c'),X=c.getContext('2d',{alpha:false});
export const li=(v,a,b)=>Math.min(1,Math.max(0,(v-a)/(b-a))),ios=x=>x*x*(3-2*x),out=x=>1-Math.pow(1-x,3),mix=(a,b,t)=>a+(b-a)*t,
 reb=x=>x<=0?0:x>=1?1:1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2),fen=(t,a,b,d=.18,e=.15)=>reb(li(t,a,a+d))*(1-ios(li(t,b-e,b)));
import D from './en.js';
// langue : page.html?film=lituya-en → textes anglais
export const EN=/-en$/.test(new URL(location).searchParams.get('film')||''),L=(fr,en)=>EN?en():fr();const vu=new Set();
const tr=s=>{if(!EN)return s;if(s in D)return D[s];if(/[a-zà-ÿ]{2}/i.test(s)&&!vu.has(s)){vu.add(s);console.log('à traduire : '+s);}return s;};
export const nb=n=>n.toLocaleString(EN?'en-US':'fr-FR').replace(/\u202f/g,'\u00a0');
export const OR='#FFD23F',CY='#7FE3FF',RG='#FF5A4E';
const im=u=>new Promise((o,k)=>{const i=new Image();i.onload=()=>o(i);i.onerror=()=>k(Error('image '+u));i.src=u;});
export let M=[],P=null,A={},icone;let ST=[];
const js=u=>fetch(u).then(r=>r.ok?r.json():null);
export async function prepare(film){
 for(const g of [700,800]){const q=new FontFace('T',`url(/web/node_modules/@fontsource/bricolage-grotesque/files/bricolage-grotesque-latin-${g}-normal.woff2)`,{weight:String(g)});document.fonts.add(await q.load());}
 P=await js('/'+film.replace(/-en$/,'')+'.json');M=await js('/voix/'+film+'.json');icone=await im('/icone.png');
 for(const p of P.plans)A[p.scene]=await js(`/ancres/${P.film}/${p.scene}.ancres.json`);
 // sous-titres : petits groupes de mots
 for(const m of M){if(m.titre)continue;let g=[];m.mots.forEach((q,i)=>{g.push(q);const L=g.map(z=>z[0]).join(' ').length,n=m.mots[i+1];if(!n||L>=(n[0].length>9?12:16)||(/[,.:!?]$/.test(q[0])&&L>6)){ST.push({t:g[0][1],f:n?n[1]:m.f+.15,m:g});g=[];}});}
 ST.forEach((g,i)=>{const n=ST[i+1];if(n&&n.t-g.f<.4)g.f=n.t;});}
// ---- images
const cache=new Map();async function img(u){if(!cache.has(u)){cache.set(u,await im(u));if(cache.size>8)cache.delete(cache.keys().next().value);}return cache.get(u);}
export const plan=n=>P.plans.find(p=>p.scene==n);
export const debut=n=>plan(n).debut/30;
const p2=document.createElement('canvas');p2.width=135;p2.height=240;const Y=p2.getContext('2d',{alpha:false});
export async function fond(F,{z=1,cx=540,cy=960,flou=0,ec=.30,teinte=''}={}){
 // « montage » : quelques images ajoutées pour l'appli ; derrière, la scène va et vient doucement, un peu floue
 const m=P.montage;let k0=-1;if(m&&F>=m.apres){if(F<m.apres+m.n){const x=(F-m.apres)/m.n*2*Math.PI;k0=Math.round(m.centre+m.amp*(m.forme=='cos'?Math.cos(x):-Math.sin(x)));flou=Math.max(flou,7*Math.min(1,(F-m.apres)/5));}else F-=m.n;}
 let p=k0>=0?plan(m.scene):P.plans.find(p=>F>=p.debut&&F<p.debut+p.n)||P.plans.at(-1);const k=k0>=0?k0:F-p.debut,i=await img(`/im/${P.film}/${p.scene}/${String(k).padStart(4,'0')}.jpg`);
 // petit coup de zoom à chaque changement de plan
 if(k<7&&F>7)z*=1+.10*Math.pow(1-k/7,2);
 X.save();X.imageSmoothingQuality='high';if(flou||teinte)X.filter=teinte+(flou?` blur(${flou}px)`:'');X.translate(cx,cy);X.scale(z,z);X.drawImage(i,-cx,-cy,1080,1920);X.restore();
 // halo des zones claires
 Y.globalCompositeOperation='source-over';Y.filter='blur(3px) brightness(.92) contrast(1.9)';Y.drawImage(c,0,0,135,240);Y.filter='none';
 X.save();X.globalCompositeOperation='screen';X.globalAlpha=ec;X.imageSmoothingQuality='high';X.drawImage(p2,0,0,1080,1920);X.restore();
 const v=X.createRadialGradient(540,860,620,540,960,1260);v.addColorStop(0,'rgba(0,2,10,0)');v.addColorStop(1,'rgba(0,2,10,.55)');X.fillStyle=v;X.fillRect(0,0,1080,1920);
 return [p.scene,k0>=0?-9:k/30];}
export function ancre(scene,nom,t){const a=A[scene];if(!a)return null;const K=Object.keys(a),f=t*30;let j=K.findIndex(k=>+k>=f);if(j<0)j=K.length-1;const i=Math.max(0,j-1),p=a[K[i]][nom],q=a[K[j]][nom];if(!p||!q)return null;const u=+K[j]>+K[i]?li(f,+K[i],+K[j]):0;return[mix(p[0],q[0],u),mix(p[1],q[1],u),p[2]&&q[2]];}
// ---- dessin
export const halo=(x,y,r,k,a)=>{if(a<=.003)return;X.save();X.globalCompositeOperation='lighter';X.globalAlpha=Math.min(1,a);const g=X.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,k);g.addColorStop(.42,k+'59');g.addColorStop(1,k+'00');X.fillStyle=g;X.fillRect(x-r,y-r,2*r,2*r);X.restore();};
export const boite=(x,y,w,h,r)=>{X.beginPath();X.roundRect(x,y,w,h,r);};
export const eclair=(k,a)=>{if(a<=.003)return;X.save();X.globalCompositeOperation='lighter';X.globalAlpha=Math.min(1,a);X.fillStyle=k;X.fillRect(0,0,1080,1920);X.restore();};
export function txt(s,x,y,t,{g=800,k='#fff',al='center',b=.11,kb='rgba(4,8,22,.92)',a=1,ech=1,rot=0,om=.6,max=0,brut=0}={}){if(a<=.003||ech<=.003)return 0;if(!brut)s=tr(s);X.save();X.font=`${g} ${t}px T`;const l=X.measureText(s).width;if(max&&l>max){t*=max/l;}X.translate(x,y);X.rotate(rot);X.scale(ech,ech);X.globalAlpha*=a;X.font=`${g} ${t}px T`;X.textAlign=al;X.textBaseline='alphabetic';if(b){X.lineJoin='round';X.strokeStyle=kb;X.lineWidth=t*b*2;X.shadowColor=`rgba(2,4,14,${om})`;X.shadowBlur=t*.35;X.shadowOffsetY=t*.06;X.strokeText(s,0,0);X.shadowColor='transparent';}X.fillStyle=k;X.fillText(s,0,0);X.restore();return l;}
export const larg=(s,t,g=800)=>{X.font=`${g} ${t}px T`;return X.measureText(s).width;};
export function ligne(mots,x,y,t,T,{actif=OR,futur=.96,max=880}={}){X.font=`800 ${t}px T`;const e=X.measureText(' ').width*1.2,W=mots.map(m=>X.measureText(m[0]).width),tot=W.reduce((a,b)=>a+b,0)+e*(mots.length-1);if(max&&tot>max)return ligne(mots,x,y,t*max/tot,T,{actif,futur,max:0});let p=x-tot/2;mots.forEach((m,i)=>{const n=mots[i+1],fin=n?n[1]:(m[2]||m[1]+.5),dit=T>=m[1]-.03,cours=dit&&T<fin,z=cours?1+.06*Math.sin(Math.PI*li(T,m[1]-.03,m[1]+.22)):1;txt(m[0],p+W[i]/2,y,t,{brut:1,k:cours?actif:'#fff',a:dit?1:futur,ech:z});p+=W[i]+e;});}
export function soustitres(t,y=1500){for(const g of ST)if(t>=g.t-.06&&t<g.f-.06){const a=reb(li(t,g.t-.06,g.t+.10));X.save();X.translate(510,y);X.scale(.86+.14*a,.86+.14*a);X.translate(-510,-y);ligne(g.m.map((q,i)=>i==g.m.length-1?[q[0],q[1],g.f]:q),510,y,76,t,{max:840});X.restore();}}
// voile sombre derrière les gros titres
export const voile=(y0,y1,a)=>{const g=X.createLinearGradient(0,y0,0,y1);g.addColorStop(0,'rgba(3,7,20,0)');g.addColorStop(.35,`rgba(3,7,20,${.62*a})`);g.addColorStop(1,`rgba(3,7,20,${.80*a})`);X.fillStyle=g;X.fillRect(0,y0,1080,1920-y0);};
export const mots=(i,a,b)=>M[i].mots.slice(a,b);
// titre en 3 lignes : 2 petites en karaoké, une énorme qui explose quand elle est dite
export function titre(t,t0,t1,l1,l2,gros,tg,{k=OR,hc='#FFB020',y=1290,T=150,a0=.16,v=1}={}){const a=li(t,t0-a0,t0)*(1-li(t,t1-.14,t1));if(a<=0)return;if(v)voile(y-330,1920,a);X.save();X.globalAlpha=a;let yy=y;if(l1&&l1.length){ligne(l1,520,yy,84,t);yy+=l2&&l2.length?94:0;}if(l2&&l2.length)ligne(l2,520,yy,84,t);const b=t>=tg-.03,z=b?1+.12*Math.exp(-(t-tg)*6):1;halo(520,yy+110,560,hc,b?.42:.10);txt(gros,520,yy+160,T,{brut:1,k:b?k:'#fff',ech:z,b:.085,max:900});X.restore();}
export function marque(t,a=1){if(a<=0)return;X.save();X.globalAlpha=a;X.translate(42,250);X.shadowColor='rgba(3,4,16,.8)';X.shadowBlur=12;X.fillStyle='#fff';X.beginPath();X.arc(37,37,37,0,7);X.fill();X.shadowBlur=0;X.beginPath();X.arc(37,37,33.5,0,7);X.clip();X.drawImage(icone,2,2,70,70);X.restore();txt('NovaSTEM',130,284,37,{brut:1,al:'left',b:.09,a});txt('gratuit sur Google Play',130,317,25,{g:700,al:'left',b:.11,k:'#E9ECFF',a});}
// pastille : fond plein, texte net
export function pastille(s,x,y,t,{f='#fff',k='#07122B',a=1,ech=1,rot=0,g=800,pad=.55}={}){if(a<=.003||ech<=.003)return;s=tr(s);X.save();X.translate(x,y);X.rotate(rot);X.scale(ech,ech);X.globalAlpha*=a;const l=larg(s,t,g)+t*pad*2,h=t*1.62;X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=22;X.shadowOffsetY=5;X.fillStyle=f;boite(-l/2,-h/2,l,h,h*.36);X.fill();X.restore();txt(s,x,y+Math.cos(rot)*t*.35*ech,t,{k,b:0,a,ech,rot,g,brut:1});}
// trait d'annotation : point, trait, étiquette
export function note(p,q,s,t,{a=1,k='#fff',f='#fff',kt='#07122B',p2=1}={}){if(a<=0)return;const u=out(Math.min(1,p2));X.save();X.globalAlpha=a;X.lineCap='round';X.shadowColor='rgba(0,4,20,.9)';X.shadowBlur=10;X.strokeStyle=k;X.fillStyle=k;X.lineWidth=5;X.beginPath();X.moveTo(...p);X.lineTo(mix(p[0],q[0],u),mix(p[1],q[1],u));X.stroke();X.beginPath();X.arc(p[0],p[1],11,0,7);X.fill();X.restore();pastille(s,q[0],q[1],t,{a,ech:reb(li(p2,.55,1)),f,k:kt});}
export function cercle(x,y,r,t,{k=OR,a=1,l=9}={}){X.save();X.globalAlpha=a;X.strokeStyle=k;X.lineWidth=l;X.lineCap='round';X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=12;X.beginPath();X.arc(x,y,r*(1+.35*(1-out(t))),-1.9,-1.9+6.6*out(t));X.stroke();X.restore();}
export function crochet(a,b,s,{k='#fff',u=1,dx=0,t=64,f=OR}={}){ // mesure entre deux points de l'image
 const m=[(a[0]+b[0])/2,(a[1]+b[1])/2],p=q=>[mix(m[0],q[0],u),mix(m[1],q[1],u)],d=Math.hypot(b[0]-a[0],b[1]-a[1])||1,n=[-(b[1]-a[1])/d*26,(b[0]-a[0])/d*26];X.save();X.strokeStyle=k;X.lineWidth=7;X.lineCap='round';X.shadowColor='rgba(0,4,20,.9)';X.shadowBlur=12;X.beginPath();for(const q of[p(a),p(b)]){X.moveTo(q[0]-n[0],q[1]-n[1]);X.lineTo(q[0]+n[0],q[1]+n[1]);}X.moveTo(...p(a));X.lineTo(...p(b));X.stroke();X.restore();if(s)pastille(s,m[0]+dx,m[1],t,{ech:reb(li(u,.5,1)),f});}
export function onde(x,y,u,k='#fff',R=900){if(u<=0||u>=1)return;X.save();X.globalCompositeOperation='lighter';X.globalAlpha=(1-u)*.8;X.strokeStyle=k;X.lineWidth=26*(1-u)+3;X.beginPath();X.arc(x,y,R*out(u),0,7);X.stroke();X.restore();}
function doigt(x,y,a,app=1){if(a<=0)return;X.save();X.globalAlpha=a;X.shadowColor='rgba(0,0,0,.45)';X.shadowBlur=26;X.shadowOffsetY=8;X.fillStyle='rgba(255,255,255,.80)';X.beginPath();X.arc(x,y,40*(1.12-.12*app),0,7);X.fill();X.shadowColor='transparent';X.lineWidth=5;X.strokeStyle='rgba(255,255,255,.95)';X.beginPath();X.arc(x,y,54*(1.25-.25*app),0,7);X.stroke();X.restore();}
// « NovaSTEM » tapé dans Google Play (le décor flou reste derrière), d = temps depuis le début du plan (≈ 2 s)
export const appli=t=>{const m=P.montage;if(!m)return;const d=t-m.apres/30-m.appli;if(d>=0&&d<m.n/30-m.appli-1e-6)recherche(d);const e=t-(m.apres+m.n)/30;if(e>=0)eclair('#fff',.30*Math.exp(-e*14));};
export function recherche(d){const a=ios(li(d,0,.14));X.fillStyle=`rgba(5,8,26,${.55*a})`;X.fillRect(0,0,1080,1920);const y=560+200*(1-out(li(d,0,.3)));X.save();X.globalAlpha=a;X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=40;X.fillStyle='#fff';boite(90,y,860,140,70);X.fill();X.restore();txt('Google Play',520,y-50,58,{brut:1,g:700,a});
 X.save();X.globalAlpha=a;X.strokeStyle='#5F6368';X.lineWidth=9;X.lineCap='round';X.beginPath();X.arc(160,y+66,25,0,7);X.moveTo(179,y+85);X.lineTo(197,y+103);X.stroke();X.restore();
 const n=d<.38?0:Math.min(8,Math.floor((d-.38)/.07)+1),mot='NovaSTEM'.slice(0,n);if(mot)txt(mot,232,y+92,62,{brut:1,al:'left',k:'#202124',b:0,g:700,a});else txt('Rechercher',232,y+90,50,{al:'left',k:'#80868B',b:0,g:700,a});if(d<1.05&&Math.floor(d*4)%2==0){X.fillStyle='#1A73E8';X.fillRect(238+(mot?larg(mot,62,700):0),y+38,5,68);}
 const r=reb(li(d,.98,1.18));if(r>0){const Y=890;X.save();X.translate(520,Y);X.scale(r,r);X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=40;X.fillStyle='#fff';boite(-430,-130,860,260,48);X.fill();X.shadowColor='transparent';X.save();boite(-396,-90,180,180,42);X.fillStyle='#F2F4FF';X.fill();X.clip();X.drawImage(icone,-396,-90,180,180);X.restore();X.restore();txt('NovaSTEM',520-186*r,Y-8,56,{brut:1,al:'left',k:'#202124',b:0,ech:r});txt('Application gratuite',520-186*r,Y+44,33,{al:'left',g:700,k:'#5F6368',b:0,ech:r});const q=d>1.62;X.save();X.translate(520+278*r,Y+4);X.scale(r*(q?.94:1),r*(q?.94:1));X.fillStyle='#0B8457';boite(-120,-44,240,88,44);X.fill();X.restore();txt('Installer',520+278*r,Y+17,40,{k:'#fff',b:0,ech:r});
  const e=out(li(d,1.36,1.6));doigt(mix(960,810,e),mix(1180,Y+44,e),e*.95,li(d,1.56,1.63));const o=li(d,1.62,1.9);if(o>0&&o<1){X.save();X.globalAlpha=1-o;X.strokeStyle='#3DDC84';X.lineWidth=10;X.beginPath();X.arc(798,Y+4,60+130*out(o),0,7);X.stroke();X.restore();}}}
export async function rendre(F,s){X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.globalCompositeOperation='source-over';X.filter='none';X.fillStyle='#000';X.fillRect(0,0,1080,1920);await s.dessine(F/30,F);return c.toDataURL('image/jpeg',.95);}
// ---- nouveau format (24/12/2026) : petites légendes sobres, une seule étiquette à la fois, logo discret
const PT=/^(le|la|les|l'|un|une|des|de|du|d'|ton|ta|tes|son|sa|ses|et|à|a|au|aux|en|dans|plus|sur|que|qui|ce|cette|par|pour|ne|se|te|tu|il|on|the|an|of|to|and|in|at|is|it|its|his|he|you|your|so|but|for|by|from|with|they|this|that)$/i;let S2=null;const cle=(w,K)=>/\d/.test(w)||/^(km\/h|mètres|secondes|degrés|minutes|kilomètres|millions?|miles|feet|seconds|degrees|21)\b/i.test(w)||K.has(w.toLowerCase().replace(/[^a-zà-ÿœ'-]/g,''));
export function sous(t,{y=1440,T=64,cles=new Set()}={}){
 if(!S2){S2=[];for(const m of M){let g=[];const ms=[];let ouv='';for(let q of m.mots){if(/^[«“]$/.test(q[0])){ouv=q[0]+'\u00a0';continue;}if(ouv){q=[ouv+q[0],...q.slice(1)];ouv='';}if(/^[:;?!»”]$/.test(q[0])&&ms.length)ms[ms.length-1]=[ms[ms.length-1][0]+'\u00a0'+q[0],...ms[ms.length-1].slice(1)];else ms.push(q);}ms.forEach((q,i)=>{g.push(q);const n=ms[i+1],L=g.map(z=>z[0]).join(' ').length,num=n&&/^\d/.test(n[0])&&(/\d$/.test(q[0])||q[0]=='h'),u=n&&/\d$/.test(q[0])&&(/^(km\/h|mètres|secondes|degrés|minutes|kilomètres|millions?|miles|feet|seconds|degrees|000)/.test(n[0])||(!PT.test(n[0])&&!/^[A-ZÀ-Ý]/.test(n[0])&&L+n[0].length<30)),nn=ms[i+2],av=n&&nn&&/^\d+$/.test(n[0])&&!/\d$/.test(q[0])&&!PT.test(nn[0])&&!/^[A-ZÀ-Ý]/.test(nn[0])&&L+n[0].length+nn[0].length>31;if(!n||av||(!num&&!u&&((L+n[0].length>21&&!(PT.test(q[0])&&L+n[0].length<29))||/[.!?:…]$/.test(q[0])||(/,$/.test(q[0])&&L>8)||(L>9&&PT.test(n[0])&&g.length>1&&ms[i+2]&&L+n[0].length+ms[i+2][0].length>23)))){S2.push({t:g[0][1],f:n?n[1]:m.f+.12,m:g.map(z=>z[0])});g=[];}});}
  S2.forEach((g,i)=>{const n=S2[i+1];if(n&&n.t-g.f<.35)g.f=n.t;});}
 for(const g of S2)if(t>=g.t-.05&&t<g.f-.05){const a=reb(li(t,g.t-.05,g.t+.07)),s=' ';X.save();X.font=`800 ${T}px T`;const e=X.measureText(' ').width,W=g.m.map(w=>X.measureText(w).width),tot=W.reduce((p,q)=>p+q,0)+e*(g.m.length-1),k=Math.min(1,900/tot);X.translate(540,y);X.scale(k*(.9+.1*a),k*(.9+.1*a));let p=-tot/2;g.m.forEach((w,i)=>{txt(w,p+W[i]/2,0,T,{brut:1,k:cle(w,cles)?OR:'#fff',b:.10,om:.75});p+=W[i]+e;});X.restore();}}
export function logo(a=1){if(a<=0)return;X.save();X.globalAlpha=.88*a;X.translate(44,250);X.beginPath();X.arc(27,27,27,0,7);X.clip();X.drawImage(icone,0,0,54,54);X.restore();txt('NovaSTEM',110,288,32,{brut:1,al:'left',b:.09,a:.88*a});}
// compteur en haut : gros chiffre + unité
export function compteur(s,u,a,{y=470,k='#fff',T=150,ech=1}={}){if(a<=.003)return;s=tr(s);u=tr(u);txt(s,540,y,T,{brut:1,k,a:li(a,0,.6),ech:ech*(.7+.3*a),b:.075});if(u)txt(u,540,y+70,54,{brut:1,g:700,a:li(a,0,.6),k:'#fff'});}
// chrono rond : v de 1 à 0
export function chrono(v,s,a,{x=540,y=430,R=112,k=OR,pause=0}={}){if(a<=.003)return;X.save();X.translate(x,y);X.scale(.6+.4*a,.6+.4*a);X.globalAlpha=li(a,0,.5)*(pause?.55:1);X.shadowColor='rgba(0,0,0,.55)';X.shadowBlur=24;X.fillStyle='rgba(6,14,32,.72)';X.beginPath();X.arc(0,0,R,0,7);X.fill();X.shadowBlur=0;X.lineWidth=16;X.lineCap='round';X.strokeStyle='rgba(255,255,255,.22)';X.beginPath();X.arc(0,0,R-10,0,7);X.stroke();X.strokeStyle=k;X.beginPath();X.arc(0,0,R-10,-Math.PI/2,-Math.PI/2+6.2832*Math.max(.001,v));X.stroke();X.restore();txt(s,x,y+34,96,{brut:1,b:0,a:li(a,0,.5)*(pause?.6:1),ech:.6+.4*a});}
export const petit=(s,a,y=1640)=>pastille(s,540,y,34,{a:.9*a,f:'rgba(6,14,32,.66)',k:'#fff',g:700});

// série 2 : étiquette posée sur un repère de l'image, gardée dans la zone lisible
export function etiq(s,p,t,{dx=0,dy=0,T=54,f='#fff',k='#07122B'}={}){if(!p||t<=.003)return;const l=larg(tr(s),T)/2+T*.55+30;pastille(s,Math.max(l,Math.min(1080-l,p[0]+dx)),Math.max(380,Math.min(1310,p[1]+dy)),T,{ech:t,f,k});}
// film décrit par un tableau : scène → (d, repère) => dessin
export function film(T,cles,{teinte='saturate(1.18) contrast(1.07) brightness(1.04)',ec=.16,logo0=.9}={}){const K=new Set(cles);return async(t,F)=>{const [s,d]=await fond(F,{ec,teinte});if(T[s]&&d>=0)T[s](d,n=>ancre(s,n,d));logo(li(t,logo0,logo0+.4));appli(t);sous(t,{cles:K});};}
