// node render.js t 1.5,3,7  -> quadros de teste s00.jpg...   |   node render.js r INICIO FIM -> quadros em fr/
const {chromium}=require('playwright'),fs=require('fs');const [,,mode,a,b]=process.argv;const D=__dirname;
(async()=>{const br=await chromium.launch(),p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+D+'/index.html');
await p.evaluate(()=>Promise.all([document.fonts.load('40px Lucky','ãÍ'),document.fonts.load('40px Baloo','ã')]));
const shot=async(t,f)=>{const d=await p.evaluate(t=>{draw(t);return c.toDataURL('image/jpeg',.95)},t);fs.writeFileSync(f,Buffer.from(d.slice(23),'base64'))};
if(mode=='t'){let i=0;for(const t of a.split(','))await shot(+t,`${D}/s${String(i++).padStart(2,'0')}.jpg`)}
else{for(let i=+a;i<+b;i++)await shot(i/30,`${D}/fr/${String(i).padStart(5,'0')}.jpg`)}
await br.close()})()
