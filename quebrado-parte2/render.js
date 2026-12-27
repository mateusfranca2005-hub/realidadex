// uso: node render.js quadros <pasta> t1,t2,...  |  node render.js video <saida.mp4> <de> <ate>
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process'),D=__dirname+'/';
(async()=>{const[,,mode,out,a,b]=process.argv,FPS=30,b64=f=>fs.readFileSync(D+f).toString('base64');
const br=await chromium.launch(),p=await br.newPage();p.on('pageerror',e=>console.error('ERRO',e.message));
await p.setContent(`<style>@font-face{font-family:AB;src:url(data:font/ttf;base64,${b64('../quebrado-parte1/ArchivoBlack-Regular.ttf')})}</style><canvas id=c width=1080 height=1920></canvas>`);
for(const f of['../quebrado-parte1/lib.js','motor.js','cenas.js'])await p.addScriptTag({path:D+f});
await p.evaluate(async tl=>{await document.fonts.load('100px AB');setup(tl);window.X=document.getElementById('c').getContext('2d',{willReadFrequently:true})},JSON.parse(fs.readFileSync(D+'tempo.json')));
const fr=async t=>Buffer.from(await p.evaluate(t=>{draw(X,t);return document.getElementById('c').toDataURL('image/jpeg',.94).split(',')[1]},t),'base64');
if(mode==='quadros'){for(const t of a.split(','))fs.writeFileSync(`${out}/f${(+t).toFixed(2).padStart(6,'0')}.jpg`,await fr(+t));}
else{const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-threads','1','-pix_fmt','yuv420p','-r',FPS,out],{stdio:['pipe','inherit','inherit']});
for(let i=+a;i<+b;i++){if(!ff.stdin.write(await fr(i/FPS)))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await br.close()})();
