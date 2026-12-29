// roteador de cenas, câmera e legendas
let TL,SH=[],WD=[],GR=[];
const ln=id=>TL.lines.find(l=>l.id===id),wt=(id,i)=>ln(id).words[i].t;
const talk=(id,T)=>{const l=ln(id),i=Math.floor((T-l.t)*30);return i>=0&&i<l.env.length?l.env[i]:undefined};
const P=person;
const add=(t,f,o={})=>SH.push({t,f,...o});
function setup(tl){TL=tl;cenas();SH.sort((a,b)=>a.t-b.t);SH.forEach((s,i)=>s.d=(SH[i+1]?SH[i+1].t:TL.dur)-s.t);
// legendas em grupos de até 2 palavras
const mc=document.createElement('canvas').getContext('2d');mc.font='100px AB';const w=s=>mc.measureText(s.toUpperCase()).width;
for(const l of TL.lines){if(/^tit/.test(l.id))continue;let g=null;for(const q of l.words){const last=g&&g.w[g.w.length-1].w;if(g&&g.w.length<2&&!/[.,:?!]$/.test(last)&&w(last)+w(q.w)<780)g.w.push(q);else{g={w:[q],t:q.t,l};GR.push(g)}g.e=q.e}}
GR.forEach((g,i)=>{const n=GR[i+1];g.end=Math.min(n?n.t:1e9,g.e+.35)})}
function caption(c,T){const g=GR.find(g=>T>=g.t&&T<g.end);if(!g)return;c.save();c.font='100px AB';c.textAlign='left';c.lineJoin='round';const ws=g.w.map(q=>q.w.toUpperCase()),m=ws.map(s=>c.measureText(s).width),gap=38;let tot=m.reduce((a,b)=>a+b)+gap*(m.length-1);const z=Math.min(1,860/tot)*lerp(.82,1,back((T-g.t)/.13));c.translate(530,1490);c.scale(z,z);let x=-tot/2;
 ws.forEach((s,i)=>{c.lineWidth=40;c.strokeStyle='#000';c.strokeText(s,x,0);c.strokeText(s,x,7);x+=m[i]+gap});x=-tot/2;ws.forEach((s,i)=>{const on=T>=g.w[i].t&&(!g.w[i+1]||T<g.w[i+1].t);c.fillStyle=on?'#ffdf2e':'#fff';c.fillText(s,x,0);x+=m[i]+gap});c.restore()}
let VG;function draw(c,T){let i=SH.length-1;while(i&&SH[i].t>T)i--;const s=SH[i],u=T-s.t,q=cl(u/s.d),e=q*q*(3-2*q)*.4+q*.6;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
 let k=(s.shake||0)*4;const ht=s.hitAt?s.hitAt():s.t+(s.hit===1?0:s.hit||0);if((s.hit||s.hitAt)&&T>=ht)k+=26*Math.exp(-(T-ht)*9);
 cam(c,lerp(...s.z,e),lerp(s.p[0],s.p[2],e)+S(T*61)*k,lerp(s.p[1],s.p[3],e)+C(T*53)*k,0,c=>s.f(c,u,s.d,T));
 if(!VG){VG=c.createRadialGradient(540,860,620,540,900,1300);VG.addColorStop(0,'rgba(8,4,18,0)');VG.addColorStop(1,'rgba(8,4,18,.72)')}c.fillStyle=VG;c.fillRect(0,0,W,H);
 if(s.flash&&u<.3)full(c,'#fff',s.flash*(1-u/.3));if((s.hitAt)&&T>=ht&&T<ht+.2)full(c,'#ffd9a0',.9*(1-(T-ht)/.2));if(s.fade&&u<.35)full(c,'#000',1-u/.35);
 if(T>TL.dur-.35)full(c,'#000',(T-TL.dur+.35)/.35);if(s.over)s.over(c,u);caption(c,T)}
