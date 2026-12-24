const W=1080,H=1920,c=document.getElementById('c'),g=c.getContext('2d');
const INK='#2a1b2e',L=TL.lines,P=TL.plim,TH=TL.thud;
const S=i=>L[i].s,E=i=>L[i].e;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),pr=(t,a,b)=>cl((t-a)/(b-a));
const ez=x=>x*x*(3-2*x),back=x=>{x=cl(x)-1;return 1+2.7*x*x*x+1.7*x*x},mix=(a,b,k)=>a+(b-a)*k;
const rnd=n=>{const x=Math.sin(n*127.1)*43758.5453;return x-Math.floor(x)};
function env(i,t){const l=L[i],k=(t-l.s)*30;if(k<0||k>=l.env.length)return 0;return l.env[Math.floor(k)]}
function voice(who,t){for(let i=0;i<L.length;i++)if(L[i].w==who&&t>=L[i].s&&t<=L[i].e)return env(i,t);return 0}
function at(x,y,s,r,f){g.save();g.translate(x,y);g.rotate(r||0);Array.isArray(s)?g.scale(s[0],s[1]):g.scale(s,s);f();g.restore()}
function shape(fill,lw=8,st=INK){if(fill){g.fillStyle=fill;g.fill()}if(lw){g.lineWidth=lw;g.strokeStyle=st;g.lineJoin='round';g.lineCap='round';g.stroke()}}
function el(x,y,rx,ry,f,lw,st){g.beginPath();g.ellipse(x,y,rx,ry,0,0,7);shape(f,lw,st)}
function rr(x,y,w,h,r,f,lw,st){g.beginPath();g.roundRect(x,y,w,h,r);shape(f,lw,st)}
function poly(p,f,lw,st){g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath();shape(f,lw,st)}
function line(p,lw,st=INK){g.beginPath();g.moveTo(p[0],p[1]);p.length==4?g.lineTo(p[2],p[3]):g.quadraticCurveTo(p[2],p[3],p[4],p[5]);shape(null,lw,st)}
function limb(p,w,col){line(p,w+15,INK);line(p,w,col)}
function txt(s,x,y,z,f='#2a1b2e',font='Baloo',al='center'){g.font=`${z}px ${font}`;g.textAlign=al;g.textBaseline='middle';g.fillStyle=f;g.fillText(s,x,y)}

