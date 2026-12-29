# uso: tempo.py previa voz.wav tempo.json          -> tempos estimados, sem voz
#      tempo.py narracao.wav voz.wav tempo.json    -> precisa dos inícios e fins reais em T
import sys,re,json,numpy as np,soundfile as sf
G=[('tit1','O Copiador',.4),('tit2','Parte 3',.4),('tit3','O Despertar',.8),('cid','A cidade inteira queria minha morte.',.55),('diz','Eles diziam que alguém capaz de copiar qualquer poder',.12),('per','era perigoso demais para continuar vivo.',.6),('cac','Então começaram a me caçar.',.7),
('conf','Mas, durante o confronto,',.3),('algo','algo aconteceu…',.6),('isa','Eles atingiram Isabela,',.3),('ami','minha melhor amiga.',.6),('vi','Quando vi ela caída no chão,',.35),('que','alguma coisa dentro de mim simplesmente quebrou.',.6),
('tre','Eu comecei a tremer.',.6),('tod','Todos os poderes que eu já havia copiado',.15),('des','começaram a despertar ao mesmo tempo.',.6),('mas','Mas aquilo não era mais cópia.',.5),('era','Era algo completamente diferente.',.6),
('ceu','O céu ficou vermelho.',.45),('cha','O chão começou a rachar.',.55),('voz','E uma voz surgiu na minha cabeça:',.6),('fin','“Finalmente…',.5),('desp','você despertou seu verdadeiro poder.”',.6),
('olh','Olhei para todos ao meu redor e disse:',.5),('mon','“Vocês queriam um monstro?',.5),('ago','Então agora vão conhecer um.”',.2)]
T=dict(tit1=(.11,.87),tit2=(1.3,2.11),tit3=(2.51,3.5),cid=(4.37,6.59),diz=(7.28,10.4),per=(10.58,12.9),cac=(13.6,15.54),conf=(16.17,17.93),algo=(18.35,19.29),isa=(19.92,21.41),ami=(21.73,22.75),vi=(23.43,24.89),que=(25.29,28.08),
tre=(28.68,29.77),tod=(30.28,32.5),des=(32.5,34.56),mas=(35.15,36.71),era=(37.14,39.28),ceu=(39.84,41.29),cha=(41.62,43.17),voz=(43.61,45.66),fin=(46.1,47.22),desp=(47.68,50.29),olh=(50.92,53.16),mon=(53.63,54.95),ago=(55.28,57.16))  # (inicio,fim) na narração real
INI=0;RESP={'ami':1.2,'que':1.0,'des':.8,'cha':.6,'ago':1.8};FIM=4.2
previa=sys.argv[1]=='previa';SR=48000;out=[];parts=[];prev=0
if previa:
    t=0
    for id,txt,p in G:d=.3+.052*len(txt);T[id]=(t,t+d);t+=d+p
    n=np.arange(int(t*SR))/SR;a=np.zeros(len(n))
    for s,e in T.values():
        q=(n>=s)&(n<e);a[q]=.12*np.abs(np.sin(n[q]*14))
else:a,SR=sf.read(sys.argv[1])
off=INI;parts=[np.zeros(int(INI*SR))]
for id,txt,_ in G:
    s,e=T[id];w=txt.split();W=np.array([len(re.sub(r'\W','',x))+1.2 for x in w]);c=np.concatenate([[0],np.cumsum(W)])/W.sum()*(e-s)+s+off
    x=a[int(s*SR):int(e*SR)];env=[round(float(min(1,np.sqrt(np.mean(x[int(i*SR/30):int((i+1)*SR/30)]**2))*5)),2) for i in range(int((e-s)*30))]
    out.append(dict(id=id,t=round(s+off,3),d=round(e-s,3),words=[dict(w=q,t=round(c[i],3),e=round(c[i+1],3)) for i,q in enumerate(w)],env=env))
    if id in RESP:
        cut=int((e+.18)*SR);parts+=[a[prev:cut],np.zeros(int(RESP[id]*SR))];prev=cut;off+=RESP[id]
parts+=[a[prev:],np.zeros(int(FIM*SR))];v=np.concatenate(parts);v=v*0 if previa else v/np.abs(v).max()*.85
sf.write(sys.argv[2],v,SR);d=round(int(len(v)/SR*30)/30,3);json.dump(dict(dur=d,lines=out),open(sys.argv[3],'w'),ensure_ascii=False);print(d)
