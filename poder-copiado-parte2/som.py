# uso: som.py voz.wav tempo.json audio.wav
import json,sys,numpy as np,soundfile as sf
SR=48000;tl=json.load(open(sys.argv[2]));D=tl['dur'];N=int(D*SR);L={l['id']:l for l in tl['lines']};R=np.random.default_rng(7)
voz,_=sf.read(sys.argv[1]);voz=np.pad(voz,(0,max(0,N-len(voz))))[:N]
mus=np.zeros(N);fx=np.zeros(N)
def band(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(F/(1+(f/hi)**4)*(1-1/(1+(f/max(lo,1))**4)),len(x))
def put(b,t,x,g=1):
    i=max(0,int(t*SR));x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
tt=lambda d:np.arange(int(d*SR))/SR
def noise(d,lo,hi):x=band(R.standard_normal(int(d*SR)),lo,hi);return x/np.abs(x).max()
def env(d,a,r):t=tt(d);return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
def boom(g=1):t=tt(1.3);return g*(np.sin(2*np.pi*(38*t+18*(1-np.exp(-t*9))))*np.exp(-t*4)+.25*noise(1.3,40,900)*np.exp(-t*14))
def whoosh(d=.45,lo=400,hi=3500):t=tt(d);return noise(d,lo,hi)*np.sin(np.pi*t/d)**2
def bell(f,d=1.6):t=tt(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(3+k*1.6))/k for k in(1,2.01,3.02,5.4))
def pad(n,d,b=1):
    t=tt(d+.8);x=0
    for m in n:
        f=440*2**((m-69)/12)
        for dt in(-.12,.1):
            for k in range(1,6):x=x+np.sin(2*np.pi*(f+dt)*k*t+R.random()*6)/k**(2.2-b*.5)
    return x*env(d+.8,.7,.8)/len(n)
def sec(a,b,ch,st,g,b1=1,pulse=0):
    t=a;i=0
    while t<b-.1:
        d=min(st,b-t);put(mus,t,pad(ch[i%len(ch)],d,b1),g);
        if pulse:
            for q in np.arange(0,d,pulse):
                x=tt(.4);put(mus,t+q,np.sin(2*np.pi*(52*x+6*(1-np.exp(-x*30))))*np.exp(-x*11),.5*g/.09)
        t+=st;i+=1
Am,F,Cc,G,Dm,E=[45,57,60,64],[41,53,57,60],[48,55,60,64],[43,55,59,62],[38,53,57,62],[40,52,56,59]
s=lambda i:L[i]['t'];e=lambda i:L[i]['t']+L[i]['d'];wd=lambda i,k:L[i]['words'][k]['t'];nt=lambda n:440*2**((n-69)/12)
def brilho(t,g=.07,ns=(76,79,83,88)):
    for i,n in enumerate(ns):put(fx,t+i*.12,bell(nt(n)),g)
def quebra(t,g=.3):put(fx,t,noise(.5,1800,9000)*np.exp(-tt(.5)*12),g);put(fx,t,bell(310,.5)+.7*bell(733,.5),g*.45);put(fx,t,boom(),g)
def fogo(t,d,g=.2):put(fx,t,noise(d,90,1100)*env(d,.1,.3),g)
def zap(t,d=.35,g=.14):put(fx,t,noise(d,1800,9000)*np.exp(-tt(d)*7)*(np.sin(2*np.pi*47*tt(d))>0),g)
def rugido(t,d=1.4,g=.4):
    x=tt(d);f=62-14*x/d+6*np.sin(2*np.pi*5*x);q=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR));y=band(q+.8*R.standard_normal(len(x)),45,620);put(fx,t,y/np.abs(y).max()*env(d,.12,.6)*(1+.4*np.sin(2*np.pi*27*x)),g)
def sobe(t,d,g=.13):x=tt(d);put(fx,t,np.sin(2*np.pi*(90*x+240*x*x/d))*env(d,d*.8,.05)+.8*noise(d,500,5000)*env(d,d*.9,.05),g)
def feixe(t,d,g=.3):x=tt(d);put(fx,t,(np.sign(np.sin(2*np.pi*70*x))*.35+noise(d,120,2600))*env(d,.06,.2),g)
def risada(d,g,t,n=8):
    m=np.zeros(int(d*SR))
    for v in range(n):
        f0=R.uniform(115,270);x=tt(d);per=R.uniform(.17,.23);p=(x+R.random()*per)%per/per;f=f0*(1.12-.25*p)*(1+.05*np.sin(x*3+v))
        voz_=2*((np.cumsum(f)/SR)%1)-1;y=voz_*np.clip(p*12,0,1)*np.exp(-p*3.2)+.35*R.standard_normal(len(x))*np.exp(-p*14)
        k=R.uniform(.92,1.15);m+=band(y,620*k,900*k)+.7*band(y,1100*k,1450*k)+.25*band(y,2400*k,3000*k)
    put(fx,t,m/np.abs(m).max()*env(d,.15,.5),g)