// ---------- gato ----------
function cat(x,y,s,t,o={}){
 const br=Math.sin(t*2.4)*.012;
 at(x,y,s,0,()=>{
  const OR='#f39a3d',DK='#cf6f22',CR='#ffeccb';
  g.save();g.scale(1-br,1+br);
  // rabo
  const w=Math.sin(t*3)*30;limb([-150,-20,-330,-40,-290+w,-230],44,OR);
  g.beginPath();g.moveTo(-190,40);g.bezierCurveTo(-240,-190,-120,-260,0,-260);g.bezierCurveTo(120,-260,240,-190,190,40);g.closePath();shape(OR,10);
  el(0,-60,100,130,CR,0);
  // gravata
  poly([[-26,-190],[26,-190],[16,-150],[-16,-150]],'#d8283f',7);
  poly([[-16,-150],[16,-150],[38,-10],[0,34],[-38,-10]],'#e63950',7);
  g.restore();
  at(o.hx||0,-330+(o.hy||0),1,(o.tilt||0)+Math.sin(t*1.3)*.012,()=>{
   for(const k of[-1,1]){poly([[k*165,-60],[k*170,-215],[k*45,-135]],OR,10);poly([[k*146,-95],[k*150,-180],[k*80,-132]],'#ffb3a7',0)}
   el(0,0,205,155,OR,10);
   g.save();g.beginPath();g.ellipse(0,0,200,150,0,0,7);g.clip();
   for(const k of[-1,0,1])poly([[k*46-15,-160],[k*46+15,-160],[k*38,-88]],DK,0);
   for(const k of[-1,1])for(const j of[0,1])poly([[k*210,-20+j*44],[k*210,6+j*44],[k*145,2+j*36]],DK,0);
   el(0,75,120,72,CR,0);g.restore();
   // olhos
   const bl=(t%3.7)<.12?1:0,lid=o.lid??.45,lx=(o.lx||0)*17,ly=(o.ly||0)*14;
   for(const k of[-1,1]){
    g.save();g.beginPath();g.ellipse(k*84,-18,52,50,0,0,7);g.fillStyle='#fdfbe8';g.fill();g.clip();
    el(k*84+lx,-14+ly,30,34,'#7fbf4d',0);el(k*84+lx,-14+ly,14,28,INK,0);el(k*84+lx+8,-26+ly,7,7,'#fff',0);
    const h=mix(-70,34,bl?1:lid);g.fillStyle='#e0832d';g.fillRect(k*84-60,-90,120,90+h-0);
    line([k*84-60,h,k*84+60,h],8);g.restore();
    el(k*84,-18,52,50,null,8)}
   if(o.glasses){for(const k of[-1,1])el(k*84,0,64,58,'rgba(190,230,255,.25)',10,'#333');line([-22,-6,22,-6],10,'#333')}
   poly([[-17,38],[17,38],[0,56]],'#e8697c',6);
   const m=o.mouth||0;
   if(m>.12){g.beginPath();g.ellipse(0,84,26+m*6,6+m*30,0,0,7);shape('#7a1f33',7)}
   else{line([0,56,0,74],6);line([0,74,-18,92,-38,76],6);line([0,74,18,92,38,76],6)}
   for(const k of[-1,1])for(const j of[-1,0,1])line([k*95,66+j*14,k*232,56+j*32],4);
  });
 });
}
// ---------- gente ----------
const R=[// morador: x,y,escala,...
 {x:130,y:760,s:.8,sk:'#8a5636',h:'#1d1418',st:0,sh:'#f5c542'},{x:400,y:745,s:.8,sk:'#f1c7a0',h:'#b9b4b4',st:1,sh:'#7e57c2'},
 {x:680,y:745,s:.8,sk:'#c98d5f',h:'#3a2015',st:2,sh:'#4caf50'},{x:950,y:760,s:.8,sk:'#f6d3b3',h:'#e3a64a',st:1,sh:'#ef6c57'},
 {x:195,y:985,s:1,sk:'#e8b48a',h:'#5b2e1a',st:1,sh:'#3f88c5'},{x:540,y:965,s:1,sk:'#6d4128',h:'#1d1418',st:3,sh:'#ff8a65'},
 {x:885,y:985,s:1,sk:'#f1c7a0',h:'#8b8b93',st:4,sh:'#26a69a'},
 {x:290,y:1270,s:1.25,sk:'#dfa577',h:'#2b1a14',st:2,sh:'#fff',own:1},
 {x:790,y:1270,s:1.25,sk:'#f3bd98',h:'#8d6e63',st:4,sh:'#8d99ae',arn:1,must:1}];
const CELIA={sk:'#f3cda8',h:'#c9c3d6',st:5,sh:'#e573a8',gl:1};
function chair(x,y,s){at(x,y,s,0,()=>{rr(-95,-120,190,230,34,'#f4f1ea',8);for(const k of[-1,0,1])rr(k*48-10,-85,20,120,10,'#d3cfc6',0);
 rr(-112,60,224,36,16,'#fffdf7',8);line([-90,96,-104,215],16);line([90,96,104,215],16);line([-90,96,-104,215],7,'#f4f1ea');line([90,96,104,215],7,'#f4f1ea')})}
