import json,numpy as np,soundfile as sf,re,subprocess
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
import render as r
R=48000;N=int((r.END+.1)*R);rng=np.random.default_rng(1)
SC={s['n']:s for s in r.SC}
def Q(n,w):return next(q for x,q in SC[n]['w'] if x.lower().startswith(w))
bus=np.zeros((N,2));fx=np.zeros((N,2))
def add(b,x,t,g=1,pan=0):
    i=int(t*R);
    if i<0:x=x[-i:];i=0
    x=x[:N-i]
    if len(x)<=0:return
    b[i:i+len(x),0]+=x*g*min(1,1-pan);b[i:i+len(x),1]+=x*g*min(1,1+pan)
def bp(x,lo,hi):return sosfilt(butter(2,[lo,hi],'band',fs=R,output='sos'),x)
def lp(x,f):return sosfilt(butter(2,f,'low',fs=R,output='sos'),x)
def noise(d):return rng.standard_normal(int(d*R))
def env(d,a,rl):
    n=int(d*R);t=np.arange(n)/R;return np.clip(t/a,0,1)*np.clip((d-t)/rl,0,1)
f=lambda m:440*2**((m-69)/12)
def pad(ms,d):
    t=np.arange(int(d*R))/R;x=0
    for m in ms:
        for de in(-.12,.1):
            w=f(m+de);x=x+sum(np.sin(2*np.pi*w*k*t+k+de*9)/k**1.7 for k in range(1,6))
    return x*env(d,1.6,1.8)*(1+.15*np.sin(2*np.pi*.21*t))
def pluck(m,d=2.6):
    t=np.arange(int(d*R))/R;w=f(m);return sum(np.sin(2*np.pi*w*k*t*(1+.0004*k*k))*np.exp(-t*(1.4+k*1.1))/k**1.2 for k in range(1,7))*np.clip(t/.004,0,1)
# ---- music, D minor
ch=[[38,50,57,62,65],[34,46,53,58,62],[31,43,50,55,58],[33,45,52,57,61]];bar=5.2;t=0;i=0
dark=SC['press']['a']
while t<r.END-1:
    c=ch[i%4];dk=t>dark
    add(bus,pad(c[:3] if dk else c[:4],bar+1.8),t,.05)
    if dk:c=[c[0]]+[m for m in c[1:]]
    pat=[4,3,2,3] if not dk else [4,None,3,None]
    for j,p in enumerate(pat):
        if p is not None:add(fx,pluck(c[p]+12),t+j*bar/4,.05,(-.3,.3)[j%2])
    t+=bar;i+=1
# ---- sfx
def boom(d=3,w=48):
    t=np.arange(int(d*R))/R;return np.sin(2*np.pi*(w*t+18*(1-np.exp(-t*9))/9*4))*np.exp(-t*1.9)+lp(noise(d),180)*np.exp(-t*2.5)*2
def whoosh(d=.5):
    n=noise(d);t=np.linspace(0,1,len(n));return bp(n,500,3500)*np.sin(np.pi*t)**3
def click(d=.06,lo=1500,hi=7000,k=90):
    n=noise(d);t=np.arange(len(n))/R;return bp(n,lo,hi)*np.exp(-t*k)
def thud(w=90,d=.4):
    t=np.arange(int(d*R))/R;return np.sin(2*np.pi*w*t*(1-.3*t))*np.exp(-t*14)+click(d,200,2000,60)*.6
def chime(ms,d=2):return sum(np.pad(pluck(m,d),(int(i*.07*R),int((len(ms)-i)*.07*R))) for i,m in enumerate(ms))
def heart():
    a=thud(52,.5);x=np.zeros(int(.9*R));x[:len(a)]+=a;x[int(.24*R):int(.24*R)+len(a)]+=a*.7;return x
def bed(n,x,g):
    s=SC[n];d=s['b']-s['a']+.3;y=x(d);add(bus,y*env(d,.3,.3),s['a'],g)
def crick(d):
    t=np.arange(int(d*R))/R;return np.sin(2*np.pi*4300*t)*np.clip(np.sin(2*np.pi*22*t),0,1)*(np.sin(2*np.pi*.7*t)>.1)+np.sin(2*np.pi*3700*t)*np.clip(np.sin(2*np.pi*17*t),0,1)*(np.sin(2*np.pi*.45*t+1)>.3)
def birds(d):
    x=np.zeros(int(d*R))
    for q in np.arange(.4,d-.6,.85):
        for k in range(rng.integers(2,5)):
            t=np.arange(int(.09*R))/R;b=rng.uniform(2300,3600);i=int((q+k*.12)*R);y=np.sin(2*np.pi*(b*t+4000*t*t*rng.choice([-1,1])))*np.sin(np.pi*t/.09);x[i:i+len(y)]+=y[:len(x)-i]
    return x
