import sys,json,subprocess,skia,re,numpy as np
import eng;from eng import *;import scenes
V='pm_alex';J=json.load(open(V+'.json'));FPS=30
SC=[]
for j in J:
    if not SC or SC[-1]['n']!=j['scene']:SC.append(dict(n=j['scene'],w=[],a=max(0,j['t0']-.22) if SC else 0.))
    SC[-1]['w']+=j['words']
END=J[-1]['t1']+2.0
for i,s in enumerate(SC):s['b']=SC[i+1]['a'] if i+1<len(SC) else END
CAP=[]
for j in J:
    g=[]
    for i,(w,t) in enumerate(j['words']):
        g.append((w,t))
        nx=j['words'][i+1][0] if i+1<len(j['words']) else ''
        if not nx or w[-1] in ',.:?' or len(g)==3 or len(' '.join(x for x,_ in g)+' '+nx)>15:
            CAP.append([g,g[0][1],j['words'][i+1][1] if nx else j['t1']+.25]);g=[]
FT=skia.Font(AB,96)
def caption(c,t):
    for g,a,b in CAP:
        if a<=t<b:
            ws=[w.upper() for w,_ in g];sp=30;L=[FT.measureText(w) for w in ws];tot=sum(L)+sp*(len(L)-1);k=min(1,930/tot)*(.86+.14*pop(t,a-.03,.16))
            act=max(i for i,(w,q) in enumerate(g) if q<=t+.02)
            with T(c,540,1520,k):
                x=-tot/2;xs=[]
                for l in L:xs.append(x);x+=l+sp
                for w,x in zip(ws,xs):c.drawString(w,x,7,FT,S(0x000000,30))
                for i,(w,x) in enumerate(zip(ws,xs)):c.drawString(w,x,0,FT,F(0xFFDD33 if i==act else 0xFFFFFF))
def frame(c,t):
    s=next((s for s in SC if s['a']<=t<s['b']),SC[-1]);lt=t-s['a'];eng.T0[0]=t
    def Q(w):
        for x,q in s['w']:
            if x.lower().startswith(w.lower()):return q-s['a']
        raise KeyError((s['n'],w))
    c.save();getattr(scenes,'s_'+s['n'])(c,lt,s['b']-s['a'],Q);c.restore()
    if lt<.12 and s['a']>0:c.drawRect(skia.Rect.MakeWH(W,H),F(0,.7*(1-lt/.12)))
    caption(c,t)
if __name__=='__main__':
    sf=skia.Surface.MakeRaster(skia.ImageInfo.Make(W,H,skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType))
    if sys.argv[1]=='info':
        for s in SC:print(s['n'],round(s['a'],2),round(s['b'],2))
    elif sys.argv[1]=='sheet':
        import time;ts=[float(x) for x in sys.argv[3:]];n=len(ts);cols=5;k=.3;rows=-(-n//cols);o=skia.Surface(int(W*k)*cols,int(H*k)*rows)
        for i,t in enumerate(ts):
            q=time.time();frame(sf.getCanvas(),t);im=sf.makeImageSnapshot();print(t,round(time.time()-q,3),end=' ')
            o.getCanvas().drawImageRect(im,skia.Rect.MakeXYWH(i%cols*int(W*k),i//cols*int(H*k),W*k,H*k),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear))
        o.makeImageSnapshot().save(sys.argv[2],skia.kPNG)
    else:
        i,n=int(sys.argv[1]),int(sys.argv[2]);N=int(END*FPS);a,b=N*i//n,N*(i+1)//n
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgba -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf 18 -threads 1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 seg{i:02d}.mp4'.split(),stdin=subprocess.PIPE)
        for f in range(a,b):
            frame(sf.getCanvas(),f/FPS);p.stdin.write(sf.makeImageSnapshot().tobytes())
        p.stdin.close();assert p.wait()==0
