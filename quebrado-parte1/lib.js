const W=1080,H=1920,INK='#15111f',TAU=Math.PI*2;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t;
const ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const back=x=>{x=cl(x);const k=1.9;return 1+(k+1)*(x-1)**3+k*(x-1)**2};
const rnd=n=>{const s=Math.sin(n*127.1+11.7)*43758.5453;return s-Math.floor(s)};
const S=Math.sin,C=Math.cos;
function at(c,x,y,s,r,f){c.save();c.translate(x,y);c.rotate(r||0);if(Array.isArray(s))c.scale(...s);else c.scale(s,s);f(c);c.restore()}
function fs(c,fill,lw=7,st=INK){if(fill){c.fillStyle=fill;c.fill()}if(lw){c.lineWidth=lw;c.strokeStyle=st;c.lineJoin=c.lineCap='round';c.stroke()}}
function poly(c,p,fill,lw=7,open){c.beginPath();p.forEach((q,i)=>i?c.lineTo(...q):c.moveTo(...q));if(!open)c.closePath();fs(c,fill,lw)}
function el(c,x,y,a,b,fill,lw=7){c.beginPath();c.ellipse(x,y,a,b,0,0,TAU);fs(c,fill,lw)}
function rect(c,x,y,w,h,fill,lw=7,r=0){c.beginPath();c.roundRect(x,y,w,h,r);fs(c,fill,lw)}
function grad(c,y0,y1,...cs){const g=c.createLinearGradient(0,y0,0,y1);cs.forEach((k,i)=>g.addColorStop(i/(cs.length-1),k));return g}
function glow(c,x,y,r,col,a=1){const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,'rgba(0,0,0,0)');c.save();c.globalCompositeOperation='screen';c.globalAlpha*=a;c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);c.restore()}
function full(c,fill,a=1){c.save();c.globalAlpha*=cl(a);c.fillStyle=fill;c.fillRect(-900,-900,W+1800,H+1800);c.restore()}
function fog(c,y,h,col,a){const g=c.createLinearGradient(0,y-h,0,y+h);g.addColorStop(0,`rgba(${col},0)`);g.addColorStop(.5,`rgba(${col},${a})`);g.addColorStop(1,`rgba(${col},0)`);c.fillStyle=g;c.fillRect(-900,y-h,W+1800,2*h)}
function puff(c,x,y,a,b,n,fill,seed=0,lw=7){c.beginPath();for(let i=0;i<=n;i++){const t=i/n*TAU+seed,px=x+C(t)*a,py=y+S(t)*b;if(!i)c.moveTo(px,py);else{const m=(i-.5)/n*TAU+seed,k=1.36+.1*S(i*3+seed);c.quadraticCurveTo(x+C(m)*a*k,y+S(m)*b*k,px,py)}}c.closePath();fs(c,fill,lw)}
function cam(c,z,x,y,r,f){c.save();c.translate(540,800);c.rotate(r||0);c.scale(z,z);c.translate(-x,-y);f(c);c.restore()}

/* ---------- membros ---------- */
function limb(c,x1,y1,x2,y2,L,bend,w,col,lo){let dx=x2-x1,dy=y2-y1,d=Math.hypot(dx,dy)||1;if(d>2*L){x2=x1+dx/d*2*L;y2=y1+dy/d*2*L;dx=x2-x1;dy=y2-y1;d=2*L}
 const h=Math.sqrt(Math.max(0,L*L-d*d/4))*bend,mx=(x1+x2)/2-dy/d*h,my=(y1+y2)/2+dx/d*h;
 const P=()=>{c.beginPath();c.moveTo(x1,y1);c.quadraticCurveTo(mx+(mx-(x1+x2)/2)*.6,my+(my-(y1+y2)/2)*.6,x2,y2)};
 c.lineJoin=c.lineCap='round';P();c.lineWidth=w+13;c.strokeStyle=INK;c.stroke();P();c.lineWidth=w;c.strokeStyle=col;c.stroke();
 return[x2,y2,mx,my]}
