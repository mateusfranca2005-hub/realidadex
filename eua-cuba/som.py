# trilha e efeitos sintetizados + narracao -> audio.wav
import json,numpy as np,soundfile as sf
SR=48000;tl=json.load(open('tempo.json'));D=tl['dur'];N=int(D*SR);S=tl['sc'];R=np.random.default_rng(3)
v,_=sf.read('will.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];mus=np.zeros(N);fx=np.zeros(N)
tt=lambda d:np.arange(int(d*SR))/SR
def put(b,t,x,g=1):
    i=max(0,int(t*SR));x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
def band(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(F/(1+(f/hi)**4)*(1-1/(1+(f/lo)**4)),len(x))
def noise(d,lo,hi):x=band(R.standard_normal(int(d*SR)),lo,hi);return x/abs(x).max()
def env(d,a,r):t=tt(d);return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
def boom(t,g=.5):x=tt(2.2);put(fx,t,np.sin(2*np.pi*(36*x+5*(1-np.exp(-x*12))))*np.exp(-x*2.4)+.35*noise(2.2,40,700)*np.exp(-x*7),g)
def whoosh(t,d=.6,g=.16):x=tt(d);put(fx,t-d*.6,noise(d,300,4000)*np.sin(np.pi*x/d)**2,g)
def riser(t,d,g=.13):x=tt(d);put(fx,t,(np.sin(2*np.pi*(70*x+170*x*x/d))*.5+noise(d,400,6000))*(x/d)**2,g)
def bip(t,f=1250,g=.05):x=tt(.09);put(fx,t,np.sin(2*np.pi*f*x)*env(.09,.004,.05),g)
def heart(t,g=.42):
    for o,k in((0,1),(.21,.7)):x=tt(.35);put(fx,t+o,np.sin(2*np.pi*(46*x+3*(1-np.exp(-x*30))))*np.exp(-x*13),g*k)
def rumble(t,d,g=.12):put(fx,t,noise(d,35,260)*env(d,.4,.6),g)
nt=lambda n:440*2**((n-69)/12)
def pad(n,d):
    t=tt(d+1.2);x=0
    for m in n:
        for dt in(-.17,.13):
            for k in range(1,7):x=x+np.sin(2*np.pi*(nt(m)+dt)*k*t+R.random()*6)/k**1.7
    return x*env(d+1.2,1.0,1.1)/len(n)
B=60/96;ch=[[38,50,53,57],[34,46,53,58],[43,50,55,58],[33,45,52,57]];t=0;i=0
quiet=(S['pergunta']-.1,S['nuclear']+3.4)
while t<D-2.6:
    d=B*8;put(mus,t,pad(ch[i%4],d),.075)
    for q in range(16):
        u=t+q*B/2
        if quiet[0]<u<quiet[1] or u<S['imagine']-.2 or u>81.8:continue
        inten=.5 if u<S['crise'] else 1;x=tt(.28);n=ch[i%4][0]+12+(12 if q%8==6 else 0);y=sum(np.sin(2*np.pi*nt(n)*k*x)/k for k in range(1,6))*np.exp(-x*12);put(mus,u,y,.05*inten)
        if q%4==0 and inten==1:x=tt(.5);put(mus,u,np.sin(2*np.pi*(48*x+7*(1-np.exp(-x*28))))*np.exp(-x*8),.24)
        if q%2==1:x=tt(.06);put(mus,u,noise(.06,5000,12000)*np.exp(-x*60),.018*inten)
    t+=d;i+=1
boom(0,.6)
for k in S:
    if k!='titulo':whoosh(S[k]-.1)
for k in('crise','mobiliza','emergencia','perigo','russia','china','comercio','mundo','final'):boom(S[k]-.12,.42)
boom(S['crise']+2.58,.7);riser(S['imagine']+2.9,2.5,.1);rumble(S['crise']+2.6,3.9,.16)
for k in range(5):bip(S['imagine']+2.6+k*.13)
rumble(S['mobiliza']+1.8,2,.12);x=tt(2);put(fx,S['mobiliza']+1.8,noise(2,250,2600)*np.sin(np.pi*x/2)**2,.13)
x=tt(5);f=430+190*np.sin(2*np.pi*.4*x-1.5);put(fx,S['emergencia']+.1,band(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),250,1500)*env(5,.5,1.6),.035)
for k in range(10):bip(S['emergencia']+2.9+k*.09,900,.035)
for k in range(7):bip(S['latina']+.8+k*.14,760+k*40,.045)
for k in range(3):boom(S['comercio']+1.7+k*.15,.22)
x=tt(2.3);put(fx,S['mercados'],np.sin(2*np.pi*(520*x-85*x*x))*env(2.3,.1,.3),.022)
put(fx,S['pessoas'],noise(6,180,900)*env(6,1,1.2),.035)
for k in range(8):heart(S['pergunta']+k*.82)
riser(S['nuclear']+.9,2.45,.17);boom(S['nuclear']+3.33,.8);rumble(S['nuclear']+3.3,4.2,.2)
for k in range(5):x=tt(.4);put(fx,S['nuclear']+3.5+k*.8,np.sign(np.sin(2*np.pi*560*x))*env(.4,.02,.1),.022)
riser(S['mundo'],2.2,.07);riser(79.7,2.2,.15);boom(81.95,.85)
h=960;e=np.sqrt(np.convolve(v**2,np.ones(h)/h,'same'));voz=v/np.sqrt(np.mean(v[e>.02]**2))*.14
duck=1-.45*np.clip(np.convolve(e>.012,np.ones(9600)/9600,'same')*1.5,0,1)
bed=(mus+fx)*duck;fade=np.clip((D-np.arange(N)/SR)/1.2,0,1);w=int(.013*SR)
Lc=voz+bed*fade;Rc=voz+(mus*.93+fx)*duck*fade;Rc=Rc*.0+voz+np.r_[np.zeros(w),(bed*fade)[:-w]]*.35+bed*fade*.65
out=np.tanh(np.stack([Lc,Rc],1)*1.15);sf.write('mix.wav',out,SR)
a=e>.02;print('voz/fundo dB',round(20*np.log10(np.sqrt(np.mean(voz[a]**2))/np.sqrt(np.mean(bed[a]**2))),1))
