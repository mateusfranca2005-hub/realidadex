import cv2,numpy as np,subprocess,sys
from multiprocessing import Pool
cv2.setNumThreads(1)
W,H,F=1080,1920,24;DUR=17.0;N=int(DUR*F)
P='/tmp/claude-0/s/318149134218/scratchpad/w/'
bg=cv2.imread(P+'bg.png').astype('f4')/255
fg=cv2.imread(P+'fg.png',-1).astype('f4')/255
ti=cv2.imread(P+'title.png',-1).astype('f4')/255
h,w=bg.shape[:2];Y,X=np.mgrid[0:h,0:w].astype('f4')
PC=(665.,430.)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# portal mask: bright sky only, so light stays behind the trees
lum=bg.mean(2);R=np.hypot(X-PC[0],Y-PC[1]);TH=np.arctan2(Y-PC[1],X-PC[0])
pm=cv2.GaussianBlur(ss(.42,.68,lum),(0,0),3)*(1-ss(330,640,R))
rng=np.random.default_rng(4)
tex=cv2.GaussianBlur(np.tile(rng.random((256,512)).astype('f4'),(3,3)),(0,0),sigmaX=9,sigmaY=2.2)[256:512,512:1024].copy();tex=(tex-tex.min())/np.ptp(tex);tex=ss(.5,.9,tex)
nz=cv2.GaussianBlur(np.tile(rng.random((256,256)).astype('f4'),(3,3)),(0,0),24)[256:512,256:512].copy();nz=(nz-nz.min())/np.ptp(nz)
TH2=(TH/(2*np.pi)*512+R*.55)[::2,::2].astype('f4');R2=(R*.42)[::2,::2].astype('f4')
def swirl(ph):
    return cv2.resize(cv2.remap(tex,(TH2-ph*42)%512,(R2-ph*9)%256,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP),(w,h))
# hair weights (zero over the face, growing to the tips)
def hair(cx,cy,rx,ry,yb):
    d=np.hypot((X-cx)/rx,(Y-cy)/ry);return ss(.55,1.15,d)*(1-ss(1.5,2.0,d))*(1-ss(yb-70,yb,Y))
h1=hair(432,545,115,150,650);h2=hair(895,680,130,185,790)
b1=ss(1250,650,Y)*0+1-ss(620,1250,Y);b2=1-ss(760,1330,Y);left=(X<690+0*Y)
split=ss(620,690,X)
q8=lambda a:np.ascontiguousarray(a[::8,::8]).astype('f4')
h1q,h2q,b1q,b2q,sq,Xq,Yq=map(q8,(h1,h2,b1*np.ones_like(X),b2*np.ones_like(X),split,X,Y))
Xf,Yf=X.copy(),Y.copy()
# closed-eye art: (centre, half width, half height, tilt, skin sample)
EY=[[(370,564,568),(377,554,576),(387,550,579),(397,550,580),(405,552,578),(411,557,572),(415,561,566)],
[(443,548,553),(451,543,558),(459,538,563),(467,535,564),(475,535,562),(480,537,556),(485,540,546)],
[(838,692,700),(846,690,708),(853,687,712),(863,687,713),(871,690,711),(877,695,708),(881,701,704)],
[(918,702,705),(925,699,712),(933,695,716),(941,693,716),(949,693,712),(956,693,705),(961,695,699)]]
def closed(f,k,who):
    for pts in EY[who*2:who*2+2]:
        a=np.array(pts,'f4');x0,x1=int(a[0,0])-3,int(a[-1,0])+4;y0,y1=int(a[:,1].min())-8,int(a[:,2].max())+10
        xs=np.arange(x0,x1);top=np.interp(xs,a[:,0],a[:,1]);bot=np.interp(xs,a[:,0],a[:,2])
        top=cv2.GaussianBlur(top[None].astype('f4'),(0,0),2)[0];bot=cv2.GaussianBlur(bot[None].astype('f4'),(0,0),2)[0]
        yy=np.arange(y0,y1).astype('f4')[:,None];p=f[y0:y1,x0:x1]
        col=np.stack([fp[int(b)+6,x,:3] for x,b in zip(xs,bot)]);col=cv2.GaussianBlur(col[None],(0,0),7)
        lid=top+(bot-1.5-top)*k;end=ss(0,4,np.minimum(xs-x0,x1-1-xs))
        inside=(ss(-1.5,1.5,yy-top)*ss(-1,1,(lid if k<1 else bot+2)-yy)*end)[...,None]
        g=.80+.17*np.clip((yy-top)/np.maximum(bot-top,1),0,1)
        p[...,:3]=p[...,:3]*(1-inside)+col*g[...,None]*inside
        crease=(.3*np.exp(-((yy-top-2)/1.3)**2)*end*k)[...,None];lash=(np.exp(-((yy-lid)/1.9)**2)*end)[...,None]
        p[...,:3]=p[...,:3]*(1-crease)*(1-lash)+np.array([.09,.03,.09],'f4')*lash
