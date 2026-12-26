import sherpa_onnx as so,numpy as np,glob,sys
from scipy.io import wavfile
from scipy.signal import resample_poly
T='/tmp/claude-0/s/318149134218/scratchpad/tts/'
def kok(ls=1.):
    d=T+'kokoro-multi-lang-v1_0/'
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',lexicon='',lang='pt-br',length_scale=ls),num_threads=4)))
def pip(n):
    d=T+f'vits-piper-pt_BR-{n}-medium/'
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=glob.glob(d+'*.onnx')[0],tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data'),num_threads=4)))
def asr():
    d=glob.glob(T+'sherpa-onnx-whisper-small')[0]+'/'
    return so.OfflineRecognizer.from_whisper(encoder=d+'small-encoder.int8.onnx',decoder=d+'small-decoder.int8.onnx',tokens=d+'small-tokens.txt',language='pt',num_threads=4)
def hear(r,x,sr):
    s=r.create_stream();s.accept_waveform(sr,np.asarray(x,'f4'));r.decode_stream(s);return s.result.text
if __name__=='__main__':
    X=["Mateus foi enviado às Montanhas de Varkã, onde aprendeu a criar lâminas de luz.","Até que, no décimo quarto dia, Mateus encontrou uma pintura antiga. Nela, estavam dois guerreiros, com exatamente os mesmos rostos que ele e Daniel."]
    r=asr();k=kok()
    print('spk',k.num_speakers)
    for nm,t,sid in(('alex',k,43),('santa',k,44),('faber',pip('faber'),0),('cadu',pip('cadu'),0)):
        for x in X:
            a=t.generate(x,sid=sid,speed=.9);s=np.array(a.samples)
            f=np.abs(np.fft.rfft(s));q=np.fft.rfftfreq(len(s),1/a.sample_rate)
            # pitch by autocorrelation, for depth and intonation range
            p=[];n=int(.04*a.sample_rate)
            for i in range(0,len(s)-n,n//2):
                w=s[i:i+n]
                if w.std()<.02:continue
                c=np.correlate(w,w,'full')[n-1:];lo,hi=a.sample_rate//300,a.sample_rate//60;j=lo+c[lo:hi].argmax()
                if c[j]>.5*c[0]:p.append(a.sample_rate/j)
            print(nm,a.sample_rate,round(len(s)/a.sample_rate,1),'pitch',np.percentile(p,[10,50,90]).round(),'|',hear(r,s,a.sample_rate))