function person(p,t,o={}){const n=(p.x||0)*.01,b=Math.sin(t*2.6+n*9)*3;
 at(o.x??p.x,(o.y??p.y)+(o.jump||0),o.s||p.s,o.rot||0,()=>{
  const lx=o.lx||0,ly=o.ly||0;
  if(p.st==1||p.st==5){g.beginPath();g.ellipse(0,-140+b,98,112,0,0,7);shape(p.h,8)}
  if(p.st==3)el(0,-190+b,118,100,p.h,8);
  g.beginPath();g.moveTo(-100,110);g.bezierCurveTo(-112,-30,-70,-62,0,-62);g.bezierCurveTo(70,-62,112,-30,100,110);g.closePath();shape(p.sh,8);
  if(p.own){g.save();g.clip();g.fillStyle='#4a6fa5';for(let k=-2;k<3;k++)g.fillRect(-120,k*42-4,240,18);g.restore();}
  rr(-22,-88+b*.5,44,40,14,p.sk,7);
  el(0,-150+b,78,84,p.sk,8);el(-80,-145+b,15,20,p.sk,7);el(80,-145+b,15,20,p.sk,7);
  g.save();g.translate(0,b);
  if(p.st==0||p.st==2){g.beginPath();g.moveTo(-82,-160);g.bezierCurveTo(-90,-262,90,-262,82,-160);g.quadraticCurveTo(50,-205,p.st?-20:0,-196);g.quadraticCurveTo(-56,-196,-82,-160);g.closePath();shape(p.h,8)}
  if(p.st==1||p.st==5){g.beginPath();g.moveTo(-80,-140);g.bezierCurveTo(-90,-256,90,-256,80,-140);g.quadraticCurveTo(40,-206,-20,-204);g.quadraticCurveTo(-66,-190,-80,-140);g.closePath();shape(p.h,8);if(p.st==5)el(0,-256,42,34,p.h,8)}
  if(p.st==4){for(const k of[-1,1])el(k*74,-172,20,34,p.h,7)}
  const e=o.wide||1,cry=o.cry;
  for(const k of[-1,1]){
   if(cry){line([k*32-20,-150,k*32,-172,k*32+20,-150],8);const q=((t*1.6+k*.2)%1);rr(k*36-9,-140,18,70+10*Math.sin(t*20),9,'#7fd3ff',0)}
   else{const bl=((t+n*3)%4.1)<.1;if(bl)line([k*32-20,-156,k*32+20,-156],8);else{el(k*32,-156,24*e,27*e,'#fff',6);el(k*32+lx*12,-154+ly*13,9,11,INK,0)}}
   const a=(o.angry||0)*16,u=(o.worry||0)*14;line([k*14,-196-(o.wide?10:0)+a-u,k*54,-200-(o.wide?10:0)-a+u],9)}
  if(p.gl)for(const k of[-1,1])el(k*32,-156,31,31,null,6,'#8e2a5b');
  line([-4,-134,7,-122,-5,-118],6);
  if(p.must){g.beginPath();g.ellipse(0,-108,40,13,0,0,7);shape(p.h,5)}
  const m=o.mouth||0;
  if(m>.1)el(0,-94,20,5+m*19,'#7a1f33',6);
  else if(o.smile)line([-24,-104,0,-80,24,-104],7);
  else if(o.sad)line([-20,-90,0,-104,20,-90],7);
  else line([-15,-96,15,-96],7);
  if(o.sweat)for(let k=0;k<3;k++){const q=(t*.8+k*.33)%1;g.globalAlpha=1-q;el(64-k*62+(k==1?70:0),-205+q*110,8,13,'#7fd3ff',4);g.globalAlpha=1}
  g.restore();
  if(o.arm)for(const k of(o.both?[-1,1]:[1])){const a=o.arm,wv=Math.sin(t*9+n*5+k)*10;limb([k*88,10,k*138,-60*a,k*(118)+wv,mix(60,-215,a)],30,p.own?'#fff':p.sh);el(k*118+wv,mix(60,-228,a),25,25,p.sk,7)}
 })}
// ---------- cenarios ----------
function wall(a,b){g.fillStyle=a;g.fillRect(-300,-300,W+600,H+600);g.fillStyle=b;for(let i=-4;i<20;i++)g.fillRect(i*90,-300,42,H+600)}
function sign(x,y,r,ls,bg='#fff8e1',w=230,col=INK){at(x,y,1,r,()=>{rr(-w/2,-60,w,120,10,bg,7);ls.forEach((l,i)=>txt(l,0,(i-(ls.length-1)/2)*40+4,34,col));el(0,-46,7,7,'#d8283f',3)})}
function deskBg(t){wall('#2f8f86','#2a837b');
 rr(215,330,650,120,16,'#fff8e1',9);txt('ASSEMBLEIA GERAL',540,394,66,'#d8283f','Lucky');line([260,330,320,260],6);line([820,330,760,260],6);
 sign(905,600,.05,['PROIBIDO','CACHORRO']);
 at(150,620,1,-.03,()=>{rr(-85,-110,170,220,8,'#caa46a',9);rr(-65,-90,130,180,4,'#bfe3ef',5);at(0,68,.27,0,()=>cat(0,0,1,0,{}))});}
