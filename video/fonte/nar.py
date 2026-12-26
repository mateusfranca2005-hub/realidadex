import re,json,numpy as np
from voz import *
from scipy.signal import butter,sosfilt,fftconvolve,resample
S=44100
src=open('tts.py').read();L=eval(src[src.index('L=[')+2:src.index(']\ndu')+1])
HOOK="Eles não eram os primeiros escolhidos!"
k=kok()
def say(x,sp,semi):
    r=2**(semi/12);a=k.generate(x,sid=43,speed=sp*r);s=np.array(a.samples)      # speak faster, then slow down = deeper
    q=np.where(abs(s)>.012)[0];s=s[max(0,q[0]-500):q[-1]+1500]
    return resample(s,int(len(s)/a.sample_rate*S*r)).astype('f4')
flt=lambda x,a,b,t='band':sosfilt(butter(2,[a,b] if t=='band' else a,t,fs=S,output='sos'),x)
rg=np.random.default_rng(3)
def verb(x,sec,wet):
    ir=rg.normal(size=(int(sec*S),2))*np.exp(-np.arange(int(sec*S))/S*(5/sec))[:,None];ir/=np.sqrt((ir**2).sum(0));w=np.stack([fftconvolve(flt(x,200,5000),ir[:,i]) for i in(0,1)],1);w[:len(x)]+=x[:,None]/wet;return w*wet
def fin(x,rms=.13):
    e=np.sqrt(fftconvolve(x**2,np.ones(2205)/2205,'same').clip(0))+1e-3;x=x*(np.maximum(e,.03)/.1)**-.4;x=x/np.sqrt((x[abs(x)>.01]**2).mean())*rms;return np.tanh(x*1.3)/1.3
out=[]
SP=[.92,.92,.90,.90,.92,.94,.94,.94,.92,.88,.92,.86,.90,.8,.88,.86,.82]
for i,x in enumerate(L):
    x=x.replace('Nosso quinto escolhido, finalmente chegou.','Nosso quinto escolhido... finalmente chegou.')
    s=say(x,SP[i],-1.6 if i!=13 else -3)
    if i==13:
        env=np.abs(s);env=flt(env,28,0,'low').clip(0);w=flt(rg.normal(size=len(s)),900,7000)*env*5
        s=fin(s*.9+w*.22,.13);o=verb(s,2.2,.26)
    else:s=fin(s+.25*flt(s,130,0,'low'));o=verb(s,1.1,.11 if i not in(9,11,15,16) else .2)
    out.append((o,len(s)/S))
h=say(HOOK,.80,-3.2);lo=say(HOOK,.80,-8);n=min(len(h),len(lo));h=h[:n]+.5*lo[:n];h=np.tanh(fin(h,.2)*1.7)*.8;hk=(verb(h,2.4,.33),len(h)/S)
r=asr();c=lambda o:hear(r,np.interp(np.arange(0,len(o),S/16000),np.arange(len(o)),o.mean(1)),16000)
print('HOOK',hk[1],c(hk[0]))
for i in(1,5,6,9,13,16):print(i,round(out[i][1],2),c(out[i][0]))
# timeline
gap=[.55,.6,.6,.6,.6,.55,.5,.7,.6,.75,.75,1.0,.75,1.0,1.1,1.0,0]
t=1.0+hk[1]+1.5;story=t-.9;ls=[]
for (o,d),g in zip(out,gap):ls.append([t,t+d]);t+=d+g
tot=t+2.6
def cut(i,frac):return (ls[i][1]-ls[i][0])*frac
json.dump(dict(lines=ls,total=tot,story=story,cut1=cut(1,.62),cut8=cut(8,.70)),open('tl.json','w'))
N=int(tot*S);v=np.zeros((N,2),'f4')
def put(b,x,at,g=1.):
    i=int(at*S);x=x if x.ndim==2 else np.stack([x,x],1);x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
put(v,hk[0],1.0,1.1)
for (o,d),(a,b) in zip(out,ls):put(v,o,a)
# ---- score
m=np.zeros((N,2),'f4');T=np.arange(N)/S
def boom(d=2.6,f=110,e=32):
    u=np.arange(int(d*S))/S;return np.tanh(2.2*np.sin(2*np.pi*np.cumsum(e+(f-e)*np.exp(-u*9))/S)*np.exp(-u*2))+flt(rg.normal(size=len(u)),60,2200)*np.exp(-u*12)*1.3
def whoosh(d):u=np.linspace(0,1,int(d*S));return flt(rg.normal(size=len(u)),300,4000)*u**3
def braam(f=36.7,d=3.):
    u=np.arange(int(d*S))/S;x=sum(np.sign(np.sin(2*np.pi*f*q*u*(1+dt)))*a for q,a in((1,1),(2,.6),(3,.3)) for dt in(-.003,.004));return flt(x,900,0,'low')*np.exp(-u*1.3)*np.minimum(1,u*30)*.5
