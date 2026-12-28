// ouvre l'appli (copie web) en anglais ; actions dans argv : JSON [["clic",x,y],["att",ms],["photo","nom"],["roue",dy],["glisse",x0,y0,x1,y1]]
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const A=JSON.parse(process.argv[2]),X=JSON.parse(process.argv[3]||'{}');
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const c=await b.newContext({viewport:{width:X.w||412,height:X.h||892},deviceScaleFactor:X.e||1,locale:'en-US',timezoneId:'Europe/Paris',colorScheme:X.sombre?'dark':'light',hasTouch:false});
await c.clock.install({time:new Date(X.date||'2026-12-28T08:30:00+01:00')});const g=await c.newPage();g.on('console',m=>m.type()=='error'&&!/GPU stall|ERR_/.test(m.text())&&console.log('CONS',m.text().slice(0,250)));g.on('pageerror',e=>console.log('ERR',String(e).slice(0,300)));
const P={premier_lancement_fait:true,langue:'en',pays:'us',ordre_accueil_108:true,suivis_depuis_choix:true,notif_proposition_apres:'2030-01-01T00:00:00',avis_demande:true,...(X.prefs||{})};
await g.addInitScript(p=>{for(const k in p)if(localStorage.getItem('flutter.'+k)===null)localStorage.setItem('flutter.'+k,JSON.stringify(p[k]));},P);
const manque=new Set();
await g.route('**/*',async r=>{const u=r.request().url();if(X.port&&u.startsWith('http://127.0.0.1:8123/rest/')){const q=await r.fetch({url:u.replace('8123',X.port)});return r.fulfill({response:q,headers:{...q.headers(),'access-control-allow-origin':'*'}});}if(u.startsWith('http://127')||/^(blob|data):/.test(u))return r.continue();
 let m=u.match(/Application-science\/cartes\/([^?]+)/);if(m){const f='/tmp/essai/cartes/'+m[1];return fs.existsSync(f)?r.fulfill({status:200,headers:{'Access-Control-Allow-Origin':'*'},contentType:'application/octet-stream',body:fs.readFileSync(f)}):r.fulfill({status:404,body:''});}
 m=u.match(/gstatic\.com\/flutter-canvaskit\/[^/]+\/(.*)$/);if(m){const f='/tmp/app/build/web/canvaskit/'+m[1];return r.fulfill({status:200,headers:{'Access-Control-Allow-Origin':'*'},contentType:f.endsWith('.wasm')?'application/wasm':'application/javascript',body:fs.readFileSync(f)});}
 if(/fonts\.gstatic|inaturalist-open-data/.test(u)){try{const q=await r.fetch();return r.fulfill({response:q,headers:{...q.headers(),'access-control-allow-origin':'*'}});}catch(e){}}
 manque.add(u.slice(0,130));return r.abort();});
await g.goto('http://127.0.0.1:8123/app/index.html'+(X.url||''));await g.waitForSelector('flutter-view, flt-glass-pane',{timeout:60000});await g.waitForTimeout(X.a||6000);

const O='/tmp/film/r/'+X.o;fs.rmSync(O,{recursive:true,force:true});fs.mkdirSync(O,{recursive:true});
if(X.avant){for(const [x,y] of X.avant){await g.mouse.click(x,y);await g.waitForTimeout(3000);}}
for(let q=1;q<9;q++){try{await g.clock.pauseAt(new Date(await g.evaluate(()=>Date.now())+1500*q));break;}catch(x){if(q==8)throw x;}}
const FPS=X.fps||30,dt=1000/60;let ev=[];
for(const [t,n,...a] of A){if(n=='roue'){const k=Math.round(a[1]/16);for(let i=0;i<k;i++){const u=(i+.5)/k;ev.push([t+u*a[1]/1000,'r',a[0]*Math.PI/2*Math.sin(Math.PI*u)/k]);}}
 else if(n=='clic')ev.push([t,'d',a[0],a[1]],[t+.05,'u']);
 else{const ms=a[4],k=Math.max(3,Math.round(ms/dt));ev.push([t,'d',a[0],a[1]]);for(let i=1;i<=k;i++){const u=i/k,q=u*u*(3-2*u);ev.push([t+u*ms/1000,'m',a[0]+(a[2]-a[0])*q,a[1]+(a[3]-a[1])*q]);}ev.push([t+ms/1000+.01,'u']);}}
ev.sort((x,y)=>x[0]-y[0]);await g.mouse.move(206,500);
for(let i=0;i<X.d*FPS;i++){const t=i/FPS;
 while(ev.length&&ev[0][0]<=t+1e-6){const [,n,x,y]=ev.shift();if(n=='d'){await g.mouse.move(x,y);await g.mouse.down();}else if(n=='m')await g.mouse.move(x,y);else if(n=='r')await g.mouse.wheel(0,x);else await g.mouse.up();}
 await g.clock.fastForward(1000/FPS);await new Promise(r=>setTimeout(r,12));
 if(!X.pas||i%X.pas==0)await g.screenshot({path:`${O}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:93});}
if(manque.size)console.log([...manque].slice(0,12));if(X.garde)fs.writeFileSync(X.garde,JSON.stringify(await g.evaluate(()=>({...localStorage}))));
await b.close();})().catch(e=>{console.log(e);process.exit(1)});
