# uso: voz.py gerar <pasta> <i> <n> [ids] | voz.py montar <pasta>   (rodar na pasta dos modelos Kokoro)
import re,json,subprocess,sys,numpy as np,soundfile as sf
A,S_='pm_alex','pm_santa'
N=lambda id,t,p=.35,s=1.08:(id,A,s,1,p,t)
M=lambda id,t,p=.4,s=1.0:(id,A,s,1.1,p,t)
L=[
N('rec1','O Quebrado foi jogado na Fronteira para morrer.',.25),
N('rec2','Mas ninguém contou a ele a outra metade do dom.',.45),
N('gente','Na Fronteira não tem exército. Só gente que o reino jogou fora.'),
N('panela','Matheus conserta uma panela. E, ao tocar na rachadura, ele vê.',.3),
N('visao','O Remendo mostra como cada coisa se quebrou.',.45),
N('carroca','No dia {9,|nove,} chega uma carroça de lixo da capital. Espadas partidas, com o selo de Daniel.',.3),
M('mlixo','O Daniel me mandou o lixo dele!',.4),
N('pedra','Ele toca numa espada, e vê uma mão quebrando a lâmina de propósito.',.4),
N('raiva','Matheus acha que é deboche. E conserta tudo, com raiva.',.4),
N('onda1','Primeira onda. Quarenta condenados seguram a linha com espadas remendadas.',.4),
N('ondas','Segunda onda. Terceira onda. E antes de cada uma, chega mais uma carroça.',.45),
N('mercador','Um mercador traz notícias da capital.',.25),
('merc',A,1.02,.88,.35,'Seu amigo está mais forte do que nunca. Mas usa luvas no calor. E esqueceu o nome da própria mãe.'),
M('ironia','Que bom que a fama está fazendo bem pra ele.',.45),
N('arrep','Ele vai se arrepender dessa frase pelo resto da vida.',.8,1.0),
N('dia74','Dia {74.|setenta e quatro.} A última carroça traz uma coisa só.',.3),
N('lamina','A Lâmina do Sol, partida ao meio.',.5,1.0),
N('toca','Matheus toca na rachadura. E vê a primeira noite.',.4,1.0),
N('fome','A chama se apagou sozinha, de fome.',.35),
('rei',S_,.95,.86,.4,'Ela precisa devorar um herói. Vamos dar a ela o inútil.'),
N('regra','Mas a chama não aceita um traidor.',.4),
N('mentiu','Então Daniel mentiu. Para salvar o amigo, e ficar no lugar dele.',.55,1.0),
N('tarde','E já era tarde demais.',0,.95),
]
SR=48000;mode,D=sys.argv[1:3]
def parse(txt):
    cap=[];spk=[]
    for w in re.findall(r'\{[^}]*\}\S*|\S+',txt):
        m=re.match(r'\{(.*?)\|(.*?)\}(.*)',w);cap.append(m[1]+m[3] if m else w);spk.append(m[2]+m[3] if m else w)
    return cap,spk
so=sys.argv[5].split(',') if len(sys.argv)>5 else None
if mode=='gerar':
    from kokoro_onnx import Kokoro
    k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin');h=SR//100
    def fala(s,v,sp,pt,f):
        a,sr=k.create(s,voice=v,speed=sp/pt,lang='pt-br');sf.write(f+'r.wav',a,sr)
        subprocess.run(['ffmpeg','-v','error','-y','-i',f+'r.wav','-af',f'asetrate={int(sr*pt)},aresample={SR}',f+'p.wav'],check=True)
        a,_=sf.read(f+'p.wav');e=np.array([np.sqrt(np.mean(a[i:i+h]**2)) for i in range(0,len(a)-h,h)])
        on=np.where(e>.024*e.max())[0];a=a[max(0,on[0]*h-h*2):(on[-1]+5)*h];a=a/np.abs(a).max()*.85
        a[:h//2]*=np.linspace(0,1,h//2);a[-2*h:]*=np.linspace(1,0,2*h);return a
    for id,v,sp,pt,_,txt in [l for l in L if not so or l[0] in so][int(sys.argv[3])::int(sys.argv[4])]:
        s=' '.join(parse(txt)[1])
        if id=='coro':
            vs=[fala(s,q,1,p,f'{D}/{id}') for q,p in((A,1),(S_,.88),('pf_dora',1),(A,1.13),(S_,1.05),('pf_dora',.9))];a=np.zeros(max(map(len,vs))+SR//5)
            for i,x in enumerate(vs):x=np.interp(np.linspace(0,len(x)-1,len(vs[0])),np.arange(len(x)),x);o=int(i*.012*SR);a[o:o+len(x)]+=x
            a=a/np.abs(a).max()*.85
        else:a=fala(s,v,sp,pt,f'{D}/{id}')
        sf.write(f'{D}/{id}.wav',a,SR)
else:
    t=.2;out=[];buf=[];h=SR//100
    for id,v,sp,pt,pause,txt in L:
        a,_=sf.read(f'{D}/{id}.wav');cap,spk=parse(txt);d=len(a)/SR
        e=np.array([np.sqrt(np.mean(a[i:i+h]**2)) for i in range(0,len(a)-h,h)])<.03
        runs=[];s=None
        for i,q in enumerate(e):
            if q and s is None:s=i
            if not q and s is not None:
                if i-s>=9 and s>8:runs.append((s/100,i/100))
                s=None
        W=np.array([len(re.sub(r'\W','',x))+1.2 for x in spk],float);c=np.cumsum(W)/W.sum()*d;seg=[(0,len(spk),0,d)]
        for i,x in enumerate(spk[:-1]):
            if x[-1] in ',:.!?' and runs:
                r=min(runs,key=lambda r:abs(r[0]-c[i])-(r[1]-r[0]))
                if abs(r[0]-c[i])<.8:
                    a0,b0,s0,e0=seg.pop();seg+=[(a0,i+1,s0,r[0]),(i+1,b0,r[1],e0)];runs=[q for q in runs if q[0]>r[0]]
        words=[]
        for a0,b0,s0,e0 in seg:
            w=W[a0:b0];cc=np.concatenate([[0],np.cumsum(w)])/w.sum()*(e0-s0)+s0
            words+=[dict(w=cap[a0+j],t=round(t+cc[j],3),e=round(t+cc[j+1],3)) for j in range(b0-a0)]
        env=[round(float(min(1,np.sqrt(np.mean(a[int(i*SR/30):int((i+1)*SR/30)]**2))*5)),2) for i in range(int(d*30))]
        out.append(dict(id=id,t=round(t,3),d=round(d,3),words=words,env=env));buf.append((t,a));t+=d+pause*.74
    print('fim da fala',round(t,2));t=82.0  # duração pedida: 1min22
    mix=np.zeros(int(t*SR)+1)
    for s,a in buf:i=int(s*SR);mix[i:i+len(a)]+=a[:len(mix)-i]
    sf.write(f'{D}/voz.wav',mix,SR);json.dump(dict(dur=round(t,3),lines=out),open(f'{D}/tempo.json','w'),ensure_ascii=False)
    print(round(t,1),' '.join(f"{o['id']}={o['t']}" for o in out))