function shoe(c,x,y,dir,col,r=0){at(c,x,y,1,r,c=>{c.beginPath();c.moveTo(-22*dir,-26);c.lineTo(16*dir,-26);c.quadraticCurveTo(54*dir,-20,52*dir,4);c.lineTo(-24*dir,4);c.closePath();fs(c,col,6.5);c.beginPath();c.moveTo(-22*dir,-4);c.lineTo(50*dir,-4);fs(c,0,4)})}
function sword(c,x,y,r,k,t,o={}){const L=250*k,w=21*Math.min(k,1.5);if(o.glow)at(c,x,y,1,r,c=>{glow(c,0,-L*.55,L*.95,'rgba(255,190,60,.85)',o.glow)});
 at(c,x,y,1,r,c=>{poly(c,[[-w,-30],[-w*.85,-L],[0,-L-38*k],[w*.85,-L],[w,-30]],o.dull?'#8d93a6':'#ffd95e');poly(c,[[-w*.2,-34],[0,-L-12*k],[w*.75,-L],[w*.8,-34]],o.dull?'#adb3c4':'#fff3b8',0);
 if(o.seam){poly(c,[[-w,-L*.62],[-w*.2,-L*.5],[w*.2,-L*.62],[w,-L*.48]],0,13,1);c.beginPath();c.moveTo(-w,-L*.62);c.lineTo(-w*.2,-L*.5);c.lineTo(w*.2,-L*.62);c.lineTo(w,-L*.48);fs(c,0,7,'#ffc21f')}rect(c,-w-28,-38,2*w+56,20,'#a8672a',6,8);rect(c,-9,-18,18,62,'#5b3524',6,6);el(c,0,48,14,14,'#ffb938',6)})}

/* ---------- personagens ---------- */
const LOOK={
 h:{skin:'#eebd96',top:'#2b3a66',top2:'#202c50',leg:'#23263a',shoe:'#d9dce6',hair:'#e9eef8'},
 m:{skin:'#e6b18a',top:'#3f8f6b',top2:'#2f6f54',leg:'#3b4f7d',shoe:'#e9e6df',hair:'#241a20'},
 d:{skin:'#f1c59e',top:'#c24a3c',top2:'#94342f',leg:'#33303f',shoe:'#4a332c',hair:'#d8943a'},
 k:{skin:'#e3ad8a',top:'#6b3a86',top2:'#4e2a66',leg:'#3a2650',shoe:'#7a4a24',hair:'#e8e6ea'},
 g:{skin:'#d49c78',top:'#7f8aa3',top2:'#5f6a84',leg:'#454d66',shoe:'#2d3142',hair:'#333'}};