def blink(t,ts):
    return max([0]+[float(np.interp(t-b0,[0,.085,.14,.27],[0,1,1,0])) for b0 in ts])
fp=fg.copy();fp[...,:3]*=fp[...,3:]
def warpfg(t,gust):
    br1=7*np.sin(t*2.1);br2=7*np.sin(t*2.1+1.5)
    dy=b1q*br1*(1-sq)+b2q*br2*sq
    dx=4*np.sin(t*.9)*(b1q*(1-sq)+b2q*sq)
    z=np.sin(t*4.6+Yq*.018+Xq*.012)+.5*np.sin(t*7.7+Xq*.03)
    hh=(h1q+h2q)*(1+gust)
    dx=dx+hh*(6+8*z);dy=dy+hh*3.5*np.sin(t*5.3+Xq*.025)-hh*gust*5
    up=lambda a:cv2.resize(a.astype('f4'),(w,h),interpolation=cv2.INTER_LINEAR)
    f=fp;k1,k2=blink(t,B1),blink(t,B2)
    if k1 or k2:
        f=fp.copy()
        if k1:closed(f,k1,0)
        if k2:closed(f,k2,1)
    return cv2.remap(f,Xf-up(dx),Yf-up(dy),cv2.INTER_LINEAR)
B1=[3.95,11.35,14.9];B2=[6.55,10.2,11.7,14.6]
def cam(img,cx,cy,z,a=0,sx=0,sy=0,flags=cv2.INTER_CUBIC):
    M=cv2.getRotationMatrix2D((cx,cy),a,z);M[0,2]+=W/2-cx+sx;M[1,2]+=H/2-cy+sy
    return cv2.warpAffine(img,M,(W,H),flags=flags,borderMode=cv2.BORDER_REFLECT if img.ndim==3 and img.shape[2]==3 else cv2.BORDER_CONSTANT),M