def bell(f,d=3.2):u=np.arange(int(d*S))/S;return sum(np.sin(2*np.pi*f*q*u)*a*np.exp(-u*w) for q,a,w in((1,1,1.5),(2.01,.4,2.5),(3.02,.2,4)))
def riser(d):u=np.linspace(0,1,int(d*S));return np.sin(2*np.pi*np.cumsum(120+1100*u**3)/S)*u**2*.35+whoosh(d)
CH=[(73.4,110,146.8,174.6),(58.3,116.5,146.8,174.6),(49,98,146.8,233.1),(55,110,138.6,164.8)]
bar=5.2
for n in range(int(tot/bar)+1):
    u=np.arange(int((bar+1.5)*S))/S;e=np.minimum(1,u/1.5)*np.minimum(1,np.maximum(0,(bar+1.5-u)/1.5));x=np.zeros((len(u),2))
    for f in CH[n%4]:
        for c_ in(0,1):
            for d in(-.4,.35):x[:,c_]+=(2*((u*(f+d*(1+.5*c_)))%1)-1)*.055
    x=np.stack([flt(x[:,c_],620,0,'low') for c_ in(0,1)],1);put(m,x*e[:,None],n*bar,.9)
m*=(.35+.65*np.clip((T-story)/1.5,0,1))[:,None]
def pulse(a,b,step,g):
    q=a
    while q<b:put(m,boom(.45,75,42),q,g);put(m,boom(.4,65,40),q+.22,g*.6);q+=step
pulse(.1,1.0,.45,.5);put(m,riser(1.0),0,.6);put(m,boom(4,150,28),1.0,1.1);put(m,braam(36.7,3),1.0,.7);put(m,boom(3,130,28),1.0+hk[1]+.1,.9);put(m,braam(34.6,2.4),1.0+hk[1]+.1,.6)
st=lambda i:ls[i][0]
for f,q in zip((587.3,698.5,880,783.9),np.arange(4)*.62):put(m,bell(f),story+.2+q,.05)
put(m,riser(cut(1,.62)),st(1),.5);put(m,boom(),st(1)+cut(1,.62),.7)
for f,q in((587,0),(880,.35),(1174,.7)):put(m,bell(f),st(2)-.3+q,.06)
put(m,boom(),st(2)-.3,.5);put(m,braam(),st(3)-.3,.6);pulse(st(3),ls[3][1]+.4,.9,.3)
for q in range(5):put(m,boom(1.2,95,38),ls[3][1]-2+.36*q,.5)
def shing(f=2400):u=np.arange(int(1.1*S))/S;return (np.sin(2*np.pi*f*u)+.6*np.sin(2*np.pi*f*1.52*u)+.4*np.sin(2*np.pi*f*2.1*u))*np.exp(-u*5)*np.minimum(1,u*200)
for q in range(6):put(m,shing(2100+q*140),st(5)-.3+1.95+.12*q,.05)
put(m,whoosh(1.),st(5)+.8,.4);put(m,whoosh(1.6),st(6)-.3+1.2,.6);put(m,braam(32.7,2.6),st(6)-.3+2.6,.4)
for q in range(4):put(m,shing(2000+q*200),st(7)+.2+q*.9,.035)
put(m,whoosh(.4),st(7)-.6,.5);put(m,boom(),st(7)-.2,.5)
put(m,boom(3,120,30),st(8)+cut(8,.70),.9);put(m,riser(ls[9][1]-st(9)),st(9),.4);put(m,boom(),ls[9][1]+.35,.8)
put(m,boom(3,120,30),st(11)+2.2,.8);put(m,braam(),st(11)+2.2,.5)
pulse(st(12),st(16),1.15,.32);put(m,whoosh(1.2),st(13)-1.7,.5);put(m,riser(ls[14][1]-st(14)),st(14),.5);put(m,boom(3,130,28),ls[14][1]+.1,.9)
put(m,braam(36.7,3),st(15)-.4,.7);put(m,riser(2.4),ls[16][1]-1.4,.6);put(m,boom(4.5,150,26),ls[16][1]+1.0,1.1);put(m,braam(34.6,4),ls[16][1]+1.0,.7)
m*=(1-.85*((T>st(13)-.45)&(T<ls[13][1]+.2)))[:,None]
ir=rg.normal(size=(2*S,2))*np.exp(-np.arange(2*S)/S*3)[:,None];ir/=np.sqrt((ir**2).sum(0));m+=.3*np.stack([fftconvolve(m[:,i],ir[:,i])[:N] for i in(0,1)],1)
e=np.sqrt(fftconvolve((v**2).mean(1),np.ones(6615)/6615,'same').clip(0));m*=(1-.45*np.clip(e/.06,0,1))[:,None]
x=np.tanh((v*1.25+m*.62)*1.1);x*=np.clip((tot-T)/.6,0,1)[:,None];x*=.92/abs(x).max();wavfile.write('ep.wav',S,(x*32767).astype('i2'))
i=lambda a:a[int(st(4)*S):int(ls[4][1]*S)];print('total',round(tot,1),'voz/musica dB',round(20*np.log10(np.sqrt((i(v*1.25)**2).mean()/(i(m*.62)**2).mean())),1))
mid=x[int(st(3)*S):int(ls[3][1]*S)];print('mix:',c(mid))
