const {chromium}=require('playwright'),fs=require('fs');const [,,O,a,b,p]=process.argv;(async()=>{const br=await chromium.launch();const g=await br.newPage({viewport:{width:1920,height:1080}});g.on('pageerror',e=>console.log(String(e)));
await g.goto('file:///tmp/film/g/film.html');await g.evaluate(t=>prep(t),JSON.parse(fs.readFileSync('/tmp/film/g/titres.json')));fs.mkdirSync(O,{recursive:true});
for(let i=+a;i<+b;i+=+(p||1)){await g.evaluate(t=>aller(t),i/30);await g.screenshot({path:`${O}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:94});}await br.close();})()
