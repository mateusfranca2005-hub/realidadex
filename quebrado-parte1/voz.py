import re,json,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
# id, voz, velocidade, pitch, pausa depois, texto ({legenda|fala})
L=[
('hook1','pm_alex',1.08,1,.12,'Meu melhor amigo destruiu minha vida na frente de um reino inteiro.'),
('hook2','pm_alex',1.08,1,.25,'Levei {75|setenta e cinco} dias pra descobrir por quê.'),
('hook3','pm_alex',.95,1,.8,'Era tarde demais.'),
('antes','pm_alex',1.0,1,.5,'{75|Setenta e cinco} dias antes.'),
('puxa','pm_alex',1.08,1,.45,'Matheus e Daniel são puxados do ponto de ônibus para o reino de Auren.'),
('rei','pm_alex',1.08,1,.1,'O rei Aldren anuncia cinco ondas de demônios,'),
('mapa','pm_alex',1.08,1,.4,'uma a cada {15|quinze} dias, em duas frentes.'),
('dom','pm_alex',1.08,1,.25,'Cada herói recebe um dom.'),
('lamina','pm_alex',1.08,1,.1,'Daniel ganha a Lâmina do Sol,'),
('povo','pm_alex',1.08,1,.4,'que fica mais forte quanto mais o povo o ama.'),
('remendo','pm_alex',1.05,1,.15,'Matheus ganha o Remendo:'),
('xicara','pm_alex',1.05,1,.35,'só consegue consertar coisas quebradas.'),
('ri','pm_alex',1.0,1,1.5,'O salão inteiro ri.'),
('chama','pm_alex',1.0,1,.9,'Naquela noite, a chama sagrada do templo se apaga.'),
('arrasta','pm_alex',1.08,1,.3,'Matheus é arrastado até o trono.'),
('quem','pm_santa',.92,.86,.55,'Quem viu?|Quem viu isso?'),
('passo','pm_alex',1.0,1,.45,'Daniel dá um passo à frente, sem olhar para o amigo.'),
('euvi','pm_santa',.92,1.12,.35,'Eu vi.'),
('foiele','pm_santa',.88,1.12,.9,'Foi ele.'),
('verdade','pm_alex',1.0,1.1,.5,'Dani? Fala a verdade!'),
('naoresp','pm_alex',.95,1,1.0,'Daniel não responde.'),
('marca','pm_alex',1.05,1,.15,'Matheus é marcado como traidor'),
('joga','pm_alex',1.05,1,.25,'e jogado na Fronteira,'),
('sem','pm_alex',.95,1,.6,'sem comida, sem arma e sem nome.'),
('agora','pm_alex',.95,1,.25,'Agora ele é só'),
('quebrado','pm_alex',.88,1,2.6,'o Quebrado.'),
]
SR=48000;t=.15;out=[];buf=[]
for id,v,sp,pt,pause,txt in L:
    txt,_,full=txt.partition('|') if '{' not in txt else (txt,'','')
    toks=re.findall(r'\{[^}]*\}\S*|\S+',txt)
    cap=[];spk=[]
    for w in toks:
        m=re.match(r'\{(.*?)\|(.*?)\}(.*)',w)
        cap.append(m[1]+m[3] if m else w); spk.append(m[2]+m[3] if m else w)
    a,sr=k.create(full or ' '.join(spk),voice=v,speed=sp/pt,lang='pt-br')
    sf.write('r.wav',a,sr)
    subprocess.run(['ffmpeg','-v','error','-y','-i','r.wav','-af',f'asetrate={int(sr*pt)},aresample={SR}','p.wav'],check=True)
    a,_=sf.read('p.wav')
    h=SR//100; e=np.array([np.sqrt(np.mean(a[i:i+h]**2)) for i in range(0,len(a)-h,h)])
    on=np.where(e>.02*e.max()*1.2)[0]; a=a[max(0,on[0]*h-h*2):(on[-1]+5)*h]
    if id in('quem','euvi','foiele','quebrado'):
        m=np.abs(a).max()
        for i in range(int(dict(quem=.55,euvi=.45,foiele=.5,quebrado=.6)[id]*SR),len(a)-h,h//2):
            x=a[i:i+h]
            if np.sqrt(np.mean(np.diff(x)**2))/(np.sqrt(np.mean(x**2))+1e-6)>.28 and np.abs(x).max()>.01*m: a=a[:i-h//2];print('corte',id,i/SR);break
    if id=='quem': a=a[:int(.72*SR)]
    a=a/np.abs(a).max()*.85; f=h//2;a[:f]*=np.linspace(0,1,f);a[-f*4:]*=np.linspace(1,0,f*4)
    d=len(a)/SR
    # silêncios internos -> âncoras nas vírgulas
    e=np.array([np.sqrt(np.mean(a[i:i+h]**2)) for i in range(0,len(a)-h,h)])<.03
    runs=[];s=None
    for i,q in enumerate(e):
        if q and s is None:s=i
        if not q and s is not None:
            if i-s>=9 and s>8:runs.append((s/100,i/100))
            s=None
    W=np.array([len(re.sub(r'\W','',x))+1.2 for x in spk],float);c=np.cumsum(W)/W.sum()*d
    seg=[(0,len(spk),0,d)]
    for i,x in enumerate(spk[:-1]):
        if x[-1] in ',:' and runs:
            r=min(runs,key=lambda r:abs(r[0]-c[i]))
            if abs(r[0]-c[i])<.7:
                A,B,S,E=seg.pop(); seg+= [(A,i+1,S,r[0]),(i+1,B,r[1],E)]; runs.remove(r)
    words=[]
    for A,B,S,E in seg:
        w=W[A:B];cc=np.concatenate([[0],np.cumsum(w)])/w.sum()*(E-S)+S
        words+=[dict(w=cap[A+j],t=round(t+cc[j],3),e=round(t+cc[j+1],3)) for j in range(B-A)]
    env=[round(float(min(1,np.sqrt(np.mean(a[int(i*SR/30):int((i+1)*SR/30)]**2))*5)),2) for i in range(int(d*30))]
    out.append(dict(id=id,t=round(t,3),d=round(d,3),end=round(t+d+pause,3),words=words,env=env))
    buf.append((t,a)); t+=d+pause
mix=np.zeros(int(t*SR)+1)
for s,a in buf:i=int(s*SR);mix[i:i+len(a)]+=a[:len(mix)-i]
sf.write('voz.wav',mix,SR)
# risadas
hs=[]
for v,p in [('pm_alex',1.1),('pm_santa',.9),('pf_dora',1),('pf_dora',1.2),('pm_alex',.85),('pm_santa',1.2)]:
    a,sr=k.create('Ha ha ha ha ha ha! Ha ha ha ha!',voice=v,speed=1.25,lang='pt-br')
    n=int(len(a)*2/p);hs.append(np.interp(np.linspace(0,len(a)-1,n),np.arange(len(a)),a))
r=np.zeros(max(map(len,hs))+SR)
for i,a in enumerate(hs):o=int(i*.09*SR);r[o:o+len(a)]+=a/np.abs(a).max()
sf.write('riso.wav',r/np.abs(r).max()*.8,SR)
json.dump(dict(dur=round(t,3),lines=out),open('tl.json','w'),ensure_ascii=False)
for o in out:print(o['id'],o['t'],o['d'],o['end'])