const FC=['#8a5a3c','#4f6d8a','#a3743c','#6a7d4a','#8a4a5e','#56517f','#3f7a7a','#9a5f3a'],HC=['#3a2720','#7a4a28','#c98d3e','#8f8f98','#241a20','#a14a2a'],SK=['#f0c49c','#d49c78','#a86f4c','#e6b18a','#7d4f38'];
const folk=i=>({skin:SK[Math.floor(rnd(i)*5)],top:FC[Math.floor(rnd(i+9)*8)],top2:'rgba(0,0,0,.18)',leg:['#4a3a35','#3a3d55','#5a4a35'][Math.floor(rnd(i+3)*3)],shoe:'#33251f',hair:HC[Math.floor(rnd(i+5)*6)],style:Math.floor(rnd(i+7)*4)});
function person(c,o){const L=o.pal||(typeof o.k==='number'?folk(o.k):LOOK[o.k]),k=typeof o.k==='number'?'f':o.k,t=o.t||0,f=o.flip?-1:1;
 at(c,o.x,o.y,[(o.s||1)*f,o.s||1],(o.rot||0)*f,c=>{
 const kn=o.pose==='kneel',wk=o.pose==='walk',fl=o.pose==='fall';const br=S(t*2.6+(o.ph||0))*3;
 let hip=kn?-120:-215,ph=(o.ph||0)+t*(o.rate||8);if(wk)hip+=Math.abs(C(ph))*9-4;
 const ly=hip+215;
 if(!o.noshadow&&!fl){c.fillStyle='rgba(10,6,20,.28)';c.beginPath();c.ellipse(0,6,kn?130:105,18,0,0,TAU);c.fill()}
 const tx=(o.lean||0);
 // capa
 if(o.cape||k==='k'){const w=S(t*3)*14;poly(c,[[-74+tx,-392+ly],[74+tx,-392+ly],[112+w,-60+ly*.4],[30+w,-44+ly*.4],[-40+w,-58+ly*.4],[-112+w,-46+ly*.4]],k==='k'?'#8f2436':'#f0b23c')}
 // pernas
 const legs=(sx)=>{let fx=sx*36,fy=-16,r=0,b=sx*.35;
  if(wk){const p=ph+(sx>0?Math.PI:0);fx=S(p)*88;fy=-16-Math.max(0,C(p))*42;b=-1;r=C(p)>0?.35*C(p):0}
  if(fl){fx=sx*62+S(t*9+sx)*36;fy=-20+C(t*8+sx*2)*34;b=sx}
  if(kn){limb(c,sx*52,-18,sx*92,-22,30,.2,34,L.leg);shoe(c,sx*98,-6,sx,L.shoe);limb(c,sx*28,hip,sx*50,-24,60,-sx*.5,42,L.leg);return}
  const e=limb(c,sx*28,hip,fx,fy,103,b,40,L.leg);shoe(c,e[0],e[1]+13,wk||o.side?1:sx,L.shoe,r)};
 legs(-1);legs(1);
 // braços
 const sh=-372+ly+br*.5;const arm=(sx,h)=>{h=h||[sx*98,-200+ly+br];if(wk&&!(sx<0?o.hl:o.hr))h=[S(ph+(sx>0?0:Math.PI))*78+sx*40,-215+ly];if(fl)h=[sx*150+S(t*11+sx)*30,-480+C(t*10+sx)*70];
  const bd=(sx<0?o.bl:o.br)??(sx*(h[1]<sh?-.8:.8));
  if(sx>0&&o.sword)sword(c,h[0],h[1],o.sword.r||0,o.sword.k||1,t,{glow:o.sword.glow,dull:o.sword.dull,seam:o.sword.seam});
  const e=limb(c,sx*62+tx,sh,h[0],h[1],92,-bd,34,L.top);
  if(k==='f')limb(c,e[2],e[3],e[0],e[1],60,0,28,L.skin);
  el(c,e[0],e[1],21,21,L.hand||L.skin,6.5)};
 const back1=o.armsFront?0:1;if(back1)arm(-1,o.hl);
 // tronco
 c.beginPath();c.moveTo(-60+tx,-398+ly+br);c.quadraticCurveTo(tx,-420+ly+br,60+tx,-398+ly+br);c.quadraticCurveTo(82+tx*.6,-300+ly,62,hip+8);c.quadraticCurveTo(0,hip+26,-62,hip+8);c.quadraticCurveTo(-82+tx*.6,-300+ly,-60+tx,-398+ly+br);fs(c,L.top);
 if(k==='m'){poly(c,[[-40,hip-62],[40,hip-62],[52,hip-14],[-52,hip-14]],L.top2,5);c.beginPath();c.moveTo(-18+tx,-392+ly);c.lineTo(-20+tx,-340+ly);c.moveTo(18+tx,-392+ly);c.lineTo(20+tx,-346+ly);fs(c,0,5,'#e9e6df')}
 if(k==='h'){poly(c,[[-26+tx,-404+ly],[26+tx,-404+ly],[0,-330+ly]],'#f4f1ea',5);poly(c,[[-7,-388+ly],[7,-388+ly],[11,-300+ly],[0,-284+ly],[-11,-300+ly]],'#38c6d9',5);rect(c,-66,hip-18,132,18,'#f2c14e',5,4);c.beginPath();c.moveTo(-26+tx,-404+ly);c.lineTo(0,-330+ly);c.lineTo(26+tx,-404+ly);fs(c,0,6,'#f2c14e')}
 if(k==='d'){poly(c,[[-20+tx,-402+ly],[20+tx,-402+ly],[14,hip+12],[-14,hip+12]],'#f2ead8',5);if(o.cape){el(c,-52+tx,-388+ly,15,15,'#ffd95e',5);el(c,52+tx,-388+ly,15,15,'#ffd95e',5)}}
 if(k==='k'){poly(c,[[-66,hip-6],[66,hip-6],[84,hip+84],[-84,hip+84]],L.top);rect(c,-68,hip-26,136,26,'#e0a93a',6,6);poly(c,[[-14,hip],[14,hip],[18,hip+80],[-18,hip+80]],'#e0a93a',4)}
 if(k==='g'){poly(c,[[-60,-395+ly],[60,-395+ly],[44,-290+ly],[0,-268+ly],[-44,-290+ly]],'#a9b3c9',6);rect(c,-64,hip-18,128,22,'#4a3427',5,5)}
 if(k==='f')rect(c,-64,hip-16,128,16,'#3a2a22',5,4);
 if(o.torn){poly(c,[[-62,hip+6],[-40,hip-20],[-22,hip+14]],'#15111f',0);poly(c,[[30,-330+ly],[52,-318+ly],[34,-300+ly]],L.skin,4)}
 // cabeça
 at(c,tx*1.25+(o.hx||0),-496+ly+br+(o.hy||0),1,o.tilt||0,c=>head(c,k,L,o,t));
 if(!back1)arm(-1,o.hl);arm(1,o.hr);
 if(k==='g'&&!o.nospear){}
 })}