const TY=1180,EDGE=830;
function table(){rr(-80,TY,EDGE+80,56,12,'#b5713d',10);g.beginPath();g.rect(-80,TY+56,EDGE+40,800);shape('#96592c',10);for(const k of[0,1,2])line([40+k*250,TY+110,40+k*250,2000],5,'#7d4820')}
function floorS(){g.fillStyle='#d9b78a';g.fillRect(-300,1500,W+600,800)}
function spark(x,y,k){if(k<=0||k>=1)return;const r=ez(k);g.globalAlpha=1-k*k;for(let i=0;i<10;i++){const a=i*.628+.3,d=60+r*150;at(x+Math.cos(a)*d,y+Math.sin(a)*d,(1-k)*1.2+.2,a+k*2,()=>poly([[0,-30],[7,-7],[30,0],[7,7],[0,30],[-7,7],[-30,0],[-7,-7]],i%2?'#ffe14d':'#fff',5))}
 for(let i=0;i<5;i++){const a=i*1.256;el(x+Math.cos(a)*r*70,y+Math.sin(a)*r*70,46*(1-k),46*(1-k),'#fff',0)}g.globalAlpha=1}
// empurra objeto; plim no instante p. obj desenhado com base em y=0, meia largura hw
function push(t,p,obj,hw,o={}){
 const slow=o.slow||.45,fall=.38,t1=p-fall,t0=t1-slow,k=ez(pr(t,t0,t1)),x0=o.x0||590,xe=EDGE+8;
 let x=mix(x0,xe,k),y=TY-4,r=0;
 if(t>t1){const q=(t-t1);x=xe+q*230;y=TY-4+q*q*2300;r=q*3.6}
 else r=pr(t,t1-.12,t1)*.12;
 cat(330,TY+30,1.12,t,{lx:o.look??(t>t0-.5?1:.0),ly:t>t1?.9:.35,lid:o.lid,mouth:voice('G',t),glasses:o.glasses,tilt:t>t0?.03:0});
 table();
 if(t<p)at(x,y,o.sc||1,r,obj);
 const ret=pr(t,t1+.1,t1+.4),reach=ez(pr(t,t0-.35,t0)),ax=mix(mix(440,x0-hw-8,reach),500,ret),px=t>t0&&t<=t1+.1?mix(x0,xe,k)-hw-8:ax;
 const lift=Math.sin(Math.PI*pr(t,t0-.35,t0))*60;
 limb([450,TY-90,mix(450,px,.5),TY-120-lift,px-22,TY-34-lift],52,'#f39a3d');el(px-16,TY-34-lift,40,34,'#ffeccb',8);line([px+2,TY-46-lift,px+14,TY-44-lift],5);line([px+2,TY-28-lift,px+14,TY-26-lift],5);
 spark(xe+105,TY+250,(t-p)/.6)}
const plaque=()=>{poly([[-150,0],[-130,-110],[130,-110],[150,0]],'#e9c46a',8);txt('SR. ARNALDO',0,-72,36);txt('SÍNDICO',0,-32,38,'#a3202f')};
const mug=()=>{el(62,-60,34,34,null,16);el(62,-60,34,34,null,5,'#fff');rr(-60,-125,120,125,18,'#fff',8);txt('MELHOR',0,-80,28,'#d8283f');txt('HUMANO',0,-46,28,'#d8283f')};
const bill=()=>{rr(-115,-260,230,260,8,'#fffdf3',8);g.fillStyle='#d8283f';g.fillRect(-111,-256,222,56);txt('CONDOMÍNIO',0,-226,34,'#fff');txt('R$ 1.480',0,-162,52);txt('+ taxa da taxa',0,-118,27);for(let i=0;i<26;i++){g.fillStyle=INK;g.fillRect(-92+i*7.2,-86,rnd(i)*5+1,62)}};
const mon=()=>{rr(-110,-230,220,230,16,'#fffdf3',8);rr(-110,-230,220,70,16,'#3f6fb5',8);txt('SEGUNDA',0,-192,40,'#fff');txt(':(',0,-80,100);for(const k of[-1,1])rr(k*56-9,-252,18,44,8,'#bbb',6)};
const names=['Arlete','Tião','Neide','Beto','Cida','Jorge','Dalva','Célia'];
const petition=()=>{rr(-125,-330,250,330,8,'#fffdf3',8);txt('FORA, GATO',0,-292,42,'#d8283f');names.forEach((n,i)=>{txt(n,i%2?14:-22,-250+i*30,30,'#2850a8','Baloo')})};
const photo=()=>{rr(-120,-270,240,270,10,'#caa46a',9);g.save();g.beginPath();g.rect(-96,-246,192,222);g.fillStyle='#a8dadc';g.fill();g.clip();person(R[7],2,{x:0,y:20,s:.95,smile:1});g.restore();rr(-96,-246,192,222,2,null,6)};

