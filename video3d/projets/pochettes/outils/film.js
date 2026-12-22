// filme une scène de l'appli (copie) : horloge avancée image par image. SC=scène Q=paramètres ACT='[[t,"clic",x,y],[t,"glisse",x0,y0,x1,y1,ms]]' DUREE=s DE=s O=dossier
const http=require('http'),fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const V='/home/claude/v',D=V+'/src/app/build/web',B='/Application-science/jouer';
const T={'.html':'text/html','.js':'application/javascript','.mjs':'application/javascript','.json':'application/json','.wasm':'application/wasm','.png':'image/png','.jpg':'image/jpeg'};
const e=process.env,W=+(e.W||360),H=+(e.H||640),E=+(e.E||3),FPS=+(e.FPS||30),PAS=+(e.PAS||1),O=e.O,DU=+(e.DUREE||3),DE=+(e.DE||0),DE0=+(e.DE0||0),ACT=JSON.parse(e.ACT||'[]'),FMT=e.FMT||'jpeg';
(async()=>{
 fs.rmSync(O,{recursive:true,force:true});fs.mkdirSync(O,{recursive:true});
 const s=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);const f=p.startsWith('/film/')?V+p:path.join(D,p.replace(B,''));if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end();}r.writeHead(200,{'Content-Type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);});
 await new Promise(r=>s.listen(0,r));
 const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 const g=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:E,locale:e.LOC||'fr-FR'});
 g.on('console',m=>m.type()=='error'&&!/GPU stall|404/.test(m.text())&&console.log(m.text().slice(0,300)));
 g.on('pageerror',x=>console.log('ERR',String(x).slice(0,600)));
 const manque=new Set();
 await g.route('**/*',r=>{const u=r.request().url();if(u.startsWith('http://127')||u.startsWith('blob:')||u.startsWith('data:'))return r.continue();
  const m=u.match(/photos\/(\d+)\//);if(m){const f=(e.VIDE&&m[1]=='12393388')?V+'/ph/dragon_vide.jpg':`${V}/photos/${m[1]}.jpg`;if(fs.existsSync(f))return r.fulfill({status:200,headers:{'Access-Control-Allow-Origin':'*','Content-Type':'image/jpeg'},body:fs.readFileSync(f)});}
  if(/fonts\.gstatic/.test(u))return r.continue();manque.add(u.slice(0,120));return r.abort();});
 await g.clock.install({time:new Date('2026-12-22T10:00:00')});
 await g.goto(`http://127.0.0.1:${s.address().port}${B}/index.html?demo=film&sc=${e.SC}&${e.Q||''}`);
 await g.waitForSelector('flt-glass-pane, flutter-view',{timeout:90000});await g.waitForTimeout(+(e.A||8000));
 for(let k=1;k<9;k++){try{await g.clock.pauseAt(new Date(await g.evaluate(()=>Date.now())+1500*k));break;}catch(x){if(k==8)throw x;}}
 // COURBE [[temps vidéo, temps appli],…] : accélère ou ralentit l'appli ; ACT est en temps de l'appli
 const CO=e.COURBE?JSON.parse(e.COURBE):null,app=t=>{if(!CO)return t;let k=0;while(k<CO.length-2&&t>=CO[k+1][0])k++;const [a,b]=[CO[k],CO[k+1]];return b[1]===undefined?0:a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0]);};
 const dt=1000/60,att=()=>new Promise(r=>setTimeout(r,12));let ev=[];
 for(const [t,n,...a] of ACT){if(n=='roue'){const k=Math.round(a[3]/16);for(let i=0;i<k;i++){const u=(i+.5)/k;ev.push([t+u*a[3]/1000,'r',a[2]*Math.PI/2*Math.sin(Math.PI*u)/k]);}}else if(n=='clic'){ev.push([t,'d',a[0],a[1]],[t+.05,'u']);}else{const ms=a[4],k=Math.max(3,Math.round(ms/dt));ev.push([t,'d',a[0],a[1]]);for(let i=1;i<=k;i++){const u=i/k,q=u*u*(3-2*u);ev.push([t+u*ms/1000,'m',a[0]+(a[2]-a[0])*q,a[1]+(a[3]-a[1])*q]);}ev.push([t+ms/1000+.01,'u']);}}
 ev.sort((x,y)=>x[0]-y[0]);let k=0;const t0=Date.now();
 for(let i=0;i<Math.round(DU*FPS);i++){const t=app(DE0+i/FPS);
  while(ev.length&&ev[0][0]<=t+1e-6){const [,n,x,y]=ev.shift();if(n=='d'){await g.mouse.move(x,y);await g.mouse.down();}else if(n=='m')await g.mouse.move(x,y);else if(n=='r')await g.mouse.wheel(0,x);else await g.mouse.up();}
  {const d=(t-app(DE0+(i-1)/FPS))*1000,n=Math.max(1,Math.round(d/40));if(i>0)for(let j=0;j<n;j++){while(n>1&&ev.length&&ev[0][0]<=t-d/1000*(n-1-j)/n+1e-6){const [,q,x,y]=ev.shift();if(q=='d'){await g.mouse.move(x,y);await g.mouse.down();}else if(q=='m')await g.mouse.move(x,y);else if(q=='r')await g.mouse.wheel(0,x);else await g.mouse.up();}await g.clock.fastForward(d/n);await att();}}
  if(i/FPS+DE0>=DE-1e-6&&i%PAS==0)await g.screenshot({path:`${O}/${String(i).padStart(4,'0')}.${FMT=='png'?'png':'jpg'}`,type:FMT,...(FMT=='png'?{}:{quality:95})}),k++;
 }
 if(manque.size)console.log('manque',[...manque].slice(0,8));
 console.log(e.SC,k,'images',((Date.now()-t0)/1000).toFixed(0)+'s');await b.close();process.exit(0);
})().catch(x=>{console.log(x);process.exit(1)});