function head(c,k,L,o,t){
 if(k==='f'&&L.style===1)puff(c,0,10,88,100,9,L.hair,1);
 rect(c,-20,70,40,36,L.skin,6,6);
 el(c,-92,8,16,22,L.skin,6);el(c,92,8,16,22,L.skin,6);
 c.beginPath();c.moveTo(-92,-10);c.bezierCurveTo(-96,-120,96,-120,92,-10);c.bezierCurveTo(92,62,48,98,0,98);c.bezierCurveTo(-48,98,-92,62,-92,-10);fs(c,L.skin);
 const e=o.eyes||[0,0],ex=e[0]*13,ey=e[1]*9,bl=o.shut||(!o.wide&&(t+(o.ph||0)*1.7)%3.4<.11);
 for(const s of[-1,1]){const x=s*36+ex,y=2+ey;if(bl||o.mouth==='laugh'){c.beginPath();o.mouth==='laugh'?c.arc(x,y+8,15,Math.PI*1.1,Math.PI*1.9):(c.moveTo(x-14,y+2),c.quadraticCurveTo(x,y+10,x+14,y+2));fs(c,0,7)}
  else{const w=o.wide?1.28:1;el(c,x,y,10*w,17*w,INK,0);if(o.wide)el(c,x+4,y-7,4,5,'#fff',0);if(o.lid){c.fillStyle=L.skin;c.fillRect(x-16,y-22,32,22*o.lid*1.6);c.beginPath();c.moveTo(x-17,y-22+22*o.lid*1.6);c.lineTo(x+17,y-22+22*o.lid*1.6);fs(c,0,6)}}
  const b=o.brow||0;c.beginPath();c.moveTo(s*60+ex*.5,-36+ey-(b<0?b*-0:0)-(b>0?10*b:0)+(b<0?14*-b:0));c.lineTo(s*20+ex*.5,-38+ey+(b>0?16*b:0)-(b<0?16*-b:0));fs(c,0,k==='k'?13:10,k==='k'?'#d5d2da':L.hair==='#d8943a'?'#8f5a1e':INK)}
 if(o.olho)for(const q of[-1,1]){const X=q*36+ex,Y=2+ey;glow(c,X,Y,95,o.olho,1);el(c,X,Y,14,19,o.olho,5);el(c,X,Y,6,10,'#fff',0)}
 // boca
 const mx=ex*.7,my=50+ey*.6,op=o.talk;const m=o.mouth||'flat';
 if(k==='k'){c.beginPath();c.moveTo(-88,14);c.bezierCurveTo(-60,34,60,34,88,14);c.bezierCurveTo(104,90,52,168,0,186);c.bezierCurveTo(-52,168,-104,90,-88,14);fs(c,L.hair)}
 if(op!==undefined&&op>.08){el(c,mx,my+2,17+op*9,5+op*24,'#5a1a26',6)}
 else if(m==='laugh'){c.beginPath();c.moveTo(mx-34,my-12);c.quadraticCurveTo(mx,my-6,mx+34,my-12);c.quadraticCurveTo(mx+26,my+34,mx,my+34);c.quadraticCurveTo(mx-26,my+34,mx-34,my-12);fs(c,'#5a1a26',6)}
 else if(m==='scream'){el(c,mx,my+6,22,28,'#5a1a26',6);el(c,mx,my+20,12,9,'#c2565a',0)}
 else{c.beginPath();const q={flat:0,smile:16,sad:-17,smirk:8}[m]||0;c.moveTo(mx-24,my+(m==='sad'?10:0));c.quadraticCurveTo(mx,my+q,mx+24,my+(m==='sad'?10:m==='smirk'?-8:0));fs(c,0,7)}
 if(o.tear){const p=(t*.7)%1;el(c,-44,30+p*52,7,11,'#9fdcff',4)}
 if(o.sweat){el(c,74,-34+((t*.6)%1)*40,7,11,'#9fdcff',4)}
 if(o.mark){at(c,56,50,.85,.2,c=>{const g=o.mark;if(g>0)glow(c,0,0,80,'rgba(255,90,40,1)',cl(g-.2));c.strokeStyle=g>.6?'#ffb35a':'#8f1f22';c.lineWidth=7;c.lineCap='round';c.beginPath();c.arc(0,0,20,.5,TAU-.3);c.moveTo(-8,-30);c.lineTo(5,-8);c.lineTo(-7,5);c.lineTo(8,30);c.stroke()})}
 // cabelo
 if(k==='m'){poly(c,[[-98,4],[-106,-50],[-84,-62],[-98,-98],[-56,-98],[-48,-134],[-10,-112],[22,-140],[42,-108],[82,-112],[80,-76],[108,-56],[97,4],[82,-30],[60,-58],[38,-36],[18,-62],[-10,-34],[-28,-62],[-58,-34],[-78,-46]],L.hair)}
 if(k==='h'){poly(c,[[-98,16],[-112,-40],[-96,-92],[-60,-130],[-66,-164],[-18,-140],[14,-170],[36,-138],[84,-146],[84,-108],[114,-70],[104,-24],[98,16],[84,-22],[66,-52],[44,-20],[24,-58],[-6,-14],[-26,-56],[-54,-8],[-66,-46],[-84,-20]],L.hair);c.beginPath();c.moveTo(-58,-100);c.quadraticCurveTo(-10,-124,40,-112);fs(c,0,5,'#fff')}
 if(k==='d'){poly(c,[[-97,0],[-108,-64],[-88,-110],[-40,-136],[10,-150],[70,-142],[116,-110],[92,-104],[108,-50],[96,0],[84,-40],[50,-66],[0,-60],[-44,-72],[-80,-36]],L.hair);c.beginPath();c.moveTo(-60,-92);c.quadraticCurveTo(0,-126,66,-112);fs(c,0,5,'#f3bf68')}
 if(k==='k'){puff(c,-92,-14,18,38,6,L.hair,0,6);puff(c,92,-14,18,38,6,L.hair,0,6);poly(c,[[-88,-58],[-100,-146],[-52,-104],[0,-168],[52,-104],[100,-146],[88,-58]],'#ffc845');rect(c,-90,-72,180,24,'#e09a2a',6,6);el(c,0,-110,13,15,'#d23b4f',5);el(c,-58,-88,8,8,'#5ec1e0',4);el(c,58,-88,8,8,'#5ec1e0',4)}
 if(k==='g'){c.beginPath();c.moveTo(-104,-16);c.bezierCurveTo(-108,-142,108,-142,104,-16);c.lineTo(80,-30);c.lineTo(-80,-30);c.closePath();fs(c,'#a9b3c9');poly(c,[[-10,-36],[10,-36],[8,28],[-8,28]],'#a9b3c9',6);poly(c,[[-8,-112],[8,-112],[26,-170],[-34,-160]],'#a8323c',6)}
 if(k==='f'){const s=L.style;if(s===0||s===1){c.beginPath();c.moveTo(-98,-6);c.bezierCurveTo(-108,-134,108,-134,98,-6);c.quadraticCurveTo(70,-66,10,-62);c.quadraticCurveTo(-60,-62,-98,-6);fs(c,L.hair)}
  if(s===2){el(c,0,-68,128,24,'#c9a256');c.beginPath();c.moveTo(-72,-74);c.bezierCurveTo(-66,-152,66,-152,72,-74);c.closePath();fs(c,'#d9b56a')}
  if(s===3){c.beginPath();c.moveTo(-100,40);c.bezierCurveTo(-122,-146,122,-146,100,40);c.quadraticCurveTo(86,-58,0,-60);c.quadraticCurveTo(-86,-58,-100,40);fs(c,L.top)}}
}
function spear(c,x,y,s=1,r=0){at(c,x,y,s,r,c=>{rect(c,-7,-700,14,700,'#6a4630',6,4);poly(c,[[-22,-696],[0,-790],[22,-696]],'#c3ccdf')})}

