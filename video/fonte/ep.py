import cv2,numpy as np,json,subprocess,sys,functools
from multiprocessing import Pool
from lib import *
import r2
F=24
TL=json.load(open('tl.json'))          # [[start,end] per line], total
ST=[a for a,b in TL['lines']];EN=[b for a,b in TL['lines']];DUR=TL['total'];N=int(DUR*F)
cache=functools.lru_cache(None)
# ---------- characters from the original art
def _shoes():
    w=r2.fp[1740:];o=cv2.GaussianBlur(cv2.morphologyEx((w[...,3]>.5).astype('u1'),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))).astype('f4'),(0,0),1.2);yy=np.clip(np.arange(w.shape[0])/30,0,1)[:,None];w*=np.minimum(1,o*1.15+(1-yy))[...,None]
    q=r2.fp[1780:];a=q[...,3:]+1e-3;d=((q[...,2:3]-q[...,1:2])/a>.09).astype('f4');d=cv2.GaussianBlur(d,(0,0),1.5)[...,None];q[...,:3]=q[...,:3]*(1-d)+C(.10,.07,.09)*q[...,3:]*d
_shoes()
def aa(h,w,polys):
    m=np.zeros((h,w),'u1')
    for p in polys:cv2.fillPoly(m,[np.round(np.array(p)*16).astype('i4')],255,cv2.LINE_AA,4)
    return m.astype('f4')/255
BX={'M':(120,370,684,1916),'D':(684,470,1290,1916)}
B1D=(1.6,4.3);
fu=lambda a,b:cv2.resize(a[::8,::8].astype('f4'),(b[2]-b[0],b[3]-b[1]))
PADX,PADT=430,120
ARMS={'R':([(985,790),(1040,800),(1100,1010),(1110,1230),(1100,1345),(1012,1345),(1006,1252),(972,1236),(966,1090),(958,960),(945,860)],(1000,850)),
      'L':([(775,800),(715,850),(684,1090),(700,1200),(750,1225),(752,1325),(868,1325),(860,1210),(836,1160),(818,1010),(826,880)],(792,868))}
def padbox(k):x0,y0,x1,y1=BX[k];return x0-PADX,y0-PADT,x1+PADX,y1
@cache
def base(k):
    """cut-out on a padded canvas, arms lifted off onto their own layers"""
    x0,y0,x1,y1=BX[k];X0,Y0,X1,Y1=padbox(k);full=np.zeros((Y1-Y0,X1-X0,4),'f4');full[y0-Y0:,x0-X0:x1-X0]=r2.fp[y0:y1,x0:x1]
    body=full.copy();arms={}
    if k=='D':
        for n,(p,pv) in ARMS.items():
            m=np.zeros(full.shape[:2],'u1');cv2.fillPoly(m,[np.round(smooth(np.array(p,'f4')-(X0,Y0),2)).astype(int)],255,cv2.LINE_AA);m=cv2.GaussianBlur(m,(0,0),1.2).astype('f4')[...,None]/255
            arms[n]=(full*m,(pv[0]-X0,pv[1]-Y0));yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]];keep=ss(58,40,0*xx+np.hypot(xx-pv[0]+X0,yy-pv[1]+Y0)) if 0 else (1-ss(40,58,np.hypot(xx-pv[0]+X0,yy-pv[1]+Y0)))[...,None]
            sh=22 if n=='L' else 48;rm=np.roll(m,-sh if n=='L' else sh,1);rm=np.where(np.roll(m,-2 if n=='L' else 2,1)*0+rm>0,rm,0)
            if n=='R':
                low=ss(1238,1250,yy+Y0)[...,None];rm=rm*(1-low)+m*low
            # what the hand was covering: continue the trouser cloth from beside it
            if n=='L':
                ya,yb,xa,xb=1200-Y0,1340-Y0,772-X0,872-X0;patch=full[ya:yb,xb:xb+(xb-xa)][:,::-1].copy();hm=cv2.GaussianBlur(m[ya:yb,xa:xb],(0,0),1.5)[...,None]*ss(1222,1236,yy[ya:yb,xa:xb]+Y0)[...,None]
                body=body*(1-rm*(1-keep));rg_=body[ya:yb,xa:xb];body[ya:yb,xa:xb]=rg_*(1-hm)+patch*hm;continue
            body=body*(1-rm*(1-keep))
    return full,body,arms
@cache
def flds(k):
    x0,y0,x1,y1=BX[k];X0,Y0,X1,Y1=padbox(k);g=lambda a,mode:np.ascontiguousarray(np.pad((a*np.ones_like(r2.X))[y0:y1,x0:x1],((PADT,0),(PADX,PADX)),mode=mode)[::8,::8]).astype('f4')
    YY,XX=np.mgrid[Y0:Y1,X0:X1].astype('f4');return g(r2.h1 if k=='M' else r2.h2,'constant'),g(r2.b1 if k=='M' else r2.b2,'edge'),XX[::8,::8],YY[::8,::8],XX-X0,YY-Y0
RIG={'M':dict(neck=(445,690),head=(432,560),hr=(215,260),ny=(640,735),hip=(1120,1330),mid=418,foot=1850,face=(432,585),mouth=(441,615,14,-13)),
     'D':dict(neck=(895,838),head=(895,690),hr=(235,270),ny=(775,860),hip=(1240,1450),mid=905,foot=1860,face=(897,712),mouth=(896,758,15,0))}
def char(k,t,gust=0.,bl=0.,walk=None,head=0.,turn=0.,nod=0.,armL=0.,armR=0.,talk=0.,lean=0.):
    """pose the original drawing. walk: phase in steps; head/arm angles in degrees; turn -1..1"""
    X0,Y0,X1,Y1=padbox(k);hh,b,Xq,Yq,XX,YY=flds(k);R=RIG[k];o=0 if k=='M' else 1.5;full,body,arms=base(k)
    f=full
    if bl>0 or talk>.02:
        x0,y0,x1,y1=BX[k];tmp=r2.fp.copy()
        if bl>0:r2.closed(tmp,bl,0 if k=='M' else 1)
        if talk>.02:
            mx,my,mw,an=R['mouth'];c=(mx,int(my+3*talk));cv2.ellipse(tmp,c,(int(mw*(.72-.12*talk)),max(1,int(6*talk))),an,0,360,(.12,.08,.20,1),-1,cv2.LINE_AA);cv2.ellipse(tmp,(c[0],int(c[1]+5*talk)),(int(mw*.35),max(1,int(3*talk))),an,0,360,(.26,.22,.44,1),-1,cv2.LINE_AA)
        f=full.copy();f[y0-Y0:y0-Y0+420,x0-X0:x1-X0]=tmp[y0:y0+420,x0:x1]
    if arms and (abs(armL)>.3 or abs(armR)>.3):
        bd=body.copy();n=420+y0-Y0 if (bl>0 or talk>.02) else 0
        if n:bd[:PADT+300]=f[:PADT+300]
        f=bd
        for n_,a in(('L',-armL),('R',armR)):
            l,pv=arms[n_];q=cv2.warpAffine(l,cv2.getRotationMatrix2D(pv,a,1),(l.shape[1],l.shape[0]),flags=cv2.INTER_LINEAR);f=f*(1-q[...,3:])+q
    z=np.sin(t*4.6+Yq*.018+Xq*.012)+.5*np.sin(t*7.7+Xq*.03);g=hh*(.75+.6*gust)
    dx=4*np.sin(t*.9+o)*b+g*(6+8*z);dy=b*7*np.sin(t*2.1+o)+g*3.5*np.sin(t*5.3+Xq*.025)-g*gust*5
    # legs: each one shortens towards the hip as it lifts, body rides on top
    if walk is not None:
        p=walk*np.pi;leg=ss(R['hip'][0],R['hip'][1],Yq);side=(Xq>R['mid']);l1,l2=max(0,np.sin(p)),max(0,-np.sin(p));lift=np.where(side,l1,l2)
        prog=np.clip((Yq-R['hip'][0])/(R['foot']-R['hip'][0]),0,1.1);dy=dy-lift*prog*105-(1-leg*prog)*16*abs(np.cos(p))
        dx=dx+np.where(side,-1,1)*lift*prog*(1-prog)*70+(1-prog)*13*np.sin(p)
    dx=dx+lean*np.clip((R['foot']-Yq)/1400,0,1)**1.3
    # head: tilt about the neck, and a turn that slides the face further than the skull
    hw=(1-ss(R['ny'][0],R['ny'][1],Yq))*(1-ss(.92,1.12,np.hypot((Xq-R['head'][0])/R['hr'][0],(Yq-R['head'][1])/R['hr'][1])))
    a=np.deg2rad(head);rx,ry=Xq-R['neck'][0],Yq-R['neck'][1];dx=dx+hw*(rx*(np.cos(a)-1)-ry*np.sin(a));dy=dy+hw*(rx*np.sin(a)+ry*(np.cos(a)-1))
    fw=np.exp(-((Xq-R['face'][0])/85)**2-((Yq-R['face'][1])/95)**2);dx=dx+hw*turn*(10+9*fw);dy=dy+hw*nod*(6+12*fw)
    n=(X1-X0,Y1-Y0);up=lambda a:cv2.resize(a.astype('f4'),n)
    return cv2.remap(f,XX-up(dx),YY-up(dy),cv2.INTER_LINEAR),(X0,Y0)
def headpt(k,pts,head=0.,turn=0.,nod=0.):
    R=RIG[k];a=np.deg2rad(head);o=[]
    for x,y in pts:
        rx,ry=x-R['neck'][0],y-R['neck'][1];fw=np.exp(-((x-R['face'][0])/85)**2-((y-R['face'][1])/95)**2);o.append((x+rx*(np.cos(a)-1)-ry*np.sin(a)+turn*(10+9*fw),y+rx*np.sin(a)+ry*(np.cos(a)-1)+nod*(6+12*fw)))
    return o
ez=lambda a,b,x:float(ss(a,b,x))
def speak(t):return max(0.,.55*np.sin(t*19)+.45*np.sin(t*12.3+1))
def warp(lay,org,anchor,pos,z,a=0.):
    """anchor (art px) lands on pos (1080x1920 space) with zoom z"""
    M=cv2.getRotationMatrix2D((anchor[0]-org[0],anchor[1]-org[1]),a,z*S);M[0,2]+=pos[0]*S-(anchor[0]-org[0]);M[1,2]+=pos[1]*S-(anchor[1]-org[1])
    return np.clip(cv2.warpAffine(lay,M,(W,H),flags=cv2.INTER_AREA if z*S<.5 else cv2.INTER_LINEAR),0,1)
