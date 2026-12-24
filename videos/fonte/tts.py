import sys,json,numpy as np,soundfile as sf,onnxruntime as ort
from kokoro_onnx import Kokoro
from script import L
v=sys.argv[1]
o=ort.SessionOptions();o.intra_op_num_threads=2
k=Kokoro.from_session(ort.InferenceSession('kokoro-v1.0.onnx',o,providers=['CPUExecutionProvider']),'voices-v1.0.bin')
R=24000;out=[np.zeros(int(.25*R),'f4')];T=.25;J=[]
def trim(a):
    e=np.abs(a)>0.01;i=np.flatnonzero(e);return a[max(0,i[0]-480):i[-1]+1500]
for n,(sc,t) in enumerate(L):
    a,_=k.create(t.replace('“','').replace('”',''),voice=v,lang='pt-br',speed=1.04);a=trim(a)
    ws=t.split();w=[max(2,len([c for c in k.tokenizer.phonemize(x.strip('“”,.:?'),'pt-br') if c not in 'ˈˌː̃ '])) for x in ws]
    # distribute words over voiced time only
    h=240;e=np.sqrt(np.convolve(a**2,np.ones(960)/960,'same'))[::h];voiced=(e>.018).astype(float)
    c=np.cumsum(voiced);c/=c[-1];cw=np.concatenate([[0],np.cumsum(w)/sum(w)])
    ts=[float(np.searchsorted(c,x+1e-6))*h/R for x in cw[:-1]]
    J.append(dict(scene=sc,t0=T,t1=T+len(a)/R,words=[[x,T+q] for x,q in zip(ws,ts)]))
    gap=.62 if n+1<len(L) and L[n+1][0]!=sc else .38
    if t.endswith(':'):gap=.3
    if 'escolheria' in t:gap=1.3
    if 'pressionou' in t:gap=.8
    if 'sentado nela' in t:gap=1.0
    out+=[a,np.zeros(int(gap*R),'f4')];T+=len(a)/R+int(gap*R)/R
sf.write(f'voz_{v}.wav',np.concatenate(out),R);json.dump(J,open(f'{v}.json','w'),ensure_ascii=False)
x=np.concatenate(out);f=[]
for i in range(0,len(x)-1200,2400):
    s=x[i:i+1200]
    if s.std()<.04:continue
    q=np.correlate(s,s,'full')[1199:];p=60+np.argmax(q[60:400]);f.append(R/p)
print(v,'dur',round(T,1),'f0',round(float(np.median(f))))