/* ---------- cenários ---------- */
function moon(c,x,y,r,col='#ffe39a'){glow(c,x,y,r*3.4,'rgba(255,210,130,.55)');c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,TAU);c.fill();c.fillStyle='rgba(210,160,80,.22)';for(const[a,b,q]of[[-.3,-.2,.2],[.35,.1,.14],[-.05,.42,.17]]){c.beginPath();c.arc(x+a*r,y+b*r,q*r,0,TAU);c.fill()}}
function castle(c,x,y,s,col='#2b2647',lit='#ffd27a'){at(c,x,y,s,0,c=>{const tw=(x,w,h,roof)=>{if(roof){rect(c,x,-h,w,h,col,6);poly(c,[[x-18,-h],[x+w/2,-h-w*.8],[x+w+18,-h]],col,6)}else{poly(c,[[x,0],[x,-h],[x,-h-26],[x+w*.25,-h-26],[x+w*.25,-h],[x+w*.75,-h],[x+w*.75,-h-26],[x+w,-h-26],[x+w,0]],col,6)}rect(c,x+w/2-15,-h+50,30,44,lit,4)};
 tw(-300,110,230);tw(190,110,250);tw(-200,130,380,1);tw(90,120,340,1);tw(-85,180,540,1);rect(c,-14,-340,38,54,lit,4);c.beginPath();c.moveTo(-40,0);c.lineTo(-40,-70);c.arc(5,-70,45,Math.PI,0);c.lineTo(50,0);fs(c,'#171328',6)})}