def bip(t,f=1200,d=.09,g=.09):put(fx,t,np.sin(2*np.pi*f*tt(d))*env(d,.005,.05),g)
def janela(t,g=.1):bip(t,880,.08,g);bip(t+.09,1320,.14,g);put(fx,t,whoosh(.3,1500,8000),g)
def alarme(t,n,g=.09):
    for i in range(n):x=tt(.22);put(fx,t+i*.44,(np.sign(np.sin(2*np.pi*740*x))*.4+np.sin(2*np.pi*740*x))*env(.22,.01,.04),g);put(fx,t+i*.44+.22,np.sin(2*np.pi*560*x)*env(.22,.01,.04),g)
def soco(t,g=.4):put(fx,t,boom(),g);put(fx,t,noise(.12,700,6000)*np.exp(-tt(.12)*30),g*.6)
def zum(t,d=.3,g=.25):put(fx,t,whoosh(d,900,7000),g)
sec(0,s('parte')-.1,[Am,F],1.9,.1,.9,.6)
sec(s('parte')-.08,s('humi')-.15,[Dm],1.6,.15,1.5,.4)
sec(s('humi')-.1,s('sobre')-.1,[Am,F,Dm],1.8,.08,.6)
sec(s('sobre')-.1,e('sobre')+.2,[Dm,E,Am],1.5,.11,1.1,.5)
sec(s('noite')-.15,s('garoto')+.1,[Am],1.4,.06,.3)
sec(s('garoto')+.1,s('bola')-.1,[Dm,E],1.4,.11,1.1,.5)
sec(s('bola')-.1,e('cons')+.05,[Am,F,E],1.6,.13,1.4,.36)
sec(s('morrer')-.1,s('hab1')-.15,[Am,F],2.2,.07,.3)
sec(s('hab1')-.1,s('chamas')-.1,[F],1.6,.11,.9,.4)
sec(s('chamas')-.05,s('estr')-.15,[Am,F,G],1.4,.15,1.5,.36)
sec(s('estr')-.1,s('outros')-.15,[Dm],2.4,.08,.6)
sec(s('outros')-.1,s('melh')-.1,[Cc,F],2.1,.08,.6,.6)
sec(s('melh')-.1,e('melh')+.3,[Am,F,G],1.5,.13,1.4,.4)
sec(s('seg')-.15,s('rir')-.1,[Cc,G],1.7,.08,.6,.6)
sec(s('rir')-.1,s('forte')-.1,[F,Dm],2.2,.07,.6)
sec(s('forte')-.1,s('veloc')-.1,[Dm,E,Am],2.1,.11,1.1,.5)
sec(s('veloc')-.05,s('antes')-.1,[Am,F],2.1,.14,1.4,.34)
sec(s('antes')-.1,s('hab2')-.1,[Dm],2.2,.07,.4)
sec(s('hab2')-.1,s('acomp')-.1,[F],1.8,.12,1.1,.4)
sec(s('acomp')-.1,e('acomp')+1.0,[Am,F,G],1.6,.15,1.5,.32)
sec(s('entao')-.1,s('aten')-.1,[Dm],2.6,.07,.5)
sec(s('aten')-.05,s('mom')-.2,[Dm,E,Am],2.1,.12,1.3,.44)
sec(s('mom')-.1,s('matem')-.1,[Am,E],2.2,.1,.8,.9)
sec(s('matem')-.1,e('matem'),[Dm,E],1.4,.14,1.5,.36)
sec(e('matem')+.1,D,[Am,F],2,.15,1.5,.42)
for q in(.02,s('parte')-.05,wd('sobre',7),wd('garoto',5),s('hab1')-.05,s('chamas')-.03,wd('melh',5),wd('forte',7),s('veloc')-.05,wd('atras',2),s('hab2')-.05,s('aten')-.03,s('proib')-.03,wd('dir',4),s('matem')-.08,e('matem')+.12):put(fx,q,boom(),.5)
for q in('poder','humi','cond','noite','bola','tinha','estr','outros','melh','seg','arena','rir','forte','rara','antes','silen','mom','dir'):put(fx,s(q)-.25,whoosh(),.18)
for i in range(3):zap(.1+i*.35)
risada(1.9,.2,s('poder'));fogo(s('poder')+.1,.5,.13);x=tt(.5);put(fx,s('poder')+1.2,np.sin(2*np.pi*(320*x-220*x*x))*np.exp(-x*4),.13)
risada(1.8,.17,s('humi'));janela(s('cond')+.1);brilho(s('cond')+1.3,.05)
feixe(s('sobre')+.35,2.0,.17)
for i in range(4):soco(s('sobre')+.4+i*.45,.22);put(fx,wd('sobre',7)+i*.36+.45,bell(nt(69+i*4),1),.09)
fogo(s('garoto')+.25,1.4,.2);fogo(wd('garoto',5),1.2,.28);fogo(s('bola'),e('bola')-s('bola')+.4,.28);sobe(s('bola'),1.1,.12);zum(wd('bola',5),.6,.3)
for i in range(6):put(fx,s('fugir')+i*.17,boom(),.12)
fogo(s('fugir')-.1,e('cons')-s('fugir')+.1,.3);sobe(s('cons'),.95,.13)
put(fx,e('cons')+.08,boom(),1);put(fx,e('cons')+.08,noise(2.4,35,800)*np.exp(-tt(2.4)*1.5),.8);soco(e('cons')+.08,.6);fogo(s('morrer')-.1,2,.13)
for i in range(3):
    for k_ in(0,.22):put(fx,s('morrer')+.1+i*.7+k_,boom(),.3-.1*(k_>0))
