# sincroniza legendas com a narracao: trechos [cena, inicio, fim, texto] medidos no audio
import json,re,numpy as np,soundfile as sf
S=[("titulo",0,3.38,"E se os Estados Unidos entrassem em guerra contra Cuba?"),
("imagine",4.03,6.97,"Imagine que as tensões entre Estados Unidos e Cuba"),("imagine",7.2,8.01,"ultrapassassem"),("imagine",8.26,9.34,"todos os limites."),
("crise",9.81,12.3,"O que começaria como uma crise diplomática"),("crise",12.57,16.29,"se transformaria em um conflito militar de grandes proporções."),
("mobiliza",16.68,20.31,"Os Estados Unidos mobilizariam suas forças militares na região,"),
("emergencia",20.67,21.45,"enquanto Cuba"),("emergencia",21.64,23.48,"declararia estado de emergência"),("emergencia",23.7,26.8,"e começaria a se preparar para uma possível invasão."),
("perigo",27.26,31.08,"Mas o verdadeiro perigo não estaria apenas nos dois países."),
("russia",31.47,34.38,"A Rússia poderia se posicionar contra Washington."),
("china",34.77,38.97,"A China poderia aproveitar a crise para desafiar a influência americana."),
("latina",39.37,43.26,"Países da América Latina seriam pressionados a tomar posições."),
("comercio",43.66,44.33,"Enquanto isso,"),("comercio",44.63,47.43,"o comércio internacional sentiria os efeitos,"),
("mercados",47.79,50.14,"os mercados entrariam em instabilidade"),
("pessoas",50.46,56.45,"e milhões de pessoas acompanhariam apreensivas a possibilidade de uma escalada internacional."),
("pergunta",56.94,59.51,"E existe uma pergunta ainda mais assustadora:"),
("nuclear",59.98,63.19,"E se esse conflito deixasse de ser uma guerra regional"),("nuclear",63.51,67.49,"e se transformasse em uma crise entre grandes potências nucleares?"),
("mundo",67.89,73.97,"O mundo inteiro poderia acabar envolvido em uma das maiores crises geopolíticas do século XXI."),
("final",74.39,79.5,"Mas será que os Estados Unidos realmente conseguiriam controlar as consequências de uma guerra"),("final",79.72,81.82,"tão próxima de seu próprio território?")]
a,R=sf.read('will.wav');h=R//100;e=np.array([np.sqrt(np.mean(a[i:i+h]**2)) for i in range(0,len(a),h)]);th=.05*np.percentile(e,95)
caps=[];sc={}
for id,s,f,x in S:
    sc.setdefault(id,s);W=x.split();n=np.array([len(re.sub(r'\W','',w if w!='XXI.' else 'vinteeum'))+1.3 for w in W])
    c=np.cumsum(e[int(s*100):int(f*100)]>th).astype(float);c/=c[-1];cw=np.r_[0,np.cumsum(n)/n.sum()]
    t=[s+float(np.searchsorted(c,q+1e-6))/100 for q in cw[:-1]]+[f];g=[]
    for i,w in enumerate(W):
        g.append(dict(w=w.upper(),t=round(t[i],2),e=round(t[i+1],2)))
        L=sum(len(q['w'])+1 for q in g);nx=len(W[i+1]) if i+1<len(W) else 99
        if L+nx>17 and not (len(g)==1 and len(w)<=2) and not (len(w)<=2 and i+1<len(W) and L+nx<=20) or w[-1] in ',.:?':caps.append(dict(sc=id,words=g));g=[]
    if g:caps.append(dict(sc=id,words=g))
json.dump(dict(dur=84.4,sc=sc,caps=caps),open('tempo.json','w'),ensure_ascii=False)
for q in caps:print(q['words'][0]['t'],' '.join(w['w'] for w in q['words']),end=' | ')