function tree(c,x,y,s,t,l='#35575a',l2='#2a454a'){at(c,x,y,s,0,c=>{const w=S(t*.9+x)*7;c.beginPath();c.moveTo(-34,-760);c.lineTo(-46,-90);c.quadraticCurveTo(-54,-14,-88,8);c.lineTo(88,8);c.quadraticCurveTo(54,-14,46,-90);c.lineTo(34,-760);c.closePath();fs(c,'#3a2a36');puff(c,-150+w,-800,170,110,9,l2,.3);puff(c,150+w,-850,170,120,9,l2,.9);puff(c,w*1.3,-760,180,105,10,l,.1)})}
function bushes(c,y,col,seed,off=0){for(let i=-1;i<6;i++)puff(c,i*250+off+rnd(i+seed)*60,y+rnd(i+seed+4)*40,170,130,8,col,i+seed,6);c.fillStyle=col;c.fillRect(-900,y+60,W+1800,900)}
function plants(c,t,col='#141a2b'){for(let i=0;i<9;i++){const x=i*140-30+rnd(i)*50,h=230+rnd(i+20)*170;at(c,x,1960,1,(rnd(i+3)-.5)*.7+S(t*1.2+i)*.03,c=>{c.beginPath();c.moveTo(-34,0);c.quadraticCurveTo(-44,-h*.6,0,-h);c.quadraticCurveTo(44,-h*.6,34,0);fs(c,col,6,'#0a0c16')})}}
function vines(c,t){for(const[x,h]of[[30,330],[900,560],[1040,700]]){at(c,x,-20,1,S(t*.8+x)*.025,c=>{c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(14,h/2,-6,h);fs(c,0,20);fs(c,0,9,'#23383f');for(let y=70;y<h;y+=95)at(c,y%2?6:4,y,1,(y/95|0)%2?.5:2.6,c=>{c.beginPath();c.moveTo(0,0);c.quadraticCurveTo(26,-26,62,0);c.quadraticCurveTo(26,26,0,0);fs(c,'#2b474d',5)})})}}
function auren(c,t,p=0,tr){full(c,grad(c,0,1150,'#2a2748','#6b4a63','#d08a5e','#f0b478'));moon(c,560,500,150);poly(c,[[-300,1000],[-60,840],[160,940],[380,790],[640,930],[900,800],[1400,1000]],'#7f86b3',6);castle(c,620+p*.3,1050,1.1);fog(c,1010,200,'150,150,200',.75);bushes(c,1090,'#3b4a63',2,p*.6);ground(c,1285,'#7f9088','#26331f');fog(c,1290,110,'170,180,190',.45);if(tr)tree(c,1040,1330,1,t)}
function ground(c,y,a,b){c.fillStyle=grad(c,y,1920,a,b);c.fillRect(-900,y,W+1800,1800);c.beginPath();c.moveTo(-900,y);c.lineTo(W+900,y);fs(c,0,6)}
function bus(c,t){full(c,grad(c,0,1100,'#1f2447','#5a4a7a','#e08b6a'));for(let i=0;i<9;i++){const h=330+rnd(i)*420,x=i*150-90;rect(c,x,1080-h,160,h+10,i%2?'#2d2c50':'#38355e',6);for(let a=0;a<3;a++)for(let b=0;b<h/90-1;b++)if(rnd(i*31+a*7+b)>.45)rect(c,x+22+a*44,1080-h+34+b*84,26,40,'#ffd27a',3)}
 fog(c,1060,150,'190,130,140',.45);ground(c,1070,'#6d6a80','#34324a');rect(c,-300,1330,1800,18,'#c9c4cf',5);c.fillStyle='#2a293c';c.fillRect(-900,1348,2900,900);for(let i=0;i<6;i++)rect(c,i*260-40,1560,150,20,'#e8c65a',0);
 rect(c,190,520,24,650,'#454a66');rect(c,800,520,24,650,'#454a66');rect(c,214,600,586,430,'rgba(150,200,225,.25)',5);poly(c,[[130,520],[884,520],[850,440],[164,440]],'#c24a3c');c.fillStyle='#fff3dc';c.font='64px AB';c.textAlign='center';c.fillText('ÔNIBUS',507,504);rect(c,250,1000,510,34,'#8a5a3c');
 rect(c,922,430,22,760,'#33364e');el(c,933,400,54,54,'#3b78c2');c.fillStyle='#fff';c.font='62px AB';c.fillText('B',933,422)}
