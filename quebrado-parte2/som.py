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
def rodas(a,b,g=.13):
    d=b-a;put(fx,a,noise(d,60,500)*env(d,.4,.4)*(1+.5*np.sin(2*np.pi*4.5*tt(d))),g)
    for q in np.arange(a+.2,b-.2,.42):
        for k in(0,.13):put(fx,q+k,noise(.06,200,1400)*np.linspace(1,0,int(.06*SR)),.13)
sec(0,s('panela'),[Am,F,Dm],2.6,.09,.8)
sec(s('panela'),s('carroca')-.1,[F,Cc,G],2.3,.08,.6)
sec(s('carroca'),s('onda1')-.2,[Am,F,Dm,E],2.8,.09,.9,.7)
sec(s('onda1')-.1,wd('ondas',4),[Am,F,E],1.7,.12,1.4,.38)
sec(wd('ondas',4),s('merc'),[F,Cc,G],2,.09,1,.76)
sec(s('merc')-.1,s('arrep'),[Dm,Am,F],2.6,.07,.5)
sec(s('arrep'),s('dia74')-.3,[Am],3.4,.08,.6)
sec(s('dia74'),s('fome')-.2,[Dm,Am,F,E],2.7,.08,.5)
sec(s('fome'),s('mentiu'),[Am,Dm,E],2.6,.09,.9,.8)
sec(s('mentiu')-.05,s('tarde')-.1,[F,G,Am],1.5,.13,1.2)
sec(s('tarde'),D,[Am,F],1.5,.13,1.3,.45)
for t in(.02,wd('carroca',10),s('onda1'),s('ondas'),wd('ondas',2),s('mentiu')-.05,s('tarde')-.1,e('tarde')+.2):put(fx,t,boom(),.5)
for q in('gente','panela','carroca','raiva','mercador','ironia','dia74','regra'):put(fx,s(q)-.25,whoosh(),.2)
for q in(s('visao')-.3,wd('pedra',4)-.3,s('fome')-.35):put(fx,q,whoosh(.7,900,7000),.25);brilho(q+.2,.05)
brilho(s('rec2')+1);brilho(s('panela')+.9);quebra(s('visao')+1,.32)
rodas(s('carroca')-.1,wd('carroca',10));rodas(wd('ondas',4),e('ondas')+.3);rodas(s('dia74'),wd('dia74',5),.1)
t=wd('pedra',4)+.66
while t<s('raiva')-.1:quebra(t);t+=1
for i in range(8):put(fx,s('raiva')+i*.38,bell(nt(72+[0,3,7,10,12,15,19,22][i]),.7),.08)
for a,b in((s('onda1'),wd('ondas',4)),):
    d=b-a;put(fx,a,noise(d,60,420)*env(d,.2,.4)*(1+.5*np.sin(2*np.pi*23*tt(d))),.2)
    for q in np.arange(a+.3,wd('ondas',2),.31):put(fx,q+R.random()*.1,bell(1300+R.random()*1400,.35),.05)
brilho(s('lamina')+.25,.08,(69,76,81,85));put(fx,s('toca')+1.6,whoosh(1.4,500,6000),.25)
put(fx,s('fome')+.6,noise(1.4,900,5000)*np.exp(-tt(1.4)*2.5),.16);put(fx,s('regra')+.75,noise(.8,2500,9000)*np.exp(-tt(.8)*4),.2)
d=s('tarde')-wd('mentiu',3);put(fx,wd('mentiu',3),noise(d,80,700)*env(d,.3,.3),.16)
for i in range(3):
    for q in(0,.22):put(fx,s('arrep')+1.7+i*.8+q,boom(),.3-.1*(q>0))
for a,b in((0,s('panela')),(s('arrep'),s('fome')-.3)):d=b-a;put(fx,a,noise(d,150,900)*(.6+.4*np.sin(2*np.pi*.33*tt(d)))*env(d,.5,.5),.1)
k=int(.12*SR);a=np.convolve(np.abs(voz)[::48],np.ones(k//48)/(k//48),'same');du=np.interp(np.arange(N),np.arange(len(a))*48,np.clip(a*9,0,1))
m=voz*1.0+mus*(1-.45*du)*.9+fx*(1-.35*du);m=np.tanh(m*1.05);fo=int(.4*SR);m[-fo:]*=np.linspace(1,0,fo)
print('voz/fundo dB na fala:',round(20*np.log10(np.sqrt(np.mean(voz[du>.5]**2))/np.sqrt(np.mean((mus*.5+fx*.65)[du>.5]**2))),1))
sf.write(sys.argv[3],m/np.abs(m).max()*.95,SR)