function crowd(t,o={}){wall('#e8b04a','#e2a63f');g.fillStyle='#9c6b4a';g.fillRect(-300,1100,W+600,1200);
 for(let i=0;i<8;i++)line([-100+i*180,1100,-300+i*240,1920],4,'#875a3c');
 g.fillStyle='#fff4d6';g.fillRect(-300,1080,W+600,24);
 at(540,430,1,0,()=>{rr(-330,-90,660,180,14,'#fffdf7',10);(o.board||(()=>{txt('PAUTA: O GATO',0,-28,56);txt('(ele está olhando)',0,38,40,'#777')}))()});
 R.forEach((p,i)=>{chair(p.x,p.y+20,p.s);if(!o.gone||(o.gone(p,i)))return person(p,t,(o.st&&o.st(p,i))||{})})}
function look(p,x,y){const dx=x-p.x,dy=y-(p.y-150*p.s),d=Math.hypot(dx,dy)||1;return{lx:dx/d,ly:dy/d}}
function cam(z,x,y,f,sh=0,t=0){g.save();g.translate(W/2+Math.sin(t*61)*sh,H/2+Math.cos(t*73)*sh);g.scale(z,z);g.translate(-x,-y);f();g.restore()}

function building(t){g.fillStyle='#22306b';g.fillRect(-300,-300,W+600,H+600);
 for(let i=0;i<50;i++)el(rnd(i)*1080,rnd(i+99)*1000,3+rnd(i+7)*3,3+rnd(i+7)*3,'#ffeeb0',0);el(870,330,80,80,'#fff2c2',0);el(905,305,70,70,'#22306b',0);
 g.fillStyle='#17224f';for(let i=0;i<8;i++)g.fillRect(i*150-30,900+rnd(i)*250,130,900);
 g.fillStyle='#3d5a45';g.fillRect(-300,1580,W+600,800);
 const fh=170,b=1580,tp=TH-.45,out=pr(t,tp,tp+.35),dr=pr(t,TH-.22,TH),drop=dr*dr*fh,sq=Math.sin(pr(t,TH,TH+.25)*Math.PI)*12;
 const fl=n=>{let y=b-n*fh,x=0,r=0;if(n==4){x=out*out*900;y+=out*70;r=out*.5;if(out>=1)return}if(n>4)y+=drop+sq;
  at(560+x,y+fh/2,1,r,()=>{rr(-230,-fh/2,460,fh,4,n%2?'#e07a5f':'#ec9a7b',9);txt(n+'º',-180,0,50,'#fff');
   for(const k of[0,1]){const wx=-100+k*160;rr(wx,-56,120,108,6,(n==4||rnd(n*3+k)>.4)?'#ffe08a':'#46548f',7);
    if(n==5&&k==1){g.save();g.beginPath();g.rect(wx+3,-53,114,102);g.clip();person(CELIA,t,{x:wx+60,y:92,s:.62,wide:t>TH-.25?1.25:1,ly:t>TH?1:0,mouth:t>TH-.2&&t<TH+.5?.8:0});g.restore();rr(wx,-56,120,108,6,null,7)}
    if(n==3&&k==1&&t>TH){g.save();g.beginPath();g.rect(wx+3,-53,114,102);g.clip();person(R[2],t,{x:wx+60,y:92,s:.62,ly:-1,wide:1.2});g.restore();rr(wx,-56,120,108,6,null,7)}}})};
 for(let n=1;n<=6;n++)fl(n);
 const ty=b-6*fh+drop+sq;rr(310,ty-34,500,38,6,'#8c4a3c',9);rr(610,ty-120,110,88,8,'#b9c4d6',8);
 // pata gigante
 const reach=ez(pr(t,tp-.7,tp)),back_=ez(pr(t,tp+.35,tp+.8)),px=mix(-260,300,reach)+out*170-back_*760,py=b-3.5*fh;
 limb([-400,py+60,px-200,py+30,px-40,py],130,'#f39a3d');el(px-30,py,92,80,'#ffeccb',10);for(const k of[-1,0,1])line([px+22,py+k*30,px+52,py+k*28],7);
 if(t>TH&&t<TH+.7){const k=(t-TH)/.7;g.globalAlpha=1-k;for(const s of[-1,1])for(let i=0;i<3;i++)el(560+s*(240+k*130+i*30),b-3*fh+i*20-10,44*(1-k*.4),36*(1-k*.4),'#f3e9dc',0);g.globalAlpha=1}}