function hall(c,t,o={}){const n=o.night;full(c,grad(c,0,1100,n?'#15122c':'#3b2b58',n?'#2a2147':'#7a5480'));
 for(const x of[60,330,750,1020]){c.beginPath();c.moveTo(x-62,860);c.lineTo(x-62,420);c.arc(x,420,62,Math.PI,0);c.lineTo(x+62,860);c.closePath();fs(c,n?'#33457d':'#ffd99a');c.beginPath();c.moveTo(x,360);c.lineTo(x,860);c.moveTo(x-62,600);c.lineTo(x+62,600);fs(c,0,6);if(!n)glow(c,x,620,320,'rgba(255,200,120,.35)')}
 for(const x of[-90,195,885,1170]){rect(c,x-46,120,92,960,n?'#2b2546':'#5b4470');rect(c,x-62,1040,124,46,n?'#38305a':'#725788');rect(c,x-62,100,124,46,n?'#38305a':'#725788')}
 for(const x of[195,885])at(c,x,210,1,S(t+x)*.015,c=>{poly(c,[[-52,0],[52,0],[52,360],[0,310],[-52,360]],n?'#5a1f3a':'#a8323c');el(c,0,140,26,26,'#ffc845',5);for(let i=0;i<8;i++)at(c,0,140,1,i*TAU/8,c=>poly(c,[[-6,-32],[0,-50],[6,-32]],'#ffc845',3))});
 ground(c,1080,n?'#2c2548':'#8a6a86',n?'#120f22':'#3c2a48');poly(c,[[390,1080],[690,1080],[1120,1960],[-40,1960]],n?'#5a1c33':'#a8323c');c.beginPath();c.moveTo(412,1080);c.lineTo(20,1960);c.moveTo(668,1080);c.lineTo(1060,1960);fs(c,0,9,n?'#7d5a2a':'#e0a93a');
 if(o.throne!==false){poly(c,[[330,1140],[750,1140],[720,1080],[360,1080]],n?'#453a66':'#9a7f9e');at(c,540,1080,1,0,c=>{poly(c,[[-120,0],[-135,-470],[-70,-420],[0,-540],[70,-420],[135,-470],[120,0]],'#d99a35');rect(c,-82,-380,164,250,'#8f2436',6,20);rect(c,-120,-150,240,60,'#8f2436',6,14);rect(c,-150,-220,42,220,'#d99a35',7,12);rect(c,108,-220,42,220,'#d99a35',7,12);el(c,0,-440,20,24,'#d23b4f',5)})}
}
function crowd(c,t,o={}){const n=o.n||6;for(let r=0;r<(o.rows||2);r++)for(let i=0;i<n;i++){const side=i<n/2?-1:1,j=i<n/2?i:i-n/2,x=540+side*((o.gap||250)+j*120+r*46),id=i*7+r*13+(o.seed||0),l=o.mood==='laugh',ch=o.mood==='cheer';
 const up=l||ch?Math.abs(S(t*(l?11:8)+id))*(l?16:28):0;
 person(c,{k:id,x,y:(o.y||1190)+r*70-up,s:(o.s||.62)+r*.05,t:t+id,ph:id,mouth:l?'laugh':ch?'laugh':o.mood==='shock'?'scream':'flat',wide:o.mood==='shock',brow:o.mood==='angry'?1:0,eyes:[-side*.9,.2],tilt:l?S(t*11+id)*.12:0,
 hl:ch?[-90,-590+S(t*8+id)*30]:l&&id%2?[-20,-300]:undefined,hr:ch?[90,-590+C(t*8+id)*30]:l&&id%3===0?[150,-420]:undefined})}}
function waste(c,t,p=0,o={}){full(c,grad(c,0,1150,'#12101f','#2f2338','#6b3336','#a85a3e'));glow(c,760,860,500,'rgba(255,90,40,.5)');
 for(let i=0;i<6;i++)puff(c,((i*260+t*14+p*.1)%1700)-300,190+rnd(i)*210,190,46,8,'rgba(24,18,36,.8)',i,0);
 poly(c,[[-400,1060],[-120,820],[60,930],[260,760],[470,950],[700,830],[920,960],[1140,790],[1500,1060]],'#2a2036',6);
 at(c,p*.4,0,1,0,c=>{for(const[x,h]of[[-240,240],[-90,330],[70,190],[230,110],[640,130],[800,260],[960,350],[1120,200],[1280,290]]){poly(c,[[x,1100],[x,1100-h],[x+40,1080-h],[x+66,1120-h],[x+110,1090-h],[x+158,1130-h],[x+158,1100]],'#4a3d50');for(let y=1100-h+66;y<1085;y+=50){c.beginPath();c.moveTo(x+14,y);c.lineTo(x+70,y);c.moveTo(x+96,y+24);c.lineTo(x+140,y+24);fs(c,0,4)}}});
 fog(c,1080,130,'150,90,90',.4);ground(c,1090,'#5a4148','#1d1524');
 at(c,p,0,1,0,c=>{for(const x of[-420,60,1010,1500])at(c,x,1180,1,0,c=>{c.beginPath();c.moveTo(0,20);c.lineTo(-8,-190);c.lineTo(-90,-330);c.moveTo(-8,-190);c.lineTo(60,-370);c.moveTo(26,-270);c.lineTo(100,-310);c.moveTo(-50,-262);c.lineTo(-46,-350);fs(c,0,30);fs(c,0,17,'#2d2230')});
 for(const[x,y,r]of[[-160,1210,.25],[240,1200,-.3],[880,1260,.2],[1250,1200,-.2]]){at(c,x,y,1,r,c=>{rect(c,-10,-150,20,150,'#8d93a6',6);rect(c,-38,-164,76,16,'#6a4630',5,5);rect(c,-7,-212,14,50,'#4a3427',5,5)});el(c,x,y+4,44,13,'#3a2a34',5)}})}
