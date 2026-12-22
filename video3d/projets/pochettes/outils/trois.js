// rend une page three.js : PAGE, O, FMT ; IMGS = expression JS donnant [[nom, args...],...]
const http=require('http'),fs=require('fs'),path=require('path');const {chromium}=require('playwright');const V='/home/claude/v',e=process.env,O=e.O;
const T={'.webp':'image/webp','.html':'text/html','.js':'application/javascript','.png':'image/png','.jpg':'image/jpeg','.ttf':'font/ttf','.json':'application/json'};
(async()=>{fs.mkdirSync(O,{recursive:true});const s=http.createServer((q,r)=>{const f=path.join(V,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{'Content-Type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);});await new Promise(r=>s.listen(0,r));
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});const g=await b.newPage({viewport:{width:1080,height:1920}});g.on('console',m=>m.type()=='error'&&console.log(m.text().slice(0,500)));g.on('pageerror',x=>console.log('ERR',String(x).slice(0,500)));
await g.goto(`http://127.0.0.1:${s.address().port}/${e.PAGE}`);await g.waitForFunction('window.pret',null,{timeout:120000});const L=eval(e.IMGS),t0=Date.now();
for(const [n,...a] of L){const d=await g.evaluate(a=>window.image(...a),a);fs.writeFileSync(`${O}/${n}`,Buffer.from(d.slice(d.indexOf(',')+1),'base64'));}
console.log(L.length,'images',((Date.now()-t0)/1000).toFixed(1)+'s');await b.close();process.exit(0);})().catch(x=>{console.log(x);process.exit(1)});