over=lambda b,f:b*(1-f[...,3:])+f[...,:3]
# embers
K=150;pr=rng.random((K,8))
def embers(img,t,gain=1):
    L=np.zeros((H//2,W//2,3),'f4');L2=L.copy()
    for p in pr:
        d=p[2];sp=60+260*d;y=(p[1]*(H+200)-t*sp)%(H+200)-100
        x=p[0]*W+50*np.sin(t*(.6+p[3])+p[4]*6.3)+t*30*d;x%=W
        r=1+2.6*d**2;fl=.55+.45*np.sin(t*(4+6*p[5])+p[6]*6.3)
        c=np.array([.55,.35,1.] if p[7]<.7 else [1.,.62,.75])*fl*gain
        big=d>.93;q=L2 if big else L
        cv2.circle(q,(int(x*4),int(y*4)),int((r*(3.2 if big else .75))*8),[float(v) for v in c*(.35 if big else 1)],-1,cv2.LINE_AA,3)
    L=L+cv2.GaussianBlur(L,(0,0),5)*2.2+cv2.GaussianBlur(L2,(0,0),6)
    L=cv2.resize(L,(W,H));return 1-(1-img)*(1-np.clip(L,0,1))
vy,vx=np.mgrid[0:H,0:W].astype('f4')
vig=1-.62*ss(.55,1.2,np.hypot((vx-W/2)/(W/2)*.8,(vy-H/2)/(H/2)*.85))
def fog(t,amt):
    n1=cv2.remap(nz,((vx*.16+t*14)%256),((vy*.3)%256),1,borderMode=cv2.BORDER_WRAP)
    n2=cv2.remap(nz,((vx*.1-t*9+80)%256),((vy*.22+40)%256),1,borderMode=cv2.BORDER_WRAP)
    return (ss(.35,1.3,n1+n2*.7)*amt*ss(H*.45,H*.95,vy))[...,None]
def eyes(img,M,pts,g):
    if g<=0.01:return img
    L=np.zeros((H//4,W//4,3),'f4')
    for (x,y) in pts:
        p=M@np.array([x,y,1.]);z=M[0,0]
        cv2.ellipse(L,(int(p[0]/4),int(p[1]/4)),(int(13*z/4),int(13*z/4)),0,0,360,(1.,.72,.2),-1,cv2.LINE_AA)
        cv2.line(L,(int(p[0]/4-75*z/4*g),int(p[1]/4)),(int(p[0]/4+75*z/4*g),int(p[1]/4)),(.8,.5,.1),1,cv2.LINE_AA)
    L=cv2.GaussianBlur(L,(0,0),2.2)*.45+cv2.GaussianBlur(L,(0,0),12)*.9
    return 1-(1-img)*(1-np.clip(cv2.resize(L,(W,H))*g,0,1))
E1=[(397,569),(468,549)];E2=[(858,703),(938,702)]
CUT=[0,3.4,6.0,8.6,10.8,DUR];HIT=12.3
NO=np.random.default_rng(9).normal(0,.008,(H,W,1)).astype('f4')
def frame(i):
    t=i/F;s=max(k for k in range(5) if t>=CUT[k]);u=(t-CUT[s])/(CUT[s+1]-CUT[s]);e=u*u*(3-2*u)
    tw=t; blur=0;sil=0;eg=0;pts=E1;fogA=.35;rot=0;zb=None;shx=shy=0
    pulse=.55+.25*np.sin(t*3.1)+.12*np.sin(t*7.3)
    if s==0:   # silhouettes in front of the opening portal
        c=(672,1000-20*e);z=1.08+.13*e;zb=1.07+.05*e;sil=1-.25*ss(.6,1,u);pulse=.3+1.1*ss(.1,.9,u)
    elif s==1: c=(445+25*e,610-10*e);z=1.95+.22*e;blur=5;eg=ss(.4,.55,u)*(1-.55*ss(.6,1,u));rot=-2+2*e
    elif s==2: c=(905-25*e,735-10*e);z=1.95+.22*e;blur=5;pts=E2;eg=ss(.4,.55,u)*(1-.55*ss(.6,1,u));rot=2-2*e
    elif s==3: c=(830-10*e,1330-285*e);z=1.72-.1*e;blur=3.5   # fist, tilting up
    else:
        q=1-(1-u)**3;c=(690,958);z=1.15-.145*q+.012*u;zb=1.11-.105*q+.006*u
        k=np.exp(-max(0,t-HIT)*4.5)*(t>=HIT)
        shx=24*k*np.sin(t*71);shy=24*k*np.cos(t*59)
    G=0.
    if s==4:
        G=float(ss(11.9,HIT+.2,t)*(1-.6*ss(13.3,14.5,t)));pulse+=1.5*G*(1-.35*ss(13,14.5,t));eg=.85*float(ss(HIT-.1,HIT+.5,t)*(1-ss(14.0,14.5,t))+ss(15.2,15.8,t))
    if s in(1,2):G=.8*float(np.sin(np.pi*u)**2)
    zb=zb or 1+(z-1)*.82
    since=t-CUT[s]
    if s in(1,2,3): shx+=14*np.exp(-since*9)*np.sin(t*80)
    B=bg.copy();sw=swirl(t+max(0,t-11.9)*1.6)*pm*min(pulse,1.6)
    B=1-(1-B)*(1-np.clip(sw[...,None]*np.array([.75,.55,1.],'f4')*.6,0,1))
    core=np.exp(-(R/(110+50*pulse))**2)*min(pulse*.6,1)
    B=1-(1-B)*(1-np.clip(core[...,None]*np.array([.85,.8,1.],'f4'),0,.9))
    B=np.clip(B,0,1)
    if s in(0,4):   # both layers pinned at the ground so the feet never slide
        gy=1840.;offy=lambda zz:c[1]+(gy-c[1])*(1-z/zz)
        bi,_=cam(B,c[0],max(offy(zb),H/2/zb),zb,0,shx,shy)
    else: bi,_=cam(B,c[0]*.75+665*.25,c[1]*.8+958*.2,zb,rot*.6,shx*.6,shy*.6)
    if blur: bi=cv2.GaussianBlur(bi,(0,0),blur)
    fi,M=cam(warpfg(t,G),c[0],c[1],z,rot,shx,shy);fi=np.clip(fi,0,1);A=fi[...,3:]
    fi[...,:3]=np.minimum(fi[...,:3],A)
    if blur:
        sh=fi[...,:3]+.55*(fi[...,:3]-cv2.GaussianBlur(fi[...,:3],(0,0),2.4));fi[...,:3]=np.clip(sh,0,1)*1.05
    if sil: fi[...,:3]*=(1-.93*sil);fi[...,:3]+=A*np.array([.07,.02,.05],'f4')*sil
    # portal light wrapping round the edges of the bodies
    lw=cv2.GaussianBlur(cv2.resize(1-A[...,0],(W//4,H//4)),(0,0),3.5);lw=cv2.resize(lw,(W,H))[...,None]*A
    im=over(bi,fi);im=1-(1-im)*(1-np.clip(lw*np.array([.75,.4,1.],'f4')*(.35+.35*pulse),0,1))
    im=eyes(im,M,pts if s!=4 else E1+E2,eg)
    if s==0:im*=(.12+.88*ss(0,.75,u))
    fA=fog(t,fogA);im=im*(1-fA)+fA*np.array([.72,.45,.85],'f4')
    im=embers(np.clip(im,0,1),t,.9 if s else .5+.5*u)
    bl=cv2.GaussianBlur(cv2.resize(np.clip(im-.62,0,1),(W//4,H//4)),(0,0),9);im=1-(1-im)*(1-np.clip(cv2.resize(bl,(W,H))*.8,0,1))
    im*=vig[...,None]
    if s in(1,2,3): im+=(1-im)*.75*np.exp(-since*11)
    if t>=HIT:
        k=np.exp(-(t-HIT)*7);im+=(1-im)*k*np.array([.75,.7,1.],'f4')*.8
        c_=int(14*np.exp(-(t-HIT)*5))
        if c_: im[...,2]=np.roll(im[...,2],c_,1);im[...,0]=np.roll(im[...,0],-c_,1)
    im+=np.roll(NO,(i*377%H,i*211%W),(0,1))
    im*=1-ss(DUR-.9,DUR-.1,t)
    return (np.clip(im,0,1)*255).astype('u1')
if __name__=='__main__':
    if len(sys.argv)>1:
        fs=[frame(int(float(a)*F)) for a in sys.argv[1:]]
        cv2.imwrite('sheet.png',np.hstack([cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA) for f in fs]));sys.exit()
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 19 -maxrate 14M -bufsize 20M -preset medium -pix_fmt yuv420p v2.mp4'.split(),stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for f in pool.imap(frame,range(N)):p.stdin.write(f.tobytes())
    p.stdin.close();p.wait()