function ash(c,t,n=60,col='255,150,90'){for(let i=0;i<n;i++){const x=((rnd(i)*1300+t*(50+rnd(i+1)*110))%1300)-110,y=((rnd(i+2)*1900-t*(30+rnd(i+3)*80))%1900+1900)%1900;c.fillStyle=`rgba(${col},${.25+rnd(i+5)*.6})`;c.beginPath();c.arc(x,y+S(t*2+i)*14,2+rnd(i+4)*5,0,TAU);c.fill()}}
function rays(c,x,y,t,col,a,n=14){c.save();c.globalAlpha*=a;c.globalCompositeOperation='screen';at(c,x,y,1,t*.25,c=>{for(let i=0;i<n;i++){c.rotate(TAU/n);const g=c.createLinearGradient(0,0,0,-1300);g.addColorStop(0,col);g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.beginPath();c.moveTo(-6,0);c.lineTo(-90,-1300);c.lineTo(90,-1300);c.lineTo(6,0);c.fill()}});c.restore()}
function portal(c,x,y,rx,ry,t){glow(c,x,y,rx*2.1,'rgba(150,80,255,.8)');for(let i=0;i<5;i++){c.beginPath();c.ellipse(x,y,rx*(1-i*.19),ry*(1-i*.19),S(t*2+i)*.05,0,TAU);fs(c,['#3a1a7a','#6a35d0','#9a6af5','#cdb0ff','#fff'][i],i?0:8)}c.save();c.beginPath();c.ellipse(x,y,rx,ry,0,0,TAU);c.clip();c.strokeStyle='rgba(255,255,255,.55)';c.lineWidth=7;for(let i=0;i<4;i++){c.beginPath();for(let a=0;a<5;a+=.2){const q=a/5;c.lineTo(x+C(a+t*5+i*1.57)*rx*q,y+S(a+t*5+i*1.57)*ry*q)}c.stroke()}c.restore()}
function flame(c,x,y,s,t){if(s<=.02)return;glow(c,x,y-120*s,560*s,'rgba(255,170,60,.9)',.8+S(t*17)*.08);const F=(w,h,col,q)=>{const a=S(t*9+q)*20,b=S(t*13+q)*16;c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-w,-10,-w*1.1,-h*.45,-w*.35+a,-h*.68);c.bezierCurveTo(-w*.3+a,-h*.5,-w*.1+b,-h*.8,b,-h);c.bezierCurveTo(w*.3,-h*.75,w*.2,-h*.55,w*.5+a*.5,-h*.62);c.bezierCurveTo(w*1.15,-h*.35,w,-10,0,0);fs(c,col,q?0:7)};at(c,x,y,s,0,()=>{F(125,400,'#ff7a2e',0);F(88,280,'#ffb53c',1);F(50,165,'#fff0a8',2)})}
function demon(c,x,y,s,t,i){at(c,x,y+Math.abs(S(t*6+i))*-22*s,s,S(t*5+i)*.06,c=>{const col=['#4a1628','#3a1636','#5a1c22'][i%3];
 limb(c,-34,-150,-44,-14,74,.4,36,col);limb(c,34,-150,44,-14,74,-.4,36,col);limb(c,-80,-300,-150,-390+S(t*7+i)*40,90,.7,32,col);limb(c,80,-300,150,-390+C(t*7+i)*40,90,-.7,32,col);
 c.beginPath();c.moveTo(-70,-130);c.bezierCurveTo(-130,-340,-90,-470,0,-470);c.bezierCurveTo(90,-470,130,-340,70,-130);c.closePath();fs(c,col);poly(c,[[-70,-430],[-130,-520],[-108,-560],[-30,-466]],'#d8c4a0');poly(c,[[70,-430],[130,-520],[108,-560],[30,-466]],'#d8c4a0');
 for(const q of[-1,1]){glow(c,q*34,-376,60,'rgba(255,60,30,1)');poly(c,[[q*14,-366],[q*56,-394],[q*48,-358]],'#ffd34a',0)}
 poly(c,[[-50,-318],[-30,-300],[-15,-318],[0,-300],[15,-318],[30,-300],[50,-318],[34,-268],[-34,-268]],'#fff0d8',5)})}
