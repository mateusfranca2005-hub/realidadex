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
def coracao(t,n,g=.32,p=.7):
    for i in range(n):
        for k_ in(0,.22):put(fx,t+i*p+k_,boom(),g-.1*(k_>0))
def vidro(t,g=.3):
    put(fx,t,noise(.9,2500,11000)*np.exp(-tt(.9)*6),g)
    for i in range(9):put(fx,t+.03+R.random()*.4,bell(R.uniform(1800,4200),.4),g*.12)
def triste(t,ns,p=.42,g=.09):
    for i,n in enumerate(ns):put(fx,t+i*p,bell(nt(n),1.8),g)
sec(0,s('cid')-.15,[Dm,E],1.9,.14,1.4,.42)
sec(s('cid')-.12,s('per')-.05,[Am,F,Dm],2.1,.09,.8,.6)
sec(s('per')-.05,s('cac')-.1,[E],2.8,.1,1)
sec(s('cac')-.1,s('algo')-.1,[Dm,F,E],1.5,.14,1.4,.34)
sec(s('algo')-.1,s('ami')-.1,[Dm],2,.09,.8)
sec(s('ami')-.05,e('ami')+.2,[F],1.3,.08,.3)
sec(e('ami')+.25,s('que')-.1,[Am],2.4,.07,.3)
sec(s('que')-.1,wd('que',6),[F,Dm],1.8,.08,.5)
sec(wd('que',6)+.8,s('tod')-.1,[Dm],2.5,.09,.8)
sec(s('tod')-.1,s('des')-.05,[Am,F],1.4,.12,1.2,.45)
sec(s('des')-.05,s('mas')-.15,[Am,F,G],1.2,.16,1.6,.3)
sec(s('mas')-.05,s('era')-.1,[Dm],2,.05,.3)
sec(s('era')-.08,s('voz')-.15,[Dm,F,E],1.7,.15,1.5,.4)
sec(s('voz')-.1,s('olh')-.15,[[38,41,45,50],[37,40,44,49]],2.4,.11,.9)
sec(s('olh')-.1,s('ago')-.05,[Dm,E],1.8,.11,1.1,.6)
sec(s('ago')-.05,e('ago')+.5,[Am,F],1.4,.15,1.5,.36)
sec(e('ago')+.55,D,[Am,F,Dm],1.8,.16,1.6,.36)
for q in(.02,s('tit2')-.05,s('tit3')-.03,s('per')+.72,s('isa')+.67,wd('que',6)+.02,s('des')-.04,s('era')-.05,s('cha')-.05,s('fin')-.05,wd('desp',3)-.05,s('mon')-.05,D-4):put(fx,q,boom(),.55)
for q in('cid','diz','cac','conf','algo','vi','tre','tod','mas','ceu','voz','olh'):put(fx,s(q)-.25,whoosh(),.18)
for i in range(4):zap(.2+i*.8,.35,.12)
fogo(s('cid'),2.2,.1)
for i in range(3):put(fx,s('cid')+i*.7,noise(.5,250,1100)*env(.5,.08,.3),.1)
janela(s('diz')+.05,.08);sobe(s('per')+.2,.5,.08);soco(s('per')+.72,.5)
for i in range(11):put(fx,s('cac')+i*.18,boom(),.12)
alarme(s('cac'),4,.045)
fogo(s('conf')-.05,2,.26)
for i in range(6):soco(s('conf')+.1+i*.32,.28)
sobe(s('algo')-.05,1.5,.13);coracao(s('algo'),2)
feixe(s('isa')+.07,1.1,.26);soco(s('isa')+.67,.7);put(fx,s('isa')+.67,noise(1.6,60,3000)*np.exp(-tt(1.6)*3),.45)
triste(s('ami'),(81,84,88,84),.27,.09);put(fx,e('ami')+.3,whoosh(.9,200,1500),.2);put(fx,e('ami')+1.12,boom(),.6)
triste(e('ami')+.5,(76,72,69),.4,.08);triste(s('vi')+.1,(76,72,69,68),.42,.09)
coracao(s('que')-.05,3,.34,.75);sobe(wd('que',6)-.55,.55,.1);vidro(wd('que',6)+.02,.42)
coracao(wd('que',6)+.75,2,.3);put(fx,s('tre')-.1,noise(1.8,30,160)*env(1.8,.8,.4),.4)
for i in range(8):put(fx,s('tod')+i*.2,bell(nt(69+(i*3)%14),.9),.08);zap(s('tod')+i*.25,.2,.05)
fogo(s('des')-.05,2.6,.36);feixe(s('des')-.05,2.3,.14)
for i in range(9):zap(s('des')+i*.3,.35,.13);bip(s('des')+i*.28,1900 if i%2 else 1500,.1,.06)
for i in range(4):vidro(s('mas')+.35+i*.27,.13)
put(fx,s('era')-.08,noise(2,35,700)*np.exp(-tt(2)*1.6),.6);brilho(s('era'),.07,(62,69,74,81))
for q in(.3,1.1):put(fx,s('ceu')+q,noise(1.6,40,500)*np.exp(-tt(1.6)*2.4),.5);zap(s('ceu')+q-.05,.4,.14)
put(fx,s('cha')-.05,noise(2.7,30,320)*env(2.7,.1,1),.6)
for i in range(7):put(fx,s('cha')+i*.2,noise(.25,500,4500)*np.exp(-tt(.25)*22),.22)
put(fx,s('voz')+1,noise(2,60,400)*env(2,.8,.8),.14);coracao(s('voz'),3,.26,.8);rugido(s('fin')-.45,.55,.14)
alarme(wd('desp',3)+.1,3,.05)
for i in range(7):put(fx,s('olh')+i*.3,noise(.2,500,3500)*np.exp(-tt(.2)*24),.1)
sobe(s('ago')-.05,1.6,.12);put(fx,s('ago'),noise(2,30,300)*env(2,.8,.5),.35)
t=e('ago')+.55;put(fx,t,boom(),1);put(fx,t,noise(2.4,35,900)*np.exp(-tt(2.4)*1.4),.8);rugido(t+.03,1.5,.42)
k=int(.12*SR);a=np.convolve(np.abs(voz)[::48],np.ones(k//48)/(k//48),'same');du=np.interp(np.arange(N),np.arange(len(a))*48,np.clip(a*9,0,1))
m=voz*1.0+mus*(1-.72*du)*.9+fx*(1-.72*du);m=np.tanh(m*1.05);fo=int(.4*SR);m[-fo:]*=np.linspace(1,0,fo)
print('voz/fundo dB na fala:',round(20*np.log10(np.sqrt(np.mean(voz[du>.5]**2))/np.sqrt(np.mean((mus*.25+fx*.28)[du>.5]**2))),1))
sf.write(sys.argv[3],m/np.abs(m).max()*.95,SR)