wat=lambda d:bp(noise(d),250,5000)
bed('jungle',crick,.012);bed('jungle',lambda d:bp(noise(d),150,600),.03)
bed('river',birds,.02);bed('river',lambda d:bp(noise(d),200,900),.035);bed('walk',birds,.02);bed('walk',crick,.006);bed('waterfall',wat,.045)
for n in('symbols','pages'):bed(n,wat,.012)
for n in('press','treasure','throne','elias','photo','photoback','final'):bed(n,lambda d:lp(noise(d),130),.09)
for s in r.SC[1:]:add(fx,whoosh(),s['a']-.25,.09)
for a in(Q('lastpage','“eles'),Q('lastpage','ainda'),Q('lastpage','estão'),Q('lastpage','aqui'),Q('mapback','capitão'),Q('mapback','elias'),Q('photoback','“vocês'),Q('photoback','demoraram')):
    x=bp(noise(.4),2500,7000);x*=np.abs(np.sin(np.arange(len(x))/R*2*np.pi*7))*env(.4,.05,.1);add(fx,x,a-.05,.05)
b=Q('auction','comprou')+.55
for q in(0,.22):add(fx,thud(170,.3),b+q,.3)
for w in('bússola','fotografias','mapa'):add(fx,chime([74,81]),Q('chest',w)-.15,.05)
add(fx,chime([69,74,77,81,86]),Q('portrait','fortuna')-.1,.05)
add(fx,chime([62,65,69,74]),Q('waterfall','construção'),.05)
sh=Q('waterfall','nenhum')+.45;add(fx,click(.05),sh,.6);add(fx,click(.07),sh+.09,.45)
for w,m in(('serpente',62),('sol',69),('caveira',61)):add(fx,pluck(m,2)+pluck(m-12,2),Q('symbols',w)-.1,.12)
q=Q('symbols','qual')
for k in range(int((SC['symbols']['b']-q)/.222)):add(fx,click(.03,900,3000,120),q+k*.222,.16)
for k in range(8):
    a=Q('pages','serpente')-.5+k*.62
    if a<SC['pages']['b']-.2:add(fx,whoosh(.28),a,.12)
p=Q('press','pressionou');add(fx,thud(70,.5),p+.3,.5);add(fx,pluck(50,2),p+.35,.15)
e=Q('press','estrondo');add(fx,boom(4),e,.5)
m=Q('press','mover')-.7;x=lp(noise(3.4),260)*env(3.4,.2,.6)*(1+.5*np.sin(np.arange(int(3.4*R))/R*2*np.pi*13));add(bus,x,m,.35);add(fx,boom(2,40),m+3.2,.3)
add(fx,chime([74,78,81,86,90]),SC['treasure']['a']+.2,.06)
a=Q('throne','alguém');add(fx,boom(3,40),a-.1,.35)
k=Q('throne','cadeira')-1.5
while k<SC['elias']['a']-.3:add(fx,heart(),k,.32);k+=1.05
def sting(d=3.2):
    t=np.arange(int(d*R))/R;return sum(np.sign(np.sin(2*np.pi*f(m)*t*(1+.002*np.sin(2*np.pi*6*t))))*.3+np.sin(2*np.pi*f(m)*t) for m in(50,51,57,62,63,68))*np.exp(-t*1.3)*np.clip(t/.01,0,1)
add(fx,lp(sting(),2500),Q('photo','fotografia')-.1,.05);add(fx,boom(3,45),Q('photoback','demoraram'),.3)
co=Q('final','comenta');k=SC['final']['a']+1
while k<co+2:add(fx,heart(),k,.22);k+=1.05
add(fx,lp(sting(2.2),4000),co+2.55,.11);add(fx,boom(2.2,45),co+2.55,.55)
# reverb on fx
ir=rng.standard_normal((int(2.2*R),2))*np.exp(-np.arange(int(2.2*R))/R*3)[:,None];ir=np.stack([lp(ir[:,i],4500) for i in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
fx+=.35*np.stack([fftconvolve(fx[:,i],ir[:,i])[:N] for i in(0,1)],1)
mus=bus+fx
v,s=sf.read(f'voz_{r.V}.wav');v=resample_poly(v,2,1);v=np.pad(v,(0,max(0,N-len(v))))[:N]
sf.write('v0.wav',v,R)
subprocess.run('ffmpeg -y -loglevel error -i v0.wav -af rubberband=pitch=0.965:formant=shifted,highpass=f=70,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=0.1:ratio=3:attack=8:release=120:makeup=2 -ar 48000 v1.wav'.split(),check=True)
v,_=sf.read('v1.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v/=np.abs(v).max()
wet=fftconvolve(v,ir[:,0])[:N]*.05;e=lp(np.abs(v),4);duck=1-.5*np.clip(e/.08,0,1)
rmsv=np.sqrt(np.mean(v[np.abs(v)>.02]**2));mix=mus*duck[:,None]*.75+(v*.8+wet)[:,None]
print('voice rms',rmsv,'music rms',np.sqrt(np.mean((mus*duck[:,None]*.75)**2)),'peak',np.abs(mix).max())
n=int(.3*R);mix[-n:]*=np.linspace(1,0,n)[:,None]
sf.write('mix0.wav',np.tanh(mix*.8),R)
subprocess.run('ffmpeg -y -loglevel error -i mix0.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav'.split(),check=True)
