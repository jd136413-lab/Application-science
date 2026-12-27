// ouvre l'appli (copie web) en anglais ; actions dans argv : JSON [["clic",x,y],["att",ms],["photo","nom"],["roue",dy],["glisse",x0,y0,x1,y1]]
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const A=JSON.parse(process.argv[2]),X=JSON.parse(process.argv[3]||'{}');
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const c=await b.newContext({viewport:{width:X.w||412,height:X.h||892},deviceScaleFactor:X.e||1,locale:'en-US',timezoneId:'Europe/Paris',colorScheme:X.sombre?'dark':'light',hasTouch:false});
if(X.date)await c.clock.install({time:new Date(X.date)});const g=await c.newPage();g.on('console',m=>m.type()=='error'&&!/GPU stall|ERR_/.test(m.text())&&console.log('CONS',m.text().slice(0,250)));g.on('pageerror',e=>console.log('ERR',String(e).slice(0,300)));
const P={premier_lancement_fait:true,langue:'en',pays:'us',ordre_accueil_108:true,suivis_depuis_choix:true,notif_proposition_apres:'2030-01-01T00:00:00',avis_demande:true,...(X.prefs||{})};
await g.addInitScript(p=>{for(const k in p)if(localStorage.getItem('flutter.'+k)===null)localStorage.setItem('flutter.'+k,JSON.stringify(p[k]));},P);
const manque=new Set();
await g.route('**/*',async r=>{const u=r.request().url();if(X.port&&u.startsWith('http://127.0.0.1:8123/rest/')){const q=await r.fetch({url:u.replace('8123',X.port)});return r.fulfill({response:q,headers:{...q.headers(),'access-control-allow-origin':'*'}});}if(u.startsWith('http://127')||/^(blob|data):/.test(u))return r.continue();
 let m=u.match(/Application-science\/cartes\/([^?]+)/);if(m){const f='/tmp/essai/cartes/'+m[1];return fs.existsSync(f)?r.fulfill({status:200,headers:{'Access-Control-Allow-Origin':'*'},contentType:'application/octet-stream',body:fs.readFileSync(f)}):r.fulfill({status:404,body:''});}
 m=u.match(/gstatic\.com\/flutter-canvaskit\/[^/]+\/(.*)$/);if(m){const f='/tmp/app/build/web/canvaskit/'+m[1];return r.fulfill({status:200,headers:{'Access-Control-Allow-Origin':'*'},contentType:f.endsWith('.wasm')?'application/wasm':'application/javascript',body:fs.readFileSync(f)});}
 if(/fonts\.gstatic|inaturalist-open-data/.test(u)){try{const q=await r.fetch();return r.fulfill({response:q,headers:{...q.headers(),'access-control-allow-origin':'*'}});}catch(e){}}
 manque.add(u.slice(0,130));return r.abort();});
await g.goto('http://127.0.0.1:8123/app/index.html'+(X.url||''));await g.waitForSelector('flutter-view, flt-glass-pane',{timeout:60000});await g.waitForTimeout(X.a||6000);
for(const [n,...a] of A){if(n=='clic')await g.mouse.click(a[0],a[1]);else if(n=='att')await g.waitForTimeout(a[0]);else if(n=='roue'){await g.mouse.move(200,500);await g.mouse.wheel(0,a[0]);}
 else if(n=='photo')await g.screenshot({path:'/tmp/essai/a-'+a[0]+'.png'});else if(n=='glisse'){await g.mouse.move(a[0],a[1]);await g.mouse.down();for(let i=1;i<=20;i++){await g.mouse.move(a[0]+(a[2]-a[0])*i/20,a[1]+(a[3]-a[1])*i/20);await g.waitForTimeout(20);}await g.mouse.up();}
 if(n!='att'&&n!='photo')await g.waitForTimeout(700);}
if(manque.size)console.log([...manque].slice(0,12));if(X.garde)fs.writeFileSync(X.garde,JSON.stringify(await g.evaluate(()=>({...localStorage}))));
await b.close();})().catch(e=>{console.log(e);process.exit(1)});
