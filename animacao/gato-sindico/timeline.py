# Monta a linha do tempo (tl.js) e a trilha completa (mix.wav) a partir de falas/
import json,os,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR=48000; L=json.load(open('lines.json'))
gap={0:.08,1:.3,2:1.95,3:.95,4:.12,5:.75,6:.55,7:.3,8:.8,9:.6,10:.25,11:.45,12:.1,13:.35,14:.3,15:2.55,16:.55,17:.2,18:.35,19:2.6}
t=.1
for i,l in enumerate(L):
    l['d']=len(wavfile.read(f'falas/l{i:02d}.wav')[1])/SR
    l['s']=t; l['e']=t+l['d']; t=l['e']+gap[i]
    x=wavfile.read(f'falas/l{i:02d}.wav')[1]; n=1600
    l['env']=[round(float(min(1,np.sqrt(np.mean(x[k:k+n]**2))/.2)),2) for k in range(0,len(x),n)]
E_=lambda i:L[i]['e']; S=lambda i:L[i]['s']
plim=dict(sindico=E_(2)+.95,caneca=E_(5)+.2,taxa=E_(6)+.1,segunda=E_(8)+.2,papel=E_(15)+1.4,foto=E_(19)+1.7)
thud=E_(9)+.3; total=t
open('tl.js','w').write('const TL='+json.dumps(dict(lines=L,plim=plim,thud=thud,total=total),ensure_ascii=False)+';if(typeof module!=="undefined")module.exports=TL;')
M=np.zeros(int(total*SR)+SR)
def add(x,at,g=1.):
    a=max(0,int(at*SR)); x=x[:len(M)-a]; M[a:a+len(x)]+=x*g
T=lambda d:np.arange(int(d*SR))/SR
rng=np.random.default_rng(1)
def ding():
    t=T(1.3); return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in[(2093,.5,5),(3136,.35,6),(4186,.2,9),(6270,.08,14)])*np.minimum(1,t/.002)
def whoosh(d=.28):
    t=T(d); x=rng.normal(size=len(t)); return sosfilt(butter(2,[500,3500],'band',fs=SR,output='sos'),x)*np.sin(np.pi*t/d)**2
def boom():
    t=T(.7); return np.sin(2*np.pi*(38*t+30*(1-np.exp(-t*12))/12*3))*np.exp(-t*6)+.25*sosfilt(butter(2,900,fs=SR,output='sos'),rng.normal(size=len(t)))*np.exp(-t*18)
def scrape(d):
    t=T(d); x=sosfilt(butter(2,[900,2600],'band',fs=SR,output='sos'),rng.normal(size=len(t))); return x*(.5+.5*np.sin(2*np.pi*27*t))*np.sin(np.pi*t/d)**.5
def pop():
    t=T(.09); return np.sin(2*np.pi*(400*t+3000*t**2))*np.exp(-t*35)
def pluck(m,d=.32):
    f=440*2**((m-69)/12); t=T(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t))*np.exp(-t*13)*np.minimum(1,t/.003)
# musica: pizzicato furtivo, para nos silencios
sil=[(E_(2)+.1,S(4)-.05),(S(14)-.1,S(17)-.1),(E_(19)-.1,99),(E_(9)-.2,S(10))]
sil+=[(p-.35,p+.45) for k,p in plim.items()]
bass=[45,None,52,None,45,None,52,51,50,None,57,None,52,None,44,None]
mel=[None,69,None,72,None,71,None,None,None,74,None,72,None,71,68,None]
st=.2; k=0
while k*st<total:
    at=k*st
    if not any(a<at<b for a,b in sil):
        b=bass[k%16]; m=mel[k%16]
        if b: add(pluck(b),at,.085)
        if m: add(pluck(m,.25),at,.04)
    k+=1
for i,l in enumerate(L): add(wavfile.read(f'falas/l{i:02d}.wav')[1],l['s'],1.)
for n,p in plim.items():
    add(ding(),p,.3); add(whoosh(),p-.3,.16); d=.9 if n in('papel','foto') else .45; add(scrape(d),p-.38-d,.07)
add(boom(),thud,.6); add(whoosh(.35),thud-.6,.3)
for i in(1,2,7,10,12,13,18): add(pop(),S(i)-.03,.22)
# alimentador
for j in range(5): add(pop(),E_(18)+.35+j*.1,.1)
M=M[:int(total*SR)]; M=np.tanh(M*1.15); M*=.89/abs(M).max()
wavfile.write('mix.wav',SR,(np.stack([M,M],1)*32767).astype(np.int16)); print(total,plim,thud); [print(i,round(l['s'],2),round(l['e'],2)) for i,l in enumerate(L)]