// ---------- roteiro de cortes ----------
const cuts=[];const cut=(t,f)=>cuts.push([t,f]);
const pe=k=>P[k];
cut(-1,t=>cam(1.02+t*.05,520,960,()=>{deskBg(t);cat(400,TY+30,1.25,t,{mouth:0,hy:-back(pr(t,.0,.3))*8});table();
  at(620,TY-4,1,0,()=>{poly([[-130,0],[-112,-104],[112,-104],[130,0]],'#e9c46a',8);txt('SÍNDICO',0,-50,54,'#a3202f')});
  for(let i=0;i<34;i++){const y=((rnd(i)*1500+t*(330+rnd(i+5)*250))%1700)+100;at(rnd(i+40)*1080,y,1,t*4+i,()=>{g.fillStyle=['#ffe14d','#e63950','#fff','#6ec6ff'][i%4];g.fillRect(-11,-7,22,14)})}}));
cut(S(1)-.05,t=>{const k=t-S(1);cam(1.03+k*.03,540,960,()=>crowd(t,{board:()=>{at(0,0,back(pr(k,.0,.3)),0,()=>{txt('GATO 32',-150,4,72,'#2e8b57','Lucky');txt('X  0',160,4,72,'#d8283f','Lucky')})},st:(p,i)=>p.arn?{angry:1,sad:1,lx:-1,ly:-.4}:{arm:back(pr(k,.05+i*.04,.3+i*.04)),smile:1,ly:-.6,lx:0}}),0,t)});
cut(S(2)-.12,t=>{const k=pr(t,S(2),E(2)+.3);cam(1.65+k*.12,780,1130,()=>{crowd(t,{st:p=>p.arn?{angry:1,mouth:.35+.6*Math.abs(Math.sin(t*13)),lx:-.6,ly:-.5,rot:Math.sin(t*22)*.025}:{...look(p,790,1080)}});
  at(965+Math.sin(t*20)*9,1010,1,.12+Math.sin(t*24)*.06,()=>{limb([10,190,30,120,0,70],36,'#8d99ae');rr(-115,-95,230,160,8,'#fffdf3',8);txt('RECON-',0,-42,48,'#d8283f','Lucky');txt('TAGEM!',0,14,48,'#d8283f','Lucky');el(0,72,26,26,'#f3bd98',7)})})});
cut(E(2)+.12,t=>cam(1.08,560,990,()=>{deskBg(t);push(t,pe('sindico'),plaque,152,{x0:640})},0,t));
cut(pe('sindico')+.3,t=>{const q=S(3)-.12;if(t<q)cam(1.7,790,1190,()=>{crowd(t,{gone:p=>!p.arn,st:p=>({...look(p,790,1200),wide:1.15})});spark(790,1150,(t-pe('sindico')-.3)/.55)});
 else cam(1.75+(t-q)*.06,350,900,()=>{deskBg(t);cat(330,TY+30,1.12,t,{mouth:voice('G',t),lid:.5});table()})});
cut(E(3)+.2,t=>cam(1.05,540,960,()=>crowd(t,{gone:p=>!p.arn,st:p=>{const k=t-E(3)-.2;return{...look(p,790,1220),wide:1.18,worry:1,...(k>.95+p.x*.0003?{lx:0,ly:.1}:{})}}})));
cut(S(5)-.1,t=>cam(1.08,560,990,()=>{deskBg(t);push(t,pe('caneca'),mug,64,{slow:.9})}));
cut(S(6)-.12,t=>cam(1.08+pr(t,S(6),E(6))*.05,560,990,()=>{deskBg(t);push(t,pe('taxa'),bill,118,{slow:.6})}));
cut(S(7)-.1,t=>{const k=t-S(7);cam(1.06,540,960,()=>{crowd(t,{gone:p=>!p.arn,board:()=>{txt('TAXA: R$ 0,00',0,4,74,'#2e8b57','Lucky')},st:(p,i)=>({cry:1,arm:1,both:1,mouth:.5,jump:-Math.abs(Math.sin(t*8+i))*34})});
  for(let i=0;i<60;i++){const y=((rnd(i)*1900+k*(500+rnd(i+5)*350))%1950)-20;at(rnd(i+40)*1080,y,1,t*5+i,()=>{g.fillStyle=['#ffe14d','#e63950','#fff','#6ec6ff'][i%4];g.fillRect(-12,-8,24,16)})}})});
