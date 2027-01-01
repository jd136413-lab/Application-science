// node filmer.js <film> <dossier de travail> <sortie> <images : a-b ou a,b,c> <part> <parts>
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [film,W,O,I,p=0,n=1]=process.argv.slice(2);const V=__dirname;
const T={'.html':'text/html','.js':'text/javascript','.json':'application/json','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2'};
const chemin=u=>[path.join(V,u),path.join(W,u)].find(f=>fs.existsSync(f));
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]),f=chemin(u);if(!f||u.includes('..')){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);});
(async()=>{await new Promise(o=>srv.listen(0,o));const b=await chromium.launch(),g=await b.newPage({viewport:{width:1080,height:1920}});g.on('console',m=>console.log('page:',m.text()));g.on('pageerror',e=>console.log('erreur:',e.message));
await g.goto(`http://localhost:${srv.address().port}/habillage/page.html?film=${film}`);await g.waitForFunction('window.pret',{timeout:60000});const e=await g.evaluate('window.pret');if(e!==1)throw e;
let L=I.includes('-')?(([a,z])=>Array.from({length:z-a+1},(_,i)=>a+i))(I.split('-').map(Number)):I.split(',').map(Number);L=L.filter((_,i)=>i%n==p);fs.mkdirSync(O,{recursive:true});
for(const F of L){const d=await g.evaluate(F=>window.image(F),F);fs.writeFileSync(`${O}/${String(F).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));}
await b.close();srv.close();})().catch(e=>{console.error(e);process.exit(1);});
