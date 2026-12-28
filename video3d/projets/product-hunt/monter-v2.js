// node monter2.js DOSSIER de à [sous-images] : 60 images/s ; les sous-images donnent le flou de mouvement
const {chromium}=require('playwright'),fs=require('fs');const [,,O,a,b,n='1',pas='1']=process.argv;(async()=>{const br=await chromium.launch();const g=await br.newPage({viewport:{width:1920,height:1080}});g.on('pageerror',e=>console.log(String(e)));
await g.goto('file:///tmp/film/g/film2.html');await g.evaluate(t=>prep(t),JSON.parse(fs.readFileSync('/tmp/film/g/titres.json')));fs.mkdirSync(O,{recursive:true});
for(let i=+a;i<+b;i+=+pas)for(let k=0;k<+n;k++){await g.evaluate(t=>aller(t),(i+k*.55/+n)/60);await g.screenshot({path:`${O}/${String(i*+n+k).padStart(6,'0')}.jpg`,type:'jpeg',quality:93});}await br.close();})()