cut(S(8)-.12,t=>cam(1.08,560,990,()=>{deskBg(t);
  const d=['DOM','SEG','TER','QUA','QUI','SEX','SÁB'],q=ez(pr(t,pe('segunda')+.1,pe('segunda')+.4));rr(110,325,860,180,16,'#fffdf7',10);
  d.forEach((n,i)=>{if(i==1&&t>pe('segunda'))return;const x=mix(178+i*120,i>1?238+(i-1)*120:238,q);rr(x-52,360,104,110,12,i==1?'#d8283f':i%6?'#e8eef7':'#ffe6a3',6);txt(n,x,417,42,i==1?'#fff':INK)});spark(298,415,(t-pe('segunda'))/.5);
  push(t,pe('segunda'),mon,112,{slow:.6})}));
cut(S(9)-.12,t=>cam(1.0+pr(t,TH,S(10))*.0,540,960,()=>building(t),t>TH&&t<TH+.35?20*(1-(t-TH)/.35):0,t));
cut(S(10)-.1,t=>cam(1.6+pr(t,S(10),E(10))*.15,600,960,()=>building(t)));
cut(S(11)-.12,t=>cam(1.75+(t-S(11))*.07,350,900,()=>{deskBg(t);cat(330,TY+30,1.12,t,{mouth:voice('G',t),lid:.55});table()}));
cut(S(12)-.15,t=>{const k=t-S(12);cam(1.04,540,960,()=>{crowd(t,{gone:p=>!p.arn,st:(p,i)=>({angry:1,arm:t>S(13)-.1?back(pr(t,S(13)-.1+i*.03,S(13)+.15+i*.03)):0,smile:t>S(13)?1:0,ly:-.2}),board:()=>{txt('FORA, GATO!',0,-22,74,'#d8283f','Lucky');txt('abaixo-assinado',0,42,40,'#777')}});
  if(k<S(13)-S(12)-.1)at(690,1190,back(pr(k,.1,.4))*1.35,.06+Math.sin(t*5)*.03,petition);
  else R.forEach((p,i)=>{if(p.arn)return;const q=pr(t,S(13)-.05+i*.03,S(13)+.15+i*.03);if(q>.5)at(p.x+128*p.s,p.y-255*p.s,p.s,.35+Math.sin(t*9+i)*.15,()=>{rr(-8,-50,16,74,5,'#2850a8',5);poly([[-8,-50],[8,-50],[0,-70]],'#fff',5)})})})});
cut(S(14)-.12,t=>cam(1.12+pr(t,S(14),E(14))*.12,480,960,()=>{deskBg(t);const r=Math.sin((t-S(14))*7);cat(330,TY+30,1.12,t,{glasses:1,lx:.75+r*.25,ly:.6,lid:.3});table();at(640,TY-4,1.1,0,petition)}));
cut(S(15)-.12,t=>{const z=ez(pr(t,S(15),pe('papel')-.4));cam(mix(1.12,1.36,z),mix(560,590,z),mix(980,1030,z),()=>{deskBg(t);push(t,pe('papel'),petition,128,{slow:1.35,glasses:1,sc:1,look:1,lid:.35})})});
cut(pe('papel')+.32,t=>{if(t<S(16)-.12)cam(1.04+(t-pe('papel'))*.04,540,960,()=>{crowd(t,{gone:p=>p.own,board:()=>txt('...',0,-10,90),st:p=>({lx:Math.sin((t-pe('papel'))*7),wide:1.25,worry:1})});R.forEach(p=>{if(!p.own&&!p.arn)spark(p.x,p.y-60,(t-pe('papel')-.32)/.5)})});
 else cam(1.75+(t-S(16))*.06,350,900,()=>{deskBg(t);cat(330,TY+30,1.12,t,{mouth:voice('G',t),lid:.5});table()})});
cut(E(16)+.2,t=>{const k=pr(t,E(16)+.2,E(18));cam(mix(1.1,1.75,ez(k)),mix(540,340,ez(k)),mix(960,1130,ez(k)),()=>{const sa=t>S(18)-.1;crowd(t,{gone:p=>p.own,board:()=>txt('...',0,-10,90),st:p=>({mouth:voice('N',t),worry:1,wide:1.15,sweat:1,lx:sa?.5:0,ly:sa?.2:0})});
  if(sa){const q=back(pr(t,S(18)-.1,S(18)+.2));at(500,mix(1500,1130,q),1,.1+Math.sin(t*16)*.03,()=>{limb([-40,170,20,130,0,60],36,'#fff');rr(-80,-120,160,190,10,'#8e44ad',8);poly([[-80,-120],[80,-120],[70,-136],[-70,-136]],'#c39bd3',6);txt('SACHÊ',0,-78,42,'#ffe14d','Lucky');at(0,42,.21,0,()=>cat(0,0,1,0,{}));el(4,78,26,24,'#dfa577',7)})}})});
