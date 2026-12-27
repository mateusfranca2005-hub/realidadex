# trilha + efeitos sintetizados + voz -> audio.wav
import json,sys,numpy as np,soundfile as sf
SR=48000;tl=json.load(open('tempo.json'));D=tl['dur'];N=int(D*SR);L={l['id']:l for l in tl['lines']};R=np.random.default_rng(7)
voz,_=sf.read(sys.argv[1]);riso,_=sf.read(sys.argv[2]);voz=np.pad(voz,(0,max(0,N-len(voz))))[:N]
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
s=lambda i:L[i]['t'];e=lambda i:L[i]['t']+L[i]['d']
sec(0,s('antes')-.4,[Am,F,E],3,.09,1,.75)
sec(s('antes')-.3,s('puxa')+.2,[Cc,G],1.4,.07,.4)
sec(s('puxa')+.3,s('dom'),[Am,F,Dm,E],2.4,.08,1,.6)
sec(s('dom'),s('remendo'),[F,G,Cc,G],1.6,.1,1.3,.4)
sec(s('remendo'),s('ri'),[Am,F],2.2,.06,.4)
sec(e('ri')+1.2,s('arrasta'),[Dm,Am],2.6,.07,.4)
sec(s('arrasta'),s('foiele'),[Am,F,Dm,E],2,.09,1,.5)
sec(s('verdade'),e('verdade'),[Dm],2,.07,.5)
sec(s('marca'),s('sem'),[Am,E],1.7,.1,1.3,.42)
sec(s('sem')-.2,s('quebrado'),[Am,F],2.2,.08,.6)
sec(s('quebrado'),D,[Am,F],1.8,.13,1.4,.45)
wd=lambda i,k:L[i]['words'][k]['t']
for t in(0,wd('hook1',6),wd('rei',4),s('quem')-.1,s('foiele'),e('foiele')+.05,s('quebrado')):put(fx,t,boom(),.16 if t==s('quem')-.1 else .55)
for t in(s('hook2'),s('hook3'),s('antes')-.55,s('rei')-.2,s('mapa')-.2,s('dom')-.25,s('povo')-.2,s('arrasta')-.2,s('passo')-.2,wd('verdade',1)-.15,s('joga')-.1):put(fx,t,whoosh(),.22)
for i in range(38):put(fx,s('hook2')+1.7*(i/38)**.8,noise(.035,1500,7000)*np.linspace(1,0,int(.035*SR)),.13)
t=tt(2.6);put(fx,s('puxa')+.15,np.sin(2*np.pi*(70*t+55*t*t))*env(2.6,.5,.3),.13);put(fx,s('puxa')+.15,noise(2.6,300,2500)*env(2.6,1.8,.3),.16)
for q in(.95,1.03):put(fx,wd('puxa',9)+q,boom(),.35)
put(fx,wd('rei',4),noise(2,60,420)*env(2,.2,.6)*(1+.5*np.sin(2*np.pi*23*tt(2))),.35)
for i in range(5):put(fx,s('mapa')+.25+i*.17,bell(150,.4),.13);put(fx,s('mapa')+.25+i*.17,boom(),.22)
for i,n in enumerate((72,76,79,84)):put(fx,s('dom')+i*.07,bell(440*2**((n-69)/12)),.09)
put(fx,s('lamina')+.33,bell(1650,1.8)+.6*bell(2480,1.8),.1);put(fx,s('lamina')+.3,whoosh(.4,2500,9000),.25)
put(fx,s('povo'),noise(2.9,350,1900)*env(2.9,.5,.7)*(1+.35*np.sin(2*np.pi*5*tt(2.9))),.12)
x=tt(.7);put(fx,s('remendo')+.75,np.sin(2*np.pi*(300*x-150*x*x))*np.exp(-x*3),.12)
for i,n in enumerate((76,79,83,88)):put(fx,s('xicara')+.5+i*.2,bell(440*2**((n-69)/12)),.07)
put(fx,e('ri')-.35,riso*env(len(riso)/SR+.0001,.1,1.2)[:len(riso)],.42)
off=wd('chama',7)+.25
d=off-s('chama')+.35;put(fx,s('chama')-.35,noise(d,80,700)*env(d,.3,.2),.12)
for i in range(22):put(fx,s('chama')-.3+R.random()*d,noise(.02,1500,8000)*np.linspace(1,0,int(.02*SR)),.12)
put(fx,off,noise(1.1,1200,6000)*np.exp(-tt(1.1)*4),.16);put(fx,off+.3,boom(),.3)
for i in range(6):put(fx,s('arrasta')+i*.36,boom(),.16)
for i in range(4):put(fx,s('passo')+.15+i*.38,boom(),.18)
for i in range(3):
    for q in(0,.22):put(fx,e('verdade')+.35+i*.95+q,boom(),.34-.12*(q>0))
h=wd('marca',3)+.1;put(fx,h,noise(1.3,2500,9000)*np.exp(-tt(1.3)*2.6),.3);put(fx,h,boom(),.5)
put(fx,s('joga')+.75,boom(),.6)
for a,b in((s('hook2'),s('antes')-.5),(s('joga'),D)):
    d=b-a;w=noise(d,150,900)*(.6+.4*np.sin(2*np.pi*.33*tt(d)))*env(d,.5,.5);put(fx,a,w,.13)
k=int(.12*SR);a=np.convolve(np.abs(voz)[::48],np.ones(k//48)/(k//48),'same');du=np.interp(np.arange(N),np.arange(len(a))*48,np.clip(a*9,0,1))
m=voz*1.0+mus*(1-.45*du)*.9+fx*(1-.35*du);m=np.tanh(m*1.05);fo=int(.4*SR);m[-fo:]*=np.linspace(1,0,fo)
print('voz/fundo dB na fala:',round(20*np.log10(np.sqrt(np.mean(voz[du>.5]**2))/np.sqrt(np.mean((mus*.5+fx*.65)[du>.5]**2))),1))
sf.write(sys.argv[3],m/np.abs(m).max()*.95,SR)
