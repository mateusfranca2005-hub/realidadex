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
sec(0,s('cid')-.05,[Am,F,Cc,G],1.8,.1,1,.6)
sec(s('cid'),s('inutil')-.2,[Dm,E],1.6,.12,1.3,.4)
sec(s('inutil')-.1,s('humi0')-.1,[Cc,F],2.6,.07,.5)
sec(s('humi0'),s('missao')-.2,[Am,F,Dm],2,.08,.5)
sec(s('missao')-.1,s('monstro'),[Am],2,.09,.7,.9)
sec(s('monstro'),s('atk')-.1,[Dm,E,Am],1.9,.12,1.3,.48)
sec(s('atk'),s('vez')-.2,[Am,F],1.7,.13,1.4,.36)
sec(s('vez')-.1,s('nao')-.1,[F,G],2.2,.1,.9)
sec(s('nao'),s('evo')-.1,[Am,F],1.2,.11,1.1,.45)
sec(s('evo')-.1,e('evo2')+.2,[Am,F,G],1.5,.15,1.5,.36)
sec(e('evo2')+1.3,s('dia'),[Am],2,.07,.4)
sec(s('dia')-.1,e('fim2'),[Dm,F,E],1.8,.12,1.2,.45)
sec(e('fim2')+.1,D,[Am,F],2,.15,1.5,.42)
for q in(.02,s('fogo')-.05,s('cid')+1.5,s('monstro'),s('desc'),s('evo2')-.05,s('dia')-.1,s('fim2')-.08,e('fim2')+.15):put(fx,q,boom(),.5)
for q in('mundo','tempo','inutil','copiar','acred','missao','fug','fiquei','nao','dia'):put(fx,s(q)-.25,whoosh(),.2)
brilho(wd('mundo',2)+.1,.07);fogo(s('fogo')-.05,1.7,.24)
for i in range(6):put(fx,s('tempo')+i*.28,bell(1900 if i%2 else 1500,.12),.1)
sobe(s('cid'),1.45,.12);put(fx,s('cid')+1.5,noise(1.6,50,900)*np.exp(-tt(1.6)*2),.5)
fogo(s('copiar'),.5,.15);x=tt(.5);put(fx,s('copiar')+.65,np.sin(2*np.pi*(320*x-220*x*x))*np.exp(-x*4),.13)
ri,_=sf.read(sys.argv[4]);n=min(len(ri),int(2.2*SR));put(fx,s('acred')+.3,ri[:n]*env(n/SR+1e-6,.1,.9)[:n],.3);put(fx,s('humi')+1.3,ri[:n]*env(n/SR+1e-6,.1,.9)[:n],.17)
put(fx,s('humi0')+.85,boom(),.6);put(fx,s('humi0')+.85,whoosh(.2,900,5000),.3);put(fx,s('humi0')+1.6,boom(),.35)
for i in range(6):put(fx,s('missao')+i*.3,boom(),.08)
rugido(s('monstro')-.35,.85,.3);rugido(s('fug')-.1,1.1,.26);put(fx,e('monstro')+.03,boom(),.4)
for i in range(3):
    for k in(0,.22):put(fx,e('fiquei')+.1+i*.55+k,boom(),.34-.1*(k>0))
rugido(s('atk'),1.2,.3);put(fx,s('atk')+.75,whoosh(.4,300,4000),.35)
put(fx,s('corpo'),boom(),.6);put(fx,s('corpo'),noise(1,1500,9000)*np.exp(-tt(1)*5),.22);brilho(s('corpo')+.05,.08,(64,71,76,83))
for i in range(5):zap(s('corpo')+.2+i*.3)
sobe(e('corpo')+.35,1.15,.13);put(fx,s('vez')+.85,bell(980,1.6)+.6*bell(1470,1.6),.12)
for i in range(6):zap(s('desc')+i*.42,.35,.1)
for i,q in enumerate((0,.35,.7,1.05)):put(fx,s('nao')+q,bell(nt(69+i*4),1),.1)
sobe(s('nao')+1.1,1.1,.1);sobe(s('evo')-.1,.6,.12);feixe(s('evo')+.5,s('evo2')-s('evo')-.5,.2);feixe(s('evo2')-.05,e('evo2')-s('evo2')+.2,.3)
put(fx,e('evo2')+.1,noise(2.2,35,700)*np.exp(-tt(2.2)*1.5),.75);put(fx,e('evo2')+.1,boom(),.8);rugido(e('evo2')+.12,.9,.2)
for i in range(3):put(fx,s('dia')+i*.42,np.sin(2*np.pi*(620+160*np.sin(2*np.pi*2.4*tt(.42)))*tt(.42))*env(.42,.05,.05),.05)
for i in range(9):put(fx,wd('fim',3)-.05+i*.1,bell(1100,.15),.06)
sobe(s('fim2')-.5,.42,.1)
k=int(.12*SR);a=np.convolve(np.abs(voz)[::48],np.ones(k//48)/(k//48),'same');du=np.interp(np.arange(N),np.arange(len(a))*48,np.clip(a*9,0,1))
m=voz*1.0+mus*(1-.62*du)*.9+fx*(1-.62*du);m=np.tanh(m*1.05);fo=int(.4*SR);m[-fo:]*=np.linspace(1,0,fo)
print('voz/fundo dB na fala:',round(20*np.log10(np.sqrt(np.mean(voz[du>.5]**2))/np.sqrt(np.mean((mus*.34+fx*.38)[du>.5]**2))),1))
sf.write(sys.argv[3],m/np.abs(m).max()*.95,SR)