cut(E(18)+.18,t=>{if(t>pe('foto')-.27){g.fillStyle='#000';g.fillRect(0,0,W,H);return}
 const z=ez(pr(t,E(19)+.1,E(19)+1.2));cam(mix(1.02,1.36,z),mix(540,600,z),mix(960,1040,z),()=>{deskBg(t);
  const show=t<S(19)+1.95&&t<E(19)-.12;
  // alimentador ao fundo da mesa
  push(t,pe('foto'),photo,122,{slow:1.15,x0:640,sc:t<E(19)+.05?0.0001:back(pr(t,E(19)+.05,E(19)+.3)),look:t<E(19)-.1?0:1,lid:.5});
  if(t<E(19)+.05){const a=t<E(19)-.15?1:1-pr(t,E(19)-.15,E(19)+.05);at(660,TY-4,[a*back(pr(t,E(18)+.18,E(18)+.45)),a],0,()=>{rr(-105,-330,210,250,24,'#bfe6f5',9);g.fillStyle='#b5713d';g.fillRect(-98,-230,196,140);rr(-115,-366,230,46,14,'#e63950',8);rr(-110,-120,220,120,16,'#f4f1ea',9);txt('MIAU',0,-78,44,'#d8283f','Lucky');txt('3000',0,-34,40,INK,'Lucky');
    el(140,-16,74,18,'#e63950',8);for(let j=0;j<9;j++){const q=(t*2.2+j/9)%1;el(118+j%3*16,-70+q*50,8,7,'#8a5226',3)}el(140,-28,48,13,'#8a5226',5)})}})});

// ---------- legendas ----------
const CH=[];L.forEach((l,i)=>{const ws=l.t.split(' ');let cur=[],chunks=[];ws.forEach((w,j)=>{cur.push(w);const s=cur.join(' ');if(s.length>=11||/[.,?!]$/.test(w)&&s.length>5){chunks.push(cur);cur=[]}});if(cur.length){(cur.join('').length<5&&chunks.length)?chunks[chunks.length-1].push(...cur):chunks.push(cur)}
 const wt=w=>w.replace(/[^\p{L}]/gu,'').length+1.2+(/[,.]$/.test(w)?1.5:0),tot=ws.reduce((a,w)=>a+wt(w),0);let q=0;chunks.forEach((ch,ci)=>{const c0=q,wd=ch.map(w=>{const a=q;q+=wt(w);return{w,s:l.s+a/tot*l.d}});CH.push({who:l.w,wd,s:l.s+c0/tot*l.d-.03,e:ci==chunks.length-1?l.e+.12:l.s+q/tot*l.d-.03})})});
function subs(t){const k=CH.find(k=>t>=k.s&&t<k.e);if(!k)return;const G=k.who=='G',z0=92,cy=1480,pop=.82+.18*back(pr(t,k.s,k.s+.13));
 g.font=`${z0}px Lucky`;const sp=26,up=k.wd.map(w=>w.w.replace(/[.,]$/,'').toUpperCase());let lines=[[]],lw=0;
 up.forEach((w,i)=>{const m=g.measureText(w).width;if(lw&&lw+m>850){lines.push([]);lw=0}lines[lines.length-1].push([w,m,k.wd[i].s]);lw+=m+sp});
 at(540,cy,pop,G?-.02:0,()=>lines.forEach((ln,j)=>{const tw=ln.reduce((a,b)=>a+b[1]+sp,-sp);let x=-tw/2;const y=(j-(lines.length-1)/2)*102;g.textAlign='left';g.textBaseline='middle';g.lineJoin='round';
  ln.forEach(([w,m,s])=>{g.lineWidth=26;g.strokeStyle='#120a16';g.strokeText(w,x,y);x+=m+sp});x=-tw/2;ln.forEach(([w,m,s],n)=>{const nx=ln[n+1]?ln[n+1][2]:9e9;g.fillStyle=G?'#ff9f3f':t>=s&&t<nx?'#ffe14d':'#fff';g.fillText(w,x,y);x+=m+sp})}))}
window.draw=t=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;let f=cuts[0][1];for(const[a,h]of cuts)if(t>=a)f=h;f(t);subs(t)};
