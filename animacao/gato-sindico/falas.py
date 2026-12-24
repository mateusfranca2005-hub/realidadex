"""Gera de novo falas com o Piper: python3 falas.py 7 8   (indices em lines.json; sem indices = todas)
Para mudar uma fala, edite o texto em lines.json antes. Requer: pip install piper-tts numpy scipy"""
import json,os,sys,subprocess,numpy as np
from piper import PiperVoice,SynthesisConfig
from scipy.io import wavfile
from scipy.signal import resample_poly
os.chdir(os.path.dirname(os.path.abspath(__file__)))
URL='https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-pt_BR-%s-medium.tar.bz2'
def voz(v):
    d=f'vozes/vits-piper-pt_BR-{v}-medium'
    if not os.path.isdir(d):
        os.makedirs('vozes',exist_ok=True); subprocess.run(['curl','-fsSL',URL%v,'-o','vozes/v.tar.bz2'],check=True)
        subprocess.run(['tar','xjf','vozes/v.tar.bz2','-C','vozes'],check=True); os.remove('vozes/v.tar.bz2')
    return PiperVoice.load(f'{d}/pt_BR-{v}-medium.onnx')
L=json.load(open('lines.json')); V={}
for i in map(int,sys.argv[1:] or range(len(L))):
    w,t=L[i]['w'],L[i]['t']  # N = narrador, G = gato
    if w not in V: V[w]=voz('faber' if w=='N' else 'cadu')
    c=list(V[w].synthesize(t,SynthesisConfig(length_scale=1.06,noise_scale=.5,noise_w_scale=.5)))
    x=np.concatenate([q.audio_float_array for q in c])
    if w=='G': x=resample_poly(x,112,100)  # mais grave e lento
    x=resample_poly(x,48000,c[0].sample_rate); k=np.where(abs(x)>.012)[0]; x=x[max(0,k[0]-1000):k[-1]+2500]
    wavfile.write(f'falas/l{i:02d}.wav',48000,np.tanh(x/np.sqrt(np.mean(x**2))*.143).astype(np.float32)); print(i,t)
