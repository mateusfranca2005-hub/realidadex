# uso: tempo.py narracao.wav voz.wav tempo.json  -> abre respiros e gera os tempos da legenda
import sys,re,json,numpy as np,soundfile as sf
a,SR=sf.read(sys.argv[1])
G=[('nasci',.16,.92,'Nasci com'),('poder',1.40,3.42,'o poder mais inútil do mundo:'),('parte',3.92,4.64,'parte dois.'),('humi',5.50,7.40,'Depois de ser humilhado por todos,'),('cond',7.60,9.91,'descobri que meu poder tinha uma condição.'),
('sobre',10.59,15.0,'Eu precisava sobreviver ao ataque de alguém para conseguir copiar sua habilidade.'),('noite',15.78,16.57,'Naquela noite,'),('garoto',16.76,19.61,'fui surpreendido por um garoto que controlava fogo.'),('bola',20.18,22.68,'Ele lançou uma bola de chamas na minha direção.'),
('fugir',23.25,24.07,'Eu tentei fugir,'),('cons',24.25,25.19,'mas não consegui.'),('morrer',25.84,27.2,'Quando achei que iria morrer,'),('msg',27.52,30.04,'uma mensagem apareceu diante dos meus olhos:'),('hab1',30.61,31.87,'Habilidade copiada:'),('chamas',32.15,32.82,'Chamas.'),
('tinha',33.29,34.49,'Eu tinha conseguido.'),('estr',35.06,36.86,'Mas havia algo estranho.'),('outros',37.54,41.55,'Enquanto os outros precisavam treinar durante anos para evoluir seus poderes,'),('melh',41.97,46.0,'eu conseguia melhorar os meus simplesmente copiando habilidades diferentes.'),
('seg',46.67,47.54,'No dia seguinte,'),('arena',47.73,49.37,'entrei na arena de treinamento.'),('rir',49.87,53.85,'Todos começaram a rir quando descobriram que eu ainda tinha o poder de copiar.'),('forte',54.44,57.55,'Até que um dos alunos mais fortes decidiu me enfrentar.'),
('rara',58.04,60.68,'Ele possuía uma habilidade extremamente rara:'),('veloc',61.05,62.58,'Velocidade Divina.'),('atras',63.15,65.24,'Em segundos, apareceu atrás de mim.'),('antes',65.69,67.48,'Mas antes que pudesse atacar…'),('hab2',67.94,69.22,'Habilidade copiada.'),
('acomp',69.77,73.06,'Pela primeira vez, consegui acompanhar seus movimentos.'),('silen',73.53,75.4,'A arena inteira ficou em silêncio.'),('entao',75.94,76.51,'Mas então,'),('msg2',76.73,78.06,'uma mensagem apareceu:'),('aten',78.58,79.19,'Atenção!'),('proib',79.52,81.47,'Habilidade proibida detectada.'),
('abaixo',81.95,83.51,'E logo abaixo estava escrito:'),('voce',83.95,86.65,'Você não deveria ter conseguido copiar isso.'),('mom',87.31,88.14,'Naquele momento,'),('dir',88.34,91.36,'o diretor da academia levantou da cadeira e ordenou:'),('matem',91.81,94.55,'Matem esse garoto antes que ele descubra a verdade.')]
RESP={'cons':1.1,'chamas':.9,'acomp':1.8};FIM=4.2
off=0;out=[];parts=[];prev=0
for id,s,e,txt in G:
    w=txt.split();W=np.array([len(re.sub(r'\W','',x))+1.2 for x in w]);c=np.concatenate([[0],np.cumsum(W)])/W.sum()*(e-s)+s+off
    x=a[int(s*SR):int(e*SR)];env=[round(float(min(1,np.sqrt(np.mean(x[int(i*SR/30):int((i+1)*SR/30)]**2))*5)),2) for i in range(int((e-s)*30))]
    out.append(dict(id=id,t=round(s+off,3),d=round(e-s,3),words=[dict(w=q,t=round(c[i],3),e=round(c[i+1],3)) for i,q in enumerate(w)],env=env))
    if id in RESP:
        cut=int((e+.2)*SR);parts+=[a[prev:cut],np.zeros(int(RESP[id]*SR))];prev=cut;off+=RESP[id]
parts+=[a[prev:],np.zeros(int(FIM*SR))];v=np.concatenate(parts);v=v/np.abs(v).max()*.85
sf.write(sys.argv[2],v,SR);d=round(int(len(v)/SR*30)/30,3);json.dump(dict(dur=d,lines=out),open(sys.argv[3],'w'),ensure_ascii=False);print(d)