janela(s('msg')+.75,.12)
for i in range(4):bip(s('msg')+1.2+i*.3,1500,.05,.05)
janela(s('hab1')-.05,.12)
for i in range(12):bip(s('hab1')+.1+i*.085,700+i*70,.05,.05)
fogo(s('chamas')-.03,1.9,.42);brilho(s('chamas'),.08,(69,76,81,88));fogo(s('tinha'),1.4,.13)
for i in range(5):zap(s('estr')+.8+i*.22,.3,.12)
brilho(s('estr')+.75,.07)
for i in range(6):soco(s('outros')+i*.68,.16)
for i in range(9):bip(s('melh')+i*.167,600+i*90,.1,.08)
for i in range(7):put(fx,wd('melh',5)+i*.38,bell(nt(69+(i*3)%12),.9),.08)
for i in range(4):zap(wd('melh',5)+i*.6,.3,.09)
risada(3.0,.27,s('rir')+.05,11);risada(2.2,.15,wd('rir',5)+.8)
zum(s('forte')+.1,.6,.2);put(fx,wd('forte',7)+.2,boom(),.6);zap(wd('forte',7)+.2,.4,.14)
for i in range(5):put(fx,s('rara')+.3+i*.3,bell(nt(76+i*2),.9),.09)
put(fx,s('rara')+1.8,boom(),.4)
for i in range(6):zum(s('veloc')+i*.27,.26,.27);zap(s('veloc')+i*.27,.2,.09)
zum(s('atras')+.28,.4,.4);zap(wd('atras',2),.5,.15);sobe(s('antes')+.2,1.75,.12)
janela(s('hab2')-.05,.13);brilho(s('hab2'),.08,(69,76,81,88))
t=wd('acomp',3)-.05
while t<e('acomp')+.05:soco(t,.36);zum(t+.22,.22,.26);t+=1/2.4
for i in range(4):soco(e('acomp')+.05+i*.25,.42);zum(e('acomp')+.17+i*.25,.15,.25)
put(fx,e('acomp')+1.0,boom(),.9);put(fx,e('acomp')+1.0,noise(1.4,60,1500)*np.exp(-tt(1.4)*3),.5)
for i in range(3):bip(s('silen')+.3+i*.35,420,.08,.06)
for i in range(6):zap(s('entao')+i*.4,.25,.07)
janela(s('msg2')+.15,.12);alarme(s('aten')-.03,2,.11);alarme(s('proib'),4,.08)
for k_ in(0,2,4,5):put(fx,wd('voce',k_)-.02,boom(),.35);bip(wd('voce',k_)-.02,900,.07,.06)
for i in range(3):
    for k_ in(0,.22):put(fx,e('voce')+.08+i*.5+k_,boom(),.3-.1*(k_>0)) if e('voce')+.08+i*.5<s('mom')-.1 else None
soco(wd('dir',4),.5);put(fx,wd('dir',4)+.1,noise(.5,900,6000)*env(.5,.02,.4),.1)
for i in range(4):zum(wd('matem',3)+i*.12,.25,.2)
alarme(e('matem')+.4,3,.035)
k=int(.12*SR);a=np.convolve(np.abs(voz)[::48],np.ones(k//48)/(k//48),'same');du=np.interp(np.arange(N),np.arange(len(a))*48,np.clip(a*9,0,1))
m=voz*1.0+mus*(1-.62*du)*.9+fx*(1-.62*du);m=np.tanh(m*1.05);fo=int(.4*SR);m[-fo:]*=np.linspace(1,0,fo)
print('voz/fundo dB na fala:',round(20*np.log10(np.sqrt(np.mean(voz[du>.5]**2))/np.sqrt(np.mean((mus*.34+fx*.38)[du>.5]**2))),1))
sf.write(sys.argv[3],m/np.abs(m).max()*.95,SR)
