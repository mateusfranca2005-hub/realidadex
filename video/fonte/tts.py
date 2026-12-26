import sherpa_onnx as so,numpy as np,json
from scipy.io import wavfile
d='/tmp/claude-0/s/318149134218/scratchpad/tts/vits-piper-pt_BR-faber-medium/'
import glob
m=glob.glob(d+'*.onnx')[0]
t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=m,tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',noise_scale=.6,noise_scale_w=.7),num_threads=4)))
L=["Mateus e Daniel estavam vivendo uma vida normal.",
"Até que, de repente, os dois foram transportados para outro mundo. O lugar se chamava Eldória.",
"Uma mulher usando uma armadura dourada apareceu, e revelou que aquele mundo estava prestes a ser destruído.",
"A cada quinze dias, uma nova onda de demônios surgia. E seriam cinco ondas ao todo.",
"Segundo uma antiga profecia, apenas dois escolhidos poderiam impedir a destruição. Mas eles precisariam ficar mais fortes.",
"Mateus foi enviado às Montanhas de Varkã, onde aprendeu a criar lâminas de luz.",
"Daniel foi levado à Floresta de Nóx, onde descobriu que conseguia controlar as sombras.",
"Durante dias, os dois treinaram, sem saber o que estava acontecendo com o outro.",
"Até que, no décimo quarto dia, Mateus encontrou uma pintura antiga. Nela, estavam dois guerreiros, com exatamente os mesmos rostos que ele e Daniel.",
"Ao lado da pintura, havia uma frase: Quando os dois escolhidos retornarem, a quinta onda finalmente encontrará seu caminho.",
"Mateus exigiu uma explicação. E seu mestre revelou algo assustador.",
"Eles não eram os primeiros escolhidos. Na verdade, já tinham estado em Eldória antes.",
"Enquanto isso, na Floresta de Nóx, Daniel ouviu uma voz sussurrando.",
"Nosso quinto escolhido, finalmente chegou.",
"E suas próprias sombras começaram a se mover sozinhas.",
"A primeira onda estava chegando.",
"Mas talvez, o verdadeiro inimigo, não fossem os demônios."]
du=[]
for i,x in enumerate(L):
    a=t.generate(x,sid=0,speed=.95);s=np.array(a.samples);k=np.where(abs(s)>.01)[0];s=s[max(0,k[0]-800):k[-1]+1500]
    wavfile.write(f'/tmp/claude-0/s/318149134218/scratchpad/ep/n{i}.wav',a.sample_rate,(s*32000/max(1,abs(s).max())).astype('i2'));du.append(round(len(s)/a.sample_rate,2))
print(a.sample_rate,du,sum(du));json.dump(du,open('/tmp/claude-0/s/318149134218/scratchpad/ep/dur.json','w'))
