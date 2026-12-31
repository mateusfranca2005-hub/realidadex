// node render.js quadros <pasta> t1,t2 | node render.js video <saida.mp4> <de> <ate>
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process'),D=__dirname+'/';
(async()=>{const[,,mode,out,a,b]=process.argv,FPS=30,b64=f=>fs.readFileSync(D+f).toString('base64');
const br=await chromium.launch(),p=await br.newPage();p.on('pageerror',e=>console.error('ERRO',e.message));
const ff=(n,f,w)=>`@font-face{font-family:${n};font-weight:${w};src:url(data:font/woff2;base64,${b64(f)})}`,N='fontes/';
await p.setContent(`<style>${ff('Anton',N+'anton-latin-400-normal.woff2',400)}${ff('"Barlow Condensed"',N+'barlow-condensed-latin-600-normal.woff2',600)}${ff('"Barlow Condensed"',N+'barlow-condensed-latin-700-normal.woff2',700)}</style><canvas id=c width=1080 height=1920></canvas>`);
for(const f of['geo.js','cenas.js'])await p.addScriptTag({path:D+f});
await p.evaluate(async tl=>{for(const f of['100px Anton','600 40px "Barlow Condensed"','700 40px "Barlow Condensed"'])await document.fonts.load(f);setup(tl);window.CX=document.getElementById('c').getContext('2d',{willReadFrequently:true})},JSON.parse(fs.readFileSync(D+'tempo.json')));
const fr=async t=>Buffer.from(await p.evaluate(t=>{draw(CX,t);return document.getElementById('c').toDataURL('image/jpeg',.94).split(',')[1]},t),'base64');
if(mode==='quadros'){for(const t of a.split(',')){const s=Date.now();fs.writeFileSync(`${out}/f${(+t).toFixed(2).padStart(6,'0')}.jpg`,await fr(+t));process.stdout.write((Date.now()-s)+'ms ')}}
else{const e=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-threads','1','-pix_fmt','yuv420p','-r',FPS,out],{stdio:['pipe','inherit','inherit']});
for(let i=+a;i<+b;i++)if(!e.stdin.write(await fr(i/FPS)))await new Promise(r=>e.stdin.once('drain',r));e.stdin.end();await new Promise(r=>e.on('close',r))}
await br.close()})();
