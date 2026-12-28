# uso: tempo.py narracao.wav voz.wav tempo.json  -> abre respiros e gera os tempos da legenda
import sys,re,json,numpy as np,soundfile as sf
a,SR=sf.read(sys.argv[1])
G=[('mundo0',.06,.93,'Neste mundo,'),('mundo',1.23,3.1,'toda pessoa nasce com um poder.'),('fogo',3.66,5.06,'Alguns controlam fogo,'),('tempo',5.42,6.79,'outros dominam o tempo'),('cid',7.12,9.88,'e os mais raros conseguem destruir cidades.'),
('inutil',10.42,13.42,'Mas eu nasci com o poder mais inútil de todos:'),('copiar',13.92,15.26,'copiar habilidades.'),('acred',15.81,18.07,'Pelo menos era o que todo mundo acreditava.'),('humi0',18.59,19.49,'Durante anos,'),('humi',19.62,23.33,'fui humilhado por não conseguir vencer nem um simples treinamento.'),
('missao',23.83,25.54,'Até que, durante uma missão,'),('monstro',25.87,27.91,'encontrei um monstro de classe S.'),('fug',28.43,29.26,'Todos fugiram.'),('fiquei',29.73,30.86,'Eu fiquei para trás.'),('atk',31.37,32.66,'Quando a criatura me atacou,'),('corpo',32.93,34.6,'meu corpo reagiu sozinho.'),
('vez',35.03,36.46,'E, pela primeira vez,'),('desc',36.78,39.5,'descobri a verdadeira capacidade do meu poder.'),('nao',40.01,41.98,'Eu não apenas copiava habilidades…'),('evo',42.4,44.62,'Eu conseguia copiar o poder original'),('evo2',44.83,46.68,'e evoluí-lo além do limite.'),
('dia',47.19,47.98,'Naquele dia,'),('fim',48.21,50.84,'o mundo inteiro descobriu que havia criado'),('fim2',50.99,52.5,'seu próprio pior inimigo.')]
RESP={'fiquei':1.2,'corpo':1.2,'evo2':1.9};FIM=4.2
off=0;out=[];parts=[];prev=0
for id,s,e,txt in G:
    w=txt.split();W=np.array([len(re.sub(r'\W','',x))+1.2 for x in w]);c=np.concatenate([[0],np.cumsum(W)])/W.sum()*(e-s)+s+off
    x=a[int(s*SR):int(e*SR)];env=[round(float(min(1,np.sqrt(np.mean(x[int(i*SR/30):int((i+1)*SR/30)]**2))*5)),2) for i in range(int((e-s)*30))]
    out.append(dict(id=id,t=round(s+off,3),d=round(e-s,3),words=[dict(w=q,t=round(c[i],3),e=round(c[i+1],3)) for i,q in enumerate(w)],env=env))
    if id in RESP:
        cut=int((e+.2)*SR);parts+=[a[prev:cut],np.zeros(int(RESP[id]*SR))];prev=cut;off+=RESP[id]
parts+=[a[prev:],np.zeros(int(FIM*SR))];v=np.concatenate(parts);v=v/np.abs(v).max()*.85
sf.write(sys.argv[2],v,SR);d=round(int(len(v)/SR*30)/30,3);json.dump(dict(dur=d,lines=out),open(sys.argv[3],'w'),ensure_ascii=False);print(d)