def light(f,tint=(1,1,1),rim=(1,1,1),ra=.6,key=None,width=2.6):
    """grade a warped layer and wrap coloured light round its edge"""
    A=f[...,3:];c=f[...,:3]*C(*tint)
    if width and ra:
        lw=cv2.GaussianBlur(cv2.resize(1-A[...,0],(W//4,H//4)),(0,0),width);lw=cv2.resize(lw,(W,H))[...,None]
        c=c+(A-c)*np.clip(lw*C(*rim)*ra,0,1)
    if key is not None:c=c*key
    return np.concatenate([np.minimum(c,A),A],2)
over=lambda b,f:b*(1-f[...,3:])+f[...,:3]
scr=lambda a,b:1-(1-a)*(1-np.clip(b,0,1))
sharp=lambda f,k=.5:np.concatenate([np.clip(f[...,:3]+k*(f[...,:3]-cv2.GaussianBlur(f[...,:3],(0,0),1.8)),0,f[...,3:]),f[...,3:]],2)
vy,vx=np.mgrid[0:H,0:W].astype('f4')
def view(bg,cx,cy,z,sh=(0,0)):
    """bg painted at S scale; cx,cy its design coords at screen centre"""
    M=np.float32([[z,0,W/2-cx*S*z+sh[0]*S],[0,z,H/2-cy*S*z+sh[1]*S]]);return np.clip(cv2.warpAffine(bg,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),0,1)
# ---------- painted backdrops, 1300x2100 design space
BW,BH=1040,1680
def ridge(bg,base,amp,sc,seed,col,snow=None,fade=None):
    yy=np.mgrid[0:BH,0:BW][0].astype('f4')
    if snow:
        r=sum((1-abs(2*fbm(4,BW,sc/2**k,seed+k,1)[1]-1)*1.5)*.5**k for k in range(5))/1.94;r=(r-r.min())/np.ptp(r);y=(base-amp*(r-.25)*1.15)*S
    else:r=fbm(4,BW,sc,seed,6)[1];y=(base-amp*(r-.35)*2.2)*S
    a=ss(-1,1,yy-y)[...,None];dp=(yy-y)/S;c=np.ones((BH,BW,3),'f4')*C(*col)*(1.12-.35*np.clip(dp/500,0,1))[...,None]
    if snow:
        n=fbm(BH,BW,130,seed+9,5,.55);sl=np.gradient(cv2.GaussianBlur(y[None].astype('f4'),(0,0),7)[0]);sd=ss(-.12,.12,sl[None]*np.exp(-np.clip(dp,0,None)/160)*1.3+(n-.5)*1.5)[...,None]
        c=c*(.72+.42*sd);k=ss(-14,14,snow*(.25+.75*r)[None]*(.25+1.5*np.clip(n-.2,0,1))-dp)[...,None];c=c*(1-k)+(C(.86,.66,.54)*(1-sd)+C(1.,.95,.90)*sd)*k
    if fade is not None:
        f=np.clip(dp/700,0,1)[...,None]*.6;c=c*(1-f)+C(*fade)*f
    return bg*(1-a)+c*a
def cloud(bg,seed,col,lo=.5,hi=.75,y0=0,y1=1200,sc=260,op=.7):
    n=fbm(BH,BW,sc,seed,6,2.2);yy=np.linspace(0,BH/S,BH)[:,None];k=(ss(lo,hi,n)*ss(y0-200,y0+100,yy)*(1-ss(y1-250,y1,yy))*op)[...,None];return bg*(1-k)+C(*col)*k
@cache
def city():
    b=grad([(0,(.55,.28,.32)),(.35,(.50,.42,.85)),(.6,(.45,.68,1.)),(1,(.5,.6,.9))],BH,BW);b=cloud(b,3,(.72,.72,1.),.48,.7,100,1000)
    cv2.circle(b,(int(650*S),int(1130*S)),int(120*S),(.8,.95,1.),-1,cv2.LINE_AA);b=scr(b,cv2.GaussianBlur((b.min(2)>.79).astype('f4'),(0,0),50)[...,None]*C(.4,.7,1.)*1.2)
    r=np.random.default_rng(5)
    for lay,(col,lo,hi) in enumerate((((.52,.42,.72),950,1250),((.36,.24,.46),760,1200),((.22,.13,.27),420,1050))):
        x=-40
        while x<1340:
            w=int(r.integers(110,230));cen=abs(x+w/2-650)/650;top=int(hi-(hi-lo)*cen*r.uniform(.6,1.1));P=lambda *q:tuple(int(v*S) for v in q)
            if lay==2 and cen<.42: x+=w;continue
            cv2.rectangle(b,P(x,top),P(x+w,2100),col,-1);cv2.rectangle(b,P(x+w-14,top),P(x+w,2100),tuple(v*.8 for v in col),-1)
            if lay:
                for yy in range(top+36,1650,58):
                    for xx in range(x+20,x+w-34,42):
                        lit=r.random()<.4;cv2.rectangle(b,P(xx,yy),P(xx+20,yy+30),(.45,.80,1.) if lit else tuple(v*.75 for v in col),-1)
            if r.random()<.5:cv2.line(b,P(x+w/2,top),P(x+w/2,top-70),col,4)
            x+=w+int(r.integers(0,12))
    p=lambda q:np.array([[int(v*S) for v in k] for k in q])
    cv2.fillPoly(b,[p([(560,1560),(740,1560),(1500,2110),(-200,2110)])],(.34,.24,.36),cv2.LINE_AA)
    cv2.fillPoly(b,[p([(0,1600),(560,1560),(-200,2110),(-300,2110)])],(.44,.34,.52),cv2.LINE_AA);cv2.fillPoly(b,[p([(1300,1600),(740,1560),(1500,2110),(1600,2110)])],(.44,.34,.52),cv2.LINE_AA)
    for k in range(6):
        a,c=1580+k*k*17,1580+k*k*17+14+k*14;w=3+k*5;cv2.fillPoly(b,[p([(650-w,a),(650+w,a),(650+w*1.3,c),(650-w*1.3,c)])],(.7,.8,.95),cv2.LINE_AA)
    for q in(-1,1):cv2.line(b,(int((650+q*470)*S),int(1900*S)),(int((650+q*470)*S),int(900*S)),(.14,.09,.17),9,cv2.LINE_AA);cv2.line(b,(int((650+q*470)*S),int(905*S)),(int((650+q*380)*S),int(880*S)),(.14,.09,.17),7,cv2.LINE_AA);cv2.ellipse(b,(int((650+q*370)*S),int(888*S)),(24,8),0,0,360,(.7,.95,1.),-1,cv2.LINE_AA)
    return b
def castle(b,x,y,s,col):
    p=lambda q:np.array([[int((x+u*s)*S),int((y+v*s)*S)] for u,v in q])
    for u,w,h in((-150,40,170),(-95,55,260),(-20,70,400),(60,50,300),(120,42,200),(20,60,330)):
        cv2.fillPoly(b,[p([(u-w/2,0),(u-w/2,-h),(u+w/2,-h),(u+w/2,0)])],col,cv2.LINE_AA);cv2.fillPoly(b,[p([(u-w*.7,-h),(u,-h-w*2.1),(u+w*.7,-h)])],tuple(c*.8 for c in col),cv2.LINE_AA)
        for k in range(3):cv2.ellipse(b,tuple(p([(u,-h*.8+k*h*.24)])[0]),(max(1,int(4*s*S)),max(1,int(9*s*S))),0,0,360,(.55,.85,1.),-1,cv2.LINE_AA)
    cv2.fillPoly(b,[p([(-210,60),(-190,-70),(180,-70),(210,60)])],col,cv2.LINE_AA)
@cache
def eldoria(burn=0):
    b=grad([(0,(.42,.16,.24)),(.4,(.72,.42,.72)),(.62,(.62,.72,1.)),(1,(.5,.5,.8))],BH,BW)
    if burn:b=grad([(0,(.14,.04,.12)),(.4,(.18,.10,.55)),(.62,(.25,.42,.95)),(1,(.2,.2,.5))],BH,BW)
    b=cloud(b,11,(.78,.72,1.) if not burn else (.12,.06,.18),.46,.68,0,1150)
    b=ridge(b,1180,330,420,21,(.62,.42,.62) if not burn else (.20,.12,.36),230 if not burn else None,(.7,.65,.95) if not burn else (.2,.3,.8))
    # floating islands
    for x,y,s in((250,640,.9),(1040,480,.7)):
        p=np.array([(x+u*s,y+v*s) for u,v in((-150,0),(-60,-26),(70,-22),(160,4),(90,70),(40,190),(-10,110),(-70,160),(-110,60))])*S
        cv2.fillPoly(b,[smooth(p,1).astype(int)],(.42,.25,.36),cv2.LINE_AA);castle(b,x,y-8*s,.32*s,(.50,.34,.50))
    castle(b,650,1290,1.25,(.40,.22,.36));b=ridge(b,1400,150,380,23,(.34,.20,.28) if not burn else (.12,.07,.17),None,(.5,.35,.5) if not burn else None);b=ridge(b,1660,140,300,25,(.17,.09,.15))
    return b
@cache
def mount():
    b=grad([(0,(.34,.12,.08)),(.4,(.62,.34,.26)),(.65,(.92,.72,.60)),(1,(.8,.6,.5))],BH,BW);r=np.random.default_rng(2)
    for _ in range(170):x,y=r.random()*BW,r.random()**1.6*700;cv2.circle(b,(int(x),int(y)),int(r.integers(1,3)),(1.,.95,.9),-1,cv2.LINE_AA)
    b=cloud(b,31,(.95,.80,.72),.52,.74,300,1300);b=ridge(b,1000,440,700,33,(.60,.38,.30),380,(.9,.7,.6));b=ridge(b,1330,330,560,38,(.42,.24,.18),300,(.8,.55,.45));b=ridge(b,1700,130,460,36,(.86,.70,.60));return b
@cache
def forest():
    g=cv2.resize(r2.bg,(int(r2.w*1.0*S),int(r2.h*1.0*S)),interpolation=cv2.INTER_AREA);l=g.mean(2,keepdims=True);return np.clip((l**1.35)*C(.80,.52,.42)*.85+g*C(.22,.08,.10),0,1)
@cache
def cave(seed=0):
    n=fbm(BH,BW,240,41+seed,7);h=n*150;gx=cv2.Sobel(h,cv2.CV_32F,1,0,scale=.125);gy=cv2.Sobel(h,cv2.CV_32F,0,1,scale=.125)
    d=np.clip(.55-gx*.28-gy*.34,0,1);q=.35*d+.65*(.2+.35*ss(.35,.42,d)+.45*ss(.62,.7,d));c=np.abs(fbm(BH,BW,200,55+seed,5)-.5)
    return (C(.40,.48,.62)*q[...,None])*(.35+.65*ss(.001,.012,c))[...,None]
@cache
def mural():
    """the two of them painted on rock: flat ochre fills and dark line work"""
    b=cave(3)*1.15;b=b*.55+C(.38,.52,.66)*.35*(.7+.6*fbm(BH,BW,90,77,4))[...,None]
    f,al=np.zeros((BH,BW,3),'f4'),np.zeros((BH,BW,1),'f4')
    src=cv2.bilateralFilter(cv2.resize(r2.fg[...,:3],None,fx=.8*S*1.0,fy=.8*S),9,.12,6);a=cv2.resize(r2.fg[...,3],(src.shape[1],src.shape[0]));l=src.mean(2);lines=cv2.GaussianBlur(l,(0,0),4)-cv2.GaussianBlur(l,(0,0),1.)
    q=np.floor(np.clip(l*1.9,0,.99)*4)/3;pal=C(.17,.16,.30)*(1-q[...,None])+C(.50,.74,.92)*q[...,None];pal*=(1-ss(.02,.07,lines)*.75)[...,None]
    y0,x0=int(520*S),int(134*S);hh,ww=l.shape;hh=min(hh,BH-y0)
    # halo discs: light behind one, darkness behind the other
    for x,col in((455,(.62,.86,.98)),(880,(.14,.09,.20))):
        cv2.circle(b,(int(x*S),int(890*S)),int(235*S),col,-1,cv2.LINE_AA);cv2.circle(b,(int(x*S),int(890*S)),int(262*S),(.25,.45,.62),7,cv2.LINE_AA)
        for k in range(24):
            an=k*np.pi/12;v=np.array([np.cos(an),np.sin(an)]);cv2.line(b,tuple(((np.array([x,890])+v*280)*S).astype(int)),tuple(((np.array([x,890])+v*(330 if k%2 else 380))*S).astype(int)),(.25,.45,.62) if x<600 else (.16,.12,.25),6,cv2.LINE_AA)
    m=a[:hh][...,None];s=b[y0:y0+hh,x0:x0+ww];b[y0:y0+hh,x0:x0+ww]=s*(1-m)+pal[:hh]*m
    # five waves painted beneath/above as rising arcs
    for k in range(5):cv2.ellipse(b,(int(667*S),int(420*S)),(int((90+k*62)*S),int((60+k*44)*S)),0,190,350,(.18,.16,.55) if k==4 else (.22,.36,.52),8,cv2.LINE_AA)
    wear=ss(.42,.56,fbm(BH,BW,46,88,5))[...,None];cr=ss(.002,.010,np.abs(fbm(BH,BW,260,99,6)-.5))[...,None]
    return np.clip((b*(.62+.38*wear))*(.25+.75*cr),0,1)
@cache
def crack():
    c=1-ss(.0,.016,np.abs(fbm(BH,BW,260,99,6)-.5));return (cv2.GaussianBlur(c,(0,0),1)+cv2.GaussianBlur(c,(0,0),9)*1.2)[...,None]
@cache
def LW():a=warrior();return cv2.resize(a,(900,int(1800*.86)),interpolation=cv2.INTER_AREA)
@cache
def LM():return master()
@cache
def LMG():return np.mgrid[0:1700,0:1080].astype('f4')
@cache
def LD(i):return demon(i)
# ---------- effects
rg=np.random.default_rng(8);PT=rg.random((220,8));NZ=rg.normal(0,.009,(H,W,1)).astype('f4')
def parts(im,t,kind,n=130,gain=1.):
    L=np.zeros((H//2,W//2,3),'u1')
    for p in PT[:n]:
        d=.2+.8*p[2]
        if kind=='snow':x=(p[0]*W-t*(90+160*d)+20*np.sin(t+p[4]*6))%W;y=(p[1]*H+t*(110+230*d))%H;r=1+3*d*d;c=C(1,1,1)*(.45+.4*d)
        else:
            x=(p[0]*W+36*np.sin(t*(.6+p[3])+p[4]*6.3)+t*24*d)%W;y=(p[1]*H-t*(45+200*d))%H;r=.9+2.4*d**3
            c={'ember':C(.55,.35,1.),'fire':C(.15,.5,1.),'gold':C(.35,.8,1.),'violet':C(1.,.35,.6),'dust':C(.45,.65,.8)}[kind]*(.5+.5*np.sin(t*(3+5*p[5])+p[6]*6.3))
        cv2.circle(L,(int(x*8),int(y*8)),int(r*8),[min(255.,max(0.,float(v)*gain*255)) for v in c],-1,cv2.LINE_AA,4)
    L=L.astype('f4')/255
    return scr(im,cv2.resize(L+cv2.GaussianBlur(L,(0,0),4)*1.6,(W,H)))
def fogl(im,t,col,amt,y0=.45):
    n=cv2.remap(r2.nz,(vx*.2+t*14)%256,(vy*.36)%256,1,borderMode=cv2.BORDER_WRAP)+.7*cv2.remap(r2.nz,(vx*.12-t*9+80)%256,(vy*.26+40)%256,1,borderMode=cv2.BORDER_WRAP)
    a=(ss(.35,1.3,n)*amt*ss(H*y0,H*.95,vy))[...,None];return im*(1-a)+C(*col)*a
def glowpoly(im,polys,col,core=(1,1,1),wide=14,gain=1.):
    L=aa(H//2,W//2,[np.array(p)*S/2 for p in polys])
    g=cv2.GaussianBlur(L,(0,0),2.5)*.8+cv2.GaussianBlur(L,(0,0),wide)*1.5
    im=scr(im,cv2.resize(g,(W,H))[...,None]*C(*col)*gain);a=aa(H,W,[np.array(p)*S for p in polys])[...,None]*min(1,gain);return im*(1-a)+C(*core)*a
def blade(x,y,l,w,a):
    c,s=np.cos(a),np.sin(a);q=[(-l*.5,0),(-l*.42,w*.55),(-l*.36,w*.5),(-l*.35,w*1.6),(-l*.31,w*1.6),(-l*.3,w*.6),(l*.32,w*.5),(l*.5,0)];q=q+[(u,-v) for u,v in q[::-1]]
    return [(x+u*c-v*s,y+u*s+v*c) for u,v in q]
def tendril(im,seeds,t,grow,col=(.09,.03,.06),edge=(.85,.25,.55),wd=46,op=1.):
    PL=[]
    for (x,y,ln,ph,dr) in seeds:
        n=26;k=np.linspace(0,1,n);ln=ln*grow;an=dr+.9*k*np.sin(t*1.3+ph)+.5*np.sin(k*5-t*2.4+ph)*k;st=ln/n
        px=x+np.cumsum(np.cos(an))*st;py=y+np.cumsum(np.sin(an))*st;w=wd*(1-k)**.8+1.5;nx,ny=-np.sin(an),np.cos(an)
        P=np.concatenate([np.stack([px+nx*w,py+ny*w],1),np.stack([px-nx*w,py-ny*w],1)[::-1]]);PL.append(P*S)
    M=aa(H,W,PL);g=cv2.resize(cv2.GaussianBlur(cv2.resize(M,(W//2,H//2)),(0,0),7),(W,H))[...,None];a=M[...,None]
    im=scr(im,g*C(*edge)*.8*op);a=a*op;return im*(1-a)+C(*col)*a
def eyesg(im,pts,z,g,col):
    if g<=.01:return im
    L=np.zeros((H//4,W//4),'f4')
    for x,y in pts:cv2.circle(L,(int(x*S*2),int(y*S*2)),max(1,int(12*z*S*2)),1.,-1,cv2.LINE_AA,3)
    return scr(im,cv2.resize(cv2.GaussianBlur(L,(0,0),1.6)*.5+cv2.GaussianBlur(L,(0,0),10)*1.1,(W,H))[...,None]*C(*col)*g)
EM=[(397,565),(468,549)];ED=[(860,701),(938,703)]
def at(p,anchor,pos,z):return [(pos[0]+(x-anchor[0])*z,pos[1]+(y-anchor[1])*z) for x,y in p]
def swirlbg(t,cx,cy,sc,zoom=1.):
    dx,dy=(vx/S-cx)/sc,(vy/S-cy)/sc;R=np.hypot(dx,dy)+1e-3;T=np.arctan2(dy,dx)
    a=cv2.remap(r2.tex,(T/(2*np.pi)*512+70*np.log(R)*2-t*60)%512,(60*np.log(R)*1.6-t*50*zoom)%256,1,borderMode=cv2.BORDER_WRAP)
    b=cv2.remap(r2.tex,(T/(2*np.pi)*1024-40*np.log(R)-t*90)%512,(40*np.log(R)*2-t*90*zoom+99)%256,1,borderMode=cv2.BORDER_WRAP);return a,b,R
def flick(t):return .82+.10*np.sin(t*11)+.07*np.sin(t*17.3+1)+.05*np.sin(t*29)
bl=lambda t,ts:max([0.]+[float(np.interp(t-b,[0,.085,.14,.27],[0,1,1,0])) for b in ts])
# ---------- scenes: (t absolute, s seconds in scene, u 0..1)
def two(t,mpos,dpos,z,gust=0,pm={},pd={},**k):
    m,o=char('M',t,gust,k.pop('bm',0.),**pm);f=warp(m,o,(430,1840),mpos,z);d,o=char('D',t,gust,k.pop('bd',0.),**pd);g=warp(d,o,(885,1850),dpos,z);return light(f,**k),light(g,**k)
def shadow(im,xs,y,w,a=.45):
    L=np.zeros((H//4,W//4),'f4')
    for x in xs:cv2.ellipse(L,(int(x*S/4),int(y*S/4)),(int(w*S/4),int(w*.13*S/4)),0,0,360,1.,-1,cv2.LINE_AA)
    return im*(1-a*cv2.resize(cv2.GaussianBlur(L,(0,0),4),(W,H))[...,None])
def s_hook(t,s,u):
    # cold open: black, eyes, demons in strobing light
    a,b,R=swirlbg(t*1.8,540,820,420);p=.25+.75*float(ss(0,2.6,s));im=(a*.8+b*.7)[...,None]*C(.22,.08,1.)*p*(1-ss(1.2,2.8,R))[...,None]+np.exp(-(R/.5)**2)[...,None]*C(.4,.3,1.)*p
    for i,x,y,z in((1,150,1160,.9),(2,930,1180,.9),(0,540,1100,1.25)):im=over(im,light(warp(LD(i),(0,0),(400,450),(x,y-60*u+10*np.sin(t*7+i)),z*(1+.25*u)),tint=(.35,.3,.35),rim=(.25,.15,1.),ra=.8))
    f,g=two(t,(330,1960-0*u),(760,1965),1.0+.1*u,1.,tint=(.06,.04,.07),rim=(.3,.15,1.),ra=1.1);im=over(over(im,f),g)
    z=1.0+.1*u;e=float(ss(1.1,1.35,s));im=eyesg(im,at(EM,(430,1840),(330,1960),z),z,e,(1.,.75,.25));im=eyesg(im,at(ED,(885,1850),(760,1965),z),z,e,(.35,.12,1.))
    im=parts(im,t,'ember');im*=(.55+.45*float(np.sin(s*15)>-.3)) if s<1.2 else 1
    return im*float(ss(0,.12,s)),14*np.exp(-s*2.2)
def s_city(t,s,u):
    im=view(city(),650,1010-40*u,1.02+.07*u);z=.60+.26*u;yy=1690+130*u;im=shadow(im,(540-225*z/.8,540+245*z/.8),yy,280*z);tk=speak(t)*ez(.3,.6,s)
    f,g=two(t,(540-240*z/.82,yy),(540+215*z/.82,yy+6),z,.25,dict(walk=s*1.9,head=3*np.sin(s*2),turn=.9*ez(.4,.8,s),talk=tk),dict(walk=s*1.9+.55,turn=-.9*ez(.8,1.3,s),head=-4*ez(.8,1.3,s),armL=7+7*np.sin(s*6),armR=7-7*np.sin(s*6)),tint=(.82,.93,1.12),rim=(.35,.65,1.),ra=.85,bm=bl(s,(1.2,)),bd=bl(s,(1.9,)));im=over(over(im,f),g)
    return parts(im,t,'gold',50,.6),0
def s_vortex(t,s,u):
    e=u*u;a,b,R=swirlbg(t*2.2,540,860,300);im=C(.35,.08,.28)*(.25+R[...,None]*.12)+(a*.9)[...,None]*C(.75,.35,1.)+(b*.7)[...,None]*C(1.,.6,.7);im+=np.exp(-(R/(.35+1.6*e))**2)[...,None]*C(1.,.9,1.)
    for k,an,o,q in(('M',(430,1100),0,-1),('D',(885,1150),1,1)):
        c,og=char(k,t,1.6,walk=t*3.2+o,head=7*np.sin(t*5+o),armL=(60+25*np.sin(t*9)),armR=(65+25*np.cos(t*8)));z=.92*(1-.80*e);ang=q*(14+170*e);r=310*(1-.75*e);th=s*1.5*q
        im=over(im,light(warp(c,og,an,(540+q*r,930+90*np.sin(th)*(1-e)-60*e),z,ang),tint=(1.05,.9,1.),rim=(1.,.6,1.),ra=1.1,width=4))
    im=parts(im,t*4,'violet',120);return scr(np.clip(im,0,1),float(ss(.82,1,u))*np.ones((1,1,3),'f4')),10*u
def s_eldoria(t,s,u):
    im=view(eldoria(),650,1010-130*u,1.18-.10*u);im=shadow(im,(330,770),1890,150)
    f,g=two(t,(380,1905),(735,1910),.52,.8,dict(turn=np.sin(s*1.9),head=5*np.sin(s*1.9),nod=-.6),dict(turn=-np.sin(s*1.6+.5),head=-6*np.sin(s*1.6),nod=-.8,armL=10,armR=12),tint=(.55,.42,.55),rim=(.7,.6,1.),ra=.9);im=over(over(im,f),g);im=fogl(im,t,(.85,.7,.95),.45,.5);return parts(im,t,'gold',90,.8),0
def s_warrior(t,s,u):
    e=float(ss(0,1,u));im=cv2.GaussianBlur(view(eldoria(1),650,900,1.25+.1*u),(0,0),3);px=(540,1090+0*e);z=2.1-.98*e
    cx,cy=540,820;an=np.arctan2(vy/S-cy,vx/S-cx);ry=(ss(.35,1,np.sin(an*9+t*.5))*.5+ss(.4,1,np.sin(an*14-t*.7))*.4)*np.exp(-np.hypot(vx/S-cx,vy/S-cy)/900);im=scr(im,ry[...,None]*C(.25,.7,1.)*.75+np.exp(-np.hypot(vx/S-cx,vy/S-cy)/330)[...,None]*C(.35,.75,1.)*.8)
    w=LW();y0=330+590*e;l=warp(w,(0,0),(450,60),(540+7*np.sin(s*1.3),95),z);fx=np.abs(vx/S-540)/z;fy=((vy/S-95)/z)/.86;ww=ss(60,210,fx)*ss(620,1500,fy)+.5*ss(62,110,fx)*ss(150,420,fy)*(1-ss(520,640,fy));l=cv2.remap(l,vx-(ww*z*S*(20*np.sin(t*2.6+fy*.008)+10*np.sin(t*4.3+fy*.015))).astype('f4'),vy-(5*S*np.sin(t*2)*(1-ss(300,900,fy))).astype('f4'),cv2.INTER_LINEAR);im=over(im,sharp(light(l,tint=(.98,.96,1.),rim=(.55,.92,1.),ra=.9,key=(.62+.42*ss(H*1.1,0,vy))[...,None]),.3))
    gl=.35+.3*np.sin(t*2);im=eyesg(im,at([(424,271*.86),(476,271*.86)],(450,60),(540+7*np.sin(s*1.3),95),z),z*.35,gl,(.3,.8,1.));im=parts(im,t,'gold',140);im=fogl(im,t,(.3,.45,.9),.4,.6);return scr(im,np.exp(-s*5)*np.ones((1,1,3),'f4')*.9),0
def army(im,t,u,ny=1.):
    for r,(n,y,z,dim) in enumerate(((9,1130,.20,.8),(7,1230,.32,.62),(5,1400,.52,.5),(3,1690,.95,.42))):
        z=z*(1+.22*u*(r+1)/2)
        for k in range(n):
            x=540+(k-(n-1)/2)*(1230/n)+(r%2)*40;ph=k*1.7+r;yb=y+40*u*r+14*z*3*abs(np.sin(t*3.2+ph))*-1
            im=over(im,light(warp(LD((k*2+r)%3),(0,0),(400,880),(x,yb),z,2.5*np.sin(t*3.2+ph)),tint=(dim,dim*.8,dim),rim=(.45,.18,1.),ra=.75,width=1.4+r*.4))
            if r<3:im=im
        im=fogl(im,t+r*9,(.32,.12,.62),.30,.55)
    return im
def s_army(t,s,u):
    a,b,R=swirlbg(t,540,760,430,.7);pu=.8+.2*np.sin(t*4);im=view(eldoria(1),650,900,1.2)*.35;m=(1-ss(.85,1.15,R))[...,None];im=im*(1-m)+m*(C(.30,.06,.5)+(a[...,None]*C(.45,.3,1.)+b[...,None]*C(.6,.5,.9))*pu);im=scr(im,np.exp(-((R-1)/.13)**2)[...,None]*C(.45,.25,1.)*1.1+np.exp(-(R/.45)**2)[...,None]*C(.7,.7,1.)*pu)
    # five surges: one ring for each wave while it is being told
    q=(t-(EN[3]-2.0))/.36
    for k in range(5):
        if 0<q-k<3.5:im=scr(im,np.exp(-((R-1-(q-k)*.55)/.07)**2)[...,None]*C(.35,.25,1.)*np.exp(-(q-k)*.7))
    im=army(np.clip(im,0,1),t,u);return parts(im,t,'ember',150),3+3*(0<q<5)
def s_proph(t,s,u):
    b=r2.bg[::1,::1];e=u*u*(3-2*u);z=1.0+.13*e;im=cv2.resize(b,None,fx=S,fy=S,interpolation=cv2.INTER_AREA) if 0 else PB();im=view(im,645,958,1.0+.06*e);sw=cv2.resize(r2.swirl(t)*r2.pm,(int(r2.w*S),int(r2.h*S)))[...,None];im=scr(im,view(np.repeat(sw,3,2),645,958,1.0+.06*e)*C(.75,.55,1.)*.6)
    for k,an in(('M',(430,1840)),('D',(885,1850))):
        q=ez(1.2,1.9,s)*(1-ez(4.2,5.0,s))*(1 if k=='M' else -1);ps=dict(turn=1.1*q,head=5*q);c,o=char(k,t,.6*float(np.sin(np.pi*u)),bl(s,(1.4,4.7) if k=='M' else (2.6,)),**ps,**({} if k=='M' else dict(armL=9*ez(4.4,5.4,s),armR=9*ez(4.4,5.4,s))));p=(540+(an[0]-667)*z,960+(an[1]-958)*z-40*e*0);im=over(im,light(warp(c,o,an,p,z),rim=(.75,.4,1.),ra=.65))
        im=eyesg(im,at(headpt(k,EM if k=='M' else ED,**ps),an,p,z),z,float(ss(EN[4]-2.4,EN[4]-1.6,t)),(1.,.72,.2) if k=='M' else (1.,.3,.6))
    im=fogl(im,t,(.72,.45,.85),.35);return parts(im,t,'ember'),0
@cache
def PB():return cv2.resize(r2.bg,(int(r2.w*S),int(r2.h*S)),interpolation=cv2.INTER_AREA)
def s_mount(t,s,u):
    im=view(mount(),650,1000-60*u,1.06+.08*u);on=float(ss(1.9,2.7,s));z=1.02+.08*u;im=shadow(im,(540,),1850,260,.3);gl=[];gf=[]
    for k in range(6):
        th=k*np.pi/3+t*1.1;R=390;x=540+R*np.cos(th);y=900+130*np.sin(th)+40*np.sin(t*2+k)-60*np.cos(k);fl=ez(3.7+k*.1,4.2+k*.1,s)**2;x+=(1700*(1 if k%2 else -1))*fl;a=-np.pi/2+.22*np.cos(th)+fl*(1.2 if k%2 else -1.2);l=430*float(ss(1.9+k*.12,2.3+k*.12,s))
        if l>5:(gf if np.sin(th)>0 else gl).append(blade(x,y,l,15,a))
    if gl:im=glowpoly(im,gl,(1.,.75,.35),(1.,.98,.92),12)
    ps=dict(head=-6*ez(.3,1.2,s)*(1-on)+4*on,nod=.9*ez(.3,1.2,s)*(1-on)-.5*on);c,o=char('M',t,.7+on*.8,bl(s,(1.0,)),lean=-26*ez(1.2,1.9,s)*(1-on)+20*on,walk=None if s<1.9 else .5*ez(1.9,2.3,s)+.5*ez(2.3,2.6,s),**ps);im=over(im,light(warp(c,o,(430,1840),(535,1880),z),tint=(1.05,.92,.86),rim=(1.,.85,.6),ra=.5+.6*on,width=3));im=eyesg(im,at(headpt('M',EM,**ps),(430,1840),(535,1880),z),z,on*float(s>2.6),(1.,.75,.25))
    if gf:im=glowpoly(im,gf,(1.,.75,.35),(1.,.98,.92),12)
    return parts(scr(im,np.exp(-abs(s-2.3)*7)*C(1.,.8,.5)*np.ones((1,1,1),'f4')*.5),t,'snow',200),6*np.exp(-abs(s-2.3)*4)
SD=[(x,2010,l,p,-np.pi/2+q) for x,l,p,q in((90,1100,0,.2),(230,1350,1.3,.05),(380,900,2.2,-.25),(700,980,3.9,.3),(850,1380,4.4,-.05),(1000,1050,5.2,-.25),(540,1500,6.1,0))]
def s_forest(t,s,u):
    im=view(forest(),645,958-30*u,1.05+.08*u);on=float(ss(1.7,3.0,s));z=1.10+.08*u;im=tendril(im,SD,t,on) if on>.01 else im
    am=ez(1.5,2.3,s);wv=5*np.sin(t*2.4);ps=dict(head=-5*am,nod=.8*ez(.2,1.,s)*(1-am));c,o=char('D',t,.4+on,bl(s,(.9,)),armL=4+(62+wv)*am,armR=4+(66-wv)*am,**ps);im=over(im,light(warp(c,o,(885,1850),(545,1900),z),tint=(.80,.66,.74),rim=(1.,.35,.65),ra=.45+.5*on,width=3));im=eyesg(im,at(headpt('D',ED,**ps),(885,1850),(545,1900),z),z,on,(1.,.3,.65))
    if on>.01:im=tendril(im,[(-40,1960,900,.4,-.9),(1120,1960,900,2.4,-2.25)],t,on,wd=60)
    im=fogl(im,t,(.5,.22,.34),.5);return parts(im,t,'violet',120),0
def s_split(t,s,u):
    a=cv2.GaussianBlur(view(mount(),650,900,1.5+.1*u),(0,0),3);ps=dict(head=4*np.sin(t*1.7),turn=.7*np.sin(t*1.7));c,o=char('M',t,1.2,lean=18*np.sin(t*1.7),talk=.3*max(0,np.sin(t*2.6)),**ps);z=1.55;p=(330+60*u,720);a=glowpoly(a,[blade(-120+1500*((t*1.3+k*.33)%1),240+k*260,520,13,.35) for k in range(3)],(1.,.75,.35),(1.,.98,.92),10);a=over(a,sharp(light(warp(c,o,(432,600),p,z,-4),tint=(1.05,.92,.86),rim=(1.,.85,.6),ra=.7)));a=eyesg(a,[(x+26*np.sin(t*2.2)*.92*z*0,y) for x,y in at(headpt('M',EM,**ps),(432,600),p,z)],z,.6,(1.,.75,.25))
    a=parts(a,t,'snow',160)
    b=cv2.GaussianBlur(view(forest(),645,900,1.5+.1*u),(0,0),3);b=tendril(b,SD,t*1.6,1.);pd=dict(head=5*np.sin(t*2.8),turn=-.7);c,o=char('D',t,1.2,armL=45+22*np.sin(t*2.6),armR=50+22*np.sin(t*2.6+.9),**pd);p=(760-60*u,1330);b=over(b,sharp(light(warp(c,o,(895,740),p,z,4),tint=(.8,.66,.74),rim=(1.,.35,.65),ra=.8)));b=eyesg(b,[(x,y) for x,y in at(headpt('D',ED,**pd),(895,740),p,z)],z,.6,(1.,.3,.65));b=parts(b,t,'violet',120)
    k=vy/S-(1010-(vx/S-540)*.42);sl=float(1-ss(0,.3,s));m=ss(-1.5,1.5,k-sl*900)[...,None];im=a*(1-m)+b*m;l=(np.exp(-((k-sl*900)/7)**2))[...,None];return im*(1-l)+l,0
def torch(im,t,x,y,r,gain=1.35,floor=.13):
    d=np.hypot((vx/S-x),(vy/S-y));k=(floor+gain*flick(t)*np.exp(-(d/r)**2))[...,None];return np.clip(im*k*C(.72,.92,1.18),0,1)
def s_mural(t,s,u):
    im=view(mural(),650,700+430*float(ss(0,.45,u))-190*float(ss(.5,.95,u)),1.55-.45*float(ss(.35,.9,u)));im=torch(im,t,540+240*np.cos(t*.6),930,680,1.8);return parts(im,t,'dust',70,.6),0
def s_face(t,s,u):
    im=torch(cv2.GaussianBlur(view(cave(),650,1000,1.3),(0,0),3),t,900,600,800,1.1);z=2.15+.25*u;p=(560,860);q=ez(.35,.9,s);tl=speak(t)*ez(.25,.4,s)*(1-ez(1.6,1.9,s)) if t>ST[9] else .45*ez(.5,.8,s);c,o=char('M',t,.1,bl(s,(.12,)),head=-5+8*q,turn=-1.1+1.9*q,nod=-.4*q,talk=tl)
    key=(.35+1.0*flick(t)*ss(0,W,vx))[...,None];im=over(im,sharp(light(warp(c,o,(432,590),p,z),tint=(.62,.86,1.12),rim=(.2,.55,1.),ra=.55,key=key)));return parts(im,t,'fire',60),8*np.exp(-s*4)
def s_curse(t,s,u):
    e=float(ss(.45,.95,u));z=1.12+.5*u;im=view(mural(),650,900-170*u,z);im=torch(im,t,540,900,760,1.6)*(1-.55*e);g=view(np.repeat(crack(),3,2),650,900-170*u,z);im=scr(im,g*C(.18,.08,1.)*e*(.8+.2*np.sin(t*9)));return parts(im,t,'ember',int(20+100*e)),7*e
def s_master(t,s,u):
    im=torch(cv2.GaussianBlur(view(cave(6),650,950,1.2+.05*u),(0,0),2.5),t,930,500,760,1.3);z=1.02+.10*u;l=LM();tk=speak(t)*float(t>ST[10]+1.5);yy,xx=LMG();l=cv2.remap(l,(xx+2.5*np.sin(t*1.1)*(1-ss(500,1100,yy))).astype('f4'),(yy-(9*tk*np.exp(-((xx-556)/120)**2)*ss(596,625,yy)*(1-ss(900,1080,yy)))).astype('f4'),cv2.INTER_LINEAR);key=(.42+.75*flick(t)*ss(-.1,1,vx/W))[...,None];y=900+5*np.sin(t*1.6);im=over(im,light(warp(l,(0,0),(560,560),(530,y),z),tint=(.85,.92,1.05),rim=(.25,.6,1.),ra=.35,key=key));im=eyesg(im,[(530+(874-560)*z,y+(350-560)*z)],3.2,.75*flick(t),(1.,.7,.3));return parts(im,t,'fire',70),0
def s_past(t,s,u):
    # memory: the earlier pair, faded, fighting the same demons
    im=view(eldoria(1),650,960,1.12+.1*u)*.8;im=army(im,t,.2)
    for k,(x0,h0) in enumerate(((180,.35),(900,.9),(540,1.5))):       # three demons leap in and are cut down
        q=(s-h0)/.55
        if q<0:continue
        if q<1:im=over(im,light(warp(LD(k),(0,0),(400,450),(x0+(540-x0)*.35*q,1250-900*q+620*q*q),.35+.75*q,(k-1)*25*q),tint=(.25,.2,.25),rim=(.4,.75,1.),ra=1.))
        elif q<2.2:
            d=q-1;x,y=x0+(540-x0)*.35,970;w=warp(LD(k),(0,0),(400,450),(x,y),1.1,(k-1)*25);cut=(vy/S-y)-(.7 if k%2 else -.7)*(vx/S-x)
            for sg in(-1,1):
                h=w*(ss(-1,1,cut*sg))[...,None];h=cv2.warpAffine(h,np.float32([[1,0,sg*60*d],[0,1,sg*150*d+60*d*d]]),(W,H));im=over(im,np.concatenate([h[...,:3]*(1-d/1.2)*.3,h[...,3:]*(1-d/1.2)],2))
            m=.7 if k%2 else -.7;L=1100*min(1,d*6);im=glowpoly(im,[[(x-L/2,y-m*L/2),(x,y-16*(1-d/1.2)),(x+L/2,y+m*L/2),(x,y+16*(1-d/1.2))]],(.45,.8,1.),(.95,1.,1.),16,float(np.clip(1.3-d*1.2,0,1)))
    jp=abs(np.sin(s*2.9));mv=80*np.sin(s*2.9)
    f,g=two(t,(290+mv,1880-200*jp),(800-mv*.7,1890-90*abs(np.cos(s*2.9))),.80+.05*u,1.8,dict(walk=s*3,lean=50*np.cos(s*2.9),head=8*np.cos(s*2.9)),dict(walk=s*2.6,armL=55+45*np.sin(s*7),armR=55-45*np.sin(s*7),lean=-30*np.sin(s*2.9)),tint=(.10,.08,.12),rim=(.4,.75,1.),ra=1.1);im=over(over(im,f),g)
    an=-1.5+1.3*np.sin(s*5.8);im=glowpoly(im,[blade(290+mv-150,1250-200*jp,560,16,an),blade(290+mv+190,1200-200*jp,560,16,an+.7)],(.5,.8,1.),(.9,.98,1.),12)
    l=im.mean(2,keepdims=True);im=l*C(.62,.86,1.08)*.8+im*.2;im=im+NZ*4*np.sin(t*50);return parts(im,t,'fire',120),3
def s_dan(t,s,u):
    im=cv2.GaussianBlur(view(forest(),645,900,1.6+.1*u),(0,0),3.5)*.8;z=1.85+.22*u;p=(545,900);q=ez(.9,1.4,s)-1.9*ez(2.1,2.7,s);c,o=char('D',t,.2,bl(s,(.7,1.9)),turn=1.2*q,head=6*q,talk=.35*ez(2.6,2.9,s));im=over(im,sharp(light(warp(c,o,(897,730),p,z),tint=(.80,.64,.70),rim=(1.,.35,.65),ra=.5,key=(1.05-.65*float(ss(.6,1,u))*ss(H*.2,H*.9,vy))[...,None])));im=fogl(im,t,(.4,.16,.26),.55);return parts(im,t,'violet',60),0
def s_whisper(t,s,u):
    im=view(forest(),645,900,1.5)*.16;k=float(ss(.1,.7,s))
    for i,(x,y,z) in enumerate(((540,640,3.6),(200,330,1.3),(890,410,1.5),(160,980,1.0),(930,1010,1.1),(330,170,.8),(760,190,.9))):
        o=float(ss(.1+i*.13,.35+i*.13,s))*(1-bl(s,(1.1+i*.17,)))
        if o<.05:continue
        w=70*z;q=[]
        for d in(-1,1):q.append([(x+d*w*.35,y+8*z),(x+d*w*1.15,y-30*z*o),(x+d*w*1.0,y+6*z*o),(x+d*w*.62,y+18*z*o)])
        im=glowpoly(im,q,(.25,.1,1.),(.55,.45,1.),10)
    c,o=char('D',t,.5,turn=np.sin(s*3),head=7*np.sin(s*3),armL=8+4*np.sin(t*9),armR=8+4*np.cos(t*8));z=1.0+.05*u;im=over(im,light(warp(c,o,(885,1850),(545,2030),z),tint=(.16,.10,.14),rim=(.25,.12,1.),ra=.9,width=3));return fogl(im,t,(.14,.05,.12),.8),4*k
def s_rise(t,s,u):
    im=view(forest(),645,930,1.12)*.7;e=float(ss(.1,.85,u));z=1.0;c,o=char('D',t,1.,armL=(78+8*np.sin(t*3))*ez(.35,.8,u),armR=(82-8*np.sin(t*3))*ez(.35,.8,u),head=5*np.sin(t*2))
    # his own silhouette, stretched and warped into something else
    A=warp(c,o,(885,1850),(545,1960),1.0+.27*e)[...,3];dx=(26*np.sin(vy*.017-t*5)+14*np.sin(vy*.045+t*7))*e;A=cv2.remap(A,vx+dx*S,vy,cv2.INTER_LINEAR);G=cv2.resize(cv2.GaussianBlur(cv2.resize(A,(W//4,H//4)),(0,0),6),(W,H))[...,None]
    im=scr(im,G*C(.75,.15,.6)*.8*e);im=im*(1-A[...,None]*.94*e)+A[...,None]*C(.07,.02,.05)*e;zz=1.0+.27*e;hd=at(ED,(885,1850),(545,1960),zz)
    H1=[[(545+q*60*zz,1960+(590-1850)*zz),(545+q*150*zz,1960+(600-1850)*zz),(545+q*235*zz,1960+(470-1850)*zz),(545+q*215*zz,1960+(300-1850)*zz-20*np.sin(t*3)),(545+q*170*zz,1960+(440-1850)*zz),(545+q*90*zz,1960+(500-1850)*zz)] for q in(-1,1)]
    im=tendril(im,SD,t*1.5,e,op=.95);L=np.zeros((H,W),'f4')
    for p in H1:cv2.fillPoly(L,[(smooth(p,2)*S).astype(int)],1.,cv2.LINE_AA)
    im=im*(1-L[...,None]*e)+L[...,None]*C(.07,.02,.05)*e
    c,o=char('D',t,1.,turn=1.1*np.sin(s*2.4),head=8*np.sin(s*2.4),armL=5+4*np.sin(t*11),armR=5+4*np.cos(t*11),lean=10*np.sin(t*9)*.3);im=over(im,light(warp(c,o,(885,1850),(545,1900),.62),tint=(.80,.62,.70),rim=(.9,.2,.8),ra=.9,width=3))
    g=float(ss(.55,.8,u));im=glowpoly(im,[[(x-34*d,y-4),(x+42*d,y-34),(x+30*d,y+10),(x-6*d,y+16)] for (x,y),d in zip(hd,(-1,1))],(.2,.08,1.),(.5,.4,1.),12,g) if g>.02 else im
    im=fogl(im,t,(.35,.12,.24),.5);return parts(im,t,'violet',120),10*g*float(1-ss(.8,1,u))+2
def redsky(t,u):
    a,b,R=swirlbg(t*.6,540,560,520,.5);im=view(eldoria(1),650,980,1.1+.06*u)*C(.6,.5,1.05);return np.clip(scr(im,((a*.6+b*.5)*(1-ss(.7,1.9,R)))[...,None]*C(.25,.15,1.)+np.exp(-(R/.3)**2)[...,None]*C(.5,.6,1.)),0,1)
def flyers(im,t,u):
    for k in range(9):
        z=.13+.05*(k%4)+.10*u*(1+k%3);x=(k*263+t*38*(1 if k%2 else -1))%1300-110;y=330+(k*167)%620+22*np.sin(t*3+k);im=over(im,light(warp(LD(0),(0,0),(400,450),(x,y),z,6*np.sin(t*2+k)),tint=(.4,.3,.4),rim=(.3,.2,1.),ra=.6,width=1.2))
    return im
def cliff(im):
    p=np.array([(-20,1700),(180,1660),(420,1690),(640,1665),(900,1690),(1100,1650),(1100,1960),(-20,1960)])*S;cv2.fillPoly(im,[p.astype(int)],(.05,.03,.06),cv2.LINE_AA);return im
def s_wave(t,s,u):
    im=flyers(redsky(t,u),t,u);im=army(im,t,u*.6) if 0 else im;im=cliff(np.ascontiguousarray(im));f,g=two(t,(350,1720),(745,1725),.72+.05*u,1.2,dict(walk=s*1.6 if s<1.25 else None,nod=-.6),dict(walk=s*1.6+1 if s<1.25 else None,armL=12+20*ez(1.2,1.8,s),armR=12+20*ez(1.2,1.8,s)),tint=(.10,.07,.10),rim=(.35,.25,1.),ra=1.1);im=over(over(im,f),g);return parts(im,t,'ember',170),3
def s_end(t,s,u):
    im=cliff(np.ascontiguousarray(flyers(redsky(t,1),t,1)));e=u*u*(3-2*u);z=.80+1.05*e;q=(745+(-205)*e,1725+(870)*e);an=(885,1850);mz=z;mp=(350-560*e,1720+870*e)
    c,o=char('M',t,1.,turn=1.2*ez(.25,.4,u),head=7*ez(.25,.4,u));im=over(im,light(warp(c,o,(430,1840),mp,mz),tint=(.30,.24,.30),rim=(.4,.3,1.),ra=.9));dk=float(ss(.45,.8,u));A=None
    im=tendril(im,[(q[0]-160,q[1]-300*z,1500*z,k*1.3,-np.pi/2+(k-2.5)*.28) for k in range(6)],t*1.5,.2+.8*e,edge=(.35,.1,.9),wd=60)
    hd=14*ez(.3,.5,u)*(1-ez(.6,.68,u));ps=dict(head=hd-3*ez(.6,.68,u),nod=1.4*ez(.3,.5,u)*(1-ez(.6,.68,u))-.4*ez(.6,.68,u));c,o=char('D',t,1.2,armL=6+30*ez(.6,.75,u),armR=6+30*ez(.6,.75,u),**ps);im=over(im,sharp(light(warp(c,o,an,q,z),tint=(.80-.3*dk,.62-.3*dk,.72-.25*dk),rim=(.4,.12,1.),ra=.9)));im=eyesg(im,at(headpt('D',ED,**ps),an,q,z),z*1.05,float(ss(.62,.74,u))*(1+.2*np.sin(t*12)),(.15,.05,1.))
    im=parts(im,t,'ember',150)
    return im,2+12*float(ss(.62,.68,u)*(1-ss(.7,.9,u)))
from doll import doll,walk,run,kf,STAND,kit
def put(im,k,t,pos,z,pose,gust=.3,bl_=0.,talk=0.,armback=False,g=None,pin='foot',**lk):
    l,j=doll(k,t,pos,z,pose,gust,bl_,talk,armback,pin=pin);l=light(l,**lk) if lk else l;return over(im,sharp(l,.25)),j
def held(im,j,h,t,ln=560,w=15,a=None,off=70,z=1.,col=(1.,.75,.35),core=(1.,.98,.92),g=1.):
    """a blade of light gripped in the hand, at screen angle a (radians)"""
    x,y=j['hand'+h];return glowpoly(im,[blade(x+np.cos(a)*(ln*.5-off)*z,y+np.sin(a)*(ln*.5-off)*z,ln*z,w*z,a)],col,core,12,g)
def arc(im,c,r,a0,a1,k,col=(1.,.75,.35)):
    """fading crescent left by a cut"""
    if k<=0:return im
    n=22;q=np.linspace(0,1,n);a=a0+(a1-a0)*q;o=np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a)],1);i=np.stack([c[0]+(r-r*.32*np.sin(q*np.pi)*q)*np.cos(a),c[1]+(r-r*.32*np.sin(q*np.pi)*q)*np.sin(a)],1);return glowpoly(im,[np.concatenate([o,i[::-1]])],col,(1.,1.,.97),16,k)
def dust(im,x,y,s,col=(.7,.6,.65)):
    if not 0<s<.8:return im
    L=np.zeros((H//4,W//4),'f4')
    for q in(-1,1):
        for i in range(4):cv2.circle(L,(int((x+q*(60+i*50+260*s))*S/4),int((y-20*i*s-40*s)*S/4)),int((26+60*s-i*4)*S/4)+1,1.,-1)
    return im+(C(*col)-im)*cv2.resize(cv2.GaussianBlur(L,(0,0),5),(W,H))[...,None]*.6*(1-s/.8)
def s_hook(t,s,u):
    a,b,R=swirlbg(t*1.8,540,820,420);p=.25+.75*float(ss(0,2.6,s));im=(a*.8+b*.7)[...,None]*C(.22,.08,1.)*p*(1-ss(1.2,2.8,R))[...,None]+np.exp(-(R/.5)**2)[...,None]*C(.4,.3,1.)*p
    for i,x,y,z in((1,150,1160,.9),(2,930,1180,.9),(0,540,1060,1.25)):im=over(im,light(warp(LD(i),(0,0),(400,450),(x,y-60*u+10*np.sin(t*7+i)),z*(1+.25*u)),tint=(.35,.3,.35),rim=(.25,.15,1.),ra=.8))
    k=dict(tint=(.07,.05,.08),rim=(.3,.15,1.),ra=1.1);z=.95+.1*u;G=dict(uL=-20,fL=-6,uR=20,fR=6,tL=-12,sL=-6,tR=12,sR=6)
    # heads down, then they look up as the line lands
    pm=kf(s,[(0,dict(nod=2.2,head=8,lean=6)),(1.0,dict(nod=2.2,head=8,lean=6)),(1.3,{**G,'nod':-.5}),(4,{**G,'uL':-32,'fL':10})]);pd=kf(s,[(0,dict(nod=2.2,head=-8,lean=-6)),(1.1,dict(nod=2.2,head=-8,lean=-6)),(1.4,{**G,'nod':-.5}),(4,{**G,'uR':32,'fR':-10})])
    im,j=put(im,'M',t,(300,1960),z,pm,1.,**k);im,h=put(im,'D',t,(790,1965),z,pd,1.,**k);e=float(ss(1.1,1.35,s));im=eyesg(im,j['eyes'],z,e,(1.,.75,.25));im=eyesg(im,h['eyes'],z,e,(.35,.12,1.));im=parts(im,t,'ember')
    im*=(.55+.45*float(np.sin(s*15)>-.3)) if s<1.2 else 1
    return im*float(ss(0,.12,s)),14*np.exp(-s*2.2)
@cache
def street():
    r=np.random.default_rng(12);TW=2000;tw=int(TW*S);out=[]
    for lay,(col,lo,hi) in enumerate((((.50,.40,.74),760,1080),((.33,.22,.42),480,900))):
        L=np.zeros((H,tw,4),'f4');x=0
        while x<TW:
            w=min(int(r.integers(150,290)),TW-x);w=TW-x if TW-x-w<150 else w;top=int(r.integers(lo,hi));P=lambda a,b:(int(a*S),int(b*S));cv2.rectangle(L,P(x,top),P(x+w,1920),(*col,1),-1);cv2.rectangle(L,P(x+w-12,top),P(x+w,1920),(*[v*.78 for v in col],1),-1)
            if lay:
                for yy in range(top+44,1500,74):
                    for xx in range(x+24,x+w-44,54):
                        lit=r.random()<.42;cv2.rectangle(L,P(xx,yy),P(xx+26,yy+40),(.45,.80,1.,1) if lit else (*[v*.72 for v in col],1),-1)
            x+=w
        out.append(L)
    N=np.zeros((H,tw,4),'f4');P=lambda a,b:(int(a*S),int(b*S));cv2.rectangle(N,P(0,1610),P(TW,1920),(.40,.30,.46,1),-1);cv2.rectangle(N,P(0,1610),P(TW,1622),(.58,.50,.72,1),-1);cv2.rectangle(N,P(0,1815),P(TW,1835),(.55,.46,.66,1),-1);cv2.rectangle(N,P(0,1835),P(TW,1920),(.26,.18,.29,1),-1)
    for x in range(0,TW,200):cv2.line(N,P(x+60,1622),P(x,1815),(.32,.23,.37,1),3,cv2.LINE_AA)
    for x in(500,1500):
        cv2.line(N,P(x,1640),P(x,700),(.15,.09,.17,1),11,cv2.LINE_AA);cv2.line(N,P(x,706),P(x+110,682),(.15,.09,.17,1),8,cv2.LINE_AA);cv2.ellipse(N,P(x+130,690),(30,10),0,0,360,(.75,.95,1.,1),-1,cv2.LINE_AA)
    out.append(N);return out
def scrol(im,L,x):
    x=(x*S)%L.shape[1];i=int(x);f=np.roll(L,-i,1)[:,:W+1];f=f[:,:W]*(1-(x-i))+f[:,1:W+1]*(x-i);return over(im,f)
def s_city(t,s,u):
    im=view(city(),650,830,1.0);D_=640*s
    for L,v in zip(street(),(.06,.22,1.)):im=scrol(im,L,D_*v+(300 if v<1 else 200))
    x=345+70*u;ph=s*5.2;z=.74;im=shadow(im,(x+325,x-90),1775,150);tk=speak(t);k=dict(tint=(.82,.93,1.12),rim=(.35,.65,1.),ra=.8)
    pd={**walk(ph+.9),'turn':-1.5*ez(1.2,1.7,s),'head':-3};im,_=put(im,'D',t,(x+355,1735),z*.97,pd,.3,bl(s,(1.9,)),.9*tk*ez(1.7,1.9,s),**k)
    pm=walk(ph);g=ez(.4,.9,s)*(1-ez(1.8,2.4,s));pm['uL']=pm['uL']*(1-g)+38*g;pm['fL']=pm['fL']*(1-g)+(112+14*np.sin(s*9))*g;pm['turn']=.7;im,_=put(im,'M',t,(x-60,1775),z,pm,.3,bl(s,(1.2,)),.9*tk*ez(.4,.6,s)*(1-ez(1.6,1.8,s)),**k)
    # the ground lights up under them
    e=ez(.78,1.,u);im=scr(im,np.exp(-(((vx/S-x-90)/(200+700*e))**2+((vy/S-1760)/(60+500*e))**2))[...,None]*C(1.,.45,.9)*1.2*e);return parts(im,t,'gold',50,.6),6*e
def s_vortex(t,s,u):
    e=u*u;a,b,R=swirlbg(t*2.2,540,860,300);im=C(.35,.08,.28)*(.25+R[...,None]*.12)+(a*.9)[...,None]*C(.75,.35,1.)+(b*.7)[...,None]*C(1.,.6,.7);im=np.clip(im+np.exp(-(R/(.35+1.6*e))**2)[...,None]*C(1.,.9,1.),0,1)
    for k,o,q in(('D',1.3,1),('M',0,-1)):
        w=np.sin(t*7+o);v=np.sin(t*5.5+o*2);po=dict(uL=-105+30*w,fL=-140+35*v,uR=110+30*v,fR=150-35*w,tL=-34+16*v,sL=-10+30*w,tR=30+16*w,sR=62+22*v,head=8*v,nod=-1,spin=q*(25+230*e+20*s))
        z=.86*(1-.80*e);th=1.2*s*q;im,_=put(im,k,t,(540+q*255*(1-.8*e)*np.cos(th*.5),900+q*190*(1-e)*np.sin(th+.5)-40*e),z,po,1.4,0.,.9,pin='hip',tint=(1.05,.9,1.),rim=(1.,.6,1.),ra=1.,width=4)
    im=parts(im,t*4,'violet',120);return scr(np.clip(im,0,1),float(ss(.82,1,u))*np.ones((1,1,3),'f4')),10*u
CR=dict(lean=16,head=-6,nod=1.6,uL=-26,fL=14,uR=30,fR=-6,tL=-46,sL=14,tR=48,sR=-14)
def s_eldoria(t,s,u):
    im=view(eldoria(),650,1010-90*u,1.18-.08*u);k=dict(tint=(.72,.60,.74),rim=(.7,.6,1.),ra=.8);z=.62;y=1850
    def fall(s,t0,fx):                                                        # drop in, land crouched, rise, look about
        d=s-t0;h=max(0.,1-d/.35);air=dict(uL=-130,fL=-150,uR=130,fR=150,tL=-20,sL=8,tR=20,sR=-20)
        return kf(d,[(.0,air),(.33,air),(.42,CR),(.85,CR),(1.5,dict(uL=-14,fL=4,uR=14,fR=-4,turn=1.*fx,nod=-1.4)),(2.2,dict(turn=-1.4*fx,head=-6*fx,nod=-1.6,uL=-12,uR=22,fR=40)),(3.2,dict(turn=1.2*fx,head=6*fx,nod=-1.4))]),1500*h*h if h>0 else 0
    for kk,x,t0,fx in(('M',300,-.12,1),('D',770,.10,-1)):
        p,h=fall(s,t0,fx);im=shadow(im,(x,),y,150);im,_=put(im,kk,t,(x,y-h),z,p,.9,bl(s,(1.4,)),.5*ez(1.6,1.9,s),**k);im=dust(im,x,y,s-t0-.35)
    im=fogl(im,t,(.85,.7,.95),.3,.55);return parts(im,t,'gold',90,.8),9*float(np.exp(-abs(s-.3)*9))
def s_army(t,s,u):
    a,b,R=swirlbg(t,540,760,430,.7);pu=.8+.2*np.sin(t*4);im=view(eldoria(1),650,900,1.2)*.35;m=(1-ss(.85,1.15,R))[...,None];im=im*(1-m)+m*(C(.30,.06,.5)+(a[...,None]*C(.45,.3,1.)+b[...,None]*C(.6,.5,.9))*pu);im=scr(im,np.exp(-((R-1)/.13)**2)[...,None]*C(.45,.25,1.)*1.1+np.exp(-(R/.45)**2)[...,None]*C(.7,.7,1.)*pu);q=(t-(EN[3]-2.0))/.36
    for k in range(5):
        if 0<q-k<3.5:im=scr(im,np.exp(-((R-1-(q-k)*.55)/.07)**2)[...,None]*C(.35,.25,1.)*np.exp(-(q-k)*.7))
    return parts(army(np.clip(im,0,1),t,u*1.6),t,'ember',150),3+3*(0<q<5)
FG=dict(lean=5,head=-3,uL=-26,fL=152,uR=26,fR=176,tL=-26,sL=-10,tR=30,sR=4)
def s_proph(t,s,u):
    e=u*u*(3-2*u);im=view(PB(),645,958,1.0+.06*e);sw=cv2.resize(r2.swirl(t)*r2.pm,(int(r2.w*S),int(r2.h*S)))[...,None];im=scr(im,view(np.repeat(sw,3,2),645,958,1.0+.06*e)*C(.75,.55,1.)*.6);T=EN[4]-ST[4]+.4
    # face each other, clench the fists, then drop into guard
    A=dict(uL=-12,fL=4,uR=12,fR=-4);b1=T-2.3;z=1.03+.07*e;br=3*np.sin(t*5)
    pm=kf(s,[(0,A),(1.0,{**A,'turn':1.5,'head':7}),(2.2,{**A,'turn':1.5,'head':3}),(3.0,{**A,'uR':12,'fR':118,'nod':1.8,'head':0}),(b1,{**A,'uR':12,'fR':118,'nod':1.8}),(b1+.45,{**FG,'uL':-26+br}),(T,{**FG,'uL':-26-br,'lean':9})]);mr=lambda p:(lambda p:{**p,'lean':-p['lean'],'head':-p['head'],'uL':-p['uR'],'fL':-p['fR'],'uR':-p['uL'],'fR':-p['fL'],'tL':-p['tR'],'sL':-p['sR'],'tR':-p['tL'],'sR':-p['sL'],'turn':-p['turn']})({**STAND,**p})
    B=mr(FG);pd=kf(s,[(0,A),(1.2,{**A,'turn':-1.5,'head':-7}),(2.4,{**A,'turn':-1.5}),(3.2,{**A,'uL':-30,'fL':-10,'uR':30,'fR':10,'nod':1.6}),(b1+.15,{**A,'nod':1.6}),(b1+.6,B),(T,{**B,'lean':-9})])
    k=dict(rim=(.75,.4,1.),ra=.65);on=float(ss(b1+.2,b1+.9,s));im=shadow(im,(262,812),1830,180);im,j=put(im,'M',t,(262,2075),z,pm,.3+on,bl(s,(1.4,)),0.,**k);im=eyesg(im,j['eyes'],z,on,(1.,.72,.2));im,j=put(im,'D',t,(820,2075),z,pd,.3+on,bl(s,(2.,)),0.,**k);im=eyesg(im,j['eyes'],z,on,(1.,.3,.6))
    return parts(fogl(im,t,(.72,.45,.85),.35),t,'ember'),5*on*float(np.exp(-abs(s-b1-.45)*5))
def s_mount(t,s,u):
    im=view(mount(),650,1000-40*u,1.08+.06*u);z=1.22;on=float(ss(1.55,1.9,s));y=2170;c0=2.35;c1=3.1;c2=3.95
    P=[(0,dict(nod=1.4,uL=-10,fL=30,uR=14,fR=-30,lean=4)),(.9,dict(nod=1.6,uL=20,fL=95,uR=-20,fR=-95)),(1.5,dict(uL=30,fL=100,uR=-24,fR=-100,nod=1.4)),(1.9,dict(uR=70,fR=100,uL=-30,fL=-20,tL=-20,sL=-8,tR=20,sR=6,nod=-.4)),
       (c0-.12,dict(lean=-12,uR=150,fR=175,uL=60,fL=80,tL=-16,sL=-22,tR=34,sR=2,head=6)),(c0+.10,dict(lean=20,uR=42,fR=30,uL=-60,fL=-90,tL=-36,sL=-26,tR=52,sR=-4)),(c1-.15,dict(lean=16,uR=-10,fR=-60,uL=-50,fL=-80,tL=-34,sL=-24,tR=46,sR=-2,head=-6)),(c1+.08,dict(lean=-8,uR=112,fR=120,uL=-40,fL=-70,tL=-30,sL=-14,tR=36,sR=6)),
       (c2-.2,dict(lean=-14,uR=165,fR=190,uL=140,fL=165,tL=-10,sL=-34,tR=20,sR=-20,jump=95,nod=-1)),(c2+.05,dict(lean=26,uR=38,fR=20,uL=28,fL=36,tL=-50,sL=-10,tR=62,sR=-12,jump=0,nod=.8)),(c2+.6,dict(lean=22,uR=42,fR=26,uL=24,fL=34,tL=-48,sL=-10,tR=60,sR=-10)),(c2+1.2,dict(uR=30,fR=18,uL=-16,tL=-16,sL=-6,tR=16,sR=6))]
    p=kf(s,P);im=shadow(im,(520,),y,230,.3)
    # blades that wait in the air behind him and follow every cut
    B=[]
    for k in range(4):
        g=ez(1.7+k*.1,2.1+k*.1,s);sg=-1 if k%2 else 1
        if g>.02:B.append(blade(540+sg*(330+70*(k//2))+30*np.sin(t*2+k),760+170*(k//2)+24*np.sin(t*2.4+k),380*g,13,np.pi/2+sg*.22+.3*np.sin((s-c0)*4)*float(s>c0)))
    if B:im=glowpoly(im,B,(1.,.75,.35),(1.,.98,.92),12)
    # palms together: light gathers between them
    if .6<s<2:im=scr(im,np.exp(-np.hypot(vx/S-535,vy/S-1120)/(40+130*ez(.6,1.6,s)))[...,None]*C(1.,.8,.45)*(1-ez(1.7,2.,s)))
    im,j=put(im,'M',t,(520,y),z,p,.7+on*.7,bl(s,(.5,)),.9*max(ez(c2-.1,c2,s)-ez(c2+.4,c2+.6,s),0),tint=(1.05,.92,.86),rim=(1.,.85,.6),ra=.5+.4*on,width=3)
    if on>.02:
        a=np.deg2rad(90-j['armR'])-.15;im=held(im,j,'R',t,620*on,15,a)
        for c,(a0,a1) in((c0,(-2.3,.9)),(c1,(2.4,-.35)),(c2,(-2.2,1.25))):im=arc(im,(600,1060),560,a0,a0+(a1-a0)*float(ss(-.06,.10,s-c)),float(np.clip(1.15-(s-c)*3.2,0,1))*float(s>c-.06))
        im=eyesg(im,j['eyes'],z,on,(1.,.75,.25));im=dust(im,560,y,s-c2-.05,(1.,.95,.9))
    return parts(im,t,'snow',200),14*float(sum(np.exp(-abs(s-c)*12) for c in(c0,c1)))+20*float(np.exp(-abs(s-c2)*8))
def s_forest(t,s,u):
    im=view(forest(),645,958-30*u,1.05+.08*u);z=1.22;x=545;y=2150;h0=1.15;up=1.9
    P=[(0,dict(turn=-1.4,head=-6,uL=-14,fL=10,uR=14,fR=10)),(.7,dict(turn=1.4,head=6,uL=-22,fL=20,uR=22,fR=60,lean=-3)),(h0,dict(nod=1.8,uL=8,fL=70,uR=40,fR=128,lean=3)),(up,dict(nod=1.9,uL=-8,fL=-60,uR=44,fR=132,lean=4,tL=-16,sL=-4,tR=16,sR=4)),(up+.5,dict(nod=-.8,uL=-112,fL=-150,uR=112,fR=150,tL=-24,sL=-10,tR=24,sR=10)),(up+1.25,dict(nod=-.4,uL=-96,fL=-128,uR=120,fR=158,tL=-26,sL=-12,tR=26,sR=12)),(up+1.6,dict(lean=20,uL=60,fL=80,uR=96,fR=92,tL=-42,sL=-22,tR=50,sR=-4,head=-6)),(up+2.6,dict(lean=17,uL=54,fL=78,uR=92,fR=90,tL=-42,sL=-22,tR=48,sR=-4,head=-6))]
    on=float(ss(up-.2,up+.7,s));p=kf(s,P);im=shadow(im,(x,),y,220);thr=ez(up+1.3,up+1.7,s);im=tendril(im,[(a,b,c_,d,e_+thr*.75) for a,b,c_,d,e_ in SD],t*1.4,on,wd=50) if on>.01 else im
    im,j=put(im,'D',t,(x,y),z,p,.4+on,bl(s,(.95,)),.8*thr,tint=(.84,.70,.78),rim=(1.,.35,.65),ra=.45+.45*on,width=3);im=eyesg(im,j['eyes'],z,on,(1.,.3,.65))
    q=ez(h0-.1,h0+.6,s)                                                         # a wisp that wakes in his palm
    if q>.02:
        hx,hy=j['handR'];im=scr(im,np.exp(-np.hypot(vx/S-hx,vy/S-hy)/(34+30*q))[...,None]*C(1.,.3,.7)*q);im=tendril(im,[(hx,hy+10,190*q,k*2.1,-np.pi/2+(k-1)*.7) for k in range(3)],t*2.2,1.,wd=11)
    return parts(fogl(im,t,(.5,.22,.34),.45),t,'violet',120),9*float(np.exp(-abs(s-up-.4)*6)+np.exp(-abs(s-up-1.6)*6))
def s_split(t,s,u):
    a=cv2.GaussianBlur(view(mount(),650+60*u,900,1.5+.1*u),(0,0),3);w=1.25;q=(s%w)/w;L_=dict(lean=-10,uR=140,fR=165,uL=40,fL=70,head=5);R_c=dict(lean=16,uR=48,fR=28,uL=-50,fL=-80,head=-6);p=kf(q,[(0,L_),(.30,L_),(.45,R_c),(.72,{**R_c,'lean':12}),(1,L_)])
    a,j=put(a,'M',t,(400,2300),1.45,{**p,'tL':-10,'tR':10},.8,0.,.6*float(.3<q<.6),tint=(1.05,.92,.86),rim=(1.,.85,.6),ra=.7);a=held(a,j,'R',t,760,18,np.deg2rad(90-j['armR'])-.15);a=arc(a,(560,760),560,-2.2,-2.2+3.0*float(ss(.3,.45,q)),float(np.clip(1.2-(q-.4)*4,0,1))*float(q>.3));a=eyesg(a,j['eyes'],1.4,.5,(1.,.75,.25));a=parts(a,t,'snow',160)
    b=cv2.GaussianBlur(view(forest(),645,900,1.5+.1*u),(0,0),3);v=((s+.6)%1.4)/1.4;X=dict(uL=-60,fL=-150,uR=60,fR=150,lean=-6);Y=dict(uL=-100,fL=-96,uR=100,fR=96,lean=4,nod=-.6);p=kf(v,[(0,X),(.25,X),(.42,Y),(.7,Y),(1,X)]);b=tendril(b,[(x_,2150,1500,h_,d_+.5*np.sin(v*6.28)) for x_,_,_,h_,d_ in SD],t*1.8,.85+.25*float(ss(.25,.42,v)-ss(.7,1,v)),wd=52)
    b,j=put(b,'D',t,(600,2730),1.35,p,.9,0.,.6*float(.25<v<.5),tint=(.84,.70,.78),rim=(1.,.35,.65),ra=.8);b=eyesg(b,j['eyes'],1.35,.6,(1.,.3,.65));b=parts(b,t,'violet',120)
    k=vy/S-(1010-(vx/S-540)*.42);sl=float(1-ss(0,.3,s));m=ss(-1.5,1.5,k-sl*900)[...,None];im=a*(1-m)+b*m;l=(np.exp(-((k-sl*900)/7)**2))[...,None];return im*(1-l)+l,4*float(np.exp(-abs(q-.4)*14))
def s_mural(t,s,u):
    c1=float(ss(.0,.5,u));c2=float(ss(.55,.95,u));x=-170+330*min(1.,u/.42);wk=u<.42;z=.56;y=1890;pose=walk(s*3.3,.55) if wk else kf(s,[(0,dict(side=1,nod=-.5)),(100,dict(side=1,nod=-.5))])
    if wk:pose['uR'],pose['fR']=62,128
    else:
        q=ez(.42,.5,u);pose.update(uR=62,fR=128,uL=-6+88*ez(.5,.6,u),fL=8+94*ez(.5,.6,u),tL=9,sL=3,tR=-11,sR=-15,nod=-1.6*q,head=-7*q,lean=2)
    cy=1010;Z=1.0+.0*c2;im=view(mural(),650,860-60*c2,1.02+.10*c2);l,j=doll('M',t,(x,y),z,pose,.15,0.,0.,pin='foot');hx,hy=j['handR'];im=torch(im,t,hx+20,hy-90,560+230*c1,1.7,.10)
    im=over(im,light(l,tint=(.5,.62,.85),rim=(.2,.6,1.),ra=.9,width=3));f=flick(t);h=70*f;im=glowpoly(im,[smooth([(hx-9,hy+60),(hx+9,hy+60),(hx+13,hy-46),(hx-13,hy-46)],1)],(.02,.05,.1),(.10,.16,.26),3,1.);n=lambda k:14*np.sin(t*13+k)
    im=glowpoly(im,[smooth([(hx-24,hy-46),(hx+24,hy-46),(hx+30+n(1),hy-84),(hx+n(2),hy-110-h),(hx-28+n(3),hy-88)],2)],(.10,.45,1.),(.45,.85,1.),16,1.);return parts(im,t,'fire',70,.7),0
def s_face(t,s,u):
    im=torch(cv2.GaussianBlur(view(cave(),650,1000,1.3),(0,0),3),t,900,600,800,1.1);z=2.0+.15*u;second=t>ST[9];key=(.42+1.0*flick(t)*ss(0,W,vx))[...,None];k=dict(tint=(.68,.86,1.08),rim=(.2,.55,1.),ra=.5,key=key)
    if not second:p=kf(s,[(0,dict(turn=-1,head=-4,lean=-2,uR=20,fR=60)),(.35,dict(turn=-1,head=-4)),(.62,dict(turn=.6,nod=-1,lean=-9,head=6,uL=-34,fL=-120,uR=36,fR=128)),(2,dict(turn=.5,nod=-.6,lean=-11,head=4,uL=-30,fL=-128,uR=34,fR=134))]);tk=.8*ez(.5,.62,s);sh=16*np.exp(-abs(s-.55)*8)
    else:p=kf(s,[(0,dict(turn=-1.2,head=-6,uR=10,uL=-10)),(.35,dict(turn=.4,uR=30,fR=80,lean=-4)),(.6,dict(turn=.9,lean=10,uR=84,fR=92,uL=-26,fL=-10,head=-5)),(1.1,dict(turn=.9,lean=12,uR=80,fR=88,uL=-26,fL=-14,head=-5)),(1.4,dict(turn=.9,lean=6,uR=50,fR=120,uL=-40,fL=20)),(3,dict(turn=.9,lean=8,uR=52,fR=112,uL=-44,fL=30))]);tk=speak(t)*ez(.3,.4,s);sh=8*np.exp(-abs(s-.6)*8)
    im,_=put(im,'M',t,(470,3360),z,p,.2,bl(s,(.12,)),tk,**k);return parts(im,t,'fire',60),float(sh)
def s_past(t,s,u):
    im=view(eldoria(1),650+60*np.sin(s*.7),960,1.16+.08*u)*.8;im=army(im,t,.2);y=2030;k=dict(tint=(.13,.10,.15),rim=(.4,.75,1.),ra=1.1);z=.98;hits=(.62,1.35,2.1);G=dict(lean=-8,uR=140,fR=165,uL=20,fL=60,tL=-20,sL=-20,tR=30,sR=0);Q=dict(lean=22,uR=44,fR=28,uL=-60,fL=-90,tL=-40,sL=-28,tR=54,sR=-6);U=dict(lean=-6,uR=118,fR=130,uL=-40,fL=-70,tL=-34,sL=-16,tR=40,sR=4)
    for q,(h,x0) in enumerate(zip(hits,(880,840,560))):                         # demons that leap in and are cut in two
        d=s-h;X=640 if q<2 else 560;Y=1080 if q<2 else 820;m=-.7 if q%2 else .6
        if -.5<d<0:e=(d+.5)/.5;im=over(im,light(warp(LD(q),(0,0),(400,450),(x0+240*(1-e)*(1 if q<2 else 0)+(X-x0)*e,Y-520*(1-e)),.35+.70*e,-14*(1-e)*8),tint=(.28,.22,.28),rim=(.4,.75,1.),ra=1.))
        elif 0<=d<.7:
            w=warp(LD(q),(0,0),(400,450),(X,Y),1.05);cu=(vy/S-Y)-m*(vx/S-X);f=1-d/.7
            for sg in(-1,1):hf=w*(ss(-1,1,cu*sg))[...,None];hf=cv2.warpAffine(hf,cv2.getRotationMatrix2D((X*S,Y*S),-sg*35*d,1)+np.float32([[0,0,sg*170*d],[0,0,sg*200*d+260*d*d]]),(W,H));im=over(im,np.concatenate([hf[...,:3]*f*.4,hf[...,3:]*f],2))
            Ln=1300*min(1,d*9);im=glowpoly(im,[[(X-Ln/2,Y-m*Ln/2),(X,Y-15*f),(X+Ln/2,Y+m*Ln/2),(X,Y+15*f)]],(.45,.8,1.),(.95,1.,1.),16,float(np.clip(1.4*f,0,1)))
    # Daniel fights back to back, shadows striking from his fists
    v=(s%.9)/.9;dp=kf(v,[(0,dict(uL=-40,fL=30,uR=40,fR=140,tL=-26,sL=-8,tR=26,sR=2)),(.3,dict(lean=14,uL=20,fL=60,uR=94,fR=90,tL=-36,sL=-20,tR=44,sR=-4)),(.55,dict(lean=12,uL=20,fL=60,uR=94,fR=92,tL=-36,sL=-20,tR=44,sR=-4)),(1,dict(uL=-40,fL=30,uR=40,fR=140,tL=-26,sL=-8,tR=26,sR=2))]);im,j=put(im,'D',t,(820+30*v,y),z*.96,dp,1.5,**k);hx,hy=j['handR'];im=tendril(im,[(hx,hy,700,i*2.,-.25+.25*i) for i in range(3)],t*3,float(ss(.2,.4,v)-ss(.75,1,v))+.01,edge=(.4,.7,1.),wd=30)
    p=kf(s,[(0,run(0.)),(.42,G),(.56,G),(.72,Q),(1.1,{**Q,'uR':-12,'fR':-60}),(1.27,{**Q,'uR':-14,'fR':-66}),(1.45,U),(1.75,{**G,'jump':60}),(1.98,{**G,'jump':300,'uR':165,'fR':190}),(2.2,{**Q,'jump':120}),(2.42,{**Q,'lean':26})])
    if s<.3:p=run(s*11)
    im,j=put(im,'M',t,(130+210*float(ss(0,.5,s))+60*float(ss(1.2,1.5,s)),y),z,p,1.6,**k);im=held(im,j,'R',t,600,16,np.deg2rad(90-j['armR'])-.12,col=(.5,.8,1.),core=(.9,.98,1.))
    for h,(a0,a1) in zip(hits,((-2.2,.9),(2.2,-.4),(-2.5,1.))):im=arc(im,(430,1080 if h<2 else 860),460,a0,a0+(a1-a0)*float(ss(-.07,.08,s-h)),float(np.clip(1.1-(s-h)*3.4,0,1))*float(s>h-.07),(.5,.8,1.))
    l=im.mean(2,keepdims=True);im=l*C(.62,.86,1.08)*.8+im*.2+NZ*3;return parts(im,t,'fire',120),3+16*float(sum(np.exp(-abs(s-h)*13) for h in hits))
def s_dan(t,s,u):
    im=cv2.GaussianBlur(view(forest(),645-60*u,900,1.6+.1*u),(0,0),3.5)*.8;z=1.55+.12*u
    p=kf(s,[(0,dict(turn=.2,uL=-10,uR=10)),(.7,dict(turn=.2)),(1.0,dict(turn=-1.5,head=-7,lean=-3,uL=-16,fL=20)),(1.6,dict(turn=-1.5,head=-7,lean=-3,uL=-16,fL=20)),(1.95,dict(turn=1.5,head=8,lean=4,uR=26,fR=60)),(2.6,dict(turn=1.4,head=8,lean=4,uR=26,fR=60)),(3.2,dict(nod=1.2,lean=-4,uL=-50,fL=-206,uR=50,fR=206,head=3)),(5,dict(nod=1.5,lean=-6,uL=-50,fL=-206,uR=50,fR=206,head=-3))])
    im,_=put(im,'D',t,(545,2900),z,p,.25,bl(s,(.75,1.7,2.9)),.5*ez(2.5,2.8,s),tint=(.84,.68,.74),rim=(1.,.35,.65),ra=.5,key=(1.05-.65*float(ss(.6,1,u))*ss(H*.2,H*.9,vy))[...,None]);return parts(fogl(im,t,(.4,.16,.26),.5),t,'violet',60),2*ez(2.8,3.1,s)
def s_whisper(t,s,u):
    im=view(forest(),645,900,1.5)*.16;k=float(ss(.1,.7,s))
    for i,(x,y,z) in enumerate(((540,560,3.6),(200,330,1.3),(890,400,1.5),(150,980,1.0),(940,1010,1.1),(330,170,.8),(760,190,.9))):
        o=float(ss(.1+i*.13,.35+i*.13,s))*(1-bl(s,(1.1+i*.17,)))
        if o<.05:continue
        w=70*z;q=[[(x+d*w*.35,y+8*z),(x+d*w*1.15,y-30*z*o),(x+d*w*1.0,y+6*z*o),(x+d*w*.62,y+18*z*o)] for d in(-1,1)];im=glowpoly(im,q,(.25,.1,1.),(.55,.45,1.),10)
    D_=dict(uL=-40,fL=20,uR=40,fR=-20,tL=-18,sL=-8,tR=18,sR=8);p=kf(s,[(0,dict(uL=-50,fL=-206,uR=50,fR=206,nod=1.5,tL=-8,tR=8)),(.8,{**D_,'turn':-1.5,'head':-8}),(1.5,{**D_,'turn':1.5,'head':8,'lean':5}),(2.3,{**D_,'turn':-1.3,'head':-6,'lean':-6,'uL':-60,'fL':-20}),(3.2,{**D_,'nod':-1.8,'lean':-4})]);im,_=put(im,'D',t,(545,1900),.88,p,.5,0.,0.,tint=(.22,.14,.19),rim=(.25,.12,1.),ra=.9,width=3);return fogl(im,t,(.14,.05,.12),.7),4*k
def s_rise(t,s,u):
    im=view(forest(),645,930,1.12)*.7;e=float(ss(.08,.6,u));q=float(ss(.4,.75,u));zz=.85+.42*e;pp=dict(uL=-20-95*q+6*np.sin(t*3),fL=-10-150*q,uR=20+95*q+6*np.sin(t*2.6),fR=10+150*q,head=6*np.sin(t*2),tL=-14,tR=14,lean=5*np.sin(t*1.7))
    l,j=doll('D',t,(545,1950),zz,pp,1.4);A=l[...,3];dx=(22*np.sin(vy*.017-t*5)+11*np.sin(vy*.045+t*7))*e;A=cv2.remap(A,(vx+dx*S).astype('f4'),vy,cv2.INTER_LINEAR);ex=(j['eyes'][0][0]+j['eyes'][1][0])/2;ey=j['eyes'][0][1];hn=np.zeros((H,W),'f4')
    for d in(-1,1):hn=np.maximum(hn,aa(H,W,[smooth([(ex+d*40*zz,ey-120*zz),(ex+d*110*zz,ey-90*zz),(ex+d*200*zz,ey-210*zz),(ex+d*185*zz,ey-390*zz-20*np.sin(t*3)),(ex+d*140*zz,ey-250*zz),(ex+d*70*zz,ey-190*zz)],2)*S]))
    A=np.maximum(A,hn);G=cv2.resize(cv2.GaussianBlur(cv2.resize(A,(W//4,H//4)),(0,0),6),(W,H))[...,None];im=scr(im,G*C(.75,.15,.6)*.8*e);im=im*(1-A[...,None]*.94*e)+A[...,None]*C(.07,.02,.05)*e;im=tendril(im,SD,t*1.5,e,op=.95);g=float(ss(.5,.7,u))
    if g>.02:im=glowpoly(im,[[(x-34*d,y-4),(x+42*d,y-34),(x+30*d,y+10),(x-6*d,y+16)] for (x,y),d in zip(j['eyes'],(-1,1))],(.2,.08,1.),(.5,.4,1.),12,g)
    # he stumbles away from it and drops to a crouch
    p=kf(u,[(0,dict(uL=-14,uR=14,nod=1.4)),(.2,dict(turn=1.5,head=8,uL=-30,fL=-10,uR=30,fR=20)),(.42,dict(turn=-1.4,head=-8,lean=-10,uL=-70,fL=-110,uR=60,fR=110,tL=-30,sL=-4,tR=24,sR=10)),(.62,dict(lean=-14,uL=-80,fL=-130,uR=70,fR=130,tL=-40,sL=10,tR=34,sR=-4,nod=-1.6)),(.8,dict(lean=8,uL=-48,fL=-204,uR=48,fR=204,tL=-44,sL=14,tR=44,sR=-14,nod=1.6)),(1,dict(lean=10,uL=-50,fL=-206,uR=50,fR=206,tL=-47,sL=16,tR=47,sR=-16,nod=1.8))])
    im,_=put(im,'D',t,(545+50*float(ss(.2,.6,u)),1865),.58,p,1.,0.,.7*float(ss(.35,.5,u)),tint=(.84,.66,.74),rim=(.9,.2,.8),ra=.9,width=3);return parts(fogl(im,t,(.35,.12,.24),.4),t,'violet',120),10*g*float(1-ss(.8,1,u))+2
def s_wave(t,s,u):
    im=cliff(np.ascontiguousarray(flyers(redsky(t,u),t,u)));k=dict(tint=(.36,.28,.34),rim=(.35,.25,1.),ra=1.);T=1.15;y=1712;z=.66
    for kk,x1,d,a in(('D',760,.12,1.6),('M',330,0,0)):
        v=s-d;X=x1-1650*max(0.,1-v/T);p=run(v*10+a) if v<T-.12 else kf(v,[(T-.12,{**run((T-.12)*10+a),'side':0}),(T+.12,dict(lean=-9,uL=-50,fL=-20,uR=50,fR=70,tL=-34,sL=-4,tR=44,sR=20)),(T+.5,{**FG,'nod':-1.})]);im,j=put(im,kk,t,(X,y),z,p,1.3,**k);im=dust(im,x1,y,v-T,(.35,.2,.5))
        if kk=='M' and v>T+.2:im=held(im,j,'R',t,560*ez(T+.2,T+.5,v),16,-1.15)
        if kk=='D' and v>T+.2:im=tendril(im,[(x1+150*q_,1740,620,q_*2.,-np.pi/2+.2*q_) for q_ in(-1,0,1)],t*1.6,ez(T+.2,T+.7,v),wd=34)
    return parts(im,t,'ember',170),3+7*float(np.exp(-abs(s-T)*7))
def s_end(t,s,u):
    im=cliff(np.ascontiguousarray(flyers(redsky(t,1),t,1)));e=u*u*(3-2*u);z=.70+.95*e;x=760-215*e;y=1715+1130*e;dk=float(ss(.45,.8,u))
    pm=kf(u,[(0,{**FG,'nod':-1}),(.25,{**FG,'nod':-1}),(.36,dict(turn=1.5,head=8,uL=-20,uR=30,fR=60,lean=4)),(1,dict(turn=1.5,head=8,uL=-30,uR=40,fR=70,lean=-8))]);im,_=put(im,'M',t,(330-620*e,y),z,pm,.9,0.,.6*ez(.36,.45,u),tint=(.42,.34,.42),rim=(.4,.3,1.),ra=.9)
    im=tendril(im,[(x-160+k*64,y-300*z,1500*z,k*1.3,-np.pi/2+(k-2.5)*.28) for k in range(6)],t*1.5,.2+.8*e,edge=(.35,.1,.9),wd=60)
    HH=dict(uL=-50,fL=-206,uR=50,fR=206);p=kf(u,[(0,{**FG,'nod':-1}),(.16,{**FG,'nod':0}),(.27,{**HH,'nod':1.8,'lean':8,'head':8}),(.40,{**HH,'nod':2,'lean':-8,'head':-8}),(.55,{**HH,'nod':2.2,'lean':3}),(.63,dict(nod=2.2,uL=-16,fL=0,uR=16,fR=0)),(.70,dict(nod=-.3,uL=-34,fL=-14,uR=34,fR=14)),(1,dict(nod=-.5,uL=-62,fL=-40,uR=62,fR=40,head=5))])
    im,j=put(im,'D',t,(x,y),z,p,1.1,0.,.8*float(ss(.2,.27,u)-ss(.5,.6,u)),tint=(.84-.3*dk,.66-.3*dk,.76-.25*dk),rim=(.4,.12,1.),ra=.9);im=eyesg(im,j['eyes'],z*1.05,float(ss(.66,.72,u))*(1+.2*np.sin(t*12)),(.15,.05,1.));return parts(im,t,'ember',150),2+12*float(ss(.62,.68,u)*(1-ss(.7,.9,u)))
SC=[(0,s_hook),(TL['story'],s_city),(ST[1]-.3,s_vortex),(ST[1]+TL['cut1'],s_eldoria),(ST[2]-.3,s_warrior),(ST[3]-.3,s_army),(ST[4]-.4,s_proph),(ST[5]-.3,s_mount),(ST[6]-.3,s_forest),(ST[7]-.2,s_split),(ST[8]-.4,s_mural),(ST[8]+TL['cut8'],s_face),(ST[9]-.3,s_curse),(ST[10]-.35,s_face),(ST[10]+1.9,s_master),(ST[11]+2.2,s_past),(ST[12]-.4,s_dan),(ST[13]-.5,s_whisper),(ST[14]-.3,s_rise),(ST[15]-.4,s_wave),(ST[16]-.4,s_end),(DUR-1.1,None)]
HARD={s_eldoria,s_warrior,s_split,s_face,s_past,s_whisper,s_rise,s_wave,s_city}
VG=(1-.6*ss(.55,1.2,np.hypot((vx-W/2)/(W/2)*.8,(vy-H/2)/(H/2)*.85)))[...,None]
def shot(k,t):
    a,fn=SC[k]
    if fn is None:return np.zeros((H,W,3),'f4')
    im,sh=fn(t,t-a,min(1.,max(0,(t-a)/(SC[k+1][0]-a))));im=np.clip(np.asarray(im,'f4'),0,1)
    if sh>.4:
        im=cv2.warpAffine(im,np.float32([[1.02,0,-.01*W+sh*S*np.sin(t*71)],[0,1.02,-.01*H+sh*S*np.cos(t*59)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return im
def frame(i):
    t=i/F;k=max(j for j in range(len(SC)) if t>=SC[j][0]);im=shot(k,t);d=t-SC[k][0]
    if k and d<.35 and SC[k][1] not in HARD and SC[k][1] is not None:m=float(ss(0,.35,d));im=shot(k-1,t)*(1-m)+im*m
    if SC[k][1] in HARD and k and d<.3 and SC[k][1] is not s_whisper:im=im+(1-im)*.7*np.exp(-d*13)
    b=cv2.GaussianBlur(cv2.resize(np.clip(im-.62,0,1),(W//4,H//4)),(0,0),8);im=scr(im,cv2.resize(b,(W,H))*.7)*VG+np.roll(NZ,(i*377%H,i*211%W),(0,1))
    return (np.clip(im,0,1)*255).astype('u1')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]!='all':
        with Pool(4) as p:fs=p.map(frame,[int(float(a)*F) for a in sys.argv[2:]])
        n=6;fs=[cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA) for f in fs];fs+=[fs[0]*0]*(-len(fs)%n);cv2.imwrite(sys.argv[1],np.vstack([np.hstack(fs[j:j+n]) for j in range(0,len(fs),n)]));sys.exit()
    for f in(city,mount,forest,cave,mural,crack,LW,LM,PB):f()
    cave(6);kit('M');kit('D');LMG();eldoria();eldoria(1);[LD(j) for j in range(3)];flds('M');flds('D')
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -vf scale=1080:1920:flags=lanczos,unsharp=5:5:0.5 -c:v libx264 -crf 20 -maxrate 10M -bufsize 16M -preset veryfast -pix_fmt yuv420p ep.mp4'.split(),stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for f in pool.imap(frame,range(N),4):p.stdin.write(f.tobytes())
    p.stdin.close();p.wait()
